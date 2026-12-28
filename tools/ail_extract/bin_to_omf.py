"""A5 — Emit OMF .obj for every AIL fn / data item.

Pipeline inputs:
  ail_inventory.json     fn + data list (from dump_ail_set.py)
  ail_layout.json        per-fn / data file offsets
  ail_obj_grouping.json  per-obj membership (per-item fallback only; from split_to_objs.py)
  ail_code.bin           concatenated fn body bytes
  ail_data.bin           concatenated data bytes
  ail_fixups_synth.jsonl rel32 cross-fn 5-path verdict
  ail_fixups_midfn.jsonl mid-fn alt-entry details
  workspace/data_audit/le_fixups.json   LE FIXUP records (whole binary)
  rebuild_info/crt/lookup_9.5a.json     CRT symbol map

Consolidated mode (--mode consolidated, production):
  Emits 2 AIL .obj:
    ail_code.obj          single _TEXT with every AIL fn and the data items the original has
                          in its code object, in the original's order; every one keeps its
                          address modulo 16
    ail_data.obj          single _DATA with the other data items (compact, vendor-order)

  ISR private stack safety is handled by Ghidra data item
  `data_ail_isr_private_stack_gap_8b` at vendor 0x535f4 (8B between
  isr_stack_area and saved_caller_ss). No external padding
  mechanism needed — the gap item is in the inventory and placed at its
  vendor position in the compact layout.

Per-item mode (--mode per-item, fallback):
  Emits per-fn .obj + per-data .obj + MERGE_GROUPS for adjacent vendor items. A data item gets
  the segment it has in the original, but the order inside _TEXT is up to wlink, so a range the
  library locks from one symbol to another (VMM_lock_range) need not hold what the original's
  holds.

Fixup routing:
  • Consolidated intra-AIL rel32: literal disp32 (no FIXUPP)
  • Cross-module rel32 / LE FIXUP: EXTDEF + FIXUPP32
    (M=0/1, LOC=9, F=1 GRPDEF FLAT, P=1, TARGT=6 EXTDEF)
  • Mid-fn target: PUBDEF L_<fn>_alt_<offset> in target .obj

What the library references but FD2's source defines (src_pool.py: the DLLLOAD.C
module and two crt_equivalent helpers) is never emitted: a reference to one becomes
an EXTDEF of its name. The names are closed facts; their addresses come from the
live Ghidra dumps, never from KB hardcoded addresses.
"""
from __future__ import annotations

import bisect
import json
import sys
from collections import defaultdict
from pathlib import Path

# Use omf_writer.py in the same directory
sys.path.insert(0, str(Path(__file__).parent))
from src_pool import SRC_FUNCTIONS, SRC_DATA
from omf_writer import (
    OmfModule, fixupp_subrecord, REC_THEADR, REC_COMENT, REC_MODEND32,
    REC_EXTDEF, REC_PUBDEF32, REC_LNAMES, REC_SEGDEF32, REC_GRPDEF,
    REC_FIXUPP32, REC_LEDATA32,
)

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "ail_extract"
OBJ_DIR = WS / "objs"

# Inputs
INVENTORY = WS / "ail_inventory.json"
LAYOUT = WS / "ail_layout.json"
GROUPING = WS / "ail_obj_grouping.json"
CODE_BIN = WS / "ail_code.bin"
DATA_BIN = WS / "ail_data.bin"
TOOLS_DIR = Path(__file__).parent
SYNTH = TOOLS_DIR / "ail_fixups_synth.jsonl"
MIDFN = TOOLS_DIR / "ail_fixups_midfn.jsonl"
REL32_SITES = WS / "raw" / "pcrel32_sites_raw.json"
LE_FIXUPS = REPO / "workspace" / "data_audit" / "le_fixups.json"
CRT_LOOKUP = REPO / "rebuild_info" / "crt" / "lookup_9.5a.json"

CODE_ALIGN = 16         # the original aligns the library's functions to this


def hex_int(s):
    return int(s, 16)


# --------------------------------------------------------------------- helpers

def load_jsonl(path: Path) -> list:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


class BinToOmfBuilder:
    def __init__(self):
        self.inv = json.loads(INVENTORY.read_text(encoding="utf-8"))
        self.layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
        self.code_bin = CODE_BIN.read_bytes()
        self.data_bin = DATA_BIN.read_bytes()
        self.synth = load_jsonl(SYNTH)
        self.midfn = load_jsonl(MIDFN)
        self.rel32_sites = json.loads(REL32_SITES.read_text(encoding="utf-8"))
        self.le_fixups_raw = json.loads(LE_FIXUPS.read_text(encoding="utf-8"))
        self.crt_lookup_raw = json.loads(CRT_LOOKUP.read_text(encoding="utf-8"))

        self._build_indexes()

        # Source pool: the functions and data FD2's own source defines
        # (src_pool.py). Their addresses are read from live Ghidra dumps:
        # audit/ghidra_pool_snapshot.json (every function) and
        # raw/src_data_symbols.json.
        snap = json.loads(
            (WS / "audit" / "ghidra_pool_snapshot.json").read_text(encoding="utf-8")
        )
        self.src_fn_by_addr = {}  # addr (linear int) -> name
        for f in snap:
            if f["name"] in SRC_FUNCTIONS:
                self.src_fn_by_addr[int(f["entry"], 16)] = f["name"]
        if sorted(self.src_fn_by_addr.values()) != sorted(SRC_FUNCTIONS):
            raise SystemExit(
                f"FAIL: source pool functions not all found in Ghidra: missing "
                f"{sorted(set(SRC_FUNCTIONS) - set(self.src_fn_by_addr.values()))}"
            )
        self.src_data_by_addr = {}  # addr (linear int) -> name
        for rec in json.loads(
                (WS / "raw" / "src_data_symbols.json").read_text(encoding="utf-8")):
            self.src_data_by_addr[hex_int(rec["addr"])] = rec["name"]
        if sorted(self.src_data_by_addr.values()) != sorted(SRC_DATA):
            raise SystemExit(
                f"FAIL: source pool data not all found in Ghidra: got "
                f"{sorted(self.src_data_by_addr.values())}"
            )
        # A source-pool symbol must not also be an AIL inventory item.
        clash = [n for n in list(SRC_FUNCTIONS) + list(SRC_DATA)
                 if n in self.fn_by_name
                 or any(d["name"] == n for d in self.inv["data_items"])]
        if clash:
            raise SystemExit(f"FAIL: source pool names in the AIL inventory: {clash}")

        # CRT data symbols: addr → Ghidra `data_crt_*` name. Dumped live by
        # the inline script that produced raw/crt_data_symbols.json. Used as
        # an EXTDEF fallback for LE FIXUP targets that fall on a CRT data
        # symbol (e.g. `data_crt_environ` = Watcom CLIB3S `_environ`).
        crt_data_path = WS / "raw" / "crt_data_symbols.json"
        self.crt_data_by_addr = {}
        if crt_data_path.exists():
            for rec in json.loads(crt_data_path.read_text(encoding="utf-8")):
                self.crt_data_by_addr[hex_int(rec["addr"])] = rec["name"]

        # ISR private stack gap is now a proper Ghidra data item
        # (data_ail_isr_private_stack_gap_8b @ 0x535f4, 8 bytes) in the
        # inventory. Consolidated mode preserves it naturally at its vendor
        # position between isr_stack_area and saved_caller_ss.
        # Per-item mode uses MERGE_GROUPS to keep it adjacent.
        # stack_pad.json is no longer needed.

        # Detect overlapping size-0 items — these are mid-data alt-labels of
        # a parent item (e.g., ail_mix_pitch_int @ 0x538b8 is at offset 4
        # within data_ail_mix_pitch_low @ 0x538b4 size=12). They MUST emit
        # as PUBDEFs WITHIN the parent's .obj at the correct offset, not as
        # standalone .obj (would resolve to wrong location at link time).
        # Map: parent_addr -> [(child_offset, child_name, child_size_bytes), ...]
        # child_size_bytes>0 → sized merge (MERGE_GROUPS);
        # =0 → label-only.
        self.subsumed_by_parent = defaultdict(list)
        # Map: child_addr -> True if child is subsumed (skip own .obj emit)
        self.subsumed_children = set()
        sorted_items = sorted(self.inv["data_items"],
                              key=lambda d: (hex_int(d["addr"]), -d["size"]))
        # For each item with size > 0, find size-0 items inside its range.
        for parent in sorted_items:
            if parent["size"] <= 0:
                continue
            p_addr = hex_int(parent["addr"])
            p_end = p_addr + parent["size"]
            for child in sorted_items:
                if child is parent:
                    continue
                if child["size"] != 0:
                    continue
                c_addr = hex_int(child["addr"])
                if p_addr <= c_addr < p_end:
                    self.subsumed_by_parent[parent["addr"]].append(
                        (c_addr - p_addr, child["name"], 0)
                    )
                    self.subsumed_children.add(child["addr"])

        # Merge groups: items that the vendor code uses as one block. The timer
        # ISR's private stack top is at the start of
        # `data_ail_isr_saved_caller_ss`, so the gap below it must stay
        # adjacent.
        MERGE_GROUPS = [
            ("000535f4", "000535fc", "data_ail_isr_saved_caller_ss", 8, 2),
        ]
        addr_to_item = {d["addr"]: d for d in self.inv["data_items"]}
        for parent_addr, child_addr, child_name_expected, child_off, child_size in MERGE_GROUPS:
            child = addr_to_item.get(child_addr)
            if child is None:
                continue  # child not present; skip merge
            if child["name"] != child_name_expected:
                raise SystemExit(
                    f"FAIL: MERGE_GROUP child name mismatch at {child_addr}: "
                    f"expected '{child_name_expected}' got '{child['name']}'"
                )
            if child["size"] != child_size:
                raise SystemExit(
                    f"FAIL: MERGE_GROUP child size mismatch at {child_addr}: "
                    f"expected {child_size} got {child['size']}"
                )
            self.subsumed_by_parent[parent_addr].append(
                (child_off, child["name"], child_size)
            )
            self.subsumed_children.add(child_addr)

        # Mid-data alt-offset labels: walk LE FIXUP records once, find every
        # target that falls strictly inside an AIL data item body (offset > 0).
        # Result: {data_addr_str: set((offset_int, label_name))}
        self.alt_data_per_item = defaultdict(set)
        for sa_int, rec in self.le_by_src.items():
            tgt = hex_int(rec["target_addr"])
            self._record_mid_data(tgt)
        # Also walk rel32 targets (rare for data, but cover the case).
        for s in self.synth:
            tgt = hex_int(s["target_addr"])
            self._record_mid_data(tgt)

        # Mid-fn alt-entry labels (CP-4 fix): unify the alt-entry set from
        # all three origin sources so target .obj PUBDEFs cover every EXTDEF
        # `resolve_le_target` / synth might emit on the caller side:
        #   (a) midfn.jsonl rel32 sites (already added by _build_indexes)
        #   (b) LE FIXUP records targeting mid-fn offsets
        #   (c) synth rel32 verdicts (any verdict whose target lands mid-fn)
        # Without (b)-(c) the caller would EXTDEF `L_<fn>_alt_<off>` while
        # the target .obj has no matching PUBDEF -> wlink unresolved.
        for sa_int, rec in self.le_by_src.items():
            self._record_mid_fn(hex_int(rec["target_addr"]))
        for s in self.synth:
            self._record_mid_fn(hex_int(s["target_addr"]))

    def in_code_segment(self, d: dict) -> bool:
        """Whether the original has data item d in its code object: the library keeps it in
        _TEXT then, and every other item in _DATA."""
        return any(lo <= hex_int(d["addr"]) < hi for lo, hi in self.code_objects)

    def _record_mid_fn(self, tgt_addr: int):
        """If tgt_addr strictly inside an AIL fn body (offset > 0), record
        an alt-entry label on that fn (so its .obj emits a matching PUBDEF
        and the caller's EXTDEF resolves)."""
        for (mn, mx, name) in self.fn_ranges:
            if mn < tgt_addr <= mx:
                off = tgt_addr - mn
                label = f"L_{name}_alt_{off:x}"
                self.alts_per_fn[name].add((off, label))
                return
            if mn == tgt_addr:
                return  # exact entry: fn_by_entry path, not a mid-fn alt

    def _record_mid_data(self, tgt_addr: int):
        """If tgt_addr falls inside an AIL data item OR on its exact end
        (end-exclusive sentinel commonly used by VMM_lock_range pairs),
        record an alt-offset label on that item."""
        for d in self.inv["data_items"]:
            d_addr = hex_int(d["addr"])
            d_size = d["size"]
            if d_size <= 0:
                continue
            if d_addr < tgt_addr <= d_addr + d_size:
                off = tgt_addr - d_addr
                label = f"L_{d['name']}_alt_{off:x}"
                self.alt_data_per_item[d["addr"]].add((off, label))
                return

    def _build_indexes(self):
        self.fn_by_entry = {hex_int(fn["entry"]): fn for fn in self.inv["functions"]}
        self.fn_by_name = {fn["name"]: fn for fn in self.inv["functions"]}
        self.data_by_addr = {hex_int(d["addr"]): d for d in self.inv["data_items"]}

        # Build address-range index: linear addr -> fn (for addr inside body)
        # Multi-range supported (init_runtime_defaults).
        self.fn_ranges = []
        for fn in self.inv["functions"]:
            for [rmin, rmax] in fn["body_ranges"]:
                self.fn_ranges.append((hex_int(rmin), hex_int(rmax), fn["name"]))
        self.fn_ranges.sort()

        # Per fn name → layout entry (with ail_code_off etc.)
        self.fn_layout_by_name = {c["name"]: c for c in self.layout["code"]}
        self.data_layout_by_addr = {d["addr"]: d for d in self.layout["data"]}
        self.bss_layout_by_addr = {b["addr"]: b for b in self.layout["bss"]}
        self.code_objects = [(o["base"], o["linear_v_end"])
                             for o in self.layout["objects"] if o["executable"]]

        # synth indexed by parent_fn_name
        self.synth_by_parent = defaultdict(list)
        for s in self.synth:
            self.synth_by_parent[s["parent_fn"]].append(s)

        # midfn alt-entry PUBDEFs: target_fn_name → list of (offset_int, label_name)
        self.alts_per_fn = defaultdict(set)
        for m in self.midfn:
            offset_int = int(m["target_offset_from_entry"], 16)
            self.alts_per_fn[m["target_within_fn"]].add(
                (offset_int, m["target_label_name"])
            )

        # LE fixup: src_addr (int) → record
        self.le_by_src = {
            hex_int(sa): {**rec, "src_addr": sa}
            for sa, rec in self.le_fixups_raw["source_addr_to_target"].items()
        }

        # CRT lookup: by_address → {addr_str: symbol_name}
        self.crt_by_addr = {hex_int(a): rec for a, rec in
                            self.crt_lookup_raw.get("by_address", {}).items()}

    # -- resolve LE fixup target → (kind, extdef_name, segment_offset) -------
    def resolve_le_target(self, target_addr: int):
        """Return (kind, extdef_name) for an LE fixup target_addr.

        kind ∈ {AIL_to_AIL, AIL_to_AIL_mid, AIL_data, AIL_data_mid,
                AIL_to_src, AIL_to_src_data, AIL_to_CRT, AIL_to_CRT_data,
                unknown}

        For data target that's an AIL data item, the EXTDEF name is the
        data item's symbol name (shared data .obj will PUBDEF it).
        """
        # 1. AIL fn entry exact
        if target_addr in self.fn_by_entry:
            return "AIL_to_AIL", self.fn_by_entry[target_addr]["name"]
        # 2. AIL data exact
        if target_addr in self.data_by_addr:
            return "AIL_data", self.data_by_addr[target_addr]["name"]
        # 3. AIL fn body mid-fn
        for (mn, mx, name) in self.fn_ranges:
            if mn <= target_addr <= mx:
                off = target_addr - mn
                label = f"L_{name}_alt_{off:x}"
                return "AIL_to_AIL_mid", label
        # 4. AIL data mid-array or end-exclusive sentinel (lock_region pair
        #    passes addresses on the [start, end) boundary; end address is
        #    a valid alt label of the same data item).
        for d in self.inv["data_items"]:
            d_addr = hex_int(d["addr"])
            d_size = d["size"]
            if d_size > 0 and d_addr < target_addr <= d_addr + d_size:
                off = target_addr - d_addr
                label = f"L_{d['name']}_alt_{off:x}"
                return "AIL_data_mid", label
        # 5. function or data FD2's source defines (src_pool.py)
        if target_addr in self.src_fn_by_addr:
            return "AIL_to_src", self.src_fn_by_addr[target_addr]
        if target_addr in self.src_data_by_addr:
            return "AIL_to_src_data", self.src_data_by_addr[target_addr]
        # 6. CRT fn lookup
        if target_addr in self.crt_by_addr:
            return "AIL_to_CRT", self.crt_by_addr[target_addr].get("name") or \
                                 self.crt_by_addr[target_addr].get("symbol")
        # 7. CRT data extern (Watcom CLIB3S 9.5a PUBDEF for data symbols).
        # Heuristic: Ghidra symbol `data_crt_<X>` maps to Watcom PUBDEF `_<X>`
        # (Watcom convention). EXTDEF name resolution at wlink time. PENDING
        # VERIFY: confirm wlink resolves each CRT data extern.
        if target_addr in self.crt_data_by_addr:
            ghidra_name = self.crt_data_by_addr[target_addr]
            extern_name = "_" + ghidra_name[len("data_crt_"):]
            return "AIL_to_CRT_data", extern_name
        return "unknown", None

    # -- per-fn emit ----------------------------------------------------------
    def emit_fn_obj(self, fn_obj: dict) -> tuple[bytes, dict]:
        """Emit one fn .obj. Return (bytes, stats_dict)."""
        fn = self.fn_by_name[fn_obj["fn_name"]]
        fn_name = fn["name"]
        fn_entry = hex_int(fn["entry"])
        is_public = fn_obj["is_public"]
        layout = self.fn_layout_by_name[fn_name]

        mod = OmfModule(module_name=fn_obj["obj_name"])

        # --- Segments ---
        # AIL_CODE: total fn body size
        code_size = sum(r["size"] for r in layout["ranges"])
        code_seg_idx = mod.add_segment("_TEXT", "CODE", length=code_size)

        # AIL data is emitted in a separate consolidated .obj
        # (ail_data_all.obj) at vendor-mapped offsets. fn .objs only contain
        # code now — no owned_data PUBDEFs or LEDATAs. Cross-fn data
        # references go through EXTDEF/PUBDEF resolved by wlink at link time.
        #
        # Rationale: wlink places shared-data .objs in obj 2 in EXTDEF
        # resolution order, which is influenced by which client .obj
        # references each data symbol. When a client (test_aud.exe) does
        # NOT reference critical ISR globals like data_ail_isr_saved_
        # original_vector_selector, those globals end up placed adjacent
        # to AIL_internal_timer_isr_master's data segment. The master ISR
        # uses memory below data_ail_isr_saved_caller_ss as its private
        # stack (via `MOV ESP, &saved_caller_ss` at vendor 0x3e77e), and
        # callback stack pushes then corrupt the adjacent ISR globals →
        # IP=1 wild jump on cleanup when uninstall_timer_isr reads garbage.
        # Consolidating into one .obj makes obj 2 layout independent of
        # client EXTDEF order; the vendor's ~60-byte zero buffer below
        # saved_caller_ss is preserved via vendor-relative offsets.
        bss_seg_idx = None  # legacy alias, unused

        # GRPDEFs for Watcom dos4gw flat memory model. wlink emits a runtime
        # LE FIXUP relocation for every FIXUPP32 record whose frame references
        # the FLAT group; without the FLAT GRPDEF anchor the relocation is
        # link-time only and dos4gw never adds the object's load base, leaving
        # disp32 / imm32 as segment-relative offsets (= low DOS memory under
        # FLAT addressing). DGROUP first (idx 1, empty here — data is in
        # ail_data_all.obj), then FLAT (idx 2 — empty, matches wcc386 -mf
        # convention; we reference FLAT in every FIXUP).
        mod.add_group("DGROUP", [])
        flat_grp_idx = mod.add_group("FLAT", [])

        # --- Layout: linear -> AIL_CODE offset mapping ---
        # When the fn has multiple body ranges (body-fragmented via intra-fn
        # JMP, e.g. AIL_internal_init_runtime_defaults), all ranges share
        # AIL_CODE; their LEDATA32 offsets are computed cumulatively. Compute
        # this BEFORE PUBDEF emit because the fn entry's code-seg offset
        # depends on which range it falls in.
        range_starts = []  # (linear_start, linear_end_excl, code_offset_start)
        cumulative_off = 0
        for r in layout["ranges"]:
            r_lin = hex_int(r["linear_start"])
            range_starts.append((r_lin, r_lin + r["size"], cumulative_off))
            cumulative_off += r["size"]
        def linear_to_code_off(lin_addr):
            for (mn, mx_excl, base_off) in range_starts:
                if mn <= lin_addr < mx_excl:
                    return base_off + (lin_addr - mn)
            return None

        # --- PUBDEFs ---
        # 1. fn entry — PUBDEF for every fn so cross-fn callers can resolve
        # via EXTDEF at wlink time. Public AIL_* names also serve as the
        # client API surface; internal_ names are PUBDEF for in-lib link
        # only (gen_ailv3_h.py filters by name when emitting the client
        # header). `is_public` controls header visibility, not PUBDEF.
        # For body-fragmented fns where entry is in range[1+], use the actual
        # cumulative code-seg offset (not hardcoded 0). Hardcoding 0 lands
        # callers at range[0]'s start (typically an epilogue or other
        # non-entry block), skipping the real fn body entirely — observed as
        # AIL_internal_init_runtime_defaults's 18 set_preference calls
        # silently not running, leaving preferences[0..17] all zero.
        entry_code_off = linear_to_code_off(fn_entry)
        if entry_code_off is None:
            raise SystemExit(
                f"FAIL: fn entry 0x{fn_entry:x} ({fn_name}) not in any body range"
            )
        mod.add_pubdef(seg_idx=code_seg_idx, name=fn_name, offset=entry_code_off)

        # 2. mid-fn alt-entry labels in this fn's body (方法 B)
        for (off_int, label) in sorted(self.alts_per_fn.get(fn_name, set())):
            mod.add_pubdef(seg_idx=code_seg_idx, name=label, offset=off_int)

        # 3. owned data items: only PUBDEF if it's referenced externally
        # (shared-data are separate .obj; single-owner doesn't need PUBDEF
        # unless something cross-.obj references it. To keep simple: PUBDEF
        # every owned data so wlink can resolve from any direction.)
        # Build the per-segment LEDATA32 blocks below; track data item
        # offsets within each segment.
        # BSS items follow file-backed DATA items inside the unified AIL_DATA
        # segment (CP-4 fix: no separate AIL_BSS segment to avoid dos4gw
        # commit-chain hang).
        # Owned data items are emitted in ail_data_all.obj, not here.

        # --- Collect all code fixups as (seg_off_int, ext_name, self_rel) ---
        # (seg_off is offset within AIL_CODE segment, i.e. base_off + intra)
        fn_code_fixups = []
        for s in self.synth_by_parent.get(fn_name, []):
            inst_addr = hex_int(s["inst_addr"])
            disp_off = s["disp32_offset_in_inst"]
            disp_lin = inst_addr + disp_off
            disp_code_off = linear_to_code_off(disp_lin)
            if disp_code_off is None:
                raise SystemExit(
                    f"FAIL: rel32 site inst_addr={s['inst_addr']} parent_fn={fn_name} "
                    f"disp offset 0x{disp_lin:x} not in any range of fn body"
                )
            ext_name = s["extdef_target"]
            if not ext_name:
                raise SystemExit(
                    f"FAIL: rel32 site {s['inst_addr']} verdict={s['verdict']} "
                    f"has no extdef_target"
                )
            fn_code_fixups.append((disp_code_off, ext_name, True))

        for r in layout["ranges"]:
            r_lin_start = hex_int(r["linear_start"])
            r_lin_end_excl = hex_int(r["linear_end_excl"])
            base_off = next(b for (mn, mx_excl, b) in range_starts
                             if mn == r_lin_start)
            for sa_int, rec in self.le_by_src.items():
                if r_lin_start <= sa_int < r_lin_end_excl:
                    tgt_addr = hex_int(rec["target_addr"])
                    kind, ext_name = self.resolve_le_target(tgt_addr)
                    if ext_name is None:
                        raise SystemExit(
                            f"FAIL: LE FIXUP src=0x{sa_int:x} in {fn_name} "
                            f"target=0x{tgt_addr:x} unresolved"
                        )
                    src_code_off = base_off + (sa_int - r_lin_start)
                    fn_code_fixups.append((src_code_off, ext_name, False))

        fn_code_fixups.sort(key=lambda t: t[0])

        # --- Pre-scan for cross-range intra-fn E8/E9 disp32 ---
        # Body-fragmented fns (currently only AIL_internal_init_runtime_defaults
        # has num_ranges > 1) may have an E8/E9 instruction in one range whose
        # disp32 targets another range of the same fn. The original FD2.LE
        # disp32 is computed against the original linear addresses; in our
        # rebuild the ranges sit contiguously inside AIL_CODE instead of at
        # their original spread positions, so disp32 needs recomputing.
        # We patch the LEDATA bytes in-place (no FIXUP emit — both src and
        # target are in the same .obj segment, so a literal disp32 is the
        # right encoding). Bin-time disp32 zero-out (CP-4) only applies to
        # FIXUP positions; cross-range JMP disp32 must remain literal.
        cross_range_disp32_patches = {}  # code_seg_off -> new_disp32
        fixup_offsets = {seg_off for (seg_off, _, _) in fn_code_fixups}
        if len(layout["ranges"]) > 1:
            for r in layout["ranges"]:
                r_lin_start = hex_int(r["linear_start"])
                r_lin_end_excl = hex_int(r["linear_end_excl"])
                r_size = r["size"]
                r_code_off = hex_int(r["ail_code_off"])
                range_bytes = self.code_bin[r_code_off : r_code_off + r_size]
                base_off = next(b for (mn, mx_excl, b) in range_starts
                                 if mn == r_lin_start)
                i = 0
                while i <= r_size - 5:
                    opcode = range_bytes[i]
                    if opcode in (0xE8, 0xE9):
                        disp32 = int.from_bytes(
                            range_bytes[i+1:i+5], "little", signed=True)
                        inst_addr = r_lin_start + i
                        target_addr = inst_addr + 5 + disp32
                        tgt_code_off = linear_to_code_off(target_addr)
                        if (tgt_code_off is not None
                                and not (r_lin_start <= target_addr < r_lin_end_excl)):
                            inst_code_off = base_off + i
                            disp32_seg_off = inst_code_off + 1
                            if disp32_seg_off in fixup_offsets:
                                raise SystemExit(
                                    f"FAIL: cross-range disp32 at code_off "
                                    f"0x{disp32_seg_off:x} in {fn_name} "
                                    f"collides with FIXUP position"
                                )
                            new_disp32 = tgt_code_off - (inst_code_off + 5)
                            cross_range_disp32_patches[disp32_seg_off] = new_disp32
                            i += 5
                            continue
                    i += 1

        # --- Emit AIL_CODE LEDATA32 + FIXUPP32 per chunk (max CHUNK_SIZE bytes
        # per LEDATA32; data_record_offset is a 10-bit field max 0x3FF) ---
        CHUNK_SIZE = 1024
        for r in layout["ranges"]:
            r_lin_start = hex_int(r["linear_start"])
            r_size = r["size"]
            r_code_off = hex_int(r["ail_code_off"])
            range_bytes = self.code_bin[r_code_off : r_code_off + r_size]
            base_off = next(b for (mn, mx_excl, b) in range_starts
                             if mn == r_lin_start)
            for chunk_start in range(0, r_size, CHUNK_SIZE):
                chunk_end = min(chunk_start + CHUNK_SIZE, r_size)
                chunk_size = chunk_end - chunk_start
                # bytearray copy so we can zero out the disp32/imm32 bytes
                # at every fixup site (CP-4 fix). wlink resolves a FIXUPP32
                # record by computing (target + addend [- src - 4 if M=0]),
                # where addend = the existing 4 bytes in LEDATA at the fixup
                # location. If we leave the binary-time disp32 / imm32 in the
                # LEDATA, the resolved value becomes (post-link target) +
                # (binary-time disp32) — double-counted, jumps wild.
                chunk_bytes = bytearray(range_bytes[chunk_start:chunk_end])
                chunk_seg_off = base_off + chunk_start

                # Apply cross-range disp32 patches (CP-5 body-fragmented fix).
                for patch_seg_off, new_disp32 in cross_range_disp32_patches.items():
                    if chunk_seg_off <= patch_seg_off < chunk_seg_off + chunk_size:
                        local_off = patch_seg_off - chunk_seg_off
                        chunk_bytes[local_off:local_off + 4] = (
                            new_disp32 & 0xFFFFFFFF).to_bytes(4, "little")

                chunk_subs = []
                for (seg_off, ext_name, self_rel) in fn_code_fixups:
                    if chunk_seg_off <= seg_off < chunk_seg_off + chunk_size:
                        local_off = seg_off - chunk_seg_off
                        chunk_bytes[local_off:local_off + 4] = b"\x00\x00\x00\x00"
                        ext_idx = mod.add_extdef(ext_name)
                        sub = fixupp_subrecord(
                            self_relative=self_rel, location=9,
                            data_record_offset=local_off,
                            frame_method=1, frame_index=flat_grp_idx,
                            target_method=6, target_index=ext_idx,
                        )
                        chunk_subs.append(sub)
                mod.add_ledata(seg_idx=code_seg_idx, offset=chunk_seg_off,
                               data=bytes(chunk_bytes), fixupp_subs=chunk_subs)

        return mod.build(), {
            "kind": "fn",
            "fn_name": fn_name,
            "code_size": code_size,
            "data_size": 0,
            "bss_size": 0,
            "rel32_fixups": len(self.synth_by_parent.get(fn_name, [])),
            "extdefs": len(mod.extdefs),
            "pubdefs": len(mod.pubdefs),
        }

    # -- per-data-item .obj emit ---------------------------------------------
    def emit_data_item_obj(self, d: dict) -> tuple[bytes, dict, str]:
        """Emit one .obj for a single AIL data item.

        Returns (obj_bytes, stats_dict, obj_filename).
        """
        d_addr_str = d["addr"]
        d_addr = hex_int(d_addr_str)
        d_size = d["size"]
        d_name = d["name"]

        padding = 0

        sized_children = [
            (child_off, child_name, child_size)
            for (child_off, child_name, child_size) in
                self.subsumed_by_parent.get(d_addr_str, [])
            if child_size > 0
        ]
        tail_extension = 0
        for (child_off, _, child_size) in sized_children:
            tail_extension = max(tail_extension, child_off + child_size)
        if tail_extension > d_size:
            seg_length = tail_extension
        else:
            seg_length = d_size

        # 8.3 obj name: ail_data_<addr>_<name>.obj. Trim name if too long;
        # the THEADR record (which carries the long name) is what wlink uses
        # for symbol resolution, not the filename.
        obj_name = f"ail_data_{d_addr_str.lstrip('0').lower() or '0'}_{d_name}.obj"

        mod = OmfModule(module_name=obj_name)
        in_code = self.in_code_segment(d)
        data_idx = mod.add_segment(*(("_TEXT", "CODE") if in_code else ("_DATA", "DATA")),
                                   length=seg_length)
        # GRPDEFs for Watcom flat-memory FIXUP frame anchoring (DGROUP +
        # empty FLAT; FIXUP records reference FLAT for absolute-mode fixups).
        mod.add_group("DGROUP", [] if in_code else [data_idx])
        flat_grp_idx = mod.add_group("FLAT", [])

        # PUBDEF: data symbol at offset = padding (after the pad region).
        mod.add_pubdef(seg_idx=data_idx, name=d_name, offset=padding)
        for (alt_off, alt_label) in sorted(
                self.alt_data_per_item.get(d_addr_str, set())):
            mod.add_pubdef(seg_idx=data_idx, name=alt_label,
                           offset=padding + alt_off)
        # PUBDEFs for child items subsumed under this parent: size-0 mid-data
        # alt-labels (ail_mix_pitch_int @ pitch_low + 4) AND sized
        # merges (saved_caller_ss tail-attached to the private stack gap).
        for (child_off, child_name, _csize) in sorted(
                self.subsumed_by_parent.get(d_addr_str, [])):
            mod.add_pubdef(seg_idx=data_idx, name=child_name,
                           offset=padding + child_off)

        # LEDATA emit order: padding chunk(s) first (if any), then data.
        # OMF requires LEDATAs in ascending offset order within a segment.
        CHUNK_SIZE = 1024
        # Padding LEDATA(s)
        if padding > 0:
            pos = 0
            while pos < padding:
                take = min(CHUNK_SIZE, padding - pos)
                mod.add_ledata(seg_idx=data_idx, offset=pos,
                               data=b"\x00" * take, fixupp_subs=[])
                pos += take

        # Data LEDATA(s)
        is_bss = d_addr_str in self.bss_layout_by_addr
        if is_bss:
            # BSS items: zero-init bytes (CP-4 coalesce — emit as DATA class
            # so dos4gw doesn't page-commit-chain on own BSS selector).
            # BSS items: write zeros up to tail_extension (covers any
            # MERGE_GROUPS merged children appended after parent body).
            zero_total = max(d_size, tail_extension)
            if zero_total > 0:
                pos = 0
                while pos < zero_total:
                    take = min(CHUNK_SIZE, zero_total - pos)
                    mod.add_ledata(seg_idx=data_idx, offset=padding + pos,
                                   data=b"\x00" * take, fixupp_subs=[])
                    pos += take
            extdef_count = 0
            fixup_count = 0
        else:
            d_layout = self.data_layout_by_addr.get(d_addr_str)
            if d_layout is None:
                if d_size == 0:
                    # Symbol-only label (no bytes). PUBDEF emitted above; no
                    # LEDATA needed. Skip data emit.
                    return mod.build(), {
                        "kind": "data_item",
                        "data_name": d_name,
                        "data_size": 0,
                        "padding": padding,
                        "seg_length": seg_length,
                        "extdefs": 0,
                        "pubdefs": len(mod.pubdefs),
                        "fixups": 0,
                    }, obj_name
                raise SystemExit(
                    f"FAIL: data item {d_name} @ {d_addr_str} size={d_size}"
                    f" not in data_layout or bss_layout"
                )
            d_file_off = hex_int(d_layout["ail_data_off"])
            d_bytes = bytearray(self.data_bin[d_file_off : d_file_off + d_size])

            # Collect LE FIXUPs whose src ∈ this item.
            item_fixups = []  # list of (drec_off_within_item, ext_name)
            for sa_int, rec in self.le_by_src.items():
                if d_addr <= sa_int < d_addr + d_size:
                    tgt_addr = hex_int(rec["target_addr"])
                    kind, ext_name = self.resolve_le_target(tgt_addr)
                    if ext_name is None:
                        raise SystemExit(
                            f"FAIL: LE FIXUP src=0x{sa_int:x} in data "
                            f"{d_name} target=0x{tgt_addr:x} unresolved"
                        )
                    drec_off = sa_int - d_addr
                    d_bytes[drec_off:drec_off + 4] = b"\x00\x00\x00\x00"
                    item_fixups.append((drec_off, ext_name))

            # Split data into CHUNK_SIZE chunks. Fixups within each chunk
            # use data_record_offset (10-bit field, max 0x3FF) relative to
            # chunk start.
            pos = 0
            while pos < d_size:
                take = min(CHUNK_SIZE, d_size - pos)
                chunk_bytes = bytes(d_bytes[pos : pos + take])
                chunk_subs = []
                for fixup_off, ext_name in item_fixups:
                    if pos <= fixup_off < pos + take:
                        ext_idx = mod.add_extdef(ext_name)
                        sub = fixupp_subrecord(
                            self_relative=False, location=9,
                            data_record_offset=fixup_off - pos,
                            frame_method=1, frame_index=flat_grp_idx,
                            target_method=6, target_index=ext_idx,
                        )
                        chunk_subs.append(sub)
                mod.add_ledata(seg_idx=data_idx, offset=padding + pos,
                               data=chunk_bytes, fixupp_subs=chunk_subs)
                pos += take
            # Zero-fill tail extension if any MERGE_GROUPS merged children
            # extend past d_size.
            if tail_extension > d_size:
                tail_pos = d_size
                while tail_pos < tail_extension:
                    take = min(CHUNK_SIZE, tail_extension - tail_pos)
                    mod.add_ledata(seg_idx=data_idx, offset=padding + tail_pos,
                                   data=b"\x00" * take, fixupp_subs=[])
                    tail_pos += take
            extdef_count = len(mod.extdefs)
            fixup_count = len(item_fixups)

        return mod.build(), {
            "kind": "data_item",
            "data_name": d_name,
            "data_size": d_size,
            "padding": padding,
            "seg_length": seg_length,
            "extdefs": extdef_count,
            "pubdefs": len(mod.pubdefs),
            "fixups": fixup_count,
        }, obj_name

    # -- consolidated code emit ------------------------------------------------
    def _code_blocks(self) -> list:
        """[(linear start, bytes)] of everything the library has in the original's code
        object, each body range of a function and each data item, in the original's
        order."""
        blocks = []
        for fn in self.inv["functions"]:
            for r in self.fn_layout_by_name[fn["name"]]["ranges"]:
                off = hex_int(r["ail_code_off"])
                blocks.append((hex_int(r["linear_start"]), self.code_bin[off:off + r["size"]]))
        for d in self.inv["data_items"]:
            if self.in_code_segment(d) and d["addr"] not in self.subsumed_children:
                off = hex_int(self.data_layout_by_addr[d["addr"]]["ail_data_off"])
                blocks.append((hex_int(d["addr"]), self.data_bin[off:off + d["size"]]))
        return sorted(blocks)

    def emit_ail_code_consolidated(self) -> tuple[bytes, dict]:
        """Emit a single .obj with one _TEXT CODE segment: every AIL function and every AIL
        data item that lies in the original's code object.

        A rel32 (E8/E9/0F8x) whose target is in the segment gets its literal disp32: it is
        self-relative, so no FIXUPP is needed. A rel32 to another module (AIL->CRT,
        AIL->source pool) and every LE FIXUP of the original get EXTDEF + FIXUPP32.
        """
        # 1. Lay the blocks out; an original address inside a block -> its segment offset
        starts, seg_offs, seg_ends, image = [], [], [], bytearray()
        for start, body in self._code_blocks():
            image += b"\x00" * ((start - len(image)) % CODE_ALIGN)
            starts.append(start)
            seg_offs.append(len(image))
            image += body
            seg_ends.append(len(image))
        placed = list(zip(starts, seg_offs, seg_ends))

        def to_seg(addr: int, end_inclusive: bool = False):
            k = bisect.bisect_right(placed, (addr, len(image) + 1, 0)) - 1
            if k >= 0:
                start, off, end = placed[k]
                if off + addr - start < end or (end_inclusive and off + addr - start == end):
                    return off + addr - start
            return None

        # 2. rel32 sites. The cross-function ones carry a manual verdict; of the ones inside a
        #    function only those between two of its body ranges change their disp32.
        fixups = {}             # segment offset -> (external name, self-relative)
        literals = {}           # segment offset -> disp32
        for s in self.synth:
            site = to_seg(hex_int(s["inst_addr"]) + s["disp32_offset_in_inst"])
            if site is None:
                raise SystemExit(f"FAIL: consolidated rel32 {s['inst_addr']} not in any block")
            target = to_seg(hex_int(s["target_addr"]))
            if target is not None:
                literals[site] = target - (site + 4)
            elif s["extdef_target"]:
                fixups[site] = (s["extdef_target"], True)
            else:
                raise SystemExit(f"FAIL: consolidated rel32 {s['inst_addr']} no extdef_target")
        intra_resolved = len(literals)
        judged = {s["inst_addr"] for s in self.synth}
        for s in self.rel32_sites:
            if s["inst_addr"] in judged:
                continue
            target = hex_int(s["target_addr"])
            if not any(lo <= target <= hi and name == s["parent_fn"]
                       for lo, hi, name in self.fn_ranges):
                raise SystemExit(f"FAIL: rel32 {s['inst_addr']} leaves {s['parent_fn']} "
                                 f"without a verdict")
            site = to_seg(hex_int(s["inst_addr"]) + s["disp32_offset_in_inst"])
            literals[site] = to_seg(target) - (site + 4)

        # 3. LE FIXUPs of the original with their source in a block
        for sa_int, rec in self.le_by_src.items():
            site = to_seg(sa_int)
            if site is None:
                continue
            tgt = hex_int(rec["target_addr"])
            _, ext_name = self.resolve_le_target(tgt)
            if ext_name is None:
                raise SystemExit(f"FAIL: consolidated LE FIXUP src=0x{sa_int:x} "
                                 f"target=0x{tgt:x} unresolved")
            if site in fixups or site in literals:
                raise SystemExit(f"FAIL: two fixups at 0x{sa_int:x}")
            fixups[site] = (ext_name, False)

        for site, disp in literals.items():
            image[site:site + 4] = (disp & 0xFFFFFFFF).to_bytes(4, "little")
        for site in fixups:
            image[site:site + 4] = b"\x00\x00\x00\x00"      # R-3: wlink adds what is stored

        # 4. Module, segment, public symbols
        mod = OmfModule(module_name="ail_code.obj")
        code_seg_idx = mod.add_segment("_TEXT", "CODE", length=len(image), para_align=True)
        mod.add_group("DGROUP", [])
        flat_grp_idx = mod.add_group("FLAT", [])
        for fn in sorted(self.inv["functions"], key=lambda f: hex_int(f["entry"])):
            mod.add_pubdef(seg_idx=code_seg_idx, name=fn["name"],
                           offset=to_seg(hex_int(fn["entry"])))
        for fn_name, alts in sorted(self.alts_per_fn.items()):
            ranges = self.fn_layout_by_name[fn_name]["ranges"]
            if len(ranges) > 1:
                raise SystemExit(f"FAIL: {fn_name} has several body ranges and labels inside "
                                 f"them: a label does not say which range it counts from")
            for (intra_off, label) in sorted(alts):
                mod.add_pubdef(seg_idx=code_seg_idx, name=label,
                               offset=to_seg(hex_int(ranges[0]["linear_start"]) + intra_off))
        data_items = 0
        for d in self.inv["data_items"]:
            if not self.in_code_segment(d):
                continue
            data_items += 1
            d_addr = hex_int(d["addr"])
            mod.add_pubdef(seg_idx=code_seg_idx, name=d["name"], offset=to_seg(d_addr))
            for (alt_off, alt_label) in sorted(self.alt_data_per_item.get(d["addr"], set())):
                mod.add_pubdef(seg_idx=code_seg_idx, name=alt_label,
                               offset=to_seg(d_addr + alt_off, end_inclusive=True))

        # 5. LEDATA + FIXUPP; a record never ends inside a fixup's 4 bytes
        CHUNK_SIZE = 1024
        sites = sorted(fixups)
        pos = 0
        while pos < len(image):
            end = min(pos + CHUNK_SIZE, len(image))
            k = bisect.bisect_left(sites, end) - 1
            if k >= 0 and sites[k] + 4 > end:
                end = sites[k]
            subs = []
            for site in sites[bisect.bisect_left(sites, pos):bisect.bisect_left(sites, end)]:
                ext_name, self_rel = fixups[site]
                subs.append(fixupp_subrecord(
                    self_relative=self_rel, location=9, data_record_offset=site - pos,
                    frame_method=1, frame_index=flat_grp_idx,
                    target_method=6, target_index=mod.add_extdef(ext_name)))
            mod.add_ledata(seg_idx=code_seg_idx, offset=pos, data=bytes(image[pos:end]),
                           fixupp_subs=subs)
            pos = end

        return mod.build(), {
            "kind": "consolidated_code",
            "total_code_size": len(image),
            "fn_count": len(self.inv["functions"]),
            "data_count": data_items,
            "intra_ail_resolved": intra_resolved,
            "extern_fixups": len(fixups),
            "extdefs": len(mod.extdefs),
            "pubdefs": len(mod.pubdefs),
        }

    # -- consolidated data emit ------------------------------------------------
    def emit_ail_data_consolidated(self) -> tuple[bytes, dict]:
        """Emit a single .obj containing the AIL data items outside the original's code
        object in one _DATA segment.  Items are sorted by vendor address (ascending) and packed
        tightly (non-AIL gaps removed).  ISR stack padding is inserted
        before data_ail_isr_saved_caller_ss.

        Vendor-adjacent AIL items remain adjacent in the compact layout,
        so MERGE_GROUPS is automatically satisfied.
        """
        # 1. Sort data items by vendor addr, excluding subsumed children
        sorted_items = sorted(
            [d for d in self.inv["data_items"]
             if d["addr"] not in self.subsumed_children
             and not self.in_code_segment(d)],
            key=lambda d: hex_int(d["addr"]))

        # 2. Compute compact offsets (no explicit padding — ISR stack gap
        #    is now a proper data item in the inventory)
        item_compact_off = {}  # d_addr_str → offset in compact segment
        cum = 0
        for d in sorted_items:
            d_addr = d["addr"]
            item_compact_off[d_addr] = cum
            effective_size = d["size"]
            for (child_off, _, child_size) in \
                    self.subsumed_by_parent.get(d_addr, []):
                if child_size > 0:
                    effective_size = max(effective_size,
                                        child_off + child_size)
            cum += effective_size
        total_data_size = cum

        # 3. Build OmfModule
        mod = OmfModule(module_name="ail_data.obj")
        data_seg_idx = mod.add_segment("_DATA", "DATA",
                                        length=total_data_size)
        mod.add_group("DGROUP", [data_seg_idx])
        flat_grp_idx = mod.add_group("FLAT", [])

        # 4. PUBDEFs for all items + subsumed children + mid-data alt labels
        for d in sorted_items:
            d_addr_str = d["addr"]
            compact = item_compact_off[d_addr_str]
            mod.add_pubdef(seg_idx=data_seg_idx, name=d["name"],
                           offset=compact)
            # Subsumed children (size-0 labels + MERGE_GROUPS merges)
            for (child_off, child_name, _) in sorted(
                    self.subsumed_by_parent.get(d_addr_str, [])):
                mod.add_pubdef(seg_idx=data_seg_idx, name=child_name,
                               offset=compact + child_off)
            # Mid-data alt-offset labels
            for (alt_off, alt_label) in sorted(
                    self.alt_data_per_item.get(d_addr_str, set())):
                mod.add_pubdef(seg_idx=data_seg_idx, name=alt_label,
                               offset=compact + alt_off)

        # 5. Emit LEDATA + FIXUPP per item
        CHUNK_SIZE = 1024
        total_fixups = 0
        for d in sorted_items:
            d_addr_str = d["addr"]
            d_addr = hex_int(d_addr_str)
            d_size = d["size"]
            d_name = d["name"]
            compact = item_compact_off[d_addr_str]

            # Effective size (including MERGE_GROUPS tail extension)
            effective_size = d_size
            for (child_off, _, child_size) in \
                    self.subsumed_by_parent.get(d_addr_str, []):
                if child_size > 0:
                    effective_size = max(effective_size,
                                        child_off + child_size)

            if d_size == 0:
                continue  # symbol-only label, PUBDEF emitted above

            # Determine if BSS or file-backed
            is_bss = d_addr_str in self.bss_layout_by_addr
            if is_bss:
                pos = 0
                while pos < effective_size:
                    take = min(CHUNK_SIZE, effective_size - pos)
                    mod.add_ledata(seg_idx=data_seg_idx,
                                   offset=compact + pos,
                                   data=b"\x00" * take, fixupp_subs=[])
                    pos += take
            else:
                d_layout = self.data_layout_by_addr.get(d_addr_str)
                if d_layout is None:
                    raise SystemExit(
                        f"FAIL: consolidated data {d_name} @ {d_addr_str} "
                        f"not in layout")
                d_file_off = hex_int(d_layout["ail_data_off"])
                d_bytes = bytearray(
                    self.data_bin[d_file_off:d_file_off + d_size])

                # LE FIXUPs within this item
                item_fixups = []
                for sa_int, rec in self.le_by_src.items():
                    if d_addr <= sa_int < d_addr + d_size:
                        tgt = hex_int(rec["target_addr"])
                        kind, ext_name = self.resolve_le_target(tgt)
                        if ext_name is None:
                            raise SystemExit(
                                f"FAIL: consolidated data LE FIXUP "
                                f"src=0x{sa_int:x} in {d_name} "
                                f"target=0x{tgt:x} unresolved")
                        drec_off = sa_int - d_addr
                        d_bytes[drec_off:drec_off+4] = b"\x00\x00\x00\x00"
                        item_fixups.append((drec_off, ext_name))
                        total_fixups += 1

                # Emit data bytes in chunks
                pos = 0
                while pos < d_size:
                    take = min(CHUNK_SIZE, d_size - pos)
                    chunk = bytes(d_bytes[pos:pos + take])
                    chunk_subs = []
                    for (fix_off, ext_name) in item_fixups:
                        if pos <= fix_off < pos + take:
                            ext_idx = mod.add_extdef(ext_name)
                            sub = fixupp_subrecord(
                                self_relative=False, location=9,
                                data_record_offset=fix_off - pos,
                                frame_method=1,
                                frame_index=flat_grp_idx,
                                target_method=6,
                                target_index=ext_idx,
                            )
                            chunk_subs.append(sub)
                    mod.add_ledata(seg_idx=data_seg_idx,
                                   offset=compact + pos,
                                   data=chunk, fixupp_subs=chunk_subs)
                    pos += take

                # Zero-fill tail extension for MERGE_GROUPS merges
                if effective_size > d_size:
                    tail_pos = d_size
                    while tail_pos < effective_size:
                        take = min(CHUNK_SIZE, effective_size - tail_pos)
                        mod.add_ledata(seg_idx=data_seg_idx,
                                       offset=compact + tail_pos,
                                       data=b"\x00" * take, fixupp_subs=[])
                        tail_pos += take

        return mod.build(), {
            "kind": "consolidated_data",
            "total_data_size": total_data_size,
            "item_count": len(sorted_items),
            "padded_items": [],
            "fixups": total_fixups,
            "extdefs": len(mod.extdefs),
            "pubdefs": len(mod.pubdefs),
        }


# ============================================================================
def main():
    import argparse
    ap = argparse.ArgumentParser(
        description="Emit OMF .obj for AIL extraction pipeline")
    ap.add_argument("--mode", choices=["per-item", "consolidated"],
                    default="per-item",
                    help="per-item (default): one .obj per fn/data. "
                         "consolidated: single ail_code.obj + ail_data.obj")
    args = ap.parse_args()

    OBJ_DIR.mkdir(parents=True, exist_ok=True)
    # Clean stale objs from any previous mode
    for stale_pat in ("ail_*.obj", "fd2common_*.obj"):  # every object this directory may hold
        for stale in OBJ_DIR.glob(stale_pat):
            stale.unlink()

    builder = BinToOmfBuilder()

    if args.mode == "consolidated":
        print("=== CONSOLIDATED mode ===\n")
        # 1. ail_code.obj — every AIL fn and the code object's data items
        print("Emitting ail_code.obj ...")
        code_bytes, code_stats = builder.emit_ail_code_consolidated()
        (OBJ_DIR / "ail_code.obj").write_bytes(code_bytes)
        print(f"  code: {code_stats['total_code_size']} bytes, "
              f"{code_stats['fn_count']} fns, "
              f"{code_stats['data_count']} data items, "
              f"{code_stats['intra_ail_resolved']} intra-AIL resolved, "
              f"{code_stats['extern_fixups']} extern fixups, "
              f"{code_stats['extdefs']} extdefs, "
              f"{code_stats['pubdefs']} pubdefs")

        # 2. ail_data.obj — the other data items
        print("Emitting ail_data.obj ...")
        data_bytes, data_stats = builder.emit_ail_data_consolidated()
        (OBJ_DIR / "ail_data.obj").write_bytes(data_bytes)
        print(f"  data: {data_stats['total_data_size']} bytes, "
              f"{data_stats['item_count']} items, "
              f"{data_stats['fixups']} fixups, "
              f"{data_stats['extdefs']} extdefs, "
              f"{data_stats['pubdefs']} pubdefs")
        if data_stats["padded_items"]:
            for name, pad in data_stats["padded_items"]:
                print(f"  ISR stack pad: {name} = {pad} bytes")

        print(f"\n=== consolidated summary ===")
        print(f"  ail_code.obj: {len(code_bytes)} bytes")
        print(f"  ail_data.obj: {len(data_bytes)} bytes")

    else:
        # Per-item mode (original)
        print("=== PER-ITEM mode ===\n")
        stats_summary = {
            "fn_obj": 0, "data_item_obj": 0,
            "total_extdefs": 0, "total_pubdefs": 0, "total_fixups": 0,
            "total_bytes": 0, "total_padding": 0,
        }
        grouping = json.loads(GROUPING.read_text(encoding="utf-8"))     # split_to_objs.py
        N = (len(grouping["fn_objs"])
             + len(builder.inv["data_items"]))
        i = 0
        for fn_obj in grouping["fn_objs"]:
            i += 1
            out_bytes, stats = builder.emit_fn_obj(fn_obj)
            out_path = OBJ_DIR / fn_obj["obj_name"]
            out_path.write_bytes(out_bytes)
            stats_summary["fn_obj"] += 1
            stats_summary["total_extdefs"] += stats["extdefs"]
            stats_summary["total_pubdefs"] += stats["pubdefs"]
            stats_summary["total_fixups"] += stats["rel32_fixups"]
            stats_summary["total_bytes"] += len(out_bytes)
            if i % 50 == 0 or i == N:
                print(f"  [{i}/{N}] emit {out_path.name}")
        padded_items = []
        subsumed = []
        for d in builder.inv["data_items"]:
            if d["addr"] in builder.subsumed_children:
                subsumed.append(d["name"])
                continue
            i += 1
            out_bytes, stats, obj_name = builder.emit_data_item_obj(d)
            out_path = OBJ_DIR / obj_name
            out_path.write_bytes(out_bytes)
            stats_summary["data_item_obj"] += 1
            stats_summary["total_extdefs"] += stats["extdefs"]
            stats_summary["total_pubdefs"] += stats["pubdefs"]
            stats_summary["total_fixups"] += stats["fixups"]
            stats_summary["total_bytes"] += len(out_bytes)
            stats_summary["total_padding"] += stats["padding"]
            if stats["padding"] > 0:
                padded_items.append((stats["data_name"], stats["padding"]))
            if i % 50 == 0 or i == N:
                print(f"  [{i}/{N}] emit {out_path.name}")
        if padded_items:
            print(f"\n=== ISR stack-padded items ({len(padded_items)}) ===")
            for name, pad in padded_items:
                print(f"  {name}: {pad} bytes")
        if subsumed:
            print(f"\n=== Subsumed items ({len(subsumed)}) ===")
            for name in subsumed:
                print(f"  {name}: PUBDEF inside parent .obj")
        print()
        print("=== emit summary ===")
        for k, v in stats_summary.items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

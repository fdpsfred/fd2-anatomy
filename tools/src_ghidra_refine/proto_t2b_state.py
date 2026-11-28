#!/usr/bin/env python3
"""proto_t2b_state.py -- PROTOTYPE (src-ghidra-refine 11): town-to-battle symmetric differential.

Both FD2.EXEs (original, rebuild) ran the same proto_keyinj_run.py --stream schedule from a
town save. This decodes every snapshot of both runs and compares them at the schedule's rest
checkpoints (snapshots grouped by keys read, kept only where the next key waits >= rest-min
ticks), field by field:

  scalars  chapter, turn, play-active flag, end code, RNG seed (proto_wgd_sym.SCALARS) and
           the town state the town-slot load writes (fd2_load_state_from_selected_slot):
           menu party count, gold, terrain-HUD / speed / BGM / SFX flags; plus the battle
           party count
  blocks   the heap blocks of tools/fd2_diff/extract_state.heap_blocks (ROSTER, RUNCHAR,
           TILEEVT, CONSUMED, TILEMAP), reached through the same pointer globals; TILEEVT
           only up to the chapter's resource length in FDFIELD.DAT (bytes past it belong to
           the next heap block). Differences are listed per field, never filtered: whether a
           differing block is unwritten memory is for the judge to decide

Scalar widths come from each symbol's declaration in src/include/. Original:
the declared vaddrs on the located DGROUP, seed from FD2.LE object3 (proto_wgd_orig). Rebuild:
its wlink map offsets on its own DGROUP (proto_wgd_sym.dgroup_base). A group whose state
moves inside one side is reported, not judged.

Usage:
  python tools/src_ghidra_refine/proto_t2b_state.py --orig TAG --rebuild TAG \
      --sched workspace/src_ghidra_refine/t2b/ch01.sched \
      --exe workspace/src_ghidra_refine/t2b/rb_FD2.EXE --map workspace/src_ghidra_refine/t2b/rb_FD2.MAP
"""
import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_wgd_sym as sym          # noqa: E402
import proto_wgd_orig as wo          # noqa: E402
import proto_keyinj_run as kr        # noqa: E402
import extract_state as es           # noqa: E402  (path set by proto_wgd_orig)
from expect import LEImage           # noqa: E402

TOWN = ["data_fd2_shared_menu_party_member_count", "data_fd2_shared_party_total_gold",
        "data_fd2_ui_terrain_hud_user_enabled", "data_fd2_ui_game_speed_flag",
        "data_fd2_audio_bgm_enabled_flag", "data_fd2_audio_sfx_enabled_flag",
        "data_fd2_battle_runtime_char_count"]
WIDTH = {"uint8": 1, "int8": 1, "uint16": 2, "int16": 2, "uint32": 4, "int32": 4}
GLOBALS_TEXT = es.header_text()


def decl(name, pointer=False):
    """(width, vaddr) from the symbol's extern declaration in src/include/; a pointer read
    (pointer=True) takes any declared type and is 4 bytes wide."""
    m = re.search(r"^extern\s+([\w ]+?)\s*(\*?)\s*%s\s*;\s*/\*\s*(0x[0-9A-Fa-f]+)" % name,
                  GLOBALS_TEXT, re.M)
    if not m:
        raise SystemExit("no declaration for %s" % name)
    if pointer:
        return 4, int(m.group(3), 16)
    if m.group(2) or m.group(1) not in WIDTH:
        raise SystemExit("no scalar declaration for %s" % name)
    return WIDTH[m.group(1)], int(m.group(3), 16)


FDFIELD = shared_cache.game_dir() / "FDFIELD.DAT"
FDFIELD_BYTES = FDFIELD.read_bytes()


def tile_event_len(chapter):
    """Allocated length of the tile-event block: fd2_load_dat_resource mallocs exactly the
    resource size of FDFIELD.DAT entry chapter*3 + 1 (fd2_load_chapter_battle_data), read
    from the entry's start/end offsets at index*4 + 6 of the real file."""
    i = chapter * 3 + 1
    a, b = struct.unpack_from("<II", FDFIELD_BYTES, i * 4 + 6)
    return b - a


def blocks(ptr, block, chapter):
    """extract_state.heap_blocks, with the pointer reader supplied by the side; the
    tile-event block is cut at its allocated length, not the save format's 0x8A3."""
    count = ptr(es.PTR_GLOBALS["COUNT"])
    tmap = ptr(es.PTR_GLOBALS["TILEMAP"])
    map_len = 0
    if tmap:
        m = block(tmap, 4)
        map_len = 4 + m[0] * m[2] * 4 if len(m) == 4 else 0
    return {"ROSTER": block(ptr(es.PTR_GLOBALS["ROSTER"]), 0xA00),
            "RUNCHAR": block(ptr(es.PTR_GLOBALS["RUNCHAR"]), count * es.RUNTIME_CHAR_SIZE),
            "TILEEVT": block(ptr(es.PTR_GLOBALS["TILEEVT"]), tile_event_len(chapter)),
            "CONSUMED": block(ptr(es.PTR_GLOBALS["CONSUMED"]), 0x20),
            "TILEMAP": block(tmap, map_len)}


def reader_orig(le):
    def read(path):
        st = wo.read_snapshot(path, le)
        mem = zipfile.ZipFile(path).read("Memory")
        db = es.find_dgroup_base(mem)
        hdr = db & 0xFFF

        def val(name, pointer=False):
            w, va = decl(name, pointer)
            return int.from_bytes(mem[db + va:db + va + w], "little")
        out = {k: st[k] for k in ("chapter", "turn", "active", "end", "seed")}
        out.update({n: val(n) for n in TOWN})
        out.update(blocks(lambda n: val(n, n != es.PTR_GLOBALS["COUNT"]),
                          lambda p, n: bytes(mem[hdr + p:hdr + p + n]) if p and n else b"",
                          out["chapter"]))
        return out
    return read


def reader_rebuild(syms, rle, ro):
    def read(path):
        mem = zipfile.ZipFile(path).read("Memory")
        db = sym.dgroup_base(mem, rle, ro)
        hdr = db & 0xFFF

        def val(name, pointer=False):
            w = decl(name, pointer)[0]
            return int.from_bytes(mem[db + syms[name]:db + syms[name] + w], "little")
        out = {k: int.from_bytes(mem[db + syms[s]:db + syms[s] + n], "little")
               for k, (s, n) in sym.SCALARS.items()}
        out.update({n: val(n) for n in TOWN})
        out.update(blocks(lambda n: val(n, n != es.PTR_GLOBALS["COUNT"]),
                          lambda p, n: bytes(mem[hdr + p:hdr + p + n]) if p and n else b"",
                          out["chapter"]))
        return out
    return read


def collect(tag, read):
    tl = json.loads((sym.STALL / tag / "timeline.json").read_text(encoding="utf-8"))
    groups = {}
    for ent in tl["snapshots"]:
        if "error" in ent:
            continue
        try:
            st = read(sym.STALL / tag / "snap" / ent["snap"])
        except (SystemExit, Exception) as e:
            print("  %s %s: %s" % (tag, ent["snap"], str(e)[:60]))
            continue
        groups.setdefault(ent["sent"], []).append(st)
    return groups


def frozen(st):
    return tuple(sorted(st.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--rebuild", required=True)
    ap.add_argument("--sched", required=True)
    ap.add_argument("--gap", type=int, default=9)
    ap.add_argument("--rest-min", type=int, default=100)
    ap.add_argument("--exe", required=True)
    ap.add_argument("--map", required=True)
    args = ap.parse_args()
    syms, ro = sym.read_map(args.map)
    go = collect(args.orig, reader_orig(LEImage(wo.LE)))
    gr = collect(args.rebuild, reader_rebuild(syms, LEImage(args.exe), ro))
    sc = kr.parse_sched(Path(args.sched).read_text(), args.gap)
    rest = [k for k in range(len(sc) + 1) if k == len(sc) or sc[k][0] >= args.rest_min]
    bad = 0
    for k in rest:
        if k not in go or k not in gr:
            print("read=%4d  MISSING (orig %d snaps, rebuild %d snaps)" % (
                k, len(go.get(k, [])), len(gr.get(k, []))))
            bad += 1
            continue
        so, sr = {frozen(x) for x in go[k]}, {frozen(x) for x in gr[k]}
        if len(so) > 1 or len(sr) > 1:
            print("read=%4d  moving (orig %d states / %d snaps, rebuild %d / %d)" % (
                k, len(so), len(go[k]), len(sr), len(gr[k])))
            continue
        a, b = go[k][0], gr[k][0]
        diff = [f for f in a if a[f] != b[f]]
        sizes = " ".join("%s=%d" % (f, len(a[f])) for f in ("ROSTER", "RUNCHAR", "TILEEVT",
                                                              "CONSUMED", "TILEMAP"))
        print("read=%4d  %d/%d snaps  ch %d turn %d act %d seed %04x gold %d party %d  [%s]  %s" % (
            k, len(go[k]), len(gr[k]), a["chapter"], a["turn"], a["active"], a["seed"],
            a["data_fd2_shared_party_total_gold"], a["data_fd2_shared_menu_party_member_count"],
            sizes, "MATCH" if not diff else "DIFF " + ",".join(diff)))
        bad += bool(diff)
    print("rest checkpoints: %d, not matching: %d" % (len(rest), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

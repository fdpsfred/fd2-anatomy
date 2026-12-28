#!/usr/bin/env python3
"""asm_align.py -- the instruction-by-instruction gate of the hand-assembly functions.

tools/fd2_build/build_fd2.py and tools/fd2_play/build_replay.py run it after linking, except the
builds listed in _index.md. The gate
proves that each function written in src/ as whole-body inline assembly executes the same
instruction sequence as the original, and that every layout difference the compiler causes is one
the judge recorded with its asm reason. It decides nothing by itself: which functions are asm
versions and which layout differences are acceptable are the judge's records (tests/asm_align/).

Sides
  original : fd2_game_files/FD2.LE. Function names, entries and bodies, and the label names used to
             symbolize addresses, are read at run time from the running Ghidra (HTTP of the MCP
             plugin, program FD2.LE). Ghidra's default / loader names are not symbols. A body is
             every address range Ghidra assigns to the function (OrigBodies.java): it may be several
             ranges, and the entry need not be the lowest address.
  rebuild  : the built EXE + its wlink map, linked with `option map` and `option statics` (static
             symbols, flagged s, are in the map like public ones). Function window = [map symbol,
             next code map symbol), cut at the end of its module's code segment: the map does
             not give that end, so it is the segment length in the module's object file
             (<map directory>/obj/, read by tools/compiler_id/omf.py) added to where a public
             symbol of the module puts the segment's start. Without the cut the last function of
             a module would own the padding and the unnamed code in front of the next module's
             first symbol, bytes that change with the layout of everything linked before them.
             A module whose object file is not there (a library member, a map moved away from
             its build) is not cut. Map segment N = LE object N, segment 0 = absolute symbols.
  Both     : the LE object table, page map and fixup table come from the file itself; the image is
             laid out at the objects' link bases with every internal fixup applied.

Byte rule (one instruction pair): capstone only cuts instruction boundaries and finds fields.
  - a field covered by an LE fixup must be exactly capstone's disp or imm field (else
    FIXUP-MISALIGNED) and is compared as "<symbol>+<off>";
  - a relative-branch field is masked; its targets are paired by the walk instead;
  - every other byte must be equal, except the reg,reg direction-bit pair (00-3B ALU ops, 88-8B
    MOV: opcode bit 1 flipped, ModRM mod=3, reg and r/m swapped: the 89/8B, 31/33 encodings).
  Comparing capstone's text instead would miss F2 / F3 / 2E / 3E prefixes that vanish from it.

Walk: both sides in lockstep from (original entry, rebuild entry). Jcc / LOOP / JECXZ: both
successors paired; JMP rel: its target (also into another function); CALL rel: fall-through only,
the targets must be the same named function, and a CALL of a function in the judge's no-return
list ends the path; indirect CALL: fall-through; RET, an indirect JMP, INT3, HLT, UD2
and a far JMP end the path. A tail call (a branch leaving the walked function's range on both
sides, to a function entry on either side) must reach the same named function; a branch back into
the range on either side is decided by the pairing alone. A pair already walked is not walked
again; an address of one side paired with two different addresses of the other is a sequence
difference. Sequence differences always fail. Layout differences never pass by themselves:
  tailmerge : an unconditional JMP on one side where the other side has a non-JMP instruction (the
              walk goes on at the JMP target with the other side's instruction);
  unreached : bytes of a side's function range (rebuild: map window, original: every range of the
              Ghidra body) that no walked instruction covers.
Each must match one row of the exception file; a row matching no difference is stale and fails.

No-return list (tests/asm_align/noreturn.tsv, the judge's): functions that never return to their
caller, each with the asm reason; every listed function must be in the map (and in the original
when a function is walked).

Function list (tests/asm_align/functions.tsv, the judge's): asm = walked against the original;
not_asm = a rebuild game function without a stack probe that is not an asm version (not walked).
Roll call, closed facts of the rebuild only: every game function (fd2_* and main in the code
object) whose entry is not a stack probe must be listed; every listed function must be in the map
and have no stack probe. Stack probe = PUSH imm, then CALL __CHK, following unconditional JMPs (the
compiler merges identical prologues: PUSH imm; JMP <other>+5 where the CALL __CHK is).

Usage
  python tools/asm_align/asm_align.py --exe EXE --map MAP [--functions F] [--records R]
                                      [--noreturn N] [--tag T] [--ghidra URL] [--program P]
  defaults: tests/asm_align/functions.tsv, flow_exceptions.tsv, noreturn.tsv; tag gate;
            http://127.0.0.1:8089; program FD2.LE
  exit 0 = PASS, 1 = FAIL, 2 = an input the gate cannot judge (no report is written)
  Report: workspace/asm_align/<tag>/gate.txt
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import capstone as cs
from capstone import x86 as cx

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "program_analysis" / "data_audit"))
import parse_le_fixup as P  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import wlink_map  # noqa: E402  (the reader of the map's symbol lines)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "compiler_id"))
import omf  # noqa: E402  (the reader of the build's object files)

WS = REPO / "workspace" / "asm_align"
FUNCTIONS = REPO / "tests" / "asm_align" / "functions.tsv"
RECORDS = REPO / "tests" / "asm_align" / "flow_exceptions.tsv"
NORETURN = REPO / "tests" / "asm_align" / "noreturn.tsv"
ORIG_LE = P.LE_FILE
GHIDRA = "http://127.0.0.1:8089"
ORIG_PROGRAM = "FD2.LE"
CHK = "__CHK"
BODIES_SCRIPT = HERE / "OrigBodies.java"
# Names Ghidra or its LE loader invent (not analyst names): never used as symbols.
AUTO_NAME = re.compile(r"^(LAB_|DAT_|FUN_|SUB_|PTR_|OFF_|UNK_|BYTE_|WORD_|DWORD_|QWORD_|s_|u_|"
                       r"switchD_|caseD_|fix_off32_)")
MAX_MERGE_CHAIN = 8

MD = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
MD.detail = True
SIZE = {1: "byte", 2: "word", 4: "dword", 6: "fword", 8: "qword", 10: "tbyte", 16: "xmmword"}


class GateError(Exception):
    """An input the gate cannot judge (rejected record file, unreadable map, Ghidra down)."""


# ---------------------------------------------------------------- LE images ---------------
class Image:
    """An LE file as loaded: objects at their link bases, internal fixups applied.
    fix = {fixup source address: target address}."""

    def __init__(self, path: Path):
        blob = Path(path).read_bytes()
        hdr = P.parse_le_header(blob)
        self.objs = P.parse_object_table(blob, hdr)
        le = hdr["new_hdr_off"]
        page = hdr["page_size"]
        last = struct.unpack_from("<I", blob, le + 0x2C)[0]     # LE: bytes on the last page
        pm = le + hdr["object_pagemap_off"]                       # 4-byte entries
        self.img = bytearray(max(o["base_addr"] + o["virt_size"] for o in self.objs))
        for o in self.objs:
            for k in range(o["pg_count"]):
                e = blob[pm + (o["pg_first"] - 1 + k) * 4:pm + (o["pg_first"] - 1 + k) * 4 + 4]
                if e[3] != 0:
                    raise GateError("%s: page flags %r (object %d page %d)"
                                    % (path, e, o["idx"], k))
                pno = (e[0] << 16) | (e[1] << 8) | e[2]
                src = hdr["data_pages_off"] + (pno - 1) * page
                dst = o["base_addr"] + k * page
                n = min(last if pno == hdr["num_pages"] else page,
                        o["base_addr"] + o["virt_size"] - dst)
                self.img[dst:dst + n] = blob[src:src + n]
        fx = P.parse_fixup_records(blob, hdr, self.objs)["source_addr_to_target"]
        self.fix = {}
        for s, r in fx.items():
            self.fix[int(s, 16)] = int(r["target_addr"], 16)
            struct.pack_into("<I", self.img, int(s, 16), int(r["target_addr"], 16))

    def obj_of(self, a: int):
        for o in self.objs:
            if o["base_addr"] <= a < o["base_addr"] + o["virt_size"]:
                return o
        return None


class Symbols:
    """addr -> name, nearest at or below inside one LE object. An address with several names uses
    the one the other side also has (prefer), else the alphabetically first."""

    def __init__(self, image: Image, names):
        self.image = image
        self.by_addr = {}
        for a, n in names:
            self.by_addr.setdefault(a, set()).add(n)
        self.sorted = sorted(self.by_addr)
        self.prefer = set()

    def all_names(self) -> set:
        return set().union(*self.by_addr.values()) if self.by_addr else set()

    def pick(self, a: int) -> str:
        v = self.by_addr[a]
        both = sorted(v & self.prefer)
        return both[0] if both else sorted(v)[0]

    def name(self, a: int):
        o = self.image.obj_of(a)
        if o is None:
            return None
        i = bisect.bisect_right(self.sorted, a) - 1
        if i < 0 or self.sorted[i] < o["base_addr"]:
            return None
        s = self.sorted[i]
        return self.pick(s) + ("" if s == a else "+%x" % (a - s))


class Side:
    """One side: image, symbols, {function: entry}, {function: (lo, hi)} (rebuild only)."""

    def __init__(self, img, syms, fns, win=None):
        self.img, self.syms, self.fns, self.win = img, syms, fns, win or {}
        self.entries = set(fns.values())


OBJ_MODULE = re.compile(r"^(?:.*[\\/])?([^\\/()]+\.obj)\(", re.I)


def module_code_end(objs: Path, module: str, code: list):
    """End address of the code segment of one module of the map, or None when it cannot be
    known: module is not an object file of the build (a library member) or the file is not in
    objs. code = [(address, name)] of the module's code symbols. Every public symbol of the
    object's code segment that the map also has must put the segment's start at one address."""
    m = OBJ_MODULE.match(module or "")
    if not m or not (objs / m.group(1)).is_file():
        return None
    try:
        o = omf.parse(objs / m.group(1))
    except omf.OmfError as e:
        raise GateError("object %s: %s" % (objs / m.group(1), e))
    at = {n: a for a, n in code}
    ends = {at[n] - off + o.segs[si].length
            for si, off, n in o.publics if n in at and o.segs[si].cls == "CODE"}
    if len(ends) > 1:
        raise GateError("object %s: its public symbols put the end of the code segment at %s"
                        % (objs / m.group(1), ", ".join(hx(e) for e in sorted(ends))))
    return ends.pop() if ends else None


def rebuild_side(exe: Path, mapf: Path, objs: Path = None) -> Side:
    """objs: the directory of the build's object files (default: obj/ next to the map)."""
    img = Image(exe)
    objs = Path(objs) if objs is not None else Path(mapf).parent / "obj"
    names, code, by_module = [], [], {}
    # the map's symbol lines are read by tools/fd2_build/wlink_map.py: every line that starts
    # with segment:offset must be a symbol line it knows; a static the C++ compiler named
    # (written as a declaration) is taken by its identifier
    try:
        lines = list(wlink_map.symbols(Path(mapf).read_text(encoding="latin-1")))
    except wlink_map.MapError as e:
        raise GateError("map %s: %s" % (mapf, e))
    for m, module in lines:
        seg, off, n = m.seg, m.off, m.name
        if seg == 0:
            continue                    # absolute symbol (_fltused_, __DOSseg__): no address
        if seg > len(img.objs):
            raise GateError("map %s: segment %d, the EXE has %d objects" % (mapf, seg, len(img.objs)))
        o = img.objs[seg - 1]
        if off > o["virt_size"]:
            continue
        a = o["base_addr"] + off
        names.append((a, n))
        if seg == 1:
            code.append((a, n))
            by_module.setdefault(module, []).append((a, n))
    if not code:
        raise GateError("map %s: no code symbols" % mapf)
    where = {}
    for a, n in names:
        where.setdefault(n, set()).add(a)
    twice = sorted(n for n, s in where.items() if len(s) > 1)
    if twice:
        # statics of one name in different modules: a fixup naming one of them would match the
        # original's single symbol of that name whichever of them it reaches
        raise GateError("map %s: symbol at two addresses (statics of one name in different "
                        "modules cannot be told apart): %s" % (mapf, ", ".join(twice)))
    code.sort()
    fns, win = {}, {}
    end1 = img.objs[0]["base_addr"] + img.objs[0]["virt_size"]
    for i, (a, n) in enumerate(code):
        fns[n] = a
        win[n] = (a, next((b for b, _ in code[i + 1:] if b > a), end1))
    for module, syms in by_module.items():
        end = module_code_end(objs, module, syms)
        if end is None:
            continue
        for a, n in syms:
            if not a < end:
                raise GateError("map %s: %s at %s is past the end %s of its module's code "
                                "segment (%s)" % (mapf, n, hx(a), hx(end), module))
            win[n] = (a, min(win[n][1], end))
    return Side(img, Symbols(img, names), fns, win)


def http(ghidra: str, path: str, **q) -> str:
    q["program"] = ORIG_PROGRAM
    url = ghidra + "/" + path + "?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            return r.read().decode("utf-8")
    except OSError as e:
        raise GateError("Ghidra (%s) is needed for the original side: %s" % (ghidra, e))


def orig_side(ghidra: str) -> Side:
    img = Image(ORIG_LE)
    fns = {}
    for line in http(ghidra, "list_functions").splitlines():
        m = re.match(r"^(\S+) at ([0-9a-fA-F]{8})$", line.strip())
        if m:
            fns[m.group(1)] = int(m.group(2), 16)
    names = [(a, n) for n, a in fns.items() if not AUTO_NAME.match(n)]
    for line in http(ghidra, "list_globals", limit=1000000).splitlines():
        m = re.match(r"^(\S+) @ ([0-9a-fA-F]{8}) ", line)       # default space only
        if m and not AUTO_NAME.match(m.group(1)):
            names.append((int(m.group(2), 16), m.group(1)))
    if not fns or len(names) <= len(fns):
        raise GateError("Ghidra returned no functions / labels for %s" % ORIG_PROGRAM)
    return Side(img, Symbols(img, names), fns)


def orig_bodies(ghidra: str, side: Side, names) -> dict:
    """{name: [(lo, hi), ...]}: the ranges (hi exclusive, ascending) of each original function's
    body, read by OrigBodies.java in the running Ghidra; a name Ghidra has no single function of
    maps to an error text. Each entry must lie in one of its ranges and equal side.fns."""
    names = sorted(set(names))
    if not names:
        return {}
    body = json.dumps({"script_name": BODIES_SCRIPT.as_posix(),
                       "args": "%s %s" % (ORIG_PROGRAM, ",".join(names))}).encode("utf-8")
    url = "%s/run_ghidra_script?%s" % (ghidra, urllib.parse.urlencode({"program": ORIG_PROGRAM}))
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with ghidra_slot.slot("asm_align"), urllib.request.urlopen(req, timeout=300) as r:
            resp = json.loads(r.read().decode("utf-8"))
    except OSError as e:
        raise GateError("Ghidra (%s) is needed for the original side: %s" % (ghidra, e))
    con = resp.get("console_output", resp.get("error", ""))
    m = re.search(r"^OrigBodies n=(\d+)\s*$", con, re.M)
    if not resp.get("success") or not m:
        raise GateError("%s did not complete: %s" % (BODIES_SCRIPT.name, con[-1500:]))
    out = {}
    for line in con.splitlines():
        p = line.rstrip("\r").split("\t")
        if p[0] == "NOFUNC" and len(p) == 2:
            out[p[1]] = "not a single function of this name in Ghidra"
        elif p[0] == "BODY" and len(p) == 4:
            entry = int(p[2], 16)
            rs = [(int(lo, 16), int(hi, 16) + 1)
                  for lo, hi in (r.split("-") for r in p[3].split(","))]
            if side.fns.get(p[1]) != entry:
                raise GateError("%s: entry %x disagrees with list_functions" % (p[1], entry))
            if any(rs[k][1] > rs[k + 1][0] for k in range(len(rs) - 1)):
                raise GateError("%s: body ranges %s overlap or are not ascending" % (p[1], p[3]))
            if not any(lo <= entry < hi for lo, hi in rs):
                raise GateError("%s: body %s does not hold its entry %x" % (p[1], p[3], entry))
            out[p[1]] = rs
    if sorted(out) != names or sum(isinstance(v, list) for v in out.values()) != int(m.group(1)):
        raise GateError("%s answered %s for %s" % (BODIES_SCRIPT.name, sorted(out), names))
    return out


# ---------------------------------------------------------------- decoding ----------------
class Insn:
    pass


def hx(v: int) -> str:
    return ("-0x%x" % -v) if v < 0 else ("0x%x" % v)


def soff(v: int) -> str:
    return ("-%x" % -v) if v < 0 else ("+%x" % v)


def decode(side: Side, a: int) -> Insn:
    """The instruction at a: length, bytes, fixup fields {kind: (symbol, offset)}, rel = (target
    symbol, (offset, size)) of a relative branch, target, errors, report text."""
    data = bytes(side.img.img[a:a + 16])
    it = list(MD.disasm(data, a, 1))
    x = Insn()
    x.addr, x.target, x.fix, x.rel, x.errs = a, None, {}, None, []
    if not it:
        x.ins, x.len, x.bytes = None, 1, data[:1]
        x.text, x.errs = "(undecodable %02x)" % data[0], ["UNDECODABLE"]
        return x
    ins = it[0]
    x.ins, x.len, x.bytes = ins, ins.size, bytes(ins.bytes)
    f = {}
    if ins.disp_size:
        f["disp"] = (ins.disp_offset, ins.disp_size)
    if ins.imm_size:
        f["imm"] = (ins.imm_offset, ins.imm_size)
    for s in range(a - 3, a + ins.size):
        if s in side.img.fix:
            k = s - a
            kind = next((n for n, (o, z) in f.items() if o == k and z == 4), None)
            if kind is None:
                x.errs.append("FIXUP-MISALIGNED@+%d" % k)
            else:
                t = side.img.fix[s]
                x.fix[kind] = (side.syms.name(t) or "?%x" % t, k)
    if cs.CS_GRP_BRANCH_RELATIVE in ins.groups:
        x.target = ins.operands[0].imm & 0xFFFFFFFF
        x.rel = (side.syms.name(x.target) or "?%x" % x.target, f["imm"])
    x.text = render(ins, x)
    return x


def render(ins, x: Insn) -> str:
    ops = []
    for op in ins.operands:
        if op.type == cx.X86_OP_REG:
            ops.append(ins.reg_name(op.reg))
        elif op.type == cx.X86_OP_IMM:
            if x.rel is not None:
                ops.append(x.rel[0])
            elif "imm" in x.fix:
                ops.append(x.fix["imm"][0])
            else:
                ops.append(hx(op.imm & ((1 << (8 * op.size)) - 1) if op.size else op.imm))
        elif op.type == cx.X86_OP_MEM:
            m = op.mem
            t = []
            if m.base:
                t.append(ins.reg_name(m.base))
            if m.index:
                t.append("%s*%d" % (ins.reg_name(m.index), m.scale))
            if "disp" in x.fix:
                t.append(x.fix["disp"][0])
            elif m.disp or not t:
                t.append(hx(m.disp))
            seg = (ins.reg_name(m.segment) + ":") if m.segment else ""
            ops.append("%s ptr %s[%s]" % (SIZE.get(op.size, "s%d" % op.size), seg, " + ".join(t)))
        else:
            ops.append("?op%d" % op.type)
    return (ins.mnemonic + " " + ", ".join(ops)).strip()


# ---------------------------------------------------------------- byte rule ---------------
PREFIXES = (0x66, 0x67, 0xF2, 0xF3, 0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65)
DIR_FAMILY = set(range(0x00, 0x3C)) - {0x0F, 0x26, 0x2E, 0x36, 0x27, 0x2F, 0x37, 0x3F} \
    | {0x88, 0x89, 0x8A, 0x8B}
RET_OPS = (0xC3, 0xC2, 0xCB, 0xCA, 0xCF)
# INT n (CD) is not here: it returns to the next instruction (INT 21h / 4Ch does not, but that
# depends on AH, not on the bytes).
END_INS = (cx.X86_INS_INT3, cx.X86_INS_HLT, cx.X86_INS_UD2, cx.X86_INS_LJMP)


def strip_prefix(b: bytes) -> int:
    i = 0
    while i < len(b) and b[i] in PREFIXES:
        i += 1
    return i


def direction_swap(ba: bytes, bb: bytes) -> bool:
    """True when the two encodings are the reg,reg direction-bit pair of one operation."""
    if len(ba) != len(bb):
        return False
    i = strip_prefix(ba)
    if i != strip_prefix(bb) or ba[:i] != bb[:i] or i + 2 != len(ba):
        return False
    oa, ob, ma, mb = ba[i], bb[i], ba[i + 1], bb[i + 1]
    if oa not in DIR_FAMILY or ob not in DIR_FAMILY or (oa & 7) > 3 or oa ^ ob != 2:
        return False
    if ma >> 6 != 3 or mb >> 6 != 3:
        return False
    return ((ma >> 3) & 7) == (mb & 7) and (ma & 7) == ((mb >> 3) & 7)


def masked(x: Insn):
    """Bytes of x with fixup and rel-branch fields cleared; the fixup symbols in field order."""
    b = bytearray(x.bytes)
    syms = []
    for kind, (sym, k) in sorted(x.fix.items(), key=lambda kv: kv[1][1]):
        b[k:k + 4] = b"\0\0\0\0"
        syms.append(("fix@%d" % k, sym))
    if x.rel is not None:
        k, z = x.rel[1]
        b[k:k + z] = b"\0" * z
    return bytes(b), syms


def is_ujmp(x: Insn) -> bool:
    return x.ins is not None and x.ins.id == cx.X86_INS_JMP and x.rel is not None


def successors(x: Insn):
    """(kind, addresses): 'ret', 'indirect' (JMP via register or memory, near or far) and 'end'
    (INT3, HLT, UD2, far JMP ptr16:32: execution never goes on to the next byte) end the path;
    'call' / 'icall' (direct / indirect CALL) continue at the fall-through only."""
    if x.ins is None:
        return "bad", []
    nxt = x.addr + x.len
    if x.bytes[strip_prefix(x.bytes)] in RET_OPS:
        return "ret", []
    if x.ins.id in END_INS:
        return "end", []
    if x.ins.id == cx.X86_INS_JMP:
        return ("jmp", [x.target]) if x.rel is not None else ("indirect", [])
    if x.ins.id == cx.X86_INS_CALL:
        return ("call", [nxt]) if x.rel is not None else ("icall", [nxt])
    if x.rel is not None:
        return "jcc", [nxt, x.target]
    return "seq", [nxt]


# ---------------------------------------------------------------- walk --------------------
def inside(S: dict, a: int) -> bool:
    """a lies in one of the ranges of the walked function on side S (a walk() argument)."""
    return any(lo <= a < hi for lo, hi in S["ranges"])


def walk(fn: str, O: dict, R: dict, noreturn=()):
    """Lockstep walk from both entries. O / R = dict(side, entry, ranges): ranges = [(lo, hi), ...]
    of the side's function range, hi exclusive; noreturn = names of the functions the judge
    records as never returning (read_noreturn()). Returns (sequence
    differences [(orig off, rebuild off, reached from, why, orig insn, rebuild insn)], layout
    differences {record key: where}, stats)."""
    hard, found = [], {}
    o2r, r2o = {}, {}
    cov = {"orig": set(), "rebuild": set()}
    stats = {"pairs": 0, "indirect": [], "calls": 0, "noreturn": 0, "merges": 0}
    S = {"orig": O, "rebuild": R}
    work = [(O["entry"], R["entry"], None)]

    def ro(b):
        return soff(b - R["entry"])

    def oo(a):
        return soff(a - O["entry"])

    while work:
        a, b, via = work.pop()
        xa, xb = decode(O["side"], a), decode(R["side"], b)
        bad = None
        for _ in range(MAX_MERGE_CHAIN + 1):
            if is_ujmp(xb) and not is_ujmp(xa):
                name, x = "rebuild", xb
            elif is_ujmp(xa) and not is_ujmp(xb):
                name, x = "orig", xa
            else:
                break
            base = S[name]
            cov[name].update(range(x.addr, x.addr + x.len))
            key = (fn, "tailmerge", name, soff(x.addr - base["entry"]), str(x.len),
                   base["side"].syms.name(x.target) or "?%x" % x.target)
            found.setdefault(key, "in place of orig %s / rebuild %s" % (oo(a), ro(b)))
            stats["merges"] += 1
            if name == "rebuild":
                b = x.target
                xb = decode(R["side"], b)
            else:
                a = x.target
                xa = decode(O["side"], a)
        else:
            bad = "tail-merge JMP chain longer than %d" % MAX_MERGE_CHAIN
        if bad is None:
            pa, pb = o2r.get(a), r2o.get(b)
            if pa == b:
                continue                                   # pair already walked
            if pa is not None or pb is not None:
                bad = ("address pairing conflict: orig %s already paired with rebuild %s, "
                       "rebuild %s already paired with orig %s"
                       % (oo(a), "-" if pa is None else ro(pa), ro(b),
                          "-" if pb is None else oo(pb)))
        if bad is None:
            stats["pairs"] += 1
            o2r[a], r2o[b] = b, a
            cov["orig"].update(range(xa.addr, xa.addr + xa.len))
            cov["rebuild"].update(range(xb.addr, xb.addr + xb.len))
            if xa.errs or xb.errs:
                bad = "decode errors orig %s rebuild %s" % (xa.errs, xb.errs)
        if bad is None:
            ma, fa = masked(xa)
            mb, fb = masked(xb)
            if fa != fb:
                bad = "fixup fields %s vs %s" % (fa, fb)
            elif ma != mb and not direction_swap(ma, mb):
                bad = "bytes %s vs %s" % (xa.bytes.hex(), xb.bytes.hex())
        if bad is None:
            ka, sa = successors(xa)
            kb, sb = successors(xb)
            if ka != kb:
                bad = "control kind %s vs %s" % (ka, kb)
            elif ka in ("call", "jmp", "jcc"):
                ta, tb = xa.target, xb.target
                na, nb = O["side"].syms.name(ta), R["side"].syms.name(tb)
                # a call target, and a tail call (a branch that leaves the walked function's range
                # on both sides, to a function entry on either side), must be the same named
                # function: the code there is another function's, named on both sides. A branch
                # into the function's own range on either side is decided by the pairing, even to
                # an address that is a function entry on the other side: the code reached on the
                # staying side is the function's own and the walk compares every instruction of
                # it, wherever the other side lays the same code out (the original's loop back to
                # its entry where the rebuild's entry is a tail-merge JMP; an entry the original
                # falls through into and loops back to, held by the rebuild in its own range --
                # from the branch alone this looks like a tail call on the original's side).
                named = ka == "call" or (
                    not inside(O, ta) and not inside(R, tb)
                    and (ta in O["side"].entries or tb in R["side"].entries))
                if named and (na != nb or ta not in O["side"].entries
                              or tb not in R["side"].entries):
                    bad = "%s target %s vs %s" % (ka, na or "?%x" % ta, nb or "?%x" % tb)
            if bad is None:
                if ka == "indirect":
                    stats["indirect"].append(ro(b))
                stats["calls"] += ka in ("call", "icall")
                if ka == "call" and na in noreturn:
                    # the same named function on both sides, recorded by the judge as never
                    # returning: what follows the CALL is not executed
                    stats["noreturn"] += 1
                    sa = sb = []
                for sa1, sb1 in reversed(list(zip(sa, sb))):
                    work.append((sa1, sb1, ro(b)))
        if bad is not None:
            hard.append((oo(a), ro(b), via, bad, xa, xb))
    for name in ("orig", "rebuild"):
        base = S[name]
        for lo, hi in base["ranges"]:
            a = lo
            while a < hi:
                if a in cov[name]:
                    a += 1
                    continue
                e = a
                while e < hi and e not in cov[name]:
                    e += 1
                key = (fn, "unreached", name, soff(a - base["entry"]), str(e - a),
                       bytes(base["side"].img.img[a:e]).hex())
                found.setdefault(key, "not executed by any walked path")
                a = e
    return hard, found, stats


# ---------------------------------------------------------------- judge's records ---------
REC_KINDS = ("tailmerge", "unreached")
REC_HEAD = ["func", "kind", "side", "offset", "length", "detail", "reason"]
FN_KINDS = ("asm", "not_asm")
FN_HEAD = ["func", "kind", "reason"]
NR_HEAD = ["func", "reason"]


def _rows(path: Path, head: list):
    """(line number, columns) of a judge's TSV: UTF-8, '#' lines and blank lines ignored, the first
    other line is the header; every error collected."""
    rows, errs, seen_head = [], [], False
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = line.split("\t")
        if not seen_head:
            seen_head = True
            if p != head:
                errs.append("line %d: header must be %s" % (n, " TAB ".join(head)))
            continue
        if len(p) != len(head):
            errs.append("line %d: %d columns, need %d" % (n, len(p), len(head)))
            continue
        rows.append((n, p))
    if not seen_head:
        errs.append("no header line")
    return rows, errs


def read_records(path: Path) -> dict:
    """The judge's exception records. One row = one layout difference checked in the asm:
      func    function the gate walks (original name = map name)
      kind    tailmerge | unreached (see the module docstring)
      side    rebuild | orig
      offset  tailmerge: JMP address - entry of func on side; unreached: first byte - entry;
              signed lower-case hex, written +12 / -4
      length  tailmerge: JMP length; unreached: byte count (decimal)
      detail  tailmerge: JMP target as <symbol>+<hex off> of side's symbols; unreached: the bytes
      reason  the asm reason
    Returns {key: reason}, key = the first six columns. Any bad row rejects the whole file."""
    rows, errs = _rows(path, REC_HEAD)
    recs = {}
    for n, p in rows:
        fn, kind, side, off, ln, det, why = p
        if kind not in REC_KINDS:
            errs.append("line %d: kind %r not in %s" % (n, kind, REC_KINDS))
        if side not in ("rebuild", "orig"):
            errs.append("line %d: side %r" % (n, side))
        if not re.match(r"^[+-][0-9a-f]+$", off):
            errs.append("line %d: offset %r (signed lower-case hex, e.g. +12)" % (n, off))
        if not re.match(r"^[1-9][0-9]*$", ln):
            errs.append("line %d: length %r" % (n, ln))
        if not det.strip():
            errs.append("line %d: empty detail" % n)
        if not why.strip():
            errs.append("line %d: empty reason (every exception needs the asm reason)" % n)
        key = (fn, kind, side, off, ln, det)
        if key in recs:
            errs.append("line %d: duplicate record" % n)
        recs[key] = why
    if errs:
        raise GateError("exception file %s rejected:\n  %s" % (path, "\n  ".join(errs)))
    return recs


def asm_functions(path: Path = None) -> list:
    """The functions src/ has as asm versions: the judge's list rows of kind asm."""
    return sorted(f for f, (k, _) in read_functions(path or FUNCTIONS).items() if k == "asm")


def read_functions(path: Path) -> dict:
    """The judge's function list: {function: (kind, reason)}; kind asm | not_asm. Any bad row
    rejects the whole file."""
    rows, errs = _rows(path, FN_HEAD)
    out = {}
    for n, (fn, kind, why) in rows:
        if not fn.strip():
            errs.append("line %d: empty function" % n)
        if kind not in FN_KINDS:
            errs.append("line %d: kind %r not in %s" % (n, kind, FN_KINDS))
        if not why.strip():
            errs.append("line %d: empty reason" % n)
        if fn in out:
            errs.append("line %d: %s listed twice" % (n, fn))
        out[fn] = (kind, why)
    if errs:
        raise GateError("function list %s rejected:\n  %s" % (path, "\n  ".join(errs)))
    return out


def read_noreturn(path: Path) -> dict:
    """The judge's no-return list: {function: reason}, the functions that never return to their
    caller (the reason is the asm that shows it). Any bad row rejects the whole file."""
    rows, errs = _rows(path, NR_HEAD)
    out = {}
    for n, (fn, why) in rows:
        if not fn.strip():
            errs.append("line %d: empty function" % n)
        if not why.strip():
            errs.append("line %d: empty reason" % n)
        if fn in out:
            errs.append("line %d: %s listed twice" % (n, fn))
        out[fn] = why
    if errs:
        raise GateError("no-return list %s rejected:\n  %s" % (path, "\n  ".join(errs)))
    return out


# ---------------------------------------------------------------- roll call ---------------
def is_game_function(name: str) -> bool:
    return name.startswith("fd2_") or name == "main"


def follow_jmps(side: Side, a: int):
    """First instruction executed from a, following unconditional relative JMPs."""
    x = decode(side, a)
    for _ in range(MAX_MERGE_CHAIN):
        if not is_ujmp(x):
            break
        x = decode(side, x.target)
    return x


def stack_probed(side: Side, entry: int, chk: int) -> bool:
    x = follow_jmps(side, entry)
    if x.ins is None or x.ins.id != cx.X86_INS_PUSH or x.bytes[0] not in (0x6A, 0x68):
        return False
    y = follow_jmps(side, x.addr + x.len)
    return y.ins is not None and y.ins.id == cx.X86_INS_CALL and y.target == chk


def rollcall(R: Side, listed: dict) -> list:
    """Problems of the function list against the rebuild's closed facts: [(function, why)]."""
    if CHK not in R.fns:
        raise GateError("map: no %s" % CHK)
    chk = R.fns[CHK]
    bad = []
    for fn, a in sorted(R.fns.items(), key=lambda kv: kv[1]):
        if is_game_function(fn) and not stack_probed(R, a, chk) and fn not in listed:
            bad.append((fn, "UNLISTED: game function without a stack probe, not in the function "
                            "list (an asm version to walk, or not_asm with the reason)"))
    for fn, (kind, _) in sorted(listed.items()):
        if fn not in R.fns:
            bad.append((fn, "MISSING: listed as %s, not in the map" % kind))
        elif stack_probed(R, R.fns[fn], chk):
            bad.append((fn, ("COMPILED-C: listed as asm, but its entry is a stack probe (src/ "
                             "compiles the C version)") if kind == "asm" else
                       "STALE: listed as not_asm, but its entry is a stack probe"))
    return bad


# ---------------------------------------------------------------- the gate ----------------
class Result:
    def __init__(self):
        self.passed = False
        self.rollcall = []          # [(function, why)]
        self.funcs = {}             # function -> dict(hard, unrec, rec, entry, stats)
        self.stale = []             # record keys
        self.report = []


def run_gate(exe, mapf, functions=FUNCTIONS, records=RECORDS, tag="gate", ghidra=GHIDRA,
             quiet=False, noreturn=NORETURN, objs=None) -> Result:
    """The gate on one built EXE + map. Raises GateError on input it cannot judge.
    objs: see rebuild_side."""
    t0 = time.time()
    res = Result()
    listed = read_functions(functions)
    recs = read_records(records)
    nr = read_noreturn(noreturn)
    R = rebuild_side(Path(exe), Path(mapf), objs)
    rep = res.report
    rep += ["rebuild: %s" % exe, "map: %s" % mapf, "functions: %s" % functions,
            "records: %s (%d)" % (records, len(recs)), "no-return: %s (%d)" % (noreturn, len(nr))]
    res.rollcall = rollcall(R, listed) + [
        (fn, "NORETURN-MISSING: in the no-return list, not in the map")
        for fn in sorted(nr) if fn not in R.fns]
    walked = [fn for fn, (k, _) in sorted(listed.items()) if k == "asm" and fn in R.fns]
    seen = set()
    if walked:
        O = orig_side(ghidra)
        O.syms.prefer, R.syms.prefer = R.syms.all_names(), O.syms.all_names()
        bodies = orig_bodies(ghidra, O, [fn for fn in walked if fn in O.fns])
        res.rollcall += [(fn, "NORETURN-MISSING: in the no-return list, not a function of the "
                              "original") for fn in sorted(nr) if fn not in O.fns]
        for fn in walked:
            det = dict(hard=[], unrec=[], rec=[], entry=R.fns[fn], stats=None)
            res.funcs[fn] = det
            body = bodies.get(fn, "not a function in Ghidra")
            if isinstance(body, str):
                det["hard"].append(("", "", None, body, None, None))
                rep.append("%-48s FAIL %s" % (fn, body))
                continue
            hard, found, st = walk(fn, dict(side=O, entry=O.fns[fn], ranges=body),
                                   dict(side=R, entry=R.fns[fn], ranges=[R.win[fn]]), nr)
            det.update(hard=hard, stats=st, unrec=[k for k in sorted(found) if k not in recs],
                       rec=sorted(k for k in found if k in recs))
            seen.update(det["rec"])
            ok = not hard and not det["unrec"]
            rep.append("%-48s %-4s pairs=%d calls=%d noreturn-calls=%d merge-jmps=%d recorded=%d "
                       "unrecorded=%d sequence-diffs=%d%s"
                       % (fn, "PASS" if ok else "FAIL", st["pairs"], st["calls"], st["noreturn"],
                          st["merges"],
                          len(det["rec"]), len(det["unrec"]), len(hard),
                          ("  indirect-jmp path ends at rebuild " + ",".join(st["indirect"]))
                          if st["indirect"] else ""))
            for oa, rb, via, why, xa, xb in hard[:8]:
                rep.append("  SEQUENCE   orig %s rebuild %s = %s (reached from rebuild %s): %s"
                           "  [orig: %s | rebuild: %s]"
                           % (oa, rb, R.syms.name(xb.addr), via or "entry", why, xa.text, xb.text))
            if len(hard) > 8:
                rep.append("  ... %d more sequence differences" % (len(hard) - 8))
            for k in det["unrec"]:
                rep.append("  UNRECORDED %s  (%s)" % ("\t".join(k), found[k]))
            for k in det["rec"]:
                rep.append("  recorded   %s  -- %s" % (" ".join(k[1:]), recs[k]))
    for fn, why in res.rollcall:
        rep.append("ROLLCALL %-44s %s" % (fn, why))
    res.stale = sorted(k for k in recs if k not in seen)
    for k in res.stale:
        rep.append("STALE record (no such difference in this build): %s" % "\t".join(k))
    nfail = sum(1 for d in res.funcs.values() if d["hard"] or d["unrec"])
    res.passed = not res.rollcall and not res.stale and nfail == 0
    rep.append("asm functions walked=%d fail=%d roll-call problems=%d stale records=%d  => %s"
               % (len(res.funcs), nfail, len(res.rollcall), len(res.stale),
                  "PASS" if res.passed else "FAIL"))
    rep.append("time: %.2fs" % (time.time() - t0))
    d = WS / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / "gate.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    if not quiet:
        print("\n".join(rep))
    return res


def build_gate(exe, mapf, exe_dir, gate=True) -> int:
    """The gate as a build step of tools/fd2_build/build_fd2.py and tools/fd2_play/build_replay.py:
    0 = PASS. gate: True = the judge's files in tests/asm_align/; a (functions, records) or
    (functions, records, no-return list) tuple = those files (the no-return list defaults to the
    judge's). The report tag is exe_dir's path under workspace/ joined by '_'. Prints the
    report; an input the gate cannot judge is a failure, never a skip."""
    functions, records, noreturn = ((tuple(gate) + (NORETURN,))[:3] if isinstance(gate, tuple)
                                    else (FUNCTIONS, RECORDS, NORETURN))
    ws = REPO / "workspace"
    exe_dir = Path(exe_dir).resolve()
    tag = "_".join(exe_dir.relative_to(ws).parts) if ws in exe_dir.parents else exe_dir.name
    print("\n===== asm_align gate (tools/asm_align) =====")
    try:
        r = run_gate(exe, mapf, functions, records, tag=tag, noreturn=noreturn)
    except GateError as e:
        print("asm_align gate: cannot judge: %s\n=> FAIL" % e)
        return 1
    return 0 if r.passed else 1


def main() -> int:
    global GHIDRA, ORIG_PROGRAM
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--exe", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--functions", default=str(FUNCTIONS))
    ap.add_argument("--records", default=str(RECORDS))
    ap.add_argument("--noreturn", default=str(NORETURN))
    ap.add_argument("--tag", default="gate")
    ap.add_argument("--ghidra", default=GHIDRA)
    ap.add_argument("--program", default=ORIG_PROGRAM)
    a = ap.parse_args()
    ORIG_PROGRAM = a.program
    try:
        r = run_gate(a.exe, a.map, a.functions, a.records, a.tag, a.ghidra, noreturn=a.noreturn)
    except (GateError, FileNotFoundError, SystemExit) as e:     # SystemExit: not an LE file
        print("cannot judge: %s" % e)
        return 2
    return 0 if r.passed else 1


if __name__ == "__main__":
    sys.exit(main())

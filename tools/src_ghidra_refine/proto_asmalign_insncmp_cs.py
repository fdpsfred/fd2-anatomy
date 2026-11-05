#!/usr/bin/env python3
"""proto_asmalign_insncmp_cs.py -- PROTOTYPE (src-ghidra-refine 21 evaluation): the
instruction-by-instruction gate of the whole-body #pragma aux versions (issue 20) done in pure
Python with capstone, reading the built FD2.EXE + its wlink map and the original FD2.LE
directly (no flatten / Ghidra import of the rebuild). Evidence only; it decides nothing.

Sides
  original : fd2_game_files/FD2.LE (path = parse_le_fixup.LE_FILE). Function names, entries and
             bodies, and the label names used to symbolize addresses, are read at run time from
             the running Ghidra (HTTP of the MCP plugin, program FD2.LE): list_functions,
             list_globals, get_function_by_address. Ghidra's own default / loader names
             (AUTO_NAME) are not symbols.
  rebuild  : FD2.EXE + fd2.map (wlink). Function window = [map symbol, next segment-1 map
             symbol); map segment N = LE object N.
  Both     : the LE object table, page map and fixup table come from the file itself
             (proto_le_flatten.flatten + parse_le_fixup); the image is decoded with every
             internal fixup applied.

Per instruction (linear decode from the entry over the body / window): offset from the
entry, length, capstone mnemonic and operands rebuilt from capstone's operand detail, where
  - an operand field covered by an LE fixup (must be exactly capstone's disp or imm field,
    else the instruction is reported FIXUP-MISALIGNED) is replaced by "<symbol>+<off>";
  - a relative branch target is "F+<off>" inside the function, else "<symbol>+<off>";
  - every other number stays a number (an address not covered by a fixup therefore differs
    between the two layouts and is reported).
Two verdicts are computed independently and must agree:
  A (text)  : offset, length, normalized text equal for every instruction; the original's
              instruction count equal to the rebuild's.
  B (bytes) : the whole body as bytes: same length; same fixup field positions with the same
              symbols; same relative-branch field positions with the same resolved targets;
              every other byte equal, except a reg,reg pair of the direction-bit opcode family
              (00-3B ALU ops, 88-8B MOV: opcode bit 1 flipped, ModRM mod=3, reg and r/m
              swapped) -- the 89/8B, 31/33 encodings.
A rebuild instruction past the original's last one (inside the map window) is a difference
("extra"); whether any in-function branch reaches it is printed for the reader.

Flow mode (flow / flowtest / inject --flow) compares the instruction sequence executed from
the entry instead of the layout. Both sides are walked in lockstep from (orig entry, rebuild
entry); a pair of instructions must pass the byte rule of verdict B (fixup fields: same
symbols; relative-branch field: masked, the targets are paired instead; reg,reg direction
pair allowed) and have the same control kind. Successors: Jcc / LOOP / JECXZ both targets
paired; JMP rel the target (also into another function); CALL rel only the fall-through, the
targets must be the same named function; indirect CALL fall-through; RET and an indirect JMP
end the path. A branch to a function entry on either side must reach the same named function.
A pair already walked is not walked again; an address of one side paired with two different
addresses of the other is a sequence difference. Layout differences with the same sequence
are never accepted by themselves: (1) tailmerge = an unconditional JMP on one side where the
other side has a non-JMP instruction (the walk continues at the JMP target with the other
side's instruction; the JMP address is an alias, not a pair), (2) unreached = bytes in the
function range (rebuild: map window, orig: Ghidra body) that no walked instruction covers.
Each must match one row of the judge's exception file (read_records); a row matching no
difference is stale; any unrecorded difference, stale row or sequence difference fails.

Subcommands
  cmp    [--rebuild-exe EXE --rebuild-map MAP] [--funcs a;b;..] [--tag T]
         default rebuild = asmalign/build_asm/out, default funcs = the functions
         proto_asmalign_build.py wraps. Exit 1 if any function differs.
  xcheck --dump GHIDRA.tsv --exe FILE [--names a;b] [--candidates] [--tag T]
         compare capstone with Ghidra's own disassembly (proto_asmalign_insncmp_cs_dump.java
         output of the same file's program) instruction by instruction: image bytes, length,
         mnemonic, every operand; plus a linear-sweep boundary check and the fixup-field
         alignment check over the dumped functions. --candidates restricts to fd2_ functions
         that do not start with PUSH imm / CALL __CHK. Each difference is classified by a
         closed list of notation rules (NOTATION); anything else is printed in full.
  inject [--tag T]
         patch copies of the asm build (EXE bytes, fixup record, map) to inject the known
         failure kinds and check each one fails where expected (passes, for the reg,reg
         encoding swap; text-same / bytes-different with the two verdicts disagreeing, for the
         swapped prefix order).
         --flow [--records F --merge-build DIR --merge-records F]: judge the same cases with
         flow (asm build + its exception file), plus a changed byte inside the real merged
         tail of the --merge-rle build and a JMP into another function whose code differs
         (both must fail although their JMP is recorded).
  flow   [--rebuild-exe EXE --rebuild-map MAP] [--funcs a;b;..] [--records F] [--tag T]
         the flow gate; exit 1 unless every function passes and no record is stale.
  flowtest [--records F --merge-build DIR --merge-records F --c-build DIR] [--tag T]
         exception-file cases on the asm / --merge-rle / C builds (no records, the judge's
         records, one offset off by 1, an extra stale record, an empty reason, the merge
         build without its merge record, every C function a sequence difference).
         Defaults: tools/asm_align/testdata/flow_exceptions_asm.tsv / _merge.tsv.
Output: workspace/src_ghidra_refine/asmalign/insncmp_cs/<tag>/
"""
import argparse
import re
import shutil
import struct
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import capstone as cs
from capstone import x86 as cx

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools" / "program_analysis" / "data_audit"))
import parse_le_fixup as P  # noqa: E402
import proto_le_flatten as FL  # noqa: E402

WS = ROOT / "workspace" / "src_ghidra_refine" / "asmalign"
OUT = WS / "insncmp_cs"
GHIDRA = "http://127.0.0.1:8089"
ORIG_PROGRAM = "FD2.LE"
MAP_RE = re.compile(r"^([0-9a-fA-F]{4}):([0-9a-fA-F]{8})[ +*]\s+(\S+)\s*$")
# Names Ghidra or its LE loader invent (not analyst names): never used as symbols.
AUTO_NAME = re.compile(r"^(LAB_|DAT_|FUN_|SUB_|PTR_|OFF_|UNK_|BYTE_|WORD_|DWORD_|QWORD_|s_|u_|"
                       r"switchD_|caseD_|fix_off32_|LE_PAGE_)")

MD = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
MD.detail = True
SIZE = {1: "byte", 2: "word", 4: "dword", 6: "fword", 8: "qword", 10: "tbyte", 16: "xmmword"}


# ---------------------------------------------------------------- LE images ---------------
class Image:
    """An LE file as loaded: objects at their preferred bases, internal fixups applied."""

    def __init__(self, path):
        self.path = Path(path)
        blob = self.path.read_bytes()
        self.img, self.objs, _ = FL.flatten(blob)
        hdr = P.parse_le_header(blob)
        fx = P.parse_fixup_records(blob, hdr, P.parse_object_table(blob, hdr))
        self.fix = {int(s, 16): int(r["target_addr"], 16)
                    for s, r in fx["source_addr_to_target"].items()}

    def obj_of(self, a):
        for o in self.objs:
            if o["base_addr"] <= a < o["base_addr"] + o["virt_size"]:
                return o
        return None


class Symbols:
    """addr -> name, nearest-at-or-below lookup inside one LE object. An address with several
    names (aliases, end labels) uses the one the other side also has (prefer), else the
    alphabetically first; such addresses are counted in conflicts."""

    def __init__(self, image, names):
        self.image = image
        self.by_addr = {}
        for a, n in names:
            self.by_addr.setdefault(a, set()).add(n)
        self.conflicts = [(a, sorted(v)) for a, v in self.by_addr.items() if len(v) > 1]
        self.sorted = sorted(self.by_addr)
        self.prefer = set()

    def all_names(self):
        return set().union(*self.by_addr.values())

    def pick(self, a):
        v = self.by_addr[a]
        both = sorted(v & self.prefer)
        return both[0] if both else sorted(v)[0]

    def name(self, a):
        import bisect
        o = self.image.obj_of(a)
        if o is None:
            return None
        i = bisect.bisect_right(self.sorted, a) - 1
        if i < 0 or self.sorted[i] < o["base_addr"]:
            return None
        s = self.sorted[i]
        return self.pick(s) + ("" if s == a else "+%x" % (a - s))


def http(path, **q):
    q["program"] = ORIG_PROGRAM
    url = GHIDRA + "/" + path + "?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read().decode("utf-8")


def orig_side():
    """Original image + functions and symbols from the running Ghidra."""
    img = Image(P.LE_FILE)
    fns = {}
    for line in http("list_functions").splitlines():
        m = re.match(r"^(\S+) at ([0-9a-fA-F]{8})$", line.strip())
        if m:
            fns[m.group(1)] = int(m.group(2), 16)
    names = [(a, n) for n, a in fns.items() if not AUTO_NAME.match(n)]
    for line in http("list_globals", limit=1000000).splitlines():
        m = re.match(r"^(\S+) @ ([0-9a-fA-F]{8}) ", line)       # default space only
        if m and not AUTO_NAME.match(m.group(1)):
            names.append((int(m.group(2), 16), m.group(1)))
    if not fns or len(names) <= len(fns):
        raise SystemExit("Ghidra returned no functions / labels for %s" % ORIG_PROGRAM)
    return img, fns, Symbols(img, names)


def orig_body(name, fns):
    txt = http("get_function_by_address", address="0x%x" % fns[name])
    m = re.search(r"^Body: ([0-9a-fA-F]+) - ([0-9a-fA-F]+)", txt, re.M)
    if not m:
        raise SystemExit("Ghidra: no body for %s: %s" % (name, txt[:200]))
    lo, hi = int(m.group(1), 16), int(m.group(2), 16) + 1
    if lo != fns[name]:
        raise SystemExit("%s: body starts at %x, not at its entry %x (not supported)"
                         % (name, lo, fns[name]))
    return lo, hi


def rebuild_side(exe, mapf):
    img = Image(exe)
    names, code = [], []
    for line in Path(mapf).read_text(encoding="latin-1").splitlines():
        m = MAP_RE.match(line)
        if not m:
            continue
        seg, off, n = int(m.group(1), 16), int(m.group(2), 16), m.group(3)
        o = img.objs[seg - 1]
        if off > o["virt_size"]:
            continue
        a = o["base_addr"] + off
        names.append((a, n))
        if seg == 1:
            code.append((a, n))
    code.sort()
    fns, win = {}, {}
    end1 = img.objs[0]["base_addr"] + img.objs[0]["virt_size"]
    for i, (a, n) in enumerate(code):
        if n in fns:
            raise SystemExit("map: %s twice" % n)
        fns[n] = a
        nxt = next((b for b, _ in code[i + 1:] if b > a), end1)
        win[n] = (a, nxt)
    return img, fns, win, Symbols(img, names)


# ---------------------------------------------------------------- decoding ----------------
def is_rel_branch(ins):
    return cs.CS_GRP_BRANCH_RELATIVE in ins.groups


def fields(ins):
    """(offset, size) of capstone's displacement and immediate fields inside the bytes."""
    f = {}
    if ins.disp_size:
        f["disp"] = (ins.disp_offset, ins.disp_size)
    if ins.imm_size:
        f["imm"] = (ins.imm_offset, ins.imm_size)
    return f


def hx(v):
    return ("-0x%x" % -v) if v < 0 else ("0x%x" % v)


class Insn:
    pass


def decode_one(image, syms, a, lo=None, hi=None):
    """One Insn at address a. With [lo, hi) (linear mode) a relative branch target inside it
    is named "F+<off>" and an instruction crossing hi is RUNS-PAST-END; without (flow mode)
    every target is named by the symbol table. x.target = absolute rel-branch target."""
    end = hi if hi is not None else a + 16
    data = bytes(image.img[a:min(end, a + 16)])
    it = list(MD.disasm(data, a, 1))
    x = Insn()
    x.off, x.addr = a - (lo if lo is not None else a), a
    x.target = None
    if not it:
        x.len, x.text, x.bytes = 1, "(undecodable %02x)" % data[0], data[:1]
        x.fix, x.rel, x.errs, x.ins = {}, None, ["UNDECODABLE"], None
        return x
    ins = it[0]
    x.ins, x.len, x.bytes, x.errs = ins, ins.size, bytes(ins.bytes), []
    if hi is not None and a + ins.size > hi:
        x.errs.append("RUNS-PAST-END")
    f = fields(ins)
    x.fix = {}                     # field kind -> symbol text
    for s in range(a - 3, a + ins.size):
        if s in image.fix:
            k = s - a
            kind = next((n for n, (o, z) in f.items() if o == k and z == 4), None)
            if kind is None:
                x.errs.append("FIXUP-MISALIGNED@+%d" % k)
            else:
                tt = image.fix[s]
                x.fix[kind] = (syms.name(tt) or "?%x" % tt, k)
    x.rel = None
    if is_rel_branch(ins):
        tt = ins.operands[0].imm & 0xFFFFFFFF
        x.target = tt
        x.rel = ("F+%x" % (tt - lo) if lo is not None and lo <= tt < hi
                 else (syms.name(tt) or "?%x" % tt), f["imm"])
    x.text = render(ins, x)
    return x


def decode(image, syms, lo, hi):
    """Linear decode of [lo, hi): list of Insn with normalized text and field facts."""
    out, a = [], lo
    while a < hi:
        x = decode_one(image, syms, a, lo, hi)
        out.append(x)
        a += x.len
    return out


def render(ins, x):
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


# ---------------------------------------------------------------- comparison --------------
DIR_FAMILY = set(range(0x00, 0x3C)) - {0x0F, 0x26, 0x2E, 0x36, 0x27, 0x2F, 0x37, 0x3F} \
    | {0x88, 0x89, 0x8A, 0x8B}


def strip_prefix(b):
    i = 0
    while i < len(b) and b[i] in (0x66, 0x67, 0xF2, 0xF3, 0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65):
        i += 1
    return i


def direction_swap(ba, bb):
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


def masked(x):
    """Bytes of x with fixup and rel-branch fields cleared; list of (field, value)."""
    b = bytearray(x.bytes)
    vals = []
    for kind, (sym, k) in sorted(x.fix.items()):
        b[k:k + 4] = b"\0\0\0\0"
        vals.append(("fix@%d" % k, sym))
    if x.rel is not None:
        k, z = x.rel[1]
        b[k:k + z] = b"\0" * z
        vals.append(("rel@%d/%d" % (k, z), x.rel[0]))
    return bytes(b), vals


def verdict_text(xa, xb):
    diffs = []
    for i in range(max(len(xa), len(xb))):
        a = xa[i] if i < len(xa) else None
        b = xb[i] if i < len(xb) else None
        if a is None:
            diffs.append(("extra", None, b))
        elif b is None or (a.off, a.len, a.text) != (b.off, b.len, b.text) or a.errs or b.errs:
            diffs.append(("DIFF", a, b))
    return diffs


def verdict_bytes(xa, xb, lena, lenb):
    """Whole-body byte comparison; returns list of (offset, reason)."""
    bad = []
    if lena != lenb:
        bad.append((min(lena, lenb), "body length %d vs %d" % (lena, lenb)))
    ia = {x.off: x for x in xa}
    for b in xb:
        a = ia.get(b.off)
        if b.off >= lena:
            continue                                      # covered by the length check
        if a is None or a.len != b.len:
            bad.append((b.off, "instruction boundary"))
            continue
        ma, va = masked(a)
        mb, vb = masked(b)
        if va != vb:
            bad.append((b.off, "fields %s vs %s" % (va, vb)))
        elif ma != mb and not direction_swap(ma, mb):
            bad.append((b.off, "bytes %s vs %s" % (a.bytes.hex(), b.bytes.hex())))
    return bad


def reach(xb, off):
    return [x.off for x in xb if x.rel is not None and x.rel[0] == "F+%x" % off]


def compare(fn, oa, ob, out):
    """oa/ob = (image, syms, lo, hi). Returns (text verdict, byte verdict, orig count, rebuild
    count, encoding-only count, report lines, original's instructions all same)."""
    xa = decode(oa[0], oa[1], oa[2], oa[3])
    xb = decode(ob[0], ob[1], ob[2], ob[3])
    dt = verdict_text(xa, xb)
    db = verdict_bytes(xa, xb, oa[3] - oa[2], ob[3] - ob[2])
    for i in range(max(len(xa), len(xb))):
        a = xa[i] if i < len(xa) else None
        b = xb[i] if i < len(xb) else None
        out.write("\t".join([fn,
                             "%x" % a.off if a else "", str(a.len) if a else "", a.text if a else "",
                             a.bytes.hex() if a else "",
                             "%x" % b.off if b else "", str(b.len) if b else "", b.text if b else "",
                             b.bytes.hex() if b else ""]) + "\n")
    enc = sum(1 for a, b in zip(xa, xb) if a.text == b.text and a.bytes != b.bytes
              and masked(a)[0] != masked(b)[0])
    lines = []
    for kind, a, b in dt[:12]:
        if kind == "extra":
            lines.append("  extra  +%x/%d %s [%s]  reached by in-function branches at: %s"
                         % (b.off, b.len, b.text, b.bytes.hex(),
                            ",".join("+%x" % o for o in reach(xb, b.off)) or "none"))
        else:
            lines.append("  DIFF   orig %s | rebuild %s" % (
                "-" if a is None else "+%x/%d %s%s" % (a.off, a.len, a.text, " " + str(a.errs) if a.errs else ""),
                "-" if b is None else "+%x/%d %s%s" % (b.off, b.len, b.text, " " + str(b.errs) if b.errs else "")))
    if len(dt) > 12:
        lines.append("  ... %d more" % (len(dt) - 12))
    for off, why in db[:6]:
        lines.append("  bytes  +%x %s" % (off, why))
    body_only = not any(k == "DIFF" for k, _, _ in dt)
    return not dt, not db, len(xa), len(xb), enc, lines, body_only


def default_funcs():
    import proto_asmalign_build as pb
    return [fn for items in pb.build_edits().values() for fn, _, _ in items]


def run_cmp(exe, mapf, funcs, tag, quiet=False):
    t0 = time.time()
    oimg, ofns, osyms = orig_side()
    rimg, rfns, rwin, rsyms = rebuild_side(exe, mapf)
    osyms.prefer, rsyms.prefer = rsyms.all_names(), osyms.all_names()
    t1 = time.time()
    d = OUT / tag
    d.mkdir(parents=True, exist_ok=True)
    rep = []
    res = {}
    with open(d / "insns.tsv", "w", encoding="utf-8", newline="\n") as w:
        w.write("func\to_off\to_len\to_text\to_bytes\tr_off\tr_len\tr_text\tr_bytes\n")
        for fn in funcs:
            lo, hi = orig_body(fn, ofns)
            if fn not in rwin:
                rep.append("%-48s MISSING in map" % fn)
                res[fn] = (False, False)
                continue
            st, sb, na, nb, enc, lines, bo = compare(fn, (oimg, osyms, lo, hi),
                                                 (rimg, rsyms) + rwin[fn], w)
            res[fn] = (st, sb)
            rep.append("%-48s %-9s text=%s bytes=%s orig=%d rebuild=%d  encoding-only=%d%s"
                       % (fn, "SAME" if st and sb else "DIFFERENT", "same" if st else "DIFF",
                          "same" if sb else "DIFF", na, nb, enc,
                          "  (original's instructions all same; only extra ones after them)"
                          if bo and not st else ""))
            rep += lines
    t2 = time.time()
    agree = all(a == b for a, b in res.values())
    rep.append("functions=%d same=%d different=%d  text/bytes verdicts agree=%s"
               % (len(res), sum(1 for v in res.values() if all(v)),
                  sum(1 for v in res.values() if not all(v)), agree))
    rep.append("symbol conflicts (same address, two names): orig %d, rebuild %d"
               % (len(osyms.conflicts), len(rsyms.conflicts)))
    rep.append("time: load %.2fs (Ghidra HTTP + LE parse) compare %.2fs" % (t1 - t0, t2 - t1))
    (d / "report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    if not quiet:
        print("\n".join(rep))
    return res, agree


# ---------------------------------------------------------------- flow (lockstep) mode -----
# Kinds of layout difference the flow gate never accepts by itself: each one must match a
# record of the judge's exception file (see read_records).
REC_KINDS = ("tailmerge", "unreached")
REC_HEAD = ["func", "kind", "side", "offset", "length", "detail", "reason"]
RET_OPS = (0xC3, 0xC2, 0xCB, 0xCA, 0xCF)


def read_records(path):
    """Judge's exception records, TSV (UTF-8, '#' comment lines and blank lines ignored, the
    first other line is the header REC_HEAD). One row = one layout difference the judge
    checked in the asm:
      func    function the gate walks (original name = map name)
      kind    tailmerge : an unconditional JMP on <side> where the other side has a non-JMP
                          instruction, and the walk continues at the JMP target;
              unreached : bytes inside <side>'s function range no walked path executes
      side    rebuild | orig
      offset  tailmerge: JMP address - entry of <func> on <side>; unreached: first byte -
              entry; signed lower-case hex, written +12 / -4
      length  tailmerge: JMP length; unreached: byte count (decimal)
      detail  tailmerge: JMP target as <symbol>+<hex off> of <side>'s symbol table;
              unreached: the bytes, hex
      reason  the asm reason (free text; empty -> the whole file is rejected)
    Returns {key: reason}; key = the first six columns."""
    recs, errs, head = {}, [], None
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = line.split("\t")
        if head is None:
            head = p
            if p != REC_HEAD:
                errs.append("line %d: header must be %s" % (n, " TAB ".join(REC_HEAD)))
            continue
        if len(p) != len(REC_HEAD):
            errs.append("line %d: %d columns, need %d" % (n, len(p), len(REC_HEAD)))
            continue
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
    if head is None:
        errs.append("no header line")
    if errs:
        raise SystemExit("exception file %s rejected:\n  %s" % (path, "\n  ".join(errs)))
    return recs


def soff(v):
    return ("-%x" % -v) if v < 0 else ("+%x" % v)


def is_ujmp(x):
    return x.ins is not None and x.ins.id == cx.X86_INS_JMP and x.rel is not None


def successors(x):
    """(kind, addresses): 'ret' / 'indirect' (JMP via register / memory) end the path;
    'call' / 'icall' (direct / indirect CALL) = fall-through only."""
    if x.ins is None:
        return "bad", []
    nxt = x.addr + x.len
    if x.bytes[strip_prefix(x.bytes)] in RET_OPS:
        return "ret", []
    if x.ins.id == cx.X86_INS_JMP:
        return ("jmp", [x.target]) if x.rel is not None else ("indirect", [])
    if x.ins.id == cx.X86_INS_CALL:
        return ("call", [nxt]) if x.rel is not None else ("icall", [nxt])
    if x.rel is not None:
        return "jcc", [nxt, x.target]
    return "seq", [nxt]


def flow_walk(fn, O, R):
    """Lockstep walk from both entries. O / R = dict(img, syms, entry, lo, hi, entries) of the
    original / rebuild. Returns (sequence differences, recordable differences {key: where},
    stats)."""
    hard, rec = [], {}
    o2r, r2o, cov = {}, {}, {"orig": set(), "rebuild": set()}
    stats = {"pairs": 0, "indirect": [], "calls": 0, "merges": 0}
    work = [(O["entry"], R["entry"], None)]
    S = {"orig": O, "rebuild": R}

    def ro(b):
        return soff(b - R["entry"])

    def oo(a):
        return soff(a - O["entry"])

    def hit(side, x):
        cov[side].update(range(x.addr, x.addr + x.len))

    while work:
        a, b, via = work.pop()
        xa = decode_one(O["img"], O["syms"], a)
        xb = decode_one(R["img"], R["syms"], b)
        bad = None
        # tail merge: an unconditional JMP on one side where the other side has none; the
        # walk goes on at its target with the other side's instruction (chains: at most 8)
        for _ in range(9):
            if is_ujmp(xb) and not is_ujmp(xa):
                side, x, base = "rebuild", xb, R
            elif is_ujmp(xa) and not is_ujmp(xb):
                side, x, base = "orig", xa, O
            else:
                break
            hit(side, x)
            key = (fn, "tailmerge", side, soff(x.addr - base["entry"]), str(x.len),
                   base["syms"].name(x.target) or "?%x" % x.target)
            rec.setdefault(key, "in place of orig %s / rebuild %s" % (oo(a), ro(b)))
            stats["merges"] += 1
            if side == "rebuild":
                b = x.target
                xb = decode_one(R["img"], R["syms"], b)
            else:
                a = x.target
                xa = decode_one(O["img"], O["syms"], a)
        else:
            bad = "tail-merge JMP chain longer than 8"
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
            hit("orig", xa)
            hit("rebuild", xb)
            if xa.errs or xb.errs:
                bad = "decode errors orig %s rebuild %s" % (xa.errs, xb.errs)
        if bad is None:
            ma, va = masked(xa)
            mb, vb = masked(xb)
            fa = [v for v in va if v[0].startswith("fix")]
            fb = [v for v in vb if v[0].startswith("fix")]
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
                na, nb = O["syms"].name(ta), R["syms"].name(tb)
                # a call target, or a branch to a function entry on either side, must be the
                # same named function (the pairing alone would accept identical code
                # elsewhere); a branch back to the walked function's own entry is the pair
                # (entry, entry) itself
                own = ka != "call" and ta == O["entry"] and tb == R["entry"]
                named = ka == "call" or ta in O["entries"] or tb in R["entries"]
                if named and not own and (na != nb or ta not in O["entries"]
                                          or tb not in R["entries"]):
                    bad = "%s target %s vs %s" % (ka, na or "?%x" % ta, nb or "?%x" % tb)
            if bad is None:
                if ka == "indirect":
                    stats["indirect"].append(ro(b))
                stats["calls"] += ka in ("call", "icall")
                for sa1, sb1 in reversed(list(zip(sa, sb))):
                    work.append((sa1, sb1, ro(b)))
        if bad is not None:
            hard.append((oo(a), ro(b), via, bad, xa, xb))
    # bytes of each side's function range that no walked instruction covers
    for side in ("orig", "rebuild"):
        base = S[side]
        a = base["lo"]
        while a < base["hi"]:
            if a in cov[side]:
                a += 1
                continue
            e = a
            while e < base["hi"] and e not in cov[side]:
                e += 1
            key = (fn, "unreached", side, soff(a - base["entry"]), str(e - a),
                   bytes(base["img"].img[a:e]).hex())
            rec.setdefault(key, "not executed by any walked path")
            a = e
    stats["n_orig"] = len(o2r)
    stats["n_rebuild"] = len(r2o)
    return hard, rec, stats


def run_flow(exe, mapf, funcs, records, tag, quiet=False):
    """Returns (passed, {fn: (sequence differences, unrecorded differences)}, stale keys,
    {fn: dict(hard=[(orig off, rebuild off, reached-from, why)], unrec=[keys], rec=[keys],
    entry=rebuild entry)})."""
    t0 = time.time()
    recs = read_records(records) if records else {}
    oimg, ofns, osyms = orig_side()
    rimg, rfns, rwin, rsyms = rebuild_side(exe, mapf)
    osyms.prefer, rsyms.prefer = rsyms.all_names(), osyms.all_names()
    oent, rent = set(ofns.values()), set(rfns.values())
    t1 = time.time()
    d = OUT / tag
    d.mkdir(parents=True, exist_ok=True)
    rep = ["rebuild: %s" % exe, "records: %s (%d)" % (records or "none", len(recs))]
    res, seen, det = {}, set(), {}
    for fn in funcs:
        if fn not in ofns or fn not in rwin:
            rep.append("%-48s FAIL MISSING in %s" % (fn, "Ghidra" if fn not in ofns else "map"))
            res[fn] = (1, 0)
            det[fn] = dict(hard=[("", "", None, "missing")], unrec=[], rec=[], entry=None)
            continue
        lo, hi = orig_body(fn, ofns)
        O = dict(img=oimg, syms=osyms, entry=ofns[fn], lo=lo, hi=hi, entries=oent)
        R = dict(img=rimg, syms=rsyms, entry=rfns[fn], lo=rwin[fn][0], hi=rwin[fn][1],
                 entries=rent)
        hard, found, st = flow_walk(fn, O, R)
        unrec = [k for k in sorted(found) if k not in recs]
        got = sorted(k for k in found if k in recs)
        seen.update(got)
        res[fn] = (len(hard), len(unrec))
        det[fn] = dict(hard=[h[:4] for h in hard], unrec=unrec, rec=got, entry=rfns[fn])
        rep.append("%-48s %-4s pairs=%d calls=%d merge-jmps=%d recorded=%d unrecorded=%d "
                   "sequence-diffs=%d%s"
                   % (fn, "PASS" if not hard and not unrec else "FAIL", st["pairs"],
                      st["calls"], st["merges"], len(got), len(unrec), len(hard),
                      ("  indirect-jmp path ends at rebuild " + ",".join(st["indirect"]))
                      if st["indirect"] else ""))
        for oa, rb, via, why, xa, xb in hard[:8]:
            rep.append("  SEQUENCE   orig %s rebuild %s = %s (reached from rebuild %s): %s"
                       "  [orig: %s | rebuild: %s]"
                       % (oa, rb, rsyms.name(xb.addr), via or "entry", why, xa.text, xb.text))
        if len(hard) > 8:
            rep.append("  ... %d more sequence differences" % (len(hard) - 8))
        for k in unrec:
            rep.append("  UNRECORDED %s  (%s)" % ("\t".join(k), found[k]))
        for k in got:
            rep.append("  recorded   %s  -- %s" % (" ".join(k[1:]), recs[k]))
    stale = sorted(k for k in recs if k not in seen)
    for k in stale:
        rep.append("STALE record (no such difference in this build): %s" % "\t".join(k))
    passed = not stale and all(v == (0, 0) for v in res.values())
    t2 = time.time()
    rep.append("functions=%d pass=%d fail=%d stale-records=%d  => %s"
               % (len(res), sum(1 for v in res.values() if v == (0, 0)),
                  sum(1 for v in res.values() if v != (0, 0)), len(stale),
                  "PASS" if passed else "FAIL"))
    rep.append("time: load %.2fs (Ghidra HTTP + LE parse) walk %.2fs" % (t1 - t0, t2 - t1))
    (d / "flow.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    if not quiet:
        print("\n".join(rep))
    return passed, res, stale, det


# ---------------------------------------------------------------- Ghidra cross-check ------
JCC = {"JZ": "je", "JNZ": "jne", "JC": "jb", "JNC": "jae", "SETZ": "sete", "SETNZ": "setne",
       "SETC": "setb", "SETNC": "setae"}
STRING = re.compile(r"^(MOVS|LODS|STOS|SCAS|CMPS|INS|OUTS)[BWD]$")
# Closed list of notation differences between Ghidra's and capstone's x86 syntax: rule -> text
NOTATION = {
    "jcc-alias": "same opcode, different condition-code spelling (Ghidra JZ/JNZ/JC/JNC/SETZ.., capstone je/jne/jb/jae/sete..)",
    "string-implicit": "string instruction: Ghidra prints only the address register(s) (ESI / ES:EDI), "
                       "capstone the implicit memory operands and accumulator",
    "rep-suffix": "REP/REPE/REPNE prefix: Ghidra appends .REP/.REPE/.REPNE to the mnemonic, capstone writes it in front",
    "fpu-st": "x87 stack register: Ghidra ST0, capstone st(0) (normalized while parsing; counted under exact)",
    "pushad": "PUSHAD/POPAD/PUSHFD/POPFD/PUSHF: Ghidra names, capstone pushal/popal/pushfd/popfd/pushf",
    "fpu-implicit": "x87 instruction with implicit ST0/ST1 operands: one side prints them, the other does not",
    "shift-1": "D0/D1 shift/rotate by 1: Ghidra prints the count operand 0x1, capstone omits it",
    "far-ptr": "LES/LDS/LFS/far operand: Ghidra fword ptr vs capstone size spelling",
    "size-omitted": "memory operand size: Ghidra omits the 'ptr' size (LEA, MOV A0-A3 moffs, LDS/LES/LFS, FRSTOR) where capstone prints one",
    "fpu-size": "x87 memory operand size: Ghidra float/double/extended double, capstone dword/qword/tbyte(xword)",
    "segreg-16": "MOV to/from a segment register without 66 prefix: Ghidra names the 16-bit GPR (AX), capstone the 32-bit one (EAX)",
    "wait-merge": "9B WAIT followed by an FN* x87 instruction: Ghidra decodes the pair as one F* instruction (FSTSW = WAIT + FNSTSW), capstone as two",
    "xchg-order": "90+r XCHG EAX,r: Ghidra prints EAX first, capstone the other register first",
    "f2-movs": "F2 prefix on MOVS: Ghidra .REP; capstone repne (MOVSB) or, for F2 A5, no prefix at all in its text "
               "and prefix list (capstone loses the byte; only the length shows it)",
    "notrack": "3E prefix on an indirect JMP/CALL: Ghidra DS: segment override, capstone the CET 'notrack' mnemonic prefix",
    "sal-alias": "D0-D3 /6 (undocumented SAL encoding): Ghidra SHL, capstone sal",
    "smsw-size": "SMSW m: Ghidra dword ptr, capstone word ptr (the memory form stores 16 bits)",
}
FPU_SIZE = {"float": "dword", "double": "qword", "extended double": "tbyte"}


def parse_ghidra_op(s):
    """Ghidra operand text -> canonical tuple."""
    s = s.strip()
    m = re.match(r"^(?:(\w+|extended double) ptr )?(?:(\w\w):)?\[(.*)\]$", s)
    if m:
        size, seg, body = m.groups()
        base = index = None
        scale, disp = 1, 0
        for t in body.split(" + "):
            t = t.strip()
            mm = re.match(r"^(\w+)\*0x([0-9a-f]+)$", t)
            if mm:
                index, scale = mm.group(1).lower(), int(mm.group(2), 16)
            elif re.match(r"^-?0x[0-9a-f]+$", t):
                disp = int(t, 16)
            else:
                base = t.lower()
        return ("m", size, seg.lower() if seg else None, base, index, scale if index else 1,
                disp & 0xFFFFFFFF)
    if re.match(r"^-?0x[0-9a-fA-F]+$", s):
        return ("i", int(s, 16) & 0xFFFFFFFF)
    if re.match(r"^ST\d$", s):
        return ("r", "st(%s)" % s[2])
    return ("r", s.lower())


def cs_op(ins, op):
    if op.type == cx.X86_OP_REG:
        return ("r", ins.reg_name(op.reg))
    if op.type == cx.X86_OP_IMM:
        return ("i", op.imm & 0xFFFFFFFF)
    m = op.mem
    return ("m", SIZE.get(op.size), ins.reg_name(m.segment) if m.segment else None,
            ins.reg_name(m.base) if m.base else None, ins.reg_name(m.index) if m.index else None,
            m.scale if m.index else 1, m.disp & 0xFFFFFFFF)


def classify(gm, gops, ins):
    """Return (rule or None, detail) for one Ghidra/capstone instruction pair of equal bytes."""
    cmn = ins.mnemonic
    gbase, _, grep = gm.partition(".")
    cpre = ""
    if cmn.startswith(("rep ", "repe ", "repne ")):
        cpre, _, cmn = cmn.partition(" ")
    rules = []
    if cmn.startswith("notrack "):
        cmn = cmn[len("notrack "):]
        if ins.bytes[0] != 0x3E:
            return None, "notrack without 3E"
        rules.append("notrack")
    if grep == "REP" and STRING.match(gbase) and gbase.startswith("MOVS") and ins.bytes[0] == 0xF2 \
            and cpre in ("repne", ""):
        grep, cpre = "", ""
        rules.append("f2-movs")
    if gbase == "SHL" and cmn == "sal":
        cmn = "shl"
        rules.append("sal-alias")
    if grep:
        if grep.lower() != cpre:
            return None, "prefix %s vs %s" % (grep, cpre)
        rules.append("rep-suffix")
    elif cpre:
        return None, "capstone prefix %s, Ghidra none" % cpre
    mn = gbase.lower()
    if gbase in JCC:
        mn = JCC[gbase]
        rules.append("jcc-alias")
    alias = {"pushad": "pushal", "popad": "popal"}
    if mn in alias:
        mn = alias[mn]
        rules.append("pushad")
    if mn != cmn:
        return None, "mnemonic %s vs %s" % (gm, ins.mnemonic)
    if mn == "xchg" and ins.bytes[0] in range(0x91, 0x98) and len(gops) == 2 \
            and [parse_ghidra_op(o) for o in gops[::-1]] == [cs_op(ins, o) for o in ins.operands]:
        return "+".join(rules + ["xchg-order"]), ""
    if STRING.match(gbase):
        return ("+".join(rules + ["string-implicit"]), "")
    go = [parse_ghidra_op(o) for o in gops]
    co = [cs_op(ins, o) for o in ins.operands]
    if ins.group(cs.CS_GRP_BRANCH_RELATIVE):
        co = [("i", ins.operands[0].imm & 0xFFFFFFFF)]
    if go == co:
        return ("+".join(rules) or "exact"), ""
    # shift by 1: Ghidra shows the constant 1
    if len(go) == len(co) + 1 and go[-1] == ("i", 1) and go[:-1] == co:
        return "+".join(rules + ["shift-1"]), ""
    # x87: compare ignoring st(0)/st(1) operands either side prints implicitly
    if mn.startswith("f"):
        g2 = [o for o in go if o not in (("r", "st(0)"),)]
        c2 = [o for o in co if o not in (("r", "st(0)"),)]
        if g2 == c2 or (not g2 and c2 == [("r", "st(1)")]) or (not c2 and g2 == [("r", "st(1)")]):
            return "+".join(rules + ["fpu-implicit"]), ""
    # segment-register MOV: 16-bit GPR name in Ghidra
    if mn == "mov" and ins.bytes[0] in (0x8C, 0x8E) and len(go) == len(co) == 2 and all(
            g == c or (g[0] == c[0] == "r" and "e" + g[1] == c[1]) for g, c in zip(go, co)):
        return "+".join(rules + ["segreg-16"]), ""
    if mn == "smsw" and len(go) == len(co) == 1 and go[0][0] == co[0][0] == "m" \
            and go[0][1] == "dword" and co[0][1] == "word" and go[0][2:] == co[0][2:]:
        return "+".join(rules + ["smsw-size"]), ""
    # memory size omitted by Ghidra
    if len(go) == len(co):
        ok, used = True, set()
        for g, c in zip(go, co):
            if g == c:
                continue
            if g[0] == c[0] == "m" and g[2:] == c[2:]:
                if mn.startswith("f") and FPU_SIZE.get(g[1]) == c[1] or \
                        (g[1] == "extended double" and c[1] in ("tbyte", "s10")):
                    used.add("fpu-size")
                    continue
                if g[1] is None:
                    used.add("size-omitted")
                    continue
                if g[1] == "fword" or c[1] in (None, "fword", "s6"):
                    used.add("far-ptr")
                    continue
            ok = False
        if ok and used:
            return "+".join(rules + sorted(used)), ""
    return None, "operands ghidra=%s capstone=%s" % (go, co)


def run_xcheck(dump, exe, names, candidates, tag):
    t0 = time.time()
    img = Image(exe)
    F, I = {}, {}
    for line in open(dump, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] == "F":
            F[p[1]] = (int(p[2], 16), [tuple(int(v, 16) for v in r.split("-")) for r in p[3].split(",")])
            I[p[1]] = []
        else:
            I[p[1]].append((int(p[2], 16), int(p[3]), p[4], p[5],
                            p[6].split("\x1f") if p[6] else [], p[7]))
    sel = list(F)
    if names:
        sel = [n for n in sel if n in names]
    if candidates:
        chk = F["__CHK"][0]
        def prologue(n):
            x = I[n]
            return (len(x) >= 2 and x[0][3] == "PUSH" and re.match(r"^0x[0-9a-f]+$", x[0][4][0] if x[0][4] else "")
                    and x[1][3] == "CALL" and x[1][5] == "%x" % chk)
        sel = [n for n in sel if n.startswith("fd2_") and not prologue(n)]
    d = OUT / tag
    d.mkdir(parents=True, exist_ok=True)
    counts, unexplained, ninsn, mns = {}, [], 0, {}
    bytes_bad, sweep_bad, fix_bad = [], [], []
    for n in sel:
        entry, ranges = F[n]
        gaddrs, glen = set(), {}
        for (a, ln, by, gm, gops, flows) in I[n]:
            ninsn += 1
            gaddrs.add(a)
            glen[a] = ln
            if bytes(img.img[a:a + ln]).hex() != by:
                bytes_bad.append((n, a, by, bytes(img.img[a:a + ln]).hex()))
            it = list(MD.disasm(bytes(img.img[a:a + 16]), a, 1))
            if not it:
                unexplained.append((n, a, gm, gops, "capstone cannot decode"))
                continue
            ins = it[0]
            if ins.size != ln and ins.mnemonic == "wait" and by[:2] == "9b":
                it2 = list(MD.disasm(bytes(img.img[a + 1:a + 16]), a + 1, 1))
                if it2 and it2[0].size == ln - 1 and it2[0].mnemonic == "fn" + gm[1:].lower():
                    rule, why = classify("FN" + gm[1:], gops, it2[0])
                    if rule is not None:
                        rule = rule.replace("exact", "").strip("+")
                        rule = "+".join(([rule] if rule else []) + ["wait-merge"])
                        counts[rule] = counts.get(rule, 0) + 1
                        mns.setdefault(rule, {}).setdefault(gm, 0)
                        mns[rule][gm] += 1
                        continue
            if ins.size != ln:
                unexplained.append((n, a, gm, gops, "length ghidra=%d capstone=%d (%s %s)"
                                    % (ln, ins.size, ins.mnemonic, ins.op_str)))
                continue
            rule, why = classify(gm, gops, ins)
            if rule is None:
                unexplained.append((n, a, gm, gops, why + "  [cs: %s %s]" % (ins.mnemonic, ins.op_str)))
            else:
                counts[rule] = counts.get(rule, 0) + 1
                if rule != "exact":
                    mns.setdefault(rule, {}).setdefault(gm, 0)
                    mns[rule][gm] += 1
            # fixup-field alignment
            f = fields(ins)
            for s in range(a - 3, a + ln):
                if s in img.fix and not any(o == s - a and z == 4 for o, z in f.values()):
                    fix_bad.append((n, a, s - a, ins.mnemonic, ins.op_str))
        # linear sweep over each range: boundaries must be Ghidra's instruction starts
        for lo, hi in ranges:
            a = lo
            while a <= hi:
                it = list(MD.disasm(bytes(img.img[a:a + 16]), a, 1))
                if a not in gaddrs:
                    sweep_bad.append((n, a))
                    break
                step = it[0].size if it else 1
                if it and it[0].mnemonic == "wait" and glen[a] > 1:
                    step = glen[a]                        # wait-merge: one Ghidra instruction
                a += step
    t1 = time.time()
    rep = ["functions=%d instructions=%d (%s)" % (len(sel), ninsn, "candidates" if candidates else "all dumped")]
    rep.append("image bytes differing from Ghidra's bytes: %d" % len(bytes_bad))
    rep += ["  %s %x ghidra=%s file=%s" % b for b in bytes_bad[:20]]
    rep.append("linear-sweep boundary mismatches: %d" % len(sweep_bad))
    rep += ["  %s at %x" % b for b in sweep_bad[:50]]
    rep.append("fixups not on a capstone disp/imm field: %d" % len(fix_bad))
    rep += ["  %s %x +%d %s %s" % b for b in fix_bad[:50]]
    rep.append("classified (rule: count):")
    for r in sorted(counts, key=lambda k: -counts[k]):
        rep.append("  %-40s %d  %s" % (r, counts[r], " ".join(
            "%s:%d" % kv for kv in sorted(mns.get(r, {}).items()))))
    for r, t in NOTATION.items():
        rep.append("  rule %-14s %s" % (r, t))
    rep.append("unexplained: %d" % len(unexplained))
    rep += ["  %s %x %s %s : %s" % (n, a, gm, "|".join(go), w) for n, a, gm, go, w in unexplained]
    rep.append("time: %.2fs" % (t1 - t0))
    (d / "xcheck.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[:400]))
    return 0 if not (unexplained or bytes_bad or sweep_bad or fix_bad) else 1


# ---------------------------------------------------------------- injection suite ---------
def file_offset(exe_blob, va):
    """File offset of image address va (inverse of the LE page map)."""
    hdr = P.parse_le_header(exe_blob)
    objs = P.parse_object_table(exe_blob, hdr)
    pm = hdr["new_hdr_off"] + hdr["object_pagemap_off"]
    ps = hdr["page_size"]
    for o in objs:
        if o["base_addr"] <= va < o["base_addr"] + o["virt_size"]:
            k = (va - o["base_addr"]) // ps
            if k >= o["pg_count"]:
                raise SystemExit("va %x in zero-fill tail" % va)
            e = exe_blob[pm + (o["pg_first"] - 1 + k) * 4: pm + (o["pg_first"] - 1 + k) * 4 + 4]
            pno = (e[0] << 16) | (e[1] << 8) | e[2]
            return hdr["data_pages_off"] + (pno - 1) * ps + (va - o["base_addr"] - k * ps)
    raise SystemExit("va %x outside objects" % va)


def fixup_record_fields(blob):
    """Independent walk of the fixup record table: src_addr -> (file offset of the target
    offset field, its size, target object index). Cross-checked against parse_le_fixup."""
    hdr = P.parse_le_header(blob)
    objs = P.parse_object_table(blob, hdr)
    le = hdr["new_hdr_off"]
    fpt, frt = le + hdr["fixup_page_table_off"], le + hdr["fixup_record_table_off"]
    out = {}
    for pg in range(1, hdr["num_pages"] + 1):
        s, e = struct.unpack_from("<II", blob, fpt + (pg - 1) * 4)
        o = P.find_owning_object(objs, pg) if s != e else None
        p = frt + s
        while p < frt + e:
            st, fl = blob[p], blob[p + 1]
            q = p + 2
            srcpos = q
            srcoff = struct.unpack_from("<h", blob, q)[0]
            q += 2
            if fl & 0x40:
                obj = struct.unpack_from("<H", blob, q)[0]
                q += 2
            else:
                obj = blob[q]
                q += 1
            z = 4 if fl & 0x10 else 2
            src = o["base_addr"] + (pg - o["pg_first"]) * hdr["page_size"] + srcoff
            out.setdefault(src, []).append((q, z, obj, srcpos))
            q += z
            if fl & 0x04:
                q += 4 if fl & 0x20 else 2
            assert (st & 0x0F) == 7 and (fl & 3) == 0
            p = q
    return out


def run_inject(tag, flow_records=None, merge_build=None, merge_records=None):
    """flow_records None: judge every case with cmp (linear). Otherwise with flow, the asm
    build's exception file flow_records, plus two flow-only cases on merge_build (the
    --merge-rle build, judged with merge_records) and on the asm build."""
    flow = flow_records is not None
    base = WS / "build_asm" / "out"
    exe0, map0 = base / "FD2.EXE", base / "FD2.MAP"
    d = OUT / tag
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    blob0 = exe0.read_bytes()
    rimg, rfns, rwin, rsyms = rebuild_side(exe0, map0)
    recs = fixup_record_fields(blob0)
    if {s: rimg.objs[r[0][2] - 1]["base_addr"] + int.from_bytes(blob0[r[0][0]:r[0][0] + r[0][1]], "little")
            for s, r in recs.items()} != rimg.fix:
        raise SystemExit("own fixup walk disagrees with parse_le_fixup")
    funcs = default_funcs()

    def insns(fn):
        lo, hi = rwin[fn]
        return decode(rimg, rsyms, lo, hi)

    def first(fn, pred):
        return next(x for x in insns(fn) if pred(x))

    cases = []
    # 1. tail merge (same-file ANI pair): after row_decode_rle's first k instructions, a JMP
    #    into palette_load_rle at the offset where the identical bytes continue there.
    rd, pl = "fd2_ani_decoder_chunk_row_decode_rle", "fd2_ani_decoder_chunk_palette_load_rle"
    xr, xp = insns(rd), insns(pl)
    k = next(i for i in range(len(xr)) if xr[i].bytes == b"\xac")          # first LODSB
    kp = next(i for i in range(len(xp)) if xp[i].bytes == b"\xac")
    j_at, j_to = xr[k].addr, xp[kp].addr
    rel = j_to - (j_at + 5)
    cases.append(("tailmerge", rd, "+%x" % xr[k].off,
                  [(j_at, b"\xe9" + struct.pack("<i", rel))], None, None, "DIFF"))
    # 2. rel8 displacement off by one: first short Jcc in fd2_tile_blit_24x24_passthrough
    tp = "fd2_tile_blit_24x24_passthrough"
    x = first(tp, lambda x: x.rel is not None and x.len == 2 and 0x70 <= x.bytes[0] <= 0x7F)
    cases.append(("rel8", tp, "+%x" % x.off, [(x.addr + 1, bytes([(x.bytes[1] + 1) & 0xFF]))],
                  None, None, "DIFF"))
    # 3. truncation (a silently dropped aux burst): the 6 instructions from instruction 20 on
    #    disappear and everything after them moves up; the freed bytes at the end of the window
    #    become INT3 so the next map symbol stays where it is.
    xs = insns(tp)
    t = xs[20]
    n = sum(y.len for y in xs[20:26])
    lo, hi = rwin[tp]
    body = bytes(rimg.img[lo:hi])
    moved = body[:t.off] + body[t.off + n:] + b"\xcc" * n
    cases.append(("truncate", tp, "+%x" % t.off, [(lo, moved)], None, None, "DIFF"))
    # 4. global reference to the wrong symbol: the first fixup of fd2_ani_decoder_chunk_row_fill_byte
    #    re-targeted at the neighbouring decoder global (next data symbol after the target).
    rf = "fd2_ani_decoder_chunk_row_fill_byte"
    x = first(rf, lambda x: x.fix)
    kind, (sym, k4) = next(iter(x.fix.items()))
    src = x.addr + k4
    tgt = rimg.fix[src]
    nxt = next(a for a in rsyms.sorted if a > tgt and rimg.obj_of(a) is rimg.obj_of(tgt))
    if len(recs[src]) != 1:
        raise SystemExit("fixup at %x has %d records" % (src, len(recs[src])))
    pos, z, obj, srcpos = recs[src][0]
    newoff = nxt - rimg.objs[obj - 1]["base_addr"]
    cases.append(("wrongsym", rf, "+%x" % x.off, None,
                  (pos, newoff.to_bytes(z, "little")), None, "DIFF"))
    # 4b. fixup record moved one byte later (the operand stays a bare number, the fixup lands
    #     inside the field): second fixup-bearing instruction of the same function.
    x2 = [y for y in insns(rf) if y.fix][1]
    k2 = next(iter(x2.fix.values()))[1]
    src2 = x2.addr + k2
    pos2, z2, obj2, srcpos2 = recs[src2][0]
    so = struct.unpack_from("<h", blob0, srcpos2)[0]
    cases.append(("fixup_moved", rf, "+%x" % x2.off, None,
                  (srcpos2, struct.pack("<h", so + 1)), None, "DIFF"))
    # 5. one more instruction at the function end: the map moves the next symbol by the length
    #    of its first instruction, so the window of fd2_save_compute_checksum takes it in.
    sc = "fd2_save_compute_checksum"
    lo, hi = rwin[sc]
    nx = decode(rimg, rsyms, hi, hi + 16)[0]
    cases.append(("extra_tail", sc, "+%x" % (hi - lo), None, None, (hi, hi + nx.len), "DIFF"))
    # 6. reg,reg encoding swap (89 <-> 8B / 31 <-> 33 family) on every such instruction of all
    #    target functions (the ones already encoded like the original become different, the
    #    others become equal): every function must stay as in the baseline.
    pts, wrong = [], None
    for f in funcs:
        for x in insns(f):
            b = x.bytes
            i = strip_prefix(b)
            if len(b) == i + 2 and b[i] in DIR_FAMILY and (b[i] & 7) <= 3 and b[i + 1] >> 6 == 3:
                m = b[i + 1]
                sw = b[:i] + bytes([b[i] ^ 2, 0xC0 | ((m & 7) << 3) | ((m >> 3) & 7)])
                pts.append((x.addr, sw))
                if wrong is None and f == "fd2_tile_blit_24x24_remap" and (m & 7) != ((m >> 3) & 7):
                    wrong = (f, x, b[:i] + bytes([b[i] ^ 2, m]))       # direction flipped only
    cases.append(("regreg_swap", "*", "%d instructions" % len(pts), pts, None, None, "SAME"))
    # 6b. negative: direction bit flipped WITHOUT swapping reg / r/m (a different operation)
    f, x, by = wrong
    cases.append(("regreg_wrong", f, "+%x" % x.off, [(x.addr, by)], None, None, "DIFF"))
    # 6c. capstone text collision: the two prefixes of a REP word-string instruction swapped
    #     (F3 66 -> 66 F3). Same length, capstone prints the same text, different bytes: the
    #     text verdict alone would pass; the byte verdict must fail and the two must disagree.
    pf = next((f, x) for f in funcs if f not in BASELINE_DIFF for x in insns(f)
              if x.bytes[:2] in (bytes([0xF3, 0x66]), bytes([0x66, 0xF3])))
    f, x = pf
    cases.append(("prefix_order", f, "+%x" % x.off,
                  [(x.addr, bytes([x.bytes[1], x.bytes[0]]) + x.bytes[2:])], None, None, "SPLIT"))
    # 7. control: unmodified copy, every function SAME except the known trailing-RET pair
    cases.append(("control", None, "", [], None, None, None))
    # flow mode: expected failing functions -> checks; ("hard", off) = a sequence difference
    # at rebuild offset off or reached from the instruction there, ("unrec", off) = an
    # unrecorded layout difference at off, ("rec", kind, off) = a recorded one that matched
    FX = {}
    for c in cases:
        name, fn, where = c[:3]
        FX[name] = {} if fn in (None, "*") else {
            fn: [("unrec" if name in ("tailmerge", "extra_tail") else "hard", where)]}
    if flow:
        # 8. the real merge (--merge-rle build): one byte of the shared tail changed (the
        #    imm of palette_load_rle's AND AH,C0). Both functions run it -> both fail, the
        #    merge record still matches row_decode_rle's JMP.
        mexe, mmap = Path(merge_build) / "FD2.EXE", Path(merge_build) / "FD2.MAP"
        mblob = mexe.read_bytes()
        mimg, mfns, mwin, msyms = rebuild_side(mexe, mmap)
        xpl = decode(mimg, msyms, *mwin[pl])
        xa = next(x for x in xpl if x.bytes == b"\x80\xe4\xc0")
        xrd = decode(mimg, msyms, *mwin[rd])
        mj = [x for x in xrd if is_ujmp(x) and not mwin[rd][0] <= x.target < mwin[rd][1]]
        if len(mj) != 1:
            raise SystemExit("merge build: %d JMPs out of %s" % (len(mj), rd))
        cases.append(("tail_byte", pl, "+%x" % xa.off, [(xa.addr + 2, b"\xc1")], None, None,
                      "DIFF", dict(blob0=mblob, map0=mmap, records=merge_records)))
        FX["tail_byte"] = {pl: [("hard", "+%x" % xa.off)],
                           rd: [("rec", "tailmerge", "+%x" % mj[0].off),
                                ("hard", soff(xa.addr - mwin[rd][0]))]}
        # 9. asm build: row_decode_rle's loop head R0 (CMP BX,DX + JZ = 5 bytes; R0 = target
        #    of the function's last JMP) replaced by a JMP to palette_load_rle's entry, whose
        #    code is not R0's; recorded as a tail merge, so only the sequence can fail it.
        r0 = [x for x in xr if is_ujmp(x)][-1].target
        rel = rfns[pl] - (r0 + 5)
        rtext = Path(flow_records).read_text(encoding="utf-8").rstrip("\n") + "\n" + "\t".join(
            [rd, "tailmerge", "rebuild", soff(r0 - rfns[rd]), "5", rsyms.name(rfns[pl]),
             "injected test case: JMP in place of R0"]) + "\n"
        cases.append(("jmp_other", rd, soff(r0 - rfns[rd]),
                      [(r0, b"\xe9" + struct.pack("<i", rel))], None, None, "DIFF",
                      dict(records_text=rtext)))
        FX["jmp_other"] = {rd: [("rec", "tailmerge", soff(r0 - rfns[rd])),
                                ("hard", soff(rfns[pl] - rfns[rd]))]}

    rep, ok_all = [], True
    for c in cases:
        name, fn, where, patches, fixpatch, mapshift, expect = c[:7]
        extra = c[7] if len(c) > 7 else {}
        cblob0, cmap0 = extra.get("blob0", blob0), extra.get("map0", map0)
        cd = d / name
        cd.mkdir()
        blob = bytearray(cblob0)
        for va, by in patches or []:
            for i, v in enumerate(by):                    # byte-wise: a patch may cross pages
                blob[file_offset(cblob0, va + i)] = v
        if fixpatch:
            pos, by = fixpatch
            blob[pos:pos + len(by)] = by
        (cd / "FD2.EXE").write_bytes(blob)
        mt = cmap0.read_text(encoding="latin-1")
        if mapshift:
            old, new = mapshift
            o1 = rimg.objs[0]["base_addr"]
            pat = re.compile(r"^0001:%08x" % (old - o1), re.M | re.I)
            if len(pat.findall(mt)) != 1:
                raise SystemExit("map shift: symbol at %x not unique" % old)
            mt = pat.sub("0001:%08x" % (new - o1), mt)
        (cd / "FD2.MAP").write_text(mt, encoding="latin-1", newline="")
        if flow:
            recp = extra.get("records", flow_records)
            if "records_text" in extra:
                recp = cd / "records.tsv"
                recp.write_text(extra["records_text"], encoding="utf-8", newline="\n")
            ok, got = judge_flow(cd, funcs, recp, tag + "/" + name, FX[name])
            ok_all &= ok
            rep.append("%-12s %-4s injected at %s %s -> %s"
                       % (name, "ok" if ok else "FAIL", fn or "-", where, got))
            continue
        res, agree = run_cmp(cd / "FD2.EXE", cd / "FD2.MAP", funcs, tag + "/" + name, quiet=True)
        bad = sorted(f for f, v in res.items() if not all(v))
        rtxt = (OUT / tag / name / "report.txt").read_text(encoding="utf-8")
        if expect is None:
            ok = agree
            got = "different: %s" % (bad or "none")
        elif fn == "*":
            others = [f for f in bad if f not in BASELINE_DIFF]
            ok = agree and not others
            got = "functions different beyond the baseline: %s" % (others or "none")
        else:
            others = [f for f in bad if f != fn and f not in BASELINE_DIFF]
            target = res[fn]
            if expect == "SPLIT":
                ok = not agree and not others and target == (True, False)
            else:
                ok = agree and not others and (all(target) if expect == "SAME" else not any(target))
            first_line = next((l for l in rtxt.splitlines() if l.startswith("%-48s" % fn)), "")
            idx = rtxt.splitlines().index(first_line)
            detail = [l for l in rtxt.splitlines()[idx + 1: idx + 4] if l.startswith("  ")]
            got = "%s text=%s bytes=%s; other functions different: %s; first: %s" % (
                fn, "same" if target[0] else "DIFF", "same" if target[1] else "DIFF",
                others or "none", detail[0].strip() if detail else "-")
        ok_all &= ok
        rep.append("%-12s %-4s injected at %s %s -> %s" % (name, "ok" if ok else "FAIL", fn or "-", where, got))
    (d / "inject.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
    return 0 if ok_all else 1


def judge_flow(cd, funcs, recp, tag, fx):
    """One injected case under flow: the failing functions must be exactly fx's keys, each
    with every check of fx[fn]; stale records only of those functions."""
    passed, fres, stale, det = run_flow(cd / "FD2.EXE", cd / "FD2.MAP", funcs, recp, tag,
                                        quiet=True)
    failing = sorted(f for f, v in fres.items() if v != (0, 0))
    ok = set(failing) == set(fx) and all(k[0] in fx for k in stale) and passed == (not fx)
    notes = []
    for f, checks in fx.items():
        dd = det[f]
        for ck in checks:
            if ck[0] == "hard":
                hit = [h for h in dd["hard"] if ck[1] in (h[1], h[2])]
            elif ck[0] == "unrec":
                hit = [k for k in dd["unrec"] if k[3] == ck[1]]
            else:
                hit = [k for k in dd["rec"] if k[1] == ck[1] and k[3] == ck[2]]
            ok &= bool(hit)
            notes.append("%s %s:%s" % (f.replace("fd2_", ""), "/".join(ck), "yes" if hit else "NO"))
    first = []
    for f in failing:
        dd = det[f]
        if dd["hard"]:
            h = dd["hard"][0]
            first.append("%s SEQUENCE orig %s rebuild %s via %s: %s" % (f, h[0], h[1], h[2], h[3]))
        elif dd["unrec"]:
            first.append("%s UNRECORDED %s" % (f, " ".join(dd["unrec"][0][1:])))
    return ok, "failing: %s; stale: %d; checks: %s; first: %s" % (
        failing or "none", len(stale), "; ".join(notes) or "-", " || ".join(first) or "-")


# The judge's exception files of the two prototype builds (proto_asmalign_build.py asm /
# asm --merge-rle).
REC_ASM = ROOT / "tools" / "asm_align" / "testdata" / "flow_exceptions_asm.tsv"
REC_MERGE = ROOT / "tools" / "asm_align" / "testdata" / "flow_exceptions_merge.tsv"


def run_flowtest(tag, rec_asm, merge_build, rec_merge, c_build):
    """Exception-file cases of the flow gate on the asm, --merge-rle and C builds. Every
    case states the exact failing functions, unrecorded keys and stale keys it expects; the
    record-file variants are derived from the judge's files into the tag directory."""
    d = OUT / tag
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    funcs = default_funcs()
    asm = WS / "build_asm" / "out"
    mb, cb = Path(merge_build), Path(c_build)
    ra, rm = read_records(rec_asm), read_records(rec_merge)
    head = "\t".join(REC_HEAD) + "\n"

    def write(name, keys_reasons):
        p = d / ("records_%s.tsv" % name)
        p.write_text(head + "".join("\t".join(list(k) + [w]) + "\n" for k, w in keys_reasons),
                     encoding="utf-8", newline="\n")
        return p

    def shift(k, by):
        o = int(k[3], 16) + by
        return k[:3] + (soff(o),) + k[4:]

    cases = []
    ka, km = sorted(ra), sorted(rm)
    cases.append(("asm_norec", asm, None, set(k[0] for k in ka), set(ka), set()))
    cases.append(("asm_rec", asm, rec_asm, set(), set(), set()))
    for i, k in enumerate(ka):
        p = write("asm_off%d" % i, [(shift(k, 1) if j == i else kk, ra[kk])
                                    for j, kk in enumerate(ka)])
        cases.append(("asm_off+1_%d" % i, asm, p, {k[0]}, {k}, {shift(k, 1)}))
    bogus = ("fd2_tile_blit_24x24_passthrough", "unreached", "rebuild", "+3c", "1", "c3")
    p = write("asm_stale", [(kk, ra[kk]) for kk in ka] + [(bogus, "no such byte")])
    cases.append(("asm_stale", asm, p, set(), set(), {bogus}))
    cases.append(("merge_norec", mb, None, set(k[0] for k in km), set(km), set()))
    cases.append(("merge_rec", mb, rec_merge, set(), set(), set()))
    mk = [k for k in km if k[1] == "tailmerge"]
    cases.append(("merge_asmrec", mb, rec_asm, {k[0] for k in mk}, set(mk),
                  set(ka) - set(km)))
    for i, k in enumerate(mk):
        p = write("merge_off%d" % i, [(shift(kk, 1) if kk == k else kk, rm[kk]) for kk in km])
        cases.append(("merge_off+1_%d" % i, mb, p, {k[0]}, {k}, {shift(k, 1)}))
    rep, ok_all = [], True
    for name, b, recp, efail, eunrec, estale in cases:
        passed, res, stale, det = run_flow(b / "FD2.EXE", b / "FD2.MAP", funcs, recp,
                                           tag + "/" + name, quiet=True)
        failing = {f for f, v in res.items() if v != (0, 0)}
        unrec = {k for f in det for k in det[f]["unrec"]}
        hard = sum(len(det[f]["hard"]) for f in det)
        ok = (failing == efail and unrec == eunrec and set(stale) == estale and hard == 0
              and passed == (not efail and not estale))
        ok_all &= ok
        rep.append("%-16s %-4s gate=%s failing=%s unrecorded=%s stale=%s sequence-diffs=%d"
                   % (name, "ok" if ok else "FAIL", "PASS" if passed else "FAIL",
                      sorted(f.replace("fd2_ani_decoder_chunk_", "") for f in failing),
                      sorted(" ".join(k[1:5]) for k in unrec),
                      sorted(" ".join(k[:5]) for k in stale), hard))
    # an empty reason rejects the whole file
    p = write("empty_reason", [(kk, ra[kk] if i else " ") for i, kk in enumerate(ka)])
    try:
        read_records(p)
        ok = False
        why = "accepted"
    except SystemExit as e:
        ok = "empty reason" in str(e)
        why = str(e).splitlines()[-1].strip()
    ok_all &= ok
    rep.append("%-16s %-4s rejected: %s" % ("empty_reason", "ok" if ok else "FAIL", why))
    # the C build: every function must fail on its sequence
    passed, res, stale, det = run_flow(cb / "FD2.EXE", cb / "FD2.MAP", funcs, rec_asm,
                                       tag + "/c_build", quiet=True)
    seqfail = sorted(f for f in det if det[f]["hard"])
    ok = not passed and len(seqfail) == len(funcs)
    ok_all &= ok
    rep.append("%-16s %-4s gate=%s functions with sequence differences=%d/%d"
               % ("c_build", "ok" if ok else "FAIL", "PASS" if passed else "FAIL",
                  len(seqfail), len(funcs)))
    for f in funcs:
        h = det[f]["hard"]
        rep.append("    %-46s %s" % (f, "first: orig %s rebuild %s via %s: %s" % h[0]
                                     if h else "NO sequence difference"))
    (d / "flowtest.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
    return 0 if ok_all else 1


# Functions the unmodified asm build already reports different (trailing unreachable RET);
# filled by main() from a baseline run before run_inject judges the cases.
BASELINE_DIFF = set()


def main():
    global GHIDRA, ORIG_PROGRAM
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["cmp", "flow", "xcheck", "inject", "flowtest"])
    ap.add_argument("--rebuild-exe", default=str(WS / "build_asm" / "out" / "FD2.EXE"))
    ap.add_argument("--rebuild-map", default=str(WS / "build_asm" / "out" / "FD2.MAP"))
    ap.add_argument("--funcs")
    ap.add_argument("--tag")
    ap.add_argument("--dump")
    ap.add_argument("--exe")
    ap.add_argument("--names")
    ap.add_argument("--candidates", action="store_true")
    ap.add_argument("--records")
    ap.add_argument("--flow", action="store_true")
    ap.add_argument("--merge-build", default=str(WS / "build_asm_merge" / "out"))
    ap.add_argument("--merge-records", default=str(REC_MERGE))
    ap.add_argument("--c-build", default=str(WS / "build_c" / "out"))
    ap.add_argument("--ghidra", default=GHIDRA)
    ap.add_argument("--program", default=ORIG_PROGRAM)
    a = ap.parse_args()
    GHIDRA, ORIG_PROGRAM = a.ghidra, a.program
    if a.cmd == "cmp":
        funcs = a.funcs.split(";") if a.funcs else default_funcs()
        res, agree = run_cmp(a.rebuild_exe, a.rebuild_map, funcs, a.tag or "cmp")
        return 0 if agree and all(all(v) for v in res.values()) else 1
    if a.cmd == "flow":
        funcs = a.funcs.split(";") if a.funcs else default_funcs()
        passed, _, _, _ = run_flow(a.rebuild_exe, a.rebuild_map, funcs, a.records, a.tag or "flow")
        return 0 if passed else 1
    if a.cmd == "xcheck":
        return run_xcheck(a.dump, a.exe, set(a.names.split(";")) if a.names else None,
                          a.candidates, a.tag or "xcheck")
    if a.cmd == "inject":
        tag = a.tag or "inject"
        res, _ = run_cmp(a.rebuild_exe, a.rebuild_map, default_funcs(), tag + "_baseline", quiet=True)
        BASELINE_DIFF.update(f for f, v in res.items() if not all(v))
        print("baseline (unmodified asm build) different: %s" % (sorted(BASELINE_DIFF) or "none"))
        if a.flow:
            return run_inject(tag, a.records or str(REC_ASM), a.merge_build,
                              a.merge_records)
        return run_inject(tag)
    if a.cmd == "flowtest":
        return run_flowtest(a.tag or "flowtest", a.records or str(REC_ASM), a.merge_build,
                            a.merge_records, a.c_build)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""func_io.py -- input/output differential of single function calls: the same real inputs are
placed in the same buffers on the original FD2.EXE and on a rebuild, the calls of each case are
made, and everything observable is compared case by case -- the status, EAX, the callee-saved
registers, the ESP change, the buffers' contents, the other bytes written, the OUTs (port, size
and value, in order) and the named globals.
A returned pointer and a judged pointer field are compared as layout-independent tokens; data the
original and src/ name differently gets one token from the judge (`same`), checked byte by byte.
Built for the portable C versions of the hand-assembly functions (ADR 0001), whose instruction
counts are not meant to match: the instruction count is printed, never compared.

  snap   take the timing snapshots of tools/timing (into workspace/func_io/snap/)
  run    build the spec's cases from the original's snapshot and compare two or more sides

Cases come from real data only: the calls one driver call (a frame) of the original makes, logged
with tools/timing/CallCount.java with every argument as a value, the bytes behind their pointers
copied out of the original's snapshot into buffers, the destinations redirected to zeroed
buffers; or explicit cases on real files and snapshot bytes. Buffers are outside the guest RAM
(tools/emu's test buffers), so the inputs are the same bytes at the same addresses on every side
whatever its layout. Every side runs every case from its own snapshot of the same state
(tools/timing's checks), and every case starts from that snapshot again (FuncIo.java).

The inputs must be controlled: a case fails when it reads RAM no name covers, reads buffer bytes
it did not provide, or reads game data (data_fd2_) whose value differs between the sides; so does
one that writes past the RAM outside the buffers it declares, where nothing is compared. The one
unnamed RAM a function may be given is the BIOS data area: a case sets its bytes itself (`bda`),
the same bytes at the same address on every side, so they are provided input like a buffer's.
A case may also set bytes of a game global (`set`): state the snapshots of the sides do not share
(a counter a timer advances) is then the same input on every side, written under its name.

The original's side comes from the shared cache: its snapshots (tools/emu/battlesnap.py), its log
(tools/timing's callcount) and its FuncIo.java output (tools/emu/origout.py, namespace
OUT_NAMESPACE, case names kept as their order and global names as their order of first
appearance). --both runs the original too, neither reading nor keeping a log or an output.

Spec: the first ```funcio block of a markdown file (format in tools/func_io/spec.md).

Usage:
  python tools/func_io/func_io.py snap [--sides orig,rebuild] [--chapters 2] [--jobs 3]
  python tools/func_io/func_io.py run SPEC.md [--sides orig,rebuild] [--both]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "timing"))
import timing as T  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import wlink_map  # noqa: E402  (the reader of the map's symbol lines)

E, O, snapshot = T.E, T.O, T.snapshot

WORK = REPO / "workspace" / "func_io"
SNAP = WORK / "snap"
FUNCIO = HERE / "FuncIo.java"
MARKER = "FuncIo cases="
# the shared cache's namespace of the original's FuncIo.java output
OUT_NAMESPACE = "funcio_original"
RAM_SIZE, BUF_STRIDE = T.RAM_SIZE, T.BUF_STRIDE
GAME_PREFIX = E.GAME_PREFIX
# callee-saved registers as FuncIo.java sets them before every call
SAVED = ("EBX", "ESI", "EDI", "EBP")
SAVED_IN = (0x11111111, 0x22222222, 0x33333333, 0x44444444)
NUM = r"(?:0x[0-9A-Fa-f]+|\d+)"
NAME = r"[A-Za-z_$][\w$]*"
# `returns FN pointer`: EAX is a pointer, compared as its layout-independent token; any other
# `returns` is the number of low bits compared (tools/emu's RETURN_BITS)
POINTER = "pointer"
# the BIOS data area (tools/timing)
BDA_LO, BDA_HI = T.BDA_LO, T.BDA_HI
# an LE object is loaded in whole pages
PAGE = 0x1000
RETURN_KINDS = dict(E.RETURN_BITS, pointer=POINTER)


# --- spec ------------------------------------------------------------------------------------

@dataclass
class From:
    fn: str
    args: list                      # per argument: ("value",) / ("zero",) / ("copy", length)


@dataclass
class CaseSpec:
    name: str
    bufs: dict = field(default_factory=dict)    # index -> ("zero",) / ("empty",) / ("file", path) / ("snap", length, expr)
    # ("call", fn, [arg]) / ("dat", path, index, buf) / ("ani", path, index, buf, fn) /
    # ("bda", address, bytes) / ("set", global, offset, bytes)
    steps: list = field(default_factory=list)


@dataclass
class Spec:
    snapshot: tuple = None                       # (state, chapter)
    logs: list = field(default_factory=list)     # (fn, [timing expression])
    froms: list = field(default_factory=list)    # From
    varies: dict = field(default_factory=dict)   # fn -> [(arg index, value)]
    returns: dict = field(default_factory=dict)  # fn -> bits (0 = void) or POINTER
    globals: list = field(default_factory=list)  # (name, length)
    pointers: set = field(default_factory=set)   # (name, offset) of 32-bit pointer fields
    # (token, length, (original's name, offset), (builds' name, offset)): the same data under
    # other names on the two kinds of side
    sames: list = field(default_factory=list)
    cases: list = field(default_factory=list)    # CaseSpec
    maxsteps: int = 20_000_000


CALL_ARG = re.compile(r"^(?:%s|buf\d+)(?:\+(?:%s|buf\d+))*$" % (NUM, NUM))


def parse_spec(md: str, where: str) -> Spec:
    m = re.search(r"^```funcio\n(.*?)^```", md, re.S | re.M)
    if not m:
        raise ValueError("%s: no ```funcio block" % where)
    spec = Spec()
    case = None
    for n, raw in enumerate(m.group(1).splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        f = line.split()
        try:
            key = f[0]
            if key == "snapshot":
                if spec.snapshot:
                    raise ValueError("one snapshot")
                if len(f) == 2 and T.SS.is_state_spec(f[1]):
                    T.SS.load(f[1])                 # a state snapshot taken to order
                    spec.snapshot = (f[1], 0)
                    continue
                if len(f) != 3 or f[1] not in T.STATES:
                    raise ValueError("one snapshot STATE CHAPTER (STATE: %s) or snapshot SPEC.md"
                                     % "|".join(T.STATES))
                ch = E.chapters(f[2])
                if len(ch) != 1:
                    raise ValueError("one chapter")
                spec.snapshot = (f[1], ch[0])
            elif key == "log":
                if len(f) < 2:
                    raise ValueError("log FUNCTION ARG...")
                for x in f[2:]:
                    T.check_expr(x)
                spec.logs.append((f[1], f[2:]))
            elif key == "from":
                if len(f) < 2 or any(x.fn == f[1] for x in spec.froms):
                    raise ValueError("from FUNCTION ARGSPEC..., once per function")
                args = []
                for x in f[2:]:
                    if x in ("value", "zero"):
                        args.append((x,))
                    elif re.match(r"^copy:%s$" % NUM, x) and int(x[5:], 0) > 0:
                        args.append(("copy", int(x[5:], 0)))
                    else:
                        raise ValueError("bad argument spec %r (value, zero, copy:LEN)" % x)
                spec.froms.append(From(f[1], args))
            elif key == "vary":
                if len(f) < 4 or not f[2].isdigit():
                    raise ValueError("vary FUNCTION ARGINDEX VALUE...")
                spec.varies.setdefault(f[1], []).extend((int(f[2]), int(v, 0)) for v in f[3:])
            elif key == "returns":
                if len(f) != 3 or f[2] not in RETURN_KINDS or f[1] in spec.returns:
                    raise ValueError("returns FUNCTION %s, once per function" % "|".join(RETURN_KINDS))
                spec.returns[f[1]] = RETURN_KINDS[f[2]]
            elif key == "global":
                if len(f) != 3 or not re.match(r"^%s$" % NAME, f[1]) or int(f[2], 0) <= 0:
                    raise ValueError("global NAME LENGTH")
                spec.globals.append((f[1], int(f[2], 0)))
            elif key == "pointer":
                mm = re.match(r"^(%s)\+(%s)$" % (NAME, NUM), f[1]) if len(f) in (2, 3) else None
                if not mm:
                    raise ValueError("pointer NAME+OFFSET [COUNT]")
                cnt = int(f[2], 0) if len(f) == 3 else 1
                for i in range(cnt):
                    spec.pointers.add((mm.group(1), int(mm.group(2), 0) + 4 * i))
            elif key == "same":
                ends = [re.match(r"^(%s)(?:\+(%s))?$" % (NAME, NUM), x) for x in f[3:]]
                if len(f) != 5 or not re.match(r"^%s$" % NAME, f[1]) or not all(ends) \
                        or not re.match(r"^%s$" % NUM, f[2]) or int(f[2], 0) <= 0 \
                        or any(x[0] == f[1] for x in spec.sames):
                    raise ValueError("same TOKEN LENGTH ORIGINAL[+OFFSET] BUILD[+OFFSET], once per token")
                spec.sames.append((f[1], int(f[2], 0)) + tuple(
                    (m.group(1), int(m.group(2) or "0", 0)) for m in ends))
            elif key == "case":
                if len(f) != 2 or not re.match(r"^[\w.-]+$", f[1]) or any(c.name == f[1] for c in spec.cases):
                    raise ValueError("case NAME (letters, digits, _ . -; unique)")
                case = CaseSpec(f[1])
                spec.cases.append(case)
            elif key in ("buf", "call", "dat", "ani", "bda", "set"):
                if case is None:
                    raise ValueError("%s outside a case" % key)
                if key == "buf":
                    if len(f) < 3 or not re.match(r"^\d+$", f[1]) or int(f[1]) in case.bufs:
                        raise ValueError("buf N zero | empty | file PATH | snap LEN EXPR, once per N")
                    i = int(f[1])
                    if f[2] in ("zero", "empty") and len(f) == 3:
                        case.bufs[i] = (f[2],)
                    elif f[2] == "file" and len(f) == 4:
                        case.bufs[i] = ("file", f[3])
                    elif f[2] == "snap" and len(f) == 5 and int(f[3], 0) > 0:
                        T.check_expr(f[4])
                        case.bufs[i] = ("snap", int(f[3], 0), f[4])
                    else:
                        raise ValueError("buf N zero | empty | file PATH | snap LEN EXPR")
                elif key == "call":
                    if len(f) < 2 or not all(CALL_ARG.match(x) for x in f[2:]):
                        raise ValueError("call FUNCTION ARG... (ARG: numbers and bufN joined by +)")
                    case.steps.append(("call", f[1], f[2:]))
                elif key in ("bda", "set"):
                    case.steps.append(T.parse_bytes_step(key, f))
                elif key == "dat":
                    if len(f) != 4 or not re.match(r"^buf\d+$", f[3]):
                        raise ValueError("dat PATH INDEX bufN")
                    case.steps.append(("dat", f[1], int(f[2], 0), int(f[3][3:])))
                else:
                    if len(f) != 5 or not re.match(r"^buf\d+$", f[3]):
                        raise ValueError("ani PATH INDEX bufN FUNCTION")
                    case.steps.append(("ani", f[1], int(f[2], 0), int(f[3][3:]), f[4]))
            elif key == "maxsteps":
                spec.maxsteps = int(f[1], 0)
            else:
                raise ValueError("unknown key %r" % key)
        except (ValueError, IndexError) as e:
            raise ValueError("%s: funcio line %d: %s" % (where, n, e)) from None
    if spec.snapshot is None:
        raise ValueError("%s: needs a snapshot" % where)
    if bool(spec.logs) != bool(spec.froms):
        raise ValueError("%s: log and from go together" % where)
    if not spec.froms and not spec.cases:
        raise ValueError("%s: no cases (from or case)" % where)
    froms = {x.fn: x for x in spec.froms}
    for fn, vs in spec.varies.items():
        if fn not in froms:
            raise ValueError("%s: vary %s without from" % (where, fn))
        for i, _ in vs:
            if not 0 <= i < len(froms[fn].args) or froms[fn].args[i][0] != "value":
                raise ValueError("%s: vary %s arg%d is not a value argument" % (where, fn, i))
    for c in spec.cases:
        if not any(s[0] in ("call", "ani") for s in c.steps):
            raise ValueError("%s: case %s calls nothing" % (where, c.name))
        used = set()
        for s in c.steps:
            if s[0] == "call":
                for x in s[2]:
                    used |= {int(t[3:]) for t in x.split("+") if t.startswith("buf")}
            elif s[0] in ("dat", "ani"):
                used.add(s[3])
        if used - set(c.bufs):
            raise ValueError("%s: case %s uses undeclared buffers %s" % (where, c.name, sorted(used - set(c.bufs))))
    return spec


def buf_addr(i: int) -> int:
    return RAM_SIZE + i * BUF_STRIDE


def call_arg(text: str) -> int:
    return sum(buf_addr(int(t[3:])) if t.startswith("buf") else int(t, 0)
               for t in text.split("+")) & 0xFFFFFFFF


# --- cases -----------------------------------------------------------------------------------

@dataclass
class Case:
    """A case with every input resolved to bytes and every argument to a number."""
    name: str
    fn: str                                      # the function the case is about (its last call)
    bufs: dict                                   # index -> (kind, content bytes); kind zero / empty / data
    # ("load", addr, bytes) / ("call", fn, [int]) / ("set", global, offset, bytes): the bytes
    # loaded at the global's address on each side
    steps: list


def logged_calls(spec: Spec, snap: T.Snap, out_dir: Path, both: bool = False) -> dict:
    """fn -> [[argument values]] of every call of the `from` functions the log driver calls make
    on the original's snapshot, in call order. The log comes from the shared cache unless both
    (tools/timing's callcount)."""
    tspec = T.Spec(snapshots=[spec.snapshot], steps=[("call", fn, a) for fn, a in spec.logs],
                   tracks={x.fn: ["arg%d:v" % i for i in range(len(x.args))] for x in spec.froms},
                   maxsteps=spec.maxsteps)
    out, job = out_dir / "log.tsv", out_dir / "log.job"
    n, renders = T.write_job(tspec, snap, out, job)
    T.callcount(snap, job, both)
    log = T.read_output(out, snap, renders)
    bad = [d["status"] for d in log["drivers"] if d["status"] != "ok"]
    if bad or len(log["drivers"]) != n or log["open"]:
        raise RuntimeError("log on the original: drivers %d/%d, not ok %s, open %s"
                           % (len(log["drivers"]), n, bad, log["open"]))
    calls = {x.fn: [] for x in spec.froms}
    for c in log["calls"]:
        calls[c["fn"]].append([int(v, 16) for v in c["fp"].split(",")] if c["fp"] else [])
    return calls


def snap_bytes(snap: T.Snap, addr: int, length: int, what: str) -> bytes:
    """`length` bytes of the original's snapshot at a pointer; cut at the end of the RAM."""
    if not 0x1000 <= addr < RAM_SIZE:
        raise ValueError("%s: 0x%X is not a RAM address of the snapshot" % (what, addr))
    return snap.ram[addr:min(addr + length, RAM_SIZE)]


def initial_loads(bufs: dict) -> list:
    """The load steps that put the buffers' contents in place before the first call."""
    return [("load", buf_addr(i), d) for i, (_, d) in sorted(bufs.items()) if d]


def build_cases(spec: Spec, snap: T.Snap, out_dir: Path, both: bool = False) -> list:
    cases, seen = [], set()

    def add(name, fn, bufs, args):
        key = (fn, tuple(args), tuple((i, k, hashlib.sha1(d).hexdigest()) for i, (k, d) in sorted(bufs.items())))
        if key in seen:
            return False
        seen.add(key)
        cases.append(Case(name, fn, bufs, initial_loads(bufs) + [("call", fn, list(args))]))
        return True

    if spec.froms:
        logged = logged_calls(spec, snap, out_dir, both)
        uncalled = [x.fn for x in spec.froms if not logged[x.fn]]
        if uncalled:
            raise ValueError("the log's driver calls never call the from function(s) %s"
                             % ", ".join(uncalled))
        for x in spec.froms:
            k = 0
            for vals in logged[x.fn]:
                if len(vals) != len(x.args):
                    raise ValueError("%s: logged %d arguments, from lists %d" % (x.fn, len(vals), len(x.args)))
                bufs, args = {}, []
                for a, v in zip(x.args, vals):
                    if a[0] == "value":
                        args.append(v)
                        continue
                    i = len(bufs)
                    bufs[i] = ("zero", b"") if a[0] == "zero" else \
                        ("data", snap_bytes(snap, v, a[1], "%s argument %d" % (x.fn, len(args))))
                    args.append(buf_addr(i))
                name = "%s#%d" % (x.fn, k)
                if not add(name, x.fn, bufs, args):
                    continue
                k += 1
                for i, v in spec.varies.get(x.fn, []):
                    va = list(args)
                    va[i] = v
                    add("%s:arg%d=%x" % (name, i, v), x.fn, bufs, va)
    for c in spec.cases:
        bufs = {}
        for i, b in sorted(c.bufs.items()):
            if b[0] in ("zero", "empty"):
                bufs[i] = (b[0], b"")
            elif b[0] == "file":
                bufs[i] = ("data", T.shared_cache.repo_file(b[1]).read_bytes())
            else:
                a = T.eval_expr(b[2], snap.lin, snap.dword, snap.frame_arg)
                bufs[i] = ("data", snap_bytes(snap, a, b[1], "case %s buf%d" % (c.name, i)))
            if len(bufs[i][1]) > BUF_STRIDE:
                raise ValueError("case %s buf%d: %d bytes do not fit a buffer" % (c.name, i, len(bufs[i][1])))
        steps = initial_loads(bufs)
        fn = None
        for s in c.steps:
            if s[0] == "call":
                steps.append(("call", s[1], [call_arg(x) for x in s[2]]))
                fn = s[1]
            elif s[0] == "bda":
                # loaded at the address itself: FuncIo.java counts loaded bytes as provided (a
                # read of them is no live-in) and puts the snapshot's bytes back after the case
                steps.append(("load", s[1], s[2]))
            elif s[0] == "set":
                steps.append(s)             # each side has its own address (write_job)
            elif s[0] == "dat":
                _, path, index, buf = s
                data = T.dat_resource(T.shared_cache.repo_file(path), index)
                if len(data) > BUF_STRIDE:
                    raise ValueError("case %s: %s resource %d: %d bytes do not fit a buffer"
                                     % (c.name, path, index, len(data)))
                if data:
                    steps.append(("load", buf_addr(buf), data))
            else:
                _, path, index, buf, f = s
                for chunks, raw in T.ani_frames(T.shared_cache.repo_file(path), index):
                    if raw:                 # a frame may carry no raw bytes
                        steps.append(("load", buf_addr(buf), raw))
                    steps.append(("call", f, [chunks, buf_addr(buf)]))
                fn = f
        cases.append(Case(c.name, fn, bufs, steps))
    return cases


# --- one side --------------------------------------------------------------------------------

def map_statics(map_path, exe: Path) -> list:
    """[(static start, end, name)] of the map's static symbols (wlink `option statics`, mark 's'),
    each up to the next map symbol of its object. tools/emu/symbols.py leaves them out; here they
    only name bytes that belong to no game global (a C version's file-scope state). The lines are
    read by tools/fd2_build/wlink_map.py: a static the C++ compiler named is taken by its
    identifier."""
    if map_path is None:
        return []
    objs = {o.number: o for o in snapshot.le_objects(exe)}
    syms = []
    for m, _module in wlink_map.symbols(Path(map_path).read_text(encoding="latin-1")):
        o = objs.get(m.seg)
        if o is None or m.off >= o.size:
            continue
        syms.append((o.base + m.off, m.static, m.name, o.base + o.size))
    syms.sort()
    out = []
    for k, (a, st, name, end) in enumerate(syms):
        if st:
            nxt = next((b for b, *_ in syms[k + 1:] if b > a), end)
            out.append((a, min(nxt, end), name))
    return out


class Side:
    """One side's snapshot, with the names of its bytes."""

    def __init__(self, name: str, snap: T.Snap, statics: list, spec: Spec):
        self.name, self.snap, self.statics, self.spec = name, snap, statics, spec
        self._sames = None

    def named(self, name: str) -> int:
        """The linear address of a global of this side or, on a build, of the one file-scope
        static of that name in its map."""
        try:
            return self.snap.lin(name)
        except KeyError:
            at = sorted({a for a, _, n in self.statics if n == name})
            if len(at) != 1:
                raise ValueError("%s: %r is no global and %s" % (
                    self.name, name, "no static" if not at else "%d statics" % len(at))) from None
            return self.snap.layout.to_linear(at[0])

    def sames(self) -> list:
        """[(token, linear start, length)] of the spec's `same` data on this side."""
        if self._sames is None:
            k = 2 if self.name == "orig" else 3
            self._sames = [(x[0], self.named(x[k][0]) + x[k][1], x[1]) for x in self.spec.sames]
        return self._sames

    def token(self, v: int) -> str:
        """A pointer value as a layout-independent token: into the judge's `same` data, the
        data's token and the offset in it; else the snapshot's own (name and offset)."""
        for tok, lo, ln in self.sames():
            if lo <= v < lo + ln:
                return "&same:%s+%x" % (tok, v - lo)
        return self.snap.token(v)

    def classify(self, lin: int) -> tuple:
        """(class, name, offset); class game | other | unnamed."""
        st = self.snap.layout.to_static(lin)
        if st is None:
            return "unnamed", "lin:%x" % lin, 0
        if st[0] == 1:
            nm = self.snap.syms.function(st[1])
            return "unnamed", "code:%s+%x" % nm if nm else "code:%x" % st[1], 0
        nm = self.snap.syms.name(st[1])
        if nm is not None:
            return ("game" if nm[0].startswith(GAME_PREFIX) else "other"), nm[0], nm[1]
        for a, e, n in self.statics:
            if a <= st[1] < e:
                return "other", "static:" + n, st[1] - a
        return "unnamed", "lin:%x" % lin, 0

    def normalise(self, raw: dict) -> tuple:
        """{lin: byte} -> ({key: value} of game and unnamed bytes, Counter of other names, set
        of unnamed keys); judged pointer fields read or written whole become tokens."""
        named, other, unnamed = {}, Counter(), set()
        for lin, v in raw.items():
            c, n, o = self.classify(lin)
            if c == "other":
                other[n] += 1
                continue
            key = (n, o) if c == "game" else (n, 0)
            named[key] = "%02X" % v
            if c == "unnamed":
                unnamed.add(n)
        for n, o in self.spec.pointers:
            ks = [(n, o + k) for k in range(4)]
            if all(k in named for k in ks):
                v = int("".join(named[k] for k in reversed(ks)), 16)
                for k in ks:
                    del named[k]
                named[(n, o)] = self.token(v)
        return named, other, unnamed

    def initial(self, key: tuple):
        """The snapshot's value at a game location (name, offset), as normalise renders it, or
        None when this side has no such location."""
        name, off = key
        try:
            lin = self.snap.lin(name) + off
        except KeyError:
            return None
        st = self.snap.layout.to_static(lin)
        if st is None or self.snap.syms.name(st[1]) != (name, off):
            return None
        if key in self.spec.pointers:
            return self.token(self.snap.dword(lin))
        return "%02X" % self.snap.ram[lin]


def code_span(code) -> tuple:
    """[lo, hi) of the code object at run time, to the end of its last page: the loader gives an
    object whole pages, and the emulator decodes an instruction from more bytes than it is long,
    so the RET that ends the object reads the zero bytes after it."""
    lo = code.runtime_base
    return lo, lo + -(-code.size // PAGE) * PAGE


def write_job(side: Side, cases: list, spec: Spec, inputs: Path, out: Path, job: Path) -> None:
    snap = side.snap
    lo, hi = snap.dword(snap.lin("stack_low")), snap.dword(snap.lin("stack_top"))
    esp = (hi - E.ESP_MARGIN) & ~0xF
    if not lo < esp < hi:
        raise ValueError("%s: stack [0x%X,0x%X) too small" % (side.name, lo, hi))
    code = snap.code()
    lines = ["ram %s" % snap.ram_path.as_posix(), "out %s" % out.as_posix(), "esp %x" % esp,
             "maxsteps %d" % spec.maxsteps, "norecord %x %x" % (lo, hi),
             "norecord %x %x" % code_span(code)]
    entries = {}
    peeks = [(snap.lin(n), ln, n) for n, ln in spec.globals]
    for c in cases:
        lines.append("case %s" % c.name)
        for i, (kind, _) in sorted(c.bufs.items()):
            if kind == "zero":
                lines.append("input %x %x" % (buf_addr(i), BUF_STRIDE))
            lines.append("hash %x %x" % (buf_addr(i), BUF_STRIDE))
        for s in c.steps:
            if s[0] in ("load", "set"):
                data = s[-1]
                at = s[1] if s[0] == "load" else T.set_address(snap, s[1], s[2], len(data))
                p = inputs / (hashlib.sha1(data).hexdigest() + ".bin")
                if not p.exists():
                    p.write_bytes(data)
                lines.append("load %x %s" % (at, p.as_posix()))
            else:
                if s[1] not in entries:
                    entries[s[1]] = snap.lin(s[1])
                lines.append("call %x %s" % (entries[s[1]], ",".join("%x" % v for v in s[2]) or "-"))
        for a, ln, n in peeks:
            lines.append("peek %x %x %s" % (a, ln, n))
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")


def canonical_job(body: str) -> tuple:
    """tools/emu/origout canonical form of a FuncIo.java job: case names become their order
    (c0, c1, ...) and global names their order of first appearance (@g0, @g1, ...), so the
    result does not depend on function or global names; in the fingerprint an input file is its
    content's sha256, not its path. restore puts back this job's names."""
    cases, globs, order, run, fp = {}, {}, {}, [], []
    for line in body.splitlines():
        f = line.split(" ")
        if f[0] == "case":
            ph = "c%d" % len(cases)
            cases[ph] = f[1]
            f[1] = ph
        elif f[0] == "peek":
            # every case repeats the same peeks: number them by first appearance, so that two
            # names at one address stay apart
            ph = order.setdefault((f[1], f[2], f[3]), "@g%d" % len(order))
            globs[ph] = f[3]
            f[3] = ph
        run.append(" ".join(f))
        if f[0] == "load":
            f[2] = hashlib.sha256(Path(f[2]).read_bytes()).hexdigest()
        fp.append(" ".join(f))

    def restore(text: str) -> str:
        out = []
        for line in text.splitlines(keepends=True):
            f = line.split("\t")
            for i, names in ((1, cases), (2, globs)) if f[0] == "G" else ((1, cases),):
                v = f[i].rstrip("\n")
                f[i] = names[v] + f[i][len(v):]
            out.append("\t".join(f))
        return "".join(out)
    return "\n".join(run) + "\n", "\n".join(fp) + "\n", restore


def read_output(path: Path) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] == "K":
            out[f[1]] = {"calls": [], "W": {}, "R": {}, "P": None, "X": None, "G": {}, "O": []}
            continue
        r = out[f[1]]
        if f[0] == "C":
            r["calls"].append({"status": f[3], "eax": int(f[4], 16),
                               "saved": [int(x, 16) for x in f[5:9]], "esp": int(f[9]),
                               "steps": int(f[10]), "hashes": [] if f[11] == "-" else f[11].split(",")})
        elif f[0] in ("W", "R"):
            r[f[0]] = E.parse_stretches(f[2])
        elif f[0] in ("P", "X"):
            r[f[0]] = (int(f[2]), None if f[3] == "-" else int(f[3], 16))
        elif f[0] == "G":
            r["G"][f[2]] = f[3]
        elif f[0] == "O":
            # (port, operand size in bytes, value) of every OUT, in order
            r["O"] = [] if f[2] == "-" else [
                (int(a, 16), int(b), int(c, 16)) for a, b, c in (x.split(":") for x in f[2].split(";"))]
        else:
            raise ValueError("%s: bad line %r" % (path, line[:120]))
    return out


def check_sames(spec: Spec, sides: dict) -> None:
    """The judge's `same` declarations hold: on every side the bytes are inside the snapshot and
    equal the original's. Raises ValueError otherwise."""
    base = sides["orig"]
    for (tok, lo, ln), decl in zip(base.sames(), spec.sames):
        want = base.snap.ram[lo:lo + ln]
        if len(want) != ln:
            raise ValueError("same %s: [0x%X,+0x%X) runs past the original's RAM" % (tok, lo, ln))
        for n, s in sides.items():
            if n == "orig":
                continue
            at = dict((t, a) for t, a, _ in s.sames())[tok]
            got = s.snap.ram[at:at + ln]
            if got != want:
                d = next((i for i, (x, y) in enumerate(zip(want, got)) if x != y), min(len(want), len(got)))
                raise ValueError("same %s: %s+%x on orig and %s+%x on %s are not the same data "
                                 "(first difference at +0x%X)" % (tok, decl[2][0], decl[2][1],
                                                                  decl[3][0], decl[3][1], n, d))


# --- compare ---------------------------------------------------------------------------------

def call_fields(case: Case, rec: dict, spec: Spec, side: Side) -> dict:
    """The compared fields of one side's record of a case. EAX of a function that returns a
    pointer is the token of the address on this side, as a judged pointer field in memory is
    (Side.normalise)."""
    fields = {"calls": str(len(rec["calls"]))}
    calls = [s for s in case.steps if s[0] == "call"]
    for i, c in enumerate(rec["calls"]):
        p = "call%d." % i
        fields[p + "status"] = c["status"]
        bits = spec.returns.get(calls[i][1], 32)
        if bits == POINTER:
            fields[p + "eax"] = side.token(c["eax"])
        elif bits:
            fields[p + "eax"] = "%x" % (c["eax"] & ((1 << bits) - 1))
        for r, v, v0 in zip(SAVED, c["saved"], SAVED_IN):
            fields[p + r] = "kept" if v == v0 else "%x" % v
        fields[p + "esp"] = str(c["esp"])
        for (i_b, _), h in zip(sorted(case.bufs.items()), c["hashes"]):
            fields[p + "buf%d" % i_b] = h
    for g, v in rec["G"].items():
        fields["global:" + g] = v
    # the OUTs: how many, and each one as a field of its own (a difference names its place)
    fields["outs"] = str(len(rec["O"]))
    for i, (port, size, v) in enumerate(rec["O"]):
        fields["out%04d" % i] = "%x<-%0*x" % (port, 2 * size, v)
    return fields


MODIFY_LINE = re.compile(r"^#pragma aux (\w+) modify \[([a-z ]*)\];", re.M)


_MODIFY_CACHE = {}


def declared_modify(include: Path = None) -> dict:
    """{function: registers its prototype lets it change} from the `#pragma aux NAME modify [...]`
    lines of src/include/*.h (read once per directory)."""
    key = str(include or REPO / "src" / "include")
    if key in _MODIFY_CACHE:
        return _MODIFY_CACHE[key]
    out = _MODIFY_CACHE[key] = {}
    for h in sorted((include or REPO / "src" / "include").glob("*.h")):
        for m in MODIFY_LINE.finditer(h.read_text(encoding="latin-1")):
            out.setdefault(m.group(1), set()).update(r.upper() for r in m.group(2).split())
    return out


def unpromised(case: Case, modify: dict, asm=()) -> set:
    """The fields of call_fields that hold a register the called function's prototype lets it
    change: its callers were compiled not to rely on it. Calls of the functions in asm are left
    out (they are compared in full)."""
    calls = [s for s in case.steps if s[0] == "call"]
    return {"call%d.%s" % (i, r) for i, c in enumerate(calls) for r in SAVED
            if c[1] not in asm and r in modify.get(c[1], ())}


def c_compiled_skip(case: Case, names) -> set:
    """The register fields not compared between the sides `names`: a function compiled from C is
    compiled under its prototype's `modify` list and need not keep those registers. That is every
    function on the c side, and on the rebuild side (the production build) every function src/
    has no assembly version of (the judge's asm rows, tests/asm_align/functions.tsv). An assembly
    version is compared in full."""
    if "c" in names:
        return unpromised(case, declared_modify())
    if "rebuild" in names:
        sys.path.insert(0, str(REPO / "tools" / "asm_align"))
        import asm_align
        return unpromised(case, declared_modify(), set(asm_align.asm_functions()))
    return set()


def side_problems(case: Case, rec: dict) -> list:
    """What makes one side's run of a case invalid on its own."""
    bad = []
    ncalls = sum(1 for s in case.steps if s[0] == "call")
    if len(rec["calls"]) != ncalls or any(c["status"] != "ok" for c in rec["calls"]):
        bad.append("ran %d/%d calls, status %s" % (len(rec["calls"]), ncalls,
                                                  sorted({c["status"] for c in rec["calls"]})))
    if rec["P"][0]:
        bad.append("read %d buffer bytes the case did not provide (first 0x%X)" % rec["P"])
    if rec["X"][0]:
        bad.append("wrote %d bytes past the RAM outside the case's buffers (first 0x%X)" % rec["X"])
    return bad


def compare_case(case: Case, spec: Spec, a: Side, b: Side, ra: dict, rb: dict) -> dict:
    fa, fb = call_fields(case, ra, spec, a), call_fields(case, rb, spec, b)
    wa, oa, ua = a.normalise(ra["W"])
    wb, ob, ub = b.normalise(rb["W"])
    for k, v in wa.items():
        fa["write:%s+%x" % k] = v
    for k, v in wb.items():
        fb["write:%s+%x" % k] = v
    skip = c_compiled_skip(case, (a.name, b.name))
    diffs = [(k, fa.get(k), fb.get(k)) for k in sorted(set(fa) | set(fb))
             if fa.get(k) != fb.get(k) and k not in skip]
    problems = ["%s: %s" % (s.name, p) for s, r in ((a, ra), (b, rb)) for p in side_problems(case, r)]
    # inputs: every live-in byte must be game data both sides agree on (or a non-game name)
    ia, oia, uia = a.normalise(ra["R"])
    ib, oib, uib = b.normalise(rb["R"])
    for s, u in ((a, uia), (b, uib)):
        if u:
            problems.append("%s: read RAM no name covers: %s" % (s.name, " ".join(sorted(u)[:6])))
    unmatched = 0
    for k in sorted(set(ia) | set(ib)):
        if k[0].startswith("lin:") or k[0].startswith("code:"):
            continue
        va = ia.get(k, a.initial(k))
        vb = ib.get(k, b.initial(k))
        if va is None or vb is None:
            unmatched += 1
        elif va != vb:
            problems.append("input %s+%x: %s | %s" % (k[0], k[1], va, vb))
    return {"same": not diffs and not problems, "diffs": diffs, "problems": problems,
            "steps": [[c["steps"] for c in ra["calls"]], [c["steps"] for c in rb["calls"]]],
            "other_writes": [dict(oa), dict(ob)], "other_reads": [dict(oia), dict(oib)],
            "unmatched_inputs": unmatched}


# --- run -------------------------------------------------------------------------------------

def run(spec: Spec, side_names: list, out_dir: Path, snap_dir: Path = SNAP,
        both: bool = False) -> dict:
    """Build the cases on the original's snapshot, run them on every side, compare every side
    with the first one. The original's log and FuncIo.java output come from the shared cache
    unless both; the report's 'original' says how its output was got."""
    if side_names[0] != "orig":
        raise ValueError("the first side must be orig: the cases come from its snapshot")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    inputs = out_dir / "inputs"
    inputs.mkdir(parents=True)
    state, ch = spec.snapshot
    stored = {n: T.stored_side(n, snap_dir, "func_io.py snap") for n in side_names}
    syms = T.side_symbols(stored, out_dir)
    sides = {n: Side(n, T.Snap(n, state, ch, stored[n][0], syms[n], snap_dir),
                     map_statics(stored[n][1], stored[n][0]), spec) for n in side_names}
    check_sames(spec, sides)
    cases = build_cases(spec, sides["orig"].snap, out_dir, both)
    if not cases:
        raise RuntimeError("no cases")
    recs, original = {}, None
    for k, (n, s) in enumerate(sides.items(), 1):
        out, job = out_dir / (n + ".tsv"), out_dir / (n + ".job")
        write_job(s, cases, spec, inputs, out, job)
        if n == "orig":
            how = original = O.run(FUNCIO, MARKER, OUT_NAMESPACE, T.snap_name(*spec.snapshot),
                                   s.snap.ram, job, E.post_script, canonical_job, both)
        else:
            how = "run"
            O.run_script(E.post_script, FUNCIO, job, MARKER)
        recs[n] = read_output(out)
        if list(recs[n]) != [c.name for c in cases]:
            raise RuntimeError("%s: FuncIo.java returned other cases" % n)
        print("%d/%d %s (%s): %d cases, %d steps" % (k, len(sides), n, how, len(cases), sum(
            c["steps"] for r in recs[n].values() for c in r["calls"])), flush=True)
    base = side_names[0]
    report = {"snapshot": T.snap_name(*spec.snapshot), "sides": side_names, "original": original,
              "cases": [c.name for c in cases], "compare": {}, "functions": {}}
    ok = True
    for o in side_names[1:]:
        rows, fns = {}, {}
        for c in cases:
            r = compare_case(c, spec, sides[base], sides[o], recs[base][c.name], recs[o][c.name])
            rows[c.name] = r
            g = fns.setdefault(c.fn, {"cases": 0, "same": 0, "steps": [[None, None], [None, None]]})
            g["cases"] += 1
            g["same"] += r["same"]
            for i in (0, 1):
                t = sum(r["steps"][i])
                lo, hi = g["steps"][i]
                g["steps"][i] = [t if lo is None else min(lo, t), t if hi is None else max(hi, t)]
            ok = ok and r["same"]
        report["compare"][o] = rows
        report["functions"][o] = fns
    report["ok"] = ok
    (out_dir / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report


def print_report(rep: dict) -> None:
    base = rep["sides"][0]
    for o, rows in rep["compare"].items():
        print("%s vs %s (%s):" % (base, o, rep["snapshot"]))
        for name, r in rows.items():
            print("  %-56s %s  steps %d / %d" % (name, "SAME" if r["same"] else "DIFF",
                                                sum(r["steps"][0]), sum(r["steps"][1])))
            for k, x, y in r["diffs"]:
                print("      %s: %s | %s" % (k, x, y))
            for p in r["problems"]:
                print("      ! %s" % p)
        for fn, g in rep["functions"][o].items():
            print("  %-44s %d/%d cases same; steps %s..%s / %s..%s" % (
                fn, g["same"], g["cases"], g["steps"][0][0], g["steps"][0][1],
                g["steps"][1][0], g["steps"][1][1]))
    print("OK" if rep["ok"] else "FAIL")


def snap_sides(text: str) -> list:
    """The sides of `snap --sides`: ';'-separated when there is one, else ','-separated; a
    NAME=EXE,MAP given alone is one side, its comma no separator."""
    if ";" in text or "=" in text.split(",")[0]:
        return text.split(";")
    return text.split(",")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("snap")
    p.add_argument("--sides", default="orig,rebuild",
                   help="orig, rebuild, c, or NAME=EXE,MAP (with others: ';'-separated)")
    p.add_argument("--chapters", default="2")
    p.add_argument("--jobs", type=int, default=3)
    p = sub.add_parser("run")
    p.add_argument("spec", type=Path)
    p.add_argument("--sides", default="orig,rebuild", help="orig first: the reference")
    p.add_argument("--both", action="store_true",
                   help="run the original too instead of taking its output from the shared cache")
    a = ap.parse_args(argv)
    if a.cmd == "snap":
        failed = T.snap(E.chapters(a.chapters), snap_sides(a.sides), a.jobs, snap_dir=SNAP)
        for f in failed:
            print("FAIL", f)
        return 1 if failed else 0
    spec = parse_spec(a.spec.read_text(encoding="utf-8"), str(a.spec))
    sides = a.sides.split(",")
    if len(sides) < 2:
        raise SystemExit("run needs two sides or more")
    rep = run(spec, sides, WORK / "out" / a.spec.stem, both=a.both)
    print_report(rep)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

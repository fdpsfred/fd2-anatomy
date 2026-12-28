#!/usr/bin/env python3
"""timing.py -- per-call instruction counts for hand-assembly and timing-sensitive functions: the
same driver calls run from timing snapshots of the original FD2.EXE and of a rebuild, every call of
the tracked functions is logged with its input fingerprint, and calls with the same function and
the same fingerprint must execute the same number of instructions and REP iterations.

  snap    take the timing snapshots (two states per battle-start save) and check their state
  count   run a spec's driver calls on the snapshots of two or more sides and compare the counts
  loops   evidence: the wait loops (BIOS tick, DOS time) of the original a function is called in

States: the two battle-start snapshots of tools/emu/battlesnap.py, shared with tools/emu and
tools/func_io:
  idle    after LOAD: the battle's first wait for a command
  range   after Enter: the movement range on screen (the tile-map cells carry range markers)
Each snapshot is checked when it is taken and again before every use (check_state): the chapter,
turn 1, play-active, keys read, the tile map and tile graphics pointers, and the number of marked
cells (0 when idle, more than 0 with the range shown); the BIOS tick is recorded. A snapshot that
does not hold its state fails; it is never counted on. The original's come from the shared cache
(battlesnap.original), taken only when it has none for the current inputs.

Sides: orig (the original), rebuild (the production build of src/: the hand-assembly functions'
asm versions), c (the same build with -DFD2_PORTABLE_C: their portable C versions), or NAME=EXE,MAP.
A side's snapshots belong to the EXE copied next to them (workspace/timing/snap/<side>/); snapping another
EXE under the same name discards them.

The original's CallCount.java output comes from the shared cache (tools/emu/origout.py, namespace
OUT_NAMESPACE), kept by address: the job's function names are written as placeholders (@f, @s, @t
plus the entry address) and the names of the current job are put back on reading, so a function
renamed in Ghidra keeps its result. --both runs the original too, neither reading nor keeping one.

Spec: the first ```timing block of a markdown file (format in tools/timing/spec.md).

Usage:
  python tools/timing/timing.py snap [--sides orig,rebuild] [--chapters 1-30] [--jobs 4]
  python tools/timing/timing.py count SPEC.md [--sides orig,rebuild] [--chapters 2] [--both]
  python tools/timing/timing.py loops FUNCTION [FUNCTION ...]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import json
import re
import shutil
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import capstone

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "emu"))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import battlesnap as B  # noqa: E402
import dosrun  # noqa: E402
import emu as E  # noqa: E402
import layout as L  # noqa: E402
import origout as O  # noqa: E402
import snapshot  # noqa: E402
import symbols as Y  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "state_snap"))
import frames as FR  # noqa: E402
import state_snap as SS  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import shared_cache  # noqa: E402  (spec files under the game-files folder, also in a worktree)
sys.path.insert(0, str(REPO / "tools" / "asm_align"))
import asm_align  # noqa: E402  (the reader of the gate's exception record: its tail-merge rows)

WORK = REPO / "workspace" / "timing"
SNAP = WORK / "snap"
# compile flag of the c side: selects the portable C version of every hand-assembly function
PORTABLE_C = "-DFD2_PORTABLE_C"
# the shared cache's namespace of the original's CallCount.java output
OUT_NAMESPACE = "timing_original"
CALLCOUNT = HERE / "CallCount.java"

# the snapshot states and their checks live in tools/emu/battlesnap.py, shared with emu and func_io
STATES, STATE_KEYS = B.STATES, B.STATE_KEYS
read_state, check_state = B.read_state, B.check_state
schedule_text, sha1 = B.schedule_text, B.sha1


def snap_name(state: str, ch: int) -> str:
    """File name (without extension) of a snapshot: a battle state of a chapter, or a state
    snapshot taken to order, named by its spec's path (tools/state_snap/; chapter 0)."""
    return SS.snap_name(state) if SS.is_state_spec(state) else B.snap_name(state, ch)

RAM_SIZE, BUF_STRIDE = E.RAM_SIZE, E.BUF_STRIDE
# the BIOS data area, linear [BDA_LO, BDA_HI): real-mode segment 0x40, 256 bytes (the IBM PC BIOS
# layout: keyboard buffer pointers at 0x41A / 0x41C, timer tick count at 0x46C). DOS/4GW maps
# the first megabyte linearly, so it is at the same address on every side.
BDA_LO, BDA_HI = 0x400, 0x500


# --- sides -----------------------------------------------------------------------------------

def build_side(name: str, snap_dir: Path) -> tuple:
    """(EXE, map) of a side that is built here from src/: rebuild is the production build (with
    the asm_align gate), c the same build with PORTABLE_C (not gated: its hand-assembly functions
    are by design not the original's instructions)."""
    import build_fd2
    if name == "rebuild":
        build, kw = snap_dir / "build", {}
    elif name == "c":
        build, kw = snap_dir / "build_c", {"extra_cf": PORTABLE_C, "gate": False}
    else:
        raise ValueError("unknown side %r (orig, rebuild, c or NAME=EXE,MAP)" % name)
    if build_fd2.build(build, with_map=True, **kw) != 0:
        raise RuntimeError("%s build failed" % name)
    return build / "out" / "FD2.EXE", build / "out" / "fd2.map"


def snap_sides(text: str) -> list:
    """The sides of `snap --sides` and `state_snap.py take --sides`: ';'-separated when there is
    one, else ','-separated; a NAME=EXE,MAP given alone is one side, its comma no separator."""
    if ";" in text or "=" in text.split(",")[0]:
        return text.split(";")
    return text.split(",")


def side_name(text: str) -> str:
    return text.split("=", 1)[0]


def prepare_sides(texts: list, snap_dir: Path) -> dict:
    """name -> (EXE, map or None) of the snapshot sides; a built or given EXE is copied next to its
    snapshots, and snapshots of another EXE under the same name are discarded."""
    out = {}
    for t in texts:
        name = side_name(t)
        if name == "orig":
            out[name] = (dosrun.ORIGINAL_EXE, None)
            continue
        if "=" in t:
            exe, _, mp = t.split("=", 1)[1].partition(",")
            if not mp:
                raise ValueError("%s: NAME=EXE,MAP" % t)
            exe, mp = Path(exe), Path(mp)
        else:
            exe, mp = build_side(name, snap_dir)
        out[name] = B.keep_build(snap_dir / name, exe, mp)
    return out


def stored_side(name: str, snap_dir: Path, command: str) -> tuple:
    """(EXE, map or None) of a side snapped before; command: what the caller's user runs to snap a
    side that is missing (`timing.py snap`)."""
    if name == "orig":
        return dosrun.ORIGINAL_EXE, None
    d = snap_dir / name
    if not (d / "FD2.EXE").is_file():
        raise RuntimeError("no %s snapshots in %s: run `%s --sides %s` first"
                           % (name, snap_dir, command, name))
    return d / "FD2.EXE", d / "fd2.map"


def side_symbols(sides: dict, out_dir: Path) -> dict:
    """name -> Symbols: the original's from Ghidra, a rebuild's from its map."""
    osyms = E.original_symbols(out_dir / "orig_symbols.tsv",
                               snapshot.le_objects(dosrun.ORIGINAL_EXE))
    return {n: osyms if mp is None else Y.load_map(mp, snapshot.le_objects(exe), osyms)
            for n, (exe, mp) in sides.items()}


# --- snapshots -------------------------------------------------------------------------------

def snap(chs: list, side_texts: list, jobs: int = 4, snap_dir: Path = SNAP) -> list:
    """Take both states of the chapters on the sides (tools/emu/battlesnap.py; the original's
    from the shared cache, taken only when it has none); returns the failures."""
    sides = prepare_sides(side_texts, snap_dir)
    syms = side_symbols(sides, snap_dir)
    getds = {n: syms[n].addr(L.GETDS) for n in sides}

    def one(s, c):
        how = B.snap_side(s, c, sides[s][0], sides[s][1], syms[s], getds[s], snap_dir)
        return how, [json.loads((snap_dir / s / (snap_name(st, c) + ".json")).read_text(
            encoding="utf-8")) for st in STATES]
    failed = []
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futs = {(s, c): pool.submit(one, s, c) for c in chs for s in sides}
        done = 0
        for (s, c), j in futs.items():
            done += 1
            try:
                how, infos = j.result()
                print("%d/%d %s ch%02d (%s): %s" % (done, len(futs), s, c, how, ", ".join(
                    "%s tick %d marked %d" % (i["state"], i["facts"]["bios_tick"],
                                              i["facts"]["marked"]) for i in infos)), flush=True)
            except Exception as e:
                failed.append("%s ch%02d: %s" % (s, c, e))
                print("%d/%d FAIL %s" % (done, len(futs), failed[-1]), flush=True)
    return failed


# --- spec ------------------------------------------------------------------------------------

TERM = re.compile(r"^(?:(0x[0-9A-Fa-f]+|\d+)|buf(\d+)|&([A-Za-z_$][\w$]*)|\*([A-Za-z_$][\w$]*)"
                  r"|frame:([A-Za-z_$][\w$]*):(\d+))$")
ITEM = re.compile(r"^(?:arg(\d+):(v|a|x|h(?:0x[0-9A-Fa-f]+|\d+))|reg:([A-Z]{2,3}):(v|a|h(?:0x[0-9A-Fa-f]+|\d+))"
                  r"|mem:([A-Za-z_$][\w$]*)\+(0x[0-9A-Fa-f]+|\d+):(0x[0-9A-Fa-f]+|\d+)|(seq)|(drv))$")
REGS = {"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP"}


def split_terms(expr: str) -> list:
    """Top-level '+' terms of an argument expression ('[...]' nests)."""
    out, depth, cur = [], 0, ""
    for c in expr:
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced ']' in %r" % expr)
        if c == "+" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += c
    if depth or not cur and not out:
        raise ValueError("bad expression %r" % expr)
    return out + [cur]


def check_expr(expr: str) -> None:
    for t in split_terms(expr):
        if t.startswith("[") and t.endswith("]"):
            check_expr(t[1:-1])
        elif not TERM.match(t):
            raise ValueError("bad term %r in %r" % (t, expr))


def eval_expr(expr: str, lin, dword, frame=None) -> int:
    """Value of an argument expression; lin(name) = linear address of a static, dword(a) = the
    32-bit value at linear address a in the snapshot, frame(fn, i) = stack argument i of the
    innermost call of fn on the snapshot's call chain (tools/state_snap/frames.py)."""
    v = 0
    for t in split_terms(expr):
        if t.startswith("[") and t.endswith("]"):
            v += dword(eval_expr(t[1:-1], lin, dword, frame))
            continue
        m = TERM.match(t)
        if m.group(1):
            v += int(m.group(1), 0)
        elif m.group(2):
            v += RAM_SIZE + int(m.group(2)) * BUF_STRIDE
        elif m.group(3):
            v += lin(m.group(3))
        elif m.group(4):
            v += dword(lin(m.group(4)))
        else:
            if frame is None:
                raise ValueError("%s: no call chain to take frame: terms from" % expr)
            v += frame(m.group(5), int(m.group(6)))
    return v & 0xFFFFFFFF


@dataclass
class Spec:
    snapshots: list = field(default_factory=list)       # (state, chapter)
    # ("call", fn, [expr]) / ("load", buf, path) / ("dat", path, index, buf) /
    # ("ani", path, index, buf, fn) / ("bda", address, bytes) / ("set", global, offset, bytes)
    steps: list = field(default_factory=list)
    markers: list = field(default_factory=list)
    stubs: list = field(default_factory=list)
    epilogues: list = field(default_factory=list)       # functions whose shared-epilogue rows (EPILOGUES) apply
    allocations: list = field(default_factory=list)     # functions whose register-move rows (ALLOCATIONS) apply
    tailmerges: list = field(default_factory=list)      # functions whose tail-merge rows (TAILMERGES) apply
    stub_effects: dict = field(default_factory=dict)     # stubbed fn -> [("eax", expr) / ("write", address expr, hex bytes)]
    tracks: dict = field(default_factory=dict)           # fn -> [item text]
    maxsteps: int = 20_000_000


_NUM = r"(?:0x[0-9A-Fa-f]+|\d+)"
_SET_TARGET = re.compile(r"^([A-Za-z_$][\w$]*)(?:\+(%s))?$" % _NUM)


def parse_bytes_step(key: str, f: list) -> tuple:
    """A spec line that puts bytes where the function under test reads its input from, the same
    on every side: `bda ADDRESS BYTE...` in the BIOS data area -> ("bda", address, bytes),
    `set GLOBAL[+OFFSET] BYTE...` in a game global -> ("set", global, offset, bytes). Shared with
    tools/func_io. Raises ValueError."""
    if len(f) < 3 or not all(re.match(r"^%s$" % _NUM, x) for x in f[2:]):
        raise ValueError("bda ADDRESS BYTE..." if key == "bda" else "set GLOBAL[+OFFSET] BYTE...")
    data = [int(x, 0) for x in f[2:]]
    if max(data) > 0xFF:
        raise ValueError("%s: a byte is 0..0xFF" % key)
    if key == "bda":
        if not re.match(r"^%s$" % _NUM, f[1]):
            raise ValueError("bda ADDRESS BYTE...")
        at = int(f[1], 0)
        if not BDA_LO <= at or at + len(data) > BDA_HI:
            raise ValueError("bda: [0x%X,0x%X) is not inside the BIOS data area [0x%X,0x%X)"
                             % (at, at + len(data), BDA_LO, BDA_HI))
        return ("bda", at, bytes(data))
    m = _SET_TARGET.match(f[1])
    if not m:
        raise ValueError("set GLOBAL[+OFFSET] BYTE...")
    if not m.group(1).startswith(E.GAME_PREFIX):
        raise ValueError("set: %s is no game global (%s...)" % (m.group(1), E.GAME_PREFIX))
    return ("set", m.group(1), int(m.group(2) or "0", 0), bytes(data))


def set_address(snap, name: str, off: int, n: int) -> int:
    """The linear address in this snapshot of the n bytes at name+off a spec sets; every byte
    must belong to that data item on this side. Raises ValueError."""
    try:
        lin = snap.lin(name) + off
    except KeyError:
        raise ValueError("%s: set %s: no such global" % (snap.side, name)) from None
    for k in range(n):
        st = snap.layout.to_static(lin + k)
        if st is None or snap.syms.name(st[1]) != (name, off + k):
            raise ValueError("%s: set %s+0x%X: byte +0x%X is not inside %s" % (
                snap.side, name, off, off + k, name))
    return lin


def parse_spec(md: str, where: str) -> Spec:
    m = re.search(r"^```timing\n(.*?)^```", md, re.S | re.M)
    if not m:
        raise ValueError("%s: no ```timing block" % where)
    spec = Spec()
    for n, raw in enumerate(m.group(1).splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        f = line.split()
        try:
            key = f[0]
            if key == "snapshots":
                if len(f) != 3 or f[1] not in STATES:
                    raise ValueError("snapshots STATE CHAPTERS (STATE: %s)" % "|".join(STATES))
                spec.snapshots += [(f[1], c) for c in E.chapters(f[2])]
            elif key == "snapshot":
                if len(f) != 2 or not SS.is_state_spec(f[1]):
                    raise ValueError("snapshot SPEC.md (a tools/state_snap spec, from the repo root)")
                SS.load(f[1])                       # the spec must exist and parse
                spec.snapshots.append((f[1], 0))
            elif key == "call":
                if len(f) < 2:
                    raise ValueError("call FUNCTION ARG...")
                for x in f[2:]:
                    check_expr(x)
                spec.steps.append(("call", f[1], f[2:]))
            elif key == "load":
                if len(f) != 3 or not re.match(r"^buf\d+$", f[1]):
                    raise ValueError("load bufN PATH")
                spec.steps.append(("load", int(f[1][3:]), f[2]))
            elif key in ("bda", "set"):
                spec.steps.append(parse_bytes_step(key, f))
            elif key == "dat":
                if len(f) != 4 or not re.match(r"^buf\d+$", f[3]):
                    raise ValueError("dat PATH INDEX bufN")
                spec.steps.append(("dat", f[1], int(f[2], 0), int(f[3][3:])))
            elif key == "ani":
                if len(f) != 5 or not re.match(r"^buf\d+$", f[3]):
                    raise ValueError("ani PATH INDEX bufN FUNCTION")
                spec.steps.append(("ani", f[1], int(f[2], 0), int(f[3][3:]), f[4]))
            elif key in ("marker", "stub"):
                if len(f) < 2 or (key == "marker" and len(f) != 2):
                    raise ValueError("marker FUNCTION" if key == "marker" else "stub FUNCTION [eax=EXPR] [ADDRESS=HEX]...")
                (spec.markers if key == "marker" else spec.stubs).append(f[1])
                effects = []
                for it in f[2:]:
                    left, eq, right = it.partition("=")
                    if not eq or not left or not right:
                        raise ValueError("bad stub effect %r" % it)
                    if left == "eax":
                        if any(e[0] == "eax" for e in effects):
                            raise ValueError("eax set twice")
                        effects.append(("eax", right))
                    else:
                        if not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", right):
                            raise ValueError("bad stub effect %r: ADDRESS=HEX bytes" % it)
                        effects.append(("write", left, right.lower()))
                if effects:
                    spec.stub_effects[f[1]] = effects
            elif key == "epilogue":
                if len(f) != 2 or f[1] in spec.epilogues:
                    raise ValueError("epilogue FUNCTION, once per function")
                spec.epilogues.append(f[1])
            elif key == "allocation":
                if len(f) != 2 or f[1] in spec.allocations:
                    raise ValueError("allocation FUNCTION, once per function")
                spec.allocations.append(f[1])
            elif key == "tailmerge":
                if len(f) != 2 or f[1] in spec.tailmerges:
                    raise ValueError("tailmerge FUNCTION, once per function")
                spec.tailmerges.append(f[1])
            elif key == "track":
                if len(f) < 2:
                    raise ValueError("track FUNCTION ITEM...")
                for it in f[2:]:
                    mm = ITEM.match(it)
                    if not mm or (mm.group(3) and mm.group(3) not in REGS):
                        raise ValueError("bad track item %r" % it)
                if f[1] in spec.tracks:
                    raise ValueError("%s tracked twice" % f[1])
                spec.tracks[f[1]] = f[2:]
            elif key == "maxsteps":
                spec.maxsteps = int(f[1])
            else:
                raise ValueError("unknown key %r" % key)
        except (ValueError, IndexError) as e:
            raise ValueError("%s: timing line %d: %s" % (where, n, e)) from None
    if not spec.snapshots or not any(s[0] in ("call", "ani") for s in spec.steps) or not spec.tracks:
        raise ValueError("%s: needs snapshots, a call or ani step and a track" % where)
    names = spec.markers + spec.stubs
    if len(set(names)) != len(names) or set(names) & set(spec.tracks):
        raise ValueError("%s: a function is listed twice among markers, stubs and tracks" % where)
    if len(set(spec.snapshots)) != len(spec.snapshots):
        raise ValueError("%s: a snapshot is listed twice" % where)
    return spec


def dat_resource(path: Path, index: int) -> bytes:
    """Resource `index` of a DAT archive, read as fd2_load_dat_resource (src/rsrc/rsrc.c) reads
    it: the two u32 at index*4+6 are the file offsets of its start and of its end."""
    d = path.read_bytes()
    if index < 0 or index * 4 + 14 > len(d):
        raise ValueError("%s has no offset-table entry %d" % (path, index))
    start, end = struct.unpack_from("<II", d, index * 4 + 6)
    if not start <= end <= len(d):
        raise ValueError("%s resource %d: offsets %#x..%#x are not inside the file"
                         % (path, index, start, end))
    return d[start:end]


def ani_frames(path: Path, index: int) -> list:
    """[(decoded chunk count, raw bytes)] of every frame of animation `index` in ANI.DAT, read as
    fd2_play_ani_file_animation_sequence (src/anim/anispell.c) reads it: the u32 at index*4+6 is
    the animation's offset, a 0xAD-byte header with the frame count (int16) at +0xA5 follows, then
    per frame an 8-byte header (u16 raw size, u16 decoded chunk count) and the raw bytes."""
    d = path.read_bytes()
    pos = struct.unpack_from("<I", d, index * 4 + 6)[0]
    count = struct.unpack_from("<h", d, pos + 0xA5)[0]
    pos += 0xAD
    out = []
    for _ in range(count):
        size, chunks = struct.unpack_from("<HH", d, pos)
        pos += 8
        if pos + size > len(d):
            raise ValueError("%s animation %d: frame runs past the end of the file" % (path, index))
        out.append((chunks, d[pos:pos + size]))
        pos += size
    return out


# --- jobs ------------------------------------------------------------------------------------

class Snap:
    """One side's snapshot of one state and chapter, checked before use."""

    def __init__(self, side: str, state: str, ch: int, exe: Path, syms: Y.Symbols,
                 snap_dir: Path = SNAP):
        self.side, self.state, self.ch, self.syms = side, state, ch, syms
        self._frames = None
        if SS.is_state_spec(state):
            # a state snapshot lives in tools/state_snap's own directory; it is checked against
            # its spec and against this side's EXE (state_snap.verify)
            base = SS.SNAP / side / snap_name(state, ch)
            self.ram_path = Path(str(base) + ".ram.gz")
            if not Path(str(base) + ".json").is_file():
                raise RuntimeError("no %s snapshot %s in %s: take it with "
                                   "tools/state_snap/state_snap.py take" % (side, base.name, base.parent))
            self.ram, self.layout, info = SS.verify(state, side, base, exe, syms)
            self.facts = info["facts"]
            return
        base = snap_dir / side / snap_name(state, ch)
        self.ram_path = Path(str(base) + ".ram.gz")
        info = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8"))
        if info["exe_sha1"] != sha1(exe):
            raise RuntimeError("%s %s: taken with another EXE; snap again" % (side, base.name))
        self.layout = L.Layout.from_json(info["objects"])
        with gzip.open(self.ram_path) as f:
            self.ram = f.read()
        self.facts = read_state(self.ram, self.layout, syms)
        bad = check_state(self.facts, state, ch)
        if self.facts != info["facts"]:
            bad.append("facts differ from those recorded at snap time")
        if bad:
            raise RuntimeError("%s %s does not hold its state: %s" % (side, base.name, "; ".join(bad)))

    def lin(self, name: str) -> int:
        alias = E.CRT_ALIAS.get(name)       # CRT names: the original's, or any build's map
        if alias:
            name = alias["orig" if self.side == "orig" else "rebuild"]
        return self.layout.to_linear(self.syms.addr(name))

    def dword(self, a: int) -> int:
        if not 0 <= a <= len(self.ram) - 4:
            raise ValueError("%s: dword at 0x%X outside RAM" % (self.side, a))
        return struct.unpack_from("<I", self.ram, a)[0]

    def code(self) -> L.Obj:
        return next(o for o in self.layout.objects if o.number == 1)

    def frames(self) -> list:
        """The snapshot's validated call chain (tools/state_snap/frames.py), outermost first."""
        if self._frames is None:
            self._frames = FR.chain(self.ram, self.layout, self.syms,
                                    self.dword(self.lin("stack_low")),
                                    self.dword(self.lin("stack_top")))
        return self._frames

    def frame_arg(self, fn: str, i: int) -> int:
        """Stack argument i of the innermost call of fn on the snapshot's call chain."""
        fr = FR.innermost(self.frames(), fn)
        if fr is None:
            raise ValueError("%s %s: %s is not on the call chain (%s)" % (
                self.side, snap_name(self.state, self.ch), fn, " > ".join(FR.on_stack(self.frames()))))
        return FR.arg(self.ram, fr, i)

    def token(self, v: int) -> str:
        """A pointer value as a layout-independent token."""
        if v < 0x1000:
            return "%x" % v
        st = self.layout.to_static(v)
        if st is not None:
            nm = self.syms.function(st[1]) if st[0] == 1 else self.syms.name(st[1])
            if nm is not None:
                return "&%s+%x" % nm
        if v >= RAM_SIZE:
            return "&buf%d+%x" % ((v - RAM_SIZE) // BUF_STRIDE, (v - RAM_SIZE) % BUF_STRIDE)
        return "lin:%x" % v


# --- epilogues shared with another function ---------------------------------------------------

EPILOGUES = REPO / "tests" / "timing" / "shared_epilogue.tsv"
EPILOGUE_COLS = ["func", "kind", "addr", "target", "judge", "note"]


def read_epilogues(path: Path = None) -> list:
    """The judge's record of the places where the original and the build end a function differently
    because the original's compiler merged its epilogue with another function's (one compilation
    unit there, several files here). Rows (func kind addr target judge note):
      jmp   the original's func has at addr an unconditional JMP to target (an address outside
            func: the epilogue inside another function); the build's func has its own epilogue
      fall  the original's func ends at addr without RET or JMP, where the function named target
            begins; the build's func ends in a JMP to target
    A missing file is no row. Raises on a malformed file."""
    path = path or EPILOGUES
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[0].split("\t") != EPILOGUE_COLS or lines[-1] != "":
        raise ValueError("%s: columns must be %s, the file ends with a newline" % (path, " ".join(EPILOGUE_COLS)))
    rows, seen = [], set()
    for n, ln in enumerate(lines[1:-1], 2):
        f = ln.split("\t")
        if len(f) != len(EPILOGUE_COLS):
            raise ValueError("%s line %d: %d columns" % (path, n, len(f)))
        r = dict(zip(EPILOGUE_COLS, f))
        if r["kind"] not in ("jmp", "fall") or not re.fullmatch(r"[0-9a-f]{8}", r["addr"]):
            raise ValueError("%s line %d: kind jmp|fall, addr 8 lower-case hex digits" % (path, n))
        if r["kind"] == "jmp" and not re.fullmatch(r"[0-9a-f]{8}", r["target"]):
            raise ValueError("%s line %d: the target of a jmp row is an address" % (path, n))
        if r["judge"] in ("", "script") or not r["note"].strip() or not re.fullmatch(r"\w+", r["func"]):
            raise ValueError("%s line %d: a judge that is not 'script', a note, a function name" % (path, n))
        if (r["func"], r["addr"]) in seen:
            raise ValueError("%s line %d: %s %s twice" % (path, n, r["func"], r["addr"]))
        seen.add((r["func"], r["addr"]))
        rows.append(r)
    return rows


def flow(ram: bytes, entry: int, lo: int, hi: int) -> list:
    """The instructions reachable from entry by direct control flow without leaving [lo, hi)
    (CALLs not entered, jumps out of the range not followed), in address order."""
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    seen, todo = {}, [entry]
    while todo:
        a = todo.pop()
        while lo <= a < hi and a not in seen:
            ins = next(md.disasm(ram[a:a + 16], a), None)
            if ins is None:
                raise ValueError("undecodable instruction at 0x%X" % a)
            seen[a] = ins
            mn = ins.mnemonic
            if mn in ("ret", "retn", "retf", "iret", "iretd", "hlt", "int3"):
                break
            direct = ins.op_str.startswith("0x")
            if mn == "jmp":
                if not direct:
                    break
                a = int(ins.op_str, 16)
                continue
            if (mn.startswith("j") or mn.startswith("loop")) and direct:
                todo.append(int(ins.op_str, 16))
            a += ins.size
    return [seen[a] for a in sorted(seen)]


def epilogue_marks(snap: Snap, funcs: list, rows: list) -> dict:
    """{linear address: "func kind addr"} of the instructions this side executes and the other side
    has not, for the record rows of funcs: on the original the JMP of a jmp row, on a build the
    JMP to the target of a fall row. Every row is checked against this side's code first; a row
    that does not hold, or a function without a row, raises."""
    code = snap.code()
    lo, hi = code.runtime_base, code.runtime_base + code.size
    entries = sorted(snap.layout.to_linear(a) for a in snap.syms.functions.values()
                     if code.static_base <= a < code.static_base + code.size)
    marks = {}
    for fn in funcs:
        mine = [r for r in rows if r["func"] == fn]
        if not mine:
            raise ValueError("epilogue %s: no row in %s" % (fn, EPILOGUES.relative_to(REPO).as_posix()))
        start = snap.lin(fn)
        k = entries.index(start)
        end = entries[k + 1] if k + 1 < len(entries) else hi
        body = flow(snap.ram, start, start, end)
        for r in mine:
            tag = "%s %s %s" % (fn, r["kind"], r["addr"])
            if snap.side == B.ORIG:
                a = snap.layout.to_linear(int(r["addr"], 16))
                if r["kind"] == "jmp":
                    t = snap.layout.to_linear(int(r["target"], 16))
                    ins = next((i for i in body if i.address == a), None)
                    if (ins is None or ins.mnemonic != "jmp" or not ins.op_str.startswith("0x")
                            or int(ins.op_str, 16) != t or start <= t < end):
                        raise ValueError("%s: the original has no JMP at %s to %s outside the function"
                                         % (tag, r["addr"], r["target"]))
                    marks[a] = tag
                else:
                    last = next((i for i in body if i.address + i.size == end), None)
                    if (a != end or snap.lin(r["target"]) != end or last is None
                            or last.mnemonic in ("jmp", "ret", "retn", "retf")):
                        raise ValueError("%s: the original's function does not run on into %s at %s"
                                         % (tag, r["target"], r["addr"]))
            elif r["kind"] == "fall":
                t = snap.lin(r["target"])
                hits = [i for i in body if i.mnemonic == "jmp" and i.op_str.startswith("0x")
                        and int(i.op_str, 16) == t]
                if len(hits) != 1:
                    raise ValueError("%s: %s has %d JMPs to %s, want 1" % (tag, snap.side, len(hits), r["target"]))
                marks[hits[0].address] = tag
    return marks


# --- one register move more on one side --------------------------------------------------------

ALLOCATIONS = REPO / "tests" / "timing" / "register_move.tsv"
ALLOCATION_COLS = ["func", "side", "at", "judge", "note"]


def read_allocations(path: Path = None) -> list:
    """The judge's record of the places where one side has one register move (a MOV) more than
    the other for the same C statement, by the compiler's register allocation and by no phrasing
    the judge could find. Rows (func side at judge note):
      side orig   the original's func has the extra MOV at the address `at` (8 hex digits)
      side build  the build's func has it: `at` is K:TEXT, the K-th (from 1, in address order)
                  instruction of the function whose text is TEXT (as capstone prints it)
    A missing file is no row. Raises on a malformed file."""
    path = path or ALLOCATIONS
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[0].split("\t") != ALLOCATION_COLS or lines[-1] != "":
        raise ValueError("%s: columns must be %s, the file ends with a newline" % (path, " ".join(ALLOCATION_COLS)))
    rows, seen = [], set()
    for n, ln in enumerate(lines[1:-1], 2):
        f = ln.split("\t")
        if len(f) != len(ALLOCATION_COLS):
            raise ValueError("%s line %d: %d columns" % (path, n, len(f)))
        r = dict(zip(ALLOCATION_COLS, f))
        ok = (re.fullmatch(r"[0-9a-f]{8}", r["at"]) if r["side"] == "orig"
              else re.fullmatch(r"[1-9][0-9]*:mov \S.*", r["at"]) if r["side"] == "build" else None)
        if not ok:
            raise ValueError("%s line %d: side orig with an address, or side build with K:mov ..." % (path, n))
        if r["judge"] in ("", "script") or not r["note"].strip() or not re.fullmatch(r"\w+", r["func"]):
            raise ValueError("%s line %d: a judge that is not 'script', a note, a function name" % (path, n))
        if (r["func"], r["side"], r["at"]) in seen:
            raise ValueError("%s line %d: %s %s %s twice" % (path, n, r["func"], r["side"], r["at"]))
        seen.add((r["func"], r["side"], r["at"]))
        rows.append(r)
    return rows


def function_flow(snap: Snap, fn: str) -> list:
    """The instructions of one function of this side's code (flow, within the function's range)."""
    code = snap.code()
    entries = sorted(snap.layout.to_linear(a) for a in snap.syms.functions.values()
                     if code.static_base <= a < code.static_base + code.size)
    start = snap.lin(fn)
    k = entries.index(start)
    end = entries[k + 1] if k + 1 < len(entries) else code.runtime_base + code.size
    return flow(snap.ram, start, start, end)


def allocation_marks(snap: Snap, funcs: list, rows: list) -> dict:
    """{linear address: "func side at"} of the extra MOVs this side executes, for the record rows
    of funcs; each is checked to be a MOV of this side's function first. A row that does not hold,
    or a function without a row, raises."""
    marks = {}
    for fn in funcs:
        mine = [r for r in rows if r["func"] == fn]
        if not mine:
            raise ValueError("allocation %s: no row in %s" % (fn, ALLOCATIONS.relative_to(REPO).as_posix()))
        body = function_flow(snap, fn)
        for r in mine:
            tag = "%s %s %s" % (fn, r["side"], r["at"])
            if (r["side"] == "orig") != (snap.side == B.ORIG):
                continue
            if r["side"] == "orig":
                a = snap.layout.to_linear(int(r["at"], 16))
                ins = next((i for i in body if i.address == a), None)
            else:
                k, _, text = r["at"].partition(":")
                same = [i for i in body if ("%s %s" % (i.mnemonic, i.op_str)).strip() == text]
                ins = same[int(k) - 1] if int(k) <= len(same) else None
            if ins is None or ins.mnemonic != "mov":
                raise ValueError("%s: %s has no such MOV in the function" % (tag, snap.side))
            marks[ins.address] = tag
    return marks


# --- the tail-merge JMP of a hand-assembly function ---------------------------------------------

TAILMERGES = asm_align.RECORDS
TAILMERGE_DETAIL = re.compile(r"([^\s+]+)(?:\+([0-9a-f]+))?")


def read_tailmerges(path: Path = None) -> list:
    """The tail-merge rows of the judge's exception record of the asm_align gate
    (tests/asm_align/flow_exceptions.tsv, read by the gate's own reader): the places where one
    side of a hand-assembly function has an unconditional JMP the other side has not, because the
    compiler replaced a tail of the function with a jump into the identical bytes of another
    function of the same source file; the instructions executed after the JMP are the other
    side's own. Rows as dicts of the record's columns (func kind side offset length detail
    reason): the JMP is on `side` (rebuild or orig) at entry of func + offset, `length` bytes
    long, to `detail` = <symbol>[+<hex offset>] of that side's symbols. A missing file is no row.
    Raises on a malformed file."""
    path = path or TAILMERGES
    if not path.is_file():
        return []
    try:
        recs = asm_align.read_records(path)
    except asm_align.GateError as e:
        raise ValueError(str(e)) from None
    rows = [dict(zip(asm_align.REC_HEAD, key + (why,))) for key, why in recs.items() if key[1] == "tailmerge"]
    for r in rows:
        if not TAILMERGE_DETAIL.fullmatch(r["detail"]):
            raise ValueError("%s: %s %s: the target of a tailmerge row is <symbol>[+<hex offset>], got %r"
                             % (path, r["func"], r["offset"], r["detail"]))
    return rows


def tailmerge_marks(snap: Snap, funcs: list, rows: list) -> dict:
    """{linear address: "func tailmerge side offset"} of the tail-merge JMPs this side executes and
    the other side has not, for the record rows of funcs (rows of side rebuild apply to every
    build, rows of side orig to the original). Each row is checked against this side's code
    first: at the entry of func + offset the function has an unconditional direct JMP of the
    recorded length to the recorded target. A row that does not hold, or a function without a
    row, raises."""
    marks = {}
    for fn in funcs:
        mine = [r for r in rows if r["func"] == fn]
        if not mine:
            raise ValueError("tailmerge %s: no tailmerge row in %s" % (fn, TAILMERGES.as_posix()))
        start = None
        for r in mine:
            if (r["side"] == "orig") != (snap.side == B.ORIG):
                continue
            tag = "%s tailmerge %s %s" % (fn, r["side"], r["offset"])
            if start is None:
                try:
                    start = snap.lin(fn)
                except KeyError:
                    raise ValueError("%s: %s has no function %s" % (tag, snap.side, fn)) from None
                body = {i.address: i for i in function_flow(snap, fn)}
            ins = body.get(start + int(r["offset"], 16))
            sym, off = TAILMERGE_DETAIL.fullmatch(r["detail"]).groups()
            try:
                target = snap.layout.to_linear(snap.syms.addr(sym)) + int(off or "0", 16)
            except KeyError:
                target = None
            if (ins is None or ins.mnemonic != "jmp" or not ins.op_str.startswith("0x")
                    or ins.size != int(r["length"]) or int(ins.op_str, 16) != target):
                raise ValueError("%s: %s has no %s-byte unconditional JMP to %s at %s%s" % (
                    tag, snap.side, r["length"], r["detail"], fn, r["offset"]))
            marks[ins.address] = tag
    return marks


ret_pop = E.ret_pop     # bytes a function pops off the stack itself (its RET n)


def track_items(items: list, snap: Snap) -> tuple:
    """(CallCount items, renderers) for one tracked function."""
    java, render = [], []
    for it in items:
        m = ITEM.match(it)
        if m.group(1) is not None:
            i, kind = m.group(1), m.group(2)
            if kind == "x":
                continue
            if kind in ("v", "a"):
                java.append("a" + i)
                render.append(kind)
            else:
                java.append("h%s:%x" % (i, int(kind[1:], 0)))
                render.append("h")
        elif m.group(3):
            r, kind = m.group(3), m.group(4)
            if kind in ("v", "a"):
                java.append("r:" + r)
                render.append(kind)
            else:
                java.append("H:%s:%x" % (r, int(kind[1:], 0)))
                render.append("h")
        elif m.group(5):
            java.append("m:%x:%x" % (snap.lin(m.group(5)) + int(m.group(6), 0), int(m.group(7), 0)))
            render.append("h")
        else:
            java.append(m.group(8) or m.group(9))
            render.append("v")
    return java, render


def write_job(spec: Spec, snap: Snap, out: Path, job: Path) -> tuple:
    """The CallCount job of one snapshot; returns (number of driver calls, renderers per track)."""
    lo, hi = snap.dword(snap.lin("stack_low")), snap.dword(snap.lin("stack_top"))
    esp = (hi - E.ESP_MARGIN) & ~0xF
    if not lo < esp < hi:
        raise ValueError("%s: stack [0x%X,0x%X) too small" % (snap.side, lo, hi))
    code = snap.code()
    lines = ["ram %s" % snap.ram_path.as_posix(), "out %s" % out.as_posix(), "esp %x" % esp,
             "maxsteps %d" % spec.maxsteps,
             "code %x %x" % (code.runtime_base, code.runtime_base + code.size)]
    for name, a in sorted(snap.syms.functions.items()):
        if code.static_base <= a < code.static_base + code.size:
            lines.append("fn %x %s" % (snap.layout.to_linear(a), name))
    for kind, names in (("marker", spec.markers), ("stub", spec.stubs)):
        for n in names:
            a = snap.lin(n)
            pop = ret_pop(snap.ram, a, code.runtime_base, code.runtime_base + code.size, n)
            effects = []
            for e in spec.stub_effects.get(n, []) if kind == "stub" else []:
                if e[0] == "eax":
                    effects.append("eax=%x" % (eval_expr(e[1], snap.lin, snap.dword, snap.frame_arg) & 0xFFFFFFFF))
                else:
                    effects.append("w:%x:%s" % (eval_expr(e[1], snap.lin, snap.dword, snap.frame_arg) & 0xFFFFFFFF, e[2]))
            lines.append(" ".join(["stub %x %x %s %s" % (a, pop, kind, n)] + effects))
    snap.marks = epilogue_marks(snap, spec.epilogues, read_epilogues()) if spec.epilogues else {}
    if spec.allocations:
        snap.marks.update(allocation_marks(snap, spec.allocations, read_allocations()))
    if spec.tailmerges:
        snap.marks.update(tailmerge_marks(snap, spec.tailmerges, read_tailmerges()))
    for a in sorted(snap.marks):
        lines.append("mark %x" % a)
    renders = {}
    for n, items in spec.tracks.items():
        java, renders[n] = track_items(items, snap)
        lines.append("track %x %s %s" % (snap.lin(n), n, ",".join(java) or "-"))
    calls = 0

    def call(fn, argv):
        lines.append("call %x %s" % (snap.lin(fn), ",".join("%x" % v for v in argv) or "-"))
    for step in spec.steps:
        if step[0] == "call":
            call(step[1], [eval_expr(x, snap.lin, snap.dword, snap.frame_arg) for x in step[2]])
            calls += 1
        elif step[0] == "load":
            data = shared_cache.repo_file(step[2]).read_bytes()
            if len(data) > BUF_STRIDE:
                raise ValueError("%s is larger than a buffer" % step[2])
            lines.append("write %x %s" % (RAM_SIZE + step[1] * BUF_STRIDE, data.hex()))
        elif step[0] == "bda":
            lines.append("write %x %s" % (step[1], step[2].hex()))
        elif step[0] == "set":
            lines.append("write %x %s" % (set_address(snap, step[1], step[2], len(step[3])), step[3].hex()))
        elif step[0] == "dat":
            _, path, index, buf = step
            data = dat_resource(shared_cache.repo_file(path), index)
            if len(data) > BUF_STRIDE:
                raise ValueError("%s resource %d is larger than a buffer" % (path, index))
            if data:
                lines.append("write %x %s" % (RAM_SIZE + buf * BUF_STRIDE, data.hex()))
        else:
            _, path, index, buf, fn = step
            at = RAM_SIZE + buf * BUF_STRIDE
            for chunks, raw in ani_frames(shared_cache.repo_file(path), index):
                if raw:                     # a frame may carry no raw bytes
                    lines.append("write %x %s" % (at, raw.hex()))
                call(fn, [chunks, at])
                calls += 1
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return calls, renders


def read_output(path: Path, snap: Snap, renders: dict) -> dict:
    out = {"drivers": [], "calls": [], "functions": defaultdict(lambda: [0, 0]), "stubs": {},
           "open": [], "marks": defaultdict(int)}
    for line in path.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] == "D":
            out["drivers"].append({"status": f[2], "steps": int(f[3]), "ins": int(f[4]),
                                   "rep": int(f[5]), "in": int(f[6]), "out": int(f[7]),
                                   "frames": int(f[8])})
        elif f[0] == "F":
            c = out["functions"][f[3]]
            c[0] += int(f[4])
            c[1] += int(f[5])
        elif f[0] == "C":
            fields = f[6].split("|") if f[6] else []
            r = renders[f[3]]
            if len(fields) != len(r):
                raise ValueError("%s: %d fingerprint fields for %s, want %d"
                                 % (path, len(fields), f[3], len(r)))
            fp = ",".join(snap.token(int(x, 16)) if k == "a" else x for x, k in zip(fields, r))
            out["calls"].append({"drv": int(f[1]), "seq": int(f[2]), "fn": f[3],
                                 "ins": int(f[4]), "rep": int(f[5]), "fp": fp})
        elif f[0] == "S":
            out["stubs"]["%s@%s" % (f[2], f[1])] = int(f[3])
        elif f[0] == "O":
            out["open"].append("%s@%s" % (f[2], f[1]))
        elif f[0] == "M":
            out["marks"][int(f[2], 16)] += int(f[3])
        else:
            raise ValueError("%s: bad line %r" % (path, line[:120]))
    return out


# --- the original's output, kept by address --------------------------------------------------

# CallCount.java job lines that carry a name, the field that holds it, and its placeholder prefix
NAMED = {"fn": (2, "@f"), "stub": (4, "@s"), "track": (2, "@t")}
# output lines that echo a name: the field, and the job line kind it comes from
ECHOED = {"F": (3, "@f"), "C": (3, "@t"), "O": (2, "@t"), "S": (2, "@s")}


def canonical_job(body: str) -> tuple:
    """origout canonical form of a CallCount.java job: every name is a placeholder made of its
    kind and its entry address, so the result does not depend on the names. restore puts back
    the names of this job (for an address named twice, the last one, as CallCount.java keeps)."""
    names, lines, fns = {}, [], None
    for line in body.splitlines():
        f = line.split(" ")
        if f[0] in NAMED:
            i, prefix = NAMED[f[0]]
            ph = prefix + f[1]
            names[ph] = f[i]
            f[i] = ph
        if f[0] == "fn":
            # write_job lists the functions in name order: a rename would reorder them, so the
            # canonical job lists each entry once, in address order, where the list began
            if fns is None:
                fns = {}
                lines.append(fns)
            fns[int(f[1], 16)] = " ".join(f)
            continue
        lines.append(" ".join(f))
    if fns is not None:
        k = lines.index(fns)
        lines[k:k + 1] = [fns[a] for a in sorted(fns)]
    runnable = "\n".join(lines) + "\n"

    def restore(text: str) -> str:
        rows = []
        for line in text.splitlines(keepends=True):
            f = line.split("\t")
            k = ECHOED.get(f[0])
            if k and f[k[0]].rstrip("\n").startswith(k[1]):
                end = f[k[0]][len(f[k[0]].rstrip("\n")):]
                f[k[0]] = names[f[k[0]].rstrip("\n")] + end
            rows.append(f)
        # CallCount.java writes the F lines of a frame and the S lines of a driver call in name
        # order (a TreeMap; ASCII names compare alike in Java and Python): sort them again under
        # the restored names, so the output is the one a run with the names would write
        out, k = [], 0
        while k < len(rows):
            f = rows[k]
            if f[0] not in ("F", "S"):
                out.append(f)
                k += 1
                continue
            group = f[:3] if f[0] == "F" else f[:2]
            j = k
            while j < len(rows) and rows[j][:len(group)] == group:
                j += 1
            out += sorted(rows[k:j], key=lambda r: r[len(group)])
            k = j
        return "".join("\t".join(f) for f in out)
    return runnable, runnable, restore


def callcount(snap: Snap, job: Path, both: bool = False) -> str:
    """Run CallCount.java on a job written for `snap`. The original's output comes from the
    shared cache unless both (origout.run); -> how it was got ('run' for every other side)."""
    if snap.side != B.ORIG:
        O.run_script(E.post_script, CALLCOUNT, job, "CallCount drivers=")
        return "run"
    return O.run(CALLCOUNT, "CallCount drivers=", OUT_NAMESPACE, snap_name(snap.state, snap.ch),
                 snap.ram, job, E.post_script, canonical_job, both)


# --- compare ---------------------------------------------------------------------------------

def compare_calls(tracks, a: list, b: list) -> dict:
    """Per tracked function: the calls of side a and side b with the same fingerprint must each
    have one (ins, rep) value, the same on both sides."""
    rep = {}
    for fn in tracks:
        fa, fb = defaultdict(list), defaultdict(list)
        for c in a:
            if c["fn"] == fn:
                fa[c["fp"]].append((c["ins"], c["rep"]))
        for c in b:
            if c["fn"] == fn:
                fb[c["fp"]].append((c["ins"], c["rep"]))
        common = sorted(set(fa) & set(fb))
        mism = []
        for fp in common:
            va, vb = set(fa[fp]), set(fb[fp])
            if not (len(va) == 1 and va == vb):
                mism.append({"fp": fp, "a": sorted(va), "b": sorted(vb)})
        rep[fn] = {"calls": [sum(map(len, fa.values())), sum(map(len, fb.values()))],
                   "fingerprints": [len(fa), len(fb)], "common": len(common),
                   "common_calls": [sum(len(fa[f]) for f in common), sum(len(fb[f]) for f in common)],
                   "equal": len(common) - len(mism), "mismatch": mism,
                   "only": [sorted(set(fa) - set(fb))[:6], sorted(set(fb) - set(fa))[:6]],
                   "only_count": [len(set(fa) - set(fb)), len(set(fb) - set(fa))]}
    return rep


def count(spec: Spec, side_names: list, out_dir: Path, snap_dir: Path = SNAP,
          snapshots: list | None = None, both: bool = False) -> dict:
    """Run the spec on every snapshot of every side; compare each side with the first one. The
    original's output comes from the shared cache unless both (callcount); the report's
    'original' says, per snapshot, how it was got."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    sides = {n: stored_side(n, snap_dir, "timing.py snap") for n in side_names}
    syms = side_symbols(sides, out_dir)
    logs, original = {}, {}
    snaps = spec.snapshots if snapshots is None else snapshots
    total = len(snaps) * len(sides)
    done = 0
    for state, ch in snaps:
        for s in sides:
            sn = Snap(s, state, ch, sides[s][0], syms[s], snap_dir)
            tag = "%s.%s" % (snap_name(state, ch), s)
            out, job = out_dir / (tag + ".tsv"), out_dir / (tag + ".job")
            n, renders = write_job(spec, sn, out, job)
            how = callcount(sn, job, both)
            if s == B.ORIG:
                original[snap_name(state, ch)] = how
            log = read_output(out, sn, renders)
            log["facts"] = sn.facts
            log["expected_drivers"] = n
            # per record row: how often this side ran the instruction that is not counted
            log["uncounted"] = {tag: log["marks"].get(a, 0) for a, tag in sorted(sn.marks.items())}
            logs[(state, ch, s)] = log
            done += 1
            print("%d/%d %s %s (%s): drivers %d/%d %s, ins %d rep %d, tick %d marked %s" % (
                done, total, snap_name(state, ch), s, how, len(log["drivers"]), n,
                sorted({d["status"].split("@")[0] for d in log["drivers"]}),
                sum(d["ins"] for d in log["drivers"]), sum(d["rep"] for d in log["drivers"]),
                sn.facts["bios_tick"], sn.facts.get("marked")), flush=True)
    base, others = side_names[0], side_names[1:]
    report = {"sides": side_names, "original": original, "snapshots": {}, "functions": {}}
    agg = {o: {fn: {"common": 0, "equal": 0, "mismatch": 0, "calls": [0, 0]} for fn in spec.tracks}
           for o in others}
    ok = True
    for state, ch in snaps:
        key = snap_name(state, ch)
        entry = {"facts": {s: logs[(state, ch, s)]["facts"] for s in sides}, "drivers": {},
                 "compare": {}}
        for s in sides:
            lg = logs[(state, ch, s)]
            bad = [d["status"] for d in lg["drivers"] if d["status"] != "ok"]
            if bad or len(lg["drivers"]) != lg["expected_drivers"] or lg["open"]:
                ok = False
            entry["drivers"][s] = {"n": len(lg["drivers"]), "not_ok": bad, "open": lg["open"],
                                   "ins": sum(d["ins"] for d in lg["drivers"]),
                                   "rep": sum(d["rep"] for d in lg["drivers"]),
                                   "stubs": lg["stubs"], "uncounted": lg["uncounted"],
                                   # every function this snapshot's drivers reached: [ins, rep]
                                   "functions": dict(sorted(lg["functions"].items()))}
        for o in others:
            c = compare_calls(spec.tracks, logs[(state, ch, base)]["calls"],
                              logs[(state, ch, o)]["calls"])
            entry["compare"][o] = c
            for fn, r in c.items():
                g = agg[o][fn]
                g["common"] += r["common"]
                g["equal"] += r["equal"]
                g["mismatch"] += len(r["mismatch"])
                g["calls"][0] += r["common_calls"][0]
                g["calls"][1] += r["common_calls"][1]
                if r["mismatch"]:
                    ok = False
        report["snapshots"][key] = entry
    for o in others:
        for fn, g in agg[o].items():
            if g["common"] == 0:            # nothing compared: the spec proves nothing for fn
                ok = False
    # a record row a spec names must matter to it: the uncounted instruction ran in some snapshot
    # (on the side that has it); a row that never ran explains nothing here
    ran = defaultdict(int)
    for e in report["snapshots"].values():
        for d in e["drivers"].values():
            for tag, k in d["uncounted"].items():
                ran[tag] += k
    report["uncounted"] = dict(sorted(ran.items()))
    report["uncounted_never_run"] = sorted(t for t, k in ran.items() if k == 0)
    if report["uncounted_never_run"] or ((spec.epilogues or spec.allocations or spec.tailmerges) and not ran):
        ok = False
    report["functions"] = agg
    report["ok"] = ok
    (out_dir / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report


def print_report(rep: dict) -> None:
    base = rep["sides"][0]
    for key, e in rep["snapshots"].items():
        d = e["drivers"]
        print("%s: %s" % (key, "  ".join("%s ins %d rep %d%s" % (
            s, v["ins"], v["rep"], (" NOT OK %s" % v["not_ok"][:2]) if v["not_ok"] else "")
            for s, v in d.items())))
        for o, c in e["compare"].items():
            for fn, r in c.items():
                if r["mismatch"]:
                    for m in r["mismatch"][:4]:
                        print("  MISMATCH %s vs %s %s %s: %s | %s" % (base, o, fn, m["fp"], m["a"], m["b"]))
    for o, fns in rep["functions"].items():
        print("%s vs %s:" % (base, o))
        for fn, g in fns.items():
            print("  %-44s common fingerprints %5d (calls %d / %d), equal %5d, mismatch %d%s" % (
                fn, g["common"], g["calls"][0], g["calls"][1], g["equal"], g["mismatch"],
                "  NOTHING COMPARED" if g["common"] == 0 else ""))
    for tag, k in rep.get("uncounted", {}).items():
        print("  not counted (judge's record: shared epilogue, register move or tail merge): %s ran %d times%s"
              % (tag, k, "  NEVER RUN" if k == 0 else ""))
    print("OK" if rep["ok"] else "FAIL")


# --- frame loops -----------------------------------------------------------------------------

def loops(functions: list, out: Path) -> dict:
    """{reader: [...], target: [loop rows] or []} from FrameLoops.java on the original."""
    out = out.resolve()         # Ghidra writes the file, from its own working directory
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    console = E.post_script(HERE / "FrameLoops.java", "%x %s %s" % (
        snapshot.BDA_TICK, out.as_posix(), ",".join(functions)))
    if "FrameLoops readers=" not in console:
        raise RuntimeError("FrameLoops.java did not complete: %s" % console[-800:])
    res = {"readers": [], "targets": {f: [] for f in functions}, "callers": {}}
    for line in out.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] == "R":
            res["readers"].append((f[1], f[2], f[3]))
        elif f[0] == "L":
            res["targets"][f[1]].append({"loop_function": f[2], "lo": int(f[3], 16),
                                         "hi": int(f[4], 16), "blocks": int(f[5]),
                                         "unresolved_calls": int(f[6]), "reach": f[7],
                                         "via_target": f[8], "via_tick": f[9]})
        elif f[0] == "N":
            res["callers"][f[1]] = int(f[2])
        else:
            raise ValueError("bad FrameLoops line %r" % line)
    return res


# --- commands --------------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("snap")
    p.add_argument("--sides", default="orig,rebuild",
                   help="orig, rebuild, c, or NAME=EXE,MAP (with others: ';'-separated)")
    p.add_argument("--chapters", default="1-30")
    p.add_argument("--jobs", type=int, default=4)
    p = sub.add_parser("count")
    p.add_argument("spec", type=Path)
    p.add_argument("--sides", default="orig,rebuild", help="the first side is the reference")
    p.add_argument("--chapters", help="only these chapters of the spec's snapshots")
    p.add_argument("--both", action="store_true",
                   help="run the original too instead of taking its output from the shared cache")
    p = sub.add_parser("loops")
    p.add_argument("functions", nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "snap":
        failed = snap(E.chapters(a.chapters), snap_sides(a.sides), a.jobs)
        for f in failed:
            print("FAIL", f)
        return 1 if failed else 0
    if a.cmd == "count":
        spec = parse_spec(a.spec.read_text(encoding="utf-8"), str(a.spec))
        snaps = spec.snapshots
        if a.chapters:
            keep = set(E.chapters(a.chapters))
            snaps = [s for s in snaps if s[1] in keep or SS.is_state_spec(s[0])]
            if not snaps:
                raise SystemExit("%s: no snapshot of chapter(s) %s" % (a.spec, a.chapters))
        sides = a.sides.split(",")
        if len(sides) < 2:
            raise SystemExit("count needs two sides or more")
        rep = count(spec, sides, WORK / "out" / a.spec.stem, snapshots=snaps, both=a.both)
        print_report(rep)
        return 0 if rep["ok"] else 1
    res = loops(a.functions, WORK / "loops.tsv")
    print("tick readers (%d): %s" % (len(res["readers"]), " ".join(
        "%s(%s,%s)" % r for r in res["readers"])))
    for fn, rows in res["targets"].items():
        print("%s: %s" % (fn, "%d frame loops, %d direct" % (
            len(rows), sum(r["reach"] == "direct" for r in rows)) if rows else
            "in no frame loop (%d direct callers)" % res["callers"][fn]))
        for r in rows:
            print("  %s %s [%X..%X] %d blocks%s\n    to target: %s\n    to tick:   %s" % (
                r["reach"], r["loop_function"], r["lo"], r["hi"], r["blocks"],
                ", %d unresolved calls" % r["unresolved_calls"] if r["unresolved_calls"] else "",
                r["via_target"], r["via_tick"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

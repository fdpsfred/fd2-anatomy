#!/usr/bin/env python3
"""timing.py -- per-call instruction counts for hand-assembly and timing-sensitive functions: the
same driver calls run from timing snapshots of the original FD2.EXE and of a rebuild, every call of
the tracked functions is logged with its input fingerprint, and calls with the same function and
the same fingerprint must execute the same number of instructions and REP iterations.

  snap    take the timing snapshots (two states per battle-start save) and check their state
  count   run a spec's driver calls on the snapshots of two or more sides and compare the counts
  loops   evidence: the BIOS-tick wait loops of the original a function is called in

States: one run per chapter and side loads tests/saves/battle/chNN.sav (tools/wgd/macro.py LOAD),
rests, presses Esc (the next unit), rests, presses Enter (its movement range) and rests, with
tools/wgd/dosrun.py (fixed cycles, the key injector). Two of its checkpoints are kept:
  idle    after LOAD: the battle's first wait for a command
  range   after Enter: the movement range on screen (the tile-map cells carry range markers)
Each snapshot is checked when it is taken and again before every use (check_state): the chapter,
turn 1, play-active, keys read, the tile map and tile graphics pointers, and the number of marked
cells (0 when idle, more than 0 with the range shown); the BIOS tick is recorded. A snapshot that
does not hold its state fails; it is never counted on.

Sides: orig (the original), rebuild (built from src/), asm and c (the hand-assembly build and its
-DFD2_PORTABLE_C variant, regenerated from src/ by tools/src_ghidra_refine/proto_asmalign_build.py),
or NAME=EXE,MAP. A side's
snapshots belong to the EXE copied next to them (workspace/timing/snap/<side>/); snapping another
EXE under the same name discards them.

Spec: the first ```timing block of a markdown file (format in tools/timing/_index.md).

Usage:
  python tools/timing/timing.py snap [--sides orig,rebuild] [--chapters 1-30] [--jobs 4]
  python tools/timing/timing.py count SPEC.md [--sides orig,asm] [--chapters 2]
  python tools/timing/timing.py loops FUNCTION [FUNCTION ...]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import hashlib
import json
import re
import shutil
import struct
import subprocess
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
import dosrun  # noqa: E402
import emu as E  # noqa: E402
import keyinj  # noqa: E402
import layout as L  # noqa: E402
import macro  # noqa: E402
import snapshot  # noqa: E402
import symbols as Y  # noqa: E402
import wgd  # noqa: E402

WORK = REPO / "workspace" / "timing"
SNAP = WORK / "snap"
SAVES = REPO / "tests" / "saves" / "battle"
ASM_BUILD = REPO / "tools" / "src_ghidra_refine" / "proto_asmalign_build.py"


def proto_out(variant: str) -> Path:
    """Output folder of a prototype variant built by ASM_BUILD (asm: hand-assembly bodies; c: the
    same copy built with -DFD2_PORTABLE_C, the portable C with the asm build's declarations)."""
    return REPO / "workspace" / "src_ghidra_refine" / "asmalign" / ("build_" + variant) / "out"


STATES = ("idle", "range")
# checkpoint (keys read) of each state in the snapshot schedule
STATE_KEYS = {"idle": macro.LOAD_KEYS, "range": macro.LOAD_KEYS + 2}
TILE_MAP = "data_fd2_battle_tile_map_ptr"
TILE_GFX = "data_fd2_battle_scene_tile_gfx_ptr"
# A tile-map entry (resource_info/fdfield.md): byte 0 = width, byte 2 = height, then 4 bytes per
# cell; cell byte +3 is the movement-range marker, which fd2_battle_reset_tile_transient_state
# (src/save/save.c) sets to 0xFF in every cell when no range is shown.
MAP_HEADER, CELL, MARK_OFF, NO_MARK = 4, 4, 3, 0xFF

RAM_SIZE, BUF_STRIDE = E.RAM_SIZE, E.BUF_STRIDE
STRING_PREFIX = "rep"


# --- sides -----------------------------------------------------------------------------------

def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def build_side(name: str, snap_dir: Path) -> tuple:
    """(EXE, map) of a side that is built here: rebuild from src/, asm and c with the prototype
    script."""
    if name == "rebuild":
        import build_fd2
        build = snap_dir / "build"
        if build_fd2.build(build, with_map=True) != 0:
            raise RuntimeError("rebuild build failed")
        return build / "out" / "FD2.EXE", build / "out" / "fd2.map"
    if name in ("asm", "c"):
        r = subprocess.run([sys.executable, str(ASM_BUILD), name], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("%s build failed: %s" % (name, (r.stdout + r.stderr)[-1500:]))
        out = proto_out(name)
        return out / "FD2.EXE", out / "FD2.MAP"
    raise ValueError("unknown side %r (orig, rebuild, asm, c or NAME=EXE,MAP)" % name)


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
        d = snap_dir / name
        if (d / "FD2.EXE").is_file() and sha1(d / "FD2.EXE") != sha1(exe):
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)
        if not (d / "FD2.EXE").is_file():
            shutil.copyfile(mp, d / "fd2.map")
            shutil.copyfile(exe, d / "FD2.EXE")
        out[name] = (d / "FD2.EXE", d / "fd2.map")
    return out


def stored_side(name: str, snap_dir: Path) -> tuple:
    if name == "orig":
        return dosrun.ORIGINAL_EXE, None
    d = snap_dir / name
    if not (d / "FD2.EXE").is_file():
        raise RuntimeError("no %s snapshots in %s: run `timing.py snap --sides %s` first"
                           % (name, snap_dir, name))
    return d / "FD2.EXE", d / "fd2.map"


def side_symbols(sides: dict, out_dir: Path) -> dict:
    """name -> Symbols: the original's from Ghidra, a rebuild's from its map."""
    osyms = E.original_symbols(out_dir / "orig_symbols.tsv",
                               snapshot.le_objects(dosrun.ORIGINAL_EXE))
    return {n: osyms if mp is None else Y.load_map(mp, snapshot.le_objects(exe), osyms)
            for n, (exe, mp) in sides.items()}


# --- state check -----------------------------------------------------------------------------

def read_state(ram: bytes, lay: L.Layout, syms: Y.Symbols) -> dict:
    """The facts that tell which screen a snapshot holds."""
    decl = snapshot.declarations()

    def val(name):
        width = decl[name][0]
        a = lay.to_linear(syms.addr(name))
        return int.from_bytes(ram[a:a + width], "little")
    b = snapshot.bda(ram)
    st = {"chapter_id": val(snapshot.CHAPTER), "turn": val(snapshot.TURN),
          "play_active": val(snapshot.ACTIVE), "keys_read": b["keys_read"],
          "bios_tick": b["tick"], "tile_map_ptr": val(TILE_MAP), "tile_gfx_ptr": val(TILE_GFX)}
    tm, marked = st["tile_map_ptr"], None
    if 0 < tm and tm + MAP_HEADER <= len(ram):
        w, h = ram[tm], ram[tm + 2]
        end = tm + MAP_HEADER + w * h * CELL
        if end <= len(ram):
            marked = sum(1 for i in range(w * h)
                         if ram[tm + MAP_HEADER + i * CELL + MARK_OFF] != NO_MARK)
            st["map_cells"] = w * h
    st["marked"] = marked
    return st


def check_state(st: dict, state: str, ch: int) -> list:
    """What is wrong with a snapshot meant to hold `state` of chapter ch; empty when it does."""
    bad = []
    # the chapter id is 0-based (CH01 = 0)
    for k, want in (("chapter_id", ch - 1), ("turn", 1), ("play_active", 1),
                    ("keys_read", STATE_KEYS[state])):
        if st[k] != want:
            bad.append("%s %s, want %s" % (k, st[k], want))
    for k in ("tile_map_ptr", "tile_gfx_ptr"):
        if not 0x1000 <= st[k] < RAM_SIZE:     # below 0x1000: the real-mode IVT and BIOS data area
            bad.append("%s 0x%X" % (k, st[k]))
    if st["marked"] is None:
        bad.append("tile map unreadable")
    elif state == "idle" and st["marked"] != 0:
        bad.append("%d cells marked while idle" % st["marked"])
    elif state == "range" and st["marked"] == 0:
        bad.append("no cell marked with the range shown")
    return bad


# --- snapshots -------------------------------------------------------------------------------

def schedule_text() -> str:
    q = macro.QUIET
    return "gap=%d rest=%d\n%s\n+%d esc\n+%d enter\n+%d g\n" % (
        macro.GAP, q, " ".join(macro.LOAD), q, q, q)


def snap_name(state: str, ch: int) -> str:
    return "%s_ch%02d" % (state, ch)


def snap_one(side: str, ch: int, exe: Path, map_path, syms: Y.Symbols, getds: int,
             snap_dir: Path) -> list:
    sched = keyinj.parse(schedule_text())
    run_dir = snap_dir / "runs" / side / ("ch%02d" % ch)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    meta = dosrun.run(run_dir, exe, SAVES / ("ch%02d.sav" % ch), sched,
                      cycles=wgd.DEFAULT_CYCLES, turbo=True)
    out = []
    try:
        cps = wgd.decode(run_dir, meta, sched, exe, map_path)
        for state in STATES:
            cp = cps[STATE_KEYS[state]]
            if cp["status"] != "settled":
                raise RuntimeError("%s ch%02d %s: checkpoint is %s (run %s)"
                                   % (side, ch, state, cp["status"], meta["ended"]))
            ram = snapshot.guest_ram(run_dir / "snap" / cp["rep"])
            lay, checks = L.locate(exe, ram, getds)
            st = read_state(ram, lay, syms)
            bad = check_state(st, state, ch)
            if bad:
                raise RuntimeError("%s ch%02d %s: %s" % (side, ch, state, "; ".join(bad)))
            d = snap_dir / side
            d.mkdir(parents=True, exist_ok=True)
            with gzip.open(d / (snap_name(state, ch) + ".ram.gz"), "wb", compresslevel=6) as f:
                f.write(ram)
            info = {"side": side, "state": state, "chapter": ch, "exe_sha1": sha1(exe),
                    "objects": lay.to_json(), "checks": checks, "ticks": cp["ticks"],
                    "facts": st}
            (d / (snap_name(state, ch) + ".json")).write_text(json.dumps(info, indent=1),
                                                             encoding="utf-8")
            out.append(info)
        return out
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


def snap(chs: list, side_texts: list, jobs: int = 4, snap_dir: Path = SNAP) -> list:
    """Take both states of the chapters on the sides; returns the failures."""
    sides = prepare_sides(side_texts, snap_dir)
    syms = side_symbols(sides, snap_dir)
    getds = {n: syms[n].addr(L.GETDS) for n in sides}
    failed = []
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futs = {(s, c): pool.submit(snap_one, s, c, sides[s][0], sides[s][1], syms[s], getds[s],
                                    snap_dir)
                for c in chs for s in sides}
        done = 0
        for (s, c), j in futs.items():
            done += 1
            try:
                infos = j.result()
                print("%d/%d %s ch%02d: %s" % (done, len(futs), s, c, ", ".join(
                    "%s tick %d marked %d" % (i["state"], i["facts"]["bios_tick"],
                                              i["facts"]["marked"]) for i in infos)), flush=True)
            except Exception as e:
                failed.append("%s ch%02d: %s" % (s, c, e))
                print("%d/%d FAIL %s" % (done, len(futs), failed[-1]), flush=True)
    return failed


# --- spec ------------------------------------------------------------------------------------

TERM = re.compile(r"^(?:(0x[0-9A-Fa-f]+|\d+)|buf(\d+)|&([A-Za-z_$][\w$]*)|\*([A-Za-z_$][\w$]*))$")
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


def eval_expr(expr: str, lin, dword) -> int:
    """Value of an argument expression; lin(name) = linear address of a static, dword(a) = the
    32-bit value at linear address a in the snapshot."""
    v = 0
    for t in split_terms(expr):
        if t.startswith("[") and t.endswith("]"):
            v += dword(eval_expr(t[1:-1], lin, dword))
            continue
        m = TERM.match(t)
        if m.group(1):
            v += int(m.group(1), 0)
        elif m.group(2):
            v += RAM_SIZE + int(m.group(2)) * BUF_STRIDE
        elif m.group(3):
            v += lin(m.group(3))
        else:
            v += dword(lin(m.group(4)))
    return v & 0xFFFFFFFF


@dataclass
class Spec:
    snapshots: list = field(default_factory=list)       # (state, chapter)
    steps: list = field(default_factory=list)           # ("call", fn, [expr]) / ("load", buf, path) / ("ani", path, index, buf, fn)
    markers: list = field(default_factory=list)
    stubs: list = field(default_factory=list)
    tracks: dict = field(default_factory=dict)           # fn -> [item text]
    maxsteps: int = 20_000_000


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
            elif key == "ani":
                if len(f) != 5 or not re.match(r"^buf\d+$", f[3]):
                    raise ValueError("ani PATH INDEX bufN FUNCTION")
                spec.steps.append(("ani", f[1], int(f[2], 0), int(f[3][3:]), f[4]))
            elif key in ("marker", "stub"):
                if len(f) != 2:
                    raise ValueError("%s FUNCTION" % key)
                (spec.markers if key == "marker" else spec.stubs).append(f[1])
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


def ret_pop(ram: bytes, entry: int, lo: int, hi: int, name: str) -> int:
    """Bytes a function pops off the stack itself (its RET n), from its code in RAM: every RET
    reachable from the entry by direct control flow (inside the code object [lo, hi), CALLs not
    entered; a JMP out of the function's own range is followed, since Watcom functions may end
    in a jump to an epilogue shared with another function) must agree. A path that leaves by an
    indirect JMP cannot be followed: the function is then refused."""
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    pops, todo, seen = set(), [entry], set()
    while todo:
        a = todo.pop()
        while a not in seen:
            if not lo <= a < hi:
                raise ValueError("%s: control flow leaves the code object at 0x%X" % (name, a))
            seen.add(a)
            ins = next(md.disasm(ram[a:a + 16], a), None)
            if ins is None:
                raise ValueError("%s: undecodable instruction at 0x%X" % (name, a))
            mn, b = ins.mnemonic, ins.bytes
            if mn in ("ret", "retn"):
                pops.add(struct.unpack_from("<H", b, 1)[0] if b[0] == 0xC2 else 0)
                break
            if mn in ("iret", "iretd", "retf", "hlt", "int3"):
                break                               # this path does not return to the caller
            if mn == "jmp":
                if not ins.op_str.startswith("0x"):
                    raise ValueError("%s: indirect jump at 0x%X" % (name, a))
                a = int(ins.op_str, 16)
                continue
            if mn.startswith("j") or mn.startswith("loop"):
                todo.append(int(ins.op_str, 16))
            a += ins.size
    if len(pops) != 1:
        raise ValueError("%s: RETs pop %s bytes" % (name, sorted(pops) or "no RET:"))
    return pops.pop()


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
            lines.append("stub %x %x %s %s" % (a, pop, kind, n))
    renders = {}
    for n, items in spec.tracks.items():
        java, renders[n] = track_items(items, snap)
        lines.append("track %x %s %s" % (snap.lin(n), n, ",".join(java) or "-"))
    calls = 0

    def call(fn, argv):
        lines.append("call %x %s" % (snap.lin(fn), ",".join("%x" % v for v in argv) or "-"))
    for step in spec.steps:
        if step[0] == "call":
            call(step[1], [eval_expr(x, snap.lin, snap.dword) for x in step[2]])
            calls += 1
        elif step[0] == "load":
            data = (REPO / step[2]).read_bytes()
            if len(data) > BUF_STRIDE:
                raise ValueError("%s is larger than a buffer" % step[2])
            lines.append("write %x %s" % (RAM_SIZE + step[1] * BUF_STRIDE, data.hex()))
        else:
            _, path, index, buf, fn = step
            at = RAM_SIZE + buf * BUF_STRIDE
            for chunks, raw in ani_frames(REPO / path, index):
                if raw:                     # a frame may carry no raw bytes
                    lines.append("write %x %s" % (at, raw.hex()))
                call(fn, [chunks, at])
                calls += 1
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return calls, renders


def read_output(path: Path, snap: Snap, renders: dict) -> dict:
    out = {"drivers": [], "calls": [], "functions": defaultdict(lambda: [0, 0]), "stubs": {},
           "open": []}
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
        else:
            raise ValueError("%s: bad line %r" % (path, line[:120]))
    return out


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
          snapshots: list | None = None) -> dict:
    """Run the spec on every snapshot of every side; compare each side with the first one."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    sides = {n: stored_side(n, snap_dir) for n in side_names}
    syms = side_symbols(sides, out_dir)
    logs = {}
    snaps = snapshots or spec.snapshots
    total = len(snaps) * len(sides)
    done = 0
    for state, ch in snaps:
        for s in sides:
            sn = Snap(s, state, ch, sides[s][0], syms[s], snap_dir)
            tag = "%s.%s" % (snap_name(state, ch), s)
            out, job = out_dir / (tag + ".tsv"), out_dir / (tag + ".job")
            n, renders = write_job(spec, sn, out, job)
            console = E.post_script(HERE / "CallCount.java", job.as_posix())
            if "CallCount drivers=" not in console:
                raise RuntimeError("CallCount.java did not complete: %s" % console[-800:])
            log = read_output(out, sn, renders)
            log["facts"] = sn.facts
            log["expected_drivers"] = n
            logs[(state, ch, s)] = log
            done += 1
            print("%d/%d %s %s: drivers %d/%d %s, ins %d rep %d, tick %d marked %d" % (
                done, total, snap_name(state, ch), s, len(log["drivers"]), n,
                sorted({d["status"].split("@")[0] for d in log["drivers"]}),
                sum(d["ins"] for d in log["drivers"]), sum(d["rep"] for d in log["drivers"]),
                sn.facts["bios_tick"], sn.facts["marked"]), flush=True)
    base, others = side_names[0], side_names[1:]
    report = {"sides": side_names, "snapshots": {}, "functions": {}}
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
                                   "stubs": lg["stubs"],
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
    print("OK" if rep["ok"] else "FAIL")


# --- frame loops -----------------------------------------------------------------------------

def loops(functions: list, out: Path) -> dict:
    """{reader: [...], target: [loop rows] or []} from FrameLoops.java on the original."""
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
                   help="orig, rebuild, asm, c, or NAME=EXE,MAP (';'-separated when a path has a comma)")
    p.add_argument("--chapters", default="1-30")
    p.add_argument("--jobs", type=int, default=4)
    p = sub.add_parser("count")
    p.add_argument("spec", type=Path)
    p.add_argument("--sides", default="orig,rebuild", help="the first side is the reference")
    p.add_argument("--chapters", help="only these chapters of the spec's snapshots")
    p = sub.add_parser("loops")
    p.add_argument("functions", nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "snap":
        sides = a.sides.split(";") if ";" in a.sides else a.sides.split(",")
        failed = snap(E.chapters(a.chapters), sides, a.jobs)
        for f in failed:
            print("FAIL", f)
        return 1 if failed else 0
    if a.cmd == "count":
        spec = parse_spec(a.spec.read_text(encoding="utf-8"), str(a.spec))
        snaps = spec.snapshots
        if a.chapters:
            keep = set(E.chapters(a.chapters))
            snaps = [s for s in snaps if s[1] in keep]
        sides = a.sides.split(",")
        if len(sides) < 2:
            raise SystemExit("count needs two sides or more")
        rep = count(spec, sides, WORK / "out" / a.spec.stem, snapshots=snaps)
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

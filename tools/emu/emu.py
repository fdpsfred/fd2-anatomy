#!/usr/bin/env python3
"""emu.py -- function-level emulation differential (layer 2): the same function of the original
FD2.EXE and of a rebuild is emulated from each side's own snapshot of the same battle-start save,
under one symbolic input spec, and the runs are compared.

  snap     take the battle-start snapshots (tests/saves/battle/chNN.sav, both sides), verify each
           one byte for byte against its EXE (layout.py) and keep it as emulator input
  run      emulate one function on both sides per its spec and compare

Snapshots (workspace/emu/snap/): the battle-start snapshots of battlesnap.py, shared with
tools/timing and tools/func_io; emu starts from the idle one (<side>/idle_chNN.ram.gz and .json),
the battle's first wait right after loading the save. The original's come from the shared cache
(battlesnap.original), taken only when it has none for the current inputs. The rebuild's
snapshots belong to the EXE and map copied into workspace/emu/snap/rebuild/; snapping a different
rebuild discards the old ones. Both sides of a chapter must hold the same game state.

Run: both sides are emulated by EmuRun.java on the FD2.LE program, which only supplies the
language: the snapshot's whole RAM is loaded, so the code that runs is the snapshot's. Names are
resolved here, per side: the original's from Ghidra (EmuSymbols.java), a rebuild's from its map
(symbols.py). Per run the emulator records every byte written (final value) and every live-in
byte (read before written). Each byte is classified:
  game    a data_fd2_ global (NAME+off), a heap block of a judged owner (*OWNER+off), a test
          buffer passed as an argument (bufN+off)
  other   any other static (CRT, AIL, unnamed), any other heap: counted, not compared
The stack and the code object are not recorded. Only the judged pointer fields are rewritten as
&NAME+off / &*OWNER+off / &function+off, so a pointer compares across the two layouts.

Compare, per run: status (must be ok on both sides), EAX unless the function returns void, and
the game writes must be equal (minus the reviewed exceptions, records/exceptions/ "## 函式級模擬差分");
the game live-in must be consistent: a location both sides read has the same value, a location
only one side read holds that value in the other side's snapshot.

The original's EmuRun.java output is taken from the shared cache (origout.py, namespace
OUT_NAMESPACE): it depends only on the snapshot's RAM, the job, EmuRun.java and Ghidra. --both
runs the original too, neither reading nor keeping a result.

Spec: a ```emu block in a markdown file, by default rebuild_info/records/emulation/<function>.md
(format in tools/emu/_index.md).

Usage:
  python tools/emu/emu.py snap [--chapters 1-30] [--sides orig,rebuild] [--exe E --map M] [--jobs 4]
  python tools/emu/emu.py run FUNCTION [--spec FILE.md] [--chapters 1,5] [--mutate-rebuild NAME+OFF=HEX] [--both]
"""
from __future__ import annotations

import argparse
import bisect
import concurrent.futures
import gzip
import hashlib
import json
import re
import shutil
import struct
import sys
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
import battlesnap as B  # noqa: E402
import dosrun  # noqa: E402
import layout as L  # noqa: E402
import origout as O  # noqa: E402
import snapshot  # noqa: E402
import symbols as Y  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "state_snap"))
import state_snap as SS  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import shared_cache  # noqa: E402

WORK = REPO / "workspace" / "emu"
SNAP = WORK / "snap"
RECORDS = REPO / "rebuild_info" / "records"
GHIDRA = O.GHIDRA
# the shared cache's namespace of the original's EmuRun.java output
OUT_NAMESPACE = "emu_original"
PROGRAM = "FD2.LE"
SIDES = ("orig", "rebuild")

RAM_SIZE = snapshot.MEMSIZE_MB << 20
BUF_STRIDE = 0x100000           # test buffer i is at RAM_SIZE + i * BUF_STRIDE (zero-filled)
SEED = "data_fd2_shared_rng_seed"
GAME_PREFIX = "data_fd2_"
# CRT globals the emulator needs: the original's are project names in Ghidra, a rebuild's the
# Watcom CLIB names in its map. Low and high end of the stack (__CHK compares ESP with the low one).
CRT_ALIAS = {"stack_low": {"orig": "data_crt_stk_check_stack_limit", "rebuild": "_STACKLOW"},
             "stack_top": {"orig": "data_crt_bootstrap_esp_at_entry", "rebuild": "_STACKTOP"}}
ESP_MARGIN = 0x100              # entry ESP sits this far below the top of the stack
ARENA = RAM_SIZE + 0x8000000    # blocks of the `alloc` and `dat` stubs (EmuRun.java), zero-filled
ARENA_SIZE = 0x4000000          # the most one run may allocate (EmuRun.java ARENA_SIZE refuses more)
ARENA_NAME = "arena"            # no game symbol is named so
WILD_NAME = "wild"              # outside the snapshot's RAM and not a buffer or the arena of this spec
MAX_BUFS = (ARENA - RAM_SIZE) // BUF_STRIDE
DAT_SIZE = "data_fd2_resource_last_loaded_resource_size"   # fd2_load_dat_resource leaves the size here
STUB_KINDS = ("plain", "eax", "alloc", "dat")
EXCEPTION_SECTION = "## 函式級模擬差分"
# returns: how many low bits of EAX are the return value (value = all 32; void = none)
RETURN_BITS = {"void": 0, "8": 8, "16": 16, "32": 32, "value": 32}


# --- Ghidra ----------------------------------------------------------------------------------

def post_script(script: Path, args: str, timeout: int = 3600) -> str:
    """Run a Ghidra script on FD2.LE; returns its console output, raises unless it succeeded."""
    body = json.dumps({"script_name": script.as_posix(), "args": args,
                       "timeout_seconds": timeout}).encode("utf-8")
    req = urllib.request.Request(
        "%s/run_ghidra_script?%s" % (GHIDRA, urllib.parse.urlencode({"program": PROGRAM})),
        data=body, headers={"Content-Type": "application/json"})
    # the slot is named after the script's tool folder (emu, timing, func_io post through here)
    with ghidra_slot.slot(script.parent.name), urllib.request.urlopen(req, timeout=timeout + 60) as r:
        resp = json.loads(r.read().decode("utf-8"))
    console = resp.get("console_output", resp.get("error", ""))
    if not resp.get("success"):
        raise RuntimeError("%s failed: %s" % (script.name, console[-1500:]))
    return console


def original_symbols(out: Path, objects) -> Y.Symbols:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    console = post_script(HERE / "EmuSymbols.java", out.as_posix())
    if "EmuSymbols functions=" not in console or not out.is_file():
        raise RuntimeError("EmuSymbols.java did not complete: %s" % console[-800:])
    return Y.from_ghidra(out.read_text(encoding="utf-8"), objects)


# --- snapshots -------------------------------------------------------------------------------

def chapters(text: str) -> list:
    out = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    for c in out:
        if not 1 <= c <= 30:
            raise ValueError("chapter %d outside 1..30" % c)
    return sorted(set(out))


sha1 = B.sha1


def snap_label(ch) -> str:
    """Name of a snapshot of a spec: the idle snapshot of a chapter (an int; tools/emu starts
    from the battle's first wait), or a state snapshot taken to order (its spec's path)."""
    return SS.snap_name(ch) if isinstance(ch, str) else B.snap_name("idle", ch)


def out_label(ch) -> str:
    """Prefix of a snapshot's output files and report line: chNN, or the taken snapshot's name."""
    return SS.snap_name(ch) if isinstance(ch, str) else "ch%02d" % ch


def snap_path(snap_dir: Path, side: str, ch, ext: str) -> Path:
    """A chapter's idle snapshot in snap_dir; a state snapshot in tools/state_snap's directory."""
    return (SS.SNAP if isinstance(ch, str) else snap_dir) / side / (snap_label(ch) + ext)


def snap(chs: list, sides: list, exe: Path | None = None, map_path: Path | None = None,
         jobs: int = 4, snap_dir: Path = SNAP) -> list:
    """Take the battle-start snapshots of the chapters on the sides (battlesnap.py; the
    original's from the shared cache, taken only when it has none); returns the failures. The
    rebuild is exe + map_path, or built from src/ when both are None."""
    if any(s not in SIDES for s in sides):
        raise ValueError("sides: orig and/or rebuild")
    exes = {"orig": (dosrun.ORIGINAL_EXE, None)}
    if "rebuild" in sides:
        if (exe is None) != (map_path is None):
            raise ValueError("a rebuild needs both its EXE and its map")
        if exe is None:
            import build_fd2
            build = snap_dir / "build"
            if build_fd2.build(build, with_map=True) != 0:
                raise RuntimeError("rebuild build failed")
            exe, map_path = build / "out" / "FD2.EXE", build / "out" / "fd2.map"
        rd = snap_dir / "rebuild"
        if (rd / "FD2.EXE").is_file() and sha1(rd / "FD2.EXE") != sha1(exe):
            shutil.rmtree(rd)               # snapshots of another rebuild
        rd.mkdir(parents=True, exist_ok=True)
        if not (rd / "FD2.EXE").is_file():
            shutil.copyfile(map_path, rd / "fd2.map")
            shutil.copyfile(exe, rd / "FD2.EXE")
        exes["rebuild"] = (rd / "FD2.EXE", rd / "fd2.map")
    osyms = original_symbols(snap_dir / "orig_symbols.tsv",
                             snapshot.le_objects(dosrun.ORIGINAL_EXE))
    syms = {"orig": osyms}
    if "rebuild" in exes:
        rexe, rmap = exes["rebuild"]
        syms["rebuild"] = Y.load_map(rmap, snapshot.le_objects(rexe), osyms)
    getds = {s: syms[s].addr(L.GETDS) for s in syms}

    def one(s, c):
        how = B.snap_side(s, c, exes[s][0], exes[s][1], syms[s], getds[s], snap_dir)
        return how, json.loads(snap_path(snap_dir, s, c, ".json").read_text(encoding="utf-8"))
    failed = []
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futs = {(s, c): pool.submit(one, s, c) for c in chs for s in sides}
        for (s, c), j in futs.items():
            try:
                how, info = j.result()
                print("%s ch%02d (%s): objects %s, code diffs %s" % (
                    s, c, how, " ".join("%d@0x%X" % (o["number"], o["runtime_base"])
                                        for o in info["objects"]), info["checks"]["code_diffs"]),
                      flush=True)
            except Exception as e:
                failed.append("%s ch%02d: %s" % (s, c, e))
    for c in chs:
        infos = [snap_path(snap_dir, s, c, ".json") for s in SIDES]
        if all(p.is_file() for p in infos):
            a, b = (json.loads(p.read_text(encoding="utf-8"))["game_state"] for p in infos)
            if a != b:
                failed.append("ch%02d: the two sides hold different game state: %s"
                              % (c, sorted(k for k in a if a[k] != b.get(k))))
    return failed


def cmd_snap(args) -> int:
    try:
        failed = snap(chapters(args.chapters), args.sides.split(","), args.exe, args.map,
                      args.jobs)
    except ValueError as e:
        raise SystemExit(str(e))
    for f in failed:
        print("FAIL", f)
    return 1 if failed else 0


# --- spec ------------------------------------------------------------------------------------

BUF_NAME = re.compile(r"^buf(\d+)$")        # the test buffer of argument N (no game symbol is named so)
REF = re.compile(r"^(\*?)([A-Za-z_$][\w$]*)\+(0x[0-9A-Fa-f]+|\d+)$")


@dataclass
class Spec:
    function: str
    returns: str = "value"
    snapshots: list = field(default_factory=list)
    args: list = field(default_factory=list)        # per arg: list of ints, or "buf"
    seeds: list | None = None
    patches: list = field(default_factory=list)     # (deref, name, off, bytes)
    owners: list = field(default_factory=list)
    pointers: set = field(default_factory=set)      # (NAME or *OWNER, off)
    stubs: list = field(default_factory=list)       # (function, kind of STUB_KINDS, eax value or None)
    maxsteps: int = 2_000_000


def value_range(text: str, top: int = 0xFFFFFFFF) -> list:
    """`A`, `A-B`, or several of them separated by commas: the values in the order written, each
    once, none above `top`. A negative argument is written as its uint32 value."""
    out, spans = [], []
    for part in text.split(","):
        lo, _, hi = part.strip().partition("-")
        lo, hi = int(lo, 0), int(hi or lo, 0)
        if hi < lo:
            raise ValueError("empty range %s" % part.strip())
        if hi > top:
            raise ValueError("%s is above 0x%X" % (part.strip(), top))
        if any(lo <= b and a <= hi for a, b in spans):
            raise ValueError("%s repeats a value of the same line" % part.strip())
        spans.append((lo, hi))
        out.extend(range(lo, hi + 1))
    return out


def parse_ref(text: str) -> tuple:
    m = REF.match(text)
    if not m:
        raise ValueError("bad reference %r (NAME+OFF or *OWNER+OFF)" % text)
    return m.group(1) == "*", m.group(2), int(m.group(3), 0)


def parse_spec(md: str, where: str) -> Spec:
    m = re.search(r"^```emu\n(.*?)^```", md, re.S | re.M)
    if not m:
        raise ValueError("%s: no ```emu block" % where)
    spec = None
    for n, raw in enumerate(m.group(1).splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        key, _, rest = line.partition(" ")
        rest = rest.strip()
        try:
            if key == "function":
                spec = Spec(rest)
                continue
            if spec is None:
                raise ValueError("the first line must be 'function NAME'")
            if key == "returns":
                if rest not in RETURN_BITS:
                    raise ValueError("returns %s" % "|".join(RETURN_BITS))
                spec.returns = rest
            elif key == "snapshots":
                spec.snapshots = [s for s in spec.snapshots if isinstance(s, str)] + chapters(rest)
            elif key == "snapshot":
                if not SS.is_state_spec(rest):
                    raise ValueError("snapshot SPEC.md (a tools/state_snap spec, from the repo root)")
                SS.load(rest)                       # the spec must exist and parse
                spec.snapshots.append(rest)
            elif key == "arg":
                spec.args.append("buf" if rest == "buf" else value_range(rest))
            elif key == "seed":
                spec.seeds = value_range(rest, 0xFFFF)      # the seed is 16 bits
            elif key == "patch":
                ref, _, val = rest.partition("=")
                deref, name, off = parse_ref(ref)
                spec.patches.append((deref, name, off, bytes.fromhex(val)))
            elif key == "stub":
                f = rest.split()
                if not 1 <= len(f) <= 2:
                    raise ValueError("stub FUNCTION [eax=VALUE|alloc|dat]")
                kind, value = (f[1] if len(f) == 2 else "plain"), None
                if kind.startswith("eax="):
                    m = BUF_NAME.match(kind[4:])
                    value = ("buf", int(m.group(1))) if m else value_range(kind[4:])
                    if not m and len(value) != 1:
                        raise ValueError("stub FUNCTION eax=VALUE takes one value or bufN")
                    kind, value = "eax", value if m else value[0]
                elif kind not in ("plain", "alloc", "dat") or len(f) == 2 and kind == "plain":
                    raise ValueError("stub FUNCTION [eax=VALUE|alloc|dat]")
                if any(s[0] == f[0] for s in spec.stubs) or f[0] == spec.function:
                    raise ValueError("%s is stubbed twice or is the function under test" % f[0])
                spec.stubs.append((f[0], kind, value))
            elif key == "owner":
                spec.owners.append(rest)
            elif key == "pointer":
                deref, name, off = parse_ref(rest)
                spec.pointers.add(("*" + name if deref else name, off))
            elif key == "maxsteps":
                spec.maxsteps = int(rest)
            else:
                raise ValueError("unknown key %r" % key)
        except ValueError as e:
            raise ValueError("%s: emu line %d: %s" % (where, n, e)) from None
    if spec is None or not spec.snapshots:
        raise ValueError("%s: needs function and snapshots" % where)
    if len(spec.args) > MAX_BUFS:
        raise ValueError("%s: more than %d arguments" % (where, MAX_BUFS))
    for name, kind, value in spec.stubs:
        if kind == "eax" and isinstance(value, tuple) and (
                value[1] >= len(spec.args) or spec.args[value[1]] != "buf"):
            raise ValueError("%s: stub %s eax=buf%d: bufN is the buffer of argument N (an `arg buf` "
                             "line)" % (where, name, value[1]))
    for o, _ in spec.pointers:
        if o.startswith("*") and o[1:] not in spec.owners:
            raise ValueError("%s: pointer field in %s, which is not an owner" % (where, o))
    for deref, name, off, val in spec.patches:
        m = BUF_NAME.match(name)
        if not m:
            continue
        i = int(m.group(1))
        if deref or i >= len(spec.args) or spec.args[i] != "buf" or off + len(val) > BUF_STRIDE:
            raise ValueError("%s: patch %s%s+0x%x: bufN is the buffer of argument N (an `arg buf` "
                             "line), patched inside it" % (where, "*" if deref else "", name, off))
    return spec


def load_exceptions(records: Path = RECORDS) -> dict:
    """Game globals excluded from the compared writes: name -> the exception record."""
    out = {}
    for p in sorted((records / "exceptions").glob("*.md")):
        if p.name == "_index.md":
            continue
        text = p.read_text(encoding="utf-8")
        if EXCEPTION_SECTION not in text:
            continue
        body = text.split(EXCEPTION_SECTION, 1)[1].split("\n## ", 1)[0]
        rows = [r for r in body.splitlines() if r.startswith("|")]
        if len(rows) < 3 or [c.strip() for c in rows[0].strip("|").split("|")] != ["全域"]:
            raise ValueError("%s: %s needs a | 全域 | table" % (p, EXCEPTION_SECTION))
        for r in rows[2:]:
            name = r.strip("|").strip().strip("`")
            if not name.startswith(GAME_PREFIX):
                raise ValueError("%s: %r is not a game global" % (p, name))
            out[name] = p.name
    return out


# --- one side --------------------------------------------------------------------------------

class Side:
    """One side's snapshot of one chapter, with its symbols and the spec's judged owners."""

    def __init__(self, name: str, chapter: int, syms: Y.Symbols, spec: Spec,
                 snap_dir: Path = SNAP):
        self.name, self.syms, self.spec = name, syms, spec
        self.ram_path = snap_path(snap_dir, name, chapter, ".ram.gz")
        if not snap_path(snap_dir, name, chapter, ".json").is_file():
            raise RuntimeError("no %s snapshot %s in %s: %s" % (
                name, snap_label(chapter), snap_path(snap_dir, name, chapter, "").parent,
                "take it with tools/state_snap/state_snap.py take"
                if isinstance(chapter, str) else "run `emu.py snap` first"))
        info = json.loads(snap_path(snap_dir, name, chapter, ".json").read_text(encoding="utf-8"))
        if isinstance(chapter, str):            # checked against its own spec before use
            exe = dosrun.ORIGINAL_EXE if name == "orig" else snap_dir / name / "FD2.EXE"
            SS.verify(chapter, name, SS.SNAP / name / snap_label(chapter), exe, syms)
        self.layout = L.Layout.from_json(info["objects"])
        with gzip.open(self.ram_path) as f:
            self.ram = f.read()
        self.exe_sha1 = info["exe_sha1"]
        self.blocks = []                    # (start, end, owner), sorted
        for o in spec.owners:
            v = self.dword(self.lin(o))
            n = snapshot.heap_size(self.ram, v)         # raises unless a used heap block
            if any(s == v for s, _, _ in self.blocks):
                raise ValueError("%s: block 0x%X has two owners" % (name, v))
            self.blocks.append((v, v + n, o))
        self.blocks.sort()
        self._starts = [b[0] for b in self.blocks]
        self._cls = {}
        self._patches = None

    def lin(self, name: str) -> int:
        alias = CRT_ALIAS.get(name)
        return self.layout.to_linear(self.syms.addr(alias[self.name] if alias else name))

    def dword(self, lin: int) -> int:
        return int.from_bytes(self.ram[lin:lin + 4], "little") if lin + 4 <= len(self.ram) else 0

    def byte(self, lin: int) -> int:
        return self.ram[lin] if lin < len(self.ram) else 0

    def block(self, lin: int):
        k = bisect.bisect_right(self._starts, lin) - 1
        return self.blocks[k] if k >= 0 and lin < self.blocks[k][1] else None

    def classify(self, lin: int) -> tuple:
        """(class, name, offset); class game | other | skip."""
        c = self._cls.get(lin)
        if c is None:
            c = self._cls[lin] = self._classify(lin)
        return c

    def _classify(self, lin: int) -> tuple:
        if lin >= RAM_SIZE:
            # Outside the snapshot's RAM only what the tool put there for this spec is game data: the
            # buffer of a `buf` argument, the arena when a stub allocates. Any other address is a wild
            # one (the original's own overruns reach them: free() following a clobbered heap header);
            # what lands there depends on the layout like any other heap byte, so it is only counted.
            if ARENA <= lin < ARENA + ARENA_SIZE and any(k in ("alloc", "dat") for _, k, _ in self.spec.stubs):
                return "game", ARENA_NAME, lin - ARENA
            i = (lin - RAM_SIZE) // BUF_STRIDE
            if lin < ARENA and i < len(self.spec.args) and self.spec.args[i] == "buf":
                return "game", "buf%d" % i, (lin - RAM_SIZE) % BUF_STRIDE
            return "other", WILD_NAME, 0
        st = self.layout.to_static(lin)
        if st is not None:
            if st[0] == 1:
                return "skip", "code", 0
            nm = self.syms.name(st[1])
            if nm is None:
                return "other", "static:%x" % st[1], 0
            return ("game" if nm[0].startswith(GAME_PREFIX) else "other"), nm[0], nm[1]
        b = self.block(lin)
        if b is not None:
            return "game", "*" + b[2], lin - b[0]
        return "other", "lin:%x" % lin, 0

    def token(self, v: int) -> str:
        """A pointer value as a layout-independent token."""
        if v == 0:
            return "&0"
        st = self.layout.to_static(v)
        if st is not None:
            nm = self.syms.function(st[1]) if st[0] == 1 else self.syms.name(st[1])
            if nm is not None:
                return "&%s+%x" % nm
        b = self.block(v)
        if b is not None:
            return "&*%s+%x" % (b[2], v - b[0])
        for s, e, o in self.blocks:
            if v == e:                      # one past the end of a block
                return "&*%s+%x" % (o, v - s)
        return "&?%08X" % v

    def resolve(self, name: str, off: int):
        """Linear address of a game location NAME+off / *OWNER+off / bufN+off in this snapshot,
        or None when this side has no such name."""
        if name == ARENA_NAME:
            return ARENA + off
        if BUF_NAME.match(name):
            return RAM_SIZE + int(name[3:]) * BUF_STRIDE + off
        if name.startswith("*"):
            for s, e, o in self.blocks:
                if o == name[1:]:
                    return s + off if s + off < e else None
            return None
        try:
            lin = self.lin(name) + off
        except KeyError:
            return None
        st = self.layout.to_static(lin)
        nm = self.syms.name(st[1]) if st else None
        return lin if nm == (name, off) else None

    def patch_base(self, deref: bool, name: str) -> int:
        """Linear address a patch NAME+off / *OWNER+off / bufN+off counts its offset from."""
        if not deref and BUF_NAME.match(name):
            return RAM_SIZE + int(name[3:]) * BUF_STRIDE
        return self.dword(self.lin(name)) if deref else self.lin(name)

    def patch_bytes(self) -> dict:
        """{lin: byte} the spec's patches write before every run."""
        if self._patches is not None:
            return self._patches
        out = self._patches = {}
        for deref, name, off, val in self.spec.patches:
            base = self.patch_base(deref, name)
            for i, b in enumerate(val):
                out[base + off + i] = b
        return out

    def preset(self, key: str) -> dict:
        """{lin: byte} written before the run `key` starts: the patches, then its seed."""
        out = dict(self.patch_bytes())
        if self.spec.seeds is not None:
            seed, a = int(key.rsplit(",", 1)[-1], 16), self.lin(SEED)
            out[a], out[a + 1] = seed & 0xFF, seed >> 8
        return out

    def initial(self, name: str, off: int, preset: dict | None = None):
        """The value a run started with at a normalised game location, as the compare renders
        it: the snapshot's byte, or what `preset` wrote there before the run. None for the arena:
        what a block held when the run read it (zero, or a loaded resource) is not known here."""
        lin = self.resolve(name, off)
        if lin is None or name == ARENA_NAME:
            return None
        preset = preset or {}
        at = lambda a: preset.get(a, self.byte(a))
        if (name, off) in self.spec.pointers:
            return self.token(sum(at(lin + k) << (8 * k) for k in range(4)))
        return "%02X" % at(lin)

    def normalise(self, raw: dict) -> tuple:
        """{lin: byte} -> ({(name, off): value} of the game bytes, Counter of the other names)."""
        game, other = {}, Counter()
        for lin, v in raw.items():
            c, n, o = self.classify(lin)
            if c == "game":
                game[(n, o)] = "%02X" % v
            elif c == "other":
                other[n] += 1
        for n, o in self.spec.pointers:
            ks = [(n, o + k) for k in range(4)]
            if all(k in game for k in ks):
                v = int("".join(game[k] for k in reversed(ks)), 16)
                for k in ks:
                    del game[k]
                game[(n, o)] = self.token(v)
        return game, other


# --- jobs ------------------------------------------------------------------------------------

def run_keys(spec: Spec) -> list:
    """[(key, args, seed)] in run order: every combination of the arg values, then the seed."""
    combos = [([], [])]
    for i, a in enumerate(spec.args):
        vals = [RAM_SIZE + i * BUF_STRIDE] if a == "buf" else a
        combos = [(k + ["buf%d" % i if a == "buf" else "%x" % v], v_ + [v])
                  for k, v_ in combos for v in vals]
    seeds = spec.seeds if spec.seeds is not None else [None]
    return [(",".join(k + ["-" if s is None else "%x" % s]), v, s)
            for k, v in combos for s in seeds]


def ret_pop(ram: bytes, entry: int, lo: int, hi: int, name: str) -> int:
    """Bytes a function pops off the stack itself (its RET n), from its code in RAM: every RET
    reachable from the entry by direct control flow (inside the code object [lo, hi), CALLs not
    entered; a JMP out of the function's own range is followed, since Watcom functions may end
    in a jump to an epilogue shared with another function) must agree. A path that leaves by an
    indirect JMP cannot be followed: the function is then refused."""
    import capstone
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


def stub_lines(side: Side, spec: Spec, dat_dir: Path = None) -> list:
    """The job lines of the spec's stubs on one side."""
    lines = []
    kinds = {k for _, k, _ in spec.stubs}
    if kinds & {"alloc", "dat"}:
        lines.append("arena %x" % ARENA)
    if "dat" in kinds:
        # the game files are not under version control: a linked worktree has none of its own
        dat_dir = dat_dir or shared_cache.game_dir()
        files = sorted(p for p in dat_dir.iterdir() if p.suffix.upper() == ".DAT")
        if not files:
            raise ValueError("no DAT file in %s" % dat_dir)
        lines += ["dat %s %s" % (p.name.upper(), p.as_posix()) for p in files]
    code = next(o for o in side.layout.objects if o.number == 1)
    for i, (name, kind, value) in enumerate(spec.stubs):
        a = side.lin(name)
        pop = ret_pop(side.ram, a, code.runtime_base, code.runtime_base + code.size, name)
        if kind == "eax":
            kind = "eax=%x" % (RAM_SIZE + value[1] * BUF_STRIDE if isinstance(value, tuple) else value)
        elif kind == "dat":
            kind = "dat=%x" % side.lin(DAT_SIZE)
        lines.append("stub %x %x %d %s" % (a, pop, i, kind))
    return lines


def dat_canonical(body: str) -> tuple:
    """origout.run's view of a job: what identifies it names each DAT file by its content, not
    by where this checkout keeps it."""
    out = []
    for line in body.splitlines():
        f = line.split(" ", 2)
        if f[0] == "dat":
            line = "dat %s sha256=%s" % (f[1], hashlib.sha256(Path(f[2]).read_bytes()).hexdigest())
        out.append(line)
    return body, "\n".join(out) + "\n", lambda text: text


def write_job(side: Side, spec: Spec, ram_path: Path, out: Path, job: Path,
              extra: list = ()) -> int:
    lo, hi = side.dword(side.lin("stack_low")), side.dword(side.lin("stack_top"))
    esp = (hi - ESP_MARGIN) & ~0xF
    if not lo < esp < hi:
        raise ValueError("%s: stack [0x%X,0x%X) too small" % (side.name, lo, hi))
    code = next(o for o in side.layout.objects if o.number == 1)
    lines = ["ram %s" % ram_path.as_posix(), "out %s" % out.as_posix(),
             "entry %x" % side.lin(spec.function), "esp %x" % esp, "maxsteps %d" % spec.maxsteps,
             "norecord %x %x" % (lo, hi),
             "norecord %x %x" % (code.runtime_base, code.runtime_base + code.size)]
    lines += stub_lines(side, spec)
    for lin, b in sorted(side.patch_bytes().items()):
        lines.append("common %x %02x" % (lin, b))
    for deref, name, off, val in extra:
        base = side.patch_base(deref, name)
        lines.append("common %x %s" % (base + off, val.hex()))
    seed = side.lin(SEED) if spec.seeds is not None else None
    keys = run_keys(spec)
    for key, argv, s in keys:
        lines.append("run %s %s" % (key, ",".join("%x" % v for v in argv) or "-"))
        if s is not None:
            lines.append("w %x %s" % (seed, s.to_bytes(2, "little").hex()))
    job.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(keys)


def parse_stretches(text: str) -> dict:
    out = {}
    for part in text.split(";"):
        if part:
            a, _, h = part.partition(":")
            a = int(a, 16)
            for i, b in enumerate(bytes.fromhex(h)):
                out[a + i] = b
    return out


def read_output(path: Path) -> dict:
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if len(f) != 7:
            raise ValueError("%s: bad line %r" % (path, line[:120]))
        rows[f[0]] = {"status": f[1], "eax": f[2], "steps": int(f[3]),
                      "w": parse_stretches(f[4]), "r": parse_stretches(f[5]), "t": f[6]}
    return rows


# --- compare ---------------------------------------------------------------------------------

def compare(spec: Spec, a: Side, b: Side, ra: dict, rb: dict, ignore: dict) -> dict:
    """Compare the runs of side a (the original) and side b (the rebuild)."""
    rep = {"runs": 0, "behaviour_mismatch": [], "input_inconsistent": [], "not_ok": [],
           "status": Counter(), "unresolved": Counter(), "other_out": Counter(),
           "other_in": Counter(), "ignored": Counter(), "steps": {}}
    outcomes = set()
    steps = {"orig": [], "rebuild": []}
    for key in sorted(set(ra) | set(rb)):
        x, y = ra.get(key), rb.get(key)
        rep["runs"] += 1
        if x is None or y is None:
            rep["behaviour_mismatch"].append((key, ["missing on one side"]))
            continue
        rep["status"]["orig " + x["status"].split("@")[0]] += 1
        rep["status"]["rebuild " + y["status"].split("@")[0]] += 1
        steps["orig"].append(x["steps"])
        steps["rebuild"].append(y["steps"])
        if x["status"] != "ok" or y["status"] != "ok":
            rep["not_ok"].append((key, x["status"], y["status"]))
            continue
        (xo, xother), (yo, yother) = a.normalise(x["w"]), b.normalise(y["w"])
        xi, xiother = a.normalise(x["r"])
        yi, yiother = b.normalise(y["r"])
        rep["other_out"].update({"orig": sum(xother.values()), "rebuild": sum(yother.values())})
        rep["other_in"].update({"orig": sum(xiother.values()), "rebuild": sum(yiother.values())})
        for out in (xo, yo):
            for k in [k for k in out if k[0] in ignore]:
                rep["ignored"][k[0]] += 1
                del out[k]
        diffs = []
        mask = (1 << RETURN_BITS[spec.returns]) - 1
        ret = int(x["eax"], 16) & mask
        if ret != int(y["eax"], 16) & mask:
            diffs.append("eax %s | %s" % (x["eax"], y["eax"]))
        if x.get("t", "") != y.get("t", ""):
            diffs.append("stubbed calls %s | %s" % tuple(stub_trace(spec, r.get("t", "")) for r in (x, y)))
        if xo != yo:
            diffs += ["out %s+%x: %s | %s" % (n, o, xo.get((n, o)), yo.get((n, o)))
                      for n, o in sorted(set(xo) | set(yo)) if xo.get((n, o)) != yo.get((n, o))][:8]
        if diffs:
            rep["behaviour_mismatch"].append((key, diffs))
        bad = []
        for k in set(xi) | set(yi):
            vx, vy = xi.get(k), yi.get(k)
            if vx is not None and vy is not None:
                if vx != vy:
                    bad.append("%s+%x %s|%s" % (k[0], k[1], vx, vy))
                continue
            known, other = (vx, b) if vx is not None else (vy, a)
            v = other.initial(*k, other.preset(key))
            if v is None:
                rep["unresolved"][k[0]] += 1
            elif v != known:
                bad.append("%s+%x %s|%s snapshot %s" % (k[0], k[1], known, other.name, v))
        if bad:
            rep["input_inconsistent"].append((key, sorted(bad)[:8]))
        outcomes.add((ret,
                      tuple(sorted((k, v) for k, v in xo.items() if k[0] != SEED))))
    rep["distinct_outcomes"] = len(outcomes)
    rep["steps"] = {s: [min(v), max(v)] for s, v in steps.items() if v}
    rep["ok"] = not (rep["behaviour_mismatch"] or rep["input_inconsistent"] or rep["not_ok"])
    return rep


def stub_trace(spec: Spec, t: str, limit: int = 12) -> str:
    """EmuRun's call trace with the stubs' names, cut to its first `limit` items."""
    items = [i for i in t.split(",") if i]
    named = ["%s%s" % (spec.stubs[int(i.split("*")[0])][0], "*" + i.split("*")[1] if "*" in i else "")
             for i in items[:limit]]
    return ", ".join(named) + (" ... (%d more)" % (len(items) - limit) if len(items) > limit else "") or "-"


def print_report(ch: int, rep: dict) -> None:
    print("%s: runs=%d behaviour_mismatch=%d input_inconsistent=%d not_ok=%d status=%s "
          "distinct_outcomes=%d steps=%s original=%s" % (
              out_label(ch), rep["runs"], len(rep["behaviour_mismatch"]), len(rep["input_inconsistent"]),
              len(rep["not_ok"]), dict(rep["status"]), rep["distinct_outcomes"], rep["steps"],
              rep.get("original")))
    if rep["ignored"]:
        print("  exceptions applied (writes removed):", dict(rep["ignored"]))
    print("  other bytes (not compared): written %s, live-in %s"
          % (dict(rep["other_out"]), dict(rep["other_in"])))
    if rep["unresolved"]:
        print("  one-sided reads the other side cannot name:", dict(rep["unresolved"].most_common(8)))
    for k, d in rep["behaviour_mismatch"][:6]:
        print("  BEHAVIOUR %s: %s" % (k, d))
    for k, d in rep["input_inconsistent"][:6]:
        print("  INPUT %s: %s" % (k, d))
    for k, sx, sy in rep["not_ok"][:6]:
        print("  NOT OK %s: %s | %s" % (k, sx, sy))


def run_function(spec: Spec, chs: list, snap_dir: Path = SNAP, out_dir: Path | None = None,
                 mutate: list = (), ignore: dict | None = None, both: bool = False) -> dict:
    """Emulate spec.function on both sides for each chapter and compare; chapter -> report (its
    'original' says where the original's output came from: origout.run). mutate: (deref, name,
    off, bytes) written on the rebuild side only. both: run the original too, without the cache."""
    ignore = load_exceptions() if ignore is None else ignore
    out_dir = out_dir or WORK / "out" / spec.function
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    reb_exe = snap_dir / "rebuild" / "FD2.EXE"
    if not reb_exe.is_file():
        raise RuntimeError("no rebuild snapshots in %s: run `emu.py snap` first" % snap_dir)
    osyms = original_symbols(out_dir / "orig_symbols.tsv",
                             snapshot.le_objects(dosrun.ORIGINAL_EXE))
    syms = {"orig": osyms,
            "rebuild": Y.load_map(snap_dir / "rebuild" / "fd2.map", snapshot.le_objects(reb_exe),
                                  osyms)}
    exe_sha = {"orig": sha1(dosrun.ORIGINAL_EXE), "rebuild": sha1(reb_exe)}
    reports = {}
    for ch in chs:
        sides, raw, how = {}, {}, None
        for s in SIDES:
            side = Side(s, ch, syms[s], spec, snap_dir)
            if side.exe_sha1 != exe_sha[s]:
                raise RuntimeError("%s %s: the snapshot was taken with another EXE; snap again"
                                   % (s, out_label(ch)))
            sides[s] = side
            out = out_dir / ("%s.%s.tsv" % (out_label(ch), s))
            job = out_dir / ("%s.%s.job" % (out_label(ch), s))
            n = write_job(side, spec, side.ram_path, out, job, mutate if s == "rebuild" else ())
            marker = "EmuRun runs=%d " % n
            if s == "orig":
                how = O.run(HERE / "EmuRun.java", marker, OUT_NAMESPACE, snap_label(ch),
                            side.ram, job, post_script, canonical=dat_canonical, both=both)
            else:
                O.run_script(post_script, HERE / "EmuRun.java", job, marker)
            raw[s] = read_output(out)
        rep = compare(spec, sides["orig"], sides["rebuild"], raw["orig"], raw["rebuild"], ignore)
        rep["original"] = how
        (out_dir / ("%s.report.json" % out_label(ch))).write_text(json.dumps(
            {k: (dict(v) if isinstance(v, Counter) else v) for k, v in rep.items()}, indent=1),
            encoding="utf-8")
        reports[ch] = rep
    return reports


def cmd_run(args) -> int:
    spec_path = args.spec or RECORDS / "emulation" / ("%s.md" % args.function)
    spec = parse_spec(spec_path.read_text(encoding="utf-8"), str(spec_path))
    if spec.function != args.function:
        raise SystemExit("%s specifies %s, not %s" % (spec_path, spec.function, args.function))
    mutate = []
    for m in args.mutate_rebuild:
        ref, _, val = m.partition("=")
        mutate.append(parse_ref(ref) + (bytes.fromhex(val),))
    reports = run_function(spec, chapters(args.chapters) if args.chapters else spec.snapshots,
                           mutate=mutate, both=args.both)
    for ch, rep in reports.items():
        print_report(ch, rep)
    return 0 if all(r["ok"] for r in reports.values()) else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("snap")
    p.add_argument("--chapters", default="1-30")
    p.add_argument("--sides", default="orig,rebuild")
    p.add_argument("--exe", type=Path, help="a rebuild FD2.EXE (with --map); default: build src/")
    p.add_argument("--map", type=Path)
    p.add_argument("--jobs", type=int, default=4, help="DOSBox-X runs at the same time")
    p = sub.add_parser("run")
    p.add_argument("function")
    p.add_argument("--spec", type=Path)
    p.add_argument("--chapters", help="override the spec's snapshots")
    p.add_argument("--mutate-rebuild", action="append", default=[], metavar="NAME+OFF=HEX",
                   help="also write these bytes on the rebuild side only (checks the compare)")
    p.add_argument("--both", action="store_true",
                   help="run the original too instead of taking its output from the shared cache")
    args = ap.parse_args(argv)
    return cmd_snap(args) if args.cmd == "snap" else cmd_run(args)


if __name__ == "__main__":
    sys.exit(main())

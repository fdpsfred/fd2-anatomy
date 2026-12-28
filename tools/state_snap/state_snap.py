#!/usr/bin/env python3
"""state_snap.py -- state snapshots taken to order, for the functions the two battle snapshots of
tools/emu/battlesnap.py (idle, range) never call: a judge's spec says which save to start from,
which keys to type (the whole-game differential's key injector and schedule grammar), at which
checkpoint to take the snapshot, and what the snapshot must show (conditions the judge read off
the asm: a global's value, a function on the call chain). Both sides are taken into SNAP; a
snapshot is handed to tools/timing, tools/emu and tools/func_io only when it passes its checks,
which they redo, against the facts recorded at take time, before every use, together with the
check that it was taken with the EXE of the side they run. The original's is kept in the shared
cache (namespace NAMESPACE, key = the snapshot's name).

  take    take a spec's snapshot on the sides
  check   check the snapshots already taken

Spec: the first ```statesnap block of a markdown file (format in tools/state_snap/spec.md). The
snapshot is named after the spec's path in the repository (snap_name); a tool's spec names it by
that path.

Usage:
  python tools/state_snap/state_snap.py take SPEC.md... [--sides orig,rebuild]
  python tools/state_snap/state_snap.py check SPEC.md... [--sides orig,rebuild]
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import operator
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "emu"))
sys.path.insert(0, str(REPO / "tools" / "timing"))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
sys.path.insert(0, str(REPO / "tools" / "program_analysis" / "data_audit"))
import dosrun  # noqa: E402
import frames as FR  # noqa: E402
import keyinj  # noqa: E402
import layout as L  # noqa: E402
import origcache  # noqa: E402
import parse_le_fixup  # noqa: E402
import shared_cache  # noqa: E402
import snapshot  # noqa: E402
import wgd  # noqa: E402

PREFIX = "ss_"
NAMESPACE = "state_snap_original"
ORIG = "orig"
CACHED_MARKER = "cached_%s.json"
# where the snapshots are taken to and read from: <side>/<name>.ram.gz and .json, with each side's
# EXE and map next to them (tools/timing prepare_sides); tests point it elsewhere
SNAP = REPO / "workspace" / "state_snap" / "snap"
# the stack bounds, as the CRT names them on each side (tools/emu/emu.py CRT_ALIAS)
STACK = {"orig": ("data_crt_stk_check_stack_limit", "data_crt_bootstrap_esp_at_entry"),
         "rebuild": ("_STACKLOW", "_STACKTOP")}
OPS = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le,
       ">": operator.gt, ">=": operator.ge}
EXPECT = re.compile(r"^([A-Za-z_$][\w$]*)(?:\+(0x[0-9A-Fa-f]+|\d+))?:([124])$")
# Top-level definitions of this file that do not take or check a snapshot: not part of the
# original's fingerprint, so changing them keeps the kept snapshot.
NOT_RUN = ("NAMESPACE", "CACHED_MARKER", "SNAP", "NOT_RUN", "cache_key", "payload",
           "reader_layout", "original_inputs", "original", "snap_side", "tool_sides", "take_spec",
           "check_spec", "main")


# --- spec ------------------------------------------------------------------------------------

@dataclass
class Spec:
    path: Path
    name: str                                       # snap_name(path)
    save: Path = None
    keys: str = ""                                  # schedule text (keyinj grammar)
    at: int = None                                  # checkpoint: keys read
    unsettled: bool = False                         # the checkpoint need not be settled
    stack: list = field(default_factory=list)       # functions that must be on the call chain
    expects: list = field(default_factory=list)     # (name, off, width, op, value)
    block: str = ""                                 # the ```statesnap block, as written

    @property
    def schedule(self) -> keyinj.Schedule:
        return keyinj.parse(self.keys)


def is_state_spec(state) -> bool:
    """A tool's snapshot that names a state snapshot spec (a path ending in .md) rather than a
    battle state or a chapter."""
    return isinstance(state, str) and state.endswith(".md")


def snap_name(spec_path) -> str:
    """ss_ and the spec's path in the repository without .md, '/' written '.': specs of the same
    file name in different folders get different snapshots and cache keys."""
    p = Path(spec_path)
    p = (p if p.is_absolute() else REPO / p).resolve()
    try:
        rel = p.relative_to(REPO.resolve())
    except ValueError:
        raise ValueError("%s: a state snapshot spec must be inside the repository"
                         % spec_path) from None
    return PREFIX + rel.with_suffix("").as_posix().replace("/", ".")


def parse_spec(md: str, path: Path) -> Spec:
    m = re.search(r"^```statesnap\n(.*?)^```", md, re.S | re.M)
    if not m:
        raise ValueError("%s: no ```statesnap block" % path)
    spec = Spec(path, snap_name(path), block=m.group(1))
    keys = []
    for n, raw in enumerate(m.group(1).splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        f = line.split()
        try:
            key = f[0]
            if key == "save":
                if len(f) != 2 or spec.save is not None:
                    raise ValueError("one save PATH")
                spec.save = REPO / f[1]
                if not spec.save.is_file():
                    raise ValueError("%s: no such file" % f[1])
            elif key == "keys":
                keys.append(" ".join(f[1:]))
            elif key == "at":
                if len(f) not in (2, 3) or spec.at is not None or f[2:] not in ([], ["unsettled"]):
                    raise ValueError("one at KEYS_READ [unsettled]")
                spec.at = int(f[1], 0)
                spec.unsettled = f[2:] == ["unsettled"]
            elif key == "stack":
                if len(f) != 2:
                    raise ValueError("stack FUNCTION")
                spec.stack.append(f[1])
            elif key == "expect":
                em = EXPECT.match(f[1]) if len(f) == 4 else None
                if em is None or f[2] not in OPS:
                    raise ValueError("expect NAME[+OFF]:WIDTH OP VALUE (WIDTH 1, 2 or 4; OP %s)"
                                     % " ".join(OPS))
                spec.expects.append((em.group(1), int(em.group(2) or "0", 0), int(em.group(3)),
                                     f[2], int(f[3], 0)))
            else:
                raise ValueError("unknown key %r" % key)
        except ValueError as e:
            raise ValueError("%s: statesnap line %d: %s" % (path, n, e)) from None
    spec.keys = "\n".join(keys)
    if spec.save is None or not keys or spec.at is None:
        raise ValueError("%s: needs save, keys and at" % path)
    if not spec.stack and not spec.expects:
        raise ValueError("%s: needs a check (stack or expect)" % path)
    sched = spec.schedule
    if spec.at not in sched.checkpoints():
        raise ValueError("%s: at %d is not a checkpoint of the schedule (rest checkpoints: %s)"
                         % (path, spec.at, sched.checkpoints()))
    return spec


def load(spec_path) -> Spec:
    p = Path(spec_path)
    if not p.is_absolute():
        p = REPO / p
    if not p.is_file():
        raise ValueError("%s: no such state snapshot spec" % spec_path)
    return parse_spec(p.read_text(encoding="utf-8"), p)


# --- state -----------------------------------------------------------------------------------

def stack_bounds(ram: bytes, lay: L.Layout, syms, side: str) -> tuple:
    names = STACK[ORIG if side == ORIG else "rebuild"]
    lo, hi = (int.from_bytes(ram[a:a + 4], "little")
              for a in (lay.to_linear(syms.addr(n)) for n in names))
    return lo, hi


def read_facts(spec: Spec, ram: bytes, lay: L.Layout, syms, side: str) -> dict:
    """What a snapshot shows that the spec checks: the keys read, the BIOS tick, the call chain
    and the value of every expected global. The chain is kept as the functions' static entry
    addresses (hex), not their names, so a function renamed in Ghidra leaves the facts as they
    were; the spec's names are resolved to entries when checked."""
    b = snapshot.bda(ram)
    lo, hi = stack_bounds(ram, lay, syms, side)
    chain = ["%x" % syms.functions[n] for n in FR.on_stack(FR.chain(ram, lay, syms, lo, hi))]
    vals = {}
    for name, off, width, _, _ in spec.expects:
        a = lay.to_linear(syms.addr(name)) + off
        vals["%s+%d:%d" % (name, off, width)] = int.from_bytes(ram[a:a + width], "little")
    return {"keys_read": b["keys_read"], "bios_tick": b["tick"], "chain": chain, "values": vals}


def chain_names(facts: dict, syms) -> list:
    """The call chain of facts by this side's function names (an entry no name has stays hex)."""
    names = {"%x" % a: n for n, a in sorted(syms.functions.items())}
    return [names.get(a, a) for a in facts["chain"]]


def check_facts(spec: Spec, facts: dict, syms) -> list:
    """What is wrong with a snapshot of spec; empty when it passes. syms: the side's Symbols,
    which resolve the functions the spec names to the entries the chain holds."""
    bad = []
    if facts["keys_read"] != spec.at:
        bad.append("keys_read %d, want %d" % (facts["keys_read"], spec.at))
    for fn in spec.stack:
        if fn not in syms.functions:
            bad.append("%s is no function of this side" % fn)
        elif "%x" % syms.functions[fn] not in facts["chain"]:
            bad.append("%s not on the call chain (%s)" % (fn, " > ".join(chain_names(facts, syms))))
    for name, off, width, op, want in spec.expects:
        got = facts["values"]["%s+%d:%d" % (name, off, width)]
        if not OPS[op](got, want):
            bad.append("%s+%d:%d is 0x%X, want %s 0x%X" % (name, off, width, got, op, want))
    return bad


def verify(spec_path, side: str, base: Path, exe: Path, syms) -> tuple:
    """(RAM, Layout, info) of a taken snapshot, checked before use: taken with this EXE, its
    facts read again equal those recorded at take time, and its checks pass. Raises otherwise."""
    spec = load(spec_path)
    info = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8"))
    if info["exe_sha1"] != hashlib.sha1(exe.read_bytes()).hexdigest():
        raise RuntimeError("%s %s: taken with another EXE; take again" % (side, base.name))
    if info.get("spec") != spec.block:
        raise RuntimeError("%s %s: taken with another spec; take again" % (side, base.name))
    lay = L.Layout.from_json(info["objects"])
    with gzip.open(Path(str(base) + ".ram.gz")) as f:
        ram = f.read()
    facts = read_facts(spec, ram, lay, syms, side)
    bad = check_facts(spec, facts, syms)
    if facts != info["facts"]:
        bad.append("facts differ from those recorded at take time")
    if bad:
        raise RuntimeError("%s %s does not hold its state: %s" % (side, base.name, "; ".join(bad)))
    return ram, lay, info


# --- taking a snapshot -----------------------------------------------------------------------

def take(spec: Spec, side: str, exe: Path, map_path, syms, getds: int, snap_dir: Path) -> dict:
    """Run the spec's schedule on exe and write its snapshot into snap_dir/<side>/; returns its
    info. Raises when the checkpoint is not settled or the snapshot fails a check."""
    sched = spec.schedule
    run_dir = snap_dir / "runs" / side / spec.name
    if run_dir.exists():
        shutil.rmtree(run_dir)
    meta = dosrun.run(run_dir, exe, spec.save, sched, cycles=wgd.DEFAULT_CYCLES, turbo=True)
    try:
        cps = wgd.decode(run_dir, meta, sched, exe, map_path)
        cp = cps[spec.at]
        # an unsettled checkpoint still has a snapshot (decode: the last one taken before the
        # next key is typed, else the last one before it is read); one with none (missing,
        # unsampled, undecoded) never does
        if cp["status"] != "settled" and not (spec.unsettled and cp["status"] == "unsettled"):
            raise RuntimeError("%s %s: checkpoint %d is %s (run %s)"
                               % (side, spec.name, spec.at, cp["status"], meta["ended"]))
        ram = snapshot.guest_ram(run_dir / "snap" / cp["rep"])
        lay, checks = L.locate(exe, ram, getds)
        facts = read_facts(spec, ram, lay, syms, side)
        bad = check_facts(spec, facts, syms)
        if bad:
            raise RuntimeError("%s %s: %s" % (side, spec.name, "; ".join(bad)))
        info = {"side": side, "name": spec.name, "spec": spec.block,
                "exe_sha1": hashlib.sha1(exe.read_bytes()).hexdigest(),
                "objects": lay.to_json(), "checks": checks, "ticks": cp["ticks"],
                "checkpoint": cp["status"], "facts": facts, "game_state": cp["state"]}
        d = snap_dir / side
        d.mkdir(parents=True, exist_ok=True)
        with gzip.open(d / (spec.name + ".ram.gz"), "wb", compresslevel=6) as f:
            f.write(ram)
        (d / (spec.name + ".json")).write_text(json.dumps(info, indent=1), encoding="utf-8")
        return info
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


# --- the original's snapshot, kept in the shared cache ---------------------------------------

def cache_key(spec: Spec) -> str:
    return spec.name


def payload(spec: Spec) -> list:
    return [spec.name + ext for ext in (".ram.gz", ".json")]


def reader_layout(spec: Spec, syms, getds: int) -> str:
    """What reading and checking the facts takes from the original's symbols: where the stack
    bounds, the expected globals and the functions the spec names are, every function entry (the
    chain splits code into functions by them; not their names, so renaming a function the spec
    does not name keeps the kept snapshot), and __GETDS."""
    names = list(STACK[ORIG]) + [e[0] for e in spec.expects] + list(spec.stack)
    return json.dumps({"read": {n: syms.addr(n) if n in syms.functions or n in syms.by_name
                                else None for n in names}, "getds": getds,
                       "entries": hashlib.sha256(json.dumps(sorted(
                           syms.functions.values())).encode()).hexdigest()}, sort_keys=True)


def original_inputs(spec: Spec, syms, getds: int, sources: origcache.Sources | None = None,
                    code: dict | None = None) -> dict:
    """The fingerprint inputs of the original's snapshot of a spec: an original run's (the EXE,
    the game files, the save, the schedule, the injector, dosrun and DOSBox-X, cycles and turbo,
    the decoding code), the spec's block, the code that takes and checks a snapshot here, and what
    the facts read of the original's symbols. code: {file name: path} (tests point it at altered
    copies)."""
    ins = origcache.inputs(spec.save, spec.schedule, wgd.DEFAULT_CYCLES, True, sources)
    ins["snap:spec"] = spec.block
    code = code or {"state_snap.py": Path(__file__), "frames.py": Path(FR.__file__),
                    "layout.py": Path(L.__file__),
                    "parse_le_fixup.py": Path(parse_le_fixup.__file__)}
    for name, path in code.items():
        ins["snap:" + name] = origcache.code_part(path, NOT_RUN if name == "state_snap.py" else ())
    ins["snap:readers"] = reader_layout(spec, syms, getds)
    return ins


def original(spec: Spec, snap_dir: Path, syms, getds: int, namespace: str = NAMESPACE,
             taker=None) -> str:
    """The original's snapshot of a spec in snap_dir/orig/: from the cache, or taken and kept.
    taker: replaces take (tests). -> 'cached' or 'produced'."""
    key, d = cache_key(spec), snap_dir / ORIG
    ins = original_inputs(spec, syms, getds)
    entry = shared_cache.lookup(namespace, key, ins)
    if entry is not None:
        d.mkdir(parents=True, exist_ok=True)
        for name in payload(spec):
            shutil.copyfile(entry / name, d / name)
        (d / (CACHED_MARKER % spec.name)).write_text(json.dumps(
            {"namespace": namespace, "key": key, "entry": str(entry)}, indent=1), encoding="utf-8")
        return "cached"
    origcache.check_cap("the original's state snapshots are")
    (d / (CACHED_MARKER % spec.name)).unlink(missing_ok=True)
    (taker or take)(spec, ORIG, dosrun.ORIGINAL_EXE, None, syms, getds, snap_dir)
    if shared_cache.fingerprint(original_inputs(spec, syms, getds)) != \
            shared_cache.fingerprint(ins):
        print("orig %s: an input changed during the take, not saved to the cache" % spec.name,
              flush=True)
        return "produced"

    def fill(dest: Path) -> None:
        for name in payload(spec):
            shutil.copyfile(d / name, dest / name)
    shared_cache.store(namespace, key, ins, fill)
    return "produced"


def snap_side(spec: Spec, side: str, exe: Path, map_path, syms, getds: int,
              snap_dir: Path) -> str:
    """A spec's snapshot on a side: the original's through original(), any other side taken.
    -> 'cached', 'produced' or 'taken'."""
    if side == ORIG:
        return original(spec, snap_dir, syms, getds)
    take(spec, side, exe, map_path, syms, getds, snap_dir)
    return "taken"


def tool_sides(side_texts: list, snap_dir: Path) -> tuple:
    """(sides {name: (EXE, map)}, Symbols per side) the way tools/timing prepares them: a built or
    given EXE copied next to its snapshots, snapshots of another EXE discarded."""
    import timing as T
    sides = T.prepare_sides(side_texts, snap_dir)
    return sides, T.side_symbols(sides, snap_dir)


def take_spec(spec_path, side_texts: list, snap_dir: Path = None) -> list:
    """Take a spec's snapshot on every side into snap_dir (default SNAP); returns the failures."""
    snap_dir = snap_dir or SNAP
    spec = load(spec_path)
    sides, syms = tool_sides(side_texts, snap_dir)
    failed = []
    for s, (exe, mp) in sides.items():
        try:
            how = snap_side(spec, s, exe, mp, syms[s], syms[s].addr(L.GETDS), snap_dir)
            info = json.loads((snap_dir / s / (spec.name + ".json")).read_text(encoding="utf-8"))
            print("%s %s (%s): tick %d, chain %s" % (s, spec.name, how, info["facts"]["bios_tick"],
                  " > ".join(chain_names(info["facts"], syms[s]))), flush=True)
        except Exception as e:
            failed.append("%s %s: %s" % (s, spec.name, e))
            print("FAIL", failed[-1], flush=True)
    return failed


def check_spec(spec_path, side_names: list, snap_dir: Path = None) -> list:
    """Redo the checks before use on every side's snapshot of a spec; returns the failures."""
    import timing as T
    snap_dir = snap_dir or SNAP
    spec = load(spec_path)
    sides = {n: T.stored_side(n, snap_dir, "state_snap.py take %s" % spec_path) for n in side_names}
    syms = T.side_symbols(sides, snap_dir)
    failed = []
    for s, (exe, _) in sides.items():
        try:
            verify(spec_path, s, snap_dir / s / spec.name, exe, syms[s])
            print("%s %s: ok" % (s, spec.name))
        except Exception as e:
            failed.append(str(e))
            print("FAIL", e)
    return failed


# --- commands --------------------------------------------------------------------------------

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("take", "check"):
        p = sub.add_parser(name)
        p.add_argument("spec", type=Path, nargs="+")
        p.add_argument("--sides", default="orig,rebuild",
                       help="orig, rebuild, c, or NAME=EXE,MAP (';'-separated when a path has a "
                            "comma)")
    a = ap.parse_args(argv)
    sides = a.sides.split(";") if ";" in a.sides else a.sides.split(",")
    failed = []
    for sp in a.spec:
        if a.cmd == "take":
            failed += take_spec(sp, sides)
        else:
            failed += check_spec(sp, [s.split("=", 1)[0] for s in sides])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

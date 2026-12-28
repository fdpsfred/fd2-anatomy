"""battlesnap.py -- the battle-start snapshots tools/emu, tools/timing and tools/func_io start from,
and the original's set of them kept once in the shared cache (tools/shared_cache/).

One run per chapter and side loads tests/saves/battle/chNN.sav (tools/wgd/macro.py LOAD), rests,
presses Esc (the next unit), rests, presses Enter (its movement range) and rests, with
tools/wgd/dosrun.py (fixed cycles, the key injector). Two of its checkpoints are kept, each must be
judged settled:
  idle    after LOAD: the battle's first wait for a command (tools/emu uses only this one)
  range   after Enter: the movement range on screen (the tile-map cells carry range markers)
Each snapshot's relocation is verified (layout.py) and its state checked (check_state) before it is
written: the chapter, turn 1, play-active, keys read, the tile map and tile graphics pointers, and
the number of marked cells (0 when idle, more than 0 with the range shown).

Written per side into <snap dir>/<side>/: <state>_chNN.ram.gz is the guest RAM (offset = linear
address), <state>_chNN.json the object layout, the relocation checks, the EXE's SHA-1, the
checkpoint's ticks, the state facts (read_state) and the game state tools/wgd decoded.

The original's snapshots depend only on the original EXE, the save and the schedule, never on a
rebuild: original() takes them once and keeps them in the cache, namespace NAMESPACE, key chNN,
for all three tools. Two takes are not byte-identical (BIOS tick, stack, screen buffers, animation
counters differ; the game state does not), so one take is kept and used until an input changes;
a new take then is equivalent, not identical, and is used from then on. The fingerprint is
tools/wgd/origcache.py's inputs of an original run (the EXE, the game files, the save, the
schedule, the key injector, dosrun.py and DOSBox-X, cycles and turbo, the decoding code and what
it takes from src/), plus what makes and checks a snapshot here: this file's code that runs
(code_part, without the cache-only definitions NOT_RUN), layout.py and the fixup parser it uses,
and where and how wide the names read_state reads and __GETDS are in the original's symbols.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
sys.path.insert(0, str(REPO / "tools" / "dosbox_slots"))
sys.path.insert(0, str(REPO / "tools" / "program_analysis" / "data_audit"))
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import layout as L  # noqa: E402
import macro  # noqa: E402
import origcache  # noqa: E402
import parse_le_fixup  # noqa: E402
import shared_cache  # noqa: E402
import snapshot  # noqa: E402
import symbols as Y  # noqa: E402
import wgd  # noqa: E402

SAVES = REPO / "tests" / "saves" / "battle"
NAMESPACE = "battle_snap_original"
ORIG = "orig"
CACHED_MARKER = "cached_ch%02d.json"

STATES = ("idle", "range")
# checkpoint (keys read) of each state in the snapshot schedule
STATE_KEYS = {"idle": macro.LOAD_KEYS, "range": macro.LOAD_KEYS + 2}
TILE_MAP = "data_fd2_battle_tile_map_ptr"
TILE_GFX = "data_fd2_battle_scene_tile_gfx_ptr"
# the globals read_state reads
READ = (snapshot.CHAPTER, snapshot.TURN, snapshot.ACTIVE, TILE_MAP, TILE_GFX)
# A tile-map entry (resource_info/fdfield.md): byte 0 = width, byte 2 = height, then 4 bytes per
# cell; cell byte +3 is the movement-range marker, which fd2_battle_reset_tile_transient_state
# (src/save/save.c) sets to 0xFF in every cell when no range is shown.
MAP_HEADER, CELL, MARK_OFF, NO_MARK = 4, 4, 3, 0xFF
RAM_SIZE = snapshot.MEMSIZE_MB << 20
# Top-level definitions of this file that only fetch, keep or open the original's snapshots: they
# are not part of the fingerprint, so changing them keeps the kept snapshots.
NOT_RUN = ("NAMESPACE", "ORIG", "CACHED_MARKER", "NOT_RUN", "cache_key", "payload",
           "reader_layout", "original_inputs", "original", "snap_side", "open_checked")


# --- state -----------------------------------------------------------------------------------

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


def open_checked(side: str, state: str, ch: int, exe: Path, syms: Y.Symbols,
                 snap_dir: Path) -> tuple:
    """(RAM, Layout, info) of a side's snapshot, checked before use: taken with exe, holding
    `state` of chapter ch, its facts those recorded at snap time. Raises RuntimeError."""
    base = snap_dir / side / snap_name(state, ch)
    info = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8"))
    if info["exe_sha1"] != sha1(exe):
        raise RuntimeError("%s %s: taken with another EXE; snap again" % (side, base.name))
    lay = L.Layout.from_json(info["objects"])
    with gzip.open(str(base) + ".ram.gz") as f:
        ram = f.read()
    facts = read_state(ram, lay, syms)
    bad = check_state(facts, state, ch)
    if facts != info["facts"]:
        bad.append("facts differ from those recorded at snap time")
    if bad:
        raise RuntimeError("%s %s does not hold its state: %s" % (side, base.name, "; ".join(bad)))
    return ram, lay, info


# --- taking a snapshot -----------------------------------------------------------------------

def schedule_text() -> str:
    q = macro.QUIET
    return "gap=%d rest=%d\n%s\n+%d esc\n+%d enter\n+%d g\n" % (
        macro.GAP, q, " ".join(macro.LOAD), q, q, q)


def snap_name(state: str, ch: int) -> str:
    return "%s_ch%02d" % (state, ch)


def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def keep_build(d: Path, exe: Path, map_path: Path) -> tuple:
    """Copy a build next to its snapshots in d and return the (EXE, map) there. Snapshots of another
    EXE are discarded. The map is copied every time: a rename in src/ changes the map and not the EXE."""
    if (d / "FD2.EXE").is_file() and sha1(d / "FD2.EXE") != sha1(exe):
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(map_path, d / "fd2.map")
    if not (d / "FD2.EXE").is_file():
        shutil.copyfile(exe, d / "FD2.EXE")
    return d / "FD2.EXE", d / "fd2.map"


def take(side: str, ch: int, exe: Path, map_path, syms: Y.Symbols, getds: int,
         snap_dir: Path) -> list:
    """Run the schedule on exe and write both states of chapter ch into snap_dir/<side>/; returns
    their infos. Raises when a checkpoint is not settled or a snapshot does not hold its state."""
    sched = keyinj.parse(schedule_text())
    run_dir = snap_dir / "runs" / side / ("ch%02d" % ch)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    meta = dosrun.run(run_dir, exe, SAVES / ("ch%02d.sav" % ch), sched,
                      cycles=wgd.DEFAULT_CYCLES, turbo=True)
    out = []
    try:
        cps = wgd.decode(run_dir, meta, sched, exe, map_path)
        snaps = []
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
            snaps.append((state, ram, {
                "side": side, "state": state, "chapter": ch, "exe_sha1": sha1(exe),
                "objects": lay.to_json(), "checks": checks, "ticks": cp["ticks"], "facts": st,
                "game_state": cp["state"]}))
        d = snap_dir / side
        d.mkdir(parents=True, exist_ok=True)
        for state, ram, info in snaps:         # both states checked before either is written
            with gzip.open(d / (snap_name(state, ch) + ".ram.gz"), "wb", compresslevel=6) as f:
                f.write(ram)
            (d / (snap_name(state, ch) + ".json")).write_text(json.dumps(info, indent=1),
                                                             encoding="utf-8")
            out.append(info)
        return out
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


# --- the original's snapshots, kept in the shared cache --------------------------------------

def cache_key(ch: int) -> str:
    return "ch%02d" % ch


def payload(ch: int) -> list:
    return [snap_name(s, ch) + ext for s in STATES for ext in (".ram.gz", ".json")]


def reader_layout(syms: Y.Symbols, getds: int) -> str:
    """Where the original's symbols put the globals read_state reads, how wide src/include/
    declares them, and where __GETDS is: what the facts and relocation checks of a take read."""
    decl = snapshot.declarations()
    return json.dumps({"read": {n: [syms.addr(n), decl[n][0]] for n in READ}, "getds": getds},
                      sort_keys=True)


def original_inputs(ch: int, syms: Y.Symbols, getds: int,
                    sources: origcache.Sources | None = None, code: dict | None = None) -> dict:
    """The fingerprint inputs of the original's snapshots of chapter ch. code: {file name: path} of
    the Python code that makes and checks a snapshot here (tests point it at altered copies)."""
    ins = origcache.inputs(SAVES / ("ch%02d.sav" % ch), keyinj.parse(schedule_text()),
                           wgd.DEFAULT_CYCLES, True, sources)
    code = code or {"battlesnap.py": Path(__file__), "layout.py": Path(L.__file__),
                    "parse_le_fixup.py": Path(parse_le_fixup.__file__)}
    for name, path in code.items():
        key = "snap:" + name
        ins[key] = origcache.code_part(path, NOT_RUN if name == "battlesnap.py" else ())
    ins["snap:readers"] = reader_layout(syms, getds)
    return ins


def original(ch: int, snap_dir: Path, syms: Y.Symbols, getds: int,
             namespace: str = NAMESPACE) -> str:
    """Both states of the original's chapter ch in snap_dir/orig/: from the cache, or taken and
    kept. -> 'cached' or 'produced'."""
    key, d = cache_key(ch), snap_dir / ORIG
    ins = original_inputs(ch, syms, getds)
    entry = shared_cache.lookup(namespace, key, ins)
    if entry is not None:
        d.mkdir(parents=True, exist_ok=True)
        for name in payload(ch):
            shutil.copyfile(entry / name, d / name)
        (d / (CACHED_MARKER % ch)).write_text(json.dumps(
            {"namespace": namespace, "key": key, "entry": str(entry)}, indent=1), encoding="utf-8")
        return "cached"
    origcache.check_cap("the original's snapshots are")
    (d / (CACHED_MARKER % ch)).unlink(missing_ok=True)
    take(ORIG, ch, dosrun.ORIGINAL_EXE, None, syms, getds, snap_dir)
    if shared_cache.fingerprint(original_inputs(ch, syms, getds)) != shared_cache.fingerprint(ins):
        print("orig ch%02d: an input changed during the take, not saved to the cache" % ch,
              flush=True)
        return "produced"

    def fill(dest: Path) -> None:
        for name in payload(ch):
            shutil.copyfile(d / name, dest / name)
    shared_cache.store(namespace, key, ins, fill)
    return "produced"


def snap_side(side: str, ch: int, exe: Path, map_path, syms: Y.Symbols, getds: int,
              snap_dir: Path) -> str:
    """Both states of chapter ch on a side: the original's through original(), any other side
    taken. -> 'cached', 'produced' or 'taken'."""
    if side == ORIG:
        return original(ch, snap_dir, syms, getds)
    take(side, ch, exe, map_path, syms, getds, snap_dir)
    return "taken"

"""decode.py -- one side of the whole-game differential, up to its saved result: run the EXE
(dosrun.py), decode every snapshot (snapshot.py), judge every checkpoint, and write run.json and
checkpoints.json.

This module and the code it runs (snapshot.py, keyinj.py, dosrun.py) are the code an original
run's saved result is fingerprinted with (origcache.py), so they live apart from the comparison,
the exception records and the coverage writing in wgd.py: a change there leaves the saved results
of the original valid.

A checkpoint k groups the snapshots taken while exactly k keys had been read. Those taken on the
tick key k is typed or later are left out (judge). Its settled state is the trailing run of
identical states among the rest; the checkpoint is 'settled' when that run holds at least two
snapshots and spans the middle of the rest window. Checkpoints a run went past without a snapshot
of them are 'unsampled' (a later snapshot has more keys read); one it never reached is 'missing',
one it reached without a snapshot that can be decoded 'undecoded'.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402


def digest(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:12]


def to_json(state: dict) -> dict:
    return {k: (v.hex() if isinstance(v, bytes) else v) for k, v in state.items()}


def from_json(state: dict) -> dict:
    return {k: (bytes.fromhex(v) if k in S.BLOCKS else v) for k, v in state.items()}


def settle(states: list) -> tuple:
    """(settled state, length of the trailing run of identical states)."""
    if not states:
        return None, 0
    last, n = states[-1], 0
    while n < len(states) and states[-1 - n] == last:
        n += 1
    return last, n


def in_emulated_order(snapshots: list) -> list:
    """The readable snapshots of run.json sorted by BIOS tick (capture order on a tie): the slot
    files are not always copied in the order they were saved, and one slot's content can be
    copied twice (seen with 8 DOSBox-X at once)."""
    return sorted((e for e in snapshots if "error" not in e), key=lambda e: e["tick"])


def state_key(ent: dict) -> tuple:
    """A snapshot's state as run.json keeps it (decode): scalars, derived fields, block
    digests. Two snapshots have the same state iff their keys are equal."""
    return tuple(ent[f] for f in S.SCALARS + S.DERIVED + S.BLOCKS)


def rest_window(k: int, sched: keyinj.Schedule, last_read: int, tail: int) -> tuple:
    """(start, typed, second_half) of checkpoint k's rest window, in BIOS ticks: it starts at the
    tick that saw key k-1 read (`last_read`; the install, tick 0, for k = 0). Key k goes into the
    buffer on tick `typed` (keyinj.S: the delay-th tick counting the read tick as the first, 0
    behaving like 1; for the first key the install is not a tick of its own, so it goes in on tick
    `delay`); None at the end of the schedule, whose window lasts `tail` ticks (dosrun.run stops
    no earlier). `second_half` is the first tick of the window's second half."""
    if k == len(sched.keys):
        return last_read, None, last_read + tail // 2
    delay = max(sched.keys[k][0], 1)
    typed = delay if k == 0 else last_read + delay - 1
    return last_read, typed, last_read + (typed - last_read) // 2


def judge(members: list, k: int, sched: keyinj.Schedule, tail: int) -> dict:
    """Judge checkpoint k from its snapshots `members`, [(entry, state)] in emulated order, one
    per BIOS tick (entry: tick, last_read_tick; state: anything comparable with ==). Snapshots
    taken on the tick key k is typed or later are left out: the game may act on the key before
    it is counted as read. The settled state is the trailing run of identical states among the
    rest; the checkpoint is settled when that run holds at least two snapshots and spans the
    middle of the rest window, its first snapshot before the second half and its last in it.
    Neither a sparse sampling of the window's start (two snapshots of a battle still loading)
    nor two close snapshots of a state that keeps changing late in the window is a settled state.
    -> {status, kept (the members left in), settled_snaps, state, window ([start, typed]), half
    (the first tick of the window's second half), late}."""
    ticks = [e["tick"] for e, _ in members]
    if ticks != sorted(set(ticks)):
        raise ValueError("checkpoint %d: snapshots not one per tick in emulated order" % k)
    # keyinj.S counts the read (0040:00F0) one instruction before it stores the read tick
    # (0040:00F6): a snapshot taken in between shows k keys read with the tick of the read
    # before. That value is only ever older, so the window starts at the latest one; with that
    # snapshot alone the window would start early, which can only leave the checkpoint unjudged.
    start, typed, half = rest_window(k, sched, max(e["last_read_tick"] for e, _ in members),
                                     tail)
    kept = [m for m in members if typed is None or m[0]["tick"] < typed]
    state, n = settle([st for _, st in kept])
    settled = n >= 2 and kept[-n][0]["tick"] < half <= kept[-1][0]["tick"]
    return {"status": "settled" if settled else "unsettled", "kept": kept, "settled_snaps": n,
            "state": state if kept else members[-1][1], "window": [start, typed], "half": half,
            "late": len(members) - len(kept)}


def decode(run_dir: Path, meta: dict, sched: keyinj.Schedule, exe: Path, map_path: Path | None):
    """Decode every snapshot, write checkpoints.json and keylog.bin, keep one snapshot per
    checkpoint and the run's last snapshot (last.sav), and delete the rest."""
    reader = S.reader_for(exe, run_dir / "game" / "FDFIELD.DAT", map_path)
    groups, failed = {}, set()
    keylog = None
    last_tick = None
    # snapshots copied after one of a later moment
    meta["out_of_order"], latest = 0, -1
    for e in meta["snapshots"]:
        if "error" not in e:
            meta["out_of_order"] += e["tick"] < latest
            latest = max(latest, e["tick"])
    readable = in_emulated_order(meta["snapshots"])
    if readable:
        shutil.copyfile(run_dir / "snap" / readable[-1]["snap"], run_dir / "snap" / "last.sav")
    # the BIOS tick that saw the last key read (keyinj.S), from any snapshot taken after it
    done = [e["last_read_tick"] for e in readable if e["keys_read"] == len(sched.keys)]
    meta["done_tick"] = done[0] if done else None
    for ent in readable:
        if ent["tick"] == last_tick:
            # the same emulated moment twice (two slot writes within one tick, or one slot
            # copied twice): one moment must not count as two snapshots of a settled state
            ent["duplicate"] = True
            continue
        last_tick = ent["tick"]
        path = run_dir / "snap" / ent["snap"]
        try:
            ram = S.guest_ram(path)
            keylog = S.keylog(ram, meta["log_off"]), S.bda(ram)
            st = reader.read(ram)
        except (LookupError, ValueError) as e:      # before the game is loaded, or mid-write
            ent["state_error"] = str(e)[:80]
            failed.add(ent["keys_read"])
            continue
        ent.update({k: st[k] for k in S.SCALARS + S.DERIVED})
        ent.update({k: digest(st[k]) for k in S.BLOCKS})
        groups.setdefault(ent["keys_read"], []).append((ent, st))
    passed = max((e["keys_read"] for e in readable), default=-1)
    cps = {}
    for k in sched.checkpoints():
        members = groups.get(k, [])
        if not members:
            # reached but no snapshot of it could be decoded; gone past between two snapshots;
            # or never reached
            cps[k] = {"status": "undecoded" if k in failed else
                      "unsampled" if passed > k else "missing"}
            continue
        j = judge(members, k, sched, meta["tail"])
        kept, n = j["kept"], j["settled_snaps"]
        # the representative is a snapshot of the settled state (emu / timing start from it)
        rep = (kept or members)[-1][0]
        cps[k] = {"status": j["status"],
                  "snaps": [e["snap"] for e, _ in members], "late_snaps": j["late"],
                  "window": j["window"], "settled_snaps": n,
                  "ticks": [kept[-n][0]["tick"] if n else rep["tick"], rep["tick"]],
                  "rep": "k%05d.sav" % k, "state": to_json(j["state"])}
        (run_dir / "snap" / rep["snap"]).rename(run_dir / "snap" / cps[k]["rep"])
    for p in (run_dir / "snap").glob("[0-9]*.sav"):
        p.unlink()
    if keylog:
        (run_dir / "keylog.bin").write_bytes(keylog[0])
        meta["keylog"] = {k: keylog[1][k] for k in ("keys_read", "log_count", "buf_lo", "buf_hi")}
    (run_dir / "checkpoints.json").write_text(json.dumps(
        {"schedule": digest(sched.payload()), "checkpoints": cps}, indent=1), encoding="utf-8")
    return cps


def run(run_dir: Path, exe: Path, map_path: Path | None, sav: Path, sched_path: Path,
        cycles: str, turbo: bool, timeout: int | None = None, before_decode=None,
        label: str = "") -> dict:
    """Run one side into a fresh run_dir, decode it and write run.json; the autosave slots and
    the game directory are deleted once the run is decoded. `before_decode(run_dir, meta)`, when
    given, runs while every snapshot is still there (no tool passes one now; it is kept because
    this file's code is part of the original-result cache's fingerprint, origcache.py). A rebuild is
    decoded from its map, the original (map_path None) from the src/include/ declarations."""
    sched = keyinj.parse(sched_path.read_text(encoding="utf-8"))
    meta = dosrun.run(run_dir, exe, sav, sched, cycles=cycles, turbo=turbo, timeout=timeout)
    meta.update(side="rebuild" if map_path else "original", schedule=str(sched_path))
    if before_decode is not None:
        before_decode(run_dir, meta)
    cps = decode(run_dir, meta, sched, exe, map_path)
    (run_dir / "run.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    # the autosave slots and the game directory (a copy of fd2_game_files/) are not needed
    # once the run is decoded
    shutil.rmtree(run_dir / "save", ignore_errors=True)
    shutil.rmtree(run_dir / "game", ignore_errors=True)
    status = {}
    for c in cps.values():
        status[c["status"]] = status.get(c["status"], 0) + 1
    print("%s: %s after %ss, %d snapshots, checkpoints %s" % (
        label or run_dir, meta["ended"], meta["wall"], len(meta["snapshots"]), status),
        flush=True)
    return meta

"""dosrun.py -- run an unmodified FD2.EXE (the original or a rebuild) under DOSBox-X, silent,
with a fixed cycle count, fed by KEYINJ.COM, and copy every autosave snapshot out in order.

The run directory gets game/ (the real game files of fd2_game_files/, the chosen FD2.EXE and
FD2.SAV, KEYINJ.COM), run.conf, save/ (DOSBox-X's rotating autosave slots) and snap/NNN.sav
(every snapshot, in capture order). The run stops when a snapshot shows every key read and at
least `tail` BIOS ticks gone by since the first snapshot that showed it, when DOSBox-X exits, or
after `timeout` wall seconds, counted from when the run got its DOSBox-X slot
(tools/dosbox_slots/).
"""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dosbox_slots"))
import dosbox_slots  # noqa: E402  (the shared cap on DOSBox-X processes)

import keyinj
import snapshot

REPO = Path(__file__).resolve().parents[2]
GAME_DIR = shared_cache.game_dir()
ORIGINAL_EXE = GAME_DIR / "FD2.EXE"
SLOTS = 99
# files the game writes while it runs; a copy left in fd2_game_files/ must not leak into a run
GAME_SCRATCH = ("FD2.TMP", "AUDDBG.TXT")


def stage(run_dir: Path, exe: Path, sav: Path, sched: keyinj.Schedule) -> int:
    """Fresh run directory; returns the buffer log's offset in the injector's segment."""
    if run_dir.exists():
        shutil.rmtree(run_dir)
    game = run_dir / "game"
    game.mkdir(parents=True)
    for f in GAME_DIR.iterdir():
        if f.is_file() and f.name.upper() not in GAME_SCRATCH:
            shutil.copyfile(f, game / f.name)
    shutil.copyfile(exe, game / "FD2.EXE")
    shutil.copyfile(sav, game / "FD2.SAV")
    return keyinj.build_com(sched, game / "KEYINJ.COM")


def write_conf(run_dir: Path, cycles: str, turbo: bool, interval: int, keep: bool) -> Path:
    conf = run_dir / "run.conf"
    (run_dir / "cap").mkdir(exist_ok=True)
    conf.write_text("\n".join([
        "[sdl]", "output=surface", "",
        "[dosbox]", "memsize=%d" % snapshot.MEMSIZE_MB, "captures=%s" % (run_dir / "cap"),
        "autosave=%d 1-%d" % (interval, SLOTS), "",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=%s" % cycles,
        # turbo: emulated time no longer waits for the host clock; keys go by BIOS ticks
        "turbo=%s" % ("true" if turbo else "false"), "stop turbo on key=false", "",
        "[autoexec]", "mount c \"%s\"" % (run_dir / "game"), "c:", "KEYINJ.COM", "FD2.EXE",
        ":keep\npause\ngoto keep" if keep else "exit", ""]), encoding="latin-1")
    return conf


def default_timeout(n_keys: int) -> int:
    return 300 + n_keys // 2


def run(run_dir: Path, exe: Path, sav: Path, sched: keyinj.Schedule, *, cycles: str,
        turbo: bool, interval: int = 1, tail: int = 500, timeout: int | None = None,
        keep: bool = False) -> dict:
    """Run to the end of the schedule. Returns the run's metadata: settings, how it ended
    ('done', 'exited' or 'timeout'), and one entry per snapshot {snap, t (wall seconds),
    keys_read, tick} or {snap, t, error}."""
    if not cycles.startswith("fixed "):
        raise ValueError("cycles must be fixed (e.g. 'fixed 20000'): keys go by BIOS ticks")
    log_off = stage(run_dir, exe, sav, sched)
    conf = write_conf(run_dir, cycles, turbo, interval, keep)
    snap_dir, save_dir = run_dir / "snap", run_dir / "save"
    snap_dir.mkdir()
    timeout = timeout or default_timeout(len(sched.keys))
    n = len(sched.keys)
    with dosbox_slots.slot("wgd") as slot:
        # the wall-clock limit starts once the slot is held: waiting for one is not the run's time
        proc = slot.popen(["-silent", "-conf", str(conf)], cwd=str(run_dir),
                          stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        start = time.time()
        seen, pending, snaps = {}, {}, []
        done_tick, ended = None, "timeout"
        try:
            while time.time() - start < timeout:
                if proc.poll() is not None:
                    ended = "exited"
                    break
                time.sleep(0.5)
                if not save_dir.exists():
                    continue
                # DOSBox-X rewrites a slot file while we look. A slot is copied once two consecutive
                # passes see it with the same mtime and size (the write is over); a vanished or
                # locked file is simply picked up on a later pass
                found = []
                for f in save_dir.glob("*.sav"):
                    try:
                        st = f.stat()
                    except OSError:
                        continue
                    found.append((st.st_mtime_ns, st.st_size, f))
                ready = []
                for mtime, size, f in sorted(found):
                    if seen.get(f.name) == (mtime, size):
                        continue
                    if pending.get(f.name) != (mtime, size):
                        pending[f.name] = (mtime, size)
                        continue
                    ready.append((mtime, size, f))
                for mtime, size, f in ready:
                    dst = snap_dir / ("%03d.sav" % len(snaps))
                    try:
                        shutil.copyfile(f, dst)
                    except OSError:
                        continue
                    seen[f.name] = (mtime, size)
                    ent = {"snap": dst.name, "t": round(time.time() - start, 1)}
                    try:
                        b = snapshot.bda(snapshot.guest_ram(dst))
                        ent.update(keys_read=b["keys_read"], tick=b["tick"],
                                   last_read_tick=b["last_read_tick"])
                    except Exception as e:              # caught mid-write
                        ent["error"] = str(e)[:80]
                    snaps.append(ent)
                    if ent.get("keys_read") == n:
                        done_tick = ent["tick"] if done_tick is None else done_tick
                        if ent["tick"] - done_tick >= tail:
                            ended = "done"
                if ended == "done":
                    break
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    return {"exe": str(exe), "sav": str(sav), "cycles": cycles, "turbo": turbo,
            "interval": interval, "tail": tail, "keys": n, "log_off": log_off,
            "ended": ended, "wall": round(time.time() - start, 1), "snapshots": snaps}

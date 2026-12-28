"""One Ghidra script at a time, across every git worktree: the queue in front of run_ghidra_script.

    python tools/ghidra_slot/ghidra_slot.py status
    python tools/ghidra_slot/ghidra_slot.py waits [--by worktree|tool] [--since TIME]

The running Ghidra executes one script at a time: a script posted while another runs is answered
only after the other has ended (measured: the 2 s body query of tools/asm_align/ took 157 s behind
a 150 s script). A tool's HTTP timeout therefore counted the time spent behind other tools'
scripts, and a short query behind a long emulation of another worktree came back as a failure of
the tool that asked. Every tool that posts a script takes this slot first:

    with ghidra_slot.slot("asm_align"):
        ... post run_ghidra_script and read the answer ...

so the wait happens here, before the request is sent, the tool's timeout covers its own script
only, and the wait is logged. The slot is a lock file under the shared cache
(tools/shared_cache/ cache_root(), ghidra_slot/slot.lock), the same for all worktrees; the operating
system releases it when the holder ends, however it ends. Waiters are served in the order they came:
each keeps a locked file in ghidra_slot/queue/ named by its arrival time and tries for the slot only
when no earlier waiter is alive (a file whose lock is free is a dead waiter's, and is removed). A thread that holds the slot may enter it
again (a tool that posts a second script while holding it); other threads of the process wait, and
join the queue only when it has left. The slot does not stop a script: one whose tool timed out or was
killed runs on inside Ghidra, and the next tool's script waits for it there.

Each time the slot is left one row goes to ghidra_slot/waits.tsv: acquired (local time, seconds),
worktree (the checkout), tool, wait_s (queued), held_s (held), slot (always "ghidra"), pid.
tools/rewrite_run/run_report.py counts the waits of a run from it.

Scripts an agent runs through the Ghidra MCP do not pass here, so only short ones may be run that way:
a tool's script behind one waits inside Ghidra, within the tool's timeout.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import os
import re
import sys
import threading
import time
from pathlib import Path
from typing import Iterable, Sequence

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import shared_cache  # noqa: E402

NAMESPACE = "ghidra_slot"
LOCK_FILE = "slot.lock"
QUEUE_DIR = "queue"
WAITS_FILE = "waits.tsv"
WAITS_LOCK = "waits.lock"
WAITS_FIELDS = ("acquired", "worktree", "tool", "wait_s", "held_s", "slot", "pid")
SLOT_NAME = "ghidra"
POLL_SECONDS = 0.25
TOOL_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*\Z")

if os.name != "nt":
    raise SystemExit("ghidra_slot.py needs Windows (lock files via msvcrt)")

import msvcrt  # noqa: E402

_PROCESS = threading.RLock()      # one thread of this process at a time; the holder may re-enter
_depth = 0                        # how many times the holding thread is inside
_fd: int | None = None            # the descriptor that holds the lock file while _depth > 0


def slot_dir() -> Path:
    d = shared_cache.cache_root() / NAMESPACE
    d.mkdir(parents=True, exist_ok=True)
    return d


def _try_lock(path: Path) -> int | None:
    """An open descriptor holding the lock on path, or None when another holder has it."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_BINARY)
    try:
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    except OSError:
        os.close(fd)
        return None
    return fd


def _unlock(fd: int) -> None:
    os.lseek(fd, 0, os.SEEK_SET)
    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    os.close(fd)


def queue_dir() -> Path:
    d = slot_dir() / QUEUE_DIR
    d.mkdir(exist_ok=True)
    return d


def _join_queue() -> tuple[Path, int]:
    """This waiter's file in the queue and the descriptor that holds its lock."""
    path = queue_dir() / ("%020d-%d" % (time.time_ns(), os.getpid()))
    while True:                      # a waiter that checks the file at this moment holds its lock briefly
        fd = _try_lock(path)
        if fd is not None:
            return path, fd
        time.sleep(0.01)


def _leave_queue(path: Path, fd: int) -> None:
    _unlock(fd)
    try:
        path.unlink(missing_ok=True)
    except PermissionError:          # another waiter is checking it, and removes it
        pass


def _waiting(path: Path) -> bool:
    """Whether the waiter of a queue file is alive; the file of a dead one is removed."""
    try:
        fd = os.open(path, os.O_RDWR | os.O_BINARY)       # not created: it may have just left
    except FileNotFoundError:
        return False
    except PermissionError:          # being removed
        return False
    try:
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    except OSError:
        os.close(fd)
        return True
    _unlock(fd)
    try:
        path.unlink(missing_ok=True)
    except PermissionError:          # open in another process: one that is just joining, or another check
        return True
    return False


def _first(path: Path) -> bool:
    """Whether no waiter that came before this queue file is alive."""
    return not any(_waiting(p) for p in sorted(queue_dir().iterdir()) if p.name < path.name)


def held() -> bool:
    """Whether some process holds the slot now (a free slot is locked and unlocked to see)."""
    fd = _try_lock(slot_dir() / LOCK_FILE)
    if fd is None:
        return True
    _unlock(fd)
    return False


def _append_wait(row: dict) -> None:
    d = slot_dir()
    while True:
        fd = _try_lock(d / WAITS_LOCK)
        if fd is not None:
            break
        time.sleep(0.05)
    try:
        path = d / WAITS_FILE
        new = not path.is_file() or path.stat().st_size == 0
        with open(path, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            if new:
                w.writerow(WAITS_FIELDS)
            w.writerow([row[k] for k in WAITS_FIELDS])
    finally:
        _unlock(fd)


def read_waits(since: str | None = None) -> list[dict]:
    path = slot_dir() / WAITS_FILE
    if not path.is_file():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return [r for r in rows if since is None or r["acquired"] >= since]


def summarize(rows: Iterable[dict], by: Sequence[str]) -> list[dict]:
    """One line per group of `by` columns: how often the slot was taken, total and longest wait,
    total time held."""
    groups: dict[tuple, list[tuple[float, float]]] = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in by), []).append((float(r["wait_s"]), float(r["held_s"])))
    out = []
    for key in sorted(groups):
        g = groups[key]
        out.append({**dict(zip(by, key)), "taken": len(g), "total_wait_s": round(sum(w for w, _ in g), 3),
                    "max_wait_s": round(max(w for w, _ in g), 3), "total_held_s": round(sum(h for _, h in g), 3)})
    return out


class Slot:
    """The Ghidra script slot, held from entering `with` to leaving it."""

    def __init__(self, tool: str) -> None:
        if not TOOL_RE.match(tool):
            raise ValueError("tool name %r: letters, digits, '_', '.', '-' only" % tool)
        self.tool = tool
        self.waited = 0.0
        self.outer = False            # this entry took the lock file (not a re-entry)
        self._t_acquired = 0.0

    def __enter__(self) -> "Slot":
        global _depth, _fd
        t0 = time.time()
        _PROCESS.acquire()
        try:
            if _depth == 0:
                path = slot_dir() / LOCK_FILE
                mine, queued = _join_queue()
                try:
                    while True:
                        fd = _try_lock(path) if _first(mine) else None
                        if fd is not None:
                            break
                        time.sleep(POLL_SECONDS)
                finally:
                    _leave_queue(mine, queued)
                _fd = fd
                self.outer = True
                self._t_acquired = time.time()
                self.waited = self._t_acquired - t0
            _depth += 1
        except BaseException:
            _PROCESS.release()
            raise
        return self

    def __exit__(self, *exc) -> None:
        global _depth, _fd
        try:
            _depth -= 1
            if self.outer:
                fd, _fd = _fd, None
                now = time.time()
                _unlock(fd)
                try:
                    self._log(now)
                except OSError as e:      # the script already ran: a wait that could not be logged does not fail it
                    print("ghidra_slot: wait not logged: %s" % e, file=sys.stderr)
        finally:
            _PROCESS.release()

    def _log(self, now: float) -> None:
        _append_wait({"acquired": datetime.datetime.fromtimestamp(self._t_acquired).isoformat(timespec="seconds"),
                      "worktree": str(REPO), "tool": self.tool, "wait_s": "%.3f" % self.waited,
                      "held_s": "%.3f" % (now - self._t_acquired), "slot": SLOT_NAME, "pid": os.getpid()})


def slot(tool: str) -> Slot:
    """The slot for one script (or one tool's run of scripts): `with slot("emu"): post(...)`."""
    return Slot(tool)


SCRIPT_ENDPOINTS = ("run_ghidra_script", "run_script_inline")


def for_endpoint(path: str, tool: str):
    """For a helper that posts to any endpoint: the slot when path runs a script, else nothing."""
    return Slot(tool) if path in SCRIPT_ENDPOINTS else contextlib.nullcontext()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    w = sub.add_parser("waits")
    w.add_argument("--by", default="tool", choices=["worktree", "tool"])
    w.add_argument("--since", help="only rows acquired at or after this local time (ISO)")
    a = ap.parse_args()
    if a.cmd == "status":
        print("held" if held() else "free", "(%s)" % slot_dir())
        return 0
    rows = summarize(read_waits(a.since), [a.by])
    print("\t".join([a.by, "taken", "total_wait_s", "max_wait_s", "total_held_s"]))
    for r in rows:
        print("\t".join(str(r[k]) for k in (a.by, "taken", "total_wait_s", "max_wait_s", "total_held_s")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

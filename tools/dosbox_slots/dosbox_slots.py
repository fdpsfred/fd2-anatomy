#!/usr/bin/env python3
"""dosbox_slots.py -- the cap on DOSBox-X processes running at once, shared by every git worktree.

A tool that launches DOSBox-X takes a slot first and launches through it:

    with dosbox_slots.slot("wgd") as s:        # waits until a slot is free
        proc = s.popen(["-silent", "-conf", str(conf)], cwd=...)
        start = time.time()                     # a timeout starts once the slot is held
        ...

Slots are lock files under <shared cache>/dosbox_slots/ (tools/shared_cache/), so every worktree
sees the same ones. A slot is a byte-range lock the operating system drops when the holding process
ends, however it ends. Each process launched through a slot runs in a Windows job object that kills
its processes when the job's last handle closes: when the holder dies, its DOSBox-X dies with it,
and releasing a slot kills whatever the slot launched before the next holder may start.

A child process that launches DOSBox-X itself under the slot its parent holds (the mainline build
of tools/shared_cache/ runs an exported commit's build_fd2.py) is started with `s.spawn(...)`. It
inherits HELD_ENV, so its own `slot(...)` does not take a second slot; it stays in its parent's job.

The cap (default 4) is <cache>/dosbox_slots/limit.txt, set with the `limit N` command; tools do not
override it. Every slot taken is logged to <cache>/dosbox_slots/waits.tsv with the time waited.

Usage: python tools/dosbox_slots/dosbox_slots.py status
       python tools/dosbox_slots/dosbox_slots.py limit [N]
       python tools/dosbox_slots/dosbox_slots.py waits [--by worktree,tool] [--since ISO-TIME]
       python tools/dosbox_slots/dosbox_slots.py probe --seconds S [--tool NAME]
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Iterable, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the shared cache is)

REPO = Path(__file__).resolve().parents[2]
NAMESPACE = "dosbox_slots"
DEFAULT_LIMIT = 4
LIMIT_FILE = "limit.txt"
WAITS_FILE = "waits.tsv"
WAITS_LOCK = "waits.lock"
WAITS_FIELDS = ("acquired", "worktree", "tool", "wait_s", "slot", "limit", "pid")
HELD_ENV = "FD2_DOSBOX_SLOT_HELD"
POLL_SECONDS = 0.25
EXIT_WAIT_SECONDS = 30
TOOL_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*\Z")
FALLBACK_EXE = Path(r"C:\DOSBox-X\dosbox-x.exe")
PROBE_DIR = REPO / "workspace" / "dosbox_slots" / "probe"
# a process running under its parent's slot holds it once at a time: its own slots queue on this
_INHERITED = threading.Lock()

if os.name != "nt":
    raise SystemExit("dosbox_slots.py needs Windows (lock files via msvcrt, job objects)")

import ctypes  # noqa: E402
import msvcrt  # noqa: E402
from ctypes import wintypes  # noqa: E402


# ---------------------------------------------------------------- locations and settings

def slot_dir() -> Path:
    d = shared_cache.cache_root() / NAMESPACE
    d.mkdir(parents=True, exist_ok=True)
    return d


def limit() -> int:
    f = slot_dir() / LIMIT_FILE
    if not f.is_file():
        return DEFAULT_LIMIT
    text = f.read_text(encoding="ascii").strip()
    if not re.fullmatch(r"[1-9][0-9]*", text):
        raise RuntimeError("%s holds %r, not a positive whole number" % (f, text))
    return int(text)


def set_limit(n: int) -> None:
    if n < 1:
        raise ValueError("the limit must be at least 1")
    d = slot_dir()
    tmp = d / ("%s.%d.tmp" % (LIMIT_FILE, os.getpid()))
    tmp.write_text("%d\n" % n, encoding="ascii")
    # Windows refuses to replace a file another process has open for a moment (a waiter reading
    # the limit); the read is short, so try again until it is done
    deadline = time.time() + 10
    while True:
        try:
            os.replace(tmp, d / LIMIT_FILE)
            return
        except PermissionError:
            if time.time() > deadline:
                raise
            time.sleep(0.05)


def _exe() -> str:
    found = shutil.which("dosbox-x")
    if found:
        return found
    if FALLBACK_EXE.is_file():
        return str(FALLBACK_EXE)
    raise SystemExit("dosbox-x not found on PATH or at %s" % FALLBACK_EXE)


def executable_digest() -> str:
    """sha256 of the DOSBox-X executable that popen starts: the DOSBox-X version a saved result
    was produced with (it is not started for this)."""
    h = hashlib.sha256()
    with open(_exe(), "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------- lock files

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


def _lock_blocking(path: Path) -> int:
    while True:
        fd = _try_lock(path)
        if fd is not None:
            return fd
        time.sleep(0.05)


def held_slots() -> list[int]:
    """Indices of the slots some process holds now (a free slot is locked and unlocked to see)."""
    held = []
    for f in sorted(slot_dir().glob("slot-*.lock")):
        m = re.fullmatch(r"slot-([0-9]+)\.lock", f.name)
        if not m:
            continue
        fd = _try_lock(f)
        if fd is None:
            held.append(int(m.group(1)))
        else:
            _unlock(fd)
    return sorted(held)


# ---------------------------------------------------------------- job objects

_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_ntdll = ctypes.WinDLL("ntdll")


class _BasicLimit(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD)]


class _IoCounters(ctypes.Structure):
    _fields_ = [(n, ctypes.c_uint64) for n in (
        "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
        "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class _ExtendedLimit(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _BasicLimit), ("IoInfo", _IoCounters),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


class _BasicAccounting(ctypes.Structure):
    _fields_ = [("TotalUserTime", ctypes.c_int64), ("TotalKernelTime", ctypes.c_int64),
                ("ThisPeriodTotalUserTime", ctypes.c_int64),
                ("ThisPeriodTotalKernelTime", ctypes.c_int64),
                ("TotalPageFaultCount", wintypes.DWORD), ("TotalProcesses", wintypes.DWORD),
                ("ActiveProcesses", wintypes.DWORD), ("TotalTerminatedProcesses", wintypes.DWORD)]


_k32.CreateJobObjectW.argtypes = (wintypes.LPVOID, wintypes.LPCWSTR)
_k32.CreateJobObjectW.restype = wintypes.HANDLE
_k32.SetInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
_k32.SetInformationJobObject.restype = wintypes.BOOL
_k32.QueryInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID,
                                           wintypes.DWORD, wintypes.LPVOID)
_k32.QueryInformationJobObject.restype = wintypes.BOOL
_k32.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
_k32.AssignProcessToJobObject.restype = wintypes.BOOL
_k32.TerminateJobObject.argtypes = (wintypes.HANDLE, wintypes.UINT)
_k32.TerminateJobObject.restype = wintypes.BOOL
_k32.CloseHandle.argtypes = (wintypes.HANDLE,)
_k32.CloseHandle.restype = wintypes.BOOL
_ntdll.NtResumeProcess.argtypes = (wintypes.HANDLE,)
_ntdll.NtResumeProcess.restype = ctypes.c_long

_JOB_BASIC_ACCOUNTING = 1
_JOB_EXTENDED_LIMIT = 9
_KILL_ON_JOB_CLOSE = 0x2000
_CREATE_SUSPENDED = 0x4


def _win_error(what: str) -> OSError:
    return OSError("%s failed: %s" % (what, ctypes.FormatError(ctypes.get_last_error())))


class _Job:
    """A job object that kills its processes when its last handle closes. The handle is not
    inheritable, so only this process holds it."""

    def __init__(self) -> None:
        self.handle = _k32.CreateJobObjectW(None, None)
        if not self.handle:
            raise _win_error("CreateJobObjectW")
        info = _ExtendedLimit()
        info.BasicLimitInformation.LimitFlags = _KILL_ON_JOB_CLOSE
        if not _k32.SetInformationJobObject(self.handle, _JOB_EXTENDED_LIMIT, ctypes.byref(info),
                                            ctypes.sizeof(info)):
            err = _win_error("SetInformationJobObject")
            self.close()
            raise err
        self.procs: list[subprocess.Popen] = []

    def start(self, cmd: Sequence[str], **kw) -> subprocess.Popen:
        """Start cmd suspended, put it in the job, then let it run: it cannot start a process of
        its own before it is in the job."""
        kw["creationflags"] = kw.get("creationflags", 0) | _CREATE_SUSPENDED
        proc = subprocess.Popen(list(cmd), **kw)
        handle = int(proc._handle)
        if not _k32.AssignProcessToJobObject(self.handle, handle):
            err = _win_error("AssignProcessToJobObject")
            proc.kill()
            proc.wait()
            raise err
        status = _ntdll.NtResumeProcess(handle)
        if status != 0:
            proc.kill()
            proc.wait()
            raise OSError("NtResumeProcess failed: NTSTATUS 0x%08x" % (status & 0xFFFFFFFF))
        self.procs.append(proc)
        return proc

    def active(self) -> int:
        info = _BasicAccounting()
        if not _k32.QueryInformationJobObject(self.handle, _JOB_BASIC_ACCOUNTING, ctypes.byref(info),
                                              ctypes.sizeof(info), None):
            raise _win_error("QueryInformationJobObject")
        return info.ActiveProcesses

    def kill_all(self) -> None:
        """Kill every process in the job and wait until none is left. The job stops counting a
        process a moment before the process has ended, so the ones started here are waited on too."""
        deadline = time.time() + EXIT_WAIT_SECONDS
        if self.active() and not _k32.TerminateJobObject(self.handle, 1):
            raise _win_error("TerminateJobObject")
        while self.active():
            if time.time() > deadline:
                raise RuntimeError("processes of a DOSBox-X slot still alive %ds after it was "
                                   "released" % EXIT_WAIT_SECONDS)
            time.sleep(0.05)
        for proc in self.procs:
            proc.wait(max(deadline - time.time(), 1))

    def close(self) -> None:
        if self.handle:
            _k32.CloseHandle(self.handle)
            self.handle = None


# ---------------------------------------------------------------- wait log

def _append_wait(row: dict) -> None:
    d = slot_dir()
    fd = _lock_blocking(d / WAITS_LOCK)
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
    """One line per group of `by` columns: how many slots were taken, total and longest wait."""
    groups: dict[tuple, list[float]] = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in by), []).append(float(r["wait_s"]))
    out = []
    for key in sorted(groups):
        waits = groups[key]
        out.append({**dict(zip(by, key)), "taken": len(waits), "total_wait_s": round(sum(waits), 3),
                    "max_wait_s": round(max(waits), 3)})
    return out


# ---------------------------------------------------------------- slots

class Slot:
    """One DOSBox-X slot, held from acquire() (or entering `with`) to release()."""

    def __init__(self, tool: str) -> None:
        if not TOOL_RE.match(tool):
            raise ValueError("tool name %r: letters, digits, '_', '.', '-' only" % tool)
        self.tool = tool
        self.index: int | None = None
        self.waited = 0.0
        self.limit: int | None = None     # the limit the slot was taken under
        self.inherited = False
        self._fd: int | None = None
        self._job: _Job | None = None

    def acquire(self) -> "Slot":
        if self._job is not None:
            raise RuntimeError("slot already held")
        if os.environ.get(HELD_ENV):
            _INHERITED.acquire()       # the parent's slot, one holder at a time; the parent logged
            self.inherited = True      # the wait
        else:
            t0 = time.time()
            d = slot_dir()
            while self._fd is None:
                cap = limit()
                for i in range(cap):
                    fd = _try_lock(d / ("slot-%d.lock" % i))
                    if fd is not None:
                        self._fd, self.index, self.limit = fd, i, cap
                        break
                else:
                    time.sleep(POLL_SECONDS)
            self.waited = time.time() - t0
        try:
            self._job = _Job()
            if not self.inherited:
                _append_wait({"acquired": datetime.datetime.now().isoformat(timespec="seconds"),
                              "worktree": str(REPO), "tool": self.tool,
                              "wait_s": "%.3f" % self.waited, "slot": self.index,
                              "limit": self.limit, "pid": os.getpid()})
        except BaseException:
            self.release()
            raise
        return self

    def popen(self, args: Sequence[str], **kw) -> subprocess.Popen:
        """Launch DOSBox-X with args (the executable is prepended) under this slot."""
        return self._start([_exe(), *args], **kw)

    def spawn(self, cmd: Sequence[str], **kw) -> subprocess.Popen:
        """Start a process that launches DOSBox-X itself under this slot, without a slot of its
        own; it must not launch more than one DOSBox-X at a time."""
        env = dict(kw.pop("env", None) or os.environ)
        env[HELD_ENV] = "1"
        return self._start(cmd, env=env, **kw)

    def _start(self, cmd: Sequence[str], **kw) -> subprocess.Popen:
        if self._job is None:
            raise RuntimeError("launching through a slot that is not held")
        if self._job.active():
            raise RuntimeError("a slot runs one process at a time; the last one is still running")
        return self._job.start(cmd, **kw)

    def release(self) -> None:
        """Kill what the slot launched, then free the slot."""
        try:
            if self._job is not None:
                try:
                    self._job.kill_all()
                finally:
                    self._job.close()
                    self._job = None
        finally:
            if self._fd is not None:
                _unlock(self._fd)
                self._fd = None
            if self.inherited:
                self.inherited = False
                _INHERITED.release()

    def __enter__(self) -> "Slot":
        return self.acquire()

    def __exit__(self, *exc) -> None:
        self.release()


def slot(tool: str) -> Slot:
    """A slot for `tool` (a short name, logged with the wait); use as `with slot(...) as s:`."""
    return Slot(tool)


# ---------------------------------------------------------------- probe

def probe(seconds: float, tool: str = "probe") -> float:
    """Hold a slot with an idle DOSBox-X for `seconds` after the slot is taken; returns the wait."""
    work = PROBE_DIR / str(os.getpid())
    work.mkdir(parents=True, exist_ok=True)
    conf = work / "probe.conf"
    # PAUSE waits for a key no one sends: DOSBox-X stays up, idle, until the slot kills it
    conf.write_text("[sdl]\noutput=surface\n\n[cpu]\ncycles=fixed 3000\n\n[autoexec]\npause\n",
                    encoding="latin-1")
    try:
        with slot(tool) as s:
            proc = s.popen(["-silent", "-conf", str(conf)], stdout=subprocess.DEVNULL,
                           stderr=subprocess.STDOUT)
            print("slot %s taken after %.1f s; DOSBox-X pid %d" % (s.index, s.waited, proc.pid),
                  flush=True)
            time.sleep(seconds)
            return s.waited
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---------------------------------------------------------------- CLI

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="the limit and the slots held now")
    p = sub.add_parser("limit", help="show the limit, or set it to N")
    p.add_argument("n", type=int, nargs="?")
    p = sub.add_parser("waits", help="slots taken and time waited, summed per group")
    p.add_argument("--by", default="worktree,tool",
                   help="comma-separated columns of waits.tsv to group by (default worktree,tool)")
    p.add_argument("--since", help="only slots taken at or after this local ISO time")
    p = sub.add_parser("probe", help="hold a slot with an idle DOSBox-X for S seconds")
    p.add_argument("--seconds", type=float, required=True)
    p.add_argument("--tool", default="probe")
    args = ap.parse_args()

    if args.cmd == "status":
        print("limit %d; held: %s (%s)" % (limit(), held_slots() or "none", slot_dir()))
    elif args.cmd == "limit":
        if args.n is not None:
            set_limit(args.n)
        print(limit())
    elif args.cmd == "waits":
        by = [c for c in args.by.split(",") if c]
        bad = [c for c in by if c not in WAITS_FIELDS]
        if bad:
            ap.error("unknown column(s) %s; waits.tsv has %s" % (bad, ", ".join(WAITS_FIELDS)))
        w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        w.writerow([*by, "taken", "total_wait_s", "max_wait_s"])
        for g in summarize(read_waits(args.since), by):
            w.writerow([g[k] for k in by] + [g["taken"], g["total_wait_s"], g["max_wait_s"]])
    elif args.cmd == "probe":
        probe(args.seconds, args.tool)
    return 0


if __name__ == "__main__":
    sys.exit(main())

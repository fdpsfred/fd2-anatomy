"""Run a command in a process of its own (not a child of the caller) and wait for it.

    python tools/rewrite_run/detached.py run  --log LOG [--timeout S] -- <command> [args...] [++ <command> [args...]]...
    python tools/rewrite_run/detached.py wait --log LOG [--timeout S]

A build or a gate that needs DOSBox-X, Watcom or Ghidra is started outside the process tree of the
session that asks for it (Win32_Process Create), in the current directory, with its output in LOG
and a last line "exit=<code>" when it ends. `run` empties LOG, starts the command and waits for
that line; `wait` only waits (after a `run` that timed out). Both print the last lines of LOG and
end with the command's exit code; when the line has not appeared after --timeout seconds (default
540, below the 600 s a foreground shell call may take) they end with 124 and the command keeps
running: call `wait` again. 125, from `run` only: the started process is gone and never wrote the
line (a command cmd.exe could not read; `wait` does not know the process and runs into its timeout).
The environment variables set in the caller's shell do not reach the command. Commands
separated by an argument "++" run one after another, each only when the one before it ended with 0
(a build, then a look at its result); the exit code is that of the last one that ran.

The command line the process is started with holds the current directory, so
`merge_queue.py worktree procs` sees a command started from a worktree for as long as it runs.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

TIMED_OUT = 124
GONE = 125
CREATE = ('$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create '
          '-Arguments @{CommandLine=$env:FD2_DETACHED_CMD}; "$($r.ProcessId) $($r.ReturnValue)"')


def command_line(cwd: Path, log: Path, argv: list) -> str:
    """The cmd.exe line: the command in cwd, both streams to log, then the line "exit=<code>",
    behind an empty line because the command's last line may have no end."""
    out = quote(str(log))
    chain = " && ".join("%s >> %s 2>&1" % (" ".join(quote(a) for a in c), out) for c in split_chain(argv))
    return 'cmd /v:on /c "cd /d %s && %s & (echo.& echo exit=!errorlevel!)>> %s"' % (quote(str(cwd)), chain, out)


def quote(arg: str) -> str:
    """One argument as cmd.exe and the C runtime both read it back: in double quotes whenever it
    holds a blank or a character cmd.exe gives a meaning to outside quotes."""
    q = subprocess.list2cmdline([arg])
    if not q.startswith('"') and any(ch in arg for ch in "&|<>^()"):
        q = '"%s"' % q
    return q


def split_chain(argv: list) -> list:
    """The commands of argv, which an argument "++" separates; an empty one is an error."""
    out = [[]]
    for a in argv:
        if a == "++":
            out.append([])
        else:
            out[-1].append(a)
    if any(not c for c in out):
        raise SystemExit("no command after --, or an empty command beside ++")
    return out


def start(cwd: Path, log: Path, argv: list) -> int:
    """Start the command; its process id."""
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_bytes(b"")
    env = dict(os.environ, FD2_DETACHED_CMD=command_line(cwd, log, argv))
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", CREATE],
                       env=env, capture_output=True, text=True, errors="replace")
    parts = r.stdout.split()
    if r.returncode or len(parts) != 2 or parts[1] != "0":
        raise SystemExit("could not start the process: %s %s" % (r.stdout.strip(), r.stderr.strip()))
    return int(parts[0])


def exit_code(log: Path):
    """The code of the last "exit=<code>" line of log, or None while there is none."""
    if not log.is_file():
        return None
    for line in reversed(log.read_bytes().decode("utf-8", "replace").splitlines()):
        line = line.strip()
        if line.startswith("exit="):
            try:
                return int(line[5:])
            except ValueError:
                return None
        if line:
            return None
    return None


def alive(pid: int) -> bool:
    r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], capture_output=True)
    return (b'"%d"' % pid) in r.stdout     # bytes: the "no such task" message is in the console's code page


def wait(log: Path, timeout: float, poll: float = 1.0, pid: int = None):
    """The exit code once the line is there; None at the timeout; GONE when the started process
    (pid, when known) has ended without writing the line: cmd.exe could not read the command."""
    end = time.monotonic() + timeout
    check = time.monotonic() + 5
    while True:
        code = exit_code(log)
        if code is not None or time.monotonic() >= end:
            return code
        if pid is not None and time.monotonic() >= check:
            check = time.monotonic() + 5
            if not alive(pid) and exit_code(log) is None:
                return GONE
        time.sleep(poll)


def tail(log: Path, n: int = 15) -> str:
    lines = log.read_bytes().decode("utf-8", "replace").splitlines() if log.is_file() else []
    return "\n".join(lines[-n:])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("run", "wait"):
        p = sub.add_parser(name)
        p.add_argument("--log", type=Path, required=True)
        p.add_argument("--timeout", type=float, default=540)
        if name == "run":
            p.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    log = a.log.resolve()
    if a.cmd == "run":
        command = a.command[1:] if a.command[:1] == ["--"] else a.command
        split_chain(command)
        pid = start(Path.cwd(), log, command)
        print("started process %d" % pid)
    code = wait(log, a.timeout, pid=pid if a.cmd == "run" else None)
    out = tail(log)
    sys.stdout.buffer.write((out + "\n").encode(sys.stdout.encoding or "utf-8", "backslashreplace"))
    if code == GONE and exit_code(log) is None:
        print("the process ended without writing its exit line: cmd.exe could not run the command as written")
        return GONE
    if code is None:
        print("still running after %g s: python tools/rewrite_run/detached.py wait --log %s" % (a.timeout, a.log))
        return TIMED_OUT
    return code


if __name__ == "__main__":
    sys.exit(main())

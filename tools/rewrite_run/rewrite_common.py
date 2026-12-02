"""Shared pieces of tools/rewrite_run/: git, the file lock, the trailers and the time log."""
from __future__ import annotations

import contextlib
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORKSPACE = REPO / "workspace"
sys.path.insert(0, str(REPO / "tools" / "classify_run"))
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import unit as classify_unit  # noqa: E402  (tools/classify_run/unit.py: the OS file lock)
import shared_cache  # noqa: E402

MERGE_TRAILER = "Rewrite-Unit"
ALIGN_TRAILER = "Ghidra-Unit"
ATTRIBUTION = classify_unit.ATTRIBUTION
TIME_COLS = ["time", "unit", "step", "kind", "seconds", "detail"]
KINDS = ("work", "wait")
# what a Ghidra queue commit carries: nothing the build reads, so the merge queue may move a branch over it
# without building again
ALIGN_DIRS = ("ghidra_snapshot", "rebuild_info/records/ghidra")
FUNCTION_RECORDS = "rebuild_info/records/functions"


def align_commit_paths(members: list[str]) -> list[str]:
    return [*ALIGN_DIRS] + [f"{FUNCTION_RECORDS}/{m}.md" for m in members]


def is_align_path(f: str) -> bool:
    return (any(f == d or f.startswith(d + "/") for d in ALIGN_DIRS)
            or (f.startswith(FUNCTION_RECORDS + "/") and f.endswith(".md") and "/" not in f[len(FUNCTION_RECORDS) + 1:]))


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {repo} failed ({r.returncode}): {r.stderr.strip()}")
    return r


def lock(path: Path, wait: float = 3600):
    """An OS file lock (released when the holder ends, even when it dies)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    return classify_unit.commit_lock(path, wait)


@contextlib.contextmanager
def locked(unit: str, step: str, path: Path, wait: float = 3600):
    """Holds the lock; the time spent waiting for it is logged as a wait of the step."""
    t = time.monotonic()
    with lock(path, wait):
        log_time(unit, step, "wait", time.monotonic() - t)
        yield


def commit_paths(repo: Path, msg: str, paths: list[str]) -> None:
    """Commits exactly these paths (others' staged files stay staged and out of the commit); an
    empty list is refused: git add -A with no pathspec would take the whole checkout."""
    if not paths:
        raise ValueError("no path to commit")
    git(repo, "add", "-A", "--", *paths)
    git(repo, "commit", "--allow-empty", "-m", msg, "--", *paths)


def trailer_units(repo: Path, trailer: str, ref: str = "HEAD") -> list[str]:
    r = git(repo, "log", ref, f"--format=%(trailers:key={trailer},valueonly)")
    return sorted({x.strip() for x in r.stdout.split("\n") if x.strip()})


# ---------------------------------------------------------------------------------------------
# time log: every step of both queues and every wait, in the shared cache (all worktrees)

def time_log() -> Path:
    override = os.environ.get("FD2_REWRITE_TIMES")      # tests: a log of their own
    return Path(override) if override else shared_cache.cache_root() / "rewrite_run" / "times.tsv"


def log_time(unit: str, step: str, kind: str, seconds: float, detail: str = "") -> None:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}: {kind}")
    for v in (unit, step, detail):
        if any(c in v for c in "\t\r\n"):
            raise ValueError(f"tab or newline in {v!r}")
    p = time_log()
    with lock(p.with_suffix(".lock"), 600):
        new = not p.is_file()
        with p.open("a", encoding="utf-8", newline="\n") as f:
            if new:
                f.write("\t".join(TIME_COLS) + "\n")
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{unit}\t{step}\t{kind}\t{seconds:.1f}\t{detail}\n")


@contextlib.contextmanager
def timed(unit: str, step: str, kind: str = "work", detail: str = ""):
    t = time.monotonic()
    try:
        yield
    finally:
        log_time(unit, step, kind, time.monotonic() - t, detail)


def read_times(path: Path | None = None) -> list[dict]:
    p = path or time_log()
    if not p.is_file():
        return []
    lines = p.read_text(encoding="utf-8").split("\n")
    if lines[0].split("\t") != TIME_COLS:
        raise ValueError(f"{p}: bad header")
    rows = []
    for ln in lines[1:]:
        if ln:
            c = ln.split("\t")
            if len(c) != len(TIME_COLS):
                raise ValueError(f"{p}: bad row {ln!r}")
            rows.append(dict(zip(TIME_COLS, c)))
    return rows


def summarize(rows: list[dict], by: str) -> list[tuple]:
    """(key, kind, count, total seconds) grouped by unit or step."""
    if by not in ("unit", "step"):
        raise ValueError(by)
    acc: dict[tuple, list] = {}
    for r in rows:
        a = acc.setdefault((r[by], r["kind"]), [0, 0.0])
        a[0] += 1
        a[1] += float(r["seconds"])
    return [(k[0], k[1], v[0], round(v[1], 1)) for k, v in sorted(acc.items())]

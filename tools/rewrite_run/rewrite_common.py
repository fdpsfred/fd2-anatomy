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
sys.path.insert(0, str(HERE))
import rename_log  # noqa: E402

MERGE_TRAILER = "Rewrite-Unit"
ALIGN_TRAILER = "Ghidra-Unit"
# The ledger of problems (problems.py): a commit with Revisit-Unit asks for a finished unit to be looked at
# again; the unit is done again at its next merge and alignment, or at a Revisit-Verified commit (looked at,
# nothing to change).
REVISIT_TRAILER = "Revisit-Unit"
VERIFIED_TRAILER = "Revisit-Verified"
UNIT_TRAILERS = (MERGE_TRAILER, ALIGN_TRAILER, REVISIT_TRAILER, VERIFIED_TRAILER)
PROBLEM_TRAILER = "Revisit-Problem"   # on a Revisit-Unit commit: the number of the ledger's problem
# on a merge commit: the mainline commit the rewriter's gates ran on (its tools and gate documents), and
# whether the unit took the fast track or the full path
BASE_TRAILER = "Rewrite-Base"
PATH_TRAILER = "Rewrite-Path"
HISTORY_TRAILERS = (*UNIT_TRAILERS, PROBLEM_TRAILER, BASE_TRAILER, PATH_TRAILER)
TIME_COLS = ["time", "unit", "step", "kind", "seconds", "detail"]
KINDS = ("work", "wait")
# what a Ghidra queue commit carries: nothing the build reads, so the merge queue may move a branch over it
# without building again
ALIGN_DIRS = ("ghidra_snapshot", "rebuild_info/records/ghidra")
FUNCTION_RECORDS = "rebuild_info/records/functions"


# Computation functions whose layer 2 (function-level emulation differential) is still owed: a unit that only
# affects such a function of another unit, and whose emulation needs stubs, submits without writing its spec
# (rebuild_info/verification.md, gate 2 item 4); the merge queue lists it here and takes it off when the
# mainline has its rebuild_info/records/emulation/<function>.md. Stage 3 closes with the list empty.
EMULATION_RECORDS = "rebuild_info/records/emulation"
LAYER2_PENDING = f"{EMULATION_RECORDS}/layer2_pending.tsv"
LAYER2_COLS = ["func", "stub", "unit"]      # the function, one callee its emulation has to stub, who deferred it


def read_layer2_pending(repo: Path) -> list[dict]:
    p = repo / LAYER2_PENDING
    if not p.is_file():
        return []
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln]       # a checkout may have made it CRLF
    if not lines or lines[0].split("\t") != LAYER2_COLS or any(len(ln.split("\t")) != len(LAYER2_COLS) for ln in lines):
        raise SystemExit(f"{p}: columns must be {' '.join(LAYER2_COLS)}")
    return [dict(zip(LAYER2_COLS, ln.split("\t"))) for ln in lines[1:]]


def write_layer2_pending(repo: Path, rows: list[dict]) -> None:
    p = repo / LAYER2_PENDING
    rows = sorted(rows, key=lambda r: r["func"])
    p.write_text("\t".join(LAYER2_COLS) + "\n" + "".join("\t".join(r[c] for c in LAYER2_COLS) + "\n" for r in rows),
                 encoding="utf-8", newline="\n")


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


def history(repo: Path, ref: str = "HEAD") -> list[tuple[str, list[tuple[str, str]]]]:
    """(commit, [(trailer, value)]) of every commit in the history of `ref` with one of HISTORY_TRAILERS,
    oldest first."""
    keys = ",".join(f"key={t}" for t in HISTORY_TRAILERS)
    r = git(repo, "log", ref, f"--format=%x01%H%n%(trailers:{keys},unfold)")
    out = []
    for block in r.stdout.split("\x01")[1:]:
        lines = block.split("\n")
        pairs = [(k.strip(), v.strip()) for k, sep, v in (ln.partition(":") for ln in lines[1:])
                 if sep and k.strip() in HISTORY_TRAILERS and v.strip()]
        if pairs:
            out.append((lines[0].strip(), pairs))
    return out[::-1]


def unit_states(repo: Path, ref: str = "HEAD") -> dict[str, dict]:
    """unit -> {merged, aligned, open, merge}: where every unit a trailer names stands.

    open: the Revisit-Unit commits not answered yet, as (commit, [Revisit-Problem numbers]). One is
    answered by a later Revisit-Verified of the unit, or by a later merge of the unit whose Rewrite-Base
    contains it: a submission made before the request (in a queue at that moment, or from a worktree not
    moved onto it) does not answer it.
    merged: the unit has a merge and nothing open. aligned: merged, and a Ghidra-Unit after its newest
    merge. merge: its newest merge commit ('' when none)."""
    acc: dict[str, dict] = {}
    for i, (commit, pairs) in enumerate(history(repo, ref)):
        base = next((v for k, v in pairs if k == BASE_TRAILER), "")
        problems = [v for k, v in pairs if k == PROBLEM_TRAILER]
        for k, unit in pairs:
            if k not in UNIT_TRAILERS:
                continue
            a = acc.setdefault(unit, {"merges": [], "aligns": [], "verifies": [], "revisits": []})
            if k == MERGE_TRAILER:
                a["merges"].append((i, commit, base))
            elif k == ALIGN_TRAILER:
                a["aligns"].append(i)
            elif k == VERIFIED_TRAILER:
                a["verifies"].append(i)
            else:
                a["revisits"].append((i, commit, problems))
    out = {}
    for unit, a in acc.items():
        still = []
        for i, commit, problems in a["revisits"]:
            answered = any(j > i for j in a["verifies"]) or any(
                j > i and base and git(repo, "merge-base", "--is-ancestor", commit, base, check=False).returncode == 0
                for j, _, base in a["merges"])
            if not answered:
                still.append((commit, problems))
        merged = bool(a["merges"]) and not still
        last = a["merges"][-1] if a["merges"] else (-1, "", "")
        out[unit] = {"merged": merged, "aligned": merged and any(j > last[0] for j in a["aligns"]),
                     "open": still, "merge": last[1]}
    return out


def done_units(repo: Path, trailer: str, ref: str = "HEAD") -> list[str]:
    """Units through the merge queue (MERGE_TRAILER) or through both queues (ALIGN_TRAILER) with no request
    to look at them again open (unit_states)."""
    key = {MERGE_TRAILER: "merged", ALIGN_TRAILER: "aligned"}[trailer]
    return sorted(u for u, s in unit_states(repo, ref).items() if s[key])


# the log of renames (rename_log.py): a unit keeps the name it was planned under
RENAMES = rename_log.RENAMES
read_renames = rename_log.read_renames
parse_renames = rename_log.parse_renames
log_rename = rename_log.log_rename
first_name = rename_log.first_name
renamed = rename_log.renamed
renames_since = rename_log.renames_since
RETIRED = rename_log.RETIRED
read_retired = rename_log.read_retired
parse_retired = rename_log.parse_retired


# ---------------------------------------------------------------------------------------------
# attribution: the trailer lines that end every commit the tools write themselves (both queues, the ledger).
# They name the session that runs the workflow, so that session sets them before launching; the tools refuse
# to commit without them. In the shared cache: every worktree reads the same lines.

def attribution_file() -> Path:
    override = os.environ.get("FD2_REWRITE_ATTRIBUTION")      # tests: lines of their own
    return Path(override) if override else shared_cache.cache_root() / "rewrite_run" / "attribution.txt"


def check_attribution(lines: list[str]) -> list[str]:
    """The lines as given, each a git trailer `Key: value`; anything else is refused."""
    if not lines:
        raise ValueError("no attribution line")
    for ln in lines:
        key, sep, value = ln.partition(": ")
        if (not sep or not value.strip() or ln != ln.strip() or any(ch in ln for ch in "\r\n")
                or not key or any(not (ch.isascii() and (ch.isalnum() or ch == "-")) for ch in key)):
            raise ValueError(f"not a trailer line `Key: value`: {ln!r}")
        if key in HISTORY_TRAILERS:
            raise ValueError(f"{key} is a trailer of the queues, not an attribution")
    return lines


def set_attribution(lines: list[str]) -> None:
    check_attribution(lines)
    p = attribution_file()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def attribution() -> str:
    """The trailer lines of this run. Call it before changing anything: it refuses when they are not set."""
    p = attribution_file()
    if not p.is_file():
        raise SystemExit(f"no commit attribution set ({p}): the session launching the workflow runs "
                         f"`python tools/rewrite_run/merge_queue.py attribution set --line \"Key: value\" ...` first")
    try:
        return "\n".join(check_attribution(p.read_text(encoding="utf-8").split("\n")[:-1]))
    except ValueError as e:
        raise SystemExit(f"{p}: {e}")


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

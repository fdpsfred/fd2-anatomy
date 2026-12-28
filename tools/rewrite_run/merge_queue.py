"""Worktrees and the merge queue of stage 3.

    python tools/rewrite_run/merge_queue.py worktree add    --unit U [--mainline main] [--path DIR]
    python tools/rewrite_run/merge_queue.py worktree remove --unit U [--mainline main] [--force]
    python tools/rewrite_run/merge_queue.py worktree procs  --unit U [--path DIR]
    python tools/rewrite_run/merge_queue.py submit --unit U [--mainline main] [--behavior-fix] [--static-only FUNC=REASON]...
                                                   [--layer2-pending FUNC=CALLEE]... [--gates-rerun]
    python tools/rewrite_run/merge_queue.py merge  --unit U [--mainline main] [--main-dir DIR] [--worktree DIR]
    python tools/rewrite_run/merge_queue.py times  [--by unit|step]
    python tools/rewrite_run/merge_queue.py done   [--main-dir DIR] [--mainline main]
    python tools/rewrite_run/merge_queue.py attribution set --line "Key: value" [--line ...] | show

worktree add makes the unit's git worktree (default <repo>/../fd2-anatomy-wt/<U>) on branch
rewrite/<U> at the mainline tip; remove takes it away with the branch (a branch not merged into the
mainline only with --force); procs lists the processes still running in it (exit 1 when there is one).

submit (in the worktree, when the rewriter's gates passed and everything is committed): builds this
checkout (tools/fd2_build/build_fd2.py, the assembly alignment gate included), compares it with the
mainline commit the branch is on (tools/code_compare/), and writes the submission
workspace/rewrite_run/submission.json: head, base, the comparison, whether the commit is a
behaviour fix, and the functions that are static review only with the reason (REASON: case = the
case set does not reach the changed blocks, nocaller = the original has no caller). Refused when a
function the unit reviewed (its rebuild_info/records/review/ record changed) is
hand-written assembly or timing sensitive by its judge record and neither tracked by a count spec of
tests/timing/ nor listed as static review only: the fast path runs no run-time gate, the counts
would never have been compared with the original's. Refused too when the English check has a pending
segment in src/ for a function the unit reviewed.
Layer 2 (rebuild_info/verification.md, gate 2 item 4): every affected function its judge record calls a
computation function needs its spec rebuild_info/records/emulation/FUNC.md in this checkout, or is static
review only with reason nocaller, or is deferred with --layer2-pending FUNC=CALLEE: a function of another
unit whose emulation has to stub CALLEE (it reads files, waits for ticks, writes the VGA or plays sound);
its own unit writes the spec. Anything else is refused after the comparison. A computation function the
unit reviewed needs its spec (or nocaller, or the deferral) on the fast path too: refused before the build.

merge (one at a time, workspace/rewrite_run/merge.lock of the main checkout): checks the submission
is the worktree's HEAD; when the mainline moved, rebases the branch on it, builds and compares again,
and compares the old base with the mainline tip. Outcomes (printed as "outcome <word>", exit 0 only
for merged):
  conflict    the rebase stopped; it is aborted and the branch is as submitted
  build       the rebased build or comparison failed
  full_path   functions newly affected after the rebase: they take the full path (the rebased
              branch stays; submit again); an overlap as for rerun is reported with it
  rerun       the mainline changed functions, data sections, headers or data object records that
              the unit also changed: run gates 3-6 again on the rebased branch, then submit again
  Both write workspace/rewrite_run/returned.json in the worktree; submit refuses until the
  rewriter passes --gates-rerun (stating that what it asks ran), and records that file in the
  submission.
  merged      fast-forward of the mainline; the worktree's block coverage results
              (tools/wgd/cases.py merge-lists) and golden results (tools/fd2_play/golden_cov.py
              merge) written into the lists, the static review only functions into
              rebuild_info/records/review/static_only.tsv, the deferred layer 2 functions into
              rebuild_info/records/emulation/layer2_pending.tsv (and off it every function the mainline
              now has a spec for), the baseline
              (tools/src_refine/data/baseline_hash.txt, baseline_eq.json) set to the merged build,
              committed with the trailer Rewrite-Unit: U; the mainline build stored in the shared
              cache (it must be that baseline) and old ones pruned.
Every step's time and the lock waits go to the time log (rewrite_common.py); times sums it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402

REPO = C.REPO
sys.path.insert(0, str(REPO / "tools" / "code_compare"))
import code_compare  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import cases  # noqa: E402
import golden_cov  # noqa: E402

SUBMISSION = Path("workspace") / "rewrite_run" / "submission.json"
BUILD_EXE = Path("workspace") / "fd2_build" / "exe"
STATIC_ONLY = Path("rebuild_info") / "records" / "review" / "static_only.tsv"
STATIC_COLS = ["func", "reason", "unit"]
REASONS = {"case": "案例集沒有走到", "nocaller": "原版沒有呼叫者"}
BLOCK_RESULTS = Path("workspace") / "wgd" / "block_results"
GOLDEN_RESULTS = Path("workspace") / "fd2_play" / "golden_results"
RETURNED = Path("workspace") / "rewrite_run" / "returned.json"   # what the merge queue sent back
BASELINE_HASH = Path("tools") / "src_refine" / "data" / "baseline_hash.txt"
BASELINE_EQ = Path("tools") / "src_refine" / "data" / "baseline_eq.json"
BASELINE_NOTE = "# 合併佇列寫入："     # the one note line of baseline_hash.txt the merge queue owns
FUNC = re.compile(r"fd2_\w+|main")
TIMING_SPECS = Path("tests") / "timing"
FUNCTION_RECORDS = Path("rebuild_info") / "records" / "functions"
REVIEW_RECORDS = Path("rebuild_info") / "records" / "review"
COUNTED_SECTIONS = ("手寫組語函式", "時序敏感")     # functions/<f>.md sections: 是 means its calls are counted
COMPUTE_SECTION = "計算類函式"                        # 是: layer 2 runs for it whenever it is affected


def wt_root() -> Path:
    return REPO.parent / f"{REPO.name}-wt"


def branch(unit: str) -> str:
    return f"rewrite/{unit}"


def py(repo: Path, script: str, *args: str) -> subprocess.CompletedProcess:
    """A tool of the given checkout, run in it."""
    return subprocess.run([sys.executable, str(repo / script), *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tracked_changes(repo: Path) -> list[str]:
    r = C.git(repo, "status", "--porcelain", "--untracked-files=all")
    return [ln for ln in r.stdout.split("\n") if ln.strip()]


# ---------------------------------------------------------------------------------------------
# worktrees

MIN_FREE = 10 << 30     # bytes free on the worktrees' disk below which no unit is started


def worktree_add(unit: str, mainline: str, path: Path | None) -> Path:
    if not C.classify_unit.UNIT_NAME.match(unit):
        raise SystemExit(f"bad unit name {unit!r}")
    path = (path or wt_root() / unit).resolve()
    # a disk that fills up mid-run breaks every unit at once (builds, git, the queues' records): a unit
    # is not started on one that is nearly full
    free = shutil.disk_usage(REPO).free
    if free < MIN_FREE:
        raise SystemExit(f"{free >> 20} MB free on the disk of {REPO}: under {MIN_FREE >> 30} GB no worktree is "
                         f"added; free space first")
    tip = C.git(REPO, "rev-parse", mainline).stdout.strip()
    C.git(REPO, "worktree", "add", "-b", branch(unit), str(path), tip)
    return path


def worktree_remove(unit: str, mainline: str, force: bool) -> None:
    b = branch(unit)
    if C.git(REPO, "rev-parse", "--verify", "--quiet", f"refs/heads/{b}", check=False).returncode != 0:
        # no such branch, so no worktree on it either: it was removed before, nothing is left to do
        print(f"{b} does not exist: nothing to remove")
        return
    merged = C.git(REPO, "merge-base", "--is-ancestor", b, mainline, check=False).returncode == 0
    if not merged and not force:
        raise SystemExit(f"{b} is not merged into {mainline}: use --force to drop it")
    for ln in C.git(REPO, "worktree", "list", "--porcelain").stdout.split("\n\n"):
        if f"branch refs/heads/{b}" in ln:
            C.git(REPO, "worktree", "remove", *(["--force"] if force else []), ln.split("\n")[0][len("worktree "):])
    C.git(REPO, "branch", "-D" if force else "-d", b)


# ---------------------------------------------------------------------------------------------
# build and compare

def under_path(command: str, path: Path) -> bool:
    """Whether a process command line names `path` or something under it (either slash, any case; a
    longer sibling name, <path>_2, is not under it)."""
    want = str(path).replace("/", "\\").rstrip("\\").lower()
    text = command.replace("/", "\\").lower()
    i = text.find(want)
    while i >= 0:
        nxt = text[i + len(want):i + len(want) + 1]
        if nxt == "" or not (nxt.isalnum() or nxt in "_-."):
            return True
        i = text.find(want, i + 1)
    return False


def processes_in(rows: list[tuple[int, str]], path: Path, own: set[int]) -> list[tuple[int, str]]:
    """Of (pid, command line), the processes whose command line names the worktree, the asking process
    and its ancestors (own) left out."""
    return [(pid, cmd) for pid, cmd in rows if pid not in own and cmd and under_path(cmd, path)]


def running_processes() -> tuple[list[tuple[int, str]], dict[int, int]]:
    """Every process as (pid, command line), and pid -> parent pid (Win32_Process). PowerShell is told to
    write UTF-8: in the console's code page (cp950) a Chinese character may hold a backslash byte."""
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                        "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false; "
                        "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,CommandLine"
                        " | ConvertTo-Json -Compress"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"cannot list the processes: {r.stderr.strip()[-500:]}")
    data = json.loads(r.stdout)
    data = data if isinstance(data, list) else [data]
    return ([(int(d["ProcessId"]), d.get("CommandLine") or "") for d in data],
            {int(d["ProcessId"]): int(d.get("ParentProcessId") or 0) for d in data})


def worktree_procs(unit: str, path: Path | None) -> list[tuple[int, str]]:
    """The processes still running in the unit's worktree: a gate a rewriter started in a process of its
    own (a build, a unit test, DOSBox-X) outlives the rewriter and holds files open, so a rebase or a
    checkout there fails midway and the gate goes on building a tree that is being changed."""
    rows, parent = running_processes()
    own, pid = set(), os.getpid()
    while pid and pid not in own:
        own.add(pid)
        pid = parent.get(pid, 0)
    return processes_in(rows, (path or wt_root() / unit).resolve(), own)


def build(repo: Path) -> str:
    """Builds the checkout; returns "" or the failure."""
    r = py(repo, "tools/fd2_build/build_fd2.py")
    exe = repo / BUILD_EXE / "out" / "FD2.EXE"
    if r.returncode or not exe.is_file():
        return f"build_fd2.py exit {r.returncode}: {(r.stdout + r.stderr)[-1500:]}"
    return ""


def compare(repo: Path, old: str, new: str, tag: str) -> dict:
    """tools/code_compare/ of the checkout; raises when it cannot tell (exit 2)."""
    p = repo / "workspace" / "code_compare" / tag / "compare.json"
    p.unlink(missing_ok=True)                   # an earlier run's is not the answer to this one
    r = py(repo, "tools/code_compare/code_compare.py", "compare", old, new, "--tag", tag)
    if r.returncode == 2 or not p.is_file():
        raise RuntimeError(f"code_compare {old} {new} exit {r.returncode}: {(r.stdout + r.stderr)[-1500:]}")
    d = json.loads(p.read_text(encoding="utf-8"))
    d["_path"] = str(p)
    return d


def data_names(cmp: dict) -> set[str]:
    d = cmp["data"]
    return set(d["different"]) | set(d["only_old"]) | set(d["only_new"]) | {x for p in d["renamed"] for x in p}


def changed_files(repo: Path, a: str, b: str) -> set[str]:
    return {x for x in C.git(repo, "diff", "--name-only", a, b).stdout.split("\n") if x}


def touched(files: set[str]) -> set[str]:
    """Headers and data object records: what the merge treats as shared vocabulary."""
    return {f for f in files if (f.startswith("src/") and f.endswith(".h"))
            or f.startswith("rebuild_info/records/data/")}


# ---------------------------------------------------------------------------------------------
# submit

def mainline_base(repo: Path, mainline: str) -> str:
    return C.git(repo, "merge-base", "HEAD", mainline).stdout.strip()


def counted(repo: Path, func: str) -> bool:
    """Whether the judge's record of the function says it is hand-written assembly or timing
    sensitive (its per-call counts must equal the original's). A function without a record is not."""
    p = repo / FUNCTION_RECORDS / f"{func}.md"
    if not p.is_file():
        return False
    text = p.read_text(encoding="utf-8")
    kinds = []
    for title in COUNTED_SECTIONS:
        m = re.search(rf"^## {title}\n- (是|否)：", text, re.M)
        if not m:
            raise SystemExit(f"{p}: section {title} has no 是／否 item")
        kinds.append(m.group(1) == "是")
    return any(kinds)


def tracked_functions(repo: Path) -> set[str]:
    """Every function some count spec of tests/timing/ tracks (the track lines of its timing block)."""
    out = set()
    for p in sorted((repo / TIMING_SPECS).glob("*.md")):
        m = re.search(r"^```timing\n(.*?)^```", p.read_text(encoding="utf-8"), re.S | re.M)
        for line in (m.group(1).splitlines() if m else []):
            f = line.split()
            if len(f) >= 2 and f[0] == "track":
                out.add(f[1])
    return out


def reviewed_functions(files: set[str]) -> set[str]:
    """The functions whose static review record is among the changed files: what the unit rewrote."""
    out = set()
    for f in files:
        p = Path(f)
        if p.parent == REVIEW_RECORDS and p.suffix == ".md" and FUNC.fullmatch(p.stem):
            out.add(p.stem)
    return out


def computation(repo: Path, func: str) -> bool:
    """Whether the judge's record of the function says it is a computation function. A function without
    a record is not."""
    p = repo / FUNCTION_RECORDS / f"{func}.md"
    if not p.is_file():
        return False
    m = re.search(rf"^## {COMPUTE_SECTION}\n- (是|否)：", p.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit(f"{p}: section {COMPUTE_SECTION} has no 是／否 item")
    return m.group(1) == "是"


def has_emulation_spec(repo: Path, func: str) -> bool:
    return (repo / C.EMULATION_RECORDS / f"{func}.md").is_file()


def parse_layer2_pending(repo: Path, unit: str, args: list[str]) -> list[dict]:
    """--layer2-pending FUNC=CALLEE -> rows {func, stub}. Refused: FUNC is no computation function, is the
    unit's own name (a unit writes the spec of what it rewrites), or has its spec already (then layer 2
    runs now)."""
    rows = []
    for s in args:
        func, _, stub = s.partition("=")
        if not FUNC.fullmatch(func) or not FUNC.fullmatch(stub):
            raise SystemExit(f"--layer2-pending FUNC=CALLEE (a callee its emulation has to stub): {s!r}")
        if func == unit:
            raise SystemExit(f"--layer2-pending {func}: the unit's own function; its unit writes "
                             f"{C.EMULATION_RECORDS}/{func}.md and runs layer 2")
        if not computation(repo, func):
            raise SystemExit(f"--layer2-pending {func}: not a computation function by {FUNCTION_RECORDS.as_posix()}/")
        if has_emulation_spec(repo, func):
            raise SystemExit(f"--layer2-pending {func}: {C.EMULATION_RECORDS}/{func}.md exists: run layer 2 with it")
        rows.append({"func": func, "stub": stub})
    if len({r["func"] for r in rows}) != len(rows):
        raise SystemExit("--layer2-pending names a function twice")
    return rows


def layer2_gaps(repo: Path, affected: set[str], pending: set[str], nocaller: set[str]) -> tuple[list[str], list[str]]:
    """(affected computation functions with neither a spec, a deferral nor `nocaller`; deferred functions
    the comparison does not show affected)."""
    owed = sorted(f for f in affected if f not in pending and f not in nocaller
                  and computation(repo, f) and not has_emulation_spec(repo, f))
    return owed, sorted(pending - affected)


def count_gaps(repo: Path, funcs: set[str], static: set[str]) -> list[str]:
    """Of funcs, the hand-written assembly and timing sensitive ones no count spec tracks and the
    submission does not list as static review only. The fast path asks for no run-time gate, so
    without this such a function could merge with its counts never compared to the original's."""
    tracked = tracked_functions(repo)
    return sorted(f for f in funcs if f not in tracked and f not in static and counted(repo, f))


def english_pending(repo: Path, funcs: set[str]) -> list[str]:
    """The pending segments of the English check (tools/english_check/) in src/ for these functions: text
    that is neither English nor a spelling of assets/proper_nouns.md. Run before the build, so that it is
    not first found by the Ghidra queue after the merge. A function the main checkout renamed since this
    checkout's commit is left to that queue (Ghidra knows it by its new name only). Raises SystemExit
    when the check itself cannot run."""
    import csv
    import rename_log
    renamed = {old for old, _ in rename_log.behind(repo)}
    names = sorted(funcs - renamed)
    if not names:
        return []
    out = repo / "workspace" / "rewrite_run" / "english"
    r = py(repo, "tools/english_check/english_check.py", "--only", ",".join(names), "--out", str(out))
    p = out / "pending.tsv"
    if r.returncode not in (0, 1) or not p.is_file():
        raise SystemExit(f"english_check.py --only failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    with p.open(encoding="utf-8", newline="") as f:
        return [f"{row['where']} line {row['line']}: {row['segment']}"
                for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if row["side"] == "src"]


def signature_problems(repo: Path, funcs: set[str]) -> list[str]:
    """What src/ alone shows wrong about the declarations of these functions (tools/ghidra_align/
    --src-only): a prototype whose types or enum comments are not the definition's, an enum comment on an
    integer of another width than the rest of src/ annotates that enum on, no header of its own (or more
    than one) to be its plate. The Ghidra queue cannot align
    such a function (a Ghidra enum has one size), so it is refused here, before the build. Raises
    SystemExit when the check itself cannot run."""
    names = sorted(funcs)
    if not names:
        return []
    r = py(repo, "tools/ghidra_align/ghidra_align.py", "--src-only", "--only", ",".join(names))
    lines = r.stdout.splitlines()
    if r.returncode not in (0, 1) or not lines or not lines[-1].startswith("src-only differences:"):
        raise SystemExit(f"ghidra_align.py --src-only failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    return lines[:-1]


def submit(unit: str, repo: Path, mainline: str, behavior_fix: bool, static_only: list[str],
           gates_rerun: bool = False, layer2_pending: list[str] | None = None) -> dict:
    """gates_rerun: the rewriter states that the gates the last merge asked for (RETURNED) ran on
    this HEAD; required while that file is there, recorded in the submission.
    layer2_pending: FUNC=CALLEE of every computation function of another unit whose layer 2 is deferred."""
    if tracked_changes_outside_workspace(repo):
        raise SystemExit("commit everything before submitting:\n" + "\n".join(tracked_changes_outside_workspace(repo)))
    returned = repo / RETURNED
    if returned.is_file() and not gates_rerun:
        raise SystemExit(f"the merge queue sent this unit back ({returned}): do what it asks, then submit with "
                         f"--gates-rerun")
    rows = []
    for s in static_only:
        func, _, why = s.partition("=")
        if why not in REASONS or not FUNC.fullmatch(func):
            raise SystemExit(f"--static-only FUNC=case|nocaller: {s!r}")
        rows.append({"func": func, "reason": REASONS[why]})
    deferred = parse_layer2_pending(repo, unit, layer2_pending or [])
    head = C.git(repo, "rev-parse", "HEAD").stdout.strip()
    base = mainline_base(repo, mainline)
    if head == base:
        raise SystemExit(f"nothing to submit: HEAD is the {mainline} commit it is on")
    own = changed_files(repo, base, head) & {BASELINE_HASH.as_posix(), BASELINE_EQ.as_posix()}
    if own:
        raise SystemExit(f"the unit changes the baseline ({', '.join(sorted(own))}): the merge queue writes it, "
                         f"a worktree does not (rebuild_info/verification.md); take those changes out")
    static = {r["func"] for r in rows}
    files = changed_files(repo, base, head)

    def refuse_count_gaps(funcs: set[str]) -> None:
        gaps = count_gaps(repo, funcs, static)
        if gaps:
            raise SystemExit("hand-written assembly or timing sensitive, and no count spec of tests/timing/ tracks "
                             "it (rebuild_info/verification.md, the timing gate holds on the fast path too): "
                             + ", ".join(gaps) + "; write the spec and count it against the original, or list "
                             "the function with --static-only")

    # only what the unit rewrote: a function of another unit that is merely affected (its data moved, or its
    # code changed with a callee's prototype) has no count equal to the original's until its own unit is done
    refuse_count_gaps(reviewed_functions(files))        # before the build
    # layer 2 holds on the fast path too: a computation function the unit rewrote has its spec (and so ran
    # layer 2), whatever the comparison will say; the affected ones are checked after the comparison
    nocaller = {r["func"] for r in rows if r["reason"] == REASONS["nocaller"]}
    owed, _ = layer2_gaps(repo, reviewed_functions(files), {r["func"] for r in deferred}, nocaller)
    if owed:
        raise SystemExit("computation functions the unit reviewed without a layer 2 spec (rebuild_info/"
                         f"verification.md, layer 2 holds on the fast path too): {', '.join(owed)}; write "
                         f"{C.EMULATION_RECORDS}/<function>.md and run tools/emu/emu.py with it (a function the "
                         "original never reaches: --static-only <function>=nocaller)")
    with C.timed(unit, "submit-english"):
        pending = english_pending(repo, reviewed_functions(files))
    if pending:
        raise SystemExit("src/ text of the unit's functions that is not English (tools/english_check/; a proper "
                         "noun is spelled as assets/proper_nouns.md has it):\n" + "\n".join(pending))
    with C.timed(unit, "submit-signatures"):
        wrong = signature_problems(repo, reviewed_functions(files))
    if wrong:
        raise SystemExit("declarations and headers of the unit's functions that the Ghidra queue cannot align "
                         "(rebuild_info/src_conventions.md: an enum is annotated on one width only, prototype "
                         "and definition have the same types and enum comments; every function has exactly one "
                         "header of its own, a comment that begins with its name, which becomes its plate):\n"
                         + "\n".join(wrong))
    with C.timed(unit, "submit-build"):
        err = build(repo)
    if err:
        raise SystemExit(err)
    with C.timed(unit, "submit-compare"):
        cmp = compare(repo, base, str(BUILD_EXE), "submit")
    owed, idle = layer2_gaps(repo, set(code_compare.affected_functions(cmp)), {r["func"] for r in deferred}, nocaller)
    if owed:
        raise SystemExit("affected computation functions without a layer 2 spec (rebuild_info/verification.md, "
                         f"gate 2 item 4): {', '.join(owed)}; write {C.EMULATION_RECORDS}/<function>.md and run "
                         "tools/emu/emu.py with it, or, for a function of another unit whose emulation needs stubs, "
                         "defer it with --layer2-pending <function>=<callee to stub>")
    if idle:
        raise SystemExit(f"--layer2-pending names functions this build does not affect: {', '.join(idle)}")
    sub = {"unit": unit, "head": head, "base": base, "mainline": mainline, "behavior_fix": behavior_fix,
           "compare": cmp, "affected": sorted(code_compare.affected_functions(cmp)),
           "exe_sha256": sha256(repo / BUILD_EXE / "out" / "FD2.EXE"),
           "headers": sorted(touched(files)), "static_only": rows, "layer2_pending": deferred,
           "gates_rerun": json.loads(returned.read_text(encoding="utf-8")) if returned.is_file() else None}
    p = repo / SUBMISSION
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(sub, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    returned.unlink(missing_ok=True)
    return sub


def tracked_changes_outside_workspace(repo: Path) -> list[str]:
    return [ln for ln in tracked_changes(repo) if not ln[3:].startswith("workspace/")]


# ---------------------------------------------------------------------------------------------
# merge

def rebase_onto(wt: Path, target: str) -> list[str] | None:
    """Rebases the worktree's branch onto `target`: None when done; the note of a conflict when the rebase
    stopped on files both sides changed (aborted, the branch is as it was). A rebase that fails any other
    way (git could not write: a full disk, a locked file) is no conflict: the state it left is dropped and
    the merge ends with the error, so nothing goes back to the rewriter as his to resolve."""
    r = C.git(wt, "rebase", target, check=False)
    if r.returncode == 0:
        return None
    unmerged = C.git(wt, "diff", "--name-only", "--diff-filter=U", check=False).stdout.split()
    if C.git(wt, "rebase", "--abort", check=False).returncode:
        C.git(wt, "rebase", "--quit", check=False)          # a state too broken to abort: drop it
    note = r.stdout[-800:] + r.stderr[-800:]
    if not unmerged:
        raise SystemExit(f"git rebase {target[:10]} failed and no file is in conflict (not a conflict of the "
                         f"unit's changes; the branch is left as it was):\n{note}")
    return [note]


def rebase_build_compare(unit: str, sub: dict, wt: Path, base0: str, tip: str) -> tuple[str, list[str]] | None:
    """The branch onto `tip`, built and compared: None when it may merge, else what goes back to the rewriter
    (conflict, build, or full_path / rerun with returned.json written)."""
    with C.timed(unit, "merge-rebase"):
        note = rebase_onto(wt, tip)
        if note:
            return "conflict", note
    with C.timed(unit, "merge-build"):
        err = build(wt)
    if err:
        return "build", [err]
    with C.timed(unit, "merge-compare"):
        try:
            cmp_new = compare(wt, tip, str(BUILD_EXE), "merge")
            cmp_main = compare(wt, base0, tip, "merge_mainline")
        except RuntimeError as e:
            return "build", [str(e)]
    new_head = C.git(wt, "rev-parse", "HEAD").stdout.strip()
    mine = set(sub["affected"])
    extra = sorted(set(code_compare.affected_functions(cmp_new)) - mine)
    shared_f = sorted(mine & set(code_compare.affected_functions(cmp_main)))
    shared_d = sorted(data_names(sub["compare"]) & data_names(cmp_main))
    shared_h = sorted(set(sub["headers"]) & touched(changed_files(wt, base0, tip)))
    back = []
    if extra:
        back.append(f"functions newly affected after the rebase take the full path: {', '.join(extra)}")
    if shared_f or shared_d or shared_h:
        back.append(f"the mainline changed with the unit: functions {shared_f}, data sections {shared_d}, "
                    f"headers and data object records {shared_h}: rerun gates 3-6 of the full path")
    if not back:
        return None
    # both obligations go back together; submit refuses until the rewriter says they ran
    outcome = "full_path" if extra else "rerun"
    ret = {"outcome": outcome, "head": new_head, "base": tip, "full_path": extra,
           "rerun": {"functions": shared_f, "data": shared_d, "headers": shared_h}}
    (wt / RETURNED).parent.mkdir(parents=True, exist_ok=True)
    (wt / RETURNED).write_text(json.dumps(ret, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return outcome, back + [f"on {new_head[:10]}, then submit again with --gates-rerun"]


def merge_path(sub: dict) -> str:
    """fast: the submit compare found everything identical and the unit is no behavior fix (verification.md)."""
    return "fast" if sub["compare"]["identical"] and not sub["behavior_fix"] else "full"


def merge(unit: str, mainline: str, main_dir: Path, wt: Path) -> tuple[str, list[str]]:
    with C.locked(unit, "merge-lock", main_dir / "workspace" / "rewrite_run" / "merge.lock"):
        return merge_locked(unit, mainline, main_dir, wt)


def merge_locked(unit: str, mainline: str, main_dir: Path, wt: Path) -> tuple[str, list[str]]:
    attribution = C.attribution()          # refused here, before anything moves, when the run has not set it
    p = wt / SUBMISSION
    if not p.is_file():
        raise SystemExit(f"no submission in {wt}: run merge_queue.py submit there")
    sub = json.loads(p.read_text(encoding="utf-8"))
    head = C.git(wt, "rev-parse", "HEAD").stdout.strip()
    if C.git(main_dir, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != mainline:
        raise SystemExit(f"{main_dir} is not on {mainline}")
    if unit in C.done_units(main_dir, C.MERGE_TRAILER, mainline):
        # an earlier run may have stopped at the mainline build: make sure the cache has it
        store_mainline(unit, main_dir, mainline)
        return "merged", ["already merged"]
    tip = C.git(main_dir, "rev-parse", mainline).stdout.strip()
    # an earlier merge fast-forwarded the mainline to the worktree's HEAD (rebased or not) and
    # stopped before the list commit; submit refuses a HEAD that is its base, so this is not a
    # branch without commits
    resumed =sub["unit"] == unit and C.git(main_dir, "merge-base", "--is-ancestor", head, tip,
                                            check=False).returncode == 0
    if not resumed and (sub["unit"] != unit or sub["head"] != head):
        raise SystemExit(f"the submission is not the worktree's HEAD ({sub['head'][:10]} vs {head[:10]}): submit again")
    if tracked_changes_outside_workspace(wt):
        raise SystemExit("the worktree has uncommitted changes")
    base0 = sub["base"]
    notes: list[str] = []
    rebuilt = False                     # this merge built the rebased branch (else the submit build stands)
    if resumed:
        notes.append(f"{head[:10]} is already on {mainline}: writing the lists and the commit only")
    else:
        on = base0                      # the mainline commit the branch is on
        while True:
            if on != tip:
                back = rebase_build_compare(unit, sub, wt, base0, tip)
                if back:
                    return back
                rebuilt, on = True, tip
                head = C.git(wt, "rev-parse", "HEAD").stdout.strip()
                notes.append(f"rebased on {tip[:10]}: no overlap with the mainline changes")
            # The Ghidra queue commits on the mainline while this merge rebuilds: the fast-forward and the
            # look at the mainline happen under the commit lock it takes too. Its commits carry nothing the
            # build reads, so the branch moves over them without building again; anything else goes round.
            with C.locked(unit, "merge-ff-lock", main_dir / "workspace" / "rewrite_run" / "commit.lock"):
                now = C.git(main_dir, "rev-parse", mainline).stdout.strip()
                if now != tip:
                    moved = changed_files(main_dir, tip, now)
                    if not all(C.is_align_path(f) for f in moved):
                        notes.append(f"{mainline} moved to {now[:10]} during the merge: rebasing and building again")
                        tip = now
                        continue
                    with C.timed(unit, "merge-rebase-align"):
                        note = rebase_onto(wt, now)
                        if note:
                            return "conflict", note
                    head = C.git(wt, "rev-parse", "HEAD").stdout.strip()
                    notes.append(f"moved over the Ghidra queue's {now[:10]} (no build input changed)")
                    tip = on = now
                with C.timed(unit, "merge-ff"):
                    r = C.git(main_dir, "merge", "--ff-only", head, check=False)
                    if r.returncode:
                        raise SystemExit(f"fast-forward of {mainline} failed: {r.stderr.strip()}")
            break
    with C.timed(unit, "merge-lists"):
        written = write_lists(unit, sub, main_dir, wt)
    with C.timed(unit, "merge-baseline"):
        # the worktree's build is of `head` unless something rebuilt it since: the submit build
        # (no rebuild here) is checked against the submission, a resumed merge builds again
        exe = wt / BUILD_EXE / "out" / "FD2.EXE"
        if resumed or (not rebuilt and (not exe.is_file() or sha256(exe) != sub["exe_sha256"])):
            err = build(wt)
            if err:
                raise SystemExit(f"fast-forwarded, but the build for the baseline failed (merge the unit again "
                                 f"to retry): {err}")
        write_baseline(unit, main_dir, exe)
        # what this commit carries, also when an earlier run wrote it and stopped before the commit
        if C.git(main_dir, "diff", "--quiet", "HEAD", "--", BASELINE_HASH.as_posix(), BASELINE_EQ.as_posix(),
                 check=False).returncode:
            written.append("baseline")
    msg = (f"tests, rebuild_info/records/review, tools/src_refine/data: 第 3 階段合併 {unit}"
           f"（{'行為修正' if sub['behavior_fix'] else '改寫'}；"
           f"{'、'.join(written) or '名單與 baseline 沒有變動'}）\n\n{C.MERGE_TRAILER}: {unit}\n"
           f"{C.BASE_TRAILER}: {sub['base']}\n{C.PATH_TRAILER}: {merge_path(sub)}\n{attribution}")
    # a pathspec git does not know (the list file before any function went into it) is an error
    paths = [x for x in ("tests/wgd/blocks", "tests/play/functions", STATIC_ONLY.as_posix(), C.LAYER2_PENDING,
                         BASELINE_HASH.as_posix(), BASELINE_EQ.as_posix())
             if (main_dir / x).exists() or C.git(main_dir, "ls-files", "--", x).stdout.strip()]
    with C.locked(unit, "merge-commit-lock", main_dir / "workspace" / "rewrite_run" / "commit.lock"), \
            C.timed(unit, "merge-commit"):
        C.commit_paths(main_dir, msg, paths)
    store_mainline(unit, main_dir, mainline)
    return "merged", notes + written


def baseline_text(old: str, new: str, unit: str) -> str:
    """baseline_hash.txt with the hash `new` on the first line: the notes below it stay, but for
    the merge queue's own note (after the second line), which names the last merge only."""
    lines = old.replace("\r\n", "\n").split("\n")
    rest = [ln for ln in lines[1:] if not ln.startswith(BASELINE_NOTE)]
    note = (f"{BASELINE_NOTE}主線合併 {unit} 之後的正式建置；改了哪些函式與資料見帶有 "
            f"`{C.MERGE_TRAILER}: {unit}` 的 commit 與它送件的機器碼比對。")
    return "\n".join([new] + rest[:1] + [note] + rest[1:])


def write_baseline(unit: str, main_dir: Path, exe: Path) -> bool:
    """The mainline's baseline (tools/src_refine/data/) becomes the merged build: its sha256 on
    the first line of baseline_hash.txt and eqcheck.py --gen's baseline_eq.json, so that
    hash_check.py and eqcheck.py in a worktree compare with the build of the mainline commit it
    is on. False when the build is the baseline already (nothing written)."""
    p = main_dir / BASELINE_HASH
    new = sha256(exe)
    old = p.read_text(encoding="utf-8")
    if old.split("\n")[0].strip() == new:
        return False
    # the profile first: a hash on disk then always has its profile beside it, also when the
    # merge stops in between and is run again (which sees the hash as written and skips)
    r = py(main_dir, "tools/src_refine/eqcheck.py", "--gen", str(exe))
    if r.returncode:
        raise SystemExit(f"fast-forwarded, but eqcheck.py --gen failed (merge the unit again to retry): "
                         f"{(r.stdout + r.stderr)[-1500:]}")
    p.write_text(baseline_text(old, new, unit), encoding="utf-8", newline="\n")
    return True


def store_mainline(unit: str, main_dir: Path, mainline: str) -> None:
    """The mainline build into the shared cache, old ones pruned; a failure stops the merge queue
    (the next unit's comparison needs this build), and merging the unit again retries it. The
    cached build must be the baseline the merge wrote (the build is deterministic)."""
    with C.timed(unit, "merge-mainline-build"):
        for args in (("mainline-build", "HEAD"), ("prune", "--mainline", mainline)):
            r = py(main_dir, "tools/shared_cache/shared_cache.py", *args)
            if r.returncode:
                raise SystemExit(f"merged, but shared_cache.py {' '.join(args)} failed (merge the unit again to "
                                 f"retry): {(r.stdout + r.stderr)[-1500:]}")
            if args[0] == "mainline-build":
                built = sha256(Path(r.stdout.strip().split("\n")[-1]) / "FD2.EXE")
                want = (main_dir / BASELINE_HASH).read_text(encoding="utf-8").split()[0].strip()
                if built != want:
                    raise SystemExit(f"merged, but the mainline build {built[:12]} is not the baseline {want[:12]}")


def carry_renames(renames: list[tuple[str, str]], block_results: Path, golden_results: Path,
                  static_only: list[dict]) -> list[dict]:
    """Function renames, in order, applied to a worktree's two result directories (in place) and to its
    static-review-only rows (-> the rows under today's names)."""
    static = [dict(r) for r in static_only]
    for old, new in renames:
        if block_results.is_dir():
            cases.rename_in_block_lists(old, new, block_results)
        if golden_results.is_dir():
            golden_cov.rename_in_lists(old, new, golden_results)
        for r in static:
            if r["func"] == old:
                r["func"] = new
    return static


def write_lists(unit: str, sub: dict, main_dir: Path, wt: Path) -> list[str]:
    """The worktree's results into the main checkout's lists; what was written. A function renamed on
    the mainline after the unit's base is carried over first: results the gates wrote before the
    worktree was moved onto the rename still have the old name."""
    out = []
    br = wt / BLOCK_RESULTS
    gr = wt / GOLDEN_RESULTS
    static = carry_renames(C.renames_since(main_dir, sub["base"]), br, gr, sub["static_only"])
    if br.is_dir() and any(br.glob("*.txt")):
        r = py(main_dir, "tools/wgd/cases.py", "merge-lists", str(br))
        if r.returncode:
            raise SystemExit(f"cases.py merge-lists failed: {(r.stdout + r.stderr)[-1500:]}")
        out.append("區塊涵蓋名單")
    if gr.is_dir() and any(gr.iterdir()):
        r = py(main_dir, "tools/fd2_play/golden_cov.py", "merge", str(gr))
        if r.returncode:
            raise SystemExit(f"golden_cov.py merge failed: {(r.stdout + r.stderr)[-1500:]}")
        out.append("golden 函式名單")
    if static:
        write_static_only(main_dir / STATIC_ONLY, unit, static)
        out.append("只做靜態 review 清單")
    pending = [dict(r) for r in sub.get("layer2_pending") or []]       # a submission older than the list has none
    for old, new in C.renames_since(main_dir, sub["base"]):
        for r in pending:
            for c in ("func", "stub"):
                if r[c] == old:
                    r[c] = new
    if update_layer2_pending(main_dir, unit, pending):
        out.append("待補第 2 層清單")
    return out


def update_layer2_pending(main_dir: Path, unit: str, rows: list[dict]) -> bool:
    """The list of owed layer 2 runs after a merge: the functions this unit deferred are added (one already
    listed keeps its row), and every function the mainline has an emulation spec for is taken off: its own
    unit wrote the spec and ran layer 2 with it. Whether the file changed."""
    old = C.read_layer2_pending(main_dir)
    have = {r["func"] for r in old}
    new = [r for r in old + [{**r, "unit": unit} for r in rows if r["func"] not in have]
           if not has_emulation_spec(main_dir, r["func"])]
    new.sort(key=lambda r: r["func"])
    if new == sorted(old, key=lambda r: r["func"]):
        return False
    C.write_layer2_pending(main_dir, new)
    return True


def read_static_only(p: Path) -> list[dict]:
    if not p.is_file():
        return []
    lines = [ln for ln in p.read_text(encoding="utf-8").split("\n") if ln]
    if lines[0].split("\t") != STATIC_COLS:
        raise SystemExit(f"{p}: columns must be {' '.join(STATIC_COLS)}")
    return [dict(zip(STATIC_COLS, ln.split("\t"))) for ln in lines[1:]]


def write_static_only(p: Path, unit: str, rows: list[dict]) -> None:
    """Replaces the rows of these functions (a later rewrite of a function decides again)."""
    funcs = {r["func"] for r in rows}
    keep = [r for r in read_static_only(p) if r["func"] not in funcs]
    allr = sorted(keep + [{**r, "unit": unit} for r in rows], key=lambda r: r["func"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\t".join(STATIC_COLS) + "\n" + "".join("\t".join(r[c] for c in STATIC_COLS) + "\n" for r in allr),
                 encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------------------------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worktree")
    w.add_argument("action", choices=("add", "remove", "procs"))
    w.add_argument("--unit", required=True)
    w.add_argument("--mainline", default="main")
    w.add_argument("--path", type=Path)
    w.add_argument("--force", action="store_true")
    s = sub.add_parser("submit")
    s.add_argument("--unit", required=True)
    s.add_argument("--mainline", default="main")
    s.add_argument("--behavior-fix", action="store_true")
    s.add_argument("--static-only", action="append", default=[])
    s.add_argument("--layer2-pending", action="append", default=[],
                   help="FUNC=CALLEE: a computation function of another unit, affected here, whose emulation has "
                        "to stub CALLEE; its layer 2 is left to its own unit")
    s.add_argument("--gates-rerun", action="store_true",
                   help="the gates the merge queue asked for (workspace/rewrite_run/returned.json) ran on this HEAD")
    m = sub.add_parser("merge")
    m.add_argument("--unit", required=True)
    m.add_argument("--mainline", default="main")
    m.add_argument("--main-dir", type=Path, default=REPO)
    m.add_argument("--worktree", type=Path)
    t = sub.add_parser("times")
    t.add_argument("--by", choices=("unit", "step"), default="unit")
    d = sub.add_parser("done")
    d.add_argument("--main-dir", type=Path, default=REPO)
    d.add_argument("--mainline", default="main")
    at = sub.add_parser("attribution")
    at.add_argument("action", choices=("set", "show"))
    at.add_argument("--line", action="append", default=[], help="set: one trailer line `Key: value`")
    a = ap.parse_args(argv)
    if a.cmd == "attribution":
        if a.action == "set":
            try:
                C.set_attribution(a.line)
            except ValueError as e:
                raise SystemExit(str(e))
        print(C.attribution())
        return 0
    if a.cmd == "worktree":
        if a.action == "add":
            print(worktree_add(a.unit, a.mainline, a.path))
        elif a.action == "procs":
            left = worktree_procs(a.unit, a.path)
            for pid, cmd in left:
                print(f"{pid}\t{cmd[:300]}")
            print(f"processes in the worktree {len(left)}")
            return 1 if left else 0
        else:
            worktree_remove(a.unit, a.mainline, a.force)
        return 0
    if a.cmd == "submit":
        sb = submit(a.unit, REPO, a.mainline, a.behavior_fix, a.static_only, a.gates_rerun, a.layer2_pending)
        print(f"submitted {sb['head'][:10]} on {sb['base'][:10]}: identical={sb['compare']['identical']}, "
              f"affected {len(sb['affected'])}")
        return 0
    if a.cmd == "merge":
        outcome, notes = merge(a.unit, a.mainline, a.main_dir.resolve(), (a.worktree or wt_root() / a.unit).resolve())
        for n in notes:
            print(n)
        print(f"outcome {outcome}")
        return 0 if outcome == "merged" else 1
    if a.cmd == "times":
        for k, kind, n, secs in C.summarize(C.read_times(), a.by):
            print(f"{k}\t{kind}\t{n}\t{secs}")
        return 0
    print("\n".join(C.done_units(a.main_dir, C.MERGE_TRAILER, a.mainline)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

"""One processing unit of the universe classification: its to-do list, its roll-call and its commit.

    python tools/classify_run/unit.py todo   --unit U --members F1,F2,...
    python tools/classify_run/unit.py check  --unit U --members F1,F2,...
    python tools/classify_run/unit.py commit --unit U --members F1,F2,... --n n --total N --summary TEXT [--redo]
    python tools/classify_run/unit.py done

The classification gave one unit (a function or a group, tools/worklist/) to one judge; every unit is committed
now. This tool gives the judge what the roll-call needs from the unit and nothing else; it never
writes or changes a record. tools/rewrite_run/ and tools/data_design/unit.py import commit_lock
(and UNIT_NAME, attribution) from here:

- todo: the keys of the members that are not closed facts (each needs a classification record)
  and the stack-address copies of the members (each must be cited), computed on every run by
  tools/rollcall/;
- check: the roll-call of the members' records alone (a copy of them, so the half-written records
  of other units in the working tree never take part), plus completeness of the unit: every member
  has its function-level judgment, and a classification record exactly when it has a key to judge.
  The roll-call runs with --overlap, as the roll-call of the whole records does;
- commit: check, then commit exactly the members' record files under a lock shared by every judge
  (several judges commit into one working tree), with the trailer "Classify-Unit: <unit>"; --redo
  commits a unit already committed once more after its records were reviewed (no commit when the
  review kept every record). The commit ends with the attribution lines of tools/rewrite_run/
  (merge_queue.py attribution set) and is refused without them;
- done: the units already committed (their trailers in the history of HEAD).

Each run of todo / check empties workspace/classify_run/<unit>/ and collects afresh through
tools/rollcall/ (Ghidra with FD2.LE open, Ghidra MCP on 127.0.0.1:8089); nothing is read from an
earlier run. Exit 1 when the check fails.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "rollcall"))
import rollcall  # noqa: E402

WORK = REPO / "workspace" / "classify_run"
RECORDS_REL = Path("rebuild_info") / "records"
TRAILER = "Classify-Unit"
TRAILER_LINE = re.compile(rf"^{TRAILER}: (\S+)\s*$", re.M)
UNIT_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
LOCK_WAIT = 600          # seconds a commit waits for the lock before giving up


def attribution() -> str:
    """The trailer lines that end a commit, set for the running session: one place for every tool
    (tools/rewrite_run/rewrite_common.py, which itself imports this file)."""
    sys.path.insert(0, str(REPO / "tools" / "rewrite_run"))
    import rewrite_common
    return rewrite_common.attribution()


def member_files(records: Path, func: str) -> tuple[Path, Path]:
    return records / "classify" / f"{func}.tsv", records / "functions" / f"{func}.md"


def parse_members(s: str) -> list[str]:
    ms = [m.strip() for m in s.split(",") if m.strip()]
    if not ms:
        raise SystemExit("--members is empty")
    if len(set(ms)) != len(ms):
        raise SystemExit(f"--members repeats a function: {s}")
    for m in ms:
        if not UNIT_NAME.match(m):
            raise SystemExit(f"--members has a malformed name {m!r}")
    return ms


def unit_dir(unit: str, work: Path) -> Path:
    if not UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    return work / unit


def collect(unit: str, work: Path):
    """Empties <work>/<unit>/ and collects the roll-call's facts afresh into <work>/<unit>/rollcall/.
    Returns (facts, the unit's directory)."""
    d = unit_dir(unit, work)
    shutil.rmtree(d, ignore_errors=True)
    out = d / "rollcall"
    return rollcall.load(out, *rollcall.collect_fresh(out)), d


def roll(fx, members: list[str], records: Path, d: Path):
    """Copies the members' record files (only theirs) into <d>/records/ and runs the roll-call on
    that copy, writing its outputs into <d>/rollcall/."""
    copy = d / "records"
    shutil.rmtree(copy, ignore_errors=True)
    for sub in ("classify", "functions"):
        (copy / sub).mkdir(parents=True)
    for f in members:
        for src in member_files(records, f):
            if src.is_file():
                shutil.copyfile(src, copy / src.parent.name / src.name)
    res = rollcall.rollcall(fx, copy, set(), overlap=True)
    (d / "rollcall").mkdir(parents=True, exist_ok=True)
    rollcall.write_all(res, fx, d / "rollcall")
    return res


def run_rollcall(unit: str, members: list[str], records: Path, work: Path):
    fx, d = collect(unit, work)
    return fx, roll(fx, members, records, d), d


def unit_state(fx, res, members: list[str], records: Path) -> tuple[dict, dict, list[str]]:
    """Open keys and stack-address copies of each member, and the unit-level failures."""
    funcs = set(rollcall.bodies(fx))
    open_keys = {f: [] for f in members}
    for k, key in fx.keys.items():
        if key.func in open_keys and k not in res.closed:
            open_keys[key.func].append(k)
    copies = {f: [c for c in res.copies if c["func"] == f] for f in members}
    fails = []
    for f in members:
        if f not in funcs:
            fails.append(f"{f} is not a game function")
            continue
        tsv, md = member_files(records, f)
        if not md.is_file():
            fails.append(f"{f}: no function-level judgment functions/{f}.md")
        if open_keys[f] and not tsv.is_file():
            fails.append(f"{f}: {len(open_keys[f])} keys to judge and no classification record classify/{f}.tsv")
        if not open_keys[f] and tsv.is_file():
            fails.append(f"{f}: classify/{f}.tsv exists but the function has no key to judge")
    return open_keys, copies, fails


def pending_counts(res, members: list[str]) -> dict[str, int]:
    n = {f: 0 for f in members}
    for r in res.recs.values():
        if r["_func"] in n and r["class"] in rollcall.PENDING:
            n[r["_func"]] += 1
    return n


def cmd_todo(unit: str, members: list[str], records: Path, work: Path) -> int:
    fx, res, d = run_rollcall(unit, members, records, work)
    open_keys, copies, _ = unit_state(fx, res, members, records)
    rows = [{"func": f, "key": k, "kind": fx.keys[k].kind, "instr": fx.keys[k].instr, "text": fx.keys[k].text}
            for f in members for k in open_keys[f]]
    rollcall.write_tsv(rows, ("func", "key", "kind", "instr", "text"), d / "todo.tsv")
    crow = [{"func": c["func"], "instr": c["instr"], "regs": c["regs"], "text": c["text"]}
            for f in members for c in copies[f]]
    rollcall.write_tsv(crow, ("func", "instr", "regs", "text"), d / "copies.tsv")
    for f in members:
        print(f"{f}: keys to judge {len(open_keys[f])}, stack-address copies to cite {len(copies[f])}")
    print(f"wrote {d / 'todo.tsv'}, {d / 'copies.tsv'}")
    return 0


def cmd_check(unit: str, members: list[str], records: Path, work: Path, fx=None) -> tuple[int, dict]:
    """fx: facts already collected into <work>/<unit>/rollcall/ by collect() (tests); None collects afresh."""
    if fx is None:
        fx, res, d = run_rollcall(unit, members, records, work)
    else:
        d = unit_dir(unit, work)
        res = roll(fx, members, records, d)
    _, _, fails = unit_state(fx, res, members, records)
    fails = res.fails + fails
    pend = pending_counts(res, members)
    nrec = {f: sum(1 for r in res.recs.values() if r["_func"] == f) for f in members}
    for f in members:
        print(f"{f}: records {nrec[f]}, pending {pend[f]}")
    for x in fails:
        print(f"FAIL {x}")
    print(f"unit {unit}: {len(members)} members, failures {len(fails)} (roll-call report {d / 'rollcall' / 'report.txt'})")
    return (1 if fails else 0), {"records": sum(nrec.values()), "pending": sum(pend.values())}


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=check)


@contextlib.contextmanager
def commit_lock(path: Path, wait: float = LOCK_WAIT):
    """An OS lock on one byte of the lock file: released when the holder exits, even when it dies,
    so a dead judge never leaves a stale lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_CREAT)
    try:
        if os.name == "nt":
            import msvcrt
            deadline = time.monotonic() + wait
            while True:
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise SystemExit(f"commit lock {path} still held after {wait} s")
                    time.sleep(0.2)
            try:
                yield
            finally:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.lockf(fd, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.lockf(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def cmd_commit(unit: str, members: list[str], n: int, total: int, summary: str, repo: Path, work: Path,
               fx=None, redo: bool = False) -> int:
    """redo: the unit is already committed and its records were reviewed against the class
    definitions; commit them again (a review that keeps every record makes no commit)."""
    records = repo / RECORDS_REL
    if not summary.strip() or "\n" in summary:
        raise SystemExit("--summary must be one non-empty line")
    if not (1 <= n <= total):
        raise SystemExit(f"--n {n} outside 1..{total}")
    if unit not in members:
        raise SystemExit(f"the unit {unit} is not one of its members")
    trailer = attribution()                          # refused before the slow check when not set
    rc, counts = cmd_check(unit, members, records, work, fx)
    if rc:
        print("not committed: the check failed")
        return 1
    paths = [p.relative_to(repo).as_posix() for f in members for p in member_files(records, f) if p.is_file()]
    msg = (f"rebuild_info/records: 第 1 階段全集逐筆歸類 {n}/{total}{'（依類別定義重看）' if redo else ''}——{unit}"
           f"（{len(members)} 個函式、{counts['records']} 筆紀錄、待決 {counts['pending']} 筆）：{summary.strip()}\n\n"
           f"{TRAILER}: {unit}\n{trailer}\n")
    with commit_lock(work / "commit.lock"):
        if redo and unit not in committed_units(repo):
            print(f"{unit} is not committed yet: --redo is only for a committed unit")
            return 1
        if not redo and unit in committed_units(repo):
            print(f"{unit} is already committed")
            return 1
        git(repo, "add", "--", *paths)
        if redo and not git(repo, "status", "--porcelain", "--", *paths).stdout.strip():
            head = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            print(f"unchanged: the review of {unit} kept every record, nothing to commit (HEAD {head})")
            return 0
        r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-F", "-", "--", *paths], input=msg,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout + r.stderr)
            return 1
        head = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
        changed = git(repo, "show", "--name-only", "--format=", "HEAD").stdout.split()
        left = git(repo, "status", "--porcelain", "--", *paths).stdout.strip()
    if left:
        print(f"committed {head} but these paths still differ from HEAD:\n{left}")
        return 1
    print(f"committed {head}: {unit} {n}/{total}, {len(changed)} changed files: {' '.join(changed)}")
    return 0


def committed_units(repo: Path) -> list[str]:
    if git(repo, "rev-parse", "--verify", "-q", "HEAD", check=False).returncode:
        return []                                   # no commit yet
    log = git(repo, "log", "--format=%B%x00", "HEAD").stdout
    seen, out = set(), []
    for body in log.split("\x00"):
        for u in TRAILER_LINE.findall(body):
            if u not in seen:
                seen.add(u)
                out.append(u)
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("todo", "check", "commit", "done"))
    ap.add_argument("--unit")
    ap.add_argument("--members")
    ap.add_argument("--n", type=int)
    ap.add_argument("--total", type=int)
    ap.add_argument("--summary", default="")
    ap.add_argument("--redo", action="store_true", help="commit a reviewed unit that is already committed")
    ap.add_argument("--repo", type=Path, default=REPO, help="repository holding rebuild_info/records/ (tests)")
    ap.add_argument("--work", type=Path, default=WORK, help="working directory inside workspace/ (tests)")
    a = ap.parse_args(argv)
    repo, work = a.repo.resolve(), a.work.resolve()
    if REPO / "workspace" not in work.parents:
        raise SystemExit(f"--work must be inside {REPO / 'workspace'}: {work}")
    if a.cmd == "done":
        for u in committed_units(repo):
            print(u)
        return 0
    if not a.unit or not a.members:
        ap.error(f"{a.cmd} needs --unit and --members")
    members = parse_members(a.members)
    records = repo / RECORDS_REL
    if a.cmd == "todo":
        return cmd_todo(a.unit, members, records, work)
    if a.cmd == "check":
        return cmd_check(a.unit, members, records, work)[0]
    if a.n is None or a.total is None:
        ap.error("commit needs --n and --total")
    return cmd_commit(a.unit, members, a.n, a.total, a.summary, repo, work, redo=a.redo)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

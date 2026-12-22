"""Problems of the stage-3 run: what agents report, the ledger, and looking at finished units again.

    python tools/rewrite_run/problems.py report   --unit U --role R --scope unit|process|kb --text T
    python tools/rewrite_run/problems.py reports
    python tools/rewrite_run/problems.py kb
    python tools/rewrite_run/problems.py add      --text T [--found U]
    python tools/rewrite_run/problems.py fix      --n N --commit C
    python tools/rewrite_run/problems.py affected --fix C
    python tools/rewrite_run/problems.py revisit  --n N --units U1,U2
    python tools/rewrite_run/problems.py verified --unit U --note T
    python tools/rewrite_run/problems.py check

report: any agent, from any worktree: a problem of the process, a tool, a work package, a gate document or an
earlier record (not the unit's own work) goes to reports.tsv in the shared cache (`time unit role scope text`;
FD2_REWRITE_REPORTS overrides the place, for tests). scope `process` = it may hold for other units too.
scope `kb` = a statement of the knowledge base (chapters/, resource_info/, program_info/, assets/, the tools
that generate them) that is stale or contradicts the asm: no problem of the process, because the knowledge
base stage checks every sentence; it is only handed on. reports prints them. Nothing here decides what a
report means.

kb: in the main checkout, copies the reports of scope kb that are not yet there into
.scratch/src-ghidra-refine-run/phase3_kb_followups.tsv (`n time unit role text`), commits it and prints how
many were new. The knowledge base stage reads that list; it does not keep stage 3 open.

The ledger is .scratch/src-ghidra-refine-run/phase3_problems.tsv (`n status found fix revisit text`; status
open or fixed; fix the commit that fixed it; revisit the units to look at again). Whoever settles a report
writes it there: add (prints the number), fix. The commands below run in the main checkout on the mainline and
commit the ledger under the queues' commit lock.

affected: the facts to choose the units from: every merged unit with the mainline commit its gates ran on
(Rewrite-Base) and its path (Rewrite-Path), and whether that commit already contained the fix. Which of
them to look at again is a judgment; this only lists.

revisit: adds the units to the problem's row and commits with a `Revisit-Unit` trailer per unit and
`Revisit-Problem: N`. From that commit on the unit is neither merged nor aligned for plan.py, the merge
queue and the Ghidra queue (rewrite_common.unit_states) until it is merged from a worktree on that
commit and aligned again, or `verified` (looked at again in a worktree, nothing to change: commits a
`Revisit-Verified` trailer and the note in phase3_revisit_verified.tsv). The names have to be units of the
last plan.py run; a member is refused with the unit it is in, because nobody would be dispatched for it.

check: exit 1 while a problem is open, a unit is still to be looked at again, or a computation function is
still on the list of owed layer 2 runs (rewrite_common.LAYER2_PENDING): the close of stage 3.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402

LEDGER = Path(".scratch/src-ghidra-refine-run/phase3_problems.tsv")
VERIFIED = Path(".scratch/src-ghidra-refine-run/phase3_revisit_verified.tsv")
LEDGER_COLS = ["n", "status", "found", "fix", "revisit", "text"]
VERIFIED_COLS = ["n", "unit", "note"]
KB = Path(".scratch/src-ghidra-refine-run/phase3_kb_followups.tsv")
KB_COLS = ["n", "time", "unit", "role", "text"]
REPORT_COLS = ["time", "unit", "role", "scope", "text"]
SCOPES = ("unit", "process", "kb")
PROBLEM_TRAILER = C.PROBLEM_TRAILER
UNIT = re.compile(r"\w+")
PLAN = C.WORKSPACE / "rewrite_run" / "plan" / "units.wf.js"


def one_line(text: str) -> str:
    text = " ".join(text.split())
    if not text:
        raise SystemExit("empty text")
    return text


# ---------------------------------------------------------------------------------------------
# reports (shared cache, every worktree)

def report_log() -> Path:
    override = os.environ.get("FD2_REWRITE_REPORTS")
    return Path(override) if override else C.shared_cache.cache_root() / "rewrite_run" / "reports.tsv"


def report(unit: str, role: str, scope: str, text: str) -> None:
    if scope not in SCOPES:
        raise SystemExit(f"--scope must be one of {SCOPES}")
    if not UNIT.fullmatch(unit) or not UNIT.fullmatch(role):
        raise SystemExit("--unit and --role are single words")
    p = report_log()
    with C.lock(p.with_suffix(".lock"), 600):
        new = not p.is_file()
        with p.open("a", encoding="utf-8", newline="\n") as f:
            if new:
                f.write("\t".join(REPORT_COLS) + "\n")
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{unit}\t{role}\t{scope}\t{one_line(text)}\n")


def read_reports(path: Path | None = None) -> list[dict]:
    p = path or report_log()
    return read_tsv(p, REPORT_COLS) if p.is_file() else []


# ---------------------------------------------------------------------------------------------
# ledger

def read_tsv(p: Path, cols: list[str]) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    if rows and list(rows[0]) != cols or (not rows and p.read_text(encoding="utf-8").strip() != "\t".join(cols)):
        raise SystemExit(f"{p}: columns must be {' '.join(cols)}")
    return rows


def write_tsv(p: Path, cols: list[str], rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n" + "".join("\t".join(r[c] for c in cols) + "\n" for r in rows))


def read_ledger(repo: Path = REPO) -> list[dict]:
    p = repo / LEDGER
    return read_tsv(p, LEDGER_COLS) if p.is_file() else []


def row_of(rows: list[dict], n: str) -> dict:
    hit = [r for r in rows if r["n"] == n]
    if len(hit) != 1:
        raise SystemExit(f"no problem {n} in the ledger")
    return hit[0]


def commit(repo: Path, msg: str, trailers: list[str]) -> str:
    attribution = C.attribution()
    with C.lock(repo / "workspace" / "rewrite_run" / "commit.lock"):
        C.commit_paths(repo, msg + "\n\n" + "\n".join(trailers + [attribution]),
                       [x.as_posix() for x in (LEDGER, VERIFIED, KB) if (repo / x).is_file()])
    return C.git(repo, "rev-parse", "HEAD").stdout.strip()


def add(repo: Path, text: str, found: str) -> str:
    C.attribution()                       # refused before the ledger is written when the run has not set it
    rows = read_ledger(repo)
    n = str(max((int(r["n"]) for r in rows), default=0) + 1)
    rows.append({"n": n, "status": "open", "found": found or "-", "fix": "", "revisit": "", "text": one_line(text)})
    write_tsv(repo / LEDGER, LEDGER_COLS, rows)
    commit(repo, f".scratch: 第 3 階段問題帳本第 {n} 則", [])
    return n


def fix(repo: Path, n: str, fix_commit: str) -> None:
    C.attribution()
    rows = read_ledger(repo)
    r = row_of(rows, n)
    r["status"], r["fix"] = "fixed", C.git(repo, "rev-parse", fix_commit + "^{commit}").stdout.strip()
    write_tsv(repo / LEDGER, LEDGER_COLS, rows)
    commit(repo, f".scratch: 第 3 階段問題帳本第 {n} 則已修正（{r['fix'][:10]}）", [])


def merges(repo: Path, ref: str = "HEAD") -> list[dict]:
    """The newest merge commit of every merged unit: unit, commit, base, path ('' when the commit has none)."""
    keys = ",".join(f"key={t}" for t in (C.MERGE_TRAILER, C.BASE_TRAILER, C.PATH_TRAILER))
    r = C.git(repo, "log", ref, f"--format=%x01%H%n%(trailers:{keys},unfold)")
    out: dict[str, dict] = {}
    for block in r.stdout.split("\x01")[1:]:
        lines = block.split("\n")
        t = dict((k.strip(), v.strip()) for k, _, v in (ln.partition(":") for ln in lines[1:]) if v.strip())
        u = t.get(C.MERGE_TRAILER)
        if u and u not in out:
            out[u] = {"unit": u, "commit": lines[0].strip(), "base": t.get(C.BASE_TRAILER, ""),
                      "path": t.get(C.PATH_TRAILER, "")}
    return sorted(out.values(), key=lambda x: x["unit"])


def affected(repo: Path, fix_commit: str) -> list[dict]:
    """merges() with `had_fix`: yes when the unit's base contains the fix, no when it does not, unknown
    when the merge commit names no base."""
    fx = C.git(repo, "rev-parse", fix_commit + "^{commit}").stdout.strip()
    rows = merges(repo)
    for m in rows:
        if not m["base"]:
            m["had_fix"] = "unknown"
        else:
            anc = C.git(repo, "merge-base", "--is-ancestor", fx, m["base"], check=False).returncode == 0
            m["had_fix"] = "yes" if anc else "no"
    return rows


def pending(repo: Path = REPO, ref: str = "HEAD") -> dict[str, list[str]]:
    """unit -> the problems it is still to be looked at again for: the Revisit-Problem numbers of its
    Revisit-Unit commits that are not answered yet (rewrite_common.unit_states)."""
    out = {}
    for unit, st in sorted(C.unit_states(repo, ref).items()):
        ns = {n for _, problems in st["open"] for n in problems}
        if st["open"]:
            out[unit] = sorted(ns, key=int)
    return out


def check_plan_units(units: list[str], renames: list[tuple[str, str]], path: Path = PLAN) -> None:
    """Refuses names that are no unit of the plan, with the unit a member is in (members under the names
    of today)."""
    if not path.is_file():
        raise SystemExit(f"{path} is missing: run plan.py first (it says what the units are)")
    text = path.read_text(encoding="utf-8")
    plan = json.loads(text[text.index("\nreturn ") + len("\nreturn "):])["units"]
    names = {u["unit"] for u in plan}
    owner = {}
    for u in plan:
        for m in u["members"]:
            owner[m] = owner[C.renamed(m, renames)] = u["unit"]
    bad = [f"{u} (a member of {owner[u]})" if u in owner else u for u in units if u not in names]
    if bad:
        raise SystemExit("not a unit: " + ", ".join(bad))


def revisit(repo: Path, n: str, units: list[str]) -> str:
    if not units or any(not UNIT.fullmatch(u) for u in units) or len(set(units)) != len(units):
        raise SystemExit(f"bad unit list: {units}")
    C.attribution()
    rows = read_ledger(repo)
    r = row_of(rows, n)
    have = [u for u in r["revisit"].split(",") if u]
    r["revisit"] = ",".join(have + [u for u in units if u not in have])
    write_tsv(repo / LEDGER, LEDGER_COLS, rows)
    return commit(repo, f".scratch: 第 3 階段問題帳本第 {n} 則，重看 {len(units)} 個單位",
                  [f"{PROBLEM_TRAILER}: {n}"] + [f"{C.REVISIT_TRAILER}: {u}" for u in units])


def verified(repo: Path, unit: str, note: str) -> str:
    C.attribution()
    ns = pending(repo).get(unit)
    if not ns:
        raise SystemExit(f"{unit} is not waiting to be looked at again")
    p = repo / VERIFIED
    rows = read_tsv(p, VERIFIED_COLS) if p.is_file() else []
    rows += [{"n": n, "unit": unit, "note": one_line(note)} for n in ns]
    write_tsv(p, VERIFIED_COLS, rows)
    return commit(repo, f".scratch: {unit} 依問題帳本第 {'、'.join(ns)} 則重看，不需要改動",
                  [f"{C.VERIFIED_TRAILER}: {unit}"])


def read_kb(repo: Path = REPO) -> list[dict]:
    p = repo / KB
    return read_tsv(p, KB_COLS) if p.is_file() else []


def kb(repo: Path) -> int:
    """Copies the reports of scope kb that the tracked list does not hold yet; the number copied."""
    C.attribution()
    rows = read_kb(repo)
    have = {(r["time"], r["unit"], r["role"], r["text"]) for r in rows}
    new = [r for r in read_reports() if r["scope"] == "kb" and (r["time"], r["unit"], r["role"], r["text"]) not in have]
    if not new:
        return 0
    n = max((int(r["n"]) for r in rows), default=0)
    rows += [{"n": str(n + i), "time": r["time"], "unit": r["unit"], "role": r["role"], "text": r["text"]}
             for i, r in enumerate(new, 1)]
    write_tsv(repo / KB, KB_COLS, rows)
    commit(repo, f".scratch: 第 3 階段交給知識庫翻新的發現 {len(new)} 則", [])
    return len(new)


def check(repo: Path) -> list[str]:
    out = [f"open problem {r['n']}: {r['text']}" for r in read_ledger(repo) if r["status"] != "fixed"]
    out += [f"{u} is still to be looked at again (problems {', '.join(ns)})" for u, ns in pending(repo).items()]
    return out + [f"layer 2 still owed for {r['func']} (deferred by {r['unit']}; {C.LAYER2_PENDING})"
                  for r in C.read_layer2_pending(repo)]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("report")
    p.add_argument("--unit", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--scope", required=True)
    p.add_argument("--text", required=True)
    sub.add_parser("reports")
    sub.add_parser("kb")
    p = sub.add_parser("add")
    p.add_argument("--text", required=True)
    p.add_argument("--found", default="")
    p = sub.add_parser("fix")
    p.add_argument("--n", required=True)
    p.add_argument("--commit", required=True)
    p = sub.add_parser("affected")
    p.add_argument("--fix", required=True)
    p = sub.add_parser("revisit")
    p.add_argument("--n", required=True)
    p.add_argument("--units", required=True)
    p = sub.add_parser("verified")
    p.add_argument("--unit", required=True)
    p.add_argument("--note", required=True)
    sub.add_parser("check")
    a = ap.parse_args(argv)
    if a.cmd == "report":
        report(a.unit, a.role, a.scope, a.text)
    elif a.cmd == "reports":
        for r in read_reports():
            print("\t".join(r[c] for c in REPORT_COLS))
    elif a.cmd == "kb":
        print(kb(REPO))
    elif a.cmd == "add":
        print(add(REPO, a.text, a.found))
    elif a.cmd == "fix":
        fix(REPO, a.n, a.commit)
    elif a.cmd == "affected":
        for m in affected(REPO, a.fix):
            print(f"{m['unit']}\t{m['had_fix']}\t{m['path'] or '-'}\t{m['base'][:10] or '-'}\t{m['commit'][:10]}")
    elif a.cmd == "revisit":
        units = [u for u in a.units.split(",") if u]
        check_plan_units(units, C.read_renames(REPO))
        print(revisit(REPO, a.n, units))
    elif a.cmd == "verified":
        print(verified(REPO, a.unit, a.note))
    else:
        left = check(REPO)
        print("\n".join(left) or "no open problem, no unit to look at again")
        return 1 if left else 0
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))

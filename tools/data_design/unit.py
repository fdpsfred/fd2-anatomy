"""One unit of the data-object design (stage 2): its roll-call, its Ghidra snapshot and its commit.

    python tools/data_design/unit.py expand --unit U
    python tools/data_design/unit.py check  --unit U [--stage design|final] [--also U2[,U3]]
    python tools/data_design/unit.py commit --unit U --n n --total N --summary TEXT [--redo COMMIT]
                                            [--also U2[,U3]]
    python tools/data_design/unit.py done

The workflow hands a unit (tools/data_design/plan.py) to a designer, a reviewer and then the single
applier. This tool never decides anything of a record, a header or Ghidra's analysis; it converts
the format of what a judge wrote, checks it and commits it:

- expand: rewrites the '## 紀錄對應' section of the unit's record from its decision tables
  ('## 決定' and '## 個別決定', tools/data_design/decisions.py) over the unit's candidates (plan's
  records.tsv): one row per key. A format conversion; prints what the tables leave undecided and
  exits 1 then.
- check: the data roll-call (tools/data_rollcall/) on a copy of rebuild_info/records/ whose data/
  and exceptions/ hold the committed records of HEAD plus this unit's own files (data/U.md and, when
  present, exceptions/data_U.md), so the half-written designs of other units never take part.
  Reported are the failures that name the unit's files. A record with decision tables must hold
  their expansion as its '## 紀錄對應' section, and they must cover every required candidate. Every
  released row ('-') must begin its note with its destination: '→ <unit>' (a unit of plan's
  units.tsv, not this one) or '→ new:<name>' (a unit proposed to the orchestrator).
  --stage design checks the record without
  its review and without requiring the identifiers of its src/ writings in the headers (applying the
  design adds them), while it is designed and reviewed; --stage final (the default) also requires the
  review, that every required candidate key of the unit (plan's records.tsv) is claimed or released
  in the record, that the src/ writing of every claimed record can replace the record's target
  (the transcription dry run, tools/data_design/transcribe.py), and that no item of the unit's Ghidra rows (plan's ghidra.tsv: the labels, unnamed
  addresses, unsupported references and defects in its ranges or on its keys) is still without a
  place (the data roll-call's destinations and defects, not its messages).
- commit: when the unit is already committed (a retried applier), prints its commit and commits
  nothing (exit 0). Otherwise the final check; then, under a lock shared by every agent of the
  workflow, save FD2.LE (Ghidra MCP save_program), refuse when a dry run of ghidra_apply.py
  (--hand-done) against HEAD still reports a change (an applied change lost to a concurrent
  rolled-back transaction), export the Ghidra snapshot into
  ghidra_snapshot/ (tools/ghidra_snapshot/), refuse when the snapshot holds an error bookmark, and
  commit the unit's record files, src/, tests/, ghidra_snapshot/ and tools/src_refine/data/ with
  the trailer "Data-Object: <unit>"; prints "committed <hash>".
- done: the units already committed and their commits (the trailers in the history of HEAD).

Ghidra with FD2.LE open, Ghidra MCP on 127.0.0.1:8089. The facts of a check are collected under a
lock shared by every check (one collection at a time, about a minute) and reused while Ghidra's
state (GhidraState.java: the saved file, or the open program's modification number) is unchanged;
each check copies them into workspace/data_design/<unit>/, emptied first. Exit 1 when the check fails.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import importlib.util  # noqa: E402
import data_rollcall as dr  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decisions as DEC  # noqa: E402
import transcribe  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

# tools/classify_run/unit.py (same file name as this one): its commit lock and attribution
_spec = importlib.util.spec_from_file_location("classify_run_unit", REPO / "tools" / "classify_run" / "unit.py")
classify_unit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(classify_unit)

WORK = REPO / "workspace" / "data_design"
# data roll-call failures that only say the design is not applied yet (the messages of
# tools/data_rollcall/data_rollcall.py for an identifier the headers do not have yet and for a
# disposition Ghidra has not carried out yet); --stage design leaves them out
PENDING_APPLY = (
    "not in the headers of src/",
    "is to be deleted but is still in Ghidra",
    "is to start its own item after the split but is ",
    "is to be named ",
    "are to be deleted but ",
)
PLAN = WORK / "plan"
RECORDS_REL = Path("rebuild_info") / "records"
TRAILER = "Data-Object"
TRAILER_LINE = re.compile(rf"^{TRAILER}: (\S+)\s*$", re.M)
UNIT_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
COMMIT_PATHS = ("src", "tests", "ghidra_snapshot", "tools/src_refine/data")
SNAPSHOT_SCRIPT = REPO / "tools" / "ghidra_snapshot" / "ExportGhidraSnapshot.java"
STATE_SCRIPT = Path(__file__).resolve().parent / "GhidraState.java"
STATE_LINE = re.compile(r"^state changed=(true|false) mod=(\d+) saved=(\d+) ident=(\d+-\d+)", re.M)
DIGEST_LINE = re.compile(r"^digest ([0-9a-f]{64}) refs=(\d+) equates=(\d+)", re.M)
STATE_FILE = WORK / "ghidra_state.txt"   # HEAD and the digest of Ghidra's references and equates there
COLLECT_WAIT = 3600      # seconds a check waits for another check's collection


def unit_files(records: Path, unit: str) -> list[Path]:
    return [records / "data" / f"{unit}.md", records / "exceptions" / f"data_{unit}.md"]


def git(*args: str, check: bool = True, repo: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=check)


def also_files(unit: str, also: "tuple[str, ...] | list[str]", repo: Path = REPO) -> list[Path]:
    """The working files of the committed records that the unit's apply list edits (--also): each
    named record must be another unit's record committed in HEAD (an untracked one is another
    unit's design in progress, which no apply touches)."""
    tracked = head_record_paths(repo)
    out = []
    for name in also:
        if not UNIT_NAME.match(name) or name == unit:
            raise SystemExit(f"--also {name!r}: must name another unit's record")
        files = unit_files(repo / RECORDS_REL, name)
        if files[0].relative_to(repo).as_posix() not in tracked:
            raise SystemExit(f"--also {name}: data/{name}.md is not a record committed in HEAD")
        # both files: the apply may also add, change or delete the record's exceptions file
        out.extend(files)
    return out


def head_record_paths(repo: Path = REPO) -> set[str]:
    return set(git("ls-tree", "-r", "--name-only", "HEAD", f"{RECORDS_REL.as_posix()}/", repo=repo).stdout.split())


def records_copy(unit: str, d: Path, repo: Path = REPO, also: "tuple[str, ...] | list[str]" = ()) -> Path:
    """rebuild_info/records/ as committed in HEAD, plus the working files of this unit and of the
    committed records its apply list edits (also)."""
    copy = d / "records"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(repo / RECORDS_REL, copy)
    for sub in ("data", "exceptions"):
        for p in (copy / sub).glob("*.md"):
            if p.name != "_index.md":
                p.unlink()
        listed = git("ls-tree", "--name-only", "HEAD", f"{RECORDS_REL.as_posix()}/{sub}/", repo=repo).stdout.split()
        for rel in listed:
            name = rel.rsplit("/", 1)[-1]
            if name.endswith(".md") and name != "_index.md":
                blob = git("show", f"HEAD:{rel}", repo=repo).stdout
                (copy / sub / name).write_text(blob, encoding="utf-8", newline="\n")
    for src in unit_files(repo / RECORDS_REL, unit) + also_files(unit, also, repo):
        if src.is_file():
            shutil.copyfile(src, copy / src.parent.name / src.name)
        else:
            # deleted in the working tree (an also record's exceptions file): not its HEAD version
            (copy / src.parent.name / src.name).unlink(missing_ok=True)
    return copy


def mentions(x: str, unit: str) -> bool:
    return f"data/{unit}.md" in x or f"exceptions/data_{unit}.md" in x


def ghidra_failing(res: "dr.Result", rows: list[dict]) -> list[str]:
    """The unit's Ghidra rows (plan's ghidra.tsv) that still have no place: a label, unnamed address
    or unsupported reference whose destination is none, or a defect without an exception. A row
    whose item is gone (a deleted label or reference, a fixed defect) no longer fails."""
    none = {(d["kind"], d["addr"], d["label"]) for d in res.dests if d["destination"] == "none"}
    open_defects = {d["defect"] for d in res.defects if not d["exception"]}
    out = []
    for r in rows:
        bad = r["label"] in open_defects if r["kind"] == "defect" else (r["kind"], r["addr"], r["label"]) in none
        if bad:
            out.append(f"{r['kind']} {r['label']}" + (f" at {r['addr']}" if r["addr"] else ""))
    return out


def new_open_items(res: "dr.Result", plan: Path) -> list[str]:
    """The items without a place (a label, unnamed address or reference whose destination is none, a
    defect without an exception) that plan.py's open_items.tsv does not list: a label renamed to a
    name no record or src/ has, a reference added, a defect made. Units committed since the plan
    gave their own items a place, so what is left is the current apply's."""
    p = plan / "open_items.tsv"
    if not p.is_file():
        raise SystemExit(f"{p} is missing: run tools/data_design/plan.py")
    base = {(r["kind"], r["addr"], r["label"]) for r in dr.rollcall.universe.read_tsv(p)}
    now = [(d["kind"], d["addr"], d["label"]) for d in res.dests if d["destination"] == "none"]
    now += [("defect", "", d["defect"]) for d in res.defects if not d["exception"]]
    return [f"{k} {lab}" + (f" at {a}" if a else "") for k, a, lab in now if (k, a, lab) not in base]


def plan_units(plan: Path) -> set[str]:
    """Every unit of the list the plan was made from (plan.py's units.tsv)."""
    p = plan / "units.tsv"
    if not p.is_file():
        raise SystemExit(f"{p} is missing: run tools/data_design/plan.py")
    return {r["unit"] for r in dr.rollcall.universe.read_tsv(p)}


def release_failures(unit: str, text: str, units: set[str]) -> list[str]:
    """The released rows of the record whose note does not begin with a destination: '→ <unit>',
    a unit of the list other than this one, or '→ new:<name>', a unit proposed to the orchestrator."""
    out = []
    for k, src, note in DEC.claim_rows(text, f"data/{unit}.md", []):
        if src != dr.RELEASE:
            continue
        d = DEC.destination(note)
        if d is None:
            out.append(f"data/{unit}.md: released key {k}: the note must begin with '→ <unit>' or '→ new:<name>'")
        elif not d[0] and d[1] not in units:
            out.append(f"data/{unit}.md: released key {k}: {d[1]} is not a unit of the list (write '→ new:{d[1]}' "
                       f"to propose it)")
        elif d[1] == unit:
            out.append(f"data/{unit}.md: released key {k}: released to its own unit")
    return out


def cmd_expand(unit: str, plan: Path, repo: Path = REPO) -> int:
    """Rewrites '## 紀錄對應' of the unit's record from its decision tables."""
    if not UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    rec = repo / RECORDS_REL / "data" / f"{unit}.md"
    cand_file = plan / "units" / unit / "records.tsv"
    if not rec.is_file() or not cand_file.is_file():
        raise SystemExit(f"needs {rec} and {cand_file}")
    text = rec.read_text(encoding="utf-8")
    if not DEC.has_tables(text):
        raise SystemExit(f"{rec} has no '## {DEC.DECISION_HEAD}' or '## {DEC.SINGLE_HEAD}' section")
    cand = dr.rollcall.universe.read_tsv(cand_file)
    rows, errs = DEC.expand(text, cand, f"data/{unit}.md")
    rec.write_text(DEC.rewrite(text, rows), encoding="utf-8", newline="\n")
    for e in errs:
        print(f"FAIL {e}")
    print(f"expanded {len(rows)} rows into '## {dr.CLAIM_HEAD}' of {rec.relative_to(repo).as_posix()}; "
          f"{sum(1 for _, s, _ in rows if s == dr.RELEASE)} released; errors {len(errs)}")
    return 1 if errs else 0


def ghidra_state(digest: bool = False) -> dict:
    """GhidraState.java on the open FD2.LE: unsaved changes, modification number, the saved file's
    time and the identity of the open program object; with digest, the SHA-256 of its references
    and equates (what the text snapshot leaves out)."""
    body = {"script_name": STATE_SCRIPT.as_posix()}
    if digest:
        body["args"] = "digest"
    r = post("run_ghidra_script", body, timeout=600)
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    m = STATE_LINE.search(console)
    if not r.get("success") or not m or not ran_on or ran_on.group(1) != dr.rollcall.universe.PROGRAM:
        raise SystemExit(f"GhidraState.java did not report the state of {dr.rollcall.universe.PROGRAM}: {console[-800:]}")
    out = {"changed": m.group(1) == "true", "mod": int(m.group(2)), "saved": int(m.group(3)), "ident": m.group(4)}
    if digest:
        d = DIGEST_LINE.search(console)
        if not d:
            raise SystemExit(f"GhidraState.java printed no digest: {console[-800:]}")
        out.update(digest=d.group(1), refs=int(d.group(2)), equates=int(d.group(3)))
    return out


def head_commit(repo: Path = REPO) -> str:
    return git("rev-parse", "HEAD", repo=repo).stdout.strip()


def recorded_state(path: Path = None) -> tuple[str, str] | None:
    """(HEAD, digest) last recorded: the digest of Ghidra's references and equates in the state that
    commit describes (written by unit.py commit after it committed, and by apply.py begin after it
    found Ghidra equal to HEAD's snapshot)."""
    path = path or STATE_FILE
    if not path.is_file():
        return None
    parts = path.read_text(encoding="utf-8").split()
    return (parts[0], parts[1]) if len(parts) == 2 else None


def record_state(head: str, digest: str, path: Path = None) -> None:
    path = path or STATE_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{head} {digest}\n", encoding="utf-8")


def state_key(s: dict) -> str:
    """Equal keys mean equal analysis state: the saved file when nothing is unsaved, otherwise this
    open program object at this modification number."""
    return f"saved-{s['saved']}" if not s["changed"] else f"live-{s['ident']}-{s['mod']}"


def facts_for(dst: Path, work: Path = WORK) -> "dr.Facts":
    """The data roll-call facts of Ghidra's current state, copied into dst and loaded there (loading
    writes evidence files next to the facts, so every check loads its own copy). The collection runs
    under a lock shared by every check of the workflow (one collection at a time keeps Ghidra's heap
    in bounds) and is reused while Ghidra's state key stays the same; a collection during which the
    state changed is thrown away and repeated."""
    cache = work / "facts_cache"
    with classify_unit.commit_lock(work / "collect.lock", wait=COLLECT_WAIT):
        key = state_key(ghidra_state())
        meta = cache / "key.json"
        c = None
        if meta.is_file():
            m = json.loads(meta.read_text(encoding="utf-8"))
            if m.get("key") == key:
                c = m["collected"]
        tries = 0
        while c is None:
            tries += 1
            if tries > 3:
                raise SystemExit("Ghidra's state changed during three collections in a row; check again later")
            shutil.rmtree(cache, ignore_errors=True)
            got = dr.collect_fresh(cache / "facts")
            after = state_key(ghidra_state())
            if after == key:
                c = got
                meta.write_text(json.dumps({"key": key, "collected": c}, ensure_ascii=False), encoding="utf-8")
            key = after
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(cache / "facts", dst)
    return dr.load(dst, c)


def cmd_check(unit: str, stage: str, plan: Path, work: Path = WORK, repo: Path = REPO,
              f: "dr.Facts | None" = None, also: "tuple[str, ...] | list[str]" = ()) -> tuple[int, dict]:
    """f: facts already collected (tests); None collects afresh into <work>/<unit>/facts. also: the
    committed records the unit's apply list edits; their working files are checked with the unit."""
    if not UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    also_files(unit, also, repo)
    pdir = plan / "units" / unit
    if not (pdir / "records.tsv").is_file():
        raise SystemExit(f"{pdir} has no records.tsv: run tools/data_design/plan.py with this unit")
    d = work / unit
    shutil.rmtree(d, ignore_errors=True)
    rec = records_copy(unit, d, repo, also)
    if not (rec / "data" / f"{unit}.md").is_file():
        print(f"FAIL no record data/{unit}.md")
        return 1, {}
    if f is None:
        f = facts_for(d / "facts", work)
    res = dr.data_rollcall(f, rec, reviewed=(stage == "final"))
    (d / "rollcall").mkdir(parents=True, exist_ok=True)
    (d / "rollcall" / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")
    (d / "rollcall" / "failures.txt").write_text("".join(x + "\n" for x in res.fails), encoding="utf-8",
                                                 newline="\n")
    fails = [x for x in res.fails if any(mentions(x, u) for u in (unit, *also))]
    if stage == "design":
        # the src/ writings of a design name what applying it adds to the headers, and the dispositions
        # of its Ghidra rows are carried out by the apply: neither can hold while the design is written
        fails = [x for x in fails if not any(m in x for m in PENDING_APPLY)]
    mine = {k: c for k, c in res.claims.items() if c.file == f"data/{unit}.md"}
    listed = set()
    for c in dr.read_claims(rec, []):
        if c.file == f"data/{unit}.md":
            listed.add(c.key)
    cand = dr.rollcall.universe.read_tsv(pdir / "records.tsv")
    ghidra = dr.rollcall.universe.read_tsv(pdir / "ghidra.tsv")
    still = ghidra_failing(res, ghidra)
    text = (rec / "data" / f"{unit}.md").read_text(encoding="utf-8")
    tables = DEC.has_tables(text)
    if tables:
        # the decision tables: their expansion is the record's '## 紀錄對應', and nothing is left out
        blocks = dr.de.blocks_of(f.df["blocks"])
        fails.extend(DEC.compare(text, cand, f"data/{unit}.md", lambda b: dr.basis_errors(b, f.fx, blocks)))
    fails.extend(release_failures(unit, text, plan_units(plan)))
    if stage == "final":
        for r in cand:
            if r["required"] == "yes" and r["key"] not in listed and not tables:
                fails.append(f"candidate {r['key']} ({r['class']}, {r['func']}) is neither claimed nor released")
        fails.extend(f"ghidra row still failing: {x}" for x in still)
        # the transcription dry run: every claimed record's src/ writing can replace its target
        tr = transcribe.dry_run(f.fx, rec, d / "transcribe", base=res.rres)
        fails.extend(transcribe.unit_failures(tr, unit))
        fails.extend(f"Ghidra item without a place that was not there at planning (made by this apply?): {x}"
                     for x in new_open_items(res, plan))
    left = len(still)
    stats = {"claimed": len(mine), "listed": len(listed), "candidates": len(cand),
             "required": sum(1 for r in cand if r["required"] == "yes"), "ghidra_rows": len(ghidra),
             "ghidra_failing": left}
    for x in fails:
        print(f"FAIL {x}")
    print(f"unit {unit} ({stage}): claimed {stats['claimed']}, listed {stats['listed']} of {stats['candidates']} "
          f"candidates (required {stats['required']}); Ghidra rows {stats['ghidra_rows']}, still failing {left}; "
          f"failures {len(fails)} (data roll-call report {d / 'rollcall' / 'report.txt'})")
    return (1 if fails else 0), stats


def post(path: str, body: dict, timeout: int = 1800) -> dict:
    u = dr.rollcall.universe
    query = urllib.parse.urlencode({"program": u.PROGRAM})
    req = urllib.request.Request(f"{u.GHIDRA}/{path}?{query}", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.for_endpoint(path, "data_design"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def export_snapshot(dst: Path) -> None:
    """tools/ghidra_snapshot/ExportGhidraSnapshot.java of the open FD2.LE into dst."""
    r = post("run_ghidra_script", {"script_name": SNAPSHOT_SCRIPT.as_posix(), "args": dst.as_posix()})
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if (not r.get("success") or "SCRIPT COMPLETED SUCCESSFULLY" not in console or not ran_on
            or ran_on.group(1) != dr.rollcall.universe.PROGRAM):
        raise SystemExit(f"snapshot export failed: {console[-1500:]}")


def error_bookmarks(snapshot: Path) -> list[str]:
    """The error bookmarks (type Error) of a snapshot's bookmarks.txt."""
    out = []
    for ln in (snapshot / "bookmarks.txt").read_text(encoding="utf-8").split("\n"):
        cells = [c.strip() for c in ln.split("|")]
        if not ln.startswith("#") and len(cells) >= 3 and cells[1] == "Error":
            out.append(ln)
    return out


def unapplied(unit: str, base: str = "HEAD", repo: Path = REPO) -> list[str]:
    """What ghidra_apply.py still would change in Ghidra for the unit against base (a dry run, with
    the record's manual items taken as done), or why it cannot tell; empty when Ghidra is in the
    unit's target state. A change the applier saw applied can be gone: Ghidra merges concurrent
    transactions, and one rolled back by another client (a dry run) takes the applier's with it."""
    import ghidra_apply as G
    with contextlib.redirect_stdout(io.StringIO()):
        rc, plan, outcome = G.run_unit(unit, base, True, WORK / "ghidra_apply_verify", repo, hand_done=True)
    if rc or outcome is None:
        return [f"ghidra_apply.py --dry --hand-done exit {rc}: " + "; ".join(plan.problems or ["no outcome"])]
    return [f"{op}: {detail}" for _, op, detail in outcome.changes + outcome.problems]


def save_and_export(unit: str, repo: Path = REPO) -> None:
    r = post("save_program", {})
    if not r.get("success"):
        raise SystemExit(f"save_program failed: {r}")
    lost = unapplied(unit, "HEAD", repo)
    if lost:
        raise SystemExit("not committed: the saved Ghidra is not in the unit's target state (run ghidra_apply.py "
                         "again, redo the manual items, then commit again):\n" + "\n".join(lost))
    export_snapshot(repo / "ghidra_snapshot")
    bad = error_bookmarks(repo / "ghidra_snapshot")
    if bad:
        raise SystemExit("error bookmarks in Ghidra (fix them and remove the bookmarks, then commit again):\n"
                         + "\n".join(bad))


def committed(repo: Path = REPO) -> dict[str, str]:
    """unit -> the short hash of the commit carrying its trailer, in history order (newest first)."""
    if git("rev-parse", "--verify", "-q", "HEAD", check=False, repo=repo).returncode:
        return {}
    log = git("log", "--format=%h%x01%B%x00", "HEAD", repo=repo).stdout
    out: dict[str, str] = {}
    for entry in log.split("\x00"):
        if "\x01" not in entry:
            continue
        h, body = entry.split("\x01", 1)
        for u in TRAILER_LINE.findall(body):
            out.setdefault(u, h.strip())
    return out


def committed_units(repo: Path = REPO) -> list[str]:
    return list(committed(repo))


def cmd_commit(unit: str, n: int, total: int, summary: str, plan: Path, work: Path = WORK,
               repo: Path = REPO, export: bool = True, f: "dr.Facts | None" = None, redo: str = "",
               also: "tuple[str, ...] | list[str]" = ()) -> int:
    """export: save FD2.LE, export the snapshot and record the state (False in tests); f: as for
    cmd_check; redo: the unit's commit that a revision after a consistency judge's verdict starts
    from (the unit is committed again; once its latest commit is another one, the revision is
    committed and a retry reports it); also: as for cmd_check, and their files go into the commit."""
    if not summary.strip() or "\n" in summary:
        raise SystemExit("--summary must be one non-empty line")
    if not (1 <= n <= total):
        raise SystemExit(f"--n {n} outside 1..{total}")
    done = committed(repo)
    if redo and unit not in done:
        raise SystemExit(f"--redo: {unit} is not committed yet")
    if redo and not (done[unit].startswith(redo) or redo.startswith(done[unit])):
        # a retried applier of a revision whose commit went through
        print(f"{unit} was revised in {done[unit]} (after {redo})")
        print(f"committed {done[unit]}: {unit} (earlier)")
        return 0
    if unit in done and not redo:
        # a retried applier whose earlier commit went through: report it, commit nothing
        print(f"{unit} is already committed in {done[unit]}")
        print(f"committed {done[unit]}: {unit} (earlier)")
        return 0
    trailer = classify_unit.attribution()               # refused before the slow check when not set
    rc, st = cmd_check(unit, "final", plan, work, repo, f, also)
    if rc:
        print("not committed: the check failed")
        return 1
    with classify_unit.commit_lock(work / "commit.lock"):
        if committed(repo).get(unit) != done.get(unit):
            print(f"{unit} was committed while it was checked")
            return 1
        if export:
            save_and_export(unit, repo)
        tracked = head_record_paths(repo)
        paths = [p.relative_to(repo).as_posix() for p in unit_files(repo / RECORDS_REL, unit) if p.is_file()]
        # an also record's files that exist, or that HEAD has and the apply deleted
        paths += [r for p in also_files(unit, also, repo) for r in [p.relative_to(repo).as_posix()]
                  if p.is_file() or r in tracked]
        paths += [p for p in COMMIT_PATHS if (repo / p).exists()]
        git("add", "-A", "--", *paths, repo=repo)
        kind = "重看" if redo else f"{n}/{total}"
        msg = (f"rebuild_info/records: 第 2 階段資料物件設計 {kind}——{unit}（認領 {st['claimed']} 筆紀錄、"
               f"Ghidra 項目 {st['ghidra_rows']} 個）：{summary.strip()}\n\n{TRAILER}: {unit}\n{trailer}\n")
        r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-F", "-", "--", *paths], input=msg,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout + r.stderr)
            if redo and "nothing" in (r.stdout + r.stderr):
                print("not committed: the revision changed nothing")
            return 1
        head = git("rev-parse", "--short", "HEAD", repo=repo).stdout.strip()
        changed = git("show", "--name-only", "--format=", "HEAD", repo=repo).stdout.split()
        left = git("status", "--porcelain", "--", *paths, repo=repo).stdout.strip()
        if export:
            # the references and equates of the state this commit describes (apply.py begin checks them)
            record_state(head_commit(repo), ghidra_state(digest=True)["digest"])
    print(f"committed {head}: {unit} {n}/{total}, {len(changed)} changed files")
    if left:
        # the commit went through; what still differs was written during it (it is not this unit's)
        print(f"WARNING these paths changed during the commit and still differ from HEAD:\n{left}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("expand", "check", "commit", "done"))
    ap.add_argument("--unit")
    ap.add_argument("--stage", choices=("design", "final"), default="final")
    ap.add_argument("--n", type=int)
    ap.add_argument("--total", type=int)
    ap.add_argument("--summary", default="")
    ap.add_argument("--redo", default="", metavar="COMMIT",
                    help="commit: the unit was revised after a consistency judge's verdict, starting from its "
                         "commit COMMIT (the unit's commit in the plan)")
    ap.add_argument("--plan", type=Path, default=PLAN, help="plan.py's output directory")
    ap.add_argument("--also", action="append", default=[], metavar="UNIT[,UNIT]",
                    help="check, commit: another unit's committed record that this unit's apply list edits "
                         "(checked with the unit and committed with it)")
    a = ap.parse_args(argv)
    also = tuple(x for v in a.also for x in v.split(",") if x)
    if a.cmd == "done":
        for u, h in committed().items():
            print(f"{u}\t{h}")
        return 0
    if not a.unit:
        ap.error(f"{a.cmd} needs --unit")
    if a.cmd == "expand":
        return cmd_expand(a.unit, a.plan.resolve())
    if a.cmd == "check":
        return cmd_check(a.unit, a.stage, a.plan.resolve(), also=also)[0]
    if a.n is None or a.total is None:
        ap.error("commit needs --n and --total")
    return cmd_commit(a.unit, a.n, a.total, a.summary, a.plan.resolve(), redo=a.redo, also=also)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

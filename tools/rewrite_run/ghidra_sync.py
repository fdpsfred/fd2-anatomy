"""The Ghidra alignment queue of stage 3: write what src/ decides into Ghidra, then close the unit.

    python tools/rewrite_run/ghidra_sync.py apply  --unit U --members F1,F2 [--dry]
    python tools/rewrite_run/ghidra_sync.py finish --unit U --members F1,F2 --n n --total N --summary TEXT
    python tools/rewrite_run/ghidra_sync.py done

Runs in the main checkout after the unit is merged, with Ghidra open (FD2.LE, Ghidra MCP on
127.0.0.1:8089), one unit at a time (workspace/rewrite_run/ghidra.lock).

apply: from the src/ definition and header of every member (tools/ghidra_align/'s parser) the
operations GhidraSync.java writes: calling convention, return type, parameters (count, names,
types), varargs and the plate (the header). A member it cannot express is listed and left to the
rewriter: no src/ definition, two definitions that differ, a type it does not build (unparsed, a
function pointer, an array), a #pragma aux beyond a modify set, custom variable storage. A trial
run first (always rolled back); with no problem the real run, in one transaction that is rolled
back as a whole when any step fails. Never saves. Then ghidra_align.py --only the members, printing
the kinds left; a script kind left on a function the script wrote exits 1 (the others are the
rewriter's). A member whose write the trial refuses is LEFT like those the script cannot express, and
the others are written.

Merging a unit may also edit the header of a function whose unit is aligned already (a comment that names
something the unit renamed, a count of call sites). Such drifted functions are found by a trial over the members
of every aligned unit (the units of the last plan.py); apply writes them with the unit's members, and finish
refuses while one is left.

Merging a unit may change a type or a global too (a struct field, the element type of a table): the
functions' comparison does not see those. apply prints as GLOBAL lines the type and global differences of
ghidra_align that src/ at the unit's merge has and src/ at the merge before it had not, against the
program as it is (new_type_global_rows); the rewriter settles them by hand, and finish refuses while one
is left.

apply also prints a REQUEST line for each approved request (rebuild_info/records/requests/) of the unit that
leaves steps to this alignment, and the reminders (phase3_reminders.tsv) of the members as REMINDER lines: no tool checks them, the
rewriter settles what is still open in Ghidra.

finish: refuses unless ghidra_align.py --only and english_check.py --only of the members have no
difference; exports the snapshot, refuses on any error bookmark before saving, saves FD2.LE, and
commits
ghidra_snapshot/, rebuild_info/records/ghidra/, the changed files of rebuild_info/records/exceptions/ (a
request may leave one to the alignment) and the members' function-level records with the
trailer Ghidra-Unit: U. done lists the units with that trailer.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import census  # noqa: E402

REPO = C.REPO
sys.path.insert(0, str(REPO / "tools" / "ghidra_align"))
import ghidra_align as ga  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "data_rollcall"))
import data_rollcall as DR  # noqa: E402

SCRIPT = HERE / "GhidraSync.java"
IDLE_POLLS = 3      # polls without analysis before a script is sent: it starts a moment after the change
REMINDERS = REPO / ".scratch" / "src-ghidra-refine-run" / "phase3_reminders.tsv"
REQUESTS = REPO / "rebuild_info" / "records" / "requests"
DATA_RECORDS = "rebuild_info/records/data"
EXCEPTIONS = "rebuild_info/records/exceptions"
ALIGN_STEPS = "由這個單位合併後的 Ghidra 對齊做"      # how a request record introduces the steps it leaves to the alignment
ALIGN_FACTS = REPO / "tools" / "ghidra_align" / "AlignFacts.java"
SNAPSHOT_SCRIPT = REPO / "tools" / "ghidra_snapshot" / "ExportGhidraSnapshot.java"
WORK = C.WORKSPACE / "rewrite_run" / "ghidra_sync"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"
# the ghidra_align kinds this script writes; the others are the rewriter's
SCRIPT_KINDS = ("cc", "varargs", "return-type", "return-undefined", "param-count", "param-name",
                "param-type", "param-auto-name", "param-undefined", "plate")
FUNC_NAME = re.compile(r"^(fd2_\w+|main)$")


def post(path: str, body: dict, timeout: int = 3600) -> dict:
    query = urllib.parse.urlencode({"program": PROGRAM})
    req = urllib.request.Request(f"{GHIDRA}/{path}?{query}", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.for_endpoint(path, "ghidra_sync"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def analyzing() -> bool:
    query = urllib.parse.urlencode({"program": PROGRAM})
    with urllib.request.urlopen(f"{GHIDRA}/analysis_status?{query}", timeout=120) as r:
        return bool(json.loads(r.read().decode("utf-8"))["analyzing"])


def wait_idle(limit: float = 600, step: float = 0.5) -> None:
    """Waits until Ghidra's auto analysis has been idle for IDLE_POLLS polls in a row. A change (also one a
    trial rolls back) starts it in a transaction of its own; a script that ends its transaction meanwhile
    shares that one, so its rollback has not happened yet when the next script reads the program: an apply
    then sees what the trial wrote, changes nothing, and the rollback follows."""
    end, idle = time.monotonic() + limit, 0
    while idle < IDLE_POLLS:
        idle = 0 if analyzing() else idle + 1
        if time.monotonic() > end:
            raise RuntimeError(f"Ghidra's auto analysis did not end within {limit:.0f} s")
        if idle < IDLE_POLLS:
            time.sleep(step)


def run_script(script: Path, args: list[str], done: str) -> str:
    """Runs a Ghidra script; raises unless it ran on FD2.LE and printed a line starting with done.
    Arguments are joined by spaces: no argument may contain one."""
    if any(" " in a for a in args):
        raise ValueError(f"an argument with a space: {args}")
    wait_idle()
    r = post("run_ghidra_script", {"script_name": script.as_posix(), "args": " ".join(args)})
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not r.get("success") or not ran_on or ran_on.group(1) != PROGRAM or not re.search(
            rf"^{re.escape(done)}", console, re.M):
        raise RuntimeError(f"{script.name} did not complete: {console[-2000:]}")
    return console


# ---------------------------------------------------------------------------------------------
# operations

def enum_desc(d: str) -> str:
    """src descriptor -> GhidraSync.java target: an integer annotated with enum X becomes
    enum:X:<size>, also under pointers."""
    return re.sub(r"[su](\d+)\{(\w+)\}", lambda m: f"enum:{m.group(2)}:{m.group(1)}", d)


def buildable(d: str) -> bool:
    """Whether GhidraSync.java builds the descriptor: pointers over base types, enums, structs,
    unions and function definitions."""
    while d.startswith("ptr(") and d.endswith(")"):
        d = d[4:-1]
    return bool(re.fullmatch(r"void|char:1|[su][124]|float:[48]|enum:\w+:\d+|(struct|union|func):\w+", d))


def operations(members: list[str], src: "ga.Src") -> tuple[list[dict], list[str]]:
    """The function operations of the members and what cannot be expressed (one line each)."""
    ops, left = [], []
    for m in members:
        defs = src.defs.get(m, [])
        if not defs:
            left.append(f"{m}: no src/ definition (define it, or record it in rebuild_info/records/ghidra/no_src.tsv)")
            continue
        protos = {(s.ret, tuple((p.name, p.type) for p in s.params), s.varargs, s.cc) for s in defs}
        if len(protos) > 1:
            left.append(f"{m}: src/ definitions differ ({', '.join(f'{s.path}:{s.line}' for s in defs)})")
            continue
        heads = [s for s in defs if s.header is not None]
        if len(heads) != 1:
            left.append(f"{m}: {len(heads)} src/ headers (exactly one is the plate)")
            continue
        if m in src.pragma_aux and ga.pragma_changes_cc(src.pragma_aux[m]):
            left.append(f"{m}: a #pragma aux changes more than the modify set: the calling convention is the rewriter's")
            continue
        keys = ({defs[0].cc} | src.proto_cc.get(m, set())) - {None}
        if len(keys) > 1:
            left.append(f"{m}: calling convention keywords differ: {sorted(keys)}")
            continue
        s = defs[0]
        types = [enum_desc(s.ret)] + [enum_desc(p.type) for p in s.params]
        bad = [t for t in types if not buildable(t)] + [f"parameter #{i} has no name"
                                                         for i, p in enumerate(s.params) if not p.name]
        if bad:
            left.append(f"{m}: not expressed by the script: {', '.join(bad)}")
            continue
        ops.append({"op": "function", "source": f"{s.path}:{s.line}", "name": m,
                    "cc": next(iter(keys)) if keys else src.default_cc, "ret": types[0],
                    "params": [{"name": p.name, "type": t} for p, t in zip(s.params, types[1:])],
                    "varargs": s.varargs, "plate": heads[0].header})
    return ops, left


def run_ops(ops: list[dict], mode: str, d: Path, probe_facts: Path | None = None,
            probe_only: list[str] | None = None) -> dict:
    """Runs GhidraSync.java on the operations in d; returns {changes, problems, committed}. probe:
    AlignFacts.java facts of the changed program into probe_facts (functions: probe_only, or all)."""
    d.mkdir(parents=True, exist_ok=True)
    plan = d / "ops.json"
    plan.write_text(json.dumps({"program": PROGRAM, "ops": ops}, ensure_ascii=False, indent=1),
                    encoding="utf-8", newline="\n")
    result = d / f"result_{mode}.tsv"
    result.unlink(missing_ok=True)
    args = [plan.as_posix(), mode, result.as_posix()]
    if mode == "probe":
        # Ghidra loads a nested script only from its user script directory, where Ghidra MCP copies
        # every script it runs; put this checkout's AlignFacts.java there the same way
        user = Path.home() / "ghidra_scripts" / ALIGN_FACTS.name
        if not user.is_file() or user.read_bytes() != ALIGN_FACTS.read_bytes():
            user.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ALIGN_FACTS, user)
        shutil.rmtree(probe_facts, ignore_errors=True)
        probe_facts.mkdir(parents=True)
        args += [ALIGN_FACTS.as_posix(), probe_facts.as_posix()] + ([",".join(probe_only)] if probe_only else [])
    run_script(SCRIPT, args, "ghidra_sync ")
    wait_idle()       # whoever reads the program next (the alignment check, the snapshot) sees the rollback done
    out = {"changes": [], "problems": [], "committed": False}
    for ln in result.read_text(encoding="utf-8").split("\n"):
        c = ln.split("\t")
        if c[0] in ("change", "problem"):
            out[c[0] + "s"].append(f"#{c[1]} {c[2]}: {c[3]}")
        elif c[0] == "result":
            out["committed"] = c[2] == "committed"
    return out


def check_members(members: list[str]) -> None:
    if not members or any(not FUNC_NAME.match(m) for m in members) or len(set(members)) != len(members):
        raise SystemExit(f"bad member list: {members}")


def align_report(members: list[str], out: Path) -> tuple[int, list[dict]]:
    r = subprocess.run([sys.executable, str(REPO / "tools" / "ghidra_align" / "ghidra_align.py"),
                        "--only", ",".join(members), "--out", str(out)], capture_output=True, text=True,
                       encoding="utf-8")
    if not (out / "report.tsv").is_file():
        raise SystemExit(f"ghidra_align.py --only failed: {r.stdout[-1500:]}{r.stderr[-1500:]}")
    rows = ga.read_facts_tsv(out / "report.tsv")
    errs = [ln for ln in r.stdout.split("\n") if ln.startswith("RECORD-ERROR")]
    return r.returncode, rows + [{"kind": "record-error", "name": "-", "detail": e} for e in errs]


CALLERS_CLEAN = "callers_clean.json"     # in the unit's work directory, from apply to finish


def callers_of(members: list[str]) -> list[str]:
    """The game functions that call a member and are not members (Ghidra's references)."""
    out = set()
    for m in members:
        query = urllib.parse.urlencode({"program": PROGRAM, "name": m, "limit": 100000})
        with urllib.request.urlopen(f"{GHIDRA}/get_function_callers?{query}", timeout=120) as r:
            text = r.read().decode("utf-8")
        for line in text.splitlines():
            name = line.split(" @ ")[0].strip()
            if " @ " in line and FUNC_NAME.match(name):
                out.add(name)
    return sorted(out - set(members))


def clean_names(names: list[str], rows: list[dict]) -> list[str]:
    """Of names, those no row of an alignment report is about."""
    dirty = {r.get("name") for r in rows}
    return [n for n in names if n not in dirty]


def src_at(commit: str, d: Path, repo: Path = REPO) -> Path:
    """src/ of a commit, exported to d/src (d is emptied first)."""
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    tar = d / "src.tar"
    C.git(repo, "archive", "--format=tar", "-o", str(tar), commit, "src")
    shutil.unpack_archive(str(tar), str(d), "tar")
    tar.unlink()
    return d / "src"


def type_global_rows(facts: Path, src_root: Path) -> dict[tuple, "ga.Diff"]:
    """ghidra_align's type and global differences of the facts in a directory against a src/ tree,
    by (scope, name, kind, detail)."""
    gtypes, grows = ga.load_type_facts(facts)
    st = ga.parse_src(src_root).types
    return {(x.scope, x.name, x.kind, x.detail): x
            for x in ga.compare_types(gtypes, st) + ga.compare_globals(grows, st)}


def mapped_labels(repo: Path = REPO) -> set[tuple[str, str]]:
    """(address, label) of the Ghidra labels the data object records keep although src/ has no global of
    that name: the 對應 rows of their label tables (the initial value of a local array, a literal)."""
    out = set()
    for p in sorted((repo / DATA_RECORDS).glob("*.md")):
        lines = list(enumerate(p.read_text(encoding="utf-8").splitlines(), 1))
        fails: list[str] = []
        rows = DR.table_rows(lines, DR.TABLE_HEAD, DR.TABLE_COLS, p.name, fails)
        if fails:
            raise SystemExit("; ".join(fails))
        out |= {(cells[0], cells[1]) for _, cells in rows or [] if cells[2] == "對應"}
    return out


def new_type_global_rows(unit: str, facts: Path, d: Path, repo: Path = REPO) -> list["ga.Diff"]:
    """The type and global differences the unit's merge brought: those of src/ at its merge commit that
    src/ at the merge before it (of any unit) does not have, both against the Ghidra facts in a
    directory. What stood between the two merges on the mainline (the unit's own commits, a
    reviewer's header change) is this unit's to settle; a difference that was there before is not.
    Neither is a label without a global in src/ that the data object records keep (mapped_labels).
    Nothing for a unit that was never merged."""
    merge = unit_merge(unit, repo)
    if not merge:
        return []
    before = C.git(repo, "log", "-1", "--format=%H", f"--grep=^{C.MERGE_TRAILER}: ", f"{merge}^",
                   check=False).stdout.strip()       # fails when the merge is the first commit: no merge before it
    if not before:
        return []
    now = type_global_rows(facts, src_at(merge, d / "now", repo))
    was = type_global_rows(facts, src_at(before, d / "before", repo))
    new = [now[k] for k in sorted(set(now) - set(was))]
    kept = mapped_labels(repo) if any(x.kind == "global-no-src" for x in new) else set()
    return [x for x in new if x.kind != "global-no-src" or (x.where, x.name) not in kept]


def unit_merge(unit: str, repo: Path = REPO) -> str:
    """The commit that last merged the unit ('' when it never was): what a note of its callers belongs to."""
    return C.git(repo, "log", "-1", "--format=%H", f"--grep=^{C.MERGE_TRAILER}: {unit}$").stdout.strip()


def read_clean_callers(d: Path, merge: str) -> list[str] | None:
    """The callers noted for this merge of the unit, or None when there is no note or it is of an
    earlier merge (left behind by an interrupted finish, or by a re-sync of an aligned unit)."""
    p = d / CALLERS_CLEAN
    if not p.is_file():
        return None
    note = json.loads(p.read_text(encoding="utf-8"))
    return note["clean"] if isinstance(note, dict) and note.get("merge") == merge else None


def note_clean_callers(members: list[str], d: Path, merge: str, carried: list[str] = ()) -> list[str]:
    """Before the unit's first write: which callers of its members have no alignment difference now.
    A member's new signature changes what its callers decompile to (a wider return type, another
    parameter), so finish checks these again. Kept from the first apply after a merge of the unit to
    its finish; a note of an earlier merge is replaced. carried: functions of other units apply also writes;
    their callers are noted too."""
    noted = read_clean_callers(d, merge)
    if noted is not None:
        return noted
    callers = callers_of(members)
    if carried:
        callers = sorted((set(callers) | set(callers_of(list(carried)))) - set(members))
    clean = clean_names(callers, align_report(callers, d / "align_callers")[1]) if callers else []
    d.mkdir(parents=True, exist_ok=True)
    (d / CALLERS_CLEAN).write_text(json.dumps({"merge": merge, "clean": clean}), encoding="utf-8")
    return clean


REFUSED = re.compile(r"#(\d+) function: (.*)", re.S)


def split_refused(ops: list[dict], problems: list[str]) -> tuple[list[dict], list[str]]:
    """The operations without the functions whose write the trial refused, and a LEFT line for each of
    those (for example a parameter name a local of the Ghidra function already has: whether that local is
    the parameter, in a register, is read from the asm, not decided here). Problems that name no function
    operation leave everything as it is: the trial stays refused."""
    hit: dict[int, str] = {}
    for p in problems:
        m = REFUSED.fullmatch(p)
        if not m or int(m.group(1)) >= len(ops) or ops[int(m.group(1))]["op"] != "function":
            return ops, []
        hit.setdefault(int(m.group(1)), m.group(2))
    return ([o for i, o in enumerate(ops) if i not in hit],
            [f"{ops[i]['name']}: Ghidra refuses the signature of src/ ({msg}): settle it by hand" for i, msg in sorted(hit.items())])


def reminder_lines(members: list[str], renames: list[tuple[str, str]], path: Path = REMINDERS) -> list[str]:
    """One line per row of phase3_reminders.tsv whose function is a member. Most are about Ghidra (a reference
    made by mistake, an unknown purge, a data comment), which the rewriter does not edit."""
    rows = [ln.split("\t") for ln in path.read_bytes().decode("utf-8").replace("\r\n", "\n").split("\n")[1:] if ln]
    out = []
    for n, func, addr, _, text in rows:
        func = C.renamed(func, renames)
        if func in members:
            out.append(f"REMINDER {n} {func} {addr} {text}")
    return out


def request_lines(unit: str, d: Path = REQUESTS) -> list[str]:
    """One line per request record that the unit made and that leaves steps to its alignment."""
    out = []
    for p in sorted(d.glob("[0-9]*.md"), key=lambda p: int(p.name.split("-")[0])):
        text = p.read_text(encoding="utf-8")
        by = re.search(r"^## 提出者\n(.*?)(?=^## |\Z)", text, re.S | re.M)
        if ALIGN_STEPS in text and by and re.search(rf"\b{re.escape(unit)}\b", by.group(1)):
            out.append(f"REQUEST {p.name} leaves steps to this alignment (「{ALIGN_STEPS}」)")
    return out


def changed_exceptions(repo: Path) -> list[str]:
    """The files of the exception records that differ from HEAD (deleted ones too)."""
    out = C.git(repo, "status", "--porcelain", "-z", "--no-renames", "-uall", "--", EXCEPTIONS).stdout
    return sorted(x[3:] for x in out.split("\0") if x)


def aligned_members(units: list[dict], aligned: list[str], renames: list[tuple[str, str]],
                    skip: list[str]) -> list[str]:
    """The members of the aligned units under their names of today, without those of skip."""
    out = set()
    for u in units:
        if u["unit"] in aligned:
            out |= {C.renamed(m, renames) for m in u["members"]}
    return sorted(out - set(skip))


def drifted(members: list[str], src: "ga.Src", d: Path) -> list[dict]:
    """The operations of those members for which Ghidra no longer holds what src/ says (a trial, rolled
    back). Members the script cannot write are not carried: they were settled by hand when their unit was
    aligned."""
    ops, _ = operations(members, src)
    if not ops:
        return []
    trial = run_ops(ops, "trial", d)
    if trial["problems"]:
        ops, _ = split_refused(ops, trial["problems"])
        trial = run_ops(ops, "trial", d) if ops else {"changes": [], "problems": []}
        if trial["problems"]:
            raise SystemExit("the trial over the aligned units is refused: " + "; ".join(trial["problems"]))
    hit = sorted({int(re.match(r"#(\d+) ", c).group(1)) for c in trial["changes"]})
    return [ops[i] for i in hit]


def drifted_now(members: list[str], src: "ga.Src", d: Path) -> list[dict]:
    """drifted() over every aligned unit's members but these."""
    if not census.PLAN.is_file():
        raise SystemExit(f"{census.PLAN} is missing: run plan.py first (it lists the members of the aligned units)")
    units = census.read_plan(census.PLAN)["units"]
    return drifted(aligned_members(units, C.done_units(REPO, C.ALIGN_TRAILER), C.read_renames(REPO), members),
                   src, d / "drift")


def cmd_apply(unit: str, members: list[str], dry: bool) -> int:
    check_members(members)
    d = WORK / unit
    src = ga.parse_src()
    ops, left = operations(members, src)
    for x in left:
        print(f"LEFT {x}")
    with C.timed(unit, "ghidra-script"):
        carried = drifted_now(members, src, d)
    for o in carried:
        print(f"CARRIED {o['name']}: its unit is aligned and src/ changed since")
    for x in request_lines(unit) + reminder_lines(members, C.read_renames(REPO)):
        print(x)
    if not dry:       # a dry run stays about the unit (census.py counts it); it only lists the carried ones
        ops += carried
        clean = note_clean_callers(members, d, unit_merge(unit), [o["name"] for o in carried])
        print(f"callers without a difference before this unit (checked again at finish): {len(clean)}")
    with C.timed(unit, "ghidra-script"):
        trial = run_ops(ops, "trial", d)
        ops, refused = split_refused(ops, trial["problems"])
        if refused:
            # what Ghidra refuses for one member is that member's to settle by hand; the others are written
            for x in refused:
                print(f"LEFT {x}")
            trial = run_ops(ops, "trial", d) if ops else {"changes": [], "problems": [], "committed": False}
        for p in trial["problems"]:
            print(f"PROBLEM {p}")
        if trial["problems"]:
            print(f"trial: {len(trial['problems'])} problems; nothing applied")
            return 2
        for c in trial["changes"]:
            print(f"{'WOULD ' if dry else ''}CHANGE {c}")
        if dry or not trial["changes"]:
            print("dry run: nothing applied" if dry else "nothing to change")
        else:
            done = run_ops(ops, "apply", d)
            if done["problems"] or not done["committed"]:
                for p in done["problems"]:
                    print(f"PROBLEM {p}")
                print("apply failed: rolled back")
                return 1
            print(f"applied {len(done['changes'])} changes (not saved)")
    rc, rows = align_report(members + ([] if dry else [o["name"] for o in carried]), d / "align")
    kinds = {}
    for r in rows:
        kinds.setdefault(r["kind"], []).append(r)
    for k, rs in sorted(kinds.items()):
        who = "script" if k in SCRIPT_KINDS else "rewriter"
        print(f"left {k} ({who}): {len(rs)}" + "".join(f"\n  {x['name']} {x['detail']}" for x in rs))
    # a script kind left on a function the script wrote means the write did not take
    written = {o["name"] for o in ops}
    stuck = [r for r in rows if r["kind"] in SCRIPT_KINDS and r["name"] in written]
    for x in new_type_global_rows(unit, d / "align", d / "types_globals"):
        print(f"GLOBAL {x.scope} {x.name} {x.where} {x.kind} {x.detail}")
    if stuck and not dry:
        print(f"script kinds still left on written functions: {len(stuck)}")
        return 1
    return 0


def cmd_finish(unit: str, members: list[str], n: int, total: int, summary: str, repo: Path = REPO) -> int:
    check_members(members)
    if not summary.strip() or "\n" in summary:
        raise SystemExit("--summary must be one non-empty line")
    if unit in C.done_units(repo, C.ALIGN_TRAILER):
        print(f"{unit} is already aligned")
        return 0
    attribution = C.attribution()          # refused here, before Ghidra is saved, when the run has not set it
    d = WORK / unit
    with C.timed(unit, "ghidra-check"):
        rc, rows = align_report(members, d / "align_finish")
        if rows:
            for r in rows:
                print(f"DIFF {r.get('name')} {r['kind']} {r.get('detail', '')}")
            raise SystemExit("ghidra_align.py --only has differences: not committed")
        new = new_type_global_rows(unit, d / "align_finish", d / "types_globals", repo)
        if new:
            for x in new:
                print(f"DIFF {x.scope} {x.name} {x.where} {x.kind} {x.detail}")
            raise SystemExit("types or globals that the unit's merge changed in src/ differ from Ghidra (settle "
                             "them in Ghidra by hand); not committed")
        behind = drifted_now(members, ga.parse_src(), d)
        if behind:
            raise SystemExit("functions of aligned units for which src/ changed since (run apply again, it writes "
                             "them too): " + ", ".join(o["name"] for o in behind) + "; not committed")
        clean = read_clean_callers(d, unit_merge(unit, repo))
        if clean is None:
            raise SystemExit(f"{d / CALLERS_CLEAN} is missing or of an earlier merge: run apply for this unit first "
                             f"(it notes which callers of the members have no difference before the unit's changes)")
        rows = align_report(clean, d / "align_callers_finish")[1] if clean else []
        if rows:
            for r in rows:
                print(f"DIFF {r.get('name')} {r['kind']} {r.get('detail', '')}")
            raise SystemExit("callers of the members that had no difference before this unit have one now (the "
                             "members' new signatures changed what they decompile to): settle them in Ghidra too; "
                             "not committed")
        r = subprocess.run([sys.executable, str(REPO / "tools" / "english_check" / "english_check.py"), "--only",
                            ",".join(members), "--list", "--out", str(d / "english")], capture_output=True,
                           text=True, encoding="utf-8")
        if r.returncode:
            print(r.stdout[-3000:])
            raise SystemExit("english_check.py --only has pending segments: not committed")
    with C.timed(unit, "ghidra-save-export"):
        # the error bookmarks are checked on the exported state before anything is saved
        snap = d / "snapshot"
        shutil.rmtree(snap, ignore_errors=True)
        export_snapshot(snap)
        bad = error_bookmarks(snap)
        if bad:
            raise SystemExit("error bookmarks in Ghidra (fix them and remove the bookmarks; nothing saved):\n"
                             + "\n".join(bad))
        s = post("save_program", {})
        if not s.get("success"):
            raise SystemExit(f"save_program failed: {s}")
        for f in snap.iterdir():                 # saving does not change what the snapshot describes
            shutil.copyfile(f, repo / "ghidra_snapshot" / f.name)
    # not among the align paths of rewrite_common: a merge that meets such a commit builds again
    paths = C.align_commit_paths(members) + changed_exceptions(repo)
    msg = (f"ghidra_snapshot: 第 3 階段 Ghidra 對齊 {n}/{total}——{unit}（{len(members)} 個函式）：{summary}\n\n"
           f"{C.ALIGN_TRAILER}: {unit}\n{attribution}")
    with C.locked(unit, "ghidra-commit-lock", repo / "workspace" / "rewrite_run" / "commit.lock"), \
            C.timed(unit, "ghidra-commit"):
        C.commit_paths(repo, msg, paths)
    (d / CALLERS_CLEAN).unlink(missing_ok=True)
    print(f"committed {C.git(repo, 'rev-parse', '--short', 'HEAD').stdout.strip()}")
    return 0


def error_bookmarks(snapshot: Path) -> list[str]:
    """The Error bookmarks of an exported snapshot's bookmarks.txt."""
    return [ln for ln in (snapshot / "bookmarks.txt").read_text(encoding="utf-8").split("\n")
            if not ln.startswith("#") and len(ln.split("|")) >= 3 and ln.split("|")[1].strip() == "Error"]


def export_snapshot(dst: Path) -> None:
    r = post("run_ghidra_script", {"script_name": SNAPSHOT_SCRIPT.as_posix(), "args": dst.as_posix()})
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not r.get("success") or "SCRIPT COMPLETED SUCCESSFULLY" not in console or not ran_on \
            or ran_on.group(1) != PROGRAM:
        raise SystemExit(f"snapshot export failed: {console[-1500:]}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("apply")
    a1.add_argument("--unit", required=True)
    a1.add_argument("--members", required=True)
    a1.add_argument("--dry", action="store_true")
    a2 = sub.add_parser("finish")
    a2.add_argument("--unit", required=True)
    a2.add_argument("--members", required=True)
    a2.add_argument("--n", type=int, required=True)
    a2.add_argument("--total", type=int, required=True)
    a2.add_argument("--summary", required=True)
    sub.add_parser("done")
    a = ap.parse_args(argv)
    if a.cmd == "done":
        print("\n".join(C.done_units(REPO, C.ALIGN_TRAILER)))
        return 0
    members = a.members.split(",")
    with C.locked(a.unit, "ghidra-lock", C.WORKSPACE / "rewrite_run" / "ghidra.lock"):
        if a.cmd == "apply":
            return cmd_apply(a.unit, members, a.dry)
        return cmd_finish(a.unit, members, a.n, a.total, a.summary)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

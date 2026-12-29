"""Plan one run of the stage-3 rewrite: the units, their ticket, their order and work packages.

    python tools/rewrite_run/plan.py [--out DIR]

Run before every launch (and relaunch) of tools/rewrite_run/rewrite.wf.js, with Ghidra open (FD2.LE,
Ghidra MCP on 127.0.0.1:8089). Into the emptied output directory (default
workspace/rewrite_run/plan/, must be inside workspace/):

1. stage1/: tools/classify_run/plan.py, which runs the roll-call and tools/worklist/ with the
   shared-tail groups of stage 1 and the register-state groups (below): the units are the stage-1
   processing units, except that the units of one register-state group are one unit, with their
   callee units (deps) and levels; a unit named after a function renamed since keeps its first
   name (tools/classify_run/plan.py, by rename.py's log), its members are the names of today;
2. the kind of every member from its function-level judgement (rebuild_info/records/functions/):
   hand-written assembly, timing sensitive, computation; a unit with an assembly member belongs to
   ticket 63, else one with a timing-sensitive member to ticket 64, else to ticket 36 (a
   computation member is flagged). Read, never judged again. The register-state record
   (rebuild_info/records/register_state/functions.tsv, a judge's) is roll-called: one row for
   every member of every ticket 63 unit and no other, every group inside one unit. A ticket 63
   unit through the merge queue whose assembly members are not all assembly versions
   (tests/asm_align/functions.tsv) stops the plan: it was finished before its group was whole;
   the families of the ticket 63 units (.scratch/src-ghidra-refine-run/phase3_asm_families.tsv and
   phase3_asm_family_notes.tsv, a judge's) are roll-called: one row for every ticket 63 unit and
   no other, every note for a family that has a unit;
3. proper_noun_occurrences/: tools/proper_noun_occurrences/ (the misspellings in src/ and Ghidra;
   only with --names, the table that lists them),
   and the body ranges of every game function (tools/worklist/BodyRanges.java);
4. packages/<unit>.md: the work package of every unit (see build_package);
5. unassigned.tsv: follow-ups of ticket 36 and reminders that are in no package;
6. units.wf.js: a workflow script returning {total, packages, merged, aligned, revisit, units} for
   rewrite.wf.js; merged / aligned are the units through the merge queue / the Ghidra queue and not
   asked to be looked at again since (rewrite_common.done_units; a finished name that is no unit
   of this plan, a member of a register-state group, is left out); revisit is unit -> the numbers of
   the ledger's problems it is to be looked at again for (problems.py), and those problems are in
   its package.

Nothing here rewrites, judges or assigns anything that is not a closed fact: a follow-up goes to
the unit that reported it and to every unit with a member the text names; a reminder goes to the
unit of its func column (written by a judge).
"""
from __future__ import annotations

import argparse
import collections
import csv
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "classify_run"))
sys.path.insert(0, str(REPO / "tools" / "english_check"))
import english_check as ec  # noqa: E402
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import problems  # noqa: E402


def _load(name: str, path: Path):
    """A module by file path: tools/classify_run/plan.py has the same module name as this file."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stage1_plan = _load("classify_run_plan", REPO / "tools" / "classify_run" / "plan.py")

WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "rewrite_run" / "plan"
RECORDS = REPO / "rebuild_info" / "records"
RUN_DIR = REPO / ".scratch" / "src-ghidra-refine-run"
FOLLOWUPS = RUN_DIR / "phase1_followups.tsv"
REMINDERS = RUN_DIR / "phase3_reminders.tsv"
PNO_SCRIPT = REPO / "tools" / "proper_noun_occurrences" / "proper_noun_occurrences.py"
ASM_LIST = REPO / "tests" / "asm_align" / "functions.tsv"
REGISTER_STATE = RECORDS / "register_state" / "functions.tsv"
REGISTER_COLS = ["func", "group", "basis", "judge", "note"]
FAMILIES = RUN_DIR / "phase3_asm_families.tsv"
FAMILY_NOTES = RUN_DIR / "phase3_asm_family_notes.tsv"
FAMILY_COLS, FAMILY_NOTE_COLS = ["unit", "family"], ["family", "text"]
GROUP_LABEL = re.compile(r"[a-z][a-z0-9_]*")
TICKET_ASM, TICKET_TIMING, TICKET_GENERAL = 63, 64, 36
SECTIONS = {"asm": "手寫組語函式", "timing": "時序敏感", "compute": "計算類函式"}
KEY = re.compile(r"\b[MSID]:[0-9a-f]{8}:[^\s|`,，。）)]+")
FUNC_NAME = re.compile(r"\bfd2_\w+")


# ---------------------------------------------------------------------------------------------
# kinds

def read_kinds(func: str, records: Path = RECORDS) -> dict[str, bool]:
    """{asm, timing, compute}: whether the single item of the section starts with 是：. Raises
    when the file or a section is missing or its first item is neither 是： nor 否：."""
    text = (records / "functions" / f"{func}.md").read_text(encoding="utf-8")
    out = {}
    for k, title in SECTIONS.items():
        m = re.search(rf"^## {title}\n- (是|否)：", text, re.M)
        if not m:
            raise ValueError(f"functions/{func}.md: section {title} has no 是／否 item")
        out[k] = m.group(1) == "是"
    return out


def ticket_of(kinds: dict[str, dict[str, bool]]) -> int:
    if any(k["asm"] for k in kinds.values()):
        return TICKET_ASM
    if any(k["timing"] for k in kinds.values()):
        return TICKET_TIMING
    return TICKET_GENERAL


# ---------------------------------------------------------------------------------------------
# register-state groups: hand-written assembly functions that pass state in registers

def read_register_state(path: Path = REGISTER_STATE) -> list[dict]:
    """The rows of the judge's record; the header must be exactly REGISTER_COLS."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split("\t") != REGISTER_COLS:
        raise SystemExit(f"{path}: columns must be {' '.join(REGISTER_COLS)}")
    rows = []
    for no, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != len(REGISTER_COLS):
            raise SystemExit(f"{path}:{no}: {len(cells)} cells, expected {len(REGISTER_COLS)}")
        rows.append(dict(zip(REGISTER_COLS, cells)))
    return rows


def register_groups(rows: list[dict], funcs: set[str], instrs: dict[int, dict]) -> list[list[str]]:
    """The groups of the record ([functions] per label, in row order), after its format checks: a
    game function once, a group label or "-", a basis of instruction starts, a judge that is not
    the script, a note, and at least two functions per group. Any failure stops the plan."""
    fails, groups, seen = [], collections.OrderedDict(), set()
    for r in rows:
        f = r["func"]
        if f not in funcs:
            fails.append(f"{f} is not a game function")
        if f in seen:
            fails.append(f"{f} has two rows")
        seen.add(f)
        if r["group"] != "-" and not GROUP_LABEL.fullmatch(r["group"]):
            fails.append(f"{f}: group {r['group']!r} is neither - nor a label")
        fails += [f"{f}: {e}" for e in stage1_plan.R.parse_basis(r["basis"], instrs).errors]
        if not r["judge"].strip() or r["judge"].strip() == "script":
            fails.append(f"{f}: judge {r['judge']!r}")
        if not r["note"].strip():
            fails.append(f"{f}: empty note")
        if r["group"] != "-":
            groups.setdefault(r["group"], []).append(f)
    fails += [f"group {g} has one function ({fs[0]})" for g, fs in groups.items() if len(fs) < 2]
    if fails:
        raise SystemExit(f"{REGISTER_STATE.relative_to(REPO).as_posix()}:\n" + "\n".join(fails))
    return list(groups.values())


def check_register_cover(rows: list[dict], units: list[dict]) -> None:
    """Every member of every ticket 63 unit has a row, no other function has one, and every group
    lies in one unit. Stops the plan otherwise."""
    want = {m for u in units if u["ticket"] == TICKET_ASM for m in u["members"]}
    have = {r["func"] for r in rows}
    fails = [f"{f}: a member of a ticket {TICKET_ASM} unit without a row" for f in sorted(want - have)]
    fails += [f"{f}: a row, but no member of a ticket {TICKET_ASM} unit" for f in sorted(have - want)]
    unit_of = {m: u["unit"] for u in units for m in u["members"]}
    by_group = collections.defaultdict(set)
    for r in rows:
        if r["group"] != "-" and r["func"] in unit_of:
            by_group[r["group"]].add(unit_of[r["func"]])
    fails += [f"group {g} is split over units {sorted(us)}" for g, us in sorted(by_group.items()) if len(us) > 1]
    if fails:
        raise SystemExit(f"{REGISTER_STATE.relative_to(REPO).as_posix()}:\n" + "\n".join(fails))


def asm_versions(path: Path = ASM_LIST) -> set[str]:
    """The functions tests/asm_align/functions.tsv lists as assembly versions."""
    rows = [ln.split("\t") for ln in path.read_text(encoding="utf-8").split("\n") if ln and not ln.startswith("#")]
    if not rows or rows[0][:2] != ["func", "kind"]:
        raise SystemExit(f"{path}: columns must start with func kind")
    return {r[0] for r in rows[1:] if r[1] == "asm"}


def check_merged_asm(units: list[dict], kinds: dict[str, dict[str, bool]], merged: list[str], asm: set[str]) -> None:
    """A merged ticket 63 unit has an assembly version of every hand-written assembly member. One
    that has not was merged under this name when the unit was smaller (a register-state group
    formed since): it must be asked to be looked at again, or it would be skipped as finished."""
    fails = []
    for u in units:
        if u["ticket"] == TICKET_ASM and u["unit"] in merged:
            left = [m for m in u["members"] if kinds[m]["asm"] and m not in asm]
            if left:
                fails.append(f"{u['unit']} is merged, but {', '.join(left)} has no assembly version: "
                             f"python tools/rewrite_run/problems.py revisit it, then plan again")
    if fails:
        raise SystemExit("\n".join(fails))


# ---------------------------------------------------------------------------------------------
# families: ticket 63 units a judge grouped by the structure of their assembly

def _family_rows(path: Path, cols: list[str]) -> list[dict]:
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")   # a checkout may give CRLF
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split("\t") != cols:
        raise SystemExit(f"{path}: columns must be {' '.join(cols)}")
    rows = []
    for no, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != len(cols):
            raise SystemExit(f"{path}:{no}: {len(cells)} cells, expected {len(cols)}")
        rows.append(dict(zip(cols, cells)))
    return rows


def read_families(path: Path = FAMILIES, notes: Path = FAMILY_NOTES) -> tuple[list[dict], list[dict]]:
    """(the rows unit -> family, the rows family -> one matter to mind) of the judge's two lists."""
    return _family_rows(path, FAMILY_COLS), _family_rows(notes, FAMILY_NOTE_COLS)


def check_families(rows: list[dict], notes: list[dict], units: list[dict]) -> dict[str, str]:
    """unit -> family, after the checks: every ticket 63 unit has one row and no other name has
    one, a family is a label, and every note is a text for a family with a unit. Stops the plan
    otherwise. The lists only say what the judge decided; nothing here sorts a unit."""
    want = {u["unit"] for u in units if u["ticket"] == TICKET_ASM}
    fails, fam = [], {}
    for r in rows:
        if r["unit"] in fam:
            fails.append(f"{r['unit']} has two rows")
        fam[r["unit"]] = r["family"]
        if not GROUP_LABEL.fullmatch(r["family"]):
            fails.append(f"{r['unit']}: family {r['family']!r} is no label")
    fails += [f"{u}: a ticket {TICKET_ASM} unit without a row" for u in sorted(want - set(fam))]
    fails += [f"{u}: a row, but no ticket {TICKET_ASM} unit" for u in sorted(set(fam) - want)]
    for i, n in enumerate(notes, 2):
        if n["family"] not in set(fam.values()):
            fails.append(f"notes line {i}: family {n['family']!r} has no unit")
        if not n["text"].strip():
            fails.append(f"notes line {i}: empty text")
    if fails:
        raise SystemExit(f"{FAMILIES.relative_to(REPO).as_posix()}:\n" + "\n".join(fails))
    return fam


# ---------------------------------------------------------------------------------------------
# inputs of the packages

def read_tsv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def followups_36(path: Path = FOLLOWUPS) -> list[dict]:
    rows = read_tsv(path)
    if not rows or list(rows[0]) != ["n", "unit", "tickets", "text"]:
        raise ValueError(f"{path}: columns must be n unit tickets text")
    return [r for r in rows if str(TICKET_GENERAL) in r["tickets"].split(",")]


def reminders(path: Path = REMINDERS) -> list[dict]:
    rows = read_tsv(path)
    if not rows or list(rows[0]) != ["n", "func", "addr", "section", "text"]:
        raise ValueError(f"{path}: columns must be n func addr section text")
    return rows


def member_keys(func: str, records: Path = RECORDS) -> list[dict]:
    p = records / "classify" / f"{func}.tsv"
    return read_tsv(p) if p.is_file() else []


def data_records(records: Path = RECORDS) -> dict[str, tuple[set[str], str]]:
    """data/<object>.md -> (every key it names, text of its ## 交出的事項 section)."""
    out = {}
    for p in sorted((records / "data").glob("*.md")):
        if p.name == "_index.md":
            continue
        t = p.read_text(encoding="utf-8")
        m = re.search(r"^## 交出的事項\n(.*?)(?=^## |\Z)", t, re.M | re.S)
        out[p.relative_to(REPO).as_posix()] = (set(KEY.findall(t)), m.group(1) if m else "")
    return out


@dataclass
class Occurrences:
    rows: list[dict] = field(default_factory=list)
    bodies: dict = field(default_factory=dict)


def collect_occurrences(out: Path, names: Path | None = None) -> Occurrences:
    """Runs tools/proper_noun_occurrences/ on the table names into out/proper_noun_occurrences/
    (no table: no occurrences) and the body ranges of every game function into out/bodies.tsv."""
    if names is None:
        ec.collect_bodies(out / "bodies.tsv")
        return Occurrences([], ec.read_bodies(out / "bodies.tsv"))
    d = out / "proper_noun_occurrences"
    r = subprocess.run([sys.executable, str(PNO_SCRIPT), "--names", str(names), "--out", str(d)], capture_output=True,
                       text=True, encoding="utf-8")
    (out / "proper_noun_occurrences.log").write_text(r.stdout + r.stderr, encoding="utf-8", newline="\n")
    if r.returncode:
        raise SystemExit(f"tools/proper_noun_occurrences/ failed (exit {r.returncode}); see the log")
    ec.collect_bodies(out / "bodies.tsv")
    rows = [x for x in read_tsv(d / "occurrences.tsv") if x["side"] in ("src", "ghidra")]
    return Occurrences(rows, ec.read_bodies(out / "bodies.tsv"))


# ---------------------------------------------------------------------------------------------
# packages

def assign_followups(rows: list[dict], units: list[dict],
                     renames: list[tuple[str, str]]) -> dict[str, list[tuple[dict, list[str]]]]:
    """unit -> [(row, members the row names)]: the unit in the row's unit column, and every unit
    with a member the text names (fd2_ names, whole identifiers; a name from before a logged
    rename is the function's name of today)."""
    unit_of = {m: u["unit"] for u in units for m in u["members"]}
    out: dict[str, list] = collections.defaultdict(list)
    for r in rows:
        named = [f for f in dict.fromkeys(C.renamed(x, renames) for x in FUNC_NAME.findall(r["text"])) if f in unit_of]
        targets = collections.OrderedDict()
        if r["unit"] in {u["unit"] for u in units}:
            targets[r["unit"]] = []
        for f in named:
            targets.setdefault(unit_of[f], []).append(f)
        for u, fs in targets.items():
            out[u].append((r, fs))
    return out


def assign_reminders(rows: list[dict], units: list[dict],
                     renames: list[tuple[str, str]]) -> tuple[dict[str, list[dict]], list[dict]]:
    """(unit -> its rows, the rows of no unit) by the member in the row's func column, which may be
    a name from before a logged rename."""
    unit_of = {m: u["unit"] for u in units for m in u["members"]}
    out, left = collections.defaultdict(list), []
    for r in rows:
        u = unit_of.get(C.renamed(r["func"], renames))
        (left if u is None else out[u]).append(r)
    return out, left


def build_package(u: dict, total: int, kinds: dict, fups: list, rems: list[dict], occ: Occurrences,
                  datarec: dict, records: Path = RECORDS, src_defs: set | None = None,
                  revisit: list[dict] | None = None, reports: list[dict] | None = None,
                  register: list[dict] | None = None,
                  family: tuple[dict[str, str], list[dict], set[str]] | None = None) -> str:
    """The work package of a unit (Markdown): members and kinds, the register-state judgement of
    its members and its family with the matters to mind (ticket 63 units; family is unit ->
    family, the notes, the merged units), the follow-ups and reminders it owns, the stage-1 notes that
    mention src/, the misspelling occurrences in its functions, and the data object records that
    claim its keys or hand it matters."""
    L = [f"# 工作包：{u['unit']}", "",
         f"- 順序 {u['n']}/{total}，層級 {u['level']}，屬於第 {u['ticket']} 張"
         + ("（有計算類成員）" if u["compute"] else ""),
         "- 等待的 callee 單位（優先順序用，不等它們合併）：" + ("、".join(u["deps"]) or "無"), "",
         "## 成員", "", "| 函式 | 手寫組語 | 時序敏感 | 計算類 |", "| --- | --- | --- | --- |"]
    for m in u["members"]:
        k = kinds[m]
        L.append(f"| `{m}` | {'是' if k['asm'] else '否'} | {'是' if k['timing'] else '否'} | "
                 f"{'是' if k['compute'] else '否'} |")
    no_src = [m for m in u["members"] if src_defs is not None and m not in src_defs]
    if no_src:
        L += ["", "src/ 沒有定義的成員（補上定義，或依 asm 記進 `rebuild_info/records/ghidra/no_src.tsv`）："
              + "、".join(f"`{m}`" for m in no_src)]
    reg = [r for r in register or [] if r["func"] in u["members"]]
    if reg:
        L += ["", "## 經暫存器共用的狀態（`rebuild_info/records/register_state/functions.tsv`）", "",
              "同一組的成員在暫存器中共用狀態，只能整組一起改成組語（`rebuild_info/equivalence/rules.md`「手寫組語函式」）。", ""]
        L += [f"- `{r['func']}`（{'不共用' if r['group'] == '-' else '組 `' + r['group'] + '`'}）：{r['note']}依據：{r['basis']}"
              for r in reg]
    if family and u["unit"] in family[0]:
        fam, notes, merged = family
        mine = fam[u["unit"]]
        L += ["", "## 手寫組語的族（`phase3_asm_families.tsv`、`phase3_asm_family_notes.tsv`）", "",
              f"判斷者依 asm 的結構把手寫組語單位分族；這個單位屬於族 `{mine}`。同族已合併的單位是寫法的例子"
              "（src/ 的兩份實作、`tests/timing/` 與 `tests/func_io/` 的規格、對照紀錄）。", "",
              "同族的其他單位：" + ("、".join(f"`{o}`" + ("（已合併）" if o in merged else "")
                                  for o in fam if fam[o] == mine and o != u["unit"]) or "無"), "",
              "這一族的注意事項："]
        L += [f"- {n['text']}" for n in notes if n["family"] == mine] or ["- 無。"]
    if revisit:
        L += ["", "## 要重看的問題（`phase3_problems.tsv`）", "",
              "這個單位已經改寫過。下列問題修正之後，判斷者認定它可能受影響：依每一則重看並改正，重新走關卡與兩條佇列；"
              "確認不需要改動時回傳 status=verified 並在 message 說明依據。", ""]
        L += [f"- 第 {r['n']} 則（修正的 commit {r['fix'][:10] or '尚未修正'}）：{r['text']}" for r in revisit]
    if reports:
        L += ["", "## 先前的回報（`problems.py reports`）", "",
              "先前處理這個單位的 agent 回報的問題；先確認每一則現在是否還成立。", ""]
        L += [f"- {r['time']} {r['role']}（{r['scope']}）：{r['text']}" for r in reports]
    L += ["", "## 第 1 階段的後續事項（`phase1_followups.tsv`，第 36 張的）", "",
          "依點名的成員排列，同一個函式的列在一起（同一處重複回報的就在相鄰處，合併處理）；每則都是線索，處理前依 asm 核對。", ""]
    order = {m: i for i, m in enumerate(u["members"])}
    fups = sorted(fups, key=lambda x: (min((order[f] for f in x[1]), default=len(order)), int(x[0]["n"])))
    L += [f"- 第 {r['n']} 則（回報單位 `{r['unit']}`；點名 {', '.join(f'`{f}`' for f in fs) or '無'}）：{r['text']}"
          for r, fs in fups] or ["- 無。"]
    L += ["", "## 殘留提醒（`phase3_reminders.tsv`）", ""]
    L += [f"- 第 {r['n']} 列 `{r['func']}` 0x{r['addr']}（第 {r['section']} 節）：{r['text']}" for r in rems] or ["- 無。"]
    L += ["", "## 第 1 階段紀錄中提到 src/ 的 note", ""]
    notes = []
    for m in u["members"]:
        for r in member_keys(m, records):
            if "src/" in r.get("note", ""):
                notes.append(f"- `{m}` {r['key']}：{r['note']}")
        fm = (records / "functions" / f"{m}.md").read_text(encoding="utf-8")
        notes += [f"- `{m}` 函式層級判斷：{ln[2:]}" for ln in fm.split("\n") if ln.startswith("- ") and "src/" in ln]
    L += notes or ["- 無。"]
    L += ["", "## 專有名詞錯誤寫法的出現位置（`tools/proper_noun_occurrences/`）", "",
          "逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 是對照表的正確識別字）。", ""]
    present = [m for m in u["members"] if m in occ.bodies]
    hits = []
    if present:
        scope = ec.function_scope(present, occ.bodies)
        for r in occ.rows:
            if scope.has_row(r["side"], r["where"], r["kind"], int(r["line"])):
                hits.append(f"- {r['side']} `{r['where']}` {r['kind']}：`{r['form']}`（{r['match']}；{r['entries']}）{r['context']}")
    L += hits or ["- 無。"]
    keys = {r["key"] for m in u["members"] for r in member_keys(m, records)}
    L += ["", "## 資料物件的設計紀錄", "",
          "認領了成員的逐筆歸類紀錄、或「## 交出的事項」點名成員的設計紀錄；改寫到這些函式時讀紀錄原文。", ""]
    drs = []
    for path, (dkeys, handed) in datarec.items():
        why = []
        n = len(dkeys & keys)
        if n:
            why.append(f"認領 {n} 筆")
        named = [m for m in u["members"] if re.search(rf"\b{re.escape(m)}\b", handed)]
        if named:
            why.append("交出的事項點名 " + "、".join(f"`{m}`" for m in named))
        if why:
            drs.append(f"- `{path}`：{'；'.join(why)}")
    L += drs or ["- 無。"]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------------------------

def plan(out: Path, records: Path = RECORDS, occ: Occurrences | None = None,
         stage1: dict | None = None, names: Path | None = None) -> dict:
    """occ, stage1: already collected inputs (tests); otherwise collected afresh."""
    out = out.resolve()
    if WORKSPACE not in out.parents:
        raise SystemExit(f"--out must be inside {WORKSPACE}: {out}")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    register = read_register_state()
    s1 = stage1 or stage1_plan.plan(
        out / "stage1",
        more_groups=lambda fx: register_groups(register, set(fx.entries), fx.instrs))
    kinds = {m: read_kinds(m, records) for u in s1["units"] for m in u["members"]}
    units = []
    for u in s1["units"]:
        mk = {m: kinds[m] for m in u["members"]}
        units.append({"n": u["n"], "unit": u["unit"], "level": u["level"], "members": u["members"],
                      "deps": u["deps"], "ticket": ticket_of(mk), "compute": any(k["compute"] for k in mk.values())})
    check_register_cover(register, units)
    fam_rows, fam_notes = read_families()
    fam = check_families(fam_rows, fam_notes, units)
    merged_now = set(C.done_units(REPO, C.MERGE_TRAILER))
    occ = occ or collect_occurrences(out, names)
    fups = followups_36()
    renames = C.read_renames(REPO)
    by_unit_f = assign_followups(fups, units, renames)
    by_unit_r, left = assign_reminders(reminders(), units, renames)
    unassigned = [("reminder", r["n"], f"{r['func']} is no member of any unit") for r in left]
    covered = {r["n"] for v in by_unit_f.values() for r, _ in v}
    unassigned += [("followup", r["n"], "no unit and no member named") for r in fups if r["n"] not in covered]
    datarec = data_records(records)
    src_defs = set(ec.ga.parse_src().defs)
    revisit = problems.pending(REPO)
    ledger = {r["n"]: r for r in problems.read_ledger(REPO)}
    reports = problems.read_reports()
    pk = out / "packages"
    pk.mkdir()
    for u in units:
        (pk / f"{u['unit']}.md").write_text(
            build_package(u, len(units), kinds, by_unit_f.get(u["unit"], []), by_unit_r.get(u["unit"], []),
                          occ, datarec, records, src_defs,
                          [ledger[n] for n in revisit.get(u["unit"], [])],
                          [r for r in reports if r["unit"] == u["unit"]], register,
                          (fam, fam_notes, merged_now)),
            encoding="utf-8", newline="\n")
    with (out / "unassigned.tsv").open("w", encoding="utf-8", newline="\n") as f:
        f.write("source\tn\twhy\n" + "".join(f"{a}\t{b}\t{c}\n" for a, b, c in unassigned))
    names = {u["unit"] for u in units}
    check_merged_asm(units, kinds, C.done_units(REPO, C.MERGE_TRAILER), asm_versions())
    data = {"total": len(units), "packages": pk.relative_to(REPO).as_posix(),
            "merged": [x for x in C.done_units(REPO, C.MERGE_TRAILER) if x in names],
            "aligned": [x for x in C.done_units(REPO, C.ALIGN_TRAILER) if x in names],
            "revisit": revisit, "units": units}
    js = ("export const meta = { name: 'rewrite-run-plan', description: "
          "'Units of the stage-3 rewrite (written by tools/rewrite_run/plan.py)' }\n"
          f"return {json.dumps(data, ensure_ascii=False)}\n")
    (out / "units.wf.js").write_text(js, encoding="utf-8", newline="\n")
    return {**data, "unassigned": unassigned, "kinds": kinds,
            "followups": {u: [r["n"] for r, _ in v] for u, v in by_unit_f.items()},
            "reminders": {u: [r["n"] for r in v] for u, v in by_unit_r.items()}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK)
    ap.add_argument("--names", type=Path, help="name table that lists the misspellings to look for")
    a = ap.parse_args(argv)
    d = plan(a.out, names=a.names)
    c = collections.Counter(u["ticket"] for u in d["units"])
    print(f"units {d['total']}: ticket 36 {c[36]} ({sum(1 for u in d['units'] if u['ticket'] == 36 and u['compute'])} "
          f"with a computation member), ticket 63 {c[63]}, ticket 64 {c[64]}; merged {len(d['merged'])}, "
          f"aligned {len(d['aligned'])}")
    for s, n, why in d["unassigned"]:
        print(f"UNASSIGNED {s} {n}: {why}")
    print(f"wrote {(a.out.resolve() / 'units.wf.js')}")
    return 1 if d["unassigned"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

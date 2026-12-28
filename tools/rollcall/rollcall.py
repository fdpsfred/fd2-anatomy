"""Roll-call of the judges' records (rebuild_info/records/): does every item have a judge's record?

    python tools/rollcall/rollcall.py [--records DIR] [--out DIR] [--complete KIND[,KIND]]... [--overlap]
                                      [--transcribed]

Collects afresh (tools/evidence/ into OUT/evidence/ with its own fresh universe, RollcallFacts.java
into OUT/facts/), computes the closed facts from them on every run, and checks the records: the
classification of every universe key (classify/<func>.tsv), the function-level judgments
(functions/<func>.md) and the static review records (review/<func>.md). Exit 1 when any check
fails. The record formats are in rebuild_info/records/_index.md; the checks are in
tools/rollcall/checks.md.

The roll-call only checks that every item has a judge's record and that the records are well formed
and point at real instructions. It never fills in, changes or judges a decision, and the closed
facts it computes are never written into the records.

Checks:
  1. tools/evidence/ (and the universe) pass their own checks, and the facts of RollcallFacts.java
     agree with the universe: the same game functions, every key's instruction in its function's
     body, every body instruction in the universe's operand census and back, no computed jump;
  2. the closed facts can be decided for every key (a direct-address key whose accesses disagree on
     the three conditions cannot);
  3. every classification record is well formed: a known game function's file, the key in the
     universe and in that function, recorded once, a known class, target / judge / basis filled,
     judge not "script", every basis address an instruction start, ranges ascending, and the key
     not a closed fact -- except, with --overlap (after the data definitions are fixed), a key that
     is a direct-address closed fact: its target must name the object of the closed fact (a label at
     the address or the defined data item holding it) in backticks. --overlap does not know the state
     before the fix; that no record was written for a closed fact then is the classification phase's
     roll-call without --overlap;
  4. every identifier written in backticks in a named_const target exists in a header of src/; with
     --transcribed (after the transcription that ends the vocabulary design), every named_const
     target is, as a whole, one src/ writing in backticks: a backtick at each end, none between,
     not empty;
  5. every block range is well formed, its length key in the universe, recorded and decided (or a
     closed fact) and in the same function;
  6. a function with any classification record has a record for every key that is not a closed
     fact;
  7. every function-level judgment is well formed: the function's heading, a judge, the six
     sections in order, every item with an asm basis of instruction starts, one yes / no item in
     each of the three yes / no sections;
  8. every instruction that copies a stack address into a register other than ESP is cited by a
     record of its function: a classification key on it, or a basis (of a classification record or
     of the function-level judgment) naming its address as a single address, for every function with a function-level judgment (every function
     with --complete classify or functions);
  9. every static review record is well formed and its segments cover every instruction of the
     function body, each once, with no instruction outside the body;
 10. with --complete: every function that needs one has a record of that kind.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import collections.abc
import re
import shutil
import sys
import urllib.parse
import urllib.request
import json
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import evidence  # noqa: E402
import universe  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "rewrite_run"))
import rename_log  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

SCRIPT = REPO / "tools" / "rollcall" / "RollcallFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "rollcall"
RECORDS = REPO / "rebuild_info" / "records"
SRC = REPO / "src"
FACT_FILES = ("instrs", "stackcopy")

CLASSIFY_COLS = ("key", "class", "target", "basis", "judge", "note", "range")
DECIDED = ("struct_field", "array_elem", "field_selector", "global", "local_var", "stack_param",
           "local_array_elem", "spill", "named_const", "plain_value", "flag_value", "field_offset",
           "stride_part", "compiler_idiom", "block_range")
PENDING = ("needs_callee", "needs_review")
FUNC_SECTIONS = ("參數", "手寫組語函式", "時序敏感", "計算類函式", "痕跡候選", "只以位址傳出的堆疊實體")
YES_NO = ("手寫組語函式", "時序敏感", "計算類函式")
REVIEW_COLS = ("asm", "src", "判斷", "理由")
COMPLETE = ("classify", "functions", "review")
# Words of the C language a src/ expression may use without a header defining them: the keywords
# usable in an expression or a cast, and offsetof (a macro of the standard header <stddef.h>).
C_WORDS = frozenset(("sizeof", "offsetof", "char", "short", "int", "long", "signed", "unsigned", "void",
                     "struct", "union", "enum", "const", "volatile", "float", "double"))

ADDR = re.compile(r"^([0-9a-fA-F]{1,8})(?:-([0-9a-fA-F]{1,8}))?$")
RANGE = re.compile(r"^len=(?:(0x[0-9a-fA-F]+)|([MSID]:[0-9a-f]{8}:[RW0-9]+)(?:\*(\d+))?)$")
BASIS_TAIL = re.compile(r"依據：([^：]*)$")
JUDGE_LINE = re.compile(r"^判斷者：(.*)$")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
NUMBER = re.compile(r"\b(?:0[xX][0-9a-fA-F]+|\d+)[uUlL]*\b")
DYN_INSIDE = re.compile(r"@\+[1-9][0-9]*$")
ITEM_START = re.compile(r"\+0x0/")
# --transcribed: the whole target is one src/ writing in backticks (the cell exactly as written)
WHOLE_WRITING = re.compile(r"`[^`]*[^`\s][^`]*`")


# ---------------------------------------------------------------------------------------------
# collection

def post_script(args: str, program: str = universe.PROGRAM, timeout: int = 900) -> dict:
    """Raw JSON response of running RollcallFacts.java with args on program (the program goes in
    the query string: the server ignores a "program" key in the JSON body)."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{universe.GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("rollcall"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def run_facts(out_dir: Path) -> str:
    """Runs RollcallFacts.java into out_dir (emptied first, inside workspace/); returns its summary
    line. Raises when the script did not run on FD2.LE, did not complete or wrote no fact file."""
    out_dir = out_dir.resolve()
    if WORKSPACE not in out_dir.parents:
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    resp = post_script(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == universe.PROGRAM):
        raise RuntimeError(f"script did not run on {universe.PROGRAM}: {console[:400]}")
    done = re.search(r"^(instrs=\d+ game_instrs=\d+ game_funcs=\d+ stackcopies=\d+)", console, re.M)
    if not resp.get("success") or not done:
        raise RuntimeError(f"fact script did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / f"{name}.tsv").is_file():
            raise RuntimeError(f"fact script wrote no {name}.tsv: {console[-1500:]}")
    return done.group(1)


def collect_fresh(out: Path) -> tuple[list[str], str, str]:
    """Empties out, collects tools/evidence/ into out/evidence (with its own fresh universe) and
    RollcallFacts.java into out/facts. Returns the universe check failures and both summaries."""
    out = out.resolve()
    if WORKSPACE not in out.parents:
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out}")
    shutil.rmtree(out, ignore_errors=True)
    efails, esummary = evidence.collect_fresh(out / "evidence")
    fsummary = run_facts(out / "facts")
    # Ghidra is one program for every checkout: in a worktree not yet moved onto a rename made on the
    # mainline, the facts are ahead of the records by that rename (tools/rewrite_run/rename_log.py)
    rename_log.translate_back(out, rename_log.behind(REPO))
    return efails, esummary, fsummary


@dataclass
class Facts:
    keys: dict                        # key -> universe.Key, universe order
    ops: list[dict]                   # the universe's operands.tsv rows
    entries: dict[str, int]           # game function tools/evidence/ saw -> entry
    imm: dict[str, dict]              # I: key -> imm.tsv row
    addr: dict[str, dict]             # M: / non-stack D: key -> addr.tsv row
    direct: dict[str, list[dict]]     # M: key -> its addr_raw.tsv rows of direct accesses (ABSR / ABSW)
    instrs: dict[int, dict]           # every instruction start -> instrs.tsv row
    copies: list[dict]                # stackcopy.tsv rows
    summary: str = ""
    fails: list[str] = field(default_factory=list)   # check 1 failures found while loading
    order: list[int] = field(default_factory=list)   # every instruction start, ascending

    def __post_init__(self) -> None:
        self.order = sorted(self.instrs)


def load(out: Path, efails: list[str], esummary: str, fsummary: str) -> Facts:
    """Runs the checks of tools/evidence/ on what collect_fresh wrote, writes its evidence files and
    returns the facts the roll-call needs."""
    ef = evidence.read_facts(out / "evidence")
    eres = evidence.join(ef, efails, esummary)
    evidence.write_all(eres, out / "evidence")
    return facts_from(out, ef, eres, esummary, fsummary)


def facts_from(out: Path, ef: dict[str, list[dict]], eres: evidence.Result, esummary: str, fsummary: str) -> Facts:
    """The roll-call's facts from the evidence facts and their joined result (load above)."""
    raw = ef["raw"]
    keys = universe.build_keys(raw, [])
    direct = collections.defaultdict(list)
    for r in ef["addr_raw"]:
        if r["kind"] in ("ABSR", "ABSW"):
            direct[f"M:{r['instr']}:{'R' if r['kind'] == 'ABSR' else 'W'}"].append(r)
    return Facts(keys=keys, ops=universe.read_tsv(out / "evidence" / "universe" / "operands.tsv"),
                 entries={r["func"]: int(r["entry"], 16) for r in ef["funcs"]},
                 imm={r["key"]: r for r in eres.imm}, addr={r["key"]: r for r in eres.addr}, direct=dict(direct),
                 instrs={int(r["instr"], 16): r for r in universe.read_tsv(out / "facts" / "instrs.tsv")},
                 copies=universe.read_tsv(out / "facts" / "stackcopy.tsv"),
                 summary=f"{esummary}; {fsummary}",
                 fails=[f"1. tools/evidence/: {x}" for x in eres.fails])


# ---------------------------------------------------------------------------------------------
# closed facts

def direct_access_fact(r: dict) -> bool:
    """The three conditions of the direct-address closed fact (tools/rollcall/checks.md) on one
    access (an addr_raw.tsv row): a label at the address (a stored label, or a dynamic symbol at
    +0), no other symbol inside the accessed bytes (stored, or dynamic at +k, k >= 1), not inside a
    defined data item that starts elsewhere."""
    dyn = [d for d in r["dynamic"].split(",") if d]
    label = bool(r["labels"]) or any(d.endswith("@+0") for d in dyn)
    alone = not r["inner"] and not any(DYN_INSIDE.search(d) for d in dyn)
    start = not r["item"] or bool(ITEM_START.search(r["item"]))
    return label and alone and start


def closed_facts(fx: Facts, fails: list[str]) -> dict[str, str]:
    """key -> closed fact, computed from the evidence on every run (check 2)."""
    out = {}
    for k in fx.keys:
        if k.startswith("I:"):
            r = fx.imm.get(k)
            if r is not None and r["fact"]:
                out[k] = r["fact"]
        elif k.startswith("M:"):
            r = fx.addr.get(k)
            if r is None or r["via"] != "direct":
                continue
            per = {direct_access_fact(a) for a in fx.direct.get(k, [])}
            if not per:
                fails.append(f"2. {k}: a direct address with no direct access row")
            elif len(per) > 1:
                fails.append(f"2. {k}: a direct address with several accesses, some meeting the three "
                             f"conditions and some not; the closed-fact rule is undefined")
            elif per == {True}:
                out[k] = "fact_direct_addr"
    return out


# ---------------------------------------------------------------------------------------------
# reading records

def header_identifiers(src: Path = SRC) -> set[str]:
    """Every identifier in the code of the headers of src/ and of the Watcom headers src/ includes
    (comments, string and character literals removed): a src/ writing may use what the compiler
    sees, such as a member of <i86.h>'s union REGS."""
    return code_identifiers(src, ("*.h",)) | vendor_header_identifiers(src)


def text_identifiers(t: str) -> set[str]:
    """The identifiers in the code of a C text (comments, string and character literals removed)."""
    t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
    t = re.sub(r"//[^\n]*", " ", t)
    t = re.sub(r'"(?:\\.|[^"\\\n])*"', " ", t)
    t = re.sub(r"'(?:\\.|[^'\\\n])*'", " ", t)
    return set(IDENT.findall(NUMBER.sub(" ", t)))


def code_identifiers(src: Path = SRC, patterns: tuple[str, ...] = ("*.h", "*.c")) -> set[str]:
    """Every identifier in the code of the files of src/ matching the patterns (comments, string
    and character literals removed)."""
    ids: set[str] = set()
    for h in sorted({f for pat in patterns for f in src.rglob(pat)}):
        ids |= text_identifiers(h.read_text(encoding="utf-8", errors="replace"))
    return ids


def watcom_h() -> Path:
    """The Watcom include directory, found as tools/fd2_build/build_fd2.py finds the install
    (%WATCOM%, else the home-directory default)."""
    import os
    root = Path(os.environ.get("WATCOM") or Path.home() / "Documents" / "WATCOM_9.5_series" / "WATCOM_9.5a")
    h = root / "H"
    if not h.is_dir():
        raise SystemExit(f"Watcom include directory {h} not found")
    return h


INCLUDE = re.compile(r'^\s*#\s*include\s*([<"])([^>"]+)[>"]', re.M)


def vendor_header_identifiers(src: Path = SRC) -> set[str]:
    """The identifiers of the Watcom headers the files of src/ include with <...>, and of the
    headers those include in turn (the Watcom H directory is case-insensitive, like DOS)."""
    hdir = watcom_h()
    todo = sorted({m.group(2) for f in sorted(set(src.rglob("*.c")) | set(src.rglob("*.h")))
                   for m in INCLUDE.finditer(f.read_text(encoding="utf-8", errors="replace"))
                   if m.group(1) == "<"})
    seen: set[str] = set()
    ids: set[str] = set()
    while todo:
        name = todo.pop()
        key = name.replace("\\", "/").lower()
        if key in seen:
            continue
        seen.add(key)
        p = hdir
        for part in key.split("/"):
            hit = [c for c in p.iterdir() if c.name.lower() == part] if p.is_dir() else []
            if not hit:
                raise SystemExit(f"<{name}>, included by src/, is not in the Watcom include directory {hdir}")
            p = hit[0]
        t = p.read_text(encoding="latin-1")
        ids |= text_identifiers(t)
        todo.extend(m.group(2) for m in INCLUDE.finditer(t))
    return ids


def read_tsv_exact(p: Path) -> tuple[list[str], list[dict]]:
    """Header and rows of a tab-separated record file, keeping every cell as written."""
    text = p.read_text(encoding="utf-8")
    lines = [l for l in text.split("\n") if l != ""]
    if not lines:
        return [], []
    head = lines[0].rstrip("\r").split("\t")
    rows = []
    for n, l in enumerate(lines[1:], 2):
        cells = l.rstrip("\r").split("\t")
        r = dict(zip(head, cells + [""] * (len(head) - len(cells))))
        r["_line"] = n
        r["_cells"] = len(cells)
        rows.append(r)
    return head, rows


def record_files(d: Path, suffix: str) -> list[Path]:
    """Record files of one kind; files whose name starts with "_" (the folder's _index.md) are not
    records."""
    return sorted(p for p in d.glob(f"*{suffix}") if p.is_file() and not p.name.startswith("_")) if d.is_dir() else []


@dataclass
class Basis:
    spans: list[tuple[int, int]]
    errors: list[str]


def parse_basis(s: str, instrs: dict[int, dict]) -> Basis:
    """Comma list of instruction addresses or addr-addr ranges; each end must be an instruction
    start and a range ascending."""
    spans, errs = [], []
    toks = [t.strip() for t in s.split(",")]
    if not s.strip():
        return Basis([], ["empty basis"])
    for tok in toks:
        m = ADDR.match(tok)
        if not m:
            errs.append(f"basis token {tok!r} is not an address or range")
            continue
        lo = int(m.group(1), 16)
        hi = int(m.group(2), 16) if m.group(2) else lo
        for a in sorted({lo, hi}):
            if a not in instrs:
                errs.append(f"basis {a:08x} is not an instruction start")
        if hi < lo:
            errs.append(f"basis range {tok} descending")
        else:
            spans.append((lo, hi))
    return Basis(spans, errs)


@dataclass
class FuncJudgment:
    func: str
    spans: list[tuple[int, int]]      # every basis span of the file
    items: dict[str, list[str]]       # section -> item texts


def parse_function_md(p: Path, funcs: set[str], instrs: dict[int, dict], fails: list[str]) -> FuncJudgment | None:
    """Check 7 on one functions/<func>.md."""
    func = p.stem
    where = f"7. functions/{p.name}"
    if func not in funcs:
        fails.append(f"{where}: {func} is not a game function")
        return None
    lines = p.read_text(encoding="utf-8").split("\n")
    body = [(n, l.rstrip("\r")) for n, l in enumerate(lines, 1) if l.strip()]
    fj = FuncJudgment(func, [], {})
    if not body or body[0][1] != f"# {func}":
        fails.append(f"{where}: the first line must be '# {func}'")
        return None
    if len(body) < 2 or not JUDGE_LINE.match(body[1][1]):
        fails.append(f"{where}: the second line must be '判斷者：<judge>'")
        return None
    judge = JUDGE_LINE.match(body[1][1]).group(1).strip()
    if not judge:
        fails.append(f"{where}: empty judge")
    elif judge == "script":
        fails.append(f"{where}: judge 'script' (a script is never a judge)")
    heads = [(i, l[3:].strip()) for i, (_, l) in enumerate(body) if l.startswith("## ")]
    names = [h for _, h in heads]
    if names != list(FUNC_SECTIONS):
        fails.append(f"{where}: sections {names} differ from {list(FUNC_SECTIONS)}")
        return None
    if heads[0][0] != 2:
        fails.append(f"{where}: line {body[2][0]}: text before the first section")
    for j, (i, h) in enumerate(heads):
        end = heads[j + 1][0] if j + 1 < len(heads) else len(body)
        items = []
        for n, l in body[i + 1:end]:
            if not l.startswith("- "):
                fails.append(f"{where}: line {n} in section {h}: not an item ('- ...')")
                continue
            m = BASIS_TAIL.search(l)
            text = l[2:m.start()].strip() if m else l[2:].strip()
            if not m:
                fails.append(f"{where}: line {n} in section {h}: no asm basis ('依據：<addresses>' at the end)")
            else:
                b = parse_basis(m.group(1), instrs)
                fails.extend(f"{where}: line {n} in section {h}: {e}" for e in b.errors)
                fj.spans.extend(b.spans)
            if not text:
                fails.append(f"{where}: line {n} in section {h}: empty item")
            items.append(text)
        if not items:
            fails.append(f"{where}: section {h} has no item (write '- 無。依據：...' when there is none)")
        if h in YES_NO:
            if len(items) != 1:
                fails.append(f"{where}: section {h} must have exactly one item, has {len(items)}")
            for t in items:
                if not re.match(r"^[是否]：\S", t):
                    fails.append(f"{where}: section {h}: the item must start with '是：' or '否：' and a reason")
        fj.items[h] = items
    return fj


def split_row(l: str) -> list[str]:
    """Cells of a Markdown table row ('|' escaped as '\\|' stays in the cell)."""
    s = l.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return []
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s[1:-1])]


def check_review(p: Path, funcs: set[str], order: list[int], body: dict[str, list[int]], fails: list[str]) -> bool:
    """Check 9 on one review/<func>.md. True when the file names a game function."""
    func = p.stem
    where = f"9. review/{p.name}"
    if func not in funcs:
        fails.append(f"{where}: {func} is not a game function")
        return False
    lines = [(n, l.rstrip("\r")) for n, l in enumerate(p.read_text(encoding="utf-8").split("\n"), 1) if l.strip()]
    if not lines or lines[0][1] != f"# {func}":
        fails.append(f"{where}: the first line must be '# {func}'")
        return True
    if len(lines) < 2 or not JUDGE_LINE.match(lines[1][1]):
        fails.append(f"{where}: the second line must be '判斷者：<judge>'")
        return True
    judge = JUDGE_LINE.match(lines[1][1]).group(1).strip()
    if not judge or judge == "script":
        fails.append(f"{where}: judge {judge!r} (empty, or a script)")
    rest = lines[2:]
    if len(rest) < 2 or split_row(rest[0][1]) != list(REVIEW_COLS) \
            or not re.match(r"^\|(\s*:?-{3,}:?\s*\|){4}$", rest[1][1].strip()):
        fails.append(f"{where}: a table with the columns {' | '.join(REVIEW_COLS)} must follow the judge line")
        return True
    mine = body[func]
    pos = {a: i for i, a in enumerate(mine)}
    seen: dict[int, int] = {}
    for n, l in rest[2:]:
        cells = split_row(l)
        if len(cells) != len(REVIEW_COLS):
            fails.append(f"{where}: line {n}: not a table row of {len(REVIEW_COLS)} cells")
            continue
        for c, v in zip(REVIEW_COLS, cells):
            if not v:
                fails.append(f"{where}: line {n}: empty {c}")
        m = ADDR.match(cells[0])
        if not m:
            fails.append(f"{where}: line {n}: asm {cells[0]!r} is not an address or range")
            continue
        lo = int(m.group(1), 16)
        hi = int(m.group(2), 16) if m.group(2) else lo
        if lo not in pos or hi not in pos:
            fails.append(f"{where}: line {n}: segment {cells[0]} does not start and end at instructions of the body")
            continue
        if hi < lo:
            fails.append(f"{where}: line {n}: segment {cells[0]} descending")
            continue
        inside = order[bisect.bisect_left(order, lo):bisect.bisect_right(order, hi)]
        outside = [a for a in inside if a not in pos]
        if outside:
            fails.append(f"{where}: line {n}: segment {cells[0]} holds instructions outside the body, "
                         f"e.g. {outside[0]:08x}")
        for a in inside:
            if a in pos:
                if a in seen:
                    fails.append(f"{where}: line {n}: instruction {a:08x} already in the segment on line {seen[a]}")
                seen.setdefault(a, n)
    miss = [a for a in mine if a not in seen]
    if miss:
        fails.append(f"{where}: {len(miss)} body instructions in no segment, e.g. "
                     + ", ".join(f"{a:08x}" for a in miss[:5]))
    return True


# ---------------------------------------------------------------------------------------------
# the roll-call

@dataclass
class Result:
    closed: dict[str, str]
    recs: dict[str, dict]
    funcs_with_classify: set[str]
    judgments: dict[str, FuncJudgment]
    reviews: set[str]
    copies: list[dict]                # stackcopy rows + "cited" + "checked"
    tails: list[dict]
    ranges: list[tuple[str, str]]
    overlaps: list[dict] = field(default_factory=list)   # --overlap: recorded keys that are closed facts
    whole_required: int = 0           # --transcribed: named_const records whose target must be one writing
    whole_written: int = 0            # ... and is
    lines: list[str] = field(default_factory=list)
    fails: list[str] = field(default_factory=list)


def bodies(fx: Facts) -> dict[str, list[int]]:
    b = collections.defaultdict(list)
    for a in sorted(fx.instrs):
        f = fx.instrs[a]["func"]
        if f:
            b[f].append(a)
    return b


def check_facts(fx: Facts, body: dict[str, list[int]], fails: list[str]) -> None:
    """Check 1: RollcallFacts.java agrees with the universe."""
    funcs = set(body)
    if funcs != set(fx.entries):
        fails.append(f"1. game functions differ: only in RollcallFacts.java {sorted(funcs - set(fx.entries))[:5]}, "
                     f"only in tools/evidence/ {sorted(set(fx.entries) - funcs)[:5]}")
    for f, e in fx.entries.items():
        if f in funcs and (e not in fx.instrs or fx.instrs[e]["func"] != f):
            fails.append(f"1. {f}: entry {e:08x} is not an instruction of its body")
    for k, key in fx.keys.items():
        r = fx.instrs.get(int(key.instr, 16))
        if r is None or r["func"] != key.func:
            fails.append(f"1. {k}: instruction {key.instr} is not in the body of {key.func} "
                         f"({'no instruction' if r is None else 'in ' + (r['func'] or 'no game function')})")
    census = collections.defaultdict(set)
    for o in fx.ops:
        census[o["func"]].add(int(o["instr"], 16))
    for f in sorted(funcs | set(census)):
        mine = set(body.get(f, []))
        if mine != census.get(f, set()):
            d = sorted(mine ^ census.get(f, set()))
            fails.append(f"1. {f}: body instructions differ from the universe's operand census at "
                         + ", ".join(f"{a:08x}" for a in d[:5]))
    for a, r in fx.instrs.items():
        if r["func"] and "?" in r["succs"]:
            fails.append(f"1. {r['func']} {a:08x} ({r['text']}): a computed jump, whose successors are not "
                         f"the instruction's own")
    known = set(fx.instrs)
    for c in fx.copies:
        a = int(c["instr"], 16)
        if a not in known or fx.instrs[a]["func"] != c["func"]:
            fails.append(f"1. stack copy {c['instr']} is not an instruction of {c['func']}")


def successors(r: dict) -> list[int]:
    """The successors of an instrs.tsv row; a computed jump ("?", a check 1 failure) has none."""
    return [int(t, 16) for t in r["succs"].split(",") if t and t != "?"]


def shared_tails(fx: Facts, body: dict[str, list[int]], closed: dict[str, str]) -> list[dict]:
    """Every instruction inside a game function body, other than its entry, that an instruction of
    another game function's body flows to (jump or fall-through), with the instructions reached
    from it inside the owner's body and every key on them."""
    owner = {a: r["func"] for a, r in fx.instrs.items() if r["func"]}
    entrants = collections.defaultdict(set)
    for a, r in fx.instrs.items():
        if not r["func"]:
            continue
        for ti in successors(r):
            o = owner.get(ti)
            if o and o != r["func"] and ti != fx.entries.get(o):
                entrants[ti].add(r["func"])
    keys_at = collections.defaultdict(list)
    for k, key in fx.keys.items():
        keys_at[int(key.instr, 16)].append(k)
    out = []
    for t in sorted(entrants):
        o = owner[t]
        mine = set(body[o])
        seen, wl = set(), [t]
        while wl:
            a = wl.pop()
            if a in seen or a not in mine:
                continue
            seen.add(a)
            wl.extend(successors(fx.instrs[a]))
        ks = [k for a in sorted(seen) for k in keys_at.get(a, [])]
        out.append({"target": f"{t:08x}", "owner": o, "entrants": ",".join(sorted(entrants[t])),
                    "instrs": ",".join(f"{a:08x}" for a in sorted(seen)),
                    "keys": ",".join(f"{k}={closed.get(k, 'open')}" for k in ks),
                    "only_closed_facts": "no" if any(k not in closed for k in ks) else "yes"})
    return out


def closed_fact_objects(fx: Facts, k: str) -> set[str]:
    """Names of the object a direct-address closed fact points at: every stored label at the
    address, every dynamic symbol there (its base name, without an element or field suffix) and
    the defined data item holding it."""
    names = set()
    for r in fx.direct.get(k, []):
        names.update(x for x in r["labels"].split(",") if x)
        for d in r["dynamic"].split(","):
            if d.endswith("@+0"):
                names.add(re.split(r"[\[+.]", d[:-3], maxsplit=1)[0])
        if r["item"]:
            names.add(r["item"].split("@", 1)[0])
    names.discard("")
    return names


def target_identifiers(target: str) -> set[str]:
    """Identifiers written in backticks in a record's target."""
    return {i for code in re.findall(r"`([^`]*)`", target) for i in IDENT.findall(NUMBER.sub(" ", code))}


def rollcall(fx: Facts, rec_dir: Path, complete: set[str] | None = None, headers: set[str] | None = None,
             overlap: bool = False, transcribed: "bool | collections.abc.Collection[str]" = False) -> Result:
    """transcribed: True requires every named_const target to be, as a whole, one src/ writing in
    backticks (--transcribed); a collection of keys requires it of the named_const records of those
    keys only (the dry run of tools/data_design/transcribe.py, on the records it transcribed)."""
    complete = complete or set()
    whole_all = transcribed is True
    whole_keys = frozenset() if isinstance(transcribed, bool) else frozenset(transcribed)
    whole_required = whole_written = 0
    overlaps: list[dict] = []
    headers = header_identifiers() if headers is None else headers
    fails = list(fx.fails)
    body = bodies(fx)
    funcs = set(body)
    check_facts(fx, body, fails)
    closed = closed_facts(fx, fails)
    by_func = collections.defaultdict(list)
    for k, key in fx.keys.items():
        by_func[key.func].append(k)

    # 3 / 4: classification records
    recs: dict[str, dict] = {}
    files = record_files(rec_dir / "classify", ".tsv")
    funcs_with_classify = set()
    for p in files:
        func = p.stem
        where0 = f"classify/{p.name}"
        if func not in funcs:
            fails.append(f"3. {where0}: {func} is not a game function")
            continue
        head, rows = read_tsv_exact(p)
        if tuple(head) != CLASSIFY_COLS:
            fails.append(f"3. {where0}: columns {head} differ from {list(CLASSIFY_COLS)}")
            continue
        funcs_with_classify.add(func)
        for r in rows:
            k = r["key"]
            where = f"3. {where0} {k}"
            if r["_cells"] not in (len(CLASSIFY_COLS), len(CLASSIFY_COLS) - 1):
                fails.append(f"{where}: line {r['_line']} has {r['_cells']} cells, not {len(CLASSIFY_COLS)} "
                             f"(or {len(CLASSIFY_COLS) - 1} with the empty range left out)")
            if k in recs:
                fails.append(f"{where}: duplicate (also in classify/{recs[k]['_file']})")
                continue
            r["_file"] = p.name
            r["_func"] = func
            recs[k] = r
            if k not in fx.keys:
                fails.append(f"{where}: stale, not in the universe")
            elif fx.keys[k].func != func:
                fails.append(f"{where}: the key is in {fx.keys[k].func}, not {func}")
            if k in closed and overlap and closed[k] == "fact_direct_addr":
                objs = closed_fact_objects(fx, k)
                same = sorted(objs & target_identifiers(r["target"]))
                overlaps.append({"key": k, "func": func, "objects": ",".join(sorted(objs)),
                                 "named": ",".join(same), "target": r["target"]})
                if not same:
                    fails.append(f"{where}: the record overlaps the closed fact fact_direct_addr, whose object "
                                 f"{sorted(objs)} its target {r['target']!r} does not name in backticks")
            elif k in closed:
                fails.append(f"{where}: closed fact {closed[k]}; closed facts are not recorded")
            c = r["class"]
            if c not in DECIDED + PENDING:
                fails.append(f"{where}: class {c!r} not in the vocabulary")
            for col in ("target", "judge", "basis"):
                if not r[col].strip():
                    fails.append(f"{where}: empty {col}")
            if r["judge"].strip() == "script":
                fails.append(f"{where}: judge 'script' (a script is never a judge)")
            if r["basis"].strip():
                b = parse_basis(r["basis"], fx.instrs)
                fails.extend(f"{where}: {e}" for e in b.errors)
                r["_spans"] = b.spans
            else:
                r["_spans"] = []
            if c == "named_const":
                tgt = r["target"]
                if tgt.count("`") % 2:
                    fails.append(f"4. {where0} {k}: unbalanced backticks in target {tgt!r}")
                for code in re.findall(r"`([^`]*)`", tgt):
                    for ident in IDENT.findall(NUMBER.sub(" ", code)):
                        if ident not in headers and ident not in C_WORDS:
                            fails.append(f"4. {where0} {k}: identifier {ident} of target {tgt!r} is in no header of src/")
                if whole_all or k in whole_keys:
                    whole_required += 1
                    if WHOLE_WRITING.fullmatch(tgt):
                        whole_written += 1
                    else:
                        fails.append(f"4. {where0} {k}: target {tgt!r} is not, as a whole, one src/ writing in "
                                     f"backticks (--transcribed)")

    # 5: block ranges
    ranges = []
    for k, r in recs.items():
        rg = r["range"].strip()
        if not rg:
            continue
        where = f"5. classify/{r['_file']} {k}"
        m = RANGE.match(rg)
        if not m:
            fails.append(f"{where}: range {rg!r} malformed")
            continue
        if m.group(1):
            ranges.append((k, f"{int(m.group(1), 16)} bytes (literal)"))
            continue
        lk, unit = m.group(2), int(m.group(3) or 1)
        if lk not in fx.keys:
            fails.append(f"{where}: range length key {lk} not in the universe")
            continue
        if lk in closed:
            pass                                   # a closed fact is covered without a record
        elif lk not in recs:
            fails.append(f"{where}: range length key {lk} neither recorded nor a closed fact")
        elif recs[lk]["class"] in PENDING:
            fails.append(f"{where}: range length key {lk} still pending ({recs[lk]['class']})")
        if k in fx.keys and fx.keys[lk].func != fx.keys[k].func:
            fails.append(f"{where}: range length key {lk} is in {fx.keys[lk].func}, not {fx.keys[k].func}")
        if lk.startswith("I:"):
            if lk not in fx.imm:
                fails.append(f"{where}: range length key {lk} has no immediate evidence row")
                continue
            v = int(fx.imm[lk]["value"], 16)
            ranges.append((k, f"{v * unit} bytes (= {lk} 0x{v:x} * {unit})"))
        else:
            ranges.append((k, f"dynamic: value of {lk} * {unit} bytes"))

    # 6: no partial functions
    for fn in sorted(funcs_with_classify):
        miss = [k for k in by_func[fn] if k not in recs and k not in closed]
        if miss:
            fails.append(f"6. {fn}: {len(miss)} keys that are not closed facts unrecorded, e.g. {', '.join(miss[:5])}")

    # 7: function-level judgments
    judgments = {}
    for p in record_files(rec_dir / "functions", ".md"):
        fj = parse_function_md(p, funcs, fx.instrs, fails)
        if fj:
            judgments[fj.func] = fj

    # 8: stack-address copies cited
    scope = funcs if complete & {"classify", "functions"} else set(judgments)
    # a citation names the instruction: a key on it, or a single basis address equal to it (a range,
    # even one starting or ending at it, does not single it out)
    cites = collections.defaultdict(list)
    for k, r in recs.items():
        cites[r["_func"]].append((k, {int(fx.keys[k].instr, 16)} if k in fx.keys else set()))
        cites[r["_func"]].append((f"basis of {k}", {lo for lo, hi in r["_spans"] if lo == hi}))
    for f, fj in judgments.items():
        cites[f].append((f"functions/{f}.md", {lo for lo, hi in fj.spans if lo == hi}))
    copies = []
    for c in fx.copies:
        a = int(c["instr"], 16)
        by = [who for who, named in cites[c["func"]] if a in named]
        row = dict(c, cited=";".join(by), checked="yes" if c["func"] in scope else "no")
        copies.append(row)
        if c["func"] in scope and not by:
            fails.append(f"8. {c['func']} {c['instr']} ({c['text']}): copies a stack address into "
                         f"{c['regs']} and no record of the function cites it")

    # 9: static review records
    reviews = set()
    for p in record_files(rec_dir / "review", ".md"):
        if check_review(p, funcs, fx.order, body, fails):
            reviews.add(p.stem)

    # 10: completeness
    if "classify" in complete:
        for f in sorted(funcs):
            if f not in funcs_with_classify and any(k not in closed for k in by_func[f]):
                fails.append(f"10. {f}: no classification record (classify/{f}.tsv)")
    if "functions" in complete:
        for f in sorted(funcs - set(judgments)):
            fails.append(f"10. {f}: no function-level judgment (functions/{f}.md)")
    if "review" in complete:
        for f in sorted(funcs - reviews):
            fails.append(f"10. {f}: no static review record (review/{f}.md)")

    tails = shared_tails(fx, body, closed)
    res = Result(closed=closed, recs=recs, funcs_with_classify=funcs_with_classify, judgments=judgments,
                 reviews=reviews, copies=copies, tails=tails, ranges=ranges, overlaps=overlaps,
                 whole_required=whole_required, whole_written=whole_written, fails=fails)
    report(res, fx, funcs, rec_dir, complete, overlap, whole_all or bool(whole_keys))
    return res


# ---------------------------------------------------------------------------------------------
# output

def report(res: Result, fx: Facts, funcs: set[str], rec_dir: Path, complete: set[str], overlap: bool = False,
           transcribed: bool = False) -> None:
    def out(line: str = "") -> None:
        res.lines.append(line)
    out(f"collection: {fx.summary}")
    out(f"records: {rec_dir.relative_to(REPO).as_posix() if rec_dir.is_relative_to(REPO) else rec_dir.as_posix()}")
    out(f"game functions {len(funcs)}; classification files {len(res.funcs_with_classify)}, "
        f"function-level judgments {len(res.judgments)}, static review records {len(res.reviews)}; "
        f"completeness required: {', '.join(sorted(complete)) or 'none'}")
    out()
    fc = collections.Counter(res.closed.values())
    out("closed facts (computed on this run, never recorded): " + ", ".join(f"{k} {v}" for k, v in sorted(fc.items())))
    out()
    out("kind                     universe  closed  recorded  decided  pending  unrecorded")
    for kind in universe.KINDS:
        ks = [k for k, key in fx.keys.items() if key.kind == kind]
        cl = sum(1 for k in ks if k in res.closed)
        rc = [res.recs[k]["class"] for k in ks if k in res.recs]
        dec = sum(1 for c in rc if c in DECIDED)
        pen = sum(1 for c in rc if c in PENDING)
        unr = sum(1 for k in ks if k not in res.closed and k not in res.recs)
        out(f"{kind:24} {len(ks):9} {cl:7} {len(rc):9} {dec:8} {pen:8} {unr:11}")
    pend = [(k, r["class"]) for k, r in res.recs.items() if r["class"] in PENDING]
    out(f"pending decisions {len(pend)}" + (": " + ", ".join(f"{k} ({c})" for k, c in pend[:8])
                                            + (" ..." if len(pend) > 8 else "") if pend else ""))
    if overlap:
        out(f"records overlapping a direct-address closed fact (--overlap) {len(res.overlaps)}, naming its object "
            f"{sum(1 for o in res.overlaps if o['named'])}")
    if transcribed:
        out(f"named_const targets required to be one src/ writing in backticks (--transcribed) "
            f"{res.whole_required}, written so {res.whole_written}")
    out(f"block ranges {len(res.ranges)}")
    for k, t in res.ranges:
        out(f"  {k}: {t}")
    out()
    chk = [c for c in res.copies if c["checked"] == "yes"]
    out(f"instructions copying a stack address into a register other than ESP: {len(res.copies)} in "
        f"{len({c['func'] for c in res.copies})} functions; checked {len(chk)}, cited {sum(1 for c in chk if c['cited'])}")
    out()
    out(f"code inside a function body entered from another function's body: {len(res.tails)} targets, "
        f"{sum(1 for t in res.tails if t['only_closed_facts'] == 'yes')} with only closed facts")
    for t in res.tails:
        ks = [x for x in t["keys"].split(",") if x]
        opn = [x.split("=")[0] for x in ks if x.endswith("=open")]
        out(f"  {t['target']} in {t['owner']} from {t['entrants']}: {len(t['instrs'].split(','))} instructions, "
            f"{len(ks)} keys, " + ("only closed facts" if not opn else f"keys to judge {', '.join(opn)}"))
    out()
    out(f"failures {len(res.fails)}")
    for f in res.fails:
        out("  FAIL " + f)


def write_tsv(rows: list[dict], cols: tuple[str, ...], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")


CLOSED_COLS = ("key", "func", "fact")
COPY_COLS = ("func", "instr", "regs", "checked", "cited", "text")
TAIL_COLS = ("target", "owner", "entrants", "only_closed_facts", "instrs", "keys")


def write_all(res: Result, fx: Facts, out: Path) -> None:
    write_tsv([{"key": k, "func": fx.keys[k].func, "fact": v} for k, v in res.closed.items()], CLOSED_COLS,
              out / "closed_facts.tsv")
    write_tsv(res.copies, COPY_COLS, out / "stack_copies.tsv")
    write_tsv(res.tails, TAIL_COLS, out / "shared_tails.tsv")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--records", type=Path, default=RECORDS, help="records directory (default rebuild_info/records)")
    ap.add_argument("--out", type=Path, default=WORK, help="output directory inside workspace/ (emptied first)")
    ap.add_argument("--complete", action="append", default=[],
                    help="require a record of these kinds for every function: " + ", ".join(COMPLETE))
    ap.add_argument("--overlap", action="store_true",
                    help="after the data definitions are fixed: allow a record of a key that became a "
                         "direct-address closed fact when its target names the fact's object")
    ap.add_argument("--transcribed", action="store_true",
                    help="after the transcription that ends the vocabulary design: require every named_const "
                         "target to be, as a whole, one src/ writing in backticks")
    a = ap.parse_args(argv)
    complete = {x for c in a.complete for x in c.split(",") if x}
    bad = complete - set(COMPLETE)
    if bad:
        ap.error(f"unknown --complete kinds {sorted(bad)}; known: {', '.join(COMPLETE)}")
    out = a.out.resolve()
    fx = load(out, *collect_fresh(out))
    res = rollcall(fx, a.records.resolve(), complete, overlap=a.overlap, transcribed=a.transcribed)
    write_all(res, fx, out)
    sys.stdout.write("\n".join(res.lines) + "\n")
    print(f"wrote {out / 'report.txt'}, closed_facts.tsv, stack_copies.tsv, shared_tails.tsv")
    return 1 if res.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

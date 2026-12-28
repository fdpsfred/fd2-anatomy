"""Data roll-call: does every data label of Ghidra have a place, and are the data definitions sound?

    python tools/data_rollcall/data_rollcall.py [--records DIR] [--out DIR] [--complete]

Collects afresh into the emptied output directory (default workspace/data_rollcall/): the roll-call
facts of tools/rollcall/ (into DIR/rollcall/, with tools/evidence/ and the universe under it) and
DataFacts.java of tools/data_evidence/ (into DIR/facts/). Checks the data records (data/*.md) and the
data-definition exceptions (exceptions/*.md) of the records directory (default
rebuild_info/records/) and writes report.txt, failures.txt, destinations.tsv, defects.tsv and the
data evidence (DIR/data_evidence/). Exit 1 when any check fails. The record formats are in
rebuild_info/records/_index.md; the rules and the checks are in tools/data_rollcall/checks.md.

The roll-call only checks that every label, unnamed address and unsupported reference has a
judge's record and that the data definitions have no defect without a judge's exception. It never
fills in, changes or judges a decision. The only category it decides is the closed fact of a
fix_off32_ label (name, source ANALYSIS, an LE fixup exactly at its address).

Checks:
  1. tools/data_evidence/, tools/evidence/ and the universe pass their own checks, and so do checks
     1 and 2 of tools/rollcall/;
  2. every data record is well formed: the heading, a judge (not "script"), the label table with
     its columns, an address, a known disposition, the cells the disposition needs, a basis of
     addresses in memory (an instruction start when inside an instruction), each (address, label)
     once over all records;
  3. every label that is not at an instruction start (other than a fix_off32_ closed fact) has a
     place: an identifier of the same name in the code of src/, or a record row (same name,
     correspondence, external, split); a record row's disposition holds in Ghidra (a deleted label
     is gone, a split label starts its item, a same-name label is in src/, a row's label exists);
  4. every address that a reference shows as an unnamed DAT_ has a record row, named afterwards or
     its references deleted;
  5. every non-flow reference into the default space with no LE fixup supporting it has a record
     row, kept or deleted;
  6. no fix_off32_ closed fact remains (the script of the vocabulary design deletes them);
  7. the data definitions have no defect without an exception record: no direct access of a game
     instruction runs past the item holding it (outside the defined data, Ghidra's 1-byte default
     unit), none holds another stored symbol, no label (other than a fix_off32_ closed fact) is
     inside a defined data item; every exception names a current defect;
  8. a classification record of a key that is a direct-address closed fact names the fact's object
     (tools/rollcall/ check 3 with --overlap);
  9. every direct-address key that is not a closed fact has a classification record;
 10. the record claims of the data records ('## 紀錄對應'): each row names a classification key and
     gives the src/ writing of the key (its identifiers in the headers of src/) or releases it
     ('-', saying which object owns it); a key is claimed by one data record at most; with
     --complete every key of the vocabulary classes is claimed;
 11. the global types of the data records ('## 全域型別'): each row gives a global's address, its
     src/ name, its C type and the asm basis; an address is typed once over all records; for a
     reviewed record the name is in the code of src/ and is a label of Ghidra at that address; with
     --complete every file-scope uint32 object that src/*.c defined at UINT32_BASE is decided (the
     closed list; its address is the label of that name in that commit's Ghidra snapshot): typed
     by such a row, or its label has a '對應' row -- the judge decided that src/ has the data
     written another way (a local array's initial value, a literal) and not as a global.

A data record is reviewed: the lines '審核者：<reviewer>' (not the judge, not "script") and
'審核結果：通過' follow the judge (reviewed=False skips this while a design is being written).
"""
from __future__ import annotations

import argparse
import bisect
import collections
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence", "rollcall", "data_evidence"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import data_evidence as de  # noqa: E402
import evidence  # noqa: E402
import rollcall  # noqa: E402
from rollcall import rename_log  # noqa: E402

WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "data_rollcall"
RECORDS = REPO / "rebuild_info" / "records"

TABLE_HEAD = "Ghidra 標籤"
TABLE_COLS = ("位址", "標籤", "處置", "src/ 寫法", "依據")
CLAIM_HEAD = "紀錄對應"
CLAIM_COLS = ("key", "src/ 寫法", "說明")
GTYPE_HEAD = "全域型別"
GTYPE_COLS = ("位址", "全域", "型別", "依據")
# check 11's closed list: the file-scope uint32 objects that src/*.c defined at this commit, the
# last before the data objects were designed
UINT32_BASE = "1c1b8713"
UINT32_DEF = re.compile(r"^(?:(?:static|const|volatile)\s+)*uint32\s+([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*[;=]", re.M)
RELEASE = "-"                       # the src/ cell of a key the object does not own
# the classes whose every key must be claimed by a data object (--complete): their targets name
# vocabulary that tools/data_design/transcribe.py rewrites into the src/ writing of the claim
VOCAB_CLASSES = ("named_const", "struct_field", "field_selector", "field_offset", "global")
REVIEWER = re.compile(r"^審核者：(.*)$")
REVIEW_RESULT = re.compile(r"^審核結果：(.*)$")
EXC_HEAD = "資料定義缺陷"
EXC_COLS = ("缺陷", "依據")
# disposition -> (kind of label cell, the src/ cell is required)
DISPOSITIONS = {
    "同名": ("label", False),       # the label keeps a name that src/ has
    "對應": ("label", True),        # the label's datum is written otherwise in src/ (the cell says how)
    "外部": ("label", True),        # external library, alignment or LE header (the cell says which)
    "拆開": ("label", True),        # the array is split and the label starts its own item
    "刪除": ("label", False),       # the label is deleted
    "取名": ("dat", True),          # the unnamed address gets the name in the cell
    "刪除引用": ("any_ref", False),  # the references (of a DAT_ address, or the one reference) are deleted
    "保留引用": ("ref", False),      # the reference stays
}
FIXUP_LABEL = re.compile(r"^fix_off32_[0-9a-f]{8}$")
ADDR_CELL = re.compile(r"^(?:([A-Za-z_.][\w.]*)::)?([0-9a-f]{8})$")
DAT_CELL = re.compile(r"^DAT_([0-9a-f]{8})$")
REF_CELL = re.compile(r"^ref:([0-9a-f]{8})$")
BASIS_TOKEN = re.compile(r"^(?:([A-Za-z_.][\w.]*)::)?([0-9a-fA-F]{1,8})(?:-(?:\1::)?([0-9a-fA-F]{1,8}))?$")
JUDGE = re.compile(r"^(?:- )?判斷者：(.*)$")
DEFECT = re.compile(r"^(undef|long|cross):(M:[0-9a-f]{8}:[RW])$|^mid:((?:[A-Za-z_.][\w.]*::)?[0-9a-f]{8}):(\S+)$")

DEST_COLS = ("kind", "addr", "label", "place", "destination", "record")
DEFECT_COLS = ("defect", "func", "detail", "exception")


# ---------------------------------------------------------------------------------------------
# collection

def collect_fresh(out: Path) -> dict:
    """Empties out and collects the roll-call facts into out/rollcall and DataFacts.java into
    out/facts. Returns the collection summaries."""
    out = de.inside_workspace(out)
    shutil.rmtree(out, ignore_errors=True)
    efails, esummary, fsummary = rollcall.collect_fresh(out / "rollcall")
    dsummary = de.run_facts(out / "facts")
    # as rollcall.collect_fresh does with its own facts: Ghidra may be ahead of this checkout by a rename
    rename_log.translate_back(out / "facts", rename_log.behind(REPO))
    return {"efails": efails, "esummary": esummary, "fsummary": fsummary, "dsummary": dsummary}


@dataclass
class Facts:
    fx: rollcall.Facts
    dres: de.Result
    df: dict[str, list[dict]]
    summary: str


def load(out: Path, c: dict) -> Facts:
    ev = out / "rollcall" / "evidence"
    ef, eres = de.load_evidence(ev, c["efails"], c["esummary"])
    fx = rollcall.facts_from(out / "rollcall", ef, eres, c["esummary"], c["fsummary"])
    df = de.read_facts(out / "facts")
    dres = de.join(ef, eres, df, f"{c['esummary']}; {c['dsummary']}")
    return Facts(fx, dres, df, f"{c['esummary']}; {c['fsummary']}; {c['dsummary']}")


# ---------------------------------------------------------------------------------------------
# records

@dataclass
class Row:
    file: str
    line: int
    addr: str
    label: str
    disp: str
    src: str
    basis: str


def table_rows(lines: list[tuple[int, str]], head: str, cols: tuple[str, ...], where: str,
               fails: list[str]) -> list[tuple[int, list[str]]] | None:
    """The rows of the table under '## <head>' (None when there is no such section)."""
    idx = [i for i, (_, l) in enumerate(lines) if l.strip() == f"## {head}"]
    if not idx:
        return None
    if len(idx) > 1:
        fails.append(f"{where}: section '## {head}' appears {len(idx)} times")
    i = idx[0] + 1
    end = next((j for j in range(i, len(lines)) if lines[j][1].startswith("## ")), len(lines))
    body = [(n, l) for n, l in lines[i:end] if l.strip()]
    if len(body) < 2 or rollcall.split_row(body[0][1]) != list(cols) \
            or not re.match(r"^\|(\s*:?-{3,}:?\s*\|){%d}$" % len(cols), body[1][1].strip()):
        fails.append(f"{where}: section '## {head}' must hold a table with the columns {' | '.join(cols)}")
        return []
    out = []
    for n, l in body[2:]:
        cells = rollcall.split_row(l)
        if len(cells) != len(cols):
            fails.append(f"{where}: line {n}: not a table row of {len(cols)} cells")
            continue
        out.append((n, cells))
    return out


def check_judge(lines: list[tuple[int, str]], where: str, fails: list[str]) -> None:
    judges = [JUDGE.match(l.strip()).group(1).strip() for _, l in lines if JUDGE.match(l.strip())]
    if not judges:
        fails.append(f"{where}: no '判斷者：<judge>' line")
    for j in judges:
        if not j:
            fails.append(f"{where}: empty judge")
        elif j == "script":
            fails.append(f"{where}: judge 'script' (a script is never a judge)")


def basis_errors(s: str, fx: rollcall.Facts, blocks) -> list[str]:
    """A basis of addresses or ascending ranges (an overlay address written <space>::<hex>); every
    address in a memory block, and an instruction start when it lies inside an instruction."""
    if not s.strip():
        return ["empty basis"]
    errs = []
    for tok in (t.strip() for t in s.split(",")):
        m = BASIS_TOKEN.match(tok)
        if not m:
            errs.append(f"basis token {tok!r} is not an address or range")
            continue
        sp = m.group(1) or ""
        lo = int(m.group(2), 16)
        hi = int(m.group(3), 16) if m.group(3) else lo
        if hi < lo:
            errs.append(f"basis range {tok} descending")
        for a in sorted({lo, hi}):
            if not de.in_block(blocks, sp, a):
                errs.append(f"basis {tok} is in no memory block")
            elif not sp and a not in fx.instrs:
                k = bisect.bisect_right(fx.order, a) - 1
                if k >= 0 and fx.order[k] < a < fx.order[k] + int(fx.instrs[fx.order[k]]["len"]):
                    errs.append(f"basis {a:08x} is inside the instruction at {fx.order[k]:08x}")
    return errs


@dataclass
class Claim:
    file: str
    line: int
    key: str
    src: str
    note: str


def check_review(nonblank: list[tuple[int, str]], where: str, fails: list[str]) -> None:
    """The reviewer and the result of the review: the two lines right after the judge."""
    m = JUDGE.match(nonblank[1][1].strip())
    judge = m.group(1).strip() if m else ""
    head = [l.strip() for _, l in nonblank[2:4]]
    rv = REVIEWER.match(head[0]) if head else None
    rr = REVIEW_RESULT.match(head[1]) if len(head) > 1 else None
    if not rv or not rr:
        fails.append(f"{where}: the third and fourth lines must be '審核者：<reviewer>' and '審核結果：通過'")
        return
    who = rv.group(1).strip()
    if not who or who == "script":
        fails.append(f"{where}: reviewer {who!r} (a script is never a reviewer)")
    elif who == judge:
        fails.append(f"{where}: the reviewer {who!r} is the judge; another agent reviews a design")
    if rr.group(1).strip() != "通過":
        fails.append(f"{where}: review result {rr.group(1).strip()!r}, not 通過")


def read_claims(rec_dir: Path, fails: list[str]) -> list[Claim]:
    """The '## 紀錄對應' rows of every data record (the table format only; check 10 does the rest)."""
    out: list[Claim] = []
    d = rec_dir / "data"
    files = sorted(p for p in d.glob("*.md") if p.is_file() and p.name != "_index.md") if d.is_dir() else []
    for p in files:
        lines = [(n, l.rstrip("\r")) for n, l in enumerate(p.read_text(encoding="utf-8").split("\n"), 1)]
        table = table_rows(lines, CLAIM_HEAD, CLAIM_COLS, f"10. data/{p.name}", fails)
        for n, (key, src, note) in table or []:
            out.append(Claim(f"data/{p.name}", n, key, src, note))
    return out


def uint32_base(repo: Path = REPO, rev: str = UINT32_BASE) -> list[tuple[str, str]]:
    """Check 11's closed list: (name, address) of every file-scope uint32 object src/*.c defined at
    rev, the address being the label of that name in rev's Ghidra snapshot (labels.txt, default
    space); '' when rev's snapshot has no such label."""
    def git(*a: str) -> str:
        r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
        return r.stdout
    names = []
    for path in git("ls-tree", "-r", "--name-only", rev, "src").split():
        if path.endswith(".c"):
            t = git("show", f"{rev}:{path}")
            t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
            t = re.sub(r"//[^\n]*", " ", t)
            names.extend(UINT32_DEF.findall(t))
    where = {}
    for ln in git("show", f"{rev}:ghidra_snapshot/labels.txt").split("\n"):
        cells = [c.strip() for c in ln.split("|")]
        if ln.startswith("#") or len(cells) < 5 or "::" in cells[0]:
            continue
        where.setdefault(cells[4].split("::")[-1], cells[0])
    return sorted(((n, where.get(n, "")) for n in set(names)), key=lambda x: (x[1], x[0]))


def check_global_types(rec_dir: Path, fx: rollcall.Facts, blocks, labels: list[dict], src_ids: set[str],
                       reviewed: bool, complete: bool, repo: Path, fails: list[str],
                       mapped: frozenset = frozenset()) -> dict[str, str]:
    """Check 11. The '## 全域型別' rows of the data records: the type a judge decided for a global
    (address, src/ name, C type, asm basis). Returns address -> the record row holding it.
    mapped: the addresses with a '對應' label row; a global of the closed list at one of them is
    decided without a type row (src/ no longer has it as a global)."""
    out: dict[str, str] = {}
    d = rec_dir / "data"
    files = sorted(p for p in d.glob("*.md") if p.is_file() and p.name != "_index.md") if d.is_dir() else []
    names_at = collections.defaultdict(set)
    for r in labels:
        names_at[r["addr"]].add(r["name"])
    for p in files:
        lines = [(n, l.rstrip("\r")) for n, l in enumerate(p.read_text(encoding="utf-8").split("\n"), 1)]
        table = table_rows(lines, GTYPE_HEAD, GTYPE_COLS, f"11. data/{p.name}", fails)
        for n, (addr, name, ctype, basis) in table or []:
            where = f"11. data/{p.name} line {n}"
            if not re.fullmatch(r"[0-9a-f]{8}", addr):
                fails.append(f"{where}: address {addr!r} is not 8 lowercase hex digits")
                continue
            if not re.fullmatch(r"[A-Za-z_]\w*", name) or not ctype:
                fails.append(f"{where}: needs the global's src/ name and its C type")
                continue
            fails.extend(f"{where}: {e}" for e in basis_errors(basis, fx, blocks))
            if addr in out:
                fails.append(f"{where}: the global at {addr} is already typed in {out[addr]}")
                continue
            out[addr] = f"data/{p.name} line {n}"
            if reviewed:
                if name not in src_ids:
                    fails.append(f"{where}: {name} not in the code of src/")
                if name not in names_at.get(addr, set()):
                    fails.append(f"{where}: Ghidra has no label {name} at {addr} (labels {sorted(names_at.get(addr, []))})")
    if complete:
        for name, addr in uint32_base(repo):
            if not addr:
                fails.append(f"11. uint32 global {name} of {UINT32_BASE}: no label of that name in its Ghidra snapshot")
            elif addr not in out and addr not in mapped:
                fails.append(f"11. uint32 global {name} at {addr} (of {UINT32_BASE}): its type is decided in no data record")
    return out


def read_data_records(rec_dir: Path, fx: rollcall.Facts, blocks, fails: list[str],
                      reviewed: bool = True) -> list[Row]:
    rows: list[Row] = []
    d = rec_dir / "data"
    files = sorted(p for p in d.glob("*.md") if p.is_file() and p.name != "_index.md") if d.is_dir() else []
    seen: dict[tuple[str, str], str] = {}
    for p in files:
        where0 = f"2. data/{p.name}"
        lines = [(n, l.rstrip("\r")) for n, l in enumerate(p.read_text(encoding="utf-8").split("\n"), 1)]
        nonblank = [(n, l) for n, l in lines if l.strip()]
        if not nonblank or not nonblank[0][1].startswith("# ") or not nonblank[0][1][2:].strip():
            fails.append(f"{where0}: the first line must be '# <data object>'")
        if len(nonblank) < 2 or not re.match(r"^判斷者：", nonblank[1][1]):
            fails.append(f"{where0}: the second line must be '判斷者：<judge>'")
        else:
            check_judge(nonblank[1:2], where0, fails)
            if reviewed:
                check_review(nonblank, where0, fails)
        table = table_rows(lines, TABLE_HEAD, TABLE_COLS, where0, fails)
        if table is None:
            fails.append(f"{where0}: no section '## {TABLE_HEAD}'")
            continue
        for n, cells in table:
            where = f"{where0} line {n}"
            addr, label, disp, src, basis = cells
            ma = ADDR_CELL.match(addr)
            if not ma:
                fails.append(f"{where}: address {addr!r} is not 8 lowercase hex digits (with '<space>::' in an overlay)")
                continue
            if disp not in DISPOSITIONS:
                fails.append(f"{where}: disposition {disp!r} not in {list(DISPOSITIONS)}")
                continue
            kind, need_src = DISPOSITIONS[disp]
            md, mr = DAT_CELL.match(label), REF_CELL.match(label)
            ok_label = {"label": bool(label) and not md and not mr, "dat": bool(md), "ref": bool(mr),
                        "any_ref": bool(md or mr)}[kind]
            if not ok_label:
                fails.append(f"{where}: disposition {disp} does not apply to {label!r}")
                continue
            if md and (ma.group(1) or md.group(1) != ma.group(2)):
                fails.append(f"{where}: {label} is not the address {addr}")
                continue
            if mr and ma.group(1):
                fails.append(f"{where}: a reference row's address is the target in the default space, not {addr}")
                continue
            if need_src and not src:
                fails.append(f"{where}: disposition {disp} needs the src/ cell")
            fails.extend(f"{where}: {e}" for e in basis_errors(basis, fx, blocks))
            k = (addr, label)
            if k in seen:
                fails.append(f"{where}: {label} at {addr} already recorded in {seen[k]}")
                continue
            seen[k] = f"data/{p.name} line {n}"
            rows.append(Row(f"data/{p.name}", n, addr, label, disp, src, basis))
    return rows


def read_exceptions(rec_dir: Path, fx: rollcall.Facts, blocks, fails: list[str]) -> dict[str, str]:
    """defect id -> the exception record naming it."""
    out: dict[str, str] = {}
    d = rec_dir / "exceptions"
    files = sorted(p for p in d.glob("*.md") if p.is_file() and p.name != "_index.md") if d.is_dir() else []
    for p in files:
        where0 = f"7. exceptions/{p.name}"
        lines = [(n, l.rstrip("\r")) for n, l in enumerate(p.read_text(encoding="utf-8").split("\n"), 1)]
        table = table_rows(lines, EXC_HEAD, EXC_COLS, where0, fails)
        if table is None:
            continue                                   # an exception of another tool
        check_judge(lines, where0, fails)
        for n, (defect, basis) in table:
            where = f"{where0} line {n}"
            if not DEFECT.match(defect):
                fails.append(f"{where}: defect {defect!r} is not undef|long|cross:<M: key> or mid:<address>:<label>")
                continue
            fails.extend(f"{where}: {e}" for e in basis_errors(basis, fx, blocks))
            if defect in out:
                fails.append(f"{where}: defect {defect} already excepted in {out[defect]}")
                continue
            out[defect] = f"exceptions/{p.name}"
    return out


# ---------------------------------------------------------------------------------------------
# the data roll-call

@dataclass
class Result:
    dests: list[dict] = field(default_factory=list)
    defects: list[dict] = field(default_factory=list)
    rres: rollcall.Result | None = None
    claims: dict = field(default_factory=dict)
    vocab: int = 0
    vocab_claimed: int = 0
    gtypes: dict = field(default_factory=dict)
    gmapped: frozenset = frozenset()    # addresses with a '對應' label row (check 11)
    fails: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)


def fixup_closed(r: dict) -> bool:
    """The closed fact of a fix_off32_ label: the name, source ANALYSIS, an LE fixup exactly at its
    address."""
    return bool(FIXUP_LABEL.match(r["name"])) and r["source"] == "ANALYSIS" and r["fixup"] == "yes"


def defects_of(f: Facts) -> list[dict]:
    """Every defect of the data definitions (check 7), in address order."""
    fx = f.fx
    item_len = {i["addr"]: int(i["len"]) for i in f.dres.items if i["len"]}
    out = []
    per_key = collections.defaultdict(list)
    for x in f.dres.access:
        if x["via"] == "direct":
            per_key[x["key"]].append(x)
    for k in sorted(per_key, key=lambda k: (k[2:10], k)):
        xs = per_key[k]
        func = xs[0]["func"]
        past = [x for x in xs if x["item"] and int(x["ioff"], 16) + int(x["size"]) > item_len[x["item"]]]
        undef = [x for x in xs if not x["item"] and int(x["size"]) > 1]
        if past:
            x = past[0]
            out.append({"defect": f"long:{k}", "func": func,
                        "detail": f"{x['size']} bytes at {x['addr']} = item {x['item']} +{x['ioff']}, "
                                  f"length {item_len[x['item']]}"})
        if undef:
            x = undef[0]
            out.append({"defect": f"undef:{k}", "func": func,
                        "detail": f"{x['size']} bytes at {x['addr']}, outside the defined data (1-byte default unit)"})
        inner = sorted({i for r in fx.direct.get(k, []) for i in r["inner"].split(",") if i})
        if inner:
            out.append({"defect": f"cross:{k}", "func": func,
                        "detail": f"at {xs[0]['addr']}, holds {', '.join(inner)}"})
    for r in f.df["labels"]:
        if r["where"] == "data" and int(r["ioff"], 16) != 0 and not fixup_closed(r):
            out.append({"defect": f"mid:{r['addr']}:{r['name']}", "func": "",
                        "detail": f"inside item {r['item']} at +{r['ioff']}"})
    return out


def check_claims(claims: list[Claim], recs: dict[str, dict], headers: set[str], complete: bool,
                 fails: list[str]) -> dict[str, Claim]:
    """Check 10. Returns key -> the claim that owns it."""
    owner: dict[str, Claim] = {}
    seen: dict[tuple[str, str], int] = {}
    for c in claims:
        where = f"10. {c.file} line {c.line}"
        if (c.file, c.key) in seen:
            fails.append(f"{where}: {c.key} already listed on line {seen[(c.file, c.key)]}")
            continue
        seen[(c.file, c.key)] = c.line
        if c.key not in recs:
            fails.append(f"{where}: {c.key} is not the key of a classification record")
            continue
        if not c.src:
            fails.append(f"{where}: {c.key} has no src/ writing (write '{RELEASE}' when the object does not own it)")
            continue
        if c.src == RELEASE:
            if not c.note:
                fails.append(f"{where}: {c.key} is released without saying which object owns it")
            continue
        if "`" in c.src:
            fails.append(f"{where}: the src/ writing of {c.key} holds a backtick; write the code alone")
            continue
        missing = sorted(i for i in rollcall.target_identifiers(f"`{c.src}`")
                         if i not in headers and i not in rollcall.C_WORDS)
        if missing:
            fails.append(f"{where}: {c.key}: {', '.join(missing)} not in the headers of src/")
        if c.key in owner:
            o = owner[c.key]
            fails.append(f"{where}: {c.key} is also claimed by {o.file} line {o.line}")
            continue
        owner[c.key] = c
    if complete:
        for k, r in sorted(recs.items(), key=lambda kv: (kv[1]["_func"], kv[0])):
            if r["class"] in VOCAB_CLASSES and k not in owner:
                fails.append(f"10. {k} ({r['_func']}, {r['class']}): claimed by no data record")
    return owner


def data_rollcall(f: Facts, rec_dir: Path, src_ids: set[str] | None = None,
                  headers: set[str] | None = None, complete: bool = False,
                  reviewed: bool = True, repo: Path = REPO) -> Result:
    """complete: check 10 requires every key of the vocabulary classes to be claimed and check 11
    every uint32 global of the closed list to be decided; reviewed: every data record carries its
    review and its typed globals are applied (False while designs are being written); repo: the
    git repository holding check 11's base commit."""
    res = Result()
    fails = res.fails
    fx, df = f.fx, f.df
    blocks = de.blocks_of(df["blocks"])
    src_ids = rollcall.code_identifiers() if src_ids is None else src_ids

    # 1: upstream
    fails.extend(f"1. tools/data_evidence/: {x}" for x in f.dres.fails)
    rres = rollcall.rollcall(fx, rec_dir, set(), headers, overlap=True)
    res.rres = rres
    fails.extend(f"1. tools/rollcall/ check {x}" for x in rres.fails if x.startswith(("1.", "2.")))

    # 2: records
    rows = read_data_records(rec_dir, fx, blocks, fails, reviewed)
    by_key = {(r.addr, r.label): r for r in rows}

    # 3: labels
    present = {(r["addr"], r["name"]): r for r in df["labels"] if r["where"] != "code"}
    for r in df["labels"]:
        if r["where"] == "code":
            continue                                   # a code label, not a data label
        k = (r["addr"], r["name"])
        rec = by_key.get(k)
        dest, src = "", ""
        if fixup_closed(r):
            dest = "closed fact fix_off32_"
            if rec is not None:
                fails.append(f"3. {rec.file} line {rec.line}: {r['name']} at {r['addr']} is a fix_off32_ closed "
                             f"fact; closed facts are not recorded")
        elif rec is not None:
            dest, src = rec.disp, f"{rec.file} line {rec.line}"
        elif r["name"] in src_ids:
            dest = "src/ same name"
        else:
            fails.append(f"3. label {r['name']} at {r['addr']} ({r['where']}): no place -- not a name in src/ "
                         f"and no data record row")
        res.dests.append({"kind": "label", "addr": r["addr"], "label": r["name"], "place": r["where"],
                          "destination": dest or "none", "record": src})
    for rec in rows:
        kind = DISPOSITIONS[rec.disp][0]
        if kind != "label":
            continue
        where = f"3. {rec.file} line {rec.line}"
        lab = present.get((rec.addr, rec.label))
        if rec.disp == "刪除":
            if lab is not None:
                fails.append(f"{where}: {rec.label} at {rec.addr} is to be deleted but is still in Ghidra")
            continue
        if lab is None:
            fails.append(f"{where}: no label {rec.label} at {rec.addr} in Ghidra (stale row)")
            continue
        if rec.disp == "同名" and rec.label not in src_ids:
            fails.append(f"{where}: {rec.label} is recorded as a name of src/ but is in no code of src/")
        if rec.disp == "拆開" and lab["where"] == "data" and int(lab["ioff"], 16) != 0:
            fails.append(f"{where}: {rec.label} at {rec.addr} is to start its own item after the split but is "
                         f"still at +{lab['ioff']} of item {lab['item']}")

    # 4 / 5: unnamed addresses and unsupported references
    refs = [r for r in df["refs"] if "::" not in r["to"]]
    dat_targets = sorted({r["to"] for r in refs if r["to_dynamic"] == "yes" and r["to_symbol"].startswith("DAT_")
                          and r["to_where"] != "unmapped"})
    refs_to = collections.defaultdict(list)
    for r in refs:
        refs_to[r["to"]].append(r)
    for a in dat_targets:
        rec = by_key.get((a, f"DAT_{a}"))
        if rec is None:
            fails.append(f"4. DAT_{a}: an unnamed address with {len(refs_to[a])} references and no data record row")
        res.dests.append({"kind": "dat", "addr": a, "label": f"DAT_{a}", "place": refs_to[a][0]["to_where"],
                          "destination": rec.disp if rec else "none",
                          "record": f"{rec.file} line {rec.line}" if rec else ""})
    unsupported = {}
    for r in refs:
        if r["fixup"] == "no":
            unsupported.setdefault((r["to"], f"ref:{r['from']}"), r)
    for (a, lab), r in sorted(unsupported.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        rec = by_key.get((a, lab))
        if rec is None:
            fails.append(f"5. reference {r['from']} -> {a} ({r['type']}, from {r['from_func'] or r['from_kind']}): "
                         f"no LE fixup supports it and no data record row")
        res.dests.append({"kind": "ref", "addr": a, "label": lab, "place": r["to_where"],
                          "destination": rec.disp if rec else "none",
                          "record": f"{rec.file} line {rec.line}" if rec else ""})
    have_ref = {(r["to"], f"ref:{r['from']}") for r in refs}
    for rec in rows:
        where = f"4. {rec.file} line {rec.line}" if rec.label.startswith("DAT_") else f"5. {rec.file} line {rec.line}"
        if rec.disp == "取名":
            names = {r["name"] for r in df["labels"] if r["addr"] == rec.addr}
            if rec.src not in names:
                fails.append(f"{where}: {rec.label} is to be named {rec.src!r} but {rec.addr} has labels {sorted(names)}")
        elif rec.disp == "刪除引用" and rec.label.startswith("DAT_"):
            if refs_to.get(rec.addr):
                fails.append(f"{where}: the references to {rec.addr} are to be deleted but {len(refs_to[rec.addr])} remain")
        elif rec.disp == "刪除引用":
            if (rec.addr, rec.label) in have_ref:
                fails.append(f"{where}: reference {rec.label[4:]} -> {rec.addr} is to be deleted but is still in Ghidra")
        elif rec.disp == "保留引用":
            if (rec.addr, rec.label) not in unsupported:
                fails.append(f"{where}: no reference {rec.label[4:]} -> {rec.addr} without a supporting fixup "
                             f"(stale row)")

    # 6: fix_off32_ closed facts
    for r in df["labels"]:
        if fixup_closed(r):
            fails.append(f"6. {r['name']} at {r['addr']}: a fix_off32_ closed fact still in Ghidra")

    # 7: defects and exceptions
    exc = read_exceptions(rec_dir, fx, blocks, fails)
    defects = defects_of(f)
    ids = {d["defect"] for d in defects}
    for d in defects:
        d["exception"] = exc.get(d["defect"], "")
        if not d["exception"]:
            fails.append(f"7. defect {d['defect']}: {d['detail']}; no exception record")
    for x in sorted(set(exc) - ids):
        fails.append(f"7. {exc[x]}: defect {x} is not a current defect (stale exception)")
    res.defects = defects

    # 8: overlap
    fails.extend(f"8. tools/rollcall/ check {x}" for x in rres.fails if "overlaps the closed fact" in x)

    # 9: direct-address keys that are not closed facts need a classification record
    for k, r in fx.addr.items():
        if k.startswith("M:") and r["via"] == "direct" and k not in rres.closed and k not in rres.recs:
            fails.append(f"9. {k} ({r['func']}): a direct address that is not a closed fact, with no "
                         f"classification record")

    # 10: record claims
    hdr = rollcall.header_identifiers() if headers is None else headers
    res.claims = check_claims(read_claims(rec_dir, fails), rres.recs, hdr, complete, fails)
    res.vocab = sum(1 for r in rres.recs.values() if r["class"] in VOCAB_CLASSES)
    res.vocab_claimed = sum(1 for k, r in rres.recs.items() if r["class"] in VOCAB_CLASSES and k in res.claims)

    # 11: global types
    res.gmapped = frozenset(r.addr for r in rows if r.disp == "對應")
    res.gtypes = check_global_types(rec_dir, fx, blocks, df["labels"], src_ids, reviewed, complete, repo, fails,
                                    res.gmapped)

    report(res, f, rec_dir)
    return res


# ---------------------------------------------------------------------------------------------
# output

def report(res: Result, f: Facts, rec_dir: Path) -> None:
    def out(s: str = "") -> None:
        res.lines.append(s)
    out(f"collection: {f.summary}")
    out(f"records: {rec_dir.relative_to(REPO).as_posix() if rec_dir.is_relative_to(REPO) else rec_dir.as_posix()}")
    out()
    nfix = sum(1 for r in f.df["labels"] if fixup_closed(r))
    nfix_code = sum(1 for r in f.df["labels"] if fixup_closed(r) and r["where"] == "code")
    out(f"fix_off32_ closed facts {nfix}: {nfix - nfix_code} data labels, {nfix_code} at instruction starts "
        f"(code labels, outside the label rows below; check 6 counts all)")
    for kind in ("label", "dat", "ref"):
        ds = [d for d in res.dests if d["kind"] == kind]
        c = collections.Counter(d["destination"] for d in ds)
        out(f"{kind:5} {len(ds):6}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    out()
    c = collections.Counter(d["defect"].split(":")[0] for d in res.defects)
    out(f"data-definition defects {len(res.defects)}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items()))
        + f"; with an exception {sum(1 for d in res.defects if d['exception'])}")
    ov = res.rres.overlaps if res.rres else []
    out(f"classification records overlapping a direct-address closed fact {len(ov)}, naming its object "
        f"{sum(1 for o in ov if o['named'])}")
    out(f"claimed classification records {len(res.claims)}; vocabulary-class records {res.vocab}, "
        f"claimed {res.vocab_claimed}")
    out(f"globals with a decided type {len(res.gtypes)}")
    out()
    by = collections.Counter(x.split(".")[0] for x in res.fails)
    out(f"failures {len(res.fails)}" + (" (by check: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items(), key=lambda kv: int(kv[0]))) + "; all in failures.txt)" if res.fails else ""))
    shown = collections.Counter()
    for x in res.fails:
        n = x.split(".")[0]
        shown[n] += 1
        if shown[n] <= 10:
            out("  FAIL " + x)
        elif shown[n] == 11:
            out(f"  ... {by[n] - 10} more failures of check {n}")


def write_all(res: Result, f: Facts, out: Path) -> None:
    rollcall.write_tsv(res.dests, DEST_COLS, out / "destinations.tsv")
    rollcall.write_tsv(res.defects, DEFECT_COLS, out / "defects.tsv")
    (out / "failures.txt").write_text("".join(x + "\n" for x in res.fails), encoding="utf-8", newline="\n")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")
    ddir = out / "data_evidence"
    ddir.mkdir(parents=True, exist_ok=True)
    de.write_all(f.dres, ddir)
    rollcall.write_all(res.rres, f.fx, out / "rollcall")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--records", type=Path, default=RECORDS, help="records directory (default rebuild_info/records)")
    ap.add_argument("--out", type=Path, default=WORK, help="output directory inside workspace/ (emptied first)")
    ap.add_argument("--complete", action="store_true",
                    help="check 10: every key of the vocabulary classes is claimed by a data record; "
                         "check 11: every uint32 global of the closed list is decided")
    a = ap.parse_args(argv)
    out = de.inside_workspace(a.out)
    f = load(out, collect_fresh(out))
    res = data_rollcall(f, a.records.resolve(), complete=a.complete)
    write_all(res, f, out)
    sys.stdout.write("\n".join(res.lines) + "\n")
    print(f"wrote {out / 'report.txt'}, failures.txt, destinations.tsv, defects.tsv, data_evidence/")
    return 1 if res.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

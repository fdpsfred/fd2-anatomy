"""Data evidence list: which instructions access each data item, from which byte, how many bytes.

    python tools/data_evidence/data_evidence.py [--out DIR]

Collects afresh into the emptied output directory (default workspace/data_evidence/): the universe
and the evidence of tools/evidence/ (into DIR/evidence/) and DataFacts.java in the live Ghidra
(FD2.LE open, Ghidra MCP on 127.0.0.1:8089, into DIR/facts/). Joins every access to the data item
holding it, checks the facts and writes items.tsv, access.tsv and report.txt. Exit 1 when any check
fails. The output columns are listed in tools/data_evidence/_index.md; their meaning, the rules and
the checks are in tools/data_evidence/fields.md.

Nothing here decides what a datum is, how long it is, where it ends or where a label belongs: the
type, length, boundary and name of a data item are the judge's decisions. Every column is an
instruction, listing, symbol-table, reference or load-format fact.

Checks:
  1. tools/evidence/ (and the universe) pass their own checks;
  2. the facts of DataFacts.java are well formed: the items do not overlap and each lies in one
     memory block; every label row's place (data / undef / insn / code / unmapped, holding item and
     offset) agrees with the items and the blocks; every fixup row's site does too;
  3. DataFacts.java and tools/evidence/ agree on every direct access of a game instruction: the
     defined data item holding the address (start, length, type, primary symbol), and every label
     DataFacts.java lists at the address is among the symbols of tools/evidence/;
  4. every reference into an overlay space (the LE loader's copy of the file) has its source at an
     LE fixup site, so it is a product of the load format and not an operand of the program.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("universe", "evidence"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import evidence  # noqa: E402
import universe  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

SCRIPT = REPO / "tools" / "data_evidence" / "DataFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "data_evidence"
FACT_FILES = ("items", "labels", "refs", "fixups", "blocks")
GAME = re.compile(r"^(fd2_.*|main)$")
ITEM_FIELD = re.compile(r"^(.*)@([0-9a-f]{8})\+0x([0-9a-f]+)/0x([0-9a-f]+):(.*)$")

ITEM_COLS = ("addr", "len", "type", "name", "func", "labels", "direct_r", "direct_w", "register", "lea", "imm",
             "ref", "ptr", "funcs")
ACCESS_COLS = ("addr", "item", "ioff", "size", "dir", "via", "key", "func", "from", "form", "text")


# ---------------------------------------------------------------------------------------------
# collection

def post_script(args: str, program: str = universe.PROGRAM, timeout: int = 900) -> dict:
    """Raw JSON response of running DataFacts.java with args on program (the program goes in the
    query string: the server ignores a "program" key in the JSON body)."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{universe.GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("data_evidence"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def inside_workspace(d: Path) -> Path:
    d = d.resolve()
    if not d.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {d}")
    return d


def run_facts(out_dir: Path) -> str:
    """Runs DataFacts.java into out_dir (emptied first, inside workspace/); returns its summary
    line. Raises when the script did not run on FD2.LE, did not complete or wrote no fact file."""
    out_dir = inside_workspace(out_dir)
    shutil.rmtree(out_dir, ignore_errors=True)
    resp = post_script(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == universe.PROGRAM):
        raise RuntimeError(f"script did not run on {universe.PROGRAM}: {console[:400]}")
    done = re.search(r"^(items=\d+ labels=\d+ refs=\d+ fixups=\d+ blocks=\d+)", console, re.M)
    if not resp.get("success") or not done:
        raise RuntimeError(f"fact script did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / f"{name}.tsv").is_file():
            raise RuntimeError(f"fact script wrote no {name}.tsv: {console[-1500:]}")
    return done.group(1)


def read_tsv(p: Path) -> list[dict]:
    """Rows of a tab-separated file with a header line; no quoting (a cell may hold '"')."""
    lines = p.read_text(encoding="utf-8").split("\n")
    head = lines[0].split("\t")
    out = []
    for l in lines[1:]:
        if l == "":
            continue
        cells = l.split("\t")
        if len(cells) != len(head):
            raise ValueError(f"{p}: {len(cells)} cells, not {len(head)}: {l[:120]!r}")
        out.append(dict(zip(head, cells)))
    return out


def read_facts(d: Path) -> dict[str, list[dict]]:
    return {name: read_tsv(d / f"{name}.tsv") for name in FACT_FILES}


def collect_fresh(out: Path) -> tuple[list[str], str, str]:
    """Empties out, collects tools/evidence/ into out/evidence (with its own fresh universe) and
    DataFacts.java into out/facts. Returns the universe check failures and both summaries."""
    out = inside_workspace(out)
    shutil.rmtree(out, ignore_errors=True)
    efails, esummary = evidence.collect_fresh(out / "evidence")
    dsummary = run_facts(out / "facts")
    return efails, esummary, dsummary


def load_evidence(ev_dir: Path, efails: list[str], esummary: str) -> tuple[dict, evidence.Result]:
    """Runs the checks of tools/evidence/ on what its collection wrote and writes its files;
    returns its facts and the joined result."""
    ef = evidence.read_facts(ev_dir)
    eres = evidence.join(ef, efails, esummary)
    evidence.write_all(eres, ev_dir)
    return ef, eres


# ---------------------------------------------------------------------------------------------
# addresses

def addr_key(s: str) -> tuple[str, int]:
    """(space, offset) of an address as written by DataFacts.java: '' for the default space."""
    if "::" in s:
        sp, h = s.split("::")
        return sp, int(h, 16)
    return "", int(s, 16)


@dataclass
class Item:
    space: str
    start: int
    length: int
    type: str
    name: str
    func: str

    @property
    def addr(self) -> str:
        h = f"{self.start:08x}"
        return f"{self.space}::{h}" if self.space else h


class Items:
    """The defined data items of one program, searchable by address."""

    def __init__(self, rows: list[dict]):
        self.by_space: dict[str, list[Item]] = collections.defaultdict(list)
        for r in rows:
            sp, a = addr_key(r["addr"])
            self.by_space[sp].append(Item(sp, a, int(r["len"]), r["type"], r["name"], r["func"]))
        for v in self.by_space.values():
            v.sort(key=lambda i: i.start)
        self.starts = {sp: [i.start for i in v] for sp, v in self.by_space.items()}

    def containing(self, space: str, a: int) -> Item | None:
        v = self.by_space.get(space, [])
        k = bisect.bisect_right(self.starts.get(space, []), a) - 1
        if k >= 0 and v[k].start <= a < v[k].start + v[k].length:
            return v[k]
        return None

    def all(self) -> list[Item]:
        return [i for sp in sorted(self.by_space) for i in self.by_space[sp]]


def blocks_of(rows: list[dict]) -> list[tuple[str, int, int]]:
    return [(addr_key(r["start"])[0], addr_key(r["start"])[1], addr_key(r["end"])[1]) for r in rows]


def in_block(blocks, space: str, a: int) -> bool:
    return any(sp == space and lo <= a <= hi for sp, lo, hi in blocks)


# ---------------------------------------------------------------------------------------------
# joining

@dataclass
class Result:
    items: list[dict] = field(default_factory=list)
    access: list[dict] = field(default_factory=list)
    fails: list[str] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    summary: str = ""


def check_facts(df: dict[str, list[dict]], items: Items, fails: list[str]) -> None:
    """Check 2."""
    blocks = blocks_of(df["blocks"])
    for sp, v in items.by_space.items():
        for x, y in zip(v, v[1:]):
            if x.start + x.length > y.start:
                fails.append(f"2. items {x.addr} (length {x.length}) and {y.addr} overlap")
        for x in v:
            if not any(s == sp and lo <= x.start and x.start + x.length - 1 <= hi for s, lo, hi in blocks):
                fails.append(f"2. item {x.addr} (length {x.length}) does not lie in one memory block")

    def place(what: str, row: dict, addr: str) -> None:
        sp, a = addr_key(addr)
        it = items.containing(sp, a)
        if row["where"] == "data":
            if it is None or row["item"] != it.addr or int(row["ioff"], 16) != a - it.start:
                fails.append(f"2. {what} at {addr}: place data {row['item']}+{row['ioff']} disagrees with the items")
        elif it is not None:
            fails.append(f"2. {what} at {addr}: place {row['where']} but inside item {it.addr}")
        elif row["where"] == "unmapped" and in_block(blocks, sp, a):
            fails.append(f"2. {what} at {addr}: place unmapped but inside a memory block")
        elif row["where"] in ("undef", "insn", "code") and not in_block(blocks, sp, a):
            fails.append(f"2. {what} at {addr}: place {row['where']} but in no memory block")
        elif row["where"] not in ("data", "undef", "insn", "code", "unmapped"):
            fails.append(f"2. {what} at {addr}: unknown place {row['where']!r}")
    for r in df["labels"]:
        place(f"label {r['name']}", r, r["addr"])
    for r in df["fixups"]:
        place("fixup", r, r["site"])


def direct_item_field(it: Item | None, a: int) -> str:
    """The item column of tools/evidence/ for an access at a (EvidenceFacts.java's format)."""
    if it is None:
        return ""
    return f"{it.name}@{it.start:08x}+0x{a - it.start:x}/0x{it.length:x}:{it.type}"


def join(ef: dict[str, list[dict]], eres: evidence.Result, df: dict[str, list[dict]], summary: str = "") -> Result:
    res = Result(summary=summary)
    fails = res.fails
    fails.extend(f"1. tools/evidence/: {x}" for x in eres.fails)
    items = Items(df["items"])
    check_facts(df, items, fails)
    blocks = blocks_of(df["blocks"])
    stored = collections.defaultdict(list)
    for r in df["labels"]:
        stored[r["addr"]].append(r["name"])

    acc: list[dict] = []

    def add(target_space: str, target: int, size: str, dir_: str, via: str, key: str, func: str, frm: str,
            form: str, text: str) -> None:
        it = items.containing(target_space, target)
        h = f"{target:08x}"
        acc.append({"addr": f"{target_space}::{h}" if target_space else h, "item": it.addr if it else "",
                    "ioff": f"0x{target - it.start:x}" if it else "", "size": size, "dir": dir_, "via": via,
                    "key": key, "func": func, "from": frm, "form": form, "text": text})

    # direct accesses of game instructions (check 3 against tools/evidence/)
    for r in ef["addr_raw"]:
        if r["kind"] not in ("ABSR", "ABSW"):
            continue
        a = int(r["addr"], 16)
        it = items.containing("", a)
        want = direct_item_field(it, a)
        m = ITEM_FIELD.match(r["item"])
        # outside the defined data, tools/evidence/ names Ghidra's default 1-byte undefined unit
        default_unit = it is None and m is not None and m.group(2) == r["addr"] and m.group(3) == "0" \
            and m.group(4) == "1" and m.group(5) == "undefined"
        if r["item"] != want and not default_unit:
            fails.append(f"3. {r['instr']}: tools/evidence/ item {r['item']!r}, DataFacts.java {want!r}")
        ev_labels = sorted(x for x in r["labels"].split(",") if x)
        df_labels = sorted(stored.get(r["addr"], []))
        # tools/evidence/ lists every stored symbol (functions too); DataFacts.java the labels
        if not set(df_labels) <= set(ev_labels):
            fails.append(f"3. {r['instr']}: labels at {r['addr']} {df_labels} not among tools/evidence/'s {ev_labels}")
        d = "R" if r["kind"] == "ABSR" else "W"
        add("", a, r["size"], d, "direct", f"M:{r['instr']}:{d}", r["func"], r["instr"], r["form"], r["text"])

    # register and LEA forms with one static address (A term, coefficient 1, no stack)
    for r in ef["addr_raw"]:
        if r["kind"] not in ("LOAD", "STORE", "DISP"):
            continue
        p = evidence.parse_form(r["form"]) if " | " not in r["form"] else None
        if p is None:
            continue
        terms, _c = p
        a_terms = [t for t in terms if t.startswith("A:")]
        if len(a_terms) != 1 or terms[a_terms[0]] != 1 or "STK" in terms:
            continue
        a = int(a_terms[0][2:], 16)
        if r["kind"] == "DISP":
            add("", a, "", "A", "lea", f"D:{r['instr']}:{r['ord']}", r["func"], r["instr"], r["form"], r["text"])
        else:
            d = "R" if r["kind"] == "LOAD" else "W"
            add("", a, r["size"], d, "register", f"M:{r['instr']}:{d}", r["func"], r["instr"], r["form"], r["text"])

    # fixup immediates: the address of a datum taken as a value
    target_where = {r["stored"]: r["twhere"] for r in df["fixups"] if r["stored"]}
    for r in eres.imm:
        if r["fact"] != "fact_fixup":
            continue
        a = int(r["value"], 16)
        if target_where.get(f"{a:08x}") not in ("data", "undef"):
            continue                                   # the address of code, not of a datum
        add("", a, "", "A", "imm", r["key"], r["func"], r["instr"], "", r["text"])

    # references of instructions outside the game functions, and unsupported game references
    for r in df["refs"]:
        sp, a = addr_key(r["to"])
        if sp or r["from_kind"] != "insn":
            continue
        game = bool(GAME.match(r["from_func"]))
        if game and r["fixup"] == "yes":
            continue                                   # an operand already in the universe's keys
        add("", a, "", r["type"], "ref-unsupported" if game else "ref", "", r["from_func"], r["from"], "", "")

    # pointers stored in data (LE fixups outside the instructions)
    for r in df["fixups"]:
        if r["where"] in ("insn", "code") or r["twhere"] not in ("data", "undef"):
            continue
        add("", int(r["stored"], 16), "", "P", "ptr", "", "", r["site"], "", "")

    # 4: overlay references come from fixup sites
    for r in df["refs"]:
        if "::" in r["to"] and r["from_site"] != "yes":
            fails.append(f"4. reference {r['from']} -> {r['to']} ({r['type']}, {r['source']}) into an overlay "
                         f"space does not start at an LE fixup site")

    acc.sort(key=lambda x: (addr_key(x["addr"]), x["via"], addr_key(x["from"]) if x["from"] else ("", -1), x["key"]))
    res.access = acc
    res.items = item_rows(items, df, acc)
    report(res, df)
    return res


def item_rows(items: Items, df: dict[str, list[dict]], acc: list[dict]) -> list[dict]:
    """One row per defined data item, then one per address outside the items that a label or an
    access names."""
    by_item = collections.defaultdict(list)
    loose = collections.defaultdict(list)
    for x in acc:
        (by_item[x["item"]] if x["item"] else loose[x["addr"]]).append(x)
    labels_in = collections.defaultdict(list)
    loose_labels = collections.defaultdict(list)
    for r in df["labels"]:
        if r["where"] == "data":
            labels_in[r["item"]].append(f"{r['name']}@+{int(r['ioff'], 16)}")
        elif r["where"] not in ("insn", "code"):       # a label on an instruction is not a datum's
            loose_labels[r["addr"]].append(f"{r['name']}@+0")

    def summary(xs: list[dict]) -> dict:
        c = collections.Counter(x["via"] for x in xs)
        dr = sum(1 for x in xs if x["via"] == "direct" and x["dir"] == "R")
        dw = sum(1 for x in xs if x["via"] == "direct" and x["dir"] == "W")
        return {"direct_r": str(dr), "direct_w": str(dw), "register": str(c["register"]), "lea": str(c["lea"]),
                "imm": str(c["imm"]), "ref": str(c["ref"] + c["ref-unsupported"]), "ptr": str(c["ptr"]),
                "funcs": ",".join(sorted({x["func"] for x in xs if x["func"]}))}
    out = []
    for it in items.all():
        out.append(dict({"addr": it.addr, "len": str(it.length), "type": it.type, "name": it.name, "func": it.func,
                         "labels": ",".join(labels_in.get(it.addr, []))}, **summary(by_item.get(it.addr, []))))
    for a in sorted(set(loose) | set(loose_labels), key=addr_key):
        out.append(dict({"addr": a, "len": "", "type": "", "name": "", "func": "",
                         "labels": ",".join(loose_labels.get(a, []))}, **summary(loose.get(a, []))))
    return out


def report(res: Result, df: dict[str, list[dict]]) -> None:
    def out(s: str = "") -> None:
        res.lines.append(s)
    out(f"collection: {res.summary}")
    out()
    nd = sum(1 for i in res.items if i["len"])
    out(f"defined data items {nd}; addresses outside the items named by a label or an access "
        f"{len(res.items) - nd}")
    out(f"labels {len(df['labels'])} by place: " + ", ".join(
        f"{k} {v}" for k, v in sorted(collections.Counter(r["where"] for r in df["labels"]).items())))
    out()
    out("accesses by kind:")
    for v, n in sorted(collections.Counter(x["via"] for x in res.access).items()):
        no = sum(1 for x in res.access if x["via"] == v and not x["item"])
        out(f"  {v:16} {n:6}  outside any defined item {no}")
    direct = [x for x in res.access if x["via"] == "direct"]
    length = {i["addr"]: int(i["len"]) for i in res.items if i["len"]}
    past = [x for x in direct if x["item"] and int(x["ioff"], 16) + int(x["size"]) > length[x["item"]]]
    out()
    out(f"direct accesses of game instructions {len(direct)}: inside one item "
        f"{sum(1 for x in direct if x['item']) - len(past)}, running past the item's end {len(past)}, "
        f"outside any defined item {sum(1 for x in direct if not x['item'])}")
    ov = sum(1 for r in df["refs"] if "::" in r["to"])
    out(f"references into an overlay space (from LE fixup sites, load-format products) {ov}")
    out()
    out(f"failures {len(res.fails)}")
    for f in res.fails:
        out("  FAIL " + f)


def write_tsv(rows: list[dict], cols: tuple[str, ...], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(r[c] for c in cols) + "\n")


def write_all(res: Result, out: Path) -> None:
    write_tsv(res.items, ITEM_COLS, out / "items.tsv")
    write_tsv(res.access, ACCESS_COLS, out / "access.tsv")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")


def build(out: Path, efails: list[str], esummary: str, dsummary: str) -> Result:
    """Joins what collect_fresh wrote under out (evidence/, facts/)."""
    ef, eres = load_evidence(out / "evidence", efails, esummary)
    return join(ef, eres, read_facts(out / "facts"), f"{esummary}; {dsummary}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK, help="output directory inside workspace/ (emptied first)")
    a = ap.parse_args(argv)
    out = inside_workspace(a.out)
    res = build(out, *collect_fresh(out))
    write_all(res, out)
    sys.stdout.write("\n".join(res.lines) + "\n")
    print(f"wrote {out / 'items.tsv'}, access.tsv, report.txt")
    return 1 if res.fails else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

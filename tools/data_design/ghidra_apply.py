"""The Ghidra side of one applied data-object design, from closed facts, in one transaction.

    python tools/data_design/ghidra_apply.py --unit U [--base REV] [--dry] [--hand-done]

The applier edits src/ only. This tool turns the unit's design record
(rebuild_info/records/data/U.md) and the headers of src/ into an operation list and has
GhidraApply.java execute it on the open FD2.LE inside one transaction: every operation succeeds
and the transaction is committed, or nothing is changed. It decides nothing; what it cannot express
is listed before anything is done (exit 2), for the applier to do by hand through MCP. It never
saves the program (unit.py commit does).

The operations, in this order:

- types: every struct, union and enum of src/include/*.h whose resolved definition (layout, member
  names and types, enum values, header) differs between REV (default HEAD) and the working tree is
  created in /fd2/<header stem> or changed in place to the header's layout, so that the data and
  signatures using it follow. The layout is the one tools/ghidra_align/ computes. An enum gets the
  size of the integers annotated with it (/* enum X */, ADR 0002); an enum annotated nowhere keeps
  its Ghidra size, or, when new, gets the smallest size holding its values.
- labels and references: the rows of '## Ghidra 標籤' by disposition: 刪除 deletes the label, 取名
  creates the name of the src/ cell, 刪除引用 deletes the references to a DAT_ address or the one
  reference of a ref: row. 同名, 對應, 外部 and 保留引用 need nothing.
- globals: every row of '## 全域型別' gets its type applied at its address and its name as the
  label there. The type is the row's C type; when src/ declares the global, the declaration (which
  carries the enum annotation) must agree with it. A 拆開 row lets the type at its address cut the
  data item around it; its type is the row of '## 全域型別' at that address, else the src/
  declaration of the label's name (or of the identifier in its src/ cell).
- signatures: the parameters and returns annotated /* enum X */ in the src/ definition get the
  enum type of that size, for the functions whose prototype differs between REV and the working
  tree and those annotated with an enum that changed.

Every operation compares before it changes, so a second run changes nothing. The run is two calls
of GhidraApply.java: a trial that executes everything, reports what would change and every
operation that fails, and is always rolled back; then, unless --dry or nothing would change, the
real one. '### 手動' under '## 套用' of the record lists what the applier does by hand; its item
count is printed (counted, not read). Once the applier has done by hand what this tool cannot
express and listed it there, --hand-done lets the rest be applied: the inexpressible items are
still all printed, then skipped, provided the record lists at least as many manual items as are
skipped (else exit 2). The notes of a run say what the applier has to put back by hand (the
comment of a renamed member).

Ghidra with FD2.LE open, Ghidra MCP on 127.0.0.1:8089. Output in
workspace/data_design/ghidra_apply/<unit>/ (emptied first): ops.json, the src/ of REV, the result
files. Exit 0 applied or nothing to do; 1 the real run failed and was rolled back; 2 problems,
nothing done; 3 applied, but the real run's changes are not the trial's (someone has to look).
"""
from __future__ import annotations

import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unit as U  # noqa: E402

REPO = U.REPO
sys.path.insert(0, str(REPO / "tools" / "ghidra_align"))
import ghidra_align as ga  # noqa: E402

dr = U.dr
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "data_design" / "ghidra_apply"
SCRIPT = HERE / "GhidraApply.java"
PROGRAM = dr.rollcall.universe.PROGRAM
APPLY_HEAD = "套用"
MANUAL_HEAD = "手動"
IDENT = re.compile(r"[A-Za-z_]\w*")
ANNOTATED = re.compile(r"([su])(\d+)\{(\w+)\}")
LIST_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+\S")
LIST_MARKER = re.compile(r"^(?:(?:[-*+]|\d+[.)])\s+)+")
# a list item that only says there is none ('- 無', '- 無。…'): not a manual item
NONE_ITEM = re.compile(r"^無(?:$|[。，、；：.,;:（( ])")
NO_ACTION = ("同名", "對應", "外部", "保留引用")


class Inexpressible(Exception):
    """Something this tool does not turn into operations; the message says what and why."""


@dataclass
class Plan:
    ops: list = field(default_factory=list)
    problems: list = field(default_factory=list)   # what cannot be expressed: nothing is done
    notes: list = field(default_factory=list)
    manual: int = 0
    categories: dict = field(default_factory=dict)

    def document(self) -> dict:
        return {"program": PROGRAM, "categories": self.categories, "ops": self.ops}


# ---------------------------------------------------------------------------------------------
# src/ at a revision

def src_at(rev: str, dst: Path, repo: Path = REPO) -> Path:
    """The .c and .h files of src/ as committed in rev, written under dst (inside workspace/);
    returns dst/src."""
    dst = dst.resolve()
    if not dst.is_relative_to(WORKSPACE):
        raise ValueError(f"the src/ of a revision is written inside {WORKSPACE}: {dst}")
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "-q", f"{rev}^{{commit}}"],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"--base {rev!r} is not a commit")
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", r.stdout.strip(), "src"],
                         capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if m.isfile() and m.name.endswith((".c", ".h")):
                p = dst / m.name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(t.extractfile(m).read())
    return dst / "src"


# ---------------------------------------------------------------------------------------------
# types

def header_types(src: ga.Src, root: Path) -> dict[str, ga.SrcType]:
    """The structs, unions and enums defined in <root>/include/*.h, by name."""
    rel = root.resolve().relative_to(REPO).as_posix() + "/include/"
    return {n: ts[0] for n, ts in src.types.types.items()
            if ts[0].path.startswith(rel) and "/" not in ts[0].path[len(rel):]}


def type_signature(src: ga.Src, name: str) -> tuple:
    """The resolved definition of a src/ type: kind, header file, and the layout (struct, union) or
    the member values (enum); ("error", message) in place of what is not computed."""
    st = src.types
    ts = st.types[name]
    t = ts[0]
    if len({(x.kind, x.category, x.pack, tuple(y.text for y in ga.code(x.body))) for x in ts}) > 1:
        return (t.kind, Path(t.path).name, ("error", "definitions differ: "
                                            + ", ".join(f"{Path(x.path).name}:{x.line}" for x in ts)))
    try:
        if t.kind == "enum":
            vals = st.enum_values(name)
            bad = [m for m, v, _ in vals if v is None]
            if bad:
                raise ga.NotConst(f"value of {bad[0]} not evaluated")
            body = ("enum", tuple((m, v) for m, v, _ in vals))
        else:
            lay = st.layout(name)
            body = ("layout", lay.size, tuple(lay.fields))
    except (ga.NotConst, ga.LayoutError) as e:
        body = ("error", str(e))
    return (t.kind, Path(t.path).name, body)


def changed_types(work: ga.Src, work_root: Path, base: ga.Src, base_root: Path) -> tuple[list[str], list[str]]:
    """Names of the header types whose resolved definition is new or differs from the base, and of
    those the base has and the working tree no longer has."""
    w, b = header_types(work, work_root), header_types(base, base_root)
    changed = sorted(n for n in w if n not in b or type_signature(work, n) != type_signature(base, n))
    return changed, sorted(n for n in b if n not in w)


def enum_widths(src: ga.Src) -> dict[str, set[tuple[str, int]]]:
    """enum name -> the (signedness, size) of every integer annotated with it: struct and union
    members, globals, and the parameters and returns of the function definitions."""
    st = src.types
    descs: list[str] = []
    for ts in st.types.values():
        if ts[0].kind != "enum":
            descs += [f.desc for f in st.fields(ts[0])]
    descs += [g.desc for gs in st.globals.values() for g in gs]
    for ds in src.defs.values():
        for d in ds:
            descs += [d.ret] + [p.type for p in d.params]
    out: dict[str, set] = {}
    for d in descs:
        if "unparsed:" in d:
            continue
        for sign, n, name in ANNOTATED.findall(d):
            out.setdefault(name, set()).add((sign, int(n)))
    return out


def minimal_enum_size(values: list[int]) -> int:
    """The size Watcom gives an enum: the smallest integer type holding its values
    (rebuild_info/equivalence/watcom_abi.md)."""
    lo, hi = min(values, default=0), max(values, default=0)
    for n in (1, 2):
        if (lo >= 0 and hi < 1 << 8 * n) or (lo >= -(1 << 8 * n - 1) and hi < 1 << 8 * n - 1):
            return n
    return 4


def function_type(desc: str) -> Inexpressible:
    """GhidraApply.java builds no function types (tools/data_design/_index.md, what the script does
    not do): a descriptor that holds one is reported before any Ghidra call, so that --hand-done
    counts it."""
    return Inexpressible(f"a function type in {desc}: this tool builds no function (pointer) types; "
                         f"type the global and set its name by hand ('### {MANUAL_HEAD}')")


def ghidra_desc(desc: str) -> str:
    """A src/ descriptor as the target descriptor GhidraApply.java takes: an integer annotated
    with an enum becomes enum:<name>:<size>. Raises Inexpressible for what has no Ghidra type."""
    if "unparsed:" in desc:
        if "fn(" in desc:       # done by hand whatever its parameter types are (size_t of a library function)
            raise function_type(desc)
        raise Inexpressible(f"type not resolved: {desc}")
    try:
        tree = ga.parse_desc(desc)
    except ValueError as e:
        raise Inexpressible(str(e)) from e

    def text(t: tuple) -> str:
        if t[0] == "ptr":
            return f"ptr({text(t[1])})"
        if t[0] == "arr":
            if not t[2].isdigit() or int(t[2]) == 0:
                raise Inexpressible(f"array without an element count in {desc}")
            return f"arr({text(t[1])},{t[2]})"
        if t[0] == "fn":
            raise function_type(desc)
        if t[0] != "leaf":
            raise Inexpressible(f"{t[0]} in {desc}")
        m = ANNOTATED.fullmatch(t[1])
        if m:
            return f"enum:{m.group(3)}:{m.group(2)}"
        if t[1].startswith("enum:"):
            raise Inexpressible(f"{t[1]} as a storage type (ADR 0002 stores enum values in a fixed-width integer)")
        return t[1]
    return text(tree)


def by_value(desc: str) -> set[str]:
    """Names of the structs and unions a descriptor holds by value."""
    out: set[str] = set()

    def walk(t: tuple) -> None:
        if t[0] == "arr":
            walk(t[1])
        elif t[0] == "leaf":
            m = re.fullmatch(r"(?:struct|union):(\w+)", t[1])
            if m:
                out.add(m.group(1))
    walk(ga.parse_desc(desc))
    return out


def type_ops(work: ga.Src, names: list[str], plan: Plan) -> None:
    """The operations of the changed types: enums first, then structs and unions with every type
    held by value before its holder."""
    st = work.types
    widths = enum_widths(work)
    composites: dict[str, dict] = {}
    for name in names:
        t = st.types[name][0]
        where = f"{Path(t.path).name}:{t.line}"
        kind, _, body = type_signature(work, name)
        if body[0] == "error":
            plan.problems.append(f"type {name} ({where}): {body[1]}")
            continue
        if kind == "enum":
            used = widths.get(name, set())
            sizes = sorted({n for _, n in used})
            if len(sizes) > 1:
                plan.problems.append(f"enum {name} ({where}): annotated on integers of {sizes} bytes; a Ghidra "
                                     "enum has one size")
                continue
            values = [v for _, v in body[1]]
            plan.ops.append({"op": "enum", "source": where, "name": name, "category": t.category,
                             "size": sizes[0] if sizes else minimal_enum_size(values), "size_fixed": bool(sizes),
                             "members": [{"name": m, "value": v} for m, v in body[1]]})
            continue
        try:
            fields = [{"offset": off, "size": size, "name": fname, "type": ghidra_desc(fdesc)}
                      for off, size, fname, fdesc in body[2]]
        except Inexpressible as e:
            plan.problems.append(f"{kind} {name} ({where}): {e}")
            continue
        composites[name] = {"op": kind, "source": where, "name": name, "category": t.category, "size": body[1],
                            "fields": fields, "_inner": set().union(*[by_value(f[3]) for f in body[2]])}
    done: set[str] = set()

    def emit(name: str) -> None:
        if name in done:
            return
        done.add(name)
        op = composites[name]
        for inner in sorted(op.pop("_inner")):
            if inner in composites:
                emit(inner)
        plan.ops.append(op)
    for name in sorted(composites):
        emit(name)


# ---------------------------------------------------------------------------------------------
# the record's tables

def record_lines(text: str) -> list[tuple[int, str]]:
    return [(n, l.rstrip("\r")) for n, l in enumerate(text.split("\n"), 1)]


def manual_items(text: str) -> int:
    """The list items directly under '### 手動' of '## 套用' (counted, not read)."""
    lines = [l for _, l in record_lines(text)]
    try:
        i = next(k for k, l in enumerate(lines) if l.strip() == f"## {APPLY_HEAD}") + 1
    except StopIteration:
        return 0
    end = next((k for k in range(i, len(lines)) if lines[k].startswith("## ")), len(lines))
    n, inside, fence = 0, False, False
    for l in lines[i:end]:
        # a fence opens or closes on its own line or right after a list marker ('   - ```c')
        if LIST_MARKER.sub("", l.lstrip()).startswith("```"):
            fence = not fence
        elif fence:
            continue
        elif l.startswith("### "):
            inside = l.strip() == f"### {MANUAL_HEAD}"
        elif inside and LIST_ITEM.match(l) and not NONE_ITEM.match(LIST_MARKER.sub("", l).strip()):
            n += 1
    return n


def ctype_desc(st: ga.SrcTypes, text: str) -> str:
    """The src/ descriptor of a C type written without a name ('uint8', 'runtime_char *',
    'uint8[30]', 'uint8 /* enum team */'), by the declaration parser of tools/ghidra_align/.
    Raises Inexpressible, but not for a function type that holds a type src/ does not define: its
    descriptor keeps the 'unparsed:' part, for the comparison with the declaration, and ghidra_desc raises."""
    cell = text.strip()
    if len(cell) > 1 and cell.startswith("`") and cell.endswith("`"):
        cell = cell[1:-1].strip()
    toks = ga.tokenize(cell.replace("\\*", "*").replace("\\|", "|"))
    c = ga.code(toks)
    if not c:
        raise Inexpressible("empty type")
    enums = [m.group(1) for t in toks if t.kind == "comment" for m in [ga.ENUM_COMMENT.fullmatch(t.text)] if m]
    spec, parts = st.split_decl(c)
    if not spec or len(parts) > 1:
        raise Inexpressible(f"not one C type: {text!r}")
    try:
        name, desc, init, bitfield = st.declarator(parts[0] if parts else [], st.spec_desc(spec))
    except ValueError as e:
        raise Inexpressible(f"{text!r}: {e}") from e
    if name is not None or init is not None or bitfield:
        raise Inexpressible(f"a type without a name, initializer or bitfield is expected: {text!r}")
    if len(enums) > 1:
        raise Inexpressible(f"two enum comments in {text!r}")
    if enums:
        desc = ga.annotate(desc, enums[0])
    if "unparsed:" in desc and "fn(" not in desc:    # with a function type it is compared with src/ first
        raise Inexpressible(f"{text!r}: {desc}")
    return desc


def global_desc(st: ga.SrcTypes, name: str) -> str | None:
    """The descriptor of a global of src/ (the declaration with a size when an extern leaves it
    out); None when src/ has none. Raises Inexpressible when its declarations disagree."""
    gs = st.globals.get(name)
    if not gs:
        return None
    descs = {g.desc for g in gs}
    sized = {d for d in descs if not d.endswith(",?)")}
    if len(sized) > 1:
        raise Inexpressible(f"the declarations of {name} differ: " + ", ".join(sorted(sized)))
    if not sized:
        raise Inexpressible(f"no declaration of {name} gives its array size")
    return next(iter(sized))


def unannotated(desc: str) -> str:
    return re.sub(r"\{\w+\}", "", desc)


def record_ops(text: str, work: ga.Src, plan: Plan, where: str = "record") -> None:
    """The label, reference and data operations of a record's '## Ghidra 標籤' and '## 全域型別'."""
    st = work.types
    lines = record_lines(text)
    fails: list[str] = []
    tags = dr.table_rows(lines, dr.TABLE_HEAD, dr.TABLE_COLS, where, fails) or []
    gtypes = dr.table_rows(lines, dr.GTYPE_HEAD, dr.GTYPE_COLS, where, fails) or []
    plan.problems += fails
    labels, refs, data, splits = [], [], {}, []

    for n, (addr, name, ctype, _basis) in gtypes:
        at = f"{where} line {n}"
        if not re.fullmatch(r"[0-9a-f]{8}", addr) or not IDENT.fullmatch(name):
            plan.problems.append(f"{at}: a global row needs an address of 8 lowercase hex digits and a name")
            continue
        if addr in data:
            plan.problems.append(f"{at}: the global at {addr} is typed twice")
            continue
        try:
            desc = ctype_desc(st, ctype)
            declared = global_desc(st, name)
            if declared is not None:
                if unannotated(declared) != unannotated(desc):
                    raise Inexpressible(f"the row's type {ctype!r} ({desc}) is not the declaration of {name} "
                                        f"in src/ ({declared})")
                desc = declared
            data[addr] = {"op": "data", "source": at, "addr": addr, "name": name, "type": ghidra_desc(desc)}
        except Inexpressible as e:
            plan.problems.append(f"{at}: global {name}: {e}")

    for n, (addr, label, disp, src, _basis) in tags:
        at = f"{where} line {n}"
        if not dr.ADDR_CELL.match(addr):
            plan.problems.append(f"{at}: address {addr!r} is not 8 lowercase hex digits (with '<space>::' in an overlay)")
            continue
        if disp not in dr.DISPOSITIONS:
            plan.problems.append(f"{at}: disposition {disp!r} is not one this tool knows")
            continue
        md, mr = dr.DAT_CELL.match(label), dr.REF_CELL.match(label)
        ok = {"label": bool(label) and not md and not mr, "dat": bool(md), "ref": bool(mr),
              "any_ref": bool(md or mr)}[dr.DISPOSITIONS[disp][0]]
        if not ok:
            plan.problems.append(f"{at}: disposition {disp} does not apply to {label!r}")
            continue
        if disp in NO_ACTION:
            continue
        if disp == "刪除":
            labels.append({"op": "label_delete", "source": at, "addr": addr, "name": label})
        elif disp == "取名":
            new = src.strip().strip("`")
            if not IDENT.fullmatch(new):
                plan.problems.append(f"{at}: the src/ cell of 取名 must be the new name, not {src!r}")
                continue
            labels.append({"op": "label_create", "source": at, "addr": addr, "name": new})
        elif disp == "刪除引用" and md:
            refs.append({"op": "refs_delete_to", "source": at, "addr": addr})
        elif disp == "刪除引用":
            refs.append({"op": "ref_delete", "source": at, "from": mr.group(1), "to": addr})
        elif disp == "拆開":
            splits.append((at, addr, label, src))
        else:
            plan.problems.append(f"{at}: this tool has no operation for the disposition {disp}")

    for at, addr, label, src in splits:
        if addr in data:
            data[addr]["split"] = True
            continue
        if "::" in addr:
            plan.problems.append(f"{at}: 拆開 of {label} in an overlay space: no type is known for it")
            continue
        cell = src.strip().strip("`")
        try:
            desc = global_desc(st, label)
            if desc is None and IDENT.fullmatch(cell):
                desc = global_desc(st, cell)
            if desc is None:
                raise Inexpressible("its type is not known: no row of '## 全域型別' at this address, and src/ "
                                    "declares neither the label's name nor the identifier of the src/ cell")
            data[addr] = {"op": "data", "source": at, "addr": addr, "type": ghidra_desc(desc), "split": True}
        except Inexpressible as e:
            plan.problems.append(f"{at}: 拆開 of {label}: {e}")

    plan.ops += labels + refs + [data[a] for a in sorted(data)]


# ---------------------------------------------------------------------------------------------
# function signatures

def proto_key(d: ga.SrcDef) -> tuple:
    return (d.ret, tuple((p.name, p.type) for p in d.params), d.varargs, d.cc)


def signature_ops(work: ga.Src, base: ga.Src, changed: list[str], plan: Plan) -> None:
    """The enum-typed parameters and returns of the functions whose prototype differs from the
    base, and of those annotated with a changed enum."""
    changed_set = set(changed)
    for name in sorted(work.defs):
        defs = work.defs[name]
        keys = {proto_key(d) for d in defs}
        d = defs[0]
        enums = set()
        for k in keys:
            for desc in [k[0]] + [t for _, t in k[1]]:
                enums |= {m[2] for m in ANNOTATED.findall(desc)}
                m = re.search(r"unparsed:enum comment (\w+)", desc)
                if m:
                    enums.add(m.group(1))
        base_keys = {proto_key(x) for x in base.defs.get(name, [])}
        if not enums or (keys == base_keys and not enums & changed_set):
            continue
        where = f"{d.path}:{d.line}"
        if len(keys) > 1:
            plan.problems.append(f"signature of {name} ({where}): its definitions differ in src/")
            continue
        try:
            params = [{"index": i, "name": p.name, "type": ghidra_desc(p.type)}
                      for i, p in enumerate(d.params) if "{" in p.type or "unparsed:enum comment" in p.type]
            ret = ghidra_desc(d.ret) if ("{" in d.ret or "unparsed:enum comment" in d.ret) else None
        except Inexpressible as e:
            plan.problems.append(f"signature of {name} ({where}): {e}")
            continue
        plan.ops.append({"op": "signature", "source": where, "func": name, "count": len(d.params), "ret": ret,
                         "params": params})


# ---------------------------------------------------------------------------------------------
# the plan and its execution

def build(record: str, work: ga.Src, work_root: Path, base: ga.Src, base_root: Path,
          where: str = "record") -> Plan:
    """The operation list of a record text and two parsed src/ trees (the working one decides the
    targets; the base one only says what changed)."""
    plan = Plan()
    plan.categories = {n: ts[0].category for n, ts in work.types.types.items()}
    changed, removed = changed_types(work, work_root, base, base_root)
    type_ops(work, changed, plan)
    for n in removed:
        t = base.types.types[n][0]
        plan.notes.append(f"{t.kind} {n} ({Path(t.path).name}) is no longer in the headers: this tool neither "
                          f"renames nor deletes a Ghidra type; do it by hand ({t.category}/{n})")
    record_ops(record, work, plan, where)
    signature_ops(work, base, changed, plan)
    plan.manual = manual_items(record)
    return plan


@dataclass
class Outcome:
    mode: str
    committed: bool
    changes: list = field(default_factory=list)     # (op index, op, detail)
    problems: list = field(default_factory=list)
    notes: list = field(default_factory=list)


def execute(ops_file: Path, mode: str, result: Path) -> Outcome:
    """GhidraApply.java on an operation list file; mode trial (always rolled back) or apply."""
    result.unlink(missing_ok=True)
    r = U.post("run_ghidra_script", {"script_name": SCRIPT.as_posix(),
                                     "args": f"{ops_file.as_posix()} {mode} {result.as_posix()}"})
    console = r.get("console_output", r.get("error", "")).replace("\r", "")
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not r.get("success") or not ran_on or ran_on.group(1) != PROGRAM or not result.is_file():
        raise SystemExit(f"GhidraApply.java ({mode}) did not complete on {PROGRAM}: {console[-2000:]}")
    out = Outcome(mode, False)
    last = None
    for ln in result.read_text(encoding="utf-8").split("\n"):
        cells = ln.split("\t")
        if cells[0] in ("change", "problem", "note") and len(cells) == 4:
            {"change": out.changes, "problem": out.problems, "note": out.notes}[cells[0]].append(
                (int(cells[1]), cells[2], cells[3]))
        elif cells[0] == "result":
            last = cells
    if last is None or last[1] != mode or last[2] not in ("committed", "rolled-back") \
            or last[3] != f"changes={len(out.changes)}" or last[4] != f"problems={len(out.problems)}":
        raise SystemExit(f"GhidraApply.java ({mode}) wrote no consistent result line: {last}")
    out.committed = last[2] == "committed"
    return out


def run_ops(doc: dict, d: Path, dry: bool) -> tuple[int, Outcome]:
    """Writes the operation list into d, runs the trial and, unless dry, the real run. Returns the
    exit code and the outcome that counts."""
    d.mkdir(parents=True, exist_ok=True)
    ops_file = d / "ops.json"
    ops_file.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    ops = doc["ops"]

    def show(o: Outcome) -> None:
        for kind, rows in (("problem", o.problems), ("change", o.changes), ("note", o.notes)):
            for i, op, detail in rows:
                src = ops[i]["source"] if i < len(ops) else "after the last operation"
                print(f"  {kind} [{i}] {op} ({src}): {detail}")

    trial = execute(ops_file, "trial", d / "result_trial.tsv")
    if trial.committed:
        raise SystemExit("the trial run reports a commit: GhidraApply.java is broken")
    if trial.problems:
        print(f"{len(trial.problems)} operations cannot be carried out (trial run, rolled back; nothing is changed):")
        show(trial)
        return 2, trial
    if dry or not trial.changes:
        print(f"{len(trial.changes)} changes" + (" would be made (dry run, rolled back):" if trial.changes
                                                 else ": Ghidra already is in the target state"))
        show(trial)
        return 0, trial
    real = execute(ops_file, "apply", d / "result_apply.tsv")
    if not real.committed:
        i, op, detail = real.problems[0]
        print(f"FAILED at operation [{i}] {op}: {detail}\neverything is rolled back; Ghidra is as before the run")
        return 1, real
    print(f"{len(real.changes)} changes applied in one transaction (not saved):")
    show(real)
    if real.changes != trial.changes:
        print(f"APPLIED BUT NOT AS TRIED: the real run's changes differ from the trial's ({len(trial.changes)} "
              f"tried; compare {d / 'result_trial.tsv'} with {d / 'result_apply.tsv'}). Ghidra changed between "
              "the two runs; check what was applied before going on")
        return 3, real
    return 0, real


def run_unit(unit: str, base_rev: str, dry: bool, work: Path = WORK, repo: Path = REPO,
             record: Path | None = None, hand_done: bool = False) -> tuple[int, Plan, Outcome | None]:
    """record: the record file to read in place of the unit's own (tests). hand_done: the items
    that cannot be expressed are skipped when the record lists at least as many manual items."""
    if not U.UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    rec = record or repo / U.RECORDS_REL / "data" / f"{unit}.md"
    if not rec.is_file():
        raise SystemExit(f"no record {rec}")
    d = work.resolve() / unit
    if not d.is_relative_to(WORKSPACE):
        raise SystemExit(f"the output directory must be inside {WORKSPACE}: {d}")
    shutil.rmtree(d, ignore_errors=True)
    base_root = src_at(base_rev, d / "base", repo)
    work_root = repo / "src"
    plan = build(rec.read_text(encoding="utf-8"), ga.parse_src(work_root), work_root, ga.parse_src(base_root),
                 base_root, f"data/{unit}.md")
    kinds: dict[str, int] = {}
    for op in plan.ops:
        kinds[op["op"]] = kinds.get(op["op"], 0) + 1
    print(f"unit {unit} against {base_rev}: {len(plan.ops)} operations ("
          + (", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "none")
          + f"); manual items in the record: {plan.manual}")
    for x in plan.notes:
        print(f"  note: {x}")
    if plan.problems:
        covered = hand_done and plan.manual >= len(plan.problems)
        print(f"{len(plan.problems)} items cannot be expressed"
              + (":" if covered else " (nothing is done; do them by hand through MCP and list them under "
                 f"'### {MANUAL_HEAD}', or correct the record or src/; then run again with --hand-done):"))
        for x in plan.problems:
            print(f"  problem: {x}")
        if hand_done and not covered:
            print(f"--hand-done refused: the record lists {plan.manual} manual items under '### {MANUAL_HEAD}', "
                  f"fewer than the {len(plan.problems)} items to skip; list each of them there first")
        if not covered:
            return 2, plan, None
        print(f"skipped {len(plan.problems)} items as done by hand (--hand-done; the record lists {plan.manual} "
              "manual items); the other operations go on")
    rc, outcome = run_ops(plan.document(), d, dry)
    return rc, plan, outcome


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--unit", required=True)
    ap.add_argument("--base", default="HEAD", metavar="REV",
                    help="the commit the working tree's headers and prototypes are compared with (default HEAD)")
    ap.add_argument("--dry", action="store_true", help="report what would change; Ghidra is left as it is")
    ap.add_argument("--hand-done", action="store_true",
                    help="the items this tool cannot express are done by hand and listed under '### 手動': "
                         "print them, skip them and apply the rest")
    a = ap.parse_args(argv)
    return run_unit(a.unit, a.base, a.dry, hand_done=a.hand_done)[0]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

"""Tests of tools/data_design/ghidra_apply.py and GhidraApply.java.

    python tools/data_design/test_ghidra_apply.py

Ghidra with FD2.LE open (Ghidra MCP on 127.0.0.1:8089) and without unsaved changes. Writes only
into workspace/data_design/test_ghidra_apply/, emptied first. Ghidra is left exactly as it was: every
run that changes something is one whose transaction is rolled back, and the tests compare the text
snapshot, the digest of references and equates and the unsaved-changes flag before and after.
The data are the real headers of src/ and the committed design records; addresses, names and
commits are taken from them at run time.
"""
from __future__ import annotations

import contextlib
import collections
import copy
import io
import re
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ghidra_apply as G  # noqa: E402
import unit as U  # noqa: E402

ga = G.ga
dr = U.dr
REPO = U.REPO
TEST = REPO / "workspace" / "data_design" / "test_ghidra_apply"
ALIGN_FACTS = REPO / "tools" / "ghidra_align" / "AlignFacts.java"


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def fingerprint(name: str) -> dict:
    """The text snapshot, the digest of references and equates, and the unsaved-changes flag."""
    d = TEST / "snapshots" / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    U.export_snapshot(d)
    s = U.ghidra_state(digest=True)
    out = {p.name: p.read_bytes() for p in sorted(d.glob("*.txt"))}
    out["(digest)"] = (s["digest"], s["refs"], s["equates"])
    out["(changed)"] = s["changed"]
    return out


def differing(a: dict, b: dict) -> list[str]:
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def committed_record(unit: str, commit: str) -> str:
    return U.git("show", f"{commit}:{U.RECORDS_REL.as_posix()}/data/{unit}.md").stdout


def tag_rows(text: str) -> list[list[str]]:
    return [cells for _, cells in dr.table_rows(G.record_lines(text), dr.TABLE_HEAD, dr.TABLE_COLS, "t", [])]


class Shared:
    """Parsed src/ trees and the committed units, built once."""
    done: dict[str, str] = {}
    history: list[tuple[str, str]] = []     # (unit, commit) of every unit commit, oldest first
    trees: dict[str, tuple] = {}

    @classmethod
    def tree(cls, rev: str) -> tuple:
        """(parsed src/, its root) of a revision; "" is the working tree."""
        if rev not in cls.trees:
            root = REPO / "src" if not rev else G.src_at(rev, TEST / "trees" / re.sub(r"\W", "_", rev))
            cls.trees[rev] = (ga.parse_src(root), root)
        return cls.trees[rev]

    @classmethod
    def unit_with(cls, pred) -> tuple[str, str, str]:
        """(unit, commit, record text) of the oldest unit commit whose record satisfies pred(unit,
        text, commit): history only grows, so the unit a test takes its data from stays the same."""
        for u, c in cls.history:
            text = committed_record(u, c)
            if pred(u, text, c):
                return u, c, text
        raise AssertionError("no committed unit of the kind this test needs: the test cannot run")


def setUpModule() -> None:
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    # without the units whose record a later commit deleted together with their data object
    Shared.done = {u: c for u, c in U.committed().items()
                   if U.git("ls-tree", "HEAD", f"{U.RECORDS_REL.as_posix()}/data/{u}.md").stdout}
    log = U.git("log", "--reverse", "--format=%h%x01%B%x00", "HEAD").stdout
    Shared.history = [(u, e.split("\x01", 1)[0].strip()) for e in log.split("\x00") if "\x01" in e
                      for u in U.TRAILER_LINE.findall(e.split("\x01", 1)[1])]
    if not Shared.done:
        raise AssertionError("no committed unit: these tests take their data from the committed units")


def struct_unit():
    """A unit whose commit changed a struct of the headers named like the unit."""
    def pred(u, _, c):
        work, _root = Shared.tree(c)
        t = work.types.types.get(u)
        return bool(t) and t[0].kind == "struct"
    return Shared.unit_with(pred)


def enum_unit():
    """A unit whose commit added an enum annotated on a function parameter."""
    def pred(u, _, c):
        work, wroot = Shared.tree(c)
        base, broot = Shared.tree(c + "^")
        changed, _ = G.changed_types(work, wroot, base, broot)
        plan = G.Plan()
        G.signature_ops(work, base, changed, plan)
        return bool(plan.ops)
    return Shared.unit_with(pred)


def ref_unit() -> tuple[str, str]:
    """(unit, record text): one label that src/ declares as a byte array and the kept references into
    it, taken from HEAD's records and written as a record of their own. HEAD's, not those of the
    unit's commit: the tests compare the rows with src/ and Ghidra of today, and a later commit may
    have changed or removed the object."""
    st = Shared.tree("")[0].types
    for u in reversed(Shared.done):       # the oldest first, as unit_with
        rows = tag_rows(committed_record(u, "HEAD"))
        for named in (r for r in rows if r[2] == "同名"):
            m = re.fullmatch(r"arr\(u1,(\d+)\)", G.global_desc(st, named[1]) or "")
            if not m:
                continue
            lo = int(named[0], 16)
            kept = [r for r in rows if r[2] == "保留引用" and lo <= int(r[0], 16) < lo + int(m.group(1))]
            if kept:
                lines = [f"# {u}", "", "## 套用", "", f"## {dr.TABLE_HEAD}", "",
                         "| " + " | ".join(dr.TABLE_COLS) + " |", "| --- | --- | --- | --- | --- |"]
                return u, "\n".join(lines + [f"| {' | '.join(r)} |" for r in [named] + kept]) + "\n\n## 決定\n"
    raise AssertionError("no committed record names a byte array and keeps a reference into it: the test cannot run")


class Pure(unittest.TestCase):
    """Without Ghidra: the operation list from real headers and committed records."""

    def test_changed_types_of_a_commit(self):
        u, c, _ = struct_unit()
        work, wroot = Shared.tree(c)
        base, broot = Shared.tree(c + "^")
        changed, removed = G.changed_types(work, wroot, base, broot)
        self.assertIn(u, changed)
        # independently: the names whose definition text differs between the two header sets
        def bodies(root: Path) -> dict[str, str]:
            out = {}
            for p in sorted((root / "include").glob("*.h")):
                t = re.sub(r"/\*.*?\*/", " ", p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
                for m in re.finditer(r"typedef\s+(?:struct|union|enum)\s*\w*\s*\{([^{}]*)\}\s*(\w+)\s*;", t):
                    out[m.group(2)] = " ".join(m.group(1).split())
                for m in re.finditer(r"(?<!typedef )\b(?:struct|union|enum)\s+(\w+)\s*\{([^{}]*)\}\s*;", t):
                    out[m.group(1)] = " ".join(m.group(2).split())
            return out
        wb, bb = bodies(wroot), bodies(broot)
        textual = {n for n in wb if wb[n] != bb.get(n)}
        self.assertEqual(set(changed) - textual, set(), "a type counted as changed whose text did not change")
        self.assertEqual(set(removed), set(bb) - set(wb))
        # a tree against itself has no change
        self.assertEqual(G.changed_types(work, wroot, work, wroot), ([], []))

    def test_changed_types_on_edited_headers(self):
        u, c, _ = struct_unit()
        base, broot = Shared.tree(c)
        lay = base.types.layout(u)
        header = Path(base.types.types[u][0].path).name
        first = lay.fields[0][2]
        enum = next(n for n, ts in sorted(G.header_types(base, broot).items()) if ts.kind == "enum")
        member, value, _ = base.types.enum_values(enum)[0]
        eheader = Path(base.types.types[enum][0].path).name

        def edited(name: str, hdr: str, pattern: str, repl: str) -> tuple:
            root = TEST / "edited" / name / "src"
            shutil.rmtree(root.parent, ignore_errors=True)
            shutil.copytree(broot, root)
            p = root / "include" / hdr
            text, n = re.subn(pattern, repl, p.read_text(encoding="utf-8"), count=1)
            self.assertEqual(n, 1, f"{pattern} not found in {hdr}")
            p.write_text(text, encoding="utf-8")
            return G.changed_types(ga.parse_src(root), root, base, broot)

        # a member renamed: only that struct
        got = edited("rename", header, rf"\b{first}\s*;", f"{first}_renamed;")
        self.assertEqual(got, ([u], []))
        # an enum value changed: only that enum
        got = edited("value", eheader, rf"\b{member}\b(\s*=\s*[^,}}\n]+)?", f"{member} = {value + 1}")
        self.assertEqual(got, ([enum], []))
        # a comment added: nothing
        got = edited("comment", header, rf"\b{first}\s*;", f"{first}; /* a new remark */")
        self.assertEqual(got, ([], []))
        # the type's name removed from the headers
        got = edited("removed", eheader, rf"\benum\s+{enum}\s*\{{", f"enum {enum}_gone {{")
        self.assertEqual(got[1], [enum])
        self.assertIn(f"{enum}_gone", got[0])

    def test_type_ops_follow_the_header(self):
        u, c, _ = struct_unit()
        work, wroot = Shared.tree(c)
        base, broot = Shared.tree(c + "^")
        changed, _ = G.changed_types(work, wroot, base, broot)
        plan = G.Plan()
        G.type_ops(work, changed, plan)
        self.assertEqual(plan.problems, [])
        self.assertEqual(sorted(o["name"] for o in plan.ops), changed)
        by = {o["name"]: o for o in plan.ops}
        order = [o["name"] for o in plan.ops]
        # the layout is the header's own assertions (ASSERT_OFFSET / ASSERT_SIZE), read independently
        header = (wroot / "include" / Path(work.types.types[u][0].path).name).read_text(encoding="utf-8")
        offs = {m.group(1): int(m.group(2), 0)
                for m in re.finditer(rf"^ASSERT_OFFSET\(\s*{u}\s*,\s*(\w+)\s*,\s*(\w+)\s*\)", header, re.M)}
        size = re.search(rf"^ASSERT_SIZE\(\s*{u}\s*,\s*(\w+)\s*\)", header, re.M).group(1)
        size = int(size, 0) if size[0].isdigit() else work.types.ident(size)   # a literal or an enum constant
        self.assertTrue(offs)
        self.assertEqual({f["name"]: f["offset"] for f in by[u]["fields"]}, offs)
        self.assertEqual(by[u]["size"], size)
        self.assertEqual(by[u]["category"], "/fd2/" + Path(work.types.types[u][0].path).stem)
        # every type held by value comes before its holder, every enum before every composite
        for f in by[u]["fields"]:
            for inner in G.by_value(f["type"]):
                if inner in by:
                    self.assertLess(order.index(inner), order.index(u))
        kinds = [o["op"] for o in plan.ops]
        self.assertEqual(kinds, sorted(kinds, key=lambda k: k != "enum"))
        # an annotated enum has the size of the integers annotated with it, and no member is an enum type
        widths = G.enum_widths(work)
        for o in plan.ops:
            if o["op"] == "enum" and o["name"] in widths:
                self.assertTrue(o["size_fixed"])
                self.assertEqual({o["size"]}, {n for _, n in widths[o["name"]]})
            elif o["op"] == "enum":
                self.assertFalse(o["size_fixed"])
                self.assertEqual(o["size"], G.minimal_enum_size([m["value"] for m in o["members"]]))
        enum_fields = [f for f in by[u]["fields"] if f["type"].startswith("enum:")]
        self.assertTrue(enum_fields)
        for f in enum_fields:
            self.assertEqual(int(f["type"].rsplit(":", 1)[1]), f["size"])

    def test_type_problems(self):
        work, _ = Shared.tree("")
        root = TEST / "bad_types" / "src"
        shutil.rmtree(root.parent, ignore_errors=True)
        shutil.copytree(REPO / "src", root)
        p = root / "include" / "common.h"
        p.write_text(p.read_text(encoding="utf-8") + "\n#pragma pack(1)\n"
                     "typedef struct bad_bits { uint8 a : 3; uint8 b : 5; } bad_bits;\n"
                     "typedef struct bad_ref { struct nowhere inner; } bad_ref;\n"
                     "enum two_sizes { TWO_SIZES_A };\n"
                     "typedef struct holds_two { uint8 x; /* enum two_sizes */ uint16 y; /* enum two_sizes */ } holds_two;\n"
                     "#pragma pack()\n", encoding="utf-8")
        bad = ga.parse_src(root)
        changed, _ = G.changed_types(bad, root, work, REPO / "src")
        self.assertEqual(changed, ["bad_bits", "bad_ref", "holds_two", "two_sizes"])
        plan = G.Plan()
        G.type_ops(bad, changed, plan)
        self.assertEqual([o["name"] for o in plan.ops], ["holds_two"])
        self.assertEqual(len(plan.problems), 3)
        for word in ("bad_bits", "bad_ref", "two_sizes"):
            self.assertTrue(any(word in x for x in plan.problems), word)

    def test_function_pointer_global_is_a_planning_problem(self):
        # GhidraApply.java builds no function types: a '## 全域型別' row of a function-pointer
        # table must be reported before any Ghidra call, so that --hand-done can count it
        with self.assertRaises(G.Inexpressible) as cm:
            G.ghidra_desc("arr(ptr(fn(ptr(void);u4)),2)")
        self.assertIn("function", str(cm.exception))
        self.assertIn(G.MANUAL_HEAD, str(cm.exception))
        # the same when a type inside the function type is not one of src/ (size_t, a library type),
        # but only once the row's type is the declaration's
        work, _ = Shared.tree("")
        name, declared = next((n, G.global_desc(work.types, n)) for n, gs in sorted(work.types.globals.items())
                              if gs[0].desc.startswith("ptr(fn(") and "unparsed:size_t" in gs[0].desc)

        def problem(ctype: str) -> str:
            plan = G.Plan()
            G.record_ops(f"## {dr.GTYPE_HEAD}\n\n| {' | '.join(dr.GTYPE_COLS)} |\n| --- | --- | --- | --- |\n"
                         f"| 00010000 | {name} | {ctype} | x |\n", work, plan, "r")
            self.assertEqual((plan.ops, len(plan.problems)), ([], 1))
            return plan.problems[0]
        self.assertEqual(G.ctype_desc(work.types, "void *(*)(size_t)"), declared)
        self.assertIn(G.MANUAL_HEAD, problem("void *(*)(size_t)"))
        for wrong in ("int (*)(size_t, char *)", "void *(*)(sizet)", "void *(*)(uint32)"):
            self.assertIn("is not the declaration of", problem(wrong))

    def test_descriptor_mapping(self):
        self.assertEqual(G.ghidra_desc("u1{team}"), "enum:team:1")
        self.assertEqual(G.ghidra_desc("arr(s2{e},4)"), "arr(enum:e:2,4)")
        self.assertEqual(G.ghidra_desc("ptr(struct:runtime_char)"), "ptr(struct:runtime_char)")
        for d in ("u4", "s1", "char:1", "void", "float:8", "union:REGS", "ptr(void)", "arr(arr(u1,3),2)"):
            self.assertEqual(G.ghidra_desc(d), d)
        for d in ("unparsed:nowhere", "ptr(unparsed:x)", "enum:team", "arr(u1,?)", "arr(u1,0)",
                  "bits(u1,0,3)", "ptr(fn(void;u4{e},ptr(char:1),...))", "arr(ptr(fn(void;)),30)"):
            with self.assertRaises(G.Inexpressible, msg=d):
                G.ghidra_desc(d)
        self.assertEqual(G.by_value("arr(struct:a,3)"), {"a"})
        self.assertEqual(G.by_value("ptr(struct:a)"), set())
        self.assertEqual([G.minimal_enum_size(v) for v in ([0, 255], [-1, 127], [-1, 128], [0, 65535], [-1, 65535], [])],
                         [1, 1, 2, 2, 4, 1])

    def test_c_type_strings(self):
        u, c, _ = struct_unit()
        work, _root = Shared.tree(c)
        st = work.types
        enum = next(n for n, w in sorted(G.enum_widths(work).items()) if w == {("u", 1)})
        cases = {"uint8": "u1", "int16": "s2", "uint32": "u4", f"{u} *": f"ptr(struct:{u})",
                 "uint8[30]": "arr(u1,30)", "const uint8[8]": "arr(u1,8)", f"`{u} *[4]`": f"arr(ptr(struct:{u}),4)",
                 "const char *": "ptr(char:1)", "unsigned short": "u2", "uint8[2][3]": "arr(arr(u1,3),2)",
                 f"uint8 /* enum {enum} */": f"u1{{{enum}}}", f"uint8[4] /* enum {enum} */": f"arr(u1{{{enum}}},4)",
                 f"{u} \\*": f"ptr(struct:{u})"}
        for text, want in cases.items():
            self.assertEqual(G.ctype_desc(st, text), want, text)
        for text in ("", "no_such_type", "uint8 x", "uint8, uint16", "uint8 : 3", "uint8[N_UNKNOWN]",
                     f"{u} /* enum {enum} */"):
            with self.assertRaises(G.Inexpressible, msg=text):
                G.ghidra_desc(G.ctype_desc(st, text))

    def test_committed_records_need_no_label_operation(self):
        work, _ = Shared.tree("HEAD")
        seen = collections.Counter()
        for u in Shared.done:
            plan = G.Plan()
            # the record and src/ as HEAD has them: a later commit may change both (ed92c5f9 made a
            # table of object3_00060000 one byte longer in src/ and in its record), so the record of
            # the unit's own commit need not fit src/ of today
            text = committed_record(u, "HEAD")
            G.record_ops(text, work, plan, u)
            # what the tool cannot express (a function-pointer global) is done by hand, as --hand-done allows
            hand = [p for p in plan.problems if "set its name by hand" in p]
            self.assertEqual([p for p in plan.problems if p not in hand], [], u)
            self.assertLessEqual(len(hand), G.manual_items(text), u)
            # one operation per row whose disposition is carried out in Ghidra, none for the others
            want = collections.Counter(r[2] for r in tag_rows(text))
            got = collections.Counter(o["op"] for o in plan.ops)
            self.assertEqual(got["label_delete"], want["刪除"], u)
            self.assertEqual(got["ref_delete"], want["刪除引用"], u)
            if not (want["刪除"] or want["刪除引用"] or want["取名"] or want["拆開"]) and "## 全域型別" not in text:
                self.assertEqual(plan.ops, [], u)
                seen["none"] += 1
            seen["some"] += bool(plan.ops)
        self.assertTrue(seen["none"], "no committed record without a label operation")

    def test_record_rows_become_operations(self):
        u, text = ref_unit()
        work, _ = Shared.tree("")
        st = work.types
        rows = tag_rows(text)
        kept = [r for r in rows if r[2] == "保留引用"]
        named = next(r for r in rows if r[2] == "同名")
        addr, label = named[0], named[1]
        desc = G.global_desc(st, label)
        self.assertIsNotNone(desc, f"{label} is a global of src/")

        def ops_of(t: str) -> G.Plan:
            plan = G.Plan()
            G.record_ops(t, work, plan, "r")
            return plan

        # 刪除引用 on the kept references, 刪除 on the label
        plan = ops_of(text.replace("| 保留引用 |", "| 刪除引用 |").replace("| 同名 |", "| 刪除 |"))
        self.assertEqual(plan.problems, [])
        self.assertEqual([(o["op"], o.get("addr"), o.get("name")) for o in plan.ops if o["op"] == "label_delete"],
                         [("label_delete", addr, label)])
        self.assertEqual([(o["from"], o["to"]) for o in plan.ops if o["op"] == "ref_delete"],
                         [(r[1][4:], r[0]) for r in kept])
        self.assertEqual(len(plan.ops), 1 + len(kept))
        # labels come before references, references before data
        extra = (f"\n## {dr.GTYPE_HEAD}\n\n| 位址 | 全域 | 型別 | 依據 |\n| --- | --- | --- | --- |\n"
                 f"| {addr} | {label} | TYPE | {named[4]} |\n")
        dat = f"| {addr} | DAT_{addr} | 取名 | `{label}_alias` | {named[4]} |\n"
        head = f"## {dr.TABLE_HEAD}\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
        ctype = re.sub(r"arr\(u1,(\d+)\)", r"const uint8[\1]", desc)
        plan = ops_of(head + dat + f"| {addr} | DAT_{addr} | 刪除引用 | | {named[4]} |\n"
                      + f"| {addr} | {label} | 拆開 | {label} | {named[4]} |\n" + extra.replace("TYPE", ctype))
        self.assertEqual(plan.problems, [])
        self.assertEqual([o["op"] for o in plan.ops], ["label_create", "refs_delete_to", "data"])
        self.assertEqual(plan.ops[0]["name"], f"{label}_alias")
        self.assertEqual(plan.ops[2], {"op": "data", "source": plan.ops[2]["source"], "addr": addr, "name": label,
                                       "type": desc, "split": True})
        # 拆開 without a row of the global table: the type of the src/ declaration, no name
        plan = ops_of(head + f"| {addr} | {label} | 拆開 | {label} | {named[4]} |\n")
        self.assertEqual(plan.problems, [])
        self.assertEqual([(o["op"], o["type"], o["split"], "name" in o) for o in plan.ops],
                         [("data", desc, True, False)])

        # what cannot be expressed is a problem, never an operation
        bad = {
            "split without a type": head + f"| {addr} | no_such_label_anywhere | 拆開 | part of the table | {named[4]} |\n",
            "type differs from src/": head + extra.replace("TYPE", "uint16[8]"),
            "type not resolved": head + extra.replace("TYPE", "mystery_t *"),
            "array without a count": head + extra.replace("TYPE", "uint8[]"),
            "unknown disposition": head + f"| {addr} | {label} | 搬走 | | {named[4]} |\n",
            "disposition on the wrong kind": head + f"| {addr} | {label} | 取名 | x | {named[4]} |\n",
            "new name is not an identifier": head + f"| {addr} | DAT_{addr} | 取名 | the table | {named[4]} |\n",
            "typed twice": head + extra.replace("TYPE", ctype) + f"| {addr} | {label} | {ctype} | {named[4]} |\n",
            "bad address": head + f"| 5202 | {label} | 刪除 | | {named[4]} |\n",
        }
        for why, t in bad.items():
            plan = ops_of(t)
            self.assertEqual(len(plan.problems), 1, f"{why}: {plan.problems}")
            self.assertEqual([o for o in plan.ops if o.get("addr") == addr and o["op"] != "data"], [], why)

    def test_signature_ops(self):
        u, c, _ = enum_unit()
        work, wroot = Shared.tree(c)
        base, broot = Shared.tree(c + "^")
        changed, _ = G.changed_types(work, wroot, base, broot)
        plan = G.Plan()
        G.signature_ops(work, base, changed, plan)
        self.assertEqual(plan.problems, [])
        self.assertTrue(plan.ops)
        for o in plan.ops:
            d = work.defs[o["func"]][0]
            self.assertEqual(o["count"], len(d.params))
            self.assertTrue(o["params"] or o["ret"])
            for p in o["params"]:
                sign, n, enum = G.ANNOTATED.search(d.params[p["index"]].type).groups()
                self.assertEqual(p["type"], f"enum:{enum}:{n}")
                self.assertEqual(p["name"], d.params[p["index"]].name)
            # the prototype text in the header names the same enum (independent of the parser)
            protos = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in (wroot / "include").glob("*.h"))
            m = re.search(rf"\b{o['func']}\s*\(([^;]*)\)\s*;", protos)
            self.assertIsNotNone(m, o["func"])
            self.assertEqual(sorted(re.findall(r"/\*\s*enum\s+(\w+)\s*\*/", m.group(1))),
                             sorted(p["type"].split(":")[1] for p in o["params"]))
        funcs = [o["func"] for o in plan.ops]
        # the same tree as base, no enum changed: nothing; the enum changed: the functions annotated with it
        plan2 = G.Plan()
        G.signature_ops(work, work, [], plan2)
        self.assertEqual(plan2.ops, [])
        enum = plan.ops[0]["params"][0]["type"].split(":")[1]
        plan3 = G.Plan()
        G.signature_ops(work, work, [enum], plan3)
        self.assertEqual([o["func"] for o in plan3.ops],
                         [f for f in funcs if any(p["type"].split(":")[1] == enum for p in by_func(plan, f)["params"])])

    def test_manual_items_are_counted(self):
        for u, c in Shared.done.items():
            text = committed_record(u, c)
            # a list item at the start of a line between the heading and the next heading (a paragraph may come first)
            self.assertEqual(G.manual_items(text) > 0,
                             bool(re.search(r"^### 手動\n(?:(?!#{2,3} ).*\n)*?- (?!無(?:$|[。，、；：.,;:（( ]))", text, re.M)), u)
        text = ("# x\n\n## 套用\n\n1. src/ item\n\n### 手動\n\n- first\n  - nested, not counted\n- second\n\n"
                "```\n- inside a fence\n```\n\n3. third\n\n### Ghidra\n\n- not manual\n\n## Ghidra 標籤\n\n- not there\n")
        self.assertEqual(G.manual_items(text), 3)
        # a fence may open on the line of a list marker ('   - ```'); its closing line alone must not flip the state
        text = ("# x\n\n## 套用\n\n1. src/ item\n   - ```c\n     ### 手動\n     - inside a fence\n     ```\n"
                "\n### 手動\n\n- first\n- second\n")
        self.assertEqual(G.manual_items(text), 2)
        self.assertEqual(G.manual_items("# x\n\n### 手動\n\n- outside the apply section\n"), 0)
        # 「無」written as a list item says there is none: it must not cover an item --hand-done would skip
        for none in ("- 無", "- 無。", "- 無。Ghidra 的 enum 已由上次套用建立，不需要手動項目。", "  - 無（說明）"):
            self.assertEqual(G.manual_items(f"# x\n\n## 套用\n\n1. src/\n\n### 手動\n\n{none}\n"), 0, none)
        self.assertEqual(G.manual_items("# x\n\n## 套用\n\n### 手動\n\n- 無名稱的參數改名為 team\n"), 1)

    def test_unapplied_reports_changes_and_refusals(self):
        # unit.py commit refuses when the saved Ghidra still differs from the unit's target state
        real = G.run_unit
        calls = []
        try:
            def fake(rc, outcome, problems=()):
                def run(*a, **k):
                    calls.append((a, k))
                    p = G.Plan()
                    p.problems = list(problems)
                    return rc, p, outcome
                return run
            G.run_unit = fake(0, G.Outcome("trial", False))
            self.assertEqual(U.unapplied("u"), [])
            self.assertEqual(calls[-1][0][1:3], ("HEAD", True))          # against HEAD, a dry run
            self.assertTrue(calls[-1][1]["hand_done"])
            G.run_unit = fake(0, G.Outcome("trial", False, changes=[(3, "signature", "f: #4 int -> enum:e:4")]))
            self.assertEqual(U.unapplied("u"), ["signature: f: #4 int -> enum:e:4"])
            G.run_unit = fake(2, None, ["cannot express x"])
            self.assertEqual(len(U.unapplied("u")), 1)
            self.assertIn("cannot express x", U.unapplied("u")[0])
        finally:
            G.run_unit = real

    def test_unknown_disposition_is_a_problem_not_a_split(self):
        _, text = ref_unit()
        work, _ = Shared.tree("")
        named = next(r for r in tag_rows(text) if r[2] == "同名")
        head = f"## {dr.TABLE_HEAD}\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
        saved = dict(dr.DISPOSITIONS)
        dr.DISPOSITIONS["搬移"] = ("label", False)      # a disposition the roll-call learnt and this tool did not
        try:
            plan = G.Plan()
            G.record_ops(head + f"| {named[0]} | {named[1]} | 搬移 | {named[1]} | {named[4]} |\n", work, plan, "r")
        finally:
            dr.DISPOSITIONS.clear()
            dr.DISPOSITIONS.update(saved)
        self.assertEqual(plan.ops, [])
        self.assertEqual(len(plan.problems), 1)
        self.assertIn("no operation for the disposition 搬移", plan.problems[0])
        # every disposition the roll-call knows today is one this tool handles
        for disp, (kind, _) in saved.items():
            label = {"label": named[1], "dat": f"DAT_{named[0]}", "ref": "ref:00010000", "any_ref": f"DAT_{named[0]}"}[kind]
            plan = G.Plan()
            G.record_ops(head + f"| {named[0]} | {label} | {disp} | {named[1]} | {named[4]} |\n", work, plan, "r")
            self.assertEqual(plan.problems, [], disp)

    def test_real_run_differing_from_the_trial_is_exit_3(self):
        d = TEST / "differs"
        doc = {"program": G.PROGRAM, "categories": {}, "ops": [{"op": "label_create", "source": "test"}]}
        tried = G.Outcome("trial", False, [(0, "label_create", "created label a")])
        calls = []

        def fake(real: G.Outcome):
            def execute(ops_file, mode, result):
                calls.append(mode)
                return tried if mode == "trial" else real
            return execute
        saved = G.execute
        try:
            G.execute = fake(G.Outcome("apply", True, [(0, "label_create", "created label b")]))
            (rc, outcome), out = quiet(G.run_ops, doc, d, False)
            self.assertEqual((rc, outcome.mode, outcome.committed), (3, "apply", True), out)
            self.assertIn("APPLIED BUT NOT AS TRIED", out)
            G.execute = fake(G.Outcome("apply", True, list(tried.changes)))
            (rc, outcome), out = quiet(G.run_ops, doc, d, False)
            self.assertEqual(rc, 0, out)
            self.assertNotIn("NOT AS TRIED", out)
        finally:
            G.execute = saved
        self.assertEqual(calls, ["trial", "apply", "trial", "apply"])

    def test_unsaved_changes_fail_the_live_tests(self):
        with self.assertRaises(AssertionError) as e:
            require_saved({"(changed)": True})
        self.assertNotIsInstance(e.exception, unittest.SkipTest)
        self.assertIn("unsaved changes", str(e.exception))
        require_saved({"(changed)": False})
        source = Path(__file__).read_text(encoding="utf-8")
        self.assertNotIn("Skip" + "Test(", source, "a skipped test passes silently")

    def test_descriptor_code_equals_align_facts(self):
        def body(p: Path) -> str:
            t = p.read_text(encoding="utf-8")
            i = t.index("static String desc(DataType dt, boolean sig) {")
            j = t.index('return "other:" + dt.getName() + ":" + dt.getLength();', i)
            return re.sub(r"\s+", " ", t[i:j])
        self.assertEqual(body(G.SCRIPT), body(ALIGN_FACTS))


def by_func(plan: G.Plan, func: str) -> dict:
    return next(o for o in plan.ops if o.get("func") == func)


def require_saved(fp: dict) -> None:
    """The live tests are not skipped on a Ghidra with unsaved changes: they fail."""
    if fp["(changed)"]:
        raise AssertionError("Ghidra has unsaved changes: the live tests compare the unsaved-changes flag before "
                             "and after and cannot run; save or revert the changes and run again")


class Live(unittest.TestCase):
    """Against the running Ghidra, which every test leaves as it found it."""

    @classmethod
    def setUpClass(cls):
        cls.before = fingerprint("before")
        require_saved(cls.before)

    def unchanged(self, name: str) -> None:
        self.assertEqual(differing(self.before, fingerprint(name)), [])

    def changing_ops(self) -> list[dict]:
        """Operations that each really change Ghidra, built from the real headers and records:
        an enum value, a struct member's name, a label's name, a data type, a deleted reference
        and a parameter type."""
        work, wroot = Shared.tree("")
        st = work.types
        ops: list[dict] = []
        u, c, _ = struct_unit()
        plan = G.Plan()
        G.type_ops(work, [u] + sorted(n for n, w in G.enum_widths(work).items()
                                      if n in G.header_types(work, wroot))[:1], plan)
        self.assertEqual(plan.problems, [])
        enum, struct = copy.deepcopy(plan.ops[0]), copy.deepcopy(plan.ops[-1])
        self.assertEqual((enum["op"], struct["op"]), ("enum", "struct"))
        enum["members"][0]["value"] += 1
        enum["members"].append({"name": "GHIDRA_APPLY_TEST_MEMBER", "value": 0x7e})
        struct["fields"][0]["name"] += "_test"
        ops += [enum, struct]
        _, text = ref_unit()
        rows = tag_rows(text)
        named = next(r for r in rows if r[2] == "同名")
        kept = next(r for r in rows if r[2] == "保留引用")
        addr, label = named[0], named[1]
        desc = G.ghidra_desc(G.global_desc(st, label))
        other = re.sub(r"\bu(\d)\b", r"s\1", desc)
        self.assertNotEqual(other, desc)
        ops.append({"op": "ref_delete", "source": "test", "from": kept[1][4:], "to": kept[0]})
        ops.append({"op": "data", "source": "test", "addr": addr, "name": label + "_test", "type": other})
        ops.append({"op": "label_create", "source": "test", "addr": addr, "name": "ghidra_apply_test_label"})
        _, c2, _ = enum_unit()
        w2, r2 = Shared.tree(c2)
        b2, br2 = Shared.tree(c2 + "^")
        sig = G.Plan()
        G.signature_ops(w2, b2, G.changed_types(w2, r2, b2, br2)[0], sig)
        s = copy.deepcopy(sig.ops[0])
        p = s["params"][0]
        p["type"] = "u" + p["type"].rsplit(":", 1)[1]      # the plain integer in place of the enum
        ops.append(s)
        for o in ops:
            o["source"] = "test"
        return ops

    def doc(self, ops: list[dict]) -> dict:
        work, _ = Shared.tree("")
        return {"program": G.PROGRAM, "categories": {n: ts[0].category for n, ts in work.types.types.items()},
                "ops": ops}

    def test_1_committed_units_are_no_operation(self):
        for u, c in Shared.done.items():
            # dry: were a unit not a no-operation, the difference is reported and still not applied
            # the record's manual items are done (the applier committed with --hand-done)
            (rc, plan, outcome), text = quiet(G.run_unit, u, f"{c}^", True, TEST / "units", hand_done=True)
            self.assertEqual(rc, 0, text)
            self.assertLessEqual(len(plan.problems), plan.manual, text)
            self.assertIsNotNone(outcome)
            self.assertEqual((outcome.mode, outcome.committed, outcome.changes, outcome.problems),
                             ("trial", False, [], []), text)
            self.assertFalse((TEST / "units" / u / "result_apply.tsv").exists())
            self.assertIn("0 changes", text)
        self.assertTrue(any(o for u in Shared.done
                            for o in __import__("json").loads((TEST / "units" / u / "ops.json").read_text(encoding="utf-8"))["ops"]),
                        "the committed units gave no operation at all: nothing was compared")
        self.unchanged("after_units")

    def test_2_dry_run_reports_and_changes_nothing(self):
        ops = self.changing_ops()
        (rc, outcome), text = quiet(G.run_ops, self.doc(ops), TEST / "dry", True)
        self.assertEqual(rc, 0, text)
        self.assertEqual((outcome.mode, outcome.committed, outcome.problems), ("trial", False, []), text)
        # every operation changes something, in the order of the list
        self.assertEqual(sorted({i for i, _, _ in outcome.changes}), list(range(len(ops))), text)
        self.assertIn("dry run, rolled back", text)
        self.assertFalse((TEST / "dry" / "result_apply.tsv").exists())
        detail = {i: [d for j, _, d in outcome.changes if j == i] for i in range(len(ops))}
        self.assertTrue(any("GHIDRA_APPLY_TEST_MEMBER" in d for d in detail[0]))
        self.assertTrue(any(ops[1]["fields"][0]["name"] in d for d in detail[1]))
        self.assertTrue(any(d.startswith("deleted reference") for d in detail[2]))
        self.assertTrue(any(d.startswith("renamed label") for d in detail[3]))
        self.assertTrue(any(d.startswith("data at") for d in detail[3]))
        self.assertTrue(any(d.startswith("created label") for d in detail[4]))
        self.assertTrue(any(d.startswith("signature of") for d in detail[5]))
        # the renamed member's comment is dropped, and said: its text is the snapshot's
        old = ops[1]["fields"][0]["name"][:-len("_test")]
        types = self.before["data_types.txt"].decode("utf-8")
        block = types[types.index(f"struct {ops[1]['category']}/{ops[1]['name']} |"):]
        comment = re.search(rf"^    \+0x0+ \| \S+\s*\| \S+ \| {old} \| (.+)$", block, re.M).group(1)
        notes = [d for i, _, d in outcome.notes if i == 1]
        self.assertEqual(len(notes), 1, text)
        self.assertIn(f"+0x0 {old}: the member's comment was dropped with its name: {comment}", notes[0])
        self.assertIn(f"note [1] struct (test): {notes[0]}", text)
        self.unchanged("after_dry")

    def test_3_failure_in_the_real_run_rolls_everything_back(self):
        ops = self.changing_ops() + [{"op": "fail", "source": "test", "when": "apply"}]
        (rc, outcome), text = quiet(G.run_ops, self.doc(ops), TEST / "rollback", False)
        self.assertEqual(rc, 1, text)
        self.assertEqual((outcome.mode, outcome.committed), ("apply", False), text)
        # the real run made every change before the failing last operation, and reports that one
        self.assertEqual(sorted({i for i, _, _ in outcome.changes}), list(range(len(ops) - 1)), text)
        self.assertEqual([(i, op) for i, op, _ in outcome.problems], [(len(ops) - 1, "fail")], text)
        self.assertIn(f"FAILED at operation [{len(ops) - 1}] fail", text)
        trial = (TEST / "rollback" / "result_trial.tsv").read_text(encoding="utf-8")
        self.assertIn("\tproblems=0", trial)
        self.unchanged("after_rollback")

    def test_4_problems_are_all_listed_before_anything_is_done(self):
        ops = self.changing_ops()
        work, wroot = Shared.tree("")
        _, text = ref_unit()
        named = next(r for r in tag_rows(text) if r[2] == "同名")
        addr = named[0]
        other = f"{int(addr, 16) + 1:08x}"
        bad_struct = copy.deepcopy(ops[1])
        bad_struct["fields"][0]["type"] = "struct:no_such_struct_anywhere"
        # a struct that another struct holds by value, one byte longer
        inner = sorted(n for f in ops[1]["fields"] for n in G.by_value(f["type"]))[0]
        plan = G.Plan()
        G.type_ops(work, [inner], plan)
        grown = copy.deepcopy(plan.ops[0])
        grown["fields"].append({"offset": grown["size"], "size": 1, "name": "one_more", "type": "u1"})
        grown["size"] += 1
        # a parameter type of another size
        narrow = copy.deepcopy(ops[5])
        narrow["params"][0]["type"] = "u1"
        bad = [bad_struct,
               grown,
               {"op": "label_create", "source": "test", "addr": other, "name": named[1]},
               {"op": "data", "source": "test", "addr": other, "type": "u2"},
               narrow,
               {"op": "label_create", "source": "test", "addr": addr, "name": "ghidra_apply_test_second"},
               {"op": "data", "source": "test", "addr": addr, "name": "ghidra_apply_test_third", "type": "arr(u1,8)"},
               {"op": "data", "source": "test", "addr": addr, "type": "arr(u1,0)"},
               {"op": "label_delete", "source": "test", "addr": "0000000g", "name": "x"},
               dict(copy.deepcopy(ops[5]), func="fd2_no_such_function_anywhere"),
               {"op": "fail", "source": "test", "when": "trial"}]
        ops = [ops[0]] + bad + ops[2:3]
        # dry: were a problem missed, the list is still not applied
        (rc, outcome), text = quiet(G.run_ops, self.doc(ops), TEST / "problems", True)
        self.assertEqual(rc, 2, text)
        self.assertEqual(outcome.mode, "trial")
        why = {i: d for i, _, d in outcome.problems}
        # the second label_create (index 6) succeeds: it is what gives the address several labels
        self.assertEqual(sorted(why), [1, 2, 3, 4, 5, 7, 8, 9, 10, 11], text)
        self.assertIn("Ghidra has no function fd2_no_such_function_anywhere", why[10])
        self.assertEqual([n for n in outcome.notes if "no function" in n[2]], [])
        self.assertIn("no_such_struct_anywhere", why[1])
        self.assertIn("changes size", why[2])
        self.assertIn("already at", why[3])
        self.assertIn("inside the data item", why[4])
        self.assertIn("bytes", why[5])
        self.assertIn("several labels", why[7])
        self.assertIn("arr(u1,0)", why[8])
        self.assertIn("bad address", why[9])
        self.assertIn(f"{len(why)} operations cannot be carried out", text)
        self.assertFalse((TEST / "problems" / "result_apply.tsv").exists())
        self.unchanged("after_problems")

    def test_5_record_problem_stops_before_ghidra(self):
        u, text = ref_unit()
        rec = TEST / "bad_record" / f"{u}.md"
        rec.parent.mkdir(parents=True, exist_ok=True)
        named = next(r for r in tag_rows(text) if r[2] == "同名")
        # one more row inside the label table, right after the label's own row
        line = next(l for l in text.split("\n") if l.startswith(f"| {named[0]} | {named[1]} |"))
        bad = f"| {named[0]} | no_such_label_anywhere | 拆開 | a piece of it | {named[4]} |"
        rec.write_text(text.replace("| 保留引用 |", "| 刪除引用 |").replace(line, line + "\n" + bad), encoding="utf-8")
        self.assertEqual(len(tag_rows(rec.read_text(encoding="utf-8"))), len(tag_rows(text)) + 1)
        # dry: this test must not change Ghidra even if the problem were missed
        (rc, plan, outcome), out = quiet(G.run_unit, u, "HEAD", True, TEST / "bad_unit", REPO, rec)
        self.assertEqual(rc, 2, out)
        self.assertIsNone(outcome)
        self.assertEqual(len(plan.problems), 1, out)
        self.assertTrue(any(o["op"] == "ref_delete" for o in plan.ops))
        self.assertFalse((TEST / "bad_unit" / u / "ops.json").exists())
        self.unchanged("after_bad_record")

    def test_7_hand_done_skips_what_the_record_lists_as_manual(self):
        u, text = ref_unit()
        named = next(r for r in tag_rows(text) if r[2] == "同名")
        kept = [r for r in tag_rows(text) if r[2] == "保留引用"]
        line = next(l for l in text.split("\n") if l.startswith(f"| {named[0]} | {named[1]} |"))
        bad = f"| {named[0]} | no_such_label_anywhere | 拆開 | a piece of it | {named[4]} |"
        base = text.replace("| 保留引用 |", "| 刪除引用 |").replace(line, line + "\n" + bad)
        i = base.index("\n## ", base.index("\n## 套用\n") + 1)      # the end of the apply section

        def run(name: str, items: int, hand_done: bool):
            rec = TEST / "hand_done" / name / f"{u}.md"
            rec.parent.mkdir(parents=True, exist_ok=True)
            manual = "\n### 手動\n\n" + "".join(f"- item {k} done through MCP\n" for k in range(items)) if items else ""
            rec.write_text(base[:i] + "\n" + manual + base[i:], encoding="utf-8")
            self.assertEqual(G.manual_items(rec.read_text(encoding="utf-8")), items)
            # always dry: nothing of this test is applied
            return quiet(G.run_unit, u, "HEAD", True, TEST / "hand_done" / name / "out", REPO, rec, hand_done)

        # listed as manual and --hand-done: the item is printed and skipped, the rest is tried
        (rc, plan, outcome), out = run("covered", 1, True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(plan.problems), 1, out)
        self.assertIn("problem: ", out)
        self.assertIn("skipped 1 items as done by hand", out)
        self.assertEqual((outcome.mode, outcome.committed, outcome.problems), ("trial", False, []), out)
        self.assertEqual([op for _, op, _ in outcome.changes], ["ref_delete"] * len(kept), out)
        # listed, without the flag: as before, nothing is done
        (rc, plan, outcome), out = run("no_flag", 1, False)
        self.assertEqual((rc, outcome), (2, None), out)
        self.assertNotIn("skipped", out)
        # the flag, but the record lists fewer manual items than are to be skipped
        (rc, plan, outcome), out = run("not_listed", 0, True)
        self.assertEqual((rc, outcome), (2, None), out)
        self.assertIn("--hand-done refused: the record lists 0 manual items", out)
        self.assertFalse((TEST / "hand_done" / "not_listed" / "out" / u / "ops.json").exists())
        self.unchanged("after_hand_done")

    def test_6_commit_branch_without_a_change(self):
        """The real run of a list that changes nothing commits its (empty) transaction."""
        u, c, _ = struct_unit()
        work, wroot = Shared.tree("")
        plan = G.Plan()
        G.type_ops(work, [u], plan)
        d = TEST / "empty"
        d.mkdir(parents=True, exist_ok=True)
        f = d / "ops.json"
        f.write_text(__import__("json").dumps(self.doc(plan.ops)), encoding="utf-8")
        t = G.execute(f, "trial", d / "result_trial.tsv")
        self.assertEqual((t.committed, t.changes, t.problems), (False, [], []),
                         "the list would change Ghidra: the real run is not made")
        o = G.execute(f, "apply", d / "result_apply.tsv")
        self.assertEqual((o.committed, o.changes, o.problems), (True, [], []))
        self.unchanged("after_empty")


if __name__ == "__main__":
    unittest.main(verbosity=2)

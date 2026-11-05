"""Tests of tools/ghidra_align/ against the live Ghidra (FD2.LE open, MCP on 127.0.0.1:8089).

    python tools/ghidra_align/test_ghidra_align.py

Output goes to workspace/ghidra_align/test/, emptied first; the tests only read what they wrote.
The real facts are cross-checked with the committed Ghidra snapshot (ghidra_snapshot/) and with
an independent scan of src/. Injected errors are made on copies: a copy of the real facts in
which one real function is made fully aligned (a simulated Ghidra change), a copy of src/, and
record files written by the test.
"""
from __future__ import annotations

import collections
import re
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ghidra_align as ga  # noqa: E402

TEST = ga.WORKSPACE / "ghidra_align" / "test"
SNAP = ga.REPO / "ghidra_snapshot"
F = "fd2_tick_status_effects_and_show_messages"   # a real function with one parameter and a header


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def save_facts(d: Path, name: str, rows: list[dict]) -> None:
    lines = (d / name).read_text(encoding="utf-8").split("\n")
    cols = lines[0].split("\t")
    with (d / name).open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(esc(r[c]) for c in cols) + "\n")


def snapshot_functions() -> dict[str, dict]:
    """name -> entry, cc, parameter names, varargs, from ghidra_snapshot/functions.txt."""
    out = {}
    for ln in (SNAP / "functions.txt").read_text(encoding="utf-8").split("\n"):
        if not re.match(r"[0-9a-f]{8} \|", ln):
            continue
        cols = ln.split(" | ")
        proto = cols[7]
        # "<return> <cc> <name>(<args>)"; CRT names may contain '$' or '@'
        head, args = proto.split("(", 1)
        name, args = head.split()[-1].lstrip("*"), args[:-1]
        names = [] if args in ("", "void") else [a.split()[-1].lstrip("*") for a in args.split(", ")]
        out[name] = {"entry": cols[0], "cc": cols[2], "params": [n for n in names if n != "..."],
                     "varargs": "..." in names}
    return out


def snapshot_plates() -> dict[str, str]:
    """entry -> plate text, from ghidra_snapshot/comments.txt."""
    out, cur, buf = {}, None, []
    for ln in (SNAP / "comments.txt").read_text(encoding="utf-8").split("\n") + ["=== 00000000 [END]"]:
        # a block opens only with the exact "=== <address> [<type>]" line: comment text itself can
        # contain lines starting with "=== "
        m = re.fullmatch(r"=== ([0-9a-f]{8}) \[(\w+)\]", ln)
        if m:
            if cur:
                out[cur] = "\n".join(buf).rstrip("\n")
            cur, buf = (m.group(1) if m.group(2) == "PLATE" else None), []
        elif cur:
            buf.append(ln)
    return out


def independent_defs(root: Path) -> collections.Counter:
    """Names of fd2_ / main function definitions found by a plain regex over the .c files: a line
    starting in column 0 with a declarator, then a line that is exactly "{"."""
    pat = re.compile(r"^(?![ \t#/*])[^;{}=]*?\b(fd2_\w+|main)\s*\([^;{}]*\)[ \t]*(?:/\*[^\n]*\*/)?\s*\n\{",
                     re.M)
    names = collections.Counter()
    for p in sorted(root.rglob("*.c")):
        text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()),
                      p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        for m in pat.finditer(text):
            names[m.group(1)] += 1
    return names


class RealFacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(TEST, ignore_errors=True)
        cls.a, cls.b = TEST / "a", TEST / "b"
        ga.collect(cls.a)
        ga.collect(cls.b)
        cls.funcs, cls.instrs = ga.load_facts(cls.a)
        cls.src = ga.parse_src()

    def test_deterministic(self):
        for n in ga.FACT_FILES:
            self.assertEqual((self.a / n).read_bytes(), (self.b / n).read_bytes(), n)

    def test_files_utf8_lf(self):
        for n in ga.FACT_FILES:
            raw = (self.a / n).read_bytes()
            raw.decode("utf-8")
            self.assertNotIn(b"\r", raw, n)
            self.assertTrue(raw.endswith(b"\n"), n)

    def test_functions_match_snapshot(self):
        snap = {n: v for n, v in snapshot_functions().items() if n.startswith("fd2_") or n == "main"}
        self.assertEqual(set(self.funcs), set(snap))
        for n, g in self.funcs.items():
            s = snap[n]
            self.assertEqual(g.entry, s["entry"], n)
            self.assertEqual(g.cc, s["cc"], n)
            self.assertEqual([p["name"] for p in g.params], s["params"], n)
            self.assertEqual(g.varargs, s["varargs"], n)

    def test_plates_match_snapshot(self):
        snap = snapshot_plates()
        for g in self.funcs.values():
            self.assertEqual(g.plate.replace("\r\n", "\n").rstrip("\n"), snap.get(g.entry, ""), g.name)

    def test_override_and_caller_facts(self):
        names = {r["entry"]: r["name"] for r in ga.read_facts_tsv(self.a / "functions.tsv")}
        for g in self.funcs.values():
            for o in g.overrides:
                self.assertIn(int(o["instr"], 16), self.instrs)
                self.assertNotEqual(o["override"], "NONE")
        rows = ga.read_facts_tsv(self.a / "callers.tsv")
        self.assertGreater(len(rows), 0)
        for r in rows:
            self.assertIn(int(r["site"], 16), self.instrs, r)
            self.assertIn(r["entry"], names)
        # a CALL_RETURN override turns its JMP into a call reference to the jump target
        for g in self.funcs.values():
            for o in g.overrides:
                target = re.search(r"0x([0-9a-f]+)$", o["text"])
                if target and f"{int(target.group(1), 16):08x}" in names:
                    self.assertTrue(any(r["site"] == o["instr"] for r in rows), o)

    def test_error_bookmarks_match_snapshot(self):
        snap = set()
        for ln in (SNAP / "bookmarks.txt").read_text(encoding="utf-8").split("\n"):
            cols = ln.split(" | ")
            if len(cols) >= 3 and cols[1] == "Error":
                snap.add((cols[0], cols[2]))
        got = {(r["addr"], r["category"]) for r in ga.read_facts_tsv(self.a / "error_bookmarks.tsv")}
        self.assertEqual(got, snap)

    def test_src_definitions_independent(self):
        ind = independent_defs(ga.SRC)
        mine = collections.Counter({n: len(ds) for n, ds in self.src.defs.items()})
        self.assertEqual(mine, ind)

    def test_header_addresses_name_ghidra_entries(self):
        checked = 0
        for n, ds in self.src.defs.items():
            for d in ds:
                if d.header is None:
                    continue
                m = re.match(re.escape(n) + r"(?:\([^)]*\))?\s*@\s*0x([0-9A-Fa-f]+)", d.header)
                if m:
                    checked += 1
                    self.assertEqual(int(m.group(1), 16), int(self.funcs[n].entry, 16), n)
        self.assertGreater(checked, 0)

    def test_default_cc_from_build_flags(self):
        self.assertIn(" -3s ", ga.BUILD_SCRIPT.read_text(encoding="utf-8").split("CF = ")[1].split("\n")[0])
        self.assertEqual(self.src.default_cc, "__cdecl")

    def test_real_report(self):
        res = ga.analyze(self.a)
        self.assertEqual(res.errs, [])
        kinds = {x.kind for x in res.diffs}
        self.assertLessEqual(kinds, set(ga.KIND_ORDER))
        no_src = {x.func for x in res.diffs if x.kind == "no-src"}
        self.assertEqual(no_src, set(self.funcs) - set(independent_defs(ga.SRC)))
        ov = [x for x in res.diffs if x.kind == "flow-override"]
        self.assertEqual(len(ov), sum(len(g.overrides) for g in self.funcs.values()))

    def test_partial_collection(self):
        d = TEST / "partial"
        ga.collect(d, [F, "main"])
        funcs, _ = ga.load_facts(d)
        self.assertEqual(set(funcs), {F, "main"})
        full = self.funcs[F]
        self.assertEqual([p["name"] for p in funcs[F].params], [p["name"] for p in full.params])
        self.assertEqual(funcs[F].decomp, full.decomp)

    def test_builtin_type_descriptors(self):
        d = TEST / "types"
        resp = ga.post_script(d.as_posix() + " @types")
        console = resp.get("console_output", "")
        self.assertTrue(resp.get("success"), console[-800:])
        self.assertRegex(console, r"(?m)^Program: FD2\.LE")
        got = {r["name"]: r["desc"] for r in ga.read_facts_tsv(d / "types.tsv")}
        self.assertEqual(got, {
            "byte": "u1", "sbyte": "s1", "char": "char:1", "uchar": "u1", "schar": "s1",
            "bool": "bool:1", "short": "s2", "ushort": "u2", "word": "u2", "int": "s4", "uint": "u4",
            "dword": "u4", "long": "s4", "ulong": "u4", "undefined1": "undef:1", "undefined4": "undef:4",
            "undefined": "undef:1", "float": "float:4", "double": "float:8", "void": "void",
            "uchar *": "ptr(u1)", "pointer": "ptr(undef:0)", "u8_alias": "td:u8_alias=u1",
            "byte[10]": "arr(u1,10)"})

    def test_output_must_be_in_workspace(self):
        with self.assertRaises(ValueError):
            ga.collect(ga.REPO / "tools" / "ghidra_align" / "x")
        with self.assertRaises(ValueError):
            ga.collect(TEST / "bad", ["a,b"])


class Injected(unittest.TestCase):
    """One real function made aligned in a copy of the facts; each test changes one thing."""

    @classmethod
    def setUpClass(cls):
        cls.base = TEST / "inj_base"
        ga.collect(cls.base)   # its own fresh collection, emptied first
        src = ga.parse_src()
        cls.default_cc = src.default_cc
        cls.sdef = src.defs[F][0]
        funcs, _ = ga.load_facts(cls.base)
        cls.entry = funcs[F].entry
        cls.callers = funcs[F].callers
        cls.align(cls.base, cls.entry, cls.sdef)

    @staticmethod
    def rows(d: Path, name: str) -> list[dict]:
        return ga.read_facts_tsv(d / name)

    @classmethod
    def align(cls, d: Path, entry: str, sdef: ga.SrcDef) -> None:
        """Simulated Ghidra change: F's signature, plate, locals and decompiler names as src/
        says, and no flow override in F."""
        fr = cls.rows(d, "functions.tsv")
        for r in fr:
            if r["entry"] == entry:
                r.update(cc=cls.default_cc, varargs="0", custom_storage="0", ret=sdef.ret)
        save_facts(d, "functions.tsv", fr)
        pr = [r for r in cls.rows(d, "params.tsv") if r["entry"] != entry]
        for i, p in enumerate(sdef.params):
            pr.append({"entry": entry, "ordinal": str(i), "name": p.name, "source": "USER_DEFINED",
                       "storage": f"Stack[0x{4 + 4 * i:x}]:4", "type": p.type})
        save_facts(d, "params.tsv", pr)
        lr = cls.rows(d, "locals.tsv")
        for r in lr:
            if r["entry"] == entry:
                r["source"] = "USER_DEFINED"
        save_facts(d, "locals.tsv", lr)
        dr = [r for r in cls.rows(d, "decomp.tsv") if not (r["entry"] == entry and
              (r["locked"] != "1" and r["class"] != "HighParam"))]
        save_facts(d, "decomp.tsv", dr)
        plr = cls.rows(d, "plates.tsv")
        for r in plr:
            if r["entry"] == entry:
                r["plate"] = sdef.header
        save_facts(d, "plates.tsv", plr)
        save_facts(d, "overrides.tsv", [r for r in cls.rows(d, "overrides.tsv") if r["entry"] != entry])

    def setUp(self):
        self.d = TEST / f"inj_{self._testMethodName}"
        shutil.rmtree(self.d, ignore_errors=True)
        shutil.copytree(self.base, self.d)
        self.rec = self.d / "records"
        self.rec.mkdir()
        self.write_records([], [])
        self.src_root = ga.SRC

    def write_records(self, overrides: list[list[str]], no_src: list[list[str]]) -> None:
        for name, cols, rows in (("flow_overrides.tsv", ga.OVERRIDE_COLS, overrides),
                                 ("no_src.tsv", ga.NO_SRC_COLS, no_src)):
            (self.rec / name).write_text("\t".join(cols) + "\n" + "".join("\t".join(r) + "\n" for r in rows),
                                         encoding="utf-8", newline="\n")

    def copy_src(self) -> Path:
        root = self.d / "src"
        shutil.copytree(ga.SRC, root)
        self.src_root = root
        return root

    def edit(self, name: str, fn) -> None:
        rows = self.rows(self.d, name)
        rows = fn(rows)
        save_facts(self.d, name, rows)

    def edit_entry(self, fname: str, **kw) -> None:
        def f(rows):
            for r in rows:
                if r["entry"] == self.entry:
                    r.update(kw)
            return rows
        self.edit(fname, f)

    def result(self) -> ga.Result:
        return ga.analyze(self.d, self.src_root, self.rec)

    def kinds(self) -> list[str]:
        res = self.result()
        self.assertEqual(res.errs, [])
        return sorted(x.kind for x in res.diffs if x.func == F)

    def errs(self) -> list[str]:
        return self.result().errs

    def src_file(self, root: Path) -> Path:
        return root.parent / self.sdef.path

    # -- the clean function
    def test_aligned_function_has_no_difference(self):
        self.assertEqual(self.kinds(), [])

    def test_plate_with_caller_list(self):
        plate = self.sdef.header + "\n\nCallers:\n" + "\n".join("  " + c for c in sorted(self.callers))
        self.edit_entry("plates.tsv", plate=plate + "\n")
        self.assertEqual(self.kinds(), [])

    def test_plate_with_wrong_caller_list(self):
        self.edit_entry("plates.tsv", plate=self.sdef.header + "\n\nCallers:\n  fd2_nobody")
        self.assertEqual(self.kinds(), ["plate"])
        detail = next(x.detail for x in self.result().diffs if x.func == F)
        self.assertIn("fd2_nobody", detail)   # points at the wrong caller line

    def test_error_bookmark(self):
        def f(rows):
            return rows + [{"addr": self.entry, "category": "Bad Instruction", "func": F, "comment": "x"},
                           {"addr": "00000001", "category": "Bad Instruction", "func": "", "comment": "y"}]
        self.edit("error_bookmarks.tsv", f)
        self.assertEqual(self.kinds(), ["error-bookmark"])
        self.assertIn("-", {x.func for x in self.result().diffs if x.kind == "error-bookmark"})
        part = ga.analyze(self.d, self.src_root, self.rec, partial=True)
        self.assertEqual({x.func for x in part.diffs if x.kind == "error-bookmark"}, {F})

    def test_plate_differs(self):
        self.edit_entry("plates.tsv", plate=self.sdef.header.replace("team", "Team", 1))
        self.assertEqual(self.kinds(), ["plate"])

    def test_plate_missing(self):
        self.edit_entry("plates.tsv", plate="")
        self.assertEqual(self.kinds(), ["plate"])

    # -- signature
    def test_cc(self):
        self.edit_entry("functions.tsv", cc="__watcall")
        self.assertEqual(self.kinds(), ["cc"])

    def test_custom_storage(self):
        self.edit_entry("functions.tsv", custom_storage="1")
        self.assertEqual(self.kinds(), ["custom-storage"])

    def test_varargs(self):
        self.edit_entry("functions.tsv", varargs="1")
        self.assertEqual(self.kinds(), ["varargs"])

    def test_return_type(self):
        self.edit_entry("functions.tsv", ret="s4")
        self.assertEqual(self.kinds(), ["return-type"])

    def test_return_undefined(self):
        self.edit_entry("functions.tsv", ret="td:undefined4=undef:4")
        self.assertEqual(self.kinds(), ["return-type", "return-undefined"])

    def test_typedef_on_ghidra_side_is_transparent(self):
        self.edit_entry("params.tsv", type="td:uint32=u4")
        self.assertEqual(self.kinds(), [])

    def test_param_name(self):
        self.edit_entry("params.tsv", name="team_id")
        self.assertEqual(self.kinds(), ["param-name"])

    def test_param_auto_name(self):
        self.edit_entry("params.tsv", name="param_1", source="DEFAULT")
        self.assertEqual(self.kinds(), ["param-auto-name", "param-name"])

    def test_param_type(self):
        self.edit_entry("params.tsv", type="s4")
        self.assertEqual(self.kinds(), ["param-type"])

    def test_param_undefined(self):
        self.edit_entry("params.tsv", type="ptr(undef:4)")
        self.assertEqual(self.kinds(), ["param-type", "param-undefined"])

    def test_param_count(self):
        def f(rows):
            return rows + [{"entry": self.entry, "ordinal": "1", "name": "extra", "source": "USER_DEFINED",
                            "storage": "Stack[0x8]:4", "type": "u4"}]
        self.edit("params.tsv", f)
        self.assertEqual(self.kinds(), ["param-count"])

    # -- locals and decompiler names
    def add_decomp(self, name: str, cls: str = "HighLocal", locked: str = "0") -> None:
        self.edit("decomp.tsv", lambda rows: rows + [{"entry": self.entry, "kind": "var", "name": name,
                                                       "class": cls, "locked": locked}])

    def test_local_auto(self):
        self.add_decomp("iVar1")
        self.assertEqual(self.kinds(), ["local-auto"])

    def test_uncommitted_derived_name_is_auto(self):
        self.add_decomp("team_00")
        self.assertEqual(self.kinds(), ["local-auto"])

    def test_committed_local_passes(self):
        self.add_decomp("char_iter_copy", locked="1")
        self.assertEqual(self.kinds(), [])

    def test_register_live_in(self):
        self.add_decomp("in_EAX")
        self.add_decomp("unaff_ESI")
        self.assertEqual(self.kinds(), ["register-live-in", "register-live-in"])

    def test_stack_live_in(self):
        self.add_decomp("in_stack_00000008")
        self.assertEqual(self.kinds(), ["stack-live-in"])

    def test_db_local_auto(self):
        self.edit_entry("locals.tsv", source="DEFAULT")
        n = sum(1 for r in self.rows(self.d, "locals.tsv") if r["entry"] == self.entry)
        self.assertGreater(n, 0)
        self.assertEqual(self.kinds(), ["db-local-auto"] * n)

    def test_decompile_error(self):
        self.edit("decomp.tsv", lambda rows: [r for r in rows if r["entry"] != self.entry] +
                  [{"entry": self.entry, "kind": "error", "name": "timeout", "class": "", "locked": ""}])
        self.assertEqual(self.kinds(), ["decompile-error"])

    # -- flow overrides and their records
    def add_override(self) -> str:
        instr = self.entry   # an instruction start inside F
        self.edit("overrides.tsv", lambda rows: rows + [{"entry": self.entry, "instr": instr,
                                                         "override": "CALL_RETURN", "text": "PUSH EBX"}])
        return instr

    def test_flow_override_without_reason(self):
        self.add_override()
        self.assertEqual(self.kinds(), ["flow-override"])

    def test_flow_override_with_reason(self):
        i = self.add_override()
        self.write_records([[i, F, "CALL_RETURN", "kept: shows the tail call", i, "agent"]], [])
        self.assertEqual(self.kinds(), [])

    def test_record_with_crlf_line_ends(self):
        i = self.add_override()
        self.write_records([[i, F, "CALL_RETURN", "kept", i, "agent"]], [])
        for name in ("flow_overrides.tsv", "no_src.tsv"):
            p = self.rec / name
            p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.kinds(), [])

    def test_record_wrong_override_type(self):
        i = self.add_override()
        self.write_records([[i, F, "BRANCH", "r", i, "agent"]], [])
        self.assertTrue(any("override at" in e for e in self.errs()))

    def test_record_wrong_function(self):
        i = self.add_override()
        self.write_records([[i, "main", "CALL_RETURN", "r", i, "agent"]], [])
        self.assertTrue(any(f"is in {F}" in e for e in self.errs()))

    def test_record_stale_override(self):
        self.write_records([[self.entry, F, "CALL_RETURN", "r", self.entry, "agent"]], [])
        self.assertTrue(any("no flow override at" in e for e in self.errs()))

    def test_record_stale_override_ignored_only_in_partial_run_outside_the_list(self):
        self.write_records([[self.entry, "fd2_other", "CALL_RETURN", "r", self.entry, "agent"]], [])
        self.assertTrue(any("no flow override at" in e for e in self.errs()))
        res = ga.analyze(self.d, self.src_root, self.rec, partial=True)
        self.assertFalse(any("no flow override at" in e for e in res.errs))

    def test_record_duplicate(self):
        i = self.add_override()
        row = [i, F, "CALL_RETURN", "r", i, "agent"]
        self.write_records([row, row], [])
        self.assertTrue(any("recorded twice" in e for e in self.errs()))

    def test_record_judge_script(self):
        i = self.add_override()
        self.write_records([[i, F, "CALL_RETURN", "r", i, "script"]], [])
        self.assertTrue(any("judge cannot be script" in e for e in self.errs()))

    def test_record_empty_column(self):
        i = self.add_override()
        self.write_records([[i, F, "CALL_RETURN", " ", i, "agent"]], [])
        self.assertTrue(any("empty column" in e for e in self.errs()))

    def test_record_basis_not_an_instruction(self):
        i = self.add_override()
        bad = f"{int(self.entry, 16) + 1:08x}"
        self.write_records([[i, F, "CALL_RETURN", "r", bad, "agent"]], [])
        self.assertTrue(any("is not an instruction start" in e for e in self.errs()))

    def test_record_basis_descending(self):
        i = self.add_override()
        funcs, instrs = ga.load_facts(self.d)
        a, b = sorted(x for x in instrs if x >= int(self.entry, 16))[:2]
        self.write_records([[i, F, "CALL_RETURN", "r", f"{b:x}-{a:x}", "agent"]], [])
        self.assertTrue(any("descending" in e for e in self.errs()))

    def test_record_bad_basis_token(self):
        i = self.add_override()
        self.write_records([[i, F, "CALL_RETURN", "r", "0x" + i, "agent"]], [])
        self.assertTrue(any("bad basis" in e for e in self.errs()))

    def test_record_bad_header(self):
        (self.rec / "no_src.tsv").write_text("func\treason\tjudge\n", encoding="utf-8")
        self.assertTrue(any("header must be" in e for e in self.errs()))

    def test_record_missing_file(self):
        (self.rec / "flow_overrides.tsv").unlink()
        self.assertTrue(any("missing" in e for e in self.errs()))

    def test_record_wrong_column_count(self):
        (self.rec / "no_src.tsv").write_text("func\treason\tbasis\tjudge\nx\ty\n", encoding="utf-8")
        self.assertTrue(any("columns" in e for e in self.errs()))

    # -- no src definition
    def remove_definition(self) -> None:
        root = self.copy_src()
        p = root / Path(self.sdef.path).relative_to("src")
        text = p.read_text(encoding="utf-8")
        new = text.replace(f"void {F}(uint32 team)", f"void {F}_gone(uint32 team)", 1)
        self.assertNotEqual(text, new)
        p.write_text(new, encoding="utf-8", newline="")

    def test_no_src(self):
        self.remove_definition()
        self.assertEqual(self.kinds(), ["no-src"])

    def test_no_src_recorded(self):
        self.remove_definition()
        self.write_records([], [[F, "fragment", self.entry, "agent"]])
        self.assertEqual(self.kinds(), [])

    def test_no_src_record_for_function_with_src(self):
        self.write_records([], [[F, "fragment", self.entry, "agent"]])
        self.assertTrue(any("has a src/ definition" in e for e in self.errs()))

    def test_no_src_record_for_unknown_function(self):
        self.write_records([], [["fd2_not_in_ghidra", "x", self.entry, "agent"]])
        self.assertTrue(any("not a game function" in e for e in self.errs()))

    def test_no_src_still_gets_ghidra_only_checks(self):
        self.remove_definition()
        self.write_records([], [[F, "fragment", self.entry, "agent"]])
        self.edit_entry("params.tsv", name="param_1", source="DEFAULT")
        self.add_decomp("uVar3")
        self.assertEqual(self.kinds(), ["local-auto", "param-auto-name"])

    # -- src side
    def rewrite_src(self, old: str, new: str) -> None:
        root = self.copy_src()
        p = root / Path(self.sdef.path).relative_to("src")
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")

    def test_header_missing(self):
        self.rewrite_src(f" * {F} @", f" * the ticker {F} @")
        self.assertEqual(self.kinds(), ["header-missing"])

    def test_enum_comment(self):
        self.rewrite_src(f"void {F}(uint32 team)", f"void {F}(uint32 /* enum team_id */ team)")
        self.assertEqual(self.kinds(), ["param-type"])          # Ghidra still u4
        self.edit_entry("params.tsv", type="td:team_t=enum:team_id:4")
        self.assertEqual(self.kinds(), [])
        self.edit_entry("params.tsv", type="enum:team_id:1")
        self.assertEqual(self.kinds(), ["param-type"])          # size differs
        self.edit_entry("params.tsv", type="enum:other:4")
        self.assertEqual(self.kinds(), ["param-type"])          # name differs

    def test_ghidra_enum_without_src_comment(self):
        self.edit_entry("params.tsv", type="enum:team_id:4")
        self.assertEqual(self.kinds(), ["param-type"])

    def test_pragma_aux_modify_keeps_cc(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#pragma aux {F} modify [eax ecx edx ebx]\nvoid {F}(uint32 team)\n{{")
        self.assertEqual(self.kinds(), [])

    def test_pragma_aux_parm_is_not_derivable(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#pragma aux {F} parm [eax] \\\n    modify [eax]\nvoid {F}(uint32 team)\n{{")
        self.assertEqual(self.kinds(), ["pragma-aux"])

    def test_pragma_aux_parent_is_not_derivable(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#pragma aux (__watcall) {F} modify [eax]\nvoid {F}(uint32 team)\n{{")
        self.assertEqual(self.kinds(), ["pragma-aux"])

    def test_pragma_aux_modify_with_comment(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#pragma aux {F} /* ebx is clobbered */ \\\n    modify [eax ecx edx ebx]\n"
                         f"void {F}(uint32 team)\n{{")
        self.assertEqual(self.kinds(), [])

    def edit_protos(self, old: str, new: str) -> None:
        if self.src_root == ga.SRC:
            self.copy_src()
        p = self.src_root / "include" / "protos.h"
        text = p.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1)
        p.write_text(text.replace(old, new), encoding="utf-8", newline="")

    def test_cc_keyword_on_prototype(self):
        self.edit_protos(f"void {F}(uint32 team);", f"void __watcall {F}(uint32 team);")
        self.assertEqual(self.kinds(), ["cc"])
        self.edit_entry("functions.tsv", cc="__watcall")
        self.assertEqual(self.kinds(), [])

    def test_cc_keywords_differ(self):
        self.edit_protos(f"void {F}(uint32 team);", f"void __watcall {F}(uint32 team);")
        p = self.src_root / Path(self.sdef.path).relative_to("src")
        text = p.read_text(encoding="utf-8")
        p.write_text(text.replace(f"void {F}(uint32 team)\n{{", f"void __stdcall {F}(uint32 team)\n{{", 1),
                     encoding="utf-8", newline="")
        self.assertEqual(self.kinds(), ["src-ambiguous"])

    def test_explicit_cc_keyword(self):
        self.rewrite_src(f"void {F}(uint32 team)", f"void __watcall {F}(uint32 team)")
        self.assertEqual(self.kinds(), ["cc"])
        self.edit_entry("functions.tsv", cc="__watcall")
        self.assertEqual(self.kinds(), [])

    def test_two_definitions_differ(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#ifdef FD2_PORTABLE_C\nvoid {F}(int32 team)\n{{\n}}\n#else\n"
                         f"void {F}(uint32 team)\n{{")
        p = self.src_root / Path(self.sdef.path).relative_to("src")
        text = p.read_text(encoding="utf-8")
        # close the #else after the second definition's body: the next header line
        idx = text.index("\n}\n", text.index(f"#else\nvoid {F}")) + 3
        p.write_text(text[:idx] + "#endif\n" + text[idx:], encoding="utf-8", newline="")
        self.assertEqual(self.kinds(), ["src-ambiguous"])

    def test_two_definitions_same_prototype_share_one_header(self):
        self.rewrite_src(f"void {F}(uint32 team)\n{{",
                         f"#ifdef FD2_PORTABLE_C\nvoid {F}(uint32 team)\n{{\n}}\n#else /* asm version */\n"
                         f"void {F}(uint32 team)\n{{")
        self.assertEqual(self.kinds(), [])

    def test_unparsed_src_type(self):
        self.rewrite_src(f"void {F}(uint32 team)", f"void {F}(FILE *team)")
        self.assertEqual(self.kinds(), ["src-unparsed"])


class SrcParsing(unittest.TestCase):
    """The C reader on small files written into the workspace."""

    def parse(self, text: str, header: str = "") -> ga.Src:
        root = TEST / f"c_{self._testMethodName}"
        shutil.rmtree(root, ignore_errors=True)
        (root / "include").mkdir(parents=True)
        (root / "include" / "t.h").write_text(
            "typedef unsigned char uint8;\ntypedef unsigned long uint32;\ntypedef uint32 alias32;\n"
            "typedef struct { uint8 a; } thing;\ntypedef void (*callback)(int);\n" + header,
            encoding="utf-8")
        (root / "a.c").write_text(text, encoding="utf-8")
        return ga.parse_src(root)

    def one(self, src: ga.Src, name: str) -> ga.SrcDef:
        self.assertEqual(len(src.defs[name]), 1)
        return src.defs[name][0]

    def test_types(self):
        s = self.parse("int fd2_a(uint8 *p, alias32 n, thing *t, const char *s, unsigned short w,\n"
                       "          signed char c, callback cb, uint8 buf[4])\n{\n}\n")
        d = self.one(s, "fd2_a")
        self.assertEqual(d.ret, "s4")
        self.assertEqual([(p.name, p.type) for p in d.params],
                         [("p", "ptr(u1)"), ("n", "u4"), ("t", "ptr(struct:thing)"), ("s", "ptr(char:1)"),
                          ("w", "u2"), ("c", "s1"), ("cb", "ptr(func:callback)"), ("buf", "ptr(u1)")])

    def test_void_params_varargs_and_unnamed(self):
        s = self.parse("void fd2_v(void)\n{\n}\nint fd2_va(char *fmt, ...)\n{\n}\nint fd2_u(int)\n{\n}\n")
        self.assertEqual(self.one(s, "fd2_v").params, [])
        self.assertTrue(self.one(s, "fd2_va").varargs)
        self.assertEqual([p.name for p in self.one(s, "fd2_u").params], [None])

    def test_function_pointer_param_unparsed(self):
        s = self.parse("void fd2_f(void (*cb)(int))\n{\n}\n")
        self.assertIn("unparsed:", self.one(s, "fd2_f").params[0].type)

    def test_enum_comments(self):
        s = self.parse("uint8 /* enum team */ fd2_e(uint8 *p /* enum job */, thing *t /* enum x */)\n{\n}\n")
        d = self.one(s, "fd2_e")
        self.assertEqual(d.ret, "u1{team}")
        self.assertEqual(d.params[0].type, "ptr(u1{job})")
        self.assertIn("unparsed:", d.params[1].type)

    def test_header_rules(self):
        s = self.parse("/* ----\n * fd2_h @ 0x10\n *\n *   indented\n * ---- */\n"
                       "#ifdef X\nextern void helper(void);\n#pragma aux helper = \\\n  \"nop\"\n"
                       "void fd2_h(void)\n{\n}\n#else /* fd2_h portable */\nvoid fd2_h(void)\n{\n}\n#endif\n"
                       "/* not a header */\nvoid fd2_n(void)\n{\n}\n"
                       "/* fd2_hx is another name */\nvoid fd2_hx2(void)\n{\n}\n")
        hs = [d.header for d in s.defs["fd2_h"]]
        self.assertEqual(hs, ["fd2_h @ 0x10\n\n  indented", None])
        self.assertIsNone(self.one(s, "fd2_n").header)
        self.assertIsNone(self.one(s, "fd2_hx2").header)
        self.assertIn("helper", s.pragma_aux)

    def test_header_does_not_cross_previous_definition(self):
        s = self.parse("/* fd2_b @ 0x1 */\nvoid fd2_a(void)\n{\n}\nvoid fd2_b(void)\n{\n}\n")
        self.assertIsNone(self.one(s, "fd2_b").header)

    def test_typedef_after_function_body(self):
        s = self.parse("void fd2_a(void)\n{\n}\ntypedef uint8 late8;\nlate8 fd2_b(late8 x)\n{\n}\n")
        self.assertEqual(self.one(s, "fd2_b").ret, "u1")

    def test_not_definitions(self):
        s = self.parse("struct s { int a; };\nint table[] = { 1, 2 };\nvoid fd2_p(int x);\n"
                       "static void fd2_s(int x)\n{\n  if (x) { x = 1; }\n}\n")
        self.assertEqual(set(s.defs), {"fd2_s"})

    def test_struct_tag_names_the_typedef(self):
        s = self.parse("void fd2_t(struct tagged *a, struct other *b)\n{\n}\n",
                       "typedef struct tagged { int a; } tagged_t;\n")
        self.assertEqual([p.type for p in self.one(s, "fd2_t").params],
                         ["ptr(struct:tagged_t)", "ptr(struct:other)"])

    def test_prototype_cc_collected(self):
        s = self.parse("void __watcall fd2_p(int a);\nvoid fd2_q(int a);\nvoid (*fd2_fp)(int);\n")
        self.assertEqual(s.proto_cc["fd2_p"], {"__watcall"})
        self.assertEqual(s.proto_cc["fd2_q"], {None})
        self.assertNotIn("fd2_fp", s.proto_cc)

    def test_cc_keyword(self):
        s = self.parse("int __watcall fd2_w(int a)\n{\n}\n")
        self.assertEqual(self.one(s, "fd2_w").cc, "__watcall")

    def test_ambiguous_typedef(self):
        s = self.parse("void fd2_t(dup x)\n{\n}\n", "typedef int dup;\ntypedef uint8 dup;\n")
        self.assertIn("unparsed:", self.one(s, "fd2_t").params[0].type)

    def test_pragma_changes_cc(self):
        self.assertFalse(ga.pragma_changes_cc(["#pragma aux fd2_x modify [eax ecx edx ebx];"]))
        self.assertFalse(ga.pragma_changes_cc(["#pragma aux fd2_x modify exact [EAX]"]))
        self.assertTrue(ga.pragma_changes_cc(["#pragma aux fd2_x parm [eax] modify [eax]"]))
        self.assertTrue(ga.pragma_changes_cc(["#pragma aux fd2_x = \"nop\""]))
        self.assertTrue(ga.pragma_changes_cc(["#pragma aux fd2_x \"_alias\""]))
        self.assertTrue(ga.pragma_changes_cc(["#pragma aux (__cdecl) fd2_x modify [eax]"]))
        self.assertFalse(ga.pragma_changes_cc(["#pragma aux fd2_x /* c */ \\\n modify [eax] /* d */"]))

    def test_type_matches(self):
        self.assertTrue(ga.type_matches("enum:t:1", "u1{t}"))
        self.assertTrue(ga.type_matches("enum:t:1", "s1{t}"))
        self.assertFalse(ga.type_matches("enum:t:1", "u1"))
        self.assertFalse(ga.type_matches("u1", "u1{t}"))
        self.assertTrue(ga.type_matches(ga.strip_td("ptr(td:pt=ptr(td:b=u1))"), "ptr(ptr(u1))"))
        self.assertFalse(ga.type_matches("char:1", "u1"))
        self.assertFalse(ga.type_matches("bool:1", "u1"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

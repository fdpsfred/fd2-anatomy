"""Tests of tools/ghidra_align/ against the live Ghidra (FD2.LE open, MCP on 127.0.0.1:8089).

    python tools/ghidra_align/test_ghidra_align.py

Output goes to workspace/ghidra_align/test/, emptied first; the tests only read what they wrote.
The real facts are cross-checked with the committed Ghidra snapshot (ghidra_snapshot/) and with
an independent scan of src/. Injected errors are made on copies: a copy of the real facts in
which one real function is made fully aligned (a simulated Ghidra change), a copy of src/, and
record files written by the test.
"""
from __future__ import annotations

import bisect
import collections
import contextlib
import io
import re
import shutil
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ghidra_align as ga  # noqa: E402

# a run of named classes has its own directory, so runs of different classes can go at the same time
CLASSES = [a for a in sys.argv[1:] if not a.startswith("-")]
TEST = ga.WORKSPACE / "ghidra_align" / (f"test_{zlib.crc32(' '.join(CLASSES).encode()):08x}" if CLASSES else "test")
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
        # preprocessor lines, with the lines they continue on
        text = re.sub(r"^[ \t]*#(?:[^\n]*\\\n)*[^\n]*", "", text, flags=re.M)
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
        # a CALL_RETURN override turns its JMP into a call reference to the jump target; on a conditional
        # jump (a conditional tail call) Ghidra keeps the flow type and the reference a CONDITIONAL_JUMP
        # (only the decompiler follows the override), so that site is no call reference
        for g in self.funcs.values():
            for o in g.overrides:
                target = re.search(r"0x([0-9a-f]+)$", o["text"])
                if target and f"{int(target.group(1), 16):08x}" in names:
                    called = any(r["site"] == o["instr"] for r in rows)
                    if o["text"].startswith("JMP "):
                        self.assertTrue(called, o)
                    else:
                        self.assertFalse(called, o)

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
        self.assertLessEqual({x.kind for x in res.diffs if x.scope == "func"}, set(ga.KIND_ORDER))
        self.assertLessEqual({x.kind for x in res.diffs if x.scope != "func"}, set(ga.TYPE_KIND_ORDER))
        # without a definition in src/: reported, or recorded in no_src.tsv by a judge
        no_src = {x.name for x in res.diffs if x.kind == "no-src"}
        self.assertFalse(no_src & res.no_src)
        self.assertEqual(no_src | res.no_src, set(self.funcs) - set(independent_defs(ga.SRC)))
        # every flow override is reported, or kept by a judge's record in flow_overrides.tsv
        ov = [x for x in res.diffs if x.kind == "flow-override"]
        instrs = [o["instr"] for g in self.funcs.values() for o in g.overrides]
        self.assertLessEqual(set(res.kept), set(instrs))
        self.assertEqual(len(ov), len(instrs) - len(res.kept))

    def test_partial_collection(self):
        d = TEST / "partial"
        ga.collect(d, [F, "main"])
        funcs, _ = ga.load_facts(d)
        self.assertEqual(set(funcs), {F, "main"})
        full = self.funcs[F]
        self.assertEqual([p["name"] for p in funcs[F].params], [p["name"] for p in full.params])
        self.assertEqual(funcs[F].decomp, full.decomp)

    def test_decomp_names_are_identifiers(self):
        """A variable row names a variable: constants the decompiler prints (a string it
        builds for builtin_strncpy, a character) are not listed, whatever backs them."""
        rows = [(g.name, v["name"]) for g in self.funcs.values() for v in g.decomp if v["kind"] == "var"]
        self.assertGreater(len(rows), 1000)
        bad = [r for r in rows if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", r[1])]
        self.assertEqual(bad, [])

    def test_builtin_type_descriptors(self):
        d = TEST / "types"
        resp = ga.post_script(d.as_posix() + " @types")
        console = resp.get("console_output", "")
        self.assertTrue(resp.get("success"), console[-800:])
        self.assertRegex(console, r"(?m)^Program: FD2\.LE")
        got = {r["name"]: r["desc"] for r in ga.read_facts_tsv(d / "builtin_types.tsv")}
        self.assertEqual(got, {
            "byte": "u1", "sbyte": "s1", "char": "char:1", "uchar": "u1", "schar": "s1",
            "bool": "bool:1", "short": "s2", "ushort": "u2", "word": "u2", "int": "s4", "uint": "u4",
            "dword": "u4", "long": "s4", "ulong": "u4", "undefined1": "undef:1", "undefined4": "undef:4",
            "undefined": "undef:1", "float": "float:4", "double": "float:8", "void": "void",
            "uchar *": "ptr(u1)", "pointer": "ptr(undef:0)", "u8_alias": "td:u8_alias=u1",
            "byte[10]": "arr(u1,10)", "sig_fn": "fn(s4;u1,ptr(func:inner_fn),...)",
            "sig_fn *": "ptr(fn(s4;u1,ptr(func:inner_fn),...))", "inner_fn": "fn(void;)",
            "inner_fn (plain)": "func:inner_fn"})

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
        return sorted(x.kind for x in res.diffs if x.scope == "func" and x.name == F)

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
        detail = next(x.detail for x in self.result().diffs if x.name == F)
        self.assertIn("fd2_nobody", detail)   # points at the wrong caller line

    def test_error_bookmark(self):
        def f(rows):
            return rows + [{"addr": self.entry, "category": "Bad Instruction", "func": F, "comment": "x"},
                           {"addr": "00000001", "category": "Bad Instruction", "func": "", "comment": "y"}]
        self.edit("error_bookmarks.tsv", f)
        self.assertEqual(self.kinds(), ["error-bookmark"])
        self.assertIn("-", {x.name for x in self.result().diffs if x.kind == "error-bookmark"})
        part = ga.analyze(self.d, self.src_root, self.rec, partial=True)
        self.assertEqual({x.name for x in part.diffs if x.kind == "error-bookmark"}, {F})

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

    def test_hungarian_local(self):
        self.edit_entry("locals.tsv", name="pBuf_alloc")
        n = sum(1 for r in self.rows(self.d, "locals.tsv") if r["entry"] == self.entry)
        self.assertEqual(self.kinds(), ["hungarian-name"] * n)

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
        # only the definition is rewritten: the header's prototype keeps the plain integer, which is a
        # proto-type difference of its own all along
        self.rewrite_src(f"void {F}(uint32 team)", f"void {F}(uint32 /* enum team_id */ team)")
        self.assertEqual(self.kinds(), ["param-type", "proto-type"])          # Ghidra still u4
        self.edit_entry("params.tsv", type="td:team_t=enum:team_id:4")
        self.assertEqual(self.kinds(), ["proto-type"])
        self.edit_entry("params.tsv", type="enum:team_id:1")
        self.assertEqual(self.kinds(), ["param-type", "proto-type"])          # size differs
        self.edit_entry("params.tsv", type="enum:other:4")
        self.assertEqual(self.kinds(), ["param-type", "proto-type"])          # name differs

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
        p = self.src_root / "include" / "battle.h"    # F is defined in src/battle/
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
        self.assertEqual(self.kinds(), ["proto-type", "src-unparsed"])     # the prototype still says uint32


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

    def test_prototype_types(self):
        # the prototype's types, enum comments included, are the definition's; names are not compared
        s = self.parse("int /* enum e */ fd2_same(uint32 n)\n{\n}\nint fd2_ret(uint32 n)\n{\n}\n"
                       "int fd2_par(uint32 /* enum e */ n)\n{\n}\nint fd2_none(void)\n{\n}\n"
                       "int fd2_va(char *f)\n{\n}\n",
                       "enum e { E0 };\nint /* enum e */ fd2_same(uint32 other_name);\n"
                       "int /* enum e */ fd2_ret(uint32 n);\nint fd2_par(uint32 n);\n"
                       "int fd2_va(char *f, ...);\nint helper(int);\n")
        self.assertEqual(sorted(s.protos), ["fd2_par", "fd2_ret", "fd2_same", "fd2_va"])
        d = ga.compare_src_signatures(s, None)
        self.assertEqual(sorted((x.name, x.kind, x.where.split(":")[0].split("/")[-1]) for x in d),
                         [("fd2_par", "proto-type", "t.h"), ("fd2_ret", "proto-type", "t.h"),
                          ("fd2_va", "proto-type", "t.h")])
        self.assertEqual({x.scope for x in d}, {"func"})
        # a partial run reports its functions only; a name without definition has nothing to compare
        self.assertEqual([x.name for x in ga.compare_src_signatures(s, {"fd2_ret", "fd2_gone"})], ["fd2_ret"])

    def test_hungarian_names(self):
        # names in the code of a definition, parameters included; not in comments, strings or elsewhere
        s = self.parse("int pGlobal;\n/* fd2_one: pComment */\nvoid fd2_one(uint32 wSize)\n{\n    uint8 *pBuf; /* pOld */\n"
                       "    int dwCount; // bLine\n    pBuf = (uint8 *)\"pText\"; pBuf++;\n}\n"
                       "/* fd2_two */\nvoid fd2_two(int pchar, int p, int MAX_X)\n{\n    AIL_set_Px(p); MEM_X = 1;\n}\n")
        d = ga.compare_src_names(s, None)
        self.assertEqual([(x.name, x.kind, x.scope, x.where.rsplit(":", 1)[1], x.detail) for x in d],
                         [("fd2_one", "hungarian-name", "func", "3", "wSize"),
                          ("fd2_one", "hungarian-name", "func", "5", "pBuf"),
                          ("fd2_one", "hungarian-name", "func", "6", "dwCount")])
        self.assertIn("hungarian-name", ga.KIND_ORDER)
        self.assertEqual(ga.compare_src_names(s, {"fd2_two", "fd2_gone"}), [])

    def test_one_header_per_function(self):
        # src/ alone: a function the Ghidra queue has no plate for (no header of its own), or more than one
        s = self.parse("/* fd2_one @ 0x10 */\nvoid fd2_one(void)\n{\n}\n"
                       "/* the two handlers below share this comment */\nvoid fd2_none(void)\n{\n}\n"
                       "void fd2_bare(void)\n{\n}\n"
                       "#ifdef X\n/* fd2_two @ 0x20 */\nvoid fd2_two(void)\n{\n}\n#else\n"
                       "/* fd2_two, portable */\nvoid fd2_two(void)\n{\n}\n#endif\n"
                       "#ifdef X\n/* fd2_alt @ 0x30 */\nvoid fd2_alt(void)\n{\n}\n#else\n"
                       "void fd2_alt(void)\n{\n}\n#endif\n")
        d = ga.compare_src_headers(s, None)
        self.assertEqual([(x.name, x.kind, x.scope) for x in d],
                         [("fd2_bare", "header-missing", "func"), ("fd2_none", "header-missing", "func"),
                          ("fd2_two", "src-ambiguous", "func")])
        self.assertTrue(all("a.c:" in x.where for x in d), d)
        for x in d:
            self.assertIn(x.kind, ga.KIND_ORDER)
        # a partial run reports its functions only; a name without definition has nothing to compare
        self.assertEqual([x.name for x in ga.compare_src_headers(s, {"fd2_one", "fd2_two", "fd2_gone"})],
                         ["fd2_two"])
        # the --src-only run lists them for the functions it is asked about, and only for those
        root = TEST / f"c_{self._testMethodName}"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = ga.run_src_only(["fd2_none", "fd2_one"], root)
        self.assertEqual(rc, 1)
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[-1], "src-only differences: 1")
        self.assertIn(" fd2_none header-missing ", lines[0])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ga.run_src_only(["fd2_one", "fd2_alt"], root), 0)
        # a name src/ does not define (a shared tail, or a typing error) is said on stderr
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            self.assertEqual(ga.run_src_only(["fd2_one", "fd2_onne"], root), 0)
        self.assertEqual(err.getvalue(), "not defined in src/, nothing compared: fd2_onne\n")

    def test_enum_on_one_width(self):
        hdr = ("enum e { E0 };\nenum f { F0 };\nenum g { G0 };\n"
               "typedef struct { uint8 kind; /* enum e */ uint8 list[3]; /* enum g */ } rec;\n"
               "extern uint32 data_fd2_g; /* enum f */\n"
               "int fd2_wide(uint32 /* enum e */ k);\n")
        s = self.parse("uint32 data_fd2_g; /* enum f */\n"
                       "int fd2_wide(uint32 /* enum e */ k)\n{\n}\n"        # e: 1 byte field, 4 byte here
                       "uint32 /* enum f */ fd2_ok(uint8 *p /* enum g */)\n{\n}\n"   # f: 4 and 4; g: 1 and 1
                       "int fd2_plain(uint32 k)\n{\n}\n", hdr)
        w = ga.enum_widths(s)
        self.assertEqual({e: sorted(ws) for e, ws in w.items()}, {"e": [1, 4], "f": [4], "g": [1]})
        self.assertEqual(len(w["e"][4]), 2)            # the definition and the prototype
        d = ga.compare_src_signatures(s, None)
        self.assertEqual(sorted((x.name, x.kind, x.where.split(":")[0].split("/")[-1]) for x in d),
                         [("fd2_wide", "enum-width", "a.c"), ("fd2_wide", "enum-width", "t.h")])
        self.assertIn("1 byte: 1", d[0].detail)
        self.assertIn("4 byte: 2", d[0].detail)
        t = ga.compare_enum_widths(s)
        self.assertEqual([(x.name, x.kind, x.scope) for x in t], [("e", "enum-width", "type")])
        # without the wide comments nothing is left
        s2 = self.parse("int fd2_wide(uint32 k)\n{\n}\n", hdr.replace("uint32 /* enum e */ k", "uint32 k"))
        self.assertEqual(ga.compare_src_signatures(s2, None) + ga.compare_enum_widths(s2), [])

    def test_stale_header_names(self):
        root = TEST / "c_stale"
        shutil.rmtree(root, ignore_errors=True)
        (root / "src" / "include").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "src" / "include" / "t.h").write_text(
            "/* data_fd2_gone and fd2_live(), data_fd2_tab_*_x, data_fd2_pre_ and\n"
            " * fd2_gone_fn; data_fd2_script_NNN; data_fd2_macro; fd2_test_main */\n"
            "#define data_fd2_macro data_fd2_real\n"
            "extern int data_fd2_real;  // data_fd2_real, data_fd2_also_gone\n"
            "void fd2_live(void);\n", encoding="utf-8")
        (root / "src" / "a.c").write_text("/* data_fd2_only_in_a_c_comment */\nint data_fd2_real;\n"
                                          "void fd2_live(void)\n{\n}\n", encoding="utf-8")
        (root / "tests" / "gen.py").write_text("x = '-Dmain=fd2_test_main'\n", encoding="utf-8")
        d = ga.stale_header_names(root / "src", root / "tests")
        self.assertEqual([(x.name, x.where, x.kind, x.scope) for x in d],
                         [("data_fd2_gone", "src/include/t.h:1", "stale-name", "type"),
                          ("fd2_gone_fn", "src/include/t.h:2", "stale-name", "type"),
                          ("data_fd2_also_gone", "src/include/t.h:4", "stale-name", "type")])

    def test_real_headers_name_no_stale_identifier(self):
        self.assertEqual(ga.stale_header_names(), [])
        self.assertIn("stale-name", ga.TYPE_KIND_ORDER)

    def test_real_src_annotates_every_enum_on_one_width(self):
        src = ga.parse_src()
        self.assertEqual(ga.compare_enum_widths(src), [])
        self.assertEqual([x for x in ga.compare_src_signatures(src, None) if x.kind == "enum-width"], [])
        # every prototype read belongs to a defined game function, and most of them have one
        self.assertLessEqual(set(src.protos), set(src.defs))
        self.assertGreater(len(src.protos), len(src.defs) // 2)
        for x in ga.compare_src_signatures(src, None):
            self.assertIn(x.kind, ga.KIND_ORDER)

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
        # arrays, signatures and bitfields compare structurally; enums inside them too
        self.assertTrue(ga.type_matches("arr(td:t=enum:e:1,4)", "arr(u1{e},4)"))
        self.assertFalse(ga.type_matches("arr(u1,4)", "arr(u1,5)"))
        self.assertFalse(ga.type_matches("arr(u1,4)", "arr(u1,?)"))
        self.assertTrue(ga.type_matches("ptr(fn(void;td:u=u4,ptr(u1)))", "ptr(fn(void;u4,ptr(u1)))"))
        self.assertFalse(ga.type_matches("ptr(fn(void;u4))", "ptr(fn(void;u4,...))"))
        self.assertFalse(ga.type_matches("ptr(fn(void;u4))", "ptr(fn(s4;u4))"))
        self.assertFalse(ga.type_matches("ptr(fn(void;u4))", "ptr(fn(void;u4,u4))"))
        self.assertFalse(ga.type_matches("bits(u1,0,3)", "u1"))
        self.assertEqual(ga.parse_desc("fn(s4;u1,...)"), ("fn", ("leaf", "s4"), (("leaf", "u1"),), True))
        self.assertEqual(ga.parse_desc("fn(void;...)"), ("fn", ("leaf", "void"), (), True))
        self.assertEqual(ga.parse_desc("bits(u1,2,3)"), ("bits", ("leaf", "u1"), "2", "3"))
        with self.assertRaises(ValueError):
            ga.parse_desc("ptr(u1")


# ---------------------------------------------------------------------------------------------
# Types, enums, constants and globals

T = "spell_effect"                                # a real src struct (7 bytes)
T_CAT = "/fd2/table"                              # its category: defined in src/include/table.h
COMMON_CAT = "/fd2/common"                        # src/include/common.h: uint8, runtime_char
G = "data_fd2_battle_runtime_char_array_ptr"      # a real global, typed in Ghidra as in src/


def snapshot_types() -> dict[str, dict]:
    """path -> kind, size, fields (offset, length, name), enum values, from data_types.txt."""
    out, cur = {}, None
    for ln in (SNAP / "data_types.txt").read_text(encoding="utf-8").split("\n"):
        m = re.match(r"(struct|union|enum) (/\S*) \| size=0x([0-9a-f]+)", ln)
        if m:
            cur = out[m.group(2)] = {"kind": m.group(1), "size": int(m.group(3), 16), "fields": [],
                                     "values": {}}
            continue
        if re.match(r"\S", ln):
            cur = None
            continue
        if cur is None or not ln.strip() or ln.startswith("    # "):
            continue                     # "    # <text>": the type's description (ExportGhidraSnapshot.java)
        m = re.match(r"    \+0x([0-9a-f]+) \| 0x([0-9a-f]+)\s* \| [^|]+? \| ([^|]*?)(?: \| .*)?$", ln)
        if m and cur["kind"] != "enum":
            cur["fields"].append((int(m.group(1), 16), int(m.group(2), 16), m.group(3)))
        elif cur["kind"] == "enum":
            name, v = ln[4:].rsplit(" = ", 1)
            v = int(v, 16)               # Java's %x of a long: a negative value in 64-bit two's complement
            cur["values"][name] = v - (1 << 64) if v >= 1 << 63 else v
    return out


def independent_globals(root: Path) -> set[str]:
    """data_fd2_ names declared at the start of a line by a plain regex over src/."""
    names = set()
    for p in root.rglob("*"):
        if p.suffix in (".c", ".h"):
            t = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"^(?:extern|static|const|uint|int|void|unsigned|union|char)[^;{}]*?"
                                 r"\b(data_fd2_\w+)", t, re.M):
                names.add(m.group(1))
    return names


def independent_mapped() -> set[tuple[str, str]]:
    """(address, label) of the rows with the disposition 對應 in rebuild_info/records/data/, by a plain regex."""
    out = set()
    for p in (ga.REPO / "rebuild_info" / "records" / "data").glob("*.md"):
        out |= set(re.findall(r"^\| ([0-9a-f]{8}) \| (\w+) \| 對應 \|", p.read_text(encoding="utf-8"), re.M))
    return out


def ghidra_desc(sdesc: str) -> str:
    """The Ghidra descriptor a src descriptor asks for: enum comments become sized enums."""
    return re.sub(r"[su](\d+)\{(\w+)\}", r"enum:\2:\1", sdesc)


class RealTypeFacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = TEST / "types_real"
        ga.collect(cls.a, [F])   # types and globals are collected whatever the function list
        cls.gtypes, cls.grows = ga.load_type_facts(cls.a)
        cls.src = ga.parse_src()
        cls.st = cls.src.types
        rec = TEST / "types_real_records"
        shutil.rmtree(rec, ignore_errors=True)
        rec.mkdir(parents=True)
        for name, cols in (("flow_overrides.tsv", ga.OVERRIDE_COLS), ("no_src.tsv", ga.NO_SRC_COLS)):
            (rec / name).write_text("\t".join(cols) + "\n", encoding="utf-8", newline="\n")
        cls.res = ga.analyze(cls.a, ga.SRC, rec)
        cls.tdiffs = [x for x in cls.res.diffs if x.scope != "func"]

    def by_kind(self, kind: str) -> set[str]:
        return {x.name for x in self.tdiffs if x.kind == kind}

    def test_types_match_snapshot(self):
        snap = snapshot_types()
        got = {g.path: g for gs in self.gtypes.values() for g in gs if g.kind in ("struct", "union", "enum")}
        self.assertEqual(set(got), set(snap))
        for path, g in got.items():
            s = snap[path]
            self.assertEqual((g.kind, g.length), (s["kind"], s["size"]), path)
            self.assertEqual([(int(f["offset"]), int(f["length"]), f["name"]) for f in g.fields], s["fields"], path)
            self.assertEqual(g.values, s["values"], path)
            self.assertEqual(g.category + ("" if g.category == "/" else "/") + g.name, path)

    def test_globals_match_snapshot(self):
        snap = {}
        for ln in (SNAP / "labels.txt").read_text(encoding="utf-8").split("\n"):
            cols = ln.split(" | ")
            if len(cols) == 5 and cols[4].startswith("data_fd2_"):
                snap[(cols[0], cols[4])] = cols[3] == "primary"
        self.assertEqual({(r["addr"], r["name"]): r["primary"] == "1" for r in self.grows}, snap)
        data = {}
        for ln in (SNAP / "data.txt").read_text(encoding="utf-8").split("\n"):
            cols = ln.split(" | ")
            if len(cols) >= 4 and re.fullmatch(r"[0-9a-f]{8}", cols[0]):
                data[int(cols[0], 16)] = int(cols[1], 16)
        starts = sorted(data)
        for r in self.grows:
            a = int(r["addr"], 16)
            k = bisect.bisect_right(starts, a) - 1
            inside = k >= 0 and a < starts[k] + data[starts[k]]
            if r["data"] == "top":
                self.assertEqual(int(r["length"]), data.get(a), r)
            elif r["data"] == "none":
                self.assertFalse(inside, r)
            else:
                self.assertTrue(inside and starts[k] != a and int(r["data_addr"], 16) == starts[k], r)

    def test_src_globals_independent(self):
        mine = {n for n in self.st.globals if n.startswith("data_fd2_")}
        self.assertEqual(mine, independent_globals(ga.SRC))
        self.assertEqual(self.st.global_errors, [])

    def test_header_addresses_name_ghidra_labels(self):
        addrs = collections.defaultdict(set)
        for r in self.grows:
            addrs[r["name"]].add(int(r["addr"], 16))
        checked = 0
        lines = [ln for h in sorted((ga.SRC / "include").glob("*.h"))
                 for ln in h.read_text(encoding="utf-8").split("\n")]
        for ln in lines:
            m = re.match(r"extern\b[^;]*\b(data_fd2_\w+)\b[^;]*;\s*/\*\s*0x([0-9A-Fa-f]+)\b", ln)
            if m and m.group(1) in addrs:
                checked += 1
                self.assertIn(int(m.group(2), 16), addrs[m.group(1)], ln)
        self.assertGreater(checked, 300)

    def composites(self) -> list[str]:
        """The src/ structs and unions: SrcTypes.types holds the enums too, which have no layout."""
        return [n for n, ts in self.st.types.items() if ts[0].kind in ("struct", "union")]

    def test_layout_matches_offset_comments(self):
        checked = 0
        for name in self.composites():
            t = self.st.types[name][0]
            lines = (ga.REPO / t.path).read_text(encoding="utf-8").split("\n")
            lay = self.st.layout(name)
            for (off, _, fname, _), f in zip(lay.fields, self.st.fields(t)):
                m = re.search(r"/\*\s*\+(0x[0-9A-Fa-f]+|\d+)", lines[f.line - 1])
                self.assertIsNotNone(m, (name, fname))
                self.assertEqual(int(m.group(1), 0), off, (name, fname))
                checked += 1
            # the header comment gives the size after the type's name ("<name>  (N bytes"); one header
            # may also size another type ("spell_learning_entry  (12 bytes) = 6 x spell_learning_pair")
            m = re.search(rf"\b{re.escape(name)}\s+\((\d+) bytes", "\n".join(lines[max(0, t.line - 8):t.line]))
            if m:
                self.assertEqual(int(m.group(1)), lay.size, name)
        self.assertGreater(checked, 60)

    def test_layout_matches_ghidra_where_both_exist(self):
        both = [n for n in self.composites() if n in self.gtypes]
        self.assertGreaterEqual(len(both), 3)
        for n in both:
            g = self.gtypes[n][0]
            lay = self.st.layout(n)
            self.assertEqual(g.length, lay.size, n)
            self.assertEqual([(int(f["offset"]), int(f["length"])) for f in g.fields],
                             [(o, s) for o, s, _, _ in lay.fields], n)

    def test_default_pack_from_build_flags(self):
        cf = ga.BUILD_SCRIPT.read_text(encoding="utf-8").split("CF = ")[1].split("\n")[0]
        self.assertEqual(ga.default_pack(), int(re.search(r" -zp(\d+)\b", cf).group(1)))

    def test_real_report(self):
        self.assertEqual(self.res.errs, [])
        self.assertLessEqual({x.kind for x in self.tdiffs}, set(ga.TYPE_KIND_ORDER))
        gnames = {r["name"] for r in self.grows}
        src_names = independent_globals(ga.SRC)
        aliases = {m.name for m in self.st.macro_list if m.name.startswith("data_fd2_")}
        no_src = {(r["addr"], r["name"]) for r in self.grows if r["name"] not in src_names | aliases}
        self.assertEqual({(x.where, x.name) for x in self.tdiffs if x.kind == "global-no-src"},
                         no_src - independent_mapped())
        self.assertEqual(self.by_kind("global-no-ghidra"), src_names - gnames - aliases)
        self.assertEqual(self.by_kind("type-missing"), set(self.st.types) - set(self.gtypes))
        # define-int against an independent scan of the object-like #defines: every one reported is
        # such a #define, and every one whose body is plain integer arithmetic (literals, parentheses,
        # + - * << >> | & ~ ^) is reported with the value Python computes (their number follows the
        # progress of ADR 0002, so none is required; test_define_int covers the evaluation)
        bodies = collections.defaultdict(list)
        for p in ga.SRC.rglob("*"):
            if p.suffix in (".c", ".h"):
                text = p.read_text(encoding="utf-8")
                for m in re.finditer(r"^[ \t]*#[ \t]*define[ \t]+(\w+)(?![\w(])(.*)$", text, re.M):
                    bodies[m.group(1)].append(re.sub(r"/\*.*?\*/", " ", m.group(2)).strip())
        got = {x.name: x.detail for x in self.tdiffs if x.kind == "define-int"}
        self.assertLessEqual(set(got), set(bodies))
        arith = {}
        for n, bs in bodies.items():
            if len(set(bs)) != 1 or n.startswith("data_fd2_"):
                continue                 # defined twice differently, or an alias of a global
            py = re.sub(r"\b(0[xX][0-9a-fA-F]+|\d+)[uUlL]*\b",
                        lambda m: str(int(m.group(1), 8) if re.fullmatch(r"0\d+", m.group(1))
                                      else int(m.group(1), 0)), bs[0])
            if (re.search(r"\d", py) and re.fullmatch(r"[0-9()\s+\-*<>|&~^]+", py)
                    and not re.search(r"[<>]", py.replace("<<", "").replace(">>", ""))):
                arith[n] = eval(py, {"__builtins__": {}})
        for n, v in arith.items():
            self.assertIn(n, got)
            self.assertTrue(got[n].endswith(f"= {v}"), (n, got[n], v))


class InjectedTypes(unittest.TestCase):
    """Copies of the real type and global facts and of src/; each test changes one thing."""

    @classmethod
    def setUpClass(cls):
        cls.base = TEST / "tinj_base"
        ga.collect(cls.base, [F])

    def setUp(self):
        self.d = TEST / f"tinj_{self._testMethodName}"
        shutil.rmtree(self.d, ignore_errors=True)
        shutil.copytree(self.base, self.d)
        self.rec = self.d / "records"
        self.rec.mkdir()
        for name, cols in (("flow_overrides.tsv", ga.OVERRIDE_COLS), ("no_src.tsv", ga.NO_SRC_COLS)):
            (self.rec / name).write_text("\t".join(cols) + "\n", encoding="utf-8", newline="\n")
        self.src_root = ga.SRC

    # -- helpers
    def rows(self, name: str) -> list[dict]:
        return ga.read_facts_tsv(self.d / name)

    def st(self) -> ga.SrcTypes:
        return ga.parse_src(self.src_root).types

    def diffs(self) -> list:
        res = ga.analyze(self.d, self.src_root, self.rec)
        self.assertEqual(res.errs, [])
        return [x for x in res.diffs if x.scope not in ("func", "data")]

    def kinds(self, name: str) -> list[str]:
        return sorted(x.kind for x in self.diffs() if x.name == name)

    def put_type(self, name: str, kind: str, category: str, length: int, fields=(), values=None,
                 detail: str = "", replace: bool = True) -> None:
        """Simulated Ghidra change: the type rows of name replaced (or one more added)."""
        path = ("" if category == "/" else category) + "/" + name
        old = {r["path"] for r in self.rows("types.tsv") if r["name"] == name} if replace else set()
        tr = [r for r in self.rows("types.tsv") if r["path"] not in old]
        tr.append({"path": path, "kind": kind, "name": name, "category": category, "length": str(length),
                   "detail": detail})
        save_facts(self.d, "types.tsv", tr)
        fr = [r for r in self.rows("fields.tsv") if r["path"] not in old]
        for i, (off, n, fname, t) in enumerate(fields):
            fr.append({"path": path, "ordinal": str(i), "offset": str(off), "length": str(n), "name": fname,
                       "type": t})
        save_facts(self.d, "fields.tsv", fr)
        er = [r for r in self.rows("enum_values.tsv") if r["path"] not in old]
        for n, v in (values or {}).items():
            er.append({"path": path, "name": n, "value": str(v)})
        save_facts(self.d, "enum_values.tsv", er)

    def drop_type(self, name: str) -> None:
        old = {r["path"] for r in self.rows("types.tsv") if r["name"] == name}
        for f in ("types.tsv", "fields.tsv", "enum_values.tsv"):
            save_facts(self.d, f, [r for r in self.rows(f) if r["path"] not in old])

    def align_struct(self, name: str, category: str | None = None) -> list:
        """name in Ghidra exactly as src/ lays it out, by default in the category of the file that
        defines it; the field rows are returned."""
        if category is None:
            category = ga.category_of(self.st().types[name][0].path)
        lay = self.st().layout(name)
        fields = [(o, n, f, ghidra_desc(dsc)) for o, n, f, dsc in lay.fields]
        self.put_type(name, self.st().types[name][0].kind, category, lay.size, fields)
        return fields

    def copy_src(self) -> None:
        if self.src_root == ga.SRC:
            self.src_root = self.d / "src"
            shutil.copytree(ga.SRC, self.src_root)

    def edit_src(self, rel: str, old: str, new: str) -> None:
        self.copy_src()
        p = self.src_root / rel
        text = p.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        p.write_text(text.replace(old, new), encoding="utf-8", newline="")

    def add_to_common_h(self, text: str) -> None:
        self.edit_src("include/common.h", "#pragma pack()\n", text + "#pragma pack()\n")

    def edit_global(self, name: str, **kw) -> None:
        gr = self.rows("globals.tsv")
        for r in gr:
            if r["name"] == name:
                r.update(kw)
        save_facts(self.d, "globals.tsv", gr)

    # -- structs
    def test_aligned_struct(self):
        self.align_struct(T)
        self.assertEqual(self.kinds(T), [])

    def test_type_category(self):
        self.align_struct(T, "/")
        self.assertEqual(self.kinds(T), ["type-category"])

    def test_type_duplicate(self):
        fields = self.align_struct(T)
        self.put_type(T, "struct", "/", 7, fields, replace=False)
        self.assertEqual(self.kinds(T), ["type-duplicate"])

    def test_type_missing(self):
        self.drop_type(T)
        self.assertEqual(self.kinds(T), ["type-missing"])

    def test_type_kind(self):
        self.put_type(T, "union", T_CAT, 7)
        self.assertEqual(self.kinds(T), ["type-kind"])

    def test_struct_size(self):
        fields = self.align_struct(T)
        self.put_type(T, "struct", T_CAT, 8, fields)
        self.assertEqual(self.kinds(T), ["struct-size"])

    def test_field_missing_and_extra(self):
        fields = self.align_struct(T)
        self.put_type(T, "struct", T_CAT, 7, fields[:-1])
        self.assertEqual(self.kinds(T), ["field-missing"])
        self.put_type(T, "struct", T_CAT, 7, fields + [(7, 1, "x", "u1")])
        self.assertEqual(self.kinds(T), ["field-extra"])

    def test_field_name(self):
        fields = self.align_struct(T)
        fields[1] = fields[1][:2] + ("bHT",) + fields[1][3:]
        self.put_type(T, "struct", T_CAT, 7, fields)
        self.assertEqual(self.kinds(T), ["field-name"])
        fields[1] = fields[1][:2] + ("",) + fields[1][3:]
        self.put_type(T, "struct", T_CAT, 7, fields)
        self.assertEqual(self.kinds(T), ["field-name"])

    def test_field_type_and_length(self):
        fields = self.align_struct(T)
        self.put_type(T, "struct", T_CAT, 7, [(0, 2, fields[0][2], "s2")] + fields[1:])
        self.assertEqual(self.kinds(T), ["field-type"])
        self.put_type(T, "struct", T_CAT, 7, [(0, 1, fields[0][2], "u2")] + fields[1:])
        self.assertEqual(self.kinds(T), ["field-type"])
        self.put_type(T, "struct", T_CAT, 7, [(0, 2, fields[0][2], "td:uint16=u2")] + fields[1:])
        self.assertEqual(self.kinds(T), [])

    def test_split_header_category(self):
        text = (ga.SRC / "include" / "table.h").read_text(encoding="utf-8")
        start = text.index("/* ====", text.index("} item_effect;"))
        end = text.index("} spell_effect;") + len("} spell_effect;\n")
        block = text[start:end]
        self.edit_src("include/table.h", block, "")
        self.edit_src("include/spell.h", "#endif /* SPELL_H */",
                      "#pragma pack(1)\n" + block + "#pragma pack()\n#endif /* SPELL_H */")
        self.align_struct(T, "/fd2/spell")
        self.assertEqual(self.kinds(T), [])
        self.align_struct(T, T_CAT)
        self.assertEqual(self.kinds(T), ["type-category"])

    def test_same_stem_two_files(self):
        self.copy_src()
        (self.src_root / "battle" / "common.h").write_text("typedef struct { int a; } other_t;\n", encoding="utf-8")
        self.assertIn("common", {x.name for x in self.diffs() if x.kind == "src-ambiguous"})

    def test_layout_outside_pack1(self):
        self.edit_src("include/common.h", "#pragma pack()\n",
                      "#pragma pack()\ntypedef struct { uint8 a; uint16 b; } loose;\n")
        self.align_struct(T)
        self.assertEqual(self.kinds("loose"), ["src-unparsed", "type-missing"])

    def test_bitfield(self):
        self.add_to_common_h("typedef struct { uint8 a : 3; uint8 b : 5; } bits;\n")
        self.assertEqual(self.kinds("bits"), ["src-unparsed", "type-missing"])

    def test_ghidra_only_type(self):
        self.put_type("unknown_thing", "struct", "/fd2/misc", 1, [(0, 1, "a", "u1")])
        self.put_type("loader_thing", "struct", "/", 1, [(0, 1, "a", "u1")])
        self.assertEqual(self.kinds("unknown_thing"), ["ghidra-only-type"])
        self.assertEqual(self.kinds("loader_thing"), [])

    def test_ghidra_typedef(self):
        self.put_type("uint8", "typedef", COMMON_CAT, 1, detail="u1")
        self.assertEqual(self.kinds("uint8"), [])
        self.put_type("uint8", "typedef", COMMON_CAT, 2, detail="u2")
        self.assertEqual(self.kinds("uint8"), ["typedef-type"])
        self.put_type("uint8", "typedef", "/fd2/x", 1, detail="u1")
        self.assertEqual(self.kinds("uint8"), ["type-category"])
        self.put_type("handler_fn", "funcdef", COMMON_CAT, 1, detail="fn(void;)")
        self.assertEqual(self.kinds("handler_fn"), ["ghidra-only-type"])

    # -- enums
    ENUM = "enum unit_team { UT_ENEMY, UT_NPC = 5, UT_PLAYER, UT_NEG = -1, UT_MASK = 1 << 4 };\n"
    VALUES = {"UT_ENEMY": 0, "UT_NPC": 5, "UT_PLAYER": 6, "UT_NEG": 255, "UT_MASK": 16}

    def plain_byte_field(self) -> tuple[str, str, str]:
        """A field of runtime_char that src/ declares as a plain 1-byte integer (no enum comment yet),
        alone on a line that occurs once in its header: (field name, that line, the header relative
        to src/)."""
        st = self.st()
        t = st.types["runtime_char"][0]
        rel = Path(t.path).relative_to("src").as_posix()
        text = (self.src_root / rel).read_text(encoding="utf-8")
        lines = text.split("\n")
        for f in st.fields(t):
            ln = lines[f.line - 1]
            if f.desc == "u1" and text.count(ln) == 1 and ln.count(";") == 1:
                return f.name, ln, rel
        self.fail("runtime_char has no plain 1-byte integer field left to put an enum comment on")

    def enum_setup(self) -> list:
        """The enum unit_team added to common.h and its comment put on one plain byte field of
        runtime_char (self.enum_field); Ghidra as src/ asks. The field rows are returned."""
        self.enum_field, line, header = self.plain_byte_field()
        self.add_to_common_h(self.ENUM)
        self.edit_src(header, line, line + " /* enum unit_team */")
        self.put_type("unit_team", "enum", COMMON_CAT, 1, values=self.VALUES)
        return self.align_struct("runtime_char")

    def enum_field_index(self, fields: list) -> int:
        """Index of the field the enum comment is on."""
        return next(i for i, f in enumerate(fields) if f[2] == self.enum_field)

    def test_enum_aligned(self):
        fields = self.enum_setup()
        self.assertEqual(fields[self.enum_field_index(fields)][1:], (1, self.enum_field, "enum:unit_team:1"))
        self.assertEqual(self.kinds("unit_team"), [])
        self.assertEqual(self.kinds("runtime_char"), [])

    def test_enum_members(self):
        self.enum_setup()
        v = dict(self.VALUES)
        del v["UT_NPC"]
        v["UT_EXTRA"] = 9
        v["UT_PLAYER"] = 7
        self.put_type("unit_team", "enum", COMMON_CAT, 1, values=v)
        self.assertEqual(self.kinds("unit_team"), ["enum-member-extra", "enum-member-missing", "enum-value"])
        v = dict(self.VALUES, UT_NEG=-1)          # same value in one byte
        self.put_type("unit_team", "enum", COMMON_CAT, 1, values=v)
        self.assertEqual(self.kinds("unit_team"), [])
        self.put_type("unit_team", "enum", COMMON_CAT, 2, values=self.VALUES)   # 255 is not -1 in 2 bytes
        self.assertEqual(self.kinds("unit_team"), ["enum-value"])

    def test_enum_field_size_and_plain_integer(self):
        fields = self.enum_setup()
        team = self.enum_field_index(fields)
        size = self.st().layout("runtime_char").size
        for t in ("enum:unit_team:2", "u1", "enum:other:1"):
            fields[team] = fields[team][:3] + (t,)
            self.put_type("runtime_char", "struct", COMMON_CAT, size, fields)
            self.assertEqual(self.kinds("runtime_char"), ["field-type"], t)

    def test_enum_member_in_two_enums(self):
        self.add_to_common_h(self.ENUM + "enum other_team { UT_NPC = 7 };\n")
        self.assertEqual(self.kinds("UT_NPC"), ["src-ambiguous"])

    def test_enum_undefined(self):
        self.edit_src("include/battle.h", f"extern runtime_char *{G};", f"extern runtime_char *{G}; /* enum nowhere */")
        self.assertEqual(self.kinds("nowhere"), ["enum-undefined"])

    def uint32_global(self) -> tuple[str, str, str]:
        """A global Ghidra labels that src/ declares once, as 'extern uint32 X;' at the start of a
        header line, and defines once, as 'uint32 X;' at the start of a .c line, neither line with an
        enum comment: (X, the header, the .c file), paths relative to src/."""
        labelled = {r["name"] for r in self.rows("globals.tsv")}
        ext, defs = collections.defaultdict(list), collections.defaultdict(list)
        for p in sorted(ga.SRC.rglob("*")):
            if p.suffix not in (".c", ".h"):
                continue
            rel = p.relative_to(ga.SRC).as_posix()
            for m in re.finditer(r"^(extern )?uint32 (data_fd2_\w+);(.*)$", p.read_text(encoding="utf-8"), re.M):
                (ext if m.group(1) else defs)[m.group(2)].append((rel, "/* enum" in m.group(3)))
        for n in sorted(labelled):
            e, d = ext.get(n, []), defs.get(n, [])
            if (len(e) == 1 and len(d) == 1 and e[0][0].endswith(".h") and d[0][0].endswith(".c")
                    and not e[0][1] and not d[0][1]):
                return n, e[0][0], d[0][0]
        self.fail("no uint32 global declared and defined once without an enum comment")

    def test_enum_global(self):
        n, header, cfile = self.uint32_global()
        self.add_to_common_h(self.ENUM)
        self.edit_src(header, f"\nextern uint32 {n};", f"\nextern uint32 {n}; /* enum unit_team */")
        self.put_type("unit_team", "enum", COMMON_CAT, 4, values=dict(self.VALUES, UT_NEG=0xFFFFFFFF))
        self.edit_global(n, data="top", type="enum:unit_team:4", length="4")
        self.assertEqual(self.kinds(n), ["src-ambiguous"])     # the definition has no enum comment yet
        self.edit_src(cfile, f"\nuint32 {n};", f"\nuint32 {n}; /* enum unit_team */")
        self.assertEqual(self.kinds(n), [])
        self.edit_global(n, type="u4")
        self.assertEqual(self.kinds(n), ["global-type"])

    # -- constants
    def test_define_int(self):
        self.edit_src("include/common.h", "#endif /* COMMON_H */",
                      "#define T_SHIFT (1 << 3)\n#define T_SIZE sizeof(runtime_char)\n"
                      "#define T_OFF offsetof(runtime_char, hp_current)\n#define T_CAST ((uint8)0x1FF)\n"
                      "#define T_CHR 'A'\n#define T_REF (T_SHIFT + T_CHR)\n#define T_FUNC(x) ((x) + 1)\n"
                      "#define T_STR \"abc\"\n#define T_DEREF (*(uint8 *)0x41A)\n#define T_EMPTY\n"
                      "#define data_fd2_t_alias (data_fd2_x.h.al)\n#endif /* COMMON_H */")
        got = {x.name: x.detail for x in self.diffs() if x.kind == "define-int" and x.name.startswith("T_")}
        self.assertEqual({n: d.rsplit(" = ", 1)[1] for n, d in got.items()},
                         {"T_SHIFT": "8", "T_SIZE": "80", "T_OFF": "64", "T_CAST": "255", "T_CHR": "65",
                          "T_REF": "73"})

    # -- globals
    def test_global_aligned(self):
        self.assertEqual(self.kinds(G), [])

    def test_global_type(self):
        self.edit_global(G, type="ptr(u1)")
        self.assertEqual(self.kinds(G), ["global-type"])
        self.edit_global(G, type="td:p=ptr(td:rc=struct:runtime_char)")
        self.assertEqual(self.kinds(G), [])

    def test_global_undefined_and_mid_data(self):
        self.edit_global(G, data="none", data_addr="", type="", length="")
        self.assertEqual(self.kinds(G), ["global-undefined"])
        self.edit_global(G, data="component", data_addr="00053a40", type="ptr(struct:runtime_char)", length="4")
        self.assertEqual(self.kinds(G), ["global-mid-data"])
        self.edit_global(G, data="inside", data_addr="00053a40", type="arr(u1,8)", length="8")
        self.assertEqual(self.kinds(G), ["global-mid-data"])

    def test_global_duplicate_no_ghidra_no_src(self):
        gr = self.rows("globals.tsv")
        row = next(r for r in gr if r["name"] == G)
        save_facts(self.d, "globals.tsv", gr + [dict(row, addr="00060000"), dict(row, name="data_fd2_zz_new")])
        self.assertEqual(self.kinds(G), ["global-duplicate"])
        self.assertEqual(self.kinds("data_fd2_zz_new"), ["global-no-src"])
        rec = self.d / "data_records"
        MappedLabels.write(rec, "| 00060000 | data_fd2_zz_other | 刪除 |  | 00012345 |")
        MappedLabels.write(rec, f"| {row['addr']} | data_fd2_zz_new | 對應 | `x` | 00012345 |", "b.md")
        res = ga.analyze(self.d, self.src_root, self.rec, data_rec_dir=rec)
        self.assertEqual(res.errs, [])
        self.assertEqual([x for x in res.diffs if x.name == "data_fd2_zz_new" and x.scope == "global"], [])
        MappedLabels.write(rec, "| 00060000 | data_fd2_zz_other | 刪除 |  |")
        self.assertEqual(len(ga.analyze(self.d, self.src_root, self.rec, data_rec_dir=rec).errs), 1)
        save_facts(self.d, "globals.tsv", [r for r in gr if r["name"] != G])
        self.assertEqual(self.kinds(G), ["global-no-ghidra"])

    def test_global_alias_macro(self):
        gr = self.rows("globals.tsv")
        row = next(r for r in gr if r["name"] == G)
        save_facts(self.d, "globals.tsv", gr + [dict(row, name="data_fd2_input_last_key_pressed")])
        names = {x.name for x in self.diffs()}
        self.assertNotIn("data_fd2_input_last_key_pressed", names)
        self.assertNotIn("data_fd2_input_key_input_mode", names)

    def test_global_extern_and_definition(self):
        n = "data_fd2_battle_spell_handler_table"
        decl = f"extern void (*const {n}[28])(uint32, uint32, uint8 *);"
        self.edit_global(n, type="arr(ptr(fn(void;u4,u4,ptr(u1))),28)")
        self.assertEqual(self.kinds(n), [])
        self.edit_src("include/spell.h", decl, decl.replace("[28]", "[]"))
        self.assertEqual(self.kinds(n), [])                   # an unsized extern takes the definition's size
        self.edit_src("include/spell.h", decl.replace("[28]", "[]"), decl.replace("[28]", "[29]"))
        self.assertEqual(self.kinds(n), ["src-ambiguous"])

    def test_partial_run_has_no_type_differences(self):
        res = ga.analyze(self.d, self.src_root, self.rec, partial=True)
        self.assertEqual([x for x in res.diffs if x.scope != "func"], [])


class TypeParsing(unittest.TestCase):
    """Types, declarations and constants of small files written into the workspace."""

    def parse(self, text: str) -> ga.SrcTypes:
        root = TEST / f"t_{self._testMethodName}"
        shutil.rmtree(root, ignore_errors=True)
        (root / "include").mkdir(parents=True)
        (root / "include" / "t.h").write_text(
            "typedef unsigned char uint8;\ntypedef signed char int8;\ntypedef unsigned short uint16;\n"
            "typedef unsigned long uint32;\n" + text, encoding="utf-8")
        return ga.parse_src(root).types

    def glob(self, st: ga.SrcTypes, name: str) -> str:
        self.assertEqual(len(st.globals[name]), 1, name)
        return st.globals[name][0].desc

    def test_declarators(self):
        st = self.parse("extern int *a[3];\nextern int (*b)[3];\nextern void (*const c[30])(void);\n"
                        "extern int (*d[10])(uint32,\n    uint8 *, ...);\nextern uint8 e, *f, g[2][3];\n"
                        "static const uint8 h[] = { 1, 2, 3, };\nchar i[] = \"a\\x41\" \"b\";\n"
                        "uint8 j[20 * 12];\nstruct tagged { int x; } k;\nunion REGS l;\n")
        self.assertEqual(self.glob(st, "a"), "arr(ptr(s4),3)")
        self.assertEqual(self.glob(st, "b"), "ptr(arr(s4,3))")
        self.assertEqual(self.glob(st, "c"), "arr(ptr(fn(void;)),30)")
        self.assertEqual(self.glob(st, "d"), "arr(ptr(fn(s4;u4,ptr(u1),...)),10)")
        self.assertEqual([self.glob(st, x) for x in "efg"], ["u1", "ptr(u1)", "arr(arr(u1,3),2)"])
        self.assertEqual(self.glob(st, "h"), "arr(u1,3)")
        self.assertEqual(self.glob(st, "i"), "arr(char:1,4)")
        self.assertEqual(self.glob(st, "j"), "arr(u1,240)")
        self.assertEqual(self.glob(st, "k"), "struct:tagged")
        self.assertEqual(self.glob(st, "l"), "union:REGS")
        self.assertTrue(st.globals["a"][0].extern)
        self.assertFalse(st.globals["h"][0].extern)
        self.assertEqual(st.types["tagged"][0].kind, "struct")

    def test_macro_without_body_is_nothing(self):
        """The linkage block macros of src/include/fd2.h: without a body in C, so the statements
        around them read as if they were not there; a macro with a body is not dropped."""
        st = self.parse("#ifdef __cplusplus\n#define BLOCK_BEGIN extern \"C\" {\n#define BLOCK_END }\n"
                        "#else\n#define BLOCK_BEGIN\n#define BLOCK_END   /* nothing */\n#endif\n"
                        "#define WORD uint16\n"
                        "BLOCK_BEGIN\ntypedef struct { uint8 x; } first_t;\n"
                        "void (*const tab[2])(void) = { 0, 0 };\nBLOCK_END\n"
                        "uint8 after[3];\nBLOCK_BEGIN\nextern first_t ft;\nBLOCK_END\nWORD w;\n")
        self.assertEqual(st.global_errors, [])
        self.assertEqual(self.glob(st, "tab"), "arr(ptr(fn(void;)),2)")
        self.assertEqual(self.glob(st, "after"), "arr(u1,3)")
        self.assertEqual(self.glob(st, "ft"), "struct:first_t")
        self.assertEqual(st.types["first_t"][0].kind, "struct")
        self.assertNotIn("w", {n for n, g in st.globals.items() if g and g[0].desc == "u2"})

    def test_enum_comment_belongs_to_its_line(self):
        st = self.parse("enum e1 { A1 };\nenum e2 { A2 };\nextern uint8 x; /* enum e1 */\n"
                        "/* enum e2 */\nextern uint8 y;\nextern uint8 z[4]; /* enum e1 */\n"
                        "#pragma pack(1)\ntypedef struct {\n    uint8 p; /* enum e1 */\n    uint8 q;\n"
                        "    uint16 /* enum e2 */ r;\n} s;\n#pragma pack()\n")
        self.assertEqual(self.glob(st, "x"), "u1{e1}")
        self.assertEqual(self.glob(st, "y"), "u1")        # a comment on the line before does not count
        self.assertEqual(self.glob(st, "z"), "arr(u1{e1},4)")
        self.assertEqual([(f.name, f.desc) for f in st.fields(st.types["s"][0])],
                         [("p", "u1{e1}"), ("q", "u1"), ("r", "u2{e2}")])
        self.assertEqual([r[0] for r in st.enum_refs], ["e1", "e2", "e1", "e1", "e2"])

    def test_layout(self):
        st = self.parse("#pragma pack(push, 1)\ntypedef struct { uint8 a; uint16 b; } inner;\n"
                        "typedef struct { inner i[2]; uint8 *p; uint32 n, m; uint8 t[3]; } outer;\n"
                        "typedef union { uint8 a; uint32 b; inner c; } u;\n#pragma pack(pop)\n"
                        "typedef struct { uint8 a; uint16 b; } loose;\n")
        self.assertEqual(st.layout("inner"), ga.Layout(3, [(0, 1, "a", "u1"), (1, 2, "b", "u2")]))
        self.assertEqual([(o, s, n) for o, s, n, _ in st.layout("outer").fields],
                         [(0, 6, "i"), (6, 4, "p"), (10, 4, "n"), (14, 4, "m"), (18, 3, "t")])
        self.assertEqual(st.layout("outer").size, 21)
        self.assertEqual(st.layout("u").size, 4)
        self.assertEqual({o for o, _, _, _ in st.layout("u").fields}, {0})
        with self.assertRaises(ga.LayoutError):
            st.layout("loose")                      # default -zp4, not computed

    def test_unparsed_fields(self):
        st = self.parse("enum e { A };\n#pragma pack(1)\ntypedef struct { enum e x; } es;\n#pragma pack()\n")
        with self.assertRaisesRegex(ga.LayoutError, "ADR 0002"):
            st.layout("es")                         # enum storage type
        st = self.parse("#pragma pack(1)\ntypedef struct { uint8 a : 3; } b;\n"
                        "typedef struct { struct { int x; } in; } n;\ntypedef struct { FILE *f; } v;\n"
                        "typedef struct { void *p; } ok;\n#pragma pack()\n")
        for name in ("b", "n"):  # bitfield, nested type definition
            with self.assertRaises(ga.LayoutError):
                st.layout(name)
        with self.assertRaises(ga.LayoutError):
            st.layout("v")                          # a pointer to a type src/ does not define
        self.assertEqual(st.layout("ok").size, 4)

    def test_enum_values(self):
        st = self.parse("#define BASE 0x10\nenum e { A, B = BASE + 2, C, D = -1, E = (uint8)-1, F = 'x', G = C * 2,\n"
                        "  H = sizeof(uint16), I = UNKNOWN, J };\n")
        self.assertEqual([(m, v) for m, v, _ in st.enum_values("e")],
                         [("A", 0), ("B", 18), ("C", 19), ("D", -1), ("E", 255), ("F", 120), ("G", 38),
                          ("H", 2), ("I", None), ("J", None)])

    def test_enum_values_independent_of_order(self):
        # x evaluates y in the middle; y needs x's later member: y must not keep a half-done result
        src = "enum x { X1 = 1, X2 = Y1 + 1, X3 };\nenum y { Y1 = X1 + 1, Y2 = X2 * 2, Y3 };\nenum z { Z1 = Z2, Z2 = Z1 };\n"
        want = {"x": [("X1", 1), ("X2", 3), ("X3", 4)], "y": [("Y1", 2), ("Y2", 6), ("Y3", 7)],
                "z": [("Z1", None), ("Z2", None)]}
        for order in (("x", "y", "z"), ("y", "x", "z"), ("z", "y", "x")):
            st = self.parse(src)
            for e in order:
                self.assertEqual([(m, v) for m, v, _ in st.enum_values(e)], want[e], (order, e))

    def test_const_expr(self):
        st = self.parse("#define M1 (2 + 3 * 4)\n#define M2 (-7 / 2)\n#define M3 (-7 % 2)\n#define M4 (1 << 4 | 1)\n"
                        "#define M5 (3 > 2 && 2 >= 2 ? 0x10 : 0x20)\n#define M6 ((int8)0x80)\n#define M7 (~0 & 0xFF)\n"
                        "#define M8 '\\x41'\n#define M9 010\n#define M10 (M1 == 14)\n#define R1 R2\n#define R2 R1\n"
                        "#define DUP 1\n#define DUP 2\n#define USE_DUP DUP\n")
        val = {m.name: m for m in st.macro_list}
        want = {"M1": 14, "M2": -3, "M3": -1, "M4": 17, "M5": 16, "M6": -128, "M7": 255, "M8": 65, "M9": 8, "M10": 1}
        for n, v in want.items():
            self.assertEqual(st.macro_value(val[n]), v, n)
        for n in ("R1", "USE_DUP"):
            with self.assertRaises(ga.NotConst):
                st.macro_value(val[n])

    def test_typedef_locations(self):
        st = self.parse("typedef uint8 byte_alias;\ntypedef void (*handler_fn)(int);\n")
        self.assertEqual(st.typedef_at["byte_alias"][0][0].split("/")[-1], "t.h")
        self.assertIn("uint8", st.typedef_at)
        self.assertIn("handler_fn", st.typedef_at)

    def test_pragma_pack(self):
        stack: list = []
        self.assertEqual(ga.pragma_pack("#pragma pack(1)", 4, stack, 4), 1)
        self.assertEqual(ga.pragma_pack("#pragma pack()", 1, stack, 4), 4)
        self.assertEqual(ga.pragma_pack("#pragma pack(push, 2)", 1, stack, 4), 2)
        self.assertEqual(ga.pragma_pack("#pragma pack(pop)", 2, stack, 4), 1)
        self.assertEqual(ga.pragma_pack("#pragma aux x modify [eax]", 1, stack, 4), 1)


class MappedLabels(unittest.TestCase):
    """Labels without a src/ global that a data record keeps as written another way (no Ghidra)."""
    HEAD = ("# x\n\n判斷者：agent\n\n## Ghidra 標籤\n\n| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n"
            "| --- | --- | --- | --- | --- |\n")

    @classmethod
    def write(cls, d: Path, rows: str, name: str = "a.md") -> None:
        d.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(cls.HEAD + rows + "\n", encoding="utf-8")

    def setUp(self):
        self.d = TEST / f"m_{self._testMethodName}"
        shutil.rmtree(self.d, ignore_errors=True)
        (self.d / "src").mkdir(parents=True)
        (self.d / "src" / "a.c").write_text("int data_fd2_a;\n", encoding="utf-8")
        self.st = ga.parse_src(self.d / "src").types

    def kinds(self, labels: list[tuple[str, str]], mapped) -> list[tuple[str, str, str]]:
        rows = [{"name": n, "addr": a, "primary": "1", "data": "top", "data_addr": a, "type": "s4", "length": "4"}
                for a, n in labels]
        return [(x.where, x.name, x.kind) for x in ga.compare_globals(rows, self.st, mapped)]

    def test_only_the_recorded_label_at_its_address(self):
        a = ("00050000", "data_fd2_a")
        labels = [a, ("00050010", "data_fd2_b"), ("00050020", "data_fd2_c"), ("00050030", "data_fd2_b")]
        self.assertEqual(self.kinds(labels, {("00050010", "data_fd2_b")}),
                         [("00050030", "data_fd2_b", "global-no-src"), ("00050020", "data_fd2_c", "global-no-src")])
        self.assertEqual(len(self.kinds(labels, set())), 3)

    def test_a_recorded_label_with_a_src_global_is_still_compared(self):
        rows = [{"name": "data_fd2_a", "addr": "00050000", "primary": "1", "data": "top",
                 "data_addr": "00050000", "type": "u1", "length": "1"}]
        got = ga.compare_globals(rows, self.st, {("00050000", "data_fd2_a")})
        self.assertEqual([x.kind for x in got], ["global-type"])
        self.assertEqual([x.kind for x in ga.compare_globals([], self.st, {("00050000", "data_fd2_a")})],
                         ["global-no-ghidra"])

    def test_only_the_disposition_written_another_way(self):
        rows = [f"| 000500{i:x}0 | data_fd2_l{i} | {disp} | `x` | 00012345 |" for i, disp in
                enumerate(("對應", "同名", "外部", "拆開", "刪除"), 1)]
        self.write(self.d / "data", "\n".join(rows))
        errs: list[str] = []
        self.assertEqual(ga.mapped_labels(self.d / "data", errs), {("00050010", "data_fd2_l1")})
        self.assertEqual(errs, [])

    def test_bad_table_and_missing_directory_are_errors(self):
        self.write(self.d / "data", "| 00050010 | data_fd2_b | 對應 | `x` |")
        errs: list[str] = []
        self.assertEqual(ga.mapped_labels(self.d / "data", errs), set())
        self.assertEqual(len(errs), 1)
        errs = []
        self.assertEqual(ga.mapped_labels(self.d / "none", errs), set())
        self.assertEqual(len(errs), 1)

    def test_real_records(self):
        errs: list[str] = []
        got = ga.mapped_labels(ga.DATA_RECORDS, errs)
        self.assertEqual(errs, [])
        self.assertEqual({x for x in got if re.fullmatch(r"[0-9a-f]{8}", x[0])}, independent_mapped())
        self.assertGreater(len(got), 0)


def snapshot_data_comments() -> dict[tuple[str, str], str]:
    """(address, type) -> text of every comment of ghidra_snapshot/comments.txt whose address is
    no function entry."""
    entries = {v["entry"] for v in snapshot_functions().values()}
    text = (SNAP / "comments.txt").read_text(encoding="utf-8")
    parts = re.split(r"^=== ((?:\.image::)?[0-9a-f]{8}) \[(\w+)\]\n", text, flags=re.M)[1:]
    return {(parts[i], parts[i + 1]): parts[i + 2].rstrip("\n") for i in range(0, len(parts), 3)
            if parts[i] not in entries}


class DataComments(unittest.TestCase):
    """The comments on data: the real facts against the snapshot, and changes injected into a copy
    of them in which one real global is made aligned."""
    G = "data_fd2_battle_party_slot_count"

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = TEST / "data_a", TEST / "data_b"
        ga.collect(cls.a, data_only=True)
        ga.collect(cls.b, data_only=True)
        cls.real_rows = ga.read_facts_tsv(cls.a / "data_comments.tsv")
        cls.real_labels = ga.read_facts_tsv(cls.a / "labels.tsv")
        cls.st = ga.parse_src().types
        cls.ids = ga.src_identifiers(ga.SRC)
        cls.addr = next(r["addr"] for r in cls.real_labels if r["name"] == cls.G)
        cls.title = f"{cls.G} @ 0x{int(cls.addr, 16):X}"

    def setUp(self):
        d = next(g for g in self.st.globals[self.G] if not g.extern)
        self.addCleanup(setattr, d, "header", d.header)
        self.text = self.title + "\n\nParty slots of the chapter."
        d.header = self.text
        self.definition = d
        self.rows = [dict(r) for r in self.real_rows if r["addr"] != self.addr]
        self.labels = [dict(r) for r in self.real_labels]
        self.put(self.addr, "PLATE", self.text, self.G)

    def put(self, addr, ctype, text, label, data="top"):
        self.rows.append({"addr": addr, "ctype": ctype, "data": data, "data_addr": addr,
                          "label": label, "type": "", "text": text})

    def at(self, addr) -> list[str]:
        return sorted(x.kind for x in ga.compare_data_comments(self.rows, self.labels, self.st, self.ids)
                      if x.where == addr)

    def label(self, pattern) -> tuple[str, str]:
        """The first real label on defined data that matches, is alone there and has no src/ global."""
        n = collections.Counter(r["addr"] for r in self.labels)
        return next((r["name"], r["addr"]) for r in self.labels if re.fullmatch(pattern, r["name"])
                    and r["data"] == "top" and n[r["addr"]] == 1 and r["name"] not in self.st.globals)

    def clear(self, addr):
        self.rows = [r for r in self.rows if r["addr"] != addr]

    def test_deterministic(self):
        for n in ga.DATA_FACT_FILES:
            raw = (self.a / n).read_bytes()
            self.assertEqual(raw, (self.b / n).read_bytes(), n)
            self.assertNotIn(b"\r", raw)

    def test_comments_match_snapshot(self):
        got = {(r["addr"], r["ctype"]): r["text"].replace("\r\n", "\n").rstrip("\n")
               for r in self.real_rows}
        self.assertEqual(len(got), len(self.real_rows))
        self.assertEqual(got, snapshot_data_comments())

    def test_labels_match_snapshot(self):
        funcs = {(n, v["entry"]) for n, v in snapshot_functions().items()}
        self.assertEqual({(r["name"], r["addr"]) for r in self.real_labels if r["kind"] == "function"},
                         funcs)
        data = {}
        for ln in (SNAP / "data.txt").read_text(encoding="utf-8").split("\n"):
            c = ln.split(" | ")
            if re.fullmatch(r"[0-9a-f]{8}", c[0]) and len(c) == 5 and c[4] == "USER_DEFINED":
                data[c[0]] = c[3].split("::")[-1]
        labels = collections.defaultdict(set)
        for r in self.real_labels:
            if r["data"] == "top":
                labels[r["addr"]].add(r["name"])
        self.assertGreater(len(data), 0)
        for a, n in data.items():
            self.assertIn(n, labels[a], a)

    def test_aligned(self):
        self.assertEqual(self.at(self.addr), [])

    def test_text_differs(self):
        self.rows[-1]["text"] += "\nMore."
        self.assertEqual(self.at(self.addr), ["comment-differs"])

    def test_trailing_blanks_do_not_count(self):
        self.rows[-1]["text"] = self.text.replace("\n", "  \r\n") + "\n\n"
        self.assertEqual(self.at(self.addr), [])

    def test_missing(self):
        self.clear(self.addr)
        self.assertEqual(self.at(self.addr), ["comment-missing"])

    def test_header_with_wrong_address(self):
        self.definition.header = self.rows[-1]["text"] = self.text.replace("0x5", "0x6")
        self.assertEqual(self.at(self.addr), ["comment-title"])

    def test_other_comment_types(self):
        for t in ("PRE", "POST", "EOL", "REPEATABLE"):
            self.put(self.addr, t, "x", self.G)
        self.assertEqual(self.at(self.addr), ["comment-kind"] * 4)

    def test_not_at_start_and_no_label(self):
        for state in ("component", "inside", "none"):
            self.put("00053af0", "PLATE", "x", "", state)
        self.assertEqual([k for k in self.at("00053af0") if k == "comment-not-at-start"],
                         ["comment-not-at-start"] * 3)
        addr = next(r["addr"] for r in self.labels if r["name"] == self.G)
        self.clear(addr)
        self.put(addr, "PLATE", self.text, "")
        self.assertEqual(self.at(addr), ["comment-no-label"])

    def test_string_and_padding(self):
        for pattern in (r"data_ail_string_\w+", r"data_fd2_string_\w+", r"data_align_\w+"):
            name, addr = self.label(pattern)
            self.clear(addr)
            self.assertEqual(self.at(addr), [], name)
            self.put(addr, "PLATE", f"{name} @ 0x{int(addr, 16):X}", name)
            self.assertEqual(self.at(addr), ["comment-not-wanted"], name)

    def test_vendor_data(self):
        name, addr = self.label(r"data_ail_mix_\w+")
        self.clear(addr)
        self.assertEqual(self.at(addr), [])
        self.put(addr, "PLATE", f"{name} @ 0x{int(addr, 16):X}\n\nFact.", name)
        self.assertEqual(self.at(addr), [])
        self.rows[-1]["text"] = "Fact."
        self.assertEqual(self.at(addr), ["comment-title"])

    def test_comment_on_code(self):
        self.put("00010011", "PRE", "Reads the save.", "", "code")
        self.assertEqual(self.at("00010011"), [])
        self.rows[-1]["text"] = "emit_action: x"
        self.assertEqual(self.at("00010011"), ["comment-process-word"])

    def test_words(self):
        known = {"data_fd2_real", "crt_real", "bIsAName"}
        def kinds(t):
            return [k for k, _ in ga.bad_words(t, known)]
        for t in ("emit_action = emit_c_const", "Emit action: byte_preserve", "Emit: link_vendor_lib",
                  "Pool: crt.", "caller_pool=fd2", "Re-verify", "Method C", "Phase G inferred",
                  "D3 follow-up audit", "Prior plate said", "legacy name is wrong",
                  "inference_pending_verify", "emit pipeline: relink", "createFunction rejects it",
                  "Final category: ail", "DAT_00053F7E = 0"):
            self.assertIn("comment-process-word", kinds(t), t)
        for t in ("the emitted sound", "thread pool: 3", "DAT_file", "phase of the palette", "the prior frame",
                  "Method of images", "data_fd2_real, crt_real and data_fd2_x_* and fd2_chapter_<nn>"):
            self.assertEqual(kinds(t), [], t)
        self.assertEqual(ga.bad_words("bTeam bIsAName", known), [("comment-hungarian", "bTeam")])
        self.assertEqual(ga.bad_words("data_fd2_gone", known), [("comment-stale-name", "data_fd2_gone")])

    def test_global_header(self):
        root = TEST / "data_hdr"
        shutil.rmtree(root, ignore_errors=True)
        (root / "include").mkdir(parents=True)
        (root / "a.c").write_text(
            "/* data_fd2_a @ 0x5000A\n *\n * Text. */\nint data_fd2_a;\n"
            "/* data_fd2_b @ 0x5000B */\n/* Between. */\nint data_fd2_b; /* data_fd2_c @ 0x5000C */\n"
            "int data_fd2_c;\n/* data_fd2_d -- text */\nint data_fd2_d;\n"
            "/* data_fd2_ee @ 0x5000E */\nint data_fd2_e;\nextern int data_fd2_a;\n"
            "void fd2_f(void)\n{\n}\n/* data_fd2_g @ 0x50010 */\n#ifdef X\nint data_fd2_g;\n#endif\n",
            encoding="utf-8")
        st = ga.parse_src(root).types
        self.assertEqual([x.name for x in ga.compare_global_headers(st)],
                         ["data_fd2_c", "data_fd2_d", "data_fd2_e"])
        self.assertEqual(ga.global_headers(st)["data_fd2_a"].header, "data_fd2_a @ 0x5000A\n\nText.")

    def test_real_report(self):
        """Every kind is listed, and the plates of the globals reported as equal are the headers."""
        diffs = ga.compare_data_comments(self.real_rows, self.real_labels, self.st, self.ids)
        self.assertLessEqual({x.kind for x in diffs}, set(ga.TYPE_KIND_ORDER))
        bad = {x.name for x in diffs}
        snap = snapshot_data_comments()
        addrs = {r["name"]: r["addr"] for r in self.real_labels}
        for n, g in ga.global_headers(self.st).items():
            if n not in bad and n != self.G:
                self.assertEqual(snap[(addrs[n], "PLATE")], g.header, n)

    def test_command(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ga.main(["--data", "--out", str(TEST / "data_cli")])
        rows = ga.read_facts_tsv(TEST / "data_cli" / "report.tsv")
        self.assertEqual(code, 1 if rows else 0)
        self.assertLessEqual({r["scope"] for r in rows}, {"data"})


if __name__ == "__main__":
    unittest.main(verbosity=2)

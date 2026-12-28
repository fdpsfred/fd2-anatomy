"""Tests for the evidence tool, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/evidence/test_evidence.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089, in the state of the committed
ghidra_snapshot/. Every run collects afresh into emptied directories under
workspace/evidence/test/ and only reads what it wrote itself. The facts are cross-checked
against data the script does not use: the disassembly text, the committed Ghidra snapshot
(labels.txt, functions.txt, data.txt, written by tools/ghidra_snapshot/), Ghidra's function list, and the real
game file fd2_game_files/FD2.LE (parsed by the independent LE parser of
tools/coverage/test_coverage.py). The checks must pass on the real facts, and every injected error
below (made by editing a copy of the real rows) must be caught by the named check.
"""
from __future__ import annotations

import bisect
import collections
import contextlib
import copy
import io
import json
import re
import shutil
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "coverage"))
import evidence as E  # noqa: E402
from test_coverage import parse_le  # noqa: E402

WORK = E.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
SNAPSHOT = E.REPO / "ghidra_snapshot"
DERIVED = ("imm", "addr", "groups", "links")
STACK_ADJ_TEXT = re.compile(r"^(ADD|SUB) ESP,")
DIRECT_TEXT = re.compile(r"\[0x([0-9a-f]{8})\]")


def ghidra_text(path: str) -> str:
    with urllib.request.urlopen(f"{E.GHIDRA}/{path}", timeout=120) as r:
        return r.read().decode("utf-8")


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def snapshot_rows(name: str) -> list[list[str]]:
    rows = []
    for ln in (SNAPSHOT / name).read_text(encoding="utf-8").splitlines():
        if ln and not ln.startswith("#"):
            rows.append([c.strip() for c in ln.split("|")])
    return rows


def run_main(out: Path) -> int:
    with contextlib.redirect_stdout(io.StringIO()):
        return E.main(["--out", str(out)])


class Collection(unittest.TestCase):
    """Two runs of the tool on the current FD2.LE state."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = fresh("run_a"), fresh("run_b")
        cls.rc = run_main(cls.a)
        run_main(cls.b)
        cls.f = E.read_facts(cls.a)
        cls.ufails, cls.summary = [], re.search(r"^script: (.*)$", (cls.a / "report.txt").read_text(
            encoding="utf-8"), re.M).group(1)
        cls.res = E.join(cls.f, [], cls.summary)
        cls.imm = E.read_tsv(cls.a / "imm.tsv")
        cls.addr = E.read_tsv(cls.a / "addr.tsv")
        cls.ops = E.read_tsv(cls.a / "universe" / "operands.tsv")
        cls.keys = E.read_tsv(cls.a / "universe" / "universe.tsv")

    def test_main_succeeds(self):
        self.assertEqual(self.rc, 0)
        self.assertTrue((self.a / "report.txt").read_text(encoding="utf-8").endswith("all checks passed\n"))
        self.assertEqual(self.res.fails, [])

    def test_two_runs_are_byte_identical(self):
        for name in E.FACT_FILES + DERIVED:
            with self.subTest(file=name):
                self.assertEqual((self.a / f"{name}.tsv").read_bytes(), (self.b / f"{name}.tsv").read_bytes())
        self.assertEqual((self.a / "report.txt").read_bytes(), (self.b / "report.txt").read_bytes())

    def test_files_are_utf8_with_lf_only(self):
        for name in [f"{n}.tsv" for n in E.FACT_FILES + DERIVED] + ["report.txt"]:
            with self.subTest(file=name):
                data = (self.a / name).read_bytes()
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_columns_are_the_documented_ones(self):
        # every output file's header equals the column list in _index.md, and no column is a
        # classification: the only category recorded is the closed fact
        doc = (E.REPO / "tools" / "evidence" / "_index.md").read_text(encoding="utf-8")
        out = doc[doc.index("## 輸出"):doc.index("## 測試")]
        documented = {}
        for m in re.finditer(r"^\| `([a-z_]+\.tsv)` \| [^\n]*?`([a-z_]+(?: [a-z_]+){2,})`", out, re.M):
            documented[m.group(1)] = m.group(2).split()
        names = [f"{n}.tsv" for n in E.FACT_FILES + DERIVED]
        self.assertEqual(sorted(documented), sorted(names))
        for name in names:
            with self.subTest(file=name):
                header = (self.a / name).read_text(encoding="utf-8").split("\n", 1)[0].split("\t")
                self.assertEqual(header, documented[name])
                self.assertFalse({"class", "category", "target", "decision", "judge", "kind_of"} & set(header))
        self.assertLessEqual({r["fact"] for r in self.imm}, set(E.FACTS) | {""})

    def test_rows_are_exactly_the_keys(self):
        want_i = [k["key"] for k in self.keys if k["kind"] == "immediate"]
        self.assertEqual([r["key"] for r in self.imm], want_i)
        want_a = [k["key"] for k in self.keys if k["kind"] in ("memory", "lea-displacement")]
        self.assertEqual([r["key"] for r in self.addr], want_a)

    def test_every_game_function_is_covered(self):
        listing = ghidra_text("list_functions?" + urllib.parse.urlencode(
            {"program": E.PROGRAM, "offset": 0, "limit": 1000000}))
        names = [ln.split(" at ")[0] for ln in listing.splitlines() if " at " in ln]
        want = sorted(n for n in names if n.startswith("fd2_") or n == "main")
        self.assertEqual(sorted(r["func"] for r in self.f["funcs"]), want)
        for r in self.f["funcs"]:
            self.assertEqual(r["instrs"], r["reached"], r)

    def test_stack_adjustments_agree_with_the_text(self):
        # the script decides from operand objects and p-code; this reads the disassembly
        for r in self.imm:
            with self.subTest(key=r["key"]):
                text_says = bool(STACK_ADJ_TEXT.match(r["text"])) and r["key"].endswith(":1")
                self.assertEqual(r["fact"] == "fact_stack_adj", text_says)

    def test_chk_calls_agree_with_ghidra_function_list(self):
        listing = ghidra_text("list_functions?" + urllib.parse.urlencode(
            {"program": E.PROGRAM, "offset": 0, "limit": 1000000}))
        chk = [ln.split(" at ")[1].split()[0] for ln in listing.splitlines() if ln.startswith("__CHK at ")]
        self.assertEqual(len(chk), 1)
        calls = sorted({o["instr"] for o in self.ops if o["text"] == f"CALL 0x{chk[0].lower().zfill(8)}"})
        self.assertTrue(calls)
        self.assertEqual(sorted(r["instr"] for r in self.f["chk"]), calls)
        pushes = [r for r in self.imm if r["fact"] == "fact_chk_stack"]
        self.assertEqual(len(pushes), len(calls))
        for r in pushes:
            self.assertTrue(r["text"].startswith("PUSH 0x"), r)

    def test_ret_n_agrees_with_the_text(self):
        for r in self.imm:
            with self.subTest(key=r["key"]):
                self.assertEqual(r["fact"] == "fact_ret_n", r["mnem"].startswith("RET"))

    def test_fixups_match_the_game_file(self):
        _, fixups = parse_le(GAME_LE.read_bytes())
        game = dict(fixups)
        self.assertEqual(len(game), len(fixups))
        starts = {int(o["instr"], 16) for o in self.ops}
        # boundaries: every game instruction start and every function entry (the snapshot's
        # functions.txt); an instruction is at most 15 bytes and ends before the next boundary
        bounds = sorted(starts | {int(r[0], 16) for r in snapshot_rows("functions.txt")
                                  if re.fullmatch(r"[0-9a-f]{8}", r[0])})
        inside = set()
        for s in game:
            i = bisect.bisect_right(bounds, s) - 1
            if i >= 0 and bounds[i] in starts and s < bounds[i] + 15 and (i + 1 == len(bounds) or s < bounds[i + 1]):
                inside.add(s)
        mine = {int(x["instr"], 16) + int(x["pos"]): x for x in self.f["fixups"]}
        for s, x in mine.items():
            with self.subTest(site=hex(s)):
                self.assertLess(int(x["pos"]), int(x["length"]))
                self.assertEqual(game.get(s), int(x["stored"], 16))
        self.assertEqual(set(mine), inside)

    def test_fixup_immediates_are_the_last_four_bytes_with_a_game_fixup(self):
        _, fixups = parse_le(GAME_LE.read_bytes())
        game = dict(fixups)
        lengths = {x["instr"]: int(x["length"]) for x in self.f["fixups"]}
        n = 0
        for r in self.imm:
            if r["fact"] != "fact_fixup":
                continue
            site = int(r["instr"], 16) + lengths[r["instr"]] - 4
            with self.subTest(key=r["key"]):
                self.assertEqual(game.get(site), int(r["value"], 16))
                self.assertTrue(r["fixup"])
            n += 1
        self.assertTrue(n)

    def test_direct_addresses_agree_with_the_text(self):
        for r in self.addr:
            if r["via"] != "direct":
                continue
            with self.subTest(key=r["key"]):
                for a in r["addr"].split(" | "):
                    self.assertIn(a, DIRECT_TEXT.findall(r["text"]))

    def test_labels_and_inner_symbols_agree_with_the_snapshot(self):
        at = collections.defaultdict(set)
        for row in snapshot_rows("labels.txt"):
            if row[0].startswith(".image::"):
                continue
            at[int(row[0], 16)].add(row[4].split("::")[-1])
        for row in snapshot_rows("functions.txt"):
            m = re.search(r"(\w+)\(", row[-1]) if re.fullmatch(r"[0-9a-f]{8}", row[0]) else None
            if m:
                at[int(row[0], 16)].add(m.group(1))
        n = 0
        for x in self.f["addr_raw"]:
            if x["kind"] not in ("ABSR", "ABSW"):
                continue
            a = int(x["addr"], 16)
            mine = set(x["labels"].split(",")) if x["labels"] else set()
            inner = {s.rsplit("@+", 1)[0] for s in x["inner"].split(",")} if x["inner"] else set()
            want_inner = set().union(*(at.get(a + k, set()) for k in range(1, int(x["size"]))))
            with self.subTest(instr=x["instr"], addr=x["addr"]):
                # the snapshot leaves out only the loader's fix_off32_ labels
                self.assertLessEqual(at.get(a, set()), mine)
                self.assertTrue(all(s.startswith("fix_off32_") for s in mine - at.get(a, set())), mine)
                self.assertLessEqual(want_inner, inner)
                self.assertTrue(all(s.startswith("fix_off32_") for s in inner - want_inner), inner)
                for s in (x["dynamic"].split(",") if x["dynamic"] else []):
                    self.assertRegex(s, r"^(DAT_|LAB_|\S+[\[.+]).*@\+\d+$")
            n += 1
        self.assertTrue(n)

    def test_items_agree_with_the_snapshot(self):
        items = []
        for row in snapshot_rows("data.txt"):
            if row[0].startswith(".image::"):
                continue
            items.append((int(row[0], 16), int(row[1], 16), row[3]))
        items.sort()
        starts = [s for s, _, _ in items]
        n = 0
        for x in self.f["addr_raw"]:
            if x["kind"] not in ("ABSR", "ABSW"):
                continue
            a = int(x["addr"], 16)
            i = bisect.bisect_right(starts, a) - 1
            if i >= 0 and a < items[i][0] + items[i][1]:
                s, ln, name = items[i]
                with self.subTest(instr=x["instr"], addr=x["addr"]):
                    m = re.fullmatch(r"(.*)@([0-9a-f]{8})\+0x([0-9a-f]+)/0x([0-9a-f]+):.*", x["item"])
                    self.assertTrue(m, x["item"])
                    self.assertEqual((int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)),
                                     (s, a - s, ln))
                    if name:
                        self.assertEqual(m.group(1), name)
                n += 1
        self.assertTrue(n)

    def test_form_terms_come_from_the_same_function(self):
        # G terms are read directly by a 4-byte direct access in the function, A terms are
        # stored by a fixup inside it, O / J terms are defined at one of its instructions
        abs4 = collections.defaultdict(set)
        for x in self.f["addr_raw"]:
            if x["kind"] == "ABSR" and x["size"] == "4":
                abs4[x["func"]].add(x["addr"])
        fix = collections.defaultdict(set)
        for x in self.f["fixups"]:
            fix[x["func"]].add(x["stored"])
        instrs = collections.defaultdict(set)
        for o in self.ops:
            instrs[o["func"]].add(o["instr"])
        n = 0
        for x in self.f["addr_raw"]:
            p = E.parse_form(x["form"])
            if p is None or x["kind"] in ("ABSR", "ABSW"):
                continue
            for t in p[0]:
                with self.subTest(instr=x["instr"], term=t):
                    if t.startswith("G:"):
                        self.assertIn(t[2:], abs4[x["func"]])
                    elif t.startswith("A:"):
                        self.assertIn(t[2:], fix[x["func"]])
                    elif t.startswith(("O:", "J:")):
                        ins = t.split(":")[1]
                        self.assertTrue(ins == "entry" or ins in instrs[x["func"]], t)
                n += 1
        self.assertTrue(n)

    def test_a_pointer_stepped_in_a_loop_keeps_its_source(self):
        # fd2_clear_all_chars_facing: MOV EAX,[0x00053a45] before the loop, then MOV byte ptr
        # [EAX + 0x3],0x0 at 0x134f7 and ADD EAX,0x50 before the loop head 0x134ff
        x = {r["key"]: r for r in self.addr}["M:000134f7:W"]
        terms, c = E.parse_form(x["form"]) or ({}, None)
        step = {t: k for t, k in terms.items() if t.startswith("J:000134ff")}
        self.assertEqual((terms.get("G:00053a45"), list(step.values()), len(terms), c), (1, [0x50], 2, 3), x)

    def test_a_choice_of_constants_and_a_counter_both_stay_in_the_form(self):
        # fd2_load_chapter_shop_item_ids: EDI is 3, 0xf or 0x17 where the branches meet at 0x2d3cf
        # (all 3 more than a multiple of 4), EDX counts up from 0 at the loop head 0x2d3e0, and
        # 0x2d3ed reads [0x00054137] + EDI + EDX
        x = {r["key"]: r for r in self.addr}["M:0002d3ed:R"]
        terms, c = E.parse_form(x["form"]) or ({}, None)
        steps = {t.split(":")[1]: k for t, k in terms.items() if t.startswith("J:")}
        self.assertEqual((terms.get("G:00054137"), steps, len(terms), c),
                         (1, {"0002d3cf": 4, "0002d3e0": 1}, 3, 3), x)

    def test_push_slots_agree_with_the_decompiler_mostly(self):
        # the PUSH slot is found by counting dwords; the decompiler's CALL input is the
        # independent view, and every disagreement is listed in the report
        push = [r for r in self.imm if r["how"] == "push"]
        self.assertTrue(push)
        bad = [r for r in push if r["check"] not in ("same", "merged", "indirect")]
        text = (self.a / "report.txt").read_text(encoding="utf-8")
        for r in bad:
            self.assertIn(r["key"], text)

    def test_groups_cover_the_grouped_immediates(self):
        g = {r["group"]: r for r in E.read_tsv(self.a / "groups.tsv")}
        cnt = collections.Counter(r["group"] for r in self.imm if r["group"])
        self.assertEqual(set(cnt), set(g))
        for k, n in cnt.items():
            self.assertEqual(int(g[k]["count"]), n)
        for r in self.imm:
            self.assertEqual(bool(r["group"]), not r["fact"] and r["op"] in E.FAMILY, r)

    def test_link_paths_use_seen_edges(self):
        edges = {(e["kind"], e["instr"]) for e in self.f["edges"]}
        for r in E.read_tsv(self.a / "links.tsv"):
            hops = re.findall(r"-(\w+)@([0-9a-f]{8})->", r["path"])
            with self.subTest(path=r["path"]):
                self.assertEqual(len(hops), int(r["depth"]))
                self.assertLessEqual(int(r["depth"]), E.LINK_DEPTH)
                for h in hops:
                    self.assertIn(h, edges)
                self.assertTrue(r["path"].endswith(" " + r["reaches"]))
                self.assertTrue(E.is_memory(r["reaches"]))


class InjectedErrors(unittest.TestCase):
    """Each test breaks one fact in a copy of the real collection; the named check must fail."""

    @classmethod
    def setUpClass(cls):
        d = fresh("inject")
        cls.ufails, cls.summary = E.collect_fresh(d)
        cls.f0 = E.read_facts(d)
        rep = E.join(cls.f0, cls.ufails, cls.summary)
        assert rep.fails == [], rep.fails

    def setUp(self):
        self.f = copy.deepcopy(self.f0)

    def row(self, table, pred):
        for r in self.f[table]:
            if pred(r):
                return r
        self.fail(f"no {table} row of the required shape in the real facts")

    def fails(self, prefix, ufails=None, summary=None):
        got = E.join(self.f, ufails, summary or self.summary).fails
        self.assertTrue(got, "no check failed")
        self.assertTrue(all(x.startswith(prefix) for x in got), got)
        return got

    # 1
    def test_universe_failure(self):
        self.fails("1.", ["2. something uncovered"])

    # 2
    def test_immediate_missing(self):
        self.f["imm_raw"].remove(self.row("imm_raw", lambda r: r["fact"] == "fact_stack_adj"))
        self.fails("2.")

    def test_immediate_not_in_the_universe(self):
        self.f["imm_raw"].append(dict(self.row("imm_raw", lambda r: r["fact"] == "fact_stack_adj"), opidx="5"))
        self.fails("2.")

    def test_immediate_value_differs(self):
        r = self.row("imm_raw", lambda r: r["op"] == "arg")
        r["value"] = hex(int(r["value"], 16) + 1)
        self.fails("2.")

    def test_immediate_size_differs(self):
        self.row("imm_raw", lambda r: r["size"] == "1")["size"] = "4"
        self.fails("2.")

    def test_immediate_mnemonic_differs(self):
        self.row("imm_raw", lambda r: r["mnem"] == "PUSH")["mnem"] = "MOV"
        self.fails("2.")

    def test_address_kind_differs(self):
        r = self.row("addr_raw", lambda r: r["kind"] == "ABSR")
        r["kind"] = "ABSW"
        self.fails("2.")

    def test_address_row_missing(self):
        self.f["addr_raw"].remove(self.row("addr_raw", lambda r: r["kind"] == "DISP"))
        self.fails("2.")

    def test_address_row_not_in_the_universe(self):
        self.f["addr_raw"].append(dict(self.row("addr_raw", lambda r: r["kind"] == "LOAD"), ord="9"))
        self.fails("2.")

    def test_address_size_differs(self):
        self.row("addr_raw", lambda r: r["kind"] == "LOAD")["size"] = "3"
        self.fails("2.")

    # 3
    def test_two_facts(self):
        self.row("imm_raw", lambda r: r["fact"] == "fact_stack_adj")["fact"] = "fact_stack_adj,fact_ret_n"
        self.fails("3.")

    def test_unknown_fact(self):
        self.row("imm_raw", lambda r: r["fact"] == "fact_stack_adj")["fact"] = "fact_shift"
        self.fails("3.")

    def test_fact_with_a_use_site(self):
        r = self.row("imm_raw", lambda r: r["fact"] == "fact_stack_adj")
        r["op"], r["subject"], r["how"] = "add", "stack", "direct"
        self.fails("3.")

    def test_neither_fact_nor_use_site(self):
        r = self.row("imm_raw", lambda r: r["op"] == "cmp")
        r["op"] = r["subject"] = r["how"] = ""
        self.fails("3.")

    def test_function_not_decompiled(self):
        self.row("imm_raw", lambda r: r["op"] == "cmp")["how"] = "no-decompile"
        self.fails("3.")

    def test_summary_reports_a_decompile_failure(self):
        self.fails("3.", summary=self.summary.replace("decompile_failed=0", "decompile_failed=1"))

    def test_fixup_fact_without_its_fixup(self):
        r = self.row("imm_raw", lambda r: r["fact"] == "fact_fixup")
        self.f["fixups"] = [x for x in self.f["fixups"] if x["instr"] != r["instr"]]
        got = E.join(self.f, [], self.summary).fails
        self.assertTrue(any(x.startswith("3.") for x in got), got)

    def test_fixup_target_without_the_fact(self):
        r = self.row("imm_raw", lambda r: r["fact"] == "fact_fixup")
        r["fact"], r["op"], r["subject"], r["how"] = "", "arg", "param:x#0", "push"
        got = E.join(self.f, [], self.summary).fails
        self.assertTrue(got)
        self.assertTrue(all(x.startswith(("3.", "4.")) for x in got), got)
        self.assertTrue(any(x.startswith("3.") for x in got), got)

    def test_chk_call_without_a_fact_push(self):
        r = self.row("imm_raw", lambda r: r["fact"] == "fact_chk_stack")
        r["fact"], r["op"], r["subject"], r["how"] = "", "arg", "param:__CHK#0", "push"
        self.fails("3.")

    def test_fact_push_without_a_chk_call(self):
        self.f["chk"].pop()
        self.fails("3.")

    # 4
    def test_fixup_unaccounted(self):
        self.row("fixups", lambda r: int(r["pos"]) + 4 != int(r["length"]))["stored"] = "00000001"
        self.fails("4.")

    # 5
    def test_form_does_not_parse(self):
        self.row("addr_raw", lambda r: r["kind"] == "LOAD" and r["form"] != "TOP")["form"] = "G:1 + + 0x0"
        self.fails("5.")

    def test_direct_form_not_its_address(self):
        self.row("addr_raw", lambda r: r["kind"] == "ABSR")["form"] = "A:00000000"
        self.fails("5.")

    def test_term_without_its_description(self):
        self.row("addr_raw", lambda r: r["kind"] == "LOAD" and r["terms"])["terms"] = ""
        self.fails("5.")


class Guards(unittest.TestCase):
    def test_output_directory_must_be_inside_workspace(self):
        with self.assertRaises(ValueError):
            E.collect_fresh(E.REPO / "tools" / "evidence" / "not_workspace")

    def test_requires_both_arguments(self):
        for args in ("", (WORK / "args").as_posix()):
            resp = E.post_script(args, timeout=300)
            console = resp.get("console_output", resp.get("error", ""))
            self.assertIn("arguments: <output directory> <universe raw.tsv>", console, console[-600:])

    def test_refuses_another_program_without_creating_the_output_dir(self):
        others = [p["name"] for p in json.loads(ghidra_text("list_open_programs"))["programs"]
                  if p["name"] != E.PROGRAM]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("wrong_program")
        resp = E.post_script(f"{out.as_posix()} {(out / 'raw.tsv').as_posix()}", others[0], timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", console, console[-600:])
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

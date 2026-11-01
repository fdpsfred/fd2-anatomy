"""Tests for the universe tool, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/universe/test_universe.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run enumerates afresh into
emptied directories under workspace/universe/ and only reads what it wrote itself. The checks are
exercised on the real enumeration: it must pass as is, and every injected error below (made by
editing a copy of the real rows) must be caught.
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import universe as U  # noqa: E402

WORK = U.WORK / "test"


def ghidra_text(path: str) -> str:
    with urllib.request.urlopen(f"{U.GHIDRA}/{path}", timeout=120) as r:
        return r.read().decode("utf-8")


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


class Enumeration(unittest.TestCase):
    """Two enumerations of the current FD2.LE state."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = fresh("run_a"), fresh("run_b")
        U.enumerate_fresh(cls.a)
        U.enumerate_fresh(cls.b)
        cls.raw = U.read_tsv(cls.a / "raw.tsv")
        cls.ops = U.read_tsv(cls.a / "operands.tsv")

    def test_two_runs_are_byte_identical(self):
        for name in ("raw.tsv", "operands.tsv"):
            with self.subTest(file=name):
                self.assertEqual((self.a / name).read_bytes(), (self.b / name).read_bytes())

    def test_files_are_utf8_with_lf_only(self):
        for name in ("raw.tsv", "operands.tsv"):
            with self.subTest(file=name):
                data = (self.a / name).read_bytes()
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_covers_exactly_the_game_functions(self):
        listing = ghidra_text("list_functions?" + urllib.parse.urlencode(
            {"program": U.PROGRAM, "offset": 0, "limit": 1000000}))
        want = {ln.split(" at ")[0] for ln in listing.splitlines()
                if ln.startswith("fd2_") or ln.startswith("main at ")}
        self.assertTrue(want)
        self.assertEqual({o["func"] for o in self.ops}, want)

    def test_real_enumeration_passes_every_check(self):
        rep = U.check(self.raw, self.ops)
        self.assertEqual(rep.fails, [])
        self.assertEqual(rep.coverage["uncovered"], 0)

    def test_one_key_per_operand_or_direction(self):
        # I/D keys are per operand: one per IMM/DISP row. M/S keys are per direction.
        rep = U.check(self.raw, self.ops)
        c = rep.counts()
        n = lambda kind, stack=None: sum(1 for r in self.raw if r["kind"] == kind and (
            stack is None or r["is_stack"] == stack))
        self.assertEqual(c["immediate"], n("IMM"))
        self.assertEqual(c["lea-displacement"], n("DISP", "0"))
        self.assertEqual(c["stack lea-displacement"], n("DISP", "1"))
        self.assertEqual(c["stack"], len({(r["instr"], r["kind"]) for r in self.raw
                                         if r["kind"] in ("SLOAD", "SSTORE")}))
        mem = {(r["instr"], U.DIR[r["kind"]]) for r in self.raw
               if r["kind"] in ("LOAD", "STORE", "ABSR", "ABSW") and r["is_stack"] == "0"}
        self.assertEqual(c["memory"], len(mem))

    def test_universe_file(self):
        out = fresh("universe")
        out.mkdir(parents=True)
        rep = U.check(self.raw, self.ops)
        U.write_universe(rep.keys, out / "universe.tsv")
        rows = U.read_tsv(out / "universe.tsv")
        self.assertEqual([r["key"] for r in rows], list(rep.keys))
        self.assertEqual(len({r["key"] for r in rows}), len(rows))
        self.assertNotIn(b"\r", (out / "universe.tsv").read_bytes())


class InjectedErrors(unittest.TestCase):
    """Each test breaks one fact in a copy of the real enumeration; the check must fail."""

    @classmethod
    def setUpClass(cls):
        d = fresh("inject")
        U.enumerate_fresh(d)
        cls.raw0 = U.read_tsv(d / "raw.tsv")
        cls.ops0 = U.read_tsv(d / "operands.tsv")

    def setUp(self):
        self.raw = copy.deepcopy(self.raw0)
        self.ops = copy.deepcopy(self.ops0)

    def first(self, rows, pred):
        for i, r in enumerate(rows):
            if pred(r):
                return i
        self.fail("no row of the required shape in the real enumeration")

    def fails(self, prefix: str) -> list[str]:
        return [f for f in U.check(self.raw, self.ops).fails if f.startswith(prefix)]

    def test_missing_immediate_row(self):
        del self.raw[self.first(self.raw, lambda r: r["kind"] == "IMM")]
        self.assertTrue(self.fails("2."))

    def test_missing_lea_row(self):
        del self.raw[self.first(self.raw, lambda r: r["kind"] == "DISP" and r["is_stack"] == "0")]
        self.assertTrue(self.fails("2."))

    def test_missing_stack_lea_row(self):
        del self.raw[self.first(self.raw, lambda r: r["kind"] == "DISP" and r["is_stack"] == "1")]
        self.assertTrue(self.fails("2."))

    def test_missing_stack_operand_row(self):
        i = self.first(self.raw, lambda r: r["kind"] == "SLOAD" and r["consts"])
        del self.raw[i]
        self.assertTrue(self.fails("2."))
        self.assertTrue(self.fails("3."))

    def test_missing_memory_row_of_an_operand(self):
        reads = {o["instr"] for o in self.ops0 if o["stack"] == "0" and o["mem"] == "R"
                 and any(x.startswith("S:") for x in o["objs"].split())}
        ins = self.raw[self.first(self.raw, lambda r: r["kind"] == "LOAD" and r["is_stack"] == "0"
                                  and r["instr"] in reads)]["instr"]
        self.raw = [r for r in self.raw if not (r["instr"] == ins and r["kind"] == "LOAD")]
        self.assertTrue(self.fails("2."))

    def test_missing_direct_address_row(self):
        o = self.ops[self.first(self.ops, lambda o: o["absvn"] and any(
            x.startswith("A:") for x in o["objs"].split()) and "CODE" not in o["optype"])]
        self.raw = [r for r in self.raw if not (r["instr"] == o["instr"] and r["kind"] in
                                                ("ABSR", "ABSW", "LOAD", "STORE"))]
        self.assertTrue(self.fails("2."))

    def test_flow_target_not_marked_code(self):
        o = self.ops[self.first(self.ops, lambda o: "CODE" in o["optype"])]
        o["optype"] = "ADDR | DATA"
        self.assertTrue(self.fails("2."))

    def test_unexplained_stack_access(self):
        # an implicit PUSH store becomes unexplained once its instruction no longer writes ESP
        ins = self.raw[self.first(self.raw, lambda r: r["kind"] == "STORE" and r["is_stack"] == "1"
                                  and r["mnem"] == "PUSH")]["instr"]
        for o in self.ops:
            if o["instr"] == ins:
                o["wesp"] = "0"
        self.assertTrue(self.fails("3."))

    def test_owned_stack_access_turned_implicit(self):
        # an explicit [ESP+x] read that no operand owns, in an instruction not writing ESP
        still = {o["instr"] for o in self.ops if o["wesp"] == "0"}
        i = self.first(self.raw, lambda r: r["kind"] == "LOAD" and r["is_stack"] == "1"
                       and r["owner"] != "-1" and r["instr"] in still)
        self.raw[i]["owner"] = "-1"
        self.assertTrue(self.fails("3."))

    def test_owned_access_with_the_wrong_stack_base(self):
        i = self.first(self.raw, lambda r: r["kind"] == "LOAD" and r["is_stack"] == "0"
                       and r["owner"] != "-1")
        self.raw[i]["is_stack"] = "1"
        self.assertTrue(self.fails("4."))

    def test_operand_row_lost_behind_a_shared_key(self):
        # the M key may survive through another row, but this operand's own LOAD row is gone
        i = self.first(self.raw, lambda r: r["kind"] == "LOAD" and r["is_stack"] == "0"
                       and r["owner"] != "-1")
        self.raw[i] = dict(self.raw[i], owner="-1")
        self.assertTrue(self.fails("2."))

    def test_ebp_stack_base_without_frame(self):
        f = self.raw[self.first(self.raw, lambda r: r["kind"] == "FRAME")]["func"]
        self.raw = [r for r in self.raw if not (r["kind"] == "FRAME" and r["func"] == f)]
        self.assertTrue(self.fails("6."))

    def test_output_outside_workspace_is_refused(self):
        with self.assertRaises(ValueError):
            U.enumerate_fresh(U.REPO / "tools" / "universe" / "nope")

    def test_stack_key_without_pcode(self):
        stores = {x["instr"] for x in self.raw if x["kind"] == "STORE" and x["is_stack"] == "1"}
        r = self.raw[self.first(self.raw, lambda r: r["kind"] == "SLOAD" and r["instr"] not in stores)]
        self.raw.append(dict(r, kind="SSTORE"))
        self.assertTrue(self.fails("4."))

    def test_stack_key_disagreeing_with_census(self):
        r = self.raw[self.first(self.raw, lambda r: r["kind"] == "SLOAD")]
        for o in self.ops:
            if o["instr"] == r["instr"] and o["opidx"] == r["ord"]:
                o["stack"] = "0"
        self.assertTrue(self.fails("4."))

    def test_direction_against_reference_type(self):
        o = self.ops[self.first(self.ops, lambda o: o["stack"] == "1" and o["mem"] == "R")]
        o["reftype"] = "WRITE"
        self.assertTrue(self.fails("5."))

    def test_key_from_two_functions(self):
        r = self.raw[self.first(self.raw, lambda r: r["kind"] == "IMM")]
        self.raw.append(dict(r, func=r["func"] + "_other"))
        self.assertTrue(self.fails("1."))


class ProgramGuard(unittest.TestCase):
    def test_requires_an_output_directory(self):
        resp = U.post_enumerator("", timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn("output directory argument is required", console, console[-600:])

    def test_refuses_another_program_without_creating_the_output_dir(self):
        others = [p["name"] for p in json.loads(ghidra_text("list_open_programs"))["programs"]
                  if p["name"] != U.PROGRAM]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("wrong_program")
        resp = U.post_enumerator(out.as_posix(), others[0], timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", console, console[-600:])
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

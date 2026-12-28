"""Tests for the frame-offset tool, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/frame/test_frame.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run collects afresh into
emptied directories under workspace/frame/test/ and only reads what it wrote itself. The facts
are cross-checked against things the walk does not use: the operand text, Ghidra's stored callee
purges, and the real game file fd2_game_files/FD2.LE (parsed by the independent LE parser of
tools/coverage/test_coverage.py). The checks must pass on the real facts, and every injected
error below (made by editing a copy of the real rows) must be caught by the named check.
"""
from __future__ import annotations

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
import frame as F  # noqa: E402
from test_coverage import parse_le  # noqa: E402

WORK = F.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
SIMPLE_OPERAND = re.compile(r"\[(ESP|EBP)(?: \+ (-?0x[0-9a-f]+))?\]")


def ghidra_text(path: str) -> str:
    with urllib.request.urlopen(f"{F.GHIDRA}/{path}", timeout=120) as r:
        return r.read().decode("utf-8")


def undo_state() -> str:
    """Whether FD2.LE has unsaved changes, and every kept transaction since it was opened."""
    code = 'println("STATE " + currentProgram.isChanged() + " " + currentProgram.getAllUndoNames());'
    req = urllib.request.Request(f"{F.GHIDRA}/run_script_inline?program={F.PROGRAM}",
                                 data=json.dumps({"code": code}).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with F.ghidra_slot.slot("test_frame"), urllib.request.urlopen(req, timeout=600) as r:
        m = re.search(r"STATE ((?:true|false) \[.*?\])", r.read().decode("utf-8"))
    return m.group(1)


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def h(s: str) -> int:
    return int(s, 16)


class Collection(unittest.TestCase):
    """Two collections of the current FD2.LE state."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = fresh("run_a"), fresh("run_b")
        cls.state = undo_state()
        cls.ufails = F.collect_fresh(cls.a)
        F.collect_fresh(cls.b)
        cls.state_after = undo_state()
        cls.f = F.read_facts(cls.a)
        cls.rep = F.check(cls.f, cls.ufails)
        _, fixups = parse_le(GAME_LE.read_bytes())
        cls.game_fixups = dict(fixups)   # site -> target (one target per site)
        assert len(cls.game_fixups) == len({s for s, _ in fixups})

    def test_two_runs_are_byte_identical(self):
        # the second run would also see whatever the first left behind: the stored stack
        # references and purges it reads are unchanged by the rolled-back analysis rerun
        for name in F.FACT_FILES:
            with self.subTest(file=name):
                self.assertEqual((self.a / f"{name}.tsv").read_bytes(),
                                 (self.b / f"{name}.tsv").read_bytes())

    def test_program_is_not_modified(self):
        # a kept analysis rerun would leave a transaction on the program's undo list
        self.assertEqual(self.state_after, self.state)

    def test_files_are_utf8_with_lf_only(self):
        for name in F.FACT_FILES:
            with self.subTest(file=name):
                data = (self.a / f"{name}.tsv").read_bytes()
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_every_game_function_is_walked(self):
        listing = ghidra_text("list_functions?" + urllib.parse.urlencode(
            {"program": F.PROGRAM, "offset": 0, "limit": 1000000}))
        names = [ln.split(" at ")[0] for ln in listing.splitlines() if " at " in ln]
        want = sorted(n for n in names if F.is_game(n))
        self.assertTrue(want)
        self.assertEqual(sorted(r["func"] for r in self.f["funcs"]), want)
        self.assertEqual(sorted(r["func"] for r in self.f["purges"]), sorted(names))

    def test_offsets_agree_with_the_operand_text(self):
        # an operand [ESP + d] / [EBP + d] with no index is at ESP / EBP before the instruction
        # plus d; the walk computes it from p-code, this reads the disassembly text
        n = 0
        for w in self.f["walk"]:
            m = SIMPLE_OPERAND.search(w["text"])
            if not m or w["note"].startswith("idx") or len(re.findall(r"\[", w["text"])) != 1:
                continue
            base = w["esp"] if m.group(1) == "ESP" else w["ebp"]
            if base == "?":
                self.assertEqual(w["offset"], "?", w)
                continue
            d = int(m.group(2), 16) if m.group(2) else 0
            with self.subTest(walker=w["walker"], instr=w["instr"]):
                self.assertEqual(int(w["offset"]), int(base) + d)
            n += 1
        self.assertTrue(n, "no simple [ESP + d] / [EBP + d] operand with a known base")

    def test_direct_call_purges_agree_with_ghidra_where_known(self):
        n = 0
        for r in self.f["calls"]:
            if r["kind"] != "direct" or r["ghidra_purge"] in ("?", "-") or r["purge"] == "no RET":
                continue
            with self.subTest(instr=r["instr"], callee=r["callee"]):
                self.assertEqual(r["purge"], r["ghidra_purge"])
            n += 1
        self.assertTrue(n, "no direct call with a known Ghidra purge")
        self.assertIn("4", {r["purge"] for r in self.f["calls"]})

    def test_call_kinds_agree_with_the_text(self):
        # direct exactly when the operand is a code address, indirect exactly for a memory
        # operand, whatever flow reference Ghidra stored on the instruction
        kinds = collections.Counter()
        for r in self.f["calls"]:
            with self.subTest(instr=r["instr"], text=r["text"]):
                if re.fullmatch(r"CALL 0x[0-9a-f]{8}", r["text"]):
                    self.assertEqual(r["kind"], "direct")
                elif re.fullmatch(r"CALL dword ptr \[[^\]]+\]", r["text"]):
                    self.assertEqual(r["kind"], "indirect")
                else:
                    self.assertTrue(r["text"].startswith("INT "))
                    self.assertEqual(r["kind"], "interrupt")
                kinds[r["kind"]] += 1
        self.assertTrue(kinds["direct"] and kinds["indirect"])

    def test_fixup_targets_match_the_game_file(self):
        for r in self.f["fixup_purge"]:
            with self.subTest(site=r["site"]):
                self.assertEqual(self.game_fixups.get(h(r["site"])), h(r["target"]))

    def test_indirect_call_tables_match_the_game_file(self):
        code_slots = {h(r["site"]) for r in self.f["fixup_purge"]}
        self.assertTrue(self.f["tables"])
        for r in self.f["tables"]:
            with self.subTest(instr=r["instr"]):
                at = h(r["instr"])
                # CALL dword ptr [disp32 + reg] / [disp32 + reg*s] is FF /2 with a ModRM (and SIB)
                # byte before disp32: 6 or 7 bytes, so its one fixup lies in [at, at + 7) and the
                # next instruction's cannot; the table address is the dword that fixup stores
                inside = [s for s in self.game_fixups if at <= s < at + 7]
                self.assertEqual(len(inside), 1, [hex(s) for s in inside])
                self.assertEqual(self.game_fixups[inside[0]], h(r["table"]))
                first, last = h(r["first"]), h(r["last"])
                self.assertEqual((last - first) // 4 + 1, int(r["targets"]))
                self.assertTrue(first <= h(r["table"]) <= last)
                for s in range(first, last + 1, 4):
                    self.assertIn(s, self.game_fixups)
                    self.assertIn(s, code_slots)
                self.assertNotIn(first - 4, code_slots)
                self.assertNotIn(last + 4, code_slots)

    def test_frame_rows_are_the_stack_operands(self):
        self.assertEqual({(r[1], r[2]) for r in self.rep.rows}, F.stack_operands(self.f["raw"]))
        self.assertEqual(len(self.rep.rows), len(F.stack_operands(self.f["raw"])))

    def test_real_facts_pass_every_check(self):
        self.assertEqual(self.ufails, [])
        self.assertEqual(self.rep.fails, [])
        self.assertEqual(self.rep.lines[-1], "all checks passed")
        for r in self.rep.rows:
            self.assertEqual(r[11] == "", r[10] == "match", r)

    def test_main_writes_the_outputs(self):
        out = fresh("main")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(F.main(["--out", str(out)]), 0)
        text = (out / "report.txt").read_bytes()
        self.assertNotIn(b"\r", text)
        self.assertTrue(text.decode("utf-8").endswith("all checks passed\n"))
        rows = F.read_tsv(out / "frame.tsv")
        self.assertEqual(tuple(rows[0]), F.FRAME_COLS)
        self.assertEqual(len(rows), len(F.stack_operands(F.read_tsv(out / "universe" / "raw.tsv"))))


class InjectedErrors(unittest.TestCase):
    """Each test breaks one fact in a copy of the real collection; the named check must fail."""

    @classmethod
    def setUpClass(cls):
        d = fresh("inject")
        F.collect_fresh(d)
        cls.f0 = F.read_facts(d)
        rep = F.check(cls.f0)
        assert rep.fails == [], rep.fails
        cls.rows0 = {(r[1], r[2]): r for r in rep.rows}

    def setUp(self):
        self.f = copy.deepcopy(self.f0)

    def row(self, table, pred):
        for r in self.f[table]:
            if pred(r):
                return r
        self.fail(f"no {table} row of the required shape in the real facts")

    def status_row(self, status, cause=None, pred=lambda r: True):
        """The ghidra.tsv row and the host-walk row of an operand with that status / cause."""
        k = next((k for k, r in self.rows0.items()
                  if r[10] == status and (cause is None or r[11] == cause) and pred(r)), None)
        if k is None:
            self.fail(f"no {status} {cause} row in the real facts")
        g = self.row("ghidra", lambda r: (r["instr"], r["opidx"]) == k)
        w = self.row("walk", lambda r: (r["instr"], r["opidx"]) == k and r["walker"] == r["host"])
        return g, w

    def stale_row(self):
        """The rows of an operand whose stored reference is missing though the rerun creates it.
        Ghidra need not hold one: it is made from a matching one, and shown to be allowed as such."""
        g, w = self.status_row("match", pred=lambda r: not r[13].startswith("LEA"))
        g["stkref"] = ""
        rep = F.check(self.f)
        self.assertEqual(rep.fails, [])
        self.assertEqual([(r[10], r[11]) for r in rep.rows if (r[1], r[2]) == (g["instr"], g["opidx"])],
                         [("ghidra-none", "stale")])
        return g, w

    def fails(self, prefix, ufails=None):
        got = F.check(self.f, ufails).fails
        self.assertTrue(got, "no check failed")
        self.assertTrue(all(x.startswith(prefix) for x in got), got)
        return got

    # 1
    def test_universe_failure(self):
        self.fails("1.", ["2. something uncovered"])

    def test_stack_operand_missing(self):
        self.f["ghidra"].pop()
        self.fails("1.")

    def test_operand_not_in_the_universe(self):
        self.f["ghidra"].append(dict(self.f["ghidra"][0], opidx="7"))
        self.fails("1.")

    # 2
    def test_walk_issue(self):
        self.row("funcs", lambda r: True)["issues"] = "ESP conflict at 00010000: -4 vs -8 (from 00010001)"
        self.fails("2.")

    def test_operand_not_reached_by_its_host(self):
        w = self.row("walk", lambda r: r["walker"] == r["host"])
        self.f["walk"].remove(w)
        self.fails("2.")

    # 3
    def test_nonzero_ret_outside_a_fragment(self):
        r = self.row("funcs", lambda r: r["rets"] and r["rets"].endswith("=0") and "," not in r["rets"]
                     and not any(e["to_host"] == r["func"] for e in self.f0["exits"]))
        r["rets"] = r["rets"][:-2] + "=4"
        self.fails("3.")

    def test_fragment_entered_with_a_different_esp(self):
        e = self.row("exits", lambda r: r["to_is_entry"] == "1"
                     and any(f["func"] == r["to_host"] and not f["rets"].endswith("=0") for f in self.f0["funcs"]))
        e["esp"] = str(int(e["esp"]) - 4)
        self.fails("3.")

    def test_fragment_that_is_called(self):
        fr = self.row("funcs", lambda r: r["rets"] and not r["rets"].endswith("=0"))
        c = dict(self.f["calls"][0], target=fr["entry"], callee=fr["func"])
        self.f["calls"].append(c)
        self.fails("3.")

    def test_fragment_held_by_a_fixup(self):
        fr = self.row("funcs", lambda r: r["rets"] and not r["rets"].endswith("=0"))
        self.f["fixup_purge"].append(dict(self.f["fixup_purge"][0], target=fr["entry"], tfunc=fr["func"]))
        self.fails("3.")

    def test_returning_mid_body_target_entered_with_different_esp(self):
        e = self.row("exits", lambda r: r["to_is_entry"] == "0" and r["to_purge"] == "0"
                     and sum(x["to"] == r["to"] for x in self.f0["exits"]) > 1
                     and len({x["esp"] for x in self.f0["exits"] if x["to"] == r["to"]}) == 1)
        e["esp"] = str(int(e["esp"]) - 4)
        self.fails("3.")

    # 4
    def test_indexed_mismatch_not_a_multiple_of_the_scale(self):
        g, _ = self.status_row("mismatch", pred=lambda r: F.scale_of(r[13]) > 1)
        g["stkref"] = g["rerun"] = str(int(g["stkref"]) + 1)
        self.fails("4.")

    def test_mismatch_without_an_index_register(self):
        _, w = self.status_row("mismatch")
        w["note"] = ""
        self.fails("4.")

    def test_stale_reference_the_rerun_does_not_recreate(self):
        g, _ = self.stale_row()
        g["rerun"] = ""
        self.fails("4.")

    def test_stale_reference_recreated_with_another_offset(self):
        g, w = self.stale_row()
        g["rerun"] = str(int(w["offset"]) + 4)
        self.fails("4.")

    def test_after_indirect_call_with_a_known_depth(self):
        g, w = self.status_row("ghidra-none", "after-indirect-call")
        g["cd_depth"] = w["esp"]
        self.fails("4.")

    def test_lea_with_a_rerun_reference(self):
        g, w = self.status_row("ghidra-none", "lea")
        g["rerun"] = w["offset"]
        self.fails("4.")

    def test_ebp_not_stack_but_ebp_known(self):
        _, w = self.status_row("both-missing", "ebp-not-stack")
        w["ebp"] = "-4"
        self.fails("4.")

    def test_two_stored_references(self):
        g, _ = self.status_row("match")
        g["stkref"] = g["stkref"] + "," + g["stkref"]
        self.fails("4.")

    def test_plain_ghidra_none_without_a_rerun(self):
        g, w = self.status_row("match")
        g["stkref"] = g["rerun"] = ""
        self.fails("4.")

    # 5
    def test_call_depth_differs(self):
        g, w = self.status_row("match")
        g["cd_depth"] = str(int(w["esp"]) - 4)
        self.fails("5.")


class Guards(unittest.TestCase):
    def test_output_directory_must_be_inside_workspace(self):
        with self.assertRaises(ValueError):
            F.collect_fresh(F.REPO / "tools" / "frame" / "not_workspace")

    def test_requires_both_arguments(self):
        for args in ("", (WORK / "args").as_posix()):
            resp = F.post_script(args, timeout=300)
            console = resp.get("console_output", resp.get("error", ""))
            self.assertIn("arguments: <output directory> <universe raw.tsv>", console, console[-600:])

    def test_refuses_another_program_without_creating_the_output_dir(self):
        others = [p["name"] for p in json.loads(ghidra_text("list_open_programs"))["programs"]
                  if p["name"] != F.PROGRAM]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("wrong_program")
        resp = F.post_script(f"{out.as_posix()} {(out / 'raw.tsv').as_posix()}", others[0], timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", console, console[-600:])
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

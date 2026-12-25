"""Tests for the coverage tool, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/coverage/test_coverage.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run collects afresh into
emptied directories under workspace/coverage/test/ and only reads what it wrote itself. The facts
are cross-checked against the real game file fd2_game_files/FD2.LE, parsed here independently of
Ghidra; the checks must pass on the real facts, and every injected error below (made by editing a
copy of the real rows) must be caught.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import shutil
import struct
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage as C  # noqa: E402

WORK = C.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"


def ghidra_text(path: str) -> str:
    with urllib.request.urlopen(f"{C.GHIDRA}/{path}", timeout=120) as r:
        return r.read().decode("utf-8")


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


# ---------------------------------------------------------------------------------------------
# independent LE parser (LE header, object table, page map, fixup records)

def parse_le(data: bytes) -> tuple[list[dict], set[tuple[int, int]]]:
    """Objects and the set of (site, target) of every internal 32-bit offset fixup.

    Field offsets follow IBM's "Linear eXecutable Module Format" (the LX specification; LE shares
    these fields): header +0x14 page count, +0x28 page size, +0x40 / +0x44 object table offset /
    count, +0x68 / +0x6C fixup page table / fixup record table offsets; 24-byte object entries
    (size, base, flags, page map index, page count, reserved). A fixup record is source type
    (0x07 = 32-bit offset, 0x20 = source list), target flags (0x03 = target type, 0 = internal;
    0x10 = 32-bit target offset; 0x40 = 16-bit object number), signed 16-bit source offset within
    the page, object number, target offset. The MZ stub's offset 0x3C holds the new-header offset.
    """
    le = struct.unpack_from("<I", data, 0x3C)[0] if data[:2] == b"MZ" else 0
    assert data[le:le + 2] == b"LE", "no LE signature"
    u32 = lambda off: struct.unpack_from("<I", data, le + off)[0]
    page_size, n_pages = u32(0x28), u32(0x14)
    obj_table, n_objs = u32(0x40), u32(0x44)
    fix_pages, fix_recs = u32(0x68), u32(0x6C)
    objs = []
    for i in range(n_objs):
        vsize, base, flags, pmi, npages, _ = struct.unpack_from("<6I", data, le + obj_table + 24 * i)
        objs.append({"obj": i + 1, "base": base, "vsize": vsize, "flags": flags, "pmi": pmi,
                     "npages": npages})
    fixups = set()
    for page in range(1, n_pages + 1):
        owner = next(o for o in objs if o["pmi"] <= page < o["pmi"] + o["npages"])
        page_base = owner["base"] + (page - owner["pmi"]) * page_size
        start = struct.unpack_from("<I", data, le + fix_pages + 4 * (page - 1))[0]
        end = struct.unpack_from("<I", data, le + fix_pages + 4 * page)[0]
        p = le + fix_recs + start
        stop = le + fix_recs + end
        while p < stop:
            src, flg = data[p], data[p + 1]
            p += 2
            assert src & 0x0F == 7 and not src & 0x20, f"unexpected fixup source type {src:#x}"
            assert flg & 0x03 == 0, f"not an internal reference fixup: flags {flg:#x}"
            srcoff = struct.unpack_from("<h", data, p)[0]
            p += 2
            if flg & 0x40:
                tobj = struct.unpack_from("<H", data, p)[0]
                p += 2
            else:
                tobj = data[p]
                p += 1
            if flg & 0x10:
                toff = struct.unpack_from("<I", data, p)[0]
                p += 4
            else:
                toff = struct.unpack_from("<H", data, p)[0]
                p += 2
            fixups.add((page_base + srcoff, objs[tobj - 1]["base"] + toff))
    return objs, fixups


class Collection(unittest.TestCase):
    """Two collections of the current FD2.LE state."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = fresh("run_a"), fresh("run_b")
        C.collect_fresh(cls.a)
        C.collect_fresh(cls.b)
        cls.f = C.read_facts(cls.a)
        cls.game_objs, cls.game_fixups = parse_le(GAME_LE.read_bytes())

    def test_two_runs_are_byte_identical(self):
        for name in C.FACT_FILES:
            with self.subTest(file=name):
                self.assertEqual((self.a / f"{name}.tsv").read_bytes(),
                                 (self.b / f"{name}.tsv").read_bytes())

    def test_files_are_utf8_with_lf_only(self):
        for name in C.FACT_FILES:
            with self.subTest(file=name):
                data = (self.a / f"{name}.tsv").read_bytes()
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_objects_match_the_game_file(self):
        got = [(int(o["obj"]), C.h(o["base"]), C.h(o["vsize"]), C.h(o["flags"]), o["exec"])
               for o in self.f["objects"]]
        want = [(o["obj"], o["base"], o["vsize"], o["flags"], "1" if o["flags"] & 4 else "0")
                for o in self.game_objs]
        self.assertEqual(got, want)

    def test_code_fixups_match_the_game_file(self):
        code = [(o["base"], o["base"] + o["vsize"]) for o in self.game_objs if o["flags"] & 4]
        in_code = lambda a: any(s <= a < e for s, e in code)
        want = {(s, t) for s, t in self.game_fixups if in_code(t)}
        got = {(C.h(r["site"]), C.h(r["target"])) for r in self.f["fixups"]}
        self.assertTrue(want)
        self.assertEqual(got, want)
        self.assertEqual(len(got), len(self.f["fixups"]))

    def test_reference_fixup_column_agrees_with_the_fixups(self):
        # The fixup backing a reference lies at or after its source: inside the instruction
        # (at most 15 bytes long) or, for a pointer in a data array, at the element itself.
        by_target = {}
        for x in self.f["fixups"]:
            by_target.setdefault(x["target"], []).append(x)
        backed = 0
        for r in self.f["refs"]:
            if r["instr"] == "-":
                continue
            src = C.h(r["instr"])
            near = [x for x in by_target.get(r["target"], [])
                    if x["func"] == r["func"] and x["text"] == r["text"]
                    and src <= C.h(x["site"]) < src + 16]
            with self.subTest(ref=r["instr"], target=r["target"]):
                if r["fixup"] == "1":
                    self.assertTrue(near)
                    backed += 1
                else:
                    self.assertEqual(r["fixup"], "0")
                    self.assertEqual(near, [])
        self.assertGreater(backed, 0)

    def test_functions_are_ghidras(self):
        listing = ghidra_text("list_functions?" + urllib.parse.urlencode(
            {"program": C.PROGRAM, "offset": 0, "limit": 1000000}))
        want = sorted(ln.split(" at ")[0] for ln in listing.splitlines() if " at " in ln)
        self.assertTrue(want)
        self.assertEqual(sorted(r["name"] for r in self.f["functions"]), want)

    def test_bodies_and_runs_partition_the_code_objects(self):
        # bodies never overlap in Ghidra, so body sizes plus run lengths fill the code objects
        size = sum(C.h(o["vsize"]) for o in self.f["objects"] if o["exec"] == "1")
        bodies = sum(int(r["size"]) for r in self.f["functions"])
        runs = sum(int(r["len"]) for r in self.f["runs"])
        self.assertEqual(bodies + runs, size)

    def test_units_outside_functions_fill_the_runs_exactly(self):
        for run in self.f["runs"]:
            with self.subTest(run=run["start"]):
                units = sorted(C.run_units(run, self.f["units"]), key=lambda u: C.h(u["start"]))
                pos = C.h(run["start"])
                for u in units:
                    self.assertEqual(C.h(u["start"]), pos)
                    pos += int(u["len"])
                self.assertEqual(pos, C.h(run["end"]) + 1)
        owned_nowhere = [u for u in self.f["units"] if u["owner"] == "-"]
        self.assertEqual(sum(len(C.run_units(r, self.f["units"])) for r in self.f["runs"]),
                         len(owned_nowhere))

    def test_real_facts_pass_every_check(self):
        rep = C.check(self.f)
        self.assertEqual(rep.fails, [])
        self.assertEqual(rep.lines[-1], "all checks passed")

    def test_main_writes_the_report(self):
        out = fresh("main")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(C.main(["--out", str(out)]), 0)
        text = (out / "report.txt").read_bytes()
        self.assertNotIn(b"\r", text)
        self.assertTrue(text.decode("utf-8").endswith("all checks passed\n"))


class InjectedErrors(unittest.TestCase):
    """Each test breaks one fact in a copy of the real collection; the named check must fail.
    The last tests make changes the checks must accept."""

    @classmethod
    def setUpClass(cls):
        d = fresh("inject")
        C.collect_fresh(d)
        cls.f0 = C.read_facts(d)
        cls.game = next(r["name"] for r in cls.f0["functions"] if C.is_game(r["name"]))
        cls.other = next(r["name"] for r in cls.f0["functions"] if not C.is_game(r["name"]))

    def setUp(self):
        self.f = copy.deepcopy(self.f0)

    def row(self, table, pred):
        for r in self.f[table]:
            if pred(r):
                return r
        self.fail(f"no {table} row of the required shape in the real facts")

    def fails(self, prefix):
        got = C.check(self.f).fails
        self.assertTrue(got, "no check failed")
        self.assertTrue(all(x.startswith(prefix) for x in got), got)
        return got

    def test_no_executable_object(self):
        for o in self.f["objects"]:
            o["exec"] = "0"
        self.fails("1.")

    def test_code_object_not_a_block(self):
        self.row("objects", lambda o: o["exec"] == "1")["block_start"] = "10001"
        self.fails("1.")

    def test_code_object_size_differs_from_block(self):
        o = self.row("objects", lambda o: o["exec"] == "1")
        o["block_size"] = format(C.h(o["vsize"]) - 1, "x")
        self.fails("1.")

    def test_instruction_outside_code_objects(self):
        self.f["elsewhere"].append({"block": ".object2", "addr": "50000", "text": "NOP"})
        self.fails("2.")

    def test_function_outside_code_objects(self):
        self.row("functions", lambda r: True)["in_code"] = "0"
        self.fails("2.")

    def test_data_inside_a_game_function(self):
        u = self.row("units", lambda u: u["owner"] == "-")
        u["owner"] = u["owner_end"] = self.game
        self.fails("3.")

    def test_unit_ending_inside_a_game_function(self):
        self.row("units", lambda u: u["owner"] == "-")["owner_end"] = self.game
        self.fails("3.")

    def test_game_jump_into_mid_instruction(self):
        self.row("flows", lambda r: C.is_game(r["func"]) and r["kind"] == "JUMP")["tunit"] = "INSN_MID"
        self.fails("4.")

    def test_game_call_outside_functions(self):
        r = self.row("flows", lambda r: C.is_game(r["func"]) and r["kind"] == "CALL"
                     and r["target"] != "-")
        r["tfunc"], r["tentry"] = "-", "-"
        self.fails("4.")

    def test_game_fall_through_into_data(self):
        self.row("flows", lambda r: C.is_game(r["func"]) and r["kind"] == "FALL")["tunit"] = "DATA"
        self.fails("4.")

    def test_non_game_flow_into_game_mid_instruction(self):
        r = self.row("flows", lambda r: not C.is_game(r["func"]) and C.is_game(r["tfunc"]))
        r["tunit"] = "INSN_MID"
        self.fails("4.")

    def test_game_computed_jump_without_destination(self):
        r = self.row("flows", lambda r: C.is_game(r["func"]) and r["target"] == "-")
        r["kind"] = "JUMP"
        self.fails("5.")

    def test_game_reference_to_undefined_outside_functions(self):
        # the only real references from game code into the code objects are flows; make one
        r = self.row("refs", lambda r: True)
        r["func"], r["tfunc"], r["tentry"], r["tunit"] = self.game, "-", "-", "UNDEF"
        self.fails("6.")

    def test_flow_reference_into_game_mid_instruction(self):
        # a flow reference from outside the functions, entering a game function mid-instruction
        r = self.row("refs", lambda r: r["func"] == "-")
        self.f["refs"].append(dict(r, flow="1", reftype="UNCONDITIONAL_JUMP", tfunc=self.game,
                                   tunit="INSN_MID", tentry="0"))
        self.fails("6.")

    def test_game_fixup_to_instruction_outside_functions(self):
        # no real fixup inside a game function points into code; make one
        r = self.row("fixups", lambda r: True)
        r["func"], r["tfunc"], r["tentry"], r["tunit"] = self.game, "-", "-", "INSN"
        self.fails("6.")

    def test_fixup_into_game_data(self):
        self.row("fixups", lambda r: C.is_game(r["tfunc"]))["tunit"] = "INSN_MID"
        self.fails("7.")

    # changes the checks must accept

    def test_accepts_non_game_computed_jump_without_destination(self):
        r = self.row("flows", lambda r: C.is_game(r["func"]) and r["target"] == "-")
        r["func"], r["kind"] = self.other, "JUMP"
        self.assertEqual(C.check(self.f).fails, [])

    def test_accepts_non_flow_reference_into_game_mid_instruction(self):
        r = self.row("refs", lambda r: r["flow"] == "0" and C.is_game(r["tfunc"]))
        r["tunit"], r["tentry"] = "INSN_MID", "0"
        self.assertEqual(C.check(self.f).fails, [])

    def test_accepts_non_game_fixup_to_instruction_outside_functions(self):
        r = self.row("fixups", lambda r: not C.is_game(r["func"]) and not C.is_game(r["tfunc"]))
        r["tfunc"], r["tentry"], r["tunit"] = "-", "-", "INSN"
        self.assertEqual(C.check(self.f).fails, [])


class Guards(unittest.TestCase):
    def test_output_directory_must_be_inside_workspace(self):
        with self.assertRaises(ValueError):
            C.collect_fresh(C.REPO / "tools" / "coverage" / "not_workspace")

    def test_requires_an_output_directory(self):
        resp = C.post_script("", timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn("output directory argument is required", console, console[-600:])

    def test_refuses_another_program_without_creating_the_output_dir(self):
        others = [p["name"] for p in json.loads(ghidra_text("list_open_programs"))["programs"]
                  if p["name"] != C.PROGRAM]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("wrong_program")
        resp = C.post_script(out.as_posix(), others[0], timeout=300)
        console = resp.get("console_output", resp.get("error", ""))
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", console, console[-600:])
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

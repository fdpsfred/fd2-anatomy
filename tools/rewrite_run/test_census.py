"""Tests of tools/rewrite_run/census.py: the parsing of a dry run, the coverage lists and the summary.

    python tools/rewrite_run/test_census.py

The Ghidra step is the unchanged `ghidra_sync.py apply --dry` (test_ghidra_sync.py); here its output is text.
"""
from __future__ import annotations

import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import census as S  # noqa: E402
import rewrite_common as C  # noqa: E402

TEST = C.WORKSPACE / "rewrite_run" / "test" / "census"
DRY = """LEFT fd2_a: no src/ definition (define it, or record it in rebuild_info/records/ghidra/no_src.tsv)
LEFT fd2_b: 2 src/ headers (exactly one is the plate)
LEFT fd2_c: not expressed by the script: param 2 is an array, param 3 has no name
WOULD CHANGE #0 function: fd2_d at 0001c75e: signature
dry run: nothing applied
left local-auto (rewriter): 3
  fd2_d uVar1 (HighLocal)
left plate (script): 1
  fd2_d line 1: plate 'x' / header 'y'
"""
REFUSED = "PROBLEM #0 fd2_e: custom variable storage\ntrial: 1 problems; nothing applied\n"


class Census(unittest.TestCase):
    def test_parse_dry(self):
        d = S.parse_dry(DRY.replace("\n", "\r\n"))
        self.assertEqual(sorted(d["left"]), ["fd2_a", "fd2_b", "fd2_c"])
        self.assertEqual(d["kinds"], {"local-auto": ("rewriter", 3), "plate": ("script", 1)})
        self.assertEqual(d["problems"], [])
        self.assertEqual([S.left_reason(d["left"][m]) for m in ("fd2_a", "fd2_b", "fd2_c")],
                         ["no src/ definition", "N src/ headers", "not expressed by the script"])
        d = S.parse_dry(REFUSED)
        self.assertEqual(d["problems"], ["#0 fd2_e: custom variable storage"])
        self.assertEqual((d["left"], d["kinds"]), ({}, {}))

    def test_every_left_reason_of_ghidra_sync_is_told_apart(self):
        # the reasons ghidra_sync.py writes, read from its source: each keeps a distinct short form
        import re
        src = (HERE / "ghidra_sync.py").read_text(encoding="utf-8")
        texts = re.findall(r'left\.append\(f"\{m\}: (.*?)"\)', src)
        self.assertGreaterEqual(len(texts), 6)
        short = [S.left_reason(re.sub(r"\{len\(heads\)\}", "3", t)) for t in texts]
        self.assertEqual(len(set(short)), len(short), short)

    def test_entered_and_summary(self):
        shutil.rmtree(TEST, ignore_errors=True)
        (TEST / "blocks").mkdir(parents=True)
        (TEST / "golden").mkdir()
        (TEST / "blocks" / "c1.txt").write_text("# c1\nfd2_a abc 0-3\nfd2_b def 0\n", encoding="utf-8")
        (TEST / "blocks" / "c2.txt").write_text("# c2\nfd2_a abc 0-1\n", encoding="utf-8")
        (TEST / "golden" / "g.txt").write_text("# g\n# scenario x\nfd2_b\n", encoding="utf-8")
        self.assertEqual(S.entered(TEST / "blocks", True), {"fd2_a": 2, "fd2_b": 1})
        self.assertEqual(S.entered(TEST / "golden", False), {"fd2_b": 1})
        units = [{"unit": "u1", "rc": "0", "problems": "", "script_kinds": "plate=2", "rewriter_kinds": "local-auto=1"},
                 {"unit": "u2", "rc": "2", "problems": "#0 fd2_e: custom variable storage", "script_kinds": "", "rewriter_kinds": ""}]
        members = [{"unit": "u1", "member": "fd2_a", "left": "no src/ definition (x)", "cases": "2", "golden": "0"},
                   {"unit": "u2", "member": "fd2_e", "left": "", "cases": "0", "golden": "1"}]
        text = "\n".join(S.summarize(units, members))
        self.assertIn("exit codes of the dry run: 0: 1, 2: 1", text)
        self.assertIn("   1  no src/ definition", text)
        self.assertIn("units whose dry run is not clean (1)\n  u2 rc=2", text)
        self.assertIn("members no block-coverage case entered: 1 of 2", text)
        self.assertIn("members no golden scenario entered: 1 of 2", text)

    def test_the_real_lists_and_plan_format(self):
        cases, golden = S.entered(S.BLOCKS, True), S.entered(S.GOLDEN, False)
        self.assertTrue(all(k.startswith("fd2_") or k == "main" for k in list(cases) + list(golden)))
        self.assertGreater(len(cases), 300)
        p = TEST / "units.wf.js"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("export const meta = { name: 'x' }\nreturn {\"total\": 1, \"aligned\": [], \"units\": []}\n", encoding="utf-8")
        self.assertEqual(S.read_plan(p)["total"], 1)


if __name__ == "__main__":
    unittest.main()

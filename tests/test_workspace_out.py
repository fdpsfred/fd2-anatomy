"""The tools that empty their output directory refuse workspace/ itself: it holds the other tools'
output and files no tool can make again.

    python tests/test_workspace_out.py

Each function runs in its own process with shutil.rmtree replaced, so nothing is deleted.
"""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CASES = (       # folder under tools/, the call with W = workspace/
    ("classify_run", "import plan; plan.plan(W)"),
    ("classify_run", "import unit; unit.main(['done', '--work', str(W)])"),
    ("coverage", "import coverage; coverage.collect_fresh(W)"),
    ("data_design", "import ghidra_apply; ghidra_apply.src_at('HEAD', W)"),
    ("data_design", "import renames; renames.inside_workspace(W)"),
    ("data_design", "import transcribe; transcribe.inside_workspace(W)"),
    ("data_evidence", "import data_evidence; data_evidence.collect_fresh(W)"),
    ("english_check", "import english_check; english_check.prepare_out(W)"),
    ("evidence", "import evidence; evidence.collect_fresh(W)"),
    ("frame", "import frame; frame.collect_fresh(W)"),
    ("ghidra_align", "import ghidra_align; ghidra_align.collect(W)"),
    ("rewrite_run", "import plan; plan.plan(W)"),
    ("rollcall", "import rollcall; rollcall.run_facts(W)"),
    ("rollcall", "import rollcall; rollcall.collect_fresh(W)"),
    ("universe", "import universe; universe.enumerate_fresh(W)"),
    ("worklist", "import worklist; worklist.collect_fresh(W)"),
)
RUN = """
import shutil, sys
from pathlib import Path
def no(*a, **k):
    raise AssertionError("it would have emptied %%s" %% a[0])
shutil.rmtree = no
sys.path.insert(0, %r)
W = Path(%r)
try:
    %s
except (ValueError, SystemExit) as e:
    print("refused:", e)
else:
    print("accepted")
"""


class WorkspaceItself(unittest.TestCase):
    def test_refused(self):
        for folder, call in CASES:
            with self.subTest(folder=folder, call=call):
                p = subprocess.run([sys.executable, "-c", RUN % (str(REPO / "tools" / folder), str(REPO / "workspace"), call)],
                                   cwd=REPO, capture_output=True, text=True, encoding="utf-8")
                self.assertRegex(p.stdout, "^refused: .*(must be|is written) inside", p.stdout + p.stderr[-600:])


if __name__ == "__main__":
    unittest.main(verbosity=2)

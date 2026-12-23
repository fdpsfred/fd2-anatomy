"""Tests for ExportGhidraSnapshot.java, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/ghidra_snapshot/test_snapshot.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run starts from empty
directories under workspace/ghidra_snapshot/ and never reads anything it did not write itself.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "ghidra_snapshot" / "ExportGhidraSnapshot.java"
SNAPSHOT = REPO / "ghidra_snapshot"
WORK = REPO / "workspace" / "ghidra_snapshot"
GHIDRA = "http://127.0.0.1:8089"

# The seven files the tool is specified to write (ADR 0004).
FILES = {"program.txt", "functions.txt", "comments.txt", "data_types.txt",
         "labels.txt", "data.txt", "bookmarks.txt"}


def ghidra_get(path: str) -> dict:
    with urllib.request.urlopen(f"{GHIDRA}/{path}", timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def run_script(args: str, program: str = "FD2.LE") -> str:
    """Runs the exporter in Ghidra and returns the script's console output.

    The target program goes in the query string: the server ignores a "program" key in the
    JSON body and would silently run against whatever program is current.
    """
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("test_snapshot"), urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode("utf-8"))
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (.+?)\r?$", console, re.M)
    assert ran_on and ran_on.group(1) == program, f"script did not run on {program}: {console[:400]}"
    return console


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def program_counts(text: str) -> dict:
    return {m.group(1): int(m.group(2))
            for m in re.finditer(r"^(counts\.[\w.]+) = (\d+)$", text, re.M)}


class ExportOutput(unittest.TestCase):
    """One export of the current FD2.LE state, then a second one for determinism."""

    @classmethod
    def setUpClass(cls):
        cls.a = fresh("run_a")
        cls.b = fresh("run_b")
        cls.resp_a = run_script(cls.a.as_posix())
        cls.resp_b = run_script(cls.b.as_posix())

    def test_writes_exactly_the_seven_files(self):
        self.assertTrue(self.a.is_dir(), self.resp_a[-2000:])
        self.assertEqual({p.name for p in self.a.iterdir()}, FILES)

    def test_two_exports_of_the_same_state_are_byte_identical(self):
        for name in sorted(FILES):
            with self.subTest(file=name):
                self.assertEqual((self.a / name).read_bytes(), (self.b / name).read_bytes())

    def test_files_are_utf8_with_lf_only(self):
        for name in sorted(FILES):
            with self.subTest(file=name):
                raw = (self.a / name).read_bytes()
                self.assertNotIn(b"\r", raw)
                raw.decode("utf-8")
                self.assertTrue(raw.endswith(b"\n"))

    def test_identifies_fd2_le(self):
        text = (self.a / "program.txt").read_text(encoding="utf-8")
        self.assertIn("name = FD2.LE\n", text)

    def test_loader_artifacts_are_counted_not_listed(self):
        counts = program_counts((self.a / "program.txt").read_text(encoding="utf-8"))
        # the fixup labels were deleted from the program: none may come back unnoticed
        self.assertEqual(counts.get("counts.excluded.loaderFixupLabels"), 0)
        for key in ("counts.excluded.loaderFixupComments", "counts.excluded.loaderFixupTypes"):
            with self.subTest(count=key):
                self.assertGreater(counts.get(key, 0), 0)
        labels = (self.a / "labels.txt").read_text(encoding="utf-8")
        self.assertNotRegex(labels, r"(?m)\bfix_off32_[0-9a-f]{8}$")
        comments = (self.a / "comments.txt").read_text(encoding="utf-8")
        self.assertNotRegex(comments, r"(?m)^=== \S+ \[PRE\]\nfixup to -> [0-9a-f]{8}\n")
        types = (self.a / "data_types.txt").read_text(encoding="utf-8")
        self.assertNotRegex(types, r"(?m)^\S+ /_le[/ ]")

    def test_function_count_matches_ghidra(self):
        counts = program_counts((self.a / "program.txt").read_text(encoding="utf-8"))
        info = ghidra_get("get_current_program_info?program=FD2.LE")
        self.assertEqual(counts["counts.functions"], info["function_count"])
        lines = [l for l in (self.a / "functions.txt").read_text(encoding="utf-8").splitlines()
                 if l and not l.startswith(("#", " "))]
        self.assertEqual(len(lines), info["function_count"])


class ProgramGuard(unittest.TestCase):
    def test_refuses_another_program_without_creating_the_output_dir(self):
        others = [p["name"] for p in ghidra_get("list_open_programs")["programs"]
                  if p["name"] != "FD2.LE"]
        if not others:
            self.skipTest("no program other than FD2.LE is open in Ghidra")
        out = fresh("wrong_program")
        resp = run_script(out.as_posix(), program=others[0])
        self.assertIn(f"current program is {others[0]}, expected FD2.LE", resp, resp[-600:])
        self.assertFalse(out.exists())

    def test_requires_an_output_directory(self):
        # Ghidra MCP copies the script into ~/ghidra_scripts before running it, so the script
        # cannot locate the repo from its own path; a missing argument must stop the export.
        resp = run_script("")
        self.assertIn("output directory argument is required", resp, resp[-600:])


class CheckoutLineEndings(unittest.TestCase):
    """A Windows checkout (core.autocrlf=true) must give back the snapshot with LF intact."""

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=REPO, check=True,
                              capture_output=True, text=True).stdout

    def test_forced_checkout_keeps_lf(self):
        tracked = self.git("ls-files", "--", "ghidra_snapshot/*.txt").split()
        self.assertEqual({Path(p).name for p in tracked}, FILES,
                         "snapshot files must be staged or committed")
        out = fresh("checkout")
        self.git("-c", "core.autocrlf=true", "checkout-index", "-f",
                 f"--prefix={out.as_posix()}/", "--", *tracked)
        for path in tracked:
            with self.subTest(file=path):
                attr = self.git("check-attr", "eol", "--", path)
                self.assertTrue(attr.strip().endswith(": eol: lf"), attr)
                blob = subprocess.run(["git", "cat-file", "-p", f":{path}"], cwd=REPO,
                                      check=True, capture_output=True).stdout
                got = (out / path).read_bytes()
                self.assertNotIn(b"\r", got)
                self.assertEqual(got, blob)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Tests of the Python steps of the Function ID pipeline, on Watcom 9.5a's own libraries.

    python tools/program_analysis/crt_fid_match/test_crt_fid_match.py

Needs neither Ghidra nor any Watcom program. Writes to workspace/crt_fid_match_test/, which it
clears first."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = REPO / "workspace" / "crt_fid_match_test"
sys.path[:0] = [str(HERE), str(REPO / "tools" / "compiler_id")]

import omf  # noqa: E402

LIB386 = Path(os.environ.get("WATCOM") or Path.home() / "Documents/WATCOM_9.5_series/WATCOM_9.5a") / "LIB386"
LIBS = {n: LIB386 / sub / (n + ".LIB") for sub, names in
        (("DOS", ("CLIB3S", "EMU387")), ("", ("MATH387R", "MATH387S", "MATH3R", "MATH3S"))) for n in names}


def run(script, *args):
    """The script's output; the PATH is empty, so it cannot start a program of the host."""
    r = subprocess.run([sys.executable, str(HERE / script), *map(str, args)], cwd=REPO, capture_output=True,
                       text=True, encoding="utf-8", env={**os.environ, "PATH": "", "PYTHONIOENCODING": "utf-8"})
    if r.returncode:
        raise AssertionError("%s: exit %d\n%s%s" % (script, r.returncode, r.stdout, r.stderr))
    return r.stdout


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shutil.rmtree(OUT, ignore_errors=True)
        for name, lib in LIBS.items():
            run("omf_lib_extract.py", "--lib", lib, "--out", OUT / "extracted" / "9.5a" / name, "--quiet")

    def test_extracts_the_modules_wlib_extracts(self):
        """lookup_9.5a.json has the SHA-256 of modules wlib took out of the same libraries."""
        lookup = json.loads((REPO / "rebuild_info/crt/lookup_9.5a.json").read_text(encoding="utf-8"))
        seen = set()
        for e in lookup["by_address"].values():
            for s in e["source_libs"]:
                if s["version"] == "9.5a":
                    p = OUT / "extracted" / "9.5a" / s["lib"] / (s["module"] + ".obj")
                    self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest()[:12], e["source_obj"][:12], p)
                    seen.add(p)
        self.assertGreater(len(seen), 100)

    def test_extracts_every_module(self):
        for name, lib in LIBS.items():
            got = list((OUT / "extracted" / "9.5a" / name).glob("*.obj"))
            self.assertEqual(len(got), len(omf.library(lib)), name)

    def test_import_manifest_names_the_deduplicated_files(self):
        """FidImportBatch.java imports src under its file name, FidPopulate.java looks for <key>.obj."""
        run("build_manifest.py", "--extracted", OUT / "extracted", "--out", OUT / "manifest.json")
        run("build_dedup_dir.py", "--manifest", OUT / "manifest.json", "--out", OUT / "dedup")
        run("omf_patch_segdef.py", "--in-dir", OUT / "dedup", "--in-place", "--quiet")
        made = json.loads((OUT / "manifest.json").read_text())["modules"]
        modules = json.loads((OUT / "dedup" / "manifest.json").read_text())["modules"]
        self.assertGreater(len(modules), 100)
        self.assertEqual([(m["key"], m["sha"], m["appearances"]) for m in modules],
                         [(m["key"], m["sha"], m["appearances"]) for m in made])
        for m in modules:
            src = Path(m["src"])
            self.assertTrue(src.is_absolute() and src.is_file(), src)
            self.assertEqual(src, (OUT / "dedup" / (m["key"] + ".obj")).resolve())


class Callees(unittest.TestCase):
    # Lines as Ghidra MCP's get_full_call_graph writes them (format=adjacency)
    LIVE = ("__CMain@00045d4b: main@00025bf4, exit@00036de4\n"
            "cos@0003c885: IF@COS@0003c7b6\n"
            "main@00025bf4: fd2_play_sfx_with_handle@00025a96\n")

    def test_addresses_after_the_names_are_dropped(self):
        import find_crt_to_nongame_calls as f
        want = {"__CMain": ["main", "exit"], "cos": ["IF@COS"], "main": ["fd2_play_sfx_with_handle"]}
        self.assertEqual(f.parse_adjacency(self.LIVE), want)
        self.assertEqual(f.parse_adjacency("__CMain: main, exit\ncos: IF@COS\nmain: fd2_play_sfx_with_handle\n"), want)

    def test_main_is_the_programs_entry_not_a_game_callee(self):
        import find_crt_to_nongame_calls as f
        self.assertEqual(f.classify("main", f.HOOK_TARGETS), "hook_user_main")

    def test_a_graph_without_the_call_of_main_is_refused(self):
        """get_full_call_graph cuts its output at its limit and does not say so."""
        import find_crt_to_nongame_calls as f
        graph = OUT / "graph.txt"
        graph.parent.mkdir(parents=True, exist_ok=True)
        graph.write_text(self.LIVE.split("\n", 1)[1], encoding="utf-8")
        with mock.patch.object(f, "ADJACENCY", graph), mock.patch.object(f, "OUT", OUT / "callees.json"):
            with self.assertRaises(SystemExit) as e:
                f.main()
        self.assertIn("limit", str(e.exception))


class MatchedSources(unittest.TestCase):
    """gen_matched_sources.py: the library functions the table leaves out (data/unlisted_functions.json)
    against the Ghidra snapshot and the lookup file."""

    def setUp(self):
        import gen_matched_sources as g
        self.g = g
        self.unlisted = json.loads(g.UNLISTED.read_text(encoding="utf-8"))

    def check(self, unlisted):
        """Exit code of --check with the data file replaced, and what it printed to stderr."""
        path = OUT / "unlisted.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(unlisted, ensure_ascii=False), encoding="utf-8")
        err = io.StringIO()
        with mock.patch.object(self.g, "UNLISTED", path), mock.patch.object(sys, "argv", ["gen", "--check"]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            return self.g.main(), err.getvalue()

    def test_the_document_is_up_to_date(self):
        self.assertEqual(self.check(self.unlisted), (0, ""))

    def test_a_name_ghidra_does_not_have_there_is_reported(self):
        for part in (self.unlisted["functions"][0], self.unlisted["static_example"]):
            old, part["name"] = part["name"], "crt_other_name"
            rc, err = self.check(self.unlisted)
            self.assertEqual(rc, 1)
            self.assertIn(part["address"], err)
            self.assertIn(old, err)                         # the name Ghidra has
            part["name"] = old

    def test_an_address_that_is_no_function_start_is_reported(self):
        self.unlisted["functions"][0]["address"] = "0x36DE5"
        rc, err = self.check(self.unlisted)
        self.assertEqual(rc, 1)
        self.assertIn("0x36DE5", err)

    def test_a_function_the_table_already_lists_is_reported(self):
        ba = json.loads(self.g.LOOKUP.read_text(encoding="utf-8"))["by_address"]
        names = self.g.ghidra_names()
        addr = next(a for a in ba if int(a, 16) in names)
        self.unlisted["functions"][0].update(address="0x%X" % int(addr, 16), name=names[int(addr, 16)])
        rc, err = self.check(self.unlisted)
        self.assertEqual(rc, 1)
        self.assertIn("0x%X" % int(addr, 16), err)

    def test_the_count_in_the_text_is_the_number_of_rows(self):
        gone = self.unlisted["functions"].pop()
        text = self.g.render_unlisted(self.unlisted)
        self.assertIn("下列四個函式", text)
        self.assertNotIn(gone["address"], text)
        self.assertEqual(self.check(self.unlisted)[0], 1)   # the document has the fifth


if __name__ == "__main__":
    unittest.main()

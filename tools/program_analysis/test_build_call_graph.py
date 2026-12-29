#!/usr/bin/env python3
"""test_build_call_graph.py -- tests of build_call_graph.py. Needs Ghidra with FD2.LE open
(127.0.0.1:8089). Writes to workspace/call_graph_test/.

    python tools/program_analysis/test_build_call_graph.py [-k name]
"""
import json
import shutil
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_call_graph as G  # noqa: E402

OUT = G.REPO / "workspace" / "call_graph_test"


class Pools(unittest.TestCase):
    def test_the_c_entry_point_is_the_games(self):
        self.assertEqual(G.categorise("main"), "fd2")
        self.assertEqual(G.emit_action_for("main", "fd2"), "emit_fd2_source")

    def test_every_library_function_is_linked(self):
        """The four default handlers, whatever their names begin with: `matherr` is known only by
        the list of the library functions the lookup leaves out."""
        for name in ("__null_int23_exit", "crt_fpe_default_handler", "__matherr", "matherr"):
            self.assertEqual(G.categorise(name), "crt", name)
            self.assertEqual(G.emit_action_for(name, "crt"), "link_vendor_lib", name)


class Live(unittest.TestCase):
    """The whole graph from the open Ghidra, nothing read from an earlier run."""

    @classmethod
    def setUpClass(cls):
        shutil.rmtree(OUT, ignore_errors=True)
        G.build(OUT)
        cls.graph = json.loads((OUT / "call_graph.json").read_text(encoding="utf-8"))
        cls.nodes = {n["address"]: n for n in cls.graph["nodes"]}

    def test_every_function_has_one_pool(self):
        """One function of each pool, from the documents of the pools: the game, a Watcom module,
        the sound library, its support module (compiled from src/) and a padding run."""
        want = {"00010010": ("fd2", "emit_fd2_source"), "00036cd7": ("crt", "link_vendor_lib"),
                "00038f80": ("ail", "link_vendor_lib"), "00036316": ("ail", "emit_fd2_source"),
                "0003fe6b": ("binary_artifact", "skip_artifact")}
        self.assertEqual({a: (self.nodes[a]["category"], self.nodes[a]["emit_action"]) for a in want}, want)
        self.assertEqual(sum(self.graph["category_counts"].values()), self.graph["function_count"])
        self.assertEqual(len(self.nodes), self.graph["function_count"])

    def test_the_calls_of_a_function(self):
        """fd2_scroll_map_bg_down_by_rows (0x24D22) calls malloc, memmove, free and __CHK."""
        self.assertEqual(sorted(e["to"] for e in self.graph["edges"] if e["from"] == "00024d22"),
                         ["00036cd7", "00036d16", "000373c4", "00037416"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

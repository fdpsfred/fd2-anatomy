"""Tests of tools/ghidra_slot/ghidra_slot.py.

    python tools/ghidra_slot/test_ghidra_slot.py [-k Unit|Scan|Live]

Unit (no Ghidra): two processes never hold the slot at once and the second one's wait is logged;
a killed holder leaves the slot free; a thread re-enters the slot it holds and logs one row; the
endpoint helper takes the slot only for the script endpoints; the wait log and its summary.
Scan: every tracked or untracked Python file of the repository (legacy/ and ignored files left
out) that names a script endpoint in code (a string constant that is not a docstring) and opens URLs
itself takes the slot.
Live (needs Ghidra with FD2.LE): while a read-only script holds Ghidra's script runner behind the
slot, the body query of tools/asm_align/ waits in the slot (its logged wait covers the holder's
remaining time) and then answers as it does alone.

Each test uses its own cache directory (FD2_CACHE), so the real slot and wait log are not touched,
except Live, which has to queue behind the real slot's users.
"""
from __future__ import annotations

import ast
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TEST = REPO / "workspace" / "ghidra_slot" / "test"
sys.path.insert(0, str(HERE))

HOLDER = r"""
import sys, time
sys.path.insert(0, sys.argv[1])
import ghidra_slot
with ghidra_slot.slot(sys.argv[2]) as s:
    print("in %.6f %.3f" % (time.time(), s.waited), flush=True)
    time.sleep(float(sys.argv[3]))
    print("out %.6f" % time.time(), flush=True)
"""


def child(cache: Path, tool: str, seconds: float) -> subprocess.Popen:
    env = dict(os.environ, FD2_CACHE=str(cache))
    return subprocess.Popen([sys.executable, "-c", HOLDER, str(HERE), tool, str(seconds)],
                            stdout=subprocess.PIPE, text=True, env=env)


def spans(p: subprocess.Popen) -> tuple[float, float, float]:
    out = p.communicate(timeout=120)[0].split()
    return float(out[1]), float(out[4]), float(out[2])       # in, out, waited


class Unit(unittest.TestCase):
    def setUp(self):
        self.cache = TEST / self.id().split(".")[-1]
        shutil.rmtree(self.cache, ignore_errors=True)
        self.cache.mkdir(parents=True)
        self.old = os.environ.get("FD2_CACHE")
        os.environ["FD2_CACHE"] = str(self.cache)
        import ghidra_slot
        self.G = ghidra_slot

    def tearDown(self):
        if self.old is None:
            os.environ.pop("FD2_CACHE", None)
        else:
            os.environ["FD2_CACHE"] = self.old

    def test_cache_is_the_tests_own(self):
        self.assertEqual(self.G.slot_dir().parent.resolve(), self.cache.resolve())

    def test_one_holder_at_a_time(self):
        ps = [child(self.cache, "t%d" % i, 1.5) for i in range(3)]
        got = sorted(spans(p) for p in ps)
        for (a_in, a_out, _), (b_in, _, b_wait) in zip(got, got[1:]):
            self.assertGreaterEqual(b_in, a_out - 0.01, got)       # the next enters after the one before left
            self.assertGreater(b_wait, 1.0, got)                   # and waited about one holding time
        rows = self.G.read_waits()
        self.assertEqual(sorted(r["tool"] for r in rows), ["t0", "t1", "t2"])
        self.assertTrue(all(r["slot"] == "ghidra" and r["worktree"] == str(REPO) for r in rows))
        self.assertTrue(all(1.4 < float(r["held_s"]) < 3 for r in rows), rows)
        self.assertEqual(sorted(round(float(r["wait_s"]) / 1.5) for r in rows), [0, 1, 2])
        s = self.G.summarize(rows, ["worktree"])
        self.assertEqual((s[0]["taken"], s[0]["max_wait_s"] > 2.5, s[0]["total_held_s"] > 4.2), (3, True, True))
        self.assertFalse(self.G.held())

    def queued(self, tool: str, seconds: float) -> subprocess.Popen:
        """A child known to be waiting (it has said so, and has had time to join the queue)."""
        code = HOLDER.replace("with ghidra_slot", 'print("queued", flush=True)\nwith ghidra_slot', 1)
        p = subprocess.Popen([sys.executable, "-c", code, str(HERE), tool, str(seconds)], stdout=subprocess.PIPE,
                             text=True, env=dict(os.environ, FD2_CACHE=str(self.cache)))
        self.assertEqual(p.stdout.readline().strip(), "queued")
        time.sleep(0.15)
        return p

    def test_first_come_first_served(self):
        """The slot goes to the one that has waited longest, also when its last holder asks again at once."""
        n = 6
        with self.G.slot("first"):
            ps = [self.queued("w%d" % i, 0.3) for i in range(n)]
        with self.G.slot("again"):
            pass
        for p in ps:
            p.communicate(timeout=60)
        self.assertEqual([r["tool"] for r in self.G.read_waits()],
                         ["first", *("w%d" % i for i in range(n)), "again"])
        self.assertEqual(list(self.G.queue_dir().iterdir()), [])      # nothing is left in the queue

    def test_killed_waiter_does_not_hold_up_the_queue(self):
        with self.G.slot("first"):
            dies = self.queued("dies", 60)
            dies.kill()
            dies.communicate()
        t = time.time()
        with self.G.slot("after"):
            pass
        self.assertLess(time.time() - t, 2)
        self.assertEqual([r["tool"] for r in self.G.read_waits()], ["first", "after"])
        self.assertEqual(list(self.G.queue_dir().iterdir()), [])

    def test_killed_holder_frees_the_slot(self):
        p = child(self.cache, "dies", 60)
        self.assertTrue(p.stdout.readline().startswith("in "))
        self.assertTrue(self.G.held())
        p.kill()
        p.wait()
        p.stdout.close()
        t = time.time()
        with self.G.slot("after"):
            pass
        self.assertLess(time.time() - t, 2)
        self.assertEqual([r["tool"] for r in self.G.read_waits()], ["after"])      # the killed one logged nothing

    def test_reentry_and_threads(self):
        order = []

        def other():
            with self.G.slot("thread"):
                order.append("thread")

        with self.G.slot("outer") as a:
            with self.G.slot("inner") as b:           # the same thread: no deadlock, no second lock
                self.assertTrue(a.outer and not b.outer)
                t = threading.Thread(target=other)
                t.start()
                time.sleep(0.6)
                order.append("inner")
            self.assertTrue(self.G.held())            # leaving the inner entry does not free the slot
            order.append("outer")
        t.join(10)
        self.assertEqual(order, ["inner", "outer", "thread"])
        rows = self.G.read_waits()
        self.assertEqual([r["tool"] for r in rows], ["outer", "thread"])
        self.assertGreater(float(rows[1]["wait_s"]), 0.5)

    def test_released_on_error(self):
        with self.assertRaises(KeyError):
            with self.G.slot("boom"):
                raise KeyError("x")
        self.assertFalse(self.G.held())
        self.assertEqual(len(self.G.read_waits()), 1)

    def test_endpoint_helper_and_names(self):
        for path in ("run_ghidra_script", "run_script_inline"):
            with self.G.for_endpoint(path, "x"):
                self.assertTrue(self.G.held())
        with self.G.for_endpoint("save_program", "x"):
            self.assertFalse(self.G.held())
        self.assertEqual(len(self.G.read_waits()), 2)
        for bad in ("", "a b", "-x", "a/b"):
            with self.assertRaises(ValueError):
                self.G.slot(bad)


def endpoint_constants(path: Path) -> list[int]:
    """Lines of the string constants of a Python file that name a script endpoint, docstrings left out."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    doc = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc.add(id(first.value))
    return sorted(n.lineno for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc
            and any(e in n.value for e in ("run_ghidra_script", "run_script_inline")))


class Scan(unittest.TestCase):
    def test_every_script_post_takes_the_slot(self):
        files = subprocess.run(["git", "-C", str(REPO), "ls-files", "-co", "--exclude-standard", "*.py"],
                               capture_output=True, text=True, check=True).stdout.split("\n")
        posting, bare = set(), []
        for f in sorted(x for x in files if x and not x.startswith("legacy/")):
            p = REPO / f
            if not p.is_file() or p == HERE / "ghidra_slot.py":
                continue
            lines = endpoint_constants(p)
            if not lines:
                continue
            text = p.read_text(encoding="utf-8")
            if "urlopen" not in text:
                continue                 # it names the endpoint to another module's helper, which is scanned
            posting.add(f)
            if "ghidra_slot.slot(" not in text and "ghidra_slot.for_endpoint(" not in text:
                bare.append("%s:%s" % (f, lines))
        self.assertEqual(bare, [], "these post a Ghidra script without the slot")
        # the scan sees the posts it is for
        for f in ("tools/asm_align/asm_align.py", "tools/emu/emu.py", "tools/rollcall/rollcall.py",
                  "tools/rewrite_run/ghidra_sync.py", "tools/code_compare/code_compare.py"):
            self.assertIn(f, posting)

    def test_docstrings_do_not_count(self):
        p = TEST / "scan.py"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('"""run_ghidra_script in a docstring"""\ndef f():\n    """run_script_inline too"""\n'
                     '    return f"{1}/run_ghidra_script?x"\nX = "run_script_inline"\n', encoding="utf-8")
        self.assertEqual(endpoint_constants(p), [4, 5])


BUSY = """// read-only: holds the script runner for <seconds>, changing nothing
import ghidra.app.script.GhidraScript;
public class GhidraSlotBusy extends GhidraScript {
  public void run() throws Exception {
    int secs = Integer.parseInt(getScriptArgs()[0]);
    for (int i = 0; i < secs * 10 && !monitor.isCancelled(); i++) Thread.sleep(100);
    println("GhidraSlotBusy done " + secs);
  }
}
"""


class Live(unittest.TestCase):
    def test_gate_query_waits_in_the_slot(self):
        import ghidra_slot
        sys.path.insert(0, str(REPO / "tools" / "asm_align"))
        import asm_align as AA
        d = TEST / "live"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        script = d / "GhidraSlotBusy.java"
        script.write_text(BUSY, encoding="utf-8")
        side = AA.orig_side(AA.GHIDRA)
        names = sorted(side.fns)[:40]
        t = time.time()
        alone = AA.orig_bodies(AA.GHIDRA, side, names)
        alone_s = time.time() - t
        hold = 40

        def busy():
            body = json.dumps({"script_name": script.as_posix(), "args": str(hold)}).encode("utf-8")
            req = urllib.request.Request("%s/run_ghidra_script?%s" % (AA.GHIDRA, urllib.parse.urlencode(
                {"program": AA.ORIG_PROGRAM})), data=body, headers={"Content-Type": "application/json"})
            with ghidra_slot.slot("test_busy"), urllib.request.urlopen(req, timeout=300) as r:
                self.assertTrue(json.loads(r.read().decode("utf-8")).get("success"))

        th = threading.Thread(target=busy)
        since = time.strftime("%Y-%m-%dT%H:%M:%S")
        th.start()
        time.sleep(5)
        # another process, as another worktree's build would be
        code = ("import sys, time, json; sys.path.insert(0, %r); import asm_align as AA; side = AA.orig_side(AA.GHIDRA); "
                "t = time.time(); b = AA.orig_bodies(AA.GHIDRA, side, %r); print(json.dumps([time.time() - t, b]))"
                % (str(REPO / "tools" / "asm_align"), names))
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600)
        th.join(600)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        took, bodies = json.loads(out.stdout.strip().split("\n")[-1])
        self.assertEqual({k: [tuple(x) for x in v] for k, v in bodies.items()}, alone)
        self.assertGreater(took, hold - 15)
        rows = [r for r in ghidra_slot.read_waits(since) if r["tool"] == "asm_align"]
        self.assertTrue(rows)
        # the wait is in the slot (logged), and the query itself took what it takes alone
        self.assertGreater(float(rows[-1]["wait_s"]), hold - 15)
        self.assertLess(float(rows[-1]["held_s"]), alone_s + 10)
        for f in (Path.home() / "ghidra_scripts").glob("GhidraSlotBusy.*"):
            f.unlink()


if __name__ == "__main__":
    unittest.main(verbosity=1)

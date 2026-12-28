#!/usr/bin/env python3
"""test_dosbox_slots.py -- tests of dosbox_slots.py and of where the repo launches DOSBox-X.

Every test uses its own cache directory through FD2_CACHE, so its slots and wait log are not the
real ones. Unit tests (-k Unit) need no DOSBox-X. The DOSBox-X tests (class DosboxCap) need no other
DOSBox-X running, because they count every dosbox-x.exe on the machine; the launcher tests (class
Launchers) build with Watcom and run the original FD2.EXE and the golden 'boot' scenario; the
worktree test (class Worktrees) checks the committed HEAD in two temporary worktrees, so it needs
tools/ without uncommitted changes.

Usage: python tools/dosbox_slots/test_dosbox_slots.py            # everything
       python tools/dosbox_slots/test_dosbox_slots.py -k Unit    # no DOSBox-X
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tokenize
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dosbox_slots as DS  # noqa: E402

REPO = DS.REPO
EXEMPT = HERE / "exempt.tsv"
SCRIPT_SUFFIXES = {".py", ".bat", ".cmd", ".ps1", ".js", ".sh"}
# the places that must launch DOSBox-X through a slot: each takes one, under its name
SLOT_USERS = {"tools/wgd/dosrun.py": "wgd", "tools/key_timing/key_timing.py": "key_timing",
              "tools/fd2_build/build_fd2.py": "build_fd2",
              "tools/fd2_play/build_replay.py": "build_replay", "tools/fd2_play/run_play.py": "run_play",
              "tools/code_emit/build_test.py": "build_test",
              "tools/shared_cache/shared_cache.py": "mainline_build",
              "tools/compiler_id/compile.py": "compiler_id",
              "tools/ail_extract/sound_run.py": "ail",
              "tools/t108_86box/build.py": "t108_86box"}

# a child process holding a slot: argv = dosbox_slots dir, tool, seconds to hold
HOLDER = r"""
import sys, time
sys.path.insert(0, sys.argv[1])
import dosbox_slots
s = dosbox_slots.slot(sys.argv[2]).acquire()
print("held %s %.3f %.6f %s" % (s.index, s.waited, time.time(), s.inherited), flush=True)
time.sleep(float(sys.argv[3]))
t = time.time()
s.release()
print("released %.6f" % t, flush=True)
"""


# ---------------------------------------------------------------- launch sites

QUOTES = re.compile(r"""\A[A-Za-z]*('''|\"\"\"|'|")|('''|\"\"\"|'|")\Z""")
# a string that is the executable (a bare name or a path ending in it), a command line starting
# with it and an option, or anything with "dosbox-x.exe" in it; case does not matter. Messages
# such as "DOSBox-X exited" or "dosbox-x exit=1" do not match
EXE_STRING = re.compile(r"(\A|[\\/])dosbox-x(\.exe)?\Z|\Adosbox-x(\.exe)?\s+-|dosbox-x\.exe", re.I)
# the same forms in JavaScript, whose long template strings (the prompts of the workflow scripts)
# mention DOSBox-X in prose
JS_EXE = re.compile(r"""['"`]([^'"`\n]*[\\/])?dosbox-x(\.exe)?(['"`]|\s+-)|dosbox-x\.exe""", re.I)
# what only dosbox_slots.py may use: its executable lookup and the inherited-slot variable (tools
# import the module and qualify its names, so a `from dosbox_slots import` is refused as well)
SLOT_INTERNALS = re.compile(r"dosbox_slots\.(_exe|FALLBACK_EXE|HELD_ENV)\b|from\s+dosbox_slots\s+import"
                            r"|FD2_DOSBOX_SLOT_HELD")


def _python_strings(text: str) -> list[str]:
    """The contents of every string literal (prefix and quotes taken off; f-string text parts)."""
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.STRING:
            out.append(QUOTES.sub("", tok.string))
        elif tok.type == getattr(tokenize, "FSTRING_MIDDLE", -1):
            out.append(tok.string)
    return out


def names_dosbox(path: Path, text: str) -> bool:
    """Does the file name the DOSBox-X executable to run it? In Python, a string literal matching
    EXE_STRING; in JavaScript, the same forms (JS_EXE), and in a batch, PowerShell or shell file the
    bare name, on a line that is not a comment."""
    if path.suffix == ".py":
        return any(EXE_STRING.search(s) for s in _python_strings(text))
    comment = re.compile(r"\s*(rem\b|::|#|//)", re.I)
    name = JS_EXE if path.suffix == ".js" else re.compile(r"\bdosbox-x(\.exe)?\b", re.I)
    return any(name.search(line)
               for line in text.splitlines() if not comment.match(line))


def repo_scripts() -> list[str]:
    """Tracked and untracked (not ignored) script files, repo-relative with '/'; legacy/ excluded."""
    proc = subprocess.run(["git", "-C", str(REPO), "ls-files", "--cached", "--others",
                           "--exclude-standard", "-z"], check=True, capture_output=True)
    paths = sorted({p for p in proc.stdout.decode("utf-8").split("\0") if p})
    return [p for p in paths if Path(p).suffix.lower() in SCRIPT_SUFFIXES
            and not p.startswith("legacy/") and (REPO / p).is_file()]


def direct_launchers() -> set[str]:
    # the slot module launches DOSBox-X for everyone; this test names it only in the samples of
    # the check and to count running dosbox-x.exe processes
    own = {"tools/dosbox_slots/dosbox_slots.py", "tools/dosbox_slots/test_dosbox_slots.py"}
    hits = set()
    for p in repo_scripts():
        if p in own:
            continue
        if names_dosbox(Path(p), (REPO / p).read_text(encoding="utf-8", errors="replace")):
            hits.add(p)
    return hits


def read_exempt() -> list[dict]:
    with open(EXEMPT, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


# ---------------------------------------------------------------- helpers

def dosbox_pids() -> list[int]:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq dosbox-x.exe", "/FO", "CSV", "/NH"],
                         capture_output=True, text=True, errors="replace").stdout
    return [int(row[1]) for row in csv.reader(out.splitlines()) if len(row) > 1
            and row[0].lower() == "dosbox-x.exe"]


def wait_for_line(proc: subprocess.Popen, prefix: str, timeout: float = 120) -> str:
    box: list[str] = []

    def read():
        for line in proc.stdout:
            if line.startswith(prefix):
                box.append(line.strip())
                return
    t = threading.Thread(target=read, daemon=True)
    t.start()
    t.join(timeout)
    if not box:
        raise AssertionError("no %r line from pid %d within %ds" % (prefix, proc.pid, timeout))
    return box[0]


def stop(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.kill()
        proc.wait()
    if proc.stdout:
        proc.stdout.close()


class TempCache(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fd2-slots-test-")).resolve()
        self.cache = self.tmp / "cache"
        patcher = mock.patch.dict(os.environ, {"FD2_CACHE": str(self.cache)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(shutil.rmtree, self.tmp, True)
        os.environ.pop(DS.HELD_ENV, None)

    def holder(self, tool: str, seconds: float, env: dict | None = None) -> subprocess.Popen:
        proc = subprocess.Popen([sys.executable, "-c", HOLDER, str(HERE), tool, str(seconds)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                env=env or dict(os.environ))
        self.addCleanup(stop, proc)
        return proc


# ---------------------------------------------------------------- unit tests

class UnitLimit(TempCache):
    def test_default_and_set(self):
        self.assertEqual(DS.limit(), DS.DEFAULT_LIMIT)
        DS.set_limit(2)
        self.assertEqual(DS.limit(), 2)
        self.assertEqual((self.cache / "dosbox_slots" / "limit.txt").read_text(encoding="ascii"), "2\n")
        with self.assertRaises(ValueError):
            DS.set_limit(0)

    def test_a_bad_limit_file_is_an_error(self):
        (DS.slot_dir() / DS.LIMIT_FILE).write_text("four\n", encoding="ascii")
        with self.assertRaises(RuntimeError):
            DS.limit()

    def test_bad_tool_name(self):
        with self.assertRaises(ValueError):
            DS.slot("two words")


class UnitSlots(TempCache):
    def test_slots_in_one_process_wait_and_log(self):
        DS.set_limit(2)
        a, b = DS.slot("tool_a").acquire(), DS.slot("tool_b").acquire()
        self.assertEqual(sorted([a.index, b.index]), [0, 1])
        self.assertEqual(DS.held_slots(), [0, 1])
        got = []
        t = threading.Thread(target=lambda: got.append(DS.slot("tool_c").acquire()))
        t.start()
        time.sleep(1.5)
        self.assertEqual(got, [])                       # still waiting
        a.release()
        t.join(10)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0].index, a.index)
        self.assertGreaterEqual(got[0].waited, 1.4)
        got[0].release()
        b.release()
        self.assertEqual(DS.held_slots(), [])
        rows = DS.read_waits()
        self.assertEqual([r["tool"] for r in rows], ["tool_a", "tool_b", "tool_c"])
        self.assertTrue(all(r["worktree"] == str(REPO) and r["limit"] == "2" for r in rows))
        self.assertGreaterEqual(float(rows[2]["wait_s"]), 1.4)

    def test_processes_never_hold_more_than_the_limit(self):
        DS.set_limit(2)
        procs = [self.holder("p%d" % i, 1.5) for i in range(6)]
        t0 = time.time()
        spans = []
        for p in procs:
            out, _ = p.communicate(timeout=60)
            held = [l for l in out.splitlines() if l.startswith("held")][0].split()
            rel = [l for l in out.splitlines() if l.startswith("released")][0].split()
            spans.append((float(held[3]), float(rel[1])))
            self.assertEqual(p.returncode, 0, out)
        self.assertGreaterEqual(time.time() - t0, 3 * 1.5)     # three rounds of two
        for start, _ in spans:
            self.assertLessEqual(sum(1 for s, e in spans if s <= start < e), 2)
        self.assertEqual(len(DS.read_waits()), 6)

    def test_raising_the_limit_frees_a_waiter(self):
        DS.set_limit(1)
        a = DS.slot("a").acquire()
        got = []
        t = threading.Thread(target=lambda: got.append(DS.slot("b").acquire()))
        t.start()
        time.sleep(1)
        self.assertEqual(got, [])
        DS.set_limit(2)
        t.join(10)
        self.assertEqual(got[0].index, 1)
        got[0].release()
        a.release()

    def test_a_killed_holder_frees_its_slot(self):
        DS.set_limit(1)
        p = self.holder("victim", 600)
        wait_for_line(p, "held")
        self.assertEqual(DS.held_slots(), [0])
        subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], check=True, capture_output=True)
        p.wait(10)
        s = DS.slot("after").acquire()
        self.assertLess(s.waited, 5)
        s.release()

    def test_release_kills_what_the_slot_started(self):
        s = DS.slot("kill").acquire()
        child = s.spawn([sys.executable, "-c", "import time; time.sleep(600)"])
        time.sleep(0.5)
        self.assertIsNone(child.poll())
        s.release()
        self.assertIsNotNone(child.poll())

    def test_a_killed_holder_takes_its_children_with_it(self):
        # the holder spawns a grandchild through its slot, then is killed: the job kills the grandchild
        code = HOLDER.replace('time.sleep(float(sys.argv[3]))',
                              'c = s.spawn([sys.executable, "-c", "import time; time.sleep(600)"]); '
                              'print("child %d" % c.pid, flush=True); time.sleep(float(sys.argv[3]))')
        p = subprocess.Popen([sys.executable, "-c", code, str(HERE), "parent", "600"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.addCleanup(stop, p)
        child = int(wait_for_line(p, "child").split()[1])
        subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], check=True, capture_output=True)
        p.wait(10)
        deadline = time.time() + 10
        alive = True
        while alive and time.time() < deadline:
            out = subprocess.run(["tasklist", "/FI", "PID eq %d" % child, "/FO", "CSV", "/NH"],
                                 capture_output=True, text=True, errors="replace").stdout
            alive = '"%d"' % child in out
            time.sleep(0.2)
        self.assertFalse(alive, "grandchild %d outlived its killed holder" % child)

    def test_a_spawned_child_uses_the_parents_slot(self):
        DS.set_limit(1)
        with DS.slot("parent") as s:
            child = s.spawn([sys.executable, "-c", HOLDER, str(HERE), "child", "0"],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            out, _ = child.communicate(timeout=30)
        self.assertEqual(child.returncode, 0, out)
        held = out.split()
        self.assertEqual(held[:2], ["held", "None"])     # no slot of its own, no wait...
        self.assertEqual(held[4], "True")
        self.assertEqual([r["tool"] for r in DS.read_waits()], ["parent"])   # ...and no log row

    def test_a_slot_runs_one_process_at_a_time(self):
        with DS.slot("one") as s:
            first = s.spawn([sys.executable, "-c", "import time; time.sleep(600)"])
            with self.assertRaises(RuntimeError):
                s.spawn([sys.executable, "-c", "pass"])
            first.kill()
            first.wait()
            time.sleep(0.5)                              # the job stops counting it
            second = s.spawn([sys.executable, "-c", "pass"])
            second.wait(30)

    def test_slots_under_the_parents_slot_take_turns(self):
        with mock.patch.dict(os.environ, {DS.HELD_ENV: "1:0"}):
            a = DS.slot("a").acquire()
            got = []
            t = threading.Thread(target=lambda: got.append(DS.slot("b").acquire()))
            t.start()
            time.sleep(1)
            self.assertEqual(got, [])
            a.release()
            t.join(10)
            self.assertTrue(got[0].inherited)
            got[0].release()
        self.assertEqual(DS.read_waits(), [])
        self.assertEqual(DS.held_slots(), [])

    def test_launching_needs_a_held_slot(self):
        s = DS.slot("x")
        with self.assertRaises(RuntimeError):
            s.spawn([sys.executable, "-c", "pass"])


class UnitWaits(TempCache):
    def test_summary_per_worktree_and_tool(self):
        rows = [{"worktree": w, "tool": t, "wait_s": str(x)} for w, t, x in (
            ("A", "wgd", 1.0), ("A", "wgd", 3.0), ("A", "build_fd2", 0.5), ("B", "wgd", 2.0))]
        self.assertEqual(DS.summarize(rows, ["worktree", "tool"]), [
            {"worktree": "A", "tool": "build_fd2", "taken": 1, "total_wait_s": 0.5, "max_wait_s": 0.5},
            {"worktree": "A", "tool": "wgd", "taken": 2, "total_wait_s": 4.0, "max_wait_s": 3.0},
            {"worktree": "B", "tool": "wgd", "taken": 1, "total_wait_s": 2.0, "max_wait_s": 2.0}])
        self.assertEqual(DS.summarize(rows, ["tool"])[1], {"tool": "wgd", "taken": 3,
                                                           "total_wait_s": 6.0, "max_wait_s": 3.0})

    def test_cli_waits_and_since(self):
        DS.slot("one").acquire().release()
        DS.slot("two").acquire().release()
        rows = DS.read_waits()
        self.assertEqual(list(rows[0]), list(DS.WAITS_FIELDS))
        out = subprocess.run([sys.executable, str(HERE / "dosbox_slots.py"), "waits", "--by", "tool"],
                             capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(out[0].split("\t"), ["tool", "taken", "total_wait_s", "max_wait_s"])
        self.assertEqual([l.split("\t")[0] for l in out[1:]], ["one", "two"])
        self.assertEqual(DS.read_waits(since="9999"), [])
        bad = subprocess.run([sys.executable, str(HERE / "dosbox_slots.py"), "waits", "--by", "nope"],
                             capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)


class UnitLaunchSites(unittest.TestCase):
    def test_the_check_sees_each_way_of_naming_the_executable(self):
        py = Path("x.py")
        for text in ('subprocess.Popen(["dosbox-x", "-conf", c])', "DOSBOX = 'dosbox-x'",
                     'shutil.which("dosbox-x")', 'Path(r"C:\\DOSBox-X\\dosbox-x.exe")',
                     'f"{d}\\\\dosbox-x.exe"', 'subprocess.run("DOSBOX-X.EXE -conf a.conf", shell=True)',
                     'os.system("dosbox-x -silent -conf a.conf")', "EXE = 'DOSBox-X'",
                     '"""dosbox-x"""', 'subprocess.run(["taskkill", "/IM", "dosbox-x.exe"])'):
            self.assertTrue(names_dosbox(py, text), text)
        for text in ('print("DOSBox-X closed")', '# runs "dosbox-x"', 'x = dosbox_slots.slot("wgd")',
                     'raise SystemExit("failed to launch dosbox-x: %s" % e)', 'name = "dosbox_fault"',
                     'print("dosbox-x exit=%d" % rc)', 'help="DOSBox-X runs at the same time"'):
            self.assertFalse(names_dosbox(py, text), text)
        self.assertTrue(names_dosbox(Path("a.bat"), "@echo off\ndosbox-x -conf a.conf\n"))
        self.assertFalse(names_dosbox(Path("a.bat"), "rem build inside DOSBox-X\n"))
        for text in ("spawn('dosbox-x', args)", 'exec("dosbox-x -conf a.conf")', "exec(`dosbox-x -c ${x}`)",
                     'const E = "C:/DOSBox-X/dosbox-x.exe"', "spawn('C:/DOSBox-X/dosbox-x')"):
            self.assertTrue(names_dosbox(Path("a.js"), text), text)
        for text in ("const P = `builds that need DOSBox-X, Watcom or Ghidra`", "log('DOSBox-X exited')",
                     "// spawn('dosbox-x')"):
            self.assertFalse(names_dosbox(Path("a.js"), text), text)
        self.assertTrue(names_dosbox(Path("a.ps1"), "& 'C:\\DOSBox-X\\dosbox-x.exe' -silent\n"))

    def test_every_direct_launch_is_exempt_and_every_exemption_is_used(self):
        rows = read_exempt()
        self.assertTrue(all(r["reason"].strip() for r in rows))
        exempt = [r["path"] for r in rows]
        self.assertEqual(len(exempt), len(set(exempt)))
        self.assertEqual(direct_launchers(), set(exempt))

    def test_only_the_module_uses_its_internals(self):
        own = {"tools/dosbox_slots/dosbox_slots.py", "tools/dosbox_slots/test_dosbox_slots.py"}
        users = {p for p in repo_scripts() if p not in own
                 and SLOT_INTERNALS.search((REPO / p).read_text(encoding="utf-8", errors="replace"))}
        self.assertEqual(users, set())

    def test_the_scoped_launchers_take_a_slot(self):
        for path, tool in SLOT_USERS.items():
            text = (REPO / path).read_text(encoding="utf-8")
            self.assertIn('dosbox_slots.slot("%s")' % tool, text, path)
            self.assertRegex(text, r"slot\.(popen|spawn)\(", path)


# ---------------------------------------------------------------- DOSBox-X

class DosboxCase(TempCache):
    def setUp(self):
        super().setUp()
        others = dosbox_pids()
        if others:
            self.fail("these tests count every dosbox-x.exe; other ones are running: %s" % others)

    def sample_until_done(self, procs: list[subprocess.Popen], timeout: float) -> list[int]:
        counts = []
        deadline = time.time() + timeout
        while any(p.poll() is None for p in procs):
            if time.time() > deadline:
                self.fail("runs did not finish within %ds" % timeout)
            counts.append(len(dosbox_pids()))
        return counts


class DosboxCap(DosboxCase):
    def test_probes_never_run_more_dosbox_than_the_limit(self):
        DS.set_limit(2)
        cmd = [sys.executable, str(HERE / "dosbox_slots.py"), "probe", "--seconds", "6"]
        procs = [subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                 for _ in range(5)]
        counts = self.sample_until_done(procs, 180)
        self.assertEqual(max(counts), 2, counts)
        self.assertEqual([p.returncode for p in procs], [0] * 5)
        waits = sorted(float(r["wait_s"]) for r in DS.read_waits())
        self.assertEqual(len(waits), 5)
        self.assertGreaterEqual(waits[-1], 2 * 6 - 1)    # the fifth waited out two rounds
        self.assertEqual(dosbox_pids(), [])

    def test_killing_the_holder_kills_its_dosbox_and_frees_the_slot(self):
        DS.set_limit(1)
        p = subprocess.Popen([sys.executable, str(HERE / "dosbox_slots.py"), "probe", "--seconds", "600"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.addCleanup(stop, p)
        line = wait_for_line(p, "slot ")
        box = int(line.rsplit(" ", 1)[1])
        time.sleep(1)
        self.assertEqual(dosbox_pids(), [box])
        subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], check=True, capture_output=True)
        p.wait(10)
        deadline = time.time() + 10
        while dosbox_pids() and time.time() < deadline:
            time.sleep(0.2)
        self.assertEqual(dosbox_pids(), [])
        self.assertEqual(DS.held_slots(), [])
        s = DS.slot("after").acquire()
        self.assertLess(s.waited, 5)
        s.release()


class Launchers(DosboxCase):
    """Each launcher waits in the queue longer than its own timeout and still finishes: the timeout
    starts once the slot is held. Hold time and timeouts come from measured run lengths (build
    about 60 s, golden boot about 5 s, the short original run about 8 s) with room to spare."""

    def wait_then_run(self, tool: str, timeout: int, cmd: list[str]) -> subprocess.CompletedProcess:
        DS.set_limit(1)
        hold = timeout + 20
        h = self.holder("blocker", hold)
        wait_for_line(h, "held")
        r = subprocess.run([sys.executable, *cmd], cwd=REPO, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, errors="replace")
        rows = [w for w in DS.read_waits() if w["tool"] == tool]
        self.assertEqual(len(rows), 1, (tool, DS.read_waits(), r.stdout[-3000:]))
        self.assertGreater(float(rows[0]["wait_s"]), timeout, rows)
        h.wait(30)                                       # released the slot, so it is ending
        return r

    def test_build_fd2(self):
        out = self.tmp / "build"
        r = self.wait_then_run("build_fd2", 150, [
            "tools/fd2_build/build_fd2.py", "--src", "src", "--libs", "libs", "--out", str(out),
            "--no-gate", "--timeout", "150"])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        self.assertTrue((out / "out" / "FD2.EXE").is_file())

    def test_build_replay_then_golden_run(self):
        r = self.wait_then_run("build_replay", 150, ["tools/fd2_play/build_replay.py",
                                                     "--timeout", "150"])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        r = self.wait_then_run("run_play", 60, ["tools/fd2_play/run_play.py", "--scenario", "boot",
                                                "--out", "slots_test", "--timeout", "60"])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        res = json.loads((REPO / "workspace/fd2_play/run/slots_test/run.json").read_text(encoding="utf-8"))
        self.assertEqual(res["failure_mode"], "completed")

    def test_build_test(self):
        r = self.wait_then_run("build_test", 240, ["tools/code_emit/build_test.py", "--only",
                                                   "btlrng", "--timeout", "240"])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        res = json.loads((REPO / "workspace/emit_drive/last_build.json").read_text(encoding="utf-8"))
        self.assertEqual(res["failure_mode"], "completed")
        self.assertTrue(res["build_ok"])

    def test_whole_game_run(self):
        sched = self.tmp / "sched.txt"
        sched.write_text("gap=18 rest=18 esc esc\n", encoding="utf-8")
        r = self.wait_then_run("wgd", 60, [
            "tools/fd2_diff/run_original.py", "--sav", str(REPO / "tests/saves/battle/ch01.sav"),
            "--out", "slots_test", "--sched", str(sched), "--timeout", "60"])
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        self.assertEqual(json.loads(r.stdout.strip().splitlines()[-1])["ended"], "done")


class Worktrees(DosboxCase):
    """Two worktrees of the committed HEAD, each with a build and three probes at once: never more
    DOSBox-X than the limit, and the wait log tells the worktrees and tools apart."""

    def test_two_worktrees_share_the_limit(self):
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "tools"],
                               capture_output=True, text=True, check=True).stdout
        if dirty:
            self.fail("this test checks the committed HEAD; commit tools/ first:\n" + dirty)
        wts = [self.tmp / ("wt%d" % i) for i in (1, 2)]
        for wt in wts:
            subprocess.run(["git", "-C", str(REPO), "worktree", "add", "--detach", str(wt), "HEAD"],
                           check=True, capture_output=True)
            self.addCleanup(subprocess.run, ["git", "-C", str(REPO), "worktree", "remove", "--force",
                                             str(wt)], capture_output=True)
        procs = []
        for wt in wts:
            procs.append(subprocess.Popen(
                [sys.executable, "tools/fd2_build/build_fd2.py", "--src", "src", "--libs", "libs",
                 "--out", str(wt / "workspace" / "slots_build"), "--no-gate"], cwd=wt,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            for _ in range(3):
                procs.append(subprocess.Popen(
                    [sys.executable, "tools/dosbox_slots/dosbox_slots.py", "probe", "--seconds", "10"],
                    cwd=wt, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        counts = self.sample_until_done(procs, 900)
        self.assertEqual([p.returncode for p in procs], [0] * len(procs))
        self.assertEqual(max(counts), DS.DEFAULT_LIMIT, counts)
        for wt in wts:
            self.assertTrue((wt / "workspace" / "slots_build" / "out" / "FD2.EXE").is_file())
        groups = DS.summarize(DS.read_waits(), ["worktree", "tool"])
        self.assertEqual(sorted((Path(g["worktree"]).resolve(), g["tool"], g["taken"]) for g in groups),
                         sorted([(wt.resolve(), t, n) for wt in wts for t, n in
                                 (("build_fd2", 1), ("probe", 3))]))


if __name__ == "__main__":
    unittest.main(verbosity=2)

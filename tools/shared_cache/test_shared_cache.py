#!/usr/bin/env python3
"""test_shared_cache.py -- tests of shared_cache.py.

Unit tests use a temporary cache directory and temporary git repositories. The integration tests
(class Worktree) check the committed HEAD in a temporary git worktree of this repository, so they
need src/, libs/, tools/ and tests/ without uncommitted changes and a running Ghidra with FD2.LE
open (the assembly gate of the builds); they build with Watcom in DOSBox-X and run one whole-game
differential case, build_test.py and one golden scenario both in the worktree and in the main
working directory, and compare the results.

Usage: python tools/shared_cache/test_shared_cache.py            # everything
       python tools/shared_cache/test_shared_cache.py -k Unit    # no DOSBox-X
"""
from __future__ import annotations

import ast
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import tokenize
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shared_cache as SC  # noqa: E402

REPO = SC.REPO
WGD_CASE = "ch01_end_turn"
GOLDEN_SCENARIO = "boot"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def rmtree(d: Path) -> None:
    """Removes d, including the read-only object files of a git repository (Windows)."""
    def onexc(func, path, _exc):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(d, onexc=onexc)


def clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("FD2_CACHE", "FD2_GAME_DIR")}
    env.update(extra)
    return env


class TempCache(unittest.TestCase):
    """Every test gets its own cache directory through FD2_CACHE."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fd2-sc-test-")).resolve()
        self.cache = self.tmp / "cache"
        patcher = mock.patch.dict(os.environ, {"FD2_CACHE": str(self.cache)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(rmtree, self.tmp)


class UnitLocation(TempCache):
    def test_env_sets_the_root(self):
        self.assertEqual(SC.cache_root(), self.cache)

    def test_relative_env_becomes_absolute(self):
        with mock.patch.dict(os.environ, {"FD2_CACHE": "some/relative"}):
            self.assertTrue(SC.cache_root().is_absolute())
            self.assertEqual(SC.cache_root(), Path.cwd() / "some" / "relative")

    def test_default_is_beside_the_repo_folder_in_documents(self):
        env = clean_env()
        with mock.patch.dict(os.environ, env, clear=True):
            root = SC.cache_root()
        self.assertEqual(root, Path(os.environ["USERPROFILE"]) / "Documents" / "fd2-anatomy-cache")
        self.assertTrue(root.is_absolute())
        self.assertNotIn("%", str(root))

    def test_nothing_is_created_by_asking(self):
        SC.cache_root()
        self.assertIsNone(SC.lookup("ns", "key", {"a": b"1"}))
        self.assertFalse(self.cache.exists())


class UnitEntries(TempCache):
    def setUp(self):
        super().setUp()
        self.file = self.tmp / "input.bin"
        self.file.write_bytes(b"file contents")
        self.inputs = {"bytes": b"\x00\x01", "text": "tool version 3", "file": self.file}

    @staticmethod
    def fill(dest: Path):
        (dest / "a.bin").write_bytes(b"A" * 1000)
        (dest / "sub").mkdir()
        (dest / "sub" / "b.json").write_text('{"x": 1}', encoding="utf-8")

    def test_store_then_lookup(self):
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        entry = SC.store("ns", "key", self.inputs, self.fill)
        self.assertEqual(SC.lookup("ns", "key", self.inputs), entry)
        self.assertEqual((entry / "a.bin").read_bytes(), b"A" * 1000)
        self.assertEqual((entry / "sub" / "b.json").read_text(encoding="utf-8"), '{"x": 1}')
        self.assertTrue(str(entry).startswith(str(self.cache)))

    def test_every_input_invalidates(self):
        SC.store("ns", "key", self.inputs, self.fill)
        for name in self.inputs:                      # change each value in turn
            changed = dict(self.inputs)
            changed[name] = b"something else"
            self.assertIsNone(SC.lookup("ns", "key", changed), name)
        for name in self.inputs:                      # leave each one out in turn
            fewer = {k: v for k, v in self.inputs.items() if k != name}
            self.assertIsNone(SC.lookup("ns", "key", fewer), name)
        self.assertIsNone(SC.lookup("ns", "key", {**self.inputs, "extra": b""}))
        self.assertIsNotNone(SC.lookup("ns", "key", self.inputs))

    def test_discard_deletes_every_fingerprint_of_a_key(self):
        other = {**self.inputs, "text": "tool version 4"}
        SC.store("ns", "key", self.inputs, self.fill)
        SC.store("ns", "key", other, self.fill)
        kept = SC.store("ns", "other", self.inputs, self.fill)
        self.assertTrue(SC.discard("ns", "key"))
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        self.assertIsNone(SC.lookup("ns", "key", other))
        self.assertEqual(SC.lookup("ns", "other", self.inputs), kept)
        self.assertEqual(sorted(p.name for p in (self.cache / "ns").iterdir()), ["other"])
        self.assertTrue(SC.discard("ns", "key"))            # nothing there is fine
        with self.assertRaises(ValueError):
            SC.discard("ns", "../x")

    def test_a_changed_input_file_invalidates(self):
        SC.store("ns", "key", self.inputs, self.fill)
        self.file.write_bytes(b"file contents!")
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        self.file.write_bytes(b"file contents")
        self.assertIsNotNone(SC.lookup("ns", "key", self.inputs))

    def test_other_key_and_namespace_do_not_match(self):
        SC.store("ns", "key", self.inputs, self.fill)
        self.assertIsNone(SC.lookup("ns", "other", self.inputs))
        self.assertIsNone(SC.lookup("other", "key", self.inputs))

    def test_two_fingerprints_of_one_key_coexist(self):
        first = SC.store("ns", "key", self.inputs, self.fill)
        newer = {**self.inputs, "text": "tool version 4"}
        second = SC.store("ns", "key", newer, lambda d: (d / "a.bin").write_bytes(b"new"))
        self.assertNotEqual(first, second)
        self.assertEqual(SC.lookup("ns", "key", self.inputs), first)
        self.assertEqual(SC.lookup("ns", "key", newer), second)

    @staticmethod
    def age(entry: Path, seconds: float):
        t = (entry / SC.ENTRY_FILE).stat().st_mtime - seconds
        os.utime(entry / SC.ENTRY_FILE, (t, t))

    def test_prune_unused_deletes_only_results_not_looked_up_lately(self):
        newer = {**self.inputs, "text": "tool version 4"}
        old = SC.store("ns", "key", self.inputs, self.fill)
        current = SC.store("ns", "key", newer, self.fill)
        lonely = SC.store("ns", "gone", self.inputs, self.fill)
        build = SC.store(SC.MAINLINE_NS, "c" * 40, {"commit": "c" * 40}, self.fill)
        for entry in (old, current, lonely, build):
            self.age(entry, SC.UNUSED_SECONDS + 60)
        self.assertEqual(SC.lookup("ns", "key", newer), current)     # a use: no longer old
        removed = SC.prune_unused()
        self.assertEqual(sorted(removed), sorted([old, lonely]))
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        self.assertEqual(SC.lookup("ns", "key", newer), current)
        self.assertFalse(lonely.parent.exists())                     # the emptied key is gone
        self.assertTrue(build.is_dir())                              # mainline has its own rule
        self.assertEqual(SC.prune_unused(), [])

    def test_prune_unused_leaves_directories_of_other_uses(self):
        """The cache root also holds the queues' own directories (ghidra_slot/, dosbox_slots/,
        rewrite_run/): an empty one of theirs is not an emptied key."""
        queue = self.cache / "ghidra_slot" / "queue"
        queue.mkdir(parents=True)
        self.assertEqual(SC.prune_unused(), [])
        self.assertTrue(queue.is_dir())

    def test_prune_unused_keeps_fresh_results_and_fresh_temporaries(self):
        entry = SC.store("ns", "key", self.inputs, self.fill)
        fresh = entry.parent / (SC.TEMP_PREFIX + "fresh")
        stale = entry.parent / (SC.TEMP_PREFIX + "stale")
        for d in (fresh, stale):
            d.mkdir()
        t = stale.stat().st_mtime - SC.STALE_TEMP_SECONDS - 60
        os.utime(stale, (t, t))
        self.assertEqual(SC.prune_unused(), [stale])
        self.assertTrue(fresh.is_dir())
        self.assertEqual(SC.lookup("ns", "key", self.inputs), entry)

    def test_prune_unused_without_a_cache(self):
        self.assertEqual(SC.prune_unused(), [])

    def test_fingerprint_rejects_unhashable_and_empty(self):
        with self.assertRaises(TypeError):
            SC.fingerprint({"n": 3})
        with self.assertRaises(ValueError):
            SC.fingerprint({})
        with self.assertRaises(OSError):
            SC.fingerprint({"missing": self.tmp / "no such file"})

    def test_bad_names_are_rejected(self):
        for bad in ("", "..", "a/b", "a\\b", ".tmp-x", "-x", "a b"):
            with self.assertRaises(ValueError, msg=bad):
                SC.lookup("ns", bad, self.inputs)
            with self.assertRaises(ValueError, msg=bad):
                SC.store(bad, "key", self.inputs, self.fill)

    def test_failed_fill_leaves_nothing(self):
        def boom(dest: Path):
            (dest / "a.bin").write_bytes(b"partial")
            raise RuntimeError("fill failed")
        with self.assertRaises(RuntimeError):
            SC.store("ns", "key", self.inputs, boom)
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        self.assertEqual(list((self.cache / "ns" / "key").iterdir()), [])

    def test_killed_writer_leaves_no_valid_entry(self):
        code = ("import os, sys; sys.path.insert(0, %r); import shared_cache as SC\n"
                "def fill(d):\n"
                "    (d / 'a.bin').write_bytes(b'A' * 1000)\n"
                "    os._exit(7)\n"
                "SC.store('ns', 'key', {'a': b'1'}, fill)\n" % str(HERE))
        proc = subprocess.run([sys.executable, "-c", code])
        self.assertEqual(proc.returncode, 7)
        left = list((self.cache / "ns" / "key").iterdir())
        self.assertEqual(len(left), 1)
        self.assertTrue(left[0].name.startswith(SC.TEMP_PREFIX))
        self.assertIsNone(SC.lookup("ns", "key", {"a": b"1"}))
        entry = SC.store("ns", "key", {"a": b"1"}, self.fill)      # a later writer is not blocked
        self.assertEqual(SC.lookup("ns", "key", {"a": b"1"}), entry)

    def test_damaged_payload_is_not_valid_and_gets_replaced(self):
        entry = SC.store("ns", "key", self.inputs, self.fill)
        (entry / "a.bin").write_bytes(b"A" * 999)
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        again = SC.store("ns", "key", self.inputs, self.fill)
        self.assertEqual(again, entry)
        self.assertEqual(SC.lookup("ns", "key", self.inputs), entry)
        self.assertEqual((entry / "a.bin").read_bytes(), b"A" * 1000)
        self.assertEqual([p.name for p in entry.parent.iterdir()], [entry.name])

    def test_missing_or_extra_payload_file_is_not_valid(self):
        entry = SC.store("ns", "key", self.inputs, self.fill)
        (entry / "extra.bin").write_bytes(b"")
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))
        (entry / "extra.bin").unlink()
        self.assertIsNotNone(SC.lookup("ns", "key", self.inputs))
        (entry / "sub" / "b.json").unlink()
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))

    def test_entry_file_without_payload_dir_rename_is_not_valid(self):
        entry = SC.store("ns", "key", self.inputs, self.fill)
        (entry / SC.ENTRY_FILE).write_text("{not json", encoding="utf-8")
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))

    def test_payload_may_not_write_the_entry_file(self):
        with self.assertRaises(ValueError):
            SC.store("ns", "key", self.inputs, lambda d: (d / SC.ENTRY_FILE).write_text("{}"))
        self.assertIsNone(SC.lookup("ns", "key", self.inputs))

    def test_many_processes_reading_and_writing_one_entry(self):
        worker = (
            "import sys, time; sys.path.insert(0, %r); import shared_cache as SC\n"
            "inputs = {'a': b'1', 'tool': 'v1'}\n"
            "def fill(d):\n"
            "    for i in range(4):\n"
            "        (d / ('part%%d.bin' %% i)).write_bytes(bytes([65 + i]) * 300000)\n"
            "while time.time() < float(sys.argv[1]):\n"
            "    time.sleep(0.001)\n"
            "for _ in range(25):\n"
            "    e = SC.lookup('ns', 'key', inputs) or SC.store('ns', 'key', inputs, fill)\n"
            "    for i in range(4):\n"
            "        assert (e / ('part%%d.bin' %% i)).read_bytes() == bytes([65 + i]) * 300000\n"
            "    assert SC.lookup('ns', 'key', inputs) == e\n" % str(HERE))
        import time
        start = "%f" % (time.time() + 3)             # all workers begin at the same moment
        procs = [subprocess.Popen([sys.executable, "-c", worker, start],
                                  stderr=subprocess.PIPE) for _ in range(8)]
        errs = [p.communicate()[1].decode("utf-8", "replace") for p in procs]
        results = [(p.returncode, err) for p, err in zip(procs, errs)]
        for rc, err in results:
            self.assertEqual(rc, 0, err)
        left = [p.name for p in (self.cache / "ns" / "key").iterdir()]
        self.assertEqual(len(left), 1, left)          # one entry, no temporary directory left
        self.assertIsNotNone(SC.lookup("ns", "key", {"a": b"1", "tool": "v1"}))


class GitRepo(TempCache):
    """A small repository: main has commits A, B, C; a linked worktree sits on a branch from A."""

    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-b", "main")
        git(self.repo, "config", "user.email", "test@example.invalid")
        git(self.repo, "config", "user.name", "test")
        self.commits = {}
        for name in "ABC":
            (self.repo / "f.txt").write_text(name, encoding="utf-8")
            git(self.repo, "add", "f.txt")
            git(self.repo, "commit", "-m", name)
            self.commits[name] = git(self.repo, "rev-parse", "HEAD")
        self.linked = self.tmp / "linked"
        git(self.repo, "worktree", "add", "-b", "work", str(self.linked), self.commits["A"])
        git(self.linked, "config", "user.email", "test@example.invalid")
        git(self.linked, "config", "user.name", "test")
        (self.linked / "g.txt").write_text("work", encoding="utf-8")
        git(self.linked, "add", "g.txt")
        git(self.linked, "commit", "-m", "work on A")
        self.addCleanup(SC.main_worktree.cache_clear)
        SC.main_worktree.cache_clear()


class UnitGameDir(GitRepo):
    def test_main_and_linked_worktree_give_the_main_folder(self):
        want = self.repo / "fd2_game_files"
        with mock.patch.dict(os.environ, clean_env(FD2_CACHE=str(self.cache)), clear=True):
            self.assertEqual(SC.game_dir(self.repo).resolve(), want)
            self.assertEqual(SC.game_dir(self.linked).resolve(), want)
            self.assertEqual(SC.main_worktree(self.linked).resolve(), self.repo)

    def test_env_overrides(self):
        with mock.patch.dict(os.environ, {"FD2_GAME_DIR": str(self.tmp / "elsewhere")}):
            self.assertEqual(SC.game_dir(self.linked), self.tmp / "elsewhere")

    def test_repo_file(self):
        """A spec's file under the game-files folder is the main folder's, also from a linked
        worktree (which has none); any other file is the checkout's own."""
        with mock.patch.dict(os.environ, clean_env(FD2_CACHE=str(self.cache)), clear=True):
            for repo in (self.repo, self.linked):
                self.assertEqual(SC.repo_file("fd2_game_files/FD2.SAV", repo).resolve(),
                                 self.repo / "fd2_game_files" / "FD2.SAV")
                self.assertEqual(SC.repo_file("tests/saves/battle/ch01.sav", repo),
                                 repo / "tests/saves/battle/ch01.sav")
                # only the first component counts
                self.assertEqual(SC.repo_file("tests/fd2_game_files/x", repo),
                                 repo / "tests/fd2_game_files/x")
        with mock.patch.dict(os.environ, {"FD2_GAME_DIR": str(self.tmp / "elsewhere")}):
            self.assertEqual(SC.repo_file("fd2_game_files/ANI.DAT", self.linked),
                             self.tmp / "elsewhere" / "ANI.DAT")

    def test_outside_a_repository_is_an_error(self):
        outside = self.tmp / "plain"
        outside.mkdir()
        with mock.patch.dict(os.environ, clean_env(GIT_CEILING_DIRECTORIES=str(self.tmp)),
                             clear=True):
            with self.assertRaises(RuntimeError):
                SC.game_dir(outside)

    def test_this_repository(self):
        with mock.patch.dict(os.environ, clean_env(), clear=True):
            found = SC.game_dir()
        self.assertEqual(found.name, "fd2_game_files")
        self.assertTrue((found / "FD2.EXE").is_file())
        self.assertTrue((found / "FDFIELD.DAT").is_file())


class UnitPrune(GitRepo):
    def fake_build(self, sha: str) -> Path:
        def fill(dest: Path):
            for name in SC.MAINLINE_FILES:
                (dest / name).write_bytes(sha.encode())
        return SC.store(SC.MAINLINE_NS, sha, {"commit": sha}, fill)

    def test_kept_commits(self):
        self.assertEqual(SC.kept_commits(self.repo), {self.commits["A"], self.commits["C"]})

    def test_prune_keeps_head_and_worktree_bases(self):
        unknown = "d" * 40
        for sha in (*self.commits.values(), unknown):
            self.fake_build(sha)
        removed = SC.prune_mainline(self.repo)
        base = self.cache / SC.MAINLINE_NS
        self.assertEqual(sorted(p.name for p in removed), sorted([self.commits["B"], unknown]))
        self.assertEqual(sorted(p.name for p in base.iterdir()),
                         sorted([self.commits["A"], self.commits["C"]]))
        for name in "AC":
            sha = self.commits[name]
            self.assertIsNotNone(SC.lookup(SC.MAINLINE_NS, sha, {"commit": sha}))

    def test_prune_after_the_worktree_is_gone(self):
        for sha in self.commits.values():
            self.fake_build(sha)
        git(self.repo, "worktree", "remove", "--force", str(self.linked))
        SC.prune_mainline(self.repo)
        self.assertEqual([p.name for p in (self.cache / SC.MAINLINE_NS).iterdir()],
                         [self.commits["C"]])

    def test_prune_removes_only_old_temporary_directories(self):
        entry = self.fake_build(self.commits["C"])
        fresh = entry.parent / (SC.TEMP_PREFIX + "fresh")
        old = entry.parent / (SC.TEMP_PREFIX + "old")
        for d in (fresh, old):
            d.mkdir()
        long_ago = old.stat().st_mtime - SC.STALE_TEMP_SECONDS - 60
        os.utime(old, (long_ago, long_ago))
        SC.prune_mainline(self.repo)
        self.assertTrue(fresh.is_dir())
        self.assertFalse(old.exists())
        self.assertTrue(entry.is_dir())

    def test_prune_leaves_a_commit_that_is_being_built(self):
        sha = self.commits["B"]
        self.fake_build(sha)
        writing = self.cache / SC.MAINLINE_NS / sha / (SC.TEMP_PREFIX + "now")
        writing.mkdir()
        self.assertEqual(SC.prune_mainline(self.repo), [])
        self.assertTrue(writing.is_dir())
        writing.rmdir()
        self.assertEqual([p.name for p in SC.prune_mainline(self.repo)], [sha])

    def test_worktree_with_unrelated_history_keeps_nothing_extra(self):
        orphan = self.tmp / "orphan"
        git(self.repo, "worktree", "add", "--detach", str(orphan), self.commits["B"])
        git(orphan, "checkout", "--orphan", "alone")
        git(orphan, "-c", "user.email=test@example.invalid", "-c", "user.name=test",
            "commit", "-m", "alone")
        self.assertEqual(SC.kept_commits(self.repo), {self.commits["A"], self.commits["C"]})

    def test_worktree_path_with_spaces_and_non_ascii(self):
        odd = self.tmp / "\u5de5\u4f5c \u76ee\u9304"
        git(self.repo, "worktree", "add", "--detach", str(odd), self.commits["B"])
        self.assertIn(odd, [w["path"].resolve() for w in SC.worktrees(self.repo)])
        self.assertIn(self.commits["B"], SC.kept_commits(self.repo))

    def test_prune_without_a_cache(self):
        self.assertEqual(SC.prune_mainline(self.repo), [])

    def test_mainline_build_uses_the_cache_and_builds_only_when_missing(self):
        sha = self.commits["B"]
        built = []

        def fake(commit, repo, dest, timeout):
            built.append(commit)
            for name in SC.MAINLINE_FILES:
                (dest / name).write_bytes(b"x")
        with mock.patch.object(SC, "_build_commit", fake):
            first = SC.mainline_build(sha, self.repo)
            second = SC.mainline_build(sha[:12], self.repo)
        self.assertEqual(first, second)
        self.assertEqual(built, [sha])
        self.assertEqual(first.parent.name, sha)

    def test_a_commit_older_than_the_build_contract_is_refused(self):
        # the small repository has no tools/fd2_build/ at all
        with self.assertRaises(RuntimeError):
            SC.mainline_build(self.commits["A"], self.repo)
        self.assertIsNone(SC.lookup(SC.MAINLINE_NS, self.commits["A"],
                                    {"commit": self.commits["A"]}))


class UnitNoDirectGameFolder(unittest.TestCase):
    @staticmethod
    def path_uses(source: str) -> list[int]:
        """Lines where a string naming the game folder is an operand of `/` or `+`, or an
        argument of a call (Path, os.path.join, open ...): the ways a path gets built."""
        hits = set()

        def names_folder(node) -> bool:
            if isinstance(node, ast.JoinedStr):
                return any(names_folder(v) for v in node.values)
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                return False
            parts = node.value.replace(chr(92), "/").strip("/").split("/")
            return parts[0] == SC.GAME_FILES_NAME

        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.Add)):
                operands = [node.left, node.right]
            elif isinstance(node, ast.Call):
                operands = [*node.args, *(k.value for k in node.keywords)]
            else:
                continue
            hits.update(o.lineno for o in operands if names_folder(o))
        return sorted(hits)

    def test_the_check_sees_every_way_of_building_the_path(self):
        for bad in ('p = REPO / "fd2_game_files" / "FD2.LE"',
                    'p = REPO / "fd2_game_files/FD2.LE"',
                    'p = os.path.join(ROOT, "fd2_game_files")',
                    'p = os.path.join(ROOT, r"fd2_game_files' + chr(92) + 'FD2.LE")',
                    'p = ROOT + "/fd2_game_files/" + name',
                    'p = Path("fd2_game_files")',
                    'p = open(f"fd2_game_files/{name}")',
                    'p = Path(root, "fd2_game_files", name)'):
            self.assertEqual(self.path_uses(bad), [1], bad)
        for fine in ('"""reads fd2_game_files/FD2.LE"""',
                     'raise SystemExit("ERROR: neither fd2_game_files/FD2.LE nor x found.")',
                     'result = {"source": "fd2_game_files/FDTXT.DAT entry 0"}',
                     'p = shared_cache.game_dir() / "FD2.LE"  # fd2_game_files'):
            self.assertEqual(self.path_uses(fine), [], fine)

    def test_python_scripts_name_the_game_folder_only_through_shared_cache(self):
        """No .py under tools/ or tests/ builds a path from the folder name itself."""
        offenders = []
        for top in ("tools", "tests"):
            for path in sorted((REPO / top).rglob("*.py")):
                if path.parent == HERE:           # the module, and this test's expected paths
                    continue
                with tokenize.open(path) as f:
                    source = f.read()
                if SC.GAME_FILES_NAME in source:
                    offenders += ["%s:%d" % (path.relative_to(REPO), n)
                                  for n in self.path_uses(source)]
        self.assertEqual(offenders, [])

    def test_other_tool_files_do_not_mention_the_game_folder(self):
        """Batch files, DOSBox-X configurations and Ghidra scripts under tools/ and tests/."""
        offenders = []
        for top in ("tools", "tests"):
            for path in sorted((REPO / top).rglob("*")):
                if path.suffix.lower() in (".bat", ".conf", ".java", ".cmd", ".ps1", ".sh") \
                        and SC.GAME_FILES_NAME.encode() in path.read_bytes():
                    offenders.append(str(path.relative_to(REPO)))
        self.assertEqual(offenders, [])

class Worktree(unittest.TestCase):
    """The committed HEAD, in a temporary linked worktree of this repository."""

    @classmethod
    def setUpClass(cls):
        dirty = git(REPO, "status", "--porcelain", "--", "src", "libs", "tools", "tests")
        if dirty:
            raise RuntimeError("the worktree tests check the committed HEAD; commit first:\n" + dirty)
        cls.tmp = Path(tempfile.mkdtemp(prefix="fd2-sc-wt-")).resolve()
        cls.wt = cls.tmp / "wt"
        cls.cache = cls.tmp / "cache"
        git(REPO, "worktree", "add", "--detach", str(cls.wt), "HEAD")
        cls.env = clean_env(FD2_CACHE=str(cls.cache))

    @classmethod
    def tearDownClass(cls):
        subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(cls.wt)])
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_in(self, root: Path, *args: str, ok=(0,)) -> str:
        proc = subprocess.run([sys.executable, *args], cwd=root, env=self.env, capture_output=True)
        out = proc.stdout.decode("utf-8", "replace") + proc.stderr.decode("utf-8", "replace")
        self.assertIn(proc.returncode, ok, "%s in %s:\n%s" % (" ".join(args), root, out[-6000:]))
        return out

    def test_1_worktree_has_no_game_folder_and_finds_the_main_one(self):
        self.assertFalse((self.wt / "fd2_game_files").exists())
        out = self.run_in(self.wt, "tools/shared_cache/shared_cache.py", "game-dir")
        self.assertEqual(Path(out.strip()).resolve(), (REPO / "fd2_game_files").resolve())

    def test_2_mainline_build_equals_a_build_run_on_the_commit(self):
        self.run_in(self.wt, "tools/fd2_build/build_fd2.py")
        direct = self.wt / "workspace" / "fd2_build" / "exe" / "out"
        with mock.patch.dict(os.environ, {"FD2_CACHE": str(self.cache)}):
            self.assertIsNone(SC.lookup(SC.MAINLINE_NS, git(REPO, "rev-parse", "HEAD"),
                                        {"commit": git(REPO, "rev-parse", "HEAD")}))
            cached = SC.mainline_build("HEAD")
            with mock.patch.object(SC, "_build_commit", side_effect=AssertionError("rebuilt")):
                self.assertEqual(SC.mainline_build("HEAD"), cached)
        self.assertEqual((cached / "FD2.EXE").read_bytes(), (direct / "FD2.EXE").read_bytes())
        a = (cached / "fd2.map").read_text(encoding="latin-1").splitlines()
        b = (direct / "fd2.map").read_text(encoding="latin-1").splitlines()
        self.assertIn("Created on", a[2])             # the only line allowed to differ
        self.assertEqual(a[:2] + a[3:], b[:2] + b[3:])
        self.assertEqual(sorted(p.name for p in cached.iterdir()),
                         sorted([*SC.MAINLINE_FILES, SC.ENTRY_FILE]))

    def test_3_whole_game_differential_case(self):
        rows = []
        for root in (REPO, self.wt):
            self.run_in(root, "tools/wgd/cases.py", "run", WGD_CASE)
            summary = json.loads((root / "workspace" / "wgd" / "cases_summary.json").read_text(
                encoding="utf-8"))
            self.assertEqual([r["case"] for r in summary], [WGD_CASE])
            rows.append(summary[0])
        self.assertTrue(rows[1]["rebuild"]["agree"])
        self.assertGreater(rows[1]["rebuild"]["judged"], 0)
        # the class's cache starts empty: the first run produces the original's result, the
        # worktree's run takes it from the cache; everything else is the same
        self.assertEqual([r.pop("original") for r in rows], ["produced", "cached"])
        self.assertEqual(rows[0], rows[1])

    def test_4_build_test(self):
        results = []
        for root in (REPO, self.wt):
            self.run_in(root, "tools/code_emit/build_test.py")
            res = json.loads((root / "workspace" / "emit_drive" / "last_build.json").read_text(
                encoding="utf-8"))
            results.append({k: res[k] for k in ("gate_pass", "build_ok", "failure_mode",
                                                "missing_game_files", "error_count",
                                                "warnings", "tests_passed", "tests_failed")})
        self.assertEqual(results[1]["missing_game_files"], [])
        self.assertTrue(results[1]["build_ok"])
        self.assertEqual(results[1]["failure_mode"], "completed")
        self.assertEqual(results[1]["tests_failed"], 0)
        self.assertGreater(results[1]["tests_passed"], 0)
        self.assertEqual(results[0], results[1])

    def test_5_golden_scenario(self):
        outs = []
        for root in (REPO, self.wt):
            out = self.run_in(root, "tools/fd2_play/run_all.py", "--build", GOLDEN_SCENARIO)
            outs.append([line.replace(str(root), "<root>") for line in out.splitlines()
                         if GOLDEN_SCENARIO in line and ("PASS" in line or "FAIL" in line)])
        self.assertTrue(outs[1], "no verdict line for %s" % GOLDEN_SCENARIO)
        self.assertTrue(all("PASS" in line for line in outs[1]), outs[1])
        self.assertEqual(outs[0], outs[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""shared_cache.py -- the cache outside the repo that every git worktree shares, and the one place
that says where the real game files are.

Location  : %USERPROFILE%\\Documents\\fd2-anatomy-cache, or the value of FD2_CACHE. Always returned
            as an absolute path.
Entries   : <root>/<namespace>/<key>/<fingerprint id>/ holds the payload files and entry.json.
            The fingerprint is the sha256 of every input the caller names; an entry is found only
            under the fingerprint of the inputs given at lookup, so a changed or missing input
            means "not there" and the caller produces the result again. Nothing here assumes the
            cache already exists.
Writing   : the payload is written to a temporary sibling directory and renamed into place after
            entry.json is complete. A killed writer leaves only a temporary directory, which
            is never read. An entry is never modified after the rename, so readers and writers in
            several worktrees do not disturb each other; of two writers of the same entry the
            first rename wins and the other discards its copy.
Mainline  : mainline_build(commit) returns FD2.EXE and fd2.map of that commit, building them from
            the commit's own src/, libs/ and tools/fd2_build/ when the cache has none.
            prune_mainline() keeps the build of the mainline head and of every commit a worktree
            is based on, and deletes the others.
Unused    : a successful lookup records the time of use. prune_unused() deletes, in every other
            namespace, the results nothing has looked up for 30 days: what an input or tool
            change left behind under an old fingerprint.
Game files: game_dir() is fd2_game_files/ of the main working directory (the folder is not under
            version control, so a linked worktree has none), or the value of FD2_GAME_DIR.

Usage: python tools/shared_cache/shared_cache.py where
       python tools/shared_cache/shared_cache.py game-dir
       python tools/shared_cache/shared_cache.py mainline-build [COMMIT]
       python tools/shared_cache/shared_cache.py prune [--mainline main]
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid
from pathlib import Path
from typing import Callable, Mapping, Union

REPO = Path(__file__).resolve().parents[2]
DEFAULT_NAME = "fd2-anatomy-cache"
GAME_FILES_NAME = "fd2_game_files"
ENTRY_FILE = "entry.json"
TEMP_PREFIX = ".tmp-"
TRASH_PREFIX = ".trash-"
STALE_TEMP_SECONDS = 24 * 3600
UNUSED_SECONDS = 30 * 24 * 3600
MAINLINE_NS = "mainline"
MAINLINE_FILES = ("FD2.EXE", "fd2.map")
# what a commit's build reads; build_fd2.py holds the compiler flags, so it comes from the commit too
BUILD_INPUT_PATHS = ("src", "libs", "tools/fd2_build")
BUILD_SCRIPT = "tools/fd2_build/build_fd2.py"
NAME_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*\Z")

Input = Union[bytes, str, Path]


# ---------------------------------------------------------------- locations

def cache_root() -> Path:
    env = os.environ.get("FD2_CACHE")
    root = Path(env) if env else Path.home() / "Documents" / DEFAULT_NAME
    return Path(os.path.abspath(root))


def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError("git %s failed in %s: %s"
                           % (" ".join(args), repo, proc.stderr.decode("utf-8", "replace").strip()))
    return proc.stdout.decode("utf-8")


def worktrees(repo: Path = REPO) -> list[dict]:
    """[{path, head}] of every working directory of the repository, the main one first."""
    out, cur = [], None
    for line in _git(repo, "worktree", "list", "--porcelain", "-z").split(chr(0)):
        if line.startswith("worktree "):
            cur = {"path": Path(line[len("worktree "):]), "head": None}
            out.append(cur)
        elif line.startswith("HEAD ") and cur is not None:
            cur["head"] = line[len("HEAD "):]
    if not out:
        raise RuntimeError("git worktree list gave no working directory for %s" % repo)
    return out


@functools.lru_cache(maxsize=None)
def main_worktree(repo: Path = REPO) -> Path:
    return worktrees(repo)[0]["path"]


def game_dir(repo: Path = REPO) -> Path:
    env = os.environ.get("FD2_GAME_DIR")
    if env:
        return Path(os.path.abspath(env))
    return main_worktree(repo) / GAME_FILES_NAME


def repo_file(rel: str, repo: Path = REPO) -> Path:
    """A file a test spec names relative to the repository root: one under the game-files folder
    (`fd2_game_files/...`, not in a linked worktree) is that file of game_dir(); any other is
    the file of this checkout."""
    parts = Path(rel).parts
    if parts and parts[0] == GAME_FILES_NAME:
        return game_dir(repo).joinpath(*parts[1:])
    return repo / rel


# ---------------------------------------------------------------- fingerprints

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest(value: Input) -> str:
    """sha256 of one input: bytes as they are, str as UTF-8, a Path as the file's contents."""
    if isinstance(value, Path):
        return _sha256_file(value)
    if isinstance(value, str):
        value = value.encode("utf-8")
    if isinstance(value, (bytes, bytearray)):
        return hashlib.sha256(bytes(value)).hexdigest()
    raise TypeError("fingerprint input must be bytes, str or Path, not %s" % type(value).__name__)


def fingerprint(inputs: Mapping[str, Input]) -> dict[str, str]:
    """{input name: sha256}; a caller lists every input and tool version its result depends on."""
    if not inputs:
        raise ValueError("a cached result needs at least one fingerprint input")
    return {name: digest(inputs[name]) for name in sorted(inputs)}


def fingerprint_id(fp: Mapping[str, str]) -> str:
    return hashlib.sha256(json.dumps(dict(fp), sort_keys=True).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- entries

def _check_name(kind: str, name: str) -> str:
    if not NAME_RE.match(name):
        raise ValueError("%s %r: only letters, digits, '_', '.', '-', not starting with '.' or '-'"
                         % (kind, name))
    return name


def _key_dir(namespace: str, key: str) -> Path:
    return cache_root() / _check_name("namespace", namespace) / _check_name("key", key)


def _payload_files(entry: Path) -> dict[str, str]:
    return {p.relative_to(entry).as_posix(): _sha256_file(p)
            for p in sorted(entry.rglob("*")) if p.is_file() and p.name != ENTRY_FILE}


def _valid(entry: Path, fp: Mapping[str, str]) -> bool:
    try:
        meta = json.loads((entry / ENTRY_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if meta.get("inputs") != dict(fp) or not isinstance(meta.get("files"), dict):
        return False
    try:
        return _payload_files(entry) == meta["files"]
    except OSError:
        return False


def lookup(namespace: str, key: str, inputs: Mapping[str, Input]) -> Path | None:
    """The directory of the result saved for exactly these inputs, or None."""
    fp = fingerprint(inputs)
    entry = _key_dir(namespace, key) / fingerprint_id(fp)
    if not _valid(entry, fp):
        return None
    try:
        os.utime(entry / ENTRY_FILE)        # time of last use, read by prune_unused
    except OSError:
        pass                                # being deleted or read-only: the result is still good
    return entry


def store(namespace: str, key: str, inputs: Mapping[str, Input],
          fill: Callable[[Path], None]) -> Path:
    """Save a result: fill(directory) writes the payload files. Returns the entry's directory."""
    fp = fingerprint(inputs)
    key_dir = _key_dir(namespace, key)
    final = key_dir / fingerprint_id(fp)
    temp = key_dir / ("%s%d-%s" % (TEMP_PREFIX, os.getpid(), uuid.uuid4().hex))
    os.makedirs(temp)       # with the key directory in one call: prune leaves a key being written
    try:
        fill(temp)
        if (temp / ENTRY_FILE).exists():
            raise ValueError("%s is written by the cache, not by the payload" % ENTRY_FILE)
        meta = {"inputs": fp, "files": _payload_files(temp)}
        (temp / ENTRY_FILE).write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n",
                                       encoding="utf-8")
        _publish(temp, final, fp)
    finally:
        if temp.exists():
            shutil.rmtree(temp, ignore_errors=True)
    return final


def discard(namespace: str, key: str) -> bool:
    """Delete every result saved under a key, whatever its fingerprint (a test emptying the key of
    its own). True when nothing is left; False when another process has a file of it open."""
    key_dir = _key_dir(namespace, key)
    return not key_dir.exists() or _delete_dir(key_dir)


def _publish(temp: Path, final: Path, fp: Mapping[str, str]) -> None:
    try:
        os.rename(temp, final)
        return
    except OSError:
        if not final.exists():
            raise
    if _valid(final, fp):
        return                      # another writer got there first with the same result
    # a damaged entry under this fingerprint (payload altered after it was saved): replace it
    trash = final.with_name(TRASH_PREFIX + uuid.uuid4().hex)
    try:
        os.rename(final, trash)
        os.rename(temp, final)
    except OSError:
        if not _valid(final, fp):   # not: another writer replaced it at the same moment
            raise
    shutil.rmtree(trash, ignore_errors=True)


# ---------------------------------------------------------------- mainline builds

def resolve_commit(commit: str, repo: Path = REPO) -> str:
    return _git(repo, "rev-parse", "--verify", commit + "^{commit}").strip()


def mainline_build(commit: str = "HEAD", repo: Path = REPO, timeout: int = 600) -> Path:
    """Directory holding FD2.EXE and fd2.map of `commit`; built from the commit when not cached."""
    sha = resolve_commit(commit, repo)
    inputs = {"commit": sha}
    found = lookup(MAINLINE_NS, sha, inputs)
    if found:
        return found
    return store(MAINLINE_NS, sha, inputs, lambda dest: _build_commit(sha, repo, dest, timeout))


def export_commit(sha: str, repo: Path, dest: Path) -> None:
    """The build inputs of a commit, as a checkout would write them, under dest."""
    proc = subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", sha,
                           *BUILD_INPUT_PATHS], capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError("git archive %s failed: %s"
                           % (sha, proc.stderr.decode("utf-8", "replace").strip()))
    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tar:
        tar.extractall(dest, filter="data")


def _build_commit(sha: str, repo: Path, dest: Path, timeout: int) -> None:
    with tempfile.TemporaryDirectory(prefix="fd2-mainline-") as work:
        tree = Path(work) / "tree"
        tree.mkdir()
        export_commit(sha, repo, tree)
        script = tree / BUILD_SCRIPT
        if '"--no-gate"' not in script.read_text(encoding="utf-8"):
            raise RuntimeError("commit %s is older than the build script that can build another "
                               "source tree (--src/--libs/--out/--no-gate); it cannot be rebuilt "
                               "for the cache" % sha)
        out = Path(work) / "build"
        # The export has no tools/dosbox_slots/ and a commit older than it would not take a slot,
        # so this process holds the slot the exported script's DOSBox-X runs under; this
        # checkout's dosbox_slots goes on PYTHONPATH for an exported script that imports it.
        # Imported here, not at the top: dosbox_slots imports this module for cache_root().
        slots_dir = str(Path(__file__).resolve().parents[1] / "dosbox_slots")
        if slots_dir not in sys.path:
            sys.path.insert(0, slots_dir)
        import dosbox_slots
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join([slots_dir] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
        with dosbox_slots.slot("mainline_build") as slot:
            proc = slot.spawn([sys.executable, str(script), "--src", str(tree / "src"),
                               "--libs", str(tree / "libs"), "--out", str(out), "--no-gate",
                               "--timeout", str(timeout)], env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
            stdout, _ = proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError("building commit %s failed (exit %d):\n%s" % (
                sha, proc.returncode, stdout.decode("utf-8", "replace")[-4000:]))
        for name in MAINLINE_FILES:
            shutil.copyfile(out / "out" / name, dest / name)


def kept_commits(repo: Path = REPO, mainline: str = "main") -> set[str]:
    """The mainline head, and for every working directory the mainline commit it is based on.
    A working directory whose history shares nothing with the mainline has no such commit."""
    keep = {resolve_commit(mainline, repo)}
    for wt in worktrees(repo):
        if not wt["head"]:
            continue
        proc = subprocess.run(["git", "-C", str(repo), "merge-base", wt["head"], mainline],
                              capture_output=True)
        if proc.returncode == 0:
            keep.add(proc.stdout.decode("ascii").strip())
        elif proc.returncode != 1:          # 1 = no common ancestor
            raise RuntimeError("git merge-base %s %s failed: %s" % (
                wt["head"], mainline, proc.stderr.decode("utf-8", "replace").strip()))
    return keep


def prune_mainline(repo: Path = REPO, mainline: str = "main") -> list[Path]:
    """Delete the mainline builds no working directory needs, and abandoned temporary directories.
    Returns what was deleted. A build another process holds open, and a commit another process
    is building right now (it has a recent temporary directory), are left for the next call."""
    base = cache_root() / MAINLINE_NS
    if not base.is_dir():
        return []
    keep = kept_commits(repo, mainline)
    removed = []
    for key_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        being_written = False
        for temp in key_dir.iterdir():
            if not temp.name.startswith((TEMP_PREFIX, TRASH_PREFIX)):
                continue
            if time.time() - temp.stat().st_mtime > STALE_TEMP_SECONDS:
                shutil.rmtree(temp, ignore_errors=True)
                removed.append(temp)
            else:
                being_written = True
        if key_dir.name in keep or being_written:
            continue
        if _delete_dir(key_dir):
            removed.append(key_dir)
    return removed


def _delete_dir(path: Path) -> bool:
    """All or nothing: the rename fails while another process has a file in it open."""
    trash = path.with_name(TRASH_PREFIX + uuid.uuid4().hex)
    try:
        os.rename(path, trash)
    except OSError:
        return False
    shutil.rmtree(trash, ignore_errors=True)
    return True


def prune_unused(max_age: float = UNUSED_SECONDS) -> list[Path]:
    """In every namespace but the mainline builds, delete the results not looked up (or saved)
    within max_age seconds, abandoned temporary directories, and the keys this leaves empty (the
    queues keep directories of their own under the root: an empty one there is not a key).
    Returns what was deleted."""
    root = cache_root()
    if not root.is_dir():
        return []
    now, removed = time.time(), []
    for ns in sorted(p for p in root.iterdir() if p.is_dir() and p.name != MAINLINE_NS):
        for key_dir in sorted(p for p in ns.iterdir() if p.is_dir()):
            before = len(removed)
            for entry in sorted(p for p in key_dir.iterdir() if p.is_dir()):
                if entry.name.startswith((TEMP_PREFIX, TRASH_PREFIX)):
                    if now - entry.stat().st_mtime > STALE_TEMP_SECONDS:
                        shutil.rmtree(entry, ignore_errors=True)
                        removed.append(entry)
                    continue
                try:
                    used = (entry / ENTRY_FILE).stat().st_mtime
                except OSError:
                    used = entry.stat().st_mtime        # no readable entry file: never valid
                if now - used > max_age and _delete_dir(entry):
                    removed.append(entry)
            if len(removed) == before:
                continue
            try:
                key_dir.rmdir()                         # only when nothing is left in it
            except OSError:
                pass
    return removed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("where", help="print the cache directory")
    sub.add_parser("game-dir", help="print the directory of the real game files")
    b = sub.add_parser("mainline-build", help="print the directory of a commit's FD2.EXE and fd2.map")
    b.add_argument("commit", nargs="?", default="HEAD")
    p = sub.add_parser("prune", help="delete mainline builds no working directory needs and "
                                     "other results unused for 30 days")
    p.add_argument("--mainline", default="main", help="the mainline branch (default: main)")
    args = ap.parse_args()
    if args.cmd == "where":
        print(cache_root())
    elif args.cmd == "game-dir":
        print(game_dir())
    elif args.cmd == "mainline-build":
        print(mainline_build(args.commit))
    else:
        for path in prune_mainline(mainline=args.mainline) + prune_unused():
            print("removed %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

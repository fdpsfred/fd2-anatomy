#!/usr/bin/env python3
"""unit_scope.py -- does a change touch what the unit tests test? Then build_test.py must run.

build_test.py compiles all of src/ and every test file whatever --only says, so a subset saves no
time: the unit tests run whole or not at all. They run when a code_compare result (compare.json,
tools/code_compare/) touches their scope, or when the checkout changed an input of the test build
that the machine code does not show:

- the tested functions: every game function (fd2_*, main) a test suite file names
  (tests/genbuild.py suite_files, comments and string literals left out), and every game function
  those call or take the address of, transitively, in the compare result's newer build;
- the tables: every data symbol a suite file names, and every data segment the tested functions
  refer to (by two writings of code_compare's targets: nearest symbol below and above).

Nothing is listed by hand: the scope is read from the test sources and the build each time.

The change touches the scope when an affected function (code_compare.affected_functions: code
differs, only the newer build has it, refers to a differing data segment) is a tested function,
when a differing, added or removed data segment is a table, or when a suite file names an fd2_ /
data_fd2_ symbol that the newer build does not have (the test no longer matches the build: it
was renamed or removed, so build_test.py must show it).

The test build compiles the test sources against src/include/: tests/testglob.c defines stand-ins
of game functions under the headers' prototypes, and the suites use the headers' types and
constants. A header change can stop them compiling while no tested function's machine code moves
(a prototype's return type, say). So the verdict is also RUN when the checkout differs from its
base (--base, default the merge-base of HEAD and main; committed since, uncommitted or untracked)
in any file under src/include/ or in a test build input under tests/: the suite files,
testglob.c, testmain.c, tests/include/, build.bat, dosbox.conf, test.lnk, genbuild.py.

Usage:
  python tools/code_emit/unit_scope.py scope BUILD            # the scope in a build (dir/commit)
  python tools/code_emit/unit_scope.py check COMPARE.json [--run] [--base COMMIT]
check writes workspace/emit_drive/unit_scope.json and prints RUN or SKIP with the reasons; with
--run it then runs build_test.py when the verdict is RUN. Exit: 0 (SKIP, or RUN and build_test.py
passed or not asked to run), 1 (build_test.py failed), 2 (bad input).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "code_compare"))
sys.path.insert(0, str(REPO / "tests"))
import code_compare as CC  # noqa: E402
import genbuild  # noqa: E402  (which test files are suites)

OUT = REPO / "workspace" / "emit_drive" / "unit_scope.json"
C_NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)
IDENT = re.compile(r"\b[A-Za-z_]\w*\b")
GAME_PREFIXES = ("fd2_", "data_fd2_")


is_game_function = CC.AA.is_game_function     # fd2_* and main


def suite_paths() -> list[Path]:
    return [genbuild.TESTS / s["rel"] for s in genbuild.suite_files()]


def identifiers(text: str) -> set:
    """The identifiers of C source text outside comments and string / character literals."""
    return set(IDENT.findall(C_NOISE.sub(" ", text)))


@dataclass(frozen=True)
class Scope:
    named: frozenset        # game functions the suite files name
    functions: frozenset    # tested functions: named ones and what they reach
    tables: frozenset       # data symbols named by the suites or referred to by tested functions
    unresolved: frozenset   # fd2_ / data_fd2_ names in the suites the build does not have


def scope(B: CC.Build, files=None) -> Scope:
    names = set()
    for p in (suite_paths() if files is None else files):
        names |= identifiers(Path(p).read_text(encoding="utf-8"))
    named = {n for n in names if n in B.functions and is_game_function(n)}
    tables = {n for n in names if n in B.data}
    unresolved = {n for n in names if n.startswith(GAME_PREFIXES)
                  and n not in B.functions and n not in B.data}
    funcs, work = set(named), sorted(named)
    while work:
        toks, _ = B.function_tokens(work.pop())
        for _, refs in toks:
            for _, f in refs:
                if f is None or f[0] != "S":
                    continue
                below, above = f[1], f[2]
                tables.update(n for n, _ in (below, above) if n in B.data)
                if below[1] == 0 and below[0] in B.functions and is_game_function(below[0]) \
                        and below[0] not in funcs:
                    funcs.add(below[0])
                    work.append(below[0])
    return Scope(frozenset(named), frozenset(funcs), frozenset(tables), frozenset(unresolved))


TEST_BUILD_FILES = ("testglob.c", "testmain.c", "build.bat", "dosbox.conf", "test.lnk",
                    "genbuild.py")           # under tests/, besides the suite files and include/
MAINLINE = "main"


def changed_paths(repo: Path = REPO, base: str | None = None) -> list[str]:
    """The paths in which the checkout differs from `base` (default: the merge-base of HEAD and
    the mainline): committed since, uncommitted, or untracked and not ignored."""
    def git(*args):
        proc = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=false"] + list(args),
                              capture_output=True, text=True, encoding="utf-8")
        if proc.returncode != 0:
            raise CC.CompareError("git %s: %s" % (" ".join(args), proc.stderr.strip()))
        return proc.stdout
    if base is None:
        base = git("merge-base", "HEAD", MAINLINE).strip()
    else:
        base = git("rev-parse", "--verify", "--quiet", base + "^{commit}").strip()
    out = set(git("diff", "--name-only", "--no-renames", base, "--").splitlines())
    out |= set(git("ls-files", "--others", "--exclude-standard").splitlines())
    return sorted(x for x in out if x)


def test_build_inputs(paths, suite_rels) -> list[str]:
    """Of repo-relative paths, the inputs of the test build that the machine code of FD2.EXE does
    not show: everything under src/include/, and under tests/ the suite files (their paths
    relative to tests/), tests/include/ and TEST_BUILD_FILES."""
    under_tests = {"tests/" + r for r in suite_rels} | {"tests/" + n for n in TEST_BUILD_FILES}
    return sorted(p for p in set(paths)
                  if p.startswith(("src/include/", "tests/include/")) or p in under_tests)


def newer_build(compare: dict) -> CC.Build:
    """The compare result's newer build; refused when the EXE is no longer the one compared."""
    new = compare["new"]
    B = CC.Build(Path(new["exe"]), Path(new["map"]), new.get("label", ""))
    if hashlib.sha256(B.blob).hexdigest() != new["sha256"]:
        raise CC.CompareError("%s changed since the comparison (sha256)" % new["exe"])
    return B


def check(compare: dict, sc: Scope, sources=()) -> dict:
    """{'run': bool, 'functions': tested functions affected, 'tables': tables that differ,
    'unresolved': suite names the build lacks, 'sources': changed test build inputs}."""
    d = compare["data"]
    changed_data = set(d["different"]) | set(d["only_new"]) | set(d["only_old"])
    hit_f = sorted(sc.functions & CC.affected_functions(compare))
    hit_t = sorted(sc.tables & changed_data)
    unres = sorted(sc.unresolved)
    return {"run": bool(hit_f or hit_t or unres or sources), "functions": hit_f, "tables": hit_t,
            "unresolved": unres, "sources": sorted(sources)}


def verdict_lines(v: dict) -> list[str]:
    L = ["RUN" if v["run"] else "SKIP (the change touches no tested function, table or test build input)"]
    L += ["  tested function affected: %s" % n for n in v["functions"]]
    L += ["  table differs: %s" % n for n in v["tables"]]
    L += ["  named by a test, not in the build: %s" % n for n in v["unresolved"]]
    L += ["  test build input changed: %s" % n for n in v["sources"]]
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scope", help="list the tested functions and tables in a build")
    s.add_argument("build", help="a build directory, base or a commit (code_compare's forms)")
    c = sub.add_parser("check", help="RUN or SKIP for a code_compare compare.json")
    c.add_argument("compare")
    c.add_argument("--run", action="store_true", help="run build_test.py when the verdict is RUN")
    c.add_argument("--base", help="the commit the checkout's sources are compared with "
                                  "(default: the merge-base of HEAD and %s)" % MAINLINE)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "scope":
            sc = scope(CC.resolve_build(a.build))
            for title, xs in (("named by the suites", sc.named), ("tested functions", sc.functions),
                              ("tables", sc.tables), ("not in the build", sc.unresolved)):
                print("%s (%d):" % (title, len(xs)))
                print("\n".join("  " + x for x in sorted(xs)))
            return 0
        compare = json.loads(Path(a.compare).read_text(encoding="utf-8"))
        sources = test_build_inputs(changed_paths(REPO, a.base),
                                    [s["rel"] for s in genbuild.suite_files()])
        v = check(compare, scope(newer_build(compare)), sources)
    except (CC.CompareError, OSError, ValueError, KeyError) as e:
        print("unit_scope: %s" % e, file=sys.stderr)
        return 2
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(v, compare=str(Path(a.compare).resolve())), indent=1) + "\n",
                   encoding="utf-8")
    print("\n".join(verdict_lines(v)))
    if a.run and v["run"]:
        return run_build_test()
    return 0


def run_build_test() -> int:
    """build_test.py, judged by its JSON (its exit code only says the run finished): 0 when the
    gate passed with every test passing, else 1."""
    proc = subprocess.run([sys.executable, str(HERE / "build_test.py")],
                          capture_output=True, text=True)
    try:
        res = json.loads(proc.stdout)
    except ValueError:
        print("unit_scope: build_test.py gave no result (exit %d)" % proc.returncode,
              file=sys.stderr)
        return 1
    ok = res.get("gate_pass") and res.get("tests_failed") == 0
    print("build_test.py: %s, %s passed, %s failed"
          % ("PASS" if ok else "FAIL (%s)" % res.get("failure_mode"),
             res.get("tests_passed"), res.get("tests_failed")))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

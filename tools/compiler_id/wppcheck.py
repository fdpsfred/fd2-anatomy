"""Does every C file of src/ and tests/ compile with the C++ compiler WPP386, without a message?

The files are compiled INSIDE DOSBox-X from a staged copy (src/ at the root, tests/ under T\\), with
WPP386's flags of the build for the flat memory model (build_fd2.CC_CF without a -m option) and
each file's own options. Nothing is linked. A file is compiled once as the build compiles it, and once more for
each conditional section it has (VARIANTS: the macro is defined when the file's text names it).
tests/play/ is the replay harness, always compiled with -DFD2_REPLAY.

Left out: not_cpp(), the files the build's table gives to the C compiler (build_fd2.FILE_CC).

CLI:  python wppcheck.py          list every file with an error or a warning; exit 0 when there is none
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import cid
import compile as cc
from cid import build_fd2

TESTS = build_fd2.ROOT / "tests"
WORK = cid.WORK / "wppcheck"


def not_cpp():
    """The files that stay with the C compiler whatever the build's default compiler is."""
    return {rel for rel, c in build_fd2.FILE_CC.items() if c == "WCC386"}


# tag -> (macro that selects a conditional section, the option that defines it)
VARIANTS = {"WR": ("FD2_REPLAY", "-DFD2_REPLAY"), "WP": ("FD2_PORTABLE_C", "-DFD2_PORTABLE_C")}
TEST_INC = [r"-i=T\include", r"-i=T\play"]


def flat_cf(cf: str = None) -> str:
    """WPP386's flags of the build without a memory model option: the compilers' default is flat."""
    cf = build_fd2.CC_CF["WPP386"] if cf is None else cf
    return " ".join(o for o in cf.split() if not o.startswith("-m"))


def test_files(tests: Path = None):
    """Every .c under tests/, as posix paths relative to it; the build's output directory is not source."""
    tests = TESTS if tests is None else tests
    return sorted(p.relative_to(tests).as_posix() for p in tests.rglob("*.c") if not _output(p, tests))


def _output(p: Path, tests: Path) -> bool:
    """Is p inside tests/OUT, the test build's output directory?"""
    return p.relative_to(tests).parts[0].upper() == "OUT"


def stage(tree: Path, src: Path = None, tests: Path = None):
    """Copy src/ to tree and the sources of tests/ to tree/T."""
    tests = TESTS if tests is None else tests
    cc.copy_src(tree, src)
    for p in sorted(tests.rglob("*")):
        rel = p.relative_to(tests)
        if p.is_file() and p.suffix.lower() in (".c", ".h") and not _output(p, tests):
            (tree / "T" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, tree / "T" / rel)


def jobs(src: Path = None, tests: Path = None):
    """[(tag, 'WPP386', path in the staged tree, object stem, options)]."""
    src = build_fd2.SRC if src is None else src
    tests = TESTS if tests is None else tests
    out = []
    for rel, stem in build_fd2.src_obj_list(src):
        if rel.replace("\\", "/") in not_cpp():
            continue
        own = cc.file_opts(rel)
        out.append(("WS", "WPP386", rel, stem, own))
        text = (src / rel).read_bytes()
        for tag, (macro, opt) in VARIANTS.items():
            if macro.encode() in text:
                out.append((tag, "WPP386", rel, stem, own + [opt]))
    for k, rel in enumerate(test_files(tests)):
        opts = list(TEST_INC)
        if rel.startswith("play/"):
            opts.insert(0, VARIANTS["WR"][1])
        out.append(("WT", "WPP386", "T/" + rel, "T%03d" % k, opts))
    return out


def messages(text: str):
    """The compiler's error and warning lines."""
    return [ln.strip() for ln in text.splitlines() if "Error!" in ln or "Warning!" in ln]


def check(work: Path = WORK):
    """Stage, compile, read the logs. -> ([(tag, path, [messages])] of the files that are not
    clean, number of compilations)."""
    tree = work / "tree"
    stage(tree)
    js = jobs()
    if not cc.run(js, cc.BUILD_VERSION, tree, work / "build", cf=flat_cf()):
        raise SystemExit("the batch did not finish")
    bad = []
    for tag, _, rel, stem, _ in js:
        obj, text = cc.result(work / "build", tag, stem)
        msgs = messages(text)
        if obj is None and not msgs:
            msgs = ["no object file: " + " ".join(text.split())[-200:]]
        if msgs:
            bad.append((tag, rel, msgs))
    return bad, len(js)


def main() -> int:
    bad, n = check()
    for tag, rel, msgs in bad:
        print("%s %s" % (tag, rel))
        for m in msgs:
            print("    " + m)
    print("%d compilations with WPP386 (flags: %s), %d with a message" % (n, flat_cf(), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

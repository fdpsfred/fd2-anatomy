"""The instructions of game functions that differ between the original and the production build.

    python tools/compiler_id/fndiff.py [--obj DIR] [--all] name [name...]
    python tools/compiler_id/fndiff.py --original name [name...]

For each named game function of the original (ghidra_snapshot/functions.txt) that an object of the
build (default workspace/fd2_build/exe/out/obj, what tools/fd2_build/build_fd2.py last built)
defines: the two normalised instruction sequences (cid.Code.norm: fixup fields zeroed, jumps and
calls reduced to their mnemonic) are aligned (difflib), and every stretch where they differ is
printed, the original's instructions first:
    ---- replace|delete|insert
      O <address> <instruction>
      B <offset in the function> <instruction>
then one line per function:
    function  original N insns  build M insns  differing K
K is the larger side of each stretch, summed; 0 means the two normalised sequences are the same.
--all prints the whole alignment (equal stretches too, marked "="). --original needs no build: it
prints the original's instructions of each function ("  O <address> <instruction>") and nothing else.

What it does not compare: where a jump or a call goes, and what a fixup field refers to (the
normalisation drops them, as the two images are linked at different addresses). It only reports:
which source construct produces the original's instructions is read from the asm by a judge. Exit
code 0; a name that is not a game function of the original or that no object of the build defines
is an error (exit 1), not a function without a difference.
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

import cid

REPO = Path(__file__).resolve().parents[2]
OBJ = REPO / "workspace" / "fd2_build" / "exe" / "out" / "obj"


def stretches(orig: list, build: list) -> list:
    """[(tag, i1, i2, j1, j2)] of the alignment of two normalised sequences (difflib's opcodes)."""
    return difflib.SequenceMatcher(None, orig, build, autojunk=False).get_opcodes()


def differing(ops: list) -> int:
    return sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in ops if tag != "equal")


def texts(code: cid.Code, relative: bool) -> list:
    """One line per instruction, in the order of code.norm(): the address (the original) or the
    offset in the function's code (the build, whose objects are not linked) and the instruction."""
    ins = code.insns()
    if len(ins) != len(code.norm()):
        # zeroing a fixup field must not change how the bytes decode; if it does, the positions
        # of the two listings no longer correspond and nothing printed here could be trusted
        raise SystemExit("the masked and the plain decoding differ in length")
    return ["%05x %s" % (code.off(i.address) if relative else i.address, (i.mnemonic + " " + i.op_str).strip())
            for i in ins]


def report(name: str, orig: cid.Code, build: cid.Code, everything: bool = False) -> list:
    """The lines printed for one function; the last one is its summary."""
    o, b = orig.norm(), build.norm()
    ot, bt = texts(orig, False), texts(build, True)
    ops = stretches(o, b)
    out = []
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            if everything:
                out += ["  = " + t for t in ot[i1:i2]]
            continue
        out.append("---- " + tag)
        out += ["  O " + t for t in ot[i1:i2]]
        out += ["  B " + t for t in bt[j1:j2]]
    out.append("%s\toriginal %d insns\tbuild %d insns\tdiffering %d" % (name, len(o), len(b), differing(ops)))
    return out


def original_listing(name: str, orig: cid.Code) -> list:
    """The lines of --original for one function: its name, then every instruction at its address."""
    return [name] + ["  O " + t for t in texts(orig, False)]


def built_functions(obj_dir: Path) -> dict:
    built = {}
    for p in sorted(obj_dir.iterdir()):
        if p.suffix.lower() == ".obj":
            for n, c in cid.object_functions(p).items():
                built.setdefault(n, c)
    return built


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+")
    ap.add_argument("--obj", type=Path, default=OBJ)
    ap.add_argument("--all", action="store_true", help="print the equal stretches too")
    ap.add_argument("--original", action="store_true", help="only the original's instructions; no build needed")
    a = ap.parse_args()
    orig = cid.Original()
    known = set(orig.game_functions())
    if a.original:
        missing = sorted(n for n in a.names if n not in known)
        if missing:
            raise SystemExit("not a game function of the original: %s" % ", ".join(missing))
        for name in a.names:
            print("\n".join(original_listing(name, orig.code(name))))
        return 0
    built = built_functions(a.obj)
    missing = sorted(n for n in a.names if n not in known or n not in built)
    if missing:
        raise SystemExit("not a game function of the original, or not defined by an object of %s: %s"
                         % (a.obj, ", ".join(missing)))
    for name in a.names:
        print("\n".join(report(name, orig.code(name), built[name], a.all)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

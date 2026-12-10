"""Conditional jumps whose signedness differs between the original and the production build.

    python tools/compiler_id/signedness.py [--obj DIR] [names...]

For each game function of the original (ghidra_snapshot/functions.txt) that an object of the build
(default workspace/fd2_build/exe/out/obj, what tools/fd2_build/build_fd2.py last built) defines:
the two normalised instruction sequences (cid.Code.norm) are aligned (difflib), and every place
where one instruction of the original stands against one of the build and the two are the signed
and the unsigned jump of the same relation (JA/JG, JAE/JGE, JB/JL, JBE/JLE) is listed with the
compare in front of it. Prints one line per function with such a place:
    function  address  count  original>build[,...]  the compare before the first one
and the totals. A place like this is a difference of behaviour for operands of 0x80000000 and
above, not only of instructions; one cause is an enum constant compared with an unsigned 32-bit
value (rebuild_info/src_conventions.md). It only reports: which side is right is read from the
original's asm by a judge. Exit code 0; a name given that is not a game function of the original or that no
object of the build defines is an error (exit 1), not a function without a difference.
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

import cid

REPO = Path(__file__).resolve().parents[2]
OBJ = REPO / "workspace" / "fd2_build" / "exe" / "out" / "obj"
PAIRS = {("ja", "jg"), ("jae", "jge"), ("jb", "jl"), ("jbe", "jle")}
PAIRS |= {(b, a) for a, b in PAIRS}


def places(orig: list, build: list) -> list:
    """[(original jump, build jump, the original's instruction before it)] of the aligned places
    where only the signedness of a conditional jump differs."""
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, orig, build, autojunk=False).get_opcodes():
        if tag != "replace" or i2 - i1 != j2 - j1:
            continue
        for k in range(i2 - i1):
            if (orig[i1 + k], build[j1 + k]) in PAIRS:
                out.append((orig[i1 + k], build[j1 + k], orig[i1 + k - 1] if i1 + k else ""))
    return out


def survey(obj_dir: Path, names=None) -> list:
    """[(function, address, places)] for the functions with at least one such place."""
    orig = cid.Original()
    built = {}
    for p in sorted(obj_dir.iterdir()):
        if p.suffix.lower() == ".obj":
            for n, c in cid.object_functions(p).items():
                built.setdefault(n, c)
    known = set(orig.game_functions())
    missing = sorted(n for n in names or () if n not in known or n not in built)
    if missing:
        # a name asked for and not compared must not read as "no difference"
        raise SystemExit("not a game function of the original, or not defined by an object of %s: %s"
                         % (obj_dir, ", ".join(missing)))
    rows = []
    for name in orig.game_functions():
        if name not in built or (names and name not in names):
            continue
        found = places(orig.code(name).norm(), built[name].norm())
        if found:
            rows.append((name, orig.funcs[name][0], found))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--obj", type=Path, default=OBJ)
    a = ap.parse_args()
    rows = survey(a.obj, set(a.names) or None)
    for name, addr, found in rows:
        print("%s\t%x\t%d\t%s\t%s" % (name, addr, len(found), ",".join("%s>%s" % (o, b) for o, b, _ in found), found[0][2]))
    print("functions %d, places %d" % (len(rows), sum(len(f) for _, _, f in rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

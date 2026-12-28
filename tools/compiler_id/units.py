"""The original's compilation units, read from the epilogues its functions share.

    python tools/compiler_id/units.py clusters
    python tools/compiler_id/units.py probe FIRST.c SECOND.c FUNCTION...

A compiler merges the identical epilogues of different functions only inside one compilation unit
(it emits one object at a time, and a place inside another object's function has no symbol to jump
to; the linker does not rewrite code). So two functions that share an epilogue were compiled
together.

clusters: every direct jump of a game function of the original (ghidra_snapshot/functions.txt) to
a place outside its own body and inside the code other than the entry of a function that opens with
the stack probe (a call in tail position), and every function that runs on into the next
one without RET or JMP; the address spans of these ties, merged where they overlap, are the
stretches of code that were one unit. Prints the stretches, the number of functions that leave
their own body, how many of those the judge records call timing sensitive
(rebuild_info/records/functions/), and the functions of the build (default
workspace/fd2_build/exe/out/obj, --obj) whose instructions equal the original's but for a final JMP
the original has and the build does not.

probe: an experiment in workspace/compiler_id/units/ on a copy of src/: SECOND.c compiled alone, and
compiled after FIRST.c in one unit (a file of two #include lines), with the build's compiler and
SECOND.c's options, inside DOSBox-X; for each FUNCTION (defined in SECOND.c) the instruction count,
the distance to the original and the last instructions in both, against the original's. Paths are
relative to src/.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import cid
import compile as cc

REPO = Path(__file__).resolve().parents[2]
OBJ = REPO / "workspace" / "fd2_build" / "exe" / "out" / "obj"
RECORDS = REPO / "rebuild_info" / "records" / "functions"
WORK = cid.WORK / "units"


def ties(orig: cid.Original) -> dict:
    """{function: [(address of the jump or of the function's end, target)]} for the game functions
    whose control flow leaves their own code by a direct jump or by running on. A jump between
    two stretches of one function (a loop laid out away from its entry) does not leave it, and a
    jump to the entry of a function that opens with the stack probe is a call in tail position, which
    needs no common unit (the entry has a symbol)."""
    code_lo = min(a for a, _ in orig.funcs.values())
    code_hi = max(a + s for a, s in orig.funcs.values())
    exit_at = orig.funcs.get("exit", (None,))[0]
    out = {}
    for name in orig.game_functions():
        a, sz = orig.extent(name)
        ins = orig.code(name).insns()           # every stretch of the function (Original.pieces)
        for i in ins:
            if i.mnemonic.startswith("j") and i.operands and i.operands[0].type == cid.x86.X86_OP_IMM:
                t = i.operands[0].imm
                if (not orig.holds(name, t) and code_lo <= t < code_hi and t != exit_at
                        and not orig.opens_with_probe(t)):
                    out.setdefault(name, []).append((i.address, t))
        first = [i for i in ins if a <= i.address < a + sz]
        if first and first[-1].mnemonic not in ("ret", "retf", "jmp", "iretd"):
            out.setdefault(name, []).append((a + sz, a + sz))
    return out


def clusters(found: dict) -> list:
    """[[start, end, ties]]: the spans between each tie's two ends, merged where they overlap."""
    spans = sorted((min(a, t), max(a, t)) for v in found.values() for a, t in v)
    out = []
    for s, e in spans:
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
            out[-1][2] += 1
        else:
            out.append([s, e, 1])
    return out


def timing_sensitive(name: str) -> bool:
    p = RECORDS / (name + ".md")
    m = re.search(r"^## 時序敏感\n- (是|否)：", p.read_text(encoding="utf-8"), re.M) if p.is_file() else None
    return bool(m) and m.group(1) == "是"


def final_jmp_only(orig: cid.Original, obj_dir: Path) -> list:
    """The functions whose build equals the original's instructions except that the original ends
    in a JMP where the build has its own epilogue."""
    built = {}
    for p in sorted(obj_dir.iterdir()):
        if p.suffix.lower() == ".obj":
            for n, c in cid.object_functions(p).items():
                built.setdefault(n, c)
    out = []
    for name in orig.game_functions():
        if name in built:
            a, b = orig.code(name).norm(), built[name].norm()
            if a and b and a[-1] == "jmp" and b[-1].startswith("ret") and a[:-1] == b[:len(a) - 1]:
                out.append(name)
    return out


def probe(first: str, second: str, funcs: list) -> list:
    """[(how, function, instructions, distance to the original, last three)] for 'alone' and 'unit'."""
    src = WORK / "src"
    cc.copy_src(src)
    (src / "U1.C").write_text('#include "%s"\n#include "%s"\n' % (first, second), encoding="ascii")
    compiler = cid.build_fd2.file_cc(second)
    jobs = [("UNIT", compiler, "U1.C", "u1", cc.file_opts(second)),
            ("ALONE", compiler, second, "alone", cc.file_opts(second))]
    if not cc.run(jobs, cc.BUILD_VERSION, src, WORK / "out"):
        raise SystemExit("the compile batch did not finish")
    orig = cid.Original()
    rows = []
    for how, t, stem in (("alone", "ALONE", "alone"), ("unit", "UNIT", "u1")):
        obj, text = cc.result(WORK / "out", t, stem)
        if obj is None:
            raise SystemExit("%s did not compile: %s" % (how, cc.errors(text)[:5]))
        fs = cid.object_functions(obj)
        for f in funcs:
            a, b = orig.code(f).norm(), fs[f].norm()
            rows.append((how, f, len(b), cid.distance(a, b), b[-3:]))
    for f in funcs:
        a = orig.code(f).norm()
        rows.append(("original", f, len(a), 0, a[-3:]))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clusters")
    c.add_argument("--obj", type=Path, default=OBJ)
    p = sub.add_parser("probe")
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument("functions", nargs="+")
    a = ap.parse_args()
    if a.cmd == "probe":
        for how, f, n, d, last in probe(a.first, a.second, a.functions):
            print("%-8s %-44s instructions %4d  distance %3d  ends %s" % (how, f, n, d, " ; ".join(last)))
        return 0
    orig = cid.Original()
    found = ties(orig)
    for s, e, k in clusters(found):
        print("unit %x-%x  ties %d" % (s, e, k))
    sens = sorted(n for n in found if timing_sensitive(n))
    print("functions leaving their own body: %d, timing sensitive: %d" % (len(found), len(sens)))
    only = final_jmp_only(orig, a.obj)
    print("build equal to the original but for the original's final JMP: %d" % len(only))
    for n in only:
        print("  " + n)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Small test files (micro/*.c) compiled with both compilers under a matrix of options: which
detectors of signatures.py fire in each function, per compiler and option set.

Answers "can WCC386 emit this pattern for any phrasing under any option": a pattern is exclusive
to one compiler on these files when no cell of the other compiler shows it.

The base flags are the ones the build gives the game's files (build_fd2.CC_CF of the build's
default compiler, without the include paths), the same for both compilers here; each option set
is appended to them. Objects go to workspace/compiler_id/micro/<file>/.

CLI:  python micro.py loops [--versions A] [--detectors loop_step_before_test,...]
      python micro.py compare
      python micro.py enums --show
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict

import cid
import compile as cc
import omf
import signatures
from cid import build_fd2

MICRO = cid.HERE / "micro"
# every option that changes code generation in the 9.5 compilers' usage text, alone and in the
# usual combinations; [] is the build's own flags
MATRIX = [[], ["-od"], ["-d1"], ["-d2"], ["-d3"], ["-oa"], ["-oc"], ["-oe"], ["-oi"], ["-ol"],
          ["-om"], ["-on"], ["-oo"], ["-op"], ["-or"], ["-os"], ["-ot"], ["-ou"], ["-ox"],
          ["-otexan"], ["-oneatx"], ["-od", "-d2"], ["-s"], ["-zq"], ["-j"], ["-ei"], ["-zp1"],
          ["-3r"], ["-4s"], ["-5s"], ["-mf"], ["-fpc"], ["-zl"], ["-zu"], ["-w4"], ["-d2", "-ox"]]


def base_flags() -> str:
    """The flags of the game's files in the build, without the include paths. Both compilers of
    an experiment get them: what is compared is the compilers, under the game's options."""
    return " ".join(f for f in build_fd2.CC_CF[build_fd2.DEFAULT_CC].split() if not f.startswith("-i="))


def tag(compiler: str, version: str, k: int) -> str:
    return "%s%s%02d" % (compiler, version, k)


def build(name: str, versions: str):
    out = cid.WORK / "micro" / name
    for v in versions:
        jobs = [(tag(c, v, k), cc.COMPILERS[c], name + ".c", name, extra)
                for c in "CP" for k, extra in enumerate(MATRIX)]
        if not cc.run(jobs, v, MICRO, out, cf=base_flags()):
            raise SystemExit("the batch did not finish")
    return out


def table(name: str, versions: str, out):
    """{(function, detector): {(compiler, version): [option-set indices where it fires]}}, the
    functions in file order, and the cells that did not compile."""
    hits = defaultdict(lambda: defaultdict(list))
    funcs, failed = [], []
    for v in versions:
        for c in "CP":
            for k, extra in enumerate(MATRIX):
                obj, text = cc.result(out, tag(c, v, k), name)
                if obj is None:
                    failed.append((c, v, " ".join(extra), cc.errors(text)[:2]))
                    continue
                # -3r: register-convention names carry a trailing _
                fs = {fn.rstrip("_"): code for fn, code in cid.object_functions(obj).items()}
                for fn in fs:
                    if fn not in funcs:
                        funcs.append(fn)
                    for det, idx in signatures.fire(fs[fn]).items():
                        if idx:
                            hits[(fn, det)][(c, v)].append(k)
    return hits, funcs, failed


def bodies(obj) -> dict:
    """{function: its normalized instructions} of an object. A function identical to an earlier
    one is compiled as PUSH n / JMP into that one; it gets the instructions of the function the
    jump lands in, so two functions can be compared whether or not the compiler merged them."""
    ranges = {cid.plain_name(p): r for p, r in omf.functions(omf.parse(obj)).items() if cid.plain_name(p)}
    fs = cid.object_functions(obj)
    out = {}
    for fn in fs:
        at, seen = fn, set()
        while True:
            ins = fs[at].insns()
            if not (len(ins) == 2 and ins[0].mnemonic == "push" and ins[1].mnemonic == "jmp") or at in seen:
                break
            seen.add(at)
            rel = ins[1].operands[0].imm & 0xFFFFFFFF          # decoded with the function at 0
            target = ranges[at][0] + (rel - (1 << 32) if rel >> 31 else rel)
            inside = [n for n, (lo, hi) in ranges.items() if lo <= target < hi]
            if not inside:
                raise SystemExit("%s: %s jumps out of the object's functions" % (obj, at))
            at = inside[0]
        out[fn] = fs[at].norm()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="a file of micro/ without .c")
    ap.add_argument("--versions", default=cc.BUILD_VERSION)
    ap.add_argument("--detectors", default=None, help="comma-separated (default: all)")
    ap.add_argument("--no-build", action="store_true", help="read the objects of the last run")
    ap.add_argument("--show", action="store_true",
                    help="print every function's instructions under the build's flags, both compilers "
                         "(a function merged into an identical earlier one shows that one's)")
    a = ap.parse_args()
    out = cid.WORK / "micro" / a.name if a.no_build else build(a.name, a.versions)
    if a.show:
        for v in a.versions:
            both = {}
            for c in "CP":
                obj, text = cc.result(out, tag(c, v, 0), a.name)
                if obj is None:
                    raise SystemExit("%s did not compile: %s" % (cc.COMPILERS[c], cc.errors(text)[:2]))
                both[c] = bodies(obj)
            for fn in both["C"]:
                x, y = both["C"][fn], both["P"][fn]
                print("%s%s" % (fn[len("fd2_m_"):], "  (the same under both)" if x == y else ""))
                print("   WCC386: " + " ; ".join(x[2:]))
                if x != y:
                    print("   WPP386: " + " ; ".join(y[2:]))
        return 0
    hits, funcs, failed = table(a.name, a.versions, out)
    dets = a.detectors.split(",") if a.detectors else list(signatures.DETECTORS)
    cols = [(c, v) for v in a.versions for c in "CP"]
    print("option sets: " + "  ".join("%d=%s" % (k, " ".join(e) or "(build)") for k, e in enumerate(MATRIX)))
    print("cell: number of the %d option sets in which the detector fires in the function" % len(MATRIX))
    for det in dets:
        rows = [fn for fn in funcs if (fn, det) in hits]
        print("\n== %s (%s): %s" % (det, signatures.DETECTORS[det][0], signatures.DETECTORS[det][2]))
        print("%-34s %s" % ("function", "   ".join("%-30s" % ("%s 9.5%s" % (cc.COMPILERS[c], v.lower().replace("0", ""))) for c, v in cols)))
        for fn in rows:
            cells = []
            for col in cols:
                ks = hits[(fn, det)].get(col, [])
                rest = [k for k in range(len(MATRIX)) if k not in ks]
                cells.append("%2d%s" % (len(ks), "" if len(ks) in (0, len(MATRIX)) else
                                        " [" + ",".join(map(str, ks)) + "]" if len(ks) <= len(rest) else
                                        " all but [" + ",".join(map(str, rest)) + "]"))
            print("%-34s %s" % (fn[len("fd2_m_"):], "   ".join("%-30s" % x for x in cells)))
        print("functions without it under any compiler or option: %d of %d" % (len(funcs) - len(rows), len(funcs)))
    for f in failed:
        print("did not compile:", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())

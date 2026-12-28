"""Where do two builds of the same source differ, instruction by instruction, and on which side
is the original for each kind of difference.

hunks   Every function both builds compile: the differing stretches (difflib opcodes over the
        normalised sequences), each reduced to a shape (registers -> R/W/B by width, numbers -> N)
        and listed by how often the shape occurs, with one example function per shape. This is the
        evidence the judge reads to name the kinds of difference; the script names nothing.
count   The judge's kinds are the detectors of signatures.py. For each: occurrences in the
        original, in build a and in build b, over the functions both builds compile and over
        every game function; and how many hunks contain an instruction a detector fires on.

sides   For every hunk of a probed function: which build's version the original has (its
        instructions all pair with equal instructions of the original), by the detectors that
        fire in the hunk; hunks without a detector are split into "the same instructions with
        other registers or offsets" and the rest.

CLI:  python diffcat.py hunks KAS QAS [--top 80] [--min 1]
      python diffcat.py count KAS QAS
      python diffcat.py sides KAS QAS
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import Counter, defaultdict

import cid
import signatures
import survey

REG = [(re.compile(r"\b(e[abcd]x|e[sd]i|e[bs]p)\b"), "R"), (re.compile(r"\b([abcd]x|[sd]i|[bs]p)\b"), "W"),
       (re.compile(r"\b[abcd][lh]\b"), "B"), (re.compile(r"\b(0x[0-9a-f]+|\d+)\b"), "N")]


def shape(ins: str) -> str:
    for rx, to in REG:
        ins = rx.sub(to, ins)
    return ins


def hunks(a_norm, b_norm):
    """[(a lo, a hi, b lo, b hi)] of the stretches that differ."""
    sm = difflib.SequenceMatcher(None, a_norm, b_norm, autojunk=False)
    return [(i1, i2, j1, j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]


def pairs(ta: str, tb: str):
    """[(file, name, Code a, Code b)] for every game function both builds compile."""
    a = survey.build_functions(ta, survey.tree_of(ta))
    b = survey.build_functions(tb, survey.tree_of(tb))
    out = []
    for rel, fa in a.items():
        fb = b.get(rel)
        if fa is None or fb is None:
            continue
        for name in fa:
            if name in fb:
                out.append((rel, name, fa[name], fb[name]))
    return out


def cmd_hunks(args) -> int:
    shapes = Counter()
    example = {}
    nfun = ndiff = 0
    for rel, name, ca, cb in pairs(args.a, args.b):
        na, nb = ca.norm(), cb.norm()
        nfun += 1
        hs = hunks(na, nb)
        ndiff += bool(hs)
        for i1, i2, j1, j2 in hs:
            key = (" ; ".join(shape(x) for x in na[i1:i2]), " ; ".join(shape(x) for x in nb[j1:j2]))
            shapes[key] += 1
            example.setdefault(key, "%s %s @%d" % (rel, name, i1))
    print("functions both compile %d, differing %d, hunks %d, distinct shapes %d"
          % (nfun, ndiff, sum(shapes.values()), len(shapes)))
    shown = 0
    for (sa, sb), n in shapes.most_common():
        if n < args.min or shown >= args.top:
            break
        shown += 1
        print("%5d  %s: %s\n       %s: %s\n       e.g. %s" % (n, args.a, sa or "(nothing)", args.b, sb or "(nothing)",
                                                                example[(sa, sb)]))
    rest = sum(n for k, n in shapes.items() if n < args.min)
    print("hunks in shapes that occur fewer than %d times: %d" % (args.min, rest))
    return 0


def cmd_count(args) -> int:
    orig = cid.Original()
    ps = pairs(args.a, args.b)
    both = {name for _, name, _, _ in ps}
    tot = defaultdict(lambda: [0, 0, 0, 0])     # detector -> original (both), a, b, original (all)
    fn = defaultdict(lambda: [0, 0, 0, 0])      # functions with at least one
    hunk_n = explained = 0
    by_det = Counter()
    unexplained = Counter()
    example = {}
    for rel, name, ca, cb in ps:
        if name not in orig.funcs:
            continue
        oc = orig.code(name)
        fires = {}
        for k, c in enumerate((oc, ca, cb)):
            for det, idx in signatures.fire(c).items():
                tot[det][k] += len(idx)
                fn[det][k] += bool(idx)
                fires[(det, k)] = set(idx)
        na, nb = ca.norm(), cb.norm()
        for i1, i2, j1, j2 in hunks(na, nb):
            hunk_n += 1
            hit = sorted(det for det in signatures.DETECTORS
                         if any(i1 <= x < i2 + signatures.REACH for x in fires.get((det, 1), ()))
                         or any(j1 <= x < j2 + signatures.REACH for x in fires.get((det, 2), ())))
            if hit:
                explained += 1
                for det in hit:
                    by_det[det] += 1
            else:
                key = (" ; ".join(shape(x) for x in na[i1:i2]), " ; ".join(shape(x) for x in nb[j1:j2]))
                unexplained[key] += 1
                example.setdefault(key, "%s %s @%d" % (rel, name, i1))
    for name in orig.game_functions():
        for det, idx in signatures.fire(orig.code(name)).items():
            tot[det][3] += len(idx)
            fn[det][3] += bool(idx)
    print("functions both compile: %d; game functions: %d" % (len(both), len(orig.game_functions())))
    print("%-34s %-6s | occurrences: orig %s %s | functions: orig %s %s | orig, every function: occ fn | hunks"
          % ("detector", "side", args.a, args.b, args.a, args.b))
    for det, (side, _fn, _doc) in signatures.DETECTORS.items():
        t, f = tot[det], fn[det]
        print("%-34s %-6s | %5d %5d %5d | %4d %4d %4d | %5d %4d | %5d"
              % (det, side, t[0], t[1], t[2], f[0], f[1], f[2], t[3], f[3], by_det[det]))
    print("hunks %d, with a detector firing in them %d, without %d (%d shapes)"
          % (hunk_n, explained, hunk_n - explained, len(unexplained)))
    for (sa, sb), n in unexplained.most_common(args.top):
        print("%5d  %s: %s\n       %s: %s\n       e.g. %s" % (n, args.a, sa or "(nothing)", args.b, sb or "(nothing)",
                                                                example[(sa, sb)]))
    return 0


def side_of(matched_a, matched_b, i1, i2, j1, j2) -> str:
    """Which build's version of one hunk the original has: 'a', 'b', 'both' or 'neither'.
    matched_x: indices of build x's instructions that pair with an equal instruction of the
    original. A side that has instructions is the original's when all of them are paired; a
    hunk where one build has nothing there is that build's when the other's are not all paired."""
    a_all = all(k in matched_a for k in range(i1, i2))
    b_all = all(k in matched_b for k in range(j1, j2))
    if i1 == i2:
        return "b" if b_all else "a"
    if j1 == j2:
        return "a" if a_all else "b"
    return "both" if a_all and b_all else "a" if a_all else "b" if b_all else "neither"


def cmd_sides(args) -> int:
    import explain
    orig = cid.Original()
    table = defaultdict(Counter)
    probed = 0
    for rel, name, ca, cb in pairs(args.a, args.b):
        if name not in orig.funcs:
            continue
        oc = orig.code(name)
        if oc.probe() is None:
            continue                        # hand-written assembly or a merged tail
        probed += 1
        on, na, nb = oc.norm(), ca.norm(), cb.norm()
        ma, mb = explain.matched(na, on), explain.matched(nb, on)
        fa, fb = signatures.fire(ca), signatures.fire(cb)
        for i1, i2, j1, j2 in hunks(na, nb):
            hit = sorted(det for det in signatures.DETECTORS
                         if any(i1 <= x < i2 + signatures.REACH for x in fa[det])
                         or any(j1 <= x < j2 + signatures.REACH for x in fb[det]))
            if hit:
                keys = hit
            elif [shape(x) for x in na[i1:i2]] == [shape(x) for x in nb[j1:j2]]:
                keys = ["(no detector) same instructions, other registers or offsets"]
            else:
                keys = ["(no detector) other"]
            side = side_of(ma, mb, i1, i2, j1, j2)
            for k in keys:
                table[k][side] += 1
                if k == args.list:
                    print("%-7s %s %s @%d\n        %s: %s\n        %s: %s" % (
                        side, rel, name, i1, args.a, " ; ".join(na[i1:i2]) or "(nothing)",
                        args.b, " ; ".join(nb[j1:j2]) or "(nothing)"))
            table["ALL HUNKS"][side] += 1
    print("probed functions both builds compile: %d" % probed)
    print("%-62s %6s %6s %6s %8s" % ("hunks between the builds, by what fires in them: the original has",
                                    args.a, args.b, "both", "neither"))
    for k in list(signatures.DETECTORS) + ["(no detector) same instructions, other registers or offsets",
                                           "(no detector) other", "ALL HUNKS"]:
        c = table[k]
        print("%-62s %6d %6d %6d %8d" % (k, c["a"], c["b"], c["both"], c["neither"]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["hunks", "count", "sides"])
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--top", type=int, default=80)
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--list", default=None, help="sides: also print every hunk of this detector")
    args = ap.parse_args()
    return {"hunks": cmd_hunks, "count": cmd_count, "sides": cmd_sides}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())

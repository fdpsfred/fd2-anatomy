"""Why is a function nearer one build than the other: the stretches of the original that build a
reproduces and build b does not (or the reverse), with what each side has there.

For each named function: the hunks between the original and build b (difflib over the normalised
sequences) that contain at least one original instruction build a matches; for each, the
original's instructions, build b's, and the detectors of signatures.py that fire on either side
inside the hunk. Reading them is the judge's work; the script decides nothing.

CLI:  python explain.py CAS PAS --nearer a        every probed function nearer build a
      python explain.py CAS PAS fd2_x fd2_y       the named functions
      python explain.py CAS PAS --nearer a --tally   only count the detectors per function
"""
from __future__ import annotations

import argparse
import difflib
import sys
from collections import Counter

import cid
import signatures
import survey


def matched(a, b):
    """Indices of a that difflib pairs with an equal element of b."""
    out = set()
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        out.update(range(blk.a, blk.a + blk.size))
    return out


def fired(code, lo, hi):
    return sorted(det for det, idx in signatures.fire(code).items()
                  if any(lo - 1 <= k < hi + signatures.REACH for k in idx))


def explain(orig_code, win, lose):
    """(the original's sequence, lose's sequence, [(orig lo, orig hi, lose lo, lose hi)]): the
    hunks original<->lose holding an original instruction that win matches."""
    on, wn, ln = orig_code.norm(), win.norm(), lose.norm()
    keep = matched(on, wn)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, on, ln, autojunk=False).get_opcodes():
        if op != "equal" and (any(k in keep for k in range(i1, i2)) or (i1 == i2 and i1 in keep)):
            out.append((i1, i2, j1, j2))
    return on, ln, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--nearer", choices=["a", "b"])
    ap.add_argument("--tally", action="store_true")
    ap.add_argument("--rollcall", action="store_true",
                    help="with --nearer a: compare the functions with the judge's record data/nearer_wcc.tsv")
    ap.add_argument("--width", type=int, default=6, help="instructions shown per side of a hunk")
    args = ap.parse_args()
    orig = cid.Original()
    A, B = survey.build_functions(args.a), survey.build_functions(args.b)
    names = list(args.names)
    win = args.nearer or "a"
    if args.nearer:
        rows = survey.rows(orig, A, B)
        names += [r["function"] for r in rows if r["nearer"] == args.nearer and r["orig_probe"] != "-"]
    if args.rollcall:
        if args.nearer != "a" or args.names:
            ap.error("--rollcall goes with --nearer a and no function names")
        lines = (cid.HERE / "data" / "nearer_wcc.tsv").read_text(encoding="utf-8").splitlines()[1:]
        rec = {ln.split("\t")[0] for ln in lines}
        cur = set(names)
        print("probed functions nearer %s: %d; recorded in data/nearer_wcc.tsv: %d" % (args.a, len(cur), len(rec)))
        print("without a record: %s" % (sorted(cur - rec) or "none"))
        print("recorded but no longer nearer %s: %s" % (args.a, sorted(rec - cur) or "none"))
        return 0 if cur == rec else 1
    where = {n: rel for rel, fs in A.items() for n in fs or {}}
    total = Counter()
    for n in names:
        rel = where[n]
        ca, cb = A[rel][n], B[rel][n]
        oc = orig.code(n)
        w, l = (ca, cb) if win == "a" else (cb, ca)
        on, ln, hs = explain(oc, w, l)
        tags = Counter()
        lines = []
        for i1, i2, j1, j2 in hs:
            fo, fl = fired(oc, i1, i2), fired(l, j1, j2)
            only_l = [d for d in fl if d not in fo]
            only_o = [d for d in fo if d not in fl]
            key = ",".join(["loser:" + d for d in only_l] + ["orig:" + d for d in only_o]) or "(no detector)"
            tags[key] += 1
            lines.append("  @%d  original: %s\n        loser:    %s\n        detectors: %s" % (
                i1, " ; ".join(on[i1:i2][:args.width]) + (" ..." if i2 - i1 > args.width else "") or "(nothing)",
                " ; ".join(ln[j1:j2][:args.width]) + (" ..." if j2 - j1 > args.width else "") or "(nothing)", key))
        total.update(tags)
        print("== %s (%s): %d hunks where %s matches the original and %s does not: %s"
              % (n, rel, len(hs), args.a if win == "a" else args.b, args.b if win == "a" else args.a, dict(tags)))
        if not args.tally:
            print("\n".join(lines))
    print("\nall functions: %s" % dict(total.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())

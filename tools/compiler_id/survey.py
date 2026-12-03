"""Every game function of the original against two builds of the same source: which build is it
nearer to, and what do the instruction-level signatures say on each side.

For each game function (ghidra_snapshot/functions.txt) that a build defines:
  dist     instructions to delete plus insert between the original's normalised sequence and the
           build's (cid.distance); 0 = the same sequence
  probe    n of the opening PUSH n / CALL __CHK ('-' = no probe)
  P/C      loop shapes (cid.loops);  N/W/Z  byte comparisons (cid.byte_compares)

CLI:  python survey.py CAS PAS          tags of compile.py; writes workspace/compiler_id/survey_CAS_PAS.tsv
      python survey.py CAF PAF --against CAS     also: is every function of CAF the same as in CAS
      python survey.py --table CAF PAF C01 P01   one summary line per build
      python survey.py --runs                    the original alone: patterns along its addresses
"""
from __future__ import annotations

import argparse
import sys

import cid
import compile as cc
from cid import build_fd2

COLS = ["file", "function", "address", "orig_ins", "orig_probe", "a_probe", "b_probe",
        "a_dist", "b_dist", "nearer", "a_vs_b",
        "orig_P", "a_P", "b_P", "orig_C", "a_C", "b_C",
        "orig_N", "a_N", "b_N", "orig_W", "a_W", "b_W", "orig_Z", "a_Z", "b_Z"]


def build_functions(tag: str, src=None):
    """{file: {name: Code} or None when the file did not compile}."""
    out = {}
    base, tree = cc.where(tag)
    for rel, stem in build_fd2.src_obj_list(tree if src is None else src):
        obj, _ = cc.result(base, tag, stem)
        out[rel] = None if obj is None else cid.object_functions(obj)
    return out


def tree_of(tag: str):
    return cc.where(tag)[1]


def _p(v):
    return "-" if v is None else str(v)


def rows(orig: cid.Original, a: dict, b: dict):
    """One row per game function of the original; functions no source file defines get a row with
    file '-'. a, b: build_functions() of the two tags."""
    where = {}
    for side in (a, b):
        for rel, fs in side.items():
            for name in fs or {}:
                if where.setdefault(name, rel) != rel:
                    raise SystemExit("%s defined in %s and %s" % (name, where[name], rel))
    out = []
    for name in orig.game_functions():
        o = orig.code(name)
        on = o.norm()
        rel = where.get(name, "-")
        r = {"file": rel, "function": name, "address": "%08x" % o.base, "orig_ins": len(on),
             "orig_probe": _p(o.probe())}
        sides = {"a": (a.get(rel) or {}).get(name), "b": (b.get(rel) or {}).get(name)}
        norms = {}
        for k, c in sides.items():
            if c is None:
                r[k + "_probe"] = r[k + "_dist"] = "NA"
                continue
            norms[k] = c.norm()
            r[k + "_probe"] = _p(c.probe())
            r[k + "_dist"] = cid.distance(on, norms[k])
        if len(norms) == 2:
            da, db = r["a_dist"], r["b_dist"]
            r["nearer"] = "same" if da == db else "a" if da < db else "b"
            r["a_vs_b"] = "equal" if norms["a"] == norms["b"] else "differ"
        else:
            r["nearer"] = r["a_vs_b"] = "NA"
        for fn, names in ((cid.loops, "PC"), (cid.byte_compares, "NWZ")):
            ov = fn(o)
            for i, letter in enumerate(names):
                r["orig_" + letter] = ov[i]
                for k, c in sides.items():
                    r[k + "_" + letter] = "NA" if c is None else fn(c)[i]
        out.append(r)
    return out


def summary(rs, ta: str, tb: str) -> str:
    L = []
    both = [r for r in rs if r["nearer"] != "NA"]
    probed = [r for r in rs if r["orig_probe"] != "-"]
    L.append("game functions %d: with a stack probe %d, without %d; in no source file %d"
             % (len(rs), len(probed), len(rs) - len(probed), sum(r["file"] == "-" for r in rs)))
    L.append("compiled by both %s and %s: %d (only %s: %d, only %s: %d)" % (
        ta, tb, len(both), ta, sum(r["a_dist"] != "NA" and r["b_dist"] == "NA" for r in rs),
        tb, sum(r["b_dist"] != "NA" and r["a_dist"] == "NA" for r in rs)))
    for title, sel in (("all", both), ("with a stack probe", [r for r in both if r["orig_probe"] != "-"]),
                       ("without", [r for r in both if r["orig_probe"] == "-"])):
        n = {k: sum(r["nearer"] == k for r in sel) for k in ("a", "b", "same")}
        same0 = sum(r["nearer"] == "same" and r["a_dist"] == 0 for r in sel)
        L.append("  %-18s nearer %s %d, nearer %s %d, equal distance %d (of which both identical to the original %d)"
                 % (title, ta, n["a"], tb, n["b"], n["same"], same0))
        L.append("  %-18s identical to the original: %s %d, %s %d; sum of distances %s %d, %s %d" % (
            "", ta, sum(r["a_dist"] == 0 for r in sel), tb, sum(r["b_dist"] == 0 for r in sel),
            ta, sum(r["a_dist"] for r in sel), tb, sum(r["b_dist"] for r in sel)))
    pr = [r for r in both if r["orig_probe"] != "-"]
    L.append("stack probe n over the %d probed functions both compile: original = %s %d, original = %s %d, %s = %s %d"
             % (len(pr), ta, sum(r["orig_probe"] == r["a_probe"] for r in pr),
                tb, sum(r["orig_probe"] == r["b_probe"] for r in pr),
                ta, tb, sum(r["a_probe"] == r["b_probe"] for r in pr)))
    for letter, what in (("P", "loops with the step before the test"), ("C", "loops entered by a jump to the test"),
                         ("N", "narrow byte compares"), ("W", "wide byte compares"), ("Z", "MOVZX + TEST")):
        L.append("%s (%s), functions both compile: original %d, %s %d, %s %d | every function: original %d, %s %s, %s %s" % (
            letter, what, sum(r["orig_" + letter] for r in both),
            ta, sum(r["a_" + letter] for r in both), tb, sum(r["b_" + letter] for r in both),
            sum(r["orig_" + letter] for r in rs),
            ta, sum(r["a_" + letter] for r in rs if r["a_" + letter] != "NA"),
            tb, sum(r["b_" + letter] for r in rs if r["b_" + letter] != "NA")))
    sig = {"b_only": 0, "a_only": 0, "none": 0}
    for r in probed:
        if r["orig_P"] or r["orig_W"] or r["orig_Z"]:
            sig["b_only"] += 1
        elif r["orig_N"]:
            sig["a_only"] += 1
        else:
            sig["none"] += 1
    L.append("probed functions of the original by signature: P, W or Z present %d; none of them but N present %d; none %d"
             % (sig["b_only"], sig["a_only"], sig["none"]))
    return "\n".join(L)


def by_file(rs, ta: str, tb: str) -> str:
    """Per source file, over the probed functions both builds compile: how many are nearer each
    build, how many the two builds compile to the same instructions, and the original's P, W
    and Z counts (the signatures the two compilers differ on)."""
    L = ["%-22s %6s %7s %7s %5s %9s | %4s %4s %4s" % ("file", "probed", "near " + ta, "near " + tb, "same",
                                                      ta + "=" + tb, "P", "W", "Z")]
    files = {}
    for r in rs:
        if r["orig_probe"] == "-" or r["nearer"] == "NA":
            continue
        f = files.setdefault(r["file"], {"n": 0, "a": 0, "b": 0, "same": 0, "eq": 0, "P": 0, "W": 0, "Z": 0})
        f["n"] += 1
        f[r["nearer"]] += 1
        f["eq"] += r["a_vs_b"] == "equal"
        for k in "PWZ":
            f[k] += int(r["orig_" + k])
    for name in sorted(files):
        f = files[name]
        L.append("%-22s %6d %7d %7d %5d %9d | %4d %4d %4d" % (name, f["n"], f["a"], f["b"], f["same"], f["eq"],
                                                             f["P"], f["W"], f["Z"]))
    return "\n".join(L)


def write(rs, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(COLS) + "\n")
        for r in rs:
            f.write("\t".join(str(r[c]) for c in COLS) + "\n")


def against(tag: str, ref: str):
    """Functions whose bytes or fixup positions differ between two builds (the same compiler on
    the fixed copy and on src/)."""
    x, y = build_functions(tag, tree_of(tag)), build_functions(ref, tree_of(ref))
    diff, n = [], 0
    for rel, fs in x.items():
        if fs is None or y.get(rel) is None:
            continue
        for name, c in fs.items():
            d = y[rel].get(name)
            n += 1
            if d is None or c.masked() != d.masked() or c.fix != d.fix:
                diff.append((rel, name))
    return n, diff


def table(orig: cid.Original, tags) -> str:
    """One line per build over the probed functions of the original: functions the build
    compiles, how many it compiles to the original's instructions, the sum of distances, and the
    loop and byte-compare counts next to the original's."""
    probed = [n for n in orig.game_functions() if orig.code(n).probe() is not None]
    on = {n: orig.code(n) for n in probed}
    head = "%-6s %5s %9s %8s | %4s %4s %4s %4s %4s" % ("build", "funcs", "identical", "distance", "P", "C", "N", "W", "Z")
    L = [head, "%-6s %5d %9s %8s | %4d %4d %4d %4d %4d" % (
        ("orig", len(probed), "", "") + tuple(sum(cid.loops(c)[k] for c in on.values()) for k in (0, 1))
        + tuple(sum(cid.byte_compares(c)[k] for c in on.values()) for k in (0, 1, 2)))]
    for t in tags:
        flat = {n: c for fs in build_functions(t).values() for n, c in (fs or {}).items()}
        have = [n for n in probed if n in flat]
        d = [cid.distance(on[n].norm(), flat[n].norm()) for n in have]
        L.append("%-6s %5d %9d %8d | %4d %4d %4d %4d %4d" % (
            (t, len(have), sum(x == 0 for x in d), sum(d))
            + tuple(sum(cid.loops(flat[n])[k] for n in have) for k in (0, 1))
            + tuple(sum(cid.byte_compares(flat[n])[k] for n in have) for k in (0, 1, 2))))
    return "\n".join(L)


EVIDENCE = ["loop_closed_by_backward_jmp", "byte_mem_cmp_imm_wide", "byte_mem_test_zero_wide",
            "word_mem_cmp_imm_wide", "word_mem_test_zero_wide"]
COUNTER = ["byte_mem_cmp_imm_narrow"]


def evidence_runs(orig: cid.Original, top: int = 10) -> str:
    """The original's probed functions in address order: how many carry a pattern WPP386 emits
    and WCC386 does not for plain source (EVIDENCE), how many carry the pattern WCC386 emits
    for the same source (COUNTER), and the longest stretches of consecutive probed functions
    with no EVIDENCE (where a module compiled by another compiler could hide). Source files are
    the rebuild's grouping, not the original's modules, so stretches of addresses are the unit."""
    import signatures
    marks = []
    for n in orig.game_functions():
        c = orig.code(n)
        if c.probe() is None:
            continue
        f = signatures.fire(c)
        marks.append((c.base, n, len(c.code), sum(len(f[d]) for d in EVIDENCE), sum(len(f[d]) for d in COUNTER)))
    marks.sort()
    runs, cur = [], []
    for m in marks:
        if m[3]:
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(m)
    if cur:
        runs.append(cur)
    runs.sort(key=lambda r: (-len(r), r[0][0]))
    L = ["probed functions %d: with a WPP386-side pattern %d, with the WCC386-side pattern %d"
         % (len(marks), sum(1 for m in marks if m[3]), sum(1 for m in marks if m[4])),
         "stretches of consecutive probed functions without a WPP386-side pattern: %d; the longest:" % len(runs)]
    for r in runs[:top]:
        L.append("   %3d functions, %5d bytes, %08x..%08x  %s .. %s"
                 % (len(r), sum(m[2] for m in r), r[0][0], r[-1][0], r[0][1], r[-1][1]))
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a", nargs="?")
    ap.add_argument("b", nargs="?")
    ap.add_argument("more", nargs="*", help="with --table: further tags")
    ap.add_argument("--table", action="store_true", help="one summary line per tag instead of a pairwise survey")
    ap.add_argument("--runs", action="store_true",
                    help="no tags: the original's functions by address, with and without a pattern of either compiler")
    ap.add_argument("--by-file", action="store_true", help="also print the per-file table")
    ap.add_argument("--against", help="a tag built from src/ with the compiler of tag a")
    args = ap.parse_args()
    orig = cid.Original()
    if args.runs:
        print(evidence_runs(orig))
        return 0
    if not args.a or not args.b:
        ap.error("two tags")
    if args.table:
        print(table(orig, [args.a, args.b] + args.more))
        return 0
    a = build_functions(args.a, tree_of(args.a))
    b = build_functions(args.b, tree_of(args.b))
    rs = rows(orig, a, b)
    out = cid.WORK / ("survey_%s_%s.tsv" % (args.a, args.b))
    write(rs, out)
    print(summary(rs, args.a, args.b))
    if args.by_file:
        print(by_file(rs, args.a, args.b))
    print("files %s does not compile: %s" % (args.a, " ".join(r for r, f in a.items() if f is None) or "none"))
    print("files %s does not compile: %s" % (args.b, " ".join(r for r, f in b.items() if f is None) or "none"))
    if args.against:
        n, diff = against(args.a, args.against)
        print("%s against %s: %d functions compared, %d differ" % (args.a, args.against, n, len(diff)))
        for rel, name in diff:
            print("   ", rel, name)
    print("->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

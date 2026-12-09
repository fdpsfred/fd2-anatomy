"""Evidence that does not rest on machine code: how each compiler lays out a module's data, and
which layout the original's data object shows.

strings   The string literals of every module's CONST segment under both builds, in order.
          WCC386 stores one copy of a literal that a module uses several times; WPP386 stores one
          copy per use. Per module where the two differ: is the WCC386 run of strings, or the
          WPP386 run, present as consecutive strings in the original. Per literal: copies in the
          original against the total over all modules of each build.
consts    Which segment each public data symbol is defined in under each build (CONST2, _DATA,
          _BSS), and where the symbols of each segment lie in the original (addresses from the
          Ghidra snapshot's labels): a build's assignment fits the original when its segments
          occupy address ranges that do not interleave.
micro     micro/strings.c under the option matrix of micro.py: copies of a repeated literal per
          compiler and option set.

CLI:  python datalay.py strings KAS QAS
      python datalay.py consts KAS QAS
      python datalay.py micro
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

import cid
import compile as cc
import omf
from cid import build_fd2

STR = re.compile(rb"[\x20-\x7e]{2,}\x00")


def literals(obj: omf.Obj, seg: str = "CONST"):
    """NUL-terminated printable strings of a segment, in order."""
    if not obj.has_seg(seg):
        return []
    return [m.group()[:-1].decode("ascii") for m in STR.finditer(bytes(obj.segs[obj.seg_index(seg)].data))]


def run_of(strings) -> bytes:
    return b"".join(s.encode("ascii") + b"\0" for s in strings)


def objects(tag: str):
    base, tree = cc.where(tag)
    out = {}
    for rel, stem in build_fd2.src_obj_list(tree):
        obj, _ = cc.result(base, tag, stem)
        out[rel] = None if obj is None else omf.parse(obj)
    return out


def data_image(orig: cid.Original) -> bytes:
    """The original's objects other than the one holding the game code."""
    code_obj = orig.img.obj_of(orig.chk)
    img = bytearray(orig.img.img)
    lo, hi = code_obj["base_addr"], code_obj["base_addr"] + code_obj["virt_size"]
    img[lo:hi] = b"\xff" * (hi - lo)
    return bytes(img)


def cmd_strings(a) -> int:
    orig = cid.Original()
    img = data_image(orig)
    A, B = objects(a.a), objects(a.b)
    tot = {a.a: Counter(), a.b: Counter()}
    verdict = Counter()
    for rel in A:
        if A[rel] is None or B[rel] is None:
            print("%-22s not compiled by both" % rel)
            continue
        la, lb = literals(A[rel]), literals(B[rel])
        tot[a.a].update(la)
        tot[a.b].update(lb)
        if la == lb:
            continue
        fa = [m.start() for m in re.finditer(re.escape(run_of(la)), img)]
        fb = [m.start() for m in re.finditer(re.escape(run_of(lb)), img)]
        # build a's run is a piece of build b's (a merges what b repeats), so it is found wherever
        # b's is; it only counts for a when b's whole run is nowhere
        key = ("b" if fb else "") + ("a-alone" if fa and not fb else "") or "neither"
        verdict[key] += 1
        print("%-22s %s %d strings %s\n%22s %s %d strings %s\n%22s in the original: %s run at %s; %s run at %s" % (
            rel, a.a, len(la), la, "", a.b, len(lb), lb, "",
            a.a, [hex(x) for x in fa] or "nowhere", a.b, [hex(x) for x in fb] or "nowhere"))
    print("\nmodules whose string runs differ: %s" % dict(verdict))
    print("\n%-18s %8s %8s %8s" % ("literal", "original", a.a, a.b))
    for s in sorted(set(tot[a.a]) | set(tot[a.b])):
        n = len(re.findall(re.escape(s.encode() + b"\0"), img))
        mark = "" if tot[a.a][s] == tot[a.b][s] else ("  = %s" % a.b if n == tot[a.b][s] else
                                                      "  = %s" % a.a if n == tot[a.a][s] else "  = neither")
        print("%-18r %8d %8d %8d%s" % (s, n, tot[a.a][s], tot[a.b][s], mark))
    return 0


def symbol_segments(objs):
    """{public data symbol: segment name or 'COMDEF'} over every module."""
    out = {}
    for rel, o in objs.items():
        if o is None:
            continue
        for si, off, name in o.publics:
            seg = o.segs[si].name
            if seg != "_TEXT":
                out[_c_name(name)] = seg
        for name in o.comdefs:
            out[_c_name(name)] = "COMDEF"
    return out


def _c_name(public: str) -> str:
    m = re.match(r"W\?(\w+)\$", public)
    return m.group(1) if m else public.lstrip("_")


def label_addresses():
    """{label: address} of the Ghidra snapshot's labels in the loaded image."""
    return {name: addr for addr, name in cid.labels().items()}


def interleave(points):
    """points: [(address, segment)] -> the runs of one segment along the address order,
    [[segment, first address, last address, symbols]]."""
    runs = []
    for addr, seg in sorted(points):
        if runs and runs[-1][0] == seg:
            runs[-1][2] = addr
            runs[-1][3] += 1
        else:
            runs.append([seg, addr, addr, 1])
    return runs


def cmd_consts(a) -> int:
    labels = label_addresses()
    for t in (a.a, a.b):
        segs = symbol_segments(objects(t))
        pts = [(labels[n], s) for n, s in segs.items() if n in labels]
        runs = interleave(pts)
        print("\n== %s: %d public data symbols, %d with an address in the original; by segment %s"
              % (t, len(segs), len(pts), dict(Counter(s for _, s in pts))))
        print("   runs of one segment along the original's addresses: %d (a layout that fits has one run per segment)"
              % len(runs))
        for seg, lo, hi, n in runs[:a.top]:
            print("   %-7s %08x..%08x  %d symbols" % (seg, lo, hi, n))
        if len(runs) > a.top:
            print("   ... %d more runs" % (len(runs) - a.top))
    return 0


def cmd_micro(a) -> int:
    import micro
    name = "strings"
    out = cid.WORK / "micro" / name if a.no_build else micro.build(name, cc.BUILD_VERSION)
    print("option sets: " + "  ".join("%d=%s" % (k, " ".join(e) or "(build)") for k, e in enumerate(micro.MATRIX)))
    for c in "CP":
        rows = Counter()
        for k in range(len(micro.MATRIX)):
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, k), name)
            if obj is None:
                rows[("did not compile", "")] += 1
                continue
            o = omf.parse(obj)
            lits = Counter()
            where = set()
            for s in o.segs[1:]:
                if s.name not in ("CONST", "CONST2", "_DATA"):     # not debug information
                    continue
                for x in literals(o, s.name):
                    lits[x] += 1
                    where.add(s.name)
            rows[(tuple(sorted(lits.items())), tuple(sorted(where)))] += 1
        print("\n%s:" % cc.COMPILERS[c])
        for (lits, where), n in rows.items():
            print("   %2d option sets: copies %s in %s" % (n, dict(lits) if lits != "did not compile" else lits, list(where)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["strings", "consts", "micro"])
    ap.add_argument("a", nargs="?")
    ap.add_argument("b", nargs="?")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()
    if a.cmd == "micro":
        return cmd_micro(a)
    if not a.a or not a.b:
        ap.error("two tags")
    return cmd_strings(a) if a.cmd == "strings" else cmd_consts(a)


if __name__ == "__main__":
    sys.exit(main())

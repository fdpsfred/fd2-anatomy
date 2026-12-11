"""The sound library's support module DLLLOAD.C (src/ail/dllload.c) against the original: how far
each of its functions, compiled one way or another, is from the original's function of the same
name. The module is vendor code compiled apart from the game, so noprobe.py and survey.py, which
look at game functions, do not cover it.

    python tools/compiler_id/dllload.py                  the build's own way: its compiler for the file
                                                         (build_fd2.file_cc) of 9.5a, the build's
                                                         flags plus build_fd2.FILE_CF
    python tools/compiler_id/dllload.py --versions 0ABC  the same with each installed version
    python tools/compiler_id/dllload.py --opt=-3s        build_fd2.FILE_CF replaced by these
                                                         options (repeat --opt for several; an
                                                         empty --opt= gives the game's flags)
    python tools/compiler_id/dllload.py --pp             WPP386 instead of WCC386

Prints per function the original's and the built size in bytes and the distance (cid.distance:
instructions to delete plus to insert, fixup fields and branch targets left out), then the
object's segment sizes (where the compiler put the module's data). Exit 0 when every function of
every build is at distance 0, else 1.

The functions are the public and local-public symbols of the object's _TEXT; each must be a
function of ghidra_snapshot/functions.txt, and bytes of _TEXT in front of the first symbol (data
the compiler put in the code segment; omf.leading_data refuses anything else) are reported, not
compared. Compiles inside DOSBox-X
(compile.py); outputs in workspace/compiler_id/dllload/.
"""
from __future__ import annotations

import argparse
import sys

import cid
import compile as cc
import omf
from cid import build_fd2

REL = "ail/dllload.c"
STEM = "dllload"
OUT = cid.WORK / "dllload"


def object_functions(path) -> tuple:
    """({name: Code} of every symbol of the object's _TEXT, bytes of _TEXT before the first
    symbol, {segment name: length})."""
    o = omf.parse(path)
    si = o.seg_index("_TEXT")
    seg = o.segs[si]
    marks = sorted((off, name) for k, off, name in o.publics if k == si)
    if not marks:
        raise SystemExit("%s: no symbol in _TEXT" % path)
    if not all(seg.filled):
        raise SystemExit("%s: _TEXT has bytes no LEDATA record covers" % path)
    ends = [off for off, _ in marks[1:]] + [seg.length]
    moved = omf.displaced(o)
    if moved:       # a function is taken to run from its symbol to the next one
        raise SystemExit("%s: code laid out away from its function's symbol: %s" % (path, moved))
    out = {}
    for (off, name), end in zip(marks, ends):
        if name in out or end <= off:
            raise SystemExit("%s: symbol %s repeated or empty" % (path, name))
        inside = [f for f in o.fixups if f.seg == si and off <= f.off < end]
        if any(f.width != 4 for f in inside):
            raise SystemExit("%s: %s has a fixup that is not 4 bytes wide" % (path, name))
        out[name] = cid.Code(seg.data[off:end], 0, [f.off - off for f in inside])
    return out, omf.leading_data(o), {s.name: s.length for s in o.segs if s}


def measure(orig: cid.Original, path) -> tuple:
    """([(name, original bytes, built bytes, distance)] in the original's address order, bytes
    in front of the first function, segment lengths)."""
    funcs, lead, segs = object_functions(path)
    missing = [n for n in funcs if n not in orig.funcs]
    if missing:
        raise SystemExit("%s: not functions of the Ghidra snapshot: %s" % (path, " ".join(missing)))
    rows = []
    for name in sorted(funcs, key=lambda n: orig.funcs[n][0]):
        oc = orig.code(name)
        rows.append((name, len(oc.code), len(funcs[name].code),
                     cid.distance(oc.norm(), funcs[name].norm())))
    return rows, lead, segs


def build(version: str, compiler: str, opts) -> tuple:
    """Compiles the module once; -> (tag, object path or None, compiler output)."""
    t = "%s%s" % (compiler[1], version)          # C or P, then the version letter
    if not cc.run([(t, compiler, REL, STEM, list(opts))], version, build_fd2.SRC, OUT):
        raise SystemExit("the DOSBox-X batch did not finish")
    obj, text = cc.result(OUT, t, STEM)
    return t, obj, text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--versions", default=cc.BUILD_VERSION,
                    help="letters of %s (default: the build's)" % "".join(cc.VERSIONS))
    ap.add_argument("--opt", action="append", default=None,
                    help="an option in place of build_fd2.FILE_CF's (repeatable; --opt= for none)")
    ap.add_argument("--pp", action="store_true", help="WPP386 instead of WCC386")
    a = ap.parse_args()
    opts = cc.file_opts(REL) if a.opt is None else [o for o in a.opt if o]
    compiler = "WPP386" if a.pp else build_fd2.file_cc(REL)
    orig = cid.Original()
    worst = 0
    for v in a.versions:
        t, obj, text = build(v, compiler, opts)
        print("== %s %s, %s %s" % (compiler, cc.VERSIONS[v], build_fd2.CC_CF[compiler], " ".join(opts)))
        if obj is None:
            print("\n".join(cc.errors(text)) or text)
            worst = max(worst, 1)
            continue
        rows, lead, segs = measure(orig, obj)
        for name, ob, bb, d in rows:
            print("%05x %-18s original %4d bytes, built %4d bytes, distance %3d"
                  % (orig.funcs[name][0], name, ob, bb, d))
        total = sum(r[3] for r in rows)
        print("%d functions, %d at distance 0, total distance %d"
              % (len(rows), sum(1 for r in rows if r[3] == 0), total))
        print("bytes of _TEXT in front of the first function: %d; segments: %s"
              % (lead, ", ".join("%s %d" % (n, k) for n, k in segs.items())))
        worst = max(worst, 1 if total else 0)
    return worst


if __name__ == "__main__":
    sys.exit(main())

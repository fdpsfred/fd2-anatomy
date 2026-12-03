"""How was a hand-written assembly function declared to the C code that calls it?

For each target function the callers are found in the original itself (every game function with
a CALL to the target's address). The fixed copy of src/ is then built once per declaration
variant, each variant changing only the target's declaration, and every caller is compared with
the original (cid.distance) under both compilers. The variant that brings the callers nearest to
the original is the declaration the original most likely used.

Variants:
  plain        the prototype as src/ has it
  modify       #pragma aux NAME modify [eax ebx ecx edx];
  cdecl_kw     the cdecl keyword on the prototype and the definition
  aux_cdecl    #pragma aux (cdecl) NAME;
  extern_c     extern "C" on the prototype (C++ only; WCC386 sees the plain prototype)

CLI:  python asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite [--no-build]
"""
from __future__ import annotations

import argparse
import re
import sys

from capstone import x86

import cid
import compile as cc
import fixes
from cid import build_fd2

VARIANTS = ["plain", "modify", "cdecl_kw", "aux_cdecl", "extern_c"]
WORKDIR = cid.WORK / "asmdecl"


def callers(orig: cid.Original, target: str):
    ta = orig.funcs[target][0]
    out = []
    for n in orig.game_functions():
        if any(i.mnemonic == "call" and i.operands[0].type == x86.X86_OP_IMM and i.operands[0].imm == ta
               for i in orig.code(n).insns()):
            out.append(n)
    return out


def _proto(text: str, name: str):
    """(start, end) of the prototype `<type> name(...);` at the start of a line."""
    m = re.search(r"^[A-Za-z_][\w \*]*\b%s\s*\([^;{]*\)\s*;" % re.escape(name), text, re.M)
    if not m:
        raise SystemExit("no prototype of %s" % name)
    return m.start(), m.end()


def edit_tree(tree, variant: str, targets):
    """Apply one variant to every target in a copy of the source tree."""
    if variant == "plain":
        return
    headers = sorted((tree / "include").glob("*.h"))
    for name in targets:
        hits = [h for h in headers if re.search(r"^[A-Za-z_][\w \*]*\b%s\s*\(" % re.escape(name),
                                                h.read_bytes().decode("latin-1"), re.M)]
        if len(hits) != 1:
            raise SystemExit("%s: prototype found in %d headers" % (name, len(hits)))
        h = hits[0]
        text = h.read_bytes().decode("latin-1")
        a, b = _proto(text, name)
        proto = text[a:b]
        if variant == "modify":
            new = proto + "\n#pragma aux %s modify [eax ebx ecx edx];" % name
        elif variant == "aux_cdecl":
            new = proto + "\n#pragma aux (cdecl) %s;" % name
        elif variant == "extern_c":
            new = '#ifdef __cplusplus\nextern "C"\n#endif\n' + proto
        elif variant == "cdecl_kw":
            new = re.sub(r"\b%s\s*\(" % re.escape(name), "cdecl %s(" % name, proto, count=1)
            n = 0
            for c in sorted(tree.rglob("*.c")):
                t = c.read_bytes().decode("latin-1")
                t2, k = re.subn(r"^([A-Za-z_][\w \*]*)\b%s(\s*\([^;{]*\)\s*\{)" % re.escape(name),
                                r"\1cdecl %s\2" % name, t, flags=re.M)
                if k:
                    c.write_bytes(t2.encode("latin-1"))
                    n += k
            if n != 1:
                raise SystemExit("%s: %d definitions edited" % (name, n))
        else:
            raise SystemExit(variant)
        h.write_bytes((text[:a] + new + text[b:]).encode("latin-1"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()
    orig = cid.Original()
    who = {t: callers(orig, t) for t in a.targets}
    out = WORKDIR / "build"
    trees = {}
    for k, v in enumerate(VARIANTS):
        tree = WORKDIR / ("src_%d" % k)
        trees[v] = tree
        if a.no_build:
            continue
        fixes.make(tree)
        edit_tree(tree, v, a.targets)
        jobs = [("%sV%d" % (c, k), cc.COMPILERS[c], rel, stem, [])
                for c in "CP" for rel, stem in build_fd2.src_obj_list(tree)]
        if not cc.run(jobs, cc.BUILD_VERSION, tree, out):
            raise SystemExit("the batch did not finish")
    built = {}
    failed = []
    for k, v in enumerate(VARIANTS):
        for c in "CP":
            fs = {}
            for rel, stem in build_fd2.src_obj_list(trees[v]):
                obj, text = cc.result(out, "%sV%d" % (c, k), stem)
                if obj is None:
                    failed.append((v, cc.COMPILERS[c], rel, cc.errors(text)[:1]))
                    continue
                fs.update(cid.object_functions(obj))
            built[(v, c)] = fs
    for t in a.targets:
        print("\n== %s: %d callers in the original" % (t, len(who[t])))
        print("%-52s %s" % ("caller: distance to the original", "  ".join("%s:%s" % (cc.COMPILERS[c][:3], v[:9])
                                                                          for c in "CP" for v in VARIANTS)))
        tot = {}
        for n in who[t]:
            on = orig.code(n).norm()
            cells = []
            for c in "CP":
                for v in VARIANTS:
                    code = built[(v, c)].get(n)
                    d = None if code is None else cid.distance(on, code.norm())
                    cells.append("NA" if d is None else str(d))
                    if d is not None:
                        tot[(c, v)] = tot.get((c, v), 0) + d
            print("%-52s %s" % (n, "  ".join("%13s" % x for x in cells)))
        print("%-52s %s" % ("TOTAL", "  ".join("%13s" % tot.get((c, v), "NA") for c in "CP" for v in VARIANTS)))
    for f in failed:
        print("did not compile:", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())

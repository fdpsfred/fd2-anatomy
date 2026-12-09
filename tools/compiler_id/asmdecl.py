"""How was a hand-written assembly function declared to the C code that calls it?

For each target function the callers are found in the original itself (every game function with
a CALL to the target's address). A copy of src/ is then built once per declaration
variant, each variant changing only the target's declaration, and every caller is compared with
the original (cid.distance) under both compilers. The variant that brings the callers nearest to
the original is the declaration the original most likely used.

Variants:
  plain        the prototype as src/ has it
  modify       #pragma aux NAME modify [eax ebx ecx edx];
  cdecl_kw     the cdecl keyword on the prototype and the definition
  aux_cdecl    #pragma aux (cdecl) NAME;
  extern_c     extern "C" on the prototype (C++ only; WCC386 sees the plain prototype)

--each runs the experiment once per target instead, so that a caller of two targets is not
credited to both: each target gets its own copy of the headers with only its declaration changed
(plain, modify, aux_cdecl; an existing `#pragma aux NAME modify [...]` is removed first and the
registers it lists beyond EAX EBX ECX EDX are kept in the modify variant), and only the files
that define its callers are compiled. Without target names --each takes every function that
data/no_probe.tsv calls asm and that a probed function of the original calls.

CLI:  python asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite [--no-build]
      python asmdecl.py --each [targets] [--no-build]     writes workspace/compiler_id/asmdecl_each.tsv
      python asmdecl.py --rollcall     data/asm_decl.tsv (the judge's record of the declaration decided for
                                       each function) against the functions and against src/include
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys

from capstone import x86

import cid
import compile as cc
from cid import build_fd2

VARIANTS = ["plain", "modify", "cdecl_kw", "aux_cdecl", "extern_c"]
# the two compilers of every experiment, under the small memory model: omf.functions refuses a
# WCC386 object of the flat model (the build's), see compile.MODEL
SIDES = "KQ"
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


EACH = ["plain", "modify", "aux_cdecl"]
CDECL_SET = ["eax", "ebx", "ecx", "edx"]
EACH_DIR = WORKDIR / "each"


def header_of(include, name: str):
    hits = [h for h in sorted(include.glob("*.h"))
            if re.search(r"^[A-Za-z_][\w \*]*\b%s\s*\(" % re.escape(name), h.read_bytes().decode("latin-1"), re.M)]
    if len(hits) != 1:
        raise SystemExit("%s: prototype found in %d headers" % (name, len(hits)))
    return hits[0]


def strip_modify(text: str, name: str):
    """(text without `#pragma aux NAME modify [...];`, the registers that line listed or None)."""
    m = re.search(r"^#pragma aux %s modify \[([a-z ]*)\];\r?\n" % re.escape(name), text, re.M)
    if not m:
        return text, None
    return text[:m.start()] + text[m.end():], m.group(1).split()


def edit_one(include, variant: str, name: str):
    """Change one function's declaration in a copy of the headers. -> the registers of the
    `modify` line that was there (None when there was none)."""
    h = header_of(include, name)
    text, had = strip_modify(h.read_bytes().decode("latin-1"), name)
    a, b = _proto(text, name)
    proto = text[a:b]
    extra = [r for r in (had or []) if r not in CDECL_SET]
    if variant == "plain":
        new = proto
    elif variant == "modify":
        new = proto + "\n#pragma aux %s modify [%s];" % (name, " ".join(CDECL_SET + extra))
    elif variant == "aux_cdecl":
        if extra:
            raise SystemExit("%s: aux_cdecl cannot keep %s" % (name, extra))
        new = proto + "\n#pragma aux (cdecl) %s;" % name
    else:
        raise SystemExit(variant)
    h.write_bytes((text[:a] + new + text[b:]).encode("latin-1"))
    return had


DECL_RECORD = cid.HERE / "data" / "asm_decl.tsv"
DECL_COLS = ["func", "sites", "ebx", "other", "callers", "wcc_plain", "wcc_modify", "wpp_plain", "wpp_modify",
             "declaration", "basis", "note"]


def read_decl_record(path=None):
    """Rows of data/asm_decl.tsv as dicts: the declaration decided for each hand-assembly
    function C code calls, with the numbers it was decided on."""
    lines = [ln for ln in (path or DECL_RECORD).read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    if lines[0].split("	") != DECL_COLS:
        raise SystemExit("asm_decl.tsv: header must be %s" % ", ".join(DECL_COLS))
    rows = []
    for ln in lines[1:]:
        f = ln.split("	")
        if len(f) != len(DECL_COLS) or f[10] not in ("direct", "uniform") or not f[9].startswith("modify ["):
            raise SystemExit("asm_decl.tsv: bad row %r" % ln[:60])
        rows.append(dict(zip(DECL_COLS, f)))
    return rows


def decl_rollcall(orig: cid.Original, rows, include=None) -> list:
    """Problems: the record does not name exactly default_targets(), or the prototype in
    src/include does not carry the declaration the record decided."""
    want = default_targets(orig)
    have = [r["func"] for r in rows]
    out = ["missing %s" % t for t in want if t not in have]
    out += ["not a hand-assembly function C code calls: %s" % t for t in have if t not in want]
    out += ["duplicate %s" % t for t in set(have) if have.count(t) > 1]
    include = include or build_fd2.SRC / "include"
    for r in rows:
        if r["func"] not in want:
            continue
        text = header_of(include, r["func"]).read_bytes().decode("latin-1")
        if "#pragma aux %s %s;" % (r["func"], r["declaration"]) not in text:
            out.append("%s: src/include does not say %s" % (r["func"], r["declaration"]))
    return out


def default_targets(orig: cid.Original):
    import noprobe
    asm = [r[0] for r in noprobe.read_record() if r[1] == "asm"]
    probe = set(noprobe.probed(orig))
    return [t for t in asm if any(c in probe for c in callers(orig, t))]


def each(orig: cid.Original, targets, build: bool) -> int:
    import noprobe
    probe = set(noprobe.probed(orig))
    who = {t: [c for c in callers(orig, t) if c in probe] for t in targets}
    base_tree = EACH_DIR / "BASE"
    out = EACH_DIR / "build"
    files = build_fd2.src_obj_list(base_tree) if base_tree.is_dir() else None
    if build:
        if EACH_DIR.exists():
            shutil.rmtree(EACH_DIR)
        cc.copy_src(base_tree)
        files = build_fd2.src_obj_list(base_tree)
        jobs = [("%sBASE" % c, cc.COMPILERS[c], rel, stem, cc.letter_opts(c, rel))
                for c in SIDES for rel, stem in files]
        if not cc.run(jobs, cc.BUILD_VERSION, base_tree, out / "base"):
            raise SystemExit("the batch did not finish")
    if files is None:
        raise SystemExit("no build to read: run without --no-build")
    base, file_of = {}, {}
    for c in SIDES:
        base[c] = {}
        for rel, stem in files:
            obj, text = cc.result(out / "base", "%sBASE" % c, stem)
            if obj is None and cc.not_its_compiler(c, rel):
                continue                    # a vendor module of the other compiler
            if obj is None:
                raise SystemExit("%s did not compile: %s" % (rel, cc.errors(text)[:1]))
            fs = cid.object_functions(obj)
            base[c].update(fs)
            for n in fs:
                file_of[n] = (rel, stem)
    # which variants need their own build: every one that changes the headers
    plan = {}                               # (target index, variant) -> directory name
    had = {}
    for k, t in enumerate(targets):
        missing = [c for c in who[t] if c not in file_of]
        if missing:
            raise SystemExit("%s: no source file defines its callers %s" % (t, missing))
        text = header_of(base_tree / "include", t).read_bytes().decode("latin-1")
        had[t] = strip_modify(text, t)[1]
        for v in EACH:
            if v == "plain" and had[t] is None:
                continue                    # the unedited build is the plain variant
            if v == "aux_cdecl" and [r for r in (had[t] or []) if r not in CDECL_SET]:
                continue
            plan[(k, v)] = "T%02d%s" % (k, v[0].upper())
    if build:
        jobs = []
        for (k, v), d in sorted(plan.items()):
            t = targets[k]
            shutil.copytree(base_tree / "include", EACH_DIR / "trees" / d / "include")
            edit_one(EACH_DIR / "trees" / d / "include", v, t)
            for rel, stem in sorted({file_of[c] for c in who[t]}):
                dst = EACH_DIR / "trees" / d / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(base_tree / rel, dst)
                for c in SIDES:
                    jobs.append((c + d, cc.COMPILERS[c], d + "/" + rel, stem,
                                 cc.letter_opts(c, rel) + ["-i=%s\\include" % d]))
        if jobs and not cc.run(jobs, cc.BUILD_VERSION, EACH_DIR / "trees", out / "each"):
            raise SystemExit("the batch did not finish")
    rows = []
    for k, t in enumerate(targets):
        for n in who[t]:
            on = orig.code(n).norm()
            row = {"target": t, "caller": n}
            for c in SIDES:
                for v in EACH:
                    if (k, v) in plan:
                        obj, text = cc.result(out / "each", c + plan[(k, v)], file_of[n][1])
                        if obj is None:
                            raise SystemExit("%s %s %s did not compile: %s" % (t, v, file_of[n][0], cc.errors(text)[:1]))
                        code = cid.object_functions(obj)[n]
                    elif v == "plain":
                        code = base[c][n]
                    else:
                        code = None
                    row[c + "_" + v] = None if code is None else cid.distance(on, code.norm())
            rows.append(row)
    cols = ["target", "caller"] + [c + "_" + v for c in SIDES for v in EACH]
    tsv = cid.WORK / "asmdecl_each.tsv"
    tsv.write_text("\n".join(["\t".join(cols)] + ["\t".join("" if r[x] is None else str(r[x]) for x in cols)
                                                    for r in rows]) + "\n", encoding="utf-8")
    print("wrote %s (%d rows)" % (tsv, len(rows)))
    print("per target, callers' distance to the original: plain / modify [eax ebx ecx edx] / #pragma aux (cdecl);")
    print("then how many callers modify brings nearer, leaves the same, takes farther, and makes identical (plain -> modify)")
    print("%-46s %3s  %-22s %-14s  %-22s %-14s  %s" % ("target", "n", "WCC386", "", "WPP386", "", "the line it had"))
    tot = {}
    for t in targets:
        rs = [r for r in rows if r["target"] == t]
        cells = []
        for c in SIDES:
            s = {v: (sum(r[c + "_" + v] for r in rs) if all(r[c + "_" + v] is not None for r in rs) else None) for v in EACH}
            near = sum(r[c + "_modify"] < r[c + "_plain"] for r in rs)
            far = sum(r[c + "_modify"] > r[c + "_plain"] for r in rs)
            same = len(rs) - near - far
            z0 = sum(r[c + "_plain"] == 0 for r in rs)
            z1 = sum(r[c + "_modify"] == 0 for r in rs)
            for key, val in (("plain", s["plain"]), ("modify", s["modify"]), ("near", near), ("same", same), ("far", far), ("z0", z0), ("z1", z1)):
                tot[(c, key)] = tot.get((c, key), 0) + (val or 0)
            cells.append("%-22s %-14s" % ("%s/%s/%s" % (s["plain"], s["modify"], "-" if s["aux_cdecl"] is None else s["aux_cdecl"]),
                                          "+%d =%d -%d %d->%d" % (near, same, far, z0, z1)))
        print("%-46s %3d  %s  %s  %s" % (t, len(rs), cells[0], cells[1], "-" if had[t] is None else "[%s]" % " ".join(had[t])))
    print("%-46s %3d  %s" % ("TOTAL (a caller of k targets counts k times)", len(rows), "  ".join(
        "%-22s %-14s" % ("%d/%d" % (tot[(c, "plain")], tot[(c, "modify")]),
                         "+%d =%d -%d %d->%d" % tuple(tot[(c, x)] for x in ("near", "same", "far", "z0", "z1"))) for c in SIDES)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="*")
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--each", action="store_true", help="one experiment per target")
    ap.add_argument("--rollcall", action="store_true",
                    help="data/asm_decl.tsv names every such function and src/include carries its declaration")
    a = ap.parse_args()
    orig = cid.Original()
    if a.rollcall:
        bad = decl_rollcall(orig, read_decl_record())
        for b in bad:
            print(b)
        print("failures %d" % len(bad))
        return 1 if bad else 0
    if a.each:
        return each(orig, a.targets or default_targets(orig), not a.no_build)
    if not a.targets:
        ap.error("name the targets")
    who = {t: callers(orig, t) for t in a.targets}
    out = WORKDIR / "build"
    trees = {}
    for k, v in enumerate(VARIANTS):
        tree = WORKDIR / ("src_%d" % k)
        trees[v] = tree
        if a.no_build:
            continue
        cc.copy_src(tree)
        edit_tree(tree, v, a.targets)
        jobs = [("%sV%d" % (c, k), cc.COMPILERS[c], rel, stem, cc.letter_opts(c, rel))
                for c in SIDES for rel, stem in build_fd2.src_obj_list(tree)]
        if not cc.run(jobs, cc.BUILD_VERSION, tree, out):
            raise SystemExit("the batch did not finish")
    built = {}
    failed = []
    for k, v in enumerate(VARIANTS):
        for c in SIDES:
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
                                                                          for c in SIDES for v in VARIANTS)))
        tot = {}
        for n in who[t]:
            on = orig.code(n).norm()
            cells = []
            for c in SIDES:
                for v in VARIANTS:
                    code = built[(v, c)].get(n)
                    d = None if code is None else cid.distance(on, code.norm())
                    cells.append("NA" if d is None else str(d))
                    if d is not None:
                        tot[(c, v)] = tot.get((c, v), 0) + d
            print("%-52s %s" % (n, "  ".join("%13s" % x for x in cells)))
        print("%-52s %s" % ("TOTAL", "  ".join("%13s" % tot.get((c, v), "NA") for c in SIDES for v in VARIANTS)))
    for f in failed:
        print("did not compile:", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())

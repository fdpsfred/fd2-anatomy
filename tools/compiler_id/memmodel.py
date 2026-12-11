"""The memory model (-ms small, -mf flat) of the original's compiled game functions.

    python tools/compiler_id/memmodel.py micro    micro/model.c under both compilers with no -m
                                                  option, -ms and -mf, alone and with -oi
    python tools/compiler_id/memmodel.py matrix   micro/model.c under -ms plus each option set of
                                                  micro.py: which remove the ES loads
    python tools/compiler_id/memmodel.py orig     the same observables in the original

micro prints, per compiler and option set: whether the object built with no -m option is byte
for byte the -mf one; each object's segments, groups and requested libraries; the public data
symbols and unnamed leading bytes the compiler put in _TEXT; and per function the string
instructions, the instructions that load ES, the distance between the -ms and -mf instruction
sequences, and the segments its data fixups point to under each model. A function whose end the
compiler merged with another's shows the string instruction only where the shared end stands;
the ES load stays in each function's own part.

orig prints, for every game function of the Ghidra snapshot that data/no_probe.tsv does not judge
hand-written assembly: the string instructions, the instructions that load ES, and the fixups
outside call and jump operands that point into the code object. Then the same count of ES loads
over every other function of the snapshot (CRT, sound library, hand assembly), for contrast.

The tool prints evidence only; what it means is the reader's judgement
(rebuild_info/original_compiler.md). Compiles inside DOSBox-X (compile.py); objects in
workspace/compiler_id/memmodel/.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

import cid
import compile as cc
import noprobe
import omf

NAME = "model"
OUT = cid.WORK / "memmodel"
MODELS = [("D", []), ("S", ["-ms"]), ("F", ["-mf"])]     # D: no -m option
EXTRAS = [[], ["-oi"]]
STRING_INSN = re.compile(r"(movs|stos|cmps|scas|lods)[bwd]$")


def base_flags() -> str:
    """The flags of the game's files in the build (micro.base_flags) without a memory model
    option: each experiment names the model itself."""
    import micro as mi
    return " ".join(f for f in mi.base_flags().split() if not f.startswith("-m"))


def tag(compiler: str, model: str, k: int) -> str:
    return "%s%s%d" % (compiler, model, k)


def string_forms(code: cid.Code):
    """Texts of the string instructions (with their repeat prefix, without operands)."""
    return [i.mnemonic for i in code.insns() if STRING_INSN.match(i.mnemonic.split()[-1])]


def es_loads(code: cid.Code):
    """Texts of the instructions that write the ES register."""
    out = []
    for i in code.insns():
        if (i.mnemonic == "mov" and i.op_str.startswith("es,")) or \
                (i.mnemonic == "pop" and i.op_str == "es") or i.mnemonic == "les":
            out.append("%s %s" % (i.mnemonic, i.op_str))
    return out


def table_start(o: omf.Obj, si: int, end: int) -> int:
    """Where the jump table at the end of a symbol's range begins (end when there is none): the
    compiler puts a switch's table in front of the next function, as consecutive 4-byte fields,
    each with a fixup to an address of the same code segment."""
    name = o.segs[si].name
    slots = {f.off for f in o.fixups if f.seg == si and f.width == 4 and not f.self_relative
             and f.kind == "seg" and f.target == name}
    start = end
    while start - 4 in slots:
        start -= 4
    return start


def function_name(public: str):
    """'m_x' of a public symbol of micro/model.c that is a function, else None."""
    m = re.match(r"(?:W\?)?(m_\w+?)(?:\$|$)", public)
    return m.group(1) if m else None


def object_view(path):
    """(Obj, {function: (Code, [segment each data fixup points to])}, [public data symbols in
    _TEXT], bytes of _TEXT in front of its first public symbol)."""
    o = omf.parse(path)
    si = o.seg_index("_TEXT")
    seg = o.segs[si]
    marks = sorted((off, name) for k, off, name in o.publics if k == si)
    home = {name: o.segs[k].name for k, off, name in o.publics}
    ends = [off for off, _ in marks[1:]] + [seg.length]
    moved = omf.displaced(o, "_TEXT", {name: (off, end) for (off, name), end in zip(marks, ends)
                                       if function_name(name) is not None})
    if moved:       # a function is taken to run from its symbol to the next one
        raise SystemExit("%s: code laid out away from its function's symbol: %s" % (path, moved))
    funcs, data = {}, []
    for (off, name), end in zip(marks, ends):
        fn = function_name(name)
        if fn is None:
            data.append(name)
            continue
        table = table_start(o, si, end)
        if table < end:             # the padding in front of the table (NOP, MOV EAX,EAX) is
            ends = [i.address + i.size for i in cid.MD.disasm(bytes(seg.data[off:table]), off)
                    if i.mnemonic in ("ret", "jmp")]        # not the function's: it ends in RET or JMP
            end = ends[-1] if ends else table
        inside = [f for f in o.fixups if f.seg == si and off <= f.off < end]
        refs = [f.target if f.kind in ("seg", "grp") else home.get(f.target, "(extern)")
                for f in inside if not f.self_relative]
        funcs[fn] = (cid.Code(seg.data[off:end], 0, [f.off - off for f in inside]), refs)
    return o, funcs, data, (marks[0][0] if marks else seg.length)


def build_micro() -> None:
    jobs = [(tag(c, m, k), cc.COMPILERS[c], NAME + ".c", NAME, mopt + extra)
            for c in "CP" for m, mopt in MODELS for k, extra in enumerate(EXTRAS)]
    if not cc.run(jobs, cc.BUILD_VERSION, cid.HERE / "micro", OUT, cf=base_flags()):
        raise SystemExit("the batch did not finish")


def micro_views(c: str, k: int) -> dict:
    """{model letter: (object path, object_view of it)} of one compiler and option set."""
    views = {}
    for m, _ in MODELS:
        obj, text = cc.result(OUT, tag(c, m, k), NAME)
        if obj is None:
            raise SystemExit("%s did not compile:\n%s" % (tag(c, m, k), text))
        views[m] = (obj, object_view(obj))
    return views


def micro(no_build: bool) -> int:
    if not no_build:
        build_micro()
    for c in "CP":
        for k, extra in enumerate(EXTRAS):
            views = micro_views(c, k)
            print("== %s, %s %s" % (cc.COMPILERS[c], base_flags(), " ".join(extra)))
            same = views["D"][0].read_bytes() == views["F"][0].read_bytes()
            print("no -m option and -mf give the same object file: %s" % ("yes" if same else "NO"))
            for m, label in (("S", "-ms"), ("F", "-mf")):
                o, funcs, data, lead = views[m][1]
                print("%s: segments %s; groups %s; libraries %s" % (
                    label, ", ".join("%s %d" % (s.name, s.length) for s in o.segs if s),
                    " ".join(str(g) for g in o.groups[1:]), " ".join(o.libs)))
                print("%s: data in _TEXT: %d bytes in front of the first symbol; public data symbols %s"
                      % (label, lead, " ".join(data) or "(none)"))
            fs, ff = views["S"][1][1], views["F"][1][1]
            if list(fs) != list(ff):
                raise SystemExit("the two models' objects do not have the same functions")
            print("%-16s %-22s %-28s %-8s %4s  %-22s %s" % (
                "function", "string instructions", "ES loads -ms", "-mf", "dist", "data -ms", "data -mf"))
            for fn in fs:
                (cs, rs), (cf, rf) = fs[fn], ff[fn]
                forms = string_forms(cs)
                if forms != string_forms(cf):
                    forms = forms + ["| -mf:"] + string_forms(cf)
                print("%-16s %-22s %-28s %-8s %4d  %-22s %s" % (
                    fn, " ".join("%s x%d" % kv for kv in Counter(forms).items()) or "-",
                    "; ".join(es_loads(cs)) or "-", "; ".join(es_loads(cf)) or "-",
                    cid.distance(cs.norm(), cf.norm()),
                    " ".join(sorted(set(rs))) or "-", " ".join(sorted(set(rf))) or "-"))
            print()
    return 0


def matrix() -> int:
    """micro/model.c under -ms plus every option set of micro.MATRIX: the option sets under which
    no function loads ES."""
    import micro as mi
    out = OUT / "matrix"
    base = base_flags() + " -ms"
    jobs = [(mi.tag(c, cc.BUILD_VERSION, k), cc.COMPILERS[c], NAME + ".c", NAME, extra)
            for c in "CP" for k, extra in enumerate(mi.MATRIX)]
    if not cc.run(jobs, cc.BUILD_VERSION, cid.HERE / "micro", out, cf=base):
        raise SystemExit("the batch did not finish")
    for c in "CP":
        print("== %s, %s plus each option set: functions that load ES" % (cc.COMPILERS[c], base))
        for k, extra in enumerate(mi.MATRIX):
            obj, text = cc.result(out, mi.tag(c, cc.BUILD_VERSION, k), NAME)
            if obj is None:
                print("%-12s did not compile: %s" % (" ".join(extra) or "(none)", "; ".join(cc.errors(text)[:1])))
                continue
            try:
                funcs = object_view(obj)[1]
            except omf.OmfError as e:       # WPP386 -d2 / -d3: debugging records omf.py does not read
                print("%-12s not read: %s" % (" ".join(extra), str(e).split(": ", 1)[1]))
                continue
            n = sum(1 for code, _ in funcs.values() if es_loads(code))
            print("%-12s %2d of %d%s" % (" ".join(extra) or "(none)", n, len(funcs), "" if n else "   <-- none"))
    return 0


def hand_assembly() -> set:
    """The functions data/no_probe.tsv judges hand-written assembly."""
    return {func for func, verdict, _ in noprobe.read_record() if verdict == "asm"}


def code_fixups(orig: cid.Original, code: cid.Code):
    """Addresses of the fixups of the function that point into the executable object and are
    not the operand of a call or jump."""
    code_obj = orig.img.obj_of(code.base)
    out = []
    for i in code.insns():
        if i.mnemonic == "call" or i.mnemonic.startswith("j"):
            continue
        for off in code.fix:
            a = code.addr(off)
            if i.address <= a < i.address + i.size and orig.img.obj_of(orig.img.fix[a]) is code_obj:
                out.append(a)
    return out


def scan_original(orig: cid.Original):
    """([(name, string instructions, ES loads, data fixups into the code object)] of every game
    function that is not hand-written assembly, in address order; {name: number of ES loads} of
    the snapshot's other functions that have any)."""
    asm = hand_assembly()
    games = [n for n in orig.game_functions() if n not in asm]
    rows = []
    for n in games:
        code = orig.code(n)
        if not code.decoded_all():
            raise SystemExit("%s does not decode to its end" % n)
        rows.append((n, string_forms(code), es_loads(code), code_fixups(orig, code)))
    others = {}
    for n in sorted(set(orig.funcs) - set(games), key=lambda x: orig.funcs[x][0]):
        k = len(es_loads(orig.code(n)))
        if k:
            others[n] = k
    return rows, others


def original() -> int:
    orig = cid.Original()
    rows, others = scan_original(orig)
    forms_all = Counter()
    print("%-8s %-52s %-40s %s" % ("address", "function", "string instructions", "ES loads"))
    for n, forms, es, cfx in rows:
        forms_all.update(forms)
        if forms or es or cfx:
            print("%08x %-52s %-40s %s%s" % (
                orig.funcs[n][0], n, " ".join("%s x%d" % kv for kv in Counter(forms).items()) or "-",
                "; ".join(es) or "-",
                "  data fixups into the code object: " + " ".join("%x" % a for a in cfx) if cfx else ""))
    print("\ncompiled game functions: %d; with string instructions: %d; that load ES: %d; "
          "fixups into the code object outside calls and jumps: %d"
          % (len(rows), sum(1 for r in rows if r[1]), sum(1 for r in rows if r[2]),
             sum(len(r[3]) for r in rows)))
    print("string instructions: %s" % ", ".join("%s x%d" % kv for kv in sorted(forms_all.items())))
    print("ES loads in the other functions (hand assembly, CRT, sound library): %d in %d functions: %s"
          % (sum(others.values()), len(others), " ".join("%s x%d" % kv for kv in others.items())))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["micro", "matrix", "orig"])
    ap.add_argument("--no-build", action="store_true", help="micro: read the objects of the last run")
    a = ap.parse_args()
    return {"micro": lambda: micro(a.no_build), "matrix": matrix, "orig": original}[a.what]()


if __name__ == "__main__":
    sys.exit(main())

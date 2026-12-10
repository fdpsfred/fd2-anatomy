#!/usr/bin/env python3
"""proto_asmalign_auxsyntax_probe.py -- two #pragma aux questions about the build's compiler (WPP386 9.5a) for the
whole-body hand-assembly versions, measured with the production flags in DOSBox-X:

  1. comments: where a C comment (/* */ after a string, on its own line, spanning lines;
     //) or an assembler comment (';' inside the string) can go in a multi-line
     '#pragma aux f = \\' burst -- does it compile, and are the object bytes identical
     to the same burst without comments (a comment that swallows the next line or
     truncates silently shows up as a byte difference);
  2. burst length limit with symbol fixups: N one-byte NOPs plus k instructions of one
     form (FORMS: fixup-bearing ones -- mov eax,g / mov word ptr g,ax / dec word ptr g /
     call f2 / mov edi,g / call [ebx+g] / movzx ebx,word ptr g -- and, to separate the
     cost of an FF byte, non-fixup ones with an FF byte) at the start or the end of the
     burst, total aux bytes T -- which T compile, which report "too many bytes" (E447; E1142 under WCC386), which compile into
     other bytes than written (silent truncation); --mix: one fixup + 8 instructions of a
     non-fixup FF form + NOPs;
     plus fd2_tile_blit_24x24_solid_color written as one burst (a mnemonic transcription
     from the original disassembly, and the original bytes as db lines), compared with
     the original's bytes read from fd2_game_files/FD2.EXE at the address given with
     --orig (from Ghidra; nothing about the function is hardcoded but the transcription).

Compilation / disassembly: proto_asmalign_tailmerge_probe.compile_cases (the production compiler and flags,
DOSBox-X -silent, WDISASM in the same session).

Output (workspace/src_ghidra_refine/asmalign/auxsyntax/):
  gen|obj|out|dis/<case>.*   <--out, default report.txt> (per case: compile errors,
  function bytes, verdict)
  Limit case names: <form><s|e><k:02d><T:03d>; mix cases m<form>08<T:03d>.
Usage : python tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py [--orig ADDR:LEN]
            [--limits k,k,..] [--forms fs,..] [--mix f,..] [--range LO:HI] [--out NAME]
            [case ...]
        --orig 0x4DDD7:127  original function to compare the solid_color cases with
        --limits / --range  limit sweep: counts k and total aux byte range (inclusive)
        --forms             restrict the sweep to these <form><place> pairs (SWEEP)
        --out               report file name under auxsyntax/
        cases: comment and solid cases by name (default: all comment cases + solid cases
        when --orig is given + the limit sweep when --limits is given)
"""
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_asmalign_tailmerge_probe as tm  # noqa: E402  (compile_cases)
import proto_le_flatten as lf  # noqa: E402  (flatten: original LE as loaded)

WS = ROOT / "workspace" / "src_ghidra_refine" / "asmalign" / "auxsyntax"
ORIG_EXE = shared_cache.game_dir() / "FD2.EXE"
HEADER = '#include "common.h"\nuint32 g;\nvoid f2(void);\n'
MOD = "eax ecx edx"


def burst_src(raw_lines, fn="f"):
    """raw_lines: exact source lines of the burst body (strings, comments, continuations),
    put between '#pragma aux f_body = \\' and 'modify [...];'."""
    out = [HEADER + "extern void %s_body(void);" % fn, "#pragma aux %s_body = \\" % fn]
    out += raw_lines + ["    modify [%s];" % MOD, "#pragma off (check_stack)",
                        "void %s(void)" % fn, "{", "    %s_body();" % fn, "}"]
    return "\n".join(out) + "\n"


def q(s, tail=" \\"):
    return '    "%s"%s' % (s, tail)


# ---- 1. comments ---------------------------------------------------------------------
# reference burst: a db jump, a label used by a later jump, mnemonics
BASE = ["push ebp", "db 75h,0b2h", "L1: nop", "mov eax,ebx", "inc ecx", "jnz L1", "pop ebp"]


def with_line(idx, raw):
    """BASE as quoted lines, line idx replaced by the raw text(s) given."""
    out = [q(x) for x in BASE]
    out[idx:idx + 1] = raw if isinstance(raw, list) else [raw]
    return out


COMMENT_CASES = {
    "cbase": [q(x) for x in BASE],
    # C comment after the string, before the continuation backslash
    "cinl": with_line(1, '    "db 75h,0b2h" /* JNZ P1 */ \\'),
    # C comment after the backslash (backslash no longer ends the line)
    "cafterbs": with_line(1, '    "db 75h,0b2h" \\ /* JNZ P1 */'),
    # C comment on its own line, with / without backslash
    "cown": with_line(1, [q("db 75h,0b2h"), "    /* JNZ P1 */ \\"]),
    "cownnb": with_line(1, [q("db 75h,0b2h"), "    /* JNZ P1 */"]),
    # C comment spanning two lines, without / with a backslash inside
    "cspan": with_line(1, ['    "db 75h,0b2h" /* JNZ', "       P1 */ \\"]),
    "cspanb": with_line(1, ['    "db 75h,0b2h" /* JNZ \\', "       P1 */ \\"]),
    # C++ comment, without / with a trailing backslash (the latter splices the next line
    # into the comment)
    "ccpp": with_line(1, '    "db 75h,0b2h" // JNZ P1'),
    "ccppb": with_line(1, '    "db 75h,0b2h" // JNZ P1 \\'),
    # assembler comment inside the string
    "csemi": with_line(1, q("db 75h,0b2h ; JNZ P1")),
    "csemins": with_line(1, q("db 75h,0b2h;JNZ P1")),
    "csemilab": with_line(2, q("L1: nop ; loop head")),
    "csemimn": with_line(3, q("mov eax,ebx ; copy")),
    # ';' comment string followed by another string on the same line / the next line
    "csemi2": with_line(1, '    "db 75h,0b2h ; JNZ P1" "L1: nop" \\')[:2] + [q(x) for x in BASE[3:]],
    "csemiend": with_line(3, q("mov eax,ebx ;")),
    # ';' comment on the last string (before modify)
    "csemilst": [q(x) for x in BASE[:-1]] + [q("pop ebp ; restore")],
    # a label in a string of its own, and a label sharing its string with db
    "clabown": with_line(2, [q("L1:"), q("nop")]),
    "clabdb": with_line(2, q("L1: db 90h")),
}


# ---- 2. burst length limit with fixups -----------------------------------------------
FORMS = {"a": ("mov eax,dword ptr g", "a1 00 00 00 00"),
         "w": ("mov word ptr g,ax", "66 a3 00 00 00 00"),
         "d": ("dec word ptr g", "66 ff 0d 00 00 00 00"),
         "c": ("call f2", "e8 00 00 00 00"),
         "m": ("mov edi,dword ptr g", "8b 3d 00 00 00 00"),
         "x": ("call dword ptr [ebx+g]", "ff 93 00 00 00 00"),
         "z": ("movzx ebx,word ptr g", "0f b7 1d 00 00 00 00")}
FORMS.update({
    # no fixup: an FF opcode / an FF byte, to separate "fixup" from "FF opcode" costs
    "f": ("db 0ffh", "ff"),
    "g": ("inc dword ptr [eax]", "ff 00"),
    "h": ("or bh,bh", "08 ff"),
    "i": ("call dword ptr [ebx+4]", "ff 53 04"),
})
SWEEP = [("a", "s"), ("a", "e"), ("w", "s"), ("d", "s"), ("c", "s"), ("m", "s"), ("x", "s"),
         ("z", "s"), ("f", "s"), ("g", "s"), ("h", "s"), ("i", "s")]


def mix_case(extra_form, j, total):
    """One 'a' fixup instruction + j instructions of a non-fixup form (e.g. an FF byte)
    + NOPs, total aux bytes: does a non-fixup FF cost extra once a fixup is present?"""
    ins, hx = FORMS[extra_form]
    n = total - 5 - j * len(hx.split())
    if n < 0:
        return None
    lines = [FORMS["a"][0]] + [ins] * j + ["nop"] * n
    exp = FORMS["a"][1] + " " + (hx + " ") * j + "90 " * n + "c3"
    return burst_src([q(x) for x in lines]), bytes.fromhex(exp)


def limit_case(k, form, place, total):
    """total aux bytes = N NOPs + k fixup instructions of the form; place 's' / 'e' = the
    fixup instructions at the start / end. Returns (source, expected function bytes) or
    None when N would be negative."""
    ins, hx = FORMS[form]
    size = len(hx.split())
    n = total - k * size
    if n < 0:
        return None
    fx = [ins] * k
    lines = (fx + ["nop"] * n) if place == "s" else (["nop"] * n + fx)
    exp = ((hx + " ") * k + "90 " * n) if place == "s" else ("90 " * n + (hx + " ") * k)
    return burst_src([q(x) for x in lines]), bytes.fromhex(exp + "c3")


# ---- solid_color: transcription from the original disassembly --------------------------
# Watcom's inline assembler encodes reg,reg forms with the d=0 opcode and assembles a
# forward "jmp Label" near; the original carries the d=1 opcodes and short JMPs, so those
# instructions are written as db (bytes = the original's, shown in the Ghidra listing)
# and the JMPs as "jmp short".
SOLID = [
    "push ebp", "db 8bh,0ech", "push edi", "push esi", "push ebx",       # mov ebp,esp
    "mov esi,[ebp+8]", "mov edi,[ebp+0ch]", "mov edx,[ebp+10h]", "sub edx,18h",
    "db 33h,0c9h",                                                          # xor ecx,ecx
    "mov eax,[ebp+10h]", "db 8ah,0e0h",                                     # mov ah,al
    "mov bl,18h",
    "Lrow: mov bh,18h",
    "Lrun: lodsb", "db 8ah,0c8h", "shl cl,1", "jc Lhi", "shl cl,1", "jc Lalt",  # mov cl,al
    "shr cl,2", "inc cl", "db 2ah,0f9h", "lodsb", "db 8ah,0c4h", "rep stosb",   # sub bh,cl; mov al,ah
    "db 0ah,0ffh", "jnz Lrun", "jmp short Lend",                                # or bh,bh
    "Lalt: shr cl,2", "inc cl", "db 2ah,0f9h", "db 2ah,0f9h", "lodsb", "db 8ah,0c4h",
    "Lalt2: inc edi", "stosb", "loop Lalt2", "db 0ah,0ffh", "jnz Lrun", "jmp short Lend",
    "Lhi: shl cl,1", "jc Lskip", "shr cl,2", "inc cl", "db 2ah,0f9h",
    "Llit: lodsb", "db 8ah,0c4h", "stosb", "loop Llit", "db 0ah,0ffh", "jnz Lrun",
    "jmp short Lend",
    "Lskip: shr cl,2", "inc cl", "db 03h,0f9h", "db 2ah,0f9h", "db 0ah,0ffh", "jnz Lrun",  # add edi,ecx
    # a label cannot share its string with db (E1156): the label gets its own string
    "Lend:", "db 03h,0fah", "dec bl", "jnz Lrow",                               # add edi,edx
    "pop ebx", "pop esi", "pop edi", "pop ebp",
]


def solid_cases(orig):
    """orig: the original function's bytes (its own RET last). The burst carries all but
    the RET; the compiler adds it."""
    body = orig[:-1]
    cases = {"solidm": (burst_src([q(x) for x in SOLID], "solid"), orig)}
    for w in (8, 16):
        dbl = ["db " + ",".join("0%02xh" % b for b in body[i:i + w])
               for i in range(0, len(body), w)]
        cases["soldb%d" % w] = (burst_src([q(x) for x in dbl], "solid"), orig)
    return cases


# ---- listing -> bytes ----------------------------------------------------------------
def text_bytes(dis):
    """All bytes of the _TEXT segment of a WDISASM listing (continuation lines included)."""
    out, on = bytearray(), False
    for line in dis.splitlines():
        if line.startswith("Segment:"):
            on = " _TEXT " in line
            continue
        if not on:
            continue
        m = re.match(r"^ [0-9a-f]{4}  ", line) or re.match(r"^       (?=[0-9a-f]{2} )", line)
        if m:
            field = line[7:25].strip()
            if re.fullmatch(r"(?:[0-9a-f]{2} ?)+", field):
                out += bytes.fromhex(field)
    return bytes(out)


def errors(txt):
    return [l.strip() for l in txt.splitlines() if re.search(r"Error!|Warning!", l)]


def main():
    args = sys.argv[1:]
    orig = limits = None
    rng = (60, 132)
    forms = mixes = None
    out_name = "report.txt"
    names = []
    while args:
        a = args.pop(0)
        if a == "--orig":
            addr, ln = args.pop(0).split(":")
            img, _, _ = lf.flatten(ORIG_EXE.read_bytes())
            orig = bytes(img[int(addr, 16):int(addr, 16) + int(ln, 0)])
        elif a == "--limits":
            limits = [int(x) for x in args.pop(0).split(",")]
        elif a == "--out":
            out_name = args.pop(0)
        elif a == "--mix":
            mixes = args.pop(0).split(",")
        elif a == "--forms":
            forms = args.pop(0).split(",")
        elif a == "--range":
            lo, hi = args.pop(0).split(":")
            rng = (int(lo), int(hi))
        else:
            names.append(a)

    cases, expect, ref = {}, {}, {}
    for n, raw in COMMENT_CASES.items():
        cases[n] = (burst_src(raw), "")
        ref[n] = "cbase"
    if orig is not None:
        for n, (text, exp) in solid_cases(orig).items():
            cases[n] = (text, "")
            expect[n] = exp
    sweep = []
    if limits:
        for k in limits:
            for form, place in SWEEP:
                if forms and form + place not in forms:
                    continue
                for t in range(rng[0], rng[1] + 1):
                    c = limit_case(k, form, place, t)
                    if c is None:
                        continue
                    n = "%s%s%02d%03d" % (form, place, k, t)
                    cases[n], expect[n] = (c[0], ""), c[1]
                    sweep.append(n)
    if mixes:
        for ef in mixes:
            for t in range(rng[0], rng[1] + 1):
                c = mix_case(ef, 8, t)
                if c is None:
                    continue
                n = "m%s08%03d" % (ef, t)
                cases[n], expect[n] = (c[0], ""), c[1]
                sweep.append(n)
    if not names:
        names = list(COMMENT_CASES) + [n for n in cases if n.startswith("sol")] + sweep
    for n in names:
        if n not in cases:
            raise SystemExit("unknown case %s (solid cases need --orig, limit cases --limits)" % n)
    if "cbase" not in names and any(ref.get(n) for n in names):
        names = ["cbase"] + names

    res = tm.compile_cases(cases, names, WS)
    rep = []
    for i, n in enumerate(names, 1):
        txt, dis = res[n]
        got = text_bytes(dis) if dis else None
        if got is None:
            verdict = "NO OBJ"
        elif n in expect:
            verdict = "SAME as expected" if got == expect[n] else \
                "DIFFERENT (%d bytes, expected %d)" % (len(got), len(expect[n]))
        elif n in ref and n != ref[n]:
            base = res[ref[n]][1]
            verdict = "SAME as %s" % ref[n] if base and got == text_bytes(base) else \
                "DIFFERENT from %s" % ref[n]
        else:
            verdict = "reference"
        rep.append("%-10s %3d/%d  %s" % (n, i, len(names), verdict))
        rep += ["    " + e for e in errors(txt)]
        if got is not None and (n in COMMENT_CASES or n.startswith("sol")):
            rep.append("    bytes: " + got.hex(" "))
        if got is not None and n in expect and got != expect[n]:
            d = next((j for j in range(min(len(got), len(expect[n])))
                      if got[j] != expect[n][j]), min(len(got), len(expect[n])))
            rep.append("    first difference at +%d" % d)
    s = "\n".join(rep) + "\n"
    io.open(WS / out_name, "w", encoding="utf-8").write(s)
    print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""proto_asmalign_tailmerge_probe.py -- measure when the build's compiler for the game's files
(build_fd2.DEFAULT_CC, 9.5a) replaces the tail of one
function with a JMP into another function of the same source file that ends with the same
code (cross-jump / tail merge), for functions whose whole body is #pragma aux inline asm.

Every case is one generated source file holding two (or more) whole-body aux functions in
the style of proto_asmalign_build.py (check_stack off, the C body only calls the aux burst,
the compiler adds the final RET). The cases vary the length of the common tail, whether a
label starts it, whether it holds a backward rel8 jump into each function's own body, the
encoding of that jump (mnemonic or "db"), the function order and what lies between the two
functions, whether a global-symbol fixup or an aux burst boundary precedes the tail, the
same bytes spelled as mnemonics or "db", 'aborts' on the burst or on the function (the aux
then carries the RET) with a same-file caller, and extra compiler options. Some cases
rebuild the original's real tails (fd2_tile_blit_24x24_with_remap_table / _dimmed_grayscale:
FE CB 75 9B 5B 5E 5F 5D C3; the screen-block helpers: E8 03 00 00 00 61 5D C3) and the ANI
decoder pair that the prototype build saw merged (bodies imported from
proto_asmalign_build.py). Case names are DOS 8.3 file stems (<= 8 characters).

Compiler and flags: tools/fd2_build/build_fd2.py (DEFAULT_CC, cc_env_lines) plus the per-case extras, in
DOSBox-X (-silent); each .obj is disassembled with WDISASM in the same session. A source is
wrapped in extern "C" so that the listing shows C names. The script then reports,
per function, its size and every JMP whose target lies outside the function (the merge
evidence); whether a case merged is read off that report, nothing is decided here.

Output (workspace/src_ghidra_refine/asmalign/tailmerge/):
  gen/<case>.c   obj/<case>.obj   out/<case>.txt (the compiler's console)   dis/<case>.asm
  out/help.txt   the compiler's option summary (run without arguments) (case "help")
  report.txt     per-case function sizes and cross-function jumps (also printed)
Usage : python tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py [case ...]
        python tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py --list
"""
import io
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import build_fd2  # noqa: E402  (DEFAULT_CC, cc_env_lines, WATCOM, SRC, LIBS)
import proto_asmalign_build as pab  # noqa: E402  (ANI decoder bodies, rle_chunk)

WS = ROOT / "workspace" / "src_ghidra_refine" / "asmalign" / "tailmerge"
CC = build_fd2.DEFAULT_CC

HEADER = '#include "common.h"\n'
MOD = "eax ecx edx"
PUSHES = ["push ebp", "mov ebp,esp", "push edi", "push esi", "push ebx"]
POPS = ["pop ebx", "pop esi", "pop edi", "pop ebp"]
# one-byte instructions without stack effect, cycled as filler of the common tail
FILL = ["nop", "cld", "clc", "stc", "cmc", "cwde", "lahf", "sahf"]


def aux_fn(fn, lines, modify=MOD, decl=""):
    """Whole-body aux function: burst <fn>_body + C body that only calls it."""
    b = fn + "_body"
    out = ["extern void %s(void);" % b, "#pragma aux %s = \\" % b]
    out += ['    "%s" \\' % s for s in lines]
    out.append("    modify [%s];" % modify)
    if decl:
        out += ["void %s(void);" % fn, decl]      # WPP386: the prototype before the function's pragma
    out += ["#pragma off (check_stack)", "void %s(void)" % fn, "{", "    %s();" % b, "}",
            "#pragma on (check_stack)"]
    return "\n".join(out)


def tail_bytes(n):
    """Common tail of n object bytes including the compiler's RET: n-1 aux bytes,
    ending with the four pops when there is room."""
    k = n - 1
    pops = POPS[-k:] if k < 4 else POPS
    fill = [FILL[i % len(FILL)] for i in range(max(0, k - 4))]
    return fill + (pops if k > 0 else [])


def pair(n, label, label_b_only=False):
    """fa / fb: same push prologue, one distinct byte (inc eax / inc ecx), then the
    n-byte common tail; label: a label starts the tail."""
    fns = []
    for fn, d, lab in (("fa", "inc eax", "La"), ("fb", "inc ecx", "Lb")):
        t = tail_bytes(n)
        if label and (fn == "fb" or not label_b_only) and t:
            t = ["%s: %s" % (lab, t[0])] + t[1:]
        fns.append((fn, PUSHES + [d] + t))
    return fns


def back(k, db=False, lab_tail=False):
    """Common tail = k filler + dec bl + jnz Lrow + 4 pops + RET (k + 9 bytes), Lrow on
    the distinct byte, i.e. the rel8 jump goes back into each function's own part.
    db: the jnz written as "db 75h,<rel8>"."""
    fns = []
    for fn, d in (("fa", "inc eax"), ("fb", "inc ecx")):
        t = [FILL[i % len(FILL)] for i in range(k)] + ["dec bl"]
        if lab_tail:
            t[0] = "T%s: %s" % (fn, t[0])
        rel = -(1 + k + 2 + 2) & 0xFF
        j = "db 75h,0%02xh" % rel if db else "jnz R%s" % fn
        fns.append((fn, PUSHES + ["R%s: %s" % (fn, d)] + t + [j] + POPS))
    return fns


def real9(db=False):
    """The original pair 0x4DD52 fd2_tile_blit_24x24_with_remap_table / 0x4DE56
    fd2_tile_blit_24x24_dimmed_grayscale, shape of the end: row label far back, a label
    on ADD EDI,EDX / ADD EDI,EBP (the only differing instruction), DEC BL, JNZ row
    (rel8 0x9B), pops, RET. The row loop's inner code is stood in by 94 NOPs so the
    displacement is the original's 0x9B."""
    fns = []
    for fn, add in (("fa", "add edi,edx"), ("fb", "add edi,ebp")):
        j = "db 75h,9bh" if db else "jnz W%s" % fn
        fns.append((fn, PUSHES + ["W%s: mov bh,18h" % fn] + ["nop"] * 93 +
                    ["E%s: %s" % (fn, add), "dec bl", j] + POPS))
    return fns


def real8(form):
    """Screen-block helpers (e.g. 0x4E92C, 0x4E96F): ... CALL <routine right after the
    RET>; POPAD; POP EBP; RET. form 'db': CALL as db E8 03 00 00 00; 'sym': CALL to the
    following C function by name (fixup)."""
    fns = []
    for fn, d in (("fa", "mov esi,[ebp+8]"), ("fb", "mov edi,[ebp+8]")):
        c = "db 0e8h,3,0,0,0" if form == "db" else "call %s_sub" % fn
        fns.append((fn, ["push ebp", "mov ebp,esp", "pushad", d, c, "popad", "pop ebp"]))
        fns.append((fn + "_sub", ["mov al,[esi]", "stosb"]))
    return fns


def ref(n, pre_common=0, db_in_b=False, mixj=False):
    """Label at the start of the n-byte common tail, referenced by a forward JZ from each
    function's own part (inc eax / inc ecx on both sides of the JZ). pre_common: that
    many common one-byte instructions between the distinct byte and the label.
    db_in_b: fb spells its first tail pop as db (same bytes, other spelling)."""
    fns = []
    for fn, d in (("fa", "inc eax"), ("fb", "inc ecx")):
        t = tail_bytes(n)
        if db_in_b and fn == "fb":
            t = [("db %02xh" % (0x5B, 0x5E, 0x5F, 0x5D)[POPS.index(x)]
                  if x in POPS and x == t[-min(4, len(t))] else x) for x in t]
        t = ["K%s: %s" % (fn, t[0])] + t[1:]
        fns.append((fn, PUSHES + [d, "jz K%s" % fn, d] + ["nop"] * pre_common + t))
    return fns


def loop(k, jdb_in_b=False):
    """Label at the start of the common tail, referenced by the tail's own backward
    jump: K: k filler; dec bl; jnz K; 4 pops; RET (k + 9 bytes). jdb_in_b: fb writes
    the jnz as db (same bytes, no label reference) -- fb then has no referenced label."""
    fns = []
    for fn, d in (("fa", "inc eax"), ("fb", "inc ecx")):
        t = [FILL[i % len(FILL)] for i in range(k)] + ["dec bl"]
        t = ["K%s: %s" % (fn, t[0])] + t[1:]
        rel = -(k + 2 + 2) & 0xFF
        j = "db 75h,0%02xh" % rel if (jdb_in_b and fn == "fb") else "jnz K%s" % fn
        fns.append((fn, PUSHES + [d] + t + [j] + POPS))
    return fns


def real9_ref(at_dec=False):
    """real9 with the end label referenced, as in the original (the row loop's inner
    JMPs go to it; stood in by one JZ in place of two NOPs). at_dec: the referenced
    label sits on DEC BL instead (start of the 9 common bytes) -- not the original
    shape, it isolates the label position."""
    fns = []
    for fn, add in (("fa", "add edi,edx"), ("fb", "add edi,ebp")):
        e = "E%s" % fn
        body = (PUSHES + ["W%s: mov bh,18h" % fn, "jz %s" % e] + ["nop"] * 91)
        body += ([add, "%s: dec bl" % e] if at_dec else ["%s: %s" % (e, add), "dec bl"])
        fns.append((fn, body + ["jnz W%s" % fn] + POPS))
    return fns


def ani_db_pair():
    """The ANI pair with every internal jump written as db (displacements of the
    mnemonic build's listing) and no labels."""
    out = []
    for f in ani_pair():
        lines, seen_jmp = [], 0
        for x in f[1]:
            x = re.sub(r"^[QR](0|lit|end): ", "", x)
            if re.match(r"jz [QR]end$", x):
                x = "db 74h,2dh"
            elif re.match(r"jnz [QR]lit$", x):
                x = "db 75h,19h"
            elif re.match(r"jmp short [QR]0$", x):
                x = ("db 0ebh,0d3h", "db 0ebh,0ceh")[seen_jmp]
                seen_jmp += 1
            out_l = x
            lines.append(out_l)
        out.append((f[0], lines) + tuple(f[2:]))
    return out


FIX_GLOBALS = "uint32 g_a;\nuint32 g_b;\n"


def fix(n, same=False, lead=None, after=None):
    """The n-byte common tail follows an instruction with a symbol fixup
    (mov eax,dword ptr g_a / g_b; same: both g_a). lead: a distinct one-byte
    instruction pair (fa, fb) placed between the fixup instruction and the tail, so
    the bytes after the last fixup are not identical as a whole. after: instructions
    put right after the fixup in both (e.g. a common prefix)."""
    fns = []
    for i, (fn, g) in enumerate((("fa", "g_a"), ("fb", "g_a" if same else "g_b"))):
        body = PUSHES + ["inc e%sx" % "ac"[i], "mov eax,dword ptr %s" % g]
        body += list(after or [])
        if lead:
            body.append(lead[i])
        fns.append((fn, body + tail_bytes(n)))
    return fns


def fix_back(db):
    """real9's 9 common bytes (DEC BL; JNZ back; 4 pops; RET) right after a fixup,
    the JNZ going back across the fixup into each function's own part (mnemonic with
    a label, or db 75h,<rel8>)."""
    fns = []
    for i, (fn, g) in enumerate((("fa", "g_a"), ("fb", "g_b"))):
        j = "db 75h,0f3h" if db else "jnz R%s" % fn     # -(1 + 6 + 2 + 2)
        fns.append((fn, PUSHES + ["R%s: inc e%sx" % (fn, "ac"[i]),
                                  "mov eax,dword ptr %s" % g, "dec bl", j] + POPS))
    return fns


def fix_tail(tails, pre=("inc eax", "inc ecx"), g=("g_a", "g_b")):
    """Common part right after a fixup instruction, given explicitly per function
    (tails[0] for fa, tails[1] for fb): pre = the instructions before the fixup
    instruction, g = the symbol each one references."""
    fns = []
    for i, fn in enumerate(("fa", "fb")):
        p = pre[i] if isinstance(pre[i], list) else [pre[i]]
        fns.append((fn, PUSHES + p + ["mov eax,dword ptr %s" % g[i]] + tails[i]))
    return fns


def burst(n):
    """Two aux bursts per function: burst 1 distinct (inc eax / inc ecx), burst 2 the
    common n-byte tail (n-1 aux bytes + the compiler's RET); no fixup anywhere."""
    def one(name, lines):
        return "\n".join(["extern void %s(void);" % name, "#pragma aux %s = \\" % name] +
                         ['    "%s" \\' % x for x in lines] + ["    modify [%s];" % MOD])
    out = []
    for fn, d in (("fa", "inc eax"), ("fb", "inc ecx")):
        out.append(one(fn + "_b1", PUSHES + [d]))
        out.append(one(fn + "_b2", tail_bytes(n)))
        out += ["#pragma off (check_stack)", "void %s(void)" % fn, "{", "    %s_b1();" % fn,
                "    %s_b2();" % fn, "}", "#pragma on (check_stack)"]
    return HEADER + "\n".join(out) + "\n"


def multi(fns, prefix=""):
    """fns: [(name, [burst lines, ...], decl)] -- each function's C body calls its bursts
    back to back; decl (may be "") is put right before the definition."""
    out = [HEADER + prefix]
    for fn, bursts, decl in fns:
        for i, lines in enumerate(bursts):
            out += ["extern void %s_b%d(void);" % (fn, i), "#pragma aux %s_b%d = \\" % (fn, i)]
            out += ['    "%s" \\' % x for x in lines] + ["    modify [%s];" % MOD]
        if decl:
            out += ["void %s(void);" % fn, decl]
        out += ["#pragma off (check_stack)", "void %s(void)" % fn, "{"]
        out += ["    %s_b%d();" % (fn, i) for i in range(len(bursts))]
        out += ["}", "#pragma on (check_stack)"]
    return "\n".join(out) + "\n"


def split8(fixup):
    """8 common bytes (nop cld clc | 4 pops | RET) split into two bursts of 3 and 4 aux
    bytes, each under the 6-byte unit seen to merge; fixup: a global load ends the
    distinct part (else a burst boundary does)."""
    fns = []
    for fn, d, g in (("fa", "inc eax", "g_a"), ("fb", "inc ecx", "g_b")):
        first = PUSHES + [d] + (["mov eax,dword ptr %s" % g] if fixup else [])
        fns.append((fn, [first, ["nop", "cld", "clc"], list(POPS)], ""))
    return fns


def aborts(n):
    """fix(n) shape, but the aux burst carries its own RET and the function is declared
    '#pragma aux <fn> aborts' so the compiler emits no RET of its own."""
    fns = []
    for i, (fn, g) in enumerate((("fa", "g_a"), ("fb", "g_b"))):
        body = PUSHES + ["inc e%sx" % "ac"[i], "mov eax,dword ptr %s" % g] + tail_bytes(n) + ["ret"]
        fns.append((fn, [body], "#pragma aux %s aborts;" % fn))
    return fns


CALLER = """uint32 caller_%(fn)s(void)
{
    %(fn)s();
    g_b = g_a + 3;
    return g_b * 5;
}"""


def abort_burst(fns_body, value=False, caller=None, fn_aborts=False, prefix=FIX_GLOBALS,
                plain=False, reset=None):
    """fns_body: [(fn, lines)] whose lines end with the function's own RET. The aux burst
    is declared 'aborts' (so the compiler adds no RET after it); the function itself is
    an ordinary declaration unless fn_aborts (then '#pragma aux <fn> aborts' instead and
    the burst is plain). value: uint32 functions, burst 'value [eax]', C body
    'return <burst>();'. caller: name of a function that gets a same-file C caller.
    plain: neither is declared aborts (reference listing for the same text).
    reset: a pragma line put after the definition (before the same-file caller), tried as
    a way to give later callers back an ordinary returning declaration."""
    out = [HEADER + prefix]
    for fn, lines in fns_body:
        b = fn + "_body"
        t = "uint32" if value else "void"
        out += ["extern %s %s(void);" % (t, b), "#pragma aux %s = \\" % b]
        out += ['    "%s" \\' % x for x in lines]
        out += (["    value [eax] \\"] if value else [])
        out += ["    modify [%s]%s;" % (MOD, "" if (fn_aborts or plain) else " aborts")]
        if fn_aborts:
            out.append("%s %s(void);\n#pragma aux %s aborts;" % (t, fn, fn))
        out += ["#pragma off (check_stack)", "%s %s(void)" % (t, fn), "{",
                ("    return %s();" if value else "    %s();") % b, "}",
                "#pragma on (check_stack)"]
        if reset:
            out.append(reset % {"fn": fn})
        if caller == fn:
            out.append(CALLER % {"fn": fn})
    return "\n".join(out) + "\n"


def fix_lines(n):
    return [(fn, PUSHES + ["inc e%sx" % "ac"[i], "mov eax,dword ptr %s" % g] + tail_bytes(n)
             + ["ret"]) for i, (fn, g) in enumerate((("fa", "g_a"), ("fb", "g_b")))]


def real8_real(form):
    """The three screen-block helpers whose end is CALL <next routine>; POPAD; POP EBP;
    RET, transcribed from the original (0x4E92C fd2_restore_screen_block_from_buffer,
    0x4E96F fd2_save_screen_block_to_buffer, 0x4E9E4 fd2_blit_sprite_with_stride_setup;
    their globals 0x627B4 / 0x627B6 / 0x627A3 stood in by g_w / g_h / g_s), each followed
    by a distinct stand-in for the routine it calls. form 'db': CALL as db E8 03 00 00 00;
    'sym': CALL to the stand-in by name."""
    def call(sub):
        return "db 0e8h,3,0,0,0" if form == "db" else "call " + sub
    head = ["push ebp", "mov ebp,esp", "pushad"]
    tail = ["popad", "pop ebp"]
    return [
        ("restore_blk", head + ["mov esi,[ebp+8]", "lodsw", "mov word ptr g_w,ax", "lodsw",
                                "mov word ptr g_h,ax", "mov edi,[ebp+0ch]", "lodsd",
                                "add edi,eax", "mov ebp,[ebp+10h]", call("restore_sub")] + tail),
        ("restore_sub", ["mov al,[esi]", "stosb"]),
        ("save_blk", head + ["mov edi,[ebp+8]", "mov eax,[ebp+0ch]", "mov word ptr g_w,ax",
                             "stosw", "mov eax,[ebp+10h]", "mov word ptr g_h,ax", "stosw",
                             "mov esi,[ebp+14h]", "mov eax,[ebp+18h]", "stosd", "add esi,eax",
                             "mov ebp,[ebp+1ch]", call("save_sub")] + tail),
        ("save_sub", ["mov al,[edi]", "lodsb"]),
        ("stride_blk", head + ["mov edi,[ebp+8]", "mov esi,[ebp+0ch]", "mov eax,[ebp+10h]",
                               "mov word ptr g_s,ax", call("stride_sub")] + tail),
        ("stride_sub", ["mov al,[ebx]", "movsb"]),
    ]


R8_GLOBALS = "".join(x + ";\n" for x in (
    "uint16 g_w", "uint16 g_h", "uint16 g_s",
    "void restore_sub(void)", "void save_sub(void)", "void stride_sub(void)"))


def real8_fix(form):
    """Screen-block helper shape with its global store, as 0x4E9E4
    fd2_blit_sprite_with_stride_setup: mov [global],ax; CALL; POPAD; POP EBP; RET.
    form 'db': CALL as db E8 03 00 00 00 (8 bytes after the store's fixup);
    'sym': CALL by name (fixup on the CALL; 3 bytes after it)."""
    fns = []
    for fn, g, d in (("fa", "g_a", "mov esi,[ebp+8]"), ("fb", "g_b", "mov edi,[ebp+8]")):
        c = "db 0e8h,3,0,0,0" if form == "db" else "call %s_sub" % fn
        fns.append((fn, ["push ebp", "mov ebp,esp", "pushad", d,
                         "mov word ptr %s,ax" % g, c, "popad", "pop ebp"]))
        fns.append((fn + "_sub", ["mov al,[esi]", d.replace("[ebp+8]", "eax"), "stosb"]))
    return fns


SUB_PROTOS = "void fa_sub(void);\nvoid fb_sub(void);\n"
ANI_GLOBALS ="uint32 %s;\nuint32 %s;\nuint16 %s;\n" % (pab.SB, pab.DB, pab.TW)


def ani_pair():
    n_q, n_r = ("fd2_ani_decoder_chunk_palette_load_rle", "fd2_ani_decoder_chunk_pixels_decode_rle")
    dec = "#pragma aux %s modify [%s];"
    return [(n_q, pab.ANI[n_q], pab.ANI_MOD, dec % (n_q, pab.ANI_MOD)),
            (n_r, pab.ANI[n_r], pab.ANI_MOD, dec % (n_r, pab.ANI_MOD))]


MID_C = """int mid_c(int *p, int n)
{
    int s = 0;
    while (n--) s += *p++ * 3;
    return s;
}"""


def src(fns, between=None, prefix=""):
    """fns: [(name, lines[, modify, decl])]; between: text put after the first function."""
    parts = [HEADER + prefix]
    names = [f[0] for f in fns]
    waiting = []                    # (function to be defined first, the burst that calls it)
    for i, f in enumerate(fns):
        name, lines = f[0], f[1]
        modify = f[2] if len(f) > 2 else MOD
        decl = f[3] if len(f) > 3 else ""
        text = aux_fn(name, lines, modify, decl)
        # WPP386 assembles a burst where its #pragma aux stands, and a function a burst calls by
        # name must be defined by then (E229 otherwise). The function that uses the burst may
        # come earlier: only the burst's prototype has to be in front of it. So a burst that
        # calls a function defined further down is held back until that function is defined,
        # and the functions keep their order in the object.
        later = [n for n in names[i + 1:] if any(re.search(r"\bcall %s\b" % n, x) for x in lines)]
        if later:
            rows = text.split("\n")
            end = next(k for k, x in enumerate(rows) if x.startswith("    modify ["))
            waiting.append((later[-1], "\n".join(rows[1:end + 1])))
            text = "\n".join(rows[:1] + rows[end + 1:])
        parts.append(text)
        parts += [burst for callee, burst in waiting if callee == name]
        if i == 0 and between:
            parts.append(between)
    return "\n".join(parts) + "\n"


NS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 32, 48)
CASES = {"help": None}
for n in NS:
    CASES["raw%02d" % n] = (src(pair(n, False)), "")
    CASES["lab%02d" % n] = (src(pair(n, True)), "")
for n in (5, 9, 16, 32):
    CASES["labb%02d" % n] = (src(pair(n, True, label_b_only=True)), "")
for k in (0, 3, 7, 15, 23):
    CASES["back%02d" % (k + 9)] = (src(back(k)), "")
    CASES["backdb%02d" % (k + 9)] = (src(back(k, db=True)), "")
    CASES["backl%02d" % (k + 9)] = (src(back(k, lab_tail=True)), "")
CASES["real9"] = (src(real9()), "")
CASES["real9db"] = (src(real9(db=True)), "")
CASES["real8db"] = (src(real8("db")), "")
CASES["real8sym"] = (src(real8("sym"), prefix=SUB_PROTOS), "")
CASES["ani"] = (src(ani_pair(), prefix=ANI_GLOBALS), "")
CASES["anirev"] = (src(ani_pair()[::-1], prefix=ANI_GLOBALS), "")
CASES["animid"] = (src(ani_pair(), between=MID_C, prefix=ANI_GLOBALS), "")
CASES["animaux"] = (src([ani_pair()[0], ("other", PUSHES + ["inc edx"] + POPS),
                            ani_pair()[1]], prefix=ANI_GLOBALS), "")
for n in (2, 3, 4, 5, 6, 8, 9, 12, 16):
    CASES["ref%02d" % n] = (src(ref(n)), "")
CASES["refpre1"] = (src(ref(8, pre_common=1)), "")
CASES["refpre4"] = (src(ref(8, pre_common=4)), "")
CASES["refdbb"] = (src(ref(8, db_in_b=True)), "")
for k in (0, 3, 7):
    CASES["loop%02d" % (k + 9)] = (src(loop(k)), "")
CASES["loopjdb"] = (src(loop(3, jdb_in_b=True)), "")
CASES["real9r"] = (src(real9_ref()), "")
CASES["real9k"] = (src(real9_ref(at_dec=True)), "")
CASES["anidb"] = (src(ani_db_pair(), prefix=ANI_GLOBALS), "")
CASES["ref02mid"] = (src(ref(2), between=MID_C), "")
CASES["ref02rev"] = (src(ref(2)[::-1]), "")
for fl in ("-ou", "-oc", "-os"):
    CASES["ref02" + fl.strip("-")] = (src(ref(2)), fl)
    CASES["ref08" + fl.strip("-")] = (src(ref(8)), fl)
CASES["aniou"] = (src(ani_pair(), prefix=ANI_GLOBALS), "-ou")
for n in (1, 2, 3, 4, 5, 6, 8, 9, 12, 16):
    CASES["fix%02d" % n] = (src(fix(n), prefix=FIX_GLOBALS), "")
CASES["fixs02"] = (src(fix(2, same=True), prefix=FIX_GLOBALS), "")
CASES["fixs08"] = (src(fix(8, same=True), prefix=FIX_GLOBALS), "")
CASES["fixl08"] = (src(fix(8, lead=("inc eax", "inc ecx")), prefix=FIX_GLOBALS), "")
CASES["fixl16"] = (src(fix(16, lead=("inc eax", "inc ecx")), prefix=FIX_GLOBALS), "")
CASES["fixj09"] = (src(fix_back(False), prefix=FIX_GLOBALS), "")
CASES["fixjdb09"] = (src(fix_back(True), prefix=FIX_GLOBALS), "")
CASES["fix08mid"] = (src(fix(8), between=MID_C, prefix=FIX_GLOBALS), "")
CASES["fix08ou"] = (src(fix(8), prefix=FIX_GLOBALS), "-ou")
CASES["fix02ou"] = (src(fix(2), prefix=FIX_GLOBALS), "-ou")
CASES["fix08oc"] = (src(fix(8), prefix=FIX_GLOBALS), "-oc")
CASES["fix08os"] = (src(fix(8), prefix=FIX_GLOBALS), "-os")
CASES["fix08ot"] = (src(fix(8), prefix=FIX_GLOBALS), "-ot")
CASES["r8fixdb"] = (src(real8_fix("db"), prefix=FIX_GLOBALS), "")
CASES["r8fixsym"] = (src(real8_fix("sym"), prefix=FIX_GLOBALS + SUB_PROTOS), "")
CASES["r8fsymou"] = (src(real8_fix("sym"), prefix=FIX_GLOBALS + SUB_PROTOS), "-ou")
P4 = ["pop ebx", "pop esi", "pop edi", "pop ebp"]
DB4 = ["db 5bh", "db 5eh", "db 5fh", "db 5dh"]
CASES["fixi5"] = (src(fix_tail([["mov cx,1"]] * 2), prefix=FIX_GLOBALS), "")
CASES["fixi6"] = (src(fix_tail([["mov ecx,1"]] * 2), prefix=FIX_GLOBALS), "")
CASES["fixdb5"] = (src(fix_tail([["db 90h,90h,90h,90h"]] * 2), prefix=FIX_GLOBALS), "")
CASES["fixdb6"] = (src(fix_tail([["db 90h,90h,90h,90h,90h"]] * 2), prefix=FIX_GLOBALS), "")
CASES["fixsp08"] = (src(fix_tail([["nop", "cld", "clc"] + P4, ["nop", "cld", "clc"] + DB4]),
                        prefix=FIX_GLOBALS), "")
CASES["fixsp2"] = (src(fix_tail([["nop", "cld", "clc"] + P4,
                                 ["db 90h,0fch,0f8h,5bh,5eh,5fh,5dh"]]), prefix=FIX_GLOBALS), "")
CASES["fixss08"] = (src(fix_tail([["nop", "cld", "clc"] + P4] * 2,
                                 pre=(["inc eax", "nop"], ["inc ecx", "nop"]), g=("g_a", "g_a")),
                        prefix=FIX_GLOBALS), "")
for n in (5, 6, 8):
    CASES["burst%02d" % n] = (burst(n), "")
CASES["split8"] = (multi(split8(False)), "")
CASES["split8f"] = (multi(split8(True), prefix=FIX_GLOBALS), "")
CASES["abort08"] = (multi(aborts(8), prefix=FIX_GLOBALS), "")
CASES["abort16"] = (multi(aborts(16), prefix=FIX_GLOBALS), "")
CASES["abortb08"] = (abort_burst(fix_lines(8)), "")
CASES["abortb16"] = (abort_burst(fix_lines(16)), "")
CASES["abortbc"] = (abort_burst(fix_lines(8), caller="fa"), "")
CASES["abortfc"] = (abort_burst(fix_lines(8), caller="fa", fn_aborts=True), "")
CASES["abortbv"] = (abort_burst(fix_lines(8), value=True, caller="fa"), "")
CASES["abortfv"] = (abort_burst(fix_lines(8), value=True, fn_aborts=True), "")
CASES["abortf"] = (abort_burst(fix_lines(8), fn_aborts=True), "")
CASES["abortr1"] = (abort_burst(fix_lines(8), caller="fa", fn_aborts=True,
                                 reset="#pragma aux %(fn)s modify [eax ecx edx];"), "")
CASES["abortr2"] = (abort_burst(fix_lines(8), caller="fa", fn_aborts=True,
                                 reset="#pragma aux %(fn)s;"), "")
# the ANI pair with the functions' own pragma extended by 'aborts' (their bursts already
# end with the original's RET): no compiler RET after it, as the original's single RET
CASES["aniabf"] = (src([(f[0], f[1], f[2], f[3].replace("];", "] aborts;")) for f in ani_pair()],
                       prefix=ANI_GLOBALS), "")
CASES["plainv"] = (abort_burst(fix_lines(8), value=True, plain=True), "")
CASES["aniab"] = (abort_burst([(f[0], f[1]) for f in ani_pair()], prefix=ANI_GLOBALS), "")
CASES["r8real"] =(src(real8_real("db"), prefix=R8_GLOBALS), "")
CASES["r8realsy"] = (src(real8_real("sym"), prefix=R8_GLOBALS), "")
CASES["l16mid"] = (src(pair(16, True), between=MID_C), "")
CASES["l16rev"] = (src(pair(16, True)[::-1]), "")
for fl in ("-oc", "-od", "-os", "-ot", "-ol", "-or", "-oa", "-oi", "-ox", "-zm"):
    tag = fl.strip("-")
    CASES["ani" + tag] = (src(ani_pair(), prefix=ANI_GLOBALS), fl)
    CASES["l16" + tag] = (src(pair(16, True)), fl)


# DOS 8.3: a case name is the file name stem
assert all(len(n) <= 8 for n in CASES), [n for n in CASES if len(n) > 8]


def parse_dis(text):
    """WDISASM listing -> {fn: (start, end, [lines])}, label -> offset."""
    fns, labels, cur = [], {}, None
    insns = []
    for line in text.splitlines():
        m = re.match(r"^ ([0-9a-f]{4})\s{10,}(\S+):\s*$", line)
        if m:
            fns.append((m.group(2), int(m.group(1), 16)))
            continue
        # " oooo  bb bb ...   <label>   insn": the label column (col 25) holds Lnn or a
        # function name
        m = re.match(r"^ ([0-9a-f]{4})  ((?:[0-9a-f]{2} )+)\s*$", line[:25])
        if m and len(line) > 25:
            off = int(m.group(1), 16)
            lab = line[25:41].strip()
            ins = line[41:].strip()
            if lab:
                if re.match(r"^L\d+$", lab):
                    labels[lab] = off
                else:
                    fns.append((lab, off))
            insns.append((off, len(m.group(2).split()), ins, line))
        m = re.match(r"^Segment: _TEXT .* ([0-9a-f]{8}) bytes", line)
        if m:
            cur = int(m.group(1), 16)
    return fns, labels, insns, cur


def report_case(n, text):
    fns, labels, insns, size = parse_dis(text)
    names = {off: nm for nm, off in fns}
    starts = sorted(off for _, off in fns) + [size or 0]
    out = []
    for nm, off in fns:
        end = starts[starts.index(off) + 1]
        cross = []
        for o, ln, ins, line in insns:
            if off <= o < end and (ins.split()[0][0] == "j" or ins.split()[0] in ("call", "loop")) and len(ins.split()) > 1:
                tgt = ins.split()[1]
                t = labels.get(tgt)
                if t is None and tgt in [x for x, _ in fns]:
                    t = dict(fns)[tgt]
                if t is not None and not off <= t < end:
                    owner = max((s for s in names if s <= t), default=None)
                    cross.append("%s %s -> %s+%x" % (ins.split()[0], tgt,
                                                    names.get(owner, "?"), t - (owner or 0)))
        out.append("  %-44s size %3d  %s" % (nm, end - off, "; ".join(cross)))
    return "\n".join(out)


def compile_cases(cases, names, ws):
    """Compile cases[name] = (source text, extra flags), or None = the compiler's option summary to
    out/help.txt, in one DOSBox-X (-silent) run with sources / objects / listings under ws,
    then disassemble each object with WDISASM. Returns {name: (console text, listing or
    None)}."""
    for d in ("gen", "obj", "out", "dis"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    done = ws / "out" / "probeok.txt"
    if done.exists():
        done.unlink()
    bat, dis = [], []
    for n in names:
        if len(n) > 8:
            raise SystemExit("case name %s is not a DOS 8.3 stem" % n)
        for p in (ws / "obj" / (n + ".obj"), ws / "out" / (n + ".txt"), ws / "dis" / (n + ".asm")):
            if p.exists():
                p.unlink()
        if cases[n] is None:
            bat.append(r"D:\BIN\%s.EXE > E:\out\help.txt" % CC)
            continue
        text, extra = cases[n]
        io.open(ws / "gen" / (n + ".c"), "w", encoding="latin-1", newline="\r\n").write(
            'extern "C" {\n' + text + '\n}\n')
        bat.append(r"D:\BIN\%s.EXE E:\gen\%s.c %s -fo=E:\obj\%s.obj > E:\out\%s.txt"
                   % (CC, n, extra, n, n))
        dis.append(r"if exist E:\obj\%s.obj D:\BINB\WDISASM.EXE E:\obj\%s.obj > E:\dis\%s.asm" % (n, n, n))
    # the compiler runs from src/ (C:), where -i=include is; WDISASM from E:, so that its work
    # file is not left in src/
    bat += ["E:"] + dis + ["C:"]
    bat += [r"echo done > E:\out\probeok.txt", "exit"]
    io.open(ws / "probe.bat", "w", encoding="latin-1", newline="\r\n").write("\n".join(bat) + "\n")
    conf = "\n".join([
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        "[dos]", "network redirector=false",
        "[autoexec]",
        'mount C "%s"' % build_fd2.SRC,
        'mount D "%s"' % build_fd2.WATCOM,
        'mount E "%s"' % ws,
        'mount F "%s"' % build_fd2.LIBS,
        "C:",
        "set WATCOM=D:\\",
        "set PATH=Z:\\;D:\\BIN;D:\\BINB",
        "set INCLUDE=D:\\H",
        "set TMP=E:\\",           # the compiler's work files, left behind when it crashes
        *build_fd2.cc_env_lines(),
        r"E:\probe.bat",
    ]) + "\n"
    io.open(ws / "probe.conf", "w", encoding="latin-1", newline="\n").write(conf)
    proc = subprocess.Popen(["dosbox-x", "-silent", "-conf", str(ws / "probe.conf")])
    t0 = time.time()
    while time.time() - t0 < 600 and not done.exists() and proc.poll() is None:
        time.sleep(0.5)
    time.sleep(1)
    if proc.poll() is None:
        proc.terminate()
    if not done.exists():
        raise SystemExit("DOSBox-X probe run did not finish")
    res = {}
    for n in names:
        if cases[n] is None:
            continue
        obj = ws / "obj" / (n + ".obj")
        txt = (ws / "out" / (n + ".txt")).read_text(encoding="latin-1", errors="replace")
        dis = None
        if obj.exists():
            dis = (ws / "dis" / (n + ".asm")).read_text(encoding="latin-1", errors="replace")
        res[n] = (txt, dis)
    return res


def main():
    if "--list" in sys.argv:
        print(" ".join(CASES))
        return 0
    names = sys.argv[1:] or list(CASES)
    for n in names:
        if n not in CASES:
            raise SystemExit("unknown case %s" % n)
    res = compile_cases(CASES, names, WS)
    rep = []
    for i, n in enumerate(names, 1):
        if CASES[n] is None:
            continue
        txt, dis = res[n]
        errs = [l for l in txt.splitlines() if re.search(r"Error!|Warning!", l)]
        rep.append("===== %s  (%s)  %d/%d" % (n, CASES[n][1] or "production flags", i, len(names)))
        rep += ["  " + e for e in errs]
        if dis is None:
            rep.append("  -> NO OBJ")
            continue
        rep.append(report_case(n, dis))
    s = "\n".join(rep) + "\n"
    mode = "w" if not sys.argv[1:] else "a"
    io.open(WS / "report.txt", mode, encoding="utf-8").write(s)
    print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())

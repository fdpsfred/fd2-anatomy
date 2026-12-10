#!/usr/bin/env python3
"""proto_asmalign_probe.py -- compile probe sources with the build's compiler for the
game's files (build_fd2.DEFAULT_CC) and its production flags inside DOSBox-X (silent),
then disassemble each .obj with WDISASM in the same session.

Answers "what does the compiler actually emit" for the hand-assembly alignment
question: memset/memcpy expansion, #pragma aux wrapper cost, whole-body aux.
A generated source is wrapped in extern "C" so that the listing shows C names.

Probe sources are either a src/ file (compiled read-only from C:, never
written) or a generated test file whose text lives in this script (written to
workspace/src_ghidra_refine/asmalign/gen/ at run time). Nothing under src/ or
the production build output is touched.

Compiler and flags come from tools/fd2_build/build_fd2.py (DEFAULT_CC,
cc_env_lines), imported, so the probe always uses exactly the production
compiler and flag set plus the per-case extras.

Output (workspace/src_ghidra_refine/asmalign/):
  gen/<case>.c        generated probe source
  obj/<case>.obj      the compiler's object
  out/<case>.txt      the compiler's console output (errors/warnings)
  dis/<case>.asm      WDISASM listing
Usage : python tools/src_ghidra_refine/proto_asmalign_probe.py [case ...]
"""
import io
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
import build_fd2  # noqa: E402  (DEFAULT_CC, cc_env_lines, WATCOM, SRC, LIBS: single source of truth)

WS = ROOT / "workspace" / "src_ghidra_refine" / "asmalign"
CC = build_fd2.DEFAULT_CC


def as_c(text):
    """A generated source with C linkage for everything it declares."""
    return 'extern "C" {\n' + text + '\n}\n'


MEM_PROBE = r"""
#include <string.h>
%(pragma)s
void probe_memset(unsigned char *p, int c, unsigned n)
{
    memset(p, c, n);
}
void probe_memcpy(unsigned char *d, const unsigned char *s, unsigned n)
{
    memcpy(d, s, n);
}
"""

# Whole-body aux: the inline sequence carries the complete original body
# (frame, saves, stack-arg loads, loop, restores); the C function contributes
# only its own RET. check_stack off so no __CHK prologue is emitted.
WHOLE_REMAP = r"""
#include "common.h"
extern void remap_body(void);
#pragma aux remap_body = \
    "push ebp"            \
    "mov ebp,esp"         \
    "push esi"            \
    "push edi"            \
    "mov edx,[ebp+8]"     \
    "mov ecx,[ebp+0ch]"   \
    "mov esi,[ebp+10h]"   \
    "mov edi,esi"         \
    "xor eax,eax"         \
    "L0: lodsb"           \
    "mov al,[eax+edx]"    \
    "stosb"               \
    "loop L0"             \
    "pop edi"             \
    "pop esi"             \
    "pop ebp"             \
    modify [eax ecx edx];
#pragma off (check_stack)
void fd2_apply_palette_remap_run(uint32 remap_table, uint32 byte_count, uint8 *buf)
{
    remap_body();
}
"""

# Same, register-matched variant: the C function itself declared with a
# register convention whose parms equal the aux parms (changes the CALLER
# ABI; probed only to measure the body).
REGMATCH_REMAP = r"""
#include "common.h"
extern void remap_loop(uint32 t, uint32 n, uint8 *b);
#pragma aux remap_loop = \
    "mov edi,esi"         \
    "xor eax,eax"         \
    "L0: lodsb"           \
    "mov al,[eax+edx]"    \
    "stosb"               \
    "loop L0"             \
    parm [edx] [ecx] [esi] \
    modify [eax ecx esi edi];
void regmatch_remap(uint32 t, uint32 n, uint8 *b);
#pragma aux regmatch_remap parm [edx] [ecx] [esi] modify [eax ecx esi edi];
#pragma off (check_stack)
void regmatch_remap(uint32 t, uint32 n, uint8 *b)
{
    remap_loop(t, n, b);
}
"""

# Whole-body aux of fd2_tile_blit_24x24_passthrough @ 0x4DEDA, transcribed
# from the original disassembly (labels at every branch target).
WHOLE_TILE = r"""
#include "common.h"
extern void tile_body(void);
#pragma aux tile_body = \
    "push ebp"            \
    "mov ebp,esp"         \
    "push edi"            \
    "push esi"            \
    "push ebx"            \
    "mov esi,[ebp+8]"     \
    "mov edi,[ebp+0ch]"   \
    "mov edx,[ebp+10h]"   \
    "sub edx,18h"         \
    "xor ecx,ecx"         \
    "mov bl,18h"          \
    "Lrow: mov bh,18h"    \
    "Lrun: lodsb"         \
    "mov cl,al"           \
    "shl cl,1"            \
    "jc Lhi"              \
    "shl cl,1"            \
    "jc Lalt"             \
    "shr cl,2"            \
    "inc cl"              \
    "sub bh,cl"           \
    "lodsb"               \
    "rep stosb"           \
    "or bh,bh"            \
    "jnz Lrun"            \
    "jmp Lend"            \
    "Lalt: shr cl,2"      \
    "inc cl"              \
    "sub bh,cl"           \
    "sub bh,cl"           \
    "lodsb"               \
    "Lalt2: inc edi"      \
    "stosb"               \
    "loop Lalt2"          \
    "or bh,bh"            \
    "jnz Lrun"            \
    "jmp Lend"            \
    "Lhi: shl cl,1"       \
    "jc Lskip"            \
    "shr cl,2"            \
    "inc cl"              \
    "sub bh,cl"           \
    "rep movsb"           \
    "or bh,bh"            \
    "jnz Lrun"            \
    "jmp Lend"            \
    "Lskip: shr cl,2"     \
    "inc cl"              \
    "add edi,ecx"         \
    "sub bh,cl"           \
    "or bh,bh"            \
    "jnz Lrun"            \
    "Lend: add edi,edx"   \
    "dec bl"              \
    "jnz Lrow"            \
    "pop ebx"             \
    "pop esi"             \
    "pop edi"             \
    "pop ebp"             \
    modify [eax ecx edx];
#pragma off (check_stack)
void fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride)
{
    tile_body();
}
"""

# The original 0x4DBB9 body clobbers EBX without saving it; declaring ebx in
# modify would make the compiler add PUSH EBX/POP EBX, so this probe leaves it out
# (the compiler is then unaware EBX changes -- probe only).
WHOLE_CHK = r"""
#include "common.h"
extern uint32 chk_body(void);
#pragma aux chk_body = \
    "push ebp"            \
    "mov ebp,esp"         \
    "push esi"            \
    "push edi"            \
    "mov esi,[ebp+8]"     \
    "mov edi,esi"         \
    "mov ecx,[ebp+0ch]"   \
    "sub ecx,4"           \
    "xor ebx,ebx"         \
    "xor eax,eax"         \
    "L1: lodsb"           \
    "add ebx,eax"         \
    "loop L1"             \
    "mov eax,ebx"         \
    "pop edi"             \
    "pop esi"             \
    "pop ebp"             \
    value [eax]           \
    modify [eax ecx edx];
#pragma off (check_stack)
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    return chk_body();
}
"""

WHOLE_CRYPT = r"""
#include "common.h"
extern void crypt_body(void);
#pragma aux crypt_body = \
    "push ebp"            \
    "mov ebp,esp"         \
    "push esi"            \
    "push edi"            \
    "mov esi,[ebp+8]"     \
    "mov edi,esi"         \
    "mov ecx,[ebp+0ch]"   \
    "mov dx,0a5h"         \
    "L2: lodsb"           \
    "add dx,9014h"        \
    "rol dx,3"            \
    "xor al,dl"           \
    "stosb"               \
    "loop L2"             \
    "pop edi"             \
    "pop esi"             \
    "pop ebp"             \
    modify [eax ecx edx];
#pragma off (check_stack)
void fd2_save_crypt_buffer(uint32 buf, uint32 size)
{
    crypt_body();
}
"""

# Global-symbol operands inside a #pragma aux body: every form the RLE blit
# and the ANI decoder cluster use on their globals (word store/reload/DEC,
# dword load, MOVZX word, indirect CALL through a table indexed by EBX).
SYMREF = r"""
#include "common.h"
uint16 g_w16;
uint16 g_h16;
uint32 g_d32;
void (*g_tbl[4])(void);
extern void symref_body(void);
#pragma aux symref_body = \
    "mov g_w16,ax"                  \
    "mov word ptr g_h16,ax"         \
    "mov bx,word ptr g_w16"         \
    "dec word ptr g_h16"            \
    "mov edi,dword ptr g_d32"       \
    "movzx ebx,word ptr g_w16"      \
    "call dword ptr [ebx+g_tbl]"    \
    modify [eax ebx ecx edx edi];
#pragma off (check_stack)
void symref_probe(void)
{
    symref_body();
}
"""

# EBX-clobbering checksum: the function itself declared with
# "#pragma aux <fn> modify [...]" (the variants below), body = whole-body aux
# that clobbers EBX, plus a caller that keeps values live across the call so
# the listing shows whether the compiler still relies on EBX (or ECX/EDX) after it.
CHKMOD = r"""
#include "common.h"
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size);
%(decl)s
extern uint32 chk_body(void);
#pragma aux chk_body = \
    "push ebp"            \
    "mov ebp,esp"         \
    "push esi"            \
    "push edi"            \
    "mov esi,[ebp+8]"     \
    "mov edi,esi"         \
    "mov ecx,[ebp+0ch]"   \
    "sub ecx,4"           \
    "xor ebx,ebx"         \
    "xor eax,eax"         \
    "L1: lodsb"           \
    "add ebx,eax"         \
    "loop L1"             \
    "mov eax,ebx"         \
    "pop edi"             \
    "pop esi"             \
    "pop ebp"             \
    value [eax]           \
    modify [eax ebx ecx edx];
#pragma off (check_stack)
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    return chk_body();
}
#pragma on (check_stack)
uint32 chk_caller(uint32 *p, uint32 n)
{
    uint32 a, b, c, d, e, r;
    a = p[0] * 3; b = p[1] * 5; c = p[2] + 7; d = p[3] ^ 9; e = p[4] - 11;
    r = fd2_save_compute_checksum((uint32)p, n);
    return r + a + b + c + d + e + p[5];
}
"""

# Indirect CALL through a global table indexed by a register: one syntax per
# case, so each error / encoding is attributable.
TBLCALL = r"""
#include "common.h"
void (*g_tbl[4])(void);
extern void tbl_body(void);
#pragma aux tbl_body =     "%(ins)s"                 modify [eax ebx ecx edx];
#pragma off (check_stack)
void tbl_probe(void)
{
    tbl_body();
}
"""

# Forward conditional jump farther than a short displacement (the RLE blit's JA to its
# translucent path, 0xF0 bytes ahead): one syntax per case. %(pad)s = 130 NOPs.
NEARJCC = r"""
#include "common.h"
extern void nj_body(void);
#pragma aux nj_body = \
    "%(ins)s"             \
%(pad)s
    "Lfar: inc eax"        \
    modify [eax];
#pragma off (check_stack)
void nj_probe(void)
{
    nj_body();
}
"""
NJPAD = "\n".join(['    "nop"                 \\'] * 130)

# Code-byte limit of one #pragma aux burst: N one-byte NOPs.
NOPS = r"""
#include "common.h"
extern void nops_body(void);
#pragma aux nops_body = \
%(pad)s
    modify [eax];
void nops_probe(void)
{
    nops_body();
}
"""


def nops(n):
    return NOPS % {"pad": "\n".join(['    "nop" \\'] * n)}

INTR = "#pragma intrinsic(memset, memcpy)"

# Encoding variants. The Watcom inline assembler encodes reg,reg forms with
# the d=0 opcode (89/31/01/28/08/88/30) where the original carries the d=1
# opcode (8B/33/03/2A/0A/8A/32); "jmp Label" forward assembles as near E9.
# REENC rewrites one instruction line into either byte constants (pragma code
# bytes mixed with string instructions) or a "db" string, keeping any label.
REENC = {
    "mov ebp,esp": "8b ec", "mov edi,esi": "8b fe", "xor eax,eax": "33 c0", "xor ecx,ecx": "33 c9",
    "xor ebx,ebx": "33 db", "add ebx,eax": "03 d8", "mov eax,ebx": "8b c3",
    "xor al,dl": "32 c2", "mov cl,al": "8a c8", "sub bh,cl": "2a f9",
    "or bh,bh": "0a ff", "add edi,ecx": "03 f9", "add edi,edx": "03 fa",
}


def reencode(src, mode):
    """mode 'short': only jmp -> jmp short. 'bytes': + REENC lines as pragma
    byte constants. 'db': + REENC lines as "db" strings."""
    out = []
    for line in src.split("\n"):
        s = line.strip()
        if s.startswith('"') and '"' in s[1:]:
            body = s[1:s.index('"', 1)]
            label, ins = "", body
            if ":" in body:
                label, ins = body.split(":", 1)
                label, ins = label + ": ", ins.strip()
            if ins.startswith("jmp ") and not ins.startswith("jmp short"):
                ins = "jmp short " + ins[4:]
            if mode != "short" and ins in REENC:
                hx = REENC[ins].split()
                if mode in ("db", "dbsep"):
                    ins = "db " + ",".join("0%sh" % h for h in hx)
                    if label and mode == "dbsep":
                        # probe: give the label its own string line
                        out.append('    "%s" \\' % label.strip())
                        label = ""
                elif label:
                    raise SystemExit("byte form cannot carry label %r" % label)
                else:
                    out.append("    " + " ".join("0x" + h for h in hx) + " \\")
                    continue
            out.append('    "%s%s" \\' % (label, ins))
        else:
            out.append(line)
    return "\n".join(out)

# name -> (kind, payload, extra compiler flags)
CASES = {
    "mem_def":   ("gen", MEM_PROBE % {"pragma": ""}, ""),
    "mem_prag":  ("gen", MEM_PROBE % {"pragma": INTR}, ""),
    "mem_oi":    ("gen", MEM_PROBE % {"pragma": ""}, "-oi"),
    "mem_ox":    ("gen", MEM_PROBE % {"pragma": ""}, "-ox"),
    "mem_oip":   ("gen", MEM_PROBE % {"pragma": INTR}, "-oi"),
    "pal_asm":   ("src", r"gfx\palette.c", ""),
    "save_asm":  ("src", r"save\save.c", ""),
    "pal_c":     ("src", r"gfx\palette.c", "-DFD2_PORTABLE_C"),
    "save_c":    ("src", r"save\save.c", "-DFD2_PORTABLE_C"),
    "blit_c":    ("src", r"gfx\blittile.c", ""),
    "remapw":    ("gen", WHOLE_REMAP, ""),
    "remapr":    ("gen", REGMATCH_REMAP, ""),
    "tilew":     ("gen", WHOLE_TILE, ""),
    "tiles":     ("gen", reencode(WHOLE_TILE, "short"), ""),
    "tiledb":    ("gen", reencode(WHOLE_TILE, "db"), ""),
    "tiledbs":   ("gen", reencode(WHOLE_TILE, "dbsep"), ""),
    "remapb":    ("gen", reencode(WHOLE_REMAP, "bytes"), ""),
    "remapdb":   ("gen", reencode(WHOLE_REMAP, "db"), ""),
    "chkdb":     ("gen", reencode(WHOLE_CHK, "db"), ""),
    "cryptdb":   ("gen", reencode(WHOLE_CRYPT, "db"), ""),
    "symref":    ("gen", SYMREF, ""),
    "tbl1":      ("gen", TBLCALL % {"ins": "call dword ptr g_tbl[ebx]"}, ""),
    "tbl2":      ("gen", TBLCALL % {"ins": "call dword ptr [ebx+g_tbl]"}, ""),
    "tbl3":      ("gen", TBLCALL % {"ins": "call g_tbl[ebx]"}, ""),
    "tbl4":      ("gen", TBLCALL % {"ins": "mov eax,dword ptr g_tbl[ebx]"}, ""),
    "tbl5":      ("gen", TBLCALL % {"ins": "call dword ptr g_tbl"}, ""),
    "tbl6":      ("gen", TBLCALL % {"ins": "mov eax,offset g_tbl"}, ""),
    "nj1":       ("gen", NEARJCC % {"ins": "ja near Lfar", "pad": NJPAD}, ""),
    "nj2":       ("gen", NEARJCC % {"ins": "ja near ptr Lfar", "pad": NJPAD}, ""),
    "nj3":       ("gen", NEARJCC % {"ins": "ja Lfar", "pad": NJPAD}, ""),
    "nop112":    ("gen", nops(112), ""),
    "nop127":    ("gen", nops(127), ""),
    "nop128":    ("gen", nops(128), ""),
    "nop129":    ("gen", nops(129), ""),
    "nop255":    ("gen", nops(255), ""),
    "chknone":   ("gen", CHKMOD % {"decl": ""}, ""),
    "chkmodb":   ("gen", CHKMOD % {"decl": "#pragma aux fd2_save_compute_checksum modify [ebx];"}, ""),
    "chkmoda":   ("gen", CHKMOD % {"decl": "#pragma aux fd2_save_compute_checksum modify [eax ebx ecx edx];"}, ""),
}


def main():
    names = sys.argv[1:] or list(CASES)
    for n in names:
        if n not in CASES:
            raise SystemExit("unknown case %s" % n)
    for d in ("gen", "obj", "out", "dis"):
        (WS / d).mkdir(parents=True, exist_ok=True)
    done = WS / "out" / "probeok.txt"
    if done.exists():
        done.unlink()

    bat, dis = [], []
    for n in names:
        kind, payload, extra = CASES[n]
        for p in (WS / "obj" / (n + ".obj"), WS / "out" / (n + ".txt"), WS / "dis" / (n + ".asm")):
            if p.exists():
                p.unlink()
        if kind == "gen":
            io.open(WS / "gen" / (n + ".c"), "w", encoding="latin-1", newline="\r\n").write(as_c(payload))
            srcarg = r"E:\gen\%s.c" % n
        else:
            srcarg = payload       # relative to C: (= src/), read only
        bat.append(r"D:\BIN\%s.EXE %s %s -fo=E:\obj\%s.obj > E:\out\%s.txt"
                   % (CC, srcarg, extra, n, n))
        dis.append(r"if exist E:\obj\%s.obj D:\BINB\WDISASM.EXE E:\obj\%s.obj > E:\dis\%s.asm" % (n, n, n))
    # the compiler runs from src/ (C:), where -i=include is; WDISASM from E:, so that its work
    # file is not left in src/
    bat += ["E:"] + dis + ["C:"]
    bat += [r"echo done > E:\out\probeok.txt", "exit"]
    io.open(WS / "probe.bat", "w", encoding="latin-1", newline="\r\n").write("\n".join(bat) + "\n")

    conf = "\n".join([
        "[sdl]", "output=surface",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=max",
        "[dos]", "network redirector=false",
        "[autoexec]",
        'mount C "%s"' % build_fd2.SRC,
        'mount D "%s"' % build_fd2.WATCOM,
        'mount E "%s"' % WS,
        'mount F "%s"' % build_fd2.LIBS,
        "C:",
        "set WATCOM=D:\\",
        "set PATH=Z:\\;D:\\BIN;D:\\BINB",
        "set INCLUDE=D:\\H",
        "set TMP=E:\\",           # the compiler's work files, left behind when it crashes
        *build_fd2.cc_env_lines(),
        r"E:\probe.bat",
    ]) + "\n"
    io.open(WS / "probe.conf", "w", encoding="latin-1", newline="\n").write(conf)

    proc = subprocess.Popen(["dosbox-x", "-silent", "-conf", str(WS / "probe.conf")])
    t0 = time.time()
    while time.time() - t0 < 900 and not done.exists() and proc.poll() is None:
        time.sleep(0.5)
    time.sleep(1)
    if proc.poll() is None:
        proc.terminate()
    if not done.exists():
        raise SystemExit("DOSBox-X probe run did not finish")

    for n in names:
        obj = WS / "obj" / (n + ".obj")
        txt = (WS / "out" / (n + ".txt")).read_text(encoding="latin-1", errors="replace")
        print("===== %s  (%s) =====" % (n, CASES[n][2] or "production flags"))
        print(txt.strip())
        if not obj.exists():
            print("  -> NO OBJ")
            continue
        dis = (WS / "dis" / (n + ".asm")).read_text(encoding="latin-1", errors="replace")
        print("  -> dis/%s.asm (%d lines)" % (n, dis.count("\n")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

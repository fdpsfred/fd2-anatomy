#!/usr/bin/env python3
"""proto_asmalign_build.py -- PROTOTYPE (src-ghidra-refine 20): build a rebuild FD2.EXE in
which the target hand-assembly functions have two implementations -- whole-body
#pragma aux inline assembly by default, the existing portable C with -DFD2_PORTABLE_C --
WITHOUT touching src/.

  1. src/ is copied to workspace/src_ghidra_refine/asmalign/src_<variant>/;
  2. in the copy, each target definition (the existing C) is wrapped as
         #ifdef FD2_PORTABLE_C  <existing C>  #else  <whole-body aux version>  #endif
     and the declarations the asm versions need are inserted (see EDITS);
  3. tools/fd2_build/build_fd2.py builds the copy (its SRC / output paths / CF are
     redirected; flags = production CF, plus -DFD2_PORTABLE_C for variant "c") with a
     wlink map, and the LE module is cut out of the MZ bind stub (as proto_build_with_map.py).

The asm bodies are transcribed from the original FD2.LE disassembly (Ghidra) instruction by
instruction; whether they match is checked afterwards (proto_asmalign_insncmp.java), not
assumed here.

Output: workspace/src_ghidra_refine/asmalign/build_<variant>/out/{FD2.EXE,FD2.LE,fd2.map}
Usage : python tools/src_ghidra_refine/proto_asmalign_build.py asm|c [--replay-flags] [--merge-rle]
        --replay-flags: build with tools/fd2_play/build_replay.py's CF (+ -ep -DFD2_COV, the
        longest flag set) instead, to check the switch fits that build's command line too.
        --merge-rle: keep row_decode_rle's asm version in anim/anidec.c next to
        palette_load_rle's (no OWN_FILE move), so wcc386's tail merge happens; output
        suffix _merge (input for proto_asmalign_insncmp_cs.py flow's tail-merge records).
"""
import re
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
sys.path.insert(0, str(ROOT / "tools" / "fd2_play"))
import build_fd2 as b  # noqa: E402

WS = ROOT / "workspace" / "src_ghidra_refine" / "asmalign"


def aux(name, lines, modify, value=None):
    """One #pragma aux code burst; one assembler statement per string."""
    out = ["extern %s %s(void);" % ("uint32" if value else "void", name),
           "#pragma aux %s = \\" % name]
    out += ['    "%s" \\' % s for s in lines]
    if value:
        out.append("    value [%s] \\" % value)
    out.append("    modify [%s];" % modify)
    return "\n".join(out)


def asm_def(sig, body_name, ret=False):
    """C definition whose body is only the aux burst(s), called back to back (the compiler
    adds the final RET)."""
    names = body_name if isinstance(body_name, list) else [body_name]
    call = ("return %s();" if ret else "%s();") % names[-1]
    call = "".join("%s();\n    " % n for n in names[:-1]) + call
    return "#pragma off (check_stack)\n%s\n{\n    %s\n}\n#pragma on (check_stack)" % (sig, call)


# ---- fd2_tile_blit_24x24_passthrough @ 0x4DEDA ------------------------------------------
TILE = [
    "push ebp", "mov ebp,esp", "push edi", "push esi", "push ebx",
    "mov esi,[ebp+8]", "mov edi,[ebp+0ch]", "mov edx,[ebp+10h]", "sub edx,18h",
    "xor ecx,ecx", "mov bl,18h",
    "Trow: mov bh,18h",
    "Trun: lodsb", "mov cl,al", "shl cl,1", "jc Thi", "shl cl,1", "jc Talt",
    "shr cl,2", "inc cl", "sub bh,cl", "lodsb", "rep stosb", "or bh,bh", "jnz Trun",
    "jmp short Tend",
    "Talt: shr cl,2", "inc cl", "sub bh,cl", "sub bh,cl", "lodsb",
    "Talt2: inc edi", "stosb", "loop Talt2", "or bh,bh", "jnz Trun", "jmp short Tend",
    "Thi: shl cl,1", "jc Tskip", "shr cl,2", "inc cl", "sub bh,cl", "rep movsb",
    "or bh,bh", "jnz Trun", "jmp short Tend",
    "Tskip: shr cl,2", "inc cl", "add edi,ecx", "sub bh,cl", "or bh,bh", "jnz Trun",
    "Tend: add edi,edx", "dec bl", "jnz Trow",
    "pop ebx", "pop esi", "pop edi", "pop ebp",
]

# ---- fd2_tile_blit_24x24_remap @ 0x4DCC6 (140 bytes -> two bursts; EBP = remap table) ----
REMAP = [
    "push ebp", "mov ebp,esp", "push edi", "push esi", "push ebx",
    "mov esi,[ebp+8]", "mov edi,[ebp+0ch]", "mov edx,[ebp+10h]", "mov ebp,[ebp+14h]",
    "sub edx,18h", "xor ecx,ecx", "xor eax,eax", "mov bl,18h",
    "Mrow: mov bh,18h",
    "Mrun: lodsb", "mov cl,al", "shl cl,1",
    "db 72h,30h",                       # JC Mhi       @4DCE8 -> 4DD1A
    "shl cl,1", "jc Malt", "shr cl,2", "inc cl", "sub bh,cl", "lodsb",
    "mov al,[ebp+eax]", "rep stosb", "or bh,bh", "jnz Mrun",
    "db 0ebh,45h",                      # JMP Mend     @4DD00 -> 4DD47
    "Malt: shr cl,2", "inc cl", "sub bh,cl", "sub bh,cl", "lodsb", "mov al,[ebp+eax]",
    "Malt2: inc edi", "stosb", "loop Malt2", "or bh,bh", "jnz Mrun",
    "db 0ebh,2dh",                      # JMP Mend     @4DD18 -> 4DD47
]
REMAP2 = [
    "Mhi: shl cl,1", "jc Mskip", "shr cl,2", "inc cl", "sub bh,cl",
    "Mlit: lodsb", "mov al,[ebp+eax]", "stosb", "loop Mlit", "or bh,bh",
    "db 75h,0b2h",                      # JNZ Mrun     @4DD2F -> 4DCE3
    "jmp short Mend",
    "Mskip: shr cl,2", "inc cl", "sub bh,cl",
    "Mx: mov al,[edi]", "mov al,[ebp+eax]", "stosb", "loop Mx", "or bh,bh",
    "db 75h,9ch",                       # JNZ Mrun     @4DD45 -> 4DCE3
    "Mend: add edi,edx", "dec bl",
    "db 75h,94h",                       # JNZ Mrow     @4DD4B -> 4DCE1
    "pop ebx", "pop esi", "pop edi", "pop ebp",
]

# ---- fd2_apply_palette_remap_run @ 0x4DB9C (added to attribute the remaining timing keys) --
PALREMAP = [
    "push ebp", "mov ebp,esp", "push esi", "push edi", "mov edx,[ebp+8]", "mov ecx,[ebp+0ch]",
    "mov esi,[ebp+10h]", "mov edi,esi", "xor eax,eax",
    "K0: lodsb", "mov al,[eax+edx]", "stosb", "loop K0", "pop edi", "pop esi", "pop ebp",
]

# ---- fd2_rle_blit_sprite @ 0x4E63D -------------------------------------------------------
W = "data_fd2_graphics_rle_blit_cur_width"
R = "data_fd2_graphics_rle_blit_remaining_rows"
RLE = [
    "push ebp", "mov ebp,esp", "push edi", "push esi", "push ebx",
    "mov esi,[ebp+8]", "lodsw", "mov %s,ax" % W, "lodsw", "mov %s,ax" % R,
    "mov ecx,[ebp+0ch]", "mov eax,[ebp+10h]", "mov edi,[ebp+14h]", "mov edx,[ebp+18h]",
    "push edx", "mul edx", "add edi,eax", "add edi,ecx", "xor eax,eax",
    "mov ax,%s" % W, "pop edx", "sub edx,eax", "xor ecx,ecx", "mov eax,[ebp+1ch]",
    # JA Tint: wcc386 9.5a's inline assembler encodes every forward Jcc as short (near /
    # near ptr are ignored) and Tint is out of short range, so the near form 0F 87 rel32 is
    # written as bytes; rel32 = the original's 0x4E772 - 0x4E688 (the instructions in
    # between have the original lengths -- checked by proto_asmalign_insncmp.java).
    # JZ Pass / JMP short Sil: the targets are in later bursts (labels are local to a burst)
    # -> 74 rel8 / EB rel8 with the original's 0x4E68C - 0x4E67E and 0x4E6FB - 0x4E68C.
    "cmp eax,-1", "db 74h,0eh", "cmp ax,0ffh", "db 0fh,87h,0eah,0,0,0", "mov ah,al",
    "db 0ebh,6fh",
]
RLE_PASS = [
    # passthrough
    "Pass: mov bx,word ptr %s" % W,
    "P1: lodsb", "mov cl,al", "shl cl,1", "jc Phi", "shl cl,1", "jc Palt",
    "shr cl,2", "inc cl", "sub bx,cx", "lodsb", "rep stosb", "or bx,bx", "jnz P1",
    "jmp short Pend",
    "Palt: shr cl,2", "inc cl", "sub bx,cx", "sub bx,cx", "lodsb",
    "Palt2: inc edi", "stosb", "loop Palt2", "or bx,bx", "jnz P1", "jmp short Pend",
    "Phi: shl cl,1", "jc Pskip", "shr cl,2", "inc cl", "sub bx,cx", "rep movsb",
    "or bx,bx", "jnz P1", "jmp short Pend",
    "Pskip: shr cl,2", "inc cl", "add edi,ecx", "sub bx,cx", "or bx,bx", "jnz P1",
    "Pend: add edi,edx", "dec word ptr %s" % R, "jnz Pass",
    "pop ebx", "pop esi", "pop edi", "pop ebp", "ret",
]
# One #pragma aux burst holds at most 127 code bytes in wcc386 9.5a, fewer when it carries
# symbol fixups (E1142 "Too many bytes specified in #pragma"); a burst of exactly 128 / 129
# plain bytes is silently cut to 0 / 1 byte and 255 crashes the compiler (proto_asmalign_probe
# nop* cases). The original body is 443 bytes, so it is split into six bursts the C body calls
# back to back; a branch whose target is in another burst (labels are local to a burst) is
# written as bytes with the original's displacement (target - end of the branch, from the
# original addresses noted per line).
RLE_SIL = [
    # silhouette fill, first half (0x4E6FB..0x4E739)
    "Sil: mov bx,word ptr %s" % W,
    "S1: lodsb", "mov cl,al", "shl cl,1",
    "db 72h,31h",                       # JC Shi       @4E707 -> 4E73A
    "shl cl,1", "jc Salt",
    "shr cl,2", "inc cl", "sub bx,cx", "inc esi", "mov al,ah", "rep stosb",
    "or bx,bx", "jnz S1",
    "db 0ebh,41h",                      # JMP Send     @4E71F -> 4E762
    "Salt: shr cl,2", "inc cl", "sub bx,cx", "sub bx,cx", "inc esi", "mov al,ah",
    "Salt2: inc edi", "stosb", "loop Salt2", "or bx,bx", "jnz S1",
    "db 0ebh,28h",                      # JMP Send     @4E738 -> 4E762
]
RLE_SIL2 = [
    # silhouette fill, second half (0x4E73A..0x4E771)
    "Shi: shl cl,1", "jc Sskip", "shr cl,2", "inc cl", "sub bx,cx", "add esi,ecx",
    "mov al,ah", "rep stosb", "or bx,bx",
    "db 75h,0b1h",                      # JNZ S1       @4E74F -> 4E702
    "jmp short Send",
    "Sskip: shr cl,2", "inc cl", "add edi,ecx", "sub bx,cx", "or bx,bx",
    "db 75h,0a0h",                      # JNZ S1       @4E760 -> 4E702
    "Send: add edi,edx", "dec word ptr %s" % R,
    "db 75h,8eh",                       # JNZ Sil      @4E76B -> 4E6FB
    "pop ebx", "pop esi", "pop edi", "pop ebp", "ret",
]
RLE_TINT = [
    # translucent overlay, first half (0x4E772..0x4E7BB)
    "Tint: mov bx,ax",
    "T0: mov bp,word ptr %s" % W,
    "T1: lodsb", "mov cl,al", "shl cl,1",
    "db 72h,39h",                       # JC Xhi       @4E781 -> 4E7BC
    "shl cl,1", "jc Xalt",
    "shr cl,2", "inc cl", "sub bp,cx", "lodsb", "add al,bh", "and al,7", "add al,bl",
    "rep stosb", "or bp,bp", "jnz T1",
    "db 0ebh,49h",                      # JMP Xend     @4E79D -> 4E7E8
    "Xalt: shr cl,2", "inc cl", "sub bp,cx", "sub bp,cx", "lodsb", "add al,bh",
    "and al,7", "add al,bl",
    "Xalt2: inc edi", "stosb", "loop Xalt2", "or bp,bp", "jnz T1",
    "db 0ebh,2ch",                      # JMP Xend     @4E7BA -> 4E7E8
]
RLE_TINT2 = [
    # translucent overlay, second half (0x4E7BC..0x4E7F6; the compiler adds the RET)
    "Xhi: shl cl,1", "jc Xskip", "shr cl,2", "inc cl", "sub bp,cx",
    "Xlit: lodsb", "add al,bh", "and al,7", "add al,bl", "stosb", "loop Xlit",
    "or bp,bp",
    "db 75h,0a5h",                      # JNZ T1       @4E7D5 -> 4E77C
    "jmp short Xend",
    "Xskip: shr cl,2", "inc cl", "add edi,ecx", "sub bp,cx", "or bp,bp",
    "db 75h,94h",                       # JNZ T1       @4E7E6 -> 4E77C
    "Xend: add edi,edx", "dec word ptr %s" % R,
    "db 75h,82h",                       # JNZ T0       @4E7F1 -> 4E775
    "pop ebx", "pop esi", "pop edi", "pop ebp",
]

# ---- fd2_save_compute_checksum @ 0x4DBB9 (clobbers EBX, does not save it) ----------------
CHK = [
    "push ebp", "mov ebp,esp", "push esi", "push edi", "mov esi,[ebp+8]", "mov edi,esi",
    "mov ecx,[ebp+0ch]", "sub ecx,4", "xor ebx,ebx", "xor eax,eax",
    "C1: lodsb", "add ebx,eax", "loop C1", "mov eax,ebx", "pop edi", "pop esi", "pop ebp",
]

# ---- ANI decoder cluster @ 0x36AE7..0x36CCE: the dispatcher keeps the stream cursor in ESI
# and every chunk handler reads / advances that ESI, so the cluster is one unit. -----------
TW = "data_fd2_animation_ani_decoder_target_width"
DB = "data_fd2_animation_ani_decoder_dst_buf"
SB = "data_fd2_animation_ani_decoder_src_buf"
TBL = "data_fd2_animation_ani_decoder_frame_dispatch_table"
NOP4 = ["nop", "nop", "nop", "nop"]
ANI_DISPATCH = (["push ebp", "mov ebp,esp", "push ebx", "push esi", "push edi",
                 "cmp word ptr [ebp+8],0", "jz Dend"] + NOP4 +
                ["mov esi,[ebp+0ch]",
                 "D1: lodsb", "sub ah,ah", "shl ax,2", "movzx ebx,ax",
                 "call dword ptr [ebx+%s]" % TBL, "dec word ptr [ebp+8]", "jnz D1",
                 "Dend: pop edi", "pop esi", "pop ebx", "mov esp,ebp", "pop ebp"])


def rle_chunk(dst_load, width_load, tag):
    return ([dst_load, "sub bx,bx", "sub ecx,ecx", width_load] if tag == "R" else
            ["sub bx,bx", "sub ecx,ecx", width_load, dst_load]) + [
        "%s0: cmp bx,dx" % tag, "jz %send" % tag] + NOP4 + [
        "lodsb", "mov ah,al", "and ah,0c0h", "cmp ah,0c0h", "jnz %slit" % tag] + NOP4 + [
        "and al,3fh", "mov cl,al", "add bx,cx", "lodsb", "mov ah,al", "shr ecx,1",
        "rep stosw", "rcl ecx,1", "rep stosb", "jmp short %s0" % tag,
        "%slit: stosb" % tag, "inc bx", "jmp short %s0" % tag,
        "%send: ret" % tag]


ANI = {
    "fd2_ani_decoder_chunk_palette_fill_byte": [
        "lodsb", "mov ah,al", "mov bx,ax", "shl eax,10h", "mov ax,bx", "mov ecx,0c0h",
        "mov edi,dword ptr %s" % SB, "rep stosd"],
    "fd2_ani_decoder_chunk_palette_load_literal": [
        "mov edi,dword ptr %s" % SB, "mov ecx,0c0h", "rep movsd"],
    "fd2_ani_decoder_chunk_palette_load_rle":
        rle_chunk("mov edi,dword ptr %s" % SB, "mov dx,300h", "Q"),
    "fd2_ani_decoder_chunk_palette_load_run_pairs": [
        "lodsb", "mov ebx,dword ptr %s" % SB, "sub ecx,ecx", "movzx edx,al", "sub eax,eax",
        "mov edi,ebx",
        "Y0: lodsb", "sub ah,ah", "mov cx,ax", "shl ax,1", "add ax,cx", "add edi,eax",
        "lodsb", "sub ah,ah", "mov cx,ax", "shl ax,1", "add cx,ax", "shr ecx,1",
        "rep movsw", "rcl ecx,1", "rep movsb", "mov edi,ebx", "dec edx", "jnz Y0"],
    "fd2_ani_decoder_chunk_row_fill_byte": [
        "lodsb", "mov ah,al", "mov bx,ax", "shl eax,10h", "mov ax,bx",
        "movzx ebx,word ptr %s" % TW, "mov ecx,ebx", "mov edi,dword ptr %s" % DB,
        "shr ecx,2", "rep stosd", "and bl,3", "mov cl,bl", "rep stosb"],
    "fd2_ani_decoder_chunk_row_copy_literal": [
        "movzx ebx,word ptr %s" % TW, "mov ecx,ebx", "mov edi,dword ptr %s" % DB,
        "shr ecx,2", "rep movsd", "and bl,3", "mov cl,bl", "rep movsb"],
    "fd2_ani_decoder_chunk_row_decode_rle":
        rle_chunk("mov edi,dword ptr %s" % DB, "mov dx,word ptr %s" % TW, "R"),
    "fd2_ani_decoder_chunk_sparse_set_byte": [
        "lodsw", "mov ebx,dword ptr %s" % DB, "movzx ecx,ax", "sub eax,eax", "mov edi,ebx",
        "Z0: lodsw", "add edi,eax", "movsb", "mov edi,ebx", "loop Z0"],
    "fd2_ani_decoder_chunk_sparse_set_run_byte": [
        "lodsw", "mov ebx,dword ptr %s" % DB, "sub ecx,ecx", "movzx edx,ax", "sub eax,eax",
        "mov edi,ebx",
        "V0: lodsw", "add edi,eax", "lodsb", "mov cl,al", "lodsb", "mov ah,al", "shr ecx,1",
        "rep stosw", "rcl ecx,1", "rep stosb", "mov edi,ebx", "dec edx", "jnz V0"],
    "fd2_ani_decoder_chunk_sparse_copy_literal": [
        "lodsw", "mov ebx,dword ptr %s" % DB, "sub ecx,ecx", "movzx edx,ax", "sub eax,eax",
        "mov edi,ebx",
        "U0: lodsw", "add edi,eax", "lodsb", "mov cl,al", "shr ecx,1", "rep movsw",
        "rcl ecx,1", "rep movsb", "mov edi,ebx", "dec edx", "jnz U0"],
}
# Registers a chunk handler leaves changed (ESI = advanced cursor): declared on the function
# itself so wcc386 neither saves them in the wrapper nor assumes them kept by the caller.
ANI_MOD = "eax ebx ecx edx esi edi"


def build_edits():
    """file -> list of (function name, asm text replacing the definition, extra text to put
    in front of the first wrapped definition)."""
    e = {}
    e["gfx/blittile.c"] = [("fd2_tile_blit_24x24_passthrough",
        aux("tile_blit_body", TILE, "eax ecx edx") + "\n" +
        asm_def("void fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride)",
                "tile_blit_body"), ""),
        ("fd2_tile_blit_24x24_remap",
         aux("tile_remap_body", REMAP, "eax ecx edx") + "\n" +
         aux("tile_remap_body2", REMAP2, "eax ecx edx") + "\n" +
         asm_def("void fd2_tile_blit_24x24_remap(uint32 rle_stream, uint32 dst_buf,\n"
                 "                               uint32 stride, uint32 palette_remap)",
                 ["tile_remap_body", "tile_remap_body2"]), "")]
    e["gfx/blitspr.c"] = [("fd2_rle_blit_sprite",
        aux("rle_blit_body", RLE, "eax ecx edx") + "\n" +
        aux("rle_blit_pass", RLE_PASS, "eax ecx edx") + "\n" +
        aux("rle_blit_sil", RLE_SIL, "eax ecx edx") + "\n" +
        aux("rle_blit_sil2", RLE_SIL2, "eax ecx edx") + "\n" +
        aux("rle_blit_tint", RLE_TINT, "eax ecx edx") + "\n" +
        aux("rle_blit_tint2", RLE_TINT2, "eax ecx edx") + "\n" +
        asm_def("void fd2_rle_blit_sprite(uint32 rle_stream, int32 dst_x, int32 dst_y,\n"
                "                         uint32 dst_buf, int32 stride, uint32 palette_op)",
                ["rle_blit_body", "rle_blit_pass", "rle_blit_sil", "rle_blit_sil2",
                 "rle_blit_tint", "rle_blit_tint2"]), "")]
    if "--no-palremap" not in sys.argv:
        e["gfx/palette.c"] = [("fd2_apply_palette_remap_run",
            aux("pal_remap_body", PALREMAP, "eax ecx edx") + "\n" +
            asm_def("void fd2_apply_palette_remap_run(uint32 remap_table,\n"
                    "                                  uint32 byte_count, uint8 *buf)",
                    "pal_remap_body"), "")]
    e["save/save.c"] = [("fd2_save_compute_checksum",
        aux("save_checksum_body", CHK, "eax ebx ecx edx", value="eax") + "\n" +
        asm_def("uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)",
                "save_checksum_body", ret=True), "")]
    ani = []
    pre = "\n".join("#pragma aux %s modify [%s];" % (n, ANI_MOD) for n in ANI)
    pre = "#ifndef FD2_PORTABLE_C\n%s\n#endif\n" % pre
    ani.append(("fd2_ani_decoder_decode_frame_bytes",
        aux("ani_dispatch_body", ANI_DISPATCH, "eax ecx edx") + "\n" +
        asm_def("void fd2_ani_decoder_decode_frame_bytes(uint16 chunk_count,\n"
                "                                         uint32 src_buf_ptr)",
                "ani_dispatch_body"), pre))
    for i, (n, body) in enumerate(ANI.items()):
        text = aux("ani_body_%d" % i, body, ANI_MOD) + "\n" + \
            asm_def("void %s(void)" % n, "ani_body_%d" % i)
        if n in OWN_FILE and "--merge-rle" not in sys.argv:
            NEW_FILES[OWN_FILE[n]] = (
                '#include "types.h"\n#include "consts.h"\n#include "globals.h"\n'
                '#include "protos.h"\n#ifndef FD2_PORTABLE_C\n'
                "#pragma aux %s modify [%s];\n%s\n#endif\n" % (n, ANI_MOD, text))
            text = "/* asm version: %s (prototype) */" % OWN_FILE[n]
        ani.append((n, text, ""))
    e["anim/anidec.c"] = ani
    return e


# wcc386 merges identical instruction tails across functions of one module (the code after
# palette_load_rle's / row_decode_rle's first instructions is byte-identical in the
# original, and the compiler replaced row_decode_rle's copy with a JMP into the other
# function). An asm version whose tail equals another one in the same file goes to its own
# source file in the copy.
OWN_FILE = {"fd2_ani_decoder_chunk_row_decode_rle": "anim/anidecr.c"}
NEW_FILES = {}


# Declaration-side convention of the EBX-clobbering checksum (all callers see protos.h).
PROTO_ANCHOR = "uint32 fd2_save_compute_checksum(uint32 buf, uint32 size);"
PROTO_ADD = PROTO_ANCHOR + "\n#pragma aux fd2_save_compute_checksum modify [eax ebx ecx edx];"


def wrap(text, fn, asm, pre):
    """Wrap the one definition of fn (signature at column 0 .. first '}' at column 0)."""
    lines = text.split("\n")
    starts = [i for i, l in enumerate(lines)
              if re.match(r"^(void|uint32) %s\(" % re.escape(fn), l)
              and not l.rstrip().endswith(";")]
    # save.c / palette.c also carry the old FD2_ASM_PRIMITIVES branch (never defined) in
    # front of the portable-C definition: the C one is the last.
    allowed = 2 if fn in ("fd2_save_compute_checksum", "fd2_apply_palette_remap_run") else 1
    if len(starts) != allowed:
        raise SystemExit("%s: %d definition starts" % (fn, len(starts)))
    s = starts[-1]
    e = next(i for i in range(s, len(lines)) if lines[i] == "}")
    if "{" not in "".join(lines[s:s + 3]):
        raise SystemExit("%s: no body brace" % fn)
    new = ([pre] if pre else []) + ["#ifdef FD2_PORTABLE_C"] + lines[s:e + 1] + \
          ["#else  /* whole-body inline asm (prototype) */", asm, "#endif"]
    return "\n".join(lines[:s] + new + lines[e + 1:])


def main():
    variant = sys.argv[1]
    replay = "--replay-flags" in sys.argv
    assert variant in ("asm", "c")
    tag = variant + ("_nopal" if "--no-palremap" in sys.argv else "") +         ("_merge" if "--merge-rle" in sys.argv else "") + ("_replay" if replay else "")
    src = WS / ("src_" + tag)
    if src.exists():
        shutil.rmtree(src)
    shutil.copytree(b.SRC, src)
    for rel, items in build_edits().items():
        p = src / rel
        t = p.read_text(encoding="latin-1")
        for fn, asm, pre in items:
            t = wrap(t, fn, asm, pre)
        p.write_text(t, encoding="latin-1", newline="\n")
    for rel, t in NEW_FILES.items():
        (src / rel).write_text(t, encoding="latin-1", newline="\n")
    ph = src / "include" / "protos.h"
    t = ph.read_text(encoding="latin-1")
    if t.count(PROTO_ANCHOR) != 1:
        raise SystemExit("protos.h anchor not unique")
    ph.write_text(t.replace(PROTO_ANCHOR, PROTO_ADD), encoding="latin-1", newline="\n")

    # --replay-flags: tools/fd2_play/build_replay.py itself builds the copy (its own link set:
    # tests/play harness + coverage object), with --cov = its longest flag set.
    m = b
    if replay:
        import build_replay as m
    m.SRC = src
    m.EXE_DIR = WS / ("build_" + tag)
    m.OUT = m.EXE_DIR / "out"
    m.OBJ = m.OUT / "obj"
    m.EXE_DIR.mkdir(parents=True, exist_ok=True)
    if variant == "c":
        m.CF += " -DFD2_PORTABLE_C"
    cf = m.CF + (" -ep -DFD2_COV" if replay else "")
    print("[asmalign] variant=%s CF=%r (%d chars; 'set WCC386=' line %d chars)"
          % (tag, cf, len(cf), len("set WCC386=" + cf)))
    # The copy's asm versions are not in tests/asm_align/functions.tsv (that list belongs to
    # src/), so the build runs without the asm_align gate; tools/asm_align/test_asm_align.py
    # runs the gate on these builds with their own list and records.
    if replay:
        sys.argv = [sys.argv[0], "--cov"]
        rc = m.main()
    else:
        rc = b.build(m.EXE_DIR, with_map=True, gate=False)
    if replay:
        out = m.OUT / "build.out"
        txt = out.read_text(encoding="latin-1", errors="replace") if out.exists() else ""
        for line in txt.splitlines():
            if re.search(r"Error!|Warning!", line):
                print("  [cc]", line)
        return rc
    out = b.OUT / "build.out"
    txt = out.read_text(encoding="latin-1", errors="replace") if out.exists() else ""
    for line in txt.splitlines():
        if re.search(r"Error!|Warning!", line) and re.search(r"blittile|blitspr|save\\save|anidec", line):
            print("  [cc]", line)
    if rc != 0:
        return rc
    exe = (b.OUT / "FD2.EXE").read_bytes()
    le_off = struct.unpack_from("<I", exe, 0x3C)[0]
    assert exe[le_off:le_off + 2] == b"LE", hex(le_off)
    (b.OUT / "FD2.LE").write_bytes(exe[le_off:])
    print("[asmalign] FD2.LE = FD2.EXE[0x%X:] -> %s" % (le_off, b.OUT / "FD2.LE"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

/*
 * anidec.c — ANI.DAT frame decoder: the dispatcher and its ten chunk
 * handlers.
 *
 * All eleven functions are hand-written assembly in the original. The
 * dispatcher keeps the frame stream cursor in ESI and every handler reads
 * and advances that ESI, so they are converted to assembly as one group:
 * the default build compiles the #pragma aux versions, FD2_PORTABLE_C the
 * portable C versions, which keep the cursor in g_ani_cursor instead.
 * The shared description is the header of
 * fd2_ani_decoder_decode_frame_bytes.
 */

#include "fd2.h"
#include <string.h>

/* Registers each assembly chunk handler may leave changed: the ones its
 * header lists, the advanced ESI and the default EAX, ECX and EDX. They are
 * declared here, for the assembly versions only, and not in anim.h: the
 * handlers' addresses initialize
 * data_fd2_animation_ani_decoder_frame_dispatch_table, whose element type
 * is a plain function pointer, and WPP386 rejects a prototype carrying
 * modify there (E400). The portable C versions use the default calling
 * convention, which the portable dispatcher expects when it calls them
 * through the table. */
#ifndef FD2_PORTABLE_C
#pragma aux fd2_ani_decoder_chunk_palette_fill_byte modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_palette_load_literal modify [eax ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_palette_load_rle modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_palette_load_run_pairs modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_pixels_fill_byte modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_pixels_copy_literal modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_pixels_decode_rle modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_sparse_set_byte modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_sparse_set_run_byte modify [eax ebx ecx edx esi edi];
#pragma aux fd2_ani_decoder_chunk_sparse_copy_literal modify [eax ebx ecx edx esi edi];
#endif

#ifdef FD2_PORTABLE_C
/* Stream cursor of the portable C versions: the original keeps it in ESI
 * (see fd2_ani_decoder_decode_frame_bytes). */
static uint8 *g_ani_cursor;
#endif

/* data_fd2_animation_ani_decoder_target_size @ 0x52760
 *
 * Byte count of the whole pixel output area of the ANI frame decoder. The three
 * chunk handlers that write the whole area (0x36B96, 0x36BB2, 0x36BD9) produce this
 * many bytes. The only caller of fd2_ani_decoder_set_target_buffer passes 0xFA00,
 * one 320x200 screen (0x20485).
 * This and the two pointers after it are the output state of the decoder, set by
 * fd2_ani_decoder_set_target_buffer once per playback, before the first frame. */
uint16 data_fd2_animation_ani_decoder_target_size;

/* data_fd2_animation_ani_decoder_dst_buf @ 0x52762
 *
 * Start of the pixel output area; the only caller passes 0xA0000, the VGA memory
 * (0x20480). The whole-area chunk handlers write from here; the sparse ones write
 * at this address plus a 16-bit offset from the stream (0x36C15, 0x36C2E, 0x36C58).
 * See data_fd2_animation_ani_decoder_target_size. */
uint8 *data_fd2_animation_ani_decoder_dst_buf;

/* data_fd2_animation_ani_decoder_palette_buf @ 0x52766
 *
 * Start of the 0x300-byte palette output area, 256 entries of 3 bytes. The four
 * palette chunk handlers write it; one of them replaces only runs of entries
 * (0x36B52). See data_fd2_animation_ani_decoder_target_size. */
uint8 *data_fd2_animation_ani_decoder_palette_buf;

/* ----------------------------------------------------------------
 * fd2_ani_decoder_set_target_buffer @ 0x36C7D
 *
 * Sets the output areas of the ANI frame decoder: stores the three
 * arguments into the adjacent globals the chunk handlers read,
 *   size        -> data_fd2_animation_ani_decoder_target_size @ 0x52760
 *   dst_buf     -> data_fd2_animation_ani_decoder_dst_buf     @ 0x52762
 *   palette_buf -> data_fd2_animation_ani_decoder_palette_buf @ 0x52766
 * The only caller, fd2_play_ani_file_animation_sequence, calls it once
 * per playback (0x2048A), before its frame loop (0x204FF-0x20566), with
 * 0xFA00 (one 320x200 screen), 0xA0000 (VGA memory) and its 0x300-byte
 * palette buffer.
 *
 * Extreme input: the values are stored as passed, with no check
 * (0x36C80-0x36C95); only the low 16 bits of the first argument are
 * read (0x36C80 MOV AX,word ptr [EBP+8]).
 *
 * Hand-written assembly in the original (no __CHK stack probe): the
 * PUSH EBP / MOV EBP,ESP frame and its MOV ESP,EBP / POP EBP close are
 * the PROC form of fd2_ani_decoder_decode_frame_bytes, which directly
 * follows it in the same assembly module as the chunk handlers. The
 * default build keeps the whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one, with no stack
 * probe; the portable C version, compiled only with FD2_PORTABLE_C, is
 * the readable form. The body reads the three cdecl stack arguments at
 * [ebp+8], [ebp+0ch] and [ebp+10h] and changes only EAX; anim.h
 * declares it #pragma aux ... modify [eax ebx ecx edx] like every
 * hand-written function called from C. It has no return value (EAX
 * holds palette_buf on return; the caller does not read it).
 *
 * Args:
 *   size         byte count of the whole pixel output area (16-bit)
 *   dst_buf      linear address of the pixel output area
 *   palette_buf  linear address of the 0x300-byte palette output area
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf,
                                        uint32 palette_buf)
{
    data_fd2_animation_ani_decoder_target_size = size;
    data_fd2_animation_ani_decoder_dst_buf = (uint8 *)dst_buf;
    data_fd2_animation_ani_decoder_palette_buf = (uint8 *)palette_buf;
}
#else
extern void fd2_ani_decoder_set_target_buffer_body(void);
#pragma aux fd2_ani_decoder_set_target_buffer_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov ax,word ptr [ebp+8]" \
    "mov word ptr data_fd2_animation_ani_decoder_target_size,ax" \
    "mov eax,[ebp+0ch]" \
    "mov dword ptr data_fd2_animation_ani_decoder_dst_buf,eax" \
    "mov eax,[ebp+10h]" \
    "mov dword ptr data_fd2_animation_ani_decoder_palette_buf,eax" \
    "mov esp,ebp" \
    "pop ebp" \
    modify [eax];

#pragma off (check_stack)
void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf,
                                        uint32 palette_buf)
{
    fd2_ani_decoder_set_target_buffer_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_decode_frame_bytes @ 0x36C9E
 *
 * Decodes one ANI.DAT frame: chunk_count chunks read from the frame
 * stream at src_buf_ptr. Each chunk is one chunk type byte followed by
 * the operands of its handler; the type indexes
 * data_fd2_animation_ani_decoder_frame_dispatch_table, whose ten handlers
 * write the 0x300-byte palette area
 * (data_fd2_animation_ani_decoder_palette_buf) or the pixel area
 * (data_fd2_animation_ani_decoder_dst_buf, target_size bytes), both set
 * by fd2_ani_decoder_set_target_buffer before the frame loop of
 * fd2_play_ani_file_animation_sequence, the only caller:
 *
 *   0 palette_fill_byte       fill byte -> all 0x300 palette bytes
 *   1 palette_load_literal    0x300 literal palette bytes
 *   2 palette_load_rle        RLE (enum ani_rle_code) up to 0x300 bytes
 *   3 palette_load_run_pairs  count byte, then count x (first color,
 *                             color count, color count x 3 RGB bytes)
 *   4 pixels_fill_byte        fill byte -> all target_size pixel bytes
 *   5 pixels_copy_literal     target_size literal pixel bytes
 *   6 pixels_decode_rle       RLE up to target_size pixel bytes
 *   7 sparse_set_byte         count word, then count x (offset word, byte)
 *   8 sparse_set_run_byte     count word, then count x (offset word,
 *                             length byte, fill byte)
 *   9 sparse_copy_literal     count word, then count x (offset word,
 *                             length byte, length literal bytes)
 *
 * Extreme input: a chunk_count of 0 decodes nothing (0x36CA4 CMP / JZ);
 * otherwise the 16-bit count is tested after each chunk (0x36CC2 DEC word
 * / JNZ). The chunk type is not range checked (0x36CB2-0x36CBC): a type
 * of 10 or more calls whatever follows the ten table entries. The
 * handlers do not check their counts and lengths against the output
 * areas either (see each handler).
 *
 * Hand-written assembly in the original (no __CHK stack probe), and the
 * ten handlers too (no stack probe and no frame; LODSB, LODSW, REP STOSD,
 * REP MOVSD and LOOP bodies). The dispatcher loads the stream cursor into
 * ESI once (0x36CAF), reads every chunk type with LODSB (0x36CB2) and
 * calls the handler through the table (0x36CBC CALL [EBX+table]) without
 * reloading ESI: each handler reads its operands with string
 * instructions from that ESI and returns it advanced past them, so the
 * eleven functions share the cursor and are converted to assembly as one
 * group. None of them sets the direction flag; the string instructions
 * rely on DF = 0, which the compiled callers keep. WPP386 9.5a cannot
 * produce these bodies or this register interface from portable C, and
 * the instruction count is part of the decoding time of every ANI frame
 * (the caller waits for the frame delay after decoding). So the default
 * build keeps each whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack probe;
 * the portable C versions, compiled only with FD2_PORTABLE_C, are the
 * readable form. The dispatcher saves and restores EBX, ESI and EDI
 * itself; anim.h declares it #pragma aux ... modify [eax ebx ecx edx]
 * like every hand-written function called from C. It has no return
 * value.
 *
 * Handler interface (every chunk handler): on entry ESI points at the
 * chunk's operands, just after the type byte; on return ESI points just
 * after them. The handlers have no other input or output registers;
 * each leaves the registers listed in its header changed, and the
 * #pragma aux ... modify [...] declarations at the top of this file give
 * them to the compiler (assembly versions only, including ESI and EDI).
 * In the default build only this dispatcher calls them, through the
 * table. In the portable C versions the cursor is the file-scope
 * g_ani_cursor, which this function sets to src_buf_ptr.
 *
 * Args:
 *   chunk_count  number of chunks in the frame (16-bit)
 *   src_buf_ptr  linear address of the frame's chunk stream
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_decode_frame_bytes(uint16 chunk_count,
                                         uint32 src_buf_ptr)
{
    uint8 chunk_type;

    if (chunk_count == 0) {
        return;
    }
    g_ani_cursor = (uint8 *)src_buf_ptr;
    do {
        chunk_type = *g_ani_cursor++;
        data_fd2_animation_ani_decoder_frame_dispatch_table[chunk_type]();
        chunk_count--;
    } while (chunk_count != 0);
}
#else
extern void fd2_ani_decoder_decode_frame_bytes_body(void);
#pragma aux fd2_ani_decoder_decode_frame_bytes_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push ebx" \
    "push esi" \
    "push edi" \
    "cmp word ptr [ebp+8],0" \
    "jz D2" \
    "nop" \
    "nop" \
    "nop" \
    "nop" \
    "mov esi,[ebp+0ch]" \
    "D1: lodsb" \
    "sub ah,ah" \
    "shl ax,2" \
    "movzx ebx,ax" \
    "call dword ptr [ebx+data_fd2_animation_ani_decoder_frame_dispatch_table]" \
    "dec word ptr [ebp+8]" \
    "jnz D1" \
    "D2: pop edi" \
    "pop esi" \
    "pop ebx" \
    "mov esp,ebp" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_ani_decoder_decode_frame_bytes(uint16 chunk_count,
                                         uint32 src_buf_ptr)
{
    fd2_ani_decoder_decode_frame_bytes_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_fill_byte @ 0x36AE7
 *
 * Chunk type 0: reads one byte and fills the whole 0x300-byte palette
 * area with it.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. The
 * original repeats the byte into all four bytes of EAX and stores 0xC0
 * dwords with REP STOSD (0x36AE8-0x36AFE). It leaves EAX, EBX, ECX and
 * EDI changed.
 *
 * Args: none (operand at the cursor: the fill byte).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_palette_fill_byte(void)
{
    uint8 fill;

    fill = *g_ani_cursor++;
    memset(data_fd2_animation_ani_decoder_palette_buf, fill,
           VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color));
}
#else
extern void fd2_ani_decoder_chunk_palette_fill_byte_body(void);
#pragma aux fd2_ani_decoder_chunk_palette_fill_byte_body = \
    "lodsb" \
    "mov ah,al" \
    "mov bx,ax" \
    "shl eax,10h" \
    "mov ax,bx" \
    "mov ecx,0c0h" \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_palette_buf" \
    "rep stosd" \
    modify [eax ebx ecx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_palette_fill_byte(void)
{
    fd2_ani_decoder_chunk_palette_fill_byte_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_literal @ 0x36B01
 *
 * Chunk type 1: copies the next 0x300 stream bytes into the palette
 * area. The copy runs from the front one dword at a time (0x36B0C REP
 * MOVSD, 0xC0 dwords); the portable C version copies the same way, so
 * the result is the same when the two areas overlap.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. It
 * leaves ECX and EDI changed (EAX is untouched).
 *
 * Args: none (operand at the cursor: 0x300 palette bytes).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_palette_load_literal(void)
{
    uint32 *dst;
    uint32 dwords_left;

    dst = (uint32 *)data_fd2_animation_ani_decoder_palette_buf;
    dwords_left = VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) / sizeof(uint32);
    do {
        *dst++ = *(uint32 *)g_ani_cursor;
        g_ani_cursor += sizeof(uint32);
        dwords_left--;
    } while (dwords_left != 0);
}
#else
extern void fd2_ani_decoder_chunk_palette_load_literal_body(void);
#pragma aux fd2_ani_decoder_chunk_palette_load_literal_body = \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_palette_buf" \
    "mov ecx,0c0h" \
    "rep movsd" \
    modify [ecx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_palette_load_literal(void)
{
    fd2_ani_decoder_chunk_palette_load_literal_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_rle @ 0x36B0F
 *
 * Chunk type 2: RLE-decodes the stream (enum ani_rle_code) into the
 * palette area until 0x300 bytes are written. A code byte with both
 * ANI_RLE_RUN_TAG bits set is a run header: the following byte is
 * written (code & ANI_RLE_RUN_LENGTH_MASK) times. Any other code byte is
 * written once.
 *
 * Extreme input: the loop ends when the 16-bit written count equals
 * 0x300 (0x36B1E CMP BX,DX / JZ), not when it reaches or passes it. A run
 * that carries the count past 0x300 keeps the decoder going, writing
 * past the palette area, until the 16-bit count wraps around to 0x300
 * again. A run of length 0 still consumes its fill byte.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. A run is
 * written as REP STOSW of length / 2 words plus REP STOSB of the odd
 * byte (0x36B40-0x36B47). The NOPs after the two conditional jumps are
 * in the original (0x36B23, 0x36B32). It leaves EAX, EBX, ECX, EDX and
 * EDI changed. The body ends with its own RET, the target of the loop
 * exit, so the RET the compiler adds after it is never reached.
 *
 * Args: none (operand at the cursor: the RLE data).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_palette_load_rle(void)
{
    uint8 *dst;
    uint16 written;
    uint8 code;
    uint8 run_length;
    uint8 fill;

    written = 0;
    dst = data_fd2_animation_ani_decoder_palette_buf;
    while (written != VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)) {
        code = *g_ani_cursor++;
        if ((code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG) {
            run_length = code & ANI_RLE_RUN_LENGTH_MASK;
            written += run_length;
            fill = *g_ani_cursor++;
            memset(dst, fill, run_length);
            dst += run_length;
        } else {
            *dst++ = code;
            written++;
        }
    }
}
#else
extern void fd2_ani_decoder_chunk_palette_load_rle_body(void);
#pragma aux fd2_ani_decoder_chunk_palette_load_rle_body = \
    "sub bx,bx" \
    "sub ecx,ecx" \
    "mov dx,300h" \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_palette_buf" \
    "P1: cmp bx,dx" \
    "jz P3" \
    "nop" \
    "nop" \
    "nop" \
    "nop" \
    "lodsb" \
    "mov ah,al" \
    "and ah,0c0h" \
    "cmp ah,0c0h" \
    "jnz P2" \
    "nop" \
    "nop" \
    "nop" \
    "nop" \
    "and al,3fh" \
    "mov cl,al" \
    "add bx,cx" \
    "lodsb" \
    "mov ah,al" \
    "shr ecx,1" \
    "rep stosw" \
    "rcl ecx,1" \
    "rep stosb" \
    "jmp short P1" \
    "P2: stosb" \
    "inc bx" \
    "jmp short P1" \
    "P3: ret" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_palette_load_rle(void)
{
    fd2_ani_decoder_chunk_palette_load_rle_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_run_pairs @ 0x36B51
 *
 * Chunk type 3: loads runs of palette colors. A count byte is followed
 * by that many runs, each a first color index, a color count and color
 * count x 3 literal RGB bytes, copied to palette area + first color x 3.
 *
 * Extreme input: the run count is tested after each run (0x36B86 DEC
 * EDX / JNZ, 32-bit), so a count of 0 runs 2^32 times. Nothing checks
 * that a run stays inside the palette area (first color + color count
 * may exceed 256). The palette base is read once (0x36B52) and EDI is
 * reset to it after every run (0x36B84).
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. A run is
 * copied from the front as REP MOVSW of byte count / 2 words plus REP
 * MOVSB of the odd byte (0x36B7B-0x36B82); the portable C version copies
 * the same way, so the result is the same when the source overlaps the
 * palette area. It leaves EAX, EBX, ECX, EDX and EDI changed.
 *
 * Args: none (operand at the cursor: the count byte and the runs).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_palette_load_run_pairs(void)
{
    uint8 *palette;
    uint32 runs_left;
    uint8 *dst;
    uint16 byte_count;
    uint16 words_left;

    runs_left = *g_ani_cursor++;
    palette = data_fd2_animation_ani_decoder_palette_buf;
    do {
        dst = palette + *g_ani_cursor++ * sizeof(vga_dac_color);
        byte_count = (uint16)(*g_ani_cursor++ * sizeof(vga_dac_color));
        for (words_left = byte_count >> 1; words_left != 0; words_left--) {
            *(uint16 *)dst = *(uint16 *)g_ani_cursor;
            dst += sizeof(uint16);
            g_ani_cursor += sizeof(uint16);
        }
        if (byte_count & 1) {
            *dst = *g_ani_cursor++;
        }
        runs_left--;
    } while (runs_left != 0);
}
#else
extern void fd2_ani_decoder_chunk_palette_load_run_pairs_body(void);
#pragma aux fd2_ani_decoder_chunk_palette_load_run_pairs_body = \
    "lodsb" \
    "mov ebx,dword ptr data_fd2_animation_ani_decoder_palette_buf" \
    "sub ecx,ecx" \
    "movzx edx,al" \
    "sub eax,eax" \
    "mov edi,ebx" \
    "N1: lodsb" \
    "sub ah,ah" \
    "mov cx,ax" \
    "shl ax,1" \
    "add ax,cx" \
    "add edi,eax" \
    "lodsb" \
    "sub ah,ah" \
    "mov cx,ax" \
    "shl ax,1" \
    "add cx,ax" \
    "shr ecx,1" \
    "rep movsw" \
    "rcl ecx,1" \
    "rep movsb" \
    "mov edi,ebx" \
    "dec edx" \
    "jnz N1" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_palette_load_run_pairs(void)
{
    fd2_ani_decoder_chunk_palette_load_run_pairs_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_fill_byte @ 0x36B8A
 *
 * Chunk type 4: reads one byte and fills the whole pixel area with it:
 * data_fd2_animation_ani_decoder_target_size bytes, one 320x200 screen in
 * the game.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. The
 * original repeats the byte into all four bytes of EAX and stores
 * size / 4 dwords with REP STOSD plus the remaining 0-3 bytes with REP
 * STOSB (0x36BA5-0x36BAF). It leaves EAX, EBX, ECX and EDI changed.
 *
 * Args: none (operand at the cursor: the fill byte).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_pixels_fill_byte(void)
{
    uint8 fill;

    fill = *g_ani_cursor++;
    memset(data_fd2_animation_ani_decoder_dst_buf, fill,
           data_fd2_animation_ani_decoder_target_size);
}
#else
extern void fd2_ani_decoder_chunk_pixels_fill_byte_body(void);
#pragma aux fd2_ani_decoder_chunk_pixels_fill_byte_body = \
    "lodsb" \
    "mov ah,al" \
    "mov bx,ax" \
    "shl eax,10h" \
    "mov ax,bx" \
    "movzx ebx,word ptr data_fd2_animation_ani_decoder_target_size" \
    "mov ecx,ebx" \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "shr ecx,2" \
    "rep stosd" \
    "and bl,3" \
    "mov cl,bl" \
    "rep stosb" \
    modify [eax ebx ecx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_pixels_fill_byte(void)
{
    fd2_ani_decoder_chunk_pixels_fill_byte_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_copy_literal @ 0x36BB2
 *
 * Chunk type 5: copies the next data_fd2_animation_ani_decoder_target_size
 * stream bytes into the whole pixel area (one 320x200 screen in the
 * game). The copy runs from the front as size / 4 dwords
 * (0x36BC4 REP MOVSD) plus the remaining 0-3 bytes (0x36BCB REP MOVSB);
 * the portable C version copies the same way, so the result is the same
 * when the two areas overlap.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. It
 * leaves EBX, ECX and EDI changed (EAX is untouched).
 *
 * Args: none (operand at the cursor: target_size pixel bytes).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_pixels_copy_literal(void)
{
    uint8 *dst;
    uint32 byte_count;
    uint32 left;

    byte_count = data_fd2_animation_ani_decoder_target_size;
    dst = data_fd2_animation_ani_decoder_dst_buf;
    for (left = byte_count >> 2; left != 0; left--) {
        *(uint32 *)dst = *(uint32 *)g_ani_cursor;
        dst += sizeof(uint32);
        g_ani_cursor += sizeof(uint32);
    }
    for (left = byte_count & 3; left != 0; left--) {
        *dst++ = *g_ani_cursor++;
    }
}
#else
extern void fd2_ani_decoder_chunk_pixels_copy_literal_body(void);
#pragma aux fd2_ani_decoder_chunk_pixels_copy_literal_body = \
    "movzx ebx,word ptr data_fd2_animation_ani_decoder_target_size" \
    "mov ecx,ebx" \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "shr ecx,2" \
    "rep movsd" \
    "and bl,3" \
    "mov cl,bl" \
    "rep movsb" \
    modify [ebx ecx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_pixels_copy_literal(void)
{
    fd2_ani_decoder_chunk_pixels_copy_literal_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_decode_rle @ 0x36BCE
 *
 * Chunk type 6: RLE-decodes the stream into the pixel area until
 * data_fd2_animation_ani_decoder_target_size bytes are written (one
 * 320x200 screen in the game). Same format as
 * fd2_ani_decoder_chunk_palette_load_rle.
 *
 * Extreme input: the loop ends when the 16-bit written count equals the
 * target size (0x36BE0 CMP BX,DX / JZ), so a target size of 0 decodes
 * nothing, and a run that carries the count past the target size keeps
 * the decoder going, writing past the pixel area, until the 16-bit
 * count wraps around to it again.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. From the
 * loop head (0x36BE0) on, the bytes equal those of palette_load_rle from
 * 0x36B1E on. The original has both copies; the compiler replaces this
 * function's copy with a JMP into palette_load_rle, so the default build
 * executes one more instruction per call. It leaves EAX, EBX, ECX, EDX
 * and EDI changed.
 *
 * Args: none (operand at the cursor: the RLE data).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_pixels_decode_rle(void)
{
    uint8 *dst;
    uint16 written;
    uint16 total;
    uint8 code;
    uint8 run_length;
    uint8 fill;

    dst = data_fd2_animation_ani_decoder_dst_buf;
    written = 0;
    total = data_fd2_animation_ani_decoder_target_size;
    while (written != total) {
        code = *g_ani_cursor++;
        if ((code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG) {
            run_length = code & ANI_RLE_RUN_LENGTH_MASK;
            written += run_length;
            fill = *g_ani_cursor++;
            memset(dst, fill, run_length);
            dst += run_length;
        } else {
            *dst++ = code;
            written++;
        }
    }
}
#else
extern void fd2_ani_decoder_chunk_pixels_decode_rle_body(void);
#pragma aux fd2_ani_decoder_chunk_pixels_decode_rle_body = \
    "mov edi,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "sub bx,bx" \
    "sub ecx,ecx" \
    "mov dx,word ptr data_fd2_animation_ani_decoder_target_size" \
    "R1: cmp bx,dx" \
    "jz R3" \
    "nop" \
    "nop" \
    "nop" \
    "nop" \
    "lodsb" \
    "mov ah,al" \
    "and ah,0c0h" \
    "cmp ah,0c0h" \
    "jnz R2" \
    "nop" \
    "nop" \
    "nop" \
    "nop" \
    "and al,3fh" \
    "mov cl,al" \
    "add bx,cx" \
    "lodsb" \
    "mov ah,al" \
    "shr ecx,1" \
    "rep stosw" \
    "rcl ecx,1" \
    "rep stosb" \
    "jmp short R1" \
    "R2: stosb" \
    "inc bx" \
    "jmp short R1" \
    "R3: ret" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_pixels_decode_rle(void)
{
    fd2_ani_decoder_chunk_pixels_decode_rle_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_set_byte @ 0x36C13
 *
 * Chunk type 7: a count word followed by that many records, each a
 * 16-bit offset and one byte, stored at pixel area + offset.
 *
 * Extreme input: the count is tested after each record (0x36C29 LOOP,
 * 32-bit ECX), so a count of 0 runs 2^32 times. Offsets are not checked
 * against the target size.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. It
 * leaves EAX, EBX, ECX and EDI changed.
 *
 * Args: none (operand at the cursor: the count word and the records).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_sparse_set_byte(void)
{
    uint8 *base;
    uint32 records_left;
    uint16 offset;

    records_left = *(uint16 *)g_ani_cursor;
    g_ani_cursor += sizeof(uint16);
    base = data_fd2_animation_ani_decoder_dst_buf;
    do {
        offset = *(uint16 *)g_ani_cursor;
        g_ani_cursor += sizeof(uint16);
        base[offset] = *g_ani_cursor++;
        records_left--;
    } while (records_left != 0);
}
#else
extern void fd2_ani_decoder_chunk_sparse_set_byte_body(void);
#pragma aux fd2_ani_decoder_chunk_sparse_set_byte_body = \
    "lodsw" \
    "mov ebx,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "movzx ecx,ax" \
    "sub eax,eax" \
    "mov edi,ebx" \
    "S1: lodsw" \
    "add edi,eax" \
    "movsb" \
    "mov edi,ebx" \
    "loop S1" \
    modify [eax ebx ecx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_sparse_set_byte(void)
{
    fd2_ani_decoder_chunk_sparse_set_byte_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_set_run_byte @ 0x36C2C
 *
 * Chunk type 8: a count word followed by that many records, each a
 * 16-bit offset, a length byte and a fill byte; the fill byte is written
 * length times from pixel area + offset.
 *
 * Extreme input: the count is tested after each record (0x36C52 DEC EDX
 * / JNZ, 32-bit), so a count of 0 runs 2^32 times. Offsets and lengths
 * are not checked against the target size.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. A run is
 * written as REP STOSW of length / 2 words plus REP STOSB of the odd
 * byte (0x36C47-0x36C4E). It leaves EAX, EBX, ECX, EDX and EDI changed.
 *
 * Args: none (operand at the cursor: the count word and the records).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_sparse_set_run_byte(void)
{
    uint8 *base;
    uint32 records_left;
    uint16 offset;
    uint8 length;
    uint8 fill;

    records_left = *(uint16 *)g_ani_cursor;
    g_ani_cursor += sizeof(uint16);
    base = data_fd2_animation_ani_decoder_dst_buf;
    do {
        offset = *(uint16 *)g_ani_cursor;
        g_ani_cursor += sizeof(uint16);
        length = *g_ani_cursor++;
        fill = *g_ani_cursor++;
        memset(base + offset, fill, length);
        records_left--;
    } while (records_left != 0);
}
#else
extern void fd2_ani_decoder_chunk_sparse_set_run_byte_body(void);
#pragma aux fd2_ani_decoder_chunk_sparse_set_run_byte_body = \
    "lodsw" \
    "mov ebx,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "sub ecx,ecx" \
    "movzx edx,ax" \
    "sub eax,eax" \
    "mov edi,ebx" \
    "T1: lodsw" \
    "add edi,eax" \
    "lodsb" \
    "mov cl,al" \
    "lodsb" \
    "mov ah,al" \
    "shr ecx,1" \
    "rep stosw" \
    "rcl ecx,1" \
    "rep stosb" \
    "mov edi,ebx" \
    "dec edx" \
    "jnz T1" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_sparse_set_run_byte(void)
{
    fd2_ani_decoder_chunk_sparse_set_run_byte_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_copy_literal @ 0x36C56
 *
 * Chunk type 9: a count word followed by that many records, each a
 * 16-bit offset, a length byte and length literal bytes, copied to pixel
 * area + offset.
 *
 * Extreme input: the count is tested after each record (0x36C79 DEC EDX
 * / JNZ, 32-bit), so a count of 0 runs 2^32 times. Offsets and lengths
 * are not checked against the target size.
 *
 * Hand-written assembly in the original; the interface and the two
 * versions are described at fd2_ani_decoder_decode_frame_bytes. A record
 * is copied from the front as REP MOVSW of length / 2 words plus REP
 * MOVSB of the odd byte (0x36C6E-0x36C75); the portable C version copies
 * the same way, so the result is the same when the source overlaps the
 * pixel area. It leaves EAX, EBX, ECX, EDX and EDI changed.
 *
 * Args: none (operand at the cursor: the count word and the records).
 * Returns: none.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_ani_decoder_chunk_sparse_copy_literal(void)
{
    uint8 *base;
    uint32 records_left;
    uint8 *dst;
    uint8 length;
    uint8 words_left;

    records_left = *(uint16 *)g_ani_cursor;
    g_ani_cursor += sizeof(uint16);
    base = data_fd2_animation_ani_decoder_dst_buf;
    do {
        dst = base + *(uint16 *)g_ani_cursor;
        g_ani_cursor += sizeof(uint16);
        length = *g_ani_cursor++;
        for (words_left = length >> 1; words_left != 0; words_left--) {
            *(uint16 *)dst = *(uint16 *)g_ani_cursor;
            dst += sizeof(uint16);
            g_ani_cursor += sizeof(uint16);
        }
        if (length & 1) {
            *dst = *g_ani_cursor++;
        }
        records_left--;
    } while (records_left != 0);
}
#else
extern void fd2_ani_decoder_chunk_sparse_copy_literal_body(void);
#pragma aux fd2_ani_decoder_chunk_sparse_copy_literal_body = \
    "lodsw" \
    "mov ebx,dword ptr data_fd2_animation_ani_decoder_dst_buf" \
    "sub ecx,ecx" \
    "movzx edx,ax" \
    "sub eax,eax" \
    "mov edi,ebx" \
    "U1: lodsw" \
    "add edi,eax" \
    "lodsb" \
    "mov cl,al" \
    "shr ecx,1" \
    "rep movsw" \
    "rcl ecx,1" \
    "rep movsb" \
    "mov edi,ebx" \
    "dec edx" \
    "jnz U1" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_ani_decoder_chunk_sparse_copy_literal(void)
{
    fd2_ani_decoder_chunk_sparse_copy_literal_body();
}
#pragma on (check_stack)
#endif

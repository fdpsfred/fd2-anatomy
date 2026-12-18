/*
 * anidec.c — ANI file frame decoder chunk handlers.
 *
 * Each handler processes one chunk type from the ANI delta stream.
 * Called via dispatch table data_fd2_animation_ani_decoder_frame_dispatch_table.
 *
 * Original binary uses ESI register as stream cursor (LODSB/LODSW).
 * C version uses file-scope static g_ani_cursor instead.
 */

#include "fd2.h"
#include <string.h>

static uint8 *g_ani_cursor;

/* ANI frame decoder output state @ 0x52760..0x52769, set once per playback by
 * fd2_ani_decoder_set_target_buffer before the frame loop of
 * fd2_play_ani_file_animation_sequence. */

/* Byte count of the whole pixel output area @ 0x52760. The whole-target
 * chunk handlers fill, copy or RLE-decode exactly this many bytes from
 * data_fd2_animation_ani_decoder_dst_buf. The only caller passes 0xFA00, one
 * 320x200 screen. */
uint16 data_fd2_animation_ani_decoder_target_size;

/* Base of the pixel output area @ 0x52762. The whole-target handlers write
 * from offset 0; the sparse handlers write at base + offset. */
uint8 *data_fd2_animation_ani_decoder_dst_buf;

/* Base of the 0x300-byte palette output area @ 0x52766. Only written through:
 * the four palette chunk handlers store 256 RGB triples here. */
uint8 *data_fd2_animation_ani_decoder_palette_buf;

/* ----------------------------------------------------------------
 * fd2_ani_decoder_set_target_buffer @ 0x36C7D
 *
 * Stores the three decoder target-buffer parameters into the adjacent
 * globals consumed by the chunk handlers:
 *   width   -> target_width @ 0x52760 (per-chunk output byte length)
 *   dst_buf -> dst_buf      @ 0x52762 (destination linear address)
 *   src_buf -> src_buf      @ 0x52766 (palette-area base address)
 * Called once per frame by fd2_play_ani_file_animation_sequence before
 * fd2_ani_decoder_decode_frame_bytes runs. Void return, no state read.
 * ---------------------------------------------------------------- */
void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf,
                                        uint32 palette_buf)
{
    data_fd2_animation_ani_decoder_target_size = size;
    data_fd2_animation_ani_decoder_dst_buf = (uint8 *)dst_buf;
    data_fd2_animation_ani_decoder_palette_buf = (uint8 *)palette_buf;
}

/* ----------------------------------------------------------------
 * fd2_ani_decoder_decode_frame_bytes @ 0x36C9E
 *
 * Top-level ANI frame decoder. Points the shared stream cursor
 * g_ani_cursor at src_buf_ptr, then runs chunk_count iterations: each
 * reads one chunk-type byte and dispatches it through
 * data_fd2_animation_ani_decoder_frame_dispatch_table[chunk_type]().
 * Only the chunk-type byte is consumed here; each handler advances the
 * same g_ani_cursor by however many operand bytes it needs, so the
 * cursor walks the whole stream cooperatively (mirrors the binary's
 * single ESI loaded once before the loop, advanced by LODSB and by
 * every handler). Called once per frame after
 * fd2_ani_decoder_set_target_buffer sets the output triple. No return.
 * ---------------------------------------------------------------- */
void fd2_ani_decoder_decode_frame_bytes(uint16 chunk_count,
                                         uint32 src_buf_ptr)
{
    uint8 chunk_type;

    if (chunk_count == 0) return;
    g_ani_cursor = (uint8 *)src_buf_ptr;
    while (chunk_count != 0) {
        chunk_type = *g_ani_cursor++;
        ((void (*)(void))
            data_fd2_animation_ani_decoder_frame_dispatch_table
                [chunk_type])();
        chunk_count--;
    }
}

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_fill_byte @ 0x36AE7
 *
 * Fill entire 768-byte palette area with one byte value.
 * ---------------------------------------------------------------- */
void fd2_ani_decoder_chunk_palette_fill_byte(void)
{
    uint8 val;

    val = *g_ani_cursor++;
    memset((void *)data_fd2_animation_ani_decoder_palette_buf, val,
           VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color));
}

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_literal @ 0x36B01
 *
 * Copy 768 bytes from stream to palette area, one dword at a time from
 * the front (REP MOVSD, 0x36B0C).
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_rle @ 0x36B0F
 *
 * RLE decode 768 bytes to palette area. C0-FF = run header. The loop
 * ends when the 16-bit written count equals 0x300 (0x36B1E CMP BX,DX /
 * JZ).
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_palette_load_run_pairs @ 0x36B51
 *
 * Read count, then count pairs of (start_color, n_colors)
 * each followed by n_colors*3 literal RGB bytes. The count is tested
 * after each run (0x36B86 DEC EDX / JNZ), so 0 runs 2^32 times.
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_fill_byte @ 0x36B8A
 *
 * Fill target_width bytes in row buffer with one byte value.
 * ---------------------------------------------------------------- */
void fd2_ani_decoder_chunk_pixels_fill_byte(void)
{
    uint8 val;
    uint16 width;

    val = *g_ani_cursor++;
    width = data_fd2_animation_ani_decoder_target_size;
    memset((void *)data_fd2_animation_ani_decoder_dst_buf, val, width);
}

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_copy_literal @ 0x36BB2
 *
 * Copy target_width bytes from stream to row buffer, dwords then the
 * remaining 0-3 bytes, from the front (0x36BC4 REP MOVSD, 0x36BCB
 * REP MOVSB).
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_pixels_decode_rle @ 0x36BCE
 *
 * RLE decode target_width bytes to row buffer. Same format as
 * palette RLE (C0-FF = run header). The loop ends when the 16-bit
 * written count equals the target size (0x36BE0 CMP BX,DX / JZ).
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_set_byte @ 0x36C13
 *
 * Read count, then count (offset, byte) pairs. Set one byte at
 * each offset in row buffer. The count is tested after each record
 * (0x36C29 LOOP), so 0 runs 2^32 times.
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_set_run_byte @ 0x36C2C
 *
 * Read count, then count (offset, length, fill_byte) records.
 * Run-fill at each offset in row buffer. The count is tested after
 * each record (0x36C52 DEC EDX / JNZ), so 0 runs 2^32 times.
 * ---------------------------------------------------------------- */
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

/* ----------------------------------------------------------------
 * fd2_ani_decoder_chunk_sparse_copy_literal @ 0x36C56
 *
 * Read count, then count (offset, length) + literal bytes.
 * Copy literal bytes at each offset in row buffer, words then the
 * odd byte, from the front (0x36C70 REP MOVSW, 0x36C75 REP MOVSB). The
 * count is tested after each record (0x36C79 DEC EDX / JNZ), so 0 runs
 * 2^32 times.
 * ---------------------------------------------------------------- */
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

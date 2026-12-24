/*
 * blitspr.c — sprite / rectangle blit primitives
 */

#include <string.h>
#include <stdlib.h>
#include "fd2.h"

/* data_fd2_graphics_glyph_blit_state @ 0x627A3
 *
 * Memory operands of two hand-written blitters, valid only during a call.
 * fd2_blit_glyph_1bpp_with_outline stores its seven arguments here and reads all
 * but bg_color back (0x4EA31-0x4EABA). fd2_blit_sprite_with_stride_setup stores
 * only pitch (0x4E9F1), for fd2_blit_sprite_with_stride_loop (0x4EA0D). */
glyph_blit_state data_fd2_graphics_glyph_blit_state;

/* data_fd2_graphics_sprite_mask_blit_width @ 0x6017B
 *
 * Width in pixels of the mask sprite that
 * fd2_blit_palette_remap_with_sprite_mask is applying, taken from the sprite's
 * image_header (0x4E459) and reloaded as the column count of every row
 * (0x4E46C). */
uint16 data_fd2_graphics_sprite_mask_blit_width;

/* data_fd2_graphics_rle_blit_cur_width @ 0x627B4
 *
 * Width in pixels of the image or screen block being copied, valid only during
 * a call. Set on entry by fd2_rle_blit_sprite, fd2_rle_blit_with_palette_remap,
 * fd2_restore_screen_block_from_buffer and fd2_save_screen_block_to_buffer, and
 * reloaded for every row; it does not count down. */
uint16 data_fd2_graphics_rle_blit_cur_width;

/* data_fd2_graphics_rle_blit_remaining_rows @ 0x627B6
 *
 * Height in rows, set together with data_fd2_graphics_rle_blit_cur_width by the
 * same four functions. The two RLE blits count it down to 0, one per row drawn
 * (0x4E62F, 0x4E6ED, 0x4E764, 0x4E7EA); the screen block loops copy it to a
 * register and leave it unchanged (0x4E956, 0x4E9A2). */
uint16 data_fd2_graphics_rle_blit_remaining_rows;

/* data_fd2_graphics_sprite_blit_scaler_loop_state @ 0x627BA
 *
 * Destination stride and remaining output rows of
 * fd2_blit_sprite_scaled_with_skip, valid only during a call. rows_remaining
 * starts at data_fd2_graphics_sprite_blit_scale_den (0x4EB1E-0x4EB25). */
sprite_scaler_loop_state data_fd2_graphics_sprite_blit_scaler_loop_state;

/* data_fd2_graphics_sprite_blit_src_width @ 0x627C0
 *
 * Source width in pixels of the sprite that fd2_blit_sprite_scaled_with_skip is
 * drawing, from its image_header (0x4EB0E). It is both the source row stride and
 * the threshold of the column accumulator (0x4EB3E, 0x4EB61). */
uint16 data_fd2_graphics_sprite_blit_src_width;

/* data_fd2_graphics_sprite_blit_src_height @ 0x627C2
 *
 * Source height in rows of the sprite that fd2_blit_sprite_scaled_with_skip is
 * drawing, from its image_header (0x4EB16). Threshold of the row accumulator:
 * source rows are skipped while the accumulator is below it, and it is
 * subtracted for every output row (0x4EB35-0x4EB49). */
uint16 data_fd2_graphics_sprite_blit_src_height;

/* data_fd2_graphics_sprite_blit_scale_num @ 0x627C4
 *
 * Output width in pixels of fd2_blit_sprite_scaled_with_skip (the low 16 bits of
 * its scale_num argument): the column count of every output row and the step of
 * the column accumulator (0x4EB54-0x4EB67). The horizontal scale is this value /
 * data_fd2_graphics_sprite_blit_src_width. */
uint16 data_fd2_graphics_sprite_blit_scale_num;

/* data_fd2_graphics_sprite_blit_scale_den @ 0x627C6
 *
 * Output height in rows of fd2_blit_sprite_scaled_with_skip (the low 16 bits of
 * its scale_den argument): the number of output rows and the step of the row
 * accumulator (0x4EB1E, 0x4EB40). The vertical scale is this value /
 * data_fd2_graphics_sprite_blit_src_height; it is not the denominator of
 * data_fd2_graphics_sprite_blit_scale_num. */
uint16 data_fd2_graphics_sprite_blit_scale_den;

/* data_fd2_graphics_shimmer_offset_table_16b @ 0x627C8
 *
 * Horizontal source offset, in pixels, of each row of the rippling chapter
 * background drawn by fd2_blit_buffer_with_per_row_offset. The index is
 * (data_fd2_graphics_bg_animation_frame_idx + row) modulo 16; the frame index
 * advances by one per redraw, which makes the ripple move. */
const uint8 data_fd2_graphics_shimmer_offset_table_16b[16] = {
    2, 3, 3, 4, 4, 4, 3, 3, 2, 1, 1, 0, 0, 0, 1, 1
};

/* ----------------------------------------------------------------
 * fd2_blit_rectangle @ 0x11EB0
 *
 * Copies a rectangle of row_count rows, row_bytes bytes each, from src
 * to dst, one memmove per row. After each row the source and the
 * destination advance by their own pitch, so the two buffers may have
 * different layouts (for example the battle compositor's work area,
 * pitch WORK_AREA_PITCH, and the VGA screen, pitch SCREEN_PITCH).
 *
 * This is the final stage of most frame updates: callers push the
 * composed work area or a saved snapshot to the screen at SCREEN_BASE
 * (or the battle view at SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET), and
 * take snapshots of the screen the same way.
 *
 * Args (cdecl, all on the stack):
 *   dst       - linear address of the destination rectangle's top-left byte
 *   dst_pitch - bytes added to the destination address after each row
 *   src       - linear address of the source rectangle's top-left byte
 *   src_pitch - bytes added to the source address after each row
 *   row_bytes - bytes copied per row (the memmove length)
 *   row_count - number of rows; compared signed against the row counter,
 *               so a value <= 0 copies nothing
 * ---------------------------------------------------------------- */
void fd2_blit_rectangle(uint32 dst, uint32 dst_pitch, uint32 src,
                        uint32 src_pitch, uint32 row_bytes, int32 row_count)
{
    int32 row;

    for (row = 0; row < row_count; row++) {
        memmove((void *)dst, (void *)src, row_bytes);
        dst += dst_pitch;
        src += src_pitch;
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_indexed_sprite_with_alloc @ 0x15E9E (2 callers)
 *
 * Draws a sprite with transparent zero pixels at (x, y) of a destination
 * surface and returns a backup of the pixels it covered, so that the
 * caller can later put them back.
 *
 * The block is the sprite's size: width and height are the image_header
 * words of sprite_hdr, read sign-extended (MOVSX at 0x15EB3, 0x15EB9).
 * Its top left pixel is block_offset = y * dst_pitch + x bytes past dst.
 * A buffer of width * height + sizeof(saved_screen_block_header) bytes is
 * malloc'd, fd2_save_screen_block_to_buffer copies the block into it
 * behind the header (width, height, block_offset), and
 * fd2_blit_sprite_with_stride_setup then draws the sprite at
 * dst + block_offset. malloc's result is not checked.
 *
 * Both callers, fd2_play_dialog_open_animation and
 * fd2_close_dialog_panels_then_slide_out_to_cursor, slide the dialog-open
 * sprite across the screen (dst = SCREEN_BASE, dst_pitch = SCREEN_PITCH):
 * each frame draws it with this function, waits, and hands the returned
 * buffer to fd2_cleanup_dialog_sprite_buffer, which restores the block
 * and frees the buffer.
 *
 * Args (cdecl, all on the stack):
 *   sprite_hdr - linear address of the sprite: an image_header, then
 *                width * height pixel bytes (0 = transparent)
 *   dst        - linear address of the destination surface; also the
 *                base the backup is copied from
 *   dst_pitch  - bytes per destination row
 *   x          - column of the block's top left pixel
 *   y          - row of the block's top left pixel
 * Returns: the malloc'd backup buffer.
 * ---------------------------------------------------------------- */
saved_screen_block_header *fd2_blit_indexed_sprite_with_alloc(
    uint32 sprite_hdr, uint32 dst, uint32 dst_pitch, uint32 x, uint32 y)
{
    int32 width;
    int32 height;
    uint32 block_offset;
    saved_screen_block_header *backup;

    width = (int16)((image_header *)sprite_hdr)->width;
    height = (int16)((image_header *)sprite_hdr)->height;
    block_offset = y * dst_pitch + x;

    backup = (saved_screen_block_header *)malloc(width * height
                                                 + sizeof(saved_screen_block_header));
    fd2_save_screen_block_to_buffer((uint32)backup, (uint32)width,
                                    (uint32)height, dst, block_offset, dst_pitch);
    fd2_blit_sprite_with_stride_setup(block_offset + dst, sprite_hdr, dst_pitch);
    return backup;
}

/* ----------------------------------------------------------------
 * fd2_alloc_and_blit_indexed_sprite_chunk @ 0x15F0E
 *
 * Draws sprite sprite_idx of a sprite sheet into a surface and returns
 * a malloc'd copy of the block it covered.
 *
 * sheet_base: address of the sprite sheet. A 6-byte header is followed
 *     by one int32 per sprite: the offset of the sprite's image_header
 *     from sheet_base. The width and height are read sign-extended.
 * dst: base address of the destination surface.
 * surface_pitch: bytes per row of the destination surface.
 * col_offset, row_idx: the sprite's top left corner, at byte offset
 *     row_idx * surface_pitch + col_offset from dst.
 * sprite_idx: the sprite's index in the sheet.
 *
 * The buffer holds a saved_screen_block_header and width * height
 * bytes; fd2_save_screen_block_to_buffer fills it before the sprite is
 * drawn by fd2_blit_sprite_with_decoded_pixels. Some callers keep the
 * returned buffer to put the block back or to free it, others drop it.
 * ---------------------------------------------------------------- */
uint32 fd2_alloc_and_blit_indexed_sprite_chunk(uint32 sheet_base, uint32 dst,
                                               uint32 surface_pitch,
                                               uint32 col_offset, uint32 row_idx,
                                               uint32 sprite_idx)
{
    uint32 dst_off;
    int32 width;
    int32 height;
    void *save_buf;

    /* From here on sheet_base addresses the sprite's image_header. The
     * parameter itself is advanced, as in the original
     * (0x15F1F-0x15F27 ADD ESI,[ESI+EDI*4+6]); a separate local makes the
     * compiler scale the index in its own register first. */
    sheet_base += *(int32 *)(sheet_base + sprite_idx * 4 + sizeof(tile_sheet_header));
    width = (int16)((image_header *)sheet_base)->width;
    height = (int16)((image_header *)sheet_base)->height;
    dst_off = row_idx * surface_pitch + col_offset;

    save_buf = malloc(width * height + sizeof(saved_screen_block_header));
    fd2_save_screen_block_to_buffer((uint32)save_buf, (uint32)width,
                                    (uint32)height, dst, dst_off, surface_pitch);
    /* Written dst + dst_off: with dst_off + dst the compiler keeps dst_off
     * in a stack slot instead of EBP (original 0x15F35-0x15F3E, 0x15F72). */
    fd2_blit_sprite_with_decoded_pixels(dst + dst_off, sheet_base, surface_pitch);
    return (uint32)save_buf;
}

/* ----------------------------------------------------------------
 * fd2_blit_sheet_sprite_at_offset @ 0x1685C
 *
 * Draw sprite sprite_idx of a sprite sheet opaquely at dst, a surface
 * address whose rows are dst_pitch bytes apart.
 *
 * The sheet's table of 4-byte sprite offsets starts at sheet + 6; each
 * entry is the byte offset from the sheet start to that sprite's
 * image_header. sprite_idx is not range-checked. The sprite found there
 * (image_header, then width * height raw pixels) is copied by
 * fd2_blit_sprite_raw_with_header. Nothing is returned.
 *
 * 9 functions call it from 45 call sites. 43 of them pass
 * data_fd2_ui_anim_sprite_sheet_ptr: the 17 tile sprites of a dialog
 * frame (fd2_assemble_dialog_frame_layered), the input-wait blink
 * marker, the stat panel, inventory and shop grids, the spell list and
 * the HP / bar segments. The other 2 (fd2_render_shop_item_grid at
 * 0x2DEAF, fd2_render_promote_members_grid at 0x30B4A) pass
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr for the gold sprite.
 * ---------------------------------------------------------------- */
void fd2_blit_sheet_sprite_at_offset(uint32 dst, uint32 dst_pitch,
                                     uint32 sheet, uint32 sprite_idx)
{
    /* From the sheet to the sprite. Added to the parameter itself, as the
     * original reads the table entry in one instruction (0x16867-0x1686F);
     * a separate variable takes two more. */
    sheet += *(int32 *)(sheet + 6 + sprite_idx * 4);
    fd2_blit_sprite_raw_with_header(dst, sheet, dst_pitch);
}

/* ----------------------------------------------------------------
 * fd2_blit_indexed_sprite_rle @ 0x16886 (11 callers)
 *
 * Draws sprite sprite_idx of a sprite sheet into the buffer dst, at its
 * top left corner (0, 0), with fd2_rle_blit_sprite in
 * RLE_PALETTE_OP_PASSTHROUGH mode: pixel bytes are copied unchanged and
 * the stream's skip runs leave dst untouched (transparent pixels).
 *
 * The sheet starts with a 6-byte header followed by a table of int32
 * byte offsets, one per sprite, each counted from the sheet start to
 * that sprite's RLE image (width, height, command stream). sprite_idx is
 * not range-checked.
 *
 * Callers place the sprite by passing a dst that already points at the
 * target pixel (for example PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y))
 * together with that buffer's row pitch. They draw menu backgrounds,
 * shop and inventory icons, status panels and number digits.
 *
 * Args (cdecl, four uint32 on the stack; the caller pops them):
 *   dst        -- linear address of the destination's first pixel
 *   dst_pitch  -- destination row pitch in bytes
 *   sheet      -- linear address of the sprite sheet
 *   sprite_idx -- index into the sheet's offset table
 * ---------------------------------------------------------------- */
void fd2_blit_indexed_sprite_rle(uint32 dst, uint32 dst_pitch,
                                   uint32 sheet, uint32 sprite_idx)
{
    /* From the sheet to the sprite. Added to the parameter itself, as the
     * original reads the table entry in one instruction (0x16891-0x16899);
     * a separate variable takes two more. */
    sheet += *(int32 *)(sheet + 6 + sprite_idx * 4);
    fd2_rle_blit_sprite(sheet, 0, 0, dst, dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
}

/* ----------------------------------------------------------------
 * fd2_fill_screen_rect_with_byte @ 0x1F6EF (1 caller, 2 call sites)
 *
 * Fills a solid square of one palette index directly on the visible VGA
 * screen (SCREEN_BASE), with no off-screen buffer. (x, y) is the top left
 * pixel, color the byte written, and size is one more than the side of
 * the square: both the row count and the bytes per row are size - 1.
 * The row loop compares signed ((int)row < (int)(size - 1)), so a size
 * of 0 or 1, or any size above 0x80000000, fills nothing.
 *
 * The sole caller, fd2_open_tactical_overview_zoom, passes its zoom level
 * (4 or 3) as size, so each unit marker and the cursor marker on the
 * tactical overview are 3 x 3 or 2 x 2 pixels.
 * ---------------------------------------------------------------- */
void fd2_fill_screen_rect_with_byte(uint32 x, uint32 y, uint32 color,
                                    uint32 size)
{
    uint32 row_ptr;
    uint32 row;

    row_ptr = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y);
    for (row = 0; (int32)row < (int32)(size - 1); row++) {
        memset((void *)row_ptr, color, size - 1);
        row_ptr += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_money_digit_sprite @ 0x2D620 (2 callers)
 *
 * Draws one frame of a rolling gold digit: copies MONEY_DIGIT_HEIGHT rows
 * of MONEY_DIGIT_WIDTH bytes from the digit strip of the current menu
 * screen atlas (data_fd2_ui_menu_screen_sprite_atlas_buf_ptr) to dst_buf,
 * dst_stride bytes per destination row.
 *
 * The atlas starts with a 6-byte header and a table of int32 byte offsets
 * from the atlas start; entry 2 (atlas + 0xE) locates the digit strip, an
 * image_header (width 6, height 99) followed by the pixel rows. The strip
 * stacks the digits 0..9 and then 0 again, MONEY_DIGIT_HEIGHT rows each,
 * so a digit rolling from 9 reaches 0. sprite_idx is the first strip row
 * to copy, sprite_idx * MONEY_DIGIT_WIDTH bytes past the first pixel row.
 *
 * fd2_animate_money_increment and fd2_animate_money_decrement call it once
 * per changing digit in each animation frame, followed by
 * delay(10); the frame length includes this copy.
 *
 * Args (cdecl):
 *   dst_buf    - linear address of the top-left destination pixel
 *   dst_stride - bytes between destination rows (SCREEN_PITCH from both
 *                callers)
 *   sprite_idx - first strip row: digit * MONEY_DIGIT_HEIGHT + frame
 * ---------------------------------------------------------------- */
void fd2_blit_money_digit_sprite(uint32 dst_buf, uint32 dst_stride,
                                 uint32 sprite_idx)
{
    uint32 src_row;
    uint32 row;

    /* digit strip pixels, then down to the first row to copy (0x2D63F-0x2D647) */
    src_row = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
              + *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0xE)
              + sizeof(image_header);
    src_row += sprite_idx * MONEY_DIGIT_WIDTH;
    for (row = 0; (int32)row < (int)MONEY_DIGIT_HEIGHT; row++) {  /* signed compare */
        memmove((void *)dst_buf, (void *)src_row, MONEY_DIGIT_WIDTH);
        dst_buf += dst_stride;
        src_row += MONEY_DIGIT_WIDTH;
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_palette_remap_with_sprite_mask @ 0x4E445 (1 caller)
 *
 * Recolors a rectangle of the destination in place through a 256-byte
 * palette translation table, only where a mask says so: every
 * destination pixel whose mask byte is non-zero is replaced by
 * remap_table[pixel]; pixels under a zero mask byte are left as they
 * are. sprite_mask points at an image_header (width = pixels per row,
 * height = rows) followed by width x height mask bytes, row after row;
 * the mask cursor runs on from one row into the next, and the
 * destination moves to the next row by stride - width bytes.
 *
 * The width is also stored in data_fd2_graphics_sprite_mask_blit_width
 * (0x4E45B), and the column counter is reloaded from that global at the
 * start of every row (0x4E46C).
 *
 * The only call is at 0x21D0D in
 * fd2_execute_aoe_spell_with_caster_portrait_radial_scatter, which
 * passes a frame of the effect sheet (data_fd2_resource_portrait_sheet_ptr)
 * as the mask and one of the palette-remap tables at
 * data_fd2_tile_anim_table_base. That function has no caller in the
 * original (no CALL, JMP or fixup reaches its entry 0x21BD0), so the
 * game never runs this one.
 *
 * Both loops test at the bottom. The column LOOP at 0x4E480 counts in
 * 32-bit ECX (ECX is zeroed at 0x4E468 and CX loaded from the width
 * global at 0x4E46C), so a width of 0 runs 2^32 pixels per row; the row
 * counter is the 16-bit DEC DX at 0x4E484, so a height of 0 runs 65536
 * rows. The width is zero-extended before it is subtracted from stride
 * (0x4E457, 0x4E461); the table index is the zero-extended pixel (EAX is
 * zeroed at 0x4E46A and only AL is loaded afterwards).
 *
 * Hand-written assembly in the original (no __CHK stack probe): after
 * PUSH EBP / MOV EBP,ESP it overwrites EBP with remap_table and uses it
 * as the table base, reads the header with LODSW and the mask with
 * LODSB, and counts the columns with LOOP. WPP386 9.5a cannot produce
 * that body from portable C, and the instruction count is part of the
 * drawing time. So the default build keeps the whole body as #pragma aux
 * inline assembly that executes the original's instructions one for
 * one, with no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body saves
 * and restores EBX, ESI, EDI and EBP itself and leaves EAX, ECX and EDX
 * changed, inside the header's modify [eax ebx ecx edx]; nothing is
 * returned.
 *
 * Args (cdecl):
 *   dst         -- top-left destination pixel, read and rewritten
 *   sprite_mask -- image_header followed by the mask bytes
 *   stride      -- bytes from one destination row to the next
 *   remap_table -- linear address of the 256-byte translation table
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_palette_remap_with_sprite_mask(uint8 *dst, uint16 *sprite_mask,
                                             uint32 stride, uint32 remap_table)
{
    uint8 *mask_ptr;
    uint32 row_advance;
    uint32 col_remain;
    uint16 row_remain;

    data_fd2_graphics_sprite_mask_blit_width = ((image_header *)sprite_mask)->width;
    row_advance = stride - data_fd2_graphics_sprite_mask_blit_width;
    row_remain = ((image_header *)sprite_mask)->height;
    mask_ptr = (uint8 *)sprite_mask + sizeof(image_header);
    do {
        col_remain = data_fd2_graphics_sprite_mask_blit_width;
        do {
            if (*mask_ptr != 0) {
                *dst = *(uint8 *)(remap_table + *dst);
            }
            mask_ptr++;
            dst++;
            col_remain--;
        } while (col_remain != 0);
        dst += row_advance;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_palette_remap_with_sprite_mask_body(void);
#pragma aux fd2_blit_palette_remap_with_sprite_mask_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov ebx,[ebp+10h]" \
    "mov ebp,[ebp+14h]" \
    "xor eax,eax" \
    "lodsw" \
    "mov word ptr data_fd2_graphics_sprite_mask_blit_width,ax" \
    "sub ebx,eax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "xor eax,eax" \
    "T1: mov cx,word ptr data_fd2_graphics_sprite_mask_blit_width" \
    "T2: lodsb" \
    "or al,al" \
    "jz T3" \
    "mov al,[edi]" \
    "mov al,[eax+ebp]" \
    "mov [edi],al" \
    "T3: inc edi" \
    "loop T2" \
    "add edi,ebx" \
    "dec dx" \
    "jnz T1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_blit_palette_remap_with_sprite_mask(uint8 *dst, uint16 *sprite_mask,
                                             uint32 stride, uint32 remap_table)
{
    fd2_blit_palette_remap_with_sprite_mask_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_rle_blit_sprite @ 0x4E63D (20 callers)
 *
 * Draws an RLE image into a buffer in one of three palette modes. Its
 * callers draw the cinematic, spell and ending backgrounds, the terrain
 * platforms under the units, the town pictures, the status backdrops, the
 * sprite sheet icons of fd2_blit_indexed_sprite_rle and the anim_sheet
 * frames of fd2_blit_indexed_sprite (unit sprites, summons, spell effects).
 *
 * rle_stream points at an image_header (width = pixels per row, height =
 * rows) followed by the command bytes. The two header words are stored
 * in data_fd2_graphics_rle_blit_cur_width and
 * data_fd2_graphics_rle_blit_remaining_rows; every row reloads its
 * column count from the first, and the second is the row counter. A
 * command byte holds the operation in bits 7..6 and the run length
 * minus 1 in bits 5..0 (len = 1..64):
 *   00 fill:         the next byte gives the colour of len pixels
 *   01 spaced fill:  the next byte gives the colour of every other
 *                    pixel: skip one, write one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes give the colours of len pixels
 *   11 skip:         len pixels are left unchanged
 * The first pixel is at dst_buf + dst_y * stride + dst_x; at the end of
 * a row the destination moves on by stride - width.
 *
 * palette_op turns each source byte into the colour written:
 *   RLE_PALETTE_OP_PASSTHROUGH -- the source byte itself;
 *   low 16 bits above 0xFF     -- tint: ((source + bits 15..8)
 *                                 & (TINT_RAMP_COLOR_COUNT - 1))
 *                                 + bits 7..0, a colour of the 8-entry
 *                                 ramp that starts at bits 7..0;
 *   otherwise                  -- silhouette: every drawn pixel is
 *                                 bits 7..0; the source bytes are
 *                                 stepped over without being read.
 * The comparison with RLE_PALETTE_OP_PASSTHROUGH takes all 32 bits
 * (0x4E679), the one with 0xFF only the low 16 bits, unsigned (0x4E67E
 * CMP AX,0xFF / JA), so bits 31..16 matter only for the first.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is 16 bits (BX, or BP in the tint mode), and a row ends only when a
 * command brings it to exactly 0 (OR / JNZ after every command, for
 * example 0x4E6A9, 0x4E6C0, 0x4E6D5, 0x4E6E6): a command that runs past
 * the width wraps it and the row goes on reading commands, and a width
 * of 0 runs until the count wraps back to 0. The row counter is the
 * 16-bit word at data_fd2_graphics_rle_blit_remaining_rows (DEC / JNZ at
 * 0x4E6ED, 0x4E764, 0x4E7EA), so a height of 0 runs 65536 rows.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSW
 * and LODSB read the stream, the command bits are shifted into the carry
 * flag and tested with JC, the runs are written with REP STOSB, REP
 * MOVSB, STOSB and LOOP, each mode has its own copy of the loops with
 * its own POP / RET exit (0x4E6F6, 0x4E76D, 0x4E7F3), and the tint mode
 * keeps the mode in BX and counts the columns in BP (0x4E772-0x4E775)
 * until the POP EBP at the end. WPP386 9.5a cannot produce that body
 * from portable C, and the instruction count is part of the drawing time
 * of every animation frame that draws a sprite or a backdrop. So the
 * default build keeps the whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack probe;
 * the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The body saves and restores EBX, ESI,
 * EDI and EBP and changes EAX, ECX and EDX; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (it holds the
 * last pixel or command byte), so there is no return value.
 *
 * Args (cdecl):
 *   rle_stream -- linear address of the image_header; the command bytes
 *                 follow it
 *   dst_x      -- destination column of the first pixel
 *   dst_y      -- destination row of the first pixel
 *   dst_buf    -- linear address of the destination buffer
 *   stride     -- bytes from one destination row to the next
 *   palette_op -- RLE_PALETTE_OP_PASSTHROUGH or an encoded tint or
 *                 silhouette operation (enum rle_palette_op)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_rle_blit_sprite(uint32 rle_stream, int32 dst_x, int32 dst_y,
                         uint32 dst_buf, int32 stride, uint32 palette_op)
{
    const uint8 *stream;
    uint8 *dst;
    uint32 row_advance;
    uint16 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint8 color_base;
    uint8 rotation_key;
    int passthrough;
    int tint;
    uint32 run_remain;

    data_fd2_graphics_rle_blit_cur_width = ((image_header *)rle_stream)->width;
    data_fd2_graphics_rle_blit_remaining_rows = ((image_header *)rle_stream)->height;
    stream = (const uint8 *)rle_stream + sizeof(image_header);
    dst = (uint8 *)(dst_buf + (uint32)dst_y * (uint32)stride + (uint32)dst_x);
    row_advance = (uint32)stride - (uint32)data_fd2_graphics_rle_blit_cur_width;
    passthrough = (palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH);
    tint = !passthrough && (uint16)palette_op > 0xFF;
    color_base = (uint8)palette_op;
    rotation_key = (uint8)(palette_op >> 8);

/* The colour written for the source byte src (see palette_op above). */
#define RLE_SPRITE_COLOR(src) \
    (passthrough ? (uint8)(src) \
     : tint ? (uint8)((((src) + rotation_key) & (TINT_RAMP_COLOR_COUNT - 1)) + color_base) \
     : color_base)

    do {
        col_remain = data_fd2_graphics_rle_blit_cur_width;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = RLE_SPRITE_COLOR(*stream);
                stream++;
                run_remain = len;
                do {
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = RLE_SPRITE_COLOR(*stream);
                stream++;
                run_remain = len;
                do {
                    dst++;
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst++ = RLE_SPRITE_COLOR(*stream);
                    stream++;
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst += row_advance;
        data_fd2_graphics_rle_blit_remaining_rows--;
    } while (data_fd2_graphics_rle_blit_remaining_rows != 0);

#undef RLE_SPRITE_COLOR
}
#else
/* The body is longer than one #pragma aux section may be, so it is six
 * sections run back to back: read the arguments and the header and
 * choose the mode, the passthrough loops, then the silhouette and the
 * tint loops, each in two sections (the row start with the two fill
 * operations, then the copy and skip operations with the row end and
 * the exit). The passthrough and silhouette exits return with RET from
 * inside the body; the tint exit is the end of the function. The jumps
 * between sections, the rel32 JA at 0x4E682 and the short forward JMPs
 * that the inline assembler would encode as rel32 are written as db with
 * the original's encoding. */
extern void fd2_rle_blit_sprite_setup(void);
extern void fd2_rle_blit_sprite_passthrough(void);
extern void fd2_rle_blit_sprite_silhouette_fill(void);
extern void fd2_rle_blit_sprite_silhouette_copy_skip(void);
extern void fd2_rle_blit_sprite_tint_fill(void);
extern void fd2_rle_blit_sprite_tint_copy_skip(void);

#pragma aux fd2_rle_blit_sprite_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_cur_width,ax" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_remaining_rows,ax" \
    "mov ecx,[ebp+0ch]" \
    "mov eax,[ebp+10h]" \
    "mov edi,[ebp+14h]" \
    "mov edx,[ebp+18h]" \
    "push edx" \
    "mul edx" \
    "add edi,eax" \
    "add edi,ecx" \
    "xor eax,eax" \
    "mov ax,data_fd2_graphics_rle_blit_cur_width" \
    "pop edx" \
    "sub edx,eax" \
    "xor ecx,ecx" \
    "mov eax,[ebp+1ch]" \
    "cmp eax,-1" \
    "db 74h,0eh" /* JE P1 */ \
    "cmp ax,0ffh" \
    "db 0fh,87h,0eah,0,0,0" /* JA T1 */ \
    "mov ah,al" \
    "db 0ebh,6fh" /* JMP S1 */ \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_sprite_passthrough = \
    "P1: mov bx,data_fd2_graphics_rle_blit_cur_width" \
    "P2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "jc P5" \
    "shl cl,1" \
    "jc P3" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "lodsb" \
    "rep stosb" \
    "or bx,bx" \
    "jnz P2" \
    "db 0ebh,3bh" /* JMP P7 */ \
    "P3: shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "sub bx,cx" \
    "lodsb" \
    "P4: inc edi" \
    "stosb" \
    "loop P4" \
    "or bx,bx" \
    "jnz P2" \
    "db 0ebh,24h" /* JMP P7 */ \
    "P5: shl cl,1" \
    "jc P6" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "rep movsb" \
    "or bx,bx" \
    "jnz P2" \
    "db 0ebh,0fh" /* JMP P7 */ \
    "P6: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bx,cx" \
    "or bx,bx" \
    "jnz P2" \
    "P7: add edi,edx" \
    "dec word ptr data_fd2_graphics_rle_blit_remaining_rows" \
    "jnz P1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    "ret" \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_sprite_silhouette_fill = \
    "S1: mov bx,data_fd2_graphics_rle_blit_cur_width" \
    "S2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,31h" /* JC K1 */ \
    "shl cl,1" \
    "jc S3" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "inc esi" \
    "mov al,ah" \
    "rep stosb" \
    "or bx,bx" \
    "jnz S2" \
    "db 0ebh,41h" /* JMP K3 */ \
    "S3: shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "sub bx,cx" \
    "inc esi" \
    "mov al,ah" \
    "S4: inc edi" \
    "stosb" \
    "loop S4" \
    "or bx,bx" \
    "jnz S2" \
    "db 0ebh,28h" /* JMP K3 */ \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_sprite_silhouette_copy_skip = \
    "K1: shl cl,1" \
    "jc K2" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "add esi,ecx" \
    "mov al,ah" \
    "rep stosb" \
    "or bx,bx" \
    "db 75h,0b1h" /* JNZ S2 */ \
    "db 0ebh,0fh" /* JMP K3 */ \
    "K2: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bx,cx" \
    "or bx,bx" \
    "db 75h,0a0h" /* JNZ S2 */ \
    "K3: add edi,edx" \
    "dec word ptr data_fd2_graphics_rle_blit_remaining_rows" \
    "db 75h,8eh" /* JNZ S1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    "ret" \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_sprite_tint_fill = \
    "T1: mov bx,ax" \
    "T2: mov bp,data_fd2_graphics_rle_blit_cur_width" \
    "T3: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,39h" /* JC U1 */ \
    "shl cl,1" \
    "jc T4" \
    "shr cl,2" \
    "inc cl" \
    "sub bp,cx" \
    "lodsb" \
    "add al,bh" \
    "and al,7" \
    "add al,bl" \
    "rep stosb" \
    "or bp,bp" \
    "jnz T3" \
    "db 0ebh,49h" /* JMP U4 */ \
    "T4: shr cl,2" \
    "inc cl" \
    "sub bp,cx" \
    "sub bp,cx" \
    "lodsb" \
    "add al,bh" \
    "and al,7" \
    "add al,bl" \
    "T5: inc edi" \
    "stosb" \
    "loop T5" \
    "or bp,bp" \
    "jnz T3" \
    "db 0ebh,2ch" /* JMP U4 */ \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_sprite_tint_copy_skip = \
    "U1: shl cl,1" \
    "jc U3" \
    "shr cl,2" \
    "inc cl" \
    "sub bp,cx" \
    "U2: lodsb" \
    "add al,bh" \
    "and al,7" \
    "add al,bl" \
    "stosb" \
    "loop U2" \
    "or bp,bp" \
    "db 75h,0a5h" /* JNZ T3 */ \
    "db 0ebh,0fh" /* JMP U4 */ \
    "U3: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bp,cx" \
    "or bp,bp" \
    "db 75h,94h" /* JNZ T3 */ \
    "U4: add edi,edx" \
    "dec word ptr data_fd2_graphics_rle_blit_remaining_rows" \
    "db 75h,82h" /* JNZ T2 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_rle_blit_sprite(uint32 rle_stream, int32 dst_x, int32 dst_y,
                         uint32 dst_buf, int32 stride, uint32 palette_op)
{
    fd2_rle_blit_sprite_setup();
    fd2_rle_blit_sprite_passthrough();
    fd2_rle_blit_sprite_silhouette_fill();
    fd2_rle_blit_sprite_silhouette_copy_skip();
    fd2_rle_blit_sprite_tint_fill();
    fd2_rle_blit_sprite_tint_copy_skip();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_battle_view_mosaic @ 0x4E809 (2 callers)
 *
 * Draws the battle view of a SCREEN_PITCH-wide source image into a
 * SCREEN_PITCH-wide destination as a mosaic of block_size x block_size
 * squares. Both start at BATTLE_VIEW_SCREEN_OFFSET (0x504, row 4 column
 * 4); the function writes BATTLE_VIEW_HEIGHT (0xC0) rows of
 * BATTLE_VIEW_WIDTH (0x138) pixels and nothing outside them. Every source
 * pixel is repeated block_size times across and its row block_size times
 * down: the source column moves on by block_size after every block_size
 * written pixels (0x4E83E-0x4E844), and the source row start moves on by
 * block_size rows after every block_size written rows (0x4E84C-0x4E852).
 * So each square shows the pixel at its top left corner, block_size 1 is
 * an exact copy of the view, and the source is only read. There is no
 * modulo and no return to an earlier source position.
 *
 * The callers are fd2_animate_phase_banner_slide_in (0x1F26C, block_size
 * 1..16) and fd2_animate_phase_banner_slide_out (0x1F34E, block_size
 * 17..1). Both pass a heap frame as dst_buf and the work area, which then
 * holds a copy of the screen, as src_buf.
 *
 * Counts and widths: the column counter (0x4E835 MOV CX,0x138 with ECX
 * cleared at 0x4E82E, LOOP at 0x4E846) and the row counter (0x4E830
 * MOV AH,0xC0, DEC AH at 0x4E854) are fixed. The two block counters are
 * the byte registers DL and DH, reloaded from BL; a block_size whose low
 * byte is 0 therefore repeats each source pixel and row 256 times. The
 * column step adds all 32 bits of block_size to the source (0x4E844);
 * the row step is the low 16 bits of SCREEN_PITCH * (uint16)block_size
 * (0x4E824 MOV AX,0x140, 0x4E828 MUL BX, 0x4E82B MOV BP,AX after EBP is
 * cleared at 0x4E822). No source or destination range is checked. The
 * destination ends each row one past its last written pixel and moves on
 * by SCREEN_PITCH - BATTLE_VIEW_WIDTH (0x4E849 ADD EDI,8).
 *
 * Hand-written assembly in the original (no __CHK stack probe): after
 * PUSH EBP / MOV EBP,ESP it saves everything with PUSHAD, overwrites EBP
 * with the row step, keeps the counters in byte registers, writes with
 * STOSB and counts the columns with LOOP. WPP386 9.5a cannot produce
 * that body from portable C, and the instruction count is part of the
 * drawing time. So the default build keeps the whole body as #pragma aux
 * inline assembly that executes the original's instructions one for
 * one, with no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body and gives the
 * same result for every argument as long as the direction flag is clear
 * on entry, as the calling convention requires (STOSB at 0x4E83D steps
 * EDI by it; the C version always writes forward). POPAD and POP EBP
 * restore every register, so the body changes none and there is no
 * return value.
 *
 * Args (cdecl):
 *   block_size -- edge of a mosaic square in pixels (1 = plain copy)
 *   dst_buf    -- SCREEN_PITCH-wide destination; only the battle view
 *                 is written
 *   src_buf    -- SCREEN_PITCH-wide source image, read only
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_battle_view_mosaic(uint32 block_size, void *dst_buf,
                                 const void *src_buf)
{
    const uint8 *src_row;
    const uint8 *src_pixel;
    uint8 *dst_pixel;
    uint16 block_row_advance;
    uint8 row_remain;
    uint8 block_rows_left;
    uint8 block_cols_left;
    uint32 col_remain;

    src_row = (const uint8 *)src_buf + BATTLE_VIEW_SCREEN_OFFSET;
    dst_pixel = (uint8 *)dst_buf + BATTLE_VIEW_SCREEN_OFFSET;
    block_row_advance = (uint16)(SCREEN_PITCH * (uint16)block_size);
    row_remain = BATTLE_VIEW_HEIGHT;
    block_rows_left = (uint8)block_size;
    do {
        col_remain = BATTLE_VIEW_WIDTH;
        src_pixel = src_row;
        block_cols_left = (uint8)block_size;
        do {
            *dst_pixel++ = *src_pixel;
            block_cols_left--;
            if (block_cols_left == 0) {
                block_cols_left = (uint8)block_size;
                src_pixel += block_size;
            }
            col_remain--;
        } while (col_remain != 0);
        dst_pixel += SCREEN_PITCH - BATTLE_VIEW_WIDTH;
        block_rows_left--;
        if (block_rows_left == 0) {
            block_rows_left = (uint8)block_size;
            src_row += block_row_advance;
        }
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_battle_view_mosaic_body(void);
#pragma aux fd2_blit_battle_view_mosaic_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov ebx,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov esi,[ebp+10h]" \
    "add esi,504h" \
    "add edi,504h" \
    "xor ebp,ebp" \
    "mov ax,140h" \
    "mul bx" \
    "mov bp,ax" \
    "xor ecx,ecx" \
    "mov ah,0c0h" \
    "mov dh,bl" \
    "M1: push esi" \
    "mov cx,138h" \
    "mov dl,bl" \
    "M2: mov al,[esi]" \
    "stosb" \
    "dec dl" \
    "jnz M3" \
    "mov dl,bl" \
    "add esi,ebx" \
    "M3: loop M2" \
    "pop esi" \
    "add edi,8" \
    "dec dh" \
    "jnz M4" \
    "mov dh,bl" \
    "add esi,ebp" \
    "M4: dec ah" \
    "jnz M1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_battle_view_mosaic(uint32 block_size, void *dst_buf,
                                 const void *src_buf)
{
    fd2_blit_battle_view_mosaic_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_decode_dialog_pixel_byte @ 0x4E916 (3 callers)
 *
 * Per-pixel decoder of the run-encoded image byte stream (enum
 * run_pixel_stream) that follows an image_header. Its three callers are
 * fd2_blit_sprite_with_decoded_pixels, fd2_dialog_sprite_blit_normal and
 * fd2_dialog_sprite_blit_mirrored, which draw dialog portraits, dialog
 * and menu panels, and the battle effect sprites of the UI sprite sheet.
 * Each call yields one pixel and keeps the state of the run in progress:
 *
 *   state bits 15..8 = run_remain: how many MORE pixels repeat this
 *                      value after the one returned now
 *   state bits  7..0 = pixel value to draw now
 *
 *   if (run_remain != 0)                 -- inside a run: no stream read
 *       return ((run_remain - 1) << 8) | pixel
 *   b = next stream byte
 *   if (b <= RUN_PIXEL_LITERAL_MAX)      -- unsigned (CMP AL,0xC0; JA)
 *       return b                         -- one pixel, run_remain = 0
 *   next = next stream byte              -- b is a run tag
 *   return ((b - RUN_PIXEL_TAG_BASE) << 8) | next
 *
 * A run tag b therefore draws (b - RUN_PIXEL_TAG_BASE) + 1 pixels of the
 * byte that follows it (1..0x3F pixels for b = 0xC1..0xFF). The callers
 * clear the state once before the whole image (XOR AX,AX at 0x4E874 /
 * 0x4E8C8 / 0x4E8FA, outside their row loops) and hand every returned
 * state back in, so a run continues across the end of a row.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: AH = run_remain and
 * AL = pixel on entry and on return, ESI = stream cursor, advanced by
 * LODSB by 0, 1 or 2 bytes per call. The callers keep AX and ESI live
 * across every call of the image, which is why the four functions are
 * converted to assembly as one group. WPP386 9.5a cannot produce this
 * interface or the LODSB body from portable C, and the instruction
 * count is part of the drawing time of every dialog and panel. So the
 * default build keeps the whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one, with no stack
 * probe; in that build the function reads AX and ESI and ignores its
 * stack arguments, and only the three assembly callers call it. The
 * portable C version, compiled only with FD2_PORTABLE_C, is the readable
 * form: the AX state is the state argument and the return value, and
 * the ESI cursor is the in/out *stream. The declaration in gfx.h
 * (#pragma aux ... modify [eax ecx edx esi]) tells the compiler that
 * ESI is not preserved.
 *
 * Args (portable C version):
 *   state  -- packed (run_remain << 8) | pixel returned by the previous
 *             call; 0 before the first pixel of the image
 *   stream -- in/out stream cursor, advanced past every byte consumed
 * Returns: packed (run_remain << 8) | pixel for this pixel.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint16 fd2_decode_dialog_pixel_byte(uint16 state, uint8 **stream)
{
    uint8 run_remain;
    uint8 b;
    uint8 next;

    run_remain = (uint8)(state >> 8);
    if (run_remain != 0) {
        return (uint16)(((run_remain - 1) << 8) | (state & 0xFF));
    }

    b = *(*stream)++;
    if (b <= RUN_PIXEL_LITERAL_MAX) {
        return (uint16)b;
    }

    next = *(*stream)++;
    return (uint16)(((b - RUN_PIXEL_TAG_BASE) << 8) | next);
}
#else
extern uint16 fd2_decode_dialog_pixel_byte_body(void);
#pragma aux fd2_decode_dialog_pixel_byte_body = \
    "or ah,ah" \
    "jz D1" \
    "dec ah" \
    "ret" \
    "D1: lodsb" \
    "cmp al,0c0h" \
    "ja D2" \
    "xor ah,ah" \
    "ret" \
    "D2: mov ah,al" \
    "sub ah,0c1h" \
    "lodsb" \
    value [ax] \
    modify [eax esi];

#pragma off (check_stack)
uint16 fd2_decode_dialog_pixel_byte(uint16 state, uint8 **stream)
{
    return fd2_decode_dialog_pixel_byte_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_rle_blit_with_palette_remap @ 0x4E583 (4 call sites)
 *
 * Draws an RLE image with every painted pixel translated through a
 * 256-byte palette remap table (out = palette_remap[source pixel]). The
 * spell cast cinematics (fd2_play_spell_cast_sequence,
 * fd2_play_figani_animation_loop) draw the BG.DAT backdrop at (0, 0x32)
 * and the TAI.DAT terrain platform under the unit on the right at
 * (0xA4, 0x9D) with it, the table taken from the palette remap tables at
 * data_fd2_tile_anim_table_base.
 *
 * rle_stream points at an image_header (width = pixels per row, height =
 * rows) followed by the command bytes. The two header words are stored
 * in data_fd2_graphics_rle_blit_cur_width and
 * data_fd2_graphics_rle_blit_remaining_rows; every row reloads its
 * column count from the first, and the second is the row counter. A
 * command byte holds the operation in bits 7..6 and the run length
 * minus 1 in bits 5..0 (len = 1..64):
 *   00 fill:         the next byte, remapped, is written to len pixels
 *   01 spaced fill:  the next byte, remapped, is written to every other
 *                    pixel: skip one, write one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes, each remapped, are written to
 *                    len pixels
 *   11 skip:         len pixels are left unchanged
 * The first pixel is at dst_buf + dst_y * stride + dst_x; at the end of
 * a row the destination moves on by stride - width.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 16-bit BX, and a row ends only when a command brings it to
 * exactly 0 (OR BX,BX / JNZ after every command, 0x4E5E1, 0x4E5FB,
 * 0x4E617, 0x4E628): a command that runs past the width wraps it and the
 * row goes on reading commands, and a width of 0 runs until the count
 * wraps back to 0. The row counter is the 16-bit word at
 * data_fd2_graphics_rle_blit_remaining_rows (DEC / JNZ at 0x4E62F), so a
 * height of 0 runs 65536 rows. The game's BG.DAT and TAI.DAT images all
 * end every row exactly at the width.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSW
 * and LODSB read the stream, EBP is loaded with the remap table
 * (0x4E5BC) after the arguments are read, the command bits are shifted
 * into the carry flag and tested with JC, and the runs are written with
 * REP STOSB, STOSB and LOOP. In the copy operation the LOOP at 0x4E613
 * is followed by a REP MOVSB (0x4E615) that runs with ECX = 0 and moves
 * nothing; the portable C version has nothing for it. WPP386 9.5a cannot
 * produce that body from portable C, and the instruction count is part
 * of the drawing time of every spell cast frame. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. The body saves and restores EBX, ESI, EDI and EBP and
 * changes EAX, ECX and EDX; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (it holds the
 * last pixel), so there is no return value.
 *
 * Args (cdecl):
 *   rle_stream    -- the image_header; the command bytes follow it
 *   dst_x         -- destination column of the first pixel
 *   dst_y         -- destination row of the first pixel
 *   dst_buf       -- linear address of the destination buffer
 *   stride        -- bytes from one destination row to the next
 *   palette_remap -- linear address of the 256-byte remap table,
 *                    indexed by the source pixel
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_rle_blit_with_palette_remap(uint16 *rle_stream, int32 dst_x,
                                     int32 dst_y, int32 dst_buf, int32 stride,
                                     int32 palette_remap)
{
    const uint8 *stream;
    const uint8 *remap;
    uint8 *dst;
    uint32 row_advance;
    uint16 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    data_fd2_graphics_rle_blit_cur_width = ((image_header *)rle_stream)->width;
    data_fd2_graphics_rle_blit_remaining_rows = ((image_header *)rle_stream)->height;
    stream = (const uint8 *)rle_stream + sizeof(image_header);
    dst = (uint8 *)((uint32)dst_buf + (uint32)dst_y * (uint32)stride + (uint32)dst_x);
    row_advance = (uint32)stride - (uint32)data_fd2_graphics_rle_blit_cur_width;
    remap = (const uint8 *)palette_remap;

    do {
        col_remain = data_fd2_graphics_rle_blit_cur_width;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = remap[*stream++];
                run_remain = len;
                do {
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = remap[*stream++];
                run_remain = len;
                do {
                    dst++;
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst++ = remap[*stream++];
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst += row_advance;
        data_fd2_graphics_rle_blit_remaining_rows--;
    } while (data_fd2_graphics_rle_blit_remaining_rows != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: read the arguments and the header, then the
 * row start with the two fill operations, then the copy and skip
 * operations with the row end and the epilogue. The jumps between
 * sections, and the short forward JMP at 0x4E61C that the inline
 * assembler would encode as rel32, are written as db with the
 * original's encoding. */
extern void fd2_rle_blit_with_palette_remap_setup(void);
extern void fd2_rle_blit_with_palette_remap_fill(void);
extern void fd2_rle_blit_with_palette_remap_copy_skip(void);

#pragma aux fd2_rle_blit_with_palette_remap_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_cur_width,ax" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_remaining_rows,ax" \
    "mov ecx,[ebp+0ch]" \
    "mov eax,[ebp+10h]" \
    "mov edi,[ebp+14h]" \
    "mov edx,[ebp+18h]" \
    "push edx" \
    "mul edx" \
    "add edi,eax" \
    "add edi,ecx" \
    "xor eax,eax" \
    "mov ax,data_fd2_graphics_rle_blit_cur_width" \
    "pop edx" \
    "sub edx,eax" \
    "xor ecx,ecx" \
    "mov ebp,[ebp+1ch]" \
    "xor eax,eax" \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_with_palette_remap_fill = \
    "F1: mov bx,data_fd2_graphics_rle_blit_cur_width" \
    "F2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,33h" /* JC C1 */ \
    "shl cl,1" \
    "jc F3" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "lodsb" \
    "mov al,[eax+ebp]" \
    "rep stosb" \
    "or bx,bx" \
    "jnz F2" \
    "db 0ebh,45h" /* JMP C4 */ \
    "F3: shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "sub bx,cx" \
    "lodsb" \
    "mov al,[eax+ebp]" \
    "F4: inc edi" \
    "stosb" \
    "loop F4" \
    "or bx,bx" \
    "jnz F2" \
    "db 0ebh,2bh" /* JMP C4 */ \
    modify [eax ecx edx];

#pragma aux fd2_rle_blit_with_palette_remap_copy_skip = \
    "C1: shl cl,1" \
    "jc C3" \
    "shr cl,2" \
    "inc cl" \
    "sub bx,cx" \
    "C2: lodsb" \
    "mov al,[eax+ebp]" \
    "stosb" \
    "loop C2" \
    "rep movsb" \
    "or bx,bx" \
    "db 75h,0ach" /* JNZ F2 */ \
    "db 0ebh,0fh" /* JMP C4 */ \
    "C3: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bx,cx" \
    "or bx,bx" \
    "db 75h,9bh" /* JNZ F2 */ \
    "C4: add edi,edx" \
    "dec word ptr data_fd2_graphics_rle_blit_remaining_rows" \
    "db 75h,89h" /* JNZ F1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_rle_blit_with_palette_remap(uint16 *rle_stream, int32 dst_x,
                                     int32 dst_y, int32 dst_buf, int32 stride,
                                     int32 palette_remap)
{
    fd2_rle_blit_with_palette_remap_setup();
    fd2_rle_blit_with_palette_remap_fill();
    fd2_rle_blit_with_palette_remap_copy_skip();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_restore_block_loop @ 0x4E954 (1 caller)
 *
 * The copy loop of the screen-block restore; its only caller is
 * fd2_restore_screen_block_from_buffer (CALL at 0x4E94C), whose header
 * describes the pair. Copies height rows of width pixel bytes from the
 * saved pixels (packed row after row, read straight through) to the
 * destination, which restarts each row at its row start (PUSH EDI /
 * POP EDI at 0x4E964, 0x4E967) and then advances by stride (ADD EDI,EBP
 * at 0x4E968). The width is read from data_fd2_graphics_rle_blit_cur_width
 * at the top of every row (MOV CX at 0x4E95D, the target of the row
 * jump); the height is read once from
 * data_fd2_graphics_rle_blit_remaining_rows into the row counter
 * (0x4E956). The caller has just stored both globals.
 *
 * The row loop tests at the bottom with the 16-bit DEC DX at 0x4E96A, so
 * a height of 0 copies 65536 rows. Each row is one REP MOVSB (0x4E965)
 * with the count in ECX, whose high half is zeroed once at 0x4E954 and
 * stays zero (REP MOVSB ends with ECX = 0); the width is zero-extended
 * and a width of 0 copies nothing.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame): REP MOVSB per row, the 16-bit DX row counter and the
 * arguments in ESI, EDI and EBP. WPP386 9.5a cannot produce that body
 * from portable C, and the string repeat count is part of the drawing
 * time. So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with
 * no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body leaves
 * ECX, EDX, ESI and EDI changed without restoring them; the declaration
 * in gfx.h (modify [eax ecx edx esi edi]) and the section (modify [ecx
 * edx esi edi]) tell the compiler so. EAX, EBX and EBP are not changed.
 * The only caller restores every register with POPAD at 0x4E951. There
 * is no return value.
 *
 * Its interface is registers only: ESI = the first saved pixel, EDI =
 * the destination row start of row 0 and EBP = the destination stride
 * on entry (set by the caller at 0x4E930-0x4E949); on return ESI points
 * past the last saved pixel and EDI is the row start after the last row.
 * In the default build the function reads ESI, EDI and EBP and ignores
 * its stack arguments, and only the assembly version of
 * fd2_restore_screen_block_from_buffer calls it. In the portable C
 * version ESI is src, EDI is dst and EBP is stride.
 *
 * Args (portable C version):
 *   dst    -- linear address of the top-left destination pixel
 *   src    -- linear address of the first saved pixel (width * height
 *             bytes, packed row after row)
 *   stride -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_restore_block_loop(uint32 dst, uint32 src, uint32 stride)
{
    uint8 *src_pixel;
    uint8 *dst_pixel;
    uint32 col_remain;
    uint16 row_remain;

    src_pixel = (uint8 *)src;
    row_remain = data_fd2_graphics_rle_blit_remaining_rows;
    do {
        dst_pixel = (uint8 *)dst;
        /* REP MOVSB: front to back, nothing when the count is 0. */
        for (col_remain = data_fd2_graphics_rle_blit_cur_width; col_remain != 0;
             col_remain--) {
            *dst_pixel = *src_pixel;
            src_pixel++;
            dst_pixel++;
        }
        dst += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_restore_block_loop_body(void);
#pragma aux fd2_restore_block_loop_body = \
    "xor ecx,ecx" \
    "mov dx,data_fd2_graphics_rle_blit_remaining_rows" \
    "R1: mov cx,data_fd2_graphics_rle_blit_cur_width" \
    "push edi" \
    "rep movsb" \
    "pop edi" \
    "add edi,ebp" \
    "dec dx" \
    "jnz R1" \
    modify [ecx edx esi edi];

#pragma off (check_stack)
void fd2_restore_block_loop(uint32 dst, uint32 src, uint32 stride)
{
    fd2_restore_block_loop_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_save_block_loop @ 0x4E9A0 (1 caller)
 *
 * The copy loop of the screen-block save; its only caller is
 * fd2_save_screen_block_to_buffer (CALL at 0x4E998), whose header
 * describes the pair. Copies height rows of width pixel bytes from the
 * surface to the save buffer: the source restarts each row at its row
 * start (PUSH ESI / POP ESI at 0x4E9B0, 0x4E9B3) and then advances by
 * stride (ADD ESI,EBP at 0x4E9B4); the destination is written straight
 * through, so the saved pixels are packed row after row. The width is
 * read from data_fd2_graphics_rle_blit_cur_width at the top of every row
 * (MOV CX at 0x4E9A9, the target of the row jump); the height is read
 * once from data_fd2_graphics_rle_blit_remaining_rows into the row
 * counter (0x4E9A2). The caller has just stored both globals.
 *
 * The row loop tests at the bottom with the 16-bit DEC DX at 0x4E9B6, so
 * a height of 0 copies 65536 rows. Each row is one REP MOVSB (0x4E9B1)
 * with the count in ECX, whose high half is zeroed once at 0x4E9A0 and
 * stays zero (REP MOVSB ends with ECX = 0); the width is zero-extended
 * and a width of 0 copies nothing.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame): REP MOVSB per row, the 16-bit DX row counter and the
 * arguments in ESI, EDI and EBP. WPP386 9.5a cannot produce that body
 * from portable C, and the string repeat count is part of the drawing
 * time. So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with
 * no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body leaves
 * ECX, EDX, ESI and EDI changed without restoring them; the declaration
 * in gfx.h (modify [eax ecx edx esi edi]) and the section (modify [ecx
 * edx esi edi]) tell the compiler so. EAX, EBX and EBP are not changed.
 * The only caller restores every register with POPAD at 0x4E99D. There
 * is no return value.
 *
 * Its interface is registers only: ESI = the top-left pixel of the
 * block on the surface, EDI = the first pixel of the save buffer and
 * EBP = the surface stride on entry (set by the caller at
 * 0x4E973-0x4E995); on return ESI is the row start after the last row
 * and EDI points past the last saved pixel. In the default build the
 * function reads ESI, EDI and EBP and ignores its stack arguments, and
 * only the assembly version of fd2_save_screen_block_to_buffer calls it.
 * In the portable C version ESI is src, EDI is dst and EBP is stride.
 *
 * Args (portable C version):
 *   src    -- linear address of the block's top-left pixel on the surface
 *   dst    -- linear address of the first saved pixel (receives width *
 *             height bytes, packed row after row)
 *   stride -- bytes from one surface row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_save_block_loop(uint32 src, uint32 dst, uint32 stride)
{
    uint8 *src_pixel;
    uint8 *dst_pixel;
    uint32 col_remain;
    uint16 row_remain;

    dst_pixel = (uint8 *)dst;
    row_remain = data_fd2_graphics_rle_blit_remaining_rows;
    do {
        src_pixel = (uint8 *)src;
        /* REP MOVSB: front to back, nothing when the count is 0. */
        for (col_remain = data_fd2_graphics_rle_blit_cur_width; col_remain != 0;
             col_remain--) {
            *dst_pixel = *src_pixel;
            src_pixel++;
            dst_pixel++;
        }
        src += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_save_block_loop_body(void);
#pragma aux fd2_save_block_loop_body = \
    "xor ecx,ecx" \
    "mov dx,data_fd2_graphics_rle_blit_remaining_rows" \
    "V1: mov cx,data_fd2_graphics_rle_blit_cur_width" \
    "push esi" \
    "rep movsb" \
    "pop esi" \
    "add esi,ebp" \
    "dec dx" \
    "jnz V1" \
    modify [ecx edx esi edi];

#pragma off (check_stack)
void fd2_save_block_loop(uint32 src, uint32 dst, uint32 stride)
{
    fd2_save_block_loop_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_sprite_raw_with_header @ 0x4E9BB (1 caller)
 *
 * Copies the image_header at sprite_hdr and the width * height raw pixel
 * bytes that follow it, row by row, to dst: every pixel is copied,
 * value 0 included (no transparency). The source pixels are packed (row
 * length = width) and read straight through; the destination restarts
 * each row at its row start (PUSH EDI / POP EDI) and then advances by
 * stride. The only caller is fd2_blit_sheet_sprite_at_offset, which
 * looks the sprite up in a sprite sheet (dialog frame tiles, menu and
 * status panel icons, the gold sprite).
 *
 * Both loops test at the bottom. Each row is one REP MOVSB with ECX
 * zeroed at 0x4E9D2 and CX loaded from the width at 0x4E9D5, so a width
 * of 0 copies nothing; the row counter is the 16-bit DEC DX at 0x4E9DD,
 * so a height of 0 runs 65536 rows (each copying width bytes). The copy
 * is byte by byte from the first byte forward, so when the source and
 * destination rows overlap, bytes already written are read again; the
 * game never passes overlapping areas (the sprite sheets are separate
 * buffers from the surfaces drawn on). Nothing is checked.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSH EBP
 * / MOV EBP,ESP and PUSHAD around the whole body, LODSW for the two
 * header words, the width kept in BP after the arguments are read, and
 * one REP MOVSB per row. WPP386 9.5a cannot produce that body from
 * portable C, and the instruction count and string repetitions are part
 * of the drawing time of every dialog frame and panel. So the default
 * build keeps the whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack
 * probe; the portable C version, compiled only with FD2_PORTABLE_C, is
 * the readable form of the same body (the forward byte loop stands for
 * REP MOVSB and gives the same result for overlapping areas). EBP is
 * saved by the PUSH EBP before PUSHAD and restored by the final POP EBP,
 * and POPAD restores every other register, EAX included, so there is no
 * return value; the declaration in gfx.h is #pragma aux ... modify [eax
 * ebx ecx edx], as for every hand-written function called from C. The
 * direction flag is not set: the copy runs forward because the caller
 * keeps it clear.
 *
 * Args (cdecl):
 *   dst        -- linear address of the top-left destination pixel
 *   sprite_hdr -- linear address of the image_header; the raw pixels
 *                 follow it
 *   stride     -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_sprite_raw_with_header(uint32 dst, uint32 sprite_hdr,
                                     uint32 stride)
{
    const uint8 *src_pixel;
    uint8 *dst_pixel;
    uint16 width;
    uint16 row_remain;
    uint32 col_remain;

    width = ((image_header *)sprite_hdr)->width;
    row_remain = ((image_header *)sprite_hdr)->height;
    src_pixel = (const uint8 *)(sprite_hdr + sizeof(image_header));
    do {
        dst_pixel = (uint8 *)dst;
        for (col_remain = width; col_remain != 0; col_remain--) {
            *dst_pixel = *src_pixel;
            src_pixel++;
            dst_pixel++;
        }
        dst += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_sprite_raw_with_header_body(void);
#pragma aux fd2_blit_sprite_raw_with_header_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov ebx,[ebp+10h]" \
    "lodsw" \
    "mov bp,ax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "R1: push edi" \
    "mov cx,bp" \
    "rep movsb" \
    "pop edi" \
    "add edi,ebx" \
    "dec dx" \
    "jnz R1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_sprite_raw_with_header(uint32 dst, uint32 sprite_hdr,
                                     uint32 stride)
{
    fd2_blit_sprite_raw_with_header_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_sprite_with_stride_loop @ 0x4E9FF (1 caller)
 *
 * The drawing loop of the transparent raw-pixel sprite blit; its only
 * caller is fd2_blit_sprite_with_stride_setup (CALL at 0x4E9F7), whose
 * header describes the pair. Draws the image_header at sprite_hdr and the
 * width * height raw pixel bytes that follow it, row by row, to dst_buf:
 * a pixel of value 0 is skipped (the destination byte keeps its value),
 * every other value is copied. The source pixels are packed (row length =
 * width) and read straight through; the destination restarts each row at
 * its row start (PUSH EDI / POP EDI) and then advances by the row stride
 * read from data_fd2_graphics_glyph_blit_state.pitch (0x627A3), which the
 * caller has just stored. The stride is read as an unsigned 16-bit value
 * zero-extended to 32 bits (XOR EBX,EBX / MOV BX at 0x4EA0B-0x4EA0D).
 *
 * Both loops test at the bottom. The column LOOP at 0x4EA20 counts in
 * 32-bit ECX (ECX is zeroed at 0x4EA09 and CX loaded from the width at
 * 0x4EA15), so a width of 0 runs 2^32 pixels per row; the row counter
 * is the 16-bit DEC DX at 0x4EA25, so a height of 0 runs 65536 rows.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame): LODSW for the two header words, the width kept in BP,
 * LODSB per pixel and a LOOP per pixel. WPP386 9.5a cannot produce that
 * body from portable C, and the instruction count is part of the drawing
 * time. So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with
 * no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body leaves
 * EAX, EBX, ECX, EDX, ESI, EDI and BP changed without restoring them; the
 * declaration in gfx.h and the section (#pragma aux ... modify [eax ebx
 * ecx edx esi edi]) tell the compiler so for every register except EBP,
 * which the compiler does not accept in modify. On return EBP has been
 * changed (MOV BP,AX at 0x4EA01): the only caller,
 * fd2_blit_sprite_with_stride_setup, restores it and every other register
 * with POPAD at 0x4E9FC. The portable C version does not change EBP.
 * There is no return value.
 *
 * Its interface is registers only: EDI = destination row start and
 * ESI = sprite_hdr on entry (loaded by the caller at 0x4E9E8 and
 * 0x4E9EB); on return ESI points past the last pixel and EDI is the row
 * start after the last row. In the default build the function reads EDI
 * and ESI and ignores its stack arguments, and only the assembly version
 * of fd2_blit_sprite_with_stride_setup calls it. In the portable C
 * version EDI is dst_buf and ESI is sprite_hdr.
 *
 * Args (portable C version):
 *   dst_buf    -- linear address of the top-left destination pixel
 *   sprite_hdr -- linear address of the image_header; the raw pixels
 *                 follow it (0 = transparent)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_sprite_with_stride_loop(uint32 dst_buf, uint32 sprite_hdr)
{
    uint8 *src_pixel;
    uint8 *dst_pixel;
    uint32 stride;
    uint16 width;
    uint16 row_remain;
    uint32 col_remain;

    width = ((image_header *)sprite_hdr)->width;
    row_remain = ((image_header *)sprite_hdr)->height;
    src_pixel = (uint8 *)(sprite_hdr + sizeof(image_header));
    stride = data_fd2_graphics_glyph_blit_state.pitch;
    do {
        dst_pixel = (uint8 *)dst_buf;
        col_remain = width;
        do {
            if (*src_pixel != 0) {
                *dst_pixel = *src_pixel;
            }
            src_pixel++;
            dst_pixel++;
            col_remain--;
        } while (col_remain != 0);
        dst_buf += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_sprite_with_stride_loop_body(void);
#pragma aux fd2_blit_sprite_with_stride_loop_body = \
    "lodsw" \
    "mov bp,ax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "xor ebx,ebx" \
    "mov bx,word ptr data_fd2_graphics_glyph_blit_state" \
    "S1: push edi" \
    "mov cx,bp" \
    "S2: lodsb" \
    "or al,al" \
    "jz S3" \
    "mov [edi],al" \
    "S3: inc edi" \
    "loop S2" \
    "pop edi" \
    "add edi,ebx" \
    "dec dx" \
    "jnz S1" \
    modify [eax ebx ecx edx esi edi];

#pragma off (check_stack)
void fd2_blit_sprite_with_stride_loop(uint32 dst_buf, uint32 sprite_hdr)
{
    fd2_blit_sprite_with_stride_loop_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_glyph_1bpp_with_outline @ 0x4EA2A (2 call sites)
 *
 * Draws one 16x16 glyph of the 1bpp font sheet into a destination cell,
 * after an optional solid background fill, with a one-pixel drop shadow.
 * The per-character text renderer of fd2_display_dialog_scene (dialog
 * text and the digits of an embedded number).
 *
 * The font sheet holds 0x20 bytes per glyph: GLYPH_HEIGHT rows of two
 * bytes, the first byte of a row being its left 8 pixels, most
 * significant bit first. The function:
 *   1. stores its seven arguments in data_fd2_graphics_glyph_blit_state
 *      and reads them back from there, all but bg_color, which is tested
 *      and used from the argument (0x4EA70);
 *   2. if bg_color is not 0, fills the GLYPH_WIDTH x GLYPH_HEIGHT cell at
 *      dst_buf with it, one REP STOSD of 4 dwords per row;
 *   3. unless glyph_idx is GLYPH_IDX_SKIPPED, draws every set bit of the
 *      glyph as a fill_color pixel and writes outline_color to the pixel
 *      below it and the pixel below-left of it. The shadow pixels are
 *      outside the cell for the bottom row and the left column, and a
 *      shadow is overwritten by the body pixel of a set bit drawn later.
 *
 * The three loops test at the bottom with fixed 8-bit counts (BL, CH, CL:
 * 16 each), so the cell size never depends on the arguments. Nothing is
 * checked: glyph_idx is multiplied by 0x20 in 32 bits (SHL EAX,5 at
 * 0x4EAA0) without a range check, and pitch is the low 16 bits of its
 * argument, zero-extended (0x4EA67-0x4EA69), so the below-left shadow of
 * a pitch of 0 lands one byte before the pixel.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD /
 * POPAD around the whole body, the arguments copied to the memory
 * operands and read back, EBP turned into the zero-extended pitch at
 * 0x4EA67 after the arguments are read, the background byte spread to a
 * dword with MOV AH,AL / SHL EAX,10h for REP STOSD, LODSW / XCHG AH,AL
 * for each glyph row and SHL AX,1 / JNC per pixel. WPP386 9.5a cannot
 * produce that body from portable C, and the instruction count is part
 * of the drawing time of every dialog character. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. EBP is saved by the PUSH EBP before PUSHAD and restored
 * by the final POP EBP, and POPAD restores every other register, EAX
 * included, so there is no return value; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C.
 *
 * Args (cdecl):
 *   font_data     -- linear address of the 1bpp font sheet
 *   glyph_idx     -- glyph index into the font sheet (GLYPH_IDX_SKIPPED:
 *                    the glyph is not drawn)
 *   dst_buf       -- linear address of the top-left pixel of the cell
 *   pitch         -- bytes from one destination row to the next (low 16
 *                    bits used)
 *   fill_color    -- palette index of the glyph body (low byte used)
 *   outline_color -- palette index of the drop shadow (low byte used)
 *   bg_color      -- palette index of the background fill, 0 = no fill
 *                    (low byte used)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_glyph_1bpp_with_outline(uint32 font_data, uint32 glyph_idx,
                                      uint32 dst_buf, uint32 pitch,
                                      uint32 fill_color, uint32 outline_color,
                                      uint32 bg_color)
{
    uint32 row_pitch;
    uint32 bg_dword;
    uint8 *dst_row;
    uint8 *dst_pixel;
    const uint8 *glyph_row;
    uint32 fill_iter;
    uint16 row_bits;
    uint8 row_remain;
    uint8 col_remain;
    uint8 fill_byte;
    uint8 outline_byte;

    data_fd2_graphics_glyph_blit_state.font_data = (uint8 *)font_data;
    data_fd2_graphics_glyph_blit_state.glyph_idx = glyph_idx;
    data_fd2_graphics_glyph_blit_state.dst_buf = (uint8 *)dst_buf;
    data_fd2_graphics_glyph_blit_state.pitch = (uint16)pitch;
    data_fd2_graphics_glyph_blit_state.fill_color = (uint8)fill_color;
    data_fd2_graphics_glyph_blit_state.outline_color = (uint8)outline_color;
    data_fd2_graphics_glyph_blit_state.bg_color = (uint8)bg_color;
    row_pitch = data_fd2_graphics_glyph_blit_state.pitch;

    if ((uint8)bg_color != 0) {
        bg_dword = (uint32)(uint8)bg_color * 0x01010101;
        dst_row = data_fd2_graphics_glyph_blit_state.dst_buf;
        row_remain = GLYPH_HEIGHT;
        do {
            dst_pixel = dst_row;
            for (fill_iter = GLYPH_WIDTH / sizeof(uint32); fill_iter != 0; fill_iter--) {
                *(uint32 *)dst_pixel = bg_dword;
                dst_pixel += sizeof(uint32);
            }
            dst_row += row_pitch;
            row_remain--;
        } while (row_remain != 0);
    }

    if (data_fd2_graphics_glyph_blit_state.glyph_idx != GLYPH_IDX_SKIPPED) {
        glyph_row = data_fd2_graphics_glyph_blit_state.font_data
                    + data_fd2_graphics_glyph_blit_state.glyph_idx * 0x20;
        dst_row = data_fd2_graphics_glyph_blit_state.dst_buf;
        fill_byte = data_fd2_graphics_glyph_blit_state.fill_color;
        outline_byte = data_fd2_graphics_glyph_blit_state.outline_color;
        row_remain = GLYPH_HEIGHT;
        do {
            row_bits = (uint16)((glyph_row[0] << 8) | glyph_row[1]);
            glyph_row += 2;
            dst_pixel = dst_row;
            col_remain = GLYPH_WIDTH;
            do {
                if ((row_bits & 0x8000) != 0) {
                    dst_pixel[0] = fill_byte;
                    dst_pixel[row_pitch - 1] = outline_byte;
                    dst_pixel[row_pitch] = outline_byte;
                }
                row_bits = (uint16)(row_bits << 1);
                dst_pixel++;
                col_remain--;
            } while (col_remain != 0);
            dst_row += row_pitch;
            row_remain--;
        } while (row_remain != 0);
    }
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: store the arguments, then the background
 * fill, then the glyph with the epilogue. The jump from the background
 * section to the glyph section is written as db with the original's
 * encoding. */
extern void fd2_blit_glyph_1bpp_with_outline_store_args(void);
extern void fd2_blit_glyph_1bpp_with_outline_fill_background(void);
extern void fd2_blit_glyph_1bpp_with_outline_draw_glyph(void);

#pragma aux fd2_blit_glyph_1bpp_with_outline_store_args = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov eax,[ebp+8]" \
    "mov dword ptr data_fd2_graphics_glyph_blit_state+9,eax" \
    "mov eax,[ebp+0ch]" \
    "mov dword ptr data_fd2_graphics_glyph_blit_state+0dh,eax" \
    "mov eax,[ebp+10h]" \
    "mov dword ptr data_fd2_graphics_glyph_blit_state+5,eax" \
    "mov eax,[ebp+14h]" \
    "mov word ptr data_fd2_graphics_glyph_blit_state,ax" \
    "mov eax,[ebp+18h]" \
    "mov byte ptr data_fd2_graphics_glyph_blit_state+2,al" \
    "mov eax,[ebp+1ch]" \
    "mov byte ptr data_fd2_graphics_glyph_blit_state+4,al" \
    "mov eax,[ebp+20h]" \
    "mov byte ptr data_fd2_graphics_glyph_blit_state+3,al" \
    "xor ebp,ebp" \
    "mov bp,word ptr data_fd2_graphics_glyph_blit_state" \
    modify [];

#pragma aux fd2_blit_glyph_1bpp_with_outline_fill_background = \
    "or al,al" \
    "db 74h,22h" /* JZ G1 */ \
    "mov ah,al" \
    "mov bx,ax" \
    "shl eax,10h" \
    "mov ax,bx" \
    "mov edi,dword ptr data_fd2_graphics_glyph_blit_state+5" \
    "mov bl,10h" \
    "B1: push edi" \
    "mov ecx,4" \
    "rep stosd" \
    "pop edi" \
    "add edi,ebp" \
    "dec bl" \
    "jnz B1" \
    modify [];

#pragma aux fd2_blit_glyph_1bpp_with_outline_draw_glyph = \
    "G1: mov eax,dword ptr data_fd2_graphics_glyph_blit_state+0dh" \
    "cmp eax,0ah" \
    "jz G5" \
    "shl eax,5" \
    "mov esi,dword ptr data_fd2_graphics_glyph_blit_state+9" \
    "add esi,eax" \
    "mov edi,dword ptr data_fd2_graphics_glyph_blit_state+5" \
    "mov ebx,ebp" \
    "dec ebx" \
    "mov dl,byte ptr data_fd2_graphics_glyph_blit_state+2" \
    "mov dh,byte ptr data_fd2_graphics_glyph_blit_state+4" \
    "mov ch,10h" \
    "G2: lodsw" \
    "xchg ah,al" \
    "push edi" \
    "mov cl,10h" \
    "G3: shl ax,1" \
    "jnc G4" \
    "mov [edi],dl" \
    "mov [ebx+edi],dh" \
    "mov [ebp+edi],dh" \
    "G4: inc edi" \
    "dec cl" \
    "jnz G3" \
    "pop edi" \
    "add edi,ebp" \
    "dec ch" \
    "jnz G2" \
    "G5: popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_glyph_1bpp_with_outline(uint32 font_data, uint32 glyph_idx,
                                      uint32 dst_buf, uint32 pitch,
                                      uint32 fill_color, uint32 outline_color,
                                      uint32 bg_color)
{
    fd2_blit_glyph_1bpp_with_outline_store_args();
    fd2_blit_glyph_1bpp_with_outline_fill_background();
    fd2_blit_glyph_1bpp_with_outline_draw_glyph();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_sprite_scaled_with_skip @ 0x4EAE6 (no callers)
 *
 * Draws a raw image scaled to scale_num x scale_den pixels by nearest-
 * neighbour sampling, skipping transparent pixels: a sampled source
 * pixel of 0 leaves the destination byte untouched, any other value is
 * written. Nothing in the program calls it: there is no reference to
 * the entry 0x4EAE6, direct or through a table.
 *
 * sprite_hdr points at an image_header (width, height) followed by
 * width x height pixel bytes, row after row. The arguments and the two
 * header words are first stored in memory operands
 * (data_fd2_graphics_sprite_blit_scaler_loop_state .dst_stride,
 * data_fd2_graphics_sprite_blit_scale_num, _scale_den, _src_width,
 * _src_height) and read back from there. Both axes step a 16-bit
 * accumulator the same way:
 *   - rows: the accumulator starts at scale_den. Before each output row,
 *     while it is below the source height the source row advances by one
 *     (width bytes) and the accumulator grows by scale_den; then the
 *     source height is subtracted. It carries over from row to row.
 *   - columns: the accumulator starts at scale_num at every output row.
 *     Before each output pixel, while it is below the source width the
 *     source pixel advances by one and the accumulator grows by
 *     scale_num; then the source width is subtracted.
 * The destination row advances by stride after each output row; the
 * output row count, scale_den, is counted down in
 * data_fd2_graphics_sprite_blit_scaler_loop_state.rows_remaining.
 *
 * Both outer loops test at the bottom. The column count is the 32-bit
 * ECX of a LOOP (0x4EB78; ECX is zeroed at 0x4EB0C and CX loaded with
 * scale_num at 0x4EB5B), so a scale_num of 0 runs 2^32 pixels per row;
 * the row count is the word DEC at 0x4EB84, so a scale_den of 0 runs
 * 65536 rows. The two sampling loops test at the top (0x4EB35, 0x4EB61)
 * and never end when their step is 0 and the accumulator is below the
 * source size. The accumulators are 16-bit (DX, BP) and wrap without a
 * check; the source and destination ranges are not checked.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD /
 * POPAD around the whole body, LODSW for the two header words, a LOOP
 * per output pixel, the row accumulator kept across the column loop with
 * a 16-bit PUSH DX / POP DX, and BP used as the column accumulator after
 * the arguments are read (0x4EB54). WPP386 9.5a cannot produce that body
 * from portable C. So the default build keeps the whole body as #pragma
 * aux inline assembly that executes the original's instructions one for
 * one, with no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. EBP is saved
 * by PUSHAD before BP is reused and restored by POPAD, which restores
 * every register, EAX included, so there is no return value; the
 * function has no caller and changes no register when it returns, so
 * gfx.h declares it without #pragma aux.
 *
 * Args (cdecl):
 *   sprite_hdr -- linear address of the image_header; the pixels follow
 *   dst_buf    -- linear address of the top-left destination pixel
 *   stride     -- bytes from one destination row to the next
 *   scale_num  -- output width in pixels (low 16 bits used)
 *   scale_den  -- output height in rows (low 16 bits used)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_sprite_scaled_with_skip(uint32 sprite_hdr, uint32 dst_buf,
                                      uint32 stride, uint32 scale_num,
                                      uint32 scale_den)
{
    const uint8 *src_row;
    const uint8 *src_pixel;
    uint8 *dst_row;
    uint8 *dst_pixel;
    uint32 col_remain;
    uint16 src_width;
    uint16 col_step;
    uint16 col_acc;
    uint16 row_acc;

    data_fd2_graphics_sprite_blit_scaler_loop_state.dst_stride = stride;
    data_fd2_graphics_sprite_blit_scale_num = (uint16)scale_num;
    data_fd2_graphics_sprite_blit_scale_den = (uint16)scale_den;
    data_fd2_graphics_sprite_blit_src_width = ((image_header *)sprite_hdr)->width;
    data_fd2_graphics_sprite_blit_src_height = ((image_header *)sprite_hdr)->height;
    src_row = (const uint8 *)sprite_hdr + sizeof(image_header);
    dst_row = (uint8 *)dst_buf;

    row_acc = data_fd2_graphics_sprite_blit_scale_den;
    data_fd2_graphics_sprite_blit_scaler_loop_state.rows_remaining = row_acc;
    src_width = data_fd2_graphics_sprite_blit_src_width;
    do {
        while (row_acc < data_fd2_graphics_sprite_blit_src_height) {
            src_row += src_width;
            row_acc = (uint16)(row_acc + data_fd2_graphics_sprite_blit_scale_den);
        }
        row_acc = (uint16)(row_acc - data_fd2_graphics_sprite_blit_src_height);

        col_step = data_fd2_graphics_sprite_blit_scale_num;
        col_acc = col_step;
        col_remain = col_step;
        src_pixel = src_row;
        dst_pixel = dst_row;
        do {
            while (col_acc < src_width) {
                src_pixel++;
                col_acc = (uint16)(col_acc + col_step);
            }
            col_acc = (uint16)(col_acc - src_width);
            if (*src_pixel != 0) {
                *dst_pixel = *src_pixel;
            }
            dst_pixel++;
            col_remain--;
        } while (col_remain != 0);

        dst_row += data_fd2_graphics_sprite_blit_scaler_loop_state.dst_stride;
        data_fd2_graphics_sprite_blit_scaler_loop_state.rows_remaining--;
    } while (data_fd2_graphics_sprite_blit_scaler_loop_state.rows_remaining != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is two
 * sections run back to back: store the arguments and the header words,
 * then draw the rows with the epilogue. */
extern void fd2_blit_sprite_scaled_with_skip_store_args(void);
extern void fd2_blit_sprite_scaled_with_skip_draw_rows(void);

#pragma aux fd2_blit_sprite_scaled_with_skip_store_args = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov eax,[ebp+10h]" \
    "mov dword ptr data_fd2_graphics_sprite_blit_scaler_loop_state,eax" \
    "mov ax,[ebp+14h]" \
    "mov word ptr data_fd2_graphics_sprite_blit_scale_num,ax" \
    "mov ax,[ebp+18h]" \
    "mov word ptr data_fd2_graphics_sprite_blit_scale_den,ax" \
    "xor ecx,ecx" \
    "lodsw" \
    "mov word ptr data_fd2_graphics_sprite_blit_src_width,ax" \
    "lodsw" \
    "mov word ptr data_fd2_graphics_sprite_blit_src_height,ax" \
    "mov dx,word ptr data_fd2_graphics_sprite_blit_scale_den" \
    "mov word ptr data_fd2_graphics_sprite_blit_scaler_loop_state+4,dx" \
    "xor ebx,ebx" \
    "mov bx,word ptr data_fd2_graphics_sprite_blit_src_width" \
    modify [];

#pragma aux fd2_blit_sprite_scaled_with_skip_draw_rows = \
    "R1: cmp dx,word ptr data_fd2_graphics_sprite_blit_src_height" \
    "jae R2" \
    "add esi,ebx" \
    "add dx,word ptr data_fd2_graphics_sprite_blit_scale_den" \
    "jmp R1" \
    "R2: sub dx,word ptr data_fd2_graphics_sprite_blit_src_height" \
    "push edi" \
    "push esi" \
    "push dx" \
    "mov bp,word ptr data_fd2_graphics_sprite_blit_scale_num" \
    "mov cx,bp" \
    "mov dx,bp" \
    "R3: cmp bp,bx" \
    "jae R4" \
    "inc esi" \
    "add bp,dx" \
    "jmp R3" \
    "R4: sub bp,bx" \
    "mov al,[esi]" \
    "or al,al" \
    "jz R5" \
    "mov [edi],al" \
    "R5: inc edi" \
    "loop R3" \
    "pop dx" \
    "pop esi" \
    "pop edi" \
    "add edi,dword ptr data_fd2_graphics_sprite_blit_scaler_loop_state" \
    "dec word ptr data_fd2_graphics_sprite_blit_scaler_loop_state+4" \
    "jnz R1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_sprite_scaled_with_skip(uint32 sprite_hdr, uint32 dst_buf,
                                      uint32 stride, uint32 scale_num,
                                      uint32 scale_den)
{
    fd2_blit_sprite_scaled_with_skip_store_args();
    fd2_blit_sprite_scaled_with_skip_draw_rows();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_buffer_with_per_row_offset @ 0x4EB90 (1 caller)
 *
 * Draws one frame of the rippling background of the animated-background
 * chapters (CH10, CH25, CH26, CH29, CH30): copies the battle view window
 * (BATTLE_VIEW_WIDTH x BATTLE_VIEW_HEIGHT = 0x138 x 0xC0 bytes) from the
 * static chapter background to the animated background buffer, taking
 * each row from 0..4 bytes further right in the source (the values of
 * data_fd2_graphics_shimmer_offset_table_16b). The source is the FDOTHER.DAT
 * background resource: an image_header (width 0x140, height 0xC8) that
 * this function skips without reading, then rows of SCREEN_PITCH bytes.
 * The destination is a SCREEN_PITCH-wide surface; the last
 * SCREEN_PITCH - BATTLE_VIEW_WIDTH = 8 bytes of each of its rows are
 * left as they were. Row r reads from
 *
 *   src_buf + sizeof(image_header) + r * SCREEN_PITCH
 *           + data_fd2_graphics_shimmer_offset_table_16b[index of row r]
 *
 * where the index starts at offset_idx and goes up by one per row,
 * back to 0 when it reaches 16. The only caller,
 * fd2_composite_battle_tile_map, calls it on those chapters whenever
 * the BIOS tick has changed since the last frame, passing
 * data_fd2_graphics_static_bg_buffer_ptr,
 * data_fd2_graphics_animated_bg_buffer_ptr and
 * data_fd2_graphics_bg_animation_frame_idx (0..15), which it then
 * advances by one, so the ripple moves up one row per frame.
 *
 * The row loop tests at the bottom with the 16-bit DEC BP at 0x4EBD0;
 * its count is the constant 0xC0. Each row is one REP MOVSD with ECX
 * loaded with the constant 0x4E (0x4EBB4), copying dword by dword from
 * the first one forward, so when the source and destination overlap,
 * dwords already written are read again; the game never passes
 * overlapping buffers. The index lives in EDX but is advanced and
 * wrapped in 16-bit DX only (INC DX / CMP DX,0x10 / JB / XOR DX,DX at
 * 0x4EBC2-0x4EBCA), while the table read at 0x4EBAE uses all of EDX:
 * the high half of offset_idx is kept on every row, and an offset_idx
 * of 16 or more reads past the table on the first row (and on every row
 * when the high half is not 0). The table byte is zero-extended (EBX is
 * cleared at 0x4EBA2 and only BL is loaded). Nothing is checked.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the
 * frame pointer set up by PUSH EBP / MOV EBP,ESP is used only to read
 * the three arguments, after which BP becomes the 16-bit row counter;
 * the index wraps in 16-bit DX; the row base is kept across the copy by
 * PUSH ESI / POP ESI; and each row is one REP MOVSD. WPP386 9.5a cannot
 * produce that body from portable C, and the instruction count and
 * string repetitions are part of the time of every battle frame on
 * those chapters. So the default build keeps the whole body as #pragma
 * aux inline assembly that executes the original's instructions one for
 * one, with no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body (the forward
 * dword loop stands for REP MOVSD and gives the same result for
 * overlapping buffers; reading past the table reads whatever follows it
 * in each build's data layout). It is the only function of this family
 * without PUSHAD: ESI, EDI, EBX and EBP are pushed and popped, while EAX
 * (the table address), ECX (0) and EDX (the index) are left changed, so
 * there is no return value; the declaration in gfx.h is #pragma aux ...
 * modify [eax ebx ecx edx], as for every hand-written function called
 * from C, and the body's modify lists EAX, ECX and EDX. The direction
 * flag is not set: the copy runs forward because the caller keeps it
 * clear.
 *
 * Args (cdecl):
 *   src_buf    -- linear address of the source image_header; the rows
 *                 follow it
 *   dst_buf    -- top-left destination dword
 *   offset_idx -- index of data_fd2_graphics_shimmer_offset_table_16b
 *                 used for the first row
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_buffer_with_per_row_offset(uint32 src_buf, uint32 *dst_buf,
                                         uint32 offset_idx)
{
    uint32 src_row_base;
    const uint32 *src_iter;
    uint32 col_remain;
    uint32 idx_high;
    uint16 idx_low;
    uint16 row_remain;

    src_row_base = src_buf + sizeof(image_header);
    /* The index advances and wraps in the 16-bit DX only (INC DX / CMP
     * DX,0x10 / XOR DX,DX at 0x4EBC2-0x4EBCA), so its high half keeps
     * the value it had on entry. */
    idx_high = offset_idx - (uint16)offset_idx;
    idx_low = (uint16)offset_idx;
    row_remain = BATTLE_VIEW_HEIGHT;
    do {
        src_iter = (const uint32 *)(src_row_base
                   + data_fd2_graphics_shimmer_offset_table_16b[idx_high + idx_low]);
        for (col_remain = BATTLE_VIEW_WIDTH / 4; col_remain != 0; col_remain--) {
            *dst_buf = *src_iter;
            src_iter++;
            dst_buf++;
        }
        src_row_base += SCREEN_PITCH;
        idx_low++;
        if (idx_low >= sizeof(data_fd2_graphics_shimmer_offset_table_16b)) {
            idx_low = 0;
        }
        dst_buf += (SCREEN_PITCH - BATTLE_VIEW_WIDTH) / 4;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_buffer_with_per_row_offset_body(void);
#pragma aux fd2_blit_buffer_with_per_row_offset_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push esi" \
    "push edi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "add esi,4" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "xor ebx,ebx" \
    "mov bp,0c0h" \
    "lea eax,dword ptr data_fd2_graphics_shimmer_offset_table_16b" \
    "O1: mov bl,[eax+edx]" \
    "push esi" \
    "add esi,ebx" \
    "mov ecx,4eh" \
    "rep movsd" \
    "pop esi" \
    "add esi,140h" \
    "inc dx" \
    "cmp dx,10h" \
    "jb O2" \
    "xor dx,dx" \
    "O2: add edi,8" \
    "dec bp" \
    "jnz O1" \
    "pop ebx" \
    "pop edi" \
    "pop esi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_blit_buffer_with_per_row_offset(uint32 src_buf, uint32 *dst_buf,
                                         uint32 offset_idx)
{
    fd2_blit_buffer_with_per_row_offset_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_sprite_with_decoded_pixels @ 0x4E85B (9 call sites)
 *
 * Draws a run-encoded sprite with transparency: every decoded pixel of
 * value 0 leaves the destination byte untouched, any other value is
 * written. Used for the battle effect sprites drawn over the work area
 * (spell impacts and projectiles, the death animation, the warp portal,
 * the appear effect of a joining party member) and by
 * fd2_alloc_and_blit_indexed_sprite_chunk.
 *
 * sprite_hdr points at an image_header (width = pixels per row, height
 * = rows) followed by the run-encoded pixel stream (enum
 * run_pixel_stream). fd2_decode_dialog_pixel_byte yields one pixel per
 * call; its state is cleared once before the image and carried through
 * every row, so a run continues across the end of a row.
 *
 * Both loops test at the bottom. The column LOOP at 0x4E887 counts in
 * 32-bit ECX (ECX is zeroed at 0x4E872 and CX loaded from the width at
 * 0x4E878), so a width of 0 runs 2^32 pixels per row; the row counter
 * is the 16-bit DEC DX at 0x4E88C, so a height of 0 runs 65536 rows.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body, LODSW for the two header words, the
 * width kept in BP, a LOOP per pixel, and the decoder called with its
 * state in AX and its stream cursor in ESI, both live across every call.
 * WPP386 9.5a cannot produce that body from portable C, and the
 * instruction count is part of the drawing time. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. POPAD restores every register, EAX included, so there
 * is no return value.
 *
 * Args (cdecl):
 *   dst        -- linear address of the top-left destination pixel
 *   sprite_hdr -- linear address of the image_header; the pixel stream
 *                 follows it
 *   stride     -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_sprite_with_decoded_pixels(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    uint8 *stream;
    uint8 *dst_pixel;
    uint16 state;
    uint16 width;
    uint16 row_remain;
    uint32 col_remain;

    width = ((image_header *)sprite_hdr)->width;
    row_remain = ((image_header *)sprite_hdr)->height;
    stream = (uint8 *)(sprite_hdr + sizeof(image_header));
    state = 0;
    do {
        dst_pixel = (uint8 *)dst;
        col_remain = width;
        do {
            state = fd2_decode_dialog_pixel_byte(state, &stream);
            if ((uint8)state != 0) {
                *dst_pixel = (uint8)state;
            }
            dst_pixel++;
            col_remain--;
        } while (col_remain != 0);
        dst += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_blit_sprite_with_decoded_pixels_body(void);
#pragma aux fd2_blit_sprite_with_decoded_pixels_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov ebx,[ebp+10h]" \
    "lodsw" \
    "mov bp,ax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "xor ax,ax" \
    "T1: push edi" \
    "mov cx,bp" \
    "T2: call fd2_decode_dialog_pixel_byte" \
    "or al,al" \
    "jz T3" \
    "mov [edi],al" \
    "T3: inc edi" \
    "loop T2" \
    "pop edi" \
    "add edi,ebx" \
    "dec dx" \
    "jnz T1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_sprite_with_decoded_pixels(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    fd2_blit_sprite_with_decoded_pixels_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_dialog_sprite_blit_normal @ 0x4E8AF (20 callers)
 *
 * Draws a run-encoded sprite opaquely, left to right: every decoded
 * pixel is written, value 0 included. The general painter of dialog and
 * menu graphics that replace their background: portraits, status and
 * shop panels, party roster panels, chapter intro overlays, the save
 * slot selector.
 *
 * sprite_hdr points at an image_header (width = pixels per row, height
 * = rows) followed by the run-encoded pixel stream (enum
 * run_pixel_stream). fd2_decode_dialog_pixel_byte yields one pixel per
 * call; its state is cleared once before the image and carried through
 * every row, so a run continues across the end of a row.
 *
 * Both loops test at the bottom. The column LOOP at 0x4E8D5 counts in
 * 32-bit ECX (ECX is zeroed at 0x4E8C6 and CX loaded from the width at
 * 0x4E8CC), so a width of 0 runs 2^32 pixels per row; the row counter
 * is the 16-bit DEC DX at 0x4E8DA, so a height of 0 runs 65536 rows.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body, LODSW for the two header words, the
 * width kept in BP, a LOOP per pixel, and the decoder called with its
 * state in AX and its stream cursor in ESI, both live across every call.
 * WPP386 9.5a cannot produce that body from portable C, and the
 * instruction count is part of the drawing time. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. POPAD restores every register, EAX included, so there
 * is no return value.
 *
 * Args (cdecl):
 *   dst        -- linear address of the top-left destination pixel
 *   sprite_hdr -- linear address of the image_header; the pixel stream
 *                 follows it
 *   stride     -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_dialog_sprite_blit_normal(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    uint8 *stream;
    uint8 *dst_pixel;
    uint16 state;
    uint16 width;
    uint16 row_remain;
    uint32 col_remain;

    width = ((image_header *)sprite_hdr)->width;
    row_remain = ((image_header *)sprite_hdr)->height;
    stream = (uint8 *)(sprite_hdr + sizeof(image_header));
    state = 0;
    do {
        dst_pixel = (uint8 *)dst;
        col_remain = width;
        do {
            state = fd2_decode_dialog_pixel_byte(state, &stream);
            *dst_pixel = (uint8)state;
            dst_pixel++;
            col_remain--;
        } while (col_remain != 0);
        dst += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_dialog_sprite_blit_normal_body(void);
#pragma aux fd2_dialog_sprite_blit_normal_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov ebx,[ebp+10h]" \
    "lodsw" \
    "mov bp,ax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "xor ax,ax" \
    "N1: push edi" \
    "mov cx,bp" \
    "N2: call fd2_decode_dialog_pixel_byte" \
    "stosb" \
    "loop N2" \
    "pop edi" \
    "add edi,ebx" \
    "dec dx" \
    "jnz N1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_dialog_sprite_blit_normal(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    fd2_dialog_sprite_blit_normal_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_dialog_sprite_blit_mirrored @ 0x4E8E1 (5 call sites)
 *
 * Draws a run-encoded sprite opaquely and mirrored left to right: dst
 * is the RIGHTMOST pixel of the first destination row and each decoded
 * pixel is written one byte further left (MOV [EDI],AL; DEC EDI where
 * fd2_dialog_sprite_blit_normal has STOSB). Rows still advance by
 * +stride, so the image is flipped horizontally only. Every pixel is
 * written, value 0 included. Used for dialog portraits that are shown
 * facing the other way, for example by fd2_paint_portrait_to_dialog_area
 * at DIALOG_PORTRAIT_POS_BOTTOM.
 *
 * sprite_hdr points at an image_header (width = pixels per row, height
 * = rows) followed by the run-encoded pixel stream (enum
 * run_pixel_stream). fd2_decode_dialog_pixel_byte yields one pixel per
 * call; its state is cleared once before the image and carried through
 * every row, so a run continues across the end of a row.
 *
 * Both loops test at the bottom. The column LOOP at 0x4E909 counts in
 * 32-bit ECX (ECX is zeroed at 0x4E8F8 and CX loaded from the width at
 * 0x4E8FE), so a width of 0 runs 2^32 pixels per row; the row counter
 * is the 16-bit DEC DX at 0x4E90E, so a height of 0 runs 65536 rows.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body, LODSW for the two header words, the
 * width kept in BP, a LOOP per pixel, and the decoder called with its
 * state in AX and its stream cursor in ESI, both live across every call.
 * WPP386 9.5a cannot produce that body from portable C, and the
 * instruction count is part of the drawing time. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. POPAD restores every register, EAX included, so there
 * is no return value.
 *
 * Args (cdecl):
 *   dst        -- linear address of the rightmost pixel of the first
 *                 destination row
 *   sprite_hdr -- linear address of the image_header; the pixel stream
 *                 follows it
 *   stride     -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_dialog_sprite_blit_mirrored(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    uint8 *stream;
    uint8 *dst_pixel;
    uint16 state;
    uint16 width;
    uint16 row_remain;
    uint32 col_remain;

    width = ((image_header *)sprite_hdr)->width;
    row_remain = ((image_header *)sprite_hdr)->height;
    stream = (uint8 *)(sprite_hdr + sizeof(image_header));
    state = 0;
    do {
        dst_pixel = (uint8 *)dst;
        col_remain = width;
        do {
            state = fd2_decode_dialog_pixel_byte(state, &stream);
            *dst_pixel = (uint8)state;
            dst_pixel--;
            col_remain--;
        } while (col_remain != 0);
        dst += stride;
        row_remain--;
    } while (row_remain != 0);
}
#else
extern void fd2_dialog_sprite_blit_mirrored_body(void);
#pragma aux fd2_dialog_sprite_blit_mirrored_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov ebx,[ebp+10h]" \
    "lodsw" \
    "mov bp,ax" \
    "lodsw" \
    "mov dx,ax" \
    "xor ecx,ecx" \
    "xor ax,ax" \
    "M1: push edi" \
    "mov cx,bp" \
    "M2: call fd2_decode_dialog_pixel_byte" \
    "mov [edi],al" \
    "dec edi" \
    "loop M2" \
    "pop edi" \
    "add edi,ebx" \
    "dec dx" \
    "jnz M1" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_dialog_sprite_blit_mirrored(uint32 dst, uint32 sprite_hdr, uint32 stride)
{
    fd2_dialog_sprite_blit_mirrored_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_restore_screen_block_from_buffer @ 0x4E92C (1 caller)
 *
 * Puts a block of pixels saved by fd2_save_screen_block_to_buffer back
 * on the surface it was saved from. The only caller is
 * fd2_cleanup_dialog_sprite_buffer, which then frees the block; the
 * blocks are what a sprite or a dialog band covered before it was drawn.
 *
 * saved_block points at a saved_screen_block_header (width = bytes per
 * row, height = rows, offset = position of the block's top-left pixel
 * relative to the surface base) followed by width * height pixel bytes,
 * packed row after row. This function stores the width and height in
 * data_fd2_graphics_rle_blit_cur_width and
 * data_fd2_graphics_rle_blit_remaining_rows (0x4E935, 0x4E93D) and calls
 * the copy loop fd2_restore_block_loop (0x4E94C) with the first saved
 * pixel in ESI, dst + offset in EDI and stride in EBP; the loop reads
 * the width and height back from the globals. That loop has no other
 * caller. The loops' behavior for a width or height of 0 is described
 * in the loop's header.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body, LODSW / LODSW / LODSD for the header,
 * the frame pointer EBP overwritten with the stride (0x4E949) and the
 * copy loop called with its arguments in ESI, EDI and EBP instead of on
 * the stack. WPP386 9.5a cannot produce that body from portable C, and
 * the instruction count is part of the drawing time. So the default
 * build keeps the whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack probe;
 * the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. POPAD restores every register, EBP
 * (the frame pointer) and EAX included, and POP EBP restores the
 * caller's EBP, so there is no return value.
 *
 * saved_block stays a uint32 linear address like the other blit
 * arguments of this file and the out_buf argument of the save companion.
 *
 * Args (cdecl):
 *   saved_block -- linear address of the saved_screen_block_header; the
 *                  saved pixels follow it
 *   dst         -- linear address of the surface base the block was
 *                  saved from (the header's offset is added to it)
 *   stride      -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_restore_screen_block_from_buffer(uint32 saved_block, uint32 dst,
                                          uint32 stride)
{
    saved_screen_block_header *header;

    header = (saved_screen_block_header *)saved_block;
    data_fd2_graphics_rle_blit_cur_width = header->width;
    data_fd2_graphics_rle_blit_remaining_rows = header->height;
    fd2_restore_block_loop(dst + header->offset,
                           saved_block + sizeof(saved_screen_block_header), stride);
}
#else
extern void fd2_restore_screen_block_from_buffer_body(void);
#pragma aux fd2_restore_screen_block_from_buffer_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov esi,[ebp+8]" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_cur_width,ax" \
    "lodsw" \
    "mov data_fd2_graphics_rle_blit_remaining_rows,ax" \
    "mov edi,[ebp+0ch]" \
    "lodsd" \
    "add edi,eax" \
    "mov ebp,[ebp+10h]" \
    "call fd2_restore_block_loop" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_restore_screen_block_from_buffer(uint32 saved_block, uint32 dst,
                                          uint32 stride)
{
    fd2_restore_screen_block_from_buffer_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_save_screen_block_to_buffer @ 0x4E96F (3 callers)
 *
 * Saves the pixels of a rectangular block of a surface into a buffer, so
 * that fd2_restore_screen_block_from_buffer can later put them back: the
 * callers save what a sprite or a dialog band is about to cover.
 * fd2_blit_indexed_sprite_with_alloc and
 * fd2_alloc_and_blit_indexed_sprite_chunk save the block under the sprite
 * they draw into a buffer they malloc; fd2_play_dialog_open_animation
 * saves five dialog bands of the screen (WIDE_PANEL_WIDTH x
 * DIALOG_BAND_HEIGHT) into data_fd2_dialog_frame_layer_save_buffer_ptrs.
 *
 * out_buf receives a saved_screen_block_header (width = bytes per row,
 * height = rows, offset = src_offset, the position of the block's
 * top-left pixel relative to src_base) followed by width * height pixel
 * bytes, packed row after row. This function stores the low 16 bits of
 * width and height both in the header and in
 * data_fd2_graphics_rle_blit_cur_width and
 * data_fd2_graphics_rle_blit_remaining_rows (0x4E979-0x4E98A), and calls
 * the copy loop fd2_save_block_loop (0x4E998) with src_base + src_offset
 * in ESI, the first pixel after the header in EDI and stride in EBP; the
 * loop reads the width and height back from the globals. That loop has
 * no other caller. src_base + src_offset is a 32-bit addition (ADD
 * ESI,EAX at 0x4E993) whose carry is dropped. The loops' behavior for a
 * width or height of 0 is described in the loop's header.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body, STOSW / STOSW / STOSD for the header,
 * the frame pointer EBP overwritten with the stride (0x4E995) and the
 * copy loop called with its arguments in ESI, EDI and EBP instead of on
 * the stack. WPP386 9.5a cannot produce that body from portable C, and
 * the instruction count is part of the drawing time. So the default
 * build keeps the whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack probe;
 * the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. POPAD restores every register, EBP
 * (the frame pointer) and EAX included, and POP EBP restores the
 * caller's EBP, so there is no return value.
 *
 * out_buf stays a uint32 linear address like the other blit arguments
 * of this file and the saved_block argument of the restore companion.
 *
 * Args (cdecl):
 *   out_buf    -- linear address of the buffer that receives the
 *                 saved_screen_block_header and the saved pixels
 *   width      -- bytes per row (only the low 16 bits are used)
 *   height     -- rows (only the low 16 bits are used)
 *   src_base   -- linear address of the surface base
 *   src_offset -- byte offset of the block's top-left pixel from src_base;
 *                 also stored in the header
 *   stride     -- bytes from one surface row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_save_screen_block_to_buffer(uint32 out_buf, uint32 width,
                                     uint32 height, uint32 src_base,
                                     uint32 src_offset, uint32 stride)
{
    saved_screen_block_header *header;

    header = (saved_screen_block_header *)out_buf;
    data_fd2_graphics_rle_blit_cur_width = (uint16)width;
    header->width = (uint16)width;
    data_fd2_graphics_rle_blit_remaining_rows = (uint16)height;
    header->height = (uint16)height;
    header->offset = src_offset;
    fd2_save_block_loop(src_base + src_offset,
                        out_buf + sizeof(saved_screen_block_header), stride);
}
#else
extern void fd2_save_screen_block_to_buffer_body(void);
#pragma aux fd2_save_screen_block_to_buffer_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov eax,[ebp+0ch]" \
    "mov data_fd2_graphics_rle_blit_cur_width,ax" \
    "stosw" \
    "mov eax,[ebp+10h]" \
    "mov data_fd2_graphics_rle_blit_remaining_rows,ax" \
    "stosw" \
    "mov esi,[ebp+14h]" \
    "mov eax,[ebp+18h]" \
    "stosd" \
    "add esi,eax" \
    "mov ebp,[ebp+1ch]" \
    "call fd2_save_block_loop" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_save_screen_block_to_buffer(uint32 out_buf, uint32 width,
                                     uint32 height, uint32 src_base,
                                     uint32 src_offset, uint32 stride)
{
    fd2_save_screen_block_to_buffer_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_blit_sprite_with_stride_setup @ 0x4E9E4 (9 callers)
 *
 * Draws a raw-pixel sprite transparently: every pixel of value 0 is
 * skipped and every other value is copied. Used for the option boxes of
 * the yes/no prompt and the settings dialog (dialog box sprite sheet),
 * the corner sprites of the chapter intro dialog (menu screen sprite
 * atlas), and the sprites drawn by fd2_blit_indexed_sprite_with_alloc.
 *
 * sprite_hdr points at an image_header (width = pixels per row, height
 * = rows) followed by width * height raw pixel bytes, packed row after
 * row. This function stores the low 16 bits of stride in
 * data_fd2_graphics_glyph_blit_state.pitch (0x4E9F1) and calls the
 * drawing loop fd2_blit_sprite_with_stride_loop (0x4E9F7) with dst in EDI
 * and sprite_hdr in ESI; the loop reads the stride back from the global.
 * That loop has no other caller. Because only the low word is stored,
 * the row step is stride & 0xFFFF, zero-extended. The loops' behavior
 * for a width or height of 0 is described in the loop's header.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD
 * / POPAD around the whole body and the drawing loop called with its
 * arguments in EDI and ESI instead of on the stack. WPP386 9.5a cannot
 * produce that body from portable C, and the instruction count is part
 * of the drawing time. So the default build keeps the whole body as
 * #pragma aux inline assembly that executes the original's instructions
 * one for one, with no stack probe; the portable C version, compiled
 * only with FD2_PORTABLE_C, is the readable form of the same body. POPAD
 * restores every register, EAX included, so there is no return value.
 *
 * Args (cdecl):
 *   dst        -- linear address of the top-left destination pixel
 *   sprite_hdr -- linear address of the image_header; the raw pixels
 *                 follow it (0 = transparent)
 *   stride     -- bytes from one destination row to the next (only the
 *                 low 16 bits are used)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_blit_sprite_with_stride_setup(uint32 dst, uint32 sprite_hdr,
                                       uint32 stride)
{
    data_fd2_graphics_glyph_blit_state.pitch = (uint16)stride;
    fd2_blit_sprite_with_stride_loop(dst, sprite_hdr);
}
#else
extern void fd2_blit_sprite_with_stride_setup_body(void);
#pragma aux fd2_blit_sprite_with_stride_setup_body = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov edi,[ebp+8]" \
    "mov esi,[ebp+0ch]" \
    "mov eax,[ebp+10h]" \
    "mov word ptr data_fd2_graphics_glyph_blit_state,ax" \
    "call fd2_blit_sprite_with_stride_loop" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_blit_sprite_with_stride_setup(uint32 dst, uint32 sprite_hdr,
                                       uint32 stride)
{
    fd2_blit_sprite_with_stride_setup_body();
}
#pragma on (check_stack)
#endif

/*
 * blittile.c — 24x24 tile/sprite blit helpers (battle render workspace)
 */

#include <string.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_blit_24x24_at_window_relative_pos @ 0x126F7 (1 caller)
 *
 * Draw one 24x24 cursor sprite on the battle-map tile (world_x, world_y)
 * in the battle work area. Nothing is drawn unless the tile is in the
 * battle view:
 *   origin_x <= world_x < origin_x + width
 *   origin_y <= world_y < origin_y + height
 * The comparisons are signed, so fd2_paint_cursor_overlay_pattern can pass
 * tiles up to three steps from the cursor, also off the map (negative
 * coordinates), without a test of its own.
 *
 * sprite_idx selects the sprite in the cursor sprite sheet
 * (data_fd2_cursor_highlight_sprite_sheet_ptr): a 6-byte header, then one
 * 4-byte offset per sprite, counted from the start of the sheet. It is not
 * range-checked.
 *
 * The sprite is drawn at the tile's place in the view
 * (WORK_AREA_VIEW_OFFSET, one tile per TILE_SIZE columns and TILE_SIZE
 * rows of WORK_AREA_PITCH) by fd2_tile_blit_24x24_passthrough.
 *
 * Args:    world_x, world_y -- battle-map tile, in tiles
 *          sprite_idx       -- enum cursor_sprite
 * Returns: nothing.
 * ---------------------------------------------------------------- */
void fd2_blit_24x24_at_window_relative_pos(uint32 world_x, uint32 world_y,
                                           uint32 /* enum cursor_sprite */ sprite_idx)
{
    const uint8 *sheet;
    uint32 tile_offset;
    uint32 sprite;

    if ((int)world_x >= (int)data_fd2_battle_view_window_origin_x &&
        (int)(data_fd2_battle_view_window_origin_x +
              data_fd2_battle_view_window_width_tiles) > (int)world_x &&
        (int)world_y >= (int)data_fd2_battle_view_window_origin_y &&
        (int)(data_fd2_battle_view_window_origin_y +
              data_fd2_battle_view_window_height_tiles) > (int)world_y) {

        /* Scaled by TILE_SIZE and WORK_AREA_PITCH in turn: a parenthesised
         * (TILE_SIZE * WORK_AREA_PITCH) makes the compiler compute the column
         * before the row (0x12747-0x12774). */
        tile_offset = (world_y - data_fd2_battle_view_window_origin_y) * TILE_SIZE * WORK_AREA_PITCH +
                      (world_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE;
        /* The offset table is read through a byte pointer with a signed index:
         * with uint32 address arithmetic the compiler builds tile_offset in
         * EDX instead of EAX (0x12765-0x12776). */
        sheet = (const uint8 *)data_fd2_cursor_highlight_sprite_sheet_ptr;
        sprite = (uint32)sheet + *(const int32 *)(sheet + 6 + (int)sprite_idx * 4);

        fd2_tile_blit_24x24_passthrough(sprite,
                                        (uint32)data_fd2_graphics_work_area_ptr + tile_offset +
                                            WORK_AREA_VIEW_OFFSET,
                                        WORK_AREA_PITCH);
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_animated_tile_at_pos @ 0x12AC6 (1 caller)
 *
 * Redraw the part of battle-map tile (tile_x, tile_y) that covers the
 * characters. fd2_redraw_terrain_tiles_under_chars calls it after the
 * characters are drawn, for the tile of each character, the tile above
 * it and, while the character walks, the tiles in its walking direction.
 * Only tiles whose attribute record has TILE_ATTR_OVER_CHARS are drawn,
 * and the image drawn is the one after the tile's own image in the tile
 * sheet (offset table entry tile id + 1).
 *
 * buf is the start of a buffer laid out like the battle work area; the
 * tile is drawn at its place in the view (WORK_AREA_VIEW_OFFSET, one
 * tile per TILE_SIZE columns and TILE_SIZE rows of WORK_AREA_PITCH).
 *
 * Nothing is drawn unless the tile is within one tile of the view:
 *   origin_x - 1 <= tile_x <= origin_x + width
 *   origin_y - 1 <= tile_y <= origin_y + height + 1   and  tile_y >= 0
 * tile_x has no lower bound of its own.
 *
 * A tile with TILE_ATTR_ANIM_STEP_2 is drawn as tile id + 2 * flip flag,
 * like in fd2_composite_battle_tile_map; the other two animation bits
 * are not tested here. A tile inside the marked range (range_mark other
 * than BATTLE_TILE_NOT_IN_RANGE) is drawn through the palette-remap
 * table of the current tile-animation frame, the table
 * fd2_composite_battle_tile_map picks for the marked tiles it draws.
 * ---------------------------------------------------------------- */
void fd2_blit_animated_tile_at_pos(uint32 buf, int32 tile_x, int32 tile_y)
{
    battle_tile *tile;
    uint32 tile_id;
    uint32 attr_flags;
    uint32 image;
    uint32 remap_table;
    uint32 dst;

    if ((int)data_fd2_battle_view_window_origin_x - 1 <= tile_x &&
        tile_x <= (int)(data_fd2_battle_view_window_origin_x +
                        data_fd2_battle_view_window_width_tiles) &&
        (int)data_fd2_battle_view_window_origin_y - 1 <= tile_y &&
        tile_y <= (int)(data_fd2_battle_view_window_origin_y +
                        data_fd2_battle_view_window_height_tiles + 1) &&
        tile_y >= 0) {

        /* tiles[tile_y * width + tile_x]: the tile's offset is added to
         * the map start before the header size (0x12B42-0x12B44). */
        tile = (battle_tile *)((uint8 *)data_fd2_battle_tile_map_ptr +
            (tile_y * data_fd2_battle_map_width_tiles + tile_x) * sizeof(battle_tile) +
            offsetof(battle_tile_map, tiles));
        tile_id = (uint16)(tile->tile_word & BATTLE_TILE_ID_MASK); /* masked as a word (0x12B47) */
        attr_flags = data_fd2_tile_attribute_flags_buffer_ptr[tile_id].flags;

        if ((attr_flags & TILE_ATTR_ANIM_STEP_2) != 0) {
            tile_id += data_fd2_graphics_bg_anim_flip_flag * 2;
        }

        if ((attr_flags & TILE_ATTR_OVER_CHARS) != 0) {
            /* The image after the tile's own in the sheet; base added last (0x12B74). */
            image = *(int32 *)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr +
                               sizeof(tile_sheet_header) + (tile_id + 1) * 4) +
                (uint32)data_fd2_battle_scene_tile_gfx_ptr;

            /* Looked up before the range test, so also for a tile that is
             * drawn without it (0x12B80-0x12B98). */
            remap_table = data_fd2_tile_anim_table_base +
                *(int32 *)(data_fd2_tile_anim_table_base + 6 +
                           data_fd2_graphics_tile_anim_palette_phase_lookup
                               [data_fd2_battle_tile_map_anim_frame_counter] * 4);

            dst = buf + WORK_AREA_VIEW_OFFSET +
                (tile_y - (int)data_fd2_battle_view_window_origin_y) *
                    (TILE_SIZE * WORK_AREA_PITCH) +
                (tile_x - (int)data_fd2_battle_view_window_origin_x) * TILE_SIZE;

            /* The mark is widened to 32 bits before the compare (0x12BD6). */
            if ((uint32)tile->range_mark == BATTLE_TILE_NOT_IN_RANGE) {
                fd2_tile_blit_24x24_passthrough(image, dst, WORK_AREA_PITCH);
            } else {
                fd2_tile_blit_24x24_with_remap_table(image, dst, WORK_AREA_PITCH,
                                                     remap_table);
            }
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_scaled_tile_map_view @ 0x1F558 (2 callers)
 *
 * Draw the battle map scaled into the battle view of the screen-sized
 * work area: a BATTLE_VIEW_WIDTH x BATTLE_VIEW_HEIGHT (312x192) rectangle
 * at column 4 of row 4 (data_fd2_graphics_work_area_ptr +
 * BATTLE_VIEW_SCREEN_OFFSET). The whole work area (SCREEN_SIZE bytes) is
 * cleared to colour 0 first, so the parts of the view outside the map
 * stay colour 0. Callers: the zoom animation of the tactical overview
 * (fd2_open_tactical_overview_zoom) and the earthquake spell's screen
 * shake (fd2_cast_earthquake_spell_with_screen_shake); both copy the
 * view to the screen themselves.
 *
 * Source coordinates are fixed point in SCALED_BLIT_FP_PIXEL (0x80) units
 * per map pixel, so one tile is SCALED_BLIT_FP_TILE (0xC00).
 * (src_cx_fp, src_cy_fp) is the map point drawn at the centre of the
 * view. scale is the source step per output pixel: SCALED_BLIT_FP_PIXEL
 * draws at 1:1, a smaller step magnifies and a larger one shrinks the map.
 * The top left output pixel samples the centre minus scale times half the
 * view (BATTLE_VIEW_WIDTH / 2 columns, BATTLE_VIEW_HEIGHT / 2 rows); that
 * point is split into a tile and a position inside it, rounded toward
 * minus infinity.
 *
 * tile_data_table is a table the caller fills: entry
 * y * SCALED_TILE_TABLE_COLS + x points to the unpacked TILE_SIZE x
 * TILE_SIZE image (TILE_SIZE bytes per row) of map tile (x, y). Each
 * output pixel copies the image byte at (position inside the tile) /
 * SCALED_BLIT_FP_PIXEL. Rows whose tile is outside
 * [0, data_fd2_battle_map_height_tiles) and pixels whose tile is outside
 * [0, data_fd2_battle_map_width_tiles) are not drawn. Within a drawn row
 * the table entries of tiles left or right of the map are read too (on
 * map row 0 that can be before the table), but their values are not used.
 * ---------------------------------------------------------------- */
void fd2_blit_scaled_tile_map_view(uint32 src_cx_fp, uint32 src_cy_fp,
                                   uint32 scale, uint32 tile_data_table)
{
    int32 src_x;
    int32 src_y;
    int32 left_tile_x;
    int32 left_sub_x;
    int32 tile_x;
    int32 sub_x;
    int32 tile_y;
    int32 sub_y;
    int32 tile_row_offset;
    uint8 *tile_row;
    uint8 *out_row_ptr;
    int32 out_row;
    int32 out_col;

    src_x = src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2);
    src_y = src_cy_fp - scale * (BATTLE_VIEW_HEIGHT / 2);

    /* Whole tile and position inside it; the division rounds toward
     * zero, so a negative remainder is moved into the tile to the left
     * (above) to round toward minus infinity. */
    tile_x = src_x / SCALED_BLIT_FP_TILE;
    sub_x = src_x % SCALED_BLIT_FP_TILE;
    tile_y = src_y / SCALED_BLIT_FP_TILE;
    sub_y = src_y % SCALED_BLIT_FP_TILE;
    if (sub_y < 0) {
        sub_y += SCALED_BLIT_FP_TILE;
        tile_y--;
    }
    if (sub_x < 0) {
        sub_x += SCALED_BLIT_FP_TILE;
        tile_x--;
    }
    left_tile_x = tile_x;
    left_sub_x = sub_x;

    out_row_ptr = data_fd2_graphics_work_area_ptr + BATTLE_VIEW_SCREEN_OFFSET;
    memset(data_fd2_graphics_work_area_ptr, 0, SCREEN_SIZE);

    for (out_row = 0; out_row < BATTLE_VIEW_HEIGHT; out_row++) {
        tile_row_offset = sub_y / SCALED_BLIT_FP_PIXEL * TILE_SIZE;
        if (tile_y >= 0 && tile_y < data_fd2_battle_map_height_tiles) {
            /* Read even for a tile outside the map; used only inside it. */
            tile_row = (uint8 *)((uint32 *)tile_data_table)
                [tile_y * SCALED_TILE_TABLE_COLS + tile_x] + tile_row_offset;
            for (out_col = 0; out_col < BATTLE_VIEW_WIDTH; out_col++) {
                if (tile_x >= 0 && tile_x < data_fd2_battle_map_width_tiles) {
                    out_row_ptr[out_col] = tile_row[sub_x / SCALED_BLIT_FP_PIXEL];
                }
                sub_x += scale;
                if (sub_x >= SCALED_BLIT_FP_TILE) {
                    tile_x++;
                    sub_x -= SCALED_BLIT_FP_TILE;
                    tile_row = (uint8 *)((uint32 *)tile_data_table)
                        [tile_y * SCALED_TILE_TABLE_COLS + tile_x] + tile_row_offset;
                }
            }
        }
        tile_x = left_tile_x;
        sub_x = left_sub_x;
        sub_y += scale;
        if (sub_y >= SCALED_BLIT_FP_TILE) {
            tile_y++;
            sub_y -= SCALED_BLIT_FP_TILE;
        }
        out_row_ptr += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_scaled_chapter_pose @ 0x2FB9F (4 callers)
 *
 * Software rasterizer: nearest-neighbour scale a 320x200 source
 * bitmap (1 byte/pixel, row stride 0x140) into the full 320x200
 * working surface data_fd2_large_game_state_buffer_ptr (0x53A49),
 * centred on (src_cx, src_cy) in fixed-point. Used by the chapter
 * intro/outro pose-zoom animations:
 *   fd2_chapter_transition_with_intro      @ 0x2D093 (10-frame zoom-in)
 *   fd2_run_chapter_intro_menu_main        @ 0x2E341
 *   fd2_run_chapter_intro_menu_typeB       @ 0x2FC85
 *   fd2_run_chapter_intro_menu_typeC       @ 0x3072F
 *
 * Coordinate format: 7-bit fractional fixed-point (>>7 recovers the
 * integer source pixel index, 0x80 = 1 source pixel). scale_fp_step
 * is the per-output-pixel source step: < 0x80 magnifies (zoom-in),
 * > 0x80 shrinks (zoom-out).
 *
 * Top-left source = centre - step*(half-extent):
 *   src_x_fp = src_cx - step*0xA0   (0xA0 = 160 = 320/2 cols)
 *   src_y_fp = src_cy - step*0x64   (0x64 = 100 = 200/2 rows)
 * Per output pixel the fixed coord is >>7 to pick the source byte;
 * source rows use stride 0x140 (320 bytes/row). The whole surface is
 * memset-cleared to 0 first; output pixels whose source maps outside
 * [0, 320)x[0, 200) (fixed bounds 0xA000 / 0x6400) stay background.
 *
 * Globals:
 *   data_fd2_large_game_state_buffer_ptr (0x53A49) — output surface
 *
 * Cdecl, 4 stack params; void return. The binary's __CHK(0x28)
 * stack-probe prologue is compiler-injected, not emitted here.
 *
 * The fixed-point fraction strip recovers the integer pixel index via
 * a SIGNED divide by 128 ((int)/128). The disassembly is Watcom's
 * signed div-by-power-of-2 idiom (sign-bias + SAR, ~6 instructions),
 * NOT a bare arithmetic shift. The in-bounds guard means the coord is
 * always >= 0 here, so a bare (int)>>7 would pick the same pixel -- but
 * >>7 compiles to only 2 instructions and runs the inner 320x200 loop
 * measurably faster. Over the 10/11-frame pose zoom that speed-up
 * shortens the chapter-intro transition below the ~0.9s footstep SFX,
 * so the shop-greeting typewriter SFX cuts the footstep off (the
 * original lets it finish). Keep the /128 form so the per-frame timing
 * matches the original binary.
 * ---------------------------------------------------------------- */
void fd2_blit_scaled_chapter_pose(uint32 src_cx, uint32 src_cy,
                                  uint32 src_bitmap, int32 scale_fp_step)
{
    uint32 src_x_fp_start;
    uint32 src_x_fp;
    uint32 src_y_fp;
    uint32 src_row_base;
    uint32 out_row_ptr;
    uint32 out_row;
    uint32 out_col;

    src_x_fp_start = src_cx + scale_fp_step * -(int)(SCREEN_WIDTH / 2);
    src_y_fp = src_cy + scale_fp_step * -(int)(SCREEN_HEIGHT / 2);
    out_row_ptr = (uint32)data_fd2_graphics_work_area_ptr;
    memset((void *)data_fd2_graphics_work_area_ptr, 0, SCREEN_SIZE);

    for (out_row = 0; (int)out_row < (int)SCREEN_HEIGHT; out_row = out_row + 1) {
        if ((int)src_y_fp >= 0 && (int)src_y_fp < (int)SCALED_BLIT_FP_SCREEN_HEIGHT) {
            src_x_fp = src_x_fp_start;
            src_row_base = src_bitmap + ((int)src_y_fp / (int)SCALED_BLIT_FP_PIXEL) * 0x140;
            for (out_col = 0; (int)out_col < (int)SCREEN_WIDTH; out_col = out_col + 1) {
                if ((int)src_x_fp >= 0 && (int)src_x_fp < (int)SCALED_BLIT_FP_SCREEN_WIDTH) {
                    *(uint8 *)(out_col + out_row_ptr) =
                        *(uint8 *)(src_row_base + ((int)src_x_fp / (int)SCALED_BLIT_FP_PIXEL));
                }
                src_x_fp = src_x_fp + scale_fp_step;
            }
        }
        src_y_fp = src_y_fp + scale_fp_step;
        out_row_ptr = out_row_ptr + SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_24x24_tile_to_battle_grid_position @ 0x3415E
 *
 * Draw 24x24 RLE tile tile_index of a tile sheet at pixel (dst_x, dst_y)
 * of the buffer dst_buffer, whose rows are dst_row_stride bytes apart.
 *
 * The sheet's table of 4-byte offsets starts at atlas_base + 6, one per
 * tile, each counted from the sheet start to that tile's RLE stream. tile_index is
 * not range-checked. The tile is drawn by
 * fd2_tile_blit_24x24_passthrough, which copies its pixels unchanged and
 * leaves transparent runs untouched; dst_row_stride is also its pitch.
 * Nothing is returned.
 *
 * Its only caller, fd2_render_battle_scene_with_portrait_grid_layout,
 * calls it from 5 call sites with dst_row_stride = SCREEN_PITCH: the
 * tens and ones digits of the chapter number (0x34085, 0x340A4), the
 * player tile row (0x340CB), the enemy tile row (0x340FF) and the
 * reserved-position cursor brackets (0x34132). That caller itself has
 * no caller in the original.
 * ---------------------------------------------------------------- */
void fd2_blit_24x24_tile_to_battle_grid_position(uint32 atlas_base,
                                                 uint32 tile_index,
                                                 uint32 dst_buffer,
                                                 uint32 dst_row_stride,
                                                 uint32 dst_x, uint32 dst_y)
{
    uint32 tile_stream;
    uint32 dst;

    /* Offset-table entry address formed as atlas_base + tile_index * 4,
     * then + 6 (SHL EAX,2 / ADD EAX,[atlas_base] / [EAX+6], 0x3416D). */
    tile_stream = atlas_base + *(int32 *)(atlas_base + tile_index * 4 + 6);
    /* Computed in its own statement after the lookup, as the original
     * does (0x3417B-0x34188); inside the call's argument list it would be
     * evaluated before the lookup. */
    dst = PIXEL_ADDR(dst_buffer, dst_row_stride, dst_x, dst_y);
    fd2_tile_blit_24x24_passthrough(tile_stream, dst, dst_row_stride);
}

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_passthrough @ 0x4DEDA (13 call sites in 11 functions)
 *
 * Draws a 24x24 run-encoded sprite into dst with its pixels unchanged:
 * every painted pixel is the stream byte itself, with no palette
 * transform. This is the plain opaque blitter of the tile_blit_24x24_*
 * family; the siblings recolour the pixels of the same stream format.
 * Its callers draw the battle map tiles (fd2_composite_battle_tile_map
 * @ 0x1220C, fd2_blit_animated_tile_at_pos @ 0x12BE9), the unit sprites
 * from the portrait sprite cache (fd2_paint_char_sprite_at_world_pos
 * @ 0x1295A, fd2_paint_char_sprite_at_world_with_mode @ 0x1DB36), the
 * cursor sprites, the terrain panel, the recruitment select screen
 * (SCREEN_PITCH, 0x31F71, 0x31FE5) and the 24-pixel tile library that
 * fd2_convert_battle_tiles_to_24px builds with a stride of TILE_SIZE
 * (0x13A2F).
 *
 * The stream is a sequence of command bytes. Bits 7..6 hold the operation
 * and bits 5..0 the run length minus 1 (len = 1..64):
 *   00 fill:         the next byte is written to len pixels
 *   01 spaced fill:  the next byte is written to every other pixel: skip
 *                    one, write one, len times (2 * len columns; the
 *                    skipped pixels keep their value)
 *   10 copy:         the next len bytes are copied to len pixels
 *   11 skip:         len pixels are left unchanged
 * Each row starts with TILE_SIZE columns; when a command brings the count
 * to 0 the destination moves on by stride - TILE_SIZE to the next row,
 * and TILE_SIZE rows are drawn.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, and a row ends only when a command brings it to
 * exactly 0 (OR BH,BH / JNZ after every command, 0x4DF07, 0x4DF1B,
 * 0x4DF2E, 0x4DF3D): a command that runs past the end of the row wraps
 * the count and the row goes on reading commands. The row count is the
 * 8-bit BL set once to TILE_SIZE (0x4DEEE, DEC BL / JNZ at 0x4DF43).
 * The copy is one forward REP MOVSB (0x4DF2C), so the portable C version
 * copies byte by byte from the front. The body does not set the
 * direction flag; the two versions agree when it is clear on entry, as
 * the compiled callers always leave it.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, BL and BH are the row and column counts, the command
 * bits are shifted into the carry flag and tested with JC, and the runs
 * are written with REP STOSB, REP MOVSB, STOSB and LOOP. WPP386 9.5a
 * cannot produce that body from portable C, and its instruction count is
 * most of the time of every battle screen redraw. So the default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. The body saves and restores EBX, ESI, EDI and EBP and
 * changes EAX, ECX and EDX; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (AL holds the
 * last byte read), so there is no return value.
 *
 * Args (cdecl):
 *   src    -- linear address of the first command byte
 *   dst    -- linear address of the sprite's top-left pixel
 *   stride -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride)
{
    const uint8 *stream;
    uint8 *out;
    uint32 row_advance;
    uint8 rows_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)src;
    out = (uint8 *)dst;
    row_advance = stride - TILE_SIZE;

    rows_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = *stream++;
                run_remain = len;
                do {
                    *out++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = *stream++;
                run_remain = len;
                do {
                    out++;
                    *out++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *out++ = *stream++;
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                out += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        out += row_advance;
    } while (--rows_remain != 0);
}
#else
/* The three forward JMPs to the row end (0x4DF0B, 0x4DF1F, 0x4DF32) are
 * short jumps in the original; the inline assembler would encode them as
 * rel32, so they are written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_passthrough_body(void);

#pragma aux fd2_tile_blit_24x24_passthrough_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "sub edx,18h" \
    "xor ecx,ecx" \
    "mov bl,18h" \
    "P1: mov bh,18h" \
    "P2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "jc P5" \
    "shl cl,1" \
    "jc P3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "rep stosb" \
    "or bh,bh" \
    "jnz P2" \
    "db 0ebh,34h" /* JMP P7 */ \
    "P3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "P4: inc edi" \
    "stosb" \
    "loop P4" \
    "or bh,bh" \
    "jnz P2" \
    "db 0ebh,20h" /* JMP P7 */ \
    "P5: shl cl,1" \
    "jc P6" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "rep movsb" \
    "or bh,bh" \
    "jnz P2" \
    "db 0ebh,0dh" /* JMP P7 */ \
    "P6: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bh,cl" \
    "or bh,bh" \
    "jnz P2" \
    "P7: add edi,edx" \
    "dec bl" \
    "jnz P1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride)
{
    fd2_tile_blit_24x24_passthrough_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_with_tint_offset @ 0x4DC34 (1 caller)
 *
 * Draws a 24x24 run-encoded sprite into dst_buf with every painted pixel
 * recoloured into an 8-colour palette ramp:
 *
 *   out = (uint8)(((uint8)(src_pixel + tint_offset)
 *                  & (TINT_RAMP_COLOR_COUNT - 1)) + color_base)
 *
 * tint_offset rotates the source pixel within the ramp and color_base is
 * the ramp's first palette index; only the low byte of each is used. The
 * sole caller, the spell-hit overlay fd2_animate_spell_overlay_blink
 * @ 0x1CD17, draws the sprite of every targeted unit from the portrait
 * sprite cache, with color_base taken from
 * data_fd2_animation_spell_overlay_blink_color_base_table by spell id and
 * tint_offset = 7 - (frame % 8) (0x1CDD3-0x1CDE8), so its 10 frames rotate
 * the ramp by 7, 6, 5, 4, 3, 2, 1, 0, 7, 6.
 *
 * The stream is a sequence of command bytes. Bits 7..6 hold the operation
 * and bits 5..0 the run length minus 1 (len = 1..64):
 *   00 fill:         the next byte, recoloured, is written to len pixels
 *   01 spaced fill:  the next byte, recoloured, is written to every other
 *                    pixel: skip one, write one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes, each recoloured, are written to
 *                    len pixels
 *   11 skip:         len pixels are left unchanged
 * Each row starts with TILE_SIZE columns; when a command brings the count
 * to 0 the destination moves on by stride - TILE_SIZE to the next row,
 * and TILE_SIZE rows are drawn.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, and a row ends only when a command brings it to
 * exactly 0 (OR BH,BH / JNZ after every command, 0x4DC73, 0x4DC8D,
 * 0x4DCA8, 0x4DCB7): a command that runs past the end of the row wraps
 * the count and the row goes on reading commands. The row count is the
 * 8-bit BL set once to TILE_SIZE (0x4DC54, DEC BL / JNZ at 0x4DCBD). All
 * 1680 sprites of FDICON.B24, the file the portrait sprite cache is read
 * from, end every row exactly at TILE_SIZE columns.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, EBP is overwritten with the row advance (0x4DC50)
 * after the arguments are read, BL and BH are the row and column counts,
 * DH holds the ramp mask, the command bits are shifted into the carry
 * flag and tested with JC, and the runs are written with REP STOSB, STOSB
 * and LOOP. WPP386 9.5a cannot produce that body from portable C, and the
 * instruction count is part of the drawing time of every overlay frame.
 * So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with no
 * stack probe; the portable C version, compiled only with FD2_PORTABLE_C,
 * is the readable form of the same body. The body saves and restores EBX,
 * ESI, EDI and EBP and changes EAX, ECX and EDX; the declaration in gfx.h
 * is #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (AL holds the
 * last pixel, AH the tint offset), so there is no return value.
 *
 * Args (cdecl):
 *   rle_stream  -- linear address of the first command byte
 *   dst_buf     -- linear address of the sprite's top-left pixel
 *   stride      -- bytes from one destination row to the next
 *                  (WORK_AREA_PITCH from the caller)
 *   color_base  -- first palette index of the ramp (low byte used)
 *   tint_offset -- rotation added to each source pixel before the ramp
 *                  mask (low byte used)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_with_tint_offset(uint32 rle_stream, uint32 dst_buf,
                                          uint32 stride, uint32 color_base,
                                          uint32 tint_offset)
{
    const uint8 *stream;
    uint8 *dst;
    uint32 row_advance;
    uint8 tint;
    uint8 base;
    uint8 rows_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)rle_stream;
    dst = (uint8 *)dst_buf;
    row_advance = stride - TILE_SIZE;
    base = (uint8)color_base;
    tint = (uint8)tint_offset;

    rows_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = (uint8)(((uint8)(*stream++ + tint) & (TINT_RAMP_COLOR_COUNT - 1)) + base);
                run_remain = len;
                do {
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = (uint8)(((uint8)(*stream++ + tint) & (TINT_RAMP_COLOR_COUNT - 1)) + base);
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
                    *dst++ = (uint8)(((uint8)(*stream++ + tint) & (TINT_RAMP_COLOR_COUNT - 1)) + base);
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst += row_advance;
    } while (--rows_remain != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: read the arguments, then the row start with
 * the two fill operations, then the copy and skip operations with the row
 * end and the epilogue. The jumps between sections, and the short forward
 * JMP at 0x4DCAC that the inline assembler would encode as rel32, are
 * written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_with_tint_offset_setup(void);
extern void fd2_tile_blit_24x24_with_tint_offset_fill(void);
extern void fd2_tile_blit_24x24_with_tint_offset_copy_skip(void);

#pragma aux fd2_tile_blit_24x24_with_tint_offset_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov ecx,[ebp+10h]" \
    "sub ecx,18h" \
    "mov edx,[ebp+14h]" \
    "mov eax,[ebp+18h]" \
    "mov ah,al" \
    "mov dh,7" \
    "mov ebp,ecx" \
    "xor ecx,ecx" \
    "mov bl,18h" \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_with_tint_offset_fill = \
    "F1: mov bh,18h" \
    "F2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,34h" /* JC C1 */ \
    "shl cl,1" \
    "jc F3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "add al,ah" \
    "and al,dh" \
    "add al,dl" \
    "rep stosb" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,42h" /* JMP C4 */ \
    "F3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "add al,ah" \
    "and al,dh" \
    "add al,dl" \
    "F4: inc edi" \
    "stosb" \
    "loop F4" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,28h" /* JMP C4 */ \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_with_tint_offset_copy_skip = \
    "C1: shl cl,1" \
    "jc C3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "C2: lodsb" \
    "add al,ah" \
    "and al,dh" \
    "add al,dl" \
    "stosb" \
    "loop C2" \
    "or bh,bh" \
    "db 75h,0ach" /* JNZ F2 */ \
    "db 0ebh,0dh" /* JMP C4 */ \
    "C3: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bh,cl" \
    "or bh,bh" \
    "db 75h,9dh" /* JNZ F2 */ \
    "C4: add edi,ebp" \
    "dec bl" \
    "db 75h,95h" /* JNZ F1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_with_tint_offset(uint32 rle_stream, uint32 dst_buf,
                                          uint32 stride, uint32 color_base,
                                          uint32 tint_offset)
{
    fd2_tile_blit_24x24_with_tint_offset_setup();
    fd2_tile_blit_24x24_with_tint_offset_fill();
    fd2_tile_blit_24x24_with_tint_offset_copy_skip();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_remap @ 0x4DCC6 (1 caller)
 *
 * Draws a 24x24 RLE tile with every painted pixel translated through a
 * 256-byte palette remap table (out = palette_remap[pixel]). The only
 * caller, fd2_composite_battle_tile_map, uses it for the map cells whose
 * byte +3 is not BATTLE_TILE_NOT_IN_RANGE, i.e. the cells of a displayed
 * movement range; the table is the palette remap table it picks from
 * data_fd2_tile_anim_table_base for the current animation phase. Cells
 * outside the range go through fd2_tile_blit_24x24_passthrough, so an
 * idle battle screen never calls this function.
 *
 * rle_stream points at the command bytes of one tile (an entry of the
 * FDSHAP.DAT tile sheet, see tile_sheet_header). A command byte holds the
 * operation in bits 7..6 and the run length minus 1 in bits 5..0
 * (len = 1..64):
 *   00 fill:           the next byte, remapped, is written to len pixels
 *   01 spaced fill:    the next byte, remapped, is written to every other
 *                      pixel: skip one, write one, len times (2 * len
 *                      columns; the skipped pixels keep their value)
 *   10 copy:           the next len bytes, each remapped, are written to
 *                      len pixels
 *   11 in-place remap: the len pixels already in dst_buf are each
 *                      replaced by palette_remap[pixel]; no stream bytes
 *                      are read
 * Every row is TILE_SIZE columns and there are TILE_SIZE rows; at the end
 * of a row the destination moves on by stride - TILE_SIZE.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, and a row ends only when a command brings it to
 * exactly 0 (OR BH,BH / JNZ after every command, 0x4DCFC, 0x4DD14,
 * 0x4DD2D, 0x4DD43): a command that runs past the end of the row wraps
 * it and the row goes on reading commands until the count wraps back to
 * 0. The row count is the 8-bit BL, set once to TILE_SIZE (0x4DCDF). The
 * FDSHAP.DAT tiles all end every row exactly at TILE_SIZE columns.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, EBP is loaded with the remap table (0x4DCD5) after
 * the arguments are read, BL and BH are the row and column counters, the
 * command bits are shifted into the carry flag and tested with JC, and
 * the runs are written with REP STOSB, STOSB and LOOP. WPP386 9.5a cannot
 * produce that body from portable C, and the instruction count is part
 * of the drawing time of every battle frame that shows a movement range.
 * So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with
 * no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body saves
 * and restores EBX, ESI, EDI and EBP and changes EAX, ECX and EDX; the
 * declaration in gfx.h is #pragma aux ... modify [eax ebx ecx edx], as
 * for every hand-written function called from C. Nothing sets EAX after
 * the loops (it holds the last pixel), so there is no return value.
 *
 * Args (cdecl):
 *   rle_stream    -- linear address of the tile's command bytes
 *   dst_buf       -- linear address of the tile's top left pixel
 *   stride        -- bytes from one destination row to the next
 *   palette_remap -- linear address of the 256-byte remap table, indexed
 *                    by the pixel
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_remap(uint32 rle_stream, uint32 dst_buf,
                               uint32 stride, uint32 palette_remap)
{
    const uint8 *stream;
    const uint8 *remap;
    uint8 *dst;
    uint32 row_advance;
    uint8 rows_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)rle_stream;
    dst = (uint8 *)dst_buf;
    row_advance = stride - TILE_SIZE;
    remap = (const uint8 *)palette_remap;

    rows_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            run_remain = len;
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = remap[*stream++];
                do {
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = remap[*stream++];
                do {
                    dst++;
                    *dst++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                do {
                    *dst++ = remap[*stream++];
                } while (--run_remain != 0);
                break;
            default:    /* in-place remap */
                col_remain -= len;
                do {
                    *dst = remap[*dst];
                    dst++;
                } while (--run_remain != 0);
                break;
            }
        } while (col_remain != 0);
        dst += row_advance;
    } while (--rows_remain != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: read the arguments, then the row start with
 * the two fill operations, then the copy and in-place remap operations
 * with the row end and the epilogue. The jumps between sections, and the
 * short forward JMP at 0x4DD31 that the inline assembler would encode as
 * rel32, are written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_remap_setup(void);
extern void fd2_tile_blit_24x24_remap_fill(void);
extern void fd2_tile_blit_24x24_remap_copy_in_place(void);

#pragma aux fd2_tile_blit_24x24_remap_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "mov ebp,[ebp+14h]" \
    "sub edx,18h" \
    "xor ecx,ecx" \
    "xor eax,eax" \
    "mov bl,18h" \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_remap_fill = \
    "F1: mov bh,18h" \
    "F2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,30h" /* JC C1 */ \
    "shl cl,1" \
    "jc F3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,[ebp+eax]" \
    "rep stosb" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,45h" /* JMP C5 */ \
    "F3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,[ebp+eax]" \
    "F4: inc edi" \
    "stosb" \
    "loop F4" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,2dh" /* JMP C5 */ \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_remap_copy_in_place = \
    "C1: shl cl,1" \
    "jc C3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "C2: lodsb" \
    "mov al,[ebp+eax]" \
    "stosb" \
    "loop C2" \
    "or bh,bh" \
    "db 75h,0b2h" /* JNZ F2 */ \
    "db 0ebh,14h" /* JMP C5 */ \
    "C3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "C4: mov al,[edi]" \
    "mov al,[ebp+eax]" \
    "stosb" \
    "loop C4" \
    "or bh,bh" \
    "db 75h,9ch" /* JNZ F2 */ \
    "C5: add edi,edx" \
    "dec bl" \
    "db 75h,94h" /* JNZ F1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_remap(uint32 rle_stream, uint32 dst_buf,
                               uint32 stride, uint32 palette_remap)
{
    fd2_tile_blit_24x24_remap_setup();
    fd2_tile_blit_24x24_remap_fill();
    fd2_tile_blit_24x24_remap_copy_in_place();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_solid_color @ 0x4DDD7 (2 call sites)
 *
 * Draws a TILE_SIZE x TILE_SIZE (24x24) RLE sprite as a silhouette:
 * every pixel the sprite covers is written with one fill colour, and
 * the source pixel values are read past but never used. Called from
 * fd2_animate_status_effect_overlay_flicker (0x1C357) and from the
 * silhouette mode of fd2_paint_char_sprite_at_world_with_mode (0x1DB58).
 *
 * The fill colour is not a parameter of its own: it is the low byte of
 * the stride argument (0x4DDEB loads the stride into EAX and MOV AH,AL
 * keeps its low byte, which MOV AL,AH writes in every mode). The callers
 * that pass WORK_AREA_PITCH (0x1C8; the flicker at 0x1C350 and the
 * battle-turn callers through fd2_paint_char_sprite_at_world_with_mode)
 * therefore paint colour 0xC8, and fd2_animate_attack_hit_sequence,
 * which passes SCREEN_PITCH (0x140, pushed at 0x1EA4F), paints 0x40.
 * The fourth stack argument is never read: the body only reads
 * [EBP+8], [EBP+0Ch] and [EBP+10h]. Both callers push a value there
 * (0x1C34F, 0x1DB4E) and clear four arguments.
 *
 * The stream is a run of command bytes. Bits 7..6 select the operation
 * and bits 5..0 hold the run length minus 1 (len = 1..64):
 *   00 fill:         the next byte is skipped; len pixels are painted
 *   01 spaced fill:  the next byte is skipped; every other pixel is
 *                    painted: skip one, paint one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes are skipped; len pixels are
 *                    painted
 *   11 skip:         len pixels are left unchanged
 * The first pixel is at dst; at the end of a row the destination moves
 * on by stride - TILE_SIZE.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, reloaded with 24 at every row start, and a row ends
 * only when a command brings it to exactly 0 (OR BH,BH / JNZ after every
 * command, 0x4DE0B, 0x4DE21, 0x4DE38, 0x4DE47): a command that runs past
 * the end of the row wraps the count and the row goes on reading
 * commands. The row count is the 8-bit BL, always 24 rows (DEC BL / JNZ
 * at 0x4DE4D). The stride is used as a 32-bit value (0x4DDE3-0x4DDE6).
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, the byte registers BL and BH hold the row and column
 * counts and AH the fill colour, the command bits are shifted into the
 * carry flag and tested with JC, and the runs are written with REP STOSB,
 * STOSB and LOOP. WPP386 9.5a cannot produce that body from portable C,
 * and the instruction count is part of the drawing time of every
 * silhouette frame. So the default build keeps the whole body as
 * #pragma aux inline assembly that executes the original's instructions
 * one for one, with no stack probe; the portable C version, compiled only
 * with FD2_PORTABLE_C, is the readable form of the same body. The body
 * saves and restores EBX, ESI, EDI and EBP and changes EAX, ECX and EDX;
 * the declaration in gfx.h is #pragma aux ... modify [eax ebx ecx edx],
 * as for every hand-written function called from C. Nothing sets EAX
 * after the loops, so there is no return value.
 *
 * Args (cdecl):
 *   src             -- linear address of the RLE command stream
 *   dst             -- linear address of the sprite's top-left pixel
 *   color_or_stride -- bytes from one destination row to the next; its
 *                      low byte is also the fill colour
 *   unused_color    -- never read
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_solid_color(uint32 src, uint32 dst,
                                     uint32 color_or_stride, uint32 unused_color)
{
    const uint8 *stream;
    uint8 *dst_px;
    uint32 row_advance;
    uint8 color;
    uint8 rows_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint32 run_remain;

    (void)unused_color;
    stream = (const uint8 *)src;
    dst_px = (uint8 *)dst;
    row_advance = color_or_stride - TILE_SIZE;
    color = (uint8)color_or_stride;

    rows_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                stream++;
                run_remain = len;
                do {
                    *dst_px++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                stream++;
                run_remain = len;
                do {
                    dst_px++;
                    *dst_px++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    stream++;
                    *dst_px++ = color;
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst_px += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst_px += row_advance;
    } while (--rows_remain != 0);
}
#else
/* The body fits in one #pragma aux section. The three short forward JMPs
 * to the row end (0x4DE0F, 0x4DE25, 0x4DE3C), which the inline assembler
 * would encode as rel32, are written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_solid_color_body(void);

#pragma aux fd2_tile_blit_24x24_solid_color_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "sub edx,18h" \
    "xor ecx,ecx" \
    "mov eax,[ebp+10h]" \
    "mov ah,al" \
    "mov bl,18h" \
    "B1: mov bh,18h" \
    "B2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "jc B5" \
    "shl cl,1" \
    "jc B3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,ah" \
    "rep stosb" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,3ah" /* JMP B8 */ \
    "B3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,ah" \
    "B4: inc edi" \
    "stosb" \
    "loop B4" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,24h" /* JMP B8 */ \
    "B5: shl cl,1" \
    "jc B7" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "B6: lodsb" \
    "mov al,ah" \
    "stosb" \
    "loop B6" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,0dh" /* JMP B8 */ \
    "B7: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bh,cl" \
    "or bh,bh" \
    "jnz B2" \
    "B8: add edi,edx" \
    "dec bl" \
    "jnz B1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_solid_color(uint32 src, uint32 dst,
                                     uint32 color_or_stride, uint32 unused_color)
{
    fd2_tile_blit_24x24_solid_color_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_with_dialog_bg_fill @ 0x4DF4C (5 callers)
 *
 * Draws one TILE_SIZE x TILE_SIZE (24 x 24) character icon into the
 * portrait cells of the town menu list panel, with the transparent runs
 * painted in the panel background colour MENU_LIST_SCROLL_BG_COLOR
 * (0x49) instead of being left unchanged. The five callers draw the
 * cells of the list with it: fd2_render_chapter_intro_dialog_panels
 * (call at 0x2DC43), fd2_render_party_roster_grid (0x2EBAF),
 * fd2_render_party_roster_with_item_stat_preview (0x2ECBE),
 * fd2_render_promote_members_grid (0x30BFA) and
 * fd2_render_promote_candidates_grid (0x311AC). Each passes one of the
 * first three animation frames of a portrait cache slot
 * (data_fd2_portrait_sprite_cache, sprites of FDICON.B24), a destination
 * in the panel and SCREEN_PITCH. The panel's scroll functions clear the
 * rows they uncover to the same colour. fd2_tile_blit_24x24_passthrough
 * has the same first three operations and leaves the transparent runs
 * unchanged.
 *
 * rle_stream is the sprite: command bytes only, no header, TILE_SIZE
 * rows of TILE_SIZE pixels. A command byte holds the operation in bits
 * 7..6 and the run length minus 1 in bits 5..0 (len = 1..64):
 *   00 fill:         the next byte is written to len pixels
 *   01 spaced fill:  the next byte is written to every other pixel:
 *                    skip one, write one, len times (2 * len columns;
 *                    the skipped pixels keep their value)
 *   10 copy:         the next len bytes are written to len pixels
 *   11 background:   MENU_LIST_SCROLL_BG_COLOR is written to len pixels
 *                    (no stream bytes)
 * The first pixel is at dst_buf; at the end of a row the destination
 * moves on by stride - TILE_SIZE.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, set to TILE_SIZE at every row start (0x4DF62), and a
 * row ends only when a command brings it to exactly 0 (OR BH,BH / JNZ
 * after every command, 0x4DF79, 0x4DF8D, 0x4DFA0, 0x4DFB1): a command
 * that runs past the end of the row wraps it and the row goes on reading
 * commands. The row count is the 8-bit BL, set to TILE_SIZE once
 * (0x4DF60) and decremented after every row (0x4DFB7), so every call
 * draws TILE_SIZE rows. In frames 0..2 of every portrait of FDICON.B24,
 * the frames the callers draw, every row ends exactly at TILE_SIZE
 * columns.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, the command bits are shifted into the carry flag
 * and tested with JC, BL and BH are the row and column counters, and the
 * runs are written with REP STOSB, REP MOVSB, STOSB and LOOP. WPP386
 * 9.5a cannot produce that body from portable C, and the instruction
 * count is part of the drawing time of every redraw of the list panel's
 * icons. So the default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one, with
 * no stack probe; the portable C version, compiled only with
 * FD2_PORTABLE_C, is the readable form of the same body. The body saves
 * and restores EBX, ESI, EDI and EBP and changes EAX, ECX and EDX; the
 * declaration in gfx.h is #pragma aux ... modify [eax ebx ecx edx], as
 * for every hand-written function called from C. ECX is cleared once
 * (0x4DF5E) so that the runs counted in CL leave its upper bits 0; EAX
 * is never cleared and only AL is set. Nothing sets EAX after the loops
 * (AL holds the last command byte or pixel), so there is no return
 * value.
 *
 * Args (cdecl):
 *   rle_stream -- linear address of the sprite
 *   dst_buf    -- linear address of the sprite's top left pixel in the
 *                 destination buffer
 *   stride     -- bytes from one destination row to the next
 *                 (SCREEN_PITCH from every caller)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_with_dialog_bg_fill(uint32 rle_stream, uint32 dst_buf,
                                             uint32 stride)
{
    const uint8 *stream;
    uint8 *dst_p;
    uint32 row_advance;
    uint8 row_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)rle_stream;
    dst_p = (uint8 *)dst_buf;
    row_advance = stride - TILE_SIZE;

    row_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = *stream++;
                run_remain = len;
                do {
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = *stream++;
                run_remain = len;
                do {
                    dst_p++;
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst_p++ = *stream++;
                } while (--run_remain != 0);
                break;
            default:    /* background */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst_p++ = MENU_LIST_SCROLL_BG_COLOR;
                } while (--run_remain != 0);
                break;
            }
        } while (col_remain != 0);
        dst_p += row_advance;
        row_remain--;
    } while (row_remain != 0);
}
#else
/* The forward JMPs to the row end (0x4DF7D, 0x4DF91, 0x4DFA4), which the
 * inline assembler would encode as rel32, are written as db with the
 * original's short encoding. */
extern void fd2_tile_blit_24x24_with_dialog_bg_fill_body(void);

#pragma aux fd2_tile_blit_24x24_with_dialog_bg_fill_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "sub edx,18h" \
    "xor ecx,ecx" \
    "mov bl,18h" \
    "B1: mov bh,18h" \
    "B2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "jc B5" \
    "shl cl,1" \
    "jc B3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "rep stosb" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,36h" /* JMP B7 */ \
    "B3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "B4: inc edi" \
    "stosb" \
    "loop B4" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,22h" /* JMP B7 */ \
    "B5: shl cl,1" \
    "jc B6" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "rep movsb" \
    "or bh,bh" \
    "jnz B2" \
    "db 0ebh,0fh" /* JMP B7 */ \
    "B6: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "mov al,49h" \
    "rep stosb" \
    "or bh,bh" \
    "jnz B2" \
    "B7: add edi,edx" \
    "dec bl" \
    "jnz B1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_with_dialog_bg_fill(uint32 rle_stream, uint32 dst_buf,
                                             uint32 stride)
{
    fd2_tile_blit_24x24_with_dialog_bg_fill_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_with_remap_table @ 0x4DD52 (1 caller)
 *
 * Draws one TILE_SIZE x TILE_SIZE (24 x 24) battle tile image with every
 * painted pixel translated through a 256-byte palette remap table
 * (out = remap_table[source pixel]). The only caller,
 * fd2_blit_animated_tile_at_pos, redraws the tiles that cover the
 * characters; it uses this function for a tile inside the marked
 * movement range, with the palette remap table of the current
 * tile-animation frame, and fd2_tile_blit_24x24_passthrough for the
 * other tiles. fd2_tile_blit_24x24_remap, which
 * fd2_composite_battle_tile_map uses for the marked tiles, has the same
 * first three operations, but its skip operation remaps the pixels
 * already in the destination; here they are left unchanged, so the
 * character drawn under the tile shows through.
 *
 * src is a tile image of the tile sheet: command bytes only, no header,
 * TILE_SIZE rows of TILE_SIZE pixels. A command byte holds the operation
 * in bits 7..6 and the run length minus 1 in bits 5..0 (len = 1..64):
 *   00 fill:         the next byte, remapped, is written to len pixels
 *   01 spaced fill:  the next byte, remapped, is written to every other
 *                    pixel: skip one, write one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes, each remapped, are written to
 *                    len pixels
 *   11 skip:         len pixels are left unchanged
 * The first pixel is at dst; at the end of a row the destination moves
 * on by stride - TILE_SIZE.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, set to TILE_SIZE at every row start (0x4DD6D), and a
 * row ends only when a command brings it to exactly 0 (OR BH,BH / JNZ
 * after every command, 0x4DD88, 0x4DDA0, 0x4DDB9, 0x4DDC8): a command
 * that runs past the end of the row wraps it and the row goes on reading
 * commands. The row count is the 8-bit BL, set to TILE_SIZE once
 * (0x4DD6B) and decremented after every row (0x4DDCE), so every call
 * draws TILE_SIZE rows. Every row of the tile images in FDSHAP.DAT ends
 * exactly at TILE_SIZE columns.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, EBP is loaded with the remap table (0x4DD61) right
 * after the arguments are read, the command bits are shifted into the
 * carry flag and tested with JC, BL and BH are the row and column
 * counters, and the runs are written with REP STOSB, STOSB and LOOP.
 * WPP386 9.5a cannot produce that body from portable C, and the
 * instruction count is part of the drawing time of every battle frame
 * that redraws a tile over a character inside the movement range. So the
 * default build keeps the whole body as #pragma aux inline assembly that
 * executes the original's instructions one for one, with no stack probe;
 * the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The body saves and restores EBX, ESI,
 * EDI and EBP and changes EAX, ECX and EDX; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (it holds the
 * last command byte or pixel), so there is no return value.
 *
 * Args (cdecl):
 *   src         -- linear address of the tile image
 *   dst         -- linear address of the tile's top left pixel in the
 *                  destination buffer
 *   stride      -- bytes from one destination row to the next
 *                  (WORK_AREA_PITCH from the caller)
 *   remap_table -- linear address of the 256-byte palette remap table,
 *                  indexed by the source pixel
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_with_remap_table(uint32 src, uint32 dst,
                                          uint32 stride, uint32 remap_table)
{
    const uint8 *stream;
    const uint8 *remap;
    uint8 *dst_p;
    uint32 row_advance;
    uint8 row_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)src;
    dst_p = (uint8 *)dst;
    row_advance = stride - TILE_SIZE;
    remap = (const uint8 *)remap_table;

    row_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = remap[*stream++];
                run_remain = len;
                do {
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = remap[*stream++];
                run_remain = len;
                do {
                    dst_p++;
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst_p++ = remap[*stream++];
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst_p += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst_p += row_advance;
        row_remain--;
    } while (row_remain != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: read the arguments, then the row start with
 * the two fill operations, then the copy and skip operations with the row
 * end and the epilogue. The jumps between sections, and the short forward
 * JMP at 0x4DDBD that the inline assembler would encode as rel32, are
 * written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_with_remap_table_setup(void);
extern void fd2_tile_blit_24x24_with_remap_table_fill(void);
extern void fd2_tile_blit_24x24_with_remap_table_copy_skip(void);

#pragma aux fd2_tile_blit_24x24_with_remap_table_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov edx,[ebp+10h]" \
    "mov ebp,[ebp+14h]" \
    "sub edx,18h" \
    "xor ecx,ecx" \
    "xor eax,eax" \
    "mov bl,18h" \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_with_remap_table_fill = \
    "F1: mov bh,18h" \
    "F2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,30h" /* JC C1 */ \
    "shl cl,1" \
    "jc F3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,[ebp+eax]" \
    "rep stosb" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,3eh" /* JMP C4 */ \
    "F3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "mov al,[ebp+eax]" \
    "F4: inc edi" \
    "stosb" \
    "loop F4" \
    "or bh,bh" \
    "jnz F2" \
    "db 0ebh,26h" /* JMP C4 */ \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_with_remap_table_copy_skip = \
    "C1: shl cl,1" \
    "jc C3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "C2: lodsb" \
    "mov al,[ebp+eax]" \
    "stosb" \
    "loop C2" \
    "or bh,bh" \
    "db 75h,0b2h" /* JNZ F2 */ \
    "db 0ebh,0dh" /* JMP C4 */ \
    "C3: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bh,cl" \
    "or bh,bh" \
    "db 75h,0a3h" /* JNZ F2 */ \
    "C4: add edi,edx" \
    "dec bl" \
    "db 75h,9bh" /* JNZ F1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_with_remap_table(uint32 src, uint32 dst,
                                          uint32 stride, uint32 remap_table)
{
    fd2_tile_blit_24x24_with_remap_table_setup();
    fd2_tile_blit_24x24_with_remap_table_fill();
    fd2_tile_blit_24x24_with_remap_table_copy_skip();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tile_blit_24x24_dimmed_grayscale @ 0x4DE56 (2 callers)
 *
 * Draws a 24x24 run-encoded sprite into dst_buf with every painted pixel
 * recoloured into the fixed 8-colour palette ramp that starts at
 * DIMMED_TILE_RAMP_FIRST_COLOR (palette entries 0x18..0x1F):
 *
 *   out = (uint8)((src_pixel & (TINT_RAMP_COLOR_COUNT - 1))
 *                 + DIMMED_TILE_RAMP_FIRST_COLOR)
 *
 * This is fd2_tile_blit_24x24_with_tint_offset @ 0x4DC34 with the ramp
 * rotation fixed at 0 and the ramp start fixed at
 * DIMMED_TILE_RAMP_FIRST_COLOR: same stream syntax and same four
 * operations. Whether those palette entries are gray depends on the
 * palette loaded at run time. Both callers draw a sprite from the portrait
 * sprite cache in its dimmed form:
 *   - fd2_paint_char_sprite_at_world_pos @ 0x127E0 draws a battle map unit
 *     that has CHARFLAG_ACTED set this way (stride WORK_AREA_PITCH pushed
 *     at 0x12961) and the others with fd2_tile_blit_24x24_passthrough;
 *   - fd2_render_recruitment_select_screen @ 0x31E80 draws every portrait
 *     of the grid that is not picked this way (stride SCREEN_PITCH pushed
 *     at 0x31FEF) and the picked ones in full colour 3 rows lower.
 *
 * The stream is a sequence of command bytes. Bits 7..6 hold the operation
 * and bits 5..0 the run length minus 1 (len = 1..64):
 *   00 fill:         the next byte, recoloured, is written to len pixels
 *   01 spaced fill:  the next byte, recoloured, is written to every other
 *                    pixel: skip one, write one, len times (2 * len
 *                    columns; the skipped pixels keep their value)
 *   10 copy:         the next len bytes, each recoloured, are written to
 *                    len pixels
 *   11 skip:         len pixels are left unchanged
 * Each row starts with TILE_SIZE columns; when a command brings the count
 * to 0 the destination moves on by stride - TILE_SIZE to the next row,
 * and TILE_SIZE rows are drawn.
 *
 * Both loops test at the bottom and nothing is clipped. The column count
 * is the 8-bit BH, and a row ends only when a command brings it to
 * exactly 0 (OR BH,BH / JNZ after every command, 0x4DE8B, 0x4DEA3,
 * 0x4DEBC, 0x4DECB): a command that runs past the end of the row wraps
 * the count and the row goes on reading commands. The row count is the
 * 8-bit BL set once to TILE_SIZE (0x4DE6E, DEC BL / JNZ at 0x4DED1). All
 * 1680 sprites of FDICON.B24, the file the portrait sprite cache is read
 * from, end every row exactly at TILE_SIZE columns.
 *
 * Hand-written assembly in the original (no __CHK stack probe): LODSB
 * reads the stream, EBP is overwritten with the row advance (0x4DE62)
 * while the last argument is read, BL and BH are the row and column
 * counts, AH holds the ramp mask and DL the ramp start, the command bits
 * are shifted into the carry flag and tested with JC, and the runs are
 * written with REP STOSB, STOSB and LOOP. WPP386 9.5a cannot produce that
 * body from portable C, and the instruction count is part of the drawing
 * time of every battle frame that shows an acted unit. So the default
 * build keeps the whole body as #pragma aux inline assembly that executes
 * the original's instructions one for one, with no stack probe; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the readable
 * form of the same body. The body saves and restores EBX, ESI, EDI and
 * EBP and changes EAX, ECX and EDX; the declaration in gfx.h is
 * #pragma aux ... modify [eax ebx ecx edx], as for every hand-written
 * function called from C. Nothing sets EAX after the loops (AL holds the
 * last pixel, AH the ramp mask), so there is no return value.
 *
 * Args (cdecl):
 *   src     -- linear address of the first command byte
 *   dst     -- linear address of the sprite's top-left pixel
 *   stride  -- bytes from one destination row to the next
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_tile_blit_24x24_dimmed_grayscale(uint32 src, uint32 dst, uint32 stride)
{
    const uint8 *stream;
    uint8 *dst_p;
    uint32 row_advance;
    uint8 rows_remain;
    uint8 col_remain;
    uint8 cmd;
    uint8 len;
    uint8 color;
    uint32 run_remain;

    stream = (const uint8 *)src;
    dst_p = (uint8 *)dst;
    row_advance = stride - TILE_SIZE;

    rows_remain = TILE_SIZE;
    do {
        col_remain = TILE_SIZE;
        do {
            cmd = *stream++;
            len = (uint8)((cmd & 0x3F) + 1);
            switch (cmd >> 6) {
            case 0:     /* fill */
                col_remain -= len;
                color = (uint8)((*stream++ & (TINT_RAMP_COLOR_COUNT - 1)) + DIMMED_TILE_RAMP_FIRST_COLOR);
                run_remain = len;
                do {
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 1:     /* spaced fill */
                col_remain -= len;
                col_remain -= len;
                color = (uint8)((*stream++ & (TINT_RAMP_COLOR_COUNT - 1)) + DIMMED_TILE_RAMP_FIRST_COLOR);
                run_remain = len;
                do {
                    dst_p++;
                    *dst_p++ = color;
                } while (--run_remain != 0);
                break;
            case 2:     /* copy */
                col_remain -= len;
                run_remain = len;
                do {
                    *dst_p++ = (uint8)((*stream++ & (TINT_RAMP_COLOR_COUNT - 1)) + DIMMED_TILE_RAMP_FIRST_COLOR);
                } while (--run_remain != 0);
                break;
            default:    /* skip */
                dst_p += len;
                col_remain -= len;
                break;
            }
        } while (col_remain != 0);
        dst_p += row_advance;
    } while (--rows_remain != 0);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: read the arguments, then the row start with
 * the two fill operations, then the copy and skip operations with the row
 * end and the epilogue. The jumps between sections, and the short forward
 * JMP at 0x4DEC0 that the inline assembler would encode as rel32, are
 * written as db with the original's encoding. */
extern void fd2_tile_blit_24x24_dimmed_grayscale_setup(void);
extern void fd2_tile_blit_24x24_dimmed_grayscale_fill(void);
extern void fd2_tile_blit_24x24_dimmed_grayscale_copy_skip(void);

#pragma aux fd2_tile_blit_24x24_dimmed_grayscale_setup = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov esi,[ebp+8]" \
    "mov edi,[ebp+0ch]" \
    "mov ebp,[ebp+10h]" \
    "sub ebp,18h" \
    "xor ecx,ecx" \
    "mov ah,7" \
    "mov dl,18h" \
    "mov bl,18h" \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_dimmed_grayscale_fill = \
    "GF1: mov bh,18h" \
    "GF2: lodsb" \
    "mov cl,al" \
    "shl cl,1" \
    "db 72h,30h" /* JC GC1 */ \
    "shl cl,1" \
    "jc GF3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "lodsb" \
    "and al,ah" \
    "add al,dl" \
    "rep stosb" \
    "or bh,bh" \
    "jnz GF2" \
    "db 0ebh,3eh" /* JMP GC4 */ \
    "GF3: shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "sub bh,cl" \
    "lodsb" \
    "and al,ah" \
    "add al,dl" \
    "GF4: inc edi" \
    "stosb" \
    "loop GF4" \
    "or bh,bh" \
    "jnz GF2" \
    "db 0ebh,26h" /* JMP GC4 */ \
    modify [eax ecx edx];

#pragma aux fd2_tile_blit_24x24_dimmed_grayscale_copy_skip = \
    "GC1: shl cl,1" \
    "jc GC3" \
    "shr cl,2" \
    "inc cl" \
    "sub bh,cl" \
    "GC2: lodsb" \
    "and al,ah" \
    "add al,dl" \
    "stosb" \
    "loop GC2" \
    "or bh,bh" \
    "db 75h,0b2h" /* JNZ GF2 */ \
    "db 0ebh,0dh" /* JMP GC4 */ \
    "GC3: shr cl,2" \
    "inc cl" \
    "add edi,ecx" \
    "sub bh,cl" \
    "or bh,bh" \
    "db 75h,0a3h" /* JNZ GF2 */ \
    "GC4: add edi,ebp" \
    "dec bl" \
    "db 75h,9bh" /* JNZ GF1 */ \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_tile_blit_24x24_dimmed_grayscale(uint32 src, uint32 dst, uint32 stride)
{
    fd2_tile_blit_24x24_dimmed_grayscale_setup();
    fd2_tile_blit_24x24_dimmed_grayscale_fill();
    fd2_tile_blit_24x24_dimmed_grayscale_copy_skip();
}
#pragma on (check_stack)
#endif

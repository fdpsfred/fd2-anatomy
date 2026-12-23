/*
 * dialog.c — FD2 dialog-box sprite/overlay helpers.
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_cleanup_dialog_sprite_buffer @ 0x15E71
 *
 * Put a saved screen block back and release it. saved_block is a
 * saved_screen_block_header followed by width * height pixel bytes;
 * fd2_restore_screen_block_from_buffer copies the pixels to
 * dst + saved_block->offset, stride bytes per row, and then the block
 * is freed. dst and stride are the surface the block was saved from:
 * the screen, or the battle view in the work area.
 *
 * The blocks come from fd2_alloc_and_blit_indexed_sprite_chunk and
 * fd2_blit_indexed_sprite_with_alloc, which save what a sprite covers
 * before drawing it, and from the dialog band layers that
 * fd2_play_dialog_open_animation saves with
 * fd2_save_screen_block_to_buffer. Every block is a malloc block.
 *
 * In the original the tail at 0x15E94 (CALL free, ADD ESP 4, POP EBX,
 * RET) is also entered by a JMP from fd2_open_char_status_screen
 * (0x17D6A) and fd2_play_game_over_sequence (0x22EF1) to free a buffer
 * of their own; each rebuilt function has its own tail.
 * ---------------------------------------------------------------- */
void fd2_cleanup_dialog_sprite_buffer(saved_screen_block_header *saved_block, uint32 dst,
                                      uint32 stride)
{
    fd2_restore_screen_block_from_buffer((uint32)saved_block, dst, stride);
    free(saved_block);
}

/* ----------------------------------------------------------------
 * fd2_display_dialog_scene @ 0x15F84
 *
 * Draw one page of a text resource: text_base starts with a table of
 * int16 offsets, one per page, and page page_idx is a stream of int16
 * codes read until DIALOG_OP_END. A non-negative code is a glyph of
 * data_fd2_chinese_font_sheet, drawn at the output address with
 * fd2_blit_glyph_1bpp_with_outline in the three given palette indices;
 * the address then moves GLYPH_WIDTH bytes right. The negative codes
 * are enum dialog_op:
 *
 *   LINE_ADVANCE   start the next line: render_pos + render_pitch *
 *                  line_height * line number. In a speaker box whose
 *                  last line (PORTRAIT_DIALOG_TEXT_LAST_LINE) is in
 *                  use, the text is scrolled up one line first and the
 *                  line number stays on the last line.
 *   PAGE_BREAK     the same, then repaint the portrait of an open
 *                  speaker box, wait for a key and turn the portrait
 *                  animation back on.
 *   EMBED_LAST_ACTION_TEXT / EMBED_DROP_SWAP_TEXT
 *                  draw a page of data_fd2_all_game_text_ptr here by a
 *                  nested call and go on where it stopped.
 *   EMBED_NUMBER   draw data_fd2_dialog_last_action_value_param in
 *                  decimal; the digits are glyphs 0-9.
 *   SPEAKER_*      close the speaker box that is open (key wait
 *                  first), then open one at the top or the bottom of
 *                  the screen: the operand selects the speaker, the
 *                  portrait is the DATO.DAT picture of its form_id, the
 *                  box slides open from the speaker's tile
 *                  (fd2_play_dialog_open_animation), the portrait is
 *                  drawn (mirrored in the bottom box) and the text
 *                  restarts at the first line of the box.
 *
 * After every glyph and digit a pending key clears blink_flag for the
 * rest of the call, and fd2_portrait_blink_animation_step runs while
 * it is set: this paces the text, so a key makes the rest appear at
 * once. At DIALOG_OP_END an open speaker box is closed after a key
 * wait. Returns the output address reached, which the nested calls
 * continue from.
 *
 * text_base and render_pos are working variables as well: text_base is
 * advanced through the stream, and render_pos, the address of the
 * first line, is replaced when a speaker box opens.
 *
 * record is one register in the original (EDI). It holds the speaker's
 * runtime_char and then the portrait picture of the box just opened,
 * and is not initialised. DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID with the
 * operand 0x27 uses 0x27 as the picture number and does not load the
 * speaker (0x161A2-0x161AD), so the open animation starts from the two
 * bytes at whatever record still holds: the picture of the previous
 * box, or the caller's EDI. BY_CHAR_ID takes the speaker from
 * data_fd2_dialog_current_speaker_char_ptr, which
 * fd2_find_char_by_id_or_template sets; a character that is not found
 * gives box row 0, and fd2_play_dialog_open_animation then opens the
 * box in place.
 * ---------------------------------------------------------------- */
uint32 fd2_display_dialog_scene(uint32 text_base, uint32 page_idx,
                                uint32 render_pos, uint32 render_pitch,
                                uint32 /* enum dialog_text_color */ glyph_fill_color,
                                uint32 /* enum dialog_text_color */ glyph_outline_color,
                                uint32 /* enum dialog_text_bg */ glyph_bg_color, uint32 /* enum dialog_line_height */ line_height,
                                uint32 blink_flag)
{
    uint8  *record;         /* speaker record, then the portrait picture: see the header */
    uint32  next_op;
    int     code;
    uint32  pos;
    uint32  portrait;
    int     line;
    uint32  open_box;
    uint32  box_row;
    char    digits[12];
    uint8   digit_count;
    int     i;

    line = 0;
    open_box = 0;
    box_row = 0;
    pos = render_pos;
    text_base += *(int16 *)(text_base + page_idx * 2);

    while ((code = *(int16 *)text_base) != DIALOG_OP_END) {
        if (code == DIALOG_OP_LINE_ADVANCE) {
            if ((data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP ||
                 data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_BOTTOM) &&
                line == PORTRAIT_DIALOG_TEXT_LAST_LINE) {
                fd2_scroll_portrait_dialog_text_up_one_line();
                line--;
            }
            line++;
            pos = render_pos + render_pitch * line_height * line;
            text_base += sizeof(int16);
        } else if (code == DIALOG_OP_PAGE_BREAK) {
            if ((data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP ||
                 data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_BOTTOM) &&
                line == PORTRAIT_DIALOG_TEXT_LAST_LINE) {
                fd2_scroll_portrait_dialog_text_up_one_line();
                line--;
            }
            line++;
            pos = render_pos + render_pitch * line_height * line;
            text_base += sizeof(int16);
            if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP ||
                data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_BOTTOM) {
                fd2_paint_portrait_to_dialog_area(0);
            }
            fd2_wait_for_input_dialog_with_blink(1);
            blink_flag = 1;
        } else {
            next_op = text_base + sizeof(int16);
            if (code == DIALOG_OP_EMBED_LAST_ACTION_TEXT) {
                pos = fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                                               data_fd2_dialog_last_action_text_id_param, pos, render_pitch,
                                               DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                                               DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                text_base = next_op;
            } else if (code == DIALOG_OP_EMBED_DROP_SWAP_TEXT) {
                pos = fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                                               data_fd2_dialog_drop_swap_text_id_param, pos, render_pitch,
                                               DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                                               DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                text_base = next_op;
            } else if (code == DIALOG_OP_EMBED_NUMBER) {
                sprintf(digits, "%d", data_fd2_dialog_last_action_value_param);
                digit_count = (uint8)strlen(digits);
                for (i = 0; i < digit_count; i++) {
                    fd2_blit_glyph_1bpp_with_outline((uint32)data_fd2_chinese_font_sheet,
                                                     (uint32)((uint8)digits[i] - '0'), pos, render_pitch,
                                                     glyph_fill_color, glyph_outline_color, glyph_bg_color);
                    if (fd2_check_keyboard_buffer_nonempty() != 0)
                        blink_flag = 0;
                    if (blink_flag != 0)
                        fd2_portrait_blink_animation_step();
                    pos += GLYPH_WIDTH;
                }
                text_base += sizeof(int16);
            } else if (code == DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID) {
                if (open_box != 0) {
                    fd2_paint_portrait_to_dialog_area(0);
                    fd2_wait_for_input_dialog_with_blink(0);
                    fd2_close_dialog_panels_then_slide_out_to_cursor(open_box, box_row);
                }
                data_fd2_dialog_active_portrait_blit_offset = DIALOG_PORTRAIT_POS_TOP;
                portrait = *(uint16 *)(text_base + sizeof(int16));
                if (fd2_find_char_by_id_or_template(portrait) != CHAR_IDX_NONE)
                    box_row = DIALOG_FRAME_TOP_ROW;
                else
                    box_row = 0;
                if (portrait != 0x27) {
                    record = (uint8 *)data_fd2_dialog_current_speaker_char_ptr;
                    portrait = ((runtime_char *)record)->form_id;
                }
                data_fd2_portrait_sprite_buf_ptr =
                    (uint8 *)fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_dato_dat,
                                                   (uint32)data_fd2_portrait_sprite_buf_ptr, portrait);
                open_box = fd2_play_dialog_open_animation(((runtime_char *)record)->pos_x,
                                                          ((runtime_char *)record)->pos_y, box_row);
                record = data_fd2_portrait_sprite_buf_ptr;
                record += *record;
                fd2_dialog_sprite_blit_normal(SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset,
                                              (uint32)record, SCREEN_PITCH);
                blink_flag = 1;
                line = 0;
                render_pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
                pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
                text_base += 2 * sizeof(int16);
            } else if (code == DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID) {
                if (open_box != 0) {
                    fd2_paint_portrait_to_dialog_area(0);
                    fd2_wait_for_input_dialog_with_blink(0);
                    fd2_close_dialog_panels_then_slide_out_to_cursor(open_box, box_row);
                }
                data_fd2_dialog_active_portrait_blit_offset = DIALOG_PORTRAIT_POS_BOTTOM;
                portrait = *(uint16 *)(text_base + sizeof(int16));
                if (fd2_find_char_by_id_or_template(portrait) != CHAR_IDX_NONE)
                    box_row = DIALOG_FRAME_BOTTOM_ROW;
                else
                    box_row = 0;
                record = (uint8 *)data_fd2_dialog_current_speaker_char_ptr;
                portrait = ((runtime_char *)record)->form_id;
                data_fd2_portrait_sprite_buf_ptr =
                    (uint8 *)fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_dato_dat,
                                                   (uint32)data_fd2_portrait_sprite_buf_ptr, portrait);
                open_box = fd2_play_dialog_open_animation(((runtime_char *)record)->pos_x,
                                                          ((runtime_char *)record)->pos_y, box_row);
                record = data_fd2_portrait_sprite_buf_ptr;
                record += *record;
                fd2_dialog_sprite_blit_mirrored(SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset,
                                                (uint32)record, SCREEN_PITCH);
                blink_flag = 1;
                line = 0;
                render_pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
                pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
                text_base += 2 * sizeof(int16);
            } else if (code == DIALOG_OP_SPEAKER_TOP_BY_SLOT) {
                if (open_box != 0) {
                    fd2_paint_portrait_to_dialog_area(0);
                    fd2_wait_for_input_dialog_with_blink(0);
                    fd2_close_dialog_panels_then_slide_out_to_cursor(open_box, box_row);
                }
                data_fd2_dialog_active_portrait_blit_offset = DIALOG_PORTRAIT_POS_TOP;
                record = (uint8 *)(data_fd2_battle_runtime_char_array_ptr + *(uint16 *)(text_base + sizeof(int16)));
                portrait = ((runtime_char *)record)->form_id;
                box_row = DIALOG_FRAME_TOP_ROW;
                data_fd2_portrait_sprite_buf_ptr =
                    (uint8 *)fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_dato_dat,
                                                   (uint32)data_fd2_portrait_sprite_buf_ptr, portrait);
                open_box = fd2_play_dialog_open_animation(((runtime_char *)record)->pos_x,
                                                          ((runtime_char *)record)->pos_y, DIALOG_FRAME_TOP_ROW);
                record = data_fd2_portrait_sprite_buf_ptr;
                record += *record;
                fd2_dialog_sprite_blit_normal(SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset,
                                              (uint32)record, SCREEN_PITCH);
                blink_flag = 1;
                line = 0;
                render_pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
                pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
                text_base += 2 * sizeof(int16);
            } else if (code == DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT) {
                if (open_box != 0) {
                    fd2_paint_portrait_to_dialog_area(0);
                    fd2_wait_for_input_dialog_with_blink(0);
                    fd2_close_dialog_panels_then_slide_out_to_cursor(open_box, box_row);
                }
                data_fd2_dialog_active_portrait_blit_offset = DIALOG_PORTRAIT_POS_BOTTOM;
                record = (uint8 *)(data_fd2_battle_runtime_char_array_ptr + *(uint16 *)(text_base + sizeof(int16)));
                portrait = ((runtime_char *)record)->form_id;
                box_row = DIALOG_FRAME_BOTTOM_ROW;
                data_fd2_portrait_sprite_buf_ptr =
                    (uint8 *)fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_dato_dat,
                                                   (uint32)data_fd2_portrait_sprite_buf_ptr, portrait);
                open_box = fd2_play_dialog_open_animation(((runtime_char *)record)->pos_x,
                                                          ((runtime_char *)record)->pos_y, DIALOG_FRAME_BOTTOM_ROW);
                record = data_fd2_portrait_sprite_buf_ptr;
                record += *record;
                fd2_dialog_sprite_blit_mirrored(SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset,
                                                (uint32)record, SCREEN_PITCH);
                blink_flag = 1;
                line = 0;
                render_pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
                pos = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
                text_base += 2 * sizeof(int16);
            } else {
                fd2_blit_glyph_1bpp_with_outline((uint32)data_fd2_chinese_font_sheet, (uint32)code, pos, render_pitch,
                                                 glyph_fill_color, glyph_outline_color, glyph_bg_color);
                pos += GLYPH_WIDTH;
                text_base = next_op;
                if (fd2_check_keyboard_buffer_nonempty() != 0)
                    blink_flag = 0;
                if (blink_flag != 0)
                    fd2_portrait_blink_animation_step();
            }
        }
    }

    if (open_box != 0) {
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(0);
        fd2_close_dialog_panels_then_slide_out_to_cursor(open_box, box_row);
        data_fd2_dialog_active_portrait_blit_offset = 0;
    }
    return pos;
}

/* ----------------------------------------------------------------
 * fd2_portrait_blink_animation_step @ 0x164E8 (1 caller)
 *
 * One step of the talking-portrait mouth animation and of the text
 * typewriter. fd2_display_dialog_scene calls it after every glyph and
 * every embedded digit it draws, as long as no key has been pressed
 * (blink_flag still set).
 *
 * The subtick counter lets the mouth move only on every
 * PORTRAIT_BLINK_CALLS_PER_PHASE-th call. Then the phase advances
 * 0 -> 1 -> 2 -> 3 -> 0 and the portrait is repainted with mouth frame
 * 0, 1, 2 and 1 for those phases (phase 3 reuses frame 1). Every call plays the text tick SFX
 * once and waits one BIOS tick, which sets the typing speed.
 * ---------------------------------------------------------------- */
void fd2_portrait_blink_animation_step(void)
{
    uint32 mouth_frame;

    data_fd2_dialog_portrait_blink_subtick_counter++;
    if (data_fd2_dialog_portrait_blink_subtick_counter == PORTRAIT_BLINK_CALLS_PER_PHASE) {
        data_fd2_dialog_portrait_blink_frame_idx++;
        if (data_fd2_dialog_portrait_blink_frame_idx == PORTRAIT_BLINK_PHASE_COUNT) {
            data_fd2_dialog_portrait_blink_frame_idx = 0;
        }
        mouth_frame = data_fd2_dialog_portrait_blink_frame_idx;
        if (data_fd2_dialog_portrait_blink_frame_idx == PORTRAIT_BLINK_PHASE_COUNT - 1) {
            mouth_frame = 1; /* the last phase shows frame 1 again */
        }
        fd2_paint_portrait_to_dialog_area(mouth_frame);
        data_fd2_dialog_portrait_blink_subtick_counter = 0;
    }
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_TEXT_TICK,
                             1 /* play once */);
    fd2_wait_n_bios_ticks(1);
}

/* ----------------------------------------------------------------
 * fd2_play_dialog_open_animation @ 0x165AC
 *
 * Open a dialog box: fly the box marker from the speaker to the box,
 * then build the frame in five growing stages. Returns
 * data_fd2_dialog_frame_layer_save_buffer_ptrs, the handle
 * fd2_close_dialog_panels_then_slide_out_to_cursor takes.
 *
 * dst_origin is the screen row of the box. When it is not 0 the cursor
 * is first moved to the speaker's tile (pos_x, pos_y) with the cursor
 * overlay off, and sprite 0 of the UI sheet is drawn in steps + 1
 * places on the line from the cursor tile's pixel to (WIDE_PANEL_MARGIN,
 * dst_origin), 10 ms each, steps being the cursor's screen column plus
 * row; with the cursor in the top left tile there is no flight. When
 * dst_origin is 0 there is no cursor move and the row follows the
 * active portrait position: DIALOG_FRAME_TOP_ROW or
 * DIALOG_FRAME_BOTTOM_ROW, and 0 when neither is set.
 *
 * Each stage saves the dialog band under the box into its own buffer
 * and draws a frame of 4x2, 8x3, 12x4, 16x5 and finally
 * DIALOG_FRAME_COLS x DIALOG_FRAME_ROWS cells, 10 ms apart, so closing
 * the box can restore the stages in reverse. The keyboard buffer is
 * cleared during the flight and at the end.
 *
 * pos_x and pos_y are reused for the cursor tile's pixel after the
 * cursor move (0x165F2, 0x16600).
 * ---------------------------------------------------------------- */
uint32 fd2_play_dialog_open_animation(uint32 pos_x, uint32 pos_y, uint32 dst_origin)
{
    int steps;
    int step;
    int x;
    int y;
    int i;
    uint32 sprite;

    if (dst_origin != 0) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_tile_animated((int)pos_x, (int)pos_y);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        /* From here pos_x / pos_y are the cursor tile's screen pixel. */
        pos_x = data_fd2_battle_cursor_screen_x * TILE_SIZE + BATTLE_VIEW_SCREEN_X;
        pos_y = data_fd2_battle_cursor_screen_y * TILE_SIZE + BATTLE_VIEW_SCREEN_Y;
        steps = data_fd2_battle_cursor_screen_x + data_fd2_battle_cursor_screen_y;
        if (steps != 0) {
            for (step = 0; step <= steps; step++) {
                x = (int)pos_x - (int)(pos_x - WIDE_PANEL_MARGIN) * step / steps;
                y = (int)pos_y - (int)(pos_y - dst_origin) * step / steps;
                /* The sheet pointer is the right operand of the sum (0x16649-0x16653). */
                sprite = data_fd2_ui_anim_sprite_sheet_ptr;
                sprite = *(int16 *)(sprite + sizeof(tile_sheet_header)) + sprite;    /* offset of sprite 0 */
                data_fd2_dialog_frame_layer_save_buffer_ptrs[0] = (saved_screen_block_header *)
                    fd2_blit_indexed_sprite_with_alloc(sprite, SCREEN_BASE, SCREEN_PITCH, (uint32)x, (uint32)y);
                delay(10);
                fd2_clear_keyboard_buffer();
                fd2_cleanup_dialog_sprite_buffer(
                    data_fd2_dialog_frame_layer_save_buffer_ptrs[0], SCREEN_BASE, SCREEN_PITCH);
            }
        }
    } else {
        if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP)
            dst_origin = DIALOG_FRAME_TOP_ROW;
        else if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_BOTTOM)
            dst_origin = DIALOG_FRAME_BOTTOM_ROW;
    }

    for (i = 0; i < DIALOG_FRAME_LAYER_COUNT; i++)
        data_fd2_dialog_frame_layer_save_buffer_ptrs[i] =
            (saved_screen_block_header *)malloc(DIALOG_FRAME_LAYER_SAVE_SIZE);

    fd2_save_screen_block_to_buffer((uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs[0],
                                    WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE,
                                    dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN, SCREEN_PITCH);
    fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, dst_origin, 4, 2);
    delay(10);

    fd2_save_screen_block_to_buffer((uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs[1],
                                    WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE,
                                    dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN, SCREEN_PITCH);
    fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, dst_origin, 8, 3);
    delay(10);

    fd2_save_screen_block_to_buffer((uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs[2],
                                    WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE,
                                    dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN, SCREEN_PITCH);
    fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, dst_origin, 0xC, 4);
    delay(10);

    fd2_save_screen_block_to_buffer((uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs[3],
                                    WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE,
                                    dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN, SCREEN_PITCH);
    fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, dst_origin, 0x10, 5);
    delay(10);

    fd2_save_screen_block_to_buffer((uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs[4],
                                    WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE,
                                    dst_origin * SCREEN_PITCH + WIDE_PANEL_MARGIN, SCREEN_PITCH);
    fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, dst_origin,
                                      DIALOG_FRAME_COLS, DIALOG_FRAME_ROWS);

    fd2_clear_keyboard_buffer();
    return (uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs;
}

/* ----------------------------------------------------------------
 * fd2_close_dialog_panels_then_slide_out_to_cursor @ 0x16B43
 *
 * Close a dialog box opened by fd2_play_dialog_open_animation: take the
 * frame down stage by stage, then fly the box marker back to the
 * cursor tile.
 *
 * open_box is the value fd2_play_dialog_open_animation returned, the
 * address of the DIALOG_FRAME_LAYER_COUNT buffers it saved the dialog
 * band into before each frame stage. Layers 4 to 1 are restored to the
 * screen and freed from the last to the second, 10 ms apart, then
 * layer 0 without a pause, which gives back the screen as it was
 * before the box opened.
 *
 * box_row is the screen row of the box, the dst_origin the caller gave
 * the open animation. When it is not 0, sprite 0 of the UI sheet is
 * drawn in steps + 1 places on the line from (WIDE_PANEL_MARGIN,
 * box_row) to the cursor tile's pixel, 10 ms each, steps being the
 * cursor's screen column plus row: the open animation's flight in
 * reverse. With box_row 0 or the cursor in the top left tile there is
 * no flight. Entry 0 of open_box holds each place's save buffer, so it
 * is left pointing at the last, already freed, one.
 * ---------------------------------------------------------------- */
void fd2_close_dialog_panels_then_slide_out_to_cursor(uint32 open_box, uint32 box_row)
{
    saved_screen_block_header **layers;
    int layer;
    int end_x;
    int end_y;
    int steps;
    int step;
    int x;
    int y;
    uint32 sprite;

    layers = (saved_screen_block_header **)open_box;

    for (layer = DIALOG_FRAME_LAYER_COUNT - 1; layer > 0; layer--) {
        fd2_cleanup_dialog_sprite_buffer(layers[layer], SCREEN_BASE, SCREEN_PITCH);
        delay(10);
    }
    /* layer is 0 here: indexing with it reuses the address the loop test
       computed (0x16B7E-0x16B93). */
    fd2_cleanup_dialog_sprite_buffer(layers[layer], SCREEN_BASE, SCREEN_PITCH);

    if (box_row != 0) {
        /* The cursor tile's screen pixel, where the flight ends. */
        end_x = (int)(data_fd2_battle_cursor_screen_x * TILE_SIZE + BATTLE_VIEW_SCREEN_X);
        end_y = (int)(data_fd2_battle_cursor_screen_y * TILE_SIZE + BATTLE_VIEW_SCREEN_Y);
        steps = (int)(data_fd2_battle_cursor_screen_x + data_fd2_battle_cursor_screen_y);
        if (steps != 0) {
            for (step = 0; step <= steps; step++) {
                x = (int)WIDE_PANEL_MARGIN - ((int)WIDE_PANEL_MARGIN - end_x) * step / steps;
                y = (int)box_row - ((int)box_row - end_y) * step / steps;
                /* The sheet pointer is the left operand of the sum (0x16C0C-0x16C16). */
                sprite = data_fd2_ui_anim_sprite_sheet_ptr;
                sprite = sprite + *(int16 *)(sprite + sizeof(tile_sheet_header));    /* offset of sprite 0 */
                layers[0] = fd2_blit_indexed_sprite_with_alloc(sprite, SCREEN_BASE, SCREEN_PITCH,
                                                               (uint32)x, (uint32)y);
                delay(10);
                fd2_cleanup_dialog_sprite_buffer(layers[0], SCREEN_BASE, SCREEN_PITCH);
            }
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_assemble_dialog_frame_layered @ 0x168B6
 *
 * Draw a dialog frame with an interior of n_cols x n_rows 16x16 cells
 * into a buffer of the given pitch, its top left corner at column
 * col_offset, row row_offset. The frame is 3 bytes thick, so the
 * interior starts 3 columns and 3 rows in.
 *
 * Sprites of the UI sheet, enum ui_sprite: the four corners, the
 * first and last cell of each edge, the cells between them (n_cols - 2
 * on the top and bottom, n_rows - 2 on the left and right) and the
 * fill of every interior cell. The first and last cells are drawn even
 * when n_cols or n_rows is 1 and they coincide.
 * ---------------------------------------------------------------- */
void fd2_assemble_dialog_frame_layered(uint32 dst, uint32 pitch,
                                       uint32 col_offset, int row_offset,
                                       int n_cols, int n_rows)
{
    int    inner_cols;
    int    inner_rows;
    uint32 cell_pitch;
    int    border_pitch;
    uint32 origin;
    int    i;
    int    j;

    inner_cols = n_cols - 2;
    inner_rows = n_rows - 2;
    cell_pitch = pitch * 0x10;
    border_pitch = pitch * 3;
    origin = row_offset * pitch + dst;
    origin = col_offset + origin;

    /* The four outer corners. */
    fd2_blit_sheet_sprite_at_offset(origin, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_CORNER_TOP_LEFT);
    fd2_blit_sheet_sprite_at_offset(origin + 3 + n_cols * 0x10, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_CORNER_TOP_RIGHT);
    fd2_blit_sheet_sprite_at_offset(border_pitch + origin + cell_pitch * n_rows, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_CORNER_BOTTOM_LEFT);
    fd2_blit_sheet_sprite_at_offset(origin + 3 + n_cols * 0x10 + border_pitch + cell_pitch * n_rows, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_CORNER_BOTTOM_RIGHT);

    /* The first and last cell of the top and bottom edges. */
    fd2_blit_sheet_sprite_at_offset(origin + 3, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_TOP_FIRST);
    fd2_blit_sheet_sprite_at_offset(inner_cols * 0x10 + (origin + 0x13), pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_TOP_LAST);
    fd2_blit_sheet_sprite_at_offset(origin + 3 + border_pitch + cell_pitch * n_rows, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_BOTTOM_FIRST);
    fd2_blit_sheet_sprite_at_offset(inner_cols * 0x10 + (origin + 0x13) + border_pitch + cell_pitch * n_rows, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_BOTTOM_LAST);

    /* The first and last cell of the left and right edges. */
    fd2_blit_sheet_sprite_at_offset(border_pitch + origin, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_LEFT_FIRST);
    fd2_blit_sheet_sprite_at_offset(border_pitch + origin + 0x23 + inner_cols * 0x10, pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_RIGHT_FIRST);
    fd2_blit_sheet_sprite_at_offset(border_pitch + origin + cell_pitch * (inner_rows + 1), pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_LEFT_LAST);
    fd2_blit_sheet_sprite_at_offset(border_pitch + origin + 0x23 + inner_cols * 0x10 + cell_pitch * (inner_rows + 1), pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_RIGHT_LAST);

    /* The cells between them. */
    if (inner_cols > 0) {
        for (i = 0; i < inner_cols; i++) {
            fd2_blit_sheet_sprite_at_offset(origin + 0x13 + i * 0x10, pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_TOP);
            fd2_blit_sheet_sprite_at_offset(origin + 0x13 + i * 0x10 + cell_pitch * n_rows + border_pitch, pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_BOTTOM);
        }
    }
    if (inner_rows > 0) {
        for (i = 0; i < inner_rows; i++) {
            fd2_blit_sheet_sprite_at_offset(cell_pitch * (i + 1) + (border_pitch + origin), pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_LEFT);
            fd2_blit_sheet_sprite_at_offset(n_cols * 0x10 + (cell_pitch * (i + 1) + (border_pitch + origin)) + 3, pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_RIGHT);
        }
    }

    /* The fill of the n_cols x n_rows interior. */
    for (j = 0; j < n_rows; j++) {
        for (i = 0; i < n_cols; i++) {
            fd2_blit_sheet_sprite_at_offset(cell_pitch * j + (border_pitch + origin + i * 0x10 + 3), pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_FILL);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_backup_dialog_area_to_buffer @ 0x175A9
 *
 * Save the 3 x 3 battle tiles centred on the cursor tile from the work
 * area, so that fd2_restore_dialog_area_from_buffer can put them back.
 *
 * A backup left by an earlier call is freed first. The new buffer of
 * DIALOG_AREA_BACKUP_SIZE bytes is stored in
 * data_fd2_dialog_area_backup_buffer and written to without a check
 * for a failed allocation. The saved block starts one tile left of
 * and one tile above the cursor tile of the view
 * (data_fd2_battle_cursor_screen_x, data_fd2_battle_cursor_screen_y)
 * and is DIALOG_AREA_BACKUP_HEIGHT rows of DIALOG_AREA_BACKUP_WIDTH
 * bytes. Its rows are WORK_AREA_PITCH bytes apart in the work area and
 * follow one another without a gap in the buffer.
 *
 * fd2_open_settings_dialog_with_slide is the only caller. It takes the
 * backup once the battle scene is composed in the work area and before
 * it draws the four sliding dialog corners over these tiles; it and
 * fd2_close_settings_dialog_with_slide restore the tiles before every
 * frame of the slide.
 * ---------------------------------------------------------------- */
void fd2_backup_dialog_area_to_buffer(void)
{
    uint8 *src_row;
    int    row;

    if (data_fd2_dialog_area_backup_buffer != NULL) {
        free(data_fd2_dialog_area_backup_buffer);
    }
    data_fd2_dialog_area_backup_buffer = (uint8 *)malloc(DIALOG_AREA_BACKUP_SIZE);

    /* A row of tiles is TILE_SIZE pixel rows of the work area. */
    src_row = data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
              (data_fd2_battle_cursor_screen_x - 1) * TILE_SIZE +
              (data_fd2_battle_cursor_screen_y - 1) * (TILE_SIZE * WORK_AREA_PITCH);

    for (row = 0; row < DIALOG_AREA_BACKUP_HEIGHT; row++) {
        memmove(data_fd2_dialog_area_backup_buffer + row * DIALOG_AREA_BACKUP_WIDTH, src_row,
                DIALOG_AREA_BACKUP_WIDTH);
        src_row += WORK_AREA_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_scroll_portrait_dialog_text_up_one_line @ 0x16E24
 *
 * Scroll the text area of the open portrait dialog up by one text line
 * (DIALOG_LINE_HEIGHT = 19 pixel rows), directly on the VGA screen. The
 * callers use it when the text is already on the bottom line
 * (PORTRAIT_DIALOG_TEXT_LAST_LINE).
 *
 * data_fd2_dialog_active_portrait_blit_offset selects the text area: its
 * first text pixel is (15, 9) in the top box and (95, 119) in the bottom
 * box. With any other value (0 when no box is open, or the portrait
 * position of another screen) nothing is drawn.
 *
 * The 19 rows are moved in six passes: five of 3 rows, then one of 4.
 * Each pass moves PORTRAIT_DIALOG_TEXT_SCROLL_ROWS rows of
 * PORTRAIT_DIALOG_TEXT_WIDTH bytes and then fills the row below them with
 * DIALOG_TEXT_BG_COLOR. There is no wait between the passes, so the speed
 * of the scroll depends only on how fast the code runs.
 *
 * Two details of the original:
 *   - The moved rows start one pixel to the left of the text area
 *     (0x16E7D, 0x16E8B, 0x16ED3, 0x16EE1), the filled row does not
 *     (0x16EA2, 0x16EF8).
 *   - Only that one row is filled. The rows below it are read by the moves
 *     (up to 3 rows further down in the last pass) but never written.
 *
 * Args: none. Returns: nothing.
 * ---------------------------------------------------------------- */
void fd2_scroll_portrait_dialog_text_up_one_line(void)
{
    uint32 text_origin;     /* screen address of the first text pixel */
    int    pass;
    int    row;

    if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP ||
        data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_BOTTOM) {
        if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP) {
            text_origin = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
        } else {
            text_origin = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
        }

        /* five passes of 3 rows */
        for (pass = 0; pass < 5; pass++) {
            for (row = 0; row < PORTRAIT_DIALOG_TEXT_SCROLL_ROWS; row++) {
                memmove((void *)(row * SCREEN_PITCH + text_origin - 1),
                        (void *)((row + 3) * SCREEN_PITCH + text_origin - 1),
                        PORTRAIT_DIALOG_TEXT_WIDTH);
            }
            memset((void *)(text_origin + PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH),
                   DIALOG_TEXT_BG_COLOR, PORTRAIT_DIALOG_TEXT_WIDTH);
        }

        /* the remaining 4 of the 19 rows */
        for (row = 0; row < PORTRAIT_DIALOG_TEXT_SCROLL_ROWS; row++) {
            memmove((void *)(row * SCREEN_PITCH + text_origin - 1),
                    (void *)((row + 4) * SCREEN_PITCH + text_origin - 1),
                    PORTRAIT_DIALOG_TEXT_WIDTH);
        }
        memset((void *)(text_origin + PORTRAIT_DIALOG_TEXT_SCROLL_ROWS * SCREEN_PITCH),
               DIALOG_TEXT_BG_COLOR, PORTRAIT_DIALOG_TEXT_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_restore_dialog_area_from_buffer @ 0x17643
 *
 * Put the 3 x 3 battle tiles centred on the cursor tile back into the
 * work area, from the backup that fd2_backup_dialog_area_to_buffer
 * took.
 *
 * The block starts one tile left of and one tile above the cursor tile
 * of the view (data_fd2_battle_cursor_screen_x,
 * data_fd2_battle_cursor_screen_y) and is DIALOG_AREA_BACKUP_HEIGHT
 * rows of DIALOG_AREA_BACKUP_WIDTH bytes. Its rows follow one another
 * without a gap in data_fd2_dialog_area_backup_buffer and are
 * WORK_AREA_PITCH bytes apart in the work area. The position is
 * computed from the current cursor position, not from the one at the
 * time of the backup. The buffer is only read: it stays allocated, so
 * one backup can be restored any number of times.
 *
 * fd2_open_settings_dialog_with_slide and
 * fd2_close_settings_dialog_with_slide call it in every frame of the
 * slide, before they draw the four dialog corners at their next
 * position; the closing slide calls it once more after the last frame
 * to remove the corners from the work area.
 * ---------------------------------------------------------------- */
void fd2_restore_dialog_area_from_buffer(void)
{
    uint8 *dst_row;
    int    row;

    /* A row of tiles is TILE_SIZE pixel rows of the work area. */
    dst_row = data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
              (data_fd2_battle_cursor_screen_x - 1) * TILE_SIZE +
              (data_fd2_battle_cursor_screen_y - 1) * (TILE_SIZE * WORK_AREA_PITCH);

    for (row = 0; row < DIALOG_AREA_BACKUP_HEIGHT; row++) {
        memmove(dst_row, data_fd2_dialog_area_backup_buffer + row * DIALOG_AREA_BACKUP_WIDTH,
                DIALOG_AREA_BACKUP_WIDTH);
        dst_row += WORK_AREA_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_dialog_page_advance_collapse @ 0x197E5 (17 callers)
 *
 * Closes the yes/no prompt that fd2_dialog_yes_no_prompt_loop left on the
 * screen: the two option boxes slide together and disappear, leaving the
 * dialog band as it is in the prompt's screen copy. The callers run it right
 * after the prompt returns, whatever the answer was.
 *
 * In a battle (data_fd2_battle_tile_map_ptr above
 * BATTLE_TILE_MAP_DIALOG_ONLY) the battle scene is first redrawn once into
 * the work area.
 *
 * Closing: 4 frames with no tick wait. The boxes start 16 bytes to the left
 * and to the right of screen (248,168), the positions the opening ended at;
 * each frame moves both 4 bytes towards it, restores the dialog band of the
 * work area from data_fd2_ui_slide_composed_target_buf_ptr (the screen copy
 * taken by the prompt), draws frame 0 of each box and copies the battle view
 * of the work area to the screen. The last frame draws both boxes at
 * (248,168).
 *
 * Finally the dialog band of the screen copy is copied straight to the
 * screen, which removes the boxes.
 * ---------------------------------------------------------------- */
void fd2_animate_dialog_page_advance_collapse(void)
{
    /* Sprite groups of the two boxes; a struct so that the 8 bytes are
     * copied as a block (two MOVSD at 0x197FD). */
    struct prompt_box_groups { int32 group[DIALOG_CHOICE_COUNT]; } box_sprite;
    int32  box_shift[DIALOG_CHOICE_COUNT];  /* byte offset of each box from box_base */
    int    frame;
    int    i;
    uint8 *box_base;
    int32  sprite;

    box_sprite = *(const struct prompt_box_groups *)data_fd2_dialog_advance_collapse_template;
    box_base = data_fd2_graphics_work_area_ptr
             + PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 248, 168);
    box_shift[0] = -16;
    box_shift[1] = 16;

    /* The constant is cast so that the compare is unsigned (JBE at 0x19822). */
    if ((uint32)data_fd2_battle_tile_map_ptr > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY) {
        fd2_tick_chapter_palette_animation();
        fd2_composite_battle_tile_map(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
            data_fd2_battle_view_window_origin_x, data_fd2_battle_view_window_origin_y);
        fd2_composite_all_chars_overlay();
    }

    for (frame = 0; frame < 4; frame++) {
        box_shift[0] += 4;
        box_shift[1] -= 4;

        /* Dialog band (screen rows 0x70.., from column WIDE_PANEL_MARGIN)
         * back from the screen copy. */
        for (i = 0; i < (int)DIALOG_BAND_HEIGHT; i++) {
            memmove(data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 1)
                        + (i + 0x6C) * WORK_AREA_PITCH,
                    data_fd2_ui_slide_composed_target_buf_ptr
                        + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)
                        + i * SCREEN_PITCH,
                    WIDE_PANEL_WIDTH);
        }

        for (i = 0; i < (int)DIALOG_CHOICE_COUNT; i++) {
            /* Frame 0 of the group: entry group * 3 of the offset table at
             * the start of the sheet. The sheet address is added in a
             * second statement (MOV / ADD at 0x198AF-0x198B2). */
            sprite = *(int32 *)(data_fd2_menu_dialog_box_sprite_sheet_ptr
                                + box_sprite.group[i] * 0xC);
            sprite += (int32)data_fd2_menu_dialog_box_sprite_sheet_ptr;
            fd2_blit_sprite_with_stride_setup((uint32)(box_shift[i] + box_base),
                                              (uint32)sprite, WORK_AREA_PITCH);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    }

    /* The same band straight to the screen, without the boxes. */
    for (i = 0; i < (int)DIALOG_BAND_HEIGHT; i++) {
        memmove((void *)(i * SCREEN_PITCH
                         + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)),
                data_fd2_ui_slide_composed_target_buf_ptr + WIDE_PANEL_MARGIN
                    + (i + 0x70) * SCREEN_PITCH,
                WIDE_PANEL_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_dialog_yes_no_prompt_loop @ 0x19953 (17 callers)
 *
 * Yes/no prompt under an open speaker dialog: shows the two option boxes,
 * lets the player move between them and waits for a confirm or cancel key.
 * Returns DIALOG_PROMPT_CONFIRMED or DIALOG_PROMPT_CANCELLED; the chosen
 * box (enum dialog_choice) is left in data_fd2_ui_menu_cursor_idx, which
 * starts at DIALOG_CHOICE_YES. The caller closes the prompt with
 * fd2_animate_dialog_page_advance_collapse.
 *
 * Setup: the screen is copied to data_fd2_ui_slide_composed_target_buf_ptr
 * and from there, row by row, to the work area; in a battle
 * (data_fd2_battle_tile_map_ptr above BATTLE_TILE_MAP_DIALOG_ONLY) the
 * battle scene is redrawn over it.
 *
 * Opening: 4 frames with no tick wait. Both boxes start at screen (248,168);
 * each frame moves the left box 4 bytes left and the right box 4 bytes
 * right (ending 16 bytes apart on each side), restores the dialog band of
 * the work area from the screen copy, draws frame 0 of each box and copies
 * the battle view of the work area to the screen.
 *
 * Wait loop, until the BIOS keyboard buffer holds a key: one step each time
 * the BIOS tick word is 2 or more past the last step (or behind it):
 *   - data_fd2_dialog_blink_phase_oscillator counts 0..3;
 *   - in a battle the battle scene is redrawn;
 *   - eye blink of the speaker portrait in the screen copy (enum
 *     portrait_eye_blink_timing): when the countdown runs out the
 *     eyes-closed frame (frame 3) is drawn for one step, then frame 0 again
 *     and a new countdown is drawn from fd2_advance_rng_state. The portrait
 *     is drawn mirrored whenever data_fd2_battle_tile_map_ptr is not 0;
 *   - the work area is refreshed from the screen copy: the dialog band in a
 *     battle, the whole screen otherwise;
 *   - the two boxes are drawn, the chosen one with frame oscillator / 2
 *     (0, 0, 1, 1) and the other with frame 0, and the battle view of the
 *     work area is copied to the screen.
 *
 * Keys (INT 16h AH=10h, scancode in AH):
 *   keypad Enter / Insert / Enter / Space -> DIALOG_PROMPT_CONFIRMED
 *   Esc / Delete                          -> DIALOG_PROMPT_CANCELLED
 *   Left  -> DIALOG_CHOICE_YES,  Right -> DIALOG_CHOICE_NO
 *   any other key is dropped.
 * The oscillator is reset to 0 before returning.
 *
 * Frame 0 of the portrait is located with only the low byte of its entry in
 * the frame offset table (0x19B9F); frame 3 with the whole dword (0x19C07).
 * ---------------------------------------------------------------- */
int /* enum dialog_prompt_result */ fd2_dialog_yes_no_prompt_loop(void)
{
    /* Sprite groups of the two boxes; a struct so that the 8 bytes are
     * copied as a block (two MOVSD at 0x1996B). */
    struct prompt_box_groups { int32 group[DIALOG_CHOICE_COUNT]; } box_sprite;
    int32  box_shift[DIALOG_CHOICE_COUNT];  /* byte offset of each box from box_base */
    int    frame;
    uint8  eyes_closed;
    int    i;
    int    blink_countdown;
    uint8 *box_base;
    int    elapsed_ticks;
    int    sprite_idx;
    int32  sprite;
    uint8 *portrait_frame;
    int    scancode;

    box_sprite = *(const struct prompt_box_groups *)data_fd2_dialog_prompt_expand_template;
    eyes_closed = 0;
    data_fd2_ui_menu_cursor_idx = DIALOG_CHOICE_YES;
    blink_countdown = (int)fd2_advance_rng_state() % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS
                    + PORTRAIT_EYE_OPEN_BASE_STEPS;
    box_base = data_fd2_graphics_work_area_ptr
             + PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 248, 168);
    memmove(data_fd2_ui_slide_composed_target_buf_ptr, (void *)SCREEN_BASE, SCREEN_SIZE);
    box_shift[0] = 0;
    box_shift[1] = 0;

    /* The whole screen copy into the work area: screen row i is work area
     * row i - 4 of the battle view, from 4 bytes left of it. */
    for (i = 0; i < (int)SCREEN_HEIGHT; i++) {
        memmove(data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET - 4)
                    + (i - 4) * WORK_AREA_PITCH,
                data_fd2_ui_slide_composed_target_buf_ptr + i * SCREEN_PITCH,
                SCREEN_WIDTH);
    }

    /* The constant is cast so that the compare is unsigned (JBE at 0x19A10;
     * also 0x19B5D and 0x19C52 below). */
    if ((uint32)data_fd2_battle_tile_map_ptr > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY) {
        fd2_tick_chapter_palette_animation();
        fd2_composite_battle_tile_map(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
            data_fd2_battle_view_window_origin_x, data_fd2_battle_view_window_origin_y);
        fd2_composite_all_chars_overlay();
    }

    /* Opening: the boxes move apart, 4 frames with no wait between them. */
    for (frame = 0; frame < 4; frame++) {
        box_shift[0] -= 4;
        box_shift[1] += 4;

        /* Dialog band (screen rows 0x70.., from column WIDE_PANEL_MARGIN)
         * back from the screen copy. */
        for (i = 0; i < (int)DIALOG_BAND_HEIGHT; i++) {
            memmove(data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 1)
                        + (i + 0x6C) * WORK_AREA_PITCH,
                    data_fd2_ui_slide_composed_target_buf_ptr
                        + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)
                        + i * SCREEN_PITCH,
                    WIDE_PANEL_WIDTH);
        }

        for (i = 0; i < (int)DIALOG_CHOICE_COUNT; i++) {
            /* Frame 0 of the group: entry group * 3 of the offset table at
             * the start of the sheet. The sheet address is added in a
             * second statement (MOV / ADD at 0x19AA2-0x19AA5). */
            sprite = *(int32 *)(data_fd2_menu_dialog_box_sprite_sheet_ptr
                                + box_sprite.group[i] * 0xC);
            sprite += (int32)data_fd2_menu_dialog_box_sprite_sheet_ptr;
            fd2_blit_sprite_with_stride_setup((uint32)(box_shift[i] + box_base),
                                              (uint32)sprite, WORK_AREA_PITCH);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    }

    for (;;) {
        while (fd2_check_keyboard_buffer_nonempty() == 0) {
            fd2_update_palette_cycle_anim();

            /* One step every 2 ticks; also when the tick word is behind the latch. */
            elapsed_ticks = (int)(int16)BIOS_TICK_WORD
                          - (int)data_fd2_dialog_blink_phase_oscillator_tick_latch;
            if (elapsed_ticks < 2 && elapsed_ticks >= 0) {
                continue;
            }

            data_fd2_dialog_blink_phase_oscillator++;
            if (data_fd2_dialog_blink_phase_oscillator == 4) {
                data_fd2_dialog_blink_phase_oscillator = 0;
            }
            data_fd2_dialog_blink_phase_oscillator_tick_latch = (uint32)(int16)BIOS_TICK_WORD;

            if ((uint32)data_fd2_battle_tile_map_ptr > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY) {
                fd2_tick_chapter_palette_animation();
                fd2_composite_battle_tile_map(
                    (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                    WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                    data_fd2_battle_view_window_origin_x, data_fd2_battle_view_window_origin_y);
                fd2_composite_all_chars_overlay();
            }

            /* Eye blink of the portrait in the screen copy. The target is
             * written as pointer arithmetic inside each call: it is then
             * computed in each branch, as at 0x19BB3, 0x19BCC, 0x19C19 and
             * 0x19C32. */
            if (eyes_closed != 0) {
                /* Eyes open again: frame 0, located with the low byte of its
                 * table entry only (MOVZX at 0x19B9F). */
                portrait_frame = data_fd2_portrait_sprite_buf_ptr
                               + *data_fd2_portrait_sprite_buf_ptr;
                if (data_fd2_battle_tile_map_ptr != 0) {
                    fd2_dialog_sprite_blit_mirrored(
                        (uint32)(data_fd2_ui_slide_composed_target_buf_ptr
                                 + data_fd2_dialog_active_portrait_blit_offset),
                        (uint32)portrait_frame, SCREEN_PITCH);
                } else {
                    fd2_dialog_sprite_blit_normal(
                        (uint32)(data_fd2_ui_slide_composed_target_buf_ptr
                                 + data_fd2_dialog_active_portrait_blit_offset),
                        (uint32)portrait_frame, SCREEN_PITCH);
                }
                blink_countdown = (int)fd2_advance_rng_state() % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS
                                + PROMPT_EYE_REOPEN_BASE_STEPS;
                eyes_closed = 0;
            } else if (blink_countdown-- == 0) {
                /* Eyes closed: frame 3, the dword entry at +0xC. */
                portrait_frame = data_fd2_portrait_sprite_buf_ptr
                               + *(int32 *)(data_fd2_portrait_sprite_buf_ptr + 0xC);
                if (data_fd2_battle_tile_map_ptr != 0) {
                    fd2_dialog_sprite_blit_mirrored(
                        (uint32)(data_fd2_ui_slide_composed_target_buf_ptr
                                 + data_fd2_dialog_active_portrait_blit_offset),
                        (uint32)portrait_frame, SCREEN_PITCH);
                } else {
                    fd2_dialog_sprite_blit_normal(
                        (uint32)(data_fd2_ui_slide_composed_target_buf_ptr
                                 + data_fd2_dialog_active_portrait_blit_offset),
                        (uint32)portrait_frame, SCREEN_PITCH);
                }
                eyes_closed = 1;
            }

            /* Screen copy back into the work area: only the dialog band over
             * a battle scene, the whole screen otherwise. */
            if ((uint32)data_fd2_battle_tile_map_ptr > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY) {
                for (i = 0; i < (int)DIALOG_BAND_HEIGHT; i++) {
                    memmove(data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 1)
                                + (i + 0x6C) * WORK_AREA_PITCH,
                            data_fd2_ui_slide_composed_target_buf_ptr
                                + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)
                                + i * SCREEN_PITCH,
                            WIDE_PANEL_WIDTH);
                }
            } else {
                for (i = 0; i < (int)SCREEN_HEIGHT; i++) {
                    memmove(data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET - 4)
                                + (i - 4) * WORK_AREA_PITCH,
                            data_fd2_ui_slide_composed_target_buf_ptr + i * SCREEN_PITCH,
                            SCREEN_WIDTH);
                }
            }

            for (i = 0; i < (int)DIALOG_CHOICE_COUNT; i++) {
                /* Sprite group * 3 + frame; the chosen box alternates
                 * between frames 0 and 1. Loaded, then multiplied
                 * (0x19D0A-0x19D14); the oscillator is halved as a signed
                 * value (0x19D23-0x19D2A). */
                sprite_idx = box_sprite.group[i];
                sprite_idx *= 3;
                if (i == data_fd2_ui_menu_cursor_idx) {
                    sprite_idx += data_fd2_dialog_blink_phase_oscillator / 2;
                }
                sprite = ((int32 *)data_fd2_menu_dialog_box_sprite_sheet_ptr)[sprite_idx];
                sprite += (int32)data_fd2_menu_dialog_box_sprite_sheet_ptr; /* 0x19CEA-0x19CED */
                fd2_blit_sprite_with_stride_setup((uint32)(box_shift[i] + box_base),
                                                  (uint32)sprite, WORK_AREA_PITCH);
            }

            fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                               (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                               WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        }

        data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
        int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                     (union REGS *)&data_fd2_input_last_key_pressed);
        /* The scancode is compared from a local and the results are returned
         * as (int): with the global compared directly and the enum constants
         * returned uncast, WPP386 computes sprite_idx * 3 above in one
         * instruction fewer than 0x19D0A-0x19D14. */
        scancode = data_fd2_input_key_input_mode;
        if (scancode == SCANCODE_KEYPAD_ENTER
            || scancode == SCANCODE_INSERT
            || scancode == SCANCODE_ENTER
            || scancode == SCANCODE_SPACE) {
            data_fd2_dialog_blink_phase_oscillator = 0;
            return (int)DIALOG_PROMPT_CONFIRMED;
        }
        if (scancode == SCANCODE_ESC
            || scancode == SCANCODE_DELETE) {
            data_fd2_dialog_blink_phase_oscillator = 0;
            return (int)DIALOG_PROMPT_CANCELLED;
        }
        if (scancode == SCANCODE_LEFT) {
            data_fd2_ui_menu_cursor_idx = DIALOG_CHOICE_YES;
        } else if (scancode == SCANCODE_RIGHT) {
            data_fd2_ui_menu_cursor_idx = DIALOG_CHOICE_NO;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_scroll_static_bg_down_by_rows @ 0x24D22 (3 callers, 4 call sites)
 *
 * Scroll the forest background of CH24 down, or set how far it scrolls.
 *
 * rows: a nonzero value only sets the number of rows per scroll (its low
 *       byte is kept in data_fd2_graphics_static_bg_scroll_row_count, so a
 *       multiple of 0x100 would store 0) and returns. STATIC_BG_SCROLL_RUN
 *       scrolls the background once by the number set last; that number is
 *       not cleared, so every later scroll uses it again.
 *
 * One scroll moves every row of the BATTLE_VIEW_PITCH x BATTLE_VIEW_HEIGHT
 * image at data_fd2_graphics_static_bg_buffer_ptr down by the row count, and
 * the rows pushed off the bottom come back in at the top. The rows are moved
 * from the bottom up so that none is overwritten before it has been moved.
 *
 * fd2_composite_battle_tile_map scrolls once per BIOS tick change and
 * fd2_load_chapter_background_layers once after loading the image;
 * fd2_chapter_24_end sets the row count, 2..9 and then 10..14.
 *
 * The result of malloc is not checked, as in the original.
 * ---------------------------------------------------------------- */
void fd2_scroll_static_bg_down_by_rows(uint32 rows)
{
    uint8 *wrapped_rows;
    int row;

    if (rows != STATIC_BG_SCROLL_RUN) {
        data_fd2_graphics_static_bg_scroll_row_count = (uint8)rows;
        return;
    }

    /* save the bottom rows, which wrap around to the top */
    wrapped_rows = (uint8 *)malloc(data_fd2_graphics_static_bg_scroll_row_count * BATTLE_VIEW_PITCH);
    memmove(wrapped_rows,
            data_fd2_graphics_static_bg_buffer_ptr +
                (BATTLE_VIEW_HEIGHT - data_fd2_graphics_static_bg_scroll_row_count) * BATTLE_VIEW_PITCH,
            data_fd2_graphics_static_bg_scroll_row_count * BATTLE_VIEW_PITCH);

    /* The addresses are byte pointer arithmetic on the global itself: the
     * original loads the pointer into a register before adding it (0x24D74,
     * 0x24DA3), and pushes the length before computing them (0x24D98). */
    for (row = BATTLE_VIEW_HEIGHT - 1 - data_fd2_graphics_static_bg_scroll_row_count; row >= 0; row--) {
        memmove(data_fd2_graphics_static_bg_buffer_ptr + row * BATTLE_VIEW_PITCH +
                    data_fd2_graphics_static_bg_scroll_row_count * BATTLE_VIEW_PITCH,
                data_fd2_graphics_static_bg_buffer_ptr + row * BATTLE_VIEW_PITCH,
                BATTLE_VIEW_WIDTH);
    }

    memmove(data_fd2_graphics_static_bg_buffer_ptr, wrapped_rows,
            data_fd2_graphics_static_bg_scroll_row_count * BATTLE_VIEW_PITCH);
    free(wrapped_rows);
}

/* ----------------------------------------------------------------
 * fd2_close_intro_dialog_with_slide_out @ 0x2D31B (19 callers, 42 call sites)
 *
 * Close the bottom dialog band of the town and chapter-intro screens
 * (portrait dialogs, shop, save / load, party roster, revive, class
 * promotion) by sliding it down off the screen, then put the screen
 * back and release the three slide workspaces that the band's opener
 * allocated (fd2_dialog_open_speaker_portrait, fd2_open_shop_dialog_panel,
 * the roster / save-slot / promotion select loops and others).
 *
 *   1. Frames f = 1 .. DIALOG_SLIDE_OUT_FRAME_END - 1 (five frames): each
 *      one calls fd2_slide_panel_down_step with the band's top row at
 *      DIALOG_FRAME_BOTTOM_ROW + f * DIALOG_SLIDE_ROWS_PER_FRAME
 *      (rows 0x7D, 0x8A, 0x97, 0xA4, 0xB1; the callee clips at the
 *      bottom of the screen). Frame 0, the band at rest, is not drawn.
 *   2. Copy the background snapshot back to VGA memory, one whole
 *      screen.
 *   3. Free the animation accumulator, the background snapshot and the
 *      composed band image, in that order. The three pointers are not
 *      cleared and keep the freed addresses.
 *
 * fd2_close_battle_dialog_with_slide_out @ 0x196CB slides with the same
 * numbers but then recomposites the battle frame
 * (fd2_composite_battle_frame); this one does not.
 * ---------------------------------------------------------------- */
void fd2_close_intro_dialog_with_slide_out(void)
{
    int32 frame;

    for (frame = 1; frame < DIALOG_SLIDE_OUT_FRAME_END; frame++) {
        fd2_slide_panel_down_step(frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    memmove((void *)SCREEN_BASE, data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free(data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free(data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free(data_fd2_ui_slide_composed_target_buf_ptr);
}

/* ----------------------------------------------------------------
 * fd2_show_portrait_dialog_with_input @ 0x2C39B (1 caller)
 *
 * Show one speaker dialog of the game ending and wait for a key. The
 * sole caller is fd2_play_game_ending_cinematic, which uses it for the
 * closing conversations of the ending.
 *
 *   portrait_id  DATO.DAT portrait of the speaker, passed unchanged to
 *                fd2_dialog_open_speaker_portrait.
 *   page_idx     page of the current chapter text
 *                (data_fd2_current_chapter_text_ptr), passed unchanged
 *                to fd2_display_dialog_scene.
 *
 * Fixed sequence, no branches:
 *   1. Clear the keyboard buffer, open the speaker box with the
 *      portrait, clear the keyboard buffer again.
 *   2. Draw the page into the box on screen with blink_flag 1: the
 *      portrait animates between glyphs, which paces the text until a
 *      key is pressed.
 *   3. Paint portrait frame 0 back and wait for a key without the
 *      animated cursor; the returned scan code is not used.
 *   4. Slide the box out (fd2_close_intro_dialog_with_slide_out) and
 *      clear the keyboard buffer.
 * ---------------------------------------------------------------- */
void fd2_show_portrait_dialog_with_input(uint32 portrait_id, uint32 page_idx)
{
    fd2_clear_keyboard_buffer();
    fd2_dialog_open_speaker_portrait(portrait_id);
    fd2_clear_keyboard_buffer();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, page_idx,
                             PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 84, 119), SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);
    fd2_wait_for_input_dialog_with_blink(0);
    fd2_close_intro_dialog_with_slide_out();
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * data_fd2_graphics_static_bg_scroll_row_count @ 0x51A10
 *
 * Rows per scroll of the CH24 background, set and used by
 * fd2_scroll_static_bg_down_by_rows. It is not cleared after a scroll, so it
 * applies until the next value is set; the initial value 1 applies until
 * fd2_chapter_24_end sets another.
 * ---------------------------------------------------------------- */
uint8 data_fd2_graphics_static_bg_scroll_row_count = 1;

/* ----------------------------------------------------------------
 * data_fd2_dialog_portrait_blink_frame_idx @ 0x53A10
 *
 * Internal frame counter for the talking-portrait mouth animation in
 * fd2_portrait_blink_animation_step. Advanced once every 2 calls
 * (gated by the subtick divider at 0x53A14); cycles 0 -> 1 -> 2 -> 3
 * -> 0, with frame 3 collapsed to 1 when painted (visible sequence
 * 0/1/2/1). Accessed exclusively as dword ptr (INC / CMP ...,0x4 /
 * MOV ...,0 / MOV EAX,[...]) -> unsigned 32-bit. Pure runtime state:
 * relies on zero-initialization at startup (the 0..3 cycle is correct
 * only from initial 0); no static initializer.
 * ---------------------------------------------------------------- */
uint32 data_fd2_dialog_portrait_blink_frame_idx;

/* ----------------------------------------------------------------
 * data_fd2_dialog_portrait_blink_subtick_counter @ 0x53A14
 *
 * 2-call subtick divider gating the talking-portrait mouth animation
 * in fd2_portrait_blink_animation_step. Incremented every call; when
 * it reaches 2 the frame counter at 0x53A10 advances and it resets to
 * 0 (cycles 0/1 across calls, so the visible frame updates once per 2
 * calls). Accessed exclusively as dword ptr (INC [...] / CMP ...,0x2 /
 * MOV ...,0) -> unsigned 32-bit. Pure runtime state: relies on
 * zero-initialization at startup (first call INCs from 0); no static
 * initializer.
 * ---------------------------------------------------------------- */
uint32 data_fd2_dialog_portrait_blink_subtick_counter;

/* ----------------------------------------------------------------
 * data_fd2_dialog_frame_layer_save_buffer_ptrs @ 0x53A18
 *
 * 5-entry array of save-buffer pointers (saved_screen_block_header *[5], 20 bytes total),
 * one per assemble stage of the layered dialog frame. Populated at
 * runtime by fd2_play_dialog_open_animation: the open loop fills each
 * slot via malloc(0x682C) (asm: MOV [ESI*4 + 0x53A18], EAX, stride 4,
 * ESI = 0..4), then every slot is read back as a 32-bit pointer arg to
 * fd2_save_screen_block_to_buffer (slots 0x53A18 / 0x53A1C / 0x53A20 /
 * 0x53A24 / 0x53A28) to snapshot the band of screen each stage covers.
 * fd2_close_dialog_panels_then_slide_out_to_cursor later frees the buffers in
 * reverse-Z order to restore the screen when the dialog closes; the
 * array head address is returned to the caller as the restore handle.
 * Pure runtime state: every slot is written (malloc / blit result)
 * before it is read, so it relies on zero-initialization at startup;
 * no static initializer.
 * ---------------------------------------------------------------- */
saved_screen_block_header *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];

/* ----------------------------------------------------------------
 * data_fd2_dialog_area_backup_buffer @ 0x53A71
 *
 * Single heap pointer (uint8 *) for the dialog "save under" snapshot.
 * fd2_backup_dialog_area_to_buffer frees any prior buffer, then sets
 * this to malloc(0x1440) (a 0x48 x 0x48 = 5184-byte pixel patch) and
 * fills it row by row from the working framebuffer at the cursor
 * corner; fd2_restore_dialog_area_from_buffer reads it back as the
 * memmove source to repaint the hidden background when the dialog
 * closes. Accessed exclusively as dword ptr (CMP [...] ,0x0 / PUSH
 * dword ptr [...] to free / MOV [...] ,EAX from malloc / MOV EDX,
 * dword ptr [...] base) -> a 4-byte pointer. Pure runtime state:
 * first use is a write (the malloc store after a NULL check), so it
 * relies on zero-initialization at startup; no static initializer.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_dialog_area_backup_buffer;

/* ----------------------------------------------------------------
 * data_fd2_portrait_sprite_buf_ptr @ 0x53A85
 *
 * Single heap pointer (uint8 *) to the currently loaded portrait
 * sprite blob (a DATO.DAT resource). The dialog/status-screen open
 * paths reload it with the running pattern
 *   data_fd2_portrait_sprite_buf_ptr =
 *       fd2_load_dat_resource("DATO.DAT",
 *                             (uint32)data_fd2_portrait_sprite_buf_ptr,
 *                             portrait_id);
 * i.e. the prior pointer is handed back to the loader as the reusable
 * buffer and the fresh pointer is stored. Consumers then dereference
 * it as a byte buffer that starts with a table of 32-bit frame offsets from
 * its start (frame 3 is the eyes-closed frame); some readers take only the low
 * byte of entry 0, which equals the table size, to reach frame 0.
 * Accessed exclusively as dword ptr (asm: MOV [0x53A85],EAX from the
 * loader return; PUSH dword ptr [0x53A85] back into the loader; MOVZX
 * EBX,byte ptr [EAX] to read the low byte of entry 0) -> a 4-byte pointer.
 * Writers: fd2_display_dialog_scene, fd2_dialog_open_speaker_portrait,
 * fd2_render_status_screen_static_layout, fd2_run_equip_member_menu,
 * fd2_run_status_screen_member_menu, fd2_play_final_chapter_30_ending.
 * Pure runtime state: first use is the loader-return write, so it
 * relies on zero-initialization at startup; no static initializer.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_portrait_sprite_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_dialog_active_portrait_blit_offset @ 0x53C67
 *
 * Active dialog/portrait blit offset: a mode-13h (320x200) linear
 * pixel offset added to a framebuffer base (0xA0000 VRAM or a 64000-
 * byte composed-overlay workspace) to position the current portrait /
 * dialog panel. Also doubles as the active-dialog-mode selector that
 * readers test to pick a rendering path.
 *
 * Writers set it to one of a small set of slot offsets per scene:
 *   0x728  in-field NPC dialog slot      0x9017 status/wide slot
 *   0xC88  status-screen portrait slot   0x10BB/0x6AB/0xF63/0x576/
 *   0xE3C  five chapter-intro special-positioned portraits
 * and reset it to 0 on the dialog-close path (the "no active dialog"
 * sentinel that readers compare against, e.g. != 0x9017 / == 0x728).
 *
 * Accessed exclusively as dword ptr (asm: MOV dword ptr [0x53C67],imm
 * to set a slot; CMP dword ptr [0x53C67],0x728 / 0x9017 to branch;
 * ADD EAX,dword ptr [0x53C67] to bias the blit base) -> unsigned
 * 32-bit. The largest value 0x9017 (36887) exceeds a signed 16-bit
 * range, confirming a >=32-bit unsigned cell; tests round-trip a full
 * 0xABCD1234 through it. Pure runtime state: every scene writes a slot
 * (or 0) before the readers run, so it relies on zero-initialization
 * at startup; no static initializer.
 * ---------------------------------------------------------------- */
uint32 data_fd2_dialog_active_portrait_blit_offset;

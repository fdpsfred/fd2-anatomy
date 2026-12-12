/*
 * rndstat.c — dialog portrait / status-area rendering helpers
 */

#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_paint_portrait_to_dialog_area @ 0x16559 (30 callers)
 *
 * Draw frame `frame` of the speaker portrait at the current dialog portrait
 * position on the screen.
 *
 * data_fd2_portrait_sprite_buf_ptr holds the speaker's portrait sprites; it
 * starts with a table of dword offsets, one per frame, each relative to the
 * start of the buffer. Callers draw frame 0 or 3;
 * fd2_portrait_blink_animation_step paints frames 0, 1, 2 and 1 in turn.
 * fd2_text_dialog_typewriter_loop reads only the low byte of the frame 0
 * entry (0x19B9F); this function reads the whole dword (0x16579).
 *
 * data_fd2_dialog_active_portrait_blit_offset is the portrait position:
 *   DIALOG_PORTRAIT_POS_TOP     drawn as is, top left pixel at row 5,
 *                               column 232 (right side of the screen)
 *   DIALOG_PORTRAIT_POS_BOTTOM  drawn mirrored, the offset is the rightmost
 *                               column: row 115, column 87 (left side)
 * ---------------------------------------------------------------- */
void fd2_paint_portrait_to_dialog_area(uint32 frame)
{
    uint32 dst;
    uint32 sprite;

    dst = SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset;
    sprite = (uint32)data_fd2_portrait_sprite_buf_ptr
             + ((uint32 *)data_fd2_portrait_sprite_buf_ptr)[frame];

    /* Normal blit first: the original falls through to it and jumps to the
       mirrored one (JZ at 0x16588). */
    if (data_fd2_dialog_active_portrait_blit_offset != DIALOG_PORTRAIT_POS_BOTTOM)
        fd2_dialog_sprite_blit_normal(dst, sprite, SCREEN_PITCH);
    else
        fd2_dialog_sprite_blit_mirrored(dst, sprite, SCREEN_PITCH);
}

/* ----------------------------------------------------------------
 * fd2_render_horizontal_bar_segments @ 0x17d6f (1 caller)
 *
 * Render a 1-pixel-segmented horizontal HP/MP bar at dst_offset.
 * Each segment sprite is 1 pixel wide; the bar advances one pixel
 * per segment.
 *
 * filled_count == 0 -> fully empty bar:
 *   0x65 (101) empty-middle sprites (0x1D) at dst_offset+1 .. dst_offset+0x65,
 *   then empty right cap (0x1E) at dst_offset+0x66 (the offset the loop counter
 *   reaches; NOT dst_offset+filled_count, which would be +0 here).
 *
 * filled_count != 0 -> filled bar:
 *   left cap (sprite_base) at dst_offset,
 *   (filled_count-1) middle sprites (sprite_base+1) at dst_offset+1 ..,
 *   then right cap (sprite_base+2) at dst_offset+filled_count.
 *
 * All segment sprites come from the shared UI/anim sprite sheet
 * (data_fd2_ui_anim_sprite_sheet_ptr). Sprite base indices: 0x17 = HP bar
 * (red, caps 0x17/middle 0x18/cap 0x19), 0x1A = MP bar (blue, 0x1A/0x1B/0x1C);
 * 0x1D/0x1E are the empty-bar middle/right-cap sprites used when filled_count
 * is 0. (Ghidra mislabels the 4th param as dst_buf; it is sprite_base.)
 *
 * Cdecl, 4 stack params; void return. Mirrors the binary's shared-final-blit
 * control flow: the offset of the trailing cap (cap_offset) is the value left
 * in EAX by the last LEA inside whichever branch ran.
 * ---------------------------------------------------------------- */
void fd2_render_horizontal_bar_segments(uint32 dst_offset, uint32 dst_pitch,
                                        uint32 filled_count, uint32 sprite_base)
{
    uint32 cap_offset;
    uint32 empty_iter;
    uint32 filled_iter;
    uint32 final_sprite;

    cap_offset = 0;
    empty_iter = 0;
    if (filled_count == 0) {
        for (;;) {
            empty_iter = empty_iter + 1;
            cap_offset = dst_offset + empty_iter;
            if ((int32)empty_iter > (int)(STAT_BAR_FULL_SEGMENTS - 1)) {
                break;
            }
            fd2_blit_sheet_sprite_at_offset(cap_offset, dst_pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_BAR_EMPTY);
        }
        final_sprite = UI_SPRITE_BAR_EMPTY_END;
    } else {
        fd2_blit_sheet_sprite_at_offset(dst_offset, dst_pitch,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        sprite_base);
        for (filled_iter = 1;
             cap_offset = dst_offset + filled_iter,
                 (int32)filled_iter < (int32)filled_count;
             filled_iter = filled_iter + 1) {
            fd2_blit_sheet_sprite_at_offset(cap_offset, dst_pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            sprite_base + 1);
        }
        final_sprite = sprite_base + 2;
    }
    fd2_blit_sheet_sprite_at_offset(cap_offset, dst_pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr,
                                    final_sprite);
}

/* ----------------------------------------------------------------
 * fd2_render_status_screen_static_layout @ 0x17eef
 *
 * Draw the status screen of unit char_idx into overlay_buffer (a
 * SCREEN_PITCH surface): the portrait frame, the portrait loaded from
 * DATO.DAT by form_id, the two panel sprites of the UI sheet (its
 * offset entries at +0x56 and +0x5a: sprite 0x14, the right panel, and
 * sprite 0x15, the lower panel), then the unit's values through
 * fd2_render_full_char_stat_panel.
 *
 * It sets data_fd2_dialog_active_portrait_blit_offset to the portrait
 * position on this screen (column 8, row 10). One register holds the
 * three sprite addresses in turn (0x17F35, 0x17F6C, 0x17F8D).
 * ---------------------------------------------------------------- */
void fd2_render_status_screen_static_layout(uint32 char_idx, uint32 overlay_buffer)
{
    uint32 sprite;

    data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 8, 10);
    data_fd2_portrait_sprite_buf_ptr =
        (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_dato_dat,
            (uint32)data_fd2_portrait_sprite_buf_ptr,
            (uint32)data_fd2_battle_runtime_char_array_ptr[char_idx].form_id);

    sprite = (uint32)*data_fd2_portrait_sprite_buf_ptr
             + (uint32)data_fd2_portrait_sprite_buf_ptr;

    fd2_assemble_dialog_frame_layered(overlay_buffer, SCREEN_PITCH, 5, PORTRAIT_FRAME_TOP_ROW,
                                      PORTRAIT_FRAME_CELLS, PORTRAIT_FRAME_CELLS);

    fd2_dialog_sprite_blit_normal(
        overlay_buffer + data_fd2_dialog_active_portrait_blit_offset, sprite, SCREEN_PITCH);

    sprite = data_fd2_ui_anim_sprite_sheet_ptr;
    sprite += *(int32 *)(sprite + 0x56);
    fd2_dialog_sprite_blit_normal(
        overlay_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7), sprite, SCREEN_PITCH);

    sprite = data_fd2_ui_anim_sprite_sheet_ptr;
    sprite += *(int32 *)(sprite + 0x5a);
    fd2_dialog_sprite_blit_normal(
        overlay_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 5, 94), sprite, SCREEN_PITCH);

    fd2_render_full_char_stat_panel(char_idx, overlay_buffer);
}

/* ----------------------------------------------------------------
 * fd2_render_full_char_stat_panel @ 0x17fc0
 *
 * Draw the values of unit char_idx on the status screen in
 * overlay_buffer (a SCREEN_PITCH surface). Offsets from overlay_buffer:
 *
 *   +0x2A06  HP bar                  +0x41C6  MP bar
 *   +0x344B  HP, +0x3465 maximum HP  +0x4ACB  MP, +0x4AE5 maximum MP
 *            (fd2_render_number_red_when_full, 3 digits)
 *   +0x29DD  level   +0x379D  exp   +0x455D  move_range   (2 digits)
 *   +0x545D  ap      +0x635D  dp    (3 digits; the yellow digit set
 *            while status_turns[STATUS_AP_UP] / [STATUS_DP_UP] is not 0)
 *   +0x4535  base_dx (3 digits)
 *   +0x5435  hit     +0x6335  evade (3 digits; both yellow while
 *            status_turns[STATUS_DX_UP] is not 0)
 *   +0x10A3  name (text page char_id + 1)
 *   +0x1113  race name               +0x113B  job name
 *   +0x25E5  team flag: UI_SPRITE_TEAM_FLAG_ENEMY for TEAM_ENEMY,
 *            UI_SPRITE_TEAM_FLAG_ALLY for the other teams
 *   +0x55C2 + i * 0x23 (i = 0..2)  icon UI_SPRITE_STATUS_ICON_FIRST + i
 *            when status_turns[STATUS_POISON + i] is not 0
 * ---------------------------------------------------------------- */
void fd2_render_full_char_stat_panel(uint32 char_idx, uint32 overlay_buffer)
{
    runtime_char *rc;
    int32         hp_cur;
    int32         hp_max;
    int32         mp_cur;
    int32         mp_max;
    uint8         digits;       /* digit set: first sprite of the ten digits */
    int           team_flag;
    int           i;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];

    hp_cur = (int16)rc->hp_current;
    hp_max = (int16)rc->hp_max;
    mp_cur = (int16)rc->mp_current;
    mp_max = (int16)rc->mp_max;

    fd2_render_hp_or_mp_bar_proportional(overlay_buffer + 0x2a06, SCREEN_PITCH, UI_SPRITE_HP_BAR_START,
                                         (uint32)hp_cur, (uint32)hp_max);
    fd2_render_hp_or_mp_bar_proportional(overlay_buffer + 0x41c6, SCREEN_PITCH, UI_SPRITE_MP_BAR_START,
                                         (uint32)mp_cur, (uint32)mp_max);

    /* the maximum is compared with itself, so it is always drawn as "full" */
    fd2_render_number_red_when_full(overlay_buffer + 0x344b, SCREEN_PITCH,
                                    (uint32)hp_cur, (uint32)hp_max, 3);
    fd2_render_number_red_when_full(overlay_buffer + 0x3465, SCREEN_PITCH,
                                    (uint32)hp_max, (uint32)hp_max, 3);
    fd2_render_number_red_when_full(overlay_buffer + 0x4acb, SCREEN_PITCH,
                                    (uint32)mp_cur, (uint32)mp_max, 3);
    fd2_render_number_red_when_full(overlay_buffer + 0x4ae5, SCREEN_PITCH,
                                    (uint32)mp_max, (uint32)mp_max, 3);

    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x29dd, SCREEN_PITCH,
                                        rc->level, UI_SPRITE_DIGITS_GREEN, 2);
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x379d, SCREEN_PITCH,
                                        rc->exp, UI_SPRITE_DIGITS_GREEN, 2);
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x455d, SCREEN_PITCH,
                                        rc->move_range, UI_SPRITE_DIGITS_GREEN, 2);

    /* AP and DP turn yellow while their boost lasts */
    digits = (rc->status_turns[STATUS_AP_UP] == 0) ? UI_SPRITE_DIGITS_GREEN : UI_SPRITE_DIGITS_YELLOW;
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x545d, SCREEN_PITCH,
                                        (uint32)(int32)(int16)rc->ap, digits, 3);
    digits = (rc->status_turns[STATUS_DP_UP] == 0) ? UI_SPRITE_DIGITS_GREEN : UI_SPRITE_DIGITS_YELLOW;
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x635d, SCREEN_PITCH,
                                        (uint32)(int32)(int16)rc->dp, digits, 3);

    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x4535, SCREEN_PITCH,
                                        (uint32)(int32)rc->base_dx, UI_SPRITE_DIGITS_GREEN, 3);

    /* hit and evade share the DX boost */
    digits = (rc->status_turns[STATUS_DX_UP] == 0) ? UI_SPRITE_DIGITS_GREEN : UI_SPRITE_DIGITS_YELLOW;
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x5435, SCREEN_PITCH,
                                        (uint32)(int32)(int16)rc->hit, digits, 3);
    fd2_render_decimal_number_to_buffer(overlay_buffer + 0x6335, SCREEN_PITCH,
                                        (uint32)(int32)(int16)rc->evade, digits, 3);

    /* name, race and job */
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                             (uint32)rc->char_id + 1, overlay_buffer + 0x10a3,
                             SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                             (uint32)rc->race_id + GAME_TEXT_RACE_NAME_BASE,
                             overlay_buffer + 0x1113, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                             DIALOG_TEXT_BG_NONE, 0, 0);
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                             (uint32)rc->job_id + GAME_TEXT_JOB_NAME_BASE, overlay_buffer + 0x113b,
                             SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);

    team_flag = (int)UI_SPRITE_TEAM_FLAG_ALLY;
    if (rc->team == TEAM_ENEMY) {
        team_flag = (int)UI_SPRITE_TEAM_FLAG_ENEMY;
    }
    fd2_blit_sheet_sprite_at_offset(overlay_buffer + 0x25e5, SCREEN_PITCH,
                                    data_fd2_ui_anim_sprite_sheet_ptr, (uint32)team_flag);

    /* one icon each for poison, paralysis and the slot after them */
    for (i = 0; i < STATUS_SLOT_COUNT - STATUS_POISON; i++) {
        if (rc->status_turns[i + STATUS_POISON] == 0) {
            continue;
        }
        fd2_blit_sheet_sprite_at_offset(
            i * 0x23 + (overlay_buffer + 0x55c2), SCREEN_PITCH,
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)(i + UI_SPRITE_STATUS_ICON_FIRST));
    }
}

/* ----------------------------------------------------------------
 * fd2_paint_status_panel_layer_left @ 0x182ad (2 callers)
 *
 * Copy the LEFT status panel (86 rows x 86 bytes) from src_buffer into
 * dst_workspace, applying horizontal-shift clipping so the panel can be
 * drawn part-way off the left screen edge during the slide animation.
 *
 * x_offset is the signed horizontal destination shift (in pixels).
 * When x_offset < 0 the panel is being pushed off the left edge: the
 * copy is narrowed (row_bytes shrinks by |x_offset|), the source is
 * advanced by |x_offset| (src_x_skip) so the visible part stays aligned,
 * and the destination x is clamped to 0.
 *
 * Per-row layout (stride 0x140 = 320 px/row):
 *   dst = dst_workspace + 0x8C0 (row 8 * 0x140 + 0xC0) + x_offset + row*0x140
 *   src = src_buffer    + 0x8C5 (+5 px vs dst x; sister _right uses its
 *                                own x) + src_x_skip + row*0x140
 *
 * Callers: fd2_open_char_status_screen, fd2_render_status_screen_slide_frame
 * (the latter redraws the left panel each frame at the frame's x_offset).
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x20) stack-probe
 * prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_paint_status_panel_layer_left(uint32 x_offset, uint32 dst_workspace,
                                       uint32 src_buffer)
{
    uint32 row;
    uint32 src_x_skip;
    uint32 row_bytes;

    row_bytes = STATUS_PANEL_LEFT_WIDTH;
    src_x_skip = 0;
    if ((int32)x_offset < 0) {
        row_bytes = x_offset + STATUS_PANEL_LEFT_WIDTH;
        src_x_skip = -x_offset;
        x_offset = 0;
    }
    for (row = 0; (int32)row < (int)STATUS_PANEL_HEIGHT; row = row + 1) {
        memmove((void *)(row * 0x140 + dst_workspace + 0x8c0 + x_offset),
                (void *)(src_buffer + 0x8c5 + src_x_skip + row * 0x140),
                row_bytes);
    }
}

/* ----------------------------------------------------------------
 * fd2_paint_status_panel_layer_right @ 0x18312 (2 callers)
 *
 * Copy the RIGHT status panel (86 rows x 223 bytes) from src_buffer
 * into dst_workspace, applying VERTICAL-shift clipping so the panel
 * can be drawn part-way off the top screen edge during the slide
 * animation. (Sister of fd2_paint_status_panel_layer_left, which
 * shifts HORIZONTALLY.)
 *
 * y_offset is the signed vertical destination shift (in rows). When
 * y_offset < 0 the panel is being pushed off the top edge: the copy
 * is shortened (row_count shrinks by |y_offset|), the source row index
 * is advanced by |y_offset| (src_y_skip) so the visible part stays
 * aligned, and the destination row base is clamped to 0.
 *
 * Per-row layout (stride 0x140 = 320 px/row):
 *   dst = dst_workspace + 0x5C  + (y_offset   + row) * 0x140
 *   src = src_buffer    + 0x91C + (src_y_skip + row) * 0x140
 * Each row copies 0xDF (223) bytes. Src offset 0x91C = row 7 * 0x140 +
 * 0x5C: the right panel lives 7 rows below the source buffer head.
 *
 * Callers: fd2_open_char_status_screen, fd2_render_status_screen_slide_frame
 * (the latter redraws the right panel each frame at the frame's y_offset).
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x20) stack-probe
 * prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_paint_status_panel_layer_right(uint32 y_offset, uint32 dst_workspace,
                                        uint32 src_buffer)
{
    uint32 row;
    uint32 src_y_skip;
    uint32 row_count;

    row_count = STATUS_PANEL_HEIGHT;
    src_y_skip = 0;
    if ((int32)y_offset < 0) {
        row_count = y_offset + STATUS_PANEL_HEIGHT;
        src_y_skip = -y_offset;
        y_offset = 0;
    }
    for (row = 0; (int32)row < (int32)row_count; row = row + 1) {
        memmove((void *)(y_offset * 0x140 + dst_workspace + 0x5c + row * 0x140),
                (void *)(src_y_skip * 0x140 + src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7) + row * 0x140),
                STATUS_PANEL_RIGHT_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_inventory_item_grid @ 0x184c0
 *
 * Draw the items of unit char_idx into dst_buf (a SCREEN_PITCH
 * surface). Slots with SLOT_EMPTY are skipped and take no cell; item
 * number n among those drawn goes to column n / 4, row n & 3 (2 columns
 * of 4 cells; 0x18703-0x18731). A cell is 0x96 wide and 0x16 high: its
 * text origin is x = column * 0x96 + 0x2A, y = row * 0x16 + 0x67.
 *
 * Per item:
 *   - the box sprite by item type (weapon, armor, other; + UI_ITEM_BOX_EQUIPPED_OFFSET
 *     when the slot has SLOT_EQUIPPED) at x - 0x1D, y - 2;
 *   - the item name at (x, y), in DIALOG_TEXT_SELECTED_FILL_COLOR when
 *     the slot index equals highlight_slot (0x1853E-0x18549);
 *   - 4 rows below the name, a label sprite at x + 0x44 and a 3-digit
 *     number at x + 0x5D: UI_SPRITE_ICON_AP and ap for a weapon,
 *     UI_SPRITE_ICON_DP and dp for an armor, UI_SPRITE_ICON_HP or
 *     UI_SPRITE_ICON_MP and use_param for a consumable that heals HP or
 *     restores MP; any other item gets UI_SPRITE_VALUE_UNKNOWN at the
 *     label position and no number.
 * ---------------------------------------------------------------- */
void fd2_render_inventory_item_grid(uint32 char_idx, int highlight_slot,
                                    uint32 dst_buf)
{
    runtime_char      *rc;
    const item_effect *item;
    int                slot;
    int                shown;
    int                flags;
    int                item_id;
    int                col_x;
    int                row;
    int                box;
    int                color;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    shown = 0;

    for (slot = 0; slot < INVENTORY_SLOT_COUNT; slot++) {
        flags = ((inventory_slot *)((uint8 *)rc + slot * (int)sizeof(inventory_slot) + offsetof(runtime_char, inventory)))->flags;    /* slot offset first, member offset last: 0x186EA-0x186F4 */
        if (flags & (int)SLOT_EMPTY) {
            continue;
        }

        col_x = shown / 4 * 0x96 + 0x2a;
        row = (shown & 3) * 0x16 + 0x67;

        item_id = ((inventory_slot *)((uint8 *)rc + slot * (int)sizeof(inventory_slot) + offsetof(runtime_char, inventory)))->item_id;
        item = fd2_get_item_effect_entry(item_id);

        if (item->type < ITEM_TYPE_ARMOR_FIRST) {
            box = (int)UI_SPRITE_ITEM_BOX_WEAPON;
        } else if (item->type < ITEM_TYPE_CONSUMABLE) {
            box = (int)UI_SPRITE_ITEM_BOX_ARMOR;
        } else {
            box = (int)UI_SPRITE_ITEM_BOX_OTHER;
        }
        if (flags & (int)SLOT_EQUIPPED) {
            box += UI_ITEM_BOX_EQUIPPED_OFFSET;
        }
        fd2_blit_sheet_sprite_at_offset(
            dst_buf + col_x - 0x1d + (row - 2) * SCREEN_PITCH, SCREEN_PITCH,
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)box);

        color = (int)DIALOG_TEXT_FILL_COLOR;
        if (slot == highlight_slot) {
            color = (int)DIALOG_TEXT_SELECTED_FILL_COLOR;
        }
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, (uint32)(item_id + GAME_TEXT_ITEM_NAME_BASE),
            dst_buf + col_x + row * SCREEN_PITCH, SCREEN_PITCH, (uint32)color,
            DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);

        /* the value: a label icon and a 3-digit number 4 rows below the name */
        if (item->type < ITEM_TYPE_ARMOR_FIRST) {
            fd2_blit_sheet_sprite_at_offset(
                dst_buf + col_x + 0x44 + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_AP);
            fd2_render_decimal_number_to_buffer(
                dst_buf + col_x + 0x5d + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                (uint32)(int32)item->ap, UI_SPRITE_DIGITS_GREEN, 3);
        } else if (item->type < ITEM_TYPE_CONSUMABLE) {
            fd2_blit_sheet_sprite_at_offset(
                dst_buf + col_x + 0x44 + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_DP);
            fd2_render_decimal_number_to_buffer(
                dst_buf + col_x + 0x5d + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                (uint32)(int32)item->dp, UI_SPRITE_DIGITS_GREEN, 3);
        } else if (item->type == ITEM_TYPE_CONSUMABLE && item->use_effect == USE_EFFECT_HEAL_HP) {
            fd2_blit_sheet_sprite_at_offset(
                dst_buf + col_x + 0x44 + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_HP);
            fd2_render_decimal_number_to_buffer(
                dst_buf + col_x + 0x5d + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                (uint32)(int32)item->use_param, UI_SPRITE_DIGITS_GREEN, 3);
        } else if (item->type == ITEM_TYPE_CONSUMABLE && item->use_effect == USE_EFFECT_RESTORE_MP) {
            fd2_blit_sheet_sprite_at_offset(
                dst_buf + col_x + 0x44 + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_MP);
            fd2_render_decimal_number_to_buffer(
                dst_buf + col_x + 0x5d + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                (uint32)(int32)item->use_param, UI_SPRITE_DIGITS_GREEN, 3);
        } else {
            fd2_blit_indexed_sprite_rle(
                dst_buf + col_x + 0x44 + (row + 4) * SCREEN_PITCH, SCREEN_PITCH,
                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_VALUE_UNKNOWN);
        }

        shown++;
    }
}

/* ----------------------------------------------------------------
 * fd2_render_number_red_when_full @ 0x1875d (3 callers)
 *
 * Thin wrapper around fd2_render_decimal_number_to_buffer that picks the
 * digit color from the equality of current and max: when current == max
 * the value is drawn with the red "full" glow (color 0x1F), otherwise it
 * is drawn white (color 0x2A). The chosen color is forwarded as the color
 * (sprite-base) argument; current is passed through as the value to draw.
 *
 * Used by the HP/MP digit renderers to flag a "full" stat (current value
 * has reached its maximum) with the red glow.
 *
 * Cdecl, 5 stack params; void return. The binary's __CHK(0x18) stack-probe
 * prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_number_red_when_full(uint32 dst_off, uint32 pitch,
                                     uint32 current, uint32 max, uint32 digits)
{
    uint32 color;

    color = (current == max) ? UI_SPRITE_DIGITS_WHITE : UI_SPRITE_DIGITS_GREEN;
    fd2_render_decimal_number_to_buffer(dst_off, pitch, current, color, digits);
}

/* ----------------------------------------------------------------
 * fd2_render_hp_or_mp_bar_proportional @ 0x18795 (2 callers)
 *
 * Compute a proportional fill-segment count from (current / max) and
 * dispatch to fd2_render_horizontal_bar_segments to paint the bar.
 *
 *   max == 0      -> return without drawing (div-by-zero guard; an absent
 *                    stat draws no bar at all).
 *   current == 0  -> segments = 0 (fully empty bar).
 *   else          -> segments = (current * 0x65) / max + 1.
 *
 * 0x65 (= 101) is the maximum fillable segment count (reached when
 * current == max). The +1 guarantees a minimum 1-segment sliver for any
 * non-zero current, so "1 HP left" still shows a visible bar. The binary
 * does a SIGNED multiply+divide (IMUL / SAR EDX,0x1F / IDIV), so the
 * arithmetic is performed with signed 32-bit operands here to match.
 *
 * Callers: fd2_render_full_char_stat_panel (HP sprite_base 0x17, MP 0x1A)
 * and fd2_render_mini_char_status_panel.
 *
 * Cdecl, 5 stack params; void return. The binary's __CHK(0x14) stack-probe
 * prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_hp_or_mp_bar_proportional(uint32 dst_off, uint32 pitch,
                                          uint32 sprite_base, uint32 current,
                                          uint32 max)
{
    uint32 segments;

    if (max == 0) {
        return;
    }
    if (current == 0) {
        segments = 0;
    } else {
        segments = (uint32)(((int32)current * (int)(STAT_BAR_FULL_SEGMENTS - 1)) / (int32)max) + 1;
    }
    fd2_render_horizontal_bar_segments(dst_off, pitch, segments, sprite_base);
}

/* ----------------------------------------------------------------
 * fd2_render_decimal_number_to_buffer @ 0x187d6 (16 callers)
 *
 * Render the integer `value` as `digit_count` decimal digits into the
 * pixel buffer at `dst`, blitting one digit glyph sprite per column
 * (6 pixels apart) from the UI/anim sprite sheet, with overflow
 * placeholder glyphs.
 *
 *   value < 0                       -> clamp to 0 (signed test on value).
 *   digit_count == 3 && value > 999 -> blit single "MAX" glyph
 *                                      (sprite_base_idx + 10), return.
 *   digit_count == 2 && value >= 100-> blit single fixed "99+" glyph
 *                                      (sprite 0x5D, color-agnostic), return.
 *   otherwise                       -> zero-padded decimal, one glyph/column.
 *
 * Normal path: the binary copies the 6-byte format template
 * data_fd2_string_ui_render_decimal_format_template ("%0.5d") to a local
 * buffer and overwrites byte[3] ('5') with ('0' + digit_count), yielding
 * "%0.Nd"; sprintf renders N zero-padded digits, then each ASCII digit
 * digit_buf[i] selects sprite sprite_base_idx + (digit_buf[i] - '0').
 *
 * sprite_base_idx convention:
 *   0x2A = white digits, 0x77 = red (boosted), 0x1F = red (HP/MP full).
 * Sheet layout: sheet[base..base+9] = '0'..'9'; sheet[base+10] = "MAX".
 *
 * Cdecl, 5 stack params; void return. The binary's __CHK(0x40)
 * stack-probe prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_decimal_number_to_buffer(uint32 dst, uint32 stride,
                                         uint32 value, uint32 sprite_base_idx,
                                         uint32 digit_count)
{
    char fmt[8];
    char digit_buf[20];
    int32 i;

    if ((int32)value < 0) {
        value = 0;
    }

    if (digit_count == 3 && (int32)value > 999) {
        fd2_blit_indexed_sprite_rle(dst, stride,
                                      data_fd2_ui_anim_sprite_sheet_ptr,
                                      sprite_base_idx + UI_DIGIT_SET_OVERFLOW);
        return;
    }
    if (digit_count == 2 && (int32)value >= 100) {
        fd2_blit_indexed_sprite_rle(dst, stride,
                                      data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_TWO_DIGIT_OVERFLOW);
        return;
    }

    fmt[0] = data_fd2_string_ui_render_decimal_format_template[0];
    fmt[1] = data_fd2_string_ui_render_decimal_format_template[1];
    fmt[2] = data_fd2_string_ui_render_decimal_format_template[2];
    fmt[3] = (char)('0' + digit_count);
    fmt[4] = data_fd2_string_ui_render_decimal_format_template[4];
    fmt[5] = data_fd2_string_ui_render_decimal_format_template[5];
    sprintf(digit_buf, fmt, value);

    for (i = 0; i < (int32)digit_count; i++) {
        fd2_blit_indexed_sprite_rle(dst + (uint32)(i * (int)DECIMAL_DIGIT_ADVANCE), stride,
                                      data_fd2_ui_anim_sprite_sheet_ptr,
                                      sprite_base_idx +
                                          (uint32)(uint8)digit_buf[i] - '0');
    }
}

/* ----------------------------------------------------------------
 * fd2_render_mini_char_status_panel @ 0x18c6d (2 callers)
 *
 * Render the small "info" overlay panel for runtime_char[char_idx] into
 * buf (a `stride`-pitch surface): a background sprite, the HP and MP
 * proportional bars, the HP/MP current numbers (red glow when at max),
 * a 2-digit sleep/status indicator, and the character name label.
 *
 * Layout (offsets from buf, using stride = pitch):
 *
 *   +0                     background sprite (sheet + *(int*)(sheet+0x5E))
 *   +stride*0x16 + 0x15    HP bar (sprite base 0x17)
 *   +stride*0x1F + 0x15    MP bar (sprite base 0x1A)
 *   +stride*4    + 0x84    status_flags_block[0] (sleep indicator)
 *                          2-digit, red 0x1F font
 *   +stride*0x15 + 0x7E    HP current 3-digit (red when at max)
 *   +stride*0x1E + 0x7E    MP current 3-digit (red when at max)
 *   +stride*4    + 5       char name label (char_id + 1 into all_game_text)
 *
 * HP/MP word fields are read once up front and sign-extended (int16 ->
 * int32) before any dispatch, matching the binary's MOVSX reads. The
 * sleep indicator byte and char_id byte are zero-extended.
 *
 * Callers: fd2_wait_input_with_status_panel_repaint (target-select HP/MP
 * readout) and fd2_flash_char_hit_sprite.
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x44) stack-probe
 * prologue is compiler-generated and omitted here; its RET is reached via a
 * JMP into a shared register-restore epilogue, behaviourally a plain return.
 * ---------------------------------------------------------------- */
void fd2_render_mini_char_status_panel(uint32 buf, uint32 stride, uint32 char_idx)
{
    runtime_char *rc;
    int32         hp_cur;
    int32         hp_max;
    int32         mp_cur;
    int32         mp_max;
    uint32        bg_sprite;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];

    hp_cur = (int32)(int16)rc->hp_current;
    hp_max = (int32)(int16)rc->hp_max;
    mp_cur = (int32)(int16)rc->mp_current;
    mp_max = (int32)(int16)rc->mp_max;

    bg_sprite = data_fd2_ui_anim_sprite_sheet_ptr
                + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 0x5e);
    fd2_dialog_sprite_blit_normal(buf, bg_sprite, stride);

    fd2_render_hp_or_mp_bar_proportional(stride * 0x16 + buf + 0x15, stride, UI_SPRITE_HP_BAR_START,
                                         (uint32)hp_cur, (uint32)hp_max);
    fd2_render_hp_or_mp_bar_proportional(stride * 0x1f + buf + 0x15, stride, UI_SPRITE_MP_BAR_START,
                                         (uint32)mp_cur, (uint32)mp_max);

    fd2_render_decimal_number_to_buffer(buf + 0x84 + stride * 4, stride,
                                        rc->level, UI_SPRITE_DIGITS_WHITE, 2);

    fd2_render_number_red_when_full(stride * 0x15 + buf + 0x7e, stride,
                                    (uint32)hp_cur, (uint32)hp_max, 3);
    fd2_render_number_red_when_full(stride * 0x1e + buf + 0x7e, stride,
                                    (uint32)mp_cur, (uint32)mp_max, 3);

    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                             (uint32)rc->char_id + 1, buf + 5 + stride * 4,
                             stride, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
}

/* ----------------------------------------------------------------
 * fd2_render_terrain_info_hud_panel @ 0x1ACF3 (4 callers)
 *
 * Corner "terrain info" HUD panel. Drawn on every battle-UI repaint by
 * fd2_composite_battle_frame and the settings-dialog / wait-input repaint
 * paths; shows the tile under the cursor (terrain icon, MV / DEF modifiers)
 * and, if a unit stands there, that unit's portrait + HP.
 *
 * Gate: both HUD-enable flags must be set, else the panel is not drawn:
 *   data_fd2_ui_terrain_hud_user_enabled (0x51AAB)
 *   data_fd2_ui_play_active_flag         (0x51AAC)
 *
 * Auto-positioning (keeps the panel from covering the cursor); the chosen
 * column is latched in data_fd2_ui_terrain_hud_panel_offset:
 *   cursor_screen_y > 5  && cursor_screen_x < 3  -> right column (0xF2)
 *   cursor_screen_y > 5  && cursor_screen_x > 9  -> left  column (1)
 *   otherwise -> keep the previous latched column.
 *
 * panel_base = buf + stride * 0x9D + latched_offset.
 *
 * Layout @ panel_base:
 *   +0                  panel backdrop  (fd2_rle_blit_sprite)
 *                       src = anim sprite sheet + *(sheet + 0x20E)
 *   +stride*5 +6        24x24 terrain icon for the cursor tile
 *   +stride*8 +0x2B     MV  modifier glyph (signed)
 *   +stride*0x13 +0x2B  DEF modifier glyph (signed)
 *
 * The cursor tile's attribute word and its second attribute byte are read
 * into an 8-byte local via fd2_read_tile_attribute_at_pos:
 *   word[0] -> data_fd2_battle_scene_tile_gfx_ptr row index (terrain icon source)
 *   byte[5] -> index into the MV / DEF per-tile modifier tables
 *
 * If a non-hidden unit stands under the cursor
 *   (portrait_id != 0x79, and not an archetype-10 enemy):
 *     frame_mod = chapter ambient palette idx; if == 3 -> 1
 *     portrait src = portrait cache + *(cache + (frame_mod + cache_idx*0xC)*4)
 *     overwrite the terrain icon at +stride*5 +6 with the portrait
 *     HP / HP_max as 3 digits at +stride*0x15 +9 (red glow when full)
 *
 * Cdecl, 2 stack params; void return. The binary's __CHK(0x38) stack-probe
 * prologue is compiler-generated and omitted here; its RET is reached via a
 * JMP into a shared register-restore epilogue (behaviourally a plain return).
 * ---------------------------------------------------------------- */
void fd2_render_terrain_info_hud_panel(uint32 buf, uint32 stride)
{
    uint8         tile_attr[8];
    uint16        tile_attr_word;
    uint8         tile_attr2;
    uint32        panel_base;
    uint32        sprite_src;
    uint32        icon_src;
    int           char_idx;
    runtime_char *rc;
    uint32        frame_mod;
    uint32        portrait_src;

    if (data_fd2_ui_terrain_hud_user_enabled == 0
        || data_fd2_ui_play_active_flag == 0) {
        return;
    }

    if (data_fd2_battle_cursor_screen_y > (int)TERRAIN_HUD_CLEAR_ROW_LAST
        && data_fd2_battle_cursor_screen_x < (int)TERRAIN_HUD_LEFT_PANEL_COLS) {
        data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_RIGHT;
    } else if (data_fd2_battle_cursor_screen_y > (int)TERRAIN_HUD_CLEAR_ROW_LAST
               && data_fd2_battle_cursor_screen_x > (int)TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST) {
        data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_LEFT;
    }

    panel_base = buf + stride * 0x9d
               + data_fd2_ui_terrain_hud_panel_offset;

    sprite_src = data_fd2_ui_anim_sprite_sheet_ptr
               + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 0x20e);
    fd2_rle_blit_sprite(sprite_src, 0, 0, panel_base, (int32)stride,
                        RLE_PALETTE_OP_PASSTHROUGH);

    fd2_read_tile_attribute_at_pos(data_fd2_battle_cursor_world_x,
                                   data_fd2_battle_cursor_world_y,
                                   (tile_info *)tile_attr);
    tile_attr_word = *(uint16 *)tile_attr;
    tile_attr2 = tile_attr[5];

    icon_src = (uint32)data_fd2_battle_scene_tile_gfx_ptr
             + *(int32 *)((uint32)data_fd2_battle_scene_tile_gfx_ptr
                          + (uint32)tile_attr_word * 4 + 6);
    fd2_tile_blit_24x24_passthrough(icon_src, panel_base + stride * 5 + 6,
                                    stride);

    fd2_render_signed_modifier_with_icon(
        panel_base + stride * 8 + 0x2b, stride,
        (int32)data_fd2_battle_tile_attr_ap_modifier_table[tile_attr2]);
    fd2_render_signed_modifier_with_icon(
        panel_base + stride * 0x13 + 0x2b, stride,
        (int32)data_fd2_battle_tile_attr_dp_modifier_table[tile_attr2]);

    char_idx = fd2_find_char_at_cursor_pos();
    if (char_idx == CHAR_IDX_NONE) {
        return;
    }
    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    if (rc->form_id == UNIT_SWAMP_MONSTER) {
        return;
    }
    if (rc->race_id == RACE_DRAGON && rc->team == TEAM_NPC) {
        return;
    }

    frame_mod = data_fd2_graphics_chapter_ambient_palette_anim_idx;
    if (frame_mod == CHAR_SPRITE_FRAMES_PER_FACING) {
        frame_mod = 1;
    }
    portrait_src = (uint32)data_fd2_portrait_sprite_cache
                 + *(int32 *)((uint32)data_fd2_portrait_sprite_cache
                              + (frame_mod + (uint32)rc->sprite_slot * 0xc)
                                * 4);
    fd2_tile_blit_24x24_passthrough(portrait_src, panel_base + stride * 5 + 6,
                                    stride);
    fd2_render_number_red_when_full(panel_base + stride * 0x15 + 9, stride,
                                    (uint32)rc->hp_current,
                                    (uint32)rc->hp_max, 3);
}

/* ----------------------------------------------------------------
 * fd2_render_signed_modifier_with_icon @ 0x1AEB1 (1 caller)
 *
 * Render a small "+/-NN" signed-modifier display into the pixel buffer
 * at dst: a sign icon glyph, then the magnitude as a 2-digit red number.
 *
 *   modifier >= 0 -> sign icon sprite 0x83 (cyan "+"), value drawn as-is
 *   modifier <  0 -> sign icon sprite 0x84 (red  "-"); the value is abs()'d
 *                    so only its magnitude is rendered
 *
 * The sign icon is blitted via fd2_rle_blit_sprite from the UI/anim sprite
 * sheet: its sprite-stream pointer is sheet + *(int*)(sheet + 6 + idx*4)
 * (the same per-index offset-table indexing the rest of the HUD uses), at
 * dst (x=0, y=0 within the blit), pitch = stride, palette op 0xFFFFFFFF.
 * The 2-digit magnitude is then drawn 8 bytes to the right (dst + 8) in red
 * (color 0x1F) via fd2_render_decimal_number_to_buffer.
 *
 * Used by fd2_render_terrain_info_hud_panel for the terrain MV-cost /
 * DEF-bonus indicators in the tile info HUD.
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x20) stack-probe
 * prologue is compiler-generated and omitted here. The negative-branch
 * `modifier = abs(modifier)` matches the binary's abs() CALL whose EAX
 * result is stored back over the modifier argument.
 * ---------------------------------------------------------------- */
void fd2_render_signed_modifier_with_icon(uint32 dst, uint32 stride,
                                          int32 modifier)
{
    uint32 sign_sprite_idx;
    uint32 sprite_src;

    sign_sprite_idx = UI_SPRITE_SIGN_PLUS;
    if (modifier < 0) {
        sign_sprite_idx = UI_SPRITE_SIGN_MINUS;
        modifier = abs(modifier);
    }

    sprite_src = data_fd2_ui_anim_sprite_sheet_ptr
               + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 6
                            + sign_sprite_idx * 4);
    fd2_rle_blit_sprite(sprite_src, 0, 0, dst, (int32)stride, RLE_PALETTE_OP_PASSTHROUGH);

    fd2_render_decimal_number_to_buffer(dst + 8, stride, (uint32)modifier,
                                        UI_SPRITE_DIGITS_WHITE, 2);
}

/* ----------------------------------------------------------------
 * fd2_render_party_status_overview_content @ 0x1b41d
 *
 * Draw the army status overview onto dst_surface, whose row pitch is
 * stride. Position = dst_surface + x + stride * y:
 *
 *   (0x6D, 0x13)  UI_SPRITE_OVERVIEW_CHAPTER_TURN
 *   (0x4B, 0x25)  UI_SPRITE_OVERVIEW_CONDITIONS
 *   (0x4B, 0x9B)  UI_SPRITE_OVERVIEW_TEAM_COUNTS
 *   (0x81, 0xAC)  UI_SPRITE_OVERVIEW_GOLD
 *   (0x8F, 0x18)  chapter number (chapter id + 1), 2 digits
 *   (0xBC, 0x18)  turn counter, 3 digits
 *   (0x8C, 0xB0)  party gold, GOLD_DISPLAY_DIGITS digits
 *   (0x78, 0x9F)  units left on TEAM_ENEMY, (0xB6, 0x9F) on TEAM_PLAYER,
 *                 (0xE4, 0x9F) on TEAM_NPC, 2 digits each
 *   (0x50, 0x3D)  victory condition: text page chapter id * 2 +
 *                 GAME_TEXT_VICTORY_CONDITION_BASE
 *   (0x50, 0x74)  defeat condition: the page after it. In chapter 17
 *                 without CHAR_MITTI in the party the page is 2 lower,
 *                 the defeat condition of chapter 16 (0x1B5AC-0x1B5C3).
 * ---------------------------------------------------------------- */
void fd2_render_party_status_overview_content(uint32 dst_surface, uint32 stride)
{
    uint32 page;

    fd2_blit_indexed_sprite_rle(dst_surface + 0x6d + stride * 0x13, stride,
                                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_OVERVIEW_CHAPTER_TURN);
    fd2_blit_indexed_sprite_rle(dst_surface + 0x4b + stride * 0x25, stride,
                                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_OVERVIEW_CONDITIONS);
    fd2_blit_indexed_sprite_rle(dst_surface + 0x4b + stride * 0x9b, stride,
                                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_OVERVIEW_TEAM_COUNTS);
    fd2_blit_indexed_sprite_rle(dst_surface + 0x81 + stride * 0xac, stride,
                                data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_OVERVIEW_GOLD);

    fd2_render_decimal_number_to_buffer(
        dst_surface + 0x8f + stride * 0x18, stride,
        data_fd2_chapter_current_chapter_id + 1, UI_SPRITE_DIGITS_GREEN, 2);
    fd2_render_decimal_number_to_buffer(
        dst_surface + 0xbc + stride * 0x18, stride,
        data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);
    fd2_render_decimal_number_to_buffer(
        dst_surface + 0x8c + stride * 0xb0, stride,
        data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);

    /* units left on each team, in the order of the label sprite */
    fd2_render_decimal_number_to_buffer(
        dst_surface + 0x78 + stride * 0x9f, stride,
        (uint32)fd2_count_active_chars_for_team_filter(TEAM_ENEMY), UI_SPRITE_DIGITS_GREEN, 2);
    fd2_render_decimal_number_to_buffer(
        dst_surface + 0xb6 + stride * 0x9f, stride,
        (uint32)fd2_count_active_chars_for_team_filter(TEAM_PLAYER), UI_SPRITE_DIGITS_GREEN, 2);
    fd2_render_decimal_number_to_buffer(
        dst_surface + 0xe4 + stride * 0x9f, stride,
        (uint32)fd2_count_active_chars_for_team_filter(TEAM_NPC), UI_SPRITE_DIGITS_GREEN, 2);

    page = data_fd2_chapter_current_chapter_id * 2 + GAME_TEXT_VICTORY_CONDITION_BASE;
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, page,
                             dst_surface + 0x50 + stride * 0x3d, stride,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, DIALOG_LINE_HEIGHT, 0);

    /* chapter 17 without Mitti in the party shows the defeat condition of
     * chapter 16 */
    if (data_fd2_chapter_current_chapter_id == CH17) {
        if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {
            page -= 2;
        }
    }

    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, page + 1,
                             dst_surface + 0x50 + stride * 0x74, stride,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, DIALOG_LINE_HEIGHT, 0);
}

/* ----------------------------------------------------------------
 * fd2_render_chapter_status_panel_segments @ 0x1ff79 (1 caller)
 *
 * Render the chapter-overview status "tabs" (up to 3 segments). Each
 * segment is one indexed sprite blitted at a fixed framebuffer row offset
 * on the mode13h surface 0xA0000, via fd2_blit_indexed_sprite_rle (pitch
 * 0x140).
 *
 * Params:
 *   sheet         = source sprite sheet (caller's FDOTHER.DAT[7] clear-status
 *                   panel sprites)
 *   active_idx    = active segment index (0/1/2); pass any value outside
 *                   0..2 (e.g. -1) to render every segment INACTIVE — used by
 *                   the highlight-blink animation
 *   segment_count = total segment count (1, 2 or 3; matches the caller's
 *                   menu_options 1/2/3)
 *
 * Sprite index scheme (i = segment index): 2*i+1 = inactive, 2*i+2 = active.
 * The active segment is the one whose index equals active_idx.
 *   segment 0 @ 0xACD81  -> idx (active_idx==0 ? 2 : 1)
 *   segment 1 @ 0xAD8C1  -> idx (active_idx==1 ? 4 : 3)   [if count > 1]
 *   segment 2 @ 0xAE401  -> idx (active_idx==2 ? 6 : 5)   [if count > 2]
 * Row offsets are spaced 0xB40 apart (= 9 * 320 stride, ~9 scanlines/segment).
 *
 * Sole caller: fd2_title_attract_and_main_menu @ 0x1f894 (end-of-game menu).
 *
 * Cdecl, 3 stack params; void return. The active-segment test on active_idx
 * is an unsigned equality (== 0/1/2); the segment_count gates are signed
 * (> 1 / > 2), matching the binary's JNZ / JLE. The binary's __CHK(0x14)
 * stack-probe prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_chapter_status_panel_segments(uint32 sheet, uint32 active_idx,
                                              uint32 segment_count)
{
    uint32 sprite_idx;

    sprite_idx = TITLE_MENU_SPRITE_NEW_GAME;
    if (active_idx == 0) {
        sprite_idx = TITLE_MENU_SPRITE_NEW_GAME_SELECTED;
    }
    fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164), SCREEN_PITCH, sheet, sprite_idx);

    if (1 < (int32)segment_count) {
        sprite_idx = TITLE_MENU_SPRITE_LOAD_SLOT;
        if (active_idx == 1) {
            sprite_idx = TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED;
        }
        fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173), SCREEN_PITCH, sheet, sprite_idx);
    }

    if (2 < (int32)segment_count) {
        sprite_idx = TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE;
        if (active_idx == 2) {
            sprite_idx = TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED;
        }
        fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182), SCREEN_PITCH, sheet, sprite_idx);
    }
}

/* ----------------------------------------------------------------
 * Terrain-info HUD panel X-offset latch @ 0x51A0C.
 * Horizontal placement of the corner "terrain info" HUD panel,
 * relative to (panel_dst_base + render_stride*0x9D), so the panel
 * does not cover the cursor. fd2_render_terrain_info_hud_panel
 * latches it to 0xF2 (right side) when the cursor is top-left, to
 * 1 (left side) when the cursor is bottom-right, and otherwise
 * keeps the previous value.
 *
 * uint32: both writers use a 32-bit immediate store
 * (MOV dword ptr [0x51A0C], 0xF2 / 0x1) and the reader adds it with
 * a plain 32-bit load (ADD EBP, dword ptr [0x51A0C]); no sign idiom.
 * .object2 scalar with a non-zero static seed of 1 (the panel
 * defaults to the left position before the first latch write).
 * ---------------------------------------------------------------- */
uint32 data_fd2_ui_terrain_hud_panel_offset = TERRAIN_HUD_PANEL_X_LEFT; /* enum terrain_hud_panel_x */

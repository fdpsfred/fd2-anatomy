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
 * Draw an HP or MP bar of the status screens at dst_offset (pitch
 * dst_pitch). Every segment is a one-pixel-wide sprite of the UI sheet
 * (data_fd2_ui_anim_sprite_sheet_ptr), column `column` at dst_offset +
 * column.
 *
 * filled_count is the number of filled segments, from
 * fd2_render_hp_or_mp_bar_proportional (STAT_BAR_FULL_SEGMENTS for a full
 * value). sprite_base is the left end of the fill (UI_SPRITE_HP_BAR_START
 * or UI_SPRITE_MP_BAR_START); + 1 is the middle, + 2 the right end.
 *
 *   filled_count != 0  left end in column 0, middle in columns
 *                      1 .. filled_count - 1, right end in column
 *                      filled_count. The columns after it are not drawn.
 *   filled_count == 0  UI_SPRITE_BAR_EMPTY in columns
 *                      1 .. STAT_BAR_FULL_SEGMENTS - 1 and
 *                      UI_SPRITE_BAR_EMPTY_END in column
 *                      STAT_BAR_FULL_SEGMENTS; column 0 is not drawn.
 *
 * The filled middle loop has no upper bound: filled_count above
 * STAT_BAR_FULL_SEGMENTS draws past the bar (the caller passes at most
 * STAT_BAR_FULL_SEGMENTS while current <= max).
 * ---------------------------------------------------------------- */
void fd2_render_horizontal_bar_segments(uint32 dst_offset, uint32 dst_pitch,
                                        uint32 filled_count, uint32 sprite_base)
{
    int32 column;

    column = 0;
    if (filled_count != 0) {
        fd2_blit_sheet_sprite_at_offset(dst_offset, dst_pitch,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        sprite_base);
        for (column = 1; column < (int32)filled_count; column++) {
            fd2_blit_sheet_sprite_at_offset(dst_offset + column, dst_pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            sprite_base + 1);
        }
        fd2_blit_sheet_sprite_at_offset(dst_offset + column, dst_pitch,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        sprite_base + 2);
    } else if (filled_count != STAT_BAR_FULL_SEGMENTS) {
        /* Always true here (filled_count is 0), but the original tests it:
           CMP EBX,0x66 / JZ at 0x17DD2 (the compiler compares column, which
           is also 0). A plain else, or a test of column, emits no compare. */
        while (++column <= STAT_BAR_FULL_SEGMENTS - 1) {
            fd2_blit_sheet_sprite_at_offset(dst_offset + column, dst_pitch,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_BAR_EMPTY);
        }
        fd2_blit_sheet_sprite_at_offset(dst_offset + column, dst_pitch,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        UI_SPRITE_BAR_EMPTY_END);
    }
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
 *            (fd2_render_number_white_when_full, 3 digits)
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
    fd2_render_number_white_when_full(overlay_buffer + 0x344b, SCREEN_PITCH,
                                    (uint32)hp_cur, (uint32)hp_max, 3);
    fd2_render_number_white_when_full(overlay_buffer + 0x3465, SCREEN_PITCH,
                                    (uint32)hp_max, (uint32)hp_max, 3);
    fd2_render_number_white_when_full(overlay_buffer + 0x4acb, SCREEN_PITCH,
                                    (uint32)mp_cur, (uint32)mp_max, 3);
    fd2_render_number_white_when_full(overlay_buffer + 0x4ae5, SCREEN_PITCH,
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
 * fd2_render_number_white_when_full @ 0x1875d (3 callers)
 *
 * Draw current as a `digits`-digit number at dst_off (pitch `pitch`)
 * through fd2_render_decimal_number_to_buffer, in the white digit set
 * (UI_SPRITE_DIGITS_WHITE) when current equals max and in the green digit
 * set (UI_SPRITE_DIGITS_GREEN) otherwise. Colours are those of the
 * FDOTHER.DAT[0] base palette. max is only compared, never drawn.
 *
 * Callers: fd2_render_full_char_stat_panel and
 * fd2_render_mini_char_status_panel (HP and MP), and
 * fd2_render_terrain_info_hud_panel (HP), with the character's current
 * and maximum value and 3 digits, so a stat at its maximum shows white.
 * fd2_render_full_char_stat_panel also draws each maximum against itself,
 * which is therefore always white.
 *
 * Cdecl, 5 stack params; void return. The binary's __CHK(0x18) stack-probe
 * prologue is compiler-generated and omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_number_white_when_full(uint32 dst_off, uint32 pitch,
                                       uint32 current, uint32 max, uint32 digits)
{
    uint32 digit_set;

    digit_set = (current == max) ? UI_SPRITE_DIGITS_WHITE : UI_SPRITE_DIGITS_GREEN;
    fd2_render_decimal_number_to_buffer(dst_off, pitch, current, digit_set, digits);
}

/* ----------------------------------------------------------------
 * fd2_render_hp_or_mp_bar_proportional @ 0x18795 (2 callers)
 *
 * Draw an HP or MP bar at dst_off (pitch `pitch`) filled in proportion to
 * current / max, through fd2_render_horizontal_bar_segments. sprite_base is
 * UI_SPRITE_HP_BAR_START or UI_SPRITE_MP_BAR_START.
 *
 *   max == 0      nothing is drawn, not even the empty bar.
 *   current == 0  filled_count = 0: the empty bar.
 *   otherwise     filled_count = current * (STAT_BAR_FULL_SEGMENTS - 1)
 *                 / max + 1, a signed multiply and divide (IMUL, IDIV).
 *
 * current == max gives filled_count = STAT_BAR_FULL_SEGMENTS, a full bar;
 * the + 1 keeps at least one filled segment for any current from 1 up.
 * current is not limited to max: a larger current gives more than
 * STAT_BAR_FULL_SEGMENTS segments and the fill runs past the bar.
 *
 * Callers: fd2_render_full_char_stat_panel and
 * fd2_render_mini_char_status_panel, with the character's current and
 * maximum HP or MP.
 * ---------------------------------------------------------------- */
void fd2_render_hp_or_mp_bar_proportional(uint32 dst_off, uint32 pitch,
                                          uint32 sprite_base, uint32 current,
                                          uint32 max)
{
    uint32 filled_count;

    if (max == 0)
        return;
    if (current == 0)
        filled_count = 0;
    else
        filled_count = (uint32)(((int32)current * (int)(STAT_BAR_FULL_SEGMENTS - 1))
                                / (int32)max) + 1;
    fd2_render_horizontal_bar_segments(dst_off, pitch, filled_count, sprite_base);
}

/* ----------------------------------------------------------------
 * fd2_render_decimal_number_to_buffer @ 0x187d6 (16 callers)
 *
 * Draws value as digit_count zero-padded decimal digits from the UI sprite
 * sheet (data_fd2_ui_anim_sprite_sheet_ptr) into the buffer at the linear
 * address dst, whose rows are dst_pitch bytes apart. digit_set is the first
 * sprite of a digit set (UI_SPRITE_DIGITS_WHITE, _GREEN, _YELLOW): the sprite
 * of digit d is digit_set + d, and digit i is drawn
 * i * DECIMAL_DIGIT_ADVANCE pixels right of dst.
 *
 * A negative value is drawn as 0. A value that does not fit is drawn as a
 * single sprite at dst instead:
 *   digit_count 3, value above 999: the "???" of the digit set,
 *     digit_set + UI_DIGIT_SET_OVERFLOW;
 *   digit_count 2, value above 99: UI_SPRITE_TWO_DIGIT_OVERFLOW, the same
 *     green "??" whatever digit_set is.
 * Other digit counts have no overflow check. The digits are formatted with
 * sprintf and the format "%0.Nd", N = digit_count: the template
 * data_fd2_string_ui_render_decimal_format_template ("%0.5d") with its
 * precision digit replaced. A digit_count of 0 or less draws nothing.
 * ---------------------------------------------------------------- */
void fd2_render_decimal_number_to_buffer(uint32 dst, uint32 dst_pitch,
                                         int32 value, uint32 digit_set,
                                         int32 digit_count)
{
    /* A struct so that the 6 bytes of the template are copied as a block
     * (MOVSD, MOVSW at 0x187F8). */
    struct decimal_format { char text[6]; } format;
    char digits[20];
    int32 i;

    format = *(const struct decimal_format *)data_fd2_string_ui_render_decimal_format_template;
    if (value < 0) {
        value = 0;
    }

    if (digit_count == 3 && value > 999) {
        fd2_blit_indexed_sprite_rle(dst, dst_pitch, data_fd2_ui_anim_sprite_sheet_ptr,
                                    digit_set + UI_DIGIT_SET_OVERFLOW);
        return;
    }
    if (digit_count == 2 && value > 99) {
        fd2_blit_indexed_sprite_rle(dst, dst_pitch, data_fd2_ui_anim_sprite_sheet_ptr,
                                    UI_SPRITE_TWO_DIGIT_OVERFLOW);
        return;
    }

    format.text[3] = (char)('0' + digit_count);  /* the precision digit */
    sprintf(digits, format.text, value);

    for (i = 0; i < digit_count; i++) {
        fd2_blit_indexed_sprite_rle(dst + (uint32)(i * (int)DECIMAL_DIGIT_ADVANCE), dst_pitch,
                                    data_fd2_ui_anim_sprite_sheet_ptr,
                                    (uint8)digits[i] + digit_set - '0');
    }
}

/* ----------------------------------------------------------------
 * fd2_render_mini_char_status_panel @ 0x18c6d (2 callers)
 *
 * Draw the small status panel of runtime_char[char_idx] with its top-left
 * pixel at buf, in a buffer whose row pitch is stride: the panel backdrop,
 * the HP and MP bars, the level, the current HP and MP and the character
 * name.
 *
 * Contents, relative to buf (x in bytes, y in rows):
 *   (0, 0)        backdrop: entry 0x16 of the offset table that starts at
 *                 +6 of the UI sprite sheet data_fd2_ui_anim_sprite_sheet_ptr
 *                 (+0x5E), drawn by fd2_dialog_sprite_blit_normal
 *   (0x15, 0x16)  HP bar (UI_SPRITE_HP_BAR_START) and
 *   (0x15, 0x1F)  MP bar (UI_SPRITE_MP_BAR_START), filled in proportion to
 *                 current / max by fd2_render_hp_or_mp_bar_proportional
 *   (0x84, 4)     level, 2 digits in the white digit set
 *                 (UI_SPRITE_DIGITS_WHITE)
 *   (0x7E, 0x15)  current HP and
 *   (0x7E, 0x1E)  current MP, 3 digits each through
 *                 fd2_render_number_white_when_full: white at the maximum,
 *                 green below it
 *   (5, 4)        character name, FDTXT.DAT page char_id + 1 of
 *                 data_fd2_all_game_text_ptr, in the game text colours
 *
 * hp_current, hp_max, mp_current and mp_max are read once at entry and
 * sign-extended (MOVSX); level and char_id are zero-extended.
 *
 * Callers: fd2_wait_input_with_status_panel_repaint (the panel of the
 * selected unit while waiting for input) and fd2_flash_char_hit_sprite (the
 * panel of a unit that is hit).
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x44) stack-probe
 * prologue is compiler-generated and omitted here; its return jumps to the
 * register-restore epilogue it shares with fd2_walk_step_left (0x1317D).
 * ---------------------------------------------------------------- */
void fd2_render_mini_char_status_panel(uint32 buf, uint32 stride, uint32 char_idx)
{
    runtime_char *rc;
    int32         hp_cur;
    int32         hp_max;
    int32         mp_cur;
    int32         mp_max;
    uint32        backdrop_src;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];

    hp_cur = (int32)(int16)rc->hp_current;
    hp_max = (int32)(int16)rc->hp_max;
    mp_cur = (int32)(int16)rc->mp_current;
    mp_max = (int32)(int16)rc->mp_max;

    /* Offset-table entry 0x16 at +6 + 0x16 * 4 = +0x5E (0x18CB8). */
    backdrop_src = data_fd2_ui_anim_sprite_sheet_ptr
                   + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 0x5e);
    fd2_dialog_sprite_blit_normal(buf, backdrop_src, stride);

    /* The pixel addresses are written as sums in the order the binary adds
     * them, not as PIXEL_ADDR(buf, stride, x, y): that form gives a different
     * instruction sequence. The x offsets 0x15 (bars) and 0x7E (numbers) are
     * added to buf once and reused for both rows (EBX at 0x18CD8, EBP at
     * 0x18D34), and stride * 4 is computed once for the level and the name
     * (EBX at 0x18D0E). */
    fd2_render_hp_or_mp_bar_proportional(stride * 0x16 + buf + 0x15, stride,
                                         UI_SPRITE_HP_BAR_START,
                                         (uint32)hp_cur, (uint32)hp_max);
    fd2_render_hp_or_mp_bar_proportional(stride * 0x1f + buf + 0x15, stride,
                                         UI_SPRITE_MP_BAR_START,
                                         (uint32)mp_cur, (uint32)mp_max);

    fd2_render_decimal_number_to_buffer(buf + 0x84 + stride * 4, stride,
                                        rc->level, UI_SPRITE_DIGITS_WHITE, 2);

    fd2_render_number_white_when_full(stride * 0x15 + buf + 0x7e, stride,
                                      (uint32)hp_cur, (uint32)hp_max, 3);
    fd2_render_number_white_when_full(stride * 0x1e + buf + 0x7e, stride,
                                      (uint32)mp_cur, (uint32)mp_max, 3);

    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                             (uint32)rc->char_id + 1, buf + 5 + stride * 4,
                             stride, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                             DIALOG_TEXT_BG_NONE, 0, 0);
}

/* ----------------------------------------------------------------
 * fd2_render_terrain_info_hud_panel @ 0x1ACF3 (4 callers)
 *
 * Draw the terrain info panel of the battle view into the buffer whose
 * drawing origin is buf and whose row pitch is stride. The panel shows the
 * tile under the cursor (tile image, attack and defence modifiers of its
 * terrain class) and, when a unit stands there, the unit's map sprite and
 * HP. Called by fd2_composite_battle_frame,
 * fd2_open_settings_dialog_with_slide, fd2_wait_input_with_dialog_repaint
 * and fd2_wait_input_with_status_panel_repaint.
 *
 * Nothing is drawn unless both data_fd2_ui_terrain_hud_user_enabled (the
 * player's option) and data_fd2_ui_play_active_flag are set.
 *
 * Placement (enum terrain_hud_cursor_zone): the panel stays where it was
 * (data_fd2_ui_terrain_hud_panel_offset) unless the cursor is below tile
 * row TERRAIN_HUD_CLEAR_ROW_LAST and
 *   left of column TERRAIN_HUD_LEFT_PANEL_COLS -> TERRAIN_HUD_PANEL_X_RIGHT
 *   right of TERRAIN_HUD_RIGHT_PANEL_CLEAR_COL_LAST -> TERRAIN_HUD_PANEL_X_LEFT
 * The panel's top-left pixel is buf + stride * 0x9D + that x offset.
 *
 * Contents, relative to the panel's top-left pixel (x in bytes, y in rows):
 *   (0, 0)      backdrop: UI_SPRITE_TERRAIN_HUD_PANEL from the UI sprite
 *               sheet data_fd2_ui_anim_sprite_sheet_ptr
 *   (6, 5)      image of the cursor tile's tile id, from the tile sheet
 *               data_fd2_battle_scene_tile_gfx_ptr (24x24)
 *   (0x2B, 8)   attack modifier of the tile's terrain class
 *               (data_fd2_battle_tile_attr_ap_modifier_table)
 *   (0x2B, 0x13) defence modifier (data_fd2_battle_tile_attr_dp_modifier_table)
 * The modifiers are drawn by fd2_render_signed_modifier_with_icon.
 *
 * Unit under the cursor (fd2_find_char_at_cursor_pos): skipped when there is
 * none, when its form_id is UNIT_SWAMP_MONSTER, or when it is a RACE_DRAGON
 * unit of TEAM_NPC. Otherwise its facing-0 map sprite is drawn over the tile
 * image at (6, 5): sprite_slot * 0xC + the frame from
 * data_fd2_graphics_chapter_ambient_palette_anim_idx, whose count
 * CHAR_SPRITE_FRAMES_PER_FACING is shown as frame 1 (frames cycle
 * 0, 1, 2, 1), looked up in the offset table at the start of
 * data_fd2_portrait_sprite_cache. hp_current and hp_max follow as 3 digits
 * at (9, 0x15) through fd2_render_number_white_when_full.
 *
 * Cdecl, 2 stack params; void return. The binary's __CHK(0x38) stack-probe
 * prologue is compiler-generated and omitted here; every return jumps to
 * the register-restore epilogue it shares with fd2_walk_step_left (0x1317D).
 * ---------------------------------------------------------------- */
void fd2_render_terrain_info_hud_panel(uint32 buf, uint32 stride)
{
    tile_info     tile;
    uint32        backdrop_src;
    uint32        tile_image_src;
    int           char_idx;
    runtime_char *rc;
    uint32        sprite_idx;
    uint32        frame;
    uint32        char_sprite_src;
    uint32        hp_max; /* declared before hp: hp_current lands in EAX (0x1AE8E) */
    uint32        hp;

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

    /* From here on buf addresses the panel's top-left pixel. Advancing the
     * parameter itself keeps it in EBP from the entry (0x1AD04, 0x1AD6A). */
    buf = buf + stride * 0x9d + data_fd2_ui_terrain_hud_panel_offset;

    /* Entry UI_SPRITE_TERRAIN_HUD_PANEL of the sheet's offset table
     * (0x1AD77: sheet + 0x20E). */
    backdrop_src = data_fd2_ui_anim_sprite_sheet_ptr
                 + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 6
                              + UI_SPRITE_TERRAIN_HUD_PANEL * 4);
    fd2_rle_blit_sprite(backdrop_src, 0, 0, buf, (int32)stride,
                        RLE_PALETTE_OP_PASSTHROUGH);

    fd2_read_tile_attribute_at_pos(data_fd2_battle_cursor_world_x,
                                   data_fd2_battle_cursor_world_y, &tile);

    /* Entry tile_id of the tile sheet's offset table. The tile id goes through
     * tile_image_src and the sheet is read once as a byte pointer, as the
     * original does (0x1ADA5-0x1ADB3). */
    tile_image_src = tile.tile_id;
    tile_image_src = (uint32)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr
                   + *(int32 *)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr
                                + tile_image_src * 4 + 6));
    fd2_tile_blit_24x24_passthrough(tile_image_src, buf + stride * 5 + 6,
                                    stride);

    fd2_render_signed_modifier_with_icon(
        buf + stride * 8 + 0x2b, stride,
        data_fd2_battle_tile_attr_ap_modifier_table[tile.attr.terrain_class]);
    fd2_render_signed_modifier_with_icon(
        buf + stride * 0x13 + 0x2b, stride,
        data_fd2_battle_tile_attr_dp_modifier_table[tile.attr.terrain_class]);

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

    /* 0xC offset-table entries per sprite slot (4 facings x 3 frames); the
     * slot is scaled before the frame is picked (0x1AE4D-0x1AE63). */
    sprite_idx = rc->sprite_slot;
    sprite_idx *= 0xc;
    frame = data_fd2_graphics_chapter_ambient_palette_anim_idx;
    if (frame == CHAR_SPRITE_FRAMES_PER_FACING) {
        frame = 1;
    }
    char_sprite_src = (uint32)(data_fd2_portrait_sprite_cache
                    + *(int32 *)(data_fd2_portrait_sprite_cache
                                 + (frame + sprite_idx) * 4));
    fd2_tile_blit_24x24_passthrough(char_sprite_src, buf + stride * 5 + 6,
                                    stride);
    /* Both HP values are loaded before the first push (0x1AE8E-0x1AE96). */
    hp = rc->hp_current;
    hp_max = rc->hp_max;
    fd2_render_number_white_when_full(buf + stride * 0x15 + 9, stride,
                                      hp, hp_max, 3);
}

/* ----------------------------------------------------------------
 * fd2_render_signed_modifier_with_icon @ 0x1AEB1
 *   (1 caller: fd2_render_terrain_info_hud_panel, call sites 0x1ADE4, 0x1AE02)
 *
 * Draw a signed modifier as a sign sprite followed by its magnitude in two
 * digits. dst is the linear address of the display's top-left pixel and
 * stride the destination row pitch in bytes.
 *
 *   modifier >= 0  sign sprite UI_SPRITE_SIGN_PLUS, value drawn as-is
 *   modifier <  0  sign sprite UI_SPRITE_SIGN_MINUS; the modifier is
 *                  replaced by abs(modifier), so only the magnitude is drawn
 *
 * The sign sprite comes from the UI sprite sheet's offset table (sheet + 6
 * + index * 4) and is blitted at dst with RLE_PALETTE_OP_PASSTHROUGH. The
 * magnitude is drawn 8 bytes to the right with the UI_SPRITE_DIGITS_WHITE
 * digit set, 2 digits wide.
 *
 * The terrain info HUD calls it for the tile's attack and defense modifiers
 * (data_fd2_battle_tile_attr_ap_modifier_table /
 * data_fd2_battle_tile_attr_dp_modifier_table).
 *
 * Cdecl, 3 stack params; void return. The binary's __CHK(0x20) stack-probe
 * prologue is compiler-generated and omitted here. The binary stores the
 * abs() result back into the modifier's argument slot (0x1AED9) and pushes
 * that slot as the value to draw (0x1AF04).
 * ---------------------------------------------------------------- */
void fd2_render_signed_modifier_with_icon(uint32 dst, uint32 stride,
                                          int32 modifier)
{
    uint32 sign_sprite_idx;
    uint32 sign_sprite_src;

    sign_sprite_idx = UI_SPRITE_SIGN_PLUS;
    if (modifier < 0) {
        sign_sprite_idx = UI_SPRITE_SIGN_MINUS;
        modifier = abs(modifier);
    }

    sign_sprite_src = data_fd2_ui_anim_sprite_sheet_ptr
                    + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 6
                                 + sign_sprite_idx * 4);
    fd2_rle_blit_sprite(sign_sprite_src, 0, 0, dst, (int32)stride,
                        RLE_PALETTE_OP_PASSTHROUGH);

    fd2_render_decimal_number_to_buffer(dst + 8, stride, modifier,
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
 * fd2_render_title_menu_options @ 0x1ff79 (1 caller)
 *
 * Draw the options of the title main menu straight onto the screen, one
 * sprite of `sheet` per option. The only caller,
 * fd2_title_attract_and_main_menu, passes the title main-menu sheet
 * (FDOTHER_TITLE_MENU_SPRITES).
 *
 * option_count is the number of options shown (1, 2 or 3; the caller
 * raises it from 1 by what it finds in the save file). Option 0 is always
 * drawn; options 1 and 2 only when option_count is above 1 and 2 (signed
 * compares, JLE at 0x1FFB0 and 0x1FFDF).
 *
 * selected_option is the option drawn selected: option i is drawn with
 * sprite 2i + 1, or 2i + 2 when selected_option equals i. The caller passes
 * TITLE_MENU_NO_HIGHLIGHT (no option matches) in turn with the chosen
 * option to make it blink.
 *
 *   option 0  TITLE_MENU_SPRITE_NEW_GAME          top left at column 129, row 164
 *   option 1  TITLE_MENU_SPRITE_LOAD_SLOT         column 129, row 173
 *   option 2  TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE  column 129, row 182
 * ---------------------------------------------------------------- */
void fd2_render_title_menu_options(uint32 sheet, int32 selected_option,
                                   int32 option_count)
{
    uint32 sprite;

    sprite = TITLE_MENU_SPRITE_NEW_GAME;
    if (selected_option == 0) {
        sprite = TITLE_MENU_SPRITE_NEW_GAME_SELECTED;
    }
    fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164), SCREEN_PITCH, sheet, sprite);

    if (option_count > 1) {
        sprite = TITLE_MENU_SPRITE_LOAD_SLOT;
        if (selected_option == 1) {
            sprite = TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED;
        }
        fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173), SCREEN_PITCH, sheet, sprite);
    }

    if (option_count > 2) {
        sprite = TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE;
        if (selected_option == 2) {
            sprite = TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED;
        }
        fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182), SCREEN_PITCH, sheet, sprite);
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

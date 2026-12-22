/*
 * spellsel.c — Spell-selection support
 *
 * Functions:
 *   fd2_build_usable_spell_list @ 0x1c269 (8 call sites in 7 functions)
 *   fd2_grant_spell_to_char @ 0x1d79c (1 caller)
 *   fd2_draw_spell_selection_list @ 0x1ceed (3 callers)
 *   fd2_spell_select_input_loop @ 0x1d51d (1 caller)
 *   fd2_spell_selection_menu_main @ 0x1cff0 (1 caller)
 *   fd2_play_spell_palette_flash_with_sfx @ 0x1d6c8 (1 caller)
 */

#include "fd2.h"
#include <stdlib.h>
#include <string.h>
#include <conio.h>

/* ----------------------------------------------------------------
 * fd2_build_usable_spell_list(char_idx, out_buf) @ 0x1c269
 *
 * List every spell the runtime character has learned, in ascending
 * spell id order.
 *
 * char_idx = index into the runtime_char array.
 * out_buf  = address of a byte buffer that receives one spell id per
 *            learned spell, or 0 to only count them.
 * Returns the number of learned spells.
 *
 * The scan covers all 40 bits of spells_known_bitmap, so ids
 * 0x24..0x27 (past the last real spell) are reported too when their
 * bits are set, and nothing limits how many ids are written: the
 * caller's buffer has to hold every learned spell. Despite the name,
 * neither MP nor silence is checked here; callers do that.
 * ---------------------------------------------------------------- */
int fd2_build_usable_spell_list(uint32 char_idx, uint32 out_buf)
{
    runtime_char *unit;
    int known_bits;
    int byte_idx;
    int bit_idx;
    int spell_count;

    spell_count = 0;
    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];

    for (byte_idx = 0; byte_idx < SPELLS_KNOWN_BITMAP_SIZE; byte_idx++) {
        known_bits = unit->spells_known_bitmap[byte_idx];
        for (bit_idx = 0; bit_idx < 8; bit_idx++) {
            if (!((known_bits >> bit_idx) & 1)) {
                continue;
            }
            if (out_buf != 0) {
                /* 8 spell ids per bitmap byte */
                ((uint8 *)out_buf)[spell_count] =
                    (uint8)(byte_idx * 8 + bit_idx);
            }
            spell_count++;
        }
    }

    return spell_count;
}

/* ----------------------------------------------------------------
 * fd2_grant_spell_to_char(char_idx, spell_id) @ 0x1d79c  (1 caller)
 *
 * Mark a spell as learned by a runtime character: set the spell's bit
 * in spells_known_bitmap, the bitmap fd2_build_usable_spell_list
 * enumerates.
 *
 * char_idx = index into the runtime_char array.
 * spell_id = spell to grant; bit spell_id % 8 of bitmap byte
 *            spell_id / 8 is set. Both are signed operations, and
 *            nothing checks that the byte lies inside the bitmap.
 *
 * Granting a spell the character already knows changes nothing. The
 * only caller is fd2_process_xp_and_level_up_for_char, when the level
 * just reached teaches a spell.
 *
 * Cdecl, 2 stack params; returns void.
 * ---------------------------------------------------------------- */
void fd2_grant_spell_to_char(uint32 char_idx, uint32 spell_id)
{
    /* bit_mask[n] = 1 << n. Initialized from the 8 bytes at 0x52024
     * on every call (0x1D7B0-0x1D7B8). */
    uint8 bit_mask[8] = { 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80 };
    runtime_char *unit;
    int byte_idx;
    int bit_idx;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    /* 8 spell ids per bitmap byte. The (int) casts make the division
     * and the remainder signed (0x1D7D7-0x1D7DF, 0x1D7F0-0x1D7F3). */
    byte_idx = (int)spell_id / 8;
    bit_idx = (int)spell_id % 8;
    /* Not written with |=: the original loads the byte, ORs the mask
     * into the register and stores it back (0x1D7FB-0x1D802). */
    unit->spells_known_bitmap[byte_idx] =
        unit->spells_known_bitmap[byte_idx] | bit_mask[bit_idx];
}

/* ----------------------------------------------------------------
 * fd2_draw_spell_selection_list(caster_idx, highlighted_idx, render_buf)
 *   @ 0x1ceed  (3 callers)
 *
 * Draw the spell list of a character into render_buf (pitch
 * SCREEN_PITCH): every learned spell, in ascending spell id order, gets
 * one cell with its name, the MP label and its MP cost.
 *
 * caster_idx      = index into the runtime_char array; the spells are
 *                   listed by fd2_build_usable_spell_list.
 * highlighted_idx = list index of the cell whose name is drawn in
 *                   DIALOG_TEXT_SELECTED_FILL_COLOR; every other name is
 *                   DIALOG_TEXT_FILL_COLOR. SPELL_LIST_NO_HIGHLIGHT
 *                   matches no cell.
 * render_buf      = address the cell positions are added to.
 *
 * Layout: cells fill a column top to bottom, 4 per column, and the
 * columns continue to the right. Cell n lies in column n / 4 at
 * x = 0x12 + column * 100 and in row n % 4 with its name at
 * y = 0x67 + row * 0x16; the MP label (UI sprite UI_SPRITE_SPELL_LIST_MP
 * from data_fd2_ui_anim_sprite_sheet_ptr) is drawn 5 rows lower at
 * x + 0x32, and spell_effect.mp_cost as 2 green digits at x + 0x49.
 * Nothing limits the number of columns.
 *
 * The list shows learned spells only: whether the caster has enough MP is
 * checked by fd2_spell_select_input_loop when a spell is picked.
 *
 * spell_ids has room for 32 ids, and fd2_build_usable_spell_list does not
 * limit how many it writes.
 *
 * Cdecl, 3 stack params; returns void.
 * ---------------------------------------------------------------- */
void fd2_draw_spell_selection_list(uint32 caster_idx, uint32 highlighted_idx,
                                   uint32 render_buf)
{
    uint8  spell_ids[32];
    int    spell_count;
    int    cell;
    int    cell_x;
    int    name_y;
    uint32 mp_row;
    uint32 color;
    const spell_effect *effect;

    spell_count = fd2_build_usable_spell_list(caster_idx, (uint32)spell_ids);

    for (cell = 0; cell < spell_count; cell++) {
        /* cell is an int, so the column and row come from a signed division
         * and remainder (0x1CFAE-0x1CFCF). */
        cell_x = (cell / 4) * 100 + 0x12;
        name_y = (cell % 4) * 0x16 + 0x67;
        /* Default first, then override: the original loads 0xCD before the
         * comparison and 0xC9 only when it matches (0x1CFD7-0x1CFE6). */
        color = DIALOG_TEXT_FILL_COLOR;
        if ((uint32)cell == highlighted_idx) {
            color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }

        /* render_buf + cell_x is written out in every call instead of being
         * kept in a variable: the original adds it inside the loop body
         * (0x1CF26-0x1CF2A) and keeps cell_x itself in EBX. */
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, spell_ids[cell] + GAME_TEXT_SPELL_NAME_BASE,
            name_y * SCREEN_PITCH + (render_buf + cell_x), SCREEN_PITCH, color,
            DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);

        mp_row = (name_y + 5) * SCREEN_PITCH;
        fd2_blit_sheet_sprite_at_offset(render_buf + cell_x + 0x32 + mp_row, SCREEN_PITCH,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        UI_SPRITE_SPELL_LIST_MP);

        effect = fd2_get_spell_effect_entry((int)spell_ids[cell]);
        fd2_render_decimal_number_to_buffer(render_buf + cell_x + 0x49 + mp_row, SCREEN_PITCH,
                                            (uint32)effect->mp_cost,
                                            UI_SPRITE_DIGITS_GREEN, 2);
    }
}

/* ----------------------------------------------------------------
 * fd2_spell_select_input_loop(caster_idx) @ 0x1d51d  (1 caller)
 *
 * One key of the battle spell list. Draws the caster's spell list straight
 * to the screen with the cell under data_fd2_ui_menu_cursor_idx highlighted,
 * waits for a key (fd2_wait_for_input_dialog_with_blink, no prompt arrow)
 * and acts on its scancode. fd2_spell_selection_menu_main calls it again
 * while it returns SPELL_SELECT_PENDING.
 *
 * caster_idx = index into the runtime_char array.
 *
 * The list is laid out 4 cells per column (fd2_draw_spell_selection_list),
 * so Left/Right move the cursor by 4. Every cursor move plays
 * COMMON_SFX_CURSOR_MOVE from the shared SFX bank:
 *
 *   SCANCODE_UP:    cursor - 1; from the first cell it wraps to the last.
 *   SCANCODE_DOWN:  cursor + 1; from the last cell it wraps to the first.
 *   SCANCODE_LEFT:  cursor - 4 when cursor >= 4, else nothing.
 *   SCANCODE_RIGHT: cursor + 4 when cursor < spell_count - 4, else nothing.
 *   SCANCODE_ENTER, SCANCODE_SPACE: SPELL_SELECT_CONFIRMED when the caster's
 *                   mp_current is at least the mp_cost of the spell under
 *                   the cursor; otherwise nothing.
 *   SCANCODE_ESC:   SPELL_SELECT_CANCELLED.
 *
 * Every other case returns SPELL_SELECT_PENDING. The comparisons are signed.
 * Nothing checks that the caster knows a spell (with spell_count 0, Up
 * from the first cell sets the cursor to -1) or that the cursor indexes
 * inside spell_ids. spell_ids has room for 12 ids, and
 * fd2_build_usable_spell_list does not limit how many it writes.
 *
 * Cdecl, 1 stack param; returns enum spell_select_result.
 * ---------------------------------------------------------------- */
int /* enum spell_select_result */ fd2_spell_select_input_loop(uint32 caster_idx)
{
    uint8 spell_ids[12];
    runtime_char *caster;
    int spell_count;
    int scancode;
    int caster_mp;
    const spell_effect *effect;

    fd2_draw_spell_selection_list(caster_idx, data_fd2_ui_menu_cursor_idx,
                                  SCREEN_BASE);
    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    spell_count = fd2_build_usable_spell_list(caster_idx, 0);
    scancode = fd2_wait_for_input_dialog_with_blink(0);

    /* Up and Down write the wrap first, each case with its own return:
     * the original falls through into the wrap and jumps away to the
     * one-cell step (0x1D580, 0x1D5C9). Written as if/else, the step
     * comes first. */
    if (scancode == SCANCODE_UP) {
        if (data_fd2_ui_menu_cursor_idx == 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = spell_count - 1;
            return SPELL_SELECT_PENDING;
        }
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                 COMMON_SFX_CURSOR_MOVE, 1);
        data_fd2_ui_menu_cursor_idx--;
        return SPELL_SELECT_PENDING;
    } else if (scancode == SCANCODE_DOWN) {
        if (spell_count - 1 == data_fd2_ui_menu_cursor_idx) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = 0;
            return SPELL_SELECT_PENDING;
        }
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                 COMMON_SFX_CURSOR_MOVE, 1);
        data_fd2_ui_menu_cursor_idx++;
        return SPELL_SELECT_PENDING;
    } else if (scancode == SCANCODE_LEFT) {
        if (data_fd2_ui_menu_cursor_idx >= 4) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx -= 4;
            return SPELL_SELECT_PENDING;
        }
    } else if (scancode == SCANCODE_RIGHT) {
        if (spell_count - 4 > data_fd2_ui_menu_cursor_idx) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx += 4;
            return SPELL_SELECT_PENDING;
        }
    } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
        fd2_build_usable_spell_list(caster_idx, (uint32)spell_ids);
        /* The MP is read before the spell's entry is looked up
         * (0x1D68A). */
        caster_mp = caster->mp_current;
        effect = fd2_get_spell_effect_entry(
            (int)spell_ids[data_fd2_ui_menu_cursor_idx]);
        if (caster_mp >= effect->mp_cost) {
            return SPELL_SELECT_CONFIRMED;
        }
    } else if (scancode == SCANCODE_ESC) {
        return SPELL_SELECT_CANCELLED;
    }

    return SPELL_SELECT_PENDING;
}

/* ----------------------------------------------------------------
 * fd2_spell_selection_menu_main(caster_idx) @ 0x1cff0  (1 caller)
 *
 * Battle in-combat spell-selection modal (main entry). Opened by
 * fd2_player_inline_action_menu_dispatch when the player picks "Spell".
 *
 * Setup (same three-buffer layout as the status overview screen):
 *   alloc accumulator/snapshot/composed buffers (64000 each), snapshot
 *   the VGA frame at 0xA0000 into snapshot, copy into composed, render
 *   the static status layout + the spell list (highlight = -1) into it,
 *   then a 12-frame slide-in (frame 11..0) via the outro-step driver.
 *
 * Input loop: repeat fd2_spell_select_input_loop(caster_idx) until it
 * returns non-zero (1 = commit at current_menu_cursor_idx, -1 = Esc).
 *
 * Teardown: 12-frame slide-out (frame 0..0xB), restore the VGA snapshot
 * to 0xA0000, free the three buffers. On Esc (loop == -1) return -1.
 *
 * Spell dispatch (loop != -1):
 *   pSpell        = fd2_get_spell_effect_entry(spell_id_list[cursor])
 *   battle phase  = pSpell[4] + 2  (animation freeze period)
 *   aoe_kind      = pSpell[3]      (0 = single, !=0 = AoE)
 *   spell_id      = spell_id_list[cursor]
 *
 * Target-selection branch:
 *   - aoe_kind != 0 && spell_id == 0x17 (teleport-class): two-stage
 *     target pick (source range, then a free destination via wait mode
 *     6); on commit, record the teleport destination world coords and
 *     pan the cursor.
 *   - aoe_kind == 0 || spell_id == 0x17 (single target): pick within the
 *     spell range (wait mode 5 when no targets in range, else 4).
 *   - else (AoE, aoe_kind != 0 && spell_id != 0x17): pick the AoE anchor
 *     (wait mode = pSpell[6]); spell 0x1E uses a line scan to resolve the
 *     final hit list, all others a second AoE compute pass.
 *
 * On cancel (result == -1): restore the cursor, return 0.
 * On hit: composite the frame, then either
 *   - spell_id < 9 || == 0x18 || > 0x1B: fd2_play_spell_cast_sequence
 *     (ordinary attack / heal / full-party spells), or
 *   - 9 <= spell_id <= 0x1B && != 0x18 (status/special spells): load the
 *     status SFX, play the palette flash, invoke the per-spell status
 *     handler in data_fd2_battle_spell_handler_table[spell_id]
 *     (called with caster_idx, hit count, target buffer), free the SFX.
 * Then collect/animate/process death drops and return 1.
 *
 * Returns: 1 = cast performed, 0 = target cancelled, -1 = menu cancelled.
 *
 * Cdecl, 1 stack param. The binary's __CHK(0x108) stack-probe prologue is
 * compiler-injected and not part of the source.
 *
 * NOTE: the three "dropped-argument" CALLs flagged by the decompiler are
 * reconstructed from the disassembly here -- the per-spell status handler
 * table call passes (caster_idx, n_targets, target_buf), and the cast /
 * drops calls take the live target/drop counts -- matching the machine code.
 * ---------------------------------------------------------------- */
int /* enum spell_menu_result */ fd2_spell_selection_menu_main(uint32 caster_idx)
{
    const spell_effect *pSpell;
    uint32 aoe_kind;
    uint32 spell_id;
    uint32 aoe_target_count;
    uint32 n_targets;
    uint32 drops_count;
    int    result_or_aoe;
    int    loop_result;
    int    wait_mode;
    uint32 frame;
    uint32 saved_cursor_x;
    uint32 saved_cursor_y;
    uint8  target_buf[100];
    uint8  drops_buf[100];
    uint8  spell_id_list[12];

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);

    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    fd2_render_status_screen_static_layout(
        caster_idx, (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    fd2_draw_spell_selection_list(
        caster_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT, (uint32)data_fd2_ui_slide_composed_target_buf_ptr);

    for (frame = STATUS_SLIDE_FRAME_COUNT - 1; (int)frame >= 0; frame = frame - 1) {
        fd2_render_status_screen_slide_frame(
            frame, (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        loop_result = fd2_spell_select_input_loop(caster_idx);
    } while (loop_result == SPELL_SELECT_PENDING);

    for (frame = 0; (int)frame < (int)STATUS_SLIDE_FRAME_COUNT; frame = frame + 1) {
        fd2_render_status_screen_slide_frame(
            frame, (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }
    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);

    if (loop_result == SPELL_SELECT_CANCELLED) {
        return SPELL_MENU_CANCELLED;
    }

    fd2_build_usable_spell_list(caster_idx, (uint32)spell_id_list);
    pSpell = fd2_get_spell_effect_entry(
        (int)spell_id_list[data_fd2_ui_menu_cursor_idx]);
    data_fd2_battle_cursor_overlay_mode = (uint32)pSpell->area + CURSOR_OVERLAY_AREA_0;
    aoe_kind = (uint32)pSpell->cast_range;
    spell_id = (uint32)spell_id_list[data_fd2_ui_menu_cursor_idx];

    if (aoe_kind != 0 && spell_id == SPELL_TELEPORT) {
        /* teleport-class: source range pick, then free destination pick */
        aoe_target_count = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)target_buf, aoe_kind, 1, (uint32)pSpell->target_side);
        result_or_aoe = fd2_wait_for_action_target_input(
            (int)pSpell->target_side, aoe_target_count, target_buf);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)target_buf, (uint32)pSpell->area, 0, (uint32)pSpell->target_side);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

        if (result_or_aoe != TARGET_RESULT_CANCELLED) {
            result_or_aoe = fd2_wait_for_action_target_input(
                TARGET_SELECT_TELEPORT_DEST, (uint32)target_buf[0], (uint8 *)0);
        }
        if (result_or_aoe != TARGET_RESULT_CANCELLED) {
            data_fd2_battle_teleport_dest_world_x =
                data_fd2_battle_cursor_world_x;
            data_fd2_battle_teleport_dest_world_y =
                data_fd2_battle_cursor_world_y;
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
            fd2_pan_cursor_to_char(caster_idx);
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        }
    }
    else if (aoe_kind == 0 || spell_id == SPELL_TELEPORT) {
        /* single target */
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)target_buf, (uint32)pSpell->area, 0, TEAM_FILTER_ENEMY);
        wait_mode = TARGET_SELECT_MARKED_TILE;
        if (n_targets == 0) {
            wait_mode = TARGET_SELECT_CANCEL_ONLY;
        }
        result_or_aoe = fd2_wait_for_action_target_input(
            wait_mode, 0, target_buf);
    }
    else {
        /* AoE (aoe_kind != 0 && spell_id != 0x17) */
        aoe_target_count = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)target_buf, aoe_kind, 0, (uint32)pSpell->target_side);
        saved_cursor_x = data_fd2_battle_cursor_world_x;
        saved_cursor_y = data_fd2_battle_cursor_world_y;
        result_or_aoe = fd2_wait_for_action_target_input(
            (int)pSpell->target_side, aoe_target_count, target_buf);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

        if (spell_id == SPELL_SONIC_BLADE) {
            n_targets = fd2_scan_chars_along_line_with_team_filter(
                data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
                (uint32)target_buf, saved_cursor_x, saved_cursor_y,
                (uint32)(pSpell->cast_range - RANGE_CODE_STRAIGHT_BASE), 1);
        }
        else {
            n_targets = fd2_compute_aoe_targets(
                data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
                (uint32)target_buf, (uint32)pSpell->area, 0, (uint32)pSpell->target_side);
        }
    }

    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    if (result_or_aoe == TARGET_RESULT_CANCELLED) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_char(caster_idx);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        return SPELL_MENU_RETRY;
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_composite_battle_frame(0);
    spell_id = (uint32)spell_id_list[data_fd2_ui_menu_cursor_idx];
    if (spell_id < SPELL_DEATH_CURSE || spell_id == SPELL_DRAGON_BREAKER || spell_id > SPELL_PARALYZE) {
        fd2_play_spell_cast_sequence(
            caster_idx, spell_id, n_targets, (uint32)target_buf);
    }
    else {
        fd2_load_status_effect_sfx();
        fd2_play_spell_palette_flash_with_sfx((int)spell_id);
        data_fd2_battle_spell_handler_table[spell_id](
            caster_idx, n_targets, target_buf);
        fd2_stop_and_free_status_effect_sfx();
    }
    drops_count = fd2_collect_pending_death_drops((uint32)drops_buf);
    fd2_play_death_animation_and_mark_dead();
    fd2_process_battle_drop_entries(caster_idx, drops_count, (uint32)drops_buf);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    return SPELL_MENU_CAST;
}

/* ----------------------------------------------------------------
 * fd2_play_spell_palette_flash_with_sfx(spell_id) @ 0x1d6c8 (1 caller)
 *
 * Cast effect of a status-class spell (fd2_spell_selection_menu_main,
 * between fd2_load_status_effect_sfx and the spell's handler): start
 * sample 0 of the spell SFX bank that fd2_load_status_effect_sfx loaded,
 * then flash VGA palette entry 0 SPELL_PALETTE_FLASH_COUNT times in the
 * spell's flash colour.
 *
 * Each flash sets entry 0 to the spell's R/G/B (indexed by spell_id in
 * data_fd2_animation_spell_palette_flash_r_table, _g_table, _b_table;
 * no range check), waits one BIOS tick, sets entry 0 back to black and
 * waits one more tick.  The sample is started once, before the loop.
 *
 * spell_id: spell number (0..SPELL_COUNT-1).
 * ---------------------------------------------------------------- */
void fd2_play_spell_palette_flash_with_sfx(int spell_id)
{
    int flash_iter;

    /* Sample 0 of the spell SFX bank, played once; the bank's samples
     * have no names of their own, so the index stays a literal. */
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0, 1);
    for (flash_iter = 0; flash_iter < (int)SPELL_PALETTE_FLASH_COUNT; flash_iter++) {
        /* Palette entry 0 in the spell's flash colour for one tick. */
        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
        outp(VGA_DAC_DATA_PORT,
             data_fd2_animation_spell_palette_flash_r_table[spell_id]);
        outp(VGA_DAC_DATA_PORT,
             data_fd2_animation_spell_palette_flash_g_table[spell_id]);
        outp(VGA_DAC_DATA_PORT,
             data_fd2_animation_spell_palette_flash_b_table[spell_id]);
        fd2_wait_n_bios_ticks(1);
        /* Back to black for one tick. */
        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
        outp(VGA_DAC_DATA_PORT, 0);
        outp(VGA_DAC_DATA_PORT, 0);
        outp(VGA_DAC_DATA_PORT, 0);
        fd2_wait_n_bios_ticks(1);
    }
}

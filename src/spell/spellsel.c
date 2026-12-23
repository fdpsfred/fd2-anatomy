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
 * fd2_spell_selection_menu_main @ 0x1CFF0
 *
 * The spell command of a unit the player is moving: choose a spell from
 * the caster's list, choose its target, cast it and settle the deaths
 * and drops. caster_idx is the caster's index in the runtime_char array;
 * the battle cursor stands on the caster's tile when this is called.
 *
 * Spell list: the screen is saved, the status layout with the spell list
 * is composed off screen and slid in, fd2_spell_select_input_loop runs
 * until it confirms or cancels, then the panels slide out again and the
 * screen is restored. Nothing waits between the STATUS_SLIDE_FRAME_COUNT
 * frames of a slide, so it runs as fast as the drawing does.
 *
 * Target selection, by the spell's cast_range (range code of the reach
 * from the caster; the effect around the chosen tile is area):
 *   - not 0, SPELL_TELEPORT: pick the unit to move within cast_range
 *     (the caster's own tile is excluded), then its destination tile,
 *     which is stored in data_fd2_battle_teleport_dest_world_x and _y
 *     before the cursor goes back to the caster.
 *   - not 0, any other spell: pick a tile within cast_range, then collect
 *     the targets: SPELL_SONIC_BLADE those on a straight line from the
 *     caster towards the tile, the others those within area of the tile.
 *   - 0: the spell acts around the caster. The enemies within area are
 *     collected at once and the player only confirms inside that area, or
 *     can only cancel when it holds no enemy.
 * data_fd2_battle_cursor_overlay_mode shows the effect area meanwhile
 * (area + CURSOR_OVERLAY_AREA_0) and only the cursor when cast_range is 0.
 *
 * Casting: SPELL_DEATH_CURSE to SPELL_PARALYZE except
 * SPELL_DRAGON_BREAKER go to their entry of
 * data_fd2_battle_spell_handler_table, between the loading and the freeing
 * of the status spell sound bank and after the palette flash; every other
 * spell is played by fd2_play_spell_cast_sequence. The spell id is read
 * from the list again at each use.
 *
 * fd2_build_usable_spell_list does not know that the list has room for 12
 * spell ids only. 12 is also the most a party member can learn (CHAR_YUNI
 * promoted to CHAR_YUNI_SUMMONER, by the initial spells and the learning
 * table), so it does not overflow.
 *
 * Returns SPELL_MENU_CANCELLED on Esc in the spell list, SPELL_MENU_RETRY
 * when the target selection was cancelled (the cursor is back on the
 * caster), SPELL_MENU_CAST once the spell was cast. The only caller,
 * fd2_player_inline_action_menu_dispatch, calls this function again on
 * SPELL_MENU_RETRY, which reopens the spell list, and goes back to the
 * action menu on SPELL_MENU_CANCELLED.
 * ---------------------------------------------------------------- */
int /* enum spell_menu_result */ fd2_spell_selection_menu_main(uint32 caster_idx)
{
    uint8 targets[TARGET_CANDIDATE_BUFFER_SIZE];
    uint8 drops[100];
    uint8 spell_ids[12];
    const spell_effect *effect;
    int input_result;
    int frame;
    int n_candidates;
    int n_targets;
    int n_drops;
    int cast_range;
    int area;
    uint32 caster_y;

    /* Compose the status layout with the spell list and slide it in. */
    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove(data_fd2_ui_slide_bg_snapshot_buf_ptr, (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove(data_fd2_ui_slide_composed_target_buf_ptr,
            data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    fd2_render_status_screen_static_layout(
        caster_idx, (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    fd2_draw_spell_selection_list(
        caster_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    for (frame = STATUS_SLIDE_FRAME_COUNT - 1; frame >= 0; frame--) {
        fd2_render_status_screen_slide_frame(
            frame, (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        input_result = fd2_spell_select_input_loop(caster_idx);
    } while (input_result == SPELL_SELECT_PENDING);

    /* Slide the panels out and restore the screen. The comparison is
     * with the last frame, as in the original (0x1D0FD: CMP EBX,0xB / JLE). */
    for (frame = 0; frame <= STATUS_SLIDE_FRAME_COUNT - 1; frame++) {
        fd2_render_status_screen_slide_frame(
            frame, (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }
    memmove((void *)SCREEN_BASE, data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free(data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free(data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free(data_fd2_ui_slide_composed_target_buf_ptr);
    if (input_result == SPELL_SELECT_CANCELLED) {
        return SPELL_MENU_CANCELLED;
    }

    fd2_build_usable_spell_list(caster_idx, (uint32)spell_ids);
    effect = fd2_get_spell_effect_entry(spell_ids[data_fd2_ui_menu_cursor_idx]);
    data_fd2_battle_cursor_overlay_mode = effect->area + CURSOR_OVERLAY_AREA_0;
    cast_range = effect->cast_range;

    if (cast_range != 0 &&
        spell_ids[data_fd2_ui_menu_cursor_idx] == SPELL_TELEPORT) {
        /* Pick the unit to move; the inner radius 1 leaves out the
         * caster's own tile. */
        n_candidates = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)targets, cast_range, 1, effect->target_side);
        input_result = fd2_wait_for_action_target_input(
            effect->target_side, n_candidates, targets);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)targets, effect->area, 0, effect->target_side);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

        /* Then the tile to move it to. */
        if (input_result != TARGET_RESULT_CANCELLED) {
            input_result = fd2_wait_for_action_target_input(
                TARGET_SELECT_TELEPORT_DEST, targets[0], 0);
        }
        if (input_result != TARGET_RESULT_CANCELLED) {
            data_fd2_battle_teleport_dest_world_x = data_fd2_battle_cursor_world_x;
            data_fd2_battle_teleport_dest_world_y = data_fd2_battle_cursor_world_y;
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
            fd2_pan_cursor_to_char(caster_idx);
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        }
    }
    /* The second test is always true here; the original has it too
     * (0x1D28F-0x1D2A0). */
    else if (cast_range != 0 &&
             spell_ids[data_fd2_ui_menu_cursor_idx] != SPELL_TELEPORT) {
        /* Pick the tile the spell is aimed at. */
        n_candidates = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)targets, cast_range, 0, effect->target_side);
        /* n_targets holds the caster's column until the count replaces it,
         * as in the original (ESI, 0x1D2C7 and 0x1D332). */
        n_targets = data_fd2_battle_cursor_world_x;
        caster_y = data_fd2_battle_cursor_world_y;
        input_result = fd2_wait_for_action_target_input(
            effect->target_side, n_candidates, targets);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

        /* Collect the units it hits. */
        if (spell_ids[data_fd2_ui_menu_cursor_idx] != SPELL_SONIC_BLADE) {
            n_targets = fd2_compute_aoe_targets(
                data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
                (uint32)targets, effect->area, 0, effect->target_side);
        }
        else {
            /* The last argument 1 selects the enemies. */
            n_targets = fd2_scan_chars_along_line_with_team_filter(
                data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
                (uint32)targets, n_targets, caster_y,
                effect->cast_range - RANGE_CODE_STRAIGHT_BASE, 1);
        }
    }
    else {
        /* Centred on the caster. The area is taken back from the overlay
         * mode set above (0x1D366-0x1D36E). */
        area = data_fd2_battle_cursor_overlay_mode - CURSOR_OVERLAY_AREA_0;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
            (uint32)targets, area, 0, TEAM_FILTER_ENEMY);
        input_result = TARGET_SELECT_MARKED_TILE;
        if (n_targets == 0) {
            input_result = TARGET_SELECT_CANCEL_ONLY;
        }
        input_result = fd2_wait_for_action_target_input(input_result, 0, targets);
    }
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    if (input_result == TARGET_RESULT_CANCELLED) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_char(caster_idx);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        return SPELL_MENU_RETRY;
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_composite_battle_frame(0);
    if (spell_ids[data_fd2_ui_menu_cursor_idx] < SPELL_DEATH_CURSE ||
        spell_ids[data_fd2_ui_menu_cursor_idx] == SPELL_DRAGON_BREAKER ||
        spell_ids[data_fd2_ui_menu_cursor_idx] > SPELL_PARALYZE) {
        fd2_play_spell_cast_sequence(
            caster_idx, spell_ids[data_fd2_ui_menu_cursor_idx],
            n_targets, (uint32)targets);
    }
    else {
        fd2_load_status_effect_sfx();
        fd2_play_spell_palette_flash_with_sfx(spell_ids[data_fd2_ui_menu_cursor_idx]);
        data_fd2_battle_spell_handler_table[spell_ids[data_fd2_ui_menu_cursor_idx]](
            caster_idx, n_targets, targets);
        fd2_stop_and_free_status_effect_sfx();
    }

    /* Settle the units the spell killed. */
    n_drops = fd2_collect_pending_death_drops((uint32)drops);
    fd2_play_death_animation_and_mark_dead();
    fd2_process_battle_drop_entries(caster_idx, n_drops, (uint32)drops);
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

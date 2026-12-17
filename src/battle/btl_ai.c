/*
 * btl_ai.c — Battle AI: enemy-turn dispatch + attack/item/spell execution
 */

#include "fd2.h"
#include <stdlib.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_npc_turn_phase_team1 @ 0x1D80B
 *
 * The NPC phase of a battle turn: every computer-controlled ally
 * (TEAM_NPC, e.g. kingdom soldiers in joint missions) takes its AI
 * action. fd2_run_full_turn_cycle calls it after the player phase
 * and before the enemy phase.
 *
 * Walks the whole runtime char array, all teams, in index order.
 * A char acts through fd2_enemy_turn_action_dispatcher(i, TEAM_NPC)
 * only when its team is TEAM_NPC, neither CHARFLAG_DEAD nor
 * CHARFLAG_ACTED is set, and status_turns[STATUS_PARALYSIS] is 0.
 *
 * For every index, whether that char acted or not:
 *   - data_fd2_battle_cursor_overlay_mode is set to
 *     CURSOR_OVERLAY_NONE and the keyboard buffer is flushed;
 *   - data_fd2_chapter_pending_event_handler_idx is reset to
 *     CHAPTER_EVENT_HANDLER_NONE before the action; if the action
 *     left an index there, that entry of
 *     data_fd2_chapter_event_handler_table runs with the char index;
 *   - the current chapter's entry of
 *     data_fd2_chapter_post_action_handler_table runs with the char
 *     index;
 *   - the walk stops once data_fd2_battle_end_code is not 0.
 *
 * The cursor overlay mode is also cleared once before the loop, so it
 * is CURSOR_OVERLAY_NONE on return even when the array is empty.
 * ---------------------------------------------------------------- */
void fd2_npc_turn_phase_team1(void)
{
    int i;
    runtime_char *ch;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_clear_keyboard_buffer();
        ch = &data_fd2_battle_runtime_char_array_ptr[i];
        data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
        if (ch->team == TEAM_NPC &&
            (ch->flags & (CHARFLAG_DEAD | CHARFLAG_ACTED)) == 0 &&
            ch->status_turns[STATUS_PARALYSIS] == 0) {
            fd2_enemy_turn_action_dispatcher(i, TEAM_NPC);
        }
        if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {
            data_fd2_chapter_event_handler_table
                [data_fd2_chapter_pending_event_handler_idx](i);
        }
        data_fd2_chapter_post_action_handler_table
            [data_fd2_chapter_current_chapter_id](i);
        if (data_fd2_battle_end_code != 0) {
            break;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_enemy_turn_phase_team0 @ 0x1D8BA
 *
 * Enemy phase of a turn (called once per turn by
 * fd2_run_full_turn_cycle). Walks the runtime chars twice; a char
 * acts in a pass when it is on TEAM_ENEMY, neither dead nor done for
 * this turn (CHARFLAG_DEAD | CHARFLAG_ACTED clear) and not paralysed.
 *
 * Pass 1 lets the units with a good spell or item act first: it
 * scores the char's best offensive spell and best item use, and
 * dispatches the char's action only when either score reaches
 * AI_SCORE_ACTION_THRESHOLD.
 * Pass 2 dispatches every char still eligible; the chars that acted
 * in pass 1 now carry CHARFLAG_ACTED and are skipped.
 *
 * Every char of both passes, eligible or not, then gets the same
 * follow-up: the pending chapter event handler is cleared before the
 * char's turn and, if the action set one, called with the char
 * index; the current chapter's post-action handler is always called
 * with the char index, so each char reaches it twice per turn. The
 * function returns as soon as data_fd2_battle_end_code becomes
 * non-zero (the second pass is then skipped).
 *
 * Each iteration flushes the keyboard buffer; only pass 1 also resets
 * the cursor overlay to CURSOR_OVERLAY_NONE (0x1D8D7, no such write
 * in pass 2).
 * ---------------------------------------------------------------- */
void fd2_enemy_turn_phase_team0(void)
{
    int i;
    const runtime_char *ch;

    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_clear_keyboard_buffer();
        ch = &data_fd2_battle_runtime_char_array_ptr[i];
        data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
        if (ch->team == TEAM_ENEMY &&
            (ch->flags & (CHARFLAG_DEAD | CHARFLAG_ACTED)) == 0 &&
            ch->status_turns[STATUS_PARALYSIS] == 0) {
            fd2_ai_score_offensive_spell(i, TEAM_ENEMY);
            fd2_ai_score_item_use(i, TEAM_ENEMY);
            if (data_fd2_battle_ai_best_spell_score >= (int)AI_SCORE_ACTION_THRESHOLD ||
                data_fd2_battle_ai_best_item_score >= (int)AI_SCORE_ACTION_THRESHOLD) {
                fd2_enemy_turn_action_dispatcher(i, TEAM_ENEMY);
            }
        }
        if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {
            data_fd2_chapter_event_handler_table
                [data_fd2_chapter_pending_event_handler_idx](i);
        }
        data_fd2_chapter_post_action_handler_table
            [data_fd2_chapter_current_chapter_id](i);
        if (data_fd2_battle_end_code != 0) return;
    }

    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        fd2_clear_keyboard_buffer();
        ch = &data_fd2_battle_runtime_char_array_ptr[i];
        data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
        if (ch->team == TEAM_ENEMY &&
            (ch->flags & (CHARFLAG_DEAD | CHARFLAG_ACTED)) == 0 &&
            ch->status_turns[STATUS_PARALYSIS] == 0) {
            fd2_enemy_turn_action_dispatcher(i, TEAM_ENEMY);
        }
        if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {
            data_fd2_chapter_event_handler_table
                [data_fd2_chapter_pending_event_handler_idx](i);
        }
        data_fd2_chapter_post_action_handler_table
            [data_fd2_chapter_current_chapter_id](i);
        if (data_fd2_battle_end_code != 0) return;
    }
}

/* ----------------------------------------------------------------
 * fd2_execute_ai_physical_attack @ 0x1548E
 *
 * Carry out the physical attack the enemy AI chose for runtime char
 * attacker_idx, with the full on-map animation. Callers:
 * fd2_attack_action_dispatch, when the physical option wins (or ties
 * and the tie-break picks it), and fd2_enemy_turn_action_dispatcher
 * for AI_CLASS_SCORED_ACTION.
 *
 * The target comes from the selection globals that
 * fd2_ai_score_physical_attack leaves behind:
 * data_fd2_battle_ai_best_physical_target_x/_y (the tile to walk to)
 * and data_fd2_battle_ai_best_physical_target_idx (the defender). The
 * defender index is read from its global at every use, as the
 * original does (each use is a PUSH dword [0x53C4B]).
 *
 * team_selector is forwarded unchanged as the team_selector of
 * fd2_ai_walk_to_target_tile; nothing else reads it.
 *
 * Steps:
 *   1. pan the cursor to the attacker with no overlay, walk it to the
 *      target tile, restore the cursor-only overlay, pan the cursor to
 *      the defender and turn the attacker toward it;
 *   2. game speed flag set (fast mode): redraw the battle frame, turn
 *      the defender toward the attacker if it can counter, show the
 *      speech bubbles, draw the defender's HP bar (and the attacker's
 *      when the defender can counter) straight onto the VGA screen,
 *      then play the hit with HP drain. If the defender survived and
 *      can counter, turn both to face each other, draw both panels and
 *      play one counter hit back;
 *      game speed flag clear: play the full combat cinematic instead;
 *   3. collect the drops of the chars that fell, redraw the frame,
 *      play the death animations, hand the drops to the defender
 *      (fd2_process_battle_drop_entries), redraw the frame again and
 *      give the defender its XP / level-up.
 *
 * Always returns 1; neither call site (0x13E39, 0x14F9B) reads it.
 * ---------------------------------------------------------------- */
int fd2_execute_ai_physical_attack(uint32 attacker_idx,
                                    uint32 team_selector)
{
    uint32 bubble_pos;
    int n_drops;
    uint8 drops_buf[12];

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_to_char(attacker_idx);
    fd2_ai_walk_to_target_tile(
        data_fd2_battle_ai_best_physical_target_x,
        data_fd2_battle_ai_best_physical_target_y,
        attacker_idx, team_selector);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_pan_cursor_to_char(data_fd2_battle_ai_best_physical_target_idx);
    fd2_face_char_toward_target(attacker_idx,
                                data_fd2_battle_ai_best_physical_target_idx);

    /* The fast path comes first: the original falls into it and jumps
     * to the cinematic only when the flag is clear (0x154FE). */
    if (data_fd2_ui_game_speed_flag != 0) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_composite_battle_frame(0);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;

        if (fd2_check_can_counter_attack(
                attacker_idx, data_fd2_battle_ai_best_physical_target_idx) == 1)
            fd2_face_char_toward_target(
                data_fd2_battle_ai_best_physical_target_idx, attacker_idx);

        /* bubble_pos points at the {x, y} pairs: the first is the
         * defender's panel, the next one the attacker's. */
        bubble_pos = fd2_animate_combat_speech_bubbles(
            attacker_idx, data_fd2_battle_ai_best_physical_target_idx);
        fd2_render_combatant_hp_bar_proportional(
            SCREEN_BASE, SCREEN_PITCH,
            data_fd2_battle_ai_best_physical_target_idx, bubble_pos);
        if (fd2_check_can_counter_attack(
                attacker_idx, data_fd2_battle_ai_best_physical_target_idx) == 1)
            fd2_render_combatant_hp_bar_proportional(
                SCREEN_BASE, SCREEN_PITCH, attacker_idx,
                bubble_pos + sizeof(combat_bubble_pos));

        fd2_clear_all_chars_facing();
        /* The hit returns the defender's remaining HP (0 = it died).
         * The counter needs a surviving defender that can counter; both
         * tests are always evaluated and combined with a bitwise AND, so
         * fd2_check_can_counter_attack runs even after a kill, as in the
         * original (0x155B1-0x155D3). */
        if ((fd2_animate_combat_hit_with_hp_drain(
                 attacker_idx, data_fd2_battle_ai_best_physical_target_idx,
                 bubble_pos) != 0) &
            (fd2_check_can_counter_attack(
                 attacker_idx, data_fd2_battle_ai_best_physical_target_idx) == 1)) {
            fd2_face_char_toward_target(
                attacker_idx, data_fd2_battle_ai_best_physical_target_idx);
            fd2_face_char_toward_target(
                data_fd2_battle_ai_best_physical_target_idx, attacker_idx);
            fd2_render_combat_combatant_panels(
                bubble_pos, attacker_idx,
                data_fd2_battle_ai_best_physical_target_idx);
            fd2_animate_combat_hit_with_hp_drain(
                data_fd2_battle_ai_best_physical_target_idx, attacker_idx,
                bubble_pos + sizeof(combat_bubble_pos));
        }
    } else {
        fd2_play_full_combat_cinematic(
            attacker_idx, data_fd2_battle_ai_best_physical_target_idx);
    }

    fd2_clear_all_chars_facing();
    n_drops = fd2_collect_pending_death_drops((uint32)drops_buf);
    fd2_composite_battle_frame(0);
    fd2_play_death_animation_and_mark_dead();
    fd2_process_battle_drop_entries(
        data_fd2_battle_ai_best_physical_target_idx,
        (uint32)n_drops, (uint32)drops_buf);
    fd2_composite_battle_frame(0);
    fd2_process_xp_and_level_up_for_char(
        data_fd2_battle_ai_best_physical_target_idx);
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_execute_ai_offensive_spell @ 0x15311
 *
 * Carry out the offensive spell chosen for an enemy-side unit by
 * fd2_ai_score_offensive_spell: the spell id, target tile and score are
 * read from the data_fd2_battle_ai_best_spell_* globals. Returns 0
 * without doing anything when the score is below
 * AI_SCORE_ACTION_THRESHOLD, otherwise casts and returns 1 (neither
 * caller reads the result).
 *
 * team is the caster's side, used only for the team filter handed to
 * fd2_compute_aoe_targets: non-zero passes the spell's target_side as
 * is, zero passes its logical inverse. The effect entry and the filter
 * are computed before the score check and are unused when it fails.
 *
 * The cursor pans to the caster, the targets around the chosen tile are
 * gathered, then the cursor pans to the tile with the overlay showing
 * the spell's area. Spells below SPELL_STONE_BREAK at normal game speed
 * play the full cast sequence; any other spell, or any spell at fast
 * speed, calls its data_fd2_battle_spell_handler_table entry (indexed
 * by the spell id without a range check) between loading and freeing
 * the status-effect SFX. Deaths and item drops are resolved afterwards.
 *
 * The drop receiver is data_fd2_battle_ai_best_physical_target_idx, not
 * the caster. On the AI_CLASS_SCORED_ACTION path of
 * fd2_enemy_turn_action_dispatcher this function runs (0x13E1C) before
 * fd2_ai_score_physical_attack (0x13E26), so the value is the one left
 * by an earlier evaluation.
 *
 * drops_buf has room for 4 drop records (3 bytes each) as in the
 * original frame (-0x1C, 0xC bytes, 0x1542E); fd2_collect_dead_char_drops
 * writes one record per dead unit without a limit, so a fifth record
 * overruns the frame exactly as in the original.
 * ---------------------------------------------------------------- */
int fd2_execute_ai_offensive_spell(uint32 caster_idx, uint32 team)
{
    const spell_effect *pSpell;
    uint32 team_filter;
    int n_targets;
    uint8 target_buf[32];
    uint8 drops_buf[12];
    int n_drops;

    pSpell = fd2_get_spell_effect_entry(
        data_fd2_battle_ai_best_spell_id);
    if (team == TEAM_ENEMY) {
        /* Logical inverse as if/else: MOV EDI,1 / XOR EDI,EDI as in the
         * original (0x15340, 0x15347); a ?: expression compiles to SETE. */
        if (pSpell->target_side == TEAM_FILTER_ENEMY)
            team_filter = TEAM_FILTER_NOT_ENEMY;
        else
            team_filter = TEAM_FILTER_ENEMY;
    } else {
        team_filter = (uint32)pSpell->target_side;
    }

    /* Cast path first, return 0 last: the original jumps from the
     * score check to a trailing XOR EAX,EAX (0x15356, 0x15485). */
    if ((int)data_fd2_battle_ai_best_spell_score >= (int)AI_SCORE_ACTION_THRESHOLD) {
        fd2_pan_cursor_to_char(caster_idx);
        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_ai_best_spell_target_x,
            data_fd2_battle_ai_best_spell_target_y,
            (uint32)target_buf, (uint32)pSpell->area, 0, team_filter);

        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
        delay(200);
        data_fd2_battle_cursor_overlay_mode = (uint32)pSpell->area + CURSOR_OVERLAY_AREA_0;
        fd2_pan_cursor_to_tile_animated(
            (int)data_fd2_battle_ai_best_spell_target_x,
            (int)data_fd2_battle_ai_best_spell_target_y);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_composite_battle_frame(0);

        if ((int)data_fd2_battle_ai_best_spell_id < (int)SPELL_STONE_BREAK &&
            data_fd2_ui_game_speed_flag == 0) {
            fd2_play_spell_cast_sequence(
                caster_idx,
                data_fd2_battle_ai_best_spell_id,
                (uint32)n_targets, (uint32)target_buf);
        } else {
            fd2_load_status_effect_sfx();
            data_fd2_battle_spell_handler_table
                [data_fd2_battle_ai_best_spell_id](
                    caster_idx, (uint32)n_targets, target_buf);
            fd2_stop_and_free_status_effect_sfx();
        }

        n_drops = fd2_collect_dead_char_drops((uint32)drops_buf);
        fd2_composite_battle_frame(0);
        fd2_play_death_animation_and_mark_dead();
        fd2_process_battle_drop_entries(
            data_fd2_battle_ai_best_physical_target_idx,
            (uint32)n_drops, (uint32)drops_buf);
        fd2_composite_battle_frame(0);
        data_fd2_battle_pending_xp_credit = 0;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        return 1;
    }
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_execute_ai_item_use @ 0x15055
 *
 * Carries out the item use that fd2_ai_score_item_use chose for an AI
 * unit (fd2_attack_action_dispatch calls it when the item score wins):
 * the item in inventory slot data_fd2_battle_ai_best_item_slot, aimed
 * at tile (data_fd2_battle_ai_best_item_target_x,
 * data_fd2_battle_ai_best_item_target_y).
 *
 * caster_idx: runtime_char index of the unit using the item.
 * team: the team of the acting side (enum team), passed through from
 *     fd2_attack_action_dispatch; only whether it is TEAM_ENEMY
 *     matters. The item's target_side is a team filter seen from a
 *     player user, so for TEAM_ENEMY it is inverted
 *     (TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any other
 *     value TEAM_FILTER_ENEMY); otherwise it is used as stored. The
 *     filter is used only by the area-range path.
 *
 * The item id is also stored in data_fd2_ui_menu_cursor_idx.
 *
 * Two paths, chosen by the item's cast_range (a range code):
 * - Below RANGE_CODE_STRAIGHT_BASE: the targets are gathered by
 *   fd2_compute_aoe_targets around the aim tile, and the cursor pans
 *   there with the area overlay shown.
 * - RANGE_CODE_STRAIGHT_BASE and above: the targets are the units that
 *   fd2_scan_chars_along_line_with_team_filter finds on the
 *   (cast_range - RANGE_CODE_STRAIGHT_BASE) tiles from the caster
 *   toward the aim tile, always with the scan's filter value 0 (units
 *   not on TEAM_ENEMY). The caster turns toward the first target, its
 *   FIGANI intro and the rising pre-cast effect play, and the palette
 *   is brightened from VGA_DAC_LEVEL_COUNT down to 0. The aim tile is
 *   then pushed out from the cursor tile by the step count
 *   (cursor + steps * (aim - cursor) on each axis) and clamped to the
 *   map, both globals are overwritten with the result, the cursor pans
 *   there, 8 tile-map animation frames play and the cursor goes to the
 *   first target.
 *   The first target is read from target_idxs[0] without checking the
 *   target count, as the original does (0x15168, 0x152D8): with no
 *   target it is an unwritten byte of the frame.
 *   n_targets is still in EDI when fd2_play_figani_char_intro_animation
 *   is called (0x1511C, 0x15195).
 *
 * Both paths end in fd2_apply_use_effect_dispatch with the gathered
 * targets, then clear every unit's facing and
 * data_fd2_battle_pending_xp_credit, and return 0 (0x15307); both
 * callers ignore it.
 * ---------------------------------------------------------------- */
int fd2_execute_ai_item_use(uint32 caster_idx, uint32 team)
{
    const runtime_char *caster;
    const item_effect *item;
    uint32 team_filter;
    uint8 range_code;
    int n_targets;
    uint8 target_idxs[32];
    int brighten;
    int burst_frame;

    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    data_fd2_ui_menu_cursor_idx = fd2_get_inventory_slot_item_id(
        caster_idx, data_fd2_battle_ai_best_item_slot);
    item = fd2_get_item_effect_entry(data_fd2_ui_menu_cursor_idx);

    if (team == TEAM_ENEMY) {
        if (item->target_side == TEAM_FILTER_ENEMY) {
            team_filter = TEAM_FILTER_NOT_ENEMY;
        } else {
            team_filter = TEAM_FILTER_ENEMY;
        }
    } else {
        team_filter = (uint32)item->target_side;
    }

    fd2_pan_cursor_to_char(caster_idx);
    range_code = item->cast_range;

    /* "> base - 1" with the straight-line call first: the original
     * compares with 0xF and jumps to the area call (0x150CC). */
    if (range_code > RANGE_CODE_STRAIGHT_BASE - 1) {
        n_targets = fd2_scan_chars_along_line_with_team_filter(
            data_fd2_battle_ai_best_item_target_x,
            data_fd2_battle_ai_best_item_target_y,
            (uint32)target_idxs,
            (uint32)caster->pos_x, (uint32)caster->pos_y,
            range_code - RANGE_CODE_STRAIGHT_BASE, 0);
    } else {
        n_targets = fd2_compute_aoe_targets(
            data_fd2_battle_ai_best_item_target_x,
            data_fd2_battle_ai_best_item_target_y,
            (uint32)target_idxs,
            (uint32)item->area, 0, team_filter);
    }

    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    delay(200);
    data_fd2_battle_cursor_overlay_mode = (uint32)item->area + CURSOR_OVERLAY_AREA_0;

    if (range_code < RANGE_CODE_STRAIGHT_BASE) {
        fd2_pan_cursor_to_tile_animated(
            (int)data_fd2_battle_ai_best_item_target_x,
            (int)data_fd2_battle_ai_best_item_target_y);
    } else {
        fd2_face_char_toward_target(caster_idx, (uint32)target_idxs[0]);
        fd2_composite_battle_frame(1);
        fd2_wait_n_bios_ticks(1);
        fd2_wait_n_bios_ticks(2);
        fd2_play_figani_char_intro_animation(caster_idx);
        fd2_play_rising_pre_cast_effect(caster_idx, 0x50, -4);
        delay(200);
        for (brighten = VGA_DAC_LEVEL_COUNT; brighten >= 0; brighten--) {
            fd2_set_vga_palette_range_with_add(
                0, VGA_DAC_LAST_INDEX, (uint32)brighten);
            delay(4);
        }
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CLEAR_MARK;

        /* The range code becomes the step count in place (0x151E7). */
        range_code -= RANGE_CODE_STRAIGHT_BASE;
        data_fd2_battle_ai_best_item_target_x =
            data_fd2_battle_cursor_world_x +
            (uint32)range_code *
            (data_fd2_battle_ai_best_item_target_x -
             data_fd2_battle_cursor_world_x);
        if ((int)data_fd2_battle_ai_best_item_target_x >=
            (int)data_fd2_battle_map_width_tiles) {
            data_fd2_battle_ai_best_item_target_x =
                data_fd2_battle_map_width_tiles - 1;
        } else if ((int)data_fd2_battle_ai_best_item_target_x < 0) {
            data_fd2_battle_ai_best_item_target_x = 0;
        }
        data_fd2_battle_ai_best_item_target_y =
            data_fd2_battle_cursor_world_y +
            (uint32)range_code *
            (data_fd2_battle_ai_best_item_target_y -
             data_fd2_battle_cursor_world_y);
        if ((int)data_fd2_battle_ai_best_item_target_y >=
            (int)data_fd2_battle_map_height_tiles) {
            data_fd2_battle_ai_best_item_target_y =
                data_fd2_battle_map_height_tiles - 1;
        } else if ((int)data_fd2_battle_ai_best_item_target_y < 0) {
            data_fd2_battle_ai_best_item_target_y = 0;
        }

        data_fd2_battle_tile_map_anim_frame_counter = 0;
        fd2_pan_cursor_to_tile_animated(
            (int)data_fd2_battle_ai_best_item_target_x,
            (int)data_fd2_battle_ai_best_item_target_y);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        for (burst_frame = 1; burst_frame < 9; burst_frame++) {
            data_fd2_battle_tile_map_anim_frame_counter = (uint32)burst_frame;
            fd2_composite_battle_frame(1);
            fd2_wait_n_bios_ticks(1);
        }
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
        fd2_wait_n_bios_ticks(2);
        fd2_pan_cursor_to_char((uint32)target_idxs[0]);
    }

    fd2_apply_use_effect_dispatch(
        caster_idx, data_fd2_battle_ai_best_item_slot,
        (uint32)n_targets, (uint32)target_idxs);
    fd2_clear_all_chars_facing();
    data_fd2_battle_pending_xp_credit = 0;
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_attack_action_dispatch @ 0x14EF0
 *
 * Enemy-AI offensive action selector. Runs the three scorers
 * (physical attack, offensive spell, item use), then executes the
 * category with the strictly highest best score. Ties are resolved
 * as follows:
 *   - physical == spell > item: for a spell id below SPELL_EARTHQUAKE
 *     the spell is cast unless its base damage is below the caster's
 *     AP minus the physical target's DP; otherwise the caster's
 *     AI_FLAG_PREFER_PHYSICAL bit picks physical over the spell.
 *   - physical == item > spell: AI_FLAG_PREFER_PHYSICAL picks
 *     physical, otherwise the item is used.
 *   - spell > physical and spell == item: the spell is cast.
 * Returns 0 when all three best scores are below
 * AI_SCORE_ACTION_THRESHOLD; otherwise resets the cursor overlay and
 * returns 1, including a three-way tie where no action is executed.
 * team is only passed through to every scorer and executor.
 * ---------------------------------------------------------------- */
int fd2_attack_action_dispatch(uint32 char_idx, uint32 team)
{
    runtime_char *caster;
    runtime_char *target;
    const spell_effect *spell;
    uint32 prefer_physical;
    int ap_minus_dp;

    fd2_ai_score_physical_attack(char_idx, team);
    fd2_ai_score_offensive_spell(char_idx, team);
    fd2_ai_score_item_use(char_idx, team);

    caster = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    target = &data_fd2_battle_runtime_char_array_ptr[
        data_fd2_battle_ai_best_physical_target_idx];
    /* masked as a byte before widening, as the original (0x14F4C-0x14F52) */
    prefer_physical = (uint8)(caster->ai_class & AI_FLAG_PREFER_PHYSICAL);
    ap_minus_dp = (int)caster->ap - (int)target->dp;

    if (data_fd2_battle_ai_best_physical_score < AI_SCORE_ACTION_THRESHOLD &&
        data_fd2_battle_ai_best_spell_score < AI_SCORE_ACTION_THRESHOLD &&
        data_fd2_battle_ai_best_item_score < AI_SCORE_ACTION_THRESHOLD)
        return 0;

    if (data_fd2_battle_ai_best_physical_score > data_fd2_battle_ai_best_spell_score &&
        data_fd2_battle_ai_best_physical_score > data_fd2_battle_ai_best_item_score) {
        fd2_execute_ai_physical_attack(char_idx, team);
    } else if (data_fd2_battle_ai_best_physical_score == data_fd2_battle_ai_best_spell_score &&
               data_fd2_battle_ai_best_physical_score > data_fd2_battle_ai_best_item_score) {
        spell = fd2_get_spell_effect_entry(data_fd2_battle_ai_best_spell_id);
        if (data_fd2_battle_ai_best_spell_id < SPELL_EARTHQUAKE) {
            if ((int)spell->damage >= ap_minus_dp)
                fd2_execute_ai_offensive_spell(char_idx, team);
            else
                fd2_execute_ai_physical_attack(char_idx, team);
        } else if (prefer_physical == 0) {
            fd2_execute_ai_offensive_spell(char_idx, team);
        } else {
            fd2_execute_ai_physical_attack(char_idx, team);
        }
    } else if (data_fd2_battle_ai_best_physical_score == data_fd2_battle_ai_best_item_score &&
               data_fd2_battle_ai_best_physical_score > data_fd2_battle_ai_best_spell_score) {
        if (prefer_physical != 0)
            fd2_execute_ai_physical_attack(char_idx, team);
        else
            fd2_execute_ai_item_use(char_idx, team);
    } else if (data_fd2_battle_ai_best_spell_score > data_fd2_battle_ai_best_physical_score &&
               data_fd2_battle_ai_best_spell_score >= data_fd2_battle_ai_best_item_score) {
        fd2_execute_ai_offensive_spell(char_idx, team);
    } else if (data_fd2_battle_ai_best_item_score > data_fd2_battle_ai_best_physical_score &&
               data_fd2_battle_ai_best_item_score > data_fd2_battle_ai_best_spell_score) {
        fd2_execute_ai_item_use(char_idx, team);
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_enemy_turn_action_dispatcher @ 0x13A9F
 *
 * Take the turn of the AI-controlled unit char_idx. team is the side
 * whose turn it is (TEAM_ENEMY or TEAM_NPC); it is only passed on to
 * the scoring, movement and attack functions. A dead unit or one that
 * cannot act returns at once.
 *
 * The low nibble of runtime_char.ai_class selects the behaviour
 * (enum ai_class); ai_param1 and ai_param2 are its operands:
 *   0  attack; else move to the best position; else advance toward
 *      the nearest unit of the other side; else rest.
 *   1  attack; else move to the best position; else rest.
 *   2  attack; else score a physical attack, then rest when the
 *      score function returns 0 (it always does).
 *   3  attack; else walk toward the unit whose char_id is ai_param1
 *      (rest when it cannot move); when no unit has that char_id,
 *      the reposition / advance of class 0 instead.
 *   4  walk toward the tile (ai_param1, ai_param2); else rest.
 *   5  attack; else go for the pickup of tile event ai_tile_event:
 *      when it is already taken or no tile carries the event, the
 *      reposition / advance of class 0. A unit that ends its walk on
 *      the tile takes the pickup: an item (DROP_ITEM) goes into its
 *      inventory, and an item or gold becomes its drop record; other
 *      kinds only mark the event taken. It then becomes class 7.
 *   7  walk toward the tile (ai_param1, ai_param2), else rest; a unit
 *      that stands on the tile afterwards leaves the map
 *      (fd2_mark_char_as_dead).
 *   8  nothing: returns without the end-of-turn handling.
 *   9  walk toward the unit whose char_id is ai_param1, else rest;
 *      class 0 when no unit has that char_id.
 *   10 attack; else as class 4.
 *   11 cast the best offensive spell when its score is at least
 *      AI_SCORE_ACTION_THRESHOLD; then score a physical attack and
 *      make it when its score is at least the threshold, else move
 *      to the best position, else rest. The spell runs before the
 *      physical scoring, so the drop target it reads
 *      (data_fd2_battle_ai_best_physical_target_idx) is the one left
 *      by an earlier evaluation.
 *   6, 12-15 no action.
 * Every class except 8 ends the turn the same way: the tile event of
 * the unit's tile with TILE_EVENT_TRIGGER_ACTION, the acted mark,
 * clearing every unit's facing, and a redraw of the battle frame.
 * ---------------------------------------------------------------- */
void fd2_enemy_turn_action_dispatcher(uint32 char_idx, uint32 team)
{
    runtime_char *actor;
    const runtime_char *target;
    int ai_class;
    /* ai_param1 / ai_param2 also hold the kind and param of the pickup in
     * the AI_CLASS_ATTACK_LOOT_TILE path: the original keeps both in the
     * same stack slots (0x13CD2, 0x13CDA) and compares the kind signed
     * (0x13CDD). */
    int ai_param1;
    int ai_param2;
    int tile_event;  /* int: as uint32 the registers differ from the original (0x13AEB) */
    int found;
    int acted;
    /* x, y; filled by fd2_find_tile_with_attribute_match. A byte array,
     * not a tile_pos: with the struct the stack slots of ai_param1 and
     * ai_param2 trade places against the original (0x13AE0, 0x13AE8). */
    uint8 pickup_pos[2];

    /* Byte arithmetic, not &array[char_idx]: the original computes the
     * offset first and adds the array pointer last (0x13AB8-0x13AC8). */
    actor = (runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                            + char_idx * RUNTIME_CHAR_SIZE);
    if (actor->flags & (CHARFLAG_DEAD | CHARFLAG_CANNOT_ACT))
        return;

    /* Masked as a byte, then widened (0x13AD4-0x13AD9). */
    ai_class = (uint8)(actor->ai_class & AI_CLASS_MASK);
    ai_param1 = actor->ai_param1;
    ai_param2 = actor->ai_param2;
    tile_event = actor->ai_tile_event;

    if (ai_class == AI_CLASS_ATTACK_SEEK_ADVANCE) {
attack_seek_advance:
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
seek_advance:
        if (fd2_ai_seek_optimal_position(char_idx, team) != 0)
            goto end_turn;
        acted = fd2_ai_advance_to_nearest_team_target(char_idx, team);
        goto rest_if_idle;
    } else if (ai_class == AI_CLASS_ATTACK_SEEK) {
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
        acted = fd2_ai_seek_optimal_position(char_idx, team);
        goto rest_if_idle;
    } else if (ai_class == AI_CLASS_ATTACK_ONLY) {
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
        acted = fd2_ai_score_physical_attack(char_idx, team);
        goto rest_if_idle;
    } else if (ai_class == AI_CLASS_ATTACK_CHASE_CHAR) {
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
        found = fd2_find_char_by_id_or_template(ai_param1);
        if (found == CHAR_IDX_NONE)
            goto seek_advance;
        target = (const runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                                       + found * RUNTIME_CHAR_SIZE);
        fd2_pan_cursor_to_char(char_idx);
        if (fd2_ai_walk_to_target_tile(target->pos_x, target->pos_y,
                                       char_idx, team) == 0)
            fd2_ai_pass_turn_with_heal(char_idx);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    } else if (ai_class == AI_CLASS_MOVE_TO_TILE) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
walk_to_param_tile:
        fd2_pan_cursor_to_char(char_idx);
        acted = fd2_ai_walk_to_target_tile(ai_param1, ai_param2,
                                           char_idx, team);
rest_if_idle:
        if (acted == 0)
            fd2_ai_pass_turn_with_heal(char_idx);
    } else if (ai_class == AI_CLASS_ATTACK_LOOT_TILE) {
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_char(char_idx);
        if (data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] != 0)
            goto seek_advance;
        if (fd2_find_tile_with_attribute_match(tile_event,
                                               (uint32)pickup_pos) != 0)
            goto seek_advance;
        if (fd2_ai_walk_to_target_tile(pickup_pos[0], pickup_pos[1],
                                       char_idx, team) == 0)
            fd2_ai_pass_turn_with_heal(char_idx);
        actor = (runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                            + char_idx * RUNTIME_CHAR_SIZE);
        if (actor->pos_x == pickup_pos[0] && actor->pos_y == pickup_pos[1]) {
            ai_param1 = data_fd2_tile_event_data_table_ptr->pickups[tile_event].kind;
            ai_param2 = data_fd2_tile_event_data_table_ptr->pickups[tile_event].param;
            if (ai_param1 < DROP_EVENT) {
                actor->drop.kind = (uint8)ai_param1;
                actor->drop.param = (uint16)ai_param2;
                if (ai_param1 == DROP_ITEM)
                    fd2_add_item_to_inventory(char_idx, ai_param2);
            }
            data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] = 1;
            fd2_play_sfx_sample_from_bank(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_TREASURE, 1);
            fd2_tick_tile_event_animations();
            /* The whole byte is written: the high nibble is cleared too
             * (0x13D20). */
            actor->ai_class = AI_CLASS_ESCAPE_AT_TILE;
        }
    } else if (ai_class == AI_CLASS_ESCAPE_AT_TILE) {
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_char(char_idx);
        if (fd2_ai_walk_to_target_tile(ai_param1, ai_param2,
                                       char_idx, team) == 0)
            fd2_ai_pass_turn_with_heal(char_idx);
        actor = (runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                            + char_idx * RUNTIME_CHAR_SIZE);
        if (actor->pos_x == ai_param1 && actor->pos_y == ai_param2)
            fd2_mark_char_as_dead(char_idx);
    } else if (ai_class == AI_CLASS_SKIP_TURN) {
        return;
    } else if (ai_class == AI_CLASS_FOLLOW_CHAR) {
        found = fd2_find_char_by_id_or_template(ai_param1);
        if (found == CHAR_IDX_NONE)
            goto attack_seek_advance;
        target = (const runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                                       + found * RUNTIME_CHAR_SIZE);
        fd2_pan_cursor_to_char(char_idx);
        acted = fd2_ai_walk_to_target_tile(target->pos_x, target->pos_y,
                                           char_idx, team);
        goto rest_if_idle;
    } else if (ai_class == AI_CLASS_ATTACK_MOVE_TO_TILE) {
        if (fd2_attack_action_dispatch(char_idx, team) != 0)
            goto end_turn;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        goto walk_to_param_tile;
    } else if (ai_class == AI_CLASS_SCORED_ACTION) {
        fd2_ai_score_offensive_spell(char_idx, team);
        if (data_fd2_battle_ai_best_spell_score >= AI_SCORE_ACTION_THRESHOLD)
            fd2_execute_ai_offensive_spell(char_idx, team);
        fd2_ai_score_physical_attack(char_idx, team);
        if (data_fd2_battle_ai_best_physical_score >= AI_SCORE_ACTION_THRESHOLD) {
            fd2_execute_ai_physical_attack(char_idx, team);
        } else if (fd2_ai_seek_optimal_position(char_idx, team) == 0) {
            fd2_ai_pass_turn_with_heal(char_idx);
        }
    }

end_turn:
    actor = (runtime_char *)((uint8 *)data_fd2_battle_runtime_char_array_ptr
                            + char_idx * RUNTIME_CHAR_SIZE);
    fd2_check_tile_event_post_action(actor->pos_x, actor->pos_y,
                                     TILE_EVENT_TRIGGER_ACTION);
    fd2_mark_char_acted_this_turn(char_idx);
    fd2_clear_all_chars_facing();
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * Battle AI scratch state for offensive ITEM use (zero-initialized
 * BSS scalars). Target-tile members of the ai_best_item_* result
 * group; the score (0x53C33) and slot (0x53C3F) members live in
 * btl_aisc.c. fd2_ai_score_item_use stores the winning candidate
 * tile here; fd2_execute_ai_item_use reads them to drive the AOE /
 * projectile resolution and tile animation (compared signed and
 * clamped to the map bounds).
 * ---------------------------------------------------------------- */

/* 0x53C37: best item-use target tile X coordinate (zero-init BSS scalar).
            Writer @0x15811 stores the winning candidate X as a full dword
            (MOV [0x53C37],EAX) where the source is a byte tile coord
            zero-extended into the dword (MOVZX @0x1583A). fd2_execute_ai_item_use
            reads it many times (@0x150EB/0x1510E/0x15155/0x15281), rewrites it
            in-place during the long-range projectile interpolation, and clamps
            it signed to [0, data_fd2_battle_map_width_tiles-1]. Unsigned tile
            coordinate. First target member of the ai_best_item_* result group
            (X @0x53C37, Y @0x53C3B); analogue of
            data_fd2_battle_ai_best_spell_target_x @0x53C27. */
uint32 data_fd2_battle_ai_best_item_target_x;

/* 0x53C3B: best item-use target tile Y coordinate (zero-init BSS scalar).
            Writer @0x1581A stores the winning candidate Y as a full dword
            (MOV [0x53C3B],EAX) where the source is a byte tile coord
            zero-extended into the dword (MOVZX @0x15841). fd2_execute_ai_item_use
            reads it many times (@0x150E5/0x15108/0x1514F/0x1527B), rewrites it
            in-place during the long-range projectile interpolation, and clamps
            it signed to [0, data_fd2_battle_map_height_tiles-1]. Unsigned tile
            coordinate. Second target member of the ai_best_item_* result group
            (X @0x53C37, Y @0x53C3B); analogue of
            data_fd2_battle_ai_best_spell_target_y @0x53C2B. */
uint32 data_fd2_battle_ai_best_item_target_y;

/*
 * btl_turn.c — Battle turn cycle: turn loop, XP/level-up, drops, status tick, queries
 */

#include "fd2.h"
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_tick_status_effects_and_show_messages @ 0x1A866
 *
 * Start-of-phase status tick for one team. team takes the enum team
 * values; only living units whose team field equals it are processed.
 * fd2_run_full_turn_cycle calls it once per phase, right after the
 * chapter turn events of that phase.
 *
 * Pass 1 (poison): each poisoned unit loses hp_max /
 * STATUS_POISON_DAMAGE_DIVISOR HP, clamped at 0. The damage is the
 * [NUMBER] of the GAME_TEXT_POISON_DAMAGE page, shown in the unit's
 * portrait dialog after the camera pans to it.
 *
 * Between the passes, fd2_play_death_animation_and_mark_dead handles
 * the units the poison killed, without processing their drops (items, gold,
 * events and dialogs are lost), then the current chapter's post-action handler runs.
 *
 * Pass 2 (countdown): every non-zero status_turns entry of each unit
 * is decremented. An entry that reaches 0 shows the page
 * GAME_TEXT_STATUS_ENDED_BASE + slot and recomputes the unit's combat
 * stats so the expired buff is dropped. Poison is counted down here
 * too, after its damage in pass 1. The team and death checks sit in
 * the inner loop and are repeated for every slot.
 * ---------------------------------------------------------------- */
void fd2_tick_status_effects_and_show_messages(uint32 team)
{
    int char_idx;
    runtime_char *rc;
    int damage;
    int hp;
    int slot;

    /* Both loops skip with continue: the original increments before the
       loop test (0x1A878, 0x1A95B, 0x1A97E). */
    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        if (rc->status_turns[STATUS_POISON] == 0) {
            continue;
        }
        if (rc->team != team) {
            continue;
        }
        /* (int) keeps the byte TEST of the original (0x1A8A9). */
        if (rc->flags & (int)CHARFLAG_DEAD) {
            continue;
        }
        hp = rc->hp_current;
        /* Signed division as in the original (IDIV at 0x1A8C1). */
        damage = (int)rc->hp_max / STATUS_POISON_DAMAGE_DIVISOR;
        data_fd2_dialog_last_action_value_param = damage;
        hp -= damage;
        if (hp < 0) {
            hp = 0;
        }
        rc->hp_current = (uint16)hp;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_to_char((uint32)char_idx);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        fd2_dialog_open_speaker_portrait(rc->form_id);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_POISON_DAMAGE,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_clear_keyboard_buffer();
        fd2_wait_ticks_or_keypress_with_palette(10);
        fd2_close_battle_dialog_with_slide_out();
    }

    fd2_play_death_animation_and_mark_dead();
    data_fd2_chapter_post_action_handler_table
        [data_fd2_chapter_current_chapter_id](0);

    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        for (slot = 0; slot < STATUS_SLOT_COUNT; slot++) {
            if (rc->team != team) {
                continue;
            }
            if (rc->flags & (int)CHARFLAG_DEAD) {
                continue;
            }
            if (rc->status_turns[slot] == 0) {
                continue;
            }
            rc->status_turns[slot]--;
            if (rc->status_turns[slot] != 0) {
                continue;
            }
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
            fd2_pan_cursor_to_char((uint32)char_idx);
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
            fd2_dialog_open_speaker_portrait(rc->form_id);
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_STATUS_ENDED_BASE + slot,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_clear_keyboard_buffer();
            fd2_wait_ticks_or_keypress_with_palette(10);
            fd2_close_battle_dialog_with_slide_out();
            fd2_recalculate_combat_stats((uint32)char_idx);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_find_char_at_cursor_pos @ 0x12C0D
 *
 * Return the index of the first living unit (any team) standing on the
 * battle cursor's map tile, or CHAR_IDX_NONE when the tile has none.
 * Dead units still occupying the tile are skipped.
 * ---------------------------------------------------------------- */
int fd2_find_char_at_cursor_pos(void)
{
    int char_idx;
    runtime_char *rc;
    uint32 tile_x;
    uint32 tile_y;

    rc = data_fd2_battle_runtime_char_array_ptr;
    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        /* Both coordinates are read before the first comparison, as in the
         * original (0x12C2F-0x12C3C). */
        tile_x = rc->pos_x;
        tile_y = rc->pos_y;
        if (tile_x == data_fd2_battle_cursor_world_x
            && tile_y == data_fd2_battle_cursor_world_y
            && !fd2_check_char_is_dead((uint32)char_idx)) {
            return char_idx;
        }
        rc++;
    }
    return CHAR_IDX_NONE;
}

/* ----------------------------------------------------------------
 * fd2_find_char_by_id_or_template @ 0x12C60
 *
 * Returns the slot index of the first living unit in
 * data_fd2_battle_runtime_char_array_ptr whose char_id equals
 * char_id, or CHAR_IDX_NONE when there is no such unit. The
 * enemy AI uses the index to find the character it chases; the
 * dialog script reads the speaker's portrait and map position from
 * the record left by the side effect below.
 *
 * Side effect: data_fd2_dialog_current_speaker_char_ptr is cleared,
 * then set to the record of the matching character:
 * - each battle unit with the char_id, as the scan reaches it, so a
 *   living match leaves its own unit and a match that is only dead
 *   leaves the last dead unit (the return value is still
 *   CHAR_IDX_NONE);
 * - only when no battle unit has the char_id at all, the last party
 *   roster record (data_fd2_shared_menu_party_roster_buffer_ptr, the
 *   same runtime_char layout) with the char_id, or NULL when the
 *   roster has none either.
 * ---------------------------------------------------------------- */
int fd2_find_char_by_id_or_template(uint32 char_id)
{
    int idx;
    runtime_char *record;

    /* One index and one record pointer serve both scans (ESI and EBX in
     * both loops, 0x12C81/0x12C71 and 0x12CC1/0x12CBB); separate variables
     * for the roster scan move it to other registers and merge the two
     * returns into one exit. The pointer is loaded before the speaker
     * pointer is cleared (0x12C71, 0x12C77), and each step advances the
     * pointer before the index (0x12C85-0x12C88, 0x12CC5-0x12CC8). */
    record = data_fd2_battle_runtime_char_array_ptr;
    data_fd2_dialog_current_speaker_char_ptr = 0;
    for (idx = 0; idx < data_fd2_battle_runtime_char_count; record++, idx++) {
        if (record->char_id == char_id) {
            data_fd2_dialog_current_speaker_char_ptr = record;
            if (!fd2_check_char_is_dead(idx)) {
                return idx;
            }
        }
    }
    if (data_fd2_dialog_current_speaker_char_ptr == 0) {
        record = (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
        for (idx = 0; idx < data_fd2_shared_menu_party_member_count; record++, idx++) {
            if (record->char_id == char_id) {
                data_fd2_dialog_current_speaker_char_ptr = record;
            }
        }
    }
    return CHAR_IDX_NONE;
}

/* ----------------------------------------------------------------
 * fd2_mark_char_acted_this_turn @ 0x13512
 *
 * Sets CHARFLAG_ACTED in the flags of the unit at index char_idx of
 * data_fd2_battle_runtime_char_array_ptr, marking it as having acted
 * this turn. The other flag bits are left unchanged. char_idx is not
 * range-checked.
 * ---------------------------------------------------------------- */
void fd2_mark_char_acted_this_turn(uint32 char_idx)
{
    data_fd2_battle_runtime_char_array_ptr[char_idx].flags |= CHARFLAG_ACTED;
}

/* ----------------------------------------------------------------
 * fd2_check_all_player_acted_or_incapacitated @ 0x13565
 *
 * End the player phase once no player unit can still act. A player unit
 * can still act while it is alive, has not acted this turn
 * (CHARFLAG_DEAD and CHARFLAG_ACTED both clear) and is not paralysed
 * (status_turns[STATUS_PARALYSIS] is 0). When none is left, the
 * function turns off data_fd2_ui_play_active_flag and the cursor
 * overlay, runs fd2_run_full_turn_cycle (the other teams' phases), and
 * then turns both back on.
 * ---------------------------------------------------------------- */
void fd2_check_all_player_acted_or_incapacitated(void)
{
    int char_idx;
    runtime_char *rc;
    int all_done;

    all_done = 1;
    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count;
         char_idx++) {
        rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        if ((rc->flags & (CHARFLAG_DEAD | CHARFLAG_ACTED)) == 0 &&
            rc->team == TEAM_PLAYER &&
            rc->status_turns[STATUS_PARALYSIS] == 0) {
            all_done = 0;
        }
    }
    /* compared with 1, not tested for nonzero (0x135AF CMP ECX,1) */
    if (all_done == 1) {
        data_fd2_ui_play_active_flag = 0;
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_run_full_turn_cycle();
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        data_fd2_ui_play_active_flag = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_check_tile_event_post_action @ 0x13A44
 *
 * Check the tile event of map tile (world_x, world_y) after a unit has
 * walked onto it or finished an action standing on it. trigger tells
 * which of the two happened (enum tile_event_trigger):
 * TILE_EVENT_TRIGGER_STEP_ON from every fd2_walk_step_*,
 * TILE_EVENT_TRIGGER_ACTION after a player or enemy action.
 *
 * A tile whose pickup class (TILE_ATTR_PICKUP_MASK) is set uses its tile
 * event number for chapter_battle_setup.pickups instead, and a tile with
 * tile event number 0 has no event; both are skipped. Otherwise the
 * entry step_events[tile event number - 1] of the chapter battle setup
 * is read. When its handler_idx is not CHAPTER_EVENT_HANDLER_NONE and its
 * trigger equals the trigger argument, handler_idx is stored in
 * data_fd2_chapter_pending_event_handler_idx, which the battle action
 * loops reset to CHAPTER_EVENT_HANDLER_NONE before a unit acts and use
 * to call data_fd2_chapter_event_handler_table after the action. Nothing
 * is written otherwise.
 * ---------------------------------------------------------------- */
void fd2_check_tile_event_post_action(uint32 world_x, uint32 world_y,
                                       uint32 trigger)
{
    tile_info tile;
    uint32 tile_event;
    uint32 handler_idx;
    uint32 event_trigger;

    fd2_read_tile_attribute_at_pos(world_x, world_y, &tile);
    /* (int): TEST byte [ESP+4],0x60 as in the original (0x13A64) */
    if ((tile.attr.flags & (int)TILE_ATTR_PICKUP_MASK) != 0)
        return;
    tile_event = tile.tile_event;
    if (tile_event == 0)
        return;
    /* Decremented in its own statement: the original keeps DEC EAX before
     * scaling (0x13A74); step_events[tile_event - 1] folds the -1 into the
     * displacement. */
    tile_event--;
    handler_idx =
        data_fd2_chapter_battle_setup_ptr->step_events[tile_event].handler_idx;
    event_trigger =
        data_fd2_chapter_battle_setup_ptr->step_events[tile_event].trigger;
    if (handler_idx != CHAPTER_EVENT_HANDLER_NONE &&
        event_trigger == trigger) {
        data_fd2_chapter_pending_event_handler_idx = handler_idx;
    }
}

/* ----------------------------------------------------------------
 * fd2_mark_char_as_dead @ 0x32975
 *
 * Mark runtime char slot char_idx as dead by storing CHARFLAG_DEAD into
 * its flags byte. The store replaces the whole byte rather than OR-ing
 * the dead bit in, so every other flag (CHARFLAG_CANNOT_ACT,
 * CHARFLAG_ACTED) is cleared at the same time. HP is left untouched;
 * fd2_check_char_is_dead reads back only the dead bit.
 *
 * char_idx is a slot index into data_fd2_battle_runtime_char_array_ptr,
 * not a character ID. Callers: chapter init/end scripts, a chapter event
 * handler, and the enemy-turn dispatcher (an escaping AI unit leaves the
 * field this way).
 * ---------------------------------------------------------------- */
void fd2_mark_char_as_dead(uint32 char_idx)
{
    data_fd2_battle_runtime_char_array_ptr[char_idx].flags = CHARFLAG_DEAD;
}

/* ----------------------------------------------------------------
 * fd2_set_combat_aux_block_byte_d_low4_for_char_range @ 0x3419C
 *
 * Give every runtime char slot in the inclusive range
 * [start_idx, end_idx] the AI class ai_class:
 *   ai_class field = (ai_class field & ~AI_CLASS_MASK) | ai_class.
 * The high 4 bits of the field are flags (AI_FLAG_PREFER_PHYSICAL,
 * AI_FLAG_HEAL_ITEM_PRIORITY) and are kept; only the class nibble is
 * replaced.
 *
 * start_idx and end_idx are slot indices into
 * data_fd2_battle_runtime_char_array_ptr, compared signed; when
 * start_idx > end_idx nothing is written. ai_class takes enum ai_class
 * values. It is OR-ed in without a mask, so a value above 0xF would also
 * set flag bits; every caller passes a class value (0, 3, 7 or 0xB).
 *
 * Callers are chapter event handlers that switch a group of enemies or
 * NPCs to another AI behavior at a story point.
 * ---------------------------------------------------------------- */
void fd2_set_combat_aux_block_byte_d_low4_for_char_range(
    int start_idx, int end_idx, uint32 ai_class)
{
    int i;
    runtime_char *unit;

    for (i = start_idx; i <= end_idx; i++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[i];
        unit->ai_class = (unit->ai_class & ~AI_CLASS_MASK) | (uint8)ai_class;
    }
}

/* ----------------------------------------------------------------
 * fd2_check_battle_end_condition @ 0x205BE
 *
 * Standard win/lose check, run after every action through the chapter
 * post-action handlers. Sets data_fd2_battle_end_code:
 *   BATTLE_END_VICTORY  - no living enemy unit is left;
 *   BATTLE_END_DEFEAT   - entry 0 of the runtime char array (the
 *                         protagonist 索爾) is dead; this is checked last,
 *                         so it wins over victory;
 *   BATTLE_END_CONTINUE - otherwise.
 * ---------------------------------------------------------------- */
void fd2_check_battle_end_condition(void)
{
    int i;
    runtime_char *unit;

    /* Assume victory until a living enemy unit is found. */
    data_fd2_battle_end_code = BATTLE_END_VICTORY;
    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[i];
        /* (int) cast: the original tests the flag byte in place
         * (TEST byte ptr [EAX+0x5],0x1 @ 0x206A0). */
        if (unit->team == TEAM_ENEMY &&
            (unit->flags & (int)CHARFLAG_DEAD) == 0) {
            data_fd2_battle_end_code = BATTLE_END_CONTINUE;
        }
    }
    /* (int) cast: TEST byte ptr [EAX+0x5],0x1 @ 0x206B3. */
    if ((data_fd2_battle_runtime_char_array_ptr->flags & (int)CHARFLAG_DEAD) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_check_battle_end_default_handler @ 0x205B4
 *
 * Default entry of the per-chapter post-action handler table
 * (data_fd2_chapter_post_action_handler_table @ 0x51B19). The 11
 * chapters with no bespoke win/lose rule (ch 1,3,4,5,6,7,8,9,11,14,24)
 * point their slot here; the other slots use chapter-specific handlers.
 *
 * Just runs the standard win/lose check via fd2_check_battle_end_condition.
 * char_idx is the argument every table entry receives: the index of the
 * unit that just acted (fd2_game_main_loop @ 0x1197A and the NPC and
 * enemy turn phases @ 0x1D89F, 0x1D96B, 0x1D9FB push it), or 0 after the
 * poison tick of fd2_tick_status_effects_and_show_messages @ 0x1A94B.
 * This default handler never reads it.
 *
 * In the original binary this entry is only the stack probe
 * (PUSH 0x4 / CALL __CHK @ 0x205B4) and then falls through into
 * fd2_check_battle_end_condition @ 0x205BE without a RET of its own;
 * a wrapper that calls fd2_check_battle_end_condition behaves the same.
 * ---------------------------------------------------------------- */
void fd2_check_battle_end_default_handler(uint32 char_idx)
{
    fd2_check_battle_end_condition();
}

/* ----------------------------------------------------------------
 * fd2_count_active_chars_for_team_filter @ 0x1B5F1 (1 caller)
 *
 * Count the units of one team that are still on the field, for the
 * headcounts of fd2_render_party_status_overview_content (called
 * once each with TEAM_ENEMY, TEAM_PLAYER and TEAM_NPC).
 *
 * team takes an enum team value and is compared with runtime_char.team.
 * All used entries of the battle array are scanned; a unit is counted
 * when its team matches, it is not UNIT_SWAMP_MONSTER, its race is not
 * RACE_DRAGON, and fd2_check_char_is_dead returns 0 for it. Returns the
 * number of units counted.
 *
 * Defined in front of fd2_collect_dead_char_drops, as in the original:
 * the two functions after it leave their loops with a JGE into the
 * shared return sequence at 0x1B64D (0x1B671, 0x1B6D5).
 * ---------------------------------------------------------------- */
int fd2_count_active_chars_for_team_filter(uint32 team)
{
    runtime_char *unit;
    int count;
    int i;

    count = 0;
    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[i];
        if (unit->team != team) {
            continue;
        }
        if (unit->form_id == UNIT_SWAMP_MONSTER) {
            continue;
        }
        if (unit->race_id == RACE_DRAGON) {
            continue;
        }
        if (!fd2_check_char_is_dead((uint32)i)) {
            count++;
        }
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_collect_dead_char_drops @ 0x1B653
 *
 * Copy the drop record of every unit that has just been killed and
 * whose drop is a scripted dialog, and return how many were copied.
 *
 * A unit is taken when CHARFLAG_DEAD is not set yet, its drop.kind is
 * DROP_DIALOG and its hp_current is 0. All used entries of the battle
 * array are scanned in index order, whatever their team. Nothing is
 * changed in the units: the caller marks them dead afterwards
 * (fd2_play_death_animation_and_mark_dead) and hands the copied
 * records to fd2_process_battle_drop_entries.
 *
 * out_buffer is the address of a drop_record array. Its size is not
 * checked: one record is written per unit taken. The only caller,
 * fd2_execute_ai_offensive_spell, passes a stack buffer that holds 4
 * records.
 *
 * fd2_collect_pending_death_drops is the same scan for every drop
 * kind other than DROP_NONE.
 * ---------------------------------------------------------------- */
int fd2_collect_dead_char_drops(uint32 out_buffer)
{
    runtime_char *unit;
    int count;
    int i;

    count = 0;
    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[i];
        /* Three skips, as in the original: each test jumps back to the
         * increment at 0x1B66A (0x1B689, 0x1B692, 0x1B69A). */
        if (unit->flags & (int)CHARFLAG_DEAD) {
            continue;
        }
        if (unit->drop.kind != DROP_DIALOG) {
            continue;
        }
        /* hp_current is unsigned: "> 0" (0x1B698 TEST, 0x1B69A JG)
         * leaves only the units at 0 HP. */
        if (unit->hp_current > 0) {
            continue;
        }
        memmove((drop_record *)out_buffer + count, &unit->drop,
                sizeof(drop_record));
        count++;
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_collect_pending_death_drops @ 0x1B6B7
 *
 * Gather the drops of the units that have just been killed but are
 * not marked dead yet. Scans all data_fd2_battle_runtime_char_count
 * records of the battle runtime_char array, whatever their team, and
 * for every unit without CHARFLAG_DEAD whose drop.kind is not
 * DROP_NONE and whose hp_current is 0, copies its drop_record to
 * out_buffer; the records are packed one after another in array
 * order. The units themselves are not modified.
 *
 * out_buffer is the address of the caller's drop_record buffer; the
 * function does not bound the number of records written. Returns the
 * number of records copied.
 *
 * The four callers (fd2_execute_ai_physical_attack,
 * fd2_player_inline_action_menu_dispatch, fd2_spell_selection_menu_main
 * and fd2_apply_use_effect_dispatch) call it once the action has been
 * resolved, then run fd2_play_death_animation_and_mark_dead and hand
 * the buffer and the count to fd2_process_battle_drop_entries.
 * ---------------------------------------------------------------- */
int fd2_collect_pending_death_drops(uint32 out_buffer)
{
    int drop_count;
    int char_idx;
    runtime_char *unit;

    drop_count = 0;
    /* The three skips are written as `continue`: the original puts the
     * increment in front of the loop test and every skip jumps back to
     * it (0x1B6CC-0x1B6CF, 0x1B6F1, 0x1B6FD, 0x1B705). */
    for (char_idx = 0;
         char_idx < data_fd2_battle_runtime_char_count;
         char_idx++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        if (unit->flags & (int)CHARFLAG_DEAD) {     /* 0x1B6ED TEST byte */
            continue;
        }
        if (unit->drop.kind == DROP_NONE) {
            continue;
        }
        if (unit->hp_current > 0) {                 /* 0x1B703-0x1B705 TEST / JG */
            continue;
        }
        memmove((void *)(out_buffer + drop_count * (int)sizeof(drop_record)),
                &unit->drop, sizeof(drop_record));
        drop_count++;
    }
    return drop_count;
}

/* ----------------------------------------------------------------
 * fd2_run_full_turn_cycle @ 0x1A30B (2 callers, 3 call sites)
 *
 * Runs everything from the end of the player phase to the start of the
 * next player turn: rest recovery, the NPC phase, the enemy phase and
 * the new-turn banner. Called by
 * fd2_check_all_player_acted_or_incapacitated (0x135C5) once every
 * player unit has acted, and twice by fd2_field_command_menu_loop
 * (0x17154, 0x17272) when the player ends the turn from the field menu.
 *
 * Rest recovery: every player unit that is alive, has not acted this
 * turn, is neither poisoned nor paralysed and is below max HP recovers
 * hp_max / 5, capped at hp_max, and is marked as acted. The test checks
 * CHARFLAG_DEAD | CHARFLAG_ACTED (0x1A361, 0x1A42A), so a unit that
 * acted does not rest. A first pass paints the resting units as a
 * one-colour silhouette and plays COMMON_SFX_HEAL if there is any; the
 * second pass applies the recovery and paints them normally again.
 *
 * Then the phases run in order. data_fd2_battle_end_code is checked
 * after each one and a non-zero value returns at once (the original
 * jumps to the shared epilogue at 0x10B46 from 0x1A4E0, 0x1A4FC,
 * 0x1A56D and 0x1A5A0):
 *   - NPC phase: chapter turn events and status ticks for TEAM_NPC,
 *     then fd2_npc_turn_phase_team1.
 *   - Enemy phase: BGM stop when the enemy-turn track differs from the
 *     player-turn track, enemy banner, acted flags cleared, chapter
 *     events and status ticks for TEAM_ENEMY, enemy-turn BGM, then
 *     fd2_enemy_turn_phase_team0.
 *   - New player turn: turn counter + 1, BGM stop when the tracks
 *     differ, player banner, acted flags cleared, player-turn BGM, the
 *     "TURN n" animation, chapter events and status ticks for
 *     TEAM_PLAYER, and the cursor back on character 0.
 *
 * The "TURN n" animation has two parts. The first draws the 9 frames
 * UI_SPRITE_TURN_BANNER_FIRST.. straight to the screen, with the turn
 * number from frame 7 on, restoring the screen under each frame after
 * its delay. The second draws the last frame and the number into the
 * work area at 4 heights (step * step rows below row 0x54 for step 2,
 * 3, 4 and 9; step 5 is turned into 9 at 0x1A760) and copies the
 * battle view to the screen each time.
 *
 * Mode 2 of fd2_paint_char_sprite_at_world_with_mode takes the
 * silhouette colour from the low byte of the stride (0x1C8 -> 0xC8);
 * the last argument 0xFD (0x1A37B) is passed on to
 * fd2_tile_blit_24x24_solid_color, which does not read it.
 *
 * Written to match the original's instructions:
 *   - pause_ticks is written only at 0x1A31C and passed as the tick
 *     count of the two waits after the recovery passes (0x1A3E7,
 *     0x1A4B0); the original keeps it in a stack slot and pushes it
 *     from there. any_resting is a byte in the next stack slot
 *     (0x1A323, 0x1A39B, 0x1A3CE).
 *   - The silhouette call adds the work-area offset as a pointer and
 *     the blit after the loop as an integer, so the sum is computed
 *     at each use (0x1A388, 0x1A3B1) instead of once before the loop.
 *   - The "TURN n" loops reuse i as the step, pc to hold the saved
 *     screen block (EBX, 0x1A65D, 0x1A6D0) and hp_current to hold the
 *     row (EDI, 0x1A6A8-0x1A6E7), as the original does; separate
 *     variables get other registers.
 *   - The original's last instruction jumps to the epilogue shared
 *     with a function in another file (0x1A7B8 -> 0x10B46); here the
 *     function has its own.
 * ---------------------------------------------------------------- */
void fd2_run_full_turn_cycle(void)
{
    int pause_ticks;
    uint8 any_resting;
    int i;
    runtime_char *pc;
    int hp_current;
    int hp_max;

    pause_ticks = 0;
    any_resting = 0;
    fd2_wait_n_bios_ticks(1);

    /* Rest recovery, pass 1: paint the resting units as silhouettes. */
    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        pc = &data_fd2_battle_runtime_char_array_ptr[i];
        hp_current = pc->hp_current;
        hp_max = pc->hp_max;
        if (pc->team != TEAM_PLAYER) {
            continue;
        }
        if (pc->flags & ((int)CHARFLAG_DEAD | (int)CHARFLAG_ACTED)) {
            continue;
        }
        if (pc->status_turns[STATUS_POISON] != 0) {
            continue;
        }
        if (pc->status_turns[STATUS_PARALYSIS] != 0) {
            continue;
        }
        if (hp_current == hp_max) {
            continue;
        }
        fd2_paint_char_sprite_at_world_with_mode(
            (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
            WORK_AREA_PITCH, (uint32)i, CHAR_SPRITE_PAINT_SILHOUETTE, 0xFD);
        any_resting = 1;
    }
    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    if (any_resting) {
        fd2_play_sfx_with_handle(
            (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_HEAL, 1);
    }
    fd2_wait_n_bios_ticks((uint32)pause_ticks);

    /* Rest recovery, pass 2: recover HP and paint them normally. */
    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        pc = &data_fd2_battle_runtime_char_array_ptr[i];
        hp_current = pc->hp_current;
        hp_max = pc->hp_max;
        if (pc->team != TEAM_PLAYER) {
            continue;
        }
        if (pc->flags & ((int)CHARFLAG_DEAD | (int)CHARFLAG_ACTED)) {
            continue;
        }
        if (pc->status_turns[STATUS_POISON] != 0) {
            continue;
        }
        if (pc->status_turns[STATUS_PARALYSIS] != 0) {
            continue;
        }
        if (hp_current == hp_max) {
            continue;
        }
        hp_current += hp_max / 5;
        if (hp_current > hp_max) {
            hp_current = hp_max;
        }
        pc->hp_current = (uint16)hp_current;
        fd2_paint_char_sprite_at_world_with_mode(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH, (uint32)i, CHAR_SPRITE_PAINT_NORMAL, 0);
        fd2_mark_char_acted_this_turn((uint32)i);
    }
    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    fd2_wait_n_bios_ticks((uint32)pause_ticks);
    fd2_composite_battle_frame(0);

    /* NPC phase. */
    fd2_fire_chapter_turn_events_for_phase(TEAM_NPC);
    fd2_tick_status_effects_and_show_messages(TEAM_NPC);
    if (data_fd2_battle_end_code != 0) {
        return;
    }
    fd2_maybe_load_speed_mode_sfx_bank();
    fd2_npc_turn_phase_team1();
    fd2_maybe_free_speed_mode_sfx_bank();
    if (data_fd2_battle_end_code != 0) {
        return;
    }

    /* Enemy phase. */
    if (data_fd2_audio_per_chapter_player_turn_bgm_track[data_fd2_chapter_current_chapter_id] !=
        data_fd2_audio_per_chapter_enemy_turn_bgm_track[data_fd2_chapter_current_chapter_id]) {
        fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
    }
    fd2_animate_phase_banner_slide_in(UI_SPRITE_PHASE_BANNER_ENEMY);
    delay(0x14);
    fd2_animate_phase_banner_slide_out(UI_SPRITE_PHASE_BANNER_ENEMY);
    fd2_clear_all_chars_acted_flag();
    fd2_composite_battle_frame(0);
    fd2_fire_chapter_turn_events_for_phase(TEAM_ENEMY);
    fd2_tick_status_effects_and_show_messages(TEAM_ENEMY);
    if (data_fd2_battle_end_code != 0) {
        return;
    }
    fd2_set_bgm_track_with_fade(
        (uint32)data_fd2_audio_per_chapter_enemy_turn_bgm_track[data_fd2_chapter_current_chapter_id],
        BGM_LOOP_FOREVER);
    fd2_maybe_load_speed_mode_sfx_bank();
    fd2_enemy_turn_phase_team0();
    fd2_maybe_free_speed_mode_sfx_bank();
    if (data_fd2_battle_end_code != 0) {
        return;
    }

    /* New player turn. */
    data_fd2_battle_turn_counter = data_fd2_battle_turn_counter + 1;
    if (data_fd2_audio_per_chapter_player_turn_bgm_track[data_fd2_chapter_current_chapter_id] !=
        data_fd2_audio_per_chapter_enemy_turn_bgm_track[data_fd2_chapter_current_chapter_id]) {
        fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
    }
    fd2_animate_phase_banner_slide_in(UI_SPRITE_PHASE_BANNER_PLAYER);
    delay(0x96);
    fd2_animate_phase_banner_slide_out(UI_SPRITE_PHASE_BANNER_PLAYER);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_clear_all_chars_acted_flag();
    fd2_composite_battle_frame(0);
    fd2_set_bgm_track_with_fade(
        (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[data_fd2_chapter_current_chapter_id],
        BGM_LOOP_FOREVER);

    /* "TURN n", part 1: 9 frames on the screen. pc holds the saved
     * screen block here (see the header). */
    for (i = 0; i < 9; i++) {
        pc = (runtime_char *)fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, SCREEN_BASE, SCREEN_PITCH,
            0x78, 0x54, (uint32)(i + UI_SPRITE_TURN_BANNER_FIRST));
        if (i > 6) {
            fd2_render_decimal_number_to_buffer(
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91), SCREEN_PITCH,
                data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);
        }
        delay(0x46);
        if (i == 8) {
            delay(500);
        }
        fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)pc,
                                         SCREEN_BASE, SCREEN_PITCH);
    }

    /* "TURN n", part 2: 4 steps in the work area. pc holds the saved
     * block and hp_current the row (see the header). */
    for (i = 2; i < 6; i++) {
        if (i == 5) {
            i = 9;
        }
        hp_current = i * i;
        pc = (runtime_char *)fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            0x74, (uint32)(hp_current + 0x54), UI_SPRITE_TURN_BANNER_LAST);
        hp_current += 0x5A;
        fd2_render_decimal_number_to_buffer(
            (uint32)(hp_current * WORK_AREA_PITCH) +
                ((uint32)data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 0xA7)),
            WORK_AREA_PITCH, data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
        fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)pc,
                                         (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                                         WORK_AREA_PITCH);
    }

    fd2_composite_battle_frame(0);
    delay(200);
    data_fd2_battle_next_ready_unit_search_idx = 0;
    fd2_fire_chapter_turn_events_for_phase(TEAM_PLAYER);
    fd2_tick_status_effects_and_show_messages(TEAM_PLAYER);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_pan_cursor_to_char(0);
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_fire_chapter_turn_events_for_phase @ 0x1A813 (1 caller)
 *
 * Fire the chapter turn events scheduled for the current turn and the
 * given phase.
 *
 * phase is the team whose turn starts next (it takes the values of
 * enum team): fd2_run_full_turn_cycle passes TEAM_NPC before the NPC
 * turn, TEAM_ENEMY before the enemy turn and TEAM_PLAYER before the
 * player turn (0x1A4C5, 0x1A552, 0x1A78B), each time just before
 * fd2_tick_status_effects_and_show_messages for the same team.
 *
 * All CHAPTER_TURN_EVENT_COUNT entries of turn_events in the battle
 * setup that data_fd2_chapter_battle_setup_ptr points to are scanned
 * in order. For each entry whose turn equals data_fd2_battle_turn_counter
 * and whose phase equals the argument, the chapter event handler
 * data_fd2_chapter_event_handler_table[handler_idx] is called with
 * argument 0. The pointer and the entry are read again for every entry
 * (0x1A831), so a handler that rewrites a later entry's turn byte
 * affects the rest of the same scan. handler_idx is not range checked.
 * Both comparisons are equality tests on zero-extended bytes
 * (0x1A840-0x1A852); no turn value is treated specially. In turn 255 the unused
 * entries of the enemy phase (turn 0xFF, handler_idx 0xFF) match as well: the call
 * goes through a value past the end of the table and the game hangs.
 *
 * The original leaves the loop through JGE 0x190A9 into the
 * POP ESI / POP EBX / RET tail of fd2_player_inline_action_menu_dispatch
 * in another file; this function has its own copy of that tail.
 * ---------------------------------------------------------------- */
void fd2_fire_chapter_turn_events_for_phase(uint32 phase)
{
    int i;

    for (i = 0; i < (int)CHAPTER_TURN_EVENT_COUNT; i++) {
        if (data_fd2_chapter_battle_setup_ptr->turn_events[i].turn ==
                data_fd2_battle_turn_counter &&
            data_fd2_chapter_battle_setup_ptr->turn_events[i].phase == phase) {
            data_fd2_chapter_event_handler_table
                [data_fd2_chapter_battle_setup_ptr->turn_events[i].handler_idx](0);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_process_battle_drop_entries @ 0x1AA1D
 *
 * Apply entry_count drop records to one unit. entry_array_ptr is the
 * address of a drop_record array (byte kind, uint16 param; 3 bytes each)
 * and recipient_idx is the runtime_char index of the unit that receives
 * them. Callers pass the drops that fd2_collect_dead_char_drops or
 * fd2_collect_pending_death_drops copied out of the units just killed,
 * or, in the drop event handlers, a one-entry array of their own.
 *
 * Each record starts by clearing the keyboard buffer, then by kind:
 *   DROP_ITEM   only for a recipient on TEAM_PLAYER: the name page of the
 *               item (param + GAME_TEXT_ITEM_NAME_BASE) goes to
 *               data_fd2_dialog_last_action_text_id_param, the portrait
 *               dialog shows GAME_TEXT_DROP_ITEM_GOT and the item is added
 *               with fd2_add_item_to_inventory. When the bag is full
 *               (INVENTORY_ADD_FULL) the player is asked
 *               GAME_TEXT_BAG_FULL_DISCARD_PROMPT; on "yes" an item picked
 *               in fd2_inventory_selection_modal_dispatch is removed and
 *               the dropped one is added in its place, otherwise
 *               GAME_TEXT_ITEM_DISCARDED is shown and the drop is lost.
 *   DROP_GOLD   only for a recipient on TEAM_PLAYER: param goes to
 *               data_fd2_dialog_last_action_value_param, the portrait
 *               dialog shows GAME_TEXT_DROP_GOLD_GOT and the amount is
 *               added to data_fd2_shared_party_total_gold.
 *   DROP_EVENT  after delay(200), chapter event handler `param` of
 *               data_fd2_chapter_event_handler_table is called with
 *               recipient_idx; the index is not range checked.
 *   DROP_DIALOG page `param` of the current chapter text is shown.
 *   other kinds are skipped.
 * A DROP_ITEM or DROP_GOLD record for a recipient that is not on
 * TEAM_PLAYER ends the whole function: the remaining records are not
 * processed (0x1AC82, 0x1AB9C). entry_count is compared signed.
 *
 * In the bag-full flow the value returned by
 * fd2_get_inventory_slot_item_id and by the second
 * fd2_add_item_to_inventory call is not used (0x1AAF9, 0x1AB12), and the
 * combat stats are not recomputed when the item removed was equipped.
 *
 * The original leaves through JMP 0x22BBE into the ADD ESP,4 / POP EBP /
 * POP EDI / POP ESI / POP EBX / RET tail of a function in another file;
 * this function has its own copy of those instructions. The bag-full
 * flow writes delay(200) and the closing slide-out in both answers to the
 * prompt and the closing slide-out also in the not-full case: that is the
 * form that gives the original's merged tails (0x1AB4D, 0x1AB6A).
 * ---------------------------------------------------------------- */
void fd2_process_battle_drop_entries(uint32 recipient_idx,
                                     uint32 entry_count,
                                     uint32 entry_array_ptr)
{
    runtime_char *recipient;
    const drop_record *entry;
    int entry_idx;
    uint32 kind;
    uint32 param;
    int prompt_result;

    if (entry_count == 0) {
        return;
    }
    recipient = &data_fd2_battle_runtime_char_array_ptr[recipient_idx];

    for (entry_idx = 0; entry_idx < (int)entry_count; entry_idx++) {
        fd2_clear_keyboard_buffer();
        entry = (const drop_record *)(entry_idx * (int)sizeof(drop_record) +
                                      entry_array_ptr);
        param = entry->param;
        kind = entry->kind;

        if (kind == DROP_ITEM) {
            if (recipient->team != TEAM_PLAYER) {
                return;
            }
            data_fd2_dialog_last_action_text_id_param =
                param + GAME_TEXT_ITEM_NAME_BASE;
            fd2_dialog_open_speaker_portrait((uint32)recipient->form_id);
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_DROP_ITEM_GOT,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            if (fd2_add_item_to_inventory(recipient_idx, param) !=
                INVENTORY_ADD_FULL) {
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_battle_dialog_with_slide_out();
            } else {
                /* The bag is full: close the "got it" dialog and ask whether
                 * to discard something to make room. */
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_battle_dialog_with_slide_out();
                delay(100);
                fd2_dialog_open_speaker_portrait((uint32)recipient->form_id);
                fd2_display_dialog_scene(
                    (uint32)data_fd2_all_game_text_ptr,
                    GAME_TEXT_BAG_FULL_DISCARD_PROMPT,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                    DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                    DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                prompt_result = fd2_dialog_yes_no_prompt_loop();
                fd2_animate_dialog_page_advance_collapse();
                if (prompt_result == DIALOG_PROMPT_CONFIRMED &&
                    data_fd2_ui_menu_cursor_idx == 0) {
                    /* First choice (discard): pick the item to throw away; the
                     * dropped one takes its place. */
                    fd2_close_battle_dialog_with_slide_out();
                    if (fd2_inventory_selection_modal_dispatch(recipient_idx, 0)
                        != 0) {
                        fd2_get_inventory_slot_item_id(
                            recipient_idx, data_fd2_ui_menu_cursor_idx);
                        fd2_remove_inventory_slot_at(
                            recipient_idx, data_fd2_ui_menu_cursor_idx);
                        fd2_add_item_to_inventory(recipient_idx, param);
                        continue;
                    }
                    /* Cancelled in the bag: reopen the dialog and give the
                     * dropped item up on its first text line. */
                    delay(100);
                    fd2_dialog_open_speaker_portrait((uint32)recipient->form_id);
                    fd2_display_dialog_scene(
                        (uint32)data_fd2_all_game_text_ptr,
                        GAME_TEXT_ITEM_DISCARDED,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
                        SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                        DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR,
                        DIALOG_LINE_HEIGHT, 1);
                    delay(200);
                    fd2_close_battle_dialog_with_slide_out();
                } else {
                    /* Second choice or cancel: without reopening the dialog,
                     * give the dropped item up on its second text line. */
                    fd2_display_dialog_scene(
                        (uint32)data_fd2_all_game_text_ptr,
                        GAME_TEXT_ITEM_DISCARDED,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99,
                                   127 + DIALOG_LINE_HEIGHT),
                        SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                        DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR,
                        DIALOG_LINE_HEIGHT, 1);
                    delay(200);
                    fd2_close_battle_dialog_with_slide_out();
                }
            }
        } else if (kind == DROP_GOLD) {
            if (recipient->team != TEAM_PLAYER) {
                return;
            }
            fd2_dialog_open_speaker_portrait((uint32)recipient->form_id);
            data_fd2_dialog_last_action_value_param = param;
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_DROP_GOLD_GOT,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(0);
            fd2_close_battle_dialog_with_slide_out();
            data_fd2_shared_party_total_gold +=
                data_fd2_dialog_last_action_value_param;
        } else if (kind == DROP_EVENT) {
            delay(200);
            data_fd2_chapter_event_handler_table[param](recipient_idx);
        } else if (kind == DROP_DIALOG) {
            fd2_display_dialog_scene(
                (uint32)data_fd2_current_chapter_text_ptr, param, SCREEN_BASE,
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_roll_stat_gain_and_show_message @ 0x1E529 (2 callers)
 *
 * Roll the gain of one stat for a level-up or a promotion, and when the
 * gain is not 0 show its message and add it to the stat. The 2 calling
 * functions call it once per stat (10 call sites): AP, DP, DX, max HP and
 * max MP, each with the matching stat_growth_range of the
 * character_growth record and the matching message page:
 *   fd2_process_xp_and_level_up_for_char   (0x1E45F-0x1E4C7, per level)
 *   fd2_execute_class_promotion_with_dialog (0x31699-0x316F1)
 *
 * gain = growth_pair->min + (fd2_advance_rng_state() % range), where
 * range = growth_pair->max - growth_pair->min; the roll is skipped (no RNG
 * draw) when range is 0. Both bytes are zero-extended and the remainder is
 * a signed IDIV, so the gain lies in [min, max - 1]. The gain is stored in
 * data_fd2_dialog_last_action_value_param, which the message page prints
 * through DIALOG_OP_EMBED_NUMBER.
 *
 * When the gain is not 0:
 *   - row_idx PORTRAIT_DIALOG_TEXT_LAST_LINE (the bottom one of the four
 *     text lines) scrolls the portrait dialog text up one line and writes
 *     on the line above it instead;
 *   - the FDTXT entry 0 page dialog_text_id is drawn on text line row_idx
 *     of the right portrait dialog box;
 *   - *stat_ptr += gain (16-bit add);
 *   - row_idx advances to the next line.
 * Returns the line for the next message (row_idx unchanged when the gain
 * is 0).
 * ---------------------------------------------------------------- */
int fd2_roll_stat_gain_and_show_message(int16 *stat_ptr, const stat_growth_range *growth_pair,
                                        uint32 dialog_text_id, int row_idx)
{
    int min_gain;
    int range;
    int rand_extra;
    int gain;

    min_gain = (int)growth_pair->min;
    range = (int)growth_pair->max - min_gain;
    rand_extra = 0;
    if (range != 0) {
        rand_extra = (int)fd2_advance_rng_state() % range;
    }
    gain = min_gain + rand_extra;
    data_fd2_dialog_last_action_value_param = gain;

    if (gain != 0) {
        if (row_idx == PORTRAIT_DIALOG_TEXT_LAST_LINE) {
            row_idx = PORTRAIT_DIALOG_TEXT_LAST_LINE - 1;
            fd2_scroll_portrait_dialog_text_up_one_line();
        }
        fd2_clear_keyboard_buffer();
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, dialog_text_id,
            (uint32)row_idx * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)
                + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
            DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        /* The gain is read back from the global, not from the local
         * (0x1E5AB MOV AX,[0x53AE1]). */
        *stat_ptr = (int16)(*stat_ptr + (int16)data_fd2_dialog_last_action_value_param);
        row_idx++;
    }
    return row_idx;
}

/* ----------------------------------------------------------------
 * fd2_process_xp_and_level_up_for_char @ 0x1E292 (2 callers)
 *
 * Credit the EXP of the last action (data_fd2_battle_pending_xp_credit)
 * to one unit, showing the EXP message in the right portrait dialog box
 * and, for every 100 EXP, a level-up with its stat gains and the spells
 * learned at the new level. Callers: fd2_game_main_loop,
 * fd2_execute_ai_physical_attack.
 *
 * Nothing happens (the pending credit is left as it is) when the credit
 * is 0, the unit is dead, or the unit is already at its level limit:
 * LEVEL_MAX_GAIA_WARD for the forms CHAR_GAIA and CHAR_WARD, LEVEL_MAX for
 * every other form.
 *
 * The EXP to spend is the credit plus runtime_char.exp. While it is at
 * least EXP_PER_LEVEL (signed compare) the unit gains a level: the level-up
 * message, one roll for each of AP, DP, DX, max HP and max MP
 * (fd2_roll_stat_gain_and_show_message, the messages start on text line
 * 2), every spell of the form's spell_learning_entry whose level equals
 * the new level, and fd2_recalculate_combat_stats; then EXP_PER_LEVEL is
 * spent. A level-up that lands on LEVEL_XP_DISCARD (any form), or on
 * LEVEL_MAX_GAIA_WARD for CHAR_GAIA and CHAR_WARD, drops the EXP left
 * over, which ends the loop. So this function never takes a unit past
 * level LEVEL_XP_DISCARD from below it; a unit at or above it still enters.
 * The limit is tested on entry only, and only for equality (0x1E2EF), so a unit
 * at LEVEL_MAX - 1 can pass LEVEL_MAX and one above its limit keeps gaining levels.
 *
 * Finally the low byte of the EXP left over is stored in runtime_char.exp
 * (above 99 when a negative credit takes the sum below 0) and the pending credit is cleared.
 * ---------------------------------------------------------------- */
void fd2_process_xp_and_level_up_for_char(uint32 char_idx)
{
    runtime_char *unit;
    const character_growth *growth;
    int level;
    int form_id;
    int exp_left;
    int row_idx;
    const uint8 *learning;
    int pair_idx;
    uint32 spell_id;

    /* Text lines 0 and 1 hold the EXP and level-up messages; the stat and
     * spell messages start on line 2. */
    row_idx = 2;
    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    level = unit->level;
    form_id = unit->form_id;

    if (data_fd2_battle_pending_xp_credit == 0) {
        return;
    }
    if (unit->flags & (int)CHARFLAG_DEAD) {
        return;
    }
    /* Nested if/else: one compare per arm and a shared JZ (0x1E2E0-0x1E2F2). */
    if (form_id == CHAR_GAIA || form_id == CHAR_WARD) {
        if (level == LEVEL_MAX_GAIA_WARD) {
            return;
        }
    } else {
        if (level == LEVEL_MAX) {
            return;
        }
    }

    growth = fd2_get_char_growth_entry((int)unit->form_id);
    exp_left = data_fd2_battle_pending_xp_credit + (int)unit->exp;
    data_fd2_dialog_last_action_value_param = data_fd2_battle_pending_xp_credit;
    fd2_clear_keyboard_buffer();
    fd2_dialog_open_speaker_portrait((uint32)unit->form_id);
    fd2_display_dialog_scene(
        (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_EXP_GAINED, PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
        SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);

    while (exp_left >= EXP_PER_LEVEL) {
        fd2_clear_keyboard_buffer();
        unit->level++;
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LEVEL_UP,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 138),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        row_idx = fd2_roll_stat_gain_and_show_message(
            &unit->base_ap, &growth->ap, GAME_TEXT_AP_INCREASED, row_idx);
        row_idx = fd2_roll_stat_gain_and_show_message(
            &unit->base_dp, &growth->dp, GAME_TEXT_DP_INCREASED, row_idx);
        row_idx = fd2_roll_stat_gain_and_show_message(
            &unit->base_dx, &growth->dx, GAME_TEXT_DX_INCREASED, row_idx);
        row_idx = fd2_roll_stat_gain_and_show_message(
            (int16 *)&unit->hp_max, &growth->hp, GAME_TEXT_HP_MAX_INCREASED, row_idx);
        row_idx = fd2_roll_stat_gain_and_show_message(
            (int16 *)&unit->mp_max, &growth->mp, GAME_TEXT_MP_MAX_INCREASED, row_idx);

        if (growth->spell_learning_idx != SPELL_LEARNING_IDX_NONE) {
            /* The spell_learning_entry is read as bytes: pair pair_idx is
             * learning[pair_idx * 2] (spell_learning_pair.level) and
             * learning[pair_idx * 2 + 1] (.spell_id), each indexed
             * MOV EAX,EBX / [EDI+EAX*2] (0x1E374, 0x1E382); the pairs[]
             * member computes the pair address once instead. */
            learning = fd2_get_spell_learning_entry((int)growth->spell_learning_idx);
            for (pair_idx = 0; pair_idx < SPELL_LEARNING_PAIR_COUNT; pair_idx++) {
                /* continue: the increment sits before the test (0x1E36E). */
                if (unit->level != learning[pair_idx * 2]) {
                    continue;
                }
                spell_id = learning[pair_idx * 2 + 1];
                data_fd2_dialog_last_action_text_id_param = spell_id + GAME_TEXT_SPELL_NAME_BASE;
                fd2_grant_spell_to_char(char_idx, spell_id);
                fd2_display_dialog_scene(
                    (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_SPELL_LEARNED,
                    (uint32)row_idx * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)
                        + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            }
        }

        fd2_recalculate_combat_stats(char_idx);
        level = unit->level;
        exp_left -= EXP_PER_LEVEL;
        /* Two assignments: the else-if arm sits after the loop and jumps
         * to the first one (0x1E4F6-0x1E4FF). */
        if ((form_id == CHAR_GAIA || form_id == CHAR_WARD) && level == LEVEL_MAX_GAIA_WARD) {
            exp_left = 0;
        } else if (level == LEVEL_XP_DISCARD) {
            exp_left = 0;
        }
    }

    fd2_wait_ticks_or_keypress_with_palette(0xB);    /* up to 11 BIOS ticks */
    fd2_close_battle_dialog_with_slide_out();
    unit->exp = (uint8)exp_left;
    data_fd2_battle_pending_xp_credit = 0;
}

/* ----------------------------------------------------------------
 * fd2_kill_runtime_chars_from_index_to_end @ 0x35BBA (5 callers)
 *
 * Story-event mass kill: sets hp_current = 0 for every runtime_char from
 * start_char_idx up to the last used battle slot
 * (data_fd2_battle_runtime_char_count - 1, all teams), then lets
 * fd2_play_death_animation_and_mark_dead animate and mark every char
 * whose HP is now 0. The comparison is signed (JL at 0x35BE9), so a
 * start index at or past the used-slot count clears nothing.
 *
 * Callers pass a chapter-specific literal slot (0x10, 0x12, 0x14); in
 * chapters 27, 28 and 30 it is the first slot after the party, so the
 * event wipes every non-party unit.
 * Callers: fd2_chapter_29_end @ 0x2548C,
 *   fd2_chapter_event_handler_35__ch23_mech_captain_defeat @ 0x35321,
 *   fd2_chapter_event_handler_40__ch27_mech_captain_defeat @ 0x358EA,
 *   fd2_chapter_event_handler_47__ch28_mech_captain_defeat @ 0x35B6B,
 *   fd2_chapter_event_handler_53__ch30_final_boss_defeat @ 0x36088.
 * ---------------------------------------------------------------- */
void fd2_kill_runtime_chars_from_index_to_end(int32 start_char_idx)
{
    int32 char_idx;

    for (char_idx = start_char_idx;
         char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        data_fd2_battle_runtime_char_array_ptr[char_idx].hp_current = 0;
    }
    fd2_play_death_animation_and_mark_dead();
}

/* data_fd2_dialog_last_action_value_param @ 0x53AE1
 *
 * The number that DIALOG_OP_EMBED_NUMBER prints in a page drawn by
 * fd2_display_dialog_scene (sprintf "%d", 0x160AE). The code that shows such a page
 * stores the number first: gold found, poison damage, experience, the gain of a
 * stat or of the movement range, the price of an item, the fee of a revival, or
 * the number (1..4) of a save slot.
 *
 * Several writers read it back after the page to apply the amount to the gold or
 * the stat. An empty chest or treasure spot (gold 0) does not store it, yet
 * fd2_handle_tile_event_interaction still adds the old value to the gold
 * (0x19432, 0x194E3).
 *
 * Signed: compared with the party's gold with JGE (0x2F2CB, 0x30F3E). */
int32 data_fd2_dialog_last_action_value_param = 0;

/* data_fd2_dialog_current_speaker_char_ptr @ 0x53C1B
 *
 * Record of the character fd2_find_char_by_id_or_template looked up last: a unit
 * of data_fd2_battle_runtime_char_array_ptr (the first living one, otherwise the
 * last dead one) or, when no unit has the char_id, a member of
 * data_fd2_shared_menu_party_roster_buffer_ptr. NULL when neither has it.
 *
 * fd2_display_dialog_scene reads it right after the lookup, for the speaker's
 * portrait (form_id) and map position (pos_x, pos_y) in
 * DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID and DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID, without
 * a check for NULL. The top opcode does not read it for the operand 0x27. The
 * enemy AI's lookups set it too, but only use the returned index. */
runtime_char *data_fd2_dialog_current_speaker_char_ptr = 0;

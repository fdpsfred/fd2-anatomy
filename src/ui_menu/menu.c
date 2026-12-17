/*
 * menu.c — Top-level per-frame game event / input dispatcher
 */

#include <stdlib.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_field_command_menu_loop @ 0x16F55  (1 caller: fd2_game_main_loop)
 *
 * Field command menu: the cross-shaped popup opened when the player
 * confirms on an empty tile. The four slots are
 *   MENU_SLOT_UP    status / save / load / leave submenu
 *                   (fd2_field_menu_status_save_load_quit_dispatch, whose
 *                   result is returned unchanged),
 *   MENU_SLOT_LEFT  march: "march out?" (GAME_TEXT_MARCH_PROMPT); on yes
 *                   every player unit that can still act walks toward the
 *                   cursor tile (running its pending chapter event handler)
 *                   and is marked as acted, then the rest of the turn runs,
 *   MENU_SLOT_RIGHT game options (fd2_game_options_menu_loop), after which
 *                   the menu opens again,
 *   MENU_SLOT_DOWN  end turn: "end this turn?" (GAME_TEXT_END_TURN_PROMPT);
 *                   on yes the rest of the turn runs.
 * A declined march or end-turn prompt shows GAME_TEXT_CANCELLED (@ 0x1716F).
 *
 * The sprite groups and the disabled flags are local arrays whose initial
 * values the compiler keeps at 0x51E9F and 0x53EF2 (REP MOVSD @ 0x16F71,
 * 0x16F81). The original shares one epilogue (0x16FD8 returns 1, 0x16FDD
 * returns EAX) with fd2_field_menu_status_save_load_quit_dispatch, which
 * jumps into it; fd2_game_main_loop opens the menu again on
 * FIELD_COMMAND_REOPEN.
 * ---------------------------------------------------------------- */
int /* enum field_command_result */ fd2_field_command_menu_loop(void)
{
    int32 sprite_groups[MENU_SLOT_COUNT] = { 7, 5, 6, 4 };
    int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
    int input_result;
    int dialog_result;
    runtime_char *pchar;
    uint32 char_idx;
    int cursor_world_x;
    int cursor_world_y;
    int unit_x;
    int unit_y;

    data_fd2_ui_menu_cursor_idx = MENU_SLOT_UP;
    fd2_open_settings_dialog_with_slide(sprite_groups, slot_disabled);
    do {
        input_result = fd2_settings_menu_input_step(sprite_groups,
            slot_disabled);
    } while (input_result == MENU_SELECT_PENDING);
    fd2_close_settings_dialog_with_slide(sprite_groups, slot_disabled);
    fd2_composite_battle_frame(0);

    if (input_result == MENU_SELECT_CANCELLED) {
        return FIELD_COMMAND_CLOSED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        return fd2_field_menu_status_save_load_quit_dispatch();
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_LEFT) {
        fd2_dialog_open_speaker_portrait(
            data_fd2_battle_runtime_char_array_ptr->form_id);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_MARCH_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        dialog_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if ((dialog_result == DIALOG_PROMPT_CONFIRMED)
                && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_MARCH_REPLY,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            cursor_world_x = data_fd2_battle_cursor_world_x;
            cursor_world_y = data_fd2_battle_cursor_world_y;
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
            data_fd2_ui_play_active_flag = 0;
            for (char_idx = 0;
                 (int)char_idx < (int)data_fd2_battle_runtime_char_count;
                 char_idx = char_idx + 1) {
                pchar = data_fd2_battle_runtime_char_array_ptr + char_idx;
                if (((pchar->flags & (CHARFLAG_DEAD | CHARFLAG_CANNOT_ACT | CHARFLAG_ACTED)) == 0)
                    && (pchar->team == TEAM_PLAYER)) {
                    unit_x = pchar->pos_x;
                    unit_y = pchar->pos_y;
                    fd2_pan_cursor_to_tile_animated(unit_x, unit_y);
                    data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
                    fd2_ai_walk_to_target_tile(cursor_world_x, cursor_world_y,
                        char_idx, 1);
                    if (data_fd2_chapter_pending_event_handler_idx
                            != CHAPTER_EVENT_HANDLER_NONE) {
                        data_fd2_chapter_event_handler_table
                            [data_fd2_chapter_pending_event_handler_idx](
                            char_idx);
                    }
                    fd2_clear_all_chars_facing();
                    fd2_mark_char_acted_this_turn(char_idx);
                }
            }
            fd2_composite_battle_frame(0);
            fd2_run_full_turn_cycle();
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
            data_fd2_ui_play_active_flag = 1;
            return FIELD_COMMAND_CLOSED;
        }
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_CANCELLED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        return FIELD_COMMAND_CLOSED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
        fd2_game_options_menu_loop();
        return FIELD_COMMAND_REOPEN;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_DOWN) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_END_TURN_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        dialog_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if ((dialog_result == DIALOG_PROMPT_CONFIRMED)
                && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_END_TURN_REPLY,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            data_fd2_ui_play_active_flag = 0;
            fd2_run_full_turn_cycle();
            data_fd2_ui_play_active_flag = 1;
            return FIELD_COMMAND_CLOSED;
        }
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_CANCELLED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        return FIELD_COMMAND_CLOSED;
    }

    return FIELD_COMMAND_REOPEN;
}

/* ----------------------------------------------------------------
 * fd2_game_main_loop @ 0x117E7  (1 caller: main)
 *
 * One pass of the player's battlefield input: waits for one key with
 * fd2_wait_for_input_with_idle and runs the command bound to it. main
 * calls it again while it returns PLAY_LOOP_CONTINUE.
 *
 *   Esc, Z, keypad 5   pan the cursor to the next player unit that can
 *                      still act this turn, searching round-robin from
 *                      data_fd2_battle_current_active_char_idx.
 *   Space, Enter       on an empty tile, open the field command menu;
 *                      on a unit that can be selected (not the swamp
 *                      monster, not a dragon), open the action menu of a
 *                      player unit that can act, or the status screen of
 *                      any other unit, then credit the EXP the action
 *                      earned (capped at EXP_GAIN_PER_ACTION_MAX) and run
 *                      the chapter's post-action handler, the end-of-turn
 *                      check and the chapter event the action triggered.
 *   F1, PgUp           tactical overview map.
 *   F2, Home           status screen of the selectable unit under the
 *                      cursor.
 *   arrow keys         move the cursor one tile, with the cursor sound.
 *   G and other keys   nothing.
 *
 * Returns PLAY_LOOP_CONTINUE on every path except the field command
 * menu, which returns PLAY_LOOP_QUIT when leaving the battlefield was
 * confirmed.
 * ---------------------------------------------------------------- */
int /* enum play_loop_result */ fd2_game_main_loop(void)
{
    int scancode;
    /* Two variables each serve two paths, as in the original's register
     * use: i (ESI) is the scan count and then the unit under the cursor
     * (0x11813, 0x118BA); j (EBX) is the unit being checked and then the
     * field command result (0x1180D, 0x118C8). */
    uint32 i;
    uint32 j;
    int found_actor;
    runtime_char *pchar;
    int team;

    scancode = fd2_wait_for_input_with_idle();

    if ((scancode == SCANCODE_ESC) || (scancode == SCANCODE_Z) || (scancode == SCANCODE_KEYPAD_5)) {
        /* Next unit that can act. The scan still runs through every unit
         * after one is found; found_actor makes the rest no-ops. */
        found_actor = 0;
        j = data_fd2_battle_current_active_char_idx;
        for (i = 0; (int)i < (int)data_fd2_battle_runtime_char_count;
             i = i + 1) {
            pchar = data_fd2_battle_runtime_char_array_ptr + j;
            if (((pchar->flags & (CHARFLAG_DEAD | CHARFLAG_CANNOT_ACT | CHARFLAG_ACTED)) == 0)
                && (pchar->team == TEAM_PLAYER)
                && (found_actor == 0)) {
                fd2_pan_cursor_to_char(j);
                /* the next search starts after this unit */
                data_fd2_battle_current_active_char_idx = j + 1;
                if (data_fd2_battle_current_active_char_idx
                        == data_fd2_battle_runtime_char_count) {
                    data_fd2_battle_current_active_char_idx = 0;
                }
                found_actor = 1;
            }
            j = j + 1;
            if (j == data_fd2_battle_runtime_char_count) {
                j = 0;
            }
        }
        fd2_clear_keyboard_buffer();
        return PLAY_LOOP_CONTINUE;
    }

    if ((scancode == SCANCODE_SPACE) || (scancode == SCANCODE_ENTER)) {
        /* if (x) rather than x != 0: CMP byte [mem],0 @ 0x11892 / 0x118A3 */
        if (data_fd2_ui_click_debounce_skip_count) {
            data_fd2_ui_click_debounce_skip_count =
                data_fd2_ui_click_debounce_skip_count - 1;
        }
        else {
            while (!data_fd2_chapter_init_done_flag) {
                fd2_set_chapter_init_done_flag();
            }
        }

        i = (uint32)fd2_find_char_at_cursor_pos();
        if (i == (uint32)CHAR_IDX_NONE) {
            do {
                j = (uint32)fd2_field_command_menu_loop();
            } while (j == (uint32)FIELD_COMMAND_REOPEN);
            if (j == (uint32)FIELD_COMMAND_CLOSED) {
                j = PLAY_LOOP_CONTINUE;
            }
            /* otherwise FIELD_COMMAND_LEAVE_BATTLEFIELD, which has the
             * value of PLAY_LOOP_QUIT */
            return (int)j;
        }

        pchar = data_fd2_battle_runtime_char_array_ptr + i;
        /* team is read before the store below (0x118EA) */
        team = pchar->team;
        data_fd2_battle_pending_xp_credit = 0;
        if ((pchar->form_id != UNIT_SWAMP_MONSTER) && (pchar->race_id != RACE_DRAGON)) {
            /* status screen first: the jumps at 0x11915 / 0x1191B go to it
             * and the action menu is placed after it (0x11930); the cast
             * keeps TEST byte [mem],imm (0x11917) */
            if ((team != TEAM_PLAYER)
                || ((pchar->flags & (int)CHARFLAG_ACTED) != 0)
                || (pchar->status_turns[STATUS_PARALYSIS] != 0)) {
                fd2_open_char_status_screen(i);
            }
            else {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_SELECT, 1);
                while (fd2_player_action_menu_loop(i) == 0) {
                }
            }

            fd2_composite_battle_frame(0);
            if (data_fd2_battle_pending_xp_credit > EXP_GAIN_PER_ACTION_MAX) {
                data_fd2_battle_pending_xp_credit = EXP_GAIN_PER_ACTION_MAX;
            }
            fd2_process_xp_and_level_up_for_char(i);
            data_fd2_chapter_post_action_handler_table
                [data_fd2_chapter_current_chapter_id](i);
            fd2_check_all_player_acted_or_incapacitated();
            if (data_fd2_chapter_pending_event_handler_idx != CHAPTER_EVENT_HANDLER_NONE) {
                data_fd2_chapter_event_handler_table
                    [data_fd2_chapter_pending_event_handler_idx](i);
            }
            data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;
            fd2_clear_keyboard_buffer();
        }
        return PLAY_LOOP_CONTINUE;
    }

    if (scancode == SCANCODE_G) {
        /* compared on its own, but takes the same exit as an unbound key */
        return PLAY_LOOP_CONTINUE;
    }

    if ((scancode == SCANCODE_F1) || (scancode == SCANCODE_PAGE_UP)) {
        fd2_open_tactical_overview_zoom();
        return PLAY_LOOP_CONTINUE;
    }

    if ((scancode == SCANCODE_F2) || (scancode == SCANCODE_HOME)) {
        i = (uint32)fd2_find_char_at_cursor_pos();
        if ((i != (uint32)CHAR_IDX_NONE)
            && (data_fd2_battle_runtime_char_array_ptr[i].form_id != UNIT_SWAMP_MONSTER)
            && (data_fd2_battle_runtime_char_array_ptr[i].race_id != RACE_DRAGON)) {
            fd2_open_char_status_screen(i);
        }
        return PLAY_LOOP_CONTINUE;
    }

    if (scancode == SCANCODE_UP) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        fd2_cursor_move_up();
        return PLAY_LOOP_CONTINUE;
    }
    if (scancode == SCANCODE_DOWN) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        fd2_cursor_move_down();
        return PLAY_LOOP_CONTINUE;
    }
    if (scancode == SCANCODE_LEFT) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        fd2_cursor_move_left();
        return PLAY_LOOP_CONTINUE;
    }
    if (scancode == SCANCODE_RIGHT) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        fd2_cursor_move_right();
    }
    return PLAY_LOOP_CONTINUE;
}

/* ----------------------------------------------------------------
 * fd2_player_action_menu_loop @ 0x18890  (1 caller: fd2_game_main_loop)
 *
 * One player-turn action of the unit char_idx (index into the
 * runtime_char array): marks its movement range, waits for the player to
 * pick a destination tile, walks there, then runs the action menu
 * (attack, spell, item, wait) until an action is carried out or the menu
 * is left with Esc.
 *
 * The movement cost row is the unit's own job, the DRAGON_KNIGHT row for
 * a flying unit (fd2_check_char_is_flying), or the GLADIATOR row for
 * DAKSE. The step buffer that fd2_pathfind_to_destination fills and
 * fd2_walk_path_animation_loop replays is one byte per remaining move
 * step; the original keeps two copies of its pointer (frame -0x20 and
 * -0x1C, 0x1891B / 0x18922): path_buf feeds the pathfinder, the walk and
 * the free on cancel, path_buf_copy only the frees after the action menu.
 * The step count is likewise kept twice (EDI and frame -0x28, 0x189FD /
 * 0x18A02): steps decides the walk, path_len only the unreachable test at
 * 0x18B24.
 *
 * Moving greys out the spell slot of the action menu, except for MITTI,
 * RODMAN and TINO_SWORD_MASTER.
 *
 * Returns 0 only when the action menu after not moving, or after moving
 * and undoing the move, is left with Esc while
 * data_fd2_battle_player_action_result_code is 0; the caller then calls
 * this function again. Every other path returns non-zero: 1 when the
 * destination pick is cancelled (0x189BE), when the destination is not
 * reachable (0x18B29) and when an action is carried out without moving;
 * the action menu's result when an action is carried out after moving;
 * data_fd2_battle_player_action_result_code (non-zero) when Esc leaves
 * the menu after an action already counted. On the unreachable path the
 * step buffer is not freed (0x18B29 jumps straight to 0x18B77).
 * ---------------------------------------------------------------- */
int fd2_player_action_menu_loop(uint32 char_idx)
{
    int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
    runtime_char *pchar;
    uint8 *move_cost_table;
    int move_range;
    uint32 cost_job;
    uint8 *path_buf;
    uint8 *path_buf_copy;
    uint32 origin_x;
    uint32 origin_y;
    int target_result;
    uint32 path_len;
    uint32 steps;
    int dispatch_result;

    data_fd2_battle_player_action_result_code = 0;
    data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;

    pchar = data_fd2_battle_runtime_char_array_ptr + char_idx;
    move_range = pchar->move_range;
    cost_job = pchar->job_id;
    if (fd2_check_char_is_flying(char_idx) != 0) {
        cost_job = JOB_DRAGON_KNIGHT;
    }
    else if (pchar->form_id == CHAR_DAKSE) {
        cost_job = JOB_GLADIATOR;
    }
    move_cost_table = fd2_get_movement_cost_table_for_job(cost_job);
    path_buf = (uint8 *)malloc(move_range);
    path_buf_copy = path_buf;

    fd2_mark_opposing_unit_tiles(1);
    fd2_init_movement_range_floodfill((uint32)move_cost_table,
        data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y,
        move_range, (uint32)data_fd2_battle_tile_map_ptr,
        (uint32)data_fd2_tile_attribute_flags_buffer_ptr);
    fd2_mark_char_occupant_tiles_for_team(char_idx, 1);

    origin_x = data_fd2_battle_cursor_world_x;
    origin_y = data_fd2_battle_cursor_world_y;
    fd2_wait_input_with_status_panel_repaint(char_idx);

    target_result = fd2_wait_for_action_target_input(TARGET_SELECT_MARKED_TILE, 0, (uint8 *)0);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    if (target_result == TARGET_RESULT_CANCELLED) {
        fd2_pan_cursor_to_tile_animated(origin_x, origin_y);
        free(path_buf);
        return 1;
    }

    fd2_mark_opposing_unit_tiles(1);
    path_len = fd2_pathfind_to_destination((uint32)move_cost_table,
        origin_x, origin_y, move_range, (uint32)path_buf,
        data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y, PATHFIND_MODE_PATH,
        (uint32)data_fd2_battle_tile_map_ptr, (uint32)data_fd2_tile_attribute_flags_buffer_ptr);
    steps = path_len;
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_to_tile_animated(origin_x, origin_y);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;

    if ((steps != 0) && (steps != PATHFIND_UNREACHABLE)) {
        fd2_walk_path_animation_loop(char_idx, (uint32)path_buf, steps);
        fd2_clear_all_chars_facing();
        if ((pchar->form_id != CHAR_MITTI) && (pchar->form_id != CHAR_RODMAN)
            && (pchar->form_id != CHAR_TINO_SWORD_MASTER)) {
            slot_disabled[MENU_SLOT_LEFT] = 1;
        }
        do {
            dispatch_result =
                fd2_player_inline_action_menu_dispatch(char_idx, slot_disabled, 1);
        } while (dispatch_result == INLINE_ACTION_REOPEN);
        if (dispatch_result == INLINE_ACTION_CANCELLED) {
            free(path_buf_copy);
            if (data_fd2_battle_player_action_result_code == 0) {
                /* Undo the move. */
                pchar = data_fd2_battle_runtime_char_array_ptr + char_idx;
                pchar->pos_x = (uint8)origin_x;
                pchar->pos_y = (uint8)origin_y;
                fd2_pan_cursor_to_tile_animated(origin_x, origin_y);
            }
            else {
                fd2_mark_char_acted_this_turn(char_idx);
                fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, TILE_EVENT_TRIGGER_ACTION);
            }
            return data_fd2_battle_player_action_result_code;
        }
        fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, TILE_EVENT_TRIGGER_ACTION);
        free(path_buf_copy);
        return dispatch_result;
    }
    if (path_len == 0) {
        do {
            dispatch_result =
                fd2_player_inline_action_menu_dispatch(char_idx, slot_disabled, 0);
        } while (dispatch_result == INLINE_ACTION_REOPEN);
        if (dispatch_result == INLINE_ACTION_CANCELLED) {
            free(path_buf_copy);
            if (data_fd2_battle_player_action_result_code != 0) {
                fd2_mark_char_acted_this_turn(char_idx);
                fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, TILE_EVENT_TRIGGER_ACTION);
            }
            return data_fd2_battle_player_action_result_code;
        }
        fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, TILE_EVENT_TRIGGER_ACTION);
        free(path_buf_copy);
        return 1;
    }
    /* Unreachable destination: the original returns without freeing the
     * step buffer (0x18B29). */
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_player_inline_action_menu_dispatch @ 0x18D8C  (1 caller:
 *                                          fd2_player_action_menu_loop)
 *
 * The action menu of a player unit on its destination tile: a cross menu
 * with attack (up), spell (left), item (right) and wait (down). char_idx
 * is the acting unit; slot_disabled points to the caller's four disabled
 * flags, indexed by enum menu_slot (non-zero greys the option out);
 * have_moved is 0 when the unit has not moved this turn.
 *
 * Before the menu opens:
 *   - attack is disabled when the unit has no weapon equipped, or when no
 *     enemy stands inside the weapon's reach from the cursor tile
 *     (fd2_compute_aoe_targets with range_max as the range code and
 *     range_min as the excluded inner radius, counting only);
 *   - item is disabled when the inventory is empty;
 *   - spell is disabled when the unit has no usable spell or is silenced.
 * data_fd2_battle_pending_xp_credit is cleared first. sprite_groups holds
 * the sprite group number of each corner of the menu dialog (up, left,
 * right, down); its initializer is the 16 bytes at 0x51ED5, copied into the
 * frame with REP MOVSD before the first call.
 *
 * After a confirmed option:
 *   attack: pick one of the enemies in reach, then face the target, play
 *           the combat, the deaths and the drops of the killed units;
 *   spell:  fd2_spell_selection_menu_main, then divide the pending EXP
 *           credit by the caster's level, plus ADVANCED_JOB_LEVEL_BONUS for
 *           an advanced job (signed division);
 *   item:   fd2_item_command_menu_dispatch; using an item gives no EXP;
 *   wait:   rest (fd2_ai_pass_turn_with_heal) when the unit has not moved,
 *           then the tile interaction of the tile it stands on.
 * This function marks the unit as having acted on the attack, spell and
 * wait paths; the item path does not call fd2_mark_char_acted_this_turn.
 *
 * Returns INLINE_ACTION_CANCELLED on Esc in the menu, INLINE_ACTION_REOPEN
 * when the target pick, the spell list or the item menu was cancelled (the
 * cursor goes back to the saved tile after a cancelled attack target), and
 * INLINE_ACTION_DONE when an action was carried out.
 *
 * fd2_find_char_at_cursor_pos's result (-1 when no unit is on the cursor
 * tile) goes to fd2_face_char_toward_target and fd2_play_full_combat_cinematic
 * unchecked (0x18FB3-0x18FC6).
 * ---------------------------------------------------------------- */
int /* enum inline_action_result */ fd2_player_inline_action_menu_dispatch(int char_idx,
    int32 *slot_disabled, int have_moved)
{
    int32 sprite_groups[MENU_SLOT_COUNT] = { 0, 1, 2, 3 };
    uint8 drops[100];
    runtime_char *pchar;
    const item_effect *weapon;
    uint32 weapon_slot;
    uint32 weapon_range_min;
    uint32 weapon_range_max;
    uint32 saved_cursor_x;
    uint32 saved_cursor_y;
    uint8 *candidates;
    int n_candidates;
    int pick;
    int target_idx;
    int input_result;
    int n_drops;
    int xp_divisor;

    slot_disabled[MENU_SLOT_UP] = 0;
    data_fd2_battle_pending_xp_credit = 0;

    weapon_slot = fd2_find_equipped_item_by_kind(char_idx, EQUIP_CLASS_WEAPON);
    if (weapon_slot == EQUIPPED_SLOT_NONE) {
        slot_disabled[MENU_SLOT_UP] = 1;
    }
    else {
        weapon = fd2_get_item_effect_entry(
            fd2_get_inventory_slot_item_id(char_idx, weapon_slot));
        weapon_range_min = weapon->range_min;
        weapon_range_max = weapon->range_max;
        if (fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
                data_fd2_battle_cursor_world_y, 0, weapon_range_max,
                weapon_range_min, TEAM_FILTER_ENEMY) == 0) {
            slot_disabled[MENU_SLOT_UP] = 1;
        }
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    }

    fd2_select_first_enabled_menu_slot(slot_disabled);
    fd2_open_settings_dialog_with_slide(sprite_groups, slot_disabled);

    if (fd2_count_occupied_inventory_slots(char_idx) == 0) {
        slot_disabled[MENU_SLOT_RIGHT] = 1;
    }
    if (fd2_build_usable_spell_list(char_idx, 0) == 0) {
        slot_disabled[MENU_SLOT_LEFT] = 1;
    }
    pchar = data_fd2_battle_runtime_char_array_ptr + char_idx;
    if (pchar->status_turns[STATUS_SILENCE] != 0) {
        slot_disabled[MENU_SLOT_LEFT] = 1;
    }
    fd2_select_first_enabled_menu_slot(slot_disabled);

    do {
        input_result = fd2_settings_menu_input_step(sprite_groups, slot_disabled);
    } while (input_result == MENU_SELECT_PENDING);
    fd2_close_settings_dialog_with_slide(sprite_groups, slot_disabled);
    fd2_composite_battle_frame(0);
    if (input_result == MENU_SELECT_CANCELLED) {
        return INLINE_ACTION_CANCELLED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        saved_cursor_x = data_fd2_battle_cursor_world_x;
        saved_cursor_y = data_fd2_battle_cursor_world_y;
        candidates = (uint8 *)malloc(TARGET_CANDIDATE_BUFFER_SIZE);
        n_candidates = fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
            data_fd2_battle_cursor_world_y, (uint32)candidates,
            weapon_range_max, weapon_range_min, TEAM_FILTER_ENEMY);
        pick = fd2_wait_for_action_target_input(TEAM_FILTER_ENEMY,
            n_candidates, candidates);
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
        free(candidates);
        if (pick == TARGET_RESULT_CANCELLED) {
            fd2_pan_cursor_to_tile_animated(saved_cursor_x, saved_cursor_y);
            return INLINE_ACTION_REOPEN;
        }
        target_idx = fd2_find_char_at_cursor_pos();
        fd2_face_char_toward_target(char_idx, target_idx);
        fd2_play_full_combat_cinematic(char_idx, target_idx);
        fd2_clear_all_chars_facing();
        n_drops = fd2_collect_pending_death_drops((uint32)drops);
        fd2_play_death_animation_and_mark_dead();
        fd2_process_battle_drop_entries(char_idx, n_drops, (uint32)drops);
        fd2_mark_char_acted_this_turn(char_idx);
        fd2_clear_keyboard_buffer();
    }
    else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_LEFT) {
        do {
            input_result = fd2_spell_selection_menu_main(char_idx);
        } while (input_result == SPELL_MENU_RETRY);
        if (input_result == SPELL_MENU_CANCELLED) {
            return INLINE_ACTION_REOPEN;
        }
        fd2_mark_char_acted_this_turn(char_idx);
        xp_divisor = pchar->level;
        if (pchar->job_id > JOB_BASIC_LAST) {
            xp_divisor += ADVANCED_JOB_LEVEL_BONUS;
        }
        data_fd2_battle_pending_xp_credit /= xp_divisor;
    }
    else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
        do {
            input_result = fd2_item_command_menu_dispatch(char_idx);
        } while (input_result == ITEM_MENU_RETRY);
        if (input_result == ITEM_MENU_CANCELLED) {
            return INLINE_ACTION_REOPEN;
        }
        data_fd2_battle_pending_xp_credit = 0;
    }
    else {
        if (have_moved == 0) {
            fd2_ai_pass_turn_with_heal(char_idx);
        }
        fd2_handle_tile_event_interaction(char_idx);
        fd2_mark_char_acted_this_turn(char_idx);
    }

    return INLINE_ACTION_DONE;
}

/* ---- file-scope data owned by menu.c ---- */

/*
 * data_fd2_ui_click_debounce_skip_count @ 0x51A42 (.object2), 1 byte.
 * Click/keypress debounce counter for the Space/Enter action path in
 * fd2_game_main_loop: while >0 it is decremented (one skipped press per
 * frame); once it reaches 0 the spin-wait-for-chapter-init logic engages.
 * Mutable state with a writer (DEC byte ptr [0x51A42]); initial value 0x03.
 */
uint8  data_fd2_ui_click_debounce_skip_count = 3;

/*
 * data_fd2_chapter_pending_event_handler_idx @ 0x51A8F (.object2), 4 bytes.
 * Index into data_fd2_chapter_event_handler_table of the tile event the
 * acting unit has just triggered, or CHAPTER_EVENT_HANDLER_NONE. The action
 * loops of the player, the NPC and the enemy phases set it to
 * CHAPTER_EVENT_HANDLER_NONE before a unit acts;
 * fd2_check_tile_event_post_action stores the handler index of the event
 * record of the tile the unit stands on when that record names this unit.
 * After the action the loops call the indexed handler with the unit's index
 * when the value is not CHAPTER_EVENT_HANDLER_NONE.
 * Accessed as a full dword; the stored value is an 8-bit index. Initial
 * value 0xFF.
 */
uint32 data_fd2_chapter_pending_event_handler_idx = CHAPTER_EVENT_HANDLER_NONE;

/*
 * data_fd2_battle_current_active_char_idx @ 0x53AE9 (.object2), 4 bytes.
 * Index of the party slot the turn cursor advances from -- a runtime battle
 * state scalar, zero-initialized (all bytes 0 in the image). The engine writes
 * it before it is ever read: fd2_load_save_and_init_engine sets it to 0 at the
 * end of a LOAD GAME, and fd2_run_full_turn_cycle sets it to 0 when a new player
 * turn begins. fd2_game_main_loop's "next actor" path reads it as the starting
 * slot, then writes back (slot+1, wrapping to 0 at party_member_count).
 * Accessed as a full dword (MOV EBX,dword ptr [0x53AE9] / MOV [0x53AE9],EAX);
 * used as an unsigned index into data_fd2_battle_runtime_char_array_ptr.
 */
uint32 data_fd2_battle_current_active_char_idx;

/*
 * data_fd2_battle_player_action_result_code @ 0x53C53 (.object2), 4 bytes.
 * Player-turn action outcome flag, a runtime battle-state scalar that is
 * zero-initialized in the image (all bytes 0). The engine always writes it
 * before reading: fd2_player_action_menu_loop stores 0 at its entry
 * (MOV dword ptr [0x53C53],0x0), then later returns it as the function's
 * int result; fd2_item_command_menu_dispatch stores 1 on a committed GIVE.
 * Read back as a full dword (MOV EAX,dword ptr [0x53C53]) and compared
 * against 0 (CMP dword ptr [0x53C53],0x0) on several re-prompt paths.
 * 0 = "cancelled / no commit, re-prompt"; non-zero = "action committed".
 */
uint32 data_fd2_battle_player_action_result_code;

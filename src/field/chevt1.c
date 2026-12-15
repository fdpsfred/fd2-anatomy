/*
 * chevt1.c — chapter turn-event handlers (group 1)
 *
 * fd2_chapter_event_handler_00__ch1_dialog_with_state @ 0x341DB
 *     (0 direct callers; dispatched as idx 0x00 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_01__ch1_dialog_with_state @ 0x342B5
 *     (0 direct callers; dispatched as idx 0x01 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_02__ch1_dialog_with_state @ 0x3431D
 *     (0 direct callers; dispatched as idx 0x02 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_03__ch1_dialog_with_state @ 0x34377
 *     (0 direct callers; dispatched as idx 0x03 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_04__ch1_hawat_berserk @ 0x343E2
 *     (0 direct callers; dispatched as idx 0x04 of the per-event
 *      handler table at 0x51B91 via the ch1 kill-drop path)
 * fd2_chapter_event_handler_05__ch13_thunk @ 0x34D68
 *     (0 direct callers; dispatched as idx 0x05 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_06__ch2_reinforcement @ 0x34422
 *     (0 direct callers; dispatched as idx 0x06 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_08__ch13_first_time @ 0x34DCD
 *     (0 direct callers; dispatched as idx 0x08 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_09__ch3_char_cond @ 0x344C2
 *     (0 direct callers; dispatched as idx 0x09 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0a__ch14_first_time @ 0x34E3B
 *     (0 direct callers; dispatched as idx 0x0A of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0b__ch4_dialog @ 0x34565
 *     (0 direct callers; dispatched as idx 0x0B of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0c__ch4_orc_flee @ 0x34594
 *     (0 direct callers; dispatched as idx 0x0C of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0d__ch15_dialog_with_state @ 0x34E90
 *     (0 direct callers; dispatched as idx 0x0D of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0e__ch5_dialog_with_state @ 0x345EA
 *     (0 direct callers; dispatched as idx 0x0E of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_0f__ch5_dialog_with_state @ 0x3462E
 *     (0 direct callers; dispatched as idx 0x0F of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_10__ch5_dialog @ 0x34696
 *     (0 direct callers; dispatched as idx 0x10 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_11__ch5_dialog_with_state @ 0x346C8
 *     (0 direct callers; dispatched as idx 0x11 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_12__ch15_dialog_with_state @ 0x34F02
 *     (0 direct callers; dispatched as idx 0x12 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_13__ch5_boss_defeat @ 0x34716
 *     (0 direct callers; dispatched as idx 0x13 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_14__ch6_dialog @ 0x347B1
 *     (0 direct callers; dispatched as idx 0x14 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_15__ch6_char_cond @ 0x347D9
 *     (0 direct callers; dispatched as idx 0x15 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_16__ch6_char_cond @ 0x34819
 *     (0 direct callers; dispatched as idx 0x16 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_17__ch6_captain_defeat @ 0x34844
 *     (0 direct callers; dispatched as idx 0x17 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_18__ch7_captain_defeat @ 0x348FC
 *     (0 direct callers; dispatched as idx 0x18 of the per-event
 *      handler table at 0x51B91)
 * fd2_show_chapter_intro_text_dialog_mode_3 @ 0x34906
 *     (entered by a tail JMP from fd2_chapter_event_handler_16__ch6_char_cond
 *      @ 0x3483F, and by fall-through from the __CHK prologue of
 *      fd2_chapter_event_handler_18__ch7_captain_defeat @ 0x34901, which
 *      fd2_chapter_event_handler_22__ch10_boss_defeat also JMPs into)
 * fd2_chapter_event_handler_19__ch7_first_time @ 0x34924
 *     (0 direct callers; dispatched as idx 0x19 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_1a__ch7_char_cond @ 0x3499B
 *     (0 direct callers; dispatched as idx 0x1A of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_1c__ch8_ai_ctrl @ 0x34A0E
 *     (1 caller: fd2_chapter_event_handler_1d__ch8_captain_defeat
 *      @ 0x34A3C; also dispatched as idx 0x1C of the per-event handler
 *      table at 0x51B91)
 * fd2_chapter_event_handler_1d__ch8_captain_defeat @ 0x34A3C
 *     (0 direct callers; dispatched as idx 0x1D of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_1e__ch9_laiting_defeat @ 0x34A7A
 *     (0 direct callers; dispatched as idx 0x1E of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_1f__ch9_reinforcement @ 0x34B5D
 *     (0 direct callers; dispatched as idx 0x1F of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_20__ch10_dialog @ 0x34BE2
 *     (0 direct callers; dispatched as idx 0x20 of the per-event
 *      handler table at 0x51B91)
 * fd2_spawn_group_1_and_show_dialog_page_1 @ 0x34BE7
 *     (no CALL reaches it; fd2_chapter_event_handler_20__ch10_dialog falls
 *      into it and fd2_chapter_event_handler_05__ch13_thunk JMPs to it
 *      @ 0x34D6D)
 * fd2_chapter_event_handler_21__ch10_dialog_with_state @ 0x34C1E
 *     (0 direct callers; dispatched as idx 0x21 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_22__ch10_boss_defeat @ 0x34C6C
 *     (0 direct callers; dispatched as idx 0x22 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_23__ch12_cinematic @ 0x34C76
 *     (0 direct callers; dispatched as idx 0x23 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_24__ch12_ai_ctrl @ 0x34CB3
 *     (0 direct callers; dispatched as idx 0x24 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_25__ch12_orc_leader_defeat @ 0x34CCC
 *     (0 direct callers; dispatched as idx 0x25 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_27__ch15_eye_gem_drop @ 0x34F74
 *     (0 direct callers; dispatched as idx 0x27 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_28__ch17_dialog_with_state @ 0x34FCB
 *     (0 direct callers; dispatched as idx 0x28 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_29__ch17_eye_gem_drop @ 0x34FF0
 *     (0 direct callers; dispatched as idx 0x29 of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_2a__ch18_dialog @ 0x3505F
 *     (0 direct callers; dispatched as idx 0x2A of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_2b__ch18_ai_ctrl @ 0x35091
 *     (0 direct callers; dispatched as idx 0x2B of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_2c__ch19_ai_ctrl @ 0x350A4
 *     (0 direct callers; dispatched as idx 0x2C of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_2d__ch19_ai_ctrl @ 0x350B9
 *     (0 direct callers; dispatched as idx 0x2D of the per-event
 *      handler table at 0x51B91)
 * fd2_chapter_event_handler_2e__ch19_reinforcement @ 0x350CC
 *     (0 direct callers; dispatched as idx 0x2E of the per-event
 *      handler table at 0x51B91)
 */

#include <string.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_00__ch1_dialog_with_state @ 0x341DB
 *
 * Chapter 1 arrival of 哈諾 (CHAR_HANNO). Steps:
 *   - build 哈諾's runtime char from his base and growth entries, then
 *     place the characters of spawn group 3 (spawn records whose
 *     spawn_group byte is 3) on the battlefield;
 *   - pan the view window to (5, 8), redraw the battle frame without the
 *     palette-cycle step, wait 100 ms, play cutscene event 7, drop
 *     pending keys and show dialog page 0xB of the chapter text (drawn
 *     straight to the screen, portrait blinking on);
 *   - cursor overlay off (CURSOR_OVERLAY_NONE);
 *   - place spawn group 7, redraw the frame, wait 100 ms, play cutscene
 *     event 8, drop pending keys and show dialog page 3;
 *   - reset every character's facing.
 *
 * Runs on chapter 1 turn 3, phase 1, as idx 0x00 of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read; no callee's return value is used.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_00__ch1_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_init_runtime_char_from_base_growth(CHAR_HANNO);
    fd2_load_chapter_portraits_and_dump_tmp(3);
    fd2_pan_cursor_and_window(5, 8);
    fd2_composite_battle_frame(1);
    delay(100);
    fd2_cutscene_event_trigger(7);
    fd2_clear_keyboard_buffer();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;

    fd2_load_chapter_portraits_and_dump_tmp(7);
    fd2_composite_battle_frame(1);
    delay(100);
    fd2_cutscene_event_trigger(8);
    fd2_clear_keyboard_buffer();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_01__ch1_dialog_with_state @ 0x342B5
 *
 * Chapter 1 reinforcements, turn 4: pan the battle view so its origin
 * moves to tile (0xB, 0x10), bring in the units of spawn group 4 with the
 * appearance animation, flush the keyboard buffer, redraw the battle
 * frame (argument 1: the palette-cycle animation is not advanced), play
 * cutscene event 3, reset the facing of every character and show dialog
 * page 4. A straight-line sequence; no call's return value is used.
 *
 * Runs as idx 0x01 of the per-event handler table at 0x51B91: chapter 1
 * turn_events[1] is (turn 4, idx 0x01, phase TEAM_ENEMY), so it fires
 * at the start of the enemy phase of turn 4. event_arg is the table's
 * uniform argument and is not read.
 *
 * 4 is a spawn_group value, not a party slot: the callee forwards it to
 * fd2_load_chapter_portraits_and_dump_tmp, which places the chapter's
 * spawn records of that group. In chapter 1 these are records 10..13,
 * four UNIT_THIEF enemies at level 2.
 *
 * The dialog call at 0x342F4..0x3431C (push the nine arguments, call,
 * remove them, restore EBX, return) is also the tail of
 * fd2_chapter_event_handler_02__ch1_dialog_with_state and
 * fd2_chapter_event_handler_03__ch1_dialog_with_state, which push their
 * own last eight arguments and jump to 0x3430D (from 0x34375 and
 * 0x343DD). The compiler merges the identical tails of the handlers; the
 * source writes every handler in full.
 *
 * Walkthrough: chapters/chapter_01.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_01__ch1_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(0xB, 0x10);
    fd2_animate_party_addition_with_appear_effect(4);
    fd2_clear_keyboard_buffer();
    fd2_composite_battle_frame(1);
    fd2_cutscene_event_trigger(3);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_02__ch1_dialog_with_state @ 0x3431D
 *   -- Event handler 0x02 (dispatch table 0x51B91, entry at 0x51B99):
 *      chapter 1 turn event, turn 5, phase 0 (the TEAM_ENEMY turn is
 *      about to start).
 *
 * The pirate reinforcements arrive at the lower left (walkthrough: at the
 * end of the player's turn 5 the pirate leader appears with four men in
 * the lower-left corner). In order:
 *   - pan the view window to tile origin (0, 0x10), the left map edge;
 *   - place the units of spawn group 5 with the appear effect; in the
 *     chapter 1 spawn records that group is one THIEF_BOSS (char_id
 *     0x61) and four THIEF (char_id 0x60);
 *   - flush the keyboard buffer;
 *   - recomposite the battle frame without stepping the palette-cycle
 *     animation (argument 1);
 *   - play cutscene event 4;
 *   - clear every character's facing;
 *   - show page 5 of the current chapter text (data_fd2_current_chapter_text_ptr)
 *     at SCREEN_BASE / SCREEN_PITCH with the standard dialog colors and
 *     line height, blink flag 1 (step the portrait blink animation per
 *     printed character).
 * No branches, no state written here, and no return value is used.
 *
 * void __cdecl(uint32 event_arg): the table's uniform argument, never
 * read. EBX is saved and restored; the __CHK(0x2C) stack-probe prologue
 * is omitted here.
 *
 * In the original the body ends at 0x34375 with a JMP into the tail of
 * fd2_chapter_event_handler_01__ch1_dialog_with_state at 0x3430D (push
 * data_fd2_current_chapter_text_ptr, CALL fd2_display_dialog_scene,
 * ADD ESP,0x24, POP EBX, RET), after pushing the other eight arguments
 * itself. The compiler merges identical handler tails; the source writes
 * the call in full.
 *
 * Walkthrough SOT: chapters/chapter_01.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_02__ch1_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(0, 0x10);
    fd2_animate_party_addition_with_appear_effect(5);
    fd2_clear_keyboard_buffer();
    fd2_composite_battle_frame(1);
    fd2_cutscene_event_trigger(4);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_03__ch1_dialog_with_state @ 0x34377
 *   -- Event handler 0x03 (dispatch table 0x51B91, entry at 0x51B9D):
 *      chapter 1 turn event, end of the player's turn 6 (phase 1).
 *
 * The 亞克斯王國 coast guard arrives: per the walkthrough, four coast
 * guard soldiers come out of the top-right corner to help the party.
 * The view pans to tile (0xB, 0xB), then
 * spawn group 6 is placed: in the chapter 1 FDFIELD.DAT spawn records
 * that group is records 19-22, four team-1 UNIT_SOLDIER_ALLY units.
 * data_fd2_chapter_init_phase_flag is 1 only around that call, so each
 * unit is placed on its record's desired tile without the free-tile
 * scan of fd2_init_runtime_char_for_battle (0x10CB7). The battle frame
 * is redrawn with the palette-cycle step skipped (argument 1), cutscene
 * event 6 plays, every character's facing is cleared, the keyboard
 * buffer is flushed, and page 6 of the current chapter text (the coast
 * guard's offer of help) is shown.
 *
 * Arguments of fd2_display_dialog_scene: page 6, output start SCREEN_BASE
 * and row pitch SCREEN_PITCH, glyph fill / shadow / background palette
 * indices DIALOG_TEXT_FILL_COLOR / DIALOG_TEXT_SHADOW_COLOR /
 * DIALOG_TEXT_BG_COLOR, line height DIALOG_LINE_HEIGHT in pixel rows, and
 * blink flag 1 (step the portrait blink animation per printed character).
 *
 * event_arg is the table's uniform cdecl argument and is never read; no
 * return value. The original saves EBX without using it; the __CHK(0x2C)
 * stack-probe prologue is compiler-injected and omitted here. After
 * pushing the last eight dialog arguments the original JMPs (0x343DD)
 * into the tail of fd2_chapter_event_handler_01__ch1_dialog_with_state
 * at 0x3430D (PUSH data_fd2_current_chapter_text_ptr, CALL
 * fd2_display_dialog_scene, ADD ESP,0x24, POP EBX, RET); that is the
 * compiler merging an identical tail, written here as a direct call.
 *
 * Walkthrough SOT: chapters/chapter_01.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_03__ch1_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(0xB, 0xB);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(6);     /* spawn group 6 */
    data_fd2_chapter_init_phase_flag = 0;
    fd2_composite_battle_frame(1);
    fd2_cutscene_event_trigger(6);
    fd2_clear_all_chars_facing();
    fd2_clear_keyboard_buffer();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_04__ch1_hawat_berserk @ 0x343E2
 *
 * Chapter 1, 哈瓦特 goes berserk: runtime_char slot 0xD gets TEAM_NPC,
 * so 哈瓦特 leaves the player's control and is moved by the AI, then
 * dialog page 7 of the chapter text is shown (drawn straight to the
 * screen, portrait blinking on).
 *
 * Reached through the kill-drop path, not a turn or tile-step hook:
 * chapter 1 spawn record 9 (CHAR_HANNO, spawn group 3) carries a
 * DROP_EVENT drop of param 4, so fd2_process_battle_drop_entries runs
 * idx 0x04 of the per-event handler table at 0x51B91 (entry 0x51BA1)
 * when 哈諾 dies. Slot 0xD is 哈瓦特: the 4 party slots come first,
 * the chapter init places spawn groups 1 and 2 (slots 4..0xB), and at
 * turn 3 fd2_chapter_event_handler_00__ch1_dialog_with_state places
 * group 3 (哈諾, slot 0xC) and then group 7 (spawn record 8, CHAR_HAWAT,
 * slot 0xD). event_arg is the table's uniform argument and is not read.
 *
 * The dialog call at 0x343FA..0x34421 (push the nine arguments, call,
 * remove them, return) is also the tail of
 * fd2_chapter_event_handler_11__ch5_dialog_with_state, which jumps to
 * 0x343FA from 0x34711. The compiler merges the identical tails of the
 * handlers; the source writes every handler in full.
 *
 * Walkthrough: chapters/chapter_01.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_04__ch1_hawat_berserk(uint32 event_arg)
{
    (void)event_arg;

    data_fd2_battle_runtime_char_array_ptr[0xD].team = TEAM_NPC;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_06__ch2_reinforcement @ 0x34422
 *
 * Chapter 2 second bandit wave. Steps:
 *   - pan the view window to (9, 1) and wait 100 ms;
 *   - place the characters of spawn group 3 (the six bandits of the
 *     second wave) with data_fd2_chapter_init_phase_flag set, so each
 *     one stands on its spawn record's desired tile instead of the
 *     nearest free tile; the flag is cleared again afterwards;
 *   - play cutscene event 0xD, wait 200 ms and show dialog page 4 of
 *     the chapter text (drawn straight to the screen, portrait blinking
 *     on), in which the villagers are told to flee south-east;
 *   - send the six villagers in runtime-char slots 5..0xA (team
 *     TEAM_NPC, AI class AI_CLASS_MOVE_TO_TILE) to tile (0x1A, 0xF) by
 *     rewriting their ai_param1 / ai_param2 destination. The slot range
 *     is the one fd2_chapter_02_post_action checks for the defeat
 *     condition.
 *
 * Runs at the end of the player's turn 3 of chapter 2, as idx 0x06 of
 * the per-event handler table at 0x51B91. event_arg is the table's
 * uniform argument and is not read; no callee's return value is used.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_06__ch2_reinforcement(uint32 event_arg)
{
    int32 i;

    (void)event_arg;

    fd2_pan_cursor_and_window(9, 1);
    delay(100);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(3);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0xD);
    delay(200);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    for (i = 5; i < 0xB; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].ai_param1 = 0x1A;
        data_fd2_battle_runtime_char_array_ptr[i].ai_param2 = 0x0F;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_07__ch13_dialog_with_state @ 0x34D72
 *   — Chapter 13 turn-event slot 1 (triggered at turn 9 / phase 0),
 *     dispatched as idx 0x07 of the per-event handler table at 0x51B91.
 *
 * ch13 turn-9 beat: the camera pans to world (0x1B, 5), portrait set 2
 * reloads — bracketed by setting data_fd2_chapter_init_phase_flag to 1
 * before the reload and back to 0 after, so the reload is treated as an
 * "init phase" load — cutscene event 0x2E plays, every character's facing
 * is reset, and dialog page 8 is shown. A straight-line, no-branch
 * sequence with no RNG, no numeric computation, and no CALL-return value
 * used.
 *
 * void __cdecl(uint event_arg) per the dispatch table at 0x51B91
 * (1-arg uniform cdecl); the body never reads the arg. EBX is not
 * touched; the __CHK(0x28) stack-probe prologue is compiler-injected
 * and omitted here.
 *
 * In the original binary this handler prepares its own 8 PUSHes (page=8
 * plus the fixed dialog geometry) and then JMPs (0x34DC8 -> 0x34C0F) into
 * the shared tail of fd2_spawn_group_1_and_show_dialog_page_1 (PUSH
 * data_fd2_current_chapter_text_ptr; CALL fd2_display_dialog_scene; ADD ESP,0x24; RET);
 * reproduced here as the inline call for Layer-2 equivalence.
 *
 * Walkthrough SOT: chapters/chapter_13.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_07__ch13_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(0x1B, 5);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(2);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0x2E);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_08__ch13_first_time @ 0x34DCD
 *
 * Chapter 13 hidden item (勇者徽章, the walkthrough's tile (24, 5)): when
 * the unit in runtime_char slot 0 ends up on the event tile, its
 * inventory still has a free slot and the event has not run yet, give it
 * ITEM_HERO_BADGE, show dialog page 0xB and set byte 0x10 of the
 * tile-event flags block to 1, so the item is given only once. In every
 * other case nothing happens and the event stays available.
 *
 * Runs as idx 0x08 of the per-event handler table at 0x51B91 when a unit
 * finishes its step or action on a tile whose step_events entry names
 * this handler (fd2_check_tile_event_post_action). The callers pass the
 * acting unit's runtime_char slot index; char_idx is that slot index, not
 * a char_id, and slot 0 is compared by index only. The original pushes
 * the argument itself (0x34DDE, 0x34DFE), so both inventory calls take
 * char_idx rather than a literal 0.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_08__ch13_first_time(uint32 char_idx)
{
    if (char_idx == 0 &&
        fd2_count_occupied_inventory_slots(char_idx) != INVENTORY_SLOT_COUNT &&
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] == 0) {
        fd2_add_item_to_inventory(char_idx, ITEM_HERO_BADGE);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_09__ch3_char_cond @ 0x344C2
 *
 * Chapter 3 turn event that runs only while 鐵諾 is alive: if the unit
 * in runtime_char slot 6 is not dead, place the characters of spawn
 * group 2 (spawn records whose spawn_group byte is 2), pan the view
 * window to (3, 0), wait 800 ms, pan it on to (3, 0x11), wait 200 ms and
 * show dialog page 4 of the chapter text (drawn straight to the screen,
 * portrait blinking on). If the unit is dead the whole event is skipped
 * (0x344D8 JNZ to the RET).
 *
 * 6 is a runtime_char slot index, not a char_id. Slot 6 is 鐵諾 in this
 * battle: fd2_chapter_03_end tests the same slot with
 * fd2_check_char_is_dead(6) and, when he survived, builds CHAR_TINO into
 * the party.
 *
 * Runs on chapter 3 turn 3, phase 2 (start of the player turn), as idx
 * 0x09 of the per-event handler table at 0x51B91. event_arg is the
 * table's uniform argument and is not read; only the return value of
 * fd2_check_char_is_dead is used.
 *
 * The dialog call at 0x34516..0x3453D (push the nine arguments, call,
 * remove them, return) is shared with other handlers by the compiler's
 * tail merging: fd2_chapter_event_handler_0f__ch5_dialog_with_state
 * jumps to 0x34516 with nothing pushed (it shows the same page 4), and
 * fd2_chapter_event_handler_0b__ch4_dialog, _0e__ch5_dialog_with_state,
 * _10__ch5_dialog and _14__ch6_dialog push their own last eight
 * arguments and jump to 0x3452F, where the text pointer is pushed. The
 * source writes every handler in full.
 *
 * Walkthrough: chapters/chapter_03.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_09__ch3_char_cond(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(6) == 0) {
        fd2_load_chapter_portraits_and_dump_tmp(2);
        fd2_pan_cursor_and_window(3, 0);
        delay(800);
        fd2_pan_cursor_and_window(3, 0x11);
        delay(200);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0b__ch4_dialog @ 0x34565
 *
 * Chapter 4 turn event (turn 4, end of the player turn): create the
 * characters of spawn group 2, then show dialog page 2. No branches and
 * no return value; neither call's return value is used.
 *
 * Runs as idx 0x0B of the per-event handler table at 0x51B91, which
 * calls every handler with one argument; this handler never reads it.
 * A spawn group is the set of the chapter's spawn records carrying that
 * group number; dialog pages are pages of the chapter's own text, drawn
 * straight to the screen. Page 2 is spoken by runtime_char slots
 * 0x18..0x1B.
 *
 * In the original the function ends at 0x34592: after pushing the last
 * eight arguments of the dialog call it jumps to 0x3452F in
 * fd2_chapter_event_handler_09__ch3_char_cond, which pushes the text
 * pointer, makes the call, removes the nine arguments and returns. The
 * compiler merges the identical tails of the handlers of this file; the
 * source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0b__ch4_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(2);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0c__ch4_orc_flee @ 0x34594
 *
 * Chapter 4 獸人 retreat: the first time one of the 獸人 falls, the
 * runtime_char slots 0x18..0x1B get AI_CLASS_ESCAPE_AT_TILE, so the
 * survivors walk to their (ai_param1, ai_param2) tile and leave the
 * map there, and dialog page 3 is shown (a 獸人 crying that it is too
 * scary and they quit). Byte 0x10 of the tile-event flags block is the
 * one-time gate: the body runs only while it is 0 and sets it to 1 at
 * the end, so every later 獸人 death does nothing.
 *
 * Reached through the kill-drop path, not a turn or tile-step hook:
 * chapter 4 spawn records 17..20 are the four 獸人 (char_id 0x66,
 * spawn group 2), each with a DROP_EVENT drop of param 0x0C, so
 * fd2_process_battle_drop_entries runs idx 0x0C of the per-event
 * handler table at 0x51B91 (entry 0x51BC1) when one of them dies.
 * Spawn group 2 is placed at turn 4 by
 * fd2_chapter_event_handler_0b__ch4_dialog, after the 7 party slots
 * and the 17 group-1 units placed by fd2_chapter_04_init, which puts
 * the 獸人 in slots 0x18..0x1B. event_arg is the table's uniform
 * argument and is not read.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0c__ch4_orc_flee(uint32 event_arg)
{
    (void)event_arg;

    if (data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] == 0) {
        fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x18, 0x1B, AI_CLASS_ESCAPE_AT_TILE);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0d__ch15_dialog_with_state @ 0x34E90
 *
 * Chapter 15 AI switch with dialog: show dialog page 6, then make the
 * runtime_char slots 0x40..0x49 (10 slots) follow 索爾 and the slots
 * 0x23..0x31 (15 slots) attack and advance, both ranges inclusive.
 *
 * For slots 0x40..0x49 ai_param1 is set to CHAR_SOL first and then the
 * class nibble of ai_class to AI_CLASS_ATTACK_CHASE_CHAR, so each of
 * them attacks when it can and otherwise walks towards the character
 * with char_id 索爾. Slot 0x40 is also the slot whose death loses the
 * chapter (fd2_chapter_15_post_action). Slots 0x23..0x31 then get
 * AI_CLASS_ATTACK_SEEK_ADVANCE. Only the class nibble of ai_class is
 * replaced; the AI_FLAG_* bits and the rest of each slot are left
 * alone.
 *
 * Runs on chapter 15 turn 4 at the end of the player turn, as idx 0x0D
 * of the per-event handler table at 0x51B91. event_arg is the table's
 * uniform argument and is not read.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0d__ch15_dialog_with_state(uint32 event_arg)
{
    int32 i;

    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    for (i = 0x40; i <= 0x49; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].ai_param1 = CHAR_SOL;
    }
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x40, 0x49, AI_CLASS_ATTACK_CHASE_CHAR);
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x23, 0x31, AI_CLASS_ATTACK_SEEK_ADVANCE);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0e__ch5_dialog_with_state @ 0x345EA
 *
 * Chapter 5 AI switch and dialog: give the runtime_char slots 0x25..0x28
 * (4 slots) and then 0x0D..0x18 (12 slots), both inclusive, the AI class
 * AI_CLASS_ATTACK_SEEK_ADVANCE, then show dialog page 3 of the chapter
 * text. Only the class nibble of ai_class is replaced; the AI_FLAG_* bits
 * and the rest of each slot are left alone.
 *
 * Runs on chapter 5 turn 3, phase 0, as idx 0x0E of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original pushes the last eight dialog arguments and JMPs (0x34629)
 * into the tail of fd2_chapter_event_handler_09__ch3_char_cond at
 * 0x3452F (PUSH data_fd2_current_chapter_text_ptr, CALL
 * fd2_display_dialog_scene, ADD ESP,0x24, RET); that is the compiler
 * merging an identical tail, written here as a direct call.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0e__ch5_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x25, 0x28, AI_CLASS_ATTACK_SEEK_ADVANCE);
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0xD, 0x18, AI_CLASS_ATTACK_SEEK_ADVANCE);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0f__ch5_dialog_with_state @ 0x3462E
 *
 * Chapter 5 turn event with reinforcements and an AI switch. Steps:
 *   - cursor overlay off (CURSOR_OVERLAY_NONE);
 *   - place the characters of spawn group 2 with
 *     data_fd2_chapter_init_phase_flag set, so each one stands on its
 *     spawn record's desired tile instead of the nearest free tile; the
 *     flag is cleared again afterwards;
 *   - pan the view window to (0xE, 0), play cutscene event 0x17 and reset
 *     every character's facing;
 *   - give the runtime_char slots 7..0xC (6 slots) and then 0x21..0x23
 *     (3 slots), both inclusive, the AI class
 *     AI_CLASS_ATTACK_SEEK_ADVANCE. Only the class nibble of ai_class is
 *     replaced; the AI_FLAG_* bits and the rest of each slot are left
 *     alone;
 *   - show dialog page 4 of the chapter text (drawn straight to the
 *     screen, portrait blinking on).
 *
 * Runs on chapter 5 turn 4, phase 1 (end of the player turn), as idx
 * 0x0F of the per-event handler table at 0x51B91. event_arg is the
 * table's uniform argument and is not read; no callee's return value is
 * used.
 *
 * The original pushes nothing for the dialog call itself: with the stack
 * back at its entry level it JMPs (0x34691) to 0x34516 in
 * fd2_chapter_event_handler_09__ch3_char_cond, whose tail pushes all
 * nine arguments (page 4, the same page that handler shows), calls
 * fd2_display_dialog_scene, removes them and returns. That is the
 * compiler merging an identical tail, written here as a direct call.
 *
 * Walkthrough: chapters/chapter_05.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0f__ch5_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(2);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_pan_cursor_and_window(0xE, 0);
    fd2_cutscene_event_trigger(0x17);
    fd2_clear_all_chars_facing();
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(7, 0xC, AI_CLASS_ATTACK_SEEK_ADVANCE);
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x21, 0x23, AI_CLASS_ATTACK_SEEK_ADVANCE);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_10__ch5_dialog @ 0x34696
 *   — Chapter 5 turn-event slot 2 (triggered at turn 7 / phase 0),
 *     dispatched as idx 0x10 of the per-event handler table at 0x51B91.
 *
 * A straight-line beat with no branches: the characters of spawn
 * group 3 (spawn records whose spawn_group byte is 3, see
 * fd2_load_chapter_portraits_and_dump_tmp) enter the battlefield, then
 * dialog page 5 is shown. Neither call's return value is used.
 *
 * The handler table calls every entry as cdecl with one argument; this
 * handler never reads it.
 *
 * The original pushes the last 8 dialog arguments itself and then JMPs
 * into the call tail that the compiler shares with
 * fd2_chapter_event_handler_09__ch3_char_cond (0x3452F: push the text
 * pointer, CALL fd2_display_dialog_scene, ADD ESP,0x24, RET); the C
 * below is the plain call that the compiler merges into that tail.
 *
 * Walkthrough: chapters/chapter_05.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_10__ch5_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(3); /* spawn group 3 */
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_11__ch5_dialog_with_state @ 0x346C8
 *
 * Chapter 5 獸人 retreat: give the runtime_char slots 0x30..0x33
 * (inclusive) the AI class AI_CLASS_ESCAPE_AT_TILE, so they walk to
 * their (ai_param1, ai_param2) tile and leave the map there; then show
 * dialog page 6 of the chapter text, play cutscene event 0x18 and show
 * dialog page 7. Only the class nibble of ai_class is replaced; the
 * AI_FLAG_* bits and the rest of each slot are left alone. No branches;
 * no callee's return value is used.
 *
 * Slots 0x30..0x33 are the four UNIT_ORC units of spawn group 3
 * (spawn records 41..44), which fd2_chapter_event_handler_10__ch5_dialog
 * places at turn 7 after the 7 party slots, the 34 units of spawn
 * group 0, the one unit of group 1 placed by fd2_chapter_05_init and
 * the 6 units of group 2 placed at turn 4.
 *
 * Runs on chapter 5 turn 8, phase 0, as idx 0x11 of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original ends with a jump (0x34711) to 0x343FA in
 * fd2_chapter_event_handler_04__ch1_hawat_berserk, which pushes the
 * nine arguments of the page 7 dialog call, makes the call, removes
 * them and returns; that is the compiler merging an identical tail,
 * written here as a direct call.
 *
 * Walkthrough: chapters/chapter_05.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_11__ch5_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x30, 0x33, AI_CLASS_ESCAPE_AT_TILE);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x18);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_12__ch15_dialog_with_state @ 0x34F02
 *
 * Chapter 15 turn-9 event: show dialog page 8 of the chapter text, then
 * give the 19 runtime_char slots 0x10..0x22 (inclusive) the AI class
 * AI_CLASS_ATTACK_SEEK_ADVANCE. Only the class nibble of ai_class is
 * replaced; the AI_FLAG_* bits and the rest of each slot are left alone.
 * The return value of fd2_display_dialog_scene is not used.
 *
 * Runs on chapter 15 turn 9, phase 0, as idx 0x12 of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The compiler merged the tail of this function with identical tails of
 * other handlers, which JMP into it:
 *   0x34F37 (PUSH 0x10 start index, CALL, ADD ESP,0xC, RET):
 *     fd2_chapter_event_handler_2b__ch18_ai_ctrl,
 *     fd2_chapter_event_handler_2d__ch19_ai_ctrl and
 *     fd2_chapter_event_handler_54__ch27_ai_ctrl, which push the AI class
 *     and end index first;
 *   0x34F39 (CALL, ADD ESP,0xC, RET):
 *     fd2_chapter_event_handler_2c__ch19_ai_ctrl and
 *     fd2_chapter_event_handler_30__ch21_ai_ctrl, which push all three
 *     arguments first.
 * Each of those handlers is written here with its own direct call.
 *
 * Walkthrough: chapters/chapter_15.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_12__ch15_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x10, 0x22, AI_CLASS_ATTACK_SEEK_ADVANCE);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_13__ch5_boss_defeat @ 0x34716
 *   (0 direct callers; dispatch table @ 0x51B91, entry @ 0x51BDD)
 *
 * Entry 0x13 of data_fd2_chapter_event_handler_table. Chapter 5 reaches it
 * through a kill drop, not through a turn-event or step-event hook: the
 * chapter 5 char spawn record of KATNA (enemy_data 49, char_id 0x75, the
 * bandit leader) carries drop kind DROP_EVENT with param 0x13, so
 * fd2_process_battle_drop_entries calls this handler when KATNA dies. The
 * handler does not read its argument.
 *
 * Effect: set the AI class of runtime_char slots 7..0x24 to
 * AI_CLASS_ESCAPE_AT_TILE (the bandits run for their exit tile), show
 * dialog page 8 (KATNA's defeat line), then check the same slots; if any of
 * them is still alive, show dialog page 0xB (a bandit calling the retreat).
 *
 * The alive scan has no early exit: it visits every slot and sets the flag
 * again for each live one, as the original does (0x34764-0x3477B).
 *
 * The flag is tested as == 1 (CMP EAX,0x1 @ 0x34781), and the second
 * dialog call passes the flag register itself as its last argument
 * (PUSH EAX @ 0x34786); writing the test as != 0 gives TEST EAX,EAX and a
 * separate PUSH 1. The flag only ever holds 0 or 1, so both forms behave
 * the same.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_13__ch5_boss_defeat(uint32 event_arg)
{
    uint8 any_alive;
    int32 char_idx;

    (void)event_arg;

    any_alive = 0;
    fd2_set_combat_aux_block_byte_d_low4_for_char_range(7, 0x24, AI_CLASS_ESCAPE_AT_TILE);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    for (char_idx = 7; char_idx < 0x25; char_idx++) {
        if (fd2_check_char_is_dead(char_idx) == 0) {
            any_alive = 1;
        }
    }
    if (any_alive == 1) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_14__ch6_dialog @ 0x347B1
 *
 * Chapter 6 turn event (turn 5, start of the player turn): show dialog
 * page 1 and nothing else. No branches, no state written, and the call's
 * return value is not used.
 *
 * Runs as idx 0x14 of the per-event handler table at 0x51B91, which
 * calls every handler with one argument; this handler never reads it.
 * Dialog pages are pages of the chapter's own text, drawn straight to
 * the screen.
 *
 * In the original the function ends at 0x347D4: after pushing the last
 * eight arguments of the dialog call it jumps to 0x3452F in
 * fd2_chapter_event_handler_09__ch3_char_cond, which pushes the text
 * pointer, makes the call, removes the nine arguments and returns. The
 * compiler merges the identical tails of the handlers of this file; the
 * source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_14__ch6_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_15__ch6_char_cond @ 0x347D9
 *
 * Chapter 6 turn event (turn 10, start of the player turn): if the unit
 * in runtime_char slot 8 is still alive, show dialog page 2; if it is
 * dead, do nothing. The only branch is the zero test of
 * fd2_check_char_is_dead's return value.
 *
 * Runs as idx 0x15 of the per-event handler table at 0x51B91, which
 * calls every handler with one argument; this handler never reads it.
 * 8 is a battle slot, not a char id. Page 2 opens with the unit of slot
 * 8 speaking (the royal-army squad captain whose defeat runs handler
 * 0x17), so the page is skipped once he has fallen.
 *
 * In the original the dialog call at 0x347F1..0x34818 (push the nine
 * arguments, call, remove them, return) is also the tail of
 * fd2_chapter_event_handler_32__ch22_sara_recruit, which jumps to
 * 0x347F1 from 0x35295 to show the page 2 of its own chapter. The
 * compiler merges the identical tails of the handlers; the source
 * writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_15__ch6_char_cond(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(8) == 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_16__ch6_char_cond @ 0x34819
 *
 * Chapter 6 turn event (turn 15, start of the player turn): if the unit
 * in runtime_char slot 8 is still alive, place spawn group 1 on the
 * battlefield and show dialog page 3; if it is dead, do nothing. The only
 * branch is the zero test of fd2_check_char_is_dead's return value.
 *
 * Runs as idx 0x16 of the per-event handler table at 0x51B91, which
 * calls every handler with one argument; this handler never reads it.
 * 8 is a battle slot, not a char id: the royal-army squad captain whose
 * defeat runs handler 0x17. Page 3 has 萊汀 asking him what is going on
 * and the captain answering, so the whole scene is skipped once he has
 * fallen. 1 is a spawn_group value of chapter 6's spawn records; which
 * units it brings in is set by the chapter data, not by this code.
 *
 * In the original the alive path ends with a JMP (0x3483F) to
 * fd2_show_chapter_intro_text_dialog_mode_3 @ 0x34906 instead of a call,
 * and the dead path jumps (0x3482F) to the bare RET at 0x34C1D in the
 * tail of fd2_spawn_group_1_and_show_dialog_page_1. Both enter with ESP
 * equal to this handler's entry ESP, so both return straight to the
 * handler's caller; the source writes a call and a plain return.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_16__ch6_char_cond(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(8) == 0) {
        fd2_load_chapter_portraits_and_dump_tmp(1);
        fd2_show_chapter_intro_text_dialog_mode_3();
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_17__ch6_captain_defeat @ 0x34844
 *   -- Dispatch idx 0x17 of the per-event handler table at 0x51B91.
 *
 * LIVE (ch6) -- reached via the FDFIELD kill-drop path (not a turn-event /
 * tile-step hook, which is why earlier hook-only scans mislabeled it
 * unref/cut). ch6 char_spawn_record[0] = the 王國軍 captain (隊長,
 * enemy_data 9 精英戰士, char_id 0x4D, lv9; party_member_count 8 so
 * record[0] spawns into runtime slot 8) carries pickup_kind=2 param=0x17,
 * so when the captain falls fd2_process_battle_drop_entries dispatches
 * consequence[0x17]. Captain-defeat cinematic: its unconditional head
 * disarms the per-event AI/dialog control flag (low 4 bits of
 * combat_aux_block[0xD]) by writing 0 across chars 0x08..0x1C (the royal
 * army stands down) and shows dialog page 4 (0x08 captain "你們不是一般
 * 匪徒.."). Then, only while the battle turn counter is still below 0x0F
 * (before turn 15), it runs a two-cutscene death cinematic: portrait set 2
 * reloads, the camera pans to world (5, 0x11), cutscene event 0x19 plays,
 * dialog page 5 (史恩 0x21 mourns, the captain's last words) is shown, the
 * camera pans again, cutscene event 0x1A plays, char 0x21 (史恩) is removed
 * (leaves to report), and the battle-animation phase is flipped to 1.
 *
 * The gate (data_fd2_battle_turn_counter < 0x0F) is a signed compare in
 * the original (CMP [0x53BEF],0xF; JGE); reproduced as the (int32) cast
 * here. There is no RNG and no numeric computation; no CALL-return value
 * is used.
 *
 * void __cdecl(uint event_arg) per the dispatch table at 0x51B91
 * (1-arg uniform cdecl); the body never reads the arg. EBX is not
 * touched; the __CHK(0x28) stack-probe prologue is compiler-injected
 * and omitted here.
 *
 * In the original binary the if-true branch JMPs into the shared __CHK
 * epilogue tail at 0x35C18 (MOV [0x51A83],1; RET), so the final
 * battle_anim_phase = 1 store lives in that shared tail; the gate-fail
 * path JGEs straight to the bare RET at 0x35C22. Reproduced here as the
 * inline store inside the gated block for Layer-2 equivalence.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_17__ch6_captain_defeat(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(8, 0x1C, AI_CLASS_ATTACK_SEEK_ADVANCE);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    if ((int32)data_fd2_battle_turn_counter < 0xF) {
        fd2_load_chapter_portraits_and_dump_tmp(2);
        fd2_pan_cursor_and_window(5, 0x11);
        fd2_cutscene_event_trigger(0x19);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_pan_cursor_and_window(5, 0x11);
        fd2_cutscene_event_trigger(0x1A);
        fd2_mark_char_as_dead(0x21);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_18__ch7_captain_defeat @ 0x348FC
 *   (0 direct callers; dispatch table @ 0x51B91, entry @ 0x51BF1)
 *
 * Entry 0x18 of data_fd2_chapter_event_handler_table. Chapter 7 reaches
 * it through a kill drop, not through a turn-event or step-event hook:
 * the chapter 7 char spawn record 24, the captain of the royal guard
 * (UNIT_ASSAULT_CAVALRY, enemy_data 15, char_id 0x53, level 12), carries
 * drop kind DROP_EVENT with param 0x18, so
 * fd2_process_battle_drop_entries calls this handler when he dies. The
 * chapter places 9 party members first, so record 24 is runtime char
 * 0x21, the speaker of the dialog below. The handler does not read its
 * argument.
 *
 * Effect: show dialog page 3 (the dying captain begs the king's pardon,
 * hears the party did not come to harm the king, and dies asking who
 * did) and nothing else. No branches, no state written, and the call's
 * return value is not used.
 *
 * In the original the body after the PUSH 0x28 / CALL __CHK prologue is
 * not part of this function: the CALL at 0x34901 returns into 0x34906
 * (fd2_show_chapter_intro_text_dialog_mode_3), which pushes the page-3
 * arguments and JMPs at 0x3491F to the tail 0x34C0F of
 * fd2_spawn_group_1_and_show_dialog_page_1; that tail pushes the text
 * pointer, makes the call, removes the nine arguments and returns.
 * fd2_chapter_event_handler_22__ch10_boss_defeat is "PUSH 0x28; JMP
 * 0x34901" and so runs this same sequence. The compiler merges handlers
 * with identical bodies; the source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_18__ch7_captain_defeat(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_show_chapter_intro_text_dialog_mode_3 @ 0x34906
 *   -- Shows page 3 of the current chapter text (data_fd2_current_chapter_text_ptr)
 *     with the standard dialog layout used by every chapter event handler.
 *
 * Entry paths in the original (no CALL reaches it):
 *   - fd2_chapter_event_handler_16__ch6_char_cond tail-JMPs here
 *     (0x3483F -> 0x34906) after placing spawn group 1 on the battlefield
 *     (fd2_load_chapter_portraits_and_dump_tmp(1) at 0x34837);
 *   - fd2_chapter_event_handler_18__ch7_captain_defeat (0x348FC) falls into
 *     0x34906 after its PUSH 0x28 / CALL __CHK prologue;
 *   - fd2_chapter_event_handler_22__ch10_boss_defeat pushes 0x28 and JMPs
 *     to 0x34901 (that CALL __CHK), so it also runs this body.
 * In every path ESP on arrival equals the handler's own entry ESP, and the
 * final RET returns to the handler's caller. The C callers call this
 * function (handler 16) or repeat the same dialog call inline (handlers 18
 * and 22).
 *
 * void __cdecl(void); no stack frame, no __CHK probe of its own, no
 * register is saved or read. The body pushes the 8 constant arguments and
 * JMPs (0x3491F -> 0x34C0F) into the shared tail of
 * fd2_spawn_group_1_and_show_dialog_page_1, which pushes the 1st
 * argument (data_fd2_current_chapter_text_ptr), calls
 * fd2_display_dialog_scene, removes the 9 arguments (ADD ESP,0x24) and
 * returns. The single C call below is that whole sequence.
 *
 * Arguments of fd2_display_dialog_scene: page 3, output start SCREEN_BASE
 * and row pitch SCREEN_PITCH, glyph fill / shadow / background palette
 * indices DIALOG_TEXT_FILL_COLOR / DIALOG_TEXT_SHADOW_COLOR /
 * DIALOG_TEXT_BG_COLOR, line height DIALOG_LINE_HEIGHT in pixel rows, and
 * blink flag 1 (step the portrait blink animation per printed character).
 *
 * Walkthrough SOT: chapters/chapter_06.md
 * ---------------------------------------------------------------- */
void fd2_show_chapter_intro_text_dialog_mode_3(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_19__ch7_first_time @ 0x34924
 *
 * Chapter 7 turn event: if the party has already stepped on the chapter's
 * trigger tile, bring in 凱麗 and the royal guard chasing her and play
 * their scene.
 *
 * Runs as idx 0x19 of the per-event handler table at 0x51B91; chapter 7
 * binds it to turn 10, phase 0, and a turn event fires only when its turn
 * equals data_fd2_battle_turn_counter. event_arg is the table's uniform
 * argument and is not read.
 *
 * Gate: byte 0x10 of the tile event fired-flag array must be 1. The
 * chapter 7 tile event fd2_chapter_event_handler_1a__ch7_char_cond sets it
 * when a unit not on TEAM_ENEMY steps on the trigger tile. If the tile was
 * not reached by turn 10 nothing happens.
 *
 * When the gate passes:
 *   - place the units of spawn group 2 with data_fd2_chapter_init_phase_flag
 *     set, so each unit appears on its record's own tile without the search
 *     for a free tile (flag read at 0x10CB7), then clear the flag again.
 *     Chapter 7 group 2 is spawn records 25..34: an assault cavalry captain
 *     (runtime char 0x22, the pursuers' speaker in page 2), eight soldiers
 *     and 凱麗 (team 1, runtime char 0x2B);
 *   - pan the view window to (0x10, 10);
 *   - play cutscene event 0x1E;
 *   - show dialog page 2 (凱麗 confronts the royal guard chasing her and the
 *     party decides to help her);
 *   - set byte 0x11 of the fired-flag array to 1. fd2_chapter_07_end reads
 *     it (0x23323): 凱麗 joins only if this scene ran and she survived.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_19__ch7_first_time(uint32 event_arg)
{
    (void)event_arg;

    if (data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] == 1) {
        data_fd2_chapter_init_phase_flag = 1;
        fd2_load_chapter_portraits_and_dump_tmp(2);   /* spawn group 2 */
        data_fd2_chapter_init_phase_flag = 0;
        fd2_pan_cursor_and_window(0x10, 10);
        fd2_cutscene_event_trigger(0x1E);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x11] = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1a__ch7_char_cond @ 0x3499B
 *
 * Chapter 7 tile event: when a unit not on TEAM_ENEMY steps on the
 * trigger tile, set the AI class of runtime_char slots 9..0x1B (19
 * slots) to AI_CLASS_ATTACK_SEEK_ADVANCE (class 0; the flag bits of
 * ai_class are kept) and set entry 0x10 of the tile event fired-flag
 * array. An enemy stepping on the tile does nothing.
 *
 * Runs as idx 0x1A of the per-event handler table at 0x51B91. On the
 * tile-event path fd2_handle_tile_event_interaction passes the index of
 * the runtime_char that stepped on the tile (PUSH EBP @ 0x19510); the
 * turn-event path passes 0. The fired flag at index 0x10 of the tile
 * event fired-flag array is what gates
 * fd2_chapter_event_handler_19__ch7_first_time.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1a__ch7_char_cond(uint32 stepping_char_id)
{
    if (data_fd2_battle_runtime_char_array_ptr[stepping_char_id].team != TEAM_ENEMY) {
        fd2_set_combat_aux_block_byte_d_low4_for_char_range(9, 0x1B, AI_CLASS_ATTACK_SEEK_ADVANCE);
        *(uint8 *)(data_fd2_field_map_tile_event_consumed_flags_ptr + 0x10) = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1b__ch8_cinematic @ 0x349D9
 *
 * Chapter 8 reinforcements: pan the view to (8, 2), wait 100 ms, place
 * the units of the spawn group equal to the current turn, and wait
 * another 100 ms.
 *
 * Runs as idx 0x1B of the per-event handler table at 0x51B91. Chapter 8
 * binds it to turns 2 through 7, phase 0. A turn event fires only when
 * its turn equals data_fd2_battle_turn_counter, so the spawn group
 * passed here is the turn number: turn N places the spawn records of
 * group N (chapter 8 has two such records for each of groups 2..7).
 * event_arg is the table's uniform argument and is not read.
 *
 * The original ends with PUSH 0x64 and JMP 0x353D1 into the CALL delay /
 * ADD ESP,4 / RET tail of fd2_delay_400ms, so the last wait is still
 * delay(100); it is written as a direct call here.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1b__ch8_cinematic(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(8, 2);
    delay(100);
    fd2_load_chapter_portraits_and_dump_tmp(data_fd2_battle_turn_counter);
    delay(100);   /* 0x34A07: PUSH 0x64; JMP 0x353D1 (shared tail) */
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1c__ch8_ai_ctrl @ 0x34A0E
 *
 * Chapter 8 AI switch: for the 0x12 (18) runtime_char slots 10..0x1B,
 * clear bits 0-6 of ai_class and keep only AI_FLAG_HEAL_ITEM_PRIORITY,
 * so the class becomes AI_CLASS_ATTACK_SEEK_ADVANCE and
 * AI_FLAG_PREFER_PHYSICAL is cleared. The rest of each slot is left
 * alone.
 *
 * Runs on chapter 8 turn 15, phase 0, as idx 0x1C of the per-event
 * handler table at 0x51B91, and as the last step of
 * fd2_chapter_event_handler_1d__ch8_captain_defeat (call site 0x34A71).
 * event_arg is the table's uniform argument and is not read.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1c__ch8_ai_ctrl(uint32 event_arg)
{
    int32 i;

    (void)event_arg;

    /* Slot = i + 10 (LEA EBX,[EDX+0xa] @ 0x34A1D). */
    for (i = 0; i < 0x12; i++) {
        data_fd2_battle_runtime_char_array_ptr[i + 10].ai_class &=
            AI_FLAG_HEAL_ITEM_PRIORITY;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1d__ch8_captain_defeat @ 0x34A3C
 *   -- idx 0x1D of the per-event handler table at 0x51B91.
 *
 * Chapter 8: runs when the garrison captain falls. No turn-event or
 * tile-step hook names idx 0x1D; the trigger is a kill drop. Spawn
 * record 0 of the chapter 8 FDFIELD entry (the captain of the royal
 * garrison: enemy_data 15, char_id 0x53 UNIT_ASSAULT_CAVALRY, level 15)
 * carries drop kind 2 (event) with value 0x1D, so after the kill
 * fd2_process_battle_drop_entries calls table[0x1D] with the index of
 * the character that receives the drop (the killer) as event_arg.
 *
 * A straight-line beat with no branches:
 *   1. Show dialog page 2 of the chapter text: the captain's dying words,
 *      begging the princess's pardon because he only followed orders.
 *   2. Run fd2_chapter_event_handler_1c__ch8_ai_ctrl, which resets the
 *      ai_class of runtime_char slots 10..0x1B, the same switch that
 *      chapter 8 otherwise makes on turn 15.
 * Neither call's return value is used.
 *
 * The table calls every entry as cdecl with one argument. This handler
 * does not interpret event_arg; it only passes it on unchanged as
 * handler_1c's argument (PUSH dword ptr [ESP+4] @ 0x34A6D), and
 * handler_1c does not read it.
 *
 * Walkthrough: chapters/chapter_08.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1d__ch8_captain_defeat(uint32 event_arg)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_chapter_event_handler_1c__ch8_ai_ctrl(event_arg);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1e__ch9_laiting_defeat @ 0x34A7A
 *   -- Chapter 9 boss-defeat beat, dispatched as idx 0x1E of the
 *      per-event handler table at 0x51B91.
 *
 * Reached through the death-drop path: chapter 9 spawn record 0 is the
 * enemy 萊汀 (char_id 0x76) with drop.kind DROP_EVENT and drop.param
 * 0x1E, so when he falls fd2_process_battle_drop_entries runs this
 * handler. 萊汀 rejoins as an ally and the enemy reinforcements arrive.
 * A straight-line sequence apart from one loop:
 *   - Set ai_class to AI_CLASS_ATTACK_SEEK_ADVANCE (whole byte, flag bits
 *     cleared) for runtime-char slots 0xC..0x21.
 *   - Schedule chapter turn events 0 and 1 for turn_counter + 1 and
 *     turn_counter + 2 (both run fd2_chapter_event_handler_1f__ch9_reinforcement).
 *   - Turn runtime-char slot 0xB into the allied 萊汀 (char_id and form_id
 *     CHAR_LAITEN, team TEAM_NPC): clear all flags (CHARFLAG_DEAD
 *     included), no death drop, ai_class AI_CLASS_ATTACK_SEEK_ADVANCE with
 *     AI_FLAG_HEAL_ITEM_PRIORITY, hp_current 1 (hp_max untouched).
 *   - Show dialog page 2, bring in spawn group 1 (the first reinforcement
 *     batch), show dialog page 3.
 *   - Clear data_fd2_battle_pending_xp_credit, so the killing blow earns
 *     no XP.
 *   - Store 2 in byte 0x10 of the tile-event consumed-flags array; in
 *     chapter 9 that byte is the spawn group the next
 *     fd2_chapter_event_handler_1f__ch9_reinforcement call brings in.
 *
 * The handler table calls every entry as cdecl with one argument; this
 * handler never reads it.
 *
 * The scheduled turns are 8-bit: the original reads the low byte of
 * data_fd2_battle_turn_counter and adds in DL (0x34AA7 MOV DL,[..];
 * INC DL and 0x34AB7 MOV DL,[..]; ADD DL,2), hence the (uint8) casts.
 *
 * Walkthrough: chapters/chapter_09.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1e__ch9_laiting_defeat(uint32 event_arg)
{
    int32 i;
    runtime_char *p;

    (void)event_arg;

    for (i = 0xC; i < 0x22; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].ai_class = AI_CLASS_ATTACK_SEEK_ADVANCE;
    }

    data_fd2_tile_event_data_table_ptr->turn_events[0].turn =
        (uint8)(data_fd2_battle_turn_counter + 1);
    data_fd2_tile_event_data_table_ptr->turn_events[1].turn =
        (uint8)(data_fd2_battle_turn_counter + 2);

    p = data_fd2_battle_runtime_char_array_ptr;
    p[0xB].flags = 0;
    p[0xB].team = TEAM_NPC;
    p[0xB].form_id = CHAR_LAITEN;
    p[0xB].char_id = CHAR_LAITEN;
    p[0xB].drop.kind = DROP_NONE;
    p[0xB].ai_class = AI_FLAG_HEAL_ITEM_PRIORITY | AI_CLASS_ATTACK_SEEK_ADVANCE;
    p[0xB].hp_current = 1;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_load_chapter_portraits_and_dump_tmp(1); /* spawn group 1 */
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    data_fd2_battle_pending_xp_credit = 0;
    data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 2; /* next reinforcement spawn group */
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_1f__ch9_reinforcement @ 0x34B5D
 *   -- Chapter 9 reinforcement wave, dispatched as idx 0x1F of the
 *      per-event handler table at 0x51B91.
 *
 * Chapter 9 turn-event entries 0 and 1 point here; both start dormant
 * (turn 0xFF) and are armed by fd2_chapter_event_handler_1e__ch9_laiting_defeat
 * for the next two turns, after it sets the wave counter to 2.
 *
 * The wave counter is byte [0x10] of the per-chapter event state block
 * (data_fd2_field_map_tile_event_consumed_flags_ptr). Its current value is
 * the spawn group handed to fd2_load_chapter_portraits_and_dump_tmp, then
 * it is incremented so the next call brings in the following group. The
 * view then pans to the four corners of the map in the order top-left,
 * top-right, bottom-right, bottom-left (window origins in tiles; 0xC and
 * 0xB are the right and bottom origins on the chapter 9 map), holding
 * 200 ms at each. No dialog and no state change besides the counter.
 *
 * The body never reads event_arg (uniform 1-arg cdecl of the dispatch
 * table). The original reloads the pointer global after the call and
 * increments the byte in place (INC byte [EAX+0x10] at 0x34B82).
 *
 * The last delay(200) is reached in the original by PUSH 0xC8 and
 * JMP 0x353D1, the CALL delay / ADD ESP,4 / RET tail inside
 * fd2_delay_400ms; src/ writes it as an ordinary call.
 *
 * Walkthrough: chapters/chapter_09.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_1f__ch9_reinforcement(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x10]);
    data_fd2_field_map_tile_event_consumed_flags_ptr[0x10]++;

    fd2_pan_cursor_and_window(0, 0);
    delay(200);
    fd2_pan_cursor_and_window(0xC, 0);
    delay(200);
    fd2_pan_cursor_and_window(0xC, 0xB);
    delay(200);
    fd2_pan_cursor_and_window(0, 0xB);
    delay(200);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_20__ch10_dialog @ 0x34BE2
 *   -- Event handler 0x20 (dispatch table 0x51B91, entry at 0x51C11):
 *      chapter 10 turn event, end of the player's turn 5.
 *
 * Reinforcements arrive: places the units of spawn group 1, then
 * shows page 1 of the current chapter text. Straight-line code; event_arg
 * is never read and neither call's return value is used.
 *
 * In the original this entry is only the 5-byte PUSH 0x28 of the __CHK
 * stack-probe prologue; it falls into 0x34BE7, whose CALL __CHK consumes
 * the 0x28 and which is the body Ghidra names
 * fd2_spawn_group_1_and_show_dialog_page_1 (0x34BEC PUSH 1 /
 * CALL fd2_load_chapter_portraits_and_dump_tmp, then the dialog call
 * pushed from 0x34BF6 and made at 0x34C15). The final RET (0x34C1D)
 * returns straight to this handler's caller. The same two calls are
 * written here directly.
 *
 * Arguments of fd2_display_dialog_scene: page 1, output start SCREEN_BASE
 * and row pitch SCREEN_PITCH, glyph fill / shadow / background palette
 * indices DIALOG_TEXT_FILL_COLOR / DIALOG_TEXT_SHADOW_COLOR /
 * DIALOG_TEXT_BG_COLOR, line height DIALOG_LINE_HEIGHT in pixel rows, and
 * blink flag 1 (step the portrait blink animation per printed character).
 *
 * Walkthrough SOT: chapters/chapter_10.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_20__ch10_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_spawn_group_1_and_show_dialog_page_1 @ 0x34BE7
 *   -- Places the units of spawn group 1, then shows page 1 of the current
 *      chapter text (data_fd2_current_chapter_text_ptr).
 *
 * void __cdecl(void); no stack frame, no register is saved or read, and
 * the return value of neither call is used. The original body starts at
 * the CALL __CHK of a stack-probe prologue (omitted here): every path in
 * pushes the 0x28 probe size first, and after __CHK removes it ESP equals
 * the entering handler's own entry ESP, so the final RET returns to that
 * handler's caller.
 *
 * No CALL reaches 0x34BE7. Entry paths in the original:
 *   - fd2_chapter_event_handler_20__ch10_dialog (0x34BE2, PUSH 0x28)
 *     falls into it; the C version of that handler repeats the two calls;
 *   - fd2_chapter_event_handler_05__ch13_thunk pushes 0x28 and JMPs here
 *     (0x34D6D); the C version of that handler calls this function.
 * Other handlers jump into the middle of the body:
 *   - 0x34BF6, the first argument push of the dialog call, skipping the
 *     spawn: fd2_chapter_event_handler_28__ch17_dialog_with_state (0x34FEB);
 *   - 0x34C0F, the push of data_fd2_current_chapter_text_ptr followed by
 *     the call, ADD ESP,0x24 and RET: fd2_show_chapter_intro_text_dialog_mode_3
 *     (0x3491F), fd2_chapter_event_handler_07__ch13_dialog_with_state
 *     (0x34DC8), fd2_chapter_event_handler_26__ch15_dialog (0x34F6F) and
 *     fd2_chapter_event_handler_2a__ch18_dialog (0x3508C);
 *   - 0x34C1D, the bare RET: fd2_chapter_event_handler_16__ch6_char_cond
 *     (0x3482F).
 * Each of those handlers writes its own calls in C.
 *
 * Arguments of fd2_display_dialog_scene: page 1, output start SCREEN_BASE
 * and row pitch SCREEN_PITCH, glyph fill / shadow / background palette
 * indices DIALOG_TEXT_FILL_COLOR / DIALOG_TEXT_SHADOW_COLOR /
 * DIALOG_TEXT_BG_COLOR, line height DIALOG_LINE_HEIGHT in pixel rows, and
 * blink flag 1 (step the portrait blink animation per printed character).
 *
 * Walkthrough SOT: chapters/chapter_13.md
 * ---------------------------------------------------------------- */
void fd2_spawn_group_1_and_show_dialog_page_1(void)
{
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_05__ch13_thunk @ 0x34D68
 *   -- Event handler 0x05 (dispatch table 0x51B91, entry at 0x51BA5):
 *      chapter 13 (哈斯米爾之戰) turn event, end of the player's turn 4.
 *
 * Places the units of spawn group 1, then shows page 1 of the current
 * chapter text; event_arg is never read. Same effect as handler 0x20.
 *
 * In the original the whole handler is PUSH 0x28 (the __CHK stack-probe
 * size) and JMP 0x34BE7 (0x34D6D) to the CALL __CHK that starts
 * fd2_spawn_group_1_and_show_dialog_page_1; that body's RET returns
 * straight to this handler's caller. The probe is omitted here, so the C
 * version is a plain call of that function.
 *
 * Walkthrough SOT: chapters/chapter_13.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_05__ch13_thunk(uint32 event_arg)
{
    (void)event_arg;

    fd2_spawn_group_1_and_show_dialog_page_1();
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_21__ch10_dialog_with_state @ 0x34C1E
 *
 * Chapter 10 dialog and AI switch: show dialog page 2 of the chapter text
 * (the boss orders the captive king killed), then give runtime_char slots
 * 0x0C and 0x0D the AI class AI_CLASS_ATTACK_SEEK_ADVANCE. Unlike
 * fd2_set_combat_aux_block_byte_d_low4_for_char_range, each store writes
 * the whole ai_class byte, so the AI_FLAG_* bits of both slots are
 * cleared as well.
 *
 * Runs on chapter 10 turn 20, phase 0, as idx 0x21 of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_21__ch10_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_runtime_char_array_ptr[0xC].ai_class = AI_CLASS_ATTACK_SEEK_ADVANCE;
    data_fd2_battle_runtime_char_array_ptr[0xD].ai_class = AI_CLASS_ATTACK_SEEK_ADVANCE;
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_22__ch10_boss_defeat @ 0x34C6C
 *   (0 direct callers; dispatch table @ 0x51B91, entry @ 0x51C19)
 *
 * Entry 0x22 of data_fd2_chapter_event_handler_table. Chapter 10 reaches
 * it through a kill drop, not through a turn-event or step-event hook:
 * the chapter 10 char spawn record 0, EARTH_FIEND (enemy_data 54,
 * char_id 0x7A, the cave boss), carries drop kind DROP_EVENT with param
 * 0x22, so fd2_process_battle_drop_entries calls this handler when
 * EARTH_FIEND dies. The handler does not read its argument.
 *
 * Effect: show dialog page 3 (EARTH_FIEND's defeat lines, where he lets
 * slip that the GOLD_BADGE is the key of the flying chariot) and
 * nothing else. No branches, no state written, and the call's return
 * value is not used.
 *
 * In the original the whole function is "PUSH 0x28; JMP 0x34901": it
 * pushes its own stack-check size and jumps to the CALL __CHK of
 * fd2_chapter_event_handler_18__ch7_captain_defeat, then runs that
 * handler's body unchanged -- the page-3 argument pushes at 0x34906
 * (fd2_show_chapter_intro_text_dialog_mode_3) and the jump at 0x3491F to
 * the tail 0x34C0F of fd2_spawn_group_1_and_show_dialog_page_1, which
 * pushes the text pointer, makes the call, removes the nine arguments
 * and returns. The compiler merges handlers with identical bodies; the
 * source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_22__ch10_boss_defeat(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_23__ch12_cinematic @ 0x34C76
 *   — Chapter 12 turn-event slot 0 (triggered at turn 1 / phase 0),
 *     dispatched as idx 0x23 of the per-event handler table at 0x51B91.
 *
 * ch12 turn-1 cinematic, no dialog (walkthrough: 第一回合己方結束時敵方
 * 第一波援軍出現在右上洞口，龍劍士米亞斯多德加入). A straight-line beat
 * with no branch, no RNG, no numeric computation, and no CALL-return value
 * used: the camera pans to world (0xC, 5), portrait set 2 reloads —
 * bracketed by setting data_fd2_chapter_init_phase_flag to 1 before the
 * reload and back to 0 after, so the reload is treated as an "init phase"
 * load — cutscene event 0x2A plays, and every character's facing is reset.
 *
 * void __cdecl(uint event_arg) per the dispatch table at 0x51B91
 * (1-arg uniform cdecl); the body never reads the arg. EBX is not
 * touched; the __CHK(0xC) stack-probe prologue is compiler-injected
 * and omitted here.
 *
 * In the original binary the trailing facing-reset is a tail-JMP
 * (0x34CAE -> 0x000134E4) into fd2_clear_all_chars_facing (void, no args);
 * reproduced here as the inline call for Layer-2 equivalence.
 *
 * Walkthrough SOT: chapters/chapter_12.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_23__ch12_cinematic(uint32 event_arg)
{
    (void)event_arg;

    fd2_pan_cursor_and_window(0xC, 5);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(2);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0x2A);
    fd2_clear_all_chars_facing();
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_24__ch12_ai_ctrl @ 0x34CB3
 *   -- Chapter 12 turn event: dispatched as idx 0x24 of the per-event
 *      handler table at 0x51B91 at the end of the player phase of turn 5.
 *
 * Changes the AI of battle slot 0xE, the escorted NPC 米亞斯多德 (the
 * party fills slots 0x0-0xD in this chapter).
 * The whole ai_class byte is overwritten: class AI_CLASS_ATTACK_CHASE_CHAR
 * (attack, else walk to the char in ai_param1) plus the flag
 * AI_FLAG_HEAL_ITEM_PRIORITY; bit 6 (AI_FLAG_PREFER_PHYSICAL) ends up
 * clear. ai_param1 is not touched.
 *
 * Called with the table's uniform cdecl event argument, which the body
 * never reads.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_24__ch12_ai_ctrl(uint32 event_arg)
{
    (void)event_arg;

    data_fd2_battle_runtime_char_array_ptr[0xE].ai_class = AI_FLAG_HEAL_ITEM_PRIORITY | AI_CLASS_ATTACK_CHASE_CHAR;
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_25__ch12_orc_leader_defeat @ 0x34CCC
 *   -- Dispatch idx 0x25 of the per-event handler table at 0x51B91.
 *
 * LIVE (ch12) -- reached via the FDFIELD kill-drop path (not a turn-event /
 * tile-step hook, which is why earlier hook-only scans mislabeled it
 * unref/cut). ch12 char_spawn_record[1] = the orc leader (獸人隊長,
 * enemy_data 35, char_id 0x67, lv16) carries pickup_kind=2 param=0x25, so
 * when the orc leader falls fd2_process_battle_drop_entries dispatches
 * consequence[0x25]. Orc-leader-defeat cinematic, a straight-line beat:
 * dialog page 1 (char 0x0F the orc leader "可惡..但是還沒有結束.."), then a
 * two-stage cutscene cinematic plays.
 *
 *   Stage A: the camera pans to world (0xF, 0x22), portrait set 3 reloads
 *     -- bracketed by setting data_fd2_chapter_init_phase_flag to 1 before
 *     the reload and back to 0 after, so it is treated as an "init phase"
 *     load -- cutscene event 0x2B plays, and every character's facing is
 *     reset.
 *   Stage B: the camera pans to world (0, 0x1A), portrait set 4 reloads
 *     (same init-phase bracket), cutscene event 0x2C plays, and every
 *     character's facing is reset again.
 *
 * It closes by flipping the battle-animation phase to 1.
 *
 * void __cdecl(uint event_arg) per the dispatch table at 0x51B91
 * (1-arg uniform cdecl); the body never reads the arg. EBX is not
 * touched; the __CHK(0x28) stack-probe prologue is compiler-injected
 * and omitted here.
 *
 * In the original binary the closing battle_anim_phase = 1 store is
 * reached by a tail-JMP (0x34D63 -> 0x35C18) into the shared __CHK
 * epilogue tail at 0x35C18 (MOV [0x51A83],1; RET) -- the same shared tail
 * fd2_chapter_event_handler_17 @ 0x34844 jumps into. Reproduced here as
 * the inline store for Layer-2 equivalence.
 *
 * Magic numbers (matching every dialog call in this group):
 *   0xA0000 VGA framebuffer base, 0x140 (=320) row stride,
 *   glyph colours DIALOG_TEXT_FILL_COLOR (0xCD) fill, DIALOG_TEXT_SHADOW_COLOR (0x4C) drop shadow
 *   and DIALOG_TEXT_BG_COLOR (0x4A) background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
 *   1 blink_flag.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_25__ch12_orc_leader_defeat(uint32 event_arg)
{
    (void)event_arg;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    fd2_pan_cursor_and_window(0xF, 0x22);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(3);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0x2B);
    fd2_clear_all_chars_facing();

    fd2_pan_cursor_and_window(0, 0x1A);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(4);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0x2C);
    fd2_clear_all_chars_facing();

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_0a__ch14_first_time @ 0x34E3B
 *
 * Chapter 14 獸人 camp wake-up: the first time a unit walks onto the
 * trigger tile, runtime_char slots 0x10..0x47 (the enemy slots after
 * the 16 party slots) get AI_CLASS_ATTACK_SEEK_ADVANCE, and dialog
 * page 1 is shown (the 獸人 notice someone approaching and wake the
 * army). Every chapter 14 spawn record starts with AI_CLASS_SKIP_TURN,
 * so until this event the resting army does nothing on its turns.
 * Byte 0x10 of the tile-event flags block is the one-time gate: the body
 * runs only while it is 0 and sets it to 1 at the end, so stepping on
 * the tile again does nothing.
 *
 * Reached as a tile-step event: chapter 14 step_events[0] (tile event
 * number 1) has handler_idx 0x0A and trigger TILE_EVENT_TRIGGER_STEP_ON,
 * so fd2_check_tile_event_post_action records 0x0A as the pending event
 * handler and the battle action loop runs idx 0x0A of the per-event
 * handler table at 0x51B91 after the unit's action. event_arg is the table's
 * uniform argument and is not read.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_0a__ch14_first_time(uint32 event_arg)
{
    (void)event_arg;

    if (data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] == 0) {
        fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x10, 0x47, AI_CLASS_ATTACK_SEEK_ADVANCE);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x10] = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_26__ch15_dialog @ 0x34F42
 *   — Chapter 15 turn-event slot 2 (triggered at turn 7 / phase 0),
 *     dispatched as idx 0x26 of the per-event handler table at 0x51B91.
 *
 * A straight-line beat with no branches: the characters of spawn
 * group 1 (spawn records whose spawn_group byte is 1, see
 * fd2_load_chapter_portraits_and_dump_tmp) enter the battlefield, then
 * dialog page 10 (0xA) is shown. Neither call's return value is used.
 * It is the page-10 twin of fd2_spawn_group_1_and_show_dialog_page_1
 * @ 0x34BE7, which shows page 1 after the same spawn.
 *
 * The handler table calls every entry as cdecl with one argument; this
 * handler never reads it.
 *
 * The original pushes the last 8 dialog arguments itself and then JMPs
 * into the call tail of fd2_spawn_group_1_and_show_dialog_page_1
 * (0x34C0F: push the text pointer, CALL fd2_display_dialog_scene,
 * ADD ESP,0x24, RET); the C below is the plain call that the compiler
 * merges into that tail.
 *
 * Walkthrough: chapters/chapter_15.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_26__ch15_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(1); /* spawn group 1 */
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xA, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_27__ch15_eye_gem_drop @ 0x34F74
 *   -- Dispatch idx 0x27 of the per-event handler table at 0x51B91.
 *
 * LIVE (ch15) -- reached via the FDFIELD kill-drop path (not a turn-event /
 * tile-step hook, which is why earlier hook-only scans mislabeled it
 * unref/cut). ch15 char_spawn_record[58] = an orc (enemy_data 34, char_id
 * 0x66, lv19) carries pickup_kind=2 param=0x27, so when it falls
 * fd2_process_battle_drop_entries dispatches consequence[0x27]. It runs the
 * consequence ABI: the dispatch arg is the recipient/killer char id, and
 * that id is the recipient of the drop (the plot gem item 0xD3). Its single
 * beat sets up a local one-entry drop_record array from its 3-byte
 * initial value at 0x52742 ({0x00, 0xD3, 0x00}, i.e. DROP_ITEM / item id
 * 0xD3 光之眼), hands it to fd2_process_battle_drop_entries(recipient, 1,
 * drop_entry), then shows dialog page 0xB. A straight-line, no-branch
 * sequence with no RNG, no numeric computation, and no CALL-return value
 * used (both calls are void-context; the dialog's uint32 return is
 * discarded).
 *
 * fd2_process_battle_drop_entries only opens the drop-reward dialog when
 * the recipient is on the player team (team == 2); for an enemy/NPC
 * recipient it returns after reading the entry, so the item dialog is
 * suppressed but the entry is still consumed.
 *
 * void __cdecl(uint stepping_char_id) per the tile-step dispatch hooks:
 * the stepping char id arrives as a single stack arg (the table at
 * 0x51B91 is uniform 1-arg cdecl, but tile-step slots pass the stepping
 * char id rather than the unread turn-event arg). EBX is not touched; the
 * __CHK(0x34) stack-probe prologue is compiler-injected and omitted here.
 *
 * The initial value of the local array is copied from 0x52742 into a
 * 4-byte stack slot (MOVSW + MOVSB over the 3 used bytes). The final page-0xB
 * dialog is emitted inline; the original ends with the cdecl cleanup +
 * register restore that this function also hosts as the shared tails
 * alt_43 (@ 0x34FB7) and alt_51 (@ 0x34FC5) borrowed by handlers 0x29 /
 * 0x33 / 0x37 — those tails are an in-binary code-folding artifact and
 * are reproduced only as this function's own inline call; the consuming
 * handlers emit their own equivalent calls for Layer-2 equivalence.
 *
 * Magic numbers (matching every dialog call in this group):
 *   0xA0000 VGA framebuffer base, 0x140 (=320) row stride,
 *   glyph colours DIALOG_TEXT_FILL_COLOR (0xCD) fill, DIALOG_TEXT_SHADOW_COLOR (0x4C) drop shadow
 *   and DIALOG_TEXT_BG_COLOR (0x4A) background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
 *   1 blink_flag.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_27__ch15_eye_gem_drop(uint32 stepping_char_id)
{
    drop_record drop_entry[1] = { { DROP_ITEM, ITEM_LIGHT_EYE } };

    fd2_process_battle_drop_entries(stepping_char_id, 1, (uint32)drop_entry);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_28__ch17_dialog_with_state @ 0x34FCB
 *   -- Event handler 0x28 (dispatch table 0x51B91, entry at 0x51C31):
 *      chapter 17 turn event, end of the player's turn 4.
 *
 * Places the units of spawn group 2, pans the battle view so its origin
 * moves to tile (0x11, 0x25), then shows page 1 of the current chapter
 * text. Straight-line code; event_arg is never read and no call's return
 * value is used. The __CHK(0x28) stack-probe prologue (0x34FCB) is
 * omitted.
 *
 * In the original the dialog call is not in this handler: after the pan
 * it JMPs (0x34FEB) with ESP back at its entry value to 0x34BF6 inside
 * fd2_spawn_group_1_and_show_dialog_page_1, past that body's spawn of
 * group 1, and runs its argument pushes, the call at 0x34C15 and the RET.
 * The C version writes that dialog call here.
 *
 * Arguments of fd2_display_dialog_scene: page 1, output start SCREEN_BASE
 * and row pitch SCREEN_PITCH, glyph fill / shadow / background palette
 * indices DIALOG_TEXT_FILL_COLOR / DIALOG_TEXT_SHADOW_COLOR /
 * DIALOG_TEXT_BG_COLOR, line height DIALOG_LINE_HEIGHT in pixel rows, and
 * blink flag 1 (step the portrait blink animation per printed character).
 *
 * Walkthrough SOT: chapters/chapter_17.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_28__ch17_dialog_with_state(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(2);
    fd2_pan_cursor_and_window(0x11, 0x25);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_29__ch17_eye_gem_drop @ 0x34FF0
 *   -- Dispatch idx 0x29 of the per-event handler table at 0x51B91.
 *
 * LIVE (ch17) -- reached via the FDFIELD kill-drop path (not a turn-event /
 * tile-step hook, which is why earlier hook-only scans mislabeled it
 * unref/cut). ch17 char_spawn_record[0] = the 冰魔神 (ice-demon boss,
 * enemy_data 55, char_id 0x7B, lv10) carries pickup_kind=2 param=0x29, so
 * when the boss falls fd2_process_battle_drop_entries dispatches
 * consequence[0x29]. It runs the consequence ABI: the dispatch arg is the
 * recipient/killer char id, and that id is the recipient of the drop
 * (the plot gem item 0xD5 = 冰之眼). Its beat
 * sets up a local one-entry drop_record array from its 3-byte initial
 * value at 0x52745 ({0x00, 0xD5, 0x00}, i.e. DROP_ITEM / item id 0xD5, the
 * "enter hidden chapter" item), shows dialog page 3 (the 冰魔神's defeat
 * line), hands the array to fd2_process_battle_drop_entries(recipient, 1,
 * drop_entry), then shows dialog page 4. A straight-line, no-branch sequence with no RNG, no
 * numeric computation, and no CALL-return value used (all three calls are
 * void-context; each dialog's uint32 return is discarded).
 *
 * fd2_process_battle_drop_entries only opens the drop-reward dialog when
 * the recipient is on the player team (team == 2); for an enemy/NPC
 * recipient it returns after reading the entry, so the item dialog is
 * suppressed but the entry is still consumed.
 *
 * void __cdecl(uint stepping_char_id) per the tile-step dispatch hooks:
 * the stepping char id arrives as a single stack arg (the table at
 * 0x51B91 is uniform 1-arg cdecl, but tile-step slots pass the stepping
 * char id rather than the unread turn-event arg). EBX is not touched; the
 * __CHK(0x34) stack-probe prologue is compiler-injected and omitted here.
 *
 * The initial value of the local array is copied from 0x52745 into a
 * 4-byte stack slot (MOVSW + MOVSB over the 3 used bytes). The page-3 dialog and the
 * drop call are emitted inline; the handler then pre-pushes its own 8 args
 * (page=4 plus the fixed dialog geometry) and JMPs (0x3505A -> 0x34FB7)
 * into the shared display_dialog tail alt_43 hosted in
 * fd2_chapter_event_handler_27 (PUSH data_fd2_current_chapter_text_ptr; CALL
 * fd2_display_dialog_scene; ADD ESP,0x24; ADD ESP,4; POP EDI; POP ESI;
 * RET). That borrowed tail is an in-binary code-folding artifact; its
 * effect — the page-4 dialog plus cdecl cleanup + register restore — is
 * reproduced here as the inline page-4 dialog call for Layer-2 equivalence.
 *
 * Magic numbers (matching every dialog call in this group):
 *   0xA0000 VGA framebuffer base, 0x140 (=320) row stride,
 *   glyph colours DIALOG_TEXT_FILL_COLOR (0xCD) fill, DIALOG_TEXT_SHADOW_COLOR (0x4C) drop shadow
 *   and DIALOG_TEXT_BG_COLOR (0x4A) background, line height DIALOG_LINE_HEIGHT (0x13 = 19 rows),
 *   1 blink_flag.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_29__ch17_eye_gem_drop(uint32 stepping_char_id)
{
    drop_record drop_entry[1] = { { DROP_ITEM, ITEM_ICE_EYE } };

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_process_battle_drop_entries(stepping_char_id, 1, (uint32)drop_entry);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_2a__ch18_dialog @ 0x3505F
 *
 * Chapter 18 reinforcements: place the units of spawn group 1 (a wave of
 * 22 enemies) and show dialog page 6.
 *
 * Runs as idx 0x2A of the per-event handler table at 0x51B91. Chapter 18
 * binds it to turn 8, phase 0. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original pushes the eight page-6 dialog arguments and then
 * JMP 0x34C0F into the PUSH [data_fd2_current_chapter_text_ptr] /
 * CALL fd2_display_dialog_scene / ADD ESP,0x24 / RET tail of
 * fd2_spawn_group_1_and_show_dialog_page_1, so the dialog is written
 * as a direct call here.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_2a__ch18_dialog(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(1);
    /* 0x3508C: JMP 0x34C0F (shared dialog tail) */
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_2b__ch18_ai_ctrl @ 0x35091
 *
 * Chapter 18 AI switch: give the single runtime_char slot 0x10 (the
 * inclusive range 0x10..0x10) the AI class AI_CLASS_ATTACK_CHASE_CHAR.
 * Only the class nibble of ai_class is replaced; the AI_FLAG_* bits and
 * the rest of the slot are left alone.
 *
 * Runs on chapter 18 turn 3, phase 0, as idx 0x2B of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original pushes the AI class and the end index and JMPs (0x3509F)
 * into the tail of fd2_chapter_event_handler_12__ch15_dialog_with_state
 * at 0x34F37, which pushes the start index 0x10, makes the call and
 * returns; that is the compiler merging an identical tail, written here
 * as a direct call.
 *
 * Walkthrough: chapters/chapter_18.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_2b__ch18_ai_ctrl(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x10, 0x10, AI_CLASS_ATTACK_CHASE_CHAR);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_2c__ch19_ai_ctrl @ 0x350A4
 *
 * Chapter 19 AI switch: give the 31 runtime_char slots 0x1D..0x3B
 * (inclusive) the AI class AI_CLASS_ATTACK_CHASE_CHAR. Only the class
 * nibble of ai_class is replaced; the AI_FLAG_* bits and the rest of
 * each slot are left alone.
 *
 * Runs on chapter 19 turn 4, phase 2, as idx 0x2C of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original pushes the three arguments and JMPs (0x350B4) into the
 * call-and-return tail of fd2_chapter_event_handler_12__ch15_dialog_with_state
 * at 0x34F39 (CALL, ADD ESP,0xC, RET); that is the compiler merging an
 * identical tail, written here as a direct call.
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_2c__ch19_ai_ctrl(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x1D, 0x3B, AI_CLASS_ATTACK_CHASE_CHAR);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_2d__ch19_ai_ctrl @ 0x350B9
 *
 * Chapter 19 AI switch: give the 16 runtime_char slots 0x10..0x1F
 * (inclusive) the AI class AI_CLASS_ATTACK_CHASE_CHAR. Only the class
 * nibble of ai_class is replaced; the AI_FLAG_* bits and the rest of
 * each slot are left alone.
 *
 * Runs on chapter 19 turn 10, phase 2, as idx 0x2D of the per-event
 * handler table at 0x51B91. event_arg is the table's uniform argument
 * and is not read.
 *
 * The original pushes the AI class and the end index and JMPs (0x350C7)
 * into the tail of fd2_chapter_event_handler_12__ch15_dialog_with_state
 * at 0x34F37, which pushes the start index 0x10, makes the call and
 * returns; that is the compiler merging an identical tail, written here
 * as a direct call.
 *
 * Walkthrough: chapters/chapter_19.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_2d__ch19_ai_ctrl(uint32 event_arg)
{
    (void)event_arg;

    fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x10, 0x1F, AI_CLASS_ATTACK_CHASE_CHAR);
}

/* ----------------------------------------------------------------
 * fd2_chapter_event_handler_2e__ch19_reinforcement @ 0x350CC
 *   -- idx 0x2E of the per-event handler table at 0x51B91.
 *
 * Chapter 19: Banarosia arrives as a reinforcement. The chapter's
 * turn-event hook calls it at the end of the player's turn 6.
 *
 * A straight-line beat with no branches:
 *   1. Place spawn group 1 on the battlefield. In chapter 19's FDFIELD.DAT
 *      entry the only spawn record of group 1 is Banarosia, so he takes
 *      battle slot 0x40 (see fd2_chapter_19_post_action).
 *   2. Show dialog page 1 of the chapter text: Banarosia finds the
 *      mercenary band, meets Kailas and joins the fight.
 *   3. Add Banarosia (CHAR_BANAROSIA) to the party roster as a new member
 *      built from his character_base and character_growth entries.
 * None of the calls' return values is used.
 *
 * The table calls every entry as cdecl with one argument; this handler
 * does not read event_arg.
 *
 * Walkthrough: chapters/chapter_19.md
 * ---------------------------------------------------------------- */
void fd2_chapter_event_handler_2e__ch19_reinforcement(uint32 event_arg)
{
    (void)event_arg;

    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_BANAROSIA);
}

/* ----------------------------------------------------------------
 * data_fd2_chapter_init_phase_flag @ 0x53AFA (.object2, 1 byte)
 *
 * Single-byte chapter-init phase flag. Spawn-placement mode toggle
 * read by fd2_init_runtime_char_for_battle @ 0x10CB7: when the flag
 * is 0 it runs the nearest-available-tile search to place a newly
 * spawned battle char; when nonzero it uses the desired x/y from the
 * chapter portrait-load record as-is (no search).
 *
 * The chapter init/event handlers in this file (and the chinit.c
 * chapter init handlers) bracket their mid-chapter portrait reloads
 * with `flag = 1` ... `flag = 0`, so the value is 0 at rest. The
 * binary image is zero at this address and the first runtime touch
 * is a write, hence a zero-initialized tentative definition.
 *
 * Accessed strictly as a byte (MOV byte ptr [0x53AFA], imm8 by every
 * writer; byte compare-to-0 by the reader).
 * ---------------------------------------------------------------- */
uint8 data_fd2_chapter_init_phase_flag;

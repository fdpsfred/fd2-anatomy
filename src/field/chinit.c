/*
 * chinit.c — per-chapter init handlers
 *            (data_fd2_chapter_init_handler_table entries)
 */

#include "fd2.h"
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_chapter_01_init @ 0x3231B
 *
 * Opening scene of chapter 1 (CH01, 孤島), the only chapter whose
 * opening plays a prologue on two maps of their own before the chapter's
 * battle map. No parameters and no return value; reached only through
 * entry CH01 of data_fd2_chapter_init_handler_table.
 *
 * Prologue map CH01_PROLOGUE_MAP_A: set data_fd2_chapter_current_chapter_id
 * and set up the battle state, move the view window to tile (3, 0x22),
 * cutscene 0x63, walk the unit in battle slot 2 up 15 tiles, dialog page
 * 0, walk it up 13 more tiles, dialog page 1, fade the music out, cutscene
 * 0x64 with the fade to black armed. Then move the view window to (0, 0x2B),
 * play track BGM_TRACK_TOWN looping, fade the screen in, and alternate
 * cutscenes 0x65-0x68 with dialog pages 2-5; cutscene 0x69 fades to black.
 *
 * Prologue map CH01_PROLOGUE_MAP_B: set the chapter and the battle state up
 * again, move the view window to (5, 0x2A), spawn group 1, then cutscenes
 * 0x5A-0x61 and dialog pages 0-9 in turn, with spawn group 3 and a move to
 * (4, 0x29) before page 3, and battle slot 2 marked dead and spawn group 5
 * placed before page 5. After page 9 the music fades out and cutscene 0x62
 * fades to black.
 *
 * Chapter 1 (CH01): add CHAR_SOL, CHAR_YUNI, CHAR_ARES and CHAR_GAIA to the
 * party roster, set up the battle state, move the view window to (4, 0xC),
 * cutscene 0, wait 200 ms, dialog page 0, wait 200 ms, move the view to
 * (0, 0) and play the appearance of spawn group 1, cutscene 1, move the view
 * to (0, 0xF) and play the appearance of spawn group 2, cutscene 2, dialog
 * page 1, wait 200 ms, cutscene 5, mark battle slot 9 dead, draw one battle
 * frame, wait 100 ms, dialog page 2, clear every unit's facing, pan the
 * cursor to battle slot 0 and set the party's gold to 0.
 *
 * Dialog pages are pages of the current chapter's text, drawn straight to
 * the screen; cutscene numbers select a cutscene script; a spawn group is
 * the set of the chapter's spawn records carrying that group number. The
 * cursor overlay is turned off after every dialog page but the last one and
 * after the second and third battle state set-ups.
 * data_fd2_chapter_cutscene_event_state is 1 only around cutscenes 0x64,
 * 0x69 and 0x62, which makes them end in a fade to black.
 *
 * The walk counter is a byte in the original (XOR BL,BL / INC BL /
 * MOVZX EAX,BL at 0x3234B-0x3235B and 0x32394-0x323A4).
 * ---------------------------------------------------------------- */
void fd2_chapter_01_init(void)
{
    uint8 step;

    /* prologue map A */
    data_fd2_chapter_current_chapter_id = CH01_PROLOGUE_MAP_A;
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(3, 0x22);
    fd2_cutscene_event_trigger(0x63);
    for (step = 0; step < 0xf; step++) {
        fd2_walk_step_up(2);
    }
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    for (step = 0; step < 0xd; step++) {
        fd2_walk_step_up(2);
    }
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
    data_fd2_chapter_cutscene_event_state = 1;
    fd2_cutscene_event_trigger(0x64);
    data_fd2_chapter_cutscene_event_state = 0;

    fd2_pan_cursor_and_window(0, 0x2b);
    fd2_set_bgm_track_with_fade(BGM_TRACK_TOWN, BGM_LOOP_FOREVER);
    fd2_play_palette_fade_in();
    fd2_cutscene_event_trigger(0x65);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x66);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x67);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x68);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_chapter_cutscene_event_state = 1;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x69);
    data_fd2_chapter_cutscene_event_state = 0;

    /* prologue map B */
    data_fd2_chapter_current_chapter_id = CH01_PROLOGUE_MAP_B;
    fd2_init_battle_state_for_chapter();
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(5, 0x2a);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_cutscene_event_trigger(0x5a);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x5b);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x5c);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_load_chapter_portraits_and_dump_tmp(3);
    fd2_pan_cursor_and_window(4, 0x29);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x5d);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_mark_char_as_dead(2);
    fd2_load_chapter_portraits_and_dump_tmp(5);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x5e);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x5f);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x60);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x61);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_chapter_cutscene_event_state = 1;
    fd2_cutscene_event_trigger(0x62);
    data_fd2_chapter_cutscene_event_state = 0;

    /* chapter 1 */
    data_fd2_chapter_current_chapter_id = CH01;
    fd2_init_runtime_char_from_base_growth(CHAR_SOL);
    fd2_init_runtime_char_from_base_growth(CHAR_YUNI);
    fd2_init_runtime_char_from_base_growth(CHAR_ARES);
    fd2_init_runtime_char_from_base_growth(CHAR_GAIA);
    fd2_init_battle_state_for_chapter();
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(4, 0xc);
    fd2_cutscene_event_trigger(0);
    delay(200);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_pan_cursor_and_window(0, 0);
    fd2_animate_party_addition_with_appear_effect(1);
    fd2_cutscene_event_trigger(1);
    fd2_pan_cursor_and_window(0, 0xf);
    fd2_animate_party_addition_with_appear_effect(2);
    fd2_cutscene_event_trigger(2);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_cutscene_event_trigger(5);
    fd2_mark_char_as_dead(9);
    fd2_composite_battle_frame(0);
    delay(100);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
    data_fd2_shared_party_total_gold = 0;
}

/* ----------------------------------------------------------------
 * fd2_chapter_02_init @ 0x32D18
 *
 * Opening scene of chapter 2 (CH02, 羅德鎮). No parameters and no return
 * value; reached only through entry CH02 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (0xD, 0xB),
 * cutscene 9, wait 50 ms, dialog page 0, wait 200 ms, cutscene 0xA, wait
 * 200 ms, dialog page 1, wait 200 ms, create the characters of spawn group
 * 1, compose one battle frame (palette cycle advanced), wait 200 ms,
 * cutscene 0xB, dialog page 2, clear every character's facing, move the
 * view window to (6, 0xC), create the characters of spawn group 2 with
 * data_fd2_chapter_init_phase_flag set to 1 for the duration of that call,
 * cutscene 0xC, clear every character's facing again, dialog page 3 and
 * pan the cursor to character slot 0. The cursor overlay is turned off
 * after pages 0, 1 and 2 and is not turned back on here.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x32E87: after pushing the last
 * eight arguments of the page 3 dialog call it jumps to 0x33206 in
 * fd2_chapter_07_init, which pushes the text pointer, makes the call and
 * goes on to 0x33140 in fd2_chapter_05_init, the cursor pan and return.
 * The compiler merges the identical tails of the handlers of this file;
 * the source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_02_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(0xd, 0xb);
    fd2_cutscene_event_trigger(9);
    delay(50);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_cutscene_event_trigger(0xa);
    delay(200);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_composite_battle_frame(0);
    delay(200);
    fd2_cutscene_event_trigger(0xb);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_and_window(6, 0xc);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(2);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0xc);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_03_init @ 0x32E8C
 *
 * Opening scene of chapter 3 (CH03, 往塞拉村途中). No parameters and no return
 * value; reached only through entry CH03 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (3, 0x11),
 * wait 200 ms, dialog page 0, cutscene 0x12, create the characters of
 * spawn group 1, move the view window to (3, 6), wait 200 ms, cutscene
 * 0x11, dialog page 1, cutscene 0x13, dialog page 2, move the view window
 * back to (3, 0x11), dialog page 3, clear every character's facing and pan
 * the cursor to character slot 0. The cursor overlay is turned off after
 * pages 0, 1 and 2 and is not turned back on here.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x32FAD: after pushing the last
 * eight arguments of the page 3 dialog call it jumps to 0x3312D in
 * fd2_chapter_05_init, which pushes the text pointer, makes the call and
 * runs the two closing steps. The compiler merges the identical tails of
 * the handlers of this file; the source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_03_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(3, 0x11);
    delay(200);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x12);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_pan_cursor_and_window(3, 6);
    delay(200);
    fd2_cutscene_event_trigger(0x11);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x13);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(3, 0x11);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_04_init @ 0x32FB2
 *
 * Opening scene of chapter 4 (CH04, 塞拉村前). No parameters and no return
 * value; reached only through entry CH04 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (4, 0xB),
 * cutscene 0x14, dialog page 0, turn the cursor overlay off, create the
 * characters of spawn group 1, move the view window to (4, 0), wait 200
 * ms, dialog page 1, clear every character's facing and pan the cursor to
 * character slot 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33044: after pushing the last
 * eight arguments of the page 1 dialog call it jumps to 0x3312D in
 * fd2_chapter_05_init, which pushes the text pointer, makes the call and
 * runs the two closing steps (tails merged by the compiler; the source
 * writes every handler in full). fd2_chapter_08_init in turn jumps to
 * 0x33028 here, the stack clean-up after the 200 ms wait, and shares
 * everything from there on.
 * ---------------------------------------------------------------- */
void fd2_chapter_04_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(4, 0xb);
    fd2_cutscene_event_trigger(0x14);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_pan_cursor_and_window(4, 0);
    delay(200);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_05_init @ 0x33049
 *
 * Opening scene of chapter 5 (CH05, 塞拉村). No parameters and no return
 * value; reached only through entry CH05 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0, turn the cursor overlay
 * off, move the view window to tile (3, 3), wait 200 ms, create the
 * characters of spawn group 1, compose one battle frame (palette cycle
 * advanced), wait 200 ms, cutscene 0x16, dialog page 1, turn the cursor
 * overlay off, move the view window to (8, 0xE), cutscene 0x15, dialog
 * page 2, clear every character's facing and pan the cursor to character
 * slot 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * The end of this function is the tail that the compiler shares among the
 * handlers of this file. Other handlers jump into it at four places:
 * 0x3310C, the cutscene call (fd2_chapter_11_init, fd2_chapter_18_init,
 * each with its own cutscene number pushed); 0x3312D, the push of the text
 * pointer for the last dialog call (fd2_chapter_03_init, _04_, _26_, _27_
 * and _29_, each with its own page pushed); 0x3313B, the facing clear
 * (fd2_chapter_30_init); 0x33140, the cursor pan (fd2_chapter_07_init).
 * The source writes every handler in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_05_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(3, 3);
    delay(200);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_composite_battle_frame(0);
    delay(200);
    fd2_cutscene_event_trigger(0x16);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(8, 0xe);
    fd2_cutscene_event_trigger(0x15);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_06_init @ 0x3314B
 *
 * Opening scene of chapter 6 (CH06, 普里茲港). No parameters and no return
 * value; reached only through entry CH06 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, turn the cursor overlay off, dialog page
 * 0 and pan the cursor to character slot 0. The characters' facing is not
 * cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * In the original the function ends at 0x33164 with a jump to 0x3344D in
 * fd2_chapter_12_init, which pushes the first eight arguments of the page
 * 0 dialog call and goes on through 0x33206 in fd2_chapter_07_init (the
 * text pointer and the call) to the cursor pan at 0x33140 in
 * fd2_chapter_05_init (tails merged by the compiler; the source writes
 * every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_06_init(void)
{
    fd2_init_battle_state_for_chapter();
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_07_init @ 0x33169
 *
 * Opening scene of chapter 7 (CH07, 往王城的途中). No parameters and no return
 * value; reached only through entry CH07 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0, turn the cursor overlay
 * off, create the characters of spawn group 1 with
 * data_fd2_chapter_init_phase_flag set to 1 for the duration of that call,
 * move the view window to tile (8, 1), cutscene 0x1C, move the view window
 * to (8, 0), cutscene 0x1D, dialog page 1 and pan the cursor to character
 * slot 0. The characters' facing is not cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33214 with a jump to 0x33140 in
 * fd2_chapter_05_init, the cursor pan and return (tails merged by the
 * compiler; the source writes every handler in full). Other handlers jump
 * into this one at two places: 0x331EA, the stack clean-up before the page
 * 1 dialog call (fd2_chapter_24_init), and 0x33206, the push of the text
 * pointer for that call (fd2_chapter_02_init and fd2_chapter_12_init, each
 * with its own page pushed).
 * ---------------------------------------------------------------- */
void fd2_chapter_07_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(1);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_pan_cursor_and_window(8, 1);
    fd2_cutscene_event_trigger(0x1c);
    fd2_pan_cursor_and_window(8, 0);
    fd2_cutscene_event_trigger(0x1d);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_08_init @ 0x33219
 *
 * Opening scene of chapter 8 (CH08, 王城前的戰鬥). No parameters and no return
 * value; reached only through entry CH08 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (7, 0x20),
 * cutscene 0x1F, dialog page 0, move the view window to (7, 0x17),
 * cutscene 0x20, dialog page 1, clear every character's facing and pan the
 * cursor to character slot 0. The cursor overlay mode is not written.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33278: right after the call of
 * cutscene 0x20 it jumps to 0x33028 in fd2_chapter_04_init, which removes
 * the argument, pushes the arguments of the page 1 dialog call and goes on
 * to 0x3312D in fd2_chapter_05_init (tails merged by the compiler; the
 * source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_08_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(7, 0x20);
    fd2_cutscene_event_trigger(0x1f);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(7, 0x17);
    fd2_cutscene_event_trigger(0x20);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_09_init @ 0x3327D
 *
 * Opening scene of chapter 9 (CH09, 騎士的抉擇). No parameters and no return
 * value; reached only through entry CH09 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, turn character slots 0 to 0xA to face
 * up, move the view window to tile (6, 0), dialog page 0, turn the cursor
 * overlay off, cutscene 0x23, dialog page 1, pan the cursor to character
 * slot 0 and finally turn every character to face down again. The cursor
 * overlay mode is written only after page 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script.
 *
 * The function is self-contained in the original: no jump into another
 * handler's tail, and no other handler jumps into it.
 * ---------------------------------------------------------------- */
void fd2_chapter_09_init(void)
{
    int i;

    fd2_init_battle_state_for_chapter();
    for (i = 0; i < 0xb; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].facing = FACING_UP;
    }
    fd2_pan_cursor_and_window(6, 0);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x23);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
    fd2_clear_all_chars_facing();
}

/* ----------------------------------------------------------------
 * fd2_chapter_10_init @ 0x3332B
 *
 * Opening scene of chapter 10 (CH10, 洞窟中的激戰). No parameters and no
 * return value; reached only through entry CH10 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (0xA, 0),
 * set the paralysis turns of battlefield slots 0x32 (卡納恩三世) and 0x33
 * (索菲亞) to 100, dialog page 0 and pan the cursor to character slot 0.
 * The cursor overlay mode is not written and the characters' facing is
 * not cleared.
 *
 * 100 is far beyond the 2 to 5 turns a paralysis spell gives, so both
 * captives stay paralysed for the whole battle; fd2_chapter_10_end clears
 * the two counters again. Dialog pages are pages of the chapter's own
 * text, drawn straight to the screen.
 *
 * In the original the function ends at 0x33362 with a jump to 0x3344D in
 * fd2_chapter_12_init, which pushes the first eight arguments of the page
 * 0 dialog call and goes on through 0x33206 in fd2_chapter_07_init (the
 * text pointer and the call) to the cursor pan at 0x33140 in
 * fd2_chapter_05_init (tails merged by the compiler; the source writes
 * every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_10_init(void)
{
    runtime_char *unit;

    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(0xa, 0);

    /* Each slot's address is computed first and the counter written
     * through it (0x33346-0x33350, 0x33354-0x3335E). */
    unit = data_fd2_battle_runtime_char_array_ptr + 0x32;
    unit->status_turns[STATUS_PARALYSIS] = 100;
    unit = data_fd2_battle_runtime_char_array_ptr + 0x33;
    unit->status_turns[STATUS_PARALYSIS] = 100;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_11_init @ 0x33367
 *
 * Opening scene of chapter 11 (CH11, 幻之森林). No parameters and no return
 * value; reached only through entry CH11 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0, turn the cursor overlay
 * off, move the view window to tile (0xA, 7), create the characters of
 * spawn group 1, cutscene 0x26, dialog page 1, cutscene 0x27, dialog page
 * 2, clear every character's facing and pan the cursor to character slot
 * 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x333F0: after pushing cutscene
 * number 0x27 it jumps to 0x3310C in fd2_chapter_05_init, which makes the
 * cutscene call and runs the rest, page 2 included (tails merged by the
 * compiler; the source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_11_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(10, 7);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_cutscene_event_trigger(0x26);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x27);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_12_init @ 0x333F5
 *
 * Opening scene of chapter 12 (CH12, 北山道). No parameters and no return
 * value; reached only through entry CH12 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (4, 4),
 * create the characters of spawn group 1 with
 * data_fd2_chapter_init_phase_flag set to 1 for the duration of that call,
 * cutscene 0x28, move the view window to (0xB, 0x28), cutscene 0x29, clear
 * every character's facing, dialog page 0 and pan the cursor to character
 * slot 0. The cursor overlay mode is not written.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33466: after pushing the first
 * eight arguments of the page 0 dialog call it jumps to 0x33206 in
 * fd2_chapter_07_init, which pushes the text pointer, makes the call and
 * goes on to the cursor pan at 0x33140 in fd2_chapter_05_init (tails
 * merged by the compiler; the source writes every handler in full). Other
 * handlers jump into this one at two places: 0x33440, the call of the
 * cutscene (fd2_chapter_22_init, with its own cutscene number pushed), and
 * 0x3344D, the arguments of the page 0 dialog call (fd2_chapter_06_init,
 * _10_, _13_, _14_ and _17_).
 * ---------------------------------------------------------------- */
void fd2_chapter_12_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(4, 4);
    data_fd2_chapter_init_phase_flag = 1;
    fd2_load_chapter_portraits_and_dump_tmp(1);
    data_fd2_chapter_init_phase_flag = 0;
    fd2_cutscene_event_trigger(0x28);
    fd2_pan_cursor_and_window(0xb, 0x28);
    fd2_cutscene_event_trigger(0x29);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_13_init @ 0x3346B
 *
 * Opening scene of chapter 13 (CH13, 哈斯米爾之戰). No parameters and no
 * return value; reached only through entry CH13 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0 and pan the cursor to
 * character slot 0. The cursor overlay mode is not written and the
 * characters' facing is not cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * In the original the function ends at 0x3347A with a jump to 0x3344D in
 * fd2_chapter_12_init, which pushes the first eight arguments of the page
 * 0 dialog call and goes on through 0x33206 in fd2_chapter_07_init (the
 * text pointer and the call) to the cursor pan at 0x33140 in
 * fd2_chapter_05_init (tails merged by the compiler; the source writes
 * every handler in full). fd2_chapter_16_init and
 * fd2_chapter_19_20_21_init_shared, whose bodies are the same, push the
 * stack-probe size and jump to 0x33470, the CALL __CHK here, and share
 * the whole body.
 * ---------------------------------------------------------------- */
void fd2_chapter_13_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_14_init @ 0x3347C
 *
 * Opening scene of chapter 14 (CH14, 平原的會戰). No parameters and no
 * return value; reached only through entry CH14 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (0x14,
 * 0x14), dialog page 0 and pan the cursor to character slot 0. The cursor
 * overlay mode is not written and the characters' facing is not cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * In the original the function ends at 0x33497 with a jump to 0x3344D in
 * fd2_chapter_12_init, which pushes the first eight arguments of the page
 * 0 dialog call and goes on through 0x33206 in fd2_chapter_07_init (the
 * text pointer and the call) to the cursor pan at 0x33140 in
 * fd2_chapter_05_init (tails merged by the compiler; the source writes
 * every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_14_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(0x14, 0x14);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_15_init @ 0x334D9
 *
 * Opening scene of chapter 15 (CH15, 拉卡湖的激戰). No parameters and no
 * return value; reached only through entry CH15 of
 * data_fd2_chapter_init_handler_table.
 *
 * The chapter text holds two versions of the opening, three dialog pages
 * each: pages 0-2 when 凱麗 (CHAR_KELLY) is in the party, pages 3-5 when
 * she is not. page_base is the first page of the chosen version:
 * (in party ^ 1) * 3, worked out in 8 bits (XOR AL,1; MOV AH,3; MUL AH;
 * MOVZX EBX,AL at 0x334F3-0x33510).
 *
 * Steps: set up the battle state, dialog page page_base, move the view
 * window to tile (0x18, 0x11), dialog page page_base + 1, turn the
 * cursor overlay off, cutscene 0x30, dialog page page_base + 2 and pan
 * the cursor to character slot 0. No characters are placed and no
 * portraits are loaded here.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * The last call and the RET (0x33594-0x3359F) are also the end of
 * fd2_chapter_23_init and fd2_chapter_28_init, which jump there
 * (tails merged by the compiler).
 * ---------------------------------------------------------------- */
void fd2_chapter_15_init(void)
{
    int page_base;

    fd2_init_battle_state_for_chapter();
    /* Both masks keep the 8-bit XOR AL,1 / MUL AH of the original
     * (0x334F3-0x33510); casts to uint8 compile differently. */
    page_base = (int)((((fd2_check_party_has_char_id(CHAR_KELLY) & 0xff) ^ 1) * 3)
                      & 0xff);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, (uint32)page_base,
                             SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(0x18, 0x11);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, (uint32)(page_base + 1),
                             SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x30);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, (uint32)(page_base + 2),
                             SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_16_init @ 0x335A0
 *
 * Opening scene of chapter 16 (CH16, 冰原之戰). No parameters and no return
 * value; reached only through entry CH16 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0 and pan the cursor to
 * character slot 0 -- the same body as fd2_chapter_13_init.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * In the original the function is only PUSH 0x28 (the stack-probe size)
 * and JMP 0x33470, the CALL __CHK inside fd2_chapter_13_init, so it runs
 * that function's whole body (tails merged by the compiler; the source
 * writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_16_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_17_init @ 0x335AA
 *
 * Opening scene of chapter 17 (CH17, 血與冰之刃). No parameters and no
 * return value; reached only through entry CH17 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state; when 蜜蒂 (CHAR_MITTI) is not in the
 * party roster, create the characters of spawn group 1; then dialog page 0
 * and pan the cursor to character slot 0. The cursor overlay mode is not
 * written and the characters' facing is not cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; a spawn group is the set of the chapter's spawn records carrying
 * that group number.
 *
 * In the original both paths end with a jump to 0x3344D in
 * fd2_chapter_12_init (0x335C5 when 蜜蒂 is in the roster, 0x335D5 after
 * the spawn), which pushes the first eight arguments of the page 0 dialog
 * call and goes on through 0x33206 in fd2_chapter_07_init (the text
 * pointer and the call) to the cursor pan at 0x33140 in
 * fd2_chapter_05_init (tails merged by the compiler; the source writes
 * every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_17_init(void)
{
    fd2_init_battle_state_for_chapter();
    if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {
        fd2_load_chapter_portraits_and_dump_tmp(1);
    }
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_18_init @ 0x335DA
 *
 * Opening scene of chapter 18 (CH18, 遙遠的彼岸). No parameters and no return
 * value; reached only through entry CH18 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0, turn the cursor overlay
 * off, move the view window to tile (0x10, 4), cutscene 0x36, dialog page
 * 1, turn the cursor overlay off, move the view window to (0x10, 4) again,
 * cutscene 0x37, dialog page 2, clear every character's facing and pan the
 * cursor to character slot 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x3366F: after pushing cutscene
 * number 0x37 it jumps to 0x3310C in fd2_chapter_05_init, which makes the
 * cutscene call and runs the rest, page 2 included (tails merged by the
 * compiler; the source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_18_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0x10, 4);
    fd2_cutscene_event_trigger(0x36);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0x10, 4);
    fd2_cutscene_event_trigger(0x37);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_19_20_21_init_shared @ 0x33674
 *
 * Opening scene shared by chapters 19, 20 and 21 (CH19, 黑暗中的狙擊;
 * CH20, 死亡般的沈寂; CH21, 亞述森林). No parameters and no return value;
 * reached only through entries CH19, CH20 and CH21 of
 * data_fd2_chapter_init_handler_table -- the only entry of that table
 * shared by more than one chapter.
 *
 * Steps: set up the battle state, dialog page 0 and pan the cursor to
 * character slot 0 -- the same body as fd2_chapter_13_init.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * In the original the function is only PUSH 0x28 (the stack-probe size)
 * and JMP 0x33470, the CALL __CHK inside fd2_chapter_13_init, so it runs
 * that function's whole body (tails merged by the compiler; the source
 * writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_19_20_21_init_shared(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_22_init @ 0x3367E
 *
 * Opening scene of chapter 22 (CH22, 遠古的呼喚). No parameters and no
 * return value; reached only through entry CH22 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (0x10,
 * 0x1C), cutscene 0x43, clear every character's facing, dialog page 0 and
 * pan the cursor to character slot 0. The cursor overlay mode is not
 * written.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script.
 *
 * In the original the function ends at 0x3369B: after pushing cutscene
 * number 0x43 it jumps to 0x33440 in fd2_chapter_12_init, which makes the
 * cutscene call, clears the facing and runs the rest, page 0 included
 * (tails merged by the compiler; the source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_22_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(0x10, 0x1c);
    fd2_cutscene_event_trigger(0x43);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_23_init @ 0x336A0
 *
 * Opening scene of chapter 23 (CH23, 向天空之旅). No parameters and no
 * return value; reached only through entry CH23 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps:
 *   1. set up the battle state;
 *   2. mark character slots 0-0xF dead (fd2_mark_char_as_dead writes
 *      CHARFLAG_DEAD over the whole flags byte; HP is not changed);
 *   3. move the view window to tile (0xE, 0x20) and play the screen-wide
 *      spell centred on the cursor's screen tile plus (6, 5), first
 *      radius 10, growing by 8 per frame;
 *   4. every one of slots 0-0xF whose hp_current is not 0 gets flags 0
 *      and faces up; slots with 0 HP stay dead;
 *   5. draw a battle frame, write the base palette back and wait 500 ms;
 *   6. dialog page 0, move the view window to (0xE, 0x1D), then cutscene
 *      0x44, dialog page 1, cutscene 0x45, dialog page 2, cutscene 0x46,
 *      dialog page 3;
 *   7. turn the cursor overlay off, move the view window to (0xE, 0xD),
 *      place spawn group 1 and wait 200 ms;
 *   8. white flash: the whole palette brightened by 0xFF (every component
 *      clamps to the maximum) for 100 ms, then a battle frame, the base
 *      palette again and a 500 ms wait;
 *   9. slots 0x10 and 0x11 face up, dialog page 4, clear every
 *      character's facing and pan the cursor to character slot 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * The last call is not in this function in the original: 0x338BF jumps to
 * the end of fd2_chapter_15_init (0x33594), which pans to slot 0 and
 * returns (tails merged by the compiler).
 * ---------------------------------------------------------------- */
void fd2_chapter_23_init(void)
{
    int i;

    fd2_init_battle_state_for_chapter();
    for (i = 0; i < 0x10; i++) {
        fd2_mark_char_as_dead(i);
    }
    fd2_pan_cursor_and_window(0xe, 0x20);
    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x + 6,
                                         data_fd2_battle_cursor_screen_y + 5,
                                         10, 8);
    for (i = 0; i < 0x10; i++) {
        if (data_fd2_battle_runtime_char_array_ptr[i].hp_current != 0) {
            data_fd2_battle_runtime_char_array_ptr[i].flags = 0;
            data_fd2_battle_runtime_char_array_ptr[i].facing = FACING_UP;
        }
    }
    fd2_composite_battle_frame(0);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    delay(500);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(0xe, 0x1d);
    fd2_cutscene_event_trigger(0x44);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x45);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x46);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0xe, 0xd);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    delay(200);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0xff);
    delay(100);
    fd2_composite_battle_frame(0);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    delay(500);
    data_fd2_battle_runtime_char_array_ptr[0x10].facing = FACING_UP;
    data_fd2_battle_runtime_char_array_ptr[0x11].facing = FACING_UP;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_24_init @ 0x338C4
 *
 * Opening scene of chapter 24 (CH24, 在天空的彼方). No parameters and no return
 * value; reached only through entry CH24 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, dialog page 0, create the characters of
 * spawn group 1, then show four places of the map by moving the view
 * window to tile (0, 4), (0, 0x16), (0x1A, 0x18) and (0x1A, 2) with a 400
 * ms wait after each, dialog page 1 and pan the cursor to character slot
 * 0. The cursor overlay mode is not written and the characters' facing is
 * not cleared.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33965: right after the call of
 * the fourth wait it jumps to 0x331EA in fd2_chapter_07_init, which
 * removes the argument, makes the page 1 dialog call and goes on to the
 * cursor pan at 0x33140 in fd2_chapter_05_init (tails merged by the
 * compiler; the source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_24_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_load_chapter_portraits_and_dump_tmp(1);
    fd2_pan_cursor_and_window(0, 4);
    delay(400);
    fd2_pan_cursor_and_window(0, 0x16);
    delay(400);
    fd2_pan_cursor_and_window(0x1a, 0x18);
    delay(400);
    fd2_pan_cursor_and_window(0x1a, 2);
    delay(400);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_25_init @ 0x3396A
 *
 * Opening scene of chapter 25 (CH25, 火焰的審判), the only chapter whose
 * opening stages a quake. No parameters and no return value; reached
 * only through entry CH25 of data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, load sound bank
 * FDOTHER_EARTHQUAKE_SFX_BANK of FDOTHER.DAT into
 * data_fd2_audio_status_effect_sfx_handle_ptr, move the view window to
 * tile (5, 0), dialog page 1, clear the whole battle work area, then four
 * quakes, each playing sound 1 of the bank once and shaking the view: three
 * shakes of 0x14 frames, each followed by a 600 ms pause, and a last
 * shake of 0x3C frames (three times as long) with no pause. Then dialog
 * page 2, pan the cursor to character slot 0 and stop and free the sound
 * bank. No characters are placed and no portraits are loaded here.
 *
 * The handle is set to 0 before the load and the load is given no old
 * buffer to free, so a bank still held there is not freed (0x33979,
 * 0x33985). The last call is a tail jump in the original (0x33AA9).
 * ---------------------------------------------------------------- */
void fd2_chapter_25_init(void)
{
    fd2_init_battle_state_for_chapter();
    data_fd2_audio_status_effect_sfx_handle_ptr = 0;
    data_fd2_audio_status_effect_sfx_handle_ptr = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_EARTHQUAKE_SFX_BANK);
    fd2_pan_cursor_and_window(5, 0);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    memset(data_fd2_graphics_work_area_ptr, 0, WORK_AREA_SIZE);

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 1, 1);
    fd2_animate_screen_shake(0x14);
    delay(600);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 1, 1);
    fd2_animate_screen_shake(0x14);
    delay(600);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 1, 1);
    fd2_animate_screen_shake(0x14);
    delay(600);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 1, 1);
    fd2_animate_screen_shake(0x3c);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_to_char(0);
    fd2_stop_and_free_status_effect_sfx();
}

/* ----------------------------------------------------------------
 * fd2_chapter_26_init @ 0x33AAE
 *
 * Opening scene of chapter 26 (CH26, 未知的迴廊). No parameters and no return
 * value; reached only through entry CH26 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (9, 0x27),
 * cutscene 0x4C (the script fd2_chapter_27_init also plays), dialog page
 * 0, clear every character's facing and pan the cursor to character slot
 * 0. The cursor overlay mode is not written.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33AEC: after pushing the last
 * eight arguments of the page 0 dialog call it jumps to 0x3312D in
 * fd2_chapter_05_init, which pushes the text pointer, makes the call and
 * runs the two closing steps (tails merged by the compiler; the source
 * writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_26_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(9, 0x27);
    fd2_cutscene_event_trigger(0x4c);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_27_init @ 0x33AF1
 *
 * Opening scene of chapter 27 (CH27, 命運的交會點). No parameters and no return
 * value; reached only through entry CH27 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, move the view window to tile (9, 0x31),
 * cutscene 0x4C (the script fd2_chapter_26_init also plays), dialog page
 * 0; dialog page 3 only when a character of slots 0..15 carries
 * ITEM_SKY_KEY, 天空之鑰 (fd2_any_char_has_item does not return
 * PARTY_LACKS_ITEM);
 * dialog page 4; move the view window to (9, 0x31) again; then three
 * screen-wide spell effects, each followed by rewriting the whole palette
 * with nothing added:
 *
 *   1. centre 3 rows below the cursor's view-window tile, then dialog
 *      page 5;
 *   2. centre on the cursor's tile, then cutscene 0x51 and dialog page 6;
 *   3. centre 2 columns right of the cursor's tile, then dialog page 7.
 *
 * Every effect starts at radius 2 and grows by 2 per frame. The handler
 * ends by clearing every character's facing and panning the cursor to
 * character slot 0. Pages 1 and 2 are not shown here and the cursor
 * overlay mode is not written.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33C98: after pushing the last
 * eight arguments of the page 7 dialog call it jumps to 0x3312D in
 * fd2_chapter_05_init, which pushes the text pointer, makes the call and
 * runs the two closing steps (tails merged by the compiler; the source
 * writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_27_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_pan_cursor_and_window(9, 0x31);
    fd2_cutscene_event_trigger(0x4c);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    if (fd2_any_char_has_item(ITEM_SKY_KEY) != PARTY_LACKS_ITEM) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(9, 0x31);
    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x,
                                         data_fd2_battle_cursor_screen_y + 3,
                                         2, 2);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x,
                                         data_fd2_battle_cursor_screen_y,
                                         2, 2);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    fd2_cutscene_event_trigger(0x51);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x + 2,
                                         data_fd2_battle_cursor_screen_y,
                                         2, 2);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_28_init @ 0x33C9D
 *
 * Opening scene of chapter 28 (CH28, 探索者). No parameters and no return
 * value; reached only through entry CH28 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps:
 *   1. set up the battle state;
 *   2. mark character slots 0-0x13 dead (fd2_mark_char_as_dead writes
 *      CHARFLAG_DEAD over the whole flags byte; HP is not changed);
 *   3. move the view window to tile (0x1D, 0xF) and play the screen-wide
 *      spell centred on the cursor's screen tile plus (6, 5), first
 *      radius 10, growing by 8 per frame;
 *   4. every one of slots 0-0x13 whose hp_current is not 0 gets flags 0;
 *      slots with 0 HP stay dead, and no facing is set here;
 *   5. draw a battle frame, write the base palette back and wait 500 ms;
 *   6. cutscene 0x55 three times in a row, clear every character's
 *      facing, dialog page 0;
 *   7. turn the cursor overlay off, then two spawn scenes with a white
 *      flash (fd2_cinematic_chapter_portrait_dump_with_white_flash): view
 *      window to (0, 0x10) placing spawn group 6, then to (7, 0x10)
 *      placing spawn group 7;
 *   8. cursor overlay back to CURSOR_OVERLAY_CURSOR_ONLY and pan the
 *      cursor to character slot 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen.
 *
 * The last call is not in this function in the original: 0x33DB5 jumps to
 * the end of fd2_chapter_15_init (0x33594), which pans to slot 0 and
 * returns (tails merged by the compiler).
 * ---------------------------------------------------------------- */
void fd2_chapter_28_init(void)
{
    int i;

    fd2_init_battle_state_for_chapter();
    for (i = 0; i < 0x14; i++) {
        fd2_mark_char_as_dead(i);
    }
    fd2_pan_cursor_and_window(0x1d, 0xf);
    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x + 6,
                                         data_fd2_battle_cursor_screen_y + 5,
                                         10, 8);
    for (i = 0; i < 0x14; i++) {
        if (data_fd2_battle_runtime_char_array_ptr[i].hp_current != 0) {
            data_fd2_battle_runtime_char_array_ptr[i].flags = 0;
        }
    }
    fd2_composite_battle_frame(0);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    delay(500);
    fd2_cutscene_event_trigger(0x55);
    fd2_cutscene_event_trigger(0x55);
    fd2_cutscene_event_trigger(0x55);
    fd2_clear_all_chars_facing();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cinematic_chapter_portrait_dump_with_white_flash(0, 0x10, 6);
    fd2_cinematic_chapter_portrait_dump_with_white_flash(7, 0x10, 7);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_29_init @ 0x33DBA
 *
 * Opening scene of chapter 29 (CH29, 無邊的黑暗之中). No parameters and no return
 * value; reached only through entry CH29 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, turn the cursor overlay off, move the
 * view window to tile (9, 0x38), cutscene 0x56, dialog page 7,
 * fd2_cinematic_chapter_portrait_dump_with_white_flash(9, 0x13, 8) (view
 * window to (9, 0x13), spawn group 8), dialog page 8, clear every
 * character's facing and pan the cursor to character slot 0. The pages
 * shown here start at 7, not at 0.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33E37: after pushing the last
 * eight arguments of the page 8 dialog call it jumps to 0x3312D in
 * fd2_chapter_05_init, which pushes the text pointer, makes the call and
 * runs the two closing steps (tails merged by the compiler; the source
 * writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_29_init(void)
{
    fd2_init_battle_state_for_chapter();
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(9, 0x38);
    fd2_cutscene_event_trigger(0x56);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cinematic_chapter_portrait_dump_with_white_flash(9, 0x13, 8);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * fd2_chapter_30_init @ 0x33E3C
 *
 * Opening scene of chapter 30 (CH30, 傳說的終章). No parameters and no return
 * value; reached only through entry CH30 of
 * data_fd2_chapter_init_handler_table.
 *
 * Steps: set up the battle state, cutscene 0x57, move the view window to
 * tile (0x10, 0x13), dialog page 0, turn the cursor overlay off, move the
 * view window to (0x10, 1), warp character slots 0x15, 0x16, 0x17 and 0x18
 * to tiles (0x15, 5), (0x17, 5), (0x14, 5) and (0x18, 5), dialog page 1,
 * white palette flash, dialog page 2, turn the cursor overlay off, move
 * the view window to (0x10, 0xE), warp character slots 0x18, 0x19 and 0x1A
 * to tiles (0x16, 0x12), (0x15, 0x12) and (0x17, 0x12), set the cursor
 * overlay back to CURSOR_OVERLAY_CURSOR_ONLY, clear every character's
 * facing and pan the cursor to character slot 0. Slot 0x18 is warped
 * twice: to (0x18, 5) in the first batch and on to (0x16, 0x12) in the
 * second.
 *
 * The arguments of fd2_cinematic_warp_char_to_tile are the character slot,
 * tile x and tile y.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen; cutscene numbers select a cutscene script; a spawn group is the
 * set of the chapter's spawn records carrying that group number.
 *
 * In the original the function ends at 0x33F73 with a jump to 0x3313B in
 * fd2_chapter_05_init, the facing clear, cursor pan and return (tails
 * merged by the compiler; the source writes every handler in full).
 * ---------------------------------------------------------------- */
void fd2_chapter_30_init(void)
{
    fd2_init_battle_state_for_chapter();
    fd2_cutscene_event_trigger(0x57);
    fd2_pan_cursor_and_window(0x10, 0x13);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0x10, 1);
    fd2_cinematic_warp_char_to_tile(0x15, 0x15, 5);
    fd2_cinematic_warp_char_to_tile(0x16, 0x17, 5);
    fd2_cinematic_warp_char_to_tile(0x17, 0x14, 5);
    fd2_cinematic_warp_char_to_tile(0x18, 0x18, 5);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_animate_palette_flash_pulse_white();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0x10, 0xe);
    fd2_cinematic_warp_char_to_tile(0x18, 0x16, 0x12);
    fd2_cinematic_warp_char_to_tile(0x19, 0x15, 0x12);
    fd2_cinematic_warp_char_to_tile(0x1a, 0x17, 0x12);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_clear_all_chars_facing();
    fd2_pan_cursor_to_char(0);
}

/* ----------------------------------------------------------------
 * Global data owned by this translation unit
 * ---------------------------------------------------------------- */

/* data_fd2_battle_cursor_overlay_mode @ 0x51A83
 *
 * What the battle scene draws at the cursor tile (enum cursor_overlay_mode).
 * fd2_paint_cursor_overlay_pattern compares it with 1..6 and draws nothing
 * for any other value; the cursor steppers skip their immediate redraw while
 * it is CURSOR_OVERLAY_NONE (0x11B87); fd2_pan_cursor_to_tile_animated waits
 * one BIOS tick per tile unless it is CURSOR_OVERLAY_NONE or
 * CURSOR_OVERLAY_CLEAR_MARK (0x12D1F-0x12D2F).
 * Item and spell targeting store the effect's area value +
 * CURSOR_OVERLAY_AREA_0; fd2_wait_for_action_target_input reads the mode back
 * as a scan distance (the value minus 1 when it is above 1, 0x115DC-0x115EA).
 * Cutscenes, turn changes and AI moves set CURSOR_OVERLAY_NONE;
 * CURSOR_OVERLAY_CURSOR_ONLY is the normal state while the player has control. */
uint32 data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY; /* enum cursor_overlay_mode */

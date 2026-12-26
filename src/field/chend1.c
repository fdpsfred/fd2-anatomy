/*
 * chend1.c — Chapter end handlers (chapters 1-19)
 */

#include "fd2.h"
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_chapter_01_end @ 0x22EF6
 *
 * Closing scene of chapter 1 (CH01, 孤島). No parameters and no return
 * value; reached only through entry CH01 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: dialog page 9 of the chapter's own text (drawn straight to the
 * screen, portrait blinking on), write the battlefield units back into
 * the party roster, then set the current chapter to CH02 so the engine
 * loads chapter 2 next. The chapter id is stored outright rather than
 * incremented. No character joins here.
 * ---------------------------------------------------------------- */
void fd2_chapter_01_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = CH02;
}

/* ----------------------------------------------------------------
 * fd2_chapter_02_end @ 0x22F37
 *
 * Closing scene of chapter 2 (CH02, 羅德鎮). No parameters and no return
 * value; reached only through entry CH02 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - check runtime chars 5..0xA, the six allied villagers of this
 *     battlefield, for the dead flag; the scan does not stop at the first
 *     dead one;
 *   - all alive: dialog page 6, then the first player unit with a free item
 *     slot gets a 力量藥水 (ITEM_POWER_POTION); someone dead: page 7 only;
 *   - pan the view window to (0xE, 2); the characters of spawn group 4
 *     (spawn records whose spawn_group byte is 4, see
 *     fd2_place_spawn_group_and_dump_tmp) enter the battlefield;
 *     wait 100 ms and play cutscene event 0xE;
 *   - dialog page 8, then cutscene event 0xF after a 200 ms wait;
 *   - dialog page 9, pan the view window up to (0xE, 1) and play
 *     cutscene event 0x10, with 200 ms waits around the pan and the
 *     event;
 *   - dialog page 10, then 希莉亞 (CHAR_CELIA) joins;
 *   - write the battlefield units back into the party roster and set the
 *     current chapter to CH03. The chapter id is stored outright rather
 *     than incremented.
 * Original bug: cutscene events 0xE and 0x10 move unit 0x1B, which is 希莉亞
 * only after the turn 3 bandits have entered; she does not move if the
 * battle ends before that.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. After pages 8 and 9 the cursor
 * overlay is switched off before the cutscene event runs.
 * ---------------------------------------------------------------- */
void fd2_chapter_02_end(void)
{
    /* uint8 as in the original: the flag lives in CL (0x22F42, 0x22F68)
     * and is widened before the test (0x22F6C MOVZX EAX,CL). */
    uint8 villager_dead;
    int i;

    villager_dead = 0;
    for (i = 5; i < 0xb; i = i + 1) {
        /* (int) keeps the mask a byte test (0x22F61 TEST byte [..],1) */
        if ((data_fd2_battle_runtime_char_array_ptr[i].flags & (int)CHARFLAG_DEAD) != 0) {
            villager_dead = 1;
        }
    }

    /* the all-alive path falls through, as in the original (0x22F71 JNZ) */
    if (villager_dead == 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_give_item_to_first_player_char(ITEM_POWER_POTION);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }

    fd2_pan_cursor_and_window(0xe, 2);
    fd2_place_spawn_group_and_dump_tmp(4);
    delay(100);
    fd2_cutscene_event_trigger(0xe);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_cutscene_event_trigger(0xf);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    delay(200);
    fd2_pan_cursor_and_window(0xe, 1);
    delay(200);
    fd2_cutscene_event_trigger(0x10);
    delay(200);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_CELIA);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = CH03;
}

/* ----------------------------------------------------------------
 * fd2_chapter_03_end @ 0x230F2
 *
 * Closing scene of chapter 3 (CH03, 往塞拉村途中). No parameters and no
 * return value; reached only through entry CH03 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: copy the three scene tables (per-char X, Y and facing of runtime
 * chars 0..6) onto the stack, write the battlefield units back into the
 * party roster, then branch on runtime char 6, the companion this chapter
 * has to keep alive:
 *   alive: stage the scene (chars 0..6 from the copies, no extra char, view
 *     window and cursor at (2, 0)), dialog page 7, and recruit 鐵諾
 *     (CHAR_TINO) into the party;
 *   dead:  dialog page 6 only, nobody joins.
 * Either way the current chapter id then advances by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 *
 * The tables are copied before the branch, so the dead path copies them
 * too without using them. Both paths of the original end with a JMP to
 * 0x2328A in fd2_chapter_05_end, which increments the chapter id and
 * returns (tails merged by the compiler; the source writes the step here).
 * ---------------------------------------------------------------- */
void fd2_chapter_03_end(void)
{
    /* One byte per runtime char 0..6; a struct so that each table is
     * copied as a block (MOVSD, MOVSW, MOVSB at 0x2310A-0x23125). */
    struct ch03_scene_table { uint8 slot[7]; } pos_x, pos_y, facing;

    pos_x = *(const struct ch03_scene_table *)data_fd2_chapter_ch03_end_scene_char_pos_x_table;
    pos_y = *(const struct ch03_scene_table *)data_fd2_chapter_ch03_end_scene_char_pos_y_table;
    facing = *(const struct ch03_scene_table *)data_fd2_chapter_ch03_end_scene_char_facing_table;
    fd2_save_runtime_char_to_template();

    /* runtime char 6: the companion who joins (also the last scene slot);
     * the dead path comes first, as in the original (0x23137 JZ) */
    if (fd2_check_char_is_dead(6) != 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
    else {
        /* extra char x / y / facing are unused without an extra char */
        fd2_setup_chars_and_camera_for_intro((uint32)pos_x.slot, (uint32)pos_y.slot, (uint32)facing.slot,
                                             0, 6, INTRO_NO_EXTRA_CHAR, 0, 0, 0, 2, 0);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_TINO);
    }

    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_04_end @ 0x231BC
 *
 * Closing scene of chapter 4 (CH04, 塞拉村前). No parameters and no
 * return value; reached only through entry CH04 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: dialog page 4 of the chapter's own text (drawn straight to the
 * screen, portrait blinking on), write the battlefield units back into
 * the party roster, then advance the current chapter by one. Nobody
 * joins here.
 *
 * Tails of this body are shared by other chapter-end handlers, which
 * jump into it instead of repeating the code (tails merged by the
 * compiler):
 *   0x231C6 (dialog page 4 onward) <- fd2_chapter_09_end (0x235F4)
 *   0x231DF (text pointer push onward, the caller has pushed the other
 *            eight dialog arguments) <- fd2_chapter_06_end (0x232E3),
 *            fd2_chapter_28_end (0x25487)
 *   0x231F2 (chapter increment and RET) <- fd2_chapter_11_end (0x237D0),
 *            fd2_chapter_19_end (0x23E6F)
 * Each of those functions writes its tail out in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_04_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_05_end @ 0x231F9
 *
 * Closing scene of chapter 5 (CH05, 塞拉村). No parameters and no return
 * value; reached only through entry CH05 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: copy the chapter's three end-scene tables (X, Y and facing of
 * battlefield slots 0..6) onto the stack and stage the scene with
 * fd2_setup_chars_and_camera_for_intro: slots 0..6 from the tables, slot
 * 0x29 at tile (0xC, 8) facing down, view window and cursor at (6, 4).
 * Then dialog page 9 of the chapter's own text (drawn straight to the
 * screen, portrait blinking on); 瑪琳 (CHAR_MARIN) joins; write the
 * battlefield units back into the party roster; advance the current
 * chapter by one.
 *
 * Two tails of the original are shared by other chapter-end handlers,
 * which jump into them: fd2_chapter_08_end (0x235B7) pushes its own char
 * id and enters at the join call (0x2327D), and fd2_chapter_03_end
 * (0x23160, 0x231B7) enters at the chapter increment (0x2328A). Each of
 * those functions writes its tail out in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_05_end(void)
{
    /* Each table is copied as one 7-byte block (MOVSD, MOVSW, MOVSB at
     * 0x23211, 0x2321E, 0x23229), so the copies are struct assignments
     * into byte arrays; struct locals instead of the arrays put the X and
     * Y copies at each other's frame offsets (X is at ESP+0x10, 0x23208). */
    struct scene_column { uint8 slot[7]; };
    uint8 pos_x[7];
    uint8 pos_y[7];
    uint8 facing[7];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch05_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch05_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch05_end_scene_char_facing_table;

    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 6, 0x29, 0xc, 8, FACING_DOWN, 6, 4);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_MARIN);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_06_end @ 0x23296
 *
 * Closing scene of chapter 6 (CH06, 普里茲港). No parameters and no
 * return value; reached only through entry CH06 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: 貝克威 (CHAR_BECKWITH) joins the party; spawn the chapter's
 * spawn group 3 onto the battlefield (the spawn records whose group byte
 * is 3); pan the view window to (5, 0xE); play cutscene script 0x1B;
 * dialog page 6 of the chapter's own text (drawn straight to the screen,
 * portrait blinking on); write the battlefield units back into the party
 * roster; advance the current chapter by one.
 * Original bug: cutscene script 0x1B moves unit 0x22, but 貝克威 is unit 0x2E
 * when the 13 units of turn 15 have entered (0x34835), and he does not walk
 * in.
 *
 * The original pushes the dialog arguments and then jumps (0x232E3) into
 * the tail of fd2_chapter_04_end at 0x231DF, which pushes the text
 * pointer, shows the dialog, saves the roster and increments the chapter
 * id (tails merged by the compiler; the source writes the steps here).
 * ---------------------------------------------------------------- */
void fd2_chapter_06_end(void)
{
    fd2_init_runtime_char_from_base_growth(CHAR_BECKWITH);
    fd2_place_spawn_group_and_dump_tmp(3);
    fd2_pan_cursor_and_window(5, 0xe);
    fd2_cutscene_event_trigger(0x1b);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_07_end @ 0x232E8
 *
 * Closing scene of chapter 7 (CH07, 往王城的途中). No parameters and no
 * return value; reached only through entry CH07 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: copy the three scene tables (per-char X, Y and facing of runtime
 * chars 0..8) onto the stack, write the battlefield units back into the
 * party roster, then decide whether 凱麗 joins. She joins only if both hold:
 *   - byte 0x11 of the tile-event consumed-flags block is 1: the chapter-7
 *     event fd2_chapter_event_handler_19__ch7_first_time ran during the
 *     battle (it sets that byte);
 *   - runtime char 0x2B, the slot 凱麗 occupies on the chapter-7
 *     battlefield, is still alive.
 * Joining: stage the scene (chars 0..8 from the copies, plus char 0x2B at
 * (0xC, 7) facing FACING_UP, view window and cursor at (6, 2)), dialog
 * page 4, and recruit 凱麗 (CHAR_KELLY) into the party. Otherwise dialog
 * page 5 only, nobody joins. Either way the current chapter id then
 * advances by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. The tables are copied before the
 * branch, so the no-join path copies them too without using them.
 * ---------------------------------------------------------------- */
void fd2_chapter_07_end(void)
{
    /* One byte per runtime char 0..8; a struct so that each table is
     * copied as a block (MOVSD, MOVSD, MOVSB at 0x23300-0x23318). */
    struct ch07_scene_table { uint8 slot[9]; } pos_x, pos_y, facing;

    pos_x = *(const struct ch07_scene_table *)data_fd2_chapter_ch07_end_scene_char_pos_x_table;
    pos_y = *(const struct ch07_scene_table *)data_fd2_chapter_ch07_end_scene_char_pos_y_table;
    facing = *(const struct ch07_scene_table *)data_fd2_chapter_ch07_end_scene_char_facing_table;
    fd2_save_runtime_char_to_template();

    /* 0x2B: runtime char slot of 凱麗 on the chapter-7 battlefield, fixed by
     * the chapter's unit placement data. */
    if (data_fd2_chapter_event_state_ptr[0x11] == 1 &&
        fd2_check_char_is_dead(0x2b) == 0) {
        /* The range start 0 is pushed from EAX (0x23348), which still holds
         * the zero result of fd2_check_char_is_dead. */
        fd2_setup_chars_and_camera_for_intro(
            (uint32)pos_x.slot, (uint32)pos_y.slot,
            (uint32)facing.slot, 0, 8, 0x2b, 0xc, 7, FACING_UP, 6, 2);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_KELLY);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }

    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_08_end @ 0x234BB
 *
 * Closing scene of chapter 8 (CH08, 王城前的戰鬥). No parameters and no
 * return value; reached only through entry CH08 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: copy the chapter's two end-scene tables (X and Y of runtime chars
 * 0..9) onto the stack and stage the scene with
 * fd2_setup_chars_and_camera_for_intro: chars 0..9 from the copies, all
 * facing FACING_UP (there is no facing table: a value below FACING_COUNT
 * is taken as one facing for every char), char 0x1C at tile (0xE, 0x10)
 * facing FACING_DOWN, view window and cursor at (8, 0xE). Then:
 *   dialog page 3, cursor overlay off, cutscene 0x21;
 *   dialog page 4, cursor overlay off, cutscene 0x22 with the step-by-step
 *   darkening switched on (data_fd2_chapter_cutscene_fade_level starts
 *   at 1 and is cleared afterwards);
 *   black out the palette and clear the screen;
 *   洛娜 (CHAR_LORNA) joins, write the battlefield units back into the
 *   party roster, advance the current chapter by one.
 * Original bug: the cutscenes move fixed unit numbers. When 哈諾 is not in the
 * party, 希莉亞 and 鐵諾 move up one place, and the later members too when 鐵諾
 * is also missing (0x10AE1-0x10AF4), so the wrong unit walks.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 *
 * In the original the function ends at 0x235B7: it pushes CHAR_LORNA and
 * jumps to 0x2327D in fd2_chapter_05_end, which makes the join call, saves
 * the roster, increments the chapter id and returns (tails merged by the
 * compiler; both functions have the same frame; the source writes the
 * tail here).
 * ---------------------------------------------------------------- */
void fd2_chapter_08_end(void)
{
    /* Each table is copied as one 10-byte block (MOVSD, MOVSD, MOVSW at
     * 0x234D3, 0x234DE), so the copies are struct assignments into byte
     * arrays; X is at ESP+0xC (0x234CA) and Y at ESP (0x234D7). */
    struct scene_column { uint8 slot[10]; };
    uint8 pos_x[10];
    uint8 pos_y[10];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch08_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch08_end_scene_char_pos_y_table;

    /* 0x1C: the runtime char slot added to the scene, fixed by the
     * chapter's unit placement data. */
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, FACING_UP,
                                         0, 9, 0x1c, 0xe, 0x10, FACING_DOWN, 8, 0xe);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x21);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    /* nonzero: each walk phase of the cutscene raises it by one and
     * subtracts it from the palette, darkening the screen step by step */
    data_fd2_chapter_cutscene_fade_level = 1;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x22);
    data_fd2_chapter_cutscene_fade_level = 0;

    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);

    fd2_init_runtime_char_from_base_growth(CHAR_LORNA);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_09_end @ 0x235BC
 *
 * Closing scene of chapter 9 (CH09, 騎士的抉擇). No parameters and no
 * return value; reached only through entry CH09 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - clear every flag of runtime char 0xB, CHARFLAG_DEAD included, so it
 *     is drawn again whatever happened to it in the battle; in chapter 9
 *     that slot is 萊汀, an allied unit (TEAM_NPC) since
 *     fd2_chapter_event_handler_1e__ch9_laiten_defeat turned him, still an
 *     enemy with 0 HP when he died of poison; this is a status reset, not a
 *     recruitment;
 *   - pan the view window to (6, 1);
 *   - bring in spawn group 4 of the chapter's spawn records;
 *   - play cutscene event 0x24;
 *   - dialog page 4 of the chapter's own text (drawn straight to the
 *     screen, portrait blinking on);
 *   - write the battlefield units back into the party roster;
 *   - advance the current chapter by one.
 * Original bug: cutscene event 0x24 moves unit 0x2F, which is the reporting
 * soldier only after both reinforcements that follow 萊汀's defeat have
 * entered; otherwise he does not walk in.
 *
 * The original ends with `JMP 0x231C6` (0x235F4) into the body of
 * fd2_chapter_04_end, which shows the same dialog page 4 and finishes the
 * last three steps (tails merged by the compiler); the source writes that
 * tail out here.
 * ---------------------------------------------------------------- */
void fd2_chapter_09_end(void)
{
    /* slot 0xB: 萊汀, placed by the chapter's spawn records */
    data_fd2_battle_runtime_char_array_ptr[0xb].flags = 0;
    fd2_pan_cursor_and_window(6, 1);
    fd2_place_spawn_group_and_dump_tmp(4);
    fd2_cutscene_event_trigger(0x24);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_10_end @ 0x235F9  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot @ 0x51E0D)
 *
 * Chapter 10 (CH10, 洞窟中的激戰) end handler. No parameters and no return value.
 *
 * Steps:
 *   - Copy the chapter's two 11-byte end-scene tables (X and Y of
 *     battlefield slots 0..0xA, @ 0x52113 / 0x5211E) onto the stack.
 *   - Fade the palette to black and clear every unit's acted flag.
 *   - Place slots 0..0xA at the tiles from the tables, each facing up
 *     (FACING_UP).
 *   - Slot 0x32 (卡納恩三世, CANAAN_III) to tile (0xF, 0x23) and slot 0x33
 *     (索菲亞, SOPHIA) to tile (0xE, 0x23), both with their paralysis
 *     turns cleared (fd2_chapter_10_init starts them at 100); slot 0x34 to
 *     tile (0x10, 0x23) with all its flags cleared; slot 5 with all its
 *     flags cleared.
 *   - Turn the cursor overlay off, put the view window origin and the
 *     cursor at tile (9, 0x22) (cursor on the window's top-left cell),
 *     composite one battle frame without the palette cycle, fade the
 *     palette back in and wait 200 ms.
 *   - Dialog page 4 of the chapter's own text (drawn straight to the
 *     screen, portrait blinking on), cursor overlay off again, cutscene
 *     0x25, dialog page 5.
 *   - Write the battlefield units back into the party roster, then 索菲亞
 *     (CHAR_SOPHIA) and 萊汀 (CHAR_LAITEN) join; advance the current
 *     chapter by one.
 * Original bug: 萊汀 is a player unit of this battle, but he joins only after
 * the units have been written back (0x2376A, 0x2377B), so the levels, EXP and
 * items he gained in it are lost.
 *
 * Paired init handler: fd2_chapter_10_init @ 0x3332B.
 * Post-action handler: fd2_chapter_10_post_action @ 0x20707 (extra defeat
 *   when slot 0x32 or slot 0x33 is dead).
 * Walkthrough: chapters/chapter_10.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_10_end(void)
{
    /* Each table is copied as one 11-byte block (MOVSD, MOVSD, MOVSW, MOVSB
     * at 0x23610 and 0x2361E), so the copies are struct assignments into
     * byte arrays. pos_y is declared first so that pos_x lands at [ESP]
     * and pos_y at [ESP+0xC], as in the original (0x23609, 0x23615). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table)]; };
    uint8 pos_y[sizeof(data_fd2_chapter_ch10_end_scene_char_pos_y_table)];
    uint8 pos_x[sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table)];
    runtime_char *unit;
    int i;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch10_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch10_end_scene_char_pos_y_table;

    fd2_play_palette_fade_to_black();
    fd2_clear_all_chars_acted_flag();

    for (i = 0; i < (int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table); i++) {
        unit = data_fd2_battle_runtime_char_array_ptr + i;
        unit->pos_x = pos_x[i];
        unit->pos_y = pos_y[i];
        unit->facing = FACING_UP;
    }

    /* Each slot's address is computed once and its fields written through
     * it (0x23659-0x2366A, 0x2366E-0x2367F, 0x23683-0x23694, 0x23698-0x236A2). */
    unit = data_fd2_battle_runtime_char_array_ptr + 0x32;
    unit->pos_x = 0xf;
    unit->pos_y = 0x23;
    unit->status_turns[STATUS_PARALYSIS] = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + 0x33;
    unit->pos_x = 0xe;
    unit->pos_y = 0x23;
    unit->status_turns[STATUS_PARALYSIS] = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + 0x34;
    unit->pos_x = 0x10;
    unit->pos_y = 0x23;
    unit->flags = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + 5;
    unit->flags = 0;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_battle_view_window_origin_x = 9;
    data_fd2_battle_view_window_origin_y = 0x22;
    data_fd2_battle_cursor_world_x = 9;
    data_fd2_battle_cursor_world_y = 0x22;
    data_fd2_battle_cursor_screen_x = 0;
    data_fd2_battle_cursor_screen_y = 0;

    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
    delay(200);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x25);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_SOPHIA);
    fd2_init_runtime_char_from_base_growth(CHAR_LAITEN);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_11_end @ 0x23790  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot @ 0x51E11)
 *
 * Chapter 11 (CH11, 幻之森林) end handler. Shows the chapter-end dialog page 3,
 * persists the party's runtime-character state back to the template store,
 * recruits char #14 (珊) via fd2_init_runtime_char_from_base_growth, then
 * advances the current-chapter id by 1.
 *
 * Shared tails in the binary (written out in full here; the source does not
 * express the jump-into-middle sharing):
 *   - The function has no RET of its own. It ends with `JMP 0x231F2`
 *     (0x237D0) into the body of fd2_chapter_04_end, whose last two
 *     instructions (0x231F2 `INC [data_fd2_chapter_current_chapter_id]`,
 *     0x231F8 `RET`) finish it. fd2_chapter_19_end (0x23E6F) jumps there too.
 *   - Its own tail from 0x237C8 (`CALL fd2_init_runtime_char_from_base_growth;
 *     ADD ESP,4; JMP 0x231F2`) is in turn the shared tail of
 *     fd2_chapter_13_end (0x238D7), fd2_chapter_15_end (0x23A05) and
 *     fd2_chapter_25_end (0x24E7B); each of them pushes its own char id first
 *     and does not execute the `PUSH 0xE` at 0x237C6.
 *
 * Paired init handler: fd2_chapter_11_init @ 0x33367.
 * Post-action handler: fd2_check_battle_end_default_handler @ 0x205B4.
 * Walkthrough: chapters/chapter_11.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_11_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_SHAN);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_12_end @ 0x237D5
 *
 * Closing scene of chapter 12 (CH12, 北山道). No parameters and no return
 * value; reached only through entry CH12 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's three end-scene tables (X, Y and facing of
 *     battlefield slots 0..0xD) onto the stack and stage the scene with
 *     fd2_setup_chars_and_camera_for_intro: slots 0..0xD from the tables,
 *     slot 0xE at tile (0xA, 2) facing down, view window and cursor at
 *     (4, 0);
 *   - dialog page 3 of the chapter's own text, cutscene event 0x2D, then
 *     dialog page 4 (both pages drawn straight to the screen, portrait
 *     blinking on);
 *   - write the battlefield units back into the party roster;
 *   - 米亞斯多德 (CHAR_MIASTOD) joins;
 *   - advance the current chapter by one.
 *
 * The original has no epilogue of its own: it ends with `JMP 0x239B1`
 * (0x2389A) into the body of fd2_chapter_14_end, whose INC of the chapter
 * id, `ADD ESP,0x30`, POP EDI, POP ESI and RET finish it; both functions
 * save ESI and EDI and reserve the same 0x30-byte frame (tails merged by
 * the compiler). The source writes that tail out here.
 * ---------------------------------------------------------------- */
void fd2_chapter_12_end(void)
{
    /* Each table is copied as one 14-byte block (MOVSD x3, MOVSW at
     * 0x237ED, 0x237FB, 0x23807), so the copies are struct assignments
     * into byte arrays. */
    struct scene_column { uint8 slot[14]; };
    uint8 pos_x[14];
    uint8 pos_y[14];
    uint8 facing[14];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch12_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch12_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch12_end_scene_char_facing_table;

    /* slot 0xE: 米亞斯多德, the unit fd2_chapter_12_post_action requires
     * to stay alive */
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0xd, 0xe, 0xa, 2, FACING_DOWN, 4, 0);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x2d);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_MIASTOD);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_13_end @ 0x2389F  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot @ 0x51E19)
 *
 * Chapter 13 (哈斯米爾之戰) end handler. Shows page 9 of the chapter text,
 * saves the party's runtime chars back to the template store, recruits
 * CHAR_HAWAT (哈瓦特) and advances the current chapter id by 1. 哈瓦特 joins
 * whether or not he appeared on the battlefield.
 *
 * The original body ends with PUSH 3 / JMP 0x237C8: it borrows the tail of
 * fd2_chapter_11_end (CALL fd2_init_runtime_char_from_base_growth;
 * ADD ESP,4; JMP 0x231F2), which in turn ends in the INC [0x53C03] / RET of
 * fd2_chapter_04_end. The plain calls below do the same work in the same
 * order.
 *
 * Paired init handler: fd2_chapter_13_init @ 0x3346B.
 * Post-action handler: fd2_chapter_13_post_action @ 0x20765 (extra defeat
 *   when all 12 allied elves in slots 0xF..0x1A are dead, or when the turn
 *   counter is above 5 and slot 0x3B (哈瓦特) is dead).
 * Walkthrough: chapters/chapter_13.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_13_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_HAWAT);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_14_end @ 0x238DC
 *
 * Closing scene of chapter 14 (CH14, 平原的會戰). No parameters and no
 * return value; reached only through entry CH14 of
 * data_fd2_chapter_end_handler_table. No char joins here.
 *
 * Steps:
 *   - copy the three 16-byte end-scene tables (X, Y and facing per char
 *     slot) into the frame;
 *   - the characters of spawn group 1 (spawn records whose spawn_group
 *     byte is 1, see fd2_place_spawn_group_and_dump_tmp) enter the
 *     battlefield;
 *   - place chars 0..0xF from the copied tables with no extra char, and
 *     move the view window and the world cursor to (0xC, 0xA)
 *     (fd2_setup_chars_and_camera_for_intro);
 *   - dialog page 2, switch the cursor overlay off, play cutscene event
 *     0x2F, then dialog page 3;
 *   - write the battlefield units back into the party roster and advance
 *     the current chapter by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 *
 * The original's last instructions are entered by other chapter-end
 * handlers: fd2_chapter_22_end jumps to 0x239AC (save the roster, advance
 * the chapter) and fd2_chapter_12_end to 0x239B1 (INC chapter id;
 * ADD ESP,0x30; POP EDI; POP ESI; RET), both with the same 0x30-byte frame
 * and saved ESI/EDI. Those functions are written out in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_14_end(void)
{
    /* Each table is copied as one 16-byte block (MOV ECX,4 / REP MOVSD at
     * 0x238EB-0x23917), so the copies are struct assignments into byte
     * arrays; an element loop compiles to a byte loop. X is at ESP+0x20,
     * Y at ESP+0x10 and facing at ESP; structure-typed locals would put X
     * and Y the other way round. */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch14_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch14_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch14_end_scene_char_pos_y_table)];
    uint8 facing[sizeof(data_fd2_chapter_ch14_end_scene_char_facing_table)];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch14_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch14_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch14_end_scene_char_facing_table;

    fd2_place_spawn_group_and_dump_tmp(1);
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0xf, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 0xc, 0xa);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x2f);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_15_end @ 0x239BD
 *
 * Closing scene of chapter 15 (CH15, 拉卡湖的激戰). No parameters and no
 * return value; reached only through entry CH15 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps: dialog page 0xC of the chapter's own text when 凱麗 (CHAR_KELLY)
 * is in the party, page 0xD when she is not (drawn straight to the
 * screen, portrait blinking on); write the battlefield units back into
 * the party roster; 塞可邦勒 (CHAR_SECOBANLE) joins; then advance the
 * current chapter by one.
 *
 * The page is picked arithmetically, as in the original: the party check
 * returns 1 or 0, XOR 1 flips it, and the page base 0xC is added
 * (0x239D1 XOR AL,1 / 0x239D3 ADD AL,0xC). The base 0xC is a page number
 * of this chapter's text; that it equals CHAR_KELLY is a coincidence.
 *
 * The original has no epilogue of its own: after PUSH 0xF it jumps
 * (0x23A05) into the tail of fd2_chapter_11_end at 0x237C8, which calls
 * fd2_init_runtime_char_from_base_growth and then jumps to the shared
 * `INC [0x53C03]; RET` at 0x231F2. Here the tail is written out in full.
 * ---------------------------------------------------------------- */
void fd2_chapter_15_end(void)
{
    uint8 page;

    page = (uint8)(((uint8)fd2_check_party_has_char_id(CHAR_KELLY) ^ 1) + 0xc);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, page, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_SECOBANLE);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_17_end @ 0x23B5F
 *
 * Closing scene of chapter 17 (CH17, 血與冰之刃). No parameters and no
 * return value; reached only through entry CH17 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's two end-scene tables (X and Y of runtime chars
 *     0..0xF) onto the stack and write the battlefield units back into the
 *     party roster;
 *   - 蜜蒂 (CHAR_MITTI) in the party: dialog page 5, cursor overlay off, pan
 *     the view window to (0x11, 0xE), bring in spawn group 3 of the
 *     chapter's spawn records, cutscene event 0x34;
 *   - 蜜蒂 not in the party: stage the scene with
 *     fd2_setup_chars_and_camera_for_intro: chars 0..0xF from the copies,
 *     all facing FACING_DOWN (there is no facing table: a value below
 *     FACING_COUNT is taken as one facing for every char), char 0x34 at
 *     tile (0x17, 0x17) facing FACING_UP, view window and cursor at
 *     (0x11, 0x11); then dialog page 7, cursor overlay off, cutscene event
 *     0x32, pan the view window to (0x11, 0xE), bring in spawn group 3,
 *     cutscene event 0x33;
 *   - both paths: dialog page 6, cutscene event 0x35, dialog page 8, then
 *     凱拉斯 (CHAR_KAILAS) joins and the current chapter advances by one.
 * Original bug: cutscene events 0x34 and 0x33 move units 0x3C and 0x3D, which
 * is 凱拉斯 only after the 8 soldiers of turn 4 have entered; he does not walk
 * in if the battle ends before that.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. The tables are copied on both paths
 * but only the 蜜蒂-not-in-party path reads the copies.
 *
 * In the original the two paths push their own cutscene event number and
 * share one CALL fd2_cutscene_event_trigger at 0x23C5F (the in-party path
 * jumps there from 0x23BE8; tails merged by the compiler); the source
 * writes the call in each path. The facing and range-start arguments of
 * the setup call are pushed from EAX (0x23BF8, 0x23BF9), which holds the 0
 * just tested by the 0x23B9D JZ.
 * ---------------------------------------------------------------- */
void fd2_chapter_17_end(void)
{
    /* Each table is copied as one 16-byte block (MOV ECX,4 / REP MOVSD at
     * 0x23B7C, 0x23B8A), so the copies are struct assignments into byte
     * arrays; X is at ESP+0x10 (0x23B73) and Y at ESP (0x23B83). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch17_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch17_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch17_end_scene_char_pos_y_table)];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch17_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch17_end_scene_char_pos_y_table;

    fd2_save_runtime_char_to_template();

    /* the 蜜蒂-in-party path falls through, as in the original (0x23B9D JZ) */
    if (fd2_check_party_has_char_id(CHAR_MITTI) != 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_and_window(0x11, 0xe);
        fd2_place_spawn_group_and_dump_tmp(3);
        fd2_cutscene_event_trigger(0x34);
    }
    else {
        /* 0x34: the runtime char slot added to the scene, the same slot
         * fd2_chapter_17_post_action checks for death (0x2088F) */
        fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, FACING_DOWN,
                                             0, 0xf, 0x34, 0x17, 0x17, FACING_UP, 0x11, 0x11);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                                 DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x32);
        fd2_pan_cursor_and_window(0x11, 0xe);
        fd2_place_spawn_group_and_dump_tmp(3);
        fd2_cutscene_event_trigger(0x33);
    }

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x35);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_KAILAS);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_18_end @ 0x23CD5
 *
 * Closing scene of chapter 18 (CH18, 遙遠的彼岸). No parameters and no
 * return value; reached only through entry CH18 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's three end-scene tables (X, Y and facing of
 *     runtime chars 0..0x10) onto the stack;
 *   - write the battlefield units back into the party roster (before the
 *     scene, not at the end as in most chapter-end handlers);
 *   - stage the scene with fd2_setup_chars_and_camera_for_intro: chars
 *     0..0x10 from the copies, runtime char 0x11 at tile (0x19, 8)
 *     facing FACING_LEFT, view window and cursor at (0x12, 4);
 *   - dialog page 7, cursor overlay off, cutscene event 0x38;
 *     dialog page 8, cursor overlay off, cutscene event 0x39;
 *     dialog page 9, cursor overlay off, cutscene event 0x3A;
 *     dialog page 10;
 *   - 約拿 (CHAR_JONAH) and then 蘭斯洛特 (CHAR_LANCELOT) join;
 *   - advance the current chapter by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. The roster is not written back again
 * after the two joins.
 * ---------------------------------------------------------------- */
void fd2_chapter_18_end(void)
{
    /* Each table is copied as one 17-byte block (MOV ECX,4 / REP MOVSD /
     * MOVSB at 0x23CE4, 0x23CF5, 0x23D06), so the copies are struct
     * assignments into byte arrays; X is at ESP+0x28 (0x23CE9), Y at
     * ESP+0x14 (0x23CFA) and facing at ESP (0x23D0B). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch18_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch18_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch18_end_scene_char_pos_y_table)];
    uint8 facing[sizeof(data_fd2_chapter_ch18_end_scene_char_facing_table)];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch18_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch18_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch18_end_scene_char_facing_table;

    fd2_save_runtime_char_to_template();

    /* 0x11: the runtime char slot added to the scene, fixed by the
     * chapter's unit placement data (fd2_chapter_18_post_action checks the
     * same slot). */
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0x10, 0x11, 0x19, 8, FACING_LEFT, 0x12, 4);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x38);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x39);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x3a);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_JONAH);
    fd2_init_runtime_char_from_base_growth(CHAR_LANCELOT);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_16_end @ 0x23A0A
 *
 * Closing scene of chapter 16 (CH16, 冰原之戰). No parameters and no
 * return value; reached only through entry CH16 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the two scene tables (per-char X and Y of runtime chars
 *     0..0xF) onto the stack and stage the scene: chars 0..0xF from the
 *     copies, all facing FACING_DOWN (a facing value below FACING_COUNT
 *     instead of a table); runtime char 0x41, the slot 蜜蒂 fights in on
 *     this battlefield, at (0x1C, 0x1E) facing FACING_UP; view window and
 *     cursor at (0x16, 0x19);
 *   - count the dead among runtime chars 0x42..0x49, the eight
 *     subordinates of this battlefield (the count does not stop early);
 *   - write the battlefield units back into the party roster;
 *   - 蜜蒂 (CHAR_MITTI) joins only if all three hold:
 *       data_fd2_battle_turn_counter <= CH16_MITTI_RECRUIT_MAX_TURN,
 *       dead subordinates <= CH16_MITTI_RECRUIT_MAX_DEAD,
 *       hp_max of runtime char 0 >= CH16_MITTI_RECRUIT_MIN_HP_MAX;
 *     joining: dialog page 4, then she joins;
 *     otherwise: dialog page 2, cursor overlay off, cutscene event 0x31,
 *     dialog page 3; nobody joins;
 *   - advance the current chapter by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. The conditions are tested in the
 * order above and the first one that fails skips the rest.
 * ---------------------------------------------------------------- */
void fd2_chapter_16_end(void)
{
    /* Each table is copied as one 16-byte block (MOV ECX,4 / REP MOVSD at
     * 0x23A1F and 0x23A2F). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch16_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch16_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch16_end_scene_char_pos_y_table)];
    uint8 dead_count;
    uint8 too_many_dead;
    int   i;

    too_many_dead = 0;
    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch16_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch16_end_scene_char_pos_y_table;

    dead_count = 0;
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, FACING_DOWN,
                                         0, 0xf, 0x41, 0x1c, 0x1e, FACING_UP, 0x16, 0x19);

    for (i = 0; i < 8; i = i + 1) {
        if (fd2_check_char_is_dead(i + 0x42) != 0) {
            dead_count = dead_count + 1;
        }
    }
    /* (int): signed compare as in the original (0x23A8E JLE) */
    if (dead_count > (int)CH16_MITTI_RECRUIT_MAX_DEAD) {
        too_many_dead = 1;
    }

    fd2_save_runtime_char_to_template();

    /* The no-join path comes first, as in the original (0x23ABB JGE jumps
     * to the join path at 0x23B21); (int) keeps both compares signed
     * (0x23AA1 JG, 0x23ABB JGE). */
    if (data_fd2_battle_turn_counter > (int)CH16_MITTI_RECRUIT_MAX_TURN || too_many_dead == 1 ||
        data_fd2_battle_runtime_char_array_ptr[0].hp_max < (int)CH16_MITTI_RECRUIT_MIN_HP_MAX) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x31);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_MITTI);
    }

    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_19_end @ 0x23E39  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot @ 0x51E31)
 *
 * Chapter 19 (CH19, 黑暗中的狙擊) end handler. Persists the party's
 * runtime-character state to the template store, shows the chapter-end
 * dialog page 3, then advances the current-chapter id by 1. Unlike most
 * sibling handlers the save runs before the dialog, as in the binary.
 *
 * Shared tail in the binary (written out in full here; the source does not
 * express the jump-into-middle sharing): the function has no RET of its own.
 * It ends with `JMP 0x231F2` (0x23E6F) into the body of fd2_chapter_04_end,
 * whose last two instructions (0x231F2 `INC [data_fd2_chapter_current_chapter_id]`,
 * 0x231F8 `RET`) finish it. fd2_chapter_11_end (0x237D0) jumps there too.
 *
 * This handler recruits no character: Banarosia (CHAR_BANAROSIA) enters the
 * battle through the chapter's turn-6 reinforcement event
 * (fd2_chapter_event_handler_2e__ch19_reinforcement).
 *
 * Paired init handler: fd2_chapter_19_20_21_init_shared @ 0x33674.
 * Post-action handler: fd2_chapter_19_post_action @ 0x20926 (extra defeat
 *   condition: Banarosia in battle slot 0x40 dead from turn 7 on).
 * Walkthrough: chapters/chapter_19.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_19_end(void)
{
    fd2_save_runtime_char_to_template();
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_cutscene_fade_level @ 0x53AFB
 *
 * Fade to black during a cutscene: how many brightness levels
 * fd2_cutscene_event_trigger darkens the whole palette by (the
 * brightness_subtract argument of fd2_set_vga_palette_range). 0 = no fade;
 * VGA_DAC_LEVEL_COUNT = black, the value then stays there.
 * fd2_chapter_01_init and fd2_chapter_08_end set it to 1 before the event that
 * is to fade and back to 0 after it. In between, each walk phase of the event
 * raises it by 1 and then applies it (0x138B8-0x138E7), so 2 is the first
 * level applied. */
uint32 data_fd2_chapter_cutscene_fade_level;


/* data_fd2_chapter_current_chapter_id @ 0x53C03
 *
 * The current chapter as an enum chapter_id value: counted from 0, one less
 * than the chapter number the player sees. CH01-CH30 index the per-chapter
 * tables (CHAPTER_COUNT entries); the values above CH30 only select extra maps
 * and their dialog text: the two prologue maps set by fd2_chapter_01_init, which
 * then sets CH01, and the ending map that fd2_chapter_30_end advances to.
 * A new game sets CH01, each chapter end handler moves on to the next chapter
 * (fd2_chapter_27_end only when the game does not end there), and loading a save
 * restores it from a byte. fd2_main_menu_dispatcher loads a slot before testing
 * it, so after an empty slot was picked the value is SAVE_SLOT_EMPTY until the
 * player picks another slot or starts a game from the title menu
 * (0x26067-0x260B2).
 * Signed: the range tests use signed jumps (0x2D144, 0x318DE). */
int32 data_fd2_chapter_current_chapter_id; /* enum chapter_id */

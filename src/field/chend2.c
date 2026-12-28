/*
 * chend2.c — chapter end handlers (group 2)
 *
 * fd2_chapter_20_end @ 0x23E74 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[19])
 * fd2_chapter_21_end @ 0x240FA (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[20])
 * fd2_chapter_22_end @ 0x244B6 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[21])
 * fd2_chapter_23_end @ 0x24754 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[22])
 * fd2_chapter_24_end @ 0x24C1E (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[23])
 * fd2_chapter_25_end @ 0x24DF2 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[24])
 * fd2_chapter_26_end @ 0x24E80 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[25])
 * fd2_chapter_27_end @ 0x250CC (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[26])
 * fd2_chapter_28_end @ 0x25464 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[27])
 * fd2_chapter_29_end @ 0x2548C (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[28])
 * fd2_chapter_30_end @ 0x25757 (0 direct callers; dispatched via
 *                               data_fd2_chapter_end_handler_table[29])
 */

#include <string.h>
#include "fd2.h"

/* data_fd2_chapter_ch20_end_scene1_char_pos_x_table @ 0x521F6
 *
 * Scene 1 of fd2_chapter_20_end: map tile X of battlefield slots 0..0xF (the
 * party), indexed by slot and written to runtime_char.pos_x. Y is in
 * data_fd2_chapter_ch20_end_scene1_char_pos_y_table. There is no facing table:
 * the function turns all of them FACING_LEFT (0x23EE7). */
const uint8 data_fd2_chapter_ch20_end_scene1_char_pos_x_table[16] = {
    0x21, 0x21, 0x21, 0x22, 0x22, 0x22, 0x23, 0x23,
    0x23, 0x23, 0x23, 0x24, 0x24, 0x24, 0x24, 0x24
};

/* data_fd2_chapter_ch20_end_scene1_char_pos_y_table @ 0x52206
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch20_end_scene1_char_pos_x_table. */
const uint8 data_fd2_chapter_ch20_end_scene1_char_pos_y_table[16] = {
    0x23, 0x24, 0x22, 0x22, 0x23, 0x24, 0x21, 0x22,
    0x23, 0x24, 0x25, 0x21, 0x22, 0x23, 0x24, 0x25
};

/* data_fd2_chapter_ch20_end_scene2_char_pos_x_table @ 0x52216
 *
 * Scene 2 of fd2_chapter_20_end: map tile X of battlefield slots 0x34..0x3C
 * (謝多 and the eight allied 精靈). Entry i belongs to slot 0x34 + i (0x23EF5)
 * and is written to runtime_char.pos_x. Y is in
 * data_fd2_chapter_ch20_end_scene2_char_pos_y_table; the function turns all of
 * them FACING_RIGHT (0x23F17). */
const uint8 data_fd2_chapter_ch20_end_scene2_char_pos_x_table[9] = {
    0x1E, 0x1C, 0x1C, 0x1C, 0x1C, 0x1C, 0x1D, 0x1D, 0x1D
};

/* data_fd2_chapter_ch20_end_scene2_char_pos_y_table @ 0x5221F
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch20_end_scene2_char_pos_x_table. */
const uint8 data_fd2_chapter_ch20_end_scene2_char_pos_y_table[9] = {
    0x23, 0x25, 0x24, 0x23, 0x22, 0x21, 0x24, 0x23, 0x22
};

/* ----------------------------------------------------------------
 * fd2_chapter_20_end @ 0x23E74
 *
 * Closing scene of chapter 20 (CH20, 死亡般的沈寂). No parameters and
 * no return value; reached only through entry CH20 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's four end-scene tables onto the stack, fade the
 *     palette to black and clear every unit's acted flag;
 *   - put battlefield slots 0..0xF (the party) on the scene-1 tiles facing
 *     left, and slots 0x34..0x3C (謝多 and the eight 精靈) on the scene-2
 *     tiles facing right;
 *   - no cursor overlay, view window and cursor at (0x1A, 0x1F), redraw
 *     the battlefield, fade in and hold 200 ms;
 *   - dialog page 0xB, cutscene event 0x3B, dialog page 0xC (all dialog
 *     pages of the chapter's own text, drawn straight to the screen,
 *     portrait blinking on);
 *   - 謝多 (CHAR_SHEDO) joins, then the battlefield units are written back
 *     into the party roster;
 *   - when data_fd2_battle_turn_counter is at most
 *     CH20_DAKSE_RECRUIT_MAX_TURN (signed compare): load spawn group 1 of
 *     the chapter, cutscene event 0x3C, page 0xE, event 0x3D, page 0xF,
 *     event 0x3E, page 0x10, then 達克塞 (CHAR_DAKSE) joins;
 *   - dialog page 0xD on both paths, then advance the current chapter by
 *     one.
 *
 * The cursor overlay is cleared (CURSOR_OVERLAY_NONE) after pages 0xB,
 * 0xC, 0xE and 0xF, before the cutscene event or recruit that follows.
 * ---------------------------------------------------------------- */
void fd2_chapter_20_end(void)
{
    /* Each table is copied as one block (16 bytes: REP MOVSD with ECX=4 at
     * 0x23E84 and 0x23E92; 9 bytes: MOVSD x2, MOVSB at 0x23EA2 and
     * 0x23EAE), so the copies are struct assignments into byte arrays. */
    struct scene1_column { uint8 slot[16]; };
    struct scene2_column { uint8 slot[9]; };
    uint8 scene1_x[16];
    uint8 scene1_y[16];
    uint8 scene2_x[9];
    uint8 scene2_y[9];
    runtime_char *pchar;
    int i;

    *(struct scene1_column *)scene1_x = *(const struct scene1_column *)data_fd2_chapter_ch20_end_scene1_char_pos_x_table;
    *(struct scene1_column *)scene1_y = *(const struct scene1_column *)data_fd2_chapter_ch20_end_scene1_char_pos_y_table;
    *(struct scene2_column *)scene2_x = *(const struct scene2_column *)data_fd2_chapter_ch20_end_scene2_char_pos_x_table;
    *(struct scene2_column *)scene2_y = *(const struct scene2_column *)data_fd2_chapter_ch20_end_scene2_char_pos_y_table;

    fd2_play_palette_fade_to_black();
    fd2_clear_all_chars_acted_flag();

    for (i = 0; i < (int)sizeof(data_fd2_chapter_ch20_end_scene1_char_pos_x_table); i++) {
        pchar = &data_fd2_battle_runtime_char_array_ptr[i];
        pchar->pos_x = scene1_x[i];
        pchar->pos_y = scene1_y[i];
        pchar->facing = FACING_LEFT;
    }
    /* slot 0x34 is 謝多, 0x35..0x3C the eight 精靈 that
     * fd2_chapter_20_post_action requires to keep one alive; the slot is
     * computed as one index (LEA EBX,[EAX+0x34] at 0x23EF5) */
    for (i = 0; i < (int)sizeof(data_fd2_chapter_ch20_end_scene2_char_pos_x_table); i++) {
        pchar = &data_fd2_battle_runtime_char_array_ptr[i + 0x34];
        pchar->pos_x = scene2_x[i];
        pchar->pos_y = scene2_y[i];
        pchar->facing = FACING_RIGHT;
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_battle_view_window_origin_x = 0x1A;
    data_fd2_battle_view_window_origin_y = 0x1F;
    data_fd2_battle_cursor_world_x = 0x1A;
    data_fd2_battle_cursor_world_y = 0x1F;
    data_fd2_battle_cursor_screen_x = 0;
    data_fd2_battle_cursor_screen_y = 0;

    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
    delay(200);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x3B);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xC, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_init_runtime_char_from_base_growth(CHAR_SHEDO);
    fd2_save_runtime_char_to_template();

    /* CMP [turn counter],0xF / JG at 0x23FFE: the bound is the inclusive
     * maximum itself */
    if ((int32)data_fd2_battle_turn_counter <= (int)CH20_DAKSE_RECRUIT_MAX_TURN) {
        fd2_place_spawn_group_and_dump_tmp(1);
        fd2_cutscene_event_trigger(0x3C);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xE, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x3D);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xF, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x3E);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0x10, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_DAKSE);
    }

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xD, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch21_end_scene_char_pos_x_table @ 0x52228
 *
 * Closing scene of chapter 21: map tile X of battlefield slots 0..0x18, indexed by
 * slot. fd2_chapter_21_end passes this table, the Y table and the facing table
 * to fd2_setup_chars_and_camera_for_intro, which writes them to pos_x, pos_y
 * and facing of each runtime_char (0x23407..0x2341D).
 * Slots 0..0xF are the party, 0x10 is 希爾法, 0x11 is 羅蘭 and 0x12..0x18 are
 * allied 精靈. The last 精靈 (slot 0x19) also stands in the scene; its tile and
 * facing are arguments of the call. */
const uint8 data_fd2_chapter_ch21_end_scene_char_pos_x_table[25] = {
    0x15, 0x14, 0x16, 0x16, 0x13, 0x13, 0x13, 0x13,
    0x12, 0x14, 0x14, 0x14, 0x12, 0x15, 0x15, 0x15,
    0x15, 0x13, 0x12, 0x16, 0x11, 0x11, 0x11, 0x17,
    0x17
};

/* data_fd2_chapter_ch21_end_scene_char_pos_y_table @ 0x52241
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch21_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch21_end_scene_char_pos_y_table[25] = {
    0x0E, 0x0E, 0x0D, 0x0E, 0x0E, 0x0F, 0x10, 0x11,
    0x0E, 0x0F, 0x10, 0x11, 0x0D, 0x0F, 0x10, 0x11,
    0x0B, 0x0B, 0x0B, 0x0B, 0x0C, 0x0D, 0x0E, 0x0C,
    0x0D
};

/* data_fd2_chapter_ch21_end_scene_char_facing_table @ 0x5225A
 *
 * enum facing of the slots of
 * data_fd2_chapter_ch21_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch21_end_scene_char_facing_table[25] = {
    FACING_UP, FACING_UP, FACING_LEFT, FACING_LEFT, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_RIGHT, FACING_UP, FACING_UP, FACING_UP, FACING_RIGHT, FACING_UP, FACING_UP, FACING_UP,
    FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_LEFT,
    FACING_LEFT
};

/* ----------------------------------------------------------------
 * fd2_chapter_21_end @ 0x240FA
 *
 * Closing scene of chapter 21 (CH21, 亞述森林). No parameters and no
 * return value; reached only through entry CH21 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the three scene tables (per-char X, Y and facing of runtime
 *     chars 0..0x18) onto the stack and stage the scene: chars 0..0x18
 *     from the copies; runtime char 0x19 at (0x17, 0xE) facing
 *     FACING_LEFT; view window and cursor at (0xE, 0xA);
 *   - dialog page 5;
 *   - count the hits of the six collectibles ITEM_GOLD_BADGE..
 *     ITEM_FIRE_EYE (黃金徽章 and the five eyes) in runtime chars
 *     0..0xF: every (item, char) pair whose backpack holds the item adds
 *     one, so the count is the number of such pairs, not the number of
 *     different items held;
 *   - exactly six hits: for every (item, char) pair remove the first
 *     slot holding the item (a char holding the same item twice keeps
 *     one), give ITEM_SKY_KEY (天空之鑰) to the first player unit with
 *     room, dialog page 7, cursor overlay off, cutscene event 0x3F,
 *     dialog page 8, cursor overlay off, cutscene event 0x40, dialog
 *     page 9, the hidden stage unlock cinematic, dialog page 10;
 *     any other count: dialog page 6;
 *   - 希爾法 (CHAR_SYLPHA) and 羅蘭 (CHAR_ROLAND) join, the battlefield
 *     units are written back into the party roster and the current
 *     chapter advances by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 * ---------------------------------------------------------------- */
void fd2_chapter_21_end(void)
{
    /* Each table is copied as one 25-byte block (MOV ECX,6 / REP MOVSD /
     * MOVSB at 0x2410A, 0x2411B and 0x2412C). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch21_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch21_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch21_end_scene_char_pos_y_table)];
    uint8 facing[sizeof(data_fd2_chapter_ch21_end_scene_char_facing_table)];
    int   hits;
    int   item_slot;
    uint8 item_id;
    uint8 char_idx;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch21_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch21_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch21_end_scene_char_facing_table;

    hits = 0;
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0x18, 0x19, 0x17, 0xE, FACING_LEFT, 0xE, 0xA);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    /* char_idx is passed as (int): the value the loop test loaded is then
     * pushed as is (0x241AC-0x241BC, 0x241F8-0x24217); without the cast it
     * is loaded again for the call. */
    for (item_id = ITEM_GOLD_BADGE; item_id < (int)(ITEM_FIRE_EYE + 1); item_id++) {
        for (char_idx = 0; char_idx < 0x10; char_idx++) {
            if (fd2_find_inventory_slot_with_item((int)char_idx, item_id) != INVENTORY_SLOT_NOT_FOUND) {
                hits++;
            }
        }
    }

    if (hits == ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1) {
        for (item_id = ITEM_GOLD_BADGE; item_id < (int)(ITEM_FIRE_EYE + 1); item_id++) {
            for (char_idx = 0; char_idx < 0x10; char_idx++) {
                item_slot = fd2_find_inventory_slot_with_item((int)char_idx, item_id);
                if (item_slot != INVENTORY_SLOT_NOT_FOUND) {
                    fd2_remove_inventory_slot_at((int)char_idx, item_slot);
                }
            }
        }
        fd2_give_item_to_first_player_char(ITEM_SKY_KEY);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x3F);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x40);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_play_chapter_21_hidden_stage_unlock_cinematic();
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }

    fd2_init_runtime_char_from_base_growth(CHAR_SYLPHA);
    fd2_init_runtime_char_from_base_growth(CHAR_ROLAND);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch22_end_scene_char_pos_x_table @ 0x52273
 *
 * Closing scene of chapter 22: map tile X of battlefield slots 0..0xF, indexed by
 * slot. fd2_chapter_22_end passes this table, the Y table and the facing table
 * to fd2_setup_chars_and_camera_for_intro, which writes them to pos_x, pos_y
 * and facing of each runtime_char (0x23407..0x2341D).
 * These slots are the party. Slot 0x48, where 莎拉 is created on turn 5, also
 * stands in the scene, even when the chapter ended before she was created; its
 * tile and facing are arguments of the call. */
const uint8 data_fd2_chapter_ch22_end_scene_char_pos_x_table[16] = {
    0x16, 0x16, 0x15, 0x17, 0x14, 0x15, 0x16, 0x17,
    0x18, 0x14, 0x15, 0x16, 0x17, 0x18, 0x15, 0x17
};

/* data_fd2_chapter_ch22_end_scene_char_pos_y_table @ 0x52283
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch22_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch22_end_scene_char_pos_y_table[16] = {
    0x16, 0x14, 0x16, 0x16, 0x17, 0x17, 0x17, 0x17,
    0x17, 0x18, 0x18, 0x18, 0x18, 0x18, 0x19, 0x19
};

/* data_fd2_chapter_ch22_end_scene_char_facing_table @ 0x52293
 *
 * enum facing of the slots of
 * data_fd2_chapter_ch22_end_scene_char_pos_x_table. Everyone faces up
 * except slot 1, which holds 希爾法 in this battle (put there by
 * fd2_pin_required_char_to_party_slot1). */
const uint8 /* enum facing */ data_fd2_chapter_ch22_end_scene_char_facing_table[16] = {
    FACING_UP, FACING_DOWN, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP
};

/* ----------------------------------------------------------------
 * fd2_chapter_22_end @ 0x244B6
 *
 * Closing scene of chapter 22 (CH22, 遠古的呼喚). No parameters and no
 * return value; reached only through entry CH22 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's three end-scene tables (X, Y and facing of
 *     battlefield slots 0..0xF) onto the stack and stage the scene with
 *     fd2_setup_chars_and_camera_for_intro: slots 0..0xF from the copies,
 *     slot 0x48 at tile (0x16, 0x19) facing up, view window and cursor
 *     at (0x10, 0x12);
 *   - dialog page 4, cutscene event 0x41, dialog page 5;
 *   - pan the cursor and view window to (0x10, 0x10), cutscene event
 *     0x42, dialog page 6, pan the cursor and view window to (0x10, 0xE);
 *   - fd2_cast_screen_wide_spell_with_fade centred on the cursor's screen
 *     column and three rows below its screen row (first radius 10,
 *     growing by 8 per frame);
 *   - wait 500 ms, fill the whole screen with palette index
 *     CHAPTER_END_FLASH_COLOR, fade the palette to black, then clear the
 *     screen to index 0;
 *   - write the battlefield units back into the party roster;
 *   - advance the current chapter by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking. Nobody joins here; 莎拉 joins during
 * the battle (fd2_chapter_event_handler_32__ch22_sara_recruit).
 *
 * The original has no epilogue of its own: it ends with `JMP 0x239AC`
 * (0x24613) into the body of fd2_chapter_14_end, whose CALL of
 * fd2_save_runtime_char_to_template, INC of the chapter id,
 * `ADD ESP,0x30`, POP EDI, POP ESI and RET finish it; both functions save
 * ESI and EDI and reserve the same 0x30-byte frame (tails merged by the
 * compiler). The source writes that tail out here.
 * ---------------------------------------------------------------- */
void fd2_chapter_22_end(void)
{
    /* Each table is copied as one 16-byte block (MOV ECX,4 / REP MOVSD at
     * 0x244C5, 0x244D5 and 0x244E5), so the copies are struct assignments
     * into byte arrays. */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch22_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch22_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch22_end_scene_char_pos_y_table)];
    uint8 facing[sizeof(data_fd2_chapter_ch22_end_scene_char_facing_table)];

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch22_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch22_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch22_end_scene_char_facing_table;

    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0xf, 0x48, 0x16, 0x19, FACING_UP, 0x10, 0x12);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_cutscene_event_trigger(0x41);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 5, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(0x10, 0x10);
    fd2_cutscene_event_trigger(0x42);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(0x10, 0xE);

    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x,
                                         data_fd2_battle_cursor_screen_y + 3,
                                         10, 8);
    delay(500);
    memset((void *)SCREEN_BASE, CHAPTER_END_FLASH_COLOR, SCREEN_SIZE);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);

    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch23_end_scene_char_pos_x_table @ 0x522A3
 *
 * Closing scene of chapter 23: map tile X of battlefield slots 0..0x10, indexed by
 * slot. fd2_chapter_23_end passes this table, the Y table and the facing table
 * to fd2_setup_chars_and_camera_for_intro, which writes them to pos_x, pos_y
 * and facing of each runtime_char (0x23407..0x2341D).
 * Slots 0..0xF are the party, slot 0x10 is 卡里斯. 羅德曼 (slot 0x11) also
 * stands in the scene; his tile and facing are arguments of the call. */
const uint8 data_fd2_chapter_ch23_end_scene_char_pos_x_table[17] = {
    0x14, 0x14, 0x12, 0x13, 0x14, 0x15, 0x16, 0x12,
    0x16, 0x12, 0x13, 0x15, 0x16, 0x13, 0x14, 0x15,
    0x13
};

/* data_fd2_chapter_ch23_end_scene_char_pos_y_table @ 0x522B4
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch23_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch23_end_scene_char_pos_y_table[17] = {
    0x13, 0x11, 0x12, 0x12, 0x12, 0x12, 0x12, 0x11,
    0x11, 0x10, 0x10, 0x10, 0x10, 0x0F, 0x0F, 0x0F,
    0x15
};

/* data_fd2_chapter_ch23_end_scene_char_facing_table @ 0x522C5
 *
 * enum facing of the slots of
 * data_fd2_chapter_ch23_end_scene_char_pos_x_table. The party faces
 * down; 卡里斯 (slot 0x10) faces up. */
const uint8 /* enum facing */ data_fd2_chapter_ch23_end_scene_char_facing_table[17] = {
    FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN,
    FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_DOWN,
    FACING_UP
};

/* ----------------------------------------------------------------
 * fd2_chapter_23_end @ 0x24754
 *
 * Closing scene of chapter 23 (CH23, 向天空之旅). No parameters and no
 * return value; reached only through entry CH23 of
 * data_fd2_chapter_end_handler_table. It also opens the chapter's second
 * battlefield (the CH24 map), so the chapter number has already moved on
 * when its last dialog pages are shown.
 *
 * Steps:
 *   - copy the three scene tables (per-slot X, Y and facing of runtime
 *     chars 0..0x10) onto the stack and stage the scene: chars 0..0x10
 *     from the copies; runtime char 0x11, the slot 羅德曼 fights in on
 *     this battlefield, at (0x15, 0x15) facing FACING_UP; view window and
 *     cursor at (0xE, 0xE);
 *   - 卡里斯: if some party member holds the 天空之鑰 (ITEM_SKY_KEY),
 *     dialog page 8 and 卡里斯 (CHAR_KARIS) joins; otherwise dialog
 *     page 9, cursor overlay off and cutscene event 0x47;
 *   - 羅德曼:
 *       蜜蒂 (CHAR_MITTI) in the party roster: dialog page 0xA, cursor
 *       overlay off, cutscene event 0x48, runtime char 0x11 marked dead,
 *       dialog page 0xB;
 *       otherwise, data_fd2_battle_turn_counter at or above
 *       CH23_RODMAN_RECRUIT_TURN_LIMIT: dialog page 0xC, cursor overlay
 *       off, cutscene event 0x48, runtime char 0x11 marked dead;
 *       otherwise: dialog page 0xD and 羅德曼 (CHAR_RODMAN) joins;
 *   - write the battlefield units back into the party roster and advance
 *     the current chapter by one (the original increments it between
 *     pushing the arguments of the next dialog call and the call);
 *   - take-off of the flying rock: dialog pages 0xE, 0xF and 0x10, each
 *     followed by a 400 ms wait and a rising pre-cast effect centred on
 *     runtime char 1 (希爾法); the first two effects (radius 0xF, step
 *     10) are each followed by a 30-frame screen shake, the third uses
 *     radius 0x1E, step 0x10;
 *   - brighten the whole palette towards white: brightness 0, 2, ..
 *     VGA_DAC_LEVEL_COUNT - 2, waiting 4 ms after each step;
 *   - load the second battlefield: the CH24 tile map from FDFIELD.DAT and
 *     the tile sheet and tile attributes of tile set 0x17 (the one CH24
 *     uses) from FDSHAP.DAT, each replacing the buffer it is given; clear
 *     the transient state of the new map and load the chapter's
 *     background layers;
 *   - pan the cursor and view window to (0xE, 0x1D), restore the palette
 *     (brightness 0), cutscene event 0x49, pan to (0xE, 0xE), cutscene
 *     event 0x49 twice more, dialog page 0x11.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 * ---------------------------------------------------------------- */
void fd2_chapter_23_end(void)
{
    /* Each table is copied as one 17-byte block (MOV ECX,4 / REP MOVSD /
     * MOVSB at 0x24764, 0x24775 and 0x24786). */
    struct scene_column { uint8 slot[sizeof(data_fd2_chapter_ch23_end_scene_char_pos_x_table)]; };
    uint8 pos_x[sizeof(data_fd2_chapter_ch23_end_scene_char_pos_x_table)];
    uint8 pos_y[sizeof(data_fd2_chapter_ch23_end_scene_char_pos_y_table)];
    uint8 facing[sizeof(data_fd2_chapter_ch23_end_scene_char_facing_table)];
    int brightness;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch23_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch23_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch23_end_scene_char_facing_table;

    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0x10, 0x11, 0x15, 0x15, FACING_UP, 0xE, 0xE);

    /* The joining path comes first, as in the original (0x247C9 JZ jumps
     * to the other path at 0x247FB). */
    if (fd2_any_char_has_item(ITEM_SKY_KEY) != PARTY_LACKS_ITEM) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_KARIS);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x47);
    }

    if (fd2_find_template_char_by_id(CHAR_MITTI) != 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xA, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x48);
        fd2_mark_char_as_dead(0x11);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
    /* The no-join path comes first, as in the original (0x248BC JL jumps
     * to the joining path at 0x24902); signed compare. */
    else if (data_fd2_battle_turn_counter >= (int)CH23_RODMAN_RECRUIT_TURN_LIMIT) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xC, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x48);
        fd2_mark_char_as_dead(0x11);
    }
    else {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xD, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_init_runtime_char_from_base_growth(CHAR_RODMAN);
    }

    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xE, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    delay(400);
    fd2_play_rising_pre_cast_effect(1, 0xF, 10);
    fd2_animate_screen_shake(0x1E);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xF, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    delay(400);
    fd2_play_rising_pre_cast_effect(1, 0xF, 10);
    fd2_animate_screen_shake(0x1E);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0x10, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    delay(400);
    fd2_play_rising_pre_cast_effect(1, 0x1E, 0x10);

    /* signed compare as in the original (0x24A3C JL) */
    for (brightness = 0; brightness < (int)VGA_DAC_LEVEL_COUNT; brightness += 2) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, brightness);
        delay(4);
    }

    /* 0x17 is the tile set of CH24 (its chapter_battle_setup.tile_set_id) */
    data_fd2_battle_tile_map_ptr = (battle_tile_map *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_battle_tile_map_ptr, CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP);
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr, 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET);
    data_fd2_tile_attribute_table_ptr = (tile_attribute *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_tile_attribute_table_ptr, 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    fd2_load_chapter_background_layers();

    fd2_pan_cursor_and_window(0xE, 0x1D);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    fd2_cutscene_event_trigger(0x49);
    fd2_pan_cursor_and_window(0xE, 0xE);
    fd2_cutscene_event_trigger(0x49);
    fd2_cutscene_event_trigger(0x49);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0x11, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
}

/* ----------------------------------------------------------------
 * fd2_chapter_24_end @ 0x24C1E
 *
 * Closing scene of chapter 24 (CH24, 在天空的彼方): the flying rock falls
 * out of the sky. No parameters and no return value; reached only through
 * entry CH24 of data_fd2_chapter_end_handler_table. Nobody joins.
 *
 * The battlefield of CH24 is drawn over a forest seen from above that
 * scrolls down once per BIOS tick (fd2_composite_battle_tile_map). The
 * fall is shown by raising the number of rows per scroll step by step;
 * fd2_scroll_map_bg_down_by_rows only stores the number here, and the
 * redraw of each frame does the scrolling.
 *
 * Steps:
 *   - dialog page 2, cursor overlay off;
 *   - rows per scroll 2..9: 30 frames of one BIOS tick each, with the
 *     palette cycle animation held still;
 *   - dialog page 3, cursor overlay off;
 *   - rows per scroll 10..14: 12 frames of one BIOS tick each, with the
 *     palette cycle animation running. Every frame darkens the whole
 *     palette by one more level, 0..59 over the 60 frames, so color
 *     components above 59 are not yet black at the end;
 *   - clear the screen to 0, write the battlefield units back into the
 *     party roster and advance the current chapter by one.
 *
 * Dialog pages are pages of the chapter's own text, drawn straight to the
 * screen with the portrait blinking.
 * ---------------------------------------------------------------- */
void fd2_chapter_24_end(void)
{
    uint32 brightness_subtract;
    int scroll_rows;
    int frame;

    brightness_subtract = 0;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;

    for (scroll_rows = 2; scroll_rows < 10; scroll_rows++) {
        fd2_scroll_map_bg_down_by_rows(scroll_rows);
        for (frame = 0; frame < 30; frame++) {
            fd2_composite_battle_frame(1);
            fd2_wait_n_bios_ticks(1);
        }
    }

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 3, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;

    /* the row count goes on from 10, where the first loop stopped */
    for (; scroll_rows < 15; scroll_rows++) {
        fd2_scroll_map_bg_down_by_rows(scroll_rows);
        for (frame = 0; frame < 12; frame++) {
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, brightness_subtract);
            fd2_composite_battle_frame(0);
            fd2_wait_n_bios_ticks(1);
            brightness_subtract++;
        }
    }

    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_25_end @ 0x24DF2  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot [24] @ 0x51E49)
 *
 * Chapter 25 (CH25, 火焰的審判) end handler. Straight-line steps:
 * dialog page 6, pan the view window to tile (4, 0x10), place the units of
 * spawn group 2 on the battle map (fd2_place_spawn_group_and_dump_tmp),
 * run cutscene event 0x4B, dialog page 7, add 聖寇拉斯 (CHAR_SAINT_KOLAS)
 * to the roster, persist the runtime-character state back to the template
 * store, add 亞齊梅吉 (CHAR_AZIMEGI) to the roster, then advance the
 * current-chapter id by 1. 亞齊梅吉 is added after the template save
 * (0x24E74, 0x24E79).
 * Original bug: cutscene event 0x4B moves unit 0x46, which is 亞齊梅吉 only
 * after the 8 allied 龍人 of turn 6 have entered; he does not walk in
 * if the battle ends before that.
 *
 * Shared tail in the binary (written out in full here; the source does not
 * express the jump-into-middle sharing): the function has no RET of its own.
 * After `PUSH 0x1D` it ends with `JMP 0x237C8` (0x24E7B) into the body of
 * fd2_chapter_11_end, whose tail calls fd2_init_runtime_char_from_base_growth,
 * clears the argument and jumps on to 0x231F2 in fd2_chapter_04_end
 * (`INC [data_fd2_chapter_current_chapter_id]`, `RET`).
 *
 * Paired init handler: fd2_chapter_25_init @ 0x3396A.
 * Post-action handler: fd2_chapter_25_post_action @ 0x20B14.
 * Walkthrough: chapters/chapter_25.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_25_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 6, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(4, 0x10);
    fd2_place_spawn_group_and_dump_tmp(2);
    fd2_cutscene_event_trigger(0x4B);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_init_runtime_char_from_base_growth(CHAR_SAINT_KOLAS);
    fd2_save_runtime_char_to_template();
    fd2_init_runtime_char_from_base_growth(CHAR_AZIMEGI);
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch26_end_scene_char_pos_x_table @ 0x522D6
 *
 * Closing scene of chapter 26: map tile X of battlefield slots 0..0xF, indexed by
 * slot. fd2_chapter_26_end passes this table, the Y table and the facing table
 * to fd2_setup_chars_and_camera_for_intro, which writes them to pos_x, pos_y
 * and facing of each runtime_char (0x23407..0x2341D). */
const uint8 data_fd2_chapter_ch26_end_scene_char_pos_x_table[16] = {
    0x0E, 0x0F, 0x0F, 0x0E, 0x10, 0x0E, 0x0F, 0x10,
    0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x0E, 0x0F, 0x10
};

/* data_fd2_chapter_ch26_end_scene_char_pos_y_table @ 0x522E6
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch26_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch26_end_scene_char_pos_y_table[16] = {
    0x06, 0x09, 0x06, 0x09, 0x09, 0x0A, 0x0A, 0x0A,
    0x0B, 0x0B, 0x0B, 0x0B, 0x0B, 0x0C, 0x0C, 0x0C
};

/* data_fd2_chapter_ch26_end_scene_char_facing_table @ 0x522F6
 *
 * enum facing of the slots of
 * data_fd2_chapter_ch26_end_scene_char_pos_x_table. Everyone faces up
 * except slot 0 (索爾) and slot 2, which holds 悠妮 in this battle:
 * fd2_run_recruitment_or_branch_screen pins her to slot 1 and then 亞齊梅吉,
 * which moves her to slot 2 (0x31D28..0x31D34). */
const uint8 /* enum facing */ data_fd2_chapter_ch26_end_scene_char_facing_table[16] = {
    FACING_DOWN, FACING_UP, FACING_DOWN, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP
};

/* ----------------------------------------------------------------
 * fd2_chapter_26_end @ 0x24E80
 *
 * Closing scene of chapter 26 (CH26, 未知的迴廊). No parameters
 * and no return value; reached only through entry CH26 of
 * data_fd2_chapter_end_handler_table.
 *
 * Steps:
 *   - copy the chapter's three end-scene tables onto the stack;
 *   - move every unit in battlefield slots 0x10 up to
 *     data_fd2_battle_runtime_char_count (signed compare) whose form_id is
 *     CHAR_WARD (渥德) to tile (0x10, 6); the scan does not stop at the
 *     first match;
 *   - place slots 0..0xF from the scene tables with no extra unit, then
 *     put the view window and cursor at (9, 5);
 *   - dialog page 5 + byte 0xC of the chapter's event state bytes, cutscene
 *     event 0x4D, page 7, event 0x4E, page 8 + the same byte, event 0x4F,
 *     page 0xA, event 0x50, page 0xB (all dialog pages of the chapter's own
 *     text, drawn straight to the screen, portrait blinking on);
 *   - write the battlefield units back into the party roster and advance
 *     the current chapter by one.
 *
 * Byte 0xC is set to 1 when 渥德 joins
 * (fd2_chapter_event_handler_3d__ch26_ward_recruit, 0x357DB) and is
 * cleared when the chapter starts, so the first and third pages are 5 or
 * 6 and 8 or 9. The cursor overlay is cleared (CURSOR_OVERLAY_NONE) after
 * each of the first four pages, before the cutscene event that follows.
 * ---------------------------------------------------------------- */
void fd2_chapter_26_end(void)
{
    /* Each 16-byte table is copied as one block (REP MOVSD with ECX=4 at
     * 0x24E9E, 0x24EAE and 0x24EBC), so the copies are struct assignments
     * into byte arrays. */
    struct scene_column { uint8 slot[16]; };
    uint8 pos_x[16];
    uint8 pos_y[16];
    uint8 facing[16];
    runtime_char *pchar;
    int i;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch26_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch26_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch26_end_scene_char_facing_table;

    /* slots 0x10 and up: the units the scene tables do not place */
    for (i = 0x10; i < data_fd2_battle_runtime_char_count; i++) {
        pchar = &data_fd2_battle_runtime_char_array_ptr[i];
        if (pchar->form_id == CHAR_WARD) {
            pchar->pos_x = 0x10;
            pchar->pos_y = 6;
        }
    }

    /* extra unit x / y / facing are unused without an extra unit */
    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing,
                                         0, 0xF, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 9, 5);

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr,
                             (uint32)data_fd2_chapter_event_state_ptr[0xC] + 5,
                             SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                             DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x4D);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x4E);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr,
                             (uint32)data_fd2_chapter_event_state_ptr[0xC] + 8,
                             SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                             DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x4F);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xA, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x50);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch27_end_scene_char_pos_x_table @ 0x52306
 *
 * Closing scene of chapter 27: map tile X of battlefield slots 0..0xF, indexed by
 * slot. fd2_chapter_27_end passes this table and the Y table to
 * fd2_setup_chars_and_camera_for_intro, which writes them to pos_x and pos_y of
 * each runtime_char. There is no facing table: the call passes FACING_UP for
 * all of them (0x25135). */
const uint8 data_fd2_chapter_ch27_end_scene_char_pos_x_table[16] = {
    0x0F, 0x0F, 0x0C, 0x0D, 0x11, 0x12, 0x0D, 0x0E,
    0x10, 0x11, 0x0E, 0x0F, 0x10, 0x0E, 0x0F, 0x10
};

/* data_fd2_chapter_ch27_end_scene_char_pos_y_table @ 0x52316
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch27_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch27_end_scene_char_pos_y_table[16] = {
    0x0D, 0x0B, 0x0C, 0x0C, 0x0C, 0x0C, 0x0D, 0x0D,
    0x0D, 0x0D, 0x0E, 0x0E, 0x0E, 0x0F, 0x0F, 0x0F
};

/* ----------------------------------------------------------------
 * fd2_chapter_27_end @ 0x250CC  — end handler of chapter 27 (CH27, 命運的交會點)
 * (0 direct callers; dispatched via data_fd2_chapter_end_handler_table[26],
 * entry 0x51E51). No parameters, no return value. This is the fork between
 * continuing the story and the game-over ending.
 *
 * Copies the two 16-byte end-scene tables onto the stack, initialises the
 * local one-element char index array used by the flicker on the second path
 * (value 1 = slot 1, 悠妮; initial image at 0x52326), clears the flags byte of
 * runtime_char slots 0..0xF, then places slots 0..0xF and aims the camera at
 * (9, 8) via fd2_setup_chars_and_camera_for_intro, shows dialog page 8 and
 * plays cutscene event 0x52. It then forks on fd2_any_char_has_item(ITEM_SKY_KEY):
 *
 *   Key held: dialog page 9, cutscene event 0x53, page 0xA, a cursor/window
 *     pan to (9, 8), cutscene event 0x54, page 0xB, six over-bright palette
 *     pulses (fd2_palette_overbright_settle_step_loop, start 0x50,
 *     5/4/3/2/2/2 ms per step) with page 0xC after the first and 500/250/100/50 ms
 *     delays after the next four, a screen-wide spell right after the sixth, centred
 *     one row above the cursor, a 500 ms delay, the whole screen filled with
 *     CHAPTER_END_FLASH_COLOR, a palette fade to black, the screen cleared to
 *     0, then the runtime chars are saved to the templates, the chapter id is
 *     advanced and all chars restored to full HP/MP. The binary returns
 *     through a JMP into the epilogue of
 *     fd2_render_party_status_overview_content (0x25343 -> 0x1B5EA, in
 *     src/gfx/rndstat.c); here the function has its own epilogue.
 *
 *   Key not held: dialog page 0xD, cutscene event 0x54, page 0xE, cutscene
 *     event 0x52, page 0xF, a status-effect overlay flicker on 悠妮 (spell id
 *     SPELL_HASTE, target array = the one-element index array), 悠妮 warped
 *     from her tile to BATTLE_POS_OFF_MAP, page 0x10, all chars restored to
 *     full HP/MP, fd2_play_game_ending_cinematic, then an endless loop
 *     (JMP to itself at 0x25462): the game ends here.
 *
 * The cursor overlay is cleared (CURSOR_OVERLAY_NONE) after every dialog
 * page except 0xB and 0xC.
 *
 * Walkthrough: chapters/chapter_27.md
 * ---------------------------------------------------------------- */
void fd2_chapter_27_end(void)
{
    /* Each table is copied as one block (REP MOVSD with ECX=4 at 0x250E8
     * and 0x250F8), so the copies are struct assignments into byte arrays;
     * the flicker index array is initialised after them (0x250FA), so it is
     * declared after the copies. */
    struct scene_column { uint8 slot[16]; };
    uint8 pos_x[16];
    uint8 pos_y[16];
    uint8 slot;
    runtime_char *departing_char;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch27_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch27_end_scene_char_pos_y_table;
    /* slot 1 = 悠妮; the callee reads each element as a runtime_char slot index
     * (0x1C36E) */
    uint8 status_flicker_char_idx[1] = { 0x01 };

    /* uint8 counter: XOR BL,BL / INC BL / MOVZX EAX,BL at 0x25103-0x2511D */
    for (slot = 0; slot < 0x10; slot++) {
        data_fd2_battle_runtime_char_array_ptr[slot].flags = 0;
    }

    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, FACING_UP, 0,
                                         0xF, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 9, 8);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 8, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x52);

    if (fd2_any_char_has_item(ITEM_SKY_KEY) != PARTY_LACKS_ITEM) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_cutscene_event_trigger(0x53);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xA, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
        fd2_pan_cursor_and_window(9, 8);
        fd2_cutscene_event_trigger(0x54);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_palette_overbright_settle_step_loop(0x50, 5);
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xC, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_palette_overbright_settle_step_loop(0x50, 4);
        delay(500);
        fd2_palette_overbright_settle_step_loop(0x50, 3);
        delay(250);
        fd2_palette_overbright_settle_step_loop(0x50, 2);
        delay(100);
        fd2_palette_overbright_settle_step_loop(0x50, 2);
        delay(50);
        fd2_palette_overbright_settle_step_loop(0x50, 2);
        fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x,
                                             data_fd2_battle_cursor_screen_y - 1,
                                             10, 10);
        delay(500);
        memset((void *)SCREEN_BASE, CHAPTER_END_FLASH_COLOR, SCREEN_SIZE);
        fd2_play_palette_fade_to_black();
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
        fd2_save_runtime_char_to_template();
        data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
        fd2_restore_all_chars_full_hp_mp();
        return;
    }

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xD, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x54);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xE, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x52);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xF, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_animate_status_effect_overlay_flicker(0, SPELL_HASTE, 1,
                                              (uint32)status_flicker_char_idx);
    /* slot 1 address computed once (ADD EAX,0x50 at 0x25407), then pos_y
     * and pos_x read through it */
    departing_char = &data_fd2_battle_runtime_char_array_ptr[1];
    fd2_animate_warp_teleport_char(1, BATTLE_POS_OFF_MAP, BATTLE_POS_OFF_MAP,
                                   (uint32)departing_char->pos_x, (uint32)departing_char->pos_y);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0x10, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_restore_all_chars_full_hp_mp();
    fd2_play_game_ending_cinematic();
    for (;;) {
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_28_end @ 0x25464  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot [27] @ 0x51E55)
 *
 * Chapter 28 (CH28, 探索者) end handler. Shows the chapter-end dialog
 * page 7, persists the party's runtime-character state back to the template
 * store, then advances the current-chapter id by 1. No character joins and no
 * cutscene is staged.
 *
 * Shared tail in the binary (written out in full here; the source does not
 * express the jump-into-middle sharing): apart from the __CHK stack probe the
 * function makes no call and has no RET of its own. After pushing arguments
 * 9..2 it ends with `JMP 0x231DF` (0x25487) into the body of
 * fd2_chapter_04_end, whose tail pushes argument 1
 * (data_fd2_current_chapter_text_ptr), calls fd2_display_dialog_scene, calls
 * fd2_save_runtime_char_to_template, increments
 * data_fd2_chapter_current_chapter_id and returns. fd2_chapter_06_end
 * (0x232E3) jumps to the same entry.
 *
 * Paired init handler: fd2_chapter_28_init @ 0x33C9D.
 * Post-action handler: fd2_chapter_22_27_28_post_action_shared @ 0x20A87.
 * Walkthrough: chapters/chapter_28.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_28_end(void)
{
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,
                             DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* ----------------------------------------------------------------
 * fd2_chapter_29_end @ 0x2548C  (0 direct callers; dispatched via the
 *   chapter-end handler pointer table @ 0x51DE9, slot [28] @ 0x51E59)
 *
 * Chapter 29 (CH29, 無邊的黑暗之中) end handler: a straight-line cutscene
 * (no branch, no character joins) that unmasks 空魔神.
 *
 * It shows dialog page 10, zeroes the HP of every runtime_char from slot 0x14
 * to the last one (fd2_kill_runtime_chars_from_index_to_end), then turns slot
 * 0x14 into 空魔神 by writing UNIT_SKY_FIEND to both its form_id and its
 * char_id. It shows page 11, loads spawn group 9 of the chapter roster
 * (fd2_place_spawn_group_and_dump_tmp), pans the cursor/window to (9,8),
 * moves the cursor to tile (0xF,10), plays the warp animation that places the
 * last runtime_char (index runtime_char_count - 1) on tile (0xF,10), and shows
 * page 12.
 *
 * Then three rounds of screen shaking, each one after a dialog page and after
 * clearing the cursor overlay (CURSOR_OVERLAY_NONE); the shake argument is a
 * frame count:
 *   after page 12: shake 20 frames, 600 ms, shake 20, 600 ms, shake 20, page 13;
 *   after page 13: shake 20, 200 ms, shake 20, 200 ms, shake 20, page 14;
 *   after page 14: shake 20, 200 ms, shake 20, 100 ms, shake 40, 200 ms, then
 *     three white palette-flash pulses each followed by 300 ms, page 15.
 *
 * Page 13 is spoken by 悠妮 and moves the view to her, so when she stands on
 * one of the two bottom rows of the map (pos_y 62 or 63) the view is at the
 * bottom edge and the shakes after page 13 read past the end of the tile map
 * (see fd2_animate_screen_shake), which can hang the game.
 *
 * Finishes by brightening the whole palette to white in 64 steps (brightness
 * add 0..0x3F, 4 ms per step), clearing the screen to index 0, holding 800 ms,
 * and bringing the palette back in 63 steps (brightness add 0x3E..0, 4 ms per
 * step); then saves the runtime chars back to the templates and advances the
 * current-chapter id by 1.
 *
 * Paired init handler: fd2_chapter_29_init @ 0x33DBA.
 * Post-action handler: fd2_chapter_29_post_action @ 0x20B72.
 * Walkthrough: chapters/chapter_29.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_29_end(void)
{
    int brightness;

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_kill_runtime_chars_from_index_to_end(0x14);
    data_fd2_battle_runtime_char_array_ptr[0x14].form_id = UNIT_SKY_FIEND;
    data_fd2_battle_runtime_char_array_ptr[0x14].char_id = UNIT_SKY_FIEND;
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xB, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_place_spawn_group_and_dump_tmp(9);
    fd2_pan_cursor_and_window(9, 8);
    fd2_pan_cursor_to_tile_animated(0xF, 10);
    fd2_animate_warp_teleport_char(data_fd2_battle_runtime_char_count - 1, 0xF, 10, 0xF, 10);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xC, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_animate_screen_shake(20);
    delay(600);
    fd2_animate_screen_shake(20);
    delay(600);
    fd2_animate_screen_shake(20);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xD, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_animate_screen_shake(20);
    delay(200);
    fd2_animate_screen_shake(20);
    delay(200);
    fd2_animate_screen_shake(20);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xE, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_animate_screen_shake(20);
    delay(200);
    fd2_animate_screen_shake(20);
    delay(100);
    fd2_animate_screen_shake(40);
    delay(200);
    fd2_animate_palette_flash_pulse_white();
    delay(300);
    fd2_animate_palette_flash_pulse_white();
    delay(300);
    fd2_animate_palette_flash_pulse_white();
    delay(300);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0xF, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);

    for (brightness = 0; brightness < VGA_DAC_LEVEL_COUNT; brightness++) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, (uint32)brightness);
        delay(4);
    }
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    delay(800);
    for (brightness = VGA_DAC_COMPONENT_MAX - 1; brightness >= 0; brightness--) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, (uint32)brightness);
        delay(4);
    }

    fd2_save_runtime_char_to_template();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
}

/* data_fd2_chapter_ch30_end_scene_char_pos_x_table @ 0x52327
 *
 * Closing scene of chapter 30: map tile X of battlefield slots 0..0x13, indexed by
 * slot. fd2_chapter_30_end passes this table, the Y table and the facing table
 * to fd2_setup_chars_and_camera_for_intro, which writes them to pos_x, pos_y
 * and facing of each runtime_char (0x23407..0x2341D). */
const uint8 data_fd2_chapter_ch30_end_scene_char_pos_x_table[20] = {
    0x16, 0x16, 0x14, 0x15, 0x17, 0x18, 0x14, 0x15, 0x17, 0x18,
    0x14, 0x15, 0x16, 0x17, 0x18, 0x14, 0x15, 0x16, 0x17, 0x18
};

/* data_fd2_chapter_ch30_end_scene_char_pos_y_table @ 0x5233B
 *
 * Map tile Y of the slots of
 * data_fd2_chapter_ch30_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch30_end_scene_char_pos_y_table[20] = {
    0x17, 0x13, 0x16, 0x16, 0x16, 0x16, 0x17, 0x17, 0x17, 0x17,
    0x18, 0x18, 0x18, 0x18, 0x18, 0x19, 0x19, 0x19, 0x19, 0x19
};

/* data_fd2_chapter_ch30_end_scene_char_facing_table @ 0x5234F
 *
 * enum facing of the slots of
 * data_fd2_chapter_ch30_end_scene_char_pos_x_table. Everyone faces up
 * except slot 1, which holds 悠妮 in this battle (put there by
 * fd2_pin_required_char_to_party_slot1). */
const uint8 /* enum facing */ data_fd2_chapter_ch30_end_scene_char_facing_table[20] = {
    FACING_UP, FACING_DOWN, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP
};

/* ----------------------------------------------------------------
 * fd2_chapter_30_end @ 0x25757  (0 direct callers; dispatched via
 *   data_fd2_chapter_end_handler_table[29])
 *
 * Chapter 30 (CH30, 傳說的終章) end handler: the closing
 * cutscene of the last chapter, followed by the game's ending. No
 * parameters; it never returns.
 *
 * Steps:
 *   - copy the three end-scene tables onto the stack and place battlefield
 *     slots 0..0x13 on their tiles with their facings, no extra char, view
 *     window and cursor at (0x10, 0x12)
 *     (fd2_setup_chars_and_camera_for_intro);
 *   - dialog page 9, cutscene event 0x58, dialog page 10;
 *   - pan the cursor and window to (0x10, 0x12), move the cursor to tile
 *     (0x16, 0x17) (slot 0's tile in the scene tables), and play the
 *     screen-wide spell visual centred on the view cell one row below the
 *     cursor (fd2_cast_screen_wide_spell_with_fade, starting radius 10,
 *     radius step 8);
 *   - restore every roster char to full HP/MP, advance the current chapter
 *     to CH30_ENDING_MAP, restore again, clear the cursor overlay and load
 *     the CH30_ENDING_MAP battle data;
 *   - view window and cursor at world (0xB, 5), cursor in view cell (0, 0),
 *     draw one frame without advancing the palette cycle, then bring the
 *     palette back down in 63 steps (brightness add 0x3E..0, 4 ms per
 *     step) and hold the battlefield for 40 frames of one BIOS tick each;
 *   - dialog page 0 of the ending map's text, pan the cursor and window to
 *     (0xB, 0xC), cutscene event 0x59, dialog page 1;
 *   - play the ending cinematic (fd2_play_game_ending_cinematic), then spin
 *     forever on a jump to itself (0x25975): the game ends here.
 *
 * The cursor overlay is cleared (CURSOR_OVERLAY_NONE) after page 9, before
 * loading the ending map, and after page 0 of the ending map. All dialog
 * pages are drawn straight to the screen with portrait blinking on.
 *
 * Paired init handler: fd2_chapter_30_init @ 0x33E3C.
 * Post-action handler: fd2_chapter_30_post_action @ 0x20BF5.
 * Walkthrough: chapters/chapter_30.md.
 * ---------------------------------------------------------------- */
void fd2_chapter_30_end(void)
{
    /* Each table is copied as one block (REP MOVSD with ECX=5 at 0x25767,
     * 0x25777 and 0x25787), so the copies are struct assignments into byte
     * arrays. */
    struct scene_column { uint8 slot[20]; };
    uint8 pos_x[20];
    uint8 pos_y[20];
    uint8 facing[20];
    int brightness;
    int frame;

    *(struct scene_column *)pos_x = *(const struct scene_column *)data_fd2_chapter_ch30_end_scene_char_pos_x_table;
    *(struct scene_column *)pos_y = *(const struct scene_column *)data_fd2_chapter_ch30_end_scene_char_pos_y_table;
    *(struct scene_column *)facing = *(const struct scene_column *)data_fd2_chapter_ch30_end_scene_char_facing_table;

    fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing, 0, 0x13,
                                         INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 0x10, 0x12);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_cutscene_event_trigger(0x58);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_pan_cursor_and_window(0x10, 0x12);
    fd2_pan_cursor_to_tile_animated(0x16, 0x17);

    fd2_cast_screen_wide_spell_with_fade(data_fd2_battle_cursor_screen_x,
                                         data_fd2_battle_cursor_screen_y + 1,
                                         10, 8);
    fd2_restore_all_chars_full_hp_mp();
    data_fd2_chapter_current_chapter_id = data_fd2_chapter_current_chapter_id + 1;
    fd2_restore_all_chars_full_hp_mp();
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_load_chapter_battle_data(data_fd2_chapter_current_chapter_id);

    data_fd2_battle_view_window_origin_x = 0xB;
    data_fd2_battle_view_window_origin_y = 5;
    data_fd2_battle_cursor_world_x = 0xB;
    data_fd2_battle_cursor_world_y = 5;
    data_fd2_battle_cursor_screen_x = 0;
    data_fd2_battle_cursor_screen_y = 0;
    fd2_composite_battle_frame(1);

    for (brightness = VGA_DAC_COMPONENT_MAX - 1; brightness >= 0; brightness--) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, (uint32)brightness);
        delay(4);
    }
    for (frame = 0; frame < 40; frame++) {
        fd2_composite_battle_frame(0);
        fd2_wait_n_bios_ticks(1);
    }

    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 0, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_and_window(0xB, 0xC);
    fd2_cutscene_event_trigger(0x59);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 1, SCREEN_BASE, SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_play_game_ending_cinematic();
    for (;;) {
    }
}

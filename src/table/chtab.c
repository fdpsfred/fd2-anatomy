/*
 * chtab.c -- read-only chapter tables (.object2)
 *
 * Per-chapter handler jump tables indexed by chapter id (index 0 = chapter 1
 * .. index 29 = chapter 30), whose handlers live in src/field/ (chpost.c,
 * chinit.c, chend1.c, chend2.c), and tables of the title attract scroll and
 * of the chapter closing scenes.
 */

#include "fd2.h"

/* data_fd2_chapter_post_action_handler_table @ 0x51B19
 *
 * Per-chapter check that ends a battle, indexed by
 * data_fd2_chapter_current_chapter_id (entry CH01 is chapter 1). The handler
 * sets data_fd2_battle_end_code when the battle is won or lost. Chapters with no
 * rule of their own share fd2_check_battle_end_default_handler, the standard
 * win/lose check; the others add their rules to that check, except chapters 18,
 * 23, 29 and 30, which use only their own.
 *
 * Called at these points of a battle, with the index of a runtime char, which no
 * handler reads:
 * - fd2_game_main_loop (0x1197B), after the action menu or status screen of the
 *   unit the player picked;
 * - fd2_npc_turn_phase_team1 (0x1D8A0) and both passes of
 *   fd2_enemy_turn_phase_team0 (0x1D96C, 0x1D9FC), for every runtime char in
 *   turn, whether it acted or not;
 * - fd2_tick_status_effects_and_show_messages (0x1A94D), once after the poison
 *   damage, always with 0. */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_chapter_post_action_handler_table[30])(uint32) = {
    fd2_check_battle_end_default_handler,        /* [0]  ch1  default */
    fd2_chapter_02_post_action,                  /* [1]  ch2  */
    fd2_check_battle_end_default_handler,        /* [2]  ch3  default */
    fd2_check_battle_end_default_handler,        /* [3]  ch4  default */
    fd2_check_battle_end_default_handler,        /* [4]  ch5  default */
    fd2_check_battle_end_default_handler,        /* [5]  ch6  default */
    fd2_check_battle_end_default_handler,        /* [6]  ch7  default */
    fd2_check_battle_end_default_handler,        /* [7]  ch8  default */
    fd2_check_battle_end_default_handler,        /* [8]  ch9  default */
    fd2_chapter_10_post_action,                  /* [9]  ch10 */
    fd2_check_battle_end_default_handler,        /* [10] ch11 default */
    fd2_chapter_12_post_action,                  /* [11] ch12 */
    fd2_chapter_13_post_action,                  /* [12] ch13 */
    fd2_check_battle_end_default_handler,        /* [13] ch14 default */
    fd2_chapter_15_post_action,                  /* [14] ch15 */
    fd2_chapter_16_post_action,                  /* [15] ch16 */
    fd2_chapter_17_post_action,                  /* [16] ch17 */
    fd2_chapter_18_post_action,                  /* [17] ch18 */
    fd2_chapter_19_post_action,                  /* [18] ch19 */
    fd2_chapter_20_post_action,                  /* [19] ch20 */
    fd2_chapter_21_post_action,                  /* [20] ch21 */
    fd2_chapter_22_27_28_post_action_shared,     /* [21] ch22 shared */
    fd2_chapter_23_post_action,                  /* [22] ch23 */
    fd2_check_battle_end_default_handler,        /* [23] ch24 default */
    fd2_chapter_25_post_action,                  /* [24] ch25 */
    fd2_chapter_26_post_action,                  /* [25] ch26 */
    fd2_chapter_22_27_28_post_action_shared,     /* [26] ch27 shared */
    fd2_chapter_22_27_28_post_action_shared,     /* [27] ch28 shared */
    fd2_chapter_29_post_action,                  /* [28] ch29 */
    fd2_chapter_30_post_action                   /* [29] ch30 */
};
FD2_EXTERN_C_END

/* data_fd2_chapter_init_handler_table @ 0x51D71
 *
 * Per-chapter handler that sets up a chapter when it starts, indexed by
 * data_fd2_chapter_current_chapter_id (entry CH01 is chapter 1). Called on a new
 * game (0x25F10), and once fd2_chapter_transition_menu has returned 0: after a
 * save slot was loaded from the title menu (0x260F5) and after the end handler
 * of the chapter just won (0x25E3A). A saved battle is resumed without it.
 * Chapters 19 to 21 share one handler. */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_chapter_init_handler_table[30])(void) = {
    fd2_chapter_01_init,                 /* [0]  ch1  */
    fd2_chapter_02_init,                 /* [1]  ch2  */
    fd2_chapter_03_init,                 /* [2]  ch3  */
    fd2_chapter_04_init,                 /* [3]  ch4  */
    fd2_chapter_05_init,                 /* [4]  ch5  */
    fd2_chapter_06_init,                 /* [5]  ch6  */
    fd2_chapter_07_init,                 /* [6]  ch7  */
    fd2_chapter_08_init,                 /* [7]  ch8  */
    fd2_chapter_09_init,                 /* [8]  ch9  */
    fd2_chapter_10_init,                 /* [9]  ch10 */
    fd2_chapter_11_init,                 /* [10] ch11 */
    fd2_chapter_12_init,                 /* [11] ch12 */
    fd2_chapter_13_init,                 /* [12] ch13 */
    fd2_chapter_14_init,                 /* [13] ch14 */
    fd2_chapter_15_init,                 /* [14] ch15 */
    fd2_chapter_16_init,                 /* [15] ch16 */
    fd2_chapter_17_init,                 /* [16] ch17 */
    fd2_chapter_18_init,                 /* [17] ch18 */
    fd2_chapter_19_20_21_init_shared,    /* [18] ch19 shared */
    fd2_chapter_19_20_21_init_shared,    /* [19] ch20 shared */
    fd2_chapter_19_20_21_init_shared,    /* [20] ch21 shared */
    fd2_chapter_22_init,                 /* [21] ch22 */
    fd2_chapter_23_init,                 /* [22] ch23 */
    fd2_chapter_24_init,                 /* [23] ch24 */
    fd2_chapter_25_init,                 /* [24] ch25 */
    fd2_chapter_26_init,                 /* [25] ch26 */
    fd2_chapter_27_init,                 /* [26] ch27 */
    fd2_chapter_28_init,                 /* [27] ch28 */
    fd2_chapter_29_init,                 /* [28] ch29 */
    fd2_chapter_30_init                  /* [29] ch30 */
};
FD2_EXTERN_C_END

/* data_fd2_chapter_end_handler_table @ 0x51DE9
 *
 * Per-chapter closing scene, indexed by data_fd2_chapter_current_chapter_id
 * (entry CH01 is chapter 1). main calls the entry when data_fd2_battle_end_code
 * is BATTLE_END_VICTORY (0x25E02-0x25E23). A handler that returns has moved
 * data_fd2_chapter_current_chapter_id on to the next chapter, so the init handler
 * that main calls afterwards is that of the new chapter. The handler of chapter
 * 30, and that of chapter 27 when nobody carries ITEM_SKY_KEY (0x25191), play the
 * game ending and never return. */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_chapter_end_handler_table[30])(void) = {
    fd2_chapter_01_end,                  /* [0]  ch1  */
    fd2_chapter_02_end,                  /* [1]  ch2  */
    fd2_chapter_03_end,                  /* [2]  ch3  */
    fd2_chapter_04_end,                  /* [3]  ch4  */
    fd2_chapter_05_end,                  /* [4]  ch5  */
    fd2_chapter_06_end,                  /* [5]  ch6  */
    fd2_chapter_07_end,                  /* [6]  ch7  */
    fd2_chapter_08_end,                  /* [7]  ch8  */
    fd2_chapter_09_end,                  /* [8]  ch9  */
    fd2_chapter_10_end,                  /* [9]  ch10 */
    fd2_chapter_11_end,                  /* [10] ch11 */
    fd2_chapter_12_end,                  /* [11] ch12 */
    fd2_chapter_13_end,                  /* [12] ch13 */
    fd2_chapter_14_end,                  /* [13] ch14 */
    fd2_chapter_15_end,                  /* [14] ch15 */
    fd2_chapter_16_end,                  /* [15] ch16 */
    fd2_chapter_17_end,                  /* [16] ch17 */
    fd2_chapter_18_end,                  /* [17] ch18 */
    fd2_chapter_19_end,                  /* [18] ch19 */
    fd2_chapter_20_end,                  /* [19] ch20 */
    fd2_chapter_21_end,                  /* [20] ch21 */
    fd2_chapter_22_end,                  /* [21] ch22 */
    fd2_chapter_23_end,                  /* [22] ch23 */
    fd2_chapter_24_end,                  /* [23] ch24 */
    fd2_chapter_25_end,                  /* [24] ch25 */
    fd2_chapter_26_end,                  /* [25] ch26 */
    fd2_chapter_27_end,                  /* [26] ch27 */
    fd2_chapter_28_end,                  /* [27] ch28 */
    fd2_chapter_29_end,                  /* [28] ch29 */
    fd2_chapter_30_end                   /* [29] ch30 */
};
FD2_EXTERN_C_END

/* data_fd2_animation_title_attract_flash_trigger_rows @ 0x5204E
 *
 * Rows of the title attract scroll at which the picture flashes, in the order
 * the scroll reaches them. fd2_title_attract_and_main_menu scrolls the panel
 * from top row 0x217 down to 0, one row per step. When the row equals the next
 * unused entry (0x1FBBC) it plays sound effect 0 of the FDOTHER.DAT[0x4D] bank
 * and switches to FDOTHER_ATTRACT_FLASH_PALETTE; 11 rows after the latest flash
 * FDOTHER_ATTRACT_SCROLL_PALETTE comes back (0x1FC08). The last entry, 0x3E8, is
 * above every row and never matches: it ends the table. */
const int32 data_fd2_animation_title_attract_flash_trigger_rows[15] = {
    0x208, 0x1AE, 0x19A, 0x154, 0x136, 0x12C, 0xF0, 0xB4,
    0x96,  0x82,  0x6E,  0x57,  0x40,  0x16,  0x3E8
};

/* data_fd2_chapter_ch03_end_scene_char_pos_x_table @ 0x520BA
 *
 * Tile X of runtime chars 0..6 in the closing scene of chapter 3 (往塞拉村途中),
 * one entry per char. fd2_chapter_03_end copies this table,
 * data_fd2_chapter_ch03_end_scene_char_pos_y_table and
 * data_fd2_chapter_ch03_end_scene_char_facing_table to its stack;
 * fd2_setup_chars_and_camera_for_intro reads the copies. The scene is
 * staged only when runtime char 6 is alive (0x23135). */
const uint8 data_fd2_chapter_ch03_end_scene_char_pos_x_table[7] = {
    8, 7, 9, 6, 10, 8, 8
};

/* data_fd2_chapter_ch03_end_scene_char_pos_y_table @ 0x520C1
 *
 * Tile Y of runtime chars 0..6 in the closing scene of chapter 3; see
 * data_fd2_chapter_ch03_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch03_end_scene_char_pos_y_table[7] = {
    3, 3, 3, 2, 2, 4, 1
};

/* data_fd2_chapter_ch03_end_scene_char_facing_table @ 0x520C8
 *
 * Facing (enum facing) of runtime chars 0..6 in the closing scene of
 * chapter 3; see
 * data_fd2_chapter_ch03_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch03_end_scene_char_facing_table[7] = {
    FACING_UP, FACING_UP, FACING_UP, FACING_RIGHT, FACING_LEFT, FACING_UP, FACING_DOWN
};

/* data_fd2_chapter_ch05_end_scene_char_pos_x_table @ 0x520CF
 *
 * Tile X of runtime chars 0..6 in the closing scene of chapter 5 (塞拉村), one
 * entry per char. fd2_chapter_05_end copies this table,
 * data_fd2_chapter_ch05_end_scene_char_pos_y_table and
 * data_fd2_chapter_ch05_end_scene_char_facing_table to its stack;
 * fd2_setup_chars_and_camera_for_intro reads the copies. Runtime char
 * 0x29, also in the scene, is placed by constants (0x23231-0x23237). */
const uint8 data_fd2_chapter_ch05_end_scene_char_pos_x_table[7] = {
    12, 11, 13, 10, 10, 14, 14
};

/* data_fd2_chapter_ch05_end_scene_char_pos_y_table @ 0x520D6
 *
 * Tile Y of runtime chars 0..6 in the closing scene of chapter 5; see
 * data_fd2_chapter_ch05_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch05_end_scene_char_pos_y_table[7] = {
    11, 11, 11, 9, 10, 9, 10
};

/* data_fd2_chapter_ch05_end_scene_char_facing_table @ 0x520DD
 *
 * Facing (enum facing) of runtime chars 0..6 in the closing scene of
 * chapter 5; see
 * data_fd2_chapter_ch05_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch05_end_scene_char_facing_table[7] = {
    FACING_UP, FACING_UP, FACING_UP, FACING_RIGHT, FACING_RIGHT, FACING_LEFT, FACING_LEFT
};

/* data_fd2_chapter_ch07_end_scene_char_pos_x_table @ 0x520E4
 *
 * Tile X of runtime chars 0..8 in the closing scene of chapter 7
 * (往王城的途中), one entry per char. fd2_chapter_07_end copies this table,
 * data_fd2_chapter_ch07_end_scene_char_pos_y_table and
 * data_fd2_chapter_ch07_end_scene_char_facing_table to its stack;
 * fd2_setup_chars_and_camera_for_intro reads the copies. The scene is
 * staged only when 凱麗 joins (0x2331E-0x23338); her runtime char 0x2B is placed
 * by constants (0x2333E-0x23344). */
const uint8 data_fd2_chapter_ch07_end_scene_char_pos_x_table[9] = {
    12, 11, 13, 10, 14, 10, 14, 9, 15
};

/* data_fd2_chapter_ch07_end_scene_char_pos_y_table @ 0x520ED
 *
 * Tile Y of runtime chars 0..8 in the closing scene of chapter 7; see
 * data_fd2_chapter_ch07_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch07_end_scene_char_pos_y_table[9] = {
    4, 4, 4, 5, 5, 6, 6, 7, 7
};

/* data_fd2_chapter_ch07_end_scene_char_facing_table @ 0x520F6
 *
 * Facing (enum facing) of runtime chars 0..8 in the closing scene of
 * chapter 7; see
 * data_fd2_chapter_ch07_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch07_end_scene_char_facing_table[9] = {
    FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_RIGHT, FACING_LEFT,
    FACING_RIGHT, FACING_LEFT, FACING_RIGHT, FACING_LEFT
};


/* data_fd2_chapter_ch08_end_scene_char_pos_x_table @ 0x520FF
 *
 * Tile X of runtime chars 0..9 in the closing scene of chapter 8
 * (王城前的戰鬥), one entry per char. fd2_chapter_08_end copies this table and
 * data_fd2_chapter_ch08_end_scene_char_pos_y_table to its stack;
 * fd2_setup_chars_and_camera_for_intro reads the copies. There is no
 * facing table: all ten chars face FACING_UP (0x234F2). Runtime char 0x1C, also
 * in the scene, is placed by constants (0x234E6-0x234EC). */
const uint8 data_fd2_chapter_ch08_end_scene_char_pos_x_table[10] = {
    14, 13, 15, 12, 13, 14, 16, 11, 15, 17
};

/* data_fd2_chapter_ch08_end_scene_char_pos_y_table @ 0x52109
 *
 * Tile Y of runtime chars 0..9 in the closing scene of chapter 8; see
 * data_fd2_chapter_ch08_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch08_end_scene_char_pos_y_table[10] = {
    20, 20, 20, 19, 19, 18, 19, 18, 19, 18
};

/* data_fd2_chapter_ch10_end_scene_char_pos_x_table @ 0x52113
 *
 * Tile X of runtime chars 0..10 in the closing scene of chapter 10
 * (洞窟中的激戰), one entry per char. fd2_chapter_10_end copies this table and
 * data_fd2_chapter_ch10_end_scene_char_pos_y_table to its stack and places the
 * chars itself (0x23631-0x23657). There is no facing table: all eleven chars
 * face FACING_UP (0x2364F). Runtime chars 0x32..0x34, also in the scene, are
 * placed by constants (0x23659-0x23694). */
const uint8 data_fd2_chapter_ch10_end_scene_char_pos_x_table[11] = {
    14, 15, 16, 13, 14, 15, 16, 17, 14, 15, 16
};

/* data_fd2_chapter_ch10_end_scene_char_pos_y_table @ 0x5211E
 *
 * Tile Y of runtime chars 0..10 in the closing scene of chapter 10; see
 * data_fd2_chapter_ch10_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch10_end_scene_char_pos_y_table[11] = {
    38, 39, 38, 38, 39, 38, 39, 39, 40, 40, 40
};

/* data_fd2_chapter_ch12_end_scene_char_pos_x_table @ 0x52129
 *
 * Tile X of runtime chars 0..13 in the closing scene of chapter 12 (北山道), one
 * entry per char. fd2_chapter_12_end copies this table,
 * data_fd2_chapter_ch12_end_scene_char_pos_y_table and
 * data_fd2_chapter_ch12_end_scene_char_facing_table to its stack;
 * fd2_setup_chars_and_camera_for_intro reads the copies. Runtime char
 * 14, also in the scene, is placed by constants (0x23810-0x23816). */
const uint8 data_fd2_chapter_ch12_end_scene_char_pos_x_table[14] = {
    10, 11, 9, 12, 8, 10, 11, 9, 12, 8, 8, 12, 8, 12
};

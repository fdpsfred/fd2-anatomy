/*
 * uitab.c -- UI menu read-only data tables (.object2)
 *
 * Tables of the church (revive price, promotion item) and the option
 * offsets of the town facility menus. The notes below name the functions
 * whose local array initializers hold the other data of these ranges.
 */

#include "fd2.h"

/* 0x51E9F-0x51EAE (16 bytes) is the initial value of
 * fd2_field_command_menu_loop's local array sprite_groups. */

/* 0x51EAF-0x51EBE (16 bytes) is the initial value of
 * fd2_game_options_menu_loop's local array sprite_groups. */

/* 0x51ED5-0x51EE4 (16 bytes) is the initial value of
 * fd2_player_inline_action_menu_dispatch's local array sprite_groups. */

/* 0x51EF5-0x51F04 (16 bytes) is the initial value of
 * fd2_field_menu_status_save_load_quit_dispatch's local array sprite_groups. */

/* 0x51F05-0x51F14 (16 bytes) is the initial value of
 * fd2_item_command_menu_dispatch's local array sprite_groups. */

/* 0x5208A-0x52095 (12 bytes) is the initial value of
 * fd2_open_tactical_overview_zoom's local array team_colors. */

/* data_fd2_ui_per_job_revive_or_promote_cost_table @ 0x5266B
 *
 * Price per level of reviving a dead party member at the church, indexed by
 * runtime_char.job_id - 1: price in gold = level * entry. Promotion is free and does
 * not use the table.
 * fd2_render_promote_members_grid (0x30B5A) shows the price in the list of dead members;
 * fd2_run_revive_menu_main (0x30EE1) quotes and charges it. The second reader has the -1
 * folded into the base address (job_id * 2 + 0x52669); it reads this table, not the one
 * in front of it.
 * Entry 27 is for JOB_UNKNOWN_1C, the job of CHAR_DAKSE. The last two entries belong to
 * no job id. */
const int16 data_fd2_ui_per_job_revive_or_promote_cost_table[30] = {
     100,  150,  100,  100,  100,  100,  100,  100,
    1200, 1600, 1000, 1000, 1200, 1400, 1200, 1600,
     100, 1800, 1200, 1000, 3000, 1000, 1000, 1400,
     350,  100,  100,  100,  100,  100
};

/* data_fd2_ui_per_basic_portrait_class_change_key_item_id_table @ 0x526A7
 *
 * Item (enum item_id) that opens the second promotion of each basic form, indexed by
 * runtime_char.form_id 0 .. PROMOTABLE_FORM_COUNT - 1 (enum char_id).
 * fd2_build_promotion_candidates_with_targets (0x3180A): a member who holds the item
 * promotes to form_id + PROMOTED_FORM_KEY_ITEM_BASE instead of
 * form_id + PROMOTED_FORM_BASE. fd2_run_class_promotion_menu_main (0x31525) then takes
 * the item from the inventory.
 * 0xFF: the form has no such item (CHAR_TINO, CHAR_KAILAS, CHAR_MIASTOD). The entry of
 * CHAR_LANCELOT is never read, he is no candidate (0x317F0). CHAR_YUNI has a further
 * promotion, to CHAR_YUNI_SUMMONER with ITEM_SPIRIT_PACT_SEAL, which is written in the
 * code of both functions and not in this table. */
const uint8 data_fd2_ui_per_basic_portrait_class_change_key_item_id_table[18] = {
    0x59, 0x5D, 0xFF, 0x5D, 0xCD, 0xCD, 0xCD, 0xCD, 0x5C,
    0x58, 0x58, 0x58, 0x5B, 0x5C, 0x58, 0x5B, 0xFF, 0xFF
};

/* data_fd2_ui_chapter_intro_dialog_corner_offset_table_a @ 0x526DA
 *
 * Horizontal offsets in pixels of the four option sprites of a town facility menu,
 * indexed by option (0..3, left to right), from column 240 of row 169 on the screen.
 * fd2_animate_chapter_intro_dialog_wings copies the table to its stack and divides each
 * offset (signed, 0x2D775) by 4, 3, 2, 1 in the four frames of the opening animation and
 * by 1, 2, 3, 4 in those of the closing one, so the sprites spread from the middle and
 * gather there again. */
const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[4] = { -39, -13, 13, 39 };

/* data_fd2_ui_chapter_intro_dialog_corner_offset_table_b @ 0x526EA
 *
 * The same four option offsets as data_fd2_ui_chapter_intro_dialog_corner_offset_table_a,
 * for the open menu. fd2_wait_input_with_chapter_dialog_blink copies them to its stack,
 * draws the option sprites at the full offsets and passes the copy to
 * fd2_render_chapter_intro_dialog_panels, which redraws the selected option. Both use
 * them only in mode MENU_PANEL_CORNER_CURSOR. */
const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_b[4] = { -39, -13, 13, 39 };

/* 0x53EF2-0x53F01 (16 bytes) is the initial value of
 * fd2_field_command_menu_loop's local array slot_disabled. */

/* 0x53F02-0x53F11 (16 bytes) is the initial value of
 * fd2_game_options_menu_loop's local array slot_disabled. */

/* 0x53F12-0x53F21 (16 bytes) is the initial value of
 * fd2_player_action_menu_loop's local array slot_disabled. */

/* 0x53F22-0x53F31 (16 bytes) is the initial value of
 * fd2_field_menu_status_save_load_quit_dispatch's local array slot_disabled. */

/* 0x53F32-0x53F41 (16 bytes) is the initial value of
 * fd2_item_command_menu_dispatch's local array slot_disabled. */

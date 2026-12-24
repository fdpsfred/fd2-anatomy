/*
 * chtab2.c -- chapter tables: end-scene placement, backdrops, town positions (.object2)
 *
 * End-scene placement tables: each chapter end handler copies a flat byte table onto an on-stack placement block (MOVSD x N) and
 * passes it to fd2_setup_chars_and_camera_for_intro. X/Y entries are
 * battle-tile coordinates, facing entries are sprite directions (0..3).
 *
 * The rest: the default backdrop of each chapter's combat cinematics, and the positions
 * of the town facilities on the town pictures.
 */

#include "fd2.h"

/* data_fd2_chapter_ch12_end_scene_char_pos_y_table @ 0x52137
 *
 * Tile Y of runtime chars 0..0xD in the end scene of CH12; the table set is
 * described at data_fd2_chapter_ch12_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch12_end_scene_char_pos_y_table[14] = {
    4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 3, 3, 2, 2
};

/* data_fd2_chapter_ch12_end_scene_char_facing_table @ 0x52145
 *
 * Facing (enum facing) of runtime chars 0..0xD in the end scene of CH12; the
 * table set is described at data_fd2_chapter_ch12_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch12_end_scene_char_facing_table[14] = {
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_RIGHT, FACING_LEFT, FACING_RIGHT, FACING_LEFT
};

/* data_fd2_chapter_ch14_end_scene_char_pos_x_table @ 0x52153
 *
 * Tile X of runtime chars 0..0xF in the end scene of CH14, indexed by runtime char
 * index. The Y and facing tables that follow have the same index.
 * fd2_chapter_14_end copies all three to its stack and passes the copies to
 * fd2_setup_chars_and_camera_for_intro, which stores the bytes in pos_x, pos_y
 * and facing of each char. */
const uint8 data_fd2_chapter_ch14_end_scene_char_pos_x_table[16] = {
    18, 17, 19, 18, 17, 19, 16, 20, 16, 15, 15, 16, 20, 21, 21, 20
};

/* data_fd2_chapter_ch14_end_scene_char_pos_y_table @ 0x52163
 *
 * Tile Y of runtime chars 0..0xF in the end scene of CH14; the table
 * set is described at data_fd2_chapter_ch14_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch14_end_scene_char_pos_y_table[16] = {
    15, 15, 15, 16, 16, 16, 15, 15, 12, 13, 14, 14, 12, 13, 14, 14
};

/* data_fd2_chapter_ch14_end_scene_char_facing_table @ 0x52173
 *
 * Facing (enum facing) of runtime chars 0..0xF in the end scene of CH14; the table
 * set is described at data_fd2_chapter_ch14_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch14_end_scene_char_facing_table[16] = {
    FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP, FACING_UP,
    FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT,
    FACING_LEFT, FACING_LEFT, FACING_LEFT, FACING_LEFT
};

/* data_fd2_chapter_ch16_end_scene_char_pos_x_table @ 0x52183
 *
 * Tile X of runtime chars 0..0xF in the end scene of CH16, indexed by runtime char
 * index; the Y table that follows has the same index. fd2_chapter_16_end copies
 * both to its stack and passes the copies to fd2_setup_chars_and_camera_for_intro,
 * which stores the bytes in pos_x and pos_y of each char. There is no facing table:
 * every char gets FACING_DOWN (0x23A52). */
const uint8 data_fd2_chapter_ch16_end_scene_char_pos_x_table[16] = {
    28, 27, 28, 29, 30, 25, 26, 27, 26, 29, 30, 31, 25, 26, 30, 31
};

/* data_fd2_chapter_ch16_end_scene_char_pos_y_table @ 0x52193
 *
 * Tile Y of runtime chars 0..0xF in the end scene of CH16; the table
 * set is described at data_fd2_chapter_ch16_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch16_end_scene_char_pos_y_table[16] = {
    28, 27, 27, 27, 27, 28, 28, 28, 27, 28, 28, 28, 29, 29, 29, 29
};

/* data_fd2_chapter_ch17_end_scene_char_pos_x_table @ 0x521A3
 *
 * Tile X of runtime chars 0..0xF in the end scene of CH17, indexed by runtime char
 * index; the Y table that follows has the same index. fd2_chapter_17_end copies
 * both to its stack and passes the copies to fd2_setup_chars_and_camera_for_intro,
 * which stores the bytes in pos_x and pos_y of each char. There is no facing table:
 * every char gets FACING_DOWN (0x23BF9). The copies are used only when CHAR_MITTI is
 * not in the party; otherwise the chars stay where they are (0x23B9D). */
const uint8 data_fd2_chapter_ch17_end_scene_char_pos_x_table[16] = {
    23, 22, 23, 24, 21, 22, 23, 24, 25, 20, 21, 22, 23, 24, 25, 26
};

/* data_fd2_chapter_ch17_end_scene_char_pos_y_table @ 0x521B3
 *
 * Tile Y of runtime chars 0..0xF in the end scene of CH17; the table
 * set is described at data_fd2_chapter_ch17_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch17_end_scene_char_pos_y_table[16] = {
    18, 19, 19, 19, 20, 20, 20, 20, 20, 21, 21, 21, 21, 21, 21, 21
};

/* data_fd2_chapter_ch18_end_scene_char_pos_x_table @ 0x521C3
 *
 * Tile X of runtime chars 0..0x10 in the end scene of CH18, indexed by runtime char
 * index. The Y and facing tables that follow have the same index.
 * fd2_chapter_18_end copies all three to its stack and passes the copies to
 * fd2_setup_chars_and_camera_for_intro, which stores the bytes in pos_x, pos_y
 * and facing of each char. */
const uint8 data_fd2_chapter_ch18_end_scene_char_pos_x_table[17] = {
    22, 22, 21, 21, 21, 21, 20, 20, 20, 20, 22, 23, 24, 22, 23, 24, 25
};

/* data_fd2_chapter_ch18_end_scene_char_pos_y_table @ 0x521D4
 *
 * Tile Y of runtime chars 0..0x10 in the end scene of CH18; the table
 * set is described at data_fd2_chapter_ch18_end_scene_char_pos_x_table. */
const uint8 data_fd2_chapter_ch18_end_scene_char_pos_y_table[17] = {
    7, 8, 6, 7, 8, 9, 6, 7, 8, 9, 5, 5, 5, 10, 10, 10, 7
};

/* data_fd2_chapter_ch18_end_scene_char_facing_table @ 0x521E5
 *
 * Facing (enum facing) of runtime chars 0..0x10 in the end scene of CH18; the table
 * set is described at data_fd2_chapter_ch18_end_scene_char_pos_x_table. */
const uint8 /* enum facing */ data_fd2_chapter_ch18_end_scene_char_facing_table[17] = {
    FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT,
    FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT, FACING_RIGHT,
    FACING_DOWN, FACING_DOWN, FACING_DOWN, FACING_UP, FACING_UP, FACING_UP,
    FACING_LEFT
};

/* data_fd2_chapter_combat_cinematic_mode_per_chapter @ 0x52363
 *
 * Default terrain of the battle cinematics of each chapter, indexed by
 * data_fd2_chapter_current_chapter_id: the BG.DAT (backdrop) and TAI.DAT (terrain
 * platform) resource index used for a flying unit (fd2_check_char_is_flying).
 * The 3 of most chapters is TAI_EMPTY in TAI.DAT: no platform under such a unit.
 * 0 = no default: a flying unit gets the cinematic_terrain of the tile under it, as
 * every other unit does. One exception: in fd2_play_full_combat_cinematic the platform
 * of a flying unit that is not the spotlight unit then stays TAI.DAT 0 (0x28C01).
 * Read by fd2_play_full_combat_cinematic, fd2_play_spell_cast_sequence and
 * fd2_resolve_terrain_for_aoe_targets.
 *
 * In the staff roll after CH30 the chapter id is CH30_ENDING_MAP, so
 * fd2_play_full_combat_cinematic reads the byte behind the table. It has no effect:
 * the scripted terrain replaces it (0x28C1E), and no attack sheet played there has a
 * lead-in scene, the only case that uses the other unit's backdrop. */
const uint8 data_fd2_chapter_combat_cinematic_mode_per_chapter[30] = {
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    3, 3, 3, 3, 3, 3, 3, 3, 0, 0, 0, 3, 0, 0
};

/* 0x525DC-0x52617 (60 bytes) is the initial value of fd2_play_game_ending_cinematic's local arrays top_form, bottom_form and duel_mode. */

/* data_fd2_chapter_intro_portrait_pose_x_column_table @ 0x52635
 *
 * X of the spot of each facility on the town picture, in pixels. Index:
 * chapter_intro_metadata_entry.category * 6 + data_fd2_ui_town_menu_cursor (enum
 * town_menu_option), i.e. one row of six facilities per town picture.
 * data_fd2_chapter_intro_portrait_pose_y_row_table holds the Y at the same index.
 *
 * (x, y) is used in two ways:
 * - fd2_render_chapter_intro_overlay draws the 24x24 sprite of party member 0 with
 *   its top left corner at (x, y) of the battle view, which starts at screen (4, 4)
 *   (0x2D031-0x2D053).
 * - The zoom into a facility (fd2_chapter_transition_with_intro) and back out
 *   (fd2_run_chapter_intro_menu_main, _typeB, _typeC) moves the point of the town
 *   screen that is shown in the middle between the screen centre and (x + 10, y): the
 *   offsets are x - 0x96 and y - 0x64, scaled by frame / 10 (0x2D1EB-0x2D227). */
const uint8 data_fd2_chapter_intro_portrait_pose_x_column_table[18] = {
    29,  41,  59, 154, 182,  10,
    90,  33,  53, 148, 222, 196,
    59,  10,  59, 130, 242, 136
};

/* data_fd2_chapter_intro_portrait_pose_y_row_table @ 0x52647
 *
 * Y of the spot of each facility on the town picture, in pixels; index and use are
 * described at data_fd2_chapter_intro_portrait_pose_x_column_table. */
const uint8 data_fd2_chapter_intro_portrait_pose_y_row_table[18] = {
     46, 109, 163, 139,  65,  10,
     30, 105, 163, 139,  85,   8,
     26, 144, 163, 150,  31,  20
};

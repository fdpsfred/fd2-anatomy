/* strtab.c -- read-only string tables / message string constants for FD2.
 * Each symbol is a NUL-terminated ASCII C string stored as an explicit byte
 * list (byte-exact with FD2.LE); the decoded text appears in the comment. */
#include "fd2.h"

/* data_fd2_string_save_load_oom_msg_load_pbuf @ 0x50004
 *
 * " Out of Memory !!!\n". fd2_load_save_and_init_engine prints it in text mode and exits
 * with code 1 when the buffer for FD2.SAV (SAVE_FILE_SIZE bytes) cannot be allocated.
 * The other three allocations that fail with this text have their own copy of it: see the
 * next three strings. */
const char data_fd2_string_save_load_oom_msg_load_pbuf[20] = {
    0x20, 0x4f, 0x75, 0x74, 0x20, 0x6f, 0x66, 0x20, 0x4d, 0x65,
    0x6d, 0x6f, 0x72, 0x79, 0x20, 0x21, 0x21, 0x21, 0x0a, 0x00
};

/* data_fd2_string_save_load_oom_msg_tile_event @ 0x50023
 *
 * Same text and use as data_fd2_string_save_load_oom_msg_load_pbuf, for the allocation of
 * data_fd2_tile_event_data_table_ptr. */
const char data_fd2_string_save_load_oom_msg_tile_event[20] = {
    0x20, 0x4f, 0x75, 0x74, 0x20, 0x6f, 0x66, 0x20, 0x4d, 0x65,
    0x6d, 0x6f, 0x72, 0x79, 0x20, 0x21, 0x21, 0x21, 0x0a, 0x00
};

/* data_fd2_string_save_load_oom_msg_runtime_char @ 0x50037
 *
 * Same text and use as data_fd2_string_save_load_oom_msg_load_pbuf, for the allocation of
 * data_fd2_battle_runtime_char_array_ptr. */
const char data_fd2_string_save_load_oom_msg_runtime_char[20] = {
    0x20, 0x4f, 0x75, 0x74, 0x20, 0x6f, 0x66, 0x20, 0x4d, 0x65,
    0x6d, 0x6f, 0x72, 0x79, 0x20, 0x21, 0x21, 0x21, 0x0a, 0x00
};

/* data_fd2_string_chapter_battle_oom_msg_runtime_char @ 0x50064
 *
 * Same text as data_fd2_string_save_load_oom_msg_load_pbuf. fd2_load_chapter_battle_data
 * prints it in text mode and exits with code 1 when
 * data_fd2_battle_runtime_char_array_ptr cannot be allocated. */
const char data_fd2_string_chapter_battle_oom_msg_runtime_char[20] = {
    0x20, 0x4f, 0x75, 0x74, 0x20, 0x6f, 0x66, 0x20, 0x4d, 0x65,
    0x6d, 0x6f, 0x72, 0x79, 0x20, 0x21, 0x21, 0x21, 0x0a, 0x00
};

/* data_fd2_string_field_map_fdicon_not_found_err @ 0x50086
 *
 * "\n\n File not found 'FDICON.B24!! \n\n" (the original has no closing quote mark).
 * fd2_load_chapter_battle_data prints it in text mode and exits with code 1 when
 * FDICON.B24 cannot be opened. */
const char data_fd2_string_field_map_fdicon_not_found_err[35] = {
    0x0a, 0x0a, 0x20, 0x46, 0x69, 0x6c, 0x65, 0x20, 0x6e, 0x6f,
    0x74, 0x20, 0x66, 0x6f, 0x75, 0x6e, 0x64, 0x20, 0x27, 0x46,
    0x44, 0x49, 0x43, 0x4f, 0x4e, 0x2e, 0x42, 0x32, 0x34, 0x21,
    0x21, 0x20, 0x0a, 0x0a, 0x00
};

/* data_fd2_string_resource_filename_fdtxt_dat @ 0x51A43
 *
 * "FDTXT.DAT", the game text: the file name argument of fd2_load_dat_resource. Resource
 * FDTXT_ALL_GAME_TEXT is the text used in every chapter, resource chapter_id + 1 the text
 * of one chapter. */
const char data_fd2_string_resource_filename_fdtxt_dat[10] = {
    0x46, 0x44, 0x54, 0x58, 0x54, 0x2e, 0x44, 0x41, 0x54, 0x00
};

/* data_fd2_string_resource_filename_fdother_dat @ 0x51A4D
 *
 * "FDOTHER.DAT", the mixed resources (palettes, sprite sheets, images, sound effect
 * banks): the file name argument of fd2_load_dat_resource. The resource indices are in
 * rsrc.h. */
const char data_fd2_string_resource_filename_fdother_dat[12] = {
    0x46, 0x44, 0x4f, 0x54, 0x48, 0x45, 0x52, 0x2e, 0x44, 0x41,
    0x54, 0x00
};

/* data_fd2_string_resource_filename_fdfield_dat @ 0x51A59
 *
 * "FDFIELD.DAT", the battlefields: the file name argument of fd2_load_dat_resource. Three
 * resources per chapter, see enum fdfield_resource. */
const char data_fd2_string_resource_filename_fdfield_dat[12] = {
    0x46, 0x44, 0x46, 0x49, 0x45, 0x4c, 0x44, 0x2e, 0x44, 0x41,
    0x54, 0x00
};

/* data_fd2_string_resource_filename_fdshap_dat @ 0x51A65
 *
 * "FDSHAP.DAT", the map tile sets: the file name argument of fd2_load_dat_resource. Two
 * resources per tile set, see enum fdshap_resource. The battle and spell cinematics load
 * the tile images again when they return to the map. */
const char data_fd2_string_resource_filename_fdshap_dat[11] = {
    0x46, 0x44, 0x53, 0x48, 0x41, 0x50, 0x2e, 0x44, 0x41, 0x54,
    0x00
};

/* data_fd2_string_resource_filename_dato_dat @ 0x51A70
 *
 * "DATO.DAT", the speaker and status screen portraits: the file name argument of
 * fd2_load_dat_resource. The resource index is the portrait number; for a unit that is
 * runtime_char.form_id. */
const char data_fd2_string_resource_filename_dato_dat[9] = {
    0x44, 0x41, 0x54, 0x4f, 0x2e, 0x44, 0x41, 0x54, 0x00
};

/* data_fd2_string_resource_filename_fdmus_dat @ 0x51A79
 *
 * "FDMUS.DAT", the music: the file name argument of fd2_load_dat_resource. The resource
 * index is the track_id of fd2_set_bgm_track_with_fade, the only user. */
const char data_fd2_string_resource_filename_fdmus_dat[10] = {
    0x46, 0x44, 0x4d, 0x55, 0x53, 0x2e, 0x44, 0x41, 0x54, 0x00
};

/* data_fd2_string_ui_render_decimal_format_template @ 0x51EBF
 *
 * "%0.5d", the sprintf format of fd2_render_decimal_number_to_buffer. The function copies
 * the 6 bytes to its stack and replaces the 5 in the copy with its digit_count
 * (0x18843). */
const char data_fd2_string_ui_render_decimal_format_template[6] = {
    0x25, 0x30, 0x2e, 0x35, 0x64, 0x00
};

/* data_fd2_string_resource_filename_bg_dat @ 0x52381
 *
 * "BG.DAT", the backdrops of the battle and spell cinematics: the file name argument of
 * fd2_load_dat_resource. The resource index is a tile_attribute.cinematic_terrain value or
 * one of enum bg_resource. */
const char data_fd2_string_resource_filename_bg_dat[7] = {
    0x42, 0x47, 0x2e, 0x44, 0x41, 0x54, 0x00
};

/* data_fd2_string_resource_filename_figani_dat @ 0x52388
 *
 * "FIGANI.DAT", the unit pose sheets of the cinematics: the file name argument of
 * fd2_load_dat_resource. FIGANI_SHEETS_PER_FORM resources per runtime_char.form_id, see
 * enum figani_sheet_slot. */
const char data_fd2_string_resource_filename_figani_dat[11] = {
    0x46, 0x49, 0x47, 0x41, 0x4e, 0x49, 0x2e, 0x44, 0x41, 0x54,
    0x00
};

/* data_fd2_string_resource_filename_tai_dat @ 0x52393
 *
 * "TAI.DAT", the terrain platforms drawn in the cinematics under the unit on the right:
 * the file name argument of fd2_load_dat_resource. The resource index is a
 * tile_attribute.cinematic_terrain value, as for BG.DAT, or TAI_EMPTY for no platform. */
const char data_fd2_string_resource_filename_tai_dat[8] = {
    0x54, 0x41, 0x49, 0x2e, 0x44, 0x41, 0x54, 0x00
};

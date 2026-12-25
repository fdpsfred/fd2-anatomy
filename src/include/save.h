#ifndef SAVE_H
#define SAVE_H

#include "common.h"
#include "field.h"   /* chapter_battle_setup, CHAPTER_EVENT_STATE_SIZE */

/* Types, constants, globals and prototypes of the src/save/ subsystem. */

/* FD2.SAV, the save file. Every reader and writer allocates a buffer of
 * SAVE_FILE_SIZE bytes and transfers the whole file in one fread or fwrite;
 * the file is encrypted on disk by fd2_save_crypt_buffer. Its last four
 * bytes hold a uint32 checksum, the sum of all the bytes before it
 * (fd2_save_compute_checksum). */
enum save_file_layout {
    SAVE_FILE_SIZE            = 0x59CB,            /* 22987 bytes: size of FD2.SAV and of the save buffer */
    SAVE_FILE_CHECKSUM_OFFSET = SAVE_FILE_SIZE - 4 /* 0x59C7: offset of the uint32 checksum, the last 4 bytes */
};

/* Chapter byte (slot record +0xA00) of an empty save slot. Without FD2.SAV
 * the slot save and load paths fill the whole save buffer with it; the battle save sets only
 * the four chapter bytes (0x19FCD-0x19FE2) and writes the rest as malloc returned it. */
enum save_slot_state {
    SAVE_SLOT_EMPTY = 0xFF
};

/* Save slots in the save buffer: the record of slot n starts at
 * SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE; its chapter byte
 * (SAVE_SLOT_EMPTY when unused) is at record +0xA00. */
enum save_slot_layout {
    SAVE_SLOT_AREA_OFFSET = 0x312B, /* offset of the first slot record in the save buffer */
    SAVE_SLOT_SIZE        = 0xA28   /* 2600 bytes: one slot record */
};

/* Number of save slots in the save buffer (enum save_slot_layout). */
enum save_slot_count {
    SAVE_SLOT_COUNT = 4
};

/* One save slot of the save buffer, at SAVE_SLOT_AREA_OFFSET +
 * n * SAVE_SLOT_SIZE: the whole party roster followed by the scalar game
 * state that fd2_save_current_state_to_slot stores and
 * fd2_load_state_from_selected_slot restores. */
#pragma pack(1)

typedef struct {
    runtime_char roster[ROSTER_CHAR_CAPACITY]; /* +0x000 copy of the party roster buffer (data_fd2_shared_menu_party_roster_buffer_ptr) */
    uint8  chapter_id;                /* +0xA00 data_fd2_chapter_current_chapter_id (an enum chapter_id value), or SAVE_SLOT_EMPTY */
    uint8  party_member_count;        /* +0xA01 data_fd2_shared_menu_party_member_count */
    int32  party_gold;                /* +0xA02 data_fd2_shared_party_total_gold */
    uint8  terrain_hud_user_enabled;  /* +0xA06 data_fd2_ui_terrain_hud_user_enabled */
    uint8  game_speed_flag;           /* +0xA07 data_fd2_ui_game_speed_flag */
    uint8  bgm_enabled_flag;          /* +0xA08 data_fd2_audio_bgm_enabled_flag */
    uint8  sfx_enabled_flag;          /* +0xA09 data_fd2_audio_sfx_enabled_flag */
    uint8  reserved_a0a[0x1E];        /* +0xA0A never written or read; in the last slot its final 4 bytes are the file checksum (SAVE_FILE_CHECKSUM_OFFSET) */
} save_slot_record;

ASSERT_OFFSET(save_slot_record, roster,                   0x000);
ASSERT_OFFSET(save_slot_record, chapter_id,               0xA00);
ASSERT_OFFSET(save_slot_record, party_member_count,       0xA01);
ASSERT_OFFSET(save_slot_record, party_gold,               0xA02);
ASSERT_OFFSET(save_slot_record, terrain_hud_user_enabled, 0xA06);
ASSERT_OFFSET(save_slot_record, game_speed_flag,          0xA07);
ASSERT_OFFSET(save_slot_record, bgm_enabled_flag,         0xA08);
ASSERT_OFFSET(save_slot_record, sfx_enabled_flag,         0xA09);
ASSERT_OFFSET(save_slot_record, reserved_a0a,             0xA0A);
ASSERT_SIZE(save_slot_record, SAVE_SLOT_SIZE);

#pragma pack()

#pragma pack(1)

/* Scalars of the battle save (save_battle_state.scalars), one byte per
 * global unless noted. */
typedef struct {
    uint8 turn_counter;              /* +0x00  data_fd2_battle_turn_counter */
    uint8 runtime_char_count;        /* +0x01  data_fd2_battle_runtime_char_count: records saved in battle_chars */
    uint8 chapter_id;                /* +0x02  data_fd2_chapter_current_chapter_id; SAVE_SLOT_EMPTY while the battle save was never written */
    uint8 view_window_origin_x;      /* +0x03  data_fd2_battle_view_window_origin_x */
    uint8 view_window_origin_y;      /* +0x04  data_fd2_battle_view_window_origin_y */
    uint8 cursor_world_x;            /* +0x05  data_fd2_battle_cursor_world_x */
    uint8 cursor_world_y;            /* +0x06  data_fd2_battle_cursor_world_y */
    uint8 cursor_screen_x;           /* +0x07  data_fd2_battle_cursor_screen_x, read back zero-extended */
    uint8 cursor_screen_y;           /* +0x08  data_fd2_battle_cursor_screen_y, read back zero-extended; never negative at a save */
    uint8 party_member_count;        /* +0x09  data_fd2_shared_menu_party_member_count */
    int32 party_gold;                /* +0x0A  data_fd2_shared_party_total_gold */
    uint8 game_speed_flag;           /* +0x0E  data_fd2_ui_game_speed_flag */
    uint8 terrain_hud_user_enabled;  /* +0x0F  data_fd2_ui_terrain_hud_user_enabled */
    uint8 bgm_enabled_flag;          /* +0x10  data_fd2_audio_bgm_enabled_flag */
    uint8 sfx_enabled_flag;          /* +0x11  data_fd2_audio_sfx_enabled_flag */
} save_battle_scalars;
ASSERT_OFFSET(save_battle_scalars, turn_counter,             0x00);
ASSERT_OFFSET(save_battle_scalars, runtime_char_count,       0x01);
ASSERT_OFFSET(save_battle_scalars, chapter_id,               0x02);
ASSERT_OFFSET(save_battle_scalars, view_window_origin_x,     0x03);
ASSERT_OFFSET(save_battle_scalars, view_window_origin_y,     0x04);
ASSERT_OFFSET(save_battle_scalars, cursor_world_x,           0x05);
ASSERT_OFFSET(save_battle_scalars, cursor_world_y,           0x06);
ASSERT_OFFSET(save_battle_scalars, cursor_screen_x,          0x07);
ASSERT_OFFSET(save_battle_scalars, cursor_screen_y,          0x08);
ASSERT_OFFSET(save_battle_scalars, party_member_count,       0x09);
ASSERT_OFFSET(save_battle_scalars, party_gold,               0x0A);
ASSERT_OFFSET(save_battle_scalars, game_speed_flag,          0x0E);
ASSERT_OFFSET(save_battle_scalars, terrain_hud_user_enabled, 0x0F);
ASSERT_OFFSET(save_battle_scalars, bgm_enabled_flag,         0x10);
ASSERT_OFFSET(save_battle_scalars, sfx_enabled_flag,         0x11);
ASSERT_SIZE(save_battle_scalars, 0x12);

/* Battle save: the first SAVE_SLOT_AREA_OFFSET bytes of the save buffer.
 * The save command of the field menu (fd2_field_menu_status_save_load_quit_dispatch)
 * writes it; fd2_load_save_and_init_engine reads it back for the TITLE_MENU_LOAD_BATTLE_SAVE
 * choice, which fd2_title_attract_and_main_menu offers only when scalars.chapter_id is not
 * SAVE_SLOT_EMPTY, and for the load command of the field menu, which does not check it. */
typedef struct {
    chapter_battle_setup battle_setup;               /* +0x0000  *data_fd2_chapter_battle_setup_ptr */
    runtime_char roster[ROSTER_CHAR_CAPACITY];       /* +0x08A3  party roster buffer (data_fd2_shared_menu_party_roster_buffer_ptr) */
    runtime_char battle_chars[BATTLE_CHAR_CAPACITY]; /* +0x12A3  battle array; scalars.runtime_char_count records are saved */
    uint8 chapter_event_state[CHAPTER_EVENT_STATE_SIZE];   /* +0x30A3  data_fd2_chapter_event_state_ptr */
    save_battle_scalars scalars;                     /* +0x30C3 */
    uint8 reserved_30d5[0x56];                       /* +0x30D5  no field access, up to the first slot record */
} save_battle_state;
ASSERT_OFFSET(save_battle_state, battle_setup,     0x0000);
ASSERT_OFFSET(save_battle_state, roster,           0x08A3);
ASSERT_OFFSET(save_battle_state, battle_chars,     0x12A3);
ASSERT_OFFSET(save_battle_state, chapter_event_state, 0x30A3);
ASSERT_OFFSET(save_battle_state, scalars,          0x30C3);
ASSERT_OFFSET(save_battle_state, reserved_30d5,    0x30D5);
ASSERT_SIZE(save_battle_state, 0x312B);

#pragma pack()

/* ---- src/save/save.c ---- */
void fd2_battle_reset_tile_transient_state(uint32 tile_map);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_battle_reset_tile_transient_state modify [eax ebx ecx edx];
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size);
/* The original body leaves the sum in EBX without restoring it: callers must not keep a value
   there (ADR 0001; both versions in save/save.c). */
#pragma aux fd2_save_compute_checksum modify [eax ebx ecx edx];
void fd2_save_runtime_char_to_template(void);
void fd2_save_crypt_buffer(uint32 buf, uint32 size);
#pragma aux fd2_save_crypt_buffer modify [eax ebx ecx edx];
int /* enum menu_select_result */ fd2_save_slot_selector_ui(uint32 sav_decrypted_buf, uint32 use_dialog_blink_wait);
void fd2_save_current_state_to_slot(uint32 use_dialog_blink_wait);
void fd2_load_state_from_selected_slot(void);

#endif /* SAVE_H */

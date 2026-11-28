#ifndef FIELD_H
#define FIELD_H

#include "common.h"
#include "table.h"   /* chapter_intro_metadata_entry */

/* Types, constants, globals and prototypes of the src/field/ subsystem. */

/* Conditions fd2_chapter_16_end checks before 蜜蒂 joins the party. */
enum ch16_mitti_recruit_rule {
    CH16_MITTI_RECRUIT_MIN_HP_MAX = 0x140, /* 320: runtime_char.hp_max of the first unit of the runtime char array must be at least this */
    CH16_MITTI_RECRUIT_MAX_TURN   = 0x12,  /* 18: data_fd2_battle_turn_counter must not exceed this */
    CH16_MITTI_RECRUIT_MAX_DEAD   = 4      /* number of dead subordinates among runtime chars 0x42-0x49 must not exceed this */
};

/* Condition fd2_chapter_20_end checks before 達克塞 joins the party. */
enum ch20_dakse_recruit_rule {
    CH20_DAKSE_RECRUIT_MAX_TURN = 0xF /* 15: data_fd2_battle_turn_counter must not exceed this */
};

/* Condition fd2_chapter_23_end checks before 羅德曼 joins the party (reached
 * only when 蜜蒂 is not in the roster). */
enum ch23_rodman_recruit_rule {
    CH23_RODMAN_RECRUIT_TURN_LIMIT = 0xF /* 15: data_fd2_battle_turn_counter must be below this */
};

/* Buffer pointed to by data_fd2_field_map_tile_event_consumed_flags_ptr:
 * per-chapter event state bytes, cleared when a chapter starts and kept in the
 * save file. */
enum tile_event_flags_layout {
    TILE_EVENT_FLAGS_SIZE = 0x20 /* bytes */
};

/* data_fd2_chapter_pending_event_handler_idx while no tile event is pending;
 * otherwise it holds an index into data_fd2_chapter_event_handler_table. */
enum chapter_event_handler_idx {
    CHAPTER_EVENT_HANDLER_NONE = 0xFF
};

/* Chapter battle setup: FDFIELD.DAT resource chapter * 3 + 1, pointed to by
 * data_fd2_tile_event_data_table_ptr (a save game restores the same block). */
enum chapter_battle_setup_const {
    CHAPTER_TURN_EVENT_COUNT      = 16,  /* entries of chapter_battle_setup.turn_events */
    CHAPTER_TILE_EVENT_COUNT      = 16,  /* entries of step_events and of pickups */
    CHAPTER_SPAWN_RECORD_CAPACITY = 80   /* entries of spawn_records the block has room for */
};

#pragma pack(1)

typedef struct {
    uint8 turn;          /* +0  turn the event fires on (equal to data_fd2_battle_turn_counter); the shipped data also holds 0xFF here, which the code compares like any other turn */
    uint8 handler_idx;   /* +1  index into data_fd2_battle_ai_post_action_consequence_table */
    uint8 phase;         /* +2  phase argument of fd2_fire_chapter_turn_events_for_phase it fires in: the team whose turn starts next */ /* enum team */
} chapter_turn_event;

ASSERT_OFFSET(chapter_turn_event, turn,        0x00);
ASSERT_OFFSET(chapter_turn_event, handler_idx, 0x01);
ASSERT_OFFSET(chapter_turn_event, phase,       0x02);
ASSERT_SIZE(chapter_turn_event, 3);

typedef struct {
    uint8 handler_idx;   /* +0  index into data_fd2_battle_ai_post_action_consequence_table, 0xFF = none */
    uint8 trigger;       /* +1  matched against the third argument of fd2_check_tile_event_post_action */ /* enum tile_event_trigger */
} tile_step_event;

ASSERT_OFFSET(tile_step_event, handler_idx, 0x00);
ASSERT_OFFSET(tile_step_event, trigger,     0x01);
ASSERT_SIZE(tile_step_event, 2);

/* Values of tile_step_event.trigger and of the third argument of
 * fd2_check_tile_event_post_action: how the unit reached the event tile. */
enum tile_event_trigger {
    TILE_EVENT_TRIGGER_STEP_ON = 0,  /* the unit walked onto the tile (every fd2_walk_step_*) */
    TILE_EVENT_TRIGGER_ACTION  = 1   /* the unit finished an action standing on the tile */
};

typedef struct {
    uint8 team;            /* +0x00 */ /* enum team */
    uint8 char_id;         /* +0x01 */ /* enum char_id */
    uint8 ai_tile_event;   /* +0x02  copied to runtime_char.ai_tile_event */
    uint8 reserved_03;     /* +0x03  never read */
    uint8 level;           /* +0x04 */
    uint8 item_ids[INVENTORY_SLOT_COUNT];  /* +0x05  item_id per inventory slot, 0xFF = empty; item_ids[0] = 0xFF moves item_ids[1] into slot 0 */
    uint8 spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1];  /* +0x0D  first bytes of runtime_char.spells_known_bitmap */
    uint8 ai_class;        /* +0x11 */ /* enum ai_class */
    uint8 ai_param1;       /* +0x12 */
    uint8 ai_param2;       /* +0x13 */
    uint8 reserved_14;     /* +0x14  never read */
    uint8 spawn_group;     /* +0x15  fd2_load_chapter_portraits_and_dump_tmp places the records whose group equals its argument */
    drop_record drop;      /* +0x16  copied to runtime_char.drop */
    uint8 reserved_19;     /* +0x19  never read */
} char_spawn_record;

ASSERT_OFFSET(char_spawn_record, team,                0x00);
ASSERT_OFFSET(char_spawn_record, char_id,             0x01);
ASSERT_OFFSET(char_spawn_record, ai_tile_event,       0x02);
ASSERT_OFFSET(char_spawn_record, reserved_03,         0x03);
ASSERT_OFFSET(char_spawn_record, level,               0x04);
ASSERT_OFFSET(char_spawn_record, item_ids,            0x05);
ASSERT_OFFSET(char_spawn_record, spells_known_bitmap, 0x0D);
ASSERT_OFFSET(char_spawn_record, ai_class,            0x11);
ASSERT_OFFSET(char_spawn_record, ai_param1,           0x12);
ASSERT_OFFSET(char_spawn_record, ai_param2,           0x13);
ASSERT_OFFSET(char_spawn_record, reserved_14,         0x14);
ASSERT_OFFSET(char_spawn_record, spawn_group,         0x15);
ASSERT_OFFSET(char_spawn_record, drop,                0x16);
ASSERT_OFFSET(char_spawn_record, reserved_19,         0x19);
ASSERT_SIZE(char_spawn_record, 0x1A);

typedef struct {
    uint8 tile_set_id;          /* +0x00  FDSHAP.DAT resources tile_set_id * 2 (tile images) and * 2 + 1 (tile attributes) */
    uint8 party_slot_count;     /* +0x01  player units placed at the chapter start */
    uint8 spawn_record_count;   /* +0x02  used entries of spawn_records */
    chapter_turn_event turn_events[CHAPTER_TURN_EVENT_COUNT];  /* +0x03 */
    tile_step_event    step_events[CHAPTER_TILE_EVENT_COUNT];  /* +0x33  indexed by tile event number - 1 */
    drop_record        pickups[CHAPTER_TILE_EVENT_COUNT];      /* +0x53  indexed by tile event number; kind other than DROP_ITEM / DROP_GOLD runs param as an event handler */
    char_spawn_record  spawn_records[CHAPTER_SPAWN_RECORD_CAPACITY];  /* +0x83 */
} chapter_battle_setup;

ASSERT_OFFSET(chapter_battle_setup, tile_set_id,        0x00);
ASSERT_OFFSET(chapter_battle_setup, party_slot_count,   0x01);
ASSERT_OFFSET(chapter_battle_setup, spawn_record_count, 0x02);
ASSERT_OFFSET(chapter_battle_setup, turn_events,        0x03);
ASSERT_OFFSET(chapter_battle_setup, step_events,        0x33);
ASSERT_OFFSET(chapter_battle_setup, pickups,            0x53);
ASSERT_OFFSET(chapter_battle_setup, spawn_records,      0x83);
ASSERT_SIZE(chapter_battle_setup, 0x8A3);

#pragma pack()

/* Palette index fd2_chapter_22_end and fd2_chapter_27_end fill the whole
 * screen with just before fading the palette to black. */
enum chapter_end_flash {
    CHAPTER_END_FLASH_COLOR = 0xFF
};

/* fd2_setup_chars_and_camera_for_intro extra_char_idx value that places no
 * extra char; char slot 0 therefore can never be the extra char. */
enum intro_extra_char {
    INTRO_NO_EXTRA_CHAR = 0
};

/* Byte stream of a cutscene script (fd2_get_cutscene_event_script), read by
 * fd2_cutscene_event_trigger: a group count byte, then per group a header of
 * a mode byte (enum cutscene_group_mode) and a pair count byte, followed by
 * that many pairs of a runtime_char index and a facing (enum facing). */
enum cutscene_script_layout {
    CUTSCENE_SCRIPT_HEADER_SIZE = 1,  /* group count byte */
    CUTSCENE_GROUP_HEADER_SIZE  = 2,  /* mode byte, pair count byte */
    CUTSCENE_PAIR_SIZE          = 2   /* runtime_char index byte, facing byte */
};

/* Mode byte of a cutscene script group. Bit 7 clear: the whole byte is the
 * number of tiles the chars of the group walk. Bit 7 set: no walking; the
 * low 7 bits are 0 for one redraw with the chars lifted and turned, or else
 * the number of frames to hold after turning them. */
enum cutscene_group_mode {
    CUTSCENE_GROUP_NO_WALK     = 0x80,  /* bit 7 set: no walking; the low bits pick lift (0) or face and hold */
    CUTSCENE_GROUP_FRAMES_MASK = 0x7F   /* low 7 bits: frames to hold after turning (0 = lifted redraw) */
};

/* Lifted redraw of fd2_cutscene_event_trigger: the chars of the group are
 * painted this many rows higher in the work area. */
enum cutscene_lift {
    CUTSCENE_LIFT_ROWS = 12  /* rows the named chars are painted higher in the lifted redraw */
};

/* Debug key G of the town menu (fd2_chapter_transition_menu) plays the next
 * FDMUS.DAT track, wrapping after this many. */
enum town_debug_bgm {
    TOWN_DEBUG_BGM_TRACK_COUNT = 10  /* the town menu debug key G cycles FDMUS.DAT tracks 0..9 */
};

/* ---- globals ---- */
extern int32 data_fd2_chapter_current_chapter_id;                       /* enum chapter_id */ /* 0x53C03 */
extern uint32 data_fd2_chapter_cutscene_event_state;                    /* 0x53AFB */

/* ch20 end-scene char position tables (private to fd2_chapter_20_end) */
extern const uint8 data_fd2_chapter_ch20_end_scene1_char_pos_x_table[16];  /* 0x521F6 */
extern const uint8 data_fd2_chapter_ch20_end_scene1_char_pos_y_table[16];  /* 0x52206 */
extern const uint8 data_fd2_chapter_ch20_end_scene2_char_pos_x_table[9];   /* 0x52216 */
extern const uint8 data_fd2_chapter_ch20_end_scene2_char_pos_y_table[9];   /* 0x5221F */

/* ch21 end-scene char tables (private to fd2_chapter_21_end); 25-byte tables
 * (one byte per char slot, slots 0..0x18), copied onto stack before the camera/intro setup */
extern const uint8 data_fd2_chapter_ch21_end_scene_char_pos_x_table[25];   /* 0x52228 */
extern const uint8 data_fd2_chapter_ch21_end_scene_char_pos_y_table[25];   /* 0x52241 */
extern const uint8 data_fd2_chapter_ch21_end_scene_char_facing_table[25];  /* enum facing */ /* 0x5225A */

/* ch22 end-scene char tables (private to fd2_chapter_22_end); 16-byte tables
 * (one byte per char slot, slots 0..0xF), copied onto stack as 4 dwords
 * before fd2_setup_chars_and_camera_for_intro indexes them by char slot */
extern const uint8 data_fd2_chapter_ch22_end_scene_char_pos_x_table[16];   /* 0x52273 */
extern const uint8 data_fd2_chapter_ch22_end_scene_char_pos_y_table[16];   /* 0x52283 */
extern const uint8 data_fd2_chapter_ch22_end_scene_char_facing_table[16];  /* enum facing */ /* 0x52293 */

/* ch23 end-scene char tables (private to fd2_chapter_23_end); 17-byte extent
 * (one byte per char slot, slots 0..0x10), copied onto stack as 4 dwords + 1
 * byte before fd2_setup_chars_and_camera_for_intro indexes them by char slot */
extern const uint8 data_fd2_chapter_ch23_end_scene_char_pos_x_table[17];   /* 0x522A3 */
extern const uint8 data_fd2_chapter_ch23_end_scene_char_pos_y_table[17];   /* 0x522B4 */
extern const uint8 data_fd2_chapter_ch23_end_scene_char_facing_table[17];  /* enum facing */ /* 0x522C5 */

/* ch26 end-scene char tables (private to fd2_chapter_26_end); 16-byte tables
 * (one byte per char slot), copied onto stack as 4 dwords before
 * fd2_setup_chars_and_camera_for_intro indexes them by char slot */
extern const uint8 data_fd2_chapter_ch26_end_scene_char_pos_x_table[16];   /* 0x522D6 */
extern const uint8 data_fd2_chapter_ch26_end_scene_char_pos_y_table[16];   /* 0x522E6 */
extern const uint8 data_fd2_chapter_ch26_end_scene_char_facing_table[16];  /* enum facing */ /* 0x522F6 */

/* ch27 end-scene char tables (private to fd2_chapter_27_end); two 16-byte
 * tables (one byte per char slot, slots 0..15), copied onto stack as 4 dwords
 * before fd2_setup_chars_and_camera_for_intro indexes them by char slot. The
 * trailing byte is a one-element char index array (value 1) copied to the
 * stack and handed by address to fd2_animate_status_effect_overlay_flicker,
 * which uses it to select the runtime_char whose status overlay flickers. */
extern const uint8 data_fd2_chapter_ch27_end_scene_char_pos_x_table[16];   /* 0x52306 */
extern const uint8 data_fd2_chapter_ch27_end_scene_char_pos_y_table[16];   /* 0x52316 */
extern const uint8 data_fd2_chapter_ch27_end_scene_bad_path_status_flicker_char_idx;         /* 0x52326 */

/* ch30 end-scene char tables (private to fd2_chapter_30_end); three 20-byte
 * tables (one byte per char slot, slots 0..0x13), copied onto stack as 5 dwords
 * each before fd2_setup_chars_and_camera_for_intro indexes them by char slot */
extern const uint8 data_fd2_chapter_ch30_end_scene_char_pos_x_table[20];   /* 0x52327 */
extern const uint8 data_fd2_chapter_ch30_end_scene_char_pos_y_table[20];   /* 0x5233B */
extern const uint8 data_fd2_chapter_ch30_end_scene_char_facing_table[20];  /* enum facing */ /* 0x5234F */

/* chapter 3 end recruit-scene char placement tables */
extern const uint8 data_fd2_chapter_ch03_end_scene_char_pos_x_table[7];      /* 0x520BA  7 chars X */
extern const uint8 data_fd2_chapter_ch03_end_scene_char_pos_y_table[7];   /* 0x520C1  7 chars Y */
extern const uint8 data_fd2_chapter_ch03_end_scene_char_facing_table[7];     /* enum facing */ /* 0x520C8  7 chars facing */

/* chapter 5 end recruit-scene char placement tables */
extern const uint8 data_fd2_chapter_ch05_end_scene_char_pos_x_table[7]; /* 0x520CF  7 chars X */
extern const uint8 data_fd2_chapter_ch05_end_scene_char_pos_y_table[7]; /* 0x520D6  7 chars Y */
extern const uint8 data_fd2_chapter_ch05_end_scene_char_facing_table[7]; /* enum facing */ /* 0x520DD  7 chars facing */

/* chapter 7 end recruit-scene char placement tables */
extern const uint8 data_fd2_chapter_ch07_end_scene_char_pos_x_table[9];      /* 0x520E4  9 chars X */
extern const uint8 data_fd2_chapter_ch07_end_scene_char_pos_y_table[9];      /* 0x520ED  9 chars Y */
extern const uint8 data_fd2_chapter_ch07_end_scene_char_facing_table[9]; /* enum facing */ /* 0x520F6  9 chars facing */

/* chapter 8 end recruit-scene char placement tables; facing is an inline
 * fixed value (2), so there is no facing table */
extern const uint8 data_fd2_chapter_ch08_end_scene_char_pos_x_table[10]; /* 0x520FF  10 chars X */
extern const uint8 data_fd2_chapter_ch08_end_scene_char_pos_y_table[10];   /* 0x52109  10 chars Y */

/* chapter 10 end scene char placement tables; facing is an inline fixed
 * value (2), so there is no facing table */
extern const uint8 data_fd2_chapter_ch10_end_scene_char_pos_x_table[11]; /* 0x52113  11 chars X */
extern const uint8 data_fd2_chapter_ch10_end_scene_char_pos_y_table[11]; /* 0x5211E  11 chars Y */

/* chapter 12 end scene char placement tables */
extern const uint8 data_fd2_chapter_ch12_end_scene_char_pos_x_table[14];  /* 0x52129  14 chars X */
extern const uint8 data_fd2_chapter_ch12_end_scene_char_pos_y_table[14];  /* 0x52137  14 chars Y */
extern const uint8 data_fd2_chapter_ch12_end_scene_char_facing_table[14]; /* enum facing */ /* 0x52145  14 chars facing */

/* chapter 14 end scene char placement tables */
extern const uint8 data_fd2_chapter_ch14_end_scene_char_pos_x_table[16];     /* 0x52153  16 chars X */
extern const uint8 data_fd2_chapter_ch14_end_scene_char_pos_y_table[16];     /* 0x52163  16 chars Y */
extern const uint8 data_fd2_chapter_ch14_end_scene_char_facing_table[16];    /* enum facing */ /* 0x52173  16 chars facing */

/* chapter 16 end scene char placement tables */
extern const uint8 data_fd2_chapter_ch16_end_scene_char_pos_x_table[16];     /* 0x52183  16 chars X */
extern const uint8 data_fd2_chapter_ch16_end_scene_char_pos_y_table[16];     /* 0x52193  16 chars Y */

/* chapter 17 end scene char placement tables */
extern const uint8 data_fd2_chapter_ch17_end_scene_char_pos_x_table[16];     /* 0x521A3  16 chars X */
extern const uint8 data_fd2_chapter_ch17_end_scene_char_pos_y_table[16];     /* 0x521B3  16 chars Y */

/* chapter 18 end scene char placement tables */
extern const uint8 data_fd2_chapter_ch18_end_scene_char_pos_x_table[17];     /* 0x521C3  17 chars X */
extern const uint8 data_fd2_chapter_ch18_end_scene_char_pos_y_table[17];     /* 0x521D4  17 chars Y */
extern const uint8 data_fd2_chapter_ch18_end_scene_char_facing_table[17];    /* enum facing */ /* 0x521E5  17 chars facing */

extern chapter_battle_setup *data_fd2_tile_event_data_table_ptr;          /* 0x53A55 */
extern int16 *data_fd2_current_chapter_text_ptr;                                     /* 0x53A79  current chapter's FDTXT.DAT text resource (16-bit words) */

extern uint8  data_fd2_chapter_init_phase_flag;                         /* 0x53AFA */

/* per-chapter transition tables. The category table is indexed by chapter id
 * (0..29): nonzero = the chapter has no chapter-intro (town) menu (chapter
 * ids 22..24 and 27..29, i.e. CH23..CH25 and CH28..CH30). The intro panel
 * resource idx is selected by the chapter-intro category byte (metadata[0]). */
extern const uint8 data_fd2_chapter_per_chapter_category_table[30];                  /* 0x526B9 */
extern const uint8  data_fd2_chapter_intro_panel_resource_idx_per_metadata_category_table[3]; /* 0x526D7 */

extern uint8 *data_fd2_chapter_intro_menu_overlay_buf_ptr;              /* 0x5413B */
extern const chapter_intro_metadata_entry *data_fd2_chapter_intro_active_metadata_entry_ptr; /* 0x54137  metadata entry of the current chapter's town */

/* One drop_record each, handed as a one-entry array to
 * fd2_process_battle_drop_entries by chapter-event handlers 0x27, 0x29, 0x33
 * and 0x37; each is read only by its own handler. */
extern const drop_record data_fd2_chapter_event_handler_27_drop_entry_inline; /* 0x52742  DROP_ITEM, item 0xD3 光之眼 */
extern const drop_record data_fd2_chapter_event_handler_29_drop_entry_inline; /* 0x52745  DROP_ITEM, item 0xD5 冰之眼 */
extern const drop_record data_fd2_chapter_event_handler_33_drop_entry_inline; /* 0x52748  DROP_ITEM, item 0x65 傳送法杖 */
extern const drop_record data_fd2_chapter_event_handler_37_drop_entry_inline; /* 0x5274B  DROP_ITEM, item 0x0B 炎龍劍 */
/* The 5 item ids chapter-event handler 0x3a picks from by terrain class;
 * read only by that handler. */
extern const uint8 data_fd2_chapter_event_handler_3a_pickup_item_id_table_inline[5]; /* 0x5274E */

extern uint8 *data_fd2_field_map_tile_event_consumed_flags_ptr;         /* 0x53AD5 */

extern void (*const data_fd2_chapter_init_handler_table[30])(void);     /* 0x51D71 */
extern void (*const data_fd2_chapter_end_handler_table[30])(void);      /* 0x51DE9 */
extern void (*const data_fd2_chapter_post_action_handler_table[30])(uint32);  /* 0x51B19 */
extern void (*const data_fd2_chapter_event_handler_table[90])(uint32); /* 0x51B91 */
extern uint32 data_fd2_chapter_pending_event_handler_idx;        /* 0x51A8F */

/* ---- src/field/chend1.c ---- */
void fd2_chapter_01_end(void);
void fd2_chapter_02_end(void);
void fd2_chapter_03_end(void);
void fd2_chapter_04_end(void);
void fd2_chapter_05_end(void);
void fd2_chapter_06_end(void);
void fd2_chapter_07_end(void);
void fd2_chapter_08_end(void);
void fd2_chapter_09_end(void);
void fd2_chapter_10_end(void);
void fd2_chapter_11_end(void);
void fd2_chapter_12_end(void);
void fd2_chapter_13_end(void);
void fd2_chapter_14_end(void);
void fd2_chapter_15_end(void);
void fd2_chapter_16_end(void);
void fd2_chapter_17_end(void);
void fd2_chapter_18_end(void);
void fd2_chapter_19_end(void);

/* ---- src/field/chend2.c ---- */
void fd2_chapter_20_end(void);
void fd2_chapter_21_end(void);
void fd2_chapter_22_end(void);
void fd2_chapter_23_end(void);
void fd2_chapter_24_end(void);
void fd2_chapter_25_end(void);
void fd2_chapter_26_end(void);
void fd2_chapter_27_end(void);
void fd2_chapter_28_end(void);
void fd2_chapter_29_end(void);
void fd2_chapter_30_end(void);

/* ---- src/field/chevt1.c ---- */
void fd2_chapter_event_handler_00__ch1_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_01__ch1_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_02__ch1_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_03__ch1_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_04__ch1_hawate_berserk(uint32 event_arg);
void fd2_chapter_event_handler_06__ch2_reinforcement(uint32 event_arg);
void fd2_chapter_event_handler_07__ch13_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_08__ch13_first_time(uint32 stepping_char_id);
void fd2_chapter_event_handler_09__ch3_char_cond(uint32 event_arg);
void fd2_chapter_event_handler_0a__ch14_first_time(uint32 event_arg);
void fd2_chapter_event_handler_0b__ch4_dialog(uint32 event_arg);
void fd2_chapter_event_handler_0c__ch4_orc_flee(uint32 event_arg);
void fd2_chapter_event_handler_0d__ch15_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_0e__ch5_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_0f__ch5_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_10__ch5_dialog(uint32 event_arg);
void fd2_chapter_event_handler_11__ch5_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_12__ch15_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_13__ch5_boss_defeat(uint32 event_arg);
void fd2_chapter_event_handler_14__ch6_dialog(uint32 event_arg);
void fd2_chapter_event_handler_15__ch6_char_cond(uint32 event_arg);
void fd2_chapter_event_handler_16__ch6_char_cond(uint32 event_arg);
void fd2_chapter_event_handler_17__ch6_captain_defeat(uint32 event_arg);
void fd2_chapter_event_handler_18__ch7_captain_defeat(uint32 event_arg);
void fd2_show_chapter_intro_text_dialog_mode_3(void);
void fd2_chapter_event_handler_19__ch7_first_time(uint32 event_arg);
void fd2_chapter_event_handler_1a__ch7_char_cond(uint32 stepping_char_id);
void fd2_chapter_event_handler_1b__ch8_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_1c__ch8_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_1d__ch8_captain_defeat(uint32 event_arg);
void fd2_chapter_event_handler_1e__ch9_laiting_defeat(uint32 event_arg);
void fd2_chapter_event_handler_1f__ch9_reinforcement(uint32 event_arg);
void fd2_chapter_event_handler_20__ch10_dialog(uint32 event_arg);
void fd2_chapter_event_handler_21__ch10_dialog_with_state(uint32 event_arg);
void fd2_show_chapter_dialog_with_portrait_set_1(void);
void fd2_chapter_event_handler_05__ch13_thunk(uint32 event_arg);
void fd2_chapter_event_handler_22__ch10_boss_defeat(uint32 event_arg);
void fd2_chapter_event_handler_23__ch12_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_24__ch12_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_25__ch12_orc_leader_defeat(uint32 event_arg);
void fd2_chapter_event_handler_26__ch15_dialog(uint32 event_arg);
void fd2_chapter_event_handler_27__ch15_eye_gem_drop(uint32 stepping_char_id);
void fd2_chapter_event_handler_28__ch17_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_29__ch17_eye_gem_drop(uint32 stepping_char_id);
void fd2_chapter_event_handler_2a__ch18_dialog(uint32 event_arg);
void fd2_chapter_event_handler_2b__ch18_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_2c__ch19_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_2d__ch19_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_2e__ch19_reinforcement(uint32 event_arg);

/* ---- src/field/chevt2.c ---- */
void fd2_chapter_event_handler_2f__ch21_turn_gated(uint32 event_arg);
void fd2_chapter_event_handler_30__ch21_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_31__ch22_turn_gated(uint32 event_arg);
void fd2_chapter_event_handler_32__ch22_sara_recruit(uint32 event_arg);
void fd2_chapter_event_handler_33__ch22_teleport_staff_drop(uint32 stepping_char_id);
void fd2_chapter_event_handler_34__ch23_portrait_cutscene(uint32 event_arg);
void fd2_chapter_event_handler_35__ch23_mech_boss_defeat(uint32 event_arg);
void fd2_chapter_event_handler_36__ch24_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_37__ch25_first_time(uint32 event_arg);
void fd2_chapter_event_handler_38__ch25_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_39__ch26_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_3a__ch26_pickup(uint32 stepping_char_id);
void fd2_chapter_event_handler_3b__ch26_ai_ctrl(uint32 stepping_char_id);
void fd2_chapter_event_handler_3c__ch26_ai_ctrl(uint32 stepping_char_id);
void fd2_chapter_event_handler_3d__ch26_wode_recruit(uint32 stepping_char_id);
void fd2_chapter_event_handler_3e__ch27_dyn_turn_event(uint32 event_arg);
void fd2_chapter_event_handler_3f__ch27_portrait_cutscene(uint32 event_arg);
void fd2_chapter_event_handler_40__ch27_mech_defeat_seq(uint32 event_arg);
void fd2_chapter_event_handler_41__ch28_dyn_turn_event(uint32 event_arg);
void fd2_chapter_event_handler_42__ch28_dialog_only(uint32 event_arg);
void fd2_chapter_event_handler_43__ch28_arm_turn_event(uint32 event_arg);
void fd2_chapter_event_handler_44__ch28_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_45__ch28_dyn_turn_event(uint32 stepping_char_id);
void fd2_chapter_event_handler_46__ch28_dialog_with_state(uint32 event_arg);
void fd2_chapter_event_handler_47__ch28_mech_defeat_seq(uint32 event_arg);
void fd2_chapter_event_handler_48__ch29_portrait_cutscene(uint32 event_arg);
void fd2_chapter_event_handler_49__ch29_dragon_down_1(uint32 event_arg);
void fd2_chapter_event_handler_4a__ch29_dyn_turn_event(uint32 event_arg);
void fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger(uint32 stepping_char_id);
void fd2_chapter_event_handler_4c__ch29_major_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_4d__ch29_dragon_down_2(uint32 event_arg);
void fd2_chapter_event_handler_4e__ch29_dragon_down_3(uint32 event_arg);
void fd2_chapter_event_handler_4f__ch29_dyn_turn_event(uint32 event_arg);
void fd2_chapter_event_handler_50__ch30_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_51__ch30_boss_defeat_pump(uint32 event_arg);
void fd2_chapter_event_handler_52__ch30_major_cinematic(uint32 event_arg);
void fd2_chapter_event_handler_53__ch30_final_boss_defeat(uint32 event_arg);
void fd2_chapter_event_handler_54__ch27_ai_ctrl(uint32 event_arg);
void fd2_chapter_event_handler_55__unref_sentinel(uint32 event_arg);
void fd2_chapter_event_handler_56__unref_sentinel(uint32 event_arg);
void fd2_chapter_event_handler_57__unref_sentinel(uint32 event_arg);
void fd2_chapter_event_handler_58__unref_sentinel(uint32 event_arg);
void fd2_chapter_event_handler_59__unref_sentinel(uint32 event_arg);
void fd2_cinematic_chapter_portrait_dump_with_white_flash(uint32 target_tile_x, uint32 target_tile_y, uint32 portrait_set_id);
void fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash(uint32 target_tile_x, uint32 target_tile_y, uint32 chapter_id);

/* ---- src/field/chinit.c ---- */
void fd2_chapter_01_init(void);
void fd2_chapter_02_init(void);
void fd2_chapter_03_init(void);
void fd2_chapter_04_init(void);
void fd2_chapter_05_init(void);
void fd2_chapter_06_init(void);
void fd2_chapter_07_init(void);
void fd2_chapter_08_init(void);
void fd2_chapter_09_init(void);
void fd2_chapter_10_init(void);
void fd2_chapter_11_init(void);
void fd2_chapter_12_init(void);
void fd2_chapter_13_init(void);
void fd2_chapter_14_init(void);
void fd2_chapter_15_init(void);
void fd2_chapter_16_init(void);
void fd2_chapter_17_init(void);
void fd2_chapter_18_init(void);
void fd2_chapter_19_20_21_init_shared(void);
void fd2_chapter_22_init(void);
void fd2_chapter_23_init(void);
void fd2_chapter_24_init(void);
void fd2_chapter_25_init(void);
void fd2_chapter_26_init(void);
void fd2_chapter_27_init(void);
void fd2_chapter_28_init(void);
void fd2_chapter_29_init(void);
void fd2_chapter_30_init(void);

/* ---- src/field/chpost.c ---- */
void fd2_chapter_02_post_action(uint32 event_arg);
void fd2_chapter_10_post_action(uint32 event_arg);
void fd2_chapter_12_post_action(uint32 event_arg);
void fd2_chapter_13_post_action(uint32 event_arg);
void fd2_chapter_15_post_action(uint32 event_arg);
void fd2_chapter_16_post_action(uint32 event_arg);
void fd2_chapter_17_post_action(uint32 event_arg);
void fd2_chapter_18_post_action(uint32 event_arg);
void fd2_chapter_19_post_action(uint32 event_arg);
void fd2_chapter_20_post_action(uint32 event_arg);
void fd2_chapter_21_post_action(uint32 event_arg);
void fd2_chapter_22_27_28_post_action_shared(uint32 event_arg);
void fd2_chapter_23_post_action(uint32 event_arg);
void fd2_chapter_25_post_action(uint32 event_arg);
void fd2_chapter_26_post_action(uint32 event_arg);
void fd2_chapter_29_post_action(uint32 event_arg);
void fd2_chapter_30_post_action(uint32 event_arg);

/* ---- src/field/chtrans.c ---- */
void fd2_cutscene_event_trigger(uint32 event_id);
void fd2_setup_chars_and_camera_for_intro(uint32 pX_byte_array,
                                          uint32 pY_byte_array,
                                          uint32 sprite_facing_fixed_or_array,
                                          int char_start, int char_end,
                                          uint32 extra_char_idx,
                                          int extra_x, int extra_y,
                                          int extra_facing,
                                          int origin_x, int origin_y);
int fd2_chapter_transition_menu(void);
int fd2_chapter_transition_with_intro(void);

#endif /* FIELD_H */

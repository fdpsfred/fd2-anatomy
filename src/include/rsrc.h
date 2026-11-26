#ifndef RSRC_H
#define RSRC_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/rsrc/ subsystem. */

/* Sprite cache filled by fd2_load_portrait_to_cache: the buffer starts with
 * a table of 4-byte offsets, PORTRAIT_CACHE_SLOT_FRAME_COUNT per cache slot,
 * each counted from the start of the buffer to one RLE sprite; the sprite
 * data of the cached slots follows the table. */
enum portrait_sprite_cache_layout {
    PORTRAIT_CACHE_SLOT_FRAME_COUNT  = 12,  /* sprites per cache slot */
    PORTRAIT_CACHE_SLOT_CAPACITY     = 40,  /* slots the offset table has room for */
    PORTRAIT_CACHE_OFFSET_TABLE_SIZE = PORTRAIT_CACHE_SLOT_CAPACITY * PORTRAIT_CACHE_SLOT_FRAME_COUNT * sizeof(int32)  /* 0x780: also where the sprite data starts */
};

/* Spawn position table: FDFIELD.DAT resource chapter * 3 + 2, pointed to by
 * data_fd2_chapter_char_spawn_pos_table while a chapter places its units.
 * positions[i] is the place of spawn record i; the player units follow at
 * positions[spawn_record_count + k]. */
#pragma pack(1)

typedef struct {
    uint16 x;         /* +0  map tile x; read as its low byte */
    uint16 y;         /* +2  map tile y; read as its low byte */
    uint16 char_id;   /* +4  char_id of the spawn record; never read */
} char_spawn_pos;

ASSERT_OFFSET(char_spawn_pos, x,       0x00);
ASSERT_OFFSET(char_spawn_pos, y,       0x02);
ASSERT_OFFSET(char_spawn_pos, char_id, 0x04);
ASSERT_SIZE(char_spawn_pos, 6);

typedef struct {
    uint16 count;                  /* +0  entries of positions; never read */
    char_spawn_pos positions[1];   /* +2  count entries; the real count varies per chapter */
} char_spawn_pos_table;

ASSERT_OFFSET(char_spawn_pos_table, count,     0x00);
ASSERT_OFFSET(char_spawn_pos_table, positions, 0x02);
ASSERT_SIZE(char_spawn_pos_table, 8);   /* header plus one entry */

#pragma pack()

/* ---- globals ---- */
extern char_spawn_pos_table *data_fd2_chapter_char_spawn_pos_table;         /* 0x53A59 */

extern uint32 data_fd2_graphics_static_bg_buffer_ptr;                   /* 0x53AFF */
extern uint32 data_fd2_graphics_animated_bg_buffer_ptr;                 /* 0x53B03 */

extern const char data_fd2_string_resource_filename_fdtxt_dat[10];      /* 0x51A43  "FDTXT.DAT" */
extern const char data_fd2_string_resource_filename_fdother_dat[12];    /* 0x51A4D  "FDOTHER.DAT" */
extern const char data_fd2_string_resource_filename_fdfield_dat[12]; /* 0x51A59  "FDFIELD.DAT" */
extern const char data_fd2_string_resource_filename_fdshap_dat[11];  /* 0x51A65  "FDSHAP.DAT" */
extern const char data_fd2_string_resource_filename_dato_dat[9];  /* 0x51A70  "DATO.DAT" */
extern const char data_fd2_string_resource_filename_bg_dat[7];    /* 0x52381  "BG.DAT" */
extern const char data_fd2_string_resource_filename_figani_dat[11]; /* 0x52388  "FIGANI.DAT" */
extern const char data_fd2_string_resource_filename_tai_dat[8];         /* 0x52393  "TAI.DAT" */

extern const char data_fd2_string_chapter_battle_oom_msg_runtime_char[20]; /* 0x50064  " Out of Memory !!!\n" */
extern const char data_fd2_string_field_map_fdicon_not_found_err[35];    /* 0x50086  "\n\n File not found 'FDICON.B24!! \n\n" */

extern uint32 data_fd2_resource_portrait_cache_buffer_used;             /* 0x539EC */
extern uint32 data_fd2_resource_portrait_cache_count;                   /* 0x53BDF */
extern uint32 data_fd2_resource_field_char_record_count;            /* 0x53BE3 */
extern uint32 data_fd2_resource_portrait_cache_total_size;              /* 0x53BE7 */
extern uint8 *data_fd2_portrait_sprite_cache;                                   /* 0x53A61  offset table, then sprite data */
extern uint8  data_fd2_resource_portrait_cache_id_list_base[160];       /* 0x53B17 */
extern uint32 data_fd2_resource_last_loaded_resource_size;              /* 0x53BFF */

extern const char data_fd2_string_resource_filename_fdmus_dat[10];                        /* 0x51A79  "FDMUS.DAT" */

/* ---- src/rsrc/rsrc.c ---- */
void fd2_restore_portrait_cache_from_tmp(void);
uint32 fd2_load_dat_resource(uint32 fname, uint32 buf, uint32 idx);
int  fd2_load_portrait_to_cache(uint32 portrait_id, uint32 fp);
void fd2_load_chapter_battle_data(uint32 chapter_id);
void fd2_load_chapter_portraits_and_dump_tmp(uint32 target_race_id);
int  fd2_load_chapter_shop_item_ids(uint8 *out_buf);
void fd2_load_chapter_background_layers(void);
void fd2_load_and_fade_in_cinematic_image(uint32 anim_idx, uint32 per_frame_delay,
                                          uint32 palette_idx);
void fd2_dialog_open_speaker_portrait(uint32 portrait_id);

#endif /* RSRC_H */

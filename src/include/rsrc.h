#ifndef RSRC_H
#define RSRC_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/rsrc/ subsystem. */

/* Sprite cache filled by fd2_load_map_sprites_to_cache: the buffer starts with
 * a table of 4-byte offsets, MAP_SPRITE_CACHE_SLOT_FRAME_COUNT per cache slot,
 * each counted from the start of the buffer to one RLE sprite; the sprite
 * data of the cached slots follows the table. */
enum map_sprite_cache_layout {
    MAP_SPRITE_CACHE_SLOT_FRAME_COUNT  = 12,  /* sprites per cache slot */
    MAP_SPRITE_CACHE_SLOT_CAPACITY     = 40,  /* slots the offset table has room for */
    MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE = MAP_SPRITE_CACHE_SLOT_CAPACITY * MAP_SPRITE_CACHE_SLOT_FRAME_COUNT * sizeof(int32), /* 0x780: also where the sprite data starts */
    MAP_SPRITE_CACHE_SIZE              = 0x32A00  /* bytes malloc'd for the cache; FD2.TMP holds a copy of the whole buffer */
};

/* FDICON.B24: a 6-byte header, then one 4-byte file offset per sprite,
 * MAP_SPRITE_CACHE_SLOT_FRAME_COUNT consecutive sprites per form id.
 * fd2_load_map_sprites_to_cache reads the whole offset table. */
enum map_sprite_file_layout {
    MAP_SPRITE_FILE_HEADER_SIZE       = 6,      /* bytes before the offset table; the shipped file holds three uint16 there (0x18, 0x18, 0x690); fd2_load_map_sprites_to_cache skips them */
    MAP_SPRITE_FILE_SPRITE_COUNT      = 0x690,  /* 1680 sprites */
    MAP_SPRITE_FILE_OFFSET_TABLE_SIZE = MAP_SPRITE_FILE_SPRITE_COUNT * sizeof(int32)  /* 0x1A40 bytes */
};

/* LLLLLL archive layout read by fd2_load_dat_resource: a 6-byte "LLLLLL"
 * signature, then one 4-byte start offset per resource (the next entry's
 * start is the end), then the resource data. */
enum dat_archive_layout {
    DAT_OFFSET_TABLE_POS = 6  /* file offset of the start-offset table */
};

/* Resource indices of FDOTHER.DAT (data_fd2_string_resource_filename_fdother_dat)
 * loaded with a fixed index. Named after the code that loads them. */
enum fdother_resource {
    FDOTHER_BASE_PALETTE                             = 0x00, /* VGA palette of maps and menus, into data_fd2_vga_palette_data_ptr; also of ANI.DAT animations 0, 5 and 7 in the title attract */
    FDOTHER_CURSOR_SPRITES                           = 0x01, /* data_fd2_cursor_highlight_sprite_sheet_ptr (enum cursor_sprite) */
    FDOTHER_MENU_DIALOG_BOX_SPRITES                  = 0x02, /* data_fd2_menu_dialog_box_sprite_sheet_ptr */
    FDOTHER_PALETTE_REMAP_TABLES                     = 0x03, /* data_fd2_graphics_palette_remap_tables_base (enum palette_remap_ramp) */
    FDOTHER_CHINESE_FONT                             = 0x04, /* data_fd2_chinese_font_sheet */
    FDOTHER_UI_ANIM_SPRITES                          = 0x05, /* data_fd2_ui_anim_sprite_sheet_ptr */
    FDOTHER_EFFECT_SPRITES                           = 0x06, /* data_fd2_resource_effect_sheet_ptr */
    FDOTHER_TITLE_MENU_SPRITES                       = 0x07, /* title main-menu panel */
    FDOTHER_TITLE_MENU_PALETTE                       = 0x08, /* palette of the title main-menu panel */
    FDOTHER_PARTY_JOIN_FLASH_SPRITES                 = 0x09, /* appear-flash frames of fd2_animate_party_addition_with_appear_effect */
    FDOTHER_TOWN_MENU_SIGN_PANEL_SPRITES             = 0x0A, /* data_fd2_ui_town_menu_sign_panel_buf_ptr */
    FDOTHER_TOWN_PICTURE_VARIANT_0                   = 0x0B, /* town screen picture, chapter_town_metadata_entry.category 0 (fd2_chapter_transition_menu) */
    FDOTHER_SHOP_MENU_ATLAS                          = 0x0C, /* fd2_run_town_shop_menu, weapon shop */
    FDOTHER_CAMP_MENU_ATLAS                          = 0x0D, /* fd2_run_town_tavern_menu; also the save and load screens */
    FDOTHER_TOWN_MENU_ATLAS                          = 0x0E, /* fd2_run_town_church_menu */
    FDOTHER_CH10_BG                                  = 0x0F, /* chapter background of CH10, CH25 and CH26 */
    FDOTHER_CH18_BG_TOP                              = 0x10, /* top half of the CH18 background; the next index is the bottom half */
    FDOTHER_SPELL_FIRE_PLAYER_SIDE_SPRITES           = 0x12, /* 火炎術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_BLAZE_PLAYER_SIDE_SPRITES          = 0x13, /* 烈炎術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_FIRE_ENEMY_SPRITES                 = 0x14, /* 火炎術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_BLAZE_ENEMY_SPRITES                = 0x15, /* 烈炎術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_SHOCK_PLAYER_SIDE_SPRITES          = 0x16, /* 電擊術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_SHOCK_ENEMY_SPRITES                = 0x17, /* 電擊術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_THUNDERBOLT_PLAYER_SIDE_SPRITES    = 0x18, /* 落雷術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_THUNDERBOLT_ENEMY_SPRITES          = 0x19, /* 落雷術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_FLAME_DRAGON_PLAYER_SIDE_SPRITES   = 0x1A, /* 炎龍術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_FLAME_DRAGON_ENEMY_SPRITES         = 0x1B, /* 炎龍術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_HOLY_BOLT_PLAYER_SIDE_SPRITES      = 0x1C, /* 聖光彈 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SHOP_MENU_ATLAS_STATE_3                  = 0x1D, /* fd2_run_town_shop_menu, item shop */
    FDOTHER_SPELL_HOLY_BOLT_ENEMY_SPRITES            = 0x1E, /* 聖光彈 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_COMMON_SFX_BANK                          = 0x1F, /* data_fd2_audio_fdother_sfx_bank_buf_ptr (enum common_sfx) */
    FDOTHER_SPELL_THUNDERCLAP_PLAYER_SIDE_SPRITES    = 0x20, /* 轟雷術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_THUNDERCLAP_ENEMY_SPRITES          = 0x21, /* 轟雷術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM                 = 0x22, /* sprite sheet of fd2_play_chapter_21_hidden_stage_unlock_cinematic */
    FDOTHER_CH22_BG_TOP                              = 0x23, /* top half of the CH22 background; the next index is the bottom half */
    FDOTHER_SPELL_DIVINE_THUNDER_PLAYER_SIDE_SPRITES = 0x25, /* 神雷術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_SPELL_DIVINE_THUNDER_ENEMY_SPRITES       = 0x26, /* 神雷術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_SKYFIRE_PLAYER_SIDE_SPRITES        = 0x27, /* 天火術 effect sprites, caster team != TEAM_ENEMY */
    FDOTHER_CH23_BG_TOP                              = 0x28, /* top half of the CH23 background; the next index is the bottom half */
    FDOTHER_CH24_BG                                  = 0x2A, /* scrolling forest background of CH24 */
    FDOTHER_SPELL_SKYFIRE_ENEMY_SPRITES              = 0x2B, /* 天火術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_SPELL_DEATH_CURSE_ENEMY_SPRITES          = 0x2C, /* 咒殺術 effect sprites, caster team == TEAM_ENEMY */
    FDOTHER_WARD_JOIN_ANIM                           = 0x2D, /* sprite sheet of the 渥德 joining scene */
    FDOTHER_CH28_BG_TOP                              = 0x2E, /* top half of the CH28 background; the next index is the bottom half */
    FDOTHER_FIGANI_SFX_BANK_1                        = 0x30, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 1, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_FIGANI_SFX_BANK_2                        = 0x31, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 2, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_FIGANI_SFX_BANK_3                        = 0x32, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 3, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_FIGANI_SFX_BANK_4                        = 0x33, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 4, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_FIGANI_SFX_BANK_5                        = 0x34, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 5, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_FIGANI_SFX_BANK_6                        = 0x35, /* SFX sample bank of FIGANI.DAT pose sheets with anim_sheet.sfx_bank_id 6, loaded by fd2_load_figani_sfx_bank */
    FDOTHER_ENDING_SPRITES                           = 0x36, /* sprite sheet of fd2_play_game_ending_cinematic */
    FDOTHER_CH29_BG                                  = 0x37, /* chapter background of CH29 and CH30 */
    FDOTHER_CH30_ENDING_BACKDROP                     = 0x38, /* full-screen image of fd2_play_final_chapter_30_ending */
    FDOTHER_ENDING_CREDITS_PALETTE                   = 0x39, /* palette of the ending credit roll */
    FDOTHER_ENDING_CREDITS_SPRITES                   = 0x3A, /* one sprite per credit-roll entry */
    FDOTHER_ENDING_FINAL_IMAGE                       = 0x3B, /* last image of the ending */
    FDOTHER_ENDING_CREDITS_INTRO_IMAGE               = 0x3C, /* image shown before the credit roll */
    FDOTHER_TOWN_PICTURE_VARIANT_1                   = 0x3D, /* town screen picture, chapter_town_metadata_entry.category 1 */
    FDOTHER_TOWN_PICTURE_VARIANT_2                   = 0x3E, /* town screen picture, chapter_town_metadata_entry.category 2 */
    FDOTHER_SHOP_MENU_ATLAS_STATE_5                  = 0x3F, /* fd2_run_town_shop_menu, mystery shop */
    FDOTHER_SPEED_MODE_HIT_SFX_BANK                  = 0x40, /* data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr */
    FDOTHER_ATTRACT_SCROLL_SEGMENTS                  = 0x45, /* first of the ATTRACT_SCROLL_SEGMENT_COUNT images (0x45..0x49) stacked into the title attract scroll panel */
    FDOTHER_TITLE_SPLASH_IMAGE                       = 0x4A, /* title splash image */
    FDOTHER_ATTRACT_CLOSING_IMAGE                    = 0x4B, /* last image inserted into the title attract scroll */
    FDOTHER_TITLE_SPLASH_PALETTE                     = 0x4C, /* palette of the title splash image */
    FDOTHER_TITLE_SFX_BANK                           = 0x4D, /* SFX bank of fd2_title_attract_and_main_menu */
    FDOTHER_ANI_1_SFX_BANK                           = 0x4E, /* SFX bank of ANI.DAT animation 1 */
    FDOTHER_GAME_OVER_SPRITES                        = 0x4F, /* sprite sheet of fd2_play_game_over_sequence */
    FDOTHER_SPELL_SFX_BANK                           = 0x50, /* data_fd2_audio_spell_sfx_bank_buf_ptr: SFX bank of the spell animations */
    FDOTHER_WARP_SFX_BANK                            = 0x51, /* SFX bank of fd2_animate_warp_teleport_char */
    FDOTHER_SPELL_FIRE_SFX_BANK                      = 0x52, /* SFX bank of the 火炎術 and 烈炎術 casts (fd2_play_spell_cast_sequence) */
    FDOTHER_SPELL_FLAME_DRAGON_SFX_BANK              = 0x53, /* SFX bank of the 炎龍術 cast */
    FDOTHER_SPELL_SKYFIRE_SFX_BANK                   = 0x54, /* SFX bank of the 天火術 cast */
    FDOTHER_SPELL_SHOCK_SFX_BANK                     = 0x55, /* SFX bank of the 電擊術 cast */
    FDOTHER_SPELL_THUNDERBOLT_SFX_BANK               = 0x56, /* SFX bank of the 落雷術 cast */
    FDOTHER_SPELL_THUNDERCLAP_SFX_BANK               = 0x57, /* SFX bank of the 轟雷術 cast */
    FDOTHER_EARTHQUAKE_SFX_BANK                      = 0x58, /* earthquake SFX of fd2_chapter_25_init; also the cast-intro bank of 神雷術 */
    FDOTHER_SPELL_HOLY_BOLT_SFX_BANK                 = 0x59, /* SFX bank of the 聖光彈 cast */
    FDOTHER_SPELL_DEATH_CURSE_SFX_BANK               = 0x5A, /* SFX bank of the 咒殺術 cast */
    FDOTHER_PARTY_JOIN_SFX_BANK                      = 0x5F, /* SFX bank of fd2_animate_party_addition_with_appear_effect */
    FDOTHER_ATTRACT_ANI_PALETTE                      = 0x63, /* palette of the title attract ANI.DAT animations 3, 4, 6 and 8 */
    FDOTHER_ATTRACT_OPENING_IMAGE                    = 0x64, /* first image inserted into the title attract scroll */
    FDOTHER_ATTRACT_SCROLL_PALETTE                   = 0x65, /* palette of the title attract scroll panel */
    FDOTHER_ATTRACT_FLASH_PALETTE                    = 0x66  /* palette swapped in for a flash of the attract scroll panel */
};

/* FDOTHER.DAT holds the summon sprite sheets of spells 0x20-0x23 at indices
 * 0x41-0x44: fd2_execute_summon_spell_cast loads index
 * spell_id + FDOTHER_SUMMON_SPRITE_SPELL_BIAS. */
enum fdother_summon_sprite {
    FDOTHER_SUMMON_SPRITE_SPELL_BIAS = 0x21
};

/* palette_idx of fd2_load_and_fade_in_cinematic_image: any other value is the
 * FDOTHER.DAT resource loaded as the palette. */
enum cinematic_palette_arg {
    CINEMATIC_PALETTE_KEEP = -1  /* skip the screen clear and the load: keep the current palette */
};

/* Fixed resource indices of BG.DAT (data_fd2_string_resource_filename_bg_dat).
 * Other BG.DAT loads take the index from tile_attribute.cinematic_terrain, for
 * a flying unit from data_fd2_chapter_combat_cinematic_default_terrain_table
 * (0 = use the tile), and in the staff-roll duels from
 * data_fd2_battle_scripted_cinematic_mode_or_terrain_idx. */
enum bg_resource {
    BG_SPECIAL_CINEMATIC_LAYER_0 = 0, /* data_fd2_battle_special_cinematic_bg_layers[0] */
    BG_SPECIAL_CINEMATIC_LAYER_1 = 1, /* data_fd2_battle_special_cinematic_bg_layers[1] */
    BG_SPECIAL_CINEMATIC_LAYER_2 = 2  /* data_fd2_battle_special_cinematic_bg_layers[2] */
};

/* Fixed resource indices of TAI.DAT (data_fd2_string_resource_filename_tai_dat).
 * Other TAI.DAT loads take the same index as the BG.DAT picture. */
enum tai_resource {
    TAI_EMPTY = 3  /* 10x3 sprite whose rows are all skipped: draws nothing */
};

/* Fixed resource indices of FDTXT.DAT (data_fd2_string_resource_filename_fdtxt_dat).
 * The text of chapter_id is resource chapter_id + 1. */
enum fdtxt_resource {
    FDTXT_ALL_GAME_TEXT = 0  /* data_fd2_all_game_text_ptr */
};

/* FDFIELD.DAT (data_fd2_string_resource_filename_fdfield_dat) holds three
 * resources per chapter: index chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + slot. */
enum fdfield_resource {
    FDFIELD_TILE_MAP              = 0, /* battle_tile_map, data_fd2_battle_tile_map_ptr */
    FDFIELD_BATTLE_SETUP          = 1, /* chapter_battle_setup, data_fd2_chapter_battle_setup_ptr */
    FDFIELD_SPAWN_POS_TABLE       = 2, /* char_spawn_pos_table, data_fd2_chapter_char_spawn_pos_table */
    FDFIELD_RESOURCES_PER_CHAPTER = 3
};

/* FDSHAP.DAT (data_fd2_string_resource_filename_fdshap_dat) holds two
 * resources per tile set: index chapter_battle_setup.tile_set_id *
 * FDSHAP_RESOURCES_PER_TILE_SET + slot. */
enum fdshap_resource {
    FDSHAP_TILE_SHEET             = 0, /* tile images, data_fd2_battle_scene_tile_gfx_ptr */
    FDSHAP_TILE_ATTRIBUTES        = 1, /* tile_attribute per tile id, data_fd2_tile_attribute_table_ptr */
    FDSHAP_RESOURCES_PER_TILE_SET = 2
};

/* Index into data_fd2_battle_runtime_char_array_ptr that
 * fd2_load_chapter_battle_data keeps for 鐵諾 before CH14: when the next
 * party roster entry is not CHAR_TINO, this slot is left empty
 * (CHARFLAG_DEAD) and the entry goes to the next slot. */
enum battle_party_slot {
    BATTLE_SLOT_RESERVED_FOR_TINO = 6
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

extern uint8 *data_fd2_graphics_map_bg_buffer_ptr;                   /* 0x53AFF */
extern uint8 *data_fd2_graphics_animated_bg_buffer_ptr;                 /* 0x53B03 */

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

extern uint32 data_fd2_resource_map_sprite_cache_buffer_used;             /* 0x539EC */
extern int32 data_fd2_resource_map_sprite_cache_count;                    /* 0x53BDF */
extern int32 data_fd2_chapter_spawn_record_count;             /* 0x53BE3 */
extern uint8 *data_fd2_map_sprite_cache;                                   /* 0x53A61  offset table, then sprite data */
extern uint32 data_fd2_resource_map_sprite_cache_form_id_list[40];      /* 0x53B17  form id of each map sprite cache slot */
extern uint32 data_fd2_resource_last_loaded_resource_size;              /* 0x53BFF */

extern const char data_fd2_string_resource_filename_fdmus_dat[10];                        /* 0x51A79  "FDMUS.DAT" */

/* ---- src/rsrc/rsrc.c ---- */
void fd2_restore_map_sprite_cache_from_tmp(void);
uint32 fd2_load_dat_resource(uint32 fname, uint32 buf, uint32 index);
int  fd2_load_map_sprites_to_cache(uint32 form_id, uint32 fp);
void fd2_load_chapter_battle_data(uint32 /* enum chapter_id */ chapter_id);
void fd2_place_spawn_group_and_dump_tmp(uint32 spawn_group);
int  fd2_load_chapter_shop_item_ids(uint8 *out_buf);
void fd2_load_chapter_background_layers(void);
void fd2_load_and_fade_in_cinematic_image(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,
                                          uint32 palette_idx);
void fd2_dialog_open_speaker_portrait(uint32 portrait_id);

#endif /* RSRC_H */

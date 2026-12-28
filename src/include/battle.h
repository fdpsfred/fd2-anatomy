#ifndef BATTLE_H
#define BATTLE_H

#include "anim.h"
#include "common.h"
#include "table.h"

/* Types, constants, globals and prototypes of the src/battle/ subsystem. */

/* The heap buffer that receives the candidate targets of an action: the
 * attack target menu, the give-item recipient menu and the AI physical
 * attack scoring each malloc one, pass it to fd2_compute_aoe_targets, which
 * stores one runtime_char array index (1 byte) per unit that qualifies, and
 * free it afterwards. fd2_compute_aoe_targets does not check the size. */
enum target_candidate_buffer {
    TARGET_CANDIDATE_BUFFER_SIZE = 100  /* bytes, one candidate index each */
};

/* Scratch buffers of the AI movement and targeting scans, each malloc'd and
 * freed by the scanning function. The tile position buffers receive the
 * (x, y) byte pairs that fd2_collect_unmarked_tile_positions stores, one per
 * tile left marked by the range fill; the path buffer receives the direction
 * code of each step that fd2_pathfind_to_destination finds. Neither callee
 * checks the size; the path buffer is large enough because no search has more than
 * AI_PATHFIND_EXTENDED_STEPS (28) steps and no unit a move_range above 21. */
enum ai_scan_buffer {
    AI_USE_RANGE_TILE_POS_BUFFER_SIZE  = 400,   /* bytes: tiles within an item's or a spell's use range, 200 entries */
    AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE = 0x800, /* bytes: tiles within movement range, 1024 entries */
    AI_PATH_BUFFER_SIZE                = 0x20   /* bytes, one direction code per step */
};

/* What the battle scene draws on the cursor tile, kept in
 * data_fd2_battle_cursor_overlay_mode and drawn by
 * fd2_paint_cursor_overlay_pattern. Item and spell targeting store
 * CURSOR_OVERLAY_AREA_0 + the effect's area value without a range check, so
 * values above 6 occur (area 5, 7, 9 give 7, 9, 11): they draw nothing. */
enum cursor_overlay_mode {
    CURSOR_OVERLAY_NONE        = 0, /* nothing; cursor steps skip the immediate redraw and pans do not wait a tick per tile */
    CURSOR_OVERLAY_CURSOR_ONLY = 1, /* cursor sprite 0 on the cursor tile */
    CURSOR_OVERLAY_AREA_0      = 2, /* effect area 0: sprite 1 on the cursor tile; also the base added to an area value */
    CURSOR_OVERLAY_AREA_1      = 3, /* effect area 1: diamond of radius 1 (5 tiles) */
    CURSOR_OVERLAY_AREA_2      = 4, /* effect area 2: diamond of radius 2 (13 tiles) */
    CURSOR_OVERLAY_AREA_3      = 5, /* effect area 3: diamond of radius 3 (21 tiles drawn; the 4 on-axis tiles at distance 1 get no sprite) */
    CURSOR_OVERLAY_CLEAR_MARK  = 6  /* no sprite; sets the range_mark of the cursor's tile-map cell to 0 (in range), and pans do not wait */
};

/* Tile attribute record: FDSHAP.DAT resource tile_set_id * 2 + 1 holds one per
 * tile id of the tile sheet, pointed to by
 * data_fd2_tile_attribute_table_ptr. fd2_read_tile_attribute_at_pos
 * copies the four bytes to bytes 4..7 of its output. */
#pragma pack(1)

typedef struct {
    /* flags: bit 0x10 advances the tile id by half of
     * data_fd2_graphics_ambient_anim_phase;
     * bit 0x80 is enum tile_attribute_layer; bits 0x60
     * give the pickup class (enum tile_attribute_pickup). */
    uint8 flags;              /* +0 */ /* enum tile_attribute_flag */
    uint8 terrain_class;      /* +1  index of the terrain modifier tables and of the per-terrain movement costs */
    uint8 cinematic_terrain;  /* +2  background and ground base of the battle cinematics (resource index of BG.DAT and of TAI.DAT) */
    uint8 reserved_03;        /* +3  only copied by fd2_read_tile_attribute_at_pos */
} tile_attribute;

ASSERT_OFFSET(tile_attribute, flags,             0);
ASSERT_OFFSET(tile_attribute, terrain_class,     1);
ASSERT_OFFSET(tile_attribute, cinematic_terrain, 2);
ASSERT_OFFSET(tile_attribute, reserved_03,       3);
ASSERT_SIZE(tile_attribute, 4);

#pragma pack()

/* Bits of tile_attribute.flags that animate a tile: the tile is drawn as
 * another tile id depending on data_fd2_graphics_tile_anim_flip_flag (0 or 1)
 * or on data_fd2_graphics_ambient_anim_phase. */
enum tile_attribute_flag {
    TILE_ATTR_ANIM_AMBIENT = 0x10, /* drawn as tile id + data_fd2_graphics_ambient_anim_phase / 2; tested only when TILE_ATTR_ANIM_STEP_2 is clear */
    TILE_ATTR_ANIM_STEP_1  = 0x04,  /* drawn as tile id + flip flag */
    TILE_ATTR_ANIM_STEP_2  = 0x08   /* drawn as tile id + 2 * flip flag */
};

/* Pickup class of a tile: bits 5-6 of tile_attribute.flags. A tile with
 * either bit set holds a chapter_battle_setup.pickups[] entry, indexed by
 * its tile event number; the class picks the prompt of
 * fd2_handle_tile_event_interaction, and only chests are redrawn open once
 * taken (fd2_tick_tile_event_animations). */
enum tile_attribute_pickup {
    TILE_ATTR_PICKUP_MASK   = 0x60,
    TILE_ATTR_PICKUP_CHEST  = 0x20,  /* chest: GAME_TEXT_CHEST_OPEN_PROMPT */
    TILE_ATTR_PICKUP_BURIED = 0x40   /* buried treasure: GAME_TEXT_TREASURE_DIG_PROMPT */
};

/* Bit of tile_attribute.flags for tiles that cover the characters (tree
 * tops, roofs): after all characters are drawn,
 * fd2_redraw_terrain_tiles_under_chars repaints the tile of every character
 * and the tile above it, and fd2_blit_animated_tile_at_pos draws only the
 * tiles with this bit set. The base tile map draws every tile. */
enum tile_attribute_layer {
    TILE_ATTR_OVER_CHARS = 0x80
};

/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by
 * data_fd2_battle_tile_map_ptr. The header gives the map size in tiles; the
 * tiles follow row by row, tile (x, y) at tiles[y * width + x]. */
#pragma pack(1)

typedef struct {
    uint16 tile_word;   /* +0  low 10 bits: tile id (FDSHAP tile image and attribute record); bits 10-15: path weight (BATTLE_TILE_PATH_WEIGHT_MASK), cleared by fd2_battle_reset_tile_transient_state */
    uint8  flags;       /* +2  low 5 bits: tile event number (0 = none); bits 5-7: battle marks, cleared by fd2_battle_reset_tile_transient_state */
    uint8  range_mark;  /* +3  movement / target range mark: steps left, 0xFF = not in range */
} battle_tile;

ASSERT_OFFSET(battle_tile, tile_word,  0x00);
ASSERT_OFFSET(battle_tile, flags,      0x02);
ASSERT_OFFSET(battle_tile, range_mark, 0x03);
ASSERT_SIZE(battle_tile, 4);

typedef struct {
    int16 width;            /* +0  map width in tiles */
    int16 height;           /* +2  map height in tiles */
    battle_tile tiles[1];   /* +4  width * height tiles; the real count varies per chapter */
} battle_tile_map;

ASSERT_OFFSET(battle_tile_map, width,  0x00);
ASSERT_OFFSET(battle_tile_map, height, 0x02);
ASSERT_OFFSET(battle_tile_map, tiles,  0x04);
ASSERT_SIZE(battle_tile_map, 8);    /* header plus one tile */

#pragma pack()

/* Masks of the battle_tile fields: the tile id and the tile event number
 * that fd2_read_tile_attribute_at_pos extracts, and the path weight that
 * fd2_pathfind_neighbor_step_with_tiebreak keeps in the tile word. */
enum battle_tile_mask {
    BATTLE_TILE_ID_MASK    = 0x3FF, /* battle_tile.tile_word: tile id */
    BATTLE_TILE_EVENT_MASK = 0x1F,  /* battle_tile.flags: tile event number (0 = none) */
    BATTLE_TILE_PATH_WEIGHT_MASK = 0xFC00 /* battle_tile.tile_word: direction-run count << 2 of the path that last marked the tile; on an equal residual in PATHFIND_MODE_PATH_TIEBREAK the larger count wins */
};

/* tile_info -- what fd2_read_tile_attribute_at_pos stores for one map
 * position: the tile id and the tile event number of the battle_tile, then a
 * copy of the tile_attribute record of that tile id. */
#pragma pack(1)

typedef struct {
    uint16         tile_id;     /* +0  battle_tile.tile_word & BATTLE_TILE_ID_MASK */
    uint16         tile_event;  /* +2  battle_tile.flags & BATTLE_TILE_EVENT_MASK */
    tile_attribute attr;        /* +4  copy of data_fd2_tile_attribute_table_ptr[tile_id] */
} tile_info;

ASSERT_OFFSET(tile_info, tile_id,    0);
ASSERT_OFFSET(tile_info, tile_event, 2);
ASSERT_OFFSET(tile_info, attr,       4);
ASSERT_SIZE(tile_info, 8);

#pragma pack()

/* Value of battle_tile.range_mark outside the marked range, written by
 * fd2_battle_reset_tile_transient_state to every tile. */
enum battle_tile_range_mark {
    BATTLE_TILE_NOT_IN_RANGE = 0xFF
};

/* Bits of battle_tile.flags set by fd2_mark_opposing_unit_tiles for
 * every living unit opposing the side it is given (selector 0: units not
 * on TEAM_ENEMY; nonzero: TEAM_ENEMY units), and read by the path search
 * (fd2_pathfind_neighbor_step_with_tiebreak; PATHFIND_MODE_LOCATE reports
 * a reached BATTLE_TILE_FLAG_UNIT tile in fd2_pathfind_record_destination_xy).
 * Cleared with the other battle marks by
 * fd2_battle_reset_tile_transient_state. */
enum battle_tile_flag {
    BATTLE_TILE_FLAG_UNIT          = 0x40,  /* a marked unit stands here: the path cannot enter */
    BATTLE_TILE_FLAG_UNIT_ADJACENT = 0x80   /* next to a marked unit: entering ends the move */
};

/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */
enum battle_tile_map_ptr_mark {
    BATTLE_TILE_MAP_DIALOG_ONLY = 1 /* no tile map loaded; set around a dialog shown outside a battle so it takes the in-battle layout without a battle scene to redraw behind it */
};

/* Value of data_fd2_battle_end_code, set after every action by
 * fd2_check_battle_end_condition and the chapter post-action handlers and read
 * by main. */
enum battle_end_code {
    BATTLE_END_CONTINUE = 0,
    BATTLE_END_DEFEAT   = 1, /* game over */
    BATTLE_END_VICTORY  = 2
};

/* Estimated physical damage (attacker's effective AP minus the target's
 * effective DP) at or below which fd2_ai_score_physical_attack gives the
 * target score class 0. */
enum ai_physical_damage_rule {
    AI_PHYSICAL_NEGLIGIBLE_DAMAGE = 2
};

/* AI action scores (data_fd2_battle_ai_best_*_score). */
enum ai_action_score {
    AI_SCORE_ACTION_THRESHOLD = 6,    /* an action is taken only with a score of at least this */
    AI_SCORE_PHYSICAL_HIT     = 8,    /* physical attack: estimated damage above AI_PHYSICAL_NEGLIGIBLE_DAMAGE */
    AI_SCORE_SPELL_BUFF_TARGET    = 3,    /* buff spell (魔刃術, 魔鎧術, 風行術): each target without that buff */
    AI_SCORE_SPELL_AILMENT_TARGET = 4,    /* 毒擊術 / 麻庳術: each target not yet poisoned / paralysed */
    AI_SCORE_SPELL_DAMAGE_TARGET    = 8,    /* attack spell: each target whose current HP is at least the spell's damage */
    AI_SCORE_SPELL_KO_TARGET        = 0x18, /* attack spell: each target whose current HP is below the spell's damage */
    AI_SCORE_SPELL_HEAL_LOW_TARGET  = 8,    /* healing spell: each target below 1/3 of its maximum HP */
    AI_SCORE_SPELL_HEAL_HALF_TARGET = 3,    /* healing spell: each target from 1/3 up to below 1/2 of its maximum HP */
    AI_SCORE_SPELL_CURE_TARGET      = 6,    /* 解毒術 / 袪麻術: each poisoned / paralysed target */
    AI_SCORE_SPELL_SILENCE_TARGET   = 6,    /* 封咒術: each target not yet silenced that has learned a spell */
    AI_SCORE_ITEM_HEAL_LOW_TARGET   = 8,    /* HP-restoring item: each target at or below 1/3 of its maximum HP */
    AI_SCORE_ITEM_HEAL_HALF_TARGET  = 3,    /* HP-restoring item: each target above 1/3 and at or below 1/2 of its maximum HP */
    AI_SCORE_ITEM_DAMAGE_TARGET     = 8,    /* spell-damage item: each target whose current HP is above the damage */
    AI_SCORE_ITEM_KO_TARGET         = 0x12, /* spell-damage item: each target whose current HP is at most the damage */
    AI_SCORE_PHYSICAL_KO     = 0x12  /* physical attack: estimated damage defeats the target */
};

#pragma pack(1)

/* One entry of the tile position buffers that
 * fd2_collect_unmarked_tile_positions fills, one per tile the range fill left
 * marked. */
typedef struct {
    uint8 x;    /* +0  tile x */
    uint8 y;    /* +1  tile y */
} tile_pos;

ASSERT_OFFSET(tile_pos, x, 0);
ASSERT_OFFSET(tile_pos, y, 1);
ASSERT_SIZE(tile_pos, 2);

#pragma pack()

/* Step budget the AI passes to fd2_pathfind_to_destination in place of the
 * unit's own remaining movement: fd2_ai_seek_optimal_position searches with it
 * for a tile flagged 0x40 to head for, and fd2_ai_walk_to_target_tile retries
 * with it when the target is out of the unit's own reach. */
enum ai_pathfind_budget {
    AI_PATHFIND_EXTENDED_STEPS = 0x1C
};

/* Character slot index that names no unit: fd2_find_char_by_id_or_template
 * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
enum char_idx_sentinel {
    CHAR_IDX_NONE = -1
};

/* Value fd2_find_equipped_item_by_kind returns when no equipped item of the
 * requested class is found. */
enum equipped_slot_result {
    EQUIPPED_SLOT_NONE = -1
};

/* Melee rule of fd2_check_can_counter_attack and
 * fd2_check_can_default_attack_target: the two units are orthogonally
 * adjacent (Manhattan distance MELEE_DISTANCE), and the weapon's range_min
 * must equal it (counter-attack) or not exceed it (default attack). */
enum melee_rule {
    MELEE_DISTANCE = 1
};

/* Poison of a weapon with special_type ITEM_SPECIAL_POISON: the defender's
 * status_turns[STATUS_POISON] is set to WEAPON_POISON_TURNS_MIN +
 * rng % WEAPON_POISON_TURNS_SPREAD, i.e. 2 to 5 turns. */
enum weapon_poison_rule {
    WEAPON_POISON_TURNS_MIN    = 2,
    WEAPON_POISON_TURNS_SPREAD = 4
};

/* combat_hit_outcome -- one physical strike, pre-computed by
 * fd2_calculate_combat_hit_outcome and played out frame by frame by
 * fd2_execute_combat_hit_cinematic. */
#pragma pack(1)

typedef struct {
    uint32 miss_flag;        /* +0x00  1 until the hit roll succeeds */
    uint32 crit_flag;        /* +0x04  1 = critical hit (white DAC flash) */
    uint32 poison_applied;   /* +0x08  1 = the weapon poisoned the defender, rolled before the hit roll (green DAC flash) */
    uint32 reserved_0c;      /* +0x0C  always written 0 */
    uint32 double_hit_flag;  /* +0x10  1 = the weapon strikes twice */
    uint32 damage_value;     /* +0x14  HP damage, 0 on a miss; drained across the hit frames */
} combat_hit_outcome;

ASSERT_OFFSET(combat_hit_outcome, miss_flag,       0x00);
ASSERT_OFFSET(combat_hit_outcome, crit_flag,       0x04);
ASSERT_OFFSET(combat_hit_outcome, poison_applied,  0x08);
ASSERT_OFFSET(combat_hit_outcome, reserved_0c,     0x0C);
ASSERT_OFFSET(combat_hit_outcome, double_hit_flag, 0x10);
ASSERT_OFFSET(combat_hit_outcome, damage_value,    0x14);
ASSERT_SIZE(combat_hit_outcome, 0x18);

#pragma pack()

/* Factor applied to the score of a basic damage spell against 索爾 when the
 * enemy AI scores spell candidates (fd2_score_spell_candidate, FMUL at
 * 0x15BC3; the original's literal is the double at 0x50144). */
#define AI_ENEMY_SPELL_SCORE_MULTIPLIER 1.5

/* Factor applied to the AP (or DP) total while STATUS_AP_UP (or STATUS_DP_UP)
 * is active (fd2_recalculate_combat_stats, FMUL at 0x1B7F3 and 0x1B80E; the
 * original's literal is the double at 0x5018D). */
#define STAT_BUFF_MULTIPLIER 1.15

/* ---- globals ---- */
extern uint8  data_fd2_ui_confirm_check_done_flag;                  /* 0x53A44 */
extern runtime_char *data_fd2_battle_runtime_char_array_ptr;            /* 0x53A45 */
extern int32  data_fd2_battle_party_slot_count;                        /* 0x53BE7  party slots of the chapter (chapter_battle_setup.party_slot_count) */
extern int32  data_fd2_battle_runtime_char_count;                      /* 0x53BEB  used entries of the runtime char array (all teams) */

extern uint32 data_fd2_battle_cursor_overlay_mode; /* enum cursor_overlay_mode */ /* 0x51A83 */
extern uint8  data_fd2_battle_last_hit_or_miss_flag;                    /* 0x53C6B */
extern int32 data_fd2_battle_pending_xp_credit;                        /* 0x53EC8 */

extern int32 data_fd2_battle_ai_best_spell_score;                       /* 0x53C23  compared signed */
extern uint32 data_fd2_battle_ai_best_spell_target_x;                   /* 0x53C27 */
extern uint32 data_fd2_battle_ai_best_spell_target_y;                   /* 0x53C2B */
extern int32 data_fd2_battle_ai_best_spell_id;                          /* 0x53C2F */
extern int32 data_fd2_battle_ai_best_item_score;                        /* 0x53C33 */
extern uint32 data_fd2_battle_ai_best_item_target_x;                    /* 0x53C37 */
extern uint32 data_fd2_battle_ai_best_item_target_y;                    /* 0x53C3B */
extern uint32 data_fd2_battle_ai_best_item_slot;                        /* 0x53C3F */
extern uint32 data_fd2_battle_ai_best_physical_move_x;                /* 0x53C43 */
extern uint32 data_fd2_battle_ai_best_physical_move_y;                /* 0x53C47 */
extern uint32 data_fd2_battle_ai_best_physical_target_idx;              /* 0x53C4B */
extern int32 data_fd2_battle_ai_best_physical_score;                    /* 0x53C4F */

extern battle_tile_map *data_fd2_battle_tile_map_ptr;                    /* 0x53A51  0, a tile map, or BATTLE_TILE_MAP_DIALOG_ONLY */
extern tile_attribute *data_fd2_tile_attribute_table_ptr;         /* 0x53A69  indexed by tile id */

extern int32 data_fd2_battle_map_width_tiles;                           /* 0x53AC1 */
extern int32 data_fd2_battle_map_height_tiles;                          /* 0x53AC5 */

extern int32 data_fd2_battle_turn_counter;                              /* 0x53BEF */

extern const uint8  data_fd2_audio_per_chapter_player_turn_bgm_track[30];     /* 0x51E63 */
extern const uint8  data_fd2_audio_per_chapter_enemy_turn_bgm_track[30];      /* 0x51E81 */

extern const int32  data_fd2_battle_tile_attr_ap_modifier_table[6];           /* 0x51A12 */
extern const int32  data_fd2_battle_tile_attr_dp_modifier_table[6];           /* 0x51A2A */

extern uint16 data_fd2_shared_rng_seed;                                 /* 0x627B8 (.object3) */

extern const uint8  data_fd2_battle_job_crit_rate_table[28];                  /* 0x5239B */
extern uint32 data_fd2_battle_end_code; /* enum battle_end_code */ /* 0x53ECC */

/* ---- src/battle/battle.c ---- */
uint32 fd2_advance_rng_state(void);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_advance_rng_state modify [eax ebx ecx edx];
void fd2_deduct_caster_mp(uint32 caster_idx, uint32 spell_id);
int fd2_apply_hp_heal_and_award_xp(uint32 target_idx, int base_heal);
int fd2_apply_heal_spell_to_target(uint32 target_idx, uint32 spell_id);
int fd2_apply_damage_and_award_xp(uint32 target_idx, uint32 base_damage);
int fd2_apply_mp_heal_and_award_xp(uint32 target_idx, int base_heal);
void fd2_compute_combat_panel_screen_pos(combat_panel_pos *out_pos, uint32 char_idx);
void fd2_calculate_combat_hit_outcome(uint32 attacker_idx, uint32 defender_idx, combat_hit_outcome *outcome);
void fd2_render_mini_char_status_panel_by_team(uint32 workspace_buf, uint32 char_unit_id);
int fd2_calc_magic_damage(uint32 target_idx, uint32 spell_id);
void fd2_recompute_runtime_char_total_stats(uint32 slot_idx);
void fd2_recalculate_combat_stats(uint32 char_idx);
int fd2_check_can_counter_attack(uint32 attacker_idx, uint32 defender_idx);
int fd2_check_can_default_attack_target(uint32 char_idx, uint32 tile_x, uint32 tile_y);
int fd2_execute_attack_damage_calculation(int attacker_idx, int defender_idx);
void fd2_read_tile_attribute_at_pos(uint32 x, uint32 y, tile_info *info);
void fd2_face_char_toward_target(uint32 actor_idx, uint32 target_idx);
int fd2_check_char_is_flying(uint32 char_idx);
uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 /* enum equip_class */ kind);
int fd2_get_inventory_slot_item_id(uint32 char_idx, int slot);
int fd2_check_char_is_dead(uint32 char_idx);

/* ---- src/battle/btl_ai.c ---- */
void fd2_enemy_turn_action_dispatcher(uint32 char_idx, uint32 team);
void fd2_npc_turn_phase_team1(void);
void fd2_enemy_turn_phase_team0(void);
int fd2_attack_action_dispatch(uint32 char_idx, uint32 team);
int fd2_execute_ai_offensive_spell(uint32 char_idx, uint32 team);
int fd2_execute_ai_physical_attack(uint32 char_idx, uint32 team);
int fd2_execute_ai_item_use(uint32 char_idx, uint32 team);

/* ---- src/battle/btl_aisc.c ---- */
int fd2_ai_score_offensive_spell(uint32 caster_idx, uint32 team);
int fd2_ai_score_item_use(uint32 caster_idx, uint32 team);
int fd2_score_item_candidate(uint32 item_id, uint32 n_targets, uint32 target_array_ptr);
int fd2_ai_score_physical_attack(uint32 caster_idx, uint32 team);
int fd2_score_spell_candidate(uint32 spell_id, uint32 n_targets, uint32 target_array_ptr);

/* ---- src/battle/btl_aitg.c ---- */
uint32 fd2_resolve_terrain_for_aoe_targets(int target_count, uint8 *target_idx_array);
int fd2_tally_chars_with_zero_at_field(int len, uint32 char_idx_arr, int field_offset, int weight);
int fd2_find_tile_with_attribute_match(uint32 target_tag, uint32 out_pos);
int fd2_collect_unmarked_tile_positions(uint32 out_buf);
void fd2_mark_char_occupant_tiles_for_team(uint32 exclude_idx, uint32 team_selector);
void fd2_mark_tile_unit_adjacent(uint32 x, uint32 y);
void fd2_mark_unit_and_adjacent_tiles(uint32 x, uint32 y);
int fd2_scan_chars_along_line_with_team_filter(
    uint32 target_x, uint32 target_y, uint32 out_buf,
    uint32 start_x, uint32 start_y, uint32 step_count,
    uint32 team_filter);
int fd2_ai_seek_optimal_position(uint32 char_idx, uint32 team_selector);
int fd2_ai_advance_to_nearest_team_target(uint32 char_idx, uint32 team_selector);
int fd2_ai_pass_turn_with_heal(uint32 char_idx);
int fd2_ai_walk_to_target_tile(uint32 target_x, uint32 target_y, uint32 char_idx, uint32 team_selector);
int fd2_compute_aoe_targets(uint32 center_x, uint32 center_y, uint32 out_buf,
    uint32 range_code, uint32 exclude_radius, uint32 /* enum team_filter */ team_filter);
int fd2_scan_chars_within_manhattan_range(uint32 center_x, uint32 center_y, uint32 max_range, uint32 out_buf, int /* enum team_filter */ team_filter);

/* ---- src/battle/btl_init.c ---- */
void fd2_set_confirm_check_done_flag(void);
void fd2_clear_all_chars_facing(void);
void fd2_clear_all_chars_acted_flag(void);
void fd2_init_runtime_char_for_battle(uint32 spawn_idx, uint32 fdicon_fp);
void fd2_init_runtime_char_from_base_growth(uint32 char_id);
void fd2_init_battle_state_for_chapter(void);
void fd2_restore_all_chars_full_hp_mp(void);
void *fd2_convert_battle_tiles_to_24px(void);

/* ---- src/battle/btl_turn.c ---- */
int fd2_find_char_at_cursor_pos(void);
int fd2_find_char_by_id_or_template(uint32 char_id);
void fd2_mark_char_acted_this_turn(uint32 char_idx);
void fd2_check_all_player_acted_or_incapacitated(void);
void fd2_check_tile_event_post_action(uint32 x, uint32 y, uint32 trigger);
void fd2_mark_char_as_dead(uint32 char_idx);
void fd2_kill_runtime_chars_from_index_to_end(int32 start_char_idx);
void fd2_set_combat_aux_block_byte_d_low4_for_char_range(int start_idx, int end_idx, uint32 ai_class);
void fd2_check_battle_end_condition(void);
void fd2_check_battle_end_default_handler(uint32 char_idx);
int fd2_collect_dead_char_drops(uint32 out_buffer);
void fd2_run_full_turn_cycle(void);
int fd2_collect_pending_death_drops(uint32 out_buffer);
void fd2_process_battle_drop_entries(uint32, uint32, uint32);
int fd2_count_active_chars_for_team_filter(uint32 team);
void fd2_process_xp_and_level_up_for_char(uint32 char_idx);
int fd2_roll_stat_gain_and_show_message(int16 *stat_ptr, const stat_growth_range *growth_pair, uint32 dialog_text_id, int row_idx);
void fd2_tick_status_effects_and_show_messages(uint32 team);
void fd2_fire_chapter_turn_events_for_phase(uint32 phase);

#endif /* BATTLE_H */

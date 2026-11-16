#ifndef TABLE_H
#define TABLE_H

#include "common.h"

#pragma pack(1)

/* ========================================================================
 * item_effect  (23 bytes)
 *
 * .object3 table @ 0x602AC, 215 entries.
 * Layout from assets/tables/item_effect.md.
 * ======================================================================== */
typedef struct {
    uint8  unknown_00;          /* +0  prefix byte */
    uint8  type;                /* +1  item type (01=sword..20h=consumable) */
    uint16 ap;                  /* +2  attack bonus */
    uint16 ht;                  /* +4  hit rate bonus */
    uint16 dp;                  /* +6  defense bonus */
    uint16 ev;                  /* +8  evasion bonus */
    uint8  special_type;        /* +10 02=poison 03=double 04=crit */
    uint8  special_chance;      /* +11 % */
    uint8  range_min;           /* +12 */
    uint8  range_max;           /* +13 */
    uint8  use_effect;          /* +14 */
    uint8  use_param_lo;        /* +15 */
    uint8  use_param_hi;        /* +16 */
    uint8  cast_range_flags;    /* +17 bit4=line, low4=distance */
    uint8  target_side;         /* +18 0=enemy 1=self */
    uint8  area;                /* +19 max 3 */
    uint16 price;               /* +20 */
    uint8  trailing_22;         /* +22 */
} item_effect;

ASSERT_OFFSET(item_effect, unknown_00,       0);
ASSERT_OFFSET(item_effect, type,             1);
ASSERT_OFFSET(item_effect, ap,               2);
ASSERT_OFFSET(item_effect, ht,               4);
ASSERT_OFFSET(item_effect, dp,               6);
ASSERT_OFFSET(item_effect, ev,               8);
ASSERT_OFFSET(item_effect, special_type,     10);
ASSERT_OFFSET(item_effect, special_chance,   11);
ASSERT_OFFSET(item_effect, range_min,        12);
ASSERT_OFFSET(item_effect, range_max,        13);
ASSERT_OFFSET(item_effect, use_effect,       14);
ASSERT_OFFSET(item_effect, use_param_lo,     15);
ASSERT_OFFSET(item_effect, use_param_hi,     16);
ASSERT_OFFSET(item_effect, cast_range_flags, 17);
ASSERT_OFFSET(item_effect, target_side,      18);
ASSERT_OFFSET(item_effect, area,             19);
ASSERT_OFFSET(item_effect, price,            20);
ASSERT_OFFSET(item_effect, trailing_22,      22);
ASSERT_SIZE(item_effect, 23);

/* ========================================================================
 * spell_effect  (7 bytes)
 *
 * .object3 table @ 0x619FD, 36 entries.
 * Layout from assets/tables/spell_effect.md.
 * ======================================================================== */
typedef struct {
    uint16 damage;              /* +0  max damage / heal power */
    uint8  hit_rate;            /* +2  % */
    uint8  cast_range_flags;    /* +3  bit4=line, low4=distance */
    uint8  area;                /* +4  max 3 */
    uint8  mp_cost;             /* +5 */
    uint8  target_side;         /* +6  0=enemy 1=self */
} spell_effect;

ASSERT_OFFSET(spell_effect, damage,           0);
ASSERT_OFFSET(spell_effect, hit_rate,         2);
ASSERT_OFFSET(spell_effect, cast_range_flags, 3);
ASSERT_OFFSET(spell_effect, area,             4);
ASSERT_OFFSET(spell_effect, mp_cost,          5);
ASSERT_OFFSET(spell_effect, target_side,      6);
ASSERT_SIZE(spell_effect, 7);

/* ========================================================================
 * enemy_data  (10 bytes)
 *
 * .object3 table @ 0x61AF9, 68 entries.
 * Layout from assets/tables/enemy_data.md.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0 */
    uint8  class_id;            /* +1 */
    uint16 hp;                  /* +2 */
    uint8  mp;                  /* +4 */
    uint8  ap;                  /* +5 */
    uint8  dp;                  /* +6 */
    uint8  dx;                  /* +7 */
    uint8  mv;                  /* +8 */
    uint8  exp_reward;          /* +9 */
} enemy_data;

ASSERT_OFFSET(enemy_data, race_id,    0);
ASSERT_OFFSET(enemy_data, class_id,   1);
ASSERT_OFFSET(enemy_data, hp,         2);
ASSERT_OFFSET(enemy_data, mp,         4);
ASSERT_OFFSET(enemy_data, ap,         5);
ASSERT_OFFSET(enemy_data, dp,         6);
ASSERT_OFFSET(enemy_data, dx,         7);
ASSERT_OFFSET(enemy_data, mv,         8);
ASSERT_OFFSET(enemy_data, exp_reward, 9);
ASSERT_SIZE(enemy_data, 10);

/* ========================================================================
 * character_base  (24 bytes)
 *
 * .object3 table @ 0x61DA1, 32 entries.
 * Layout from assets/tables/character_base.md.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  */
    uint8  class_id;            /* +1  */
    uint8  level;               /* +2  starting level */
    uint16 hp;                  /* +3  base HP */
    uint16 mp;                  /* +5  base MP */
    uint8  mv;                  /* +7  movement */
    uint8  initial_spells[4];   /* +8  spell IDs (0=none) */
    uint8  initial_items[6];    /* +12 item IDs (0xFF=empty) */
    uint16 ap;                  /* +18 base attack */
    uint16 dp;                  /* +20 base defense */
    uint16 dx;                  /* +22 base evasion */
} character_base;

ASSERT_OFFSET(character_base, race_id,        0);
ASSERT_OFFSET(character_base, class_id,       1);
ASSERT_OFFSET(character_base, level,          2);
ASSERT_OFFSET(character_base, hp,             3);
ASSERT_OFFSET(character_base, mp,             5);
ASSERT_OFFSET(character_base, mv,             7);
ASSERT_OFFSET(character_base, initial_spells, 8);
ASSERT_OFFSET(character_base, initial_items,  12);
ASSERT_OFFSET(character_base, ap,             18);
ASSERT_OFFSET(character_base, dp,             20);
ASSERT_OFFSET(character_base, dx,             22);
ASSERT_SIZE(character_base, 24);

/* ========================================================================
 * character_growth  (11 bytes)
 *
 * .object3 table @ 0x620A1, 68 entries.
 * Layout from assets/tables/character_growth.md.
 * ======================================================================== */
typedef struct {
    uint8  ap_min;              /* +0  per-level AP growth min */
    uint8  ap_max;              /* +1  exclusive upper bound */
    uint8  dp_min;              /* +2  */
    uint8  dp_max;              /* +3  */
    uint8  dx_min;              /* +4  */
    uint8  dx_max;              /* +5  */
    uint8  hp_min;              /* +6  */
    uint8  hp_max;              /* +7  */
    uint8  mp_min;              /* +8  */
    uint8  mp_max;              /* +9  */
    uint8  spell_learning_idx;  /* +10 index into spell_learning_table; 0xFF=none */
} character_growth;

ASSERT_OFFSET(character_growth, ap_min,             0);
ASSERT_OFFSET(character_growth, ap_max,             1);
ASSERT_OFFSET(character_growth, dp_min,             2);
ASSERT_OFFSET(character_growth, dp_max,             3);
ASSERT_OFFSET(character_growth, dx_min,             4);
ASSERT_OFFSET(character_growth, dx_max,             5);
ASSERT_OFFSET(character_growth, hp_min,             6);
ASSERT_OFFSET(character_growth, hp_max,             7);
ASSERT_OFFSET(character_growth, mp_min,             8);
ASSERT_OFFSET(character_growth, mp_max,             9);
ASSERT_OFFSET(character_growth, spell_learning_idx, 10);
ASSERT_SIZE(character_growth, 11);

#pragma pack()

/* Item type codes (item_effect.type) */
#define ITEM_TYPE_SWORD         0x01
#define ITEM_TYPE_BLADE         0x02
#define ITEM_TYPE_SPEAR         0x03
#define ITEM_TYPE_AXE           0x04
#define ITEM_TYPE_BOW           0x05
#define ITEM_TYPE_STAFF         0x06
#define ITEM_TYPE_CLAW          0x07
#define ITEM_TYPE_MECH_ARM      0x08
#define ITEM_TYPE_ARMOR         0x10
#define ITEM_TYPE_ACCESSORY     0x18
#define ITEM_TYPE_CONSUMABLE    0x20

/* Item count */
#define ITEM_COUNT              215
#define ITEM_ID_MAX             0xD6

/* Spell count */
#define SPELL_COUNT             36
#define SPELL_ID_MAX            0x23

/* Character tables */
#define CHARACTER_BASE_COUNT    32
#define CHARACTER_GROWTH_COUNT  68
#define ENEMY_DATA_COUNT        68
#define SPELL_LEARNING_COUNT    20

/* Chapter intro metadata table entry count */
#define CHAPTER_INTRO_COUNT     26

/* .object3 table addresses (LE runtime) */
#define ADDR_ITEM_EFFECT_TABLE          0x602ACuL
#define ADDR_SPELL_EFFECT_TABLE         0x619FDuL
#define ADDR_ENEMY_DATA_TABLE           0x61AF9uL
#define ADDR_CHARACTER_BASE_TABLE       0x61DA1uL
#define ADDR_CHARACTER_GROWTH_TABLE     0x620A1uL
#define ADDR_CHAPTER_INTRO_TABLE        0x6238DuL
#define ADDR_SPELL_LEARNING_TABLE       0x626B3uL

/* Dispatch table sizes */
#define CHAPTER_INIT_HANDLER_SLOTS      28
#define CHAPTER_END_HANDLER_SLOTS       30
#define CHAPTER_POST_ACTION_SLOTS       30
#define CHAPTER_EVENT_HANDLER_SLOTS     90
#define SPELL_DISPATCH_SLOTS            36

/* ---- globals ---- */
extern const item_effect data_fd2_battle_item_effect_table[215];        /* 0x602AC */
extern const spell_effect data_fd2_battle_spell_effect_table[36];       /* 0x619FD */
extern const enemy_data  data_fd2_battle_enemy_data_table[68];          /* 0x61AF9 */
extern const character_base data_fd2_battle_character_base_table[32];   /* 0x61DA1 */
extern const character_growth  data_fd2_battle_character_growth_table[68];    /* 0x620A1 */

extern const uint8 data_fd2_battle_class_promotion_data_table[72];             /* 0x615FE  2B per entry */
extern const uint8 data_fd2_battle_movement_cost_table[580];                   /* 0x61646  20B per job, 29 rows */
extern const uint8 data_fd2_battle_job_allowed_items_table[29 * 7];            /* 0x6188A  7B per job, 29 rows (27 logical jobs + 2 reserved) */

extern const uint8 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[84]; /* 0x619A9 */
extern const uint8 *data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[21]; /* 0x61955 */
extern const uint8 *data_fd2_chapter_cutscene_event_script_ptr_table_106[106];   /* 0x627D8 */

extern const uint8 data_fd2_chapter_intro_metadata_table[26 * 31];      /* 0x6238D  31B per ch */
extern const uint8 data_fd2_battle_spell_learning_table[20 * 12];              /* 0x626B3  12B per entry */
extern const uint8 data_fd2_orphan_packed3_table[299];                   /* 0x60181  3B per entry (orphan) */

/* ---- src/table/table.c ---- */
uint8 *fd2_get_item_effect_entry(int item_id);
uint8 *fd2_get_spell_effect_entry(int spell_id);
uint8 *fd2_get_enemy_data_entry(int idx);
uint8 *fd2_get_char_base_entry(uint32 idx);
uint8 *fd2_get_char_growth_entry(int idx);
uint8 *fd2_get_chapter_intro_metadata_entry(int chapter_id);
uint8 *fd2_get_spell_learning_entry(int idx);
uint8 *fd2_get_class_promotion_data_entry(int class_id);
uint8 *fd2_get_attack_anim_pattern_for_weapon(int weapon_type);
uint8 *fd2_get_job_allowed_items_table_entry(int job_id);
uint8 *fd2_get_movement_cost_table_for_job(int job_id);
uint8 *fd2_get_cutscene_event_script(int event_id);
uint8 *fd2_get_orphan_packed3_table_entry(int idx);

#endif /* TABLE_H */

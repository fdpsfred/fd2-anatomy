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

/* Item use-effect codes: the values of item_effect.use_effect, dispatched by
 * fd2_apply_use_effect_dispatch. "param" is the use parameter of the same
 * entry (use_param_lo / use_param_hi as one word). 0 means the item cannot be
 * used; 1-4 are not used by any item. */
enum item_use_effect {
    USE_EFFECT_HEAL_HP            = 0x05, /* heal param HP, then remove the item */
    USE_EFFECT_CURE_POISON        = 0x06, /* clear the poison status, then remove the item */
    USE_EFFECT_CURE_PARALYSIS     = 0x07, /* clear the paralysis status, then remove the item */
    USE_EFFECT_RAISE_AP           = 0x08, /* runtime_char.base_ap += param, then remove the item */
    USE_EFFECT_RAISE_DP           = 0x09, /* runtime_char.base_dp += param, then remove the item */
    USE_EFFECT_RAISE_DX           = 0x0A, /* runtime_char.base_dx += param, then remove the item */
    USE_EFFECT_RESTORE_MP         = 0x0B, /* restore param MP, then remove the item */
    USE_EFFECT_DX_UP              = 0x0C, /* DX boost (STATUS_DX_UP): hit and evade += STATUS_DX_UP_BONUS */
    USE_EFFECT_HEAL_HP_KEEP_ITEM  = 0x0D, /* heal param HP; the item stays */
    USE_EFFECT_PARALYZE           = 0x0E, /* inflict paralysis */
    USE_EFFECT_DP_UP              = 0x0F, /* DP boost (STATUS_DP_UP) */
    USE_EFFECT_AP_UP              = 0x10, /* AP boost (STATUS_AP_UP) */
    USE_EFFECT_RAISE_HP_MAX       = 0x11, /* runtime_char.hp_max += param, then remove the item */
    USE_EFFECT_RAISE_MP_MAX       = 0x12, /* runtime_char.mp_max += param, then remove the item */
    USE_EFFECT_RAISE_MOVE_RANGE   = 0x13, /* runtime_char.move_range += param, then remove the item */
    USE_EFFECT_SPELL_DAMAGE       = 0x14, /* magic damage of spell id param; the targets blink in the spell's tint (fd2_animate_spell_overlay_blink) */
    USE_EFFECT_FLASH_SPELL_DAMAGE = 0x15, /* same damage as USE_EFFECT_SPELL_DAMAGE, with the two-frame flash animation instead (fd2_animate_spell_full_screen_flash) */
    USE_EFFECT_SILENCE            = 0x16, /* inflict silence */
    USE_EFFECT_TELEPORT           = 0x17, /* teleport a unit */
    USE_EFFECT_BEAM_SPELL_DAMAGE  = 0x18  /* same as USE_EFFECT_SPELL_DAMAGE when used; the enemy AI scores it by param itself instead of the spell's damage */
};

/* ========================================================================
 * spell_effect  (7 bytes)
 *
 * .object3 table @ 0x619FD, 36 entries, indexed by spell id; read only
 * through fd2_get_spell_effect_entry.
 *
 * cast_range and area hold the range code that fd2_compute_aoe_targets takes
 * as its 4th argument: below 0x10 a flood-fill step limit, 0x10 and above a
 * cross (centre row and centre column) of half-length (code - 0x10).
 * ======================================================================== */
typedef struct {
    uint16 damage;              /* +0  damage base of an attack spell / heal base of a healing spell; two readers sign-extend it */
    uint8  hit_rate;            /* +2  hit chance in percent */
    uint8  cast_range;          /* +3  reach from the caster (range code); 0 = centred on the caster, no target pick */
    uint8  area;                /* +4  effect area around the chosen tile (range code) */
    uint8  mp_cost;             /* +5  MP spent by one cast */
    uint8  target_side;         /* +6  team filter seen from a player caster: 0 = team 0 (enemy) units, 1 = units of any other team, 3 = team 2 (player) units only */
} spell_effect;

ASSERT_OFFSET(spell_effect, damage,      0);
ASSERT_OFFSET(spell_effect, hit_rate,    2);
ASSERT_OFFSET(spell_effect, cast_range,  3);
ASSERT_OFFSET(spell_effect, area,        4);
ASSERT_OFFSET(spell_effect, mp_cost,     5);
ASSERT_OFFSET(spell_effect, target_side, 6);
ASSERT_SIZE(spell_effect, 7);

/* Requirement that fd2_item_command_menu_dispatch checks before a
 * USE_EFFECT_TELEPORT item (傳送法杖) is used. */
enum teleport_staff_rule {
    TELEPORT_STAFF_MIN_MP_MAX = 0x14 /* 20: the user's runtime_char.mp_max must be at least this; same value as the mp_cost of spell 0x17 (傳送術), which the use then deducts from mp_current */
};

/* ========================================================================
 * enemy_data  (10 bytes)
 *
 * .object3 table @ 0x61AF9, ENEMY_DATA_COUNT entries, indexed by
 * (unit id - UNIT_ID_BASE); read only through fd2_get_enemy_data_entry.
 * fd2_init_runtime_char_for_battle builds a unit from its entry and the
 * level of its spawn record: the *_per_level fields are multiplied by that
 * level, the other fields are copied as they are.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  copied to runtime_char.race_id */ /* enum race_id */
    uint8  job_id;              /* +1  copied to runtime_char.job_id */ /* enum job_id */
    uint16 hp_per_level;        /* +2  x level = hp_max and the starting hp_current */
    uint8  mp_per_level;        /* +4  x level = mp_max and the starting mp_current */
    uint8  ap_per_level;        /* +5  x level = runtime_char.base_ap */
    uint8  dp_per_level;        /* +6  x level = runtime_char.base_dp */
    uint8  dx_per_level;        /* +7  x level = runtime_char.base_dx */
    uint8  move_range;          /* +8  copied to runtime_char.move_range */
    uint8  exp_per_level;       /* +9  x the unit's level = EXP for defeating it */
} enemy_data;

ASSERT_OFFSET(enemy_data, race_id,       0);
ASSERT_OFFSET(enemy_data, job_id,        1);
ASSERT_OFFSET(enemy_data, hp_per_level,  2);
ASSERT_OFFSET(enemy_data, mp_per_level,  4);
ASSERT_OFFSET(enemy_data, ap_per_level,  5);
ASSERT_OFFSET(enemy_data, dp_per_level,  6);
ASSERT_OFFSET(enemy_data, dx_per_level,  7);
ASSERT_OFFSET(enemy_data, move_range,    8);
ASSERT_OFFSET(enemy_data, exp_per_level, 9);
ASSERT_SIZE(enemy_data, 10);

/* Number of entries of data_fd2_battle_enemy_data_table: one per unit id
 * 0x44-0x87. */
enum enemy_data_count {
    ENEMY_DATA_COUNT = 68
};

/* ========================================================================
 * character_base  (24 bytes)
 *
 * .object3 table @ 0x61DA1, 32 entries.
 * Layout from assets/tables/character_base.md.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  */ /* enum race_id */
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

/* Array lengths inside the table records below. */
enum table_record_dim {
    JOB_ALLOWED_ITEM_TYPE_SLOTS = 6,   /* item types one job may equip */
    SPELL_LEARNING_PAIR_COUNT   = 6,   /* (level, spell) pairs of one spell_learning_entry */
    CHAPTER_SHOP_WEAPON_SLOTS   = 12,  /* chapter_intro_metadata_entry.weapon_shop_items */
    CHAPTER_SHOP_ITEM_SLOTS     = 8    /* item_shop_items and mystery_shop_items */
};

/* ========================================================================
 * class_promotion_data_entry  (2 bytes)
 *
 * .object3 table @ 0x615FE, 36 entries, indexed by (promoted form_id - 0x20).
 * ======================================================================== */
typedef struct {
    uint8  job_id;              /* +0  job after the promotion */ /* enum job_id */
    uint8  mv_bonus;            /* +1  movement added by the promotion (0 = none) */
} class_promotion_data_entry;

ASSERT_OFFSET(class_promotion_data_entry, job_id,   0);
ASSERT_OFFSET(class_promotion_data_entry, mv_bonus, 1);
ASSERT_SIZE(class_promotion_data_entry, 2);

/* ========================================================================
 * job_allowed_items_entry  (7 bytes)
 *
 * .object3 table @ 0x6188A, 29 entries, indexed by job id.
 * ======================================================================== */
typedef struct {
    uint8  item_types[JOB_ALLOWED_ITEM_TYPE_SLOTS];  /* +0  item_effect type values the job may equip (0xFF = empty) */
    uint8  reserved_06;         /* +6  0x01 in every row; no code reads it */
} job_allowed_items_entry;

ASSERT_OFFSET(job_allowed_items_entry, item_types,  0);
ASSERT_OFFSET(job_allowed_items_entry, reserved_06, 6);
ASSERT_SIZE(job_allowed_items_entry, 7);

/* ========================================================================
 * spell_learning_entry  (12 bytes) = 6 x spell_learning_pair (2 bytes)
 *
 * .object3 table @ 0x626B3, 20 entries, indexed by
 * character_growth.spell_learning_idx.
 * ======================================================================== */
typedef struct {
    uint8  level;               /* +0  level at which the spell is learned (0xFF = empty) */
    uint8  spell_id;            /* +1  spell learned at that level */
} spell_learning_pair;

ASSERT_OFFSET(spell_learning_pair, level,    0);
ASSERT_OFFSET(spell_learning_pair, spell_id, 1);
ASSERT_SIZE(spell_learning_pair, 2);

typedef struct {
    spell_learning_pair pairs[SPELL_LEARNING_PAIR_COUNT];  /* +0 */
} spell_learning_entry;

ASSERT_OFFSET(spell_learning_entry, pairs, 0);
ASSERT_SIZE(spell_learning_entry, 12);

/* ========================================================================
 * chapter_intro_metadata_entry  (31 bytes)
 *
 * .object3 table @ 0x6238D, 26 entries, indexed by (chapter id - 1): entry 0
 * belongs to chapter id 1, the town before CH02.
 * ======================================================================== */
typedef struct {
    uint8  category;            /* +0x00  town screen appearance variant (0..2) */
    uint8  hotkey_cursor;       /* +0x01  menu cursor value at which the hidden-option hotkey works */
    uint8  hotkey_scancode;     /* +0x02  scan code of the hidden-option hotkey */
    uint8  weapon_shop_items[CHAPTER_SHOP_WEAPON_SLOTS];  /* +0x03  item ids, 0xFF ends the list */
    uint8  item_shop_items[CHAPTER_SHOP_ITEM_SLOTS];      /* +0x0F  item ids, 0xFF ends the list */
    uint8  mystery_shop_items[CHAPTER_SHOP_ITEM_SLOTS];   /* +0x17  item ids, 0xFF ends the list */
} chapter_intro_metadata_entry;

ASSERT_OFFSET(chapter_intro_metadata_entry, category,           0x00);
ASSERT_OFFSET(chapter_intro_metadata_entry, hotkey_cursor,      0x01);
ASSERT_OFFSET(chapter_intro_metadata_entry, hotkey_scancode,    0x02);
ASSERT_OFFSET(chapter_intro_metadata_entry, weapon_shop_items,  0x03);
ASSERT_OFFSET(chapter_intro_metadata_entry, item_shop_items,    0x0F);
ASSERT_OFFSET(chapter_intro_metadata_entry, mystery_shop_items, 0x17);
ASSERT_SIZE(chapter_intro_metadata_entry, 31);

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
#define SPELL_LEARNING_COUNT    20

/* Chapter intro metadata table entry count */
#define CHAPTER_INTRO_COUNT     26

/* .object3 table addresses (LE runtime) */
#define ADDR_ITEM_EFFECT_TABLE          0x602ACuL
#define ADDR_SPELL_EFFECT_TABLE         0x619FDuL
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

extern const class_promotion_data_entry data_fd2_battle_class_promotion_data_table[36];      /* 0x615FE */
extern const uint8 data_fd2_battle_movement_cost_table[580];                   /* 0x61646  20B per job, 29 rows */
extern const job_allowed_items_entry data_fd2_battle_job_allowed_items_table[29];            /* 0x6188A  29 rows (27 logical jobs + 2 reserved) */

extern const uint8 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[84]; /* 0x619A9 */
extern const uint8 *data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[21]; /* 0x61955 */
extern const uint8 *data_fd2_chapter_cutscene_event_script_ptr_table_106[106];   /* 0x627D8 */

extern const chapter_intro_metadata_entry data_fd2_chapter_intro_metadata_table[26];         /* 0x6238D */
extern const spell_learning_entry data_fd2_battle_spell_learning_table[20];                  /* 0x626B3 */
extern const uint8 data_fd2_orphan_packed3_table[299];                   /* 0x60181  3B per entry (orphan) */

/* ---- src/table/table.c ---- */
uint8 *fd2_get_item_effect_entry(int item_id);
const spell_effect *fd2_get_spell_effect_entry(int spell_id);
const enemy_data *fd2_get_enemy_data_entry(int idx);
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

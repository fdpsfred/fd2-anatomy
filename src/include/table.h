#ifndef TABLE_H
#define TABLE_H

#include "common.h"

#pragma pack(1)

/* Array lengths inside the table records below. */
enum table_record_dim {
    CHARACTER_BASE_SPELL_BITMAP_SIZE = 4,  /* character_base.initial_spell_bitmap: one byte short of SPELLS_KNOWN_BITMAP_SIZE */
    CHARACTER_BASE_EQUIPPED_SLOTS    = 2,  /* character_base.equipped_items */
    CHARACTER_BASE_CARRIED_SLOTS     = 4,  /* character_base.carried_items */
    JOB_ALLOWED_ITEM_TYPE_SLOTS      = 6,   /* item types one job may equip */
    SPELL_LEARNING_PAIR_COUNT        = 6,   /* (level, spell) pairs of one spell_learning_entry */
    CHAPTER_SHOP_WEAPON_SLOTS        = 12,  /* chapter_town_metadata_entry.weapon_shop_items */
    CHAPTER_SHOP_ITEM_SLOTS          = 8    /* item_shop_items and mystery_shop_items */
};

/* ========================================================================
 * item_effect  (23 bytes)
 *
 * .object3 table @ 0x602AD, 215 entries, indexed by item id; read only
 * through fd2_get_item_effect_entry.
 *
 * cast_range and area hold the range code that fd2_compute_aoe_targets takes
 * as its 4th argument (see spell_effect). target_side and player_target_side
 * hold its 6th argument, the team filter: 0 = team 0 (enemy) units, 1 = units
 * of any other team. The two fields are equal in every entry; an item without
 * a use effect has 5 in both, which matches no unit.
 * ======================================================================== */
typedef struct {
    uint8  type;                /* +0  item type */ /* enum item_type */
    int16  ap;                  /* +1  attack bonus while equipped */
    int16  ht;                  /* +3  hit bonus while equipped */
    int16  dp;                  /* +5  defense bonus while equipped */
    int16  ev;                  /* +7  evasion bonus while equipped */
    uint8  special_type;        /* +9  weapon special effect (0 = none) */ /* enum item_special_type */
    uint8  special_chance;      /* +10 percent parameter of special_type */
    uint8  range_min;           /* +11 weapon attack range: nearest distance */
    uint8  range_max;           /* +12 weapon attack range: farthest distance */
    uint8  use_effect;          /* +13 use effect (0 = cannot be used) */ /* enum item_use_effect */
    int16  use_param;           /* +14 parameter of use_effect (an amount or a spell id); two readers zero-extend it */
    uint8  cast_range;          /* +16 reach from the user (range code); the AI scans a straight line of (code - RANGE_CODE_STRAIGHT_BASE) steps for a code of RANGE_CODE_STRAIGHT_BASE and above */
    uint8  target_side;         /* +17 team filter of the use effect, seen from a player user; read by the AI only (TEAM_ENEMY inverts it, TEAM_NPC does not) */
    uint8  area;                /* +18 effect area around the chosen tile (range code) */
    uint16 price;               /* +19 buying price; the selling price is price * 3 / 4 */
    uint8  player_target_side;  /* +21 the same team filter as target_side; read by the player's item command only */
    uint8  unknown_16;          /* +22 read by no code; 0 in every entry */
} item_effect;

ASSERT_OFFSET(item_effect, type,               0);
ASSERT_OFFSET(item_effect, ap,                 1);
ASSERT_OFFSET(item_effect, ht,                 3);
ASSERT_OFFSET(item_effect, dp,                 5);
ASSERT_OFFSET(item_effect, ev,                 7);
ASSERT_OFFSET(item_effect, special_type,       9);
ASSERT_OFFSET(item_effect, special_chance,     10);
ASSERT_OFFSET(item_effect, range_min,          11);
ASSERT_OFFSET(item_effect, range_max,          12);
ASSERT_OFFSET(item_effect, use_effect,         13);
ASSERT_OFFSET(item_effect, use_param,          14);
ASSERT_OFFSET(item_effect, cast_range,         16);
ASSERT_OFFSET(item_effect, target_side,        17);
ASSERT_OFFSET(item_effect, area,               18);
ASSERT_OFFSET(item_effect, price,              19);
ASSERT_OFFSET(item_effect, player_target_side, 21);
ASSERT_OFFSET(item_effect, unknown_16,         22);
ASSERT_SIZE(item_effect, 23);

/* Item type codes: the values of item_effect.type, also listed per job in
 * job_allowed_items_entry.item_types. The names follow the items that carry
 * each type. Types without a name here belong to one item each: 0x09-0x0C the
 * beam weapons and guns (光束劍, 狙擊槍, 光束槍, 光束炮), 0x0D-0x14 the natural
 * weapons of monsters (拳頭 .. 空雷震), 0x1C-0x1F the hides of monsters
 * (硬皮 .. 虛無護甲). No item has type 0x02. */
enum item_type {
    ITEM_TYPE_SWORD         = 0x01, /* swords and knives (短劍 .. 地獄刀), 雷神鞭, the breath attacks of monsters (火燄, 冰燄, 黑暗波) and the blank and placeholder entries */
    ITEM_TYPE_SPEAR         = 0x03, /* spears, lances and halberds (刺矛 .. 巨神戟) */
    ITEM_TYPE_AXE           = 0x04, /* axes and war hammers (手斧 .. 魔神斧) */
    ITEM_TYPE_BOW           = 0x05, /* bows (短弓 .. 風神弓, 十字弓, 水晶弓, 火神弓) */
    ITEM_TYPE_STAFF         = 0x06, /* staves, maces and rods (長棍 .. 光之杖, 傳送法杖) */
    ITEM_TYPE_CLAW          = 0x07, /* claws, knuckles and rings (鐵指套 .. 魔龍爪, 鬥神指環) */
    ITEM_TYPE_MECH_ARM      = 0x08, /* 威力手臂 .. 衝擊手臂 */
    ITEM_TYPE_CLOTHES       = 0x15, /* 布衣 .. 元素護體, 王袍, 巨岩鎧, 魔岩鎧 */
    ITEM_TYPE_LEATHER_ARMOR = 0x16, /* 皮甲 .. 雷神服 */
    ITEM_TYPE_MAIL_ARMOR    = 0x17, /* 環狀甲 .. 龍鱗甲 */
    ITEM_TYPE_PLATE_ARMOR   = 0x18, /* 鎧甲 .. 龍神鎧甲, 魔神甲 */
    ITEM_TYPE_ROBE          = 0x19, /* 長袍 .. 天之袍, 地之袍, 水之袍 */
    ITEM_TYPE_MARTIAL_WEAR  = 0x1A, /* 武道服 .. 武神護甲, 鬥士護甲 */
    ITEM_TYPE_MECH_ARMOR    = 0x1B, /* 戰鬥裝甲 .. 特殊裝甲, 大地裝甲 */
    ITEM_TYPE_CONSUMABLE    = 0x20, /* consumables (藥草 .. 速度藥水, 魔法水, 水晶粒, 生命之實, 魔力水晶, 風精之羽, 修理套件); also the first type that is not equipment: every type below it is a weapon or an armor */
    ITEM_TYPE_GEM           = 0x21, /* 綠寶石, 紅寶石, 藍寶石, 鑽石 */
    ITEM_TYPE_SPECIAL       = 0x22  /* promotion items, plot items and the usable eye items (聖者之戒 .. 白金徽章, 天空之鑰, 飛龍卵, 控制中樞 .. 火之眼) */
};

/* The boundary between weapon types and armor types of enum item_type. */
enum item_type_range {
    ITEM_TYPE_WEAPON_LAST = 0x14, /* last weapon type: a type above it (and below ITEM_TYPE_CONSUMABLE) is an armor */
    ITEM_TYPE_ARMOR_FIRST = 0x15  /* first armor type: a type below it is a weapon */
};

/* Weapon special effects: the values of item_effect.special_type. */
enum item_special_type {
    ITEM_SPECIAL_POISON        = 0x02, /* special_chance percent chance to poison the defender for 2 to 5 turns */
    ITEM_SPECIAL_DOUBLE_ATTACK = 0x03, /* the attack hits twice */
    ITEM_SPECIAL_CRIT_BONUS    = 0x04  /* special_chance is added to the critical hit chance */
};

/* Item use-effect codes: the values of item_effect.use_effect, dispatched by
 * fd2_apply_use_effect_dispatch. "param" is the use parameter of the same
 * entry (item_effect.use_param). 0 means the item cannot be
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
    USE_EFFECT_BEAM_SPELL_DAMAGE  = 0x18  /* same as USE_EFFECT_SPELL_DAMAGE when used; the AI scores it by param itself instead of the spell's damage */
};

/* ========================================================================
 * spell_effect  (7 bytes)
 *
 * .object3 table @ 0x619FD, 36 entries, indexed by spell id; read only
 * through fd2_get_spell_effect_entry.
 *
 * cast_range and area hold the range code that fd2_compute_aoe_targets takes
 * as its 4th argument: below RANGE_CODE_STRAIGHT_BASE a flood-fill step
 * limit, RANGE_CODE_STRAIGHT_BASE and above a cross (centre row and centre
 * column) of half-length (code - RANGE_CODE_STRAIGHT_BASE).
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
 * .object3 table @ 0x61DA1, 32 entries, indexed by character id (0x00-0x1F);
 * read only through fd2_get_char_base_entry.
 *
 * fd2_init_runtime_char_from_base_growth (a character joins the party) reads
 * every field. fd2_init_runtime_char_for_battle (a spawn record with a
 * character id) reads race_id, job_id, hp, mp, move_range, ap, dp and dx
 * only; level, items and spells come from the spawn record there.
 * ======================================================================== */
typedef struct {
    uint8  race_id;             /* +0  copied to runtime_char.race_id */ /* enum race_id */
    uint8  job_id;              /* +1  copied to runtime_char.job_id */ /* enum job_id */
    uint8  level;               /* +2  level on joining the party; fd2_init_runtime_char_for_battle takes the level from the spawn record instead */
    uint16 hp;                  /* +3  HP at level 1; the growth table adds its per-level HP times (level - 1) */
    uint16 mp;                  /* +5  MP at level 1; the growth table adds its per-level MP times (level - 1) */
    uint8  move_range;          /* +7  copied to runtime_char.move_range */
    uint8  initial_spell_bitmap[CHARACTER_BASE_SPELL_BITMAP_SIZE];  /* +8  spells known on joining: the first 4 bytes of runtime_char.spells_known_bitmap */
    uint8  equipped_items[CHARACTER_BASE_EQUIPPED_SLOTS];           /* +12 item ids put into inventory slots 0 and 1 as SLOT_EQUIPPED on joining */
    uint8  carried_items[CHARACTER_BASE_CARRIED_SLOTS];             /* +14 item ids put into inventory slots 2-5 on joining (0xFF = empty slot) */
    uint16 ap;                  /* +18 AP at level 0; the growth table adds its per-level AP times level */
    uint16 dp;                  /* +20 DP at level 0; the growth table adds its per-level DP times level */
    uint16 dx;                  /* +22 DX at level 0; the growth table adds its per-level DX times level */
} character_base;

ASSERT_OFFSET(character_base, race_id,              0);
ASSERT_OFFSET(character_base, job_id,               1);
ASSERT_OFFSET(character_base, level,                2);
ASSERT_OFFSET(character_base, hp,                   3);
ASSERT_OFFSET(character_base, mp,                   5);
ASSERT_OFFSET(character_base, move_range,           7);
ASSERT_OFFSET(character_base, initial_spell_bitmap, 8);
ASSERT_OFFSET(character_base, equipped_items,       12);
ASSERT_OFFSET(character_base, carried_items,        14);
ASSERT_OFFSET(character_base, ap,                   18);
ASSERT_OFFSET(character_base, dp,                   20);
ASSERT_OFFSET(character_base, dx,                   22);
ASSERT_SIZE(character_base, 24);

/* ========================================================================
 * stat_growth_range  (2 bytes)
 *
 * Per-level growth bounds of one stat. fd2_roll_stat_gain_and_show_message
 * rolls the gain of a level-up or a promotion as min + rng % (max - min),
 * or exactly min when max equals min.
 * ======================================================================== */
typedef struct {
    uint8  min;                 /* +0  smallest gain */
    uint8  max;                 /* +1  exclusive upper bound of the gain (largest gain + 1); equal to min = the gain is always min */
} stat_growth_range;

ASSERT_OFFSET(stat_growth_range, min, 0);
ASSERT_OFFSET(stat_growth_range, max, 1);
ASSERT_SIZE(stat_growth_range, 2);

/* ========================================================================
 * character_growth  (11 bytes)
 *
 * .object3 table @ 0x620A1, 68 entries, indexed by form id (0x00-0x43:
 * characters and promoted forms); read only through
 * fd2_get_char_growth_entry.
 *
 * A newly built character starts with base + min * level for AP, DP and DX
 * and base + min * (level - 1) for HP and MP; each later level-up or
 * promotion rolls one gain per stat from its range.
 * ======================================================================== */
typedef struct {
    stat_growth_range ap;       /* +0  AP */
    stat_growth_range dp;       /* +2  DP */
    stat_growth_range dx;       /* +4  DX */
    stat_growth_range hp;       /* +6  HP maximum */
    stat_growth_range mp;       /* +8  MP maximum */
    uint8  spell_learning_idx;  /* +10 index into data_fd2_battle_spell_learning_table; SPELL_LEARNING_IDX_NONE = learns no spell */
} character_growth;

ASSERT_OFFSET(character_growth, ap,                 0);
ASSERT_OFFSET(character_growth, dp,                 2);
ASSERT_OFFSET(character_growth, dx,                 4);
ASSERT_OFFSET(character_growth, hp,                 6);
ASSERT_OFFSET(character_growth, mp,                 8);
ASSERT_OFFSET(character_growth, spell_learning_idx, 10);
ASSERT_SIZE(character_growth, 11);

/* Sentinel of character_growth.spell_learning_idx. */
enum spell_learning_idx_sentinel {
    SPELL_LEARNING_IDX_NONE = 0xFF  /* the form learns no spell on level-up */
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
    uint8  item_types[JOB_ALLOWED_ITEM_TYPE_SLOTS];  /* +0  item types the job may equip; 0xFF = empty slot, and the type 2 listed for job 7 matches no item */ /* enum item_type */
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
 * chapter_town_metadata_entry  (31 bytes)
 *
 * .object3 table @ 0x6238D, 26 entries, indexed by (chapter id - 1): entry 0
 * belongs to chapter id 1, the town before CH02.
 * ======================================================================== */
typedef struct {
    uint8  category;            /* +0x00  town screen appearance variant (0..2) */
    uint8  hotkey_cursor;       /* +0x01  menu cursor value at which the hidden-option hotkey works */
    uint8  hotkey_scancode;     /* +0x02  scan code of the hidden-option hotkey, a function key with Shift, Ctrl or Alt (0x54..0x71) */
    uint8  weapon_shop_items[CHAPTER_SHOP_WEAPON_SLOTS];  /* +0x03  item ids, 0xFF ends the list */
    uint8  item_shop_items[CHAPTER_SHOP_ITEM_SLOTS];      /* +0x0F  item ids, 0xFF ends the list */
    uint8  mystery_shop_items[CHAPTER_SHOP_ITEM_SLOTS];   /* +0x17  item ids, 0xFF ends the list */
} chapter_town_metadata_entry;

ASSERT_OFFSET(chapter_town_metadata_entry, category,           0x00);
ASSERT_OFFSET(chapter_town_metadata_entry, hotkey_cursor,      0x01);
ASSERT_OFFSET(chapter_town_metadata_entry, hotkey_scancode,    0x02);
ASSERT_OFFSET(chapter_town_metadata_entry, weapon_shop_items,  0x03);
ASSERT_OFFSET(chapter_town_metadata_entry, item_shop_items,    0x0F);
ASSERT_OFFSET(chapter_town_metadata_entry, mystery_shop_items, 0x17);
ASSERT_SIZE(chapter_town_metadata_entry, 31);

/* ========================================================================
 * attack_anim_script  (variable length)
 *
 * One weapon attack-hit animation script in
 * data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b, reached through
 * data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 and
 * fd2_get_attack_anim_pattern_for_weapon: a step count followed by
 * step_count steps, 1 + 2 * step_count bytes in all. steps is declared with
 * one element; a script has step_count of them.
 * ======================================================================== */

/* sfx_id of an attack_anim_step that plays no sound. */
enum attack_anim_sfx {
    ATTACK_ANIM_NO_SFX = 0xFF
};

typedef struct {
    uint8  sprite_id;           /* +0  UI sprite drawn over the defender's tile in this step */
    uint8  sfx_id;              /* +1  sound played in this step, ATTACK_ANIM_NO_SFX = none */
} attack_anim_step;

ASSERT_OFFSET(attack_anim_step, sprite_id, 0);
ASSERT_OFFSET(attack_anim_step, sfx_id,    1);
ASSERT_SIZE(attack_anim_step, 2);

typedef struct {
    uint8            step_count; /* +0  number of steps */
    attack_anim_step steps[1];   /* +1  step_count steps (variable length) */
} attack_anim_script;

ASSERT_OFFSET(attack_anim_script, step_count, 0);
ASSERT_OFFSET(attack_anim_script, steps,      1);
ASSERT_SIZE(attack_anim_script, 3);

#pragma pack()

/* Entry counts of the .object3 record tables; each equals the length of the
 * table's declaration below and the distance to the next table. */
enum table_entry_count {
    ITEM_COUNT                  = 215, /* data_fd2_battle_item_effect_table, item ids 0x00-0xD6 */
    SPELL_COUNT                 = 36,  /* data_fd2_battle_spell_effect_table, spell ids 0x00-0x23 */
    CHARACTER_BASE_COUNT        = 32,  /* data_fd2_battle_character_base_table */
    CHARACTER_GROWTH_COUNT      = 68,  /* data_fd2_battle_character_growth_table */
    SPELL_LEARNING_COUNT        = 20,  /* data_fd2_battle_spell_learning_table */
    CHAPTER_TOWN_METADATA_COUNT = 26   /* data_fd2_chapter_town_metadata_table, chapter ids 1..26 */
};

/* Entry of data_fd2_battle_movement_cost_table for terrain closed to the job. The
 * path searches only subtract it (0x4E188, 0x4E34A), so an AI search with 28 steps
 * (0x14C72) can still cross one such tile. fd2_wait_for_action_target_input refuses
 * it as a teleport destination (TARGET_SELECT_TELEPORT_DEST). */
enum movement_cost {
    MOVEMENT_COST_IMPASSABLE = 0x14
};

/* ---- globals ---- */
extern const item_effect data_fd2_battle_item_effect_table[215];        /* 0x602AD */
extern const spell_effect data_fd2_battle_spell_effect_table[36];       /* 0x619FD */
extern const enemy_data  data_fd2_battle_enemy_data_table[68];          /* 0x61AF9 */
extern const character_base data_fd2_battle_character_base_table[32];   /* 0x61DA1 */
extern const character_growth  data_fd2_battle_character_growth_table[68];    /* 0x620A1 */

extern const class_promotion_data_entry data_fd2_battle_class_promotion_data_table[36];      /* 0x615FE */
extern const uint8 data_fd2_battle_movement_cost_table[580];                   /* 0x61646  20B per job, 29 rows */
extern const job_allowed_items_entry data_fd2_battle_job_allowed_items_table[29];            /* 0x6188A  one row per job id (JOB_COUNT) */

extern const uint8 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[84]; /* 0x619A9 */
extern const attack_anim_script *const data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[21]; /* 0x61955 */
extern const uint8 *const data_fd2_chapter_cutscene_event_script_ptr_table_106[106];   /* 0x627D8 */

extern const chapter_town_metadata_entry data_fd2_chapter_town_metadata_table[26];         /* 0x6238D */
extern const spell_learning_entry data_fd2_battle_spell_learning_table[20];                  /* 0x626B3 */
extern const uint8 data_fd2_orphan_packed3_table[300];                   /* 0x60181  3B per entry (orphan) */

/* ---- src/table/table.c ---- */
const item_effect *fd2_get_item_effect_entry(int item_id);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_get_item_effect_entry modify [eax ebx ecx edx];
const spell_effect *fd2_get_spell_effect_entry(int spell_id);
#pragma aux fd2_get_spell_effect_entry modify [eax ebx ecx edx];
const enemy_data *fd2_get_enemy_data_entry(int idx);
#pragma aux fd2_get_enemy_data_entry modify [eax ebx ecx edx];
const character_base *fd2_get_char_base_entry(uint32 idx);
#pragma aux fd2_get_char_base_entry modify [eax ebx ecx edx];
const character_growth *fd2_get_char_growth_entry(int idx);
#pragma aux fd2_get_char_growth_entry modify [eax ebx ecx edx];
const chapter_town_metadata_entry *fd2_get_chapter_town_metadata_entry(int /* enum chapter_id */ chapter_id);
#pragma aux fd2_get_chapter_town_metadata_entry modify [eax ebx ecx edx];
uint8 *fd2_get_spell_learning_entry(int idx);
#pragma aux fd2_get_spell_learning_entry modify [eax ebx ecx edx];
const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id);
#pragma aux fd2_get_class_promotion_data_entry modify [eax ebx ecx edx];
const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon(int weapon_type);
#pragma aux fd2_get_attack_anim_pattern_for_weapon modify [eax ebx ecx edx];
uint8 *fd2_get_job_allowed_items_table_entry(int job_id);
#pragma aux fd2_get_job_allowed_items_table_entry modify [eax ebx ecx edx];
uint8 *fd2_get_movement_cost_table_for_job(int job_id);
#pragma aux fd2_get_movement_cost_table_for_job modify [eax ebx ecx edx];
const uint8 *fd2_get_cutscene_event_script(int event_id);
#pragma aux fd2_get_cutscene_event_script modify [eax ebx ecx edx];
uint8 *fd2_get_orphan_packed3_table_entry(int idx);

#endif /* TABLE_H */

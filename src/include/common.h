#ifndef COMMON_H
#define COMMON_H

/* Shared header: basic integer types and the types and constants used by
 * more than one subsystem. */

typedef unsigned char   uint8;
typedef signed char     int8;
typedef unsigned short  uint16;
typedef signed short    int16;
typedef unsigned long   uint32;
typedef signed long     int32;

#include <stddef.h>     /* offsetof, for the layout assertions below */

/* Compile-time layout assertions: every struct asserts each field's offset and
 * its total size against the original layout. A false condition makes the array
 * size -1 and the compile fails. They are typedefs because a file-scope array
 * declaration in a header would be a tentative definition, allocating one byte
 * of storage in every module; a typedef reserves no storage and emits no code. */
#define ASSERT_OFFSET(type, field, offset) \
    typedef char type##_##field##_offset_check[offsetof(type, field) == (offset) ? 1 : -1]
#define ASSERT_SIZE(type, size) \
    typedef char type##_size_check[sizeof(type) == (size) ? 1 : -1]

/* ========================================================================
 * runtime_char  (80 bytes = 0x50)
 *
 * Per-unit battle state. The battle array (0x60 records) is pointed to by
 * data_fd2_battle_runtime_char_array_ptr (0x53A45); the party roster buffer
 * (0x20 records, pointed to by 0x53BF7) and the dialog speaker pointer
 * (0x53C1B) use the same layout.
 * ======================================================================== */

enum runtime_char_const {
    RUNTIME_CHAR_SIZE        = 0x50,  /* bytes per record */
    INVENTORY_SLOT_COUNT     = 8,     /* inventory slots per unit */
    SPELLS_KNOWN_BITMAP_SIZE = 5,     /* 40 spells x 1 bit */
    BATTLE_CHAR_CAPACITY     = 0x60,  /* records in the battle array */
    ROSTER_CHAR_CAPACITY     = 0x20   /* records in the party roster buffer */
};

/* runtime_char.facing */
enum facing {
    FACING_DOWN  = 0,
    FACING_LEFT  = 1,
    FACING_UP    = 2,
    FACING_RIGHT = 3,
    FACING_COUNT = 4    /* number of facing values */
};

/* Chapter ids: the value of data_fd2_chapter_current_chapter_id. chapter_id
 * counts from 0, one less than the chapter number the player sees. */
enum chapter_id {
    CH01 = 0x00, CH02 = 0x01, CH03 = 0x02, CH04 = 0x03, CH05 = 0x04,
    CH06 = 0x05, CH07 = 0x06, CH08 = 0x07, CH09 = 0x08, CH10 = 0x09,
    CH11 = 0x0A, CH12 = 0x0B, CH13 = 0x0C, CH14 = 0x0D, CH15 = 0x0E,
    CH16 = 0x0F, CH17 = 0x10, CH18 = 0x11, CH19 = 0x12, CH20 = 0x13,
    CH21 = 0x14, CH22 = 0x15, CH23 = 0x16, CH24 = 0x17, CH25 = 0x18,
    CH26 = 0x19, CH27 = 0x1A, CH28 = 0x1B, CH29 = 0x1C, CH30 = 0x1D,
    CH30_ENDING_MAP     = 0x1E, /* ending map after CH30: fd2_chapter_30_end advances to it, fd2_play_final_chapter_30_ending loads it */
    CH01_PROLOGUE_MAP_B = 0x1F, /* second prologue map, set by fd2_chapter_01_init before the CH01 battle */
    CH01_PROLOGUE_MAP_A = 0x20  /* first prologue map, set by fd2_chapter_01_init */
};

/* runtime_char.flags bits */
enum char_flag {
    CHARFLAG_DEAD       = 0x01,
    CHARFLAG_CANNOT_ACT = 0x04,  /* tested before acting; no code sets it */
    CHARFLAG_ACTED      = 0x80   /* acted this turn */
};

/* runtime_char.team */
enum team {
    TEAM_ENEMY  = 0,
    TEAM_NPC    = 1,  /* computer-controlled ally */
    TEAM_PLAYER = 2
};

/* Team filter taken by fd2_compute_aoe_targets (6th argument) and
 * fd2_scan_chars_within_manhattan_range (5th argument): which units count,
 * by runtime_char.team. Any other value (an item without a use effect stores
 * 5) matches no unit. The AI inverts an item's or spell's target_side for an
 * enemy actor: TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any other
 * value TEAM_FILTER_ENEMY. fd2_scan_chars_along_line_with_team_filter takes a
 * different, two-valued filter. */
enum team_filter {
    TEAM_FILTER_ENEMY     = 0, /* team == TEAM_ENEMY */
    TEAM_FILTER_NOT_ENEMY = 1, /* team != TEAM_ENEMY: NPC allies and the player's units */
    TEAM_FILTER_NPC       = 2, /* team == TEAM_NPC */
    TEAM_FILTER_PLAYER    = 3  /* team == TEAM_PLAYER */
};

/* Range code: the reach value held in the cast_range and area fields of
 * item_effect and spell_effect, the 4th argument of fd2_compute_aoe_targets.
 * A code below RANGE_CODE_STRAIGHT_BASE is a flood-fill step limit; a code at
 * or above it reaches (code - RANGE_CODE_STRAIGHT_BASE) tiles in straight
 * lines: fd2_compute_aoe_targets marks the centre row and column to that
 * half-length, and the AI line scans walk that many steps. */
enum range_code {
    RANGE_CODE_STRAIGHT_BASE = 0x10
};

/* inventory_slot.flags bits. The game stores the byte whole: SLOT_EMPTY,
 * SLOT_EQUIPPED, or 0 for a slot that holds an unequipped item. */
enum inventory_slot_flag {
    SLOT_EQUIPPED = 0x40,  /* the item in the slot is equipped */
    SLOT_EMPTY    = 0x80   /* the slot holds no item */
};

/* Item id that marks an entry without an item in the item lists units are
 * made from (char_spawn_record.item_ids, character_base.carried_items).
 * item_ids[2..7] and carried_items entries equal to it give their inventory
 * slot SLOT_EMPTY. When item_ids[0] equals it, item_ids[1] moves to slot 0
 * and slot 1 gets SLOT_EMPTY; item_ids[1] is never compared with it. */
enum item_id_marker {
    ITEM_ID_EMPTY = 0xFF
};

/* The equip logic sorts equipped items into two classes by item id alone and
 * keeps at most one equipped item per class. */
enum equip_class_item_range {
    EQUIP_CLASS_ARMOR_FIRST_ITEM = 0x80  /* item ids below it are the weapon class, ids from it on the armor class */
};

/* Kind argument of fd2_find_equipped_item_by_kind: the equip class to look
 * for. The function only tests the argument for zero. */
enum equip_class {
    EQUIP_CLASS_WEAPON = 0,  /* equipped item with an id below EQUIP_CLASS_ARMOR_FIRST_ITEM */
    EQUIP_CLASS_ARMOR  = 1   /* any non-zero value: equipped item with an id of EQUIP_CLASS_ARMOR_FIRST_ITEM or above; no caller passes it */
};

/* Index into runtime_char.status_turns; each entry counts the turns left. */
enum status_slot {
    STATUS_AP_UP      = 0,
    STATUS_DP_UP      = 1,
    STATUS_DX_UP      = 2,
    STATUS_POISON     = 3,
    STATUS_PARALYSIS  = 4,
    STATUS_SILENCE    = 5,
    STATUS_SLOT_COUNT = 6
};

/* Status effect values. */
enum status_effect_rule {
    STATUS_POISON_DAMAGE_DIVISOR = 0xA, /* 10: poison takes hp_max / this HP at the start of the unit's phase (fd2_tick_status_effects_and_show_messages) */
    STATUS_DX_UP_BONUS         = 0xF, /* 15: added to both hit and evade while status_turns[STATUS_DX_UP] is not 0 */
    STATUS_INFLICT_DAMAGE_BASE = 0xA, /* 10: base_damage fd2_cast_status_inflict_spell passes to fd2_apply_damage_and_award_xp when the status takes hold; the damage formula makes it 9 before HP is floored at 0 */
    STATUS_INFLICT_CHANCE_PERCENT = 0x32, /* 50: fd2_cast_status_inflict_spell lands the status only when (rng % 100) is below this */
    STATUS_CURE_HEAL_BASE      = 0xA  /* 10: base_heal fd2_cast_status_cure_spell passes to fd2_apply_hp_heal_and_award_xp for a cured unit; the heal formula makes it 9 before HP is capped at hp_max */
};

/* drop_record.kind: what a unit leaves behind when it dies */
enum drop_kind {
    DROP_ITEM   = 0,     /* param = item_id */
    DROP_GOLD   = 1,     /* param = gold amount */
    DROP_EVENT  = 2,     /* param = index into the drop event handler table */
    DROP_DIALOG = 3,     /* param = text page */
    DROP_NONE   = 0xFF
};

/* runtime_char.ai_class: the low 4 bits select the AI behavior dispatched by
 * fd2_enemy_turn_action_dispatcher; bits 6 and 7 are flags. Bit 0 is part of
 * the class value (fd2_score_spell_candidate tests it as such). */
enum ai_class {
    AI_CLASS_ATTACK_SEEK_ADVANCE = 0,   /* attack, else reposition, else advance, else rest */
    AI_CLASS_ATTACK_SEEK         = 1,   /* attack, else reposition, else rest */
    AI_CLASS_ATTACK_ONLY         = 2,   /* attack, else physical attack scoring; rest if that returns 0 */
    AI_CLASS_ATTACK_CHASE_CHAR   = 3,   /* attack, else walk to char ai_param1 */
    AI_CLASS_MOVE_TO_TILE        = 4,   /* walk to (ai_param1, ai_param2) */
    AI_CLASS_ATTACK_LOOT_TILE    = 5,   /* attack, else go loot tile event ai_tile_event */
    AI_CLASS_END_TURN            = 6,   /* no action; the turn still ends normally */
    AI_CLASS_ESCAPE_AT_TILE      = 7,   /* walk to (ai_param1, ai_param2), leave the map there */
    AI_CLASS_SKIP_TURN           = 8,   /* return at once, no end-of-turn handling */
    AI_CLASS_FOLLOW_CHAR         = 9,   /* walk to char ai_param1 without attacking */
    AI_CLASS_ATTACK_MOVE_TO_TILE = 10,  /* attack, else walk to (ai_param1, ai_param2) */
    AI_CLASS_SCORED_ACTION       = 11,  /* cast if spell score >= 6; then attack if physical score >= 6, else reposition, else rest */
    AI_CLASS_MASK                = 0x0F,
    AI_FLAG_PREFER_PHYSICAL      = 0x40,  /* on a tie, attack physically */
    AI_FLAG_HEAL_ITEM_PRIORITY   = 0x80   /* healing-item score x3 for this target */
};

/* Character ids: the number space shared by runtime_char.form_id and
 * runtime_char.char_id. 0x00-0x1F are the characters, 0x20-0x43 their promoted
 * forms (form_id only: basic form + 0x20, or + 0x32 with the class-change item),
 * 0x44-0x87 the units built from enemy_data. */
enum char_id {
    CHAR_SOL                     = 0x00, /* 索爾 */
    CHAR_HANNO                   = 0x01, /* 哈諾 */
    CHAR_TINO                    = 0x02, /* 鐵諾 */
    CHAR_HAWAT                   = 0x03, /* 哈瓦特 */
    CHAR_ARES                    = 0x04, /* 亞雷斯 */
    CHAR_LORNA                   = 0x05, /* 洛娜 */
    CHAR_LAITEN                  = 0x06, /* 萊汀 */
    CHAR_LANCELOT                = 0x07, /* 蘭斯洛特 */
    CHAR_CELIA                   = 0x08, /* 希莉亞 */
    CHAR_YUNI                    = 0x09, /* 悠妮 */
    CHAR_MARIN                   = 0x0A, /* 瑪琳 */
    CHAR_SOPHIA                  = 0x0B, /* 索菲亞 */
    CHAR_KELLY                   = 0x0C, /* 凱麗 */
    CHAR_BECKWITH                = 0x0D, /* 貝克威 */
    CHAR_SHAN                    = 0x0E, /* 珊 */
    CHAR_SECOBANLE               = 0x0F, /* 塞可邦勒 */
    CHAR_KAILAS                  = 0x10, /* 凱拉斯 */
    CHAR_MIASTOD                 = 0x11, /* 米亞斯多德 */
    CHAR_MITTI                   = 0x12, /* 蜜蒂 */
    CHAR_RODMAN                  = 0x13, /* 羅德曼 */
    CHAR_SARA                    = 0x14, /* 莎拉 */
    CHAR_JONAH                   = 0x15, /* 約拿 */
    CHAR_KARIS                   = 0x16, /* 卡里斯 */
    CHAR_ROLAND                  = 0x17, /* 羅蘭 */
    CHAR_SYLPHA                  = 0x18, /* 希爾法 */
    CHAR_SHEDO                   = 0x19, /* 謝多 */
    CHAR_SAINT_KOLAS             = 0x1A, /* 聖寇拉斯 */
    CHAR_BANAROSIA               = 0x1B, /* 巴拿羅西亞 */
    CHAR_DAKSE                   = 0x1C, /* 達克塞 */
    CHAR_AZIMEGI                 = 0x1D, /* 亞齊梅吉 */
    CHAR_GAIA                    = 0x1E, /* 蓋亞 */
    CHAR_WARD                    = 0x1F, /* 渥德 */
    /* promoted forms 0x20-0x43: only the ones the code names by literal */
    CHAR_SOL_SWORD_MASTER        = 0x20, /* 索爾 promoted to 劍聖 */
    CHAR_TINO_SWORD_MASTER       = 0x22, /* 鐵諾 promoted to 劍聖 */
    CHAR_ARES_HOLY_KNIGHT        = 0x24, /* 亞雷斯 promoted to 聖騎士 */
    CHAR_LORNA_HOLY_KNIGHT       = 0x25, /* 洛娜 promoted to 聖騎士 */
    CHAR_BECKWITH_SNIPER         = 0x2D, /* 貝克威 promoted to 狙擊手 */
    CHAR_YUNI_SUMMONER           = 0x34, /* 悠妮 promoted to 召喚師 */
    CHAR_ARES_DRAGON_KNIGHT      = 0x36, /* 亞雷斯 promoted to 龍騎士 */
    CHAR_LORNA_DRAGON_KNIGHT     = 0x37, /* 洛娜 promoted to 龍騎士 */
    /* units 0x44-0x87 */
    UNIT_SOLDIER_ALLY            = 0x44, /* 士兵 */
    UNIT_CAVALRY_ALLY            = 0x45, /* 騎兵 */
    UNIT_MERCENARY_ALLY          = 0x46, /* 傭兵 */
    UNIT_LEOPARDFOLK_ALLY        = 0x47, /* 豹人 */
    UNIT_ELF_ALLY                = 0x48, /* 精靈 */
    UNIT_DRAGONKIN_ALLY          = 0x49, /* 龍人 */
    UNIT_DEMON_UNUSED            = 0x4A, /* 惡魔 */
    UNIT_UNUSED_4B               = 0x4B, /* blank name page; its DATO.DAT portrait is the speaker of the system dialogs (save, quit, chapter transition, sortie, errors) */
    UNIT_SOLDIER                 = 0x4C, /* 士兵 */
    UNIT_ELITE_WARRIOR           = 0x4D, /* 精英戰士 */
    UNIT_ARMORED_WARRIOR         = 0x4E, /* 鎧甲武士 */
    UNIT_MERCENARY               = 0x4F, /* 傭兵 */
    UNIT_DARK_WARRIOR            = 0x50, /* 黑暗戰士 */
    UNIT_BERSERKER               = 0x51, /* 狂戰士 */
    UNIT_CAVALRY                 = 0x52, /* 騎兵 */
    UNIT_ASSAULT_CAVALRY         = 0x53, /* 突擊騎兵 */
    UNIT_HELL_KNIGHT             = 0x54, /* 地獄騎士 */
    UNIT_DARK_KNIGHT             = 0x55, /* 黑暗騎士 */
    UNIT_DRAGON_KNIGHT           = 0x56, /* 龍騎士 */
    UNIT_ARCHER                  = 0x57, /* 弓箭手 */
    UNIT_DARK_ARCHER             = 0x58, /* 黑暗射手 */
    UNIT_SNIPER                  = 0x59, /* 狙擊手 */
    UNIT_MAGICIAN                = 0x5A, /* 魔法師 */
    UNIT_DARK_MAGE               = 0x5B, /* 黑暗法師 */
    UNIT_SORCERER                = 0x5C, /* 巫師 */
    UNIT_CLERIC                  = 0x5D, /* 僧侶 */
    UNIT_DARK_CLERIC             = 0x5E, /* 黑暗僧侶 */
    UNIT_HIGH_PRIEST             = 0x5F, /* 大祭師 */
    UNIT_THIEF                   = 0x60, /* 盜賊 */
    UNIT_THIEF_BOSS              = 0x61, /* 盜賊頭目 */
    UNIT_SHADOW_NINJA            = 0x62, /* 影之忍者 */
    UNIT_DARK_ASSASSIN           = 0x63, /* 黑暗殺手 */
    UNIT_MARTIAL_ARTIST          = 0x64, /* 武術家 */
    UNIT_DARK_GLADIATOR          = 0x65, /* 黑暗鬥士 */
    UNIT_ORC                     = 0x66, /* 獸人 */
    UNIT_ORC_CAPTAIN             = 0x67, /* 獸人隊長 */
    UNIT_FIRE_DRAGON             = 0x68, /* 火龍 */
    UNIT_THUNDER_DRAGON          = 0x69, /* 雷龍 */
    UNIT_DRAGONKIN_WARRIOR       = 0x6A, /* 龍人戰士 */
    UNIT_DRAGONKIN_MAGE          = 0x6B, /* 龍人法師 */
    UNIT_DEVIL                   = 0x6C, /* 魔鬼 */
    UNIT_DEMON                   = 0x6D, /* 惡魔 */
    UNIT_ARCHDEMON               = 0x6E, /* 大惡魔 */
    UNIT_MECH_SOLDIER            = 0x6F, /* 機甲兵 */
    UNIT_MECH_ASSAULT_TROOPER    = 0x70, /* 機甲突擊兵 */
    UNIT_BEAM_TURRET             = 0x71, /* 光束砲座 */
    UNIT_MECH_GUNNER             = 0x72, /* 機甲射手 */
    UNIT_MECH_GUARD              = 0x73, /* 機甲守衛 */
    UNIT_MECH_CAPTAIN            = 0x74, /* 機甲隊長 */
    UNIT_KATNA                   = 0x75, /* 卡特那 */
    UNIT_LAITEN_ENEMY            = 0x76, /* 萊汀 */
    UNIT_SAKA                    = 0x77, /* 薩卡 */
    UNIT_MARL                    = 0x78, /* 瑪爾 */
    UNIT_SWAMP_MONSTER           = 0x79, /* 沼澤怪物 */
    UNIT_EARTH_FIEND             = 0x7A, /* 地魔神 */
    UNIT_WATER_FIEND             = 0x7B, /* 水魔神 */
    UNIT_WIND_FIEND              = 0x7C, /* 風魔神 */
    UNIT_FIRE_FIEND              = 0x7D, /* 火魔神 */
    UNIT_SKY_FIEND               = 0x7E, /* 空魔神 */
    UNIT_DARK_DRAGON             = 0x7F, /* 暗黑龍 */
    UNIT_UNUSED_80               = 0x80, /* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_UNUSED_81               = 0x81, /* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_UNUSED_82               = 0x82, /* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_UNUSED_83               = 0x83, /* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_UNUSED_84               = 0x84, /* blank name page; DATO.DAT portrait of a chapter-intro-menu speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_VILLAGER_FEMALE         = 0x85, /* 女村民 */
    UNIT_VILLAGER_MALE           = 0x86, /* 男村民 */
    UNIT_CANAAN_III              = 0x87  /* 卡納恩三世 */
};

/* Boundaries inside the char_id number space. */
enum char_id_range {
    UNIT_ID_BASE  = 0x44,   /* first unit id; enemy_data index = id - UNIT_ID_BASE */
    UNIT_ALLY_END = 0x4B,   /* healing a target whose form_id is below this awards EXP */
    UNIT_ENEMY_ID_BASE = 0x4C /* UNIT_SOLDIER, first enemy unit id: the ending credit roll puts a form_id below this on TEAM_PLAYER, from it on TEAM_ENEMY */
};

/* Job ids: the values of runtime_char.job_id and class_promotion_data_entry.job_id,
 * also the row index of the per-job tables. */
enum job_id {
    JOB_DRAGON           = 0x00, /* 龍 */
    JOB_SWORDSMAN        = 0x01, /* 劍士 */
    JOB_WARRIOR          = 0x02, /* 戰士 */
    JOB_KNIGHT           = 0x03, /* 騎士 */
    JOB_ARCHER           = 0x04, /* 弓兵 */
    JOB_MAGE             = 0x05, /* 法師 */
    JOB_CLERIC           = 0x06, /* 僧侶 */
    JOB_THIEF            = 0x07, /* 盜賊 */
    JOB_FIGHTER          = 0x08, /* 武者 */
    JOB_SWORD_MASTER     = 0x09, /* 劍聖 */
    JOB_HOLY_WARRIOR     = 0x0A, /* 聖戰士 */
    JOB_HOLY_KNIGHT      = 0x0B, /* 聖騎士 */
    JOB_SNIPER           = 0x0C, /* 狙擊手 */
    JOB_ARCHMAGE         = 0x0D, /* 大法師 */
    JOB_PRIEST           = 0x0E, /* 祭師 */
    JOB_DRAGON_SWORDSMAN = 0x0F, /* 龍劍士 */
    JOB_GLADIATOR        = 0x10, /* 鬥士 */
    JOB_HERO             = 0x11, /* 英雄 */
    JOB_MAGIC_WARRIOR    = 0x12, /* 魔戰士 */
    JOB_DRAGON_KNIGHT    = 0x13, /* 龍騎士 */
    JOB_SHARPSHOOTER     = 0x14, /* 神射手 */
    JOB_SUMMONER         = 0x15, /* 召喚師 */
    JOB_SAINT            = 0x16, /* 聖者 */
    JOB_NINJA            = 0x17, /* 忍者 */
    JOB_WAR_SAINT        = 0x18, /* 武聖 */
    JOB_MECH             = 0x19, /* 機兵 */
    JOB_UNKNOWN          = 0x1A, /* ？？？ */
    JOB_BLANK            = 0x1B, /* name page is two full-width spaces; 女村民, 男村民, 卡納恩三世 */
    JOB_UNKNOWN_1C       = 0x1C  /* ？？？ (沼澤怪物, 達克塞) */
};

/* Boundaries inside the job_id number space. Jobs 0x09-0x18 are the advanced
 * jobs (the ones a promotion leads to); their level counts 30 higher in the
 * EXP rules. */
enum job_id_range {
    JOB_BASIC_LAST   = 0x08,  /* last basic job; job_id above it starts the advanced jobs */
    JOB_ADVANCED_END = 0x19,  /* one past the last advanced job */
    JOB_COUNT        = 29     /* number of job ids (0x00-0x1C) = rows of the per-job tables */
};

/* Tile coordinate written to runtime_char.pos_x and pos_y to take a character
 * off the battle map: fd2_cast_spell_17_teleport moves the target there
 * before the second warp, fd2_chapter_27_end moves slot 1 there for good. */
enum battle_pos_sentinel {
    BATTLE_POS_OFF_MAP = 0xFF
};

/* Race ids: the values of runtime_char.race_id, copied from
 * character_base.race_id / enemy_data.race_id (race name page = race_id + 0x8C). */
enum race_id {
    RACE_HUMAN       = 0x01, /* 人類 */
    RACE_ELF         = 0x02, /* 精靈 */
    RACE_LEOPARDFOLK = 0x03, /* 豹人 */
    RACE_DRAGONKIN   = 0x04, /* 龍人 */
    RACE_DEMON       = 0x05, /* 魔族 */
    RACE_MACHINE     = 0x06, /* 機械 */
    RACE_ELEMENTAL   = 0x07, /* 元素 */
    RACE_ORC         = 0x08, /* 獸人 */
    RACE_OTHER       = 0x09, /* 其他 */
    RACE_DRAGON      = 0x0A  /* 龍 */
};

#pragma pack(1)

typedef struct {
    uint8  flags;               /* +0x00 */ /* enum inventory_slot_flag */
    uint8  item_id;             /* +0x01 */
} inventory_slot;

ASSERT_OFFSET(inventory_slot, flags,   0x00);
ASSERT_OFFSET(inventory_slot, item_id, 0x01);
ASSERT_SIZE(inventory_slot, 2);

typedef struct {
    uint8  kind;                /* +0x00 */ /* enum drop_kind */
    uint16 param;               /* +0x01  item_id, gold, event index or text page */
} drop_record;

ASSERT_OFFSET(drop_record, kind,  0x00);
ASSERT_OFFSET(drop_record, param, 0x01);
ASSERT_SIZE(drop_record, 3);

typedef struct {
    uint8  pos_x;               /* +0x00  map tile x */
    uint8  pos_y;               /* +0x01  map tile y */
    uint8  sprite_slot;         /* +0x02  portrait cache slot */
    uint8  facing;              /* +0x03 */ /* enum facing */
    uint8  walk_phase;          /* +0x04  walk animation phase */
    uint8  flags;               /* +0x05 */ /* enum char_flag */
    uint8  team;                /* +0x06 */ /* enum team */
    uint8  form_id;             /* +0x07  char_id of the current form (changes on class change) */ /* enum char_id */
    uint8  char_id;             /* +0x08  character identity (name page = char_id + 1) */ /* enum char_id */
    uint8  reserved_09;         /* +0x09  written 0 by the init functions, never read */
    inventory_slot inventory[INVENTORY_SLOT_COUNT];  /* +0x0A */
    uint8  spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE];  /* +0x1A */
    uint8  race_id;             /* +0x1F */ /* enum race_id */
    uint8  job_id;              /* +0x20 */ /* enum job_id */
    uint8  level;               /* +0x21 */
    uint8  status_turns[STATUS_SLOT_COUNT];  /* +0x22  indexed by enum status_slot */
    uint8  reserved_28[9];      /* +0x28  only copied with the whole record */
    drop_record drop;           /* +0x31  dropped on death */
    uint8  ai_class;            /* +0x34 */ /* enum ai_class */
    uint8  ai_param1;           /* +0x35  target char_id (AI class 3, 9) or destination x (4, 7, 10) */
    uint8  ai_param2;           /* +0x36  destination y (AI class 4, 7, 10) */
    int16  base_ap;             /* +0x37  AP without equipment and buffs */
    int16  base_dp;             /* +0x39  DP without equipment and buffs */
    uint8  move_range;          /* +0x3B */
    uint8  exp;                 /* +0x3C  EXP toward the next level; 0xFF for non-player units */
    uint8  ai_tile_event;       /* +0x3D  tile event looted by AI class 5 */
    int16  base_dx;             /* +0x3E  DX without equipment and buffs */
    uint16 hp_current;          /* +0x40 */
    uint16 hp_max;              /* +0x42 */
    uint16 mp_current;          /* +0x44 */
    uint16 mp_max;              /* +0x46 */
    uint16 ap;                  /* +0x48  with equipment and buffs */
    uint16 dp;                  /* +0x4A  with equipment and buffs */
    uint16 hit;                 /* +0x4C  base_dx + equipment HT */
    uint16 evade;               /* +0x4E  base_dx + equipment EV */
} runtime_char;

ASSERT_OFFSET(runtime_char, pos_x,               0x00);
ASSERT_OFFSET(runtime_char, pos_y,               0x01);
ASSERT_OFFSET(runtime_char, sprite_slot,         0x02);
ASSERT_OFFSET(runtime_char, facing,              0x03);
ASSERT_OFFSET(runtime_char, walk_phase,          0x04);
ASSERT_OFFSET(runtime_char, flags,               0x05);
ASSERT_OFFSET(runtime_char, team,                0x06);
ASSERT_OFFSET(runtime_char, form_id,             0x07);
ASSERT_OFFSET(runtime_char, char_id,             0x08);
ASSERT_OFFSET(runtime_char, reserved_09,         0x09);
ASSERT_OFFSET(runtime_char, inventory,           0x0A);
ASSERT_OFFSET(runtime_char, spells_known_bitmap, 0x1A);
ASSERT_OFFSET(runtime_char, race_id,             0x1F);
ASSERT_OFFSET(runtime_char, job_id,              0x20);
ASSERT_OFFSET(runtime_char, level,               0x21);
ASSERT_OFFSET(runtime_char, status_turns,        0x22);
ASSERT_OFFSET(runtime_char, reserved_28,         0x28);
ASSERT_OFFSET(runtime_char, drop,                0x31);
ASSERT_OFFSET(runtime_char, ai_class,            0x34);
ASSERT_OFFSET(runtime_char, ai_param1,           0x35);
ASSERT_OFFSET(runtime_char, ai_param2,           0x36);
ASSERT_OFFSET(runtime_char, base_ap,             0x37);
ASSERT_OFFSET(runtime_char, base_dp,             0x39);
ASSERT_OFFSET(runtime_char, move_range,          0x3B);
ASSERT_OFFSET(runtime_char, exp,                 0x3C);
ASSERT_OFFSET(runtime_char, ai_tile_event,       0x3D);
ASSERT_OFFSET(runtime_char, base_dx,             0x3E);
ASSERT_OFFSET(runtime_char, hp_current,          0x40);
ASSERT_OFFSET(runtime_char, hp_max,              0x42);
ASSERT_OFFSET(runtime_char, mp_current,          0x44);
ASSERT_OFFSET(runtime_char, mp_max,              0x46);
ASSERT_OFFSET(runtime_char, ap,                  0x48);
ASSERT_OFFSET(runtime_char, dp,                  0x4A);
ASSERT_OFFSET(runtime_char, hit,                 0x4C);
ASSERT_OFFSET(runtime_char, evade,               0x4E);
ASSERT_SIZE(runtime_char, RUNTIME_CHAR_SIZE);

#pragma pack()

/* Levels that fd2_process_xp_and_level_up_for_char compares runtime_char.level
 * with. */
enum level_limit {
    LEVEL_XP_DISCARD    = 0x1E, /* 30: a level-up that lands on this level drops the EXP left over */
    LEVEL_MAX           = 0x28, /* 40: a unit at this level gains no more EXP */
    LEVEL_MAX_GAIA_WARD = 0x63  /* 99: replaces LEVEL_MAX for 蓋亞 and 渥德 */
};

/* runtime_char.exp written when a unit that is not TEAM_PLAYER is placed;
 * player units start at 0. No code compares exp with it. */
enum exp_marker {
    EXP_NON_PLAYER_UNIT = 0xFF
};

/* EXP formula values. */
enum exp_rule {
    EXP_PER_LEVEL            = 0x64, /* 100: EXP that one level-up consumes (fd2_process_xp_and_level_up_for_char) */
    ADVANCED_JOB_LEVEL_BONUS = 0x1E, /* 30: added to the level of a unit with an advanced job before the level enters an EXP formula */
    EXP_GAIN_PER_ACTION_MAX  = 0x63 /* 99: EXP credited for one action (data_fd2_battle_pending_xp_credit) is clamped to this */
};

/* Class-promotion rules. A form is a value of runtime_char.form_id (enum
 * char_id): forms 0x00-0x11 are the basic forms that can promote, 0x20-0x31
 * their default promoted forms and 0x32-0x43 the promoted forms reached with a
 * key item. */
enum promotion_rule {
    PROMOTABLE_FORM_COUNT       = 0x12, /* 18 basic forms; entries of data_fd2_ui_per_basic_portrait_class_change_key_item_id_table */
    PROMOTION_MIN_LEVEL         = 0x14, /* 20: lowest runtime_char.level that can promote */
    PROMOTED_FORM_BASE          = 0x20, /* first promoted form: basic form + this is the default promotion; index base of data_fd2_battle_class_promotion_data_table */
    PROMOTED_FORM_KEY_ITEM_BASE = 0x32  /* basic form + this is the promotion of a unit that holds its key item; a promotion to a form from here on consumes the item */
};

/* Chapter count */
#define CHAPTER_COUNT           30

/* Software interrupt numbers passed to int386(). */
enum software_interrupt {
    INT_BIOS_VIDEO    = 0x10, /* BIOS video services; AH = 0 sets the video mode in AL */
    INT_BIOS_KEYBOARD = 0x16, /* BIOS keyboard services; function number in AH */
    INT_DPMI          = 0x31  /* DPMI services; function number in AX */
};

/* BIOS Data Area addresses (DOS/4G flat model, real-mode mem mapped linearly) */
#define BIOS_KBD_HEAD   (*(volatile uint16 *)0x41AuL)
#define BIOS_KBD_TAIL   (*(volatile uint16 *)0x41CuL)
/* BIOS_TICK_WORD: low word of the BIOS timer tick count at linear 0x46C
 * (BDA 0040:006C, incremented about 18.2 times per second by the timer
 * interrupt). Each use is one 16-bit read. The game never reads the high
 * word; uses that need the signed value cast the result to int16. */
#ifdef FD2_REPLAY
/* Deterministic virtual clock for replay (tests/play/replay.c). Every BIOS-tick
 * READ advances a counter, so animation phases derived from the tick (palette
 * cycle, portrait blink, dialog typewriter pacing) become a function of the
 * deterministic call sequence rather than wall-clock -- making framebuffer
 * captures byte-stable across runs. The tick-wait loops (fd2_wait_one_bios_tick /
 * fd2_wait_n_bios_ticks) still terminate because each read advances the counter.
 * Production (no FD2_REPLAY) reads the real BDA tick verbatim. */
uint32 fd2_replay_tick(void);
#define BIOS_TICK_WORD   ((uint16)fd2_replay_tick())
#else
#define BIOS_TICK_WORD   (*(volatile uint16 *)0x46CuL)
#endif

#endif /* COMMON_H */

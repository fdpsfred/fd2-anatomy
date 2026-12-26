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

/* Size of the chapter_id number space. */
enum chapter_id_range {
    CHAPTER_COUNT = 30  /* number of chapters (CH01-CH30) = entries of the per-chapter tables indexed by data_fd2_chapter_current_chapter_id */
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

/* Item ids 0x00-0xD6 (ITEM_COUNT ids): the values of inventory_slot.item_id
 * (item name page = item_id + GAME_TEXT_ITEM_NAME_BASE). */
enum item_id {
    ITEM_SHORT_SWORD         = 0x00, /* 短劍 */
    ITEM_BROADSWORD          = 0x01, /* 闊劍 */
    ITEM_LONG_SWORD          = 0x02, /* 長劍 */
    ITEM_GREAT_SWORD         = 0x03, /* 巨劍 */
    ITEM_DARK_SWORD          = 0x04, /* 黑暗劍 */
    ITEM_WARRIOR_SWORD       = 0x05, /* 戰士劍 */
    ITEM_TROLL_SWORD         = 0x06, /* 巨魔劍 */
    ITEM_IRONCUT_SWORD       = 0x07, /* 斬鐵劍 */
    ITEM_FLOWING_WATER_SWORD = 0x08, /* 流水劍 */
    ITEM_EARTH_SWORD         = 0x09, /* 大地之劍 */
    ITEM_DRAGON_GOD_SWORD    = 0x0A, /* 龍神劍 */
    ITEM_FLAME_DRAGON_SWORD  = 0x0B, /* 炎龍劍 */
    ITEM_KNIFE               = 0x0C, /* 小刀 */
    ITEM_DAGGER              = 0x0D, /* 匕首 */
    ITEM_POISON_BLADE        = 0x0E, /* 淬毒刀 */
    ITEM_THIEF_DAGGER        = 0x0F, /* 盜賊匕首 */
    ITEM_ASSASSIN_BLADE      = 0x10, /* 暗殺刀 */
    ITEM_GUARD_BLADE         = 0x11, /* 護手刀 */
    ITEM_NINJA_BLADE         = 0x12, /* 忍者刀 */
    ITEM_HELL_BLADE          = 0x13, /* 地獄刀 */
    ITEM_PIKE                = 0x14, /* 刺矛 */
    ITEM_LANCE               = 0x15, /* 騎槍 */
    ITEM_LONG_HALBERD        = 0x16, /* 長戟 */
    ITEM_VANGUARD_SPEAR      = 0x17, /* 先鋒矛 */
    ITEM_HORSE_SLAYER        = 0x18, /* 斬馬刀 */
    ITEM_DEMON_SPEAR         = 0x19, /* 惡魔之矛 */
    ITEM_GOLDEN_HALBERD      = 0x1A, /* 黃金之戟 */
    ITEM_DRAGON_LANCE        = 0x1B, /* 龍之槍 */
    ITEM_EVILBANE_LANCE      = 0x1C, /* 破魔槍 */
    ITEM_WAR_GOD_HALBERD     = 0x1D, /* 戰神戟 */
    ITEM_HOLY_LANCE          = 0x1E, /* 聖之槍 */
    ITEM_TITAN_HALBERD       = 0x1F, /* 巨神戟 */
    ITEM_HAND_AXE            = 0x20, /* 手斧 */
    ITEM_BOOMERANG_AXE       = 0x21, /* 迴旋斧 */
    ITEM_BATTLE_AXE          = 0x22, /* 戰斧 */
    ITEM_WAR_HAMMER          = 0x23, /* 戰鎚 */
    ITEM_GREAT_AXE           = 0x24, /* 巨斧 */
    ITEM_BLOOD_AXE           = 0x25, /* 血之斧 */
    ITEM_LIGHTNING_HAMMER    = 0x26, /* 閃電鎚 */
    ITEM_BERSERK_AXE         = 0x27, /* 狂暴之斧 */
    ITEM_LIGHT_AXE           = 0x28, /* 光之斧 */
    ITEM_POWER_AXE           = 0x29, /* 力量之斧 */
    ITEM_EARTH_HAMMER        = 0x2A, /* 大地之鎚 */
    ITEM_FIEND_AXE           = 0x2B, /* 魔神斧 */
    ITEM_SHORT_BOW           = 0x2C, /* 短弓 */
    ITEM_LONG_BOW            = 0x2D, /* 長弓 */
    ITEM_DARK_BOW            = 0x2E, /* 黑暗弓 */
    ITEM_GREAT_BOW           = 0x2F, /* 巨弓 */
    ITEM_ELVEN_BOW           = 0x30, /* 精靈弓 */
    ITEM_SNIPER_BOW          = 0x31, /* 狙擊弓 */
    ITEM_SEALING_BOW         = 0x32, /* 封魔弓 */
    ITEM_WIND_GOD_BOW        = 0x33, /* 風神弓 */
    ITEM_QUARTERSTAFF        = 0x34, /* 長棍 */
    ITEM_SPIKED_MACE         = 0x35, /* 釘頭鎚 */
    ITEM_GREAT_MACE          = 0x36, /* 巨鎚 */
    ITEM_FLAIL               = 0x37, /* 槤枷 */
    ITEM_MAGIC_STAFF         = 0x38, /* 魔法杖 */
    ITEM_SILENCE_STAFF       = 0x39, /* 封咒杖 */
    ITEM_POWER_STAFF         = 0x3A, /* 力之杖 */
    ITEM_DARK_STAFF          = 0x3B, /* 黑暗杖 */
    ITEM_DRAGON_STAFF        = 0x3C, /* 龍之杖 */
    ITEM_LIGHT_STAFF         = 0x3D, /* 光之杖 */
    ITEM_IRON_KNUCKLES       = 0x3E, /* 鐵指套 */
    ITEM_IRON_CLAW           = 0x3F, /* 鐵爪 */
    ITEM_EMPEROR_KNUCKLE     = 0x40, /* 皇帝指環 */
    ITEM_POISON_CLAW         = 0x41, /* 毒爪 */
    ITEM_ZOMBIE_CLAW         = 0x42, /* 殭屍爪 */
    ITEM_ROCKBREAKER_CLAW    = 0x43, /* 碎岩爪 */
    ITEM_ADAMANT_KNUCKLE     = 0x44, /* 金鋼指環 */
    ITEM_RENDING_CLAW        = 0x45, /* 裂刃爪 */
    ITEM_TITAN_KNUCKLE       = 0x46, /* 巨神指環 */
    ITEM_DEMON_DRAGON_CLAW   = 0x47, /* 魔龍爪 */
    ITEM_POWER_ARM           = 0x48, /* 威力手臂 */
    ITEM_ADAMANT_ARM         = 0x49, /* 金鋼手臂 */
    ITEM_THUNDER_GOD_ARM     = 0x4A, /* 雷神手臂 */
    ITEM_IMPACT_ARM          = 0x4B, /* 衝擊手臂 */
    ITEM_BEAM_SWORD          = 0x4C, /* 光束劍 */
    ITEM_SNIPER_RIFLE        = 0x4D, /* 狙擊槍 */
    ITEM_BEAM_GUN            = 0x4E, /* 光束槍 */
    ITEM_BEAM_CANNON         = 0x4F, /* 光束炮 */
    ITEM_FIST                = 0x50, /* 拳頭 */
    ITEM_TALON               = 0x51, /* 利爪 */
    ITEM_TENTACLE            = 0x52, /* 觸手 */
    ITEM_BOULDER_ARM         = 0x53, /* 巨岩手臂 */
    ITEM_WATER_CANNON        = 0x54, /* 激水炮 */
    ITEM_WIND_FANG           = 0x55, /* 風牙斬 */
    ITEM_DEMON_FLAME_WAVE    = 0x56, /* 魔燄波 */
    ITEM_SKY_THUNDER_QUAKE   = 0x57, /* 空雷震 */
    ITEM_SAINTS_RING         = 0x58, /* 聖者之戒 */
    ITEM_HERO_BADGE          = 0x59, /* 勇者徽章 */
    ITEM_SPIRIT_PACT_SEAL    = 0x5A, /* 精靈契印 */
    ITEM_BOOK_OF_INSIGHT     = 0x5B, /* 領悟之書 */
    ITEM_MIND_EYE_BOOK       = 0x5C, /* 心眼之書 */
    ITEM_PLATINUM_BADGE      = 0x5D, /* 白金徽章 */
    ITEM_LIFE_FRUIT          = 0x5E, /* 生命之實 */
    ITEM_MANA_CRYSTAL        = 0x5F, /* 魔力水晶 */
    ITEM_WIND_SPIRIT_FEATHER = 0x60, /* 風精之羽 */
    ITEM_CROSSBOW            = 0x61, /* 十字弓 */
    ITEM_CRYSTAL_BOW         = 0x62, /* 水晶弓 */
    ITEM_THUNDER_GOD_WHIP    = 0x63, /* 雷神鞭 */
    ITEM_SKY_KEY             = 0x64, /* 天空之鑰 */
    ITEM_TELEPORT_STAFF      = 0x65, /* 傳送法杖 */
    ITEM_REPAIR_KIT          = 0x66, /* 修理套件 */
    ITEM_FLAME               = 0x67, /* 火燄 */
    ITEM_FIRE_GOD_BOW        = 0x68, /* 火神弓 */
    ITEM_BATTLE_GOD_KNUCKLE  = 0x69, /* 鬥神指環 */
    ITEM_ICE_FLAME           = 0x6A, /* 冰燄 */
    ITEM_DARK_WAVE           = 0x6B, /* 黑暗波 */
    ITEM_UNUSED_6C           = 0x6C, /* blank name page */
    ITEM_UNUSED_6D           = 0x6D, /* blank name page */
    ITEM_UNUSED_6E           = 0x6E, /* blank name page */
    ITEM_UNUSED_6F           = 0x6F, /* blank name page */
    ITEM_UNUSED_70           = 0x70, /* blank name page */
    ITEM_UNUSED_71           = 0x71, /* blank name page */
    ITEM_UNUSED_72           = 0x72, /* blank name page */
    ITEM_UNUSED_73           = 0x73, /* blank name page */
    ITEM_UNUSED_74           = 0x74, /* blank name page */
    ITEM_UNUSED_75           = 0x75, /* blank name page */
    ITEM_UNUSED_76           = 0x76, /* blank name page */
    ITEM_UNUSED_77           = 0x77, /* blank name page */
    ITEM_UNUSED_78           = 0x78, /* blank name page */
    ITEM_UNUSED_79           = 0x79, /* blank name page */
    ITEM_UNUSED_7A           = 0x7A, /* blank name page */
    ITEM_BOULDER_ARMOR       = 0x7B, /* 巨岩鎧 */
    ITEM_FIEND_ARMOR         = 0x7C, /* 魔神甲 */
    ITEM_PLACEHOLDER_7D      = 0x7D, /* placeholder name page "11" */
    ITEM_PLACEHOLDER_7E      = 0x7E, /* placeholder name page "22" */
    ITEM_DEMON_ROCK_ARMOR    = 0x7F, /* 魔岩鎧 */
    ITEM_CLOTHES             = 0x80, /* 布衣 */
    ITEM_TRAVEL_CLOTHES      = 0x81, /* 旅行裝 */
    ITEM_ELVEN_CLOAK         = 0x82, /* 精靈披風 */
    ITEM_ELEMENTAL_WARD      = 0x83, /* 元素護體 */
    ITEM_LEATHER_ARMOR       = 0x84, /* 皮甲 */
    ITEM_HARD_LEATHER_ARMOR  = 0x85, /* 硬皮甲 */
    ITEM_NIGHT_SUIT          = 0x86, /* 夜行裝 */
    ITEM_MAGIC_LEATHER_ARMOR = 0x87, /* 魔法皮甲 */
    ITEM_THIEF_GARB          = 0x88, /* 盜賊之衣 */
    ITEM_NINJA_GARB          = 0x89, /* 忍者裝 */
    ITEM_STEALTH_SUIT        = 0x8A, /* 潛行服 */
    ITEM_MYSTIC_GARB         = 0x8B, /* 神祕裝 */
    ITEM_ASSASSIN_GARB       = 0x8C, /* 暗殺服 */
    ITEM_DARK_GARB           = 0x8D, /* 黑暗之衣 */
    ITEM_DEMON_LEATHER_ARMOR = 0x8E, /* 惡魔皮甲 */
    ITEM_THUNDER_GOD_GARB    = 0x8F, /* 雷神服 */
    ITEM_RING_MAIL           = 0x90, /* 環狀甲 */
    ITEM_CHAIN_MAIL          = 0x91, /* 鎖子甲 */
    ITEM_SCALE_MAIL          = 0x92, /* 鱗甲 */
    ITEM_LINKED_STEEL_MAIL   = 0x93, /* 連環鋼甲 */
    ITEM_ALLOY_CHAIN_MAIL    = 0x94, /* 合金鎖甲 */
    ITEM_MAGIC_SCALE_MAIL    = 0x95, /* 魔法鱗甲 */
    ITEM_BLOOD_RING_MAIL     = 0x96, /* 血環甲 */
    ITEM_ADAMANT_CHAIN_MAIL  = 0x97, /* 金鋼鎖甲 */
    ITEM_DARK_SCALE_MAIL     = 0x98, /* 黑暗鱗甲 */
    ITEM_POWER_CHAIN_MAIL    = 0x99, /* 力量鎖甲 */
    ITEM_DEMON_SCALE_MAIL    = 0x9A, /* 惡魔鱗甲 */
    ITEM_DRAGON_SCALE_MAIL   = 0x9B, /* 龍鱗甲 */
    ITEM_PLATE_ARMOR         = 0x9C, /* 鎧甲 */
    ITEM_SILVER_PLATE        = 0x9D, /* 銀鎧甲 */
    ITEM_MAGIC_PLATE         = 0x9E, /* 魔法鎧甲 */
    ITEM_HEAVY_PLATE         = 0x9F, /* 重鎧甲 */
    ITEM_HELL_PLATE          = 0xA0, /* 地獄鎧甲 */
    ITEM_HOLY_PLATE          = 0xA1, /* 聖鎧甲 */
    ITEM_EARTH_PLATE         = 0xA2, /* 大地鎧甲 */
    ITEM_DRAGON_GOD_PLATE    = 0xA3, /* 龍神鎧甲 */
    ITEM_ROBE                = 0xA4, /* 長袍 */
    ITEM_MAGE_ROBE           = 0xA5, /* 法師袍 */
    ITEM_CLERIC_ROBE         = 0xA6, /* 僧侶袍 */
    ITEM_PRIEST_ROBE         = 0xA7, /* 祭司袍 */
    ITEM_SAINT_ROBE          = 0xA8, /* 聖者袍 */
    ITEM_MIST_ROBE           = 0xA9, /* 霧之袍 */
    ITEM_DARK_ROBE           = 0xAA, /* 黑暗之袍 */
    ITEM_HEAVEN_ROBE         = 0xAB, /* 天之袍 */
    ITEM_MARTIAL_ARTS_GI     = 0xAC, /* 武道服 */
    ITEM_FIGHTING_GARB       = 0xAD, /* 武鬥裝 */
    ITEM_GLADIATOR_GARB      = 0xAE, /* 鬥士服 */
    ITEM_FIGHTER_ARMOR       = 0xAF, /* 武者鎧甲 */
    ITEM_DEMONIC_BATTLE_GARB = 0xB0, /* 妖魔鬥服 */
    ITEM_MARTIAL_GOD_ARMOR   = 0xB1, /* 武神護甲 */
    ITEM_COMBAT_ARMOR        = 0xB2, /* 戰鬥裝甲 */
    ITEM_ASSAULT_ARMOR       = 0xB3, /* 突擊裝甲 */
    ITEM_HEAVY_ARMOR         = 0xB4, /* 重裝甲 */
    ITEM_SPECIAL_ARMOR       = 0xB5, /* 特殊裝甲 */
    ITEM_HARD_HIDE           = 0xB6, /* 硬皮 */
    ITEM_BLUE_HIDE           = 0xB7, /* 青色硬皮 */
    ITEM_DRAGON_SCALES       = 0xB8, /* 龍鱗 */
    ITEM_TANNED_HIDE         = 0xB9, /* 勒皮 */
    ITEM_VOID_ARMOR          = 0xBA, /* 虛無護甲 */
    ITEM_ROYAL_ROBE          = 0xBB, /* 王袍 */
    ITEM_GLADIATOR_ARMOR     = 0xBC, /* 鬥士護甲 */
    ITEM_EARTH_ROBE          = 0xBD, /* 地之袍 */
    ITEM_WATER_ROBE          = 0xBE, /* 水之袍 */
    ITEM_EARTH_ARMOR         = 0xBF, /* 大地裝甲 */
    ITEM_HERB                = 0xC0, /* 藥草 */
    ITEM_RESTORATIVE         = 0xC1, /* 回復劑 */
    ITEM_REGEN_MEDICINE      = 0xC2, /* 再生藥 */
    ITEM_HOLY_WATER          = 0xC3, /* 神聖之水 */
    ITEM_ANTIDOTE            = 0xC4, /* 解毒劑 */
    ITEM_ANTI_PARALYTIC      = 0xC5, /* 退麻劑 */
    ITEM_POWER_POTION        = 0xC6, /* 力量藥水 */
    ITEM_STAMINA_POTION      = 0xC7, /* 耐力藥水 */
    ITEM_SPEED_POTION        = 0xC8, /* 速度藥水 */
    ITEM_EMERALD             = 0xC9, /* 綠寶石 */
    ITEM_RUBY                = 0xCA, /* 紅寶石 */
    ITEM_SAPPHIRE            = 0xCB, /* 藍寶石 */
    ITEM_DIAMOND             = 0xCC, /* 鑽石 */
    ITEM_WYVERN_EGG          = 0xCD, /* 飛龍卵 */
    ITEM_MAGIC_WATER         = 0xCE, /* 魔法水 */
    ITEM_CRYSTAL_SHARD       = 0xCF, /* 水晶粒 */
    ITEM_CONTROL_CORE        = 0xD0, /* 控制中樞 */
    ITEM_GOLD_BADGE          = 0xD1, /* 黃金徽章 */
    ITEM_STAR_EYE            = 0xD2, /* 星之眼 */
    ITEM_LIGHT_EYE           = 0xD3, /* 光之眼 */
    ITEM_DARK_EYE            = 0xD4, /* 暗之眼 */
    ITEM_ICE_EYE             = 0xD5, /* 冰之眼 */
    ITEM_FIRE_EYE            = 0xD6  /* 火之眼 */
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
    DROP_EVENT  = 2,     /* param = index into data_fd2_chapter_event_handler_table */
    DROP_DIALOG = 3,     /* param = text page */
    DROP_NONE   = 0xFF
};

/* runtime_char.ai_class: the low 4 bits select the AI behavior dispatched by
 * fd2_enemy_turn_action_dispatcher; bits 6 and 7 are flags. Bit 0 is part of
 * the class value (fd2_score_spell_candidate tests it as such). */
enum ai_class {
    AI_CLASS_ATTACK_SEEK_ADVANCE = 0,   /* attack, else reposition, else advance, else rest */
    AI_CLASS_ATTACK_SEEK         = 1,   /* attack, else reposition, else rest */
    AI_CLASS_ATTACK_ONLY         = 2,   /* attack, else physical attack scoring, which always returns 0, then rest */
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
    UNIT_SYSTEM_SPEAKER          = 0x4B, /* blank name page; its DATO.DAT portrait is the speaker of the system dialogs (save, quit, chapter transition, sortie, errors) */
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
    UNIT_WEAPON_SHOP_SPEAKER     = 0x80, /* blank name page; DATO.DAT portrait of a town facility speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_TAVERN_SPEAKER          = 0x81, /* blank name page; DATO.DAT portrait of a town facility speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_ITEM_SHOP_SPEAKER       = 0x82, /* blank name page; DATO.DAT portrait of a town facility speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_CHURCH_SPEAKER          = 0x83, /* blank name page; DATO.DAT portrait of a town facility speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
    UNIT_MYSTERY_SHOP_SPEAKER    = 0x84, /* blank name page; DATO.DAT portrait of a town facility speaker, drawn at a fixed position by fd2_dialog_open_speaker_portrait */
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
    JOB_NONE             = 0x00, /* not a job, no unit has it; its movement cost row is 1 everywhere, the cost used when plain distance is counted. Its name page 0x96 is RACE_DRAGON's */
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

/* Spell ids: the index of data_fd2_battle_spell_effect_table and of the other
 * per-spell tables (SPELL_COUNT ids), and the value of every spell_id
 * argument. The code tests the ids by range, so their order matters:
 * 0x00-0x0C attack spells (0x0A-0x0C first check
 * fd2_check_char_is_flying), 0x0D-0x10 healing, 0x11-0x13 stat boosts,
 * 0x14-0x1B status and utility spells with the sword skill 0x18 among them,
 * 0x1C-0x1E sword skills, 0x1F an unused slot, 0x20-0x23 summons. A range
 * bound is written as the spell id on the bound. */
enum spell_id {
    SPELL_FIRE                 = 0x00, /* 火炎術 */
    SPELL_BLAZE                = 0x01, /* 烈炎術 */
    SPELL_FLAME_DRAGON         = 0x02, /* 炎龍術 */
    SPELL_SKYFIRE              = 0x03, /* 天火術 */
    SPELL_SHOCK                = 0x04, /* 電擊術 */
    SPELL_THUNDERBOLT          = 0x05, /* 落雷術 */
    SPELL_THUNDERCLAP          = 0x06, /* 轟雷術 */
    SPELL_DIVINE_THUNDER       = 0x07, /* 神雷術 */
    SPELL_HOLY_BOLT            = 0x08, /* 聖光彈 */
    SPELL_DEATH_CURSE          = 0x09, /* 咒殺術 */
    SPELL_STONE_BREAK          = 0x0A, /* 碎岩術 */
    SPELL_EARTHQUAKE           = 0x0B, /* 地震術 */
    SPELL_FISSURE              = 0x0C, /* 裂地術 */
    SPELL_HEAL                 = 0x0D, /* 治療術 */
    SPELL_RECOVER              = 0x0E, /* 回復術 */
    SPELL_REGENERATE           = 0x0F, /* 再生術 */
    SPELL_DIVINE_GRACE         = 0x10, /* 神恩術 */
    SPELL_MAGIC_BLADE          = 0x11, /* 魔刃術 */
    SPELL_MAGIC_ARMOR          = 0x12, /* 魔鎧術 */
    SPELL_HASTE                = 0x13, /* 風行術 */
    SPELL_CURE_POISON          = 0x14, /* 解毒術 */
    SPELL_CURE_PARALYSIS       = 0x15, /* 袪麻術 */
    SPELL_SILENCE              = 0x16, /* 封咒術 */
    SPELL_TELEPORT             = 0x17, /* 傳送術 */
    SPELL_DRAGON_BREAKER       = 0x18, /* 破龍擊 */
    SPELL_REACTIVATE           = 0x19, /* 行動術 */
    SPELL_POISON_STRIKE        = 0x1A, /* 毒擊術 */
    SPELL_PARALYZE             = 0x1B, /* 麻庳術 */
    SPELL_BLEAK_RADIANCE_SLASH = 0x1C, /* 淒煌斬 */
    SPELL_BLAZING_BLADE        = 0x1D, /* 熾炎刀 */
    SPELL_SONIC_BLADE          = 0x1E, /* 音速刃 */
    SPELL_UNUSED_1F            = 0x1F, /* name page is blank */
    SPELL_SERAPH               = 0x20, /* 熾天使 */
    SPELL_SYLPH                = 0x21, /* 風妖精 */
    SPELL_DESTROYER            = 0x22, /* 破壞神 */
    SPELL_DARK_WRAITH          = 0x23  /* 暗邪鬼 */
};

#pragma pack(1)

typedef struct {
    uint8  flags;               /* +0x00 */ /* enum inventory_slot_flag */
    uint8  item_id;             /* +0x01 */ /* enum item_id */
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
    uint8  sprite_slot;         /* +0x02  map sprite cache slot */
    uint8  facing;              /* +0x03 */ /* enum facing */
    uint8  walk_phase;          /* +0x04  walk animation phase */
    uint8  flags;               /* +0x05 */ /* enum char_flag */
    uint8  team;                /* +0x06 */ /* enum team */
    uint8  form_id;             /* +0x07  char_id of the current form (changes on class change) */ /* enum char_id */
    uint8  char_id;             /* +0x08  character identity (name page = char_id + 1) */ /* enum char_id */
    uint8  reserved_09;         /* +0x09  written 0 by the init functions; read only as inventory slot -1 by fd2_get_inventory_slot_item_id */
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
 * char_id): forms 0x00-0x11 are the basic forms, all but 0x07 able to promote
 * (0x317F0), 0x20-0x31 their default promoted forms and 0x32-0x43 the promoted
 * forms reached with a key item. Exceptions: form 0x02 has no key item, so 0x34 is reached from form
 * 0x09 with item 0x5A instead (0x31829-0x31846), and forms 0x10 and 0x11 have
 * none either. */
enum promotion_rule {
    PROMOTABLE_FORM_COUNT       = 0x12, /* 18 basic forms; entries of data_fd2_ui_per_basic_form_class_change_key_item_id_table */
    PROMOTION_MIN_LEVEL         = 0x14, /* 20: lowest runtime_char.level that can promote */
    PROMOTED_FORM_BASE          = 0x20, /* first promoted form: basic form + this is the default promotion; index base of data_fd2_battle_class_promotion_data_table */
    PROMOTED_FORM_KEY_ITEM_BASE = 0x32  /* basic form + this is the promotion of a unit that holds its key item; a promotion to a form from here on consumes the item */
};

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

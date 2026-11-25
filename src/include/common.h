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

/* inventory_slot.flags bits */
enum inventory_slot_flag {
    SLOT_EQUIPPED = 0x40,
    SLOT_EMPTY    = 0x80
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
    uint8  form_id;             /* +0x07  char_id of the current form (changes on class change) */
    uint8  char_id;             /* +0x08  character identity (name page = char_id + 1) */
    uint8  reserved_09;         /* +0x09  written 0 by the init functions, never read */
    inventory_slot inventory[INVENTORY_SLOT_COUNT];  /* +0x0A */
    uint8  spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE];  /* +0x1A */
    uint8  race_id;             /* +0x1F */
    uint8  job_id;              /* +0x20 */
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

/* Job / class count */
#define JOB_COUNT               27
#define JOB_ID_MAX              0x1A

/* Chapter count */
#define CHAPTER_COUNT           30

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

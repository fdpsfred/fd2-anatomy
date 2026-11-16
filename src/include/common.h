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

#pragma pack(1)

/* ========================================================================
 * runtime_char  (80 bytes = 0x50)
 *
 * Per-unit runtime state. Array at 0x53A45, indexed by unit_id.
 * Layout from program_info/overview.md.
 * ======================================================================== */
typedef struct {
    uint8  pos_x;                       /* +0x00 */
    uint8  pos_y;                       /* +0x01 */
    uint8  sprite_state[3];             /* +0x02  [0]=cache_idx [1]=facing [2]=walk_phase */
    uint8  flags;                       /* +0x05  bit0=dead bit2=cannot_act bit7=acted */
    uint8  team;                        /* +0x06  0=enemy 1=npc 2=player */
    uint8  portrait_id;                 /* +0x07 */
    uint8  char_id;                     /* +0x08 */
    uint8  reserved_09;                 /* +0x09 */
    uint8  inventory_slots[16];         /* +0x0A  8 slots x (flag, item_id) */
    uint8  spells_known_bitmap[5];      /* +0x1A  40 spells x 1 bit */
    uint8  archetype_flag;              /* +0x1F */
    uint8  job_id;                      /* +0x20 */
    uint8  status_flags_block[5];       /* +0x21  [0]=level [1]=ap_buff [2]=dp_buff [3]=dx_buff [4]=poison */
    uint8  status_paralysis_flag;           /* +0x26 */
    uint8  combat_aux_block[21];        /* +0x27  [0]=silence ... [0xD]=ai_class ... see KB */
    uint8  exp_carry;                   /* +0x3C  EX carry: leftover XP toward next level (acted flag is flags bit7, not here) */
    uint8  ai_target_and_dx_block[3];   /* +0x3D  [0]=ai_target_id [1..2]=dx_total */
    uint16 hp_current;                  /* +0x40 */
    uint16 hp_max;                      /* +0x42 */
    uint16 mp_current;                  /* +0x44 */
    uint16 mp_max;                      /* +0x46 */
    uint16 ap;                          /* +0x48 */
    uint16 dp;                          /* +0x4A */
    uint16 dx_current;                  /* +0x4C  physical accuracy (hit %) */
    uint16 stat4_current;               /* +0x4E  physical evasion (dodge %) */
} runtime_char;

#pragma pack()

/* runtime_char constants */
#define RUNTIME_CHAR_SIZE       0x50
#define INVENTORY_SLOT_COUNT    8

/* runtime_char.flags bits */
#define CHARFLAG_DEAD           0x01
#define CHARFLAG_CANNOT_ACT     0x04
#define CHARFLAG_ACTED          0x80

/* runtime_char.team values */
#define TEAM_ENEMY              0
#define TEAM_NPC                1
#define TEAM_PLAYER             2

/* inventory slot flag bits */
#define SLOT_EQUIPPED           0x40
#define SLOT_EMPTY              0x80

/* Portrait ID range */
#define PORTRAIT_ID_MAX         0x41

/* Job / class count */
#define JOB_COUNT               27
#define JOB_ID_MAX              0x1A

/* Chapter count */
#define CHAPTER_COUNT           30

/* BIOS Data Area addresses (DOS/4G flat model, real-mode mem mapped linearly) */
#define BIOS_KBD_HEAD   (*(volatile uint16 *)0x41AuL)
#define BIOS_KBD_TAIL   (*(volatile uint16 *)0x41CuL)
#ifdef FD2_REPLAY
/* Deterministic virtual clock for replay (tests/play/replay.c). Every BIOS-tick
 * READ advances a counter, so animation phases derived from the tick (palette
 * cycle, portrait blink, dialog typewriter pacing) become a function of the
 * deterministic call sequence rather than wall-clock -- making framebuffer
 * captures byte-stable across runs. The tick-wait loops (fd2_wait_one_bios_tick /
 * fd2_wait_n_bios_ticks) still terminate because each read advances the counter.
 * Production (no FD2_REPLAY) reads the real BDA tick verbatim. */
uint32 fd2_replay_tick(void);
#define BIOS_TICK_COUNT  (fd2_replay_tick())
#define BIOS_TICK_WORD   ((uint16)fd2_replay_tick())
#else
#define BIOS_TICK_COUNT  (*(volatile uint32 *)0x46CuL)
#define BIOS_TICK_WORD   (*(volatile uint16 *)0x46CuL)
#endif

#endif /* COMMON_H */

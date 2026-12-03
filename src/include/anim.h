#ifndef ANIM_H
#define ANIM_H

#include "common.h"
#include "gfx.h"
#include "table.h"

/* Types, constants, globals and prototypes of the src/anim/ subsystem. */

/* ANI.DAT animation indices (anim_idx of fd2_play_ani_file_animation_sequence).
 * Named after the code that plays them. */
enum ani_animation {
    ANI_HIDDEN_STAGE_UNLOCK = 0, /* fd2_play_chapter_21_hidden_stage_unlock_cinematic, after its sprite loop; also an insert of the title attract scroll */
    ANI_TITLE_MENU_REVEAL   = 1, /* last animation of the title attract, before the main menu; the only one with an SFX bank */
    ANI_GAME_ENDING         = 2, /* fd2_play_game_ending_cinematic, after the ending title image */
    ANI_TITLE_ATTRACT       = 3, /* first ANI animation of the title attract */
    ANI_ATTRACT_INSERT_1_PART_1 = 4, /* title attract scroll, row 0x14A: first part, palette FDOTHER_ATTRACT_ANI_PALETTE */
    ANI_ATTRACT_INSERT_1_PART_2 = 5, /* title attract scroll, row 0x14A: second part, palette FDOTHER_BASE_PALETTE */
    ANI_ATTRACT_INSERT_2_PART_1 = 6, /* title attract scroll, row 0xD2: first part, palette FDOTHER_ATTRACT_ANI_PALETTE */
    ANI_ATTRACT_INSERT_2_PART_2 = 7, /* title attract scroll, row 0xD2: second part, palette FDOTHER_BASE_PALETTE */
    ANI_ATTRACT_INSERT_3        = 8  /* title attract scroll, row 0x6E, palette FDOTHER_ATTRACT_ANI_PALETTE */
};

/* Code byte of the RLE format used by the ANI.DAT palette and pixel chunks
 * (fd2_ani_decoder_chunk_palette_load_rle, fd2_ani_decoder_chunk_row_decode_rle).
 * A code byte with both ANI_RLE_RUN_TAG bits set is a run header: the next
 * byte is written (code & ANI_RLE_RUN_LENGTH_MASK) times (0 to 63; a length
 * of 0 still consumes the fill byte). Any other code byte is one literal
 * output byte. */
enum ani_rle_code {
    ANI_RLE_RUN_TAG         = 0xC0, /* tag bits; (code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG marks a run header */
    ANI_RLE_RUN_LENGTH_MASK = 0x3F  /* run length of a run header */
};

/* FIGANI.DAT resource index = runtime_char.form_id * FIGANI_SHEETS_PER_FORM
 * + slot. Each resource is one anim_sheet whose frames are the poses. */
enum figani_sheet_slot {
    FIGANI_SHEET_IDLE      = 0, /* idle poses: defender, spell target, promotion show, zoom-in layer; played as a loop */
    FIGANI_SHEET_ATTACK    = 1, /* attack poses: combat close-up, intro show, summon caster; fallback when the cast sheet is empty */
    FIGANI_SHEET_CAST      = 2, /* cast poses: spell cast and special attack; may be an empty resource (first word 0) */
    FIGANI_SHEETS_PER_FORM = 3  /* resources per form */
};

/* Values of anim_frame.kind (FIGANI.DAT sheets). Any non-zero kind counts as
 * a hit pose. */
enum anim_frame_kind {
    ANIM_FRAME_KIND_PLAIN  = 0,
    ANIM_FRAME_KIND_IMPACT = 1  /* the pose that triggers the effect: hit flash, HP tick, caster MP cost; the game file holds only 0 and 1 */
};

/* Bits of anim_frame.flags (FIGANI.DAT sheets). */
enum anim_frame_flag {
    ANIM_FRAME_FLAG_LAYER_ORDER = 0x01 /* draw order of attacker vs defender in the combat close-up; attacker team 0: set = attacker drawn after the defender, clear = before; reversed for any other attacker team */
};

#pragma pack(1)

/* Header of an animated sprite sheet, the format fd2_blit_indexed_sprite
 * draws from: every FIGANI.DAT resource (a pose sheet) and the FDOTHER.DAT
 * sheets of summons and spell effects. frame_offsets has frame_count entries.
 * The fields marked "FIGANI.DAT only" are read only by code that holds a
 * FIGANI.DAT resource. There, frames 0 .. first_part_frame_count-1 are the
 * first part and the rest up to frame_count-1 the second part. In the game
 * file most sheets have first_part_frame_count == frame_count (no second
 * part); almost only sheets with lead_in_scene == 1 have a second part. */
typedef struct {
    uint8  frame_count;            /* +0  number of frames */
    uint8  lead_in_scene;          /* +1  FIGANI.DAT only: non-zero = the combat close-up plays the first part as a separate lead-in scene before the rest; when zero it plays frames 0 .. frame_count-1 in one loop and ignores first_part_frame_count */
    uint8  first_part_frame_count; /* +2  FIGANI.DAT only: number of frames in the first part: bound of the caster pose loop of fd2_play_figani_animation_loop, start index of the second part */
    uint8  reserved_03;            /* +3  never accessed */
    uint8  sfx_bank_id;            /* +4  FIGANI.DAT only: 1-based SFX bank id (0 = none), see fd2_load_figani_sfx_bank */
    uint8  reserved_05[3];         /* +5  never accessed */
    int32  frame_offsets[1];       /* +8  byte offset from the sheet start to each anim_frame; frame_count entries */
} anim_sheet;

ASSERT_OFFSET(anim_sheet, frame_count,            0);
ASSERT_OFFSET(anim_sheet, lead_in_scene,          1);
ASSERT_OFFSET(anim_sheet, first_part_frame_count, 2);
ASSERT_OFFSET(anim_sheet, reserved_03,            3);
ASSERT_OFFSET(anim_sheet, sfx_bank_id,            4);
ASSERT_OFFSET(anim_sheet, reserved_05,            5);
ASSERT_OFFSET(anim_sheet, frame_offsets,          8);
ASSERT_SIZE(anim_sheet, 12);

/* Header of one frame block of an anim_sheet; the RLE image
 * (fd2_rle_blit_sprite format) follows at +9. */
typedef struct {
    uint16 draw_x;      /* +0  x offset of the image inside the destination, in bytes */
    uint16 draw_y;      /* +2  y offset of the image inside the destination, in rows */
    uint8  kind;        /* +4  FIGANI.DAT only */ /* enum anim_frame_kind */
    uint8  sfx_index;   /* +5  FIGANI.DAT only: index of the SFX to start with this frame (0 = none) */
    uint8  hold_count;  /* +6  how long the frame stays: BIOS ticks, or one-tick redraw passes */
    uint8  flags;       /* +7  FIGANI.DAT only */ /* enum anim_frame_flag */
    uint8  reserved_08; /* +8  never accessed */
} anim_frame;

ASSERT_OFFSET(anim_frame, draw_x,      0);
ASSERT_OFFSET(anim_frame, draw_y,      2);
ASSERT_OFFSET(anim_frame, kind,        4);
ASSERT_OFFSET(anim_frame, sfx_index,   5);
ASSERT_OFFSET(anim_frame, hold_count,  6);
ASSERT_OFFSET(anim_frame, flags,       7);
ASSERT_OFFSET(anim_frame, reserved_08, 8);
ASSERT_SIZE(anim_frame, 9);

#pragma pack()

#pragma pack(1)

/* combat_bubble_pos -- screen anchor of one combatant in the quick (no
 * cinematic) physical-attack sequence: where the pre-attack speech bubble is
 * drawn, and the origin the combat panel and the HP bar are placed from.
 * fd2_compute_combat_bubble_screen_pos fills one entry from a runtime_char's
 * map position and facing. */
typedef struct {
    int32 x;  /* +0  screen x in pixels; -1 in the attacker's entry = the defender cannot counter-attack and the entry is unused */
    int32 y;  /* +4  screen y in pixels */
} combat_bubble_pos;

ASSERT_OFFSET(combat_bubble_pos, x, 0);
ASSERT_OFFSET(combat_bubble_pos, y, 4);
ASSERT_SIZE(combat_bubble_pos, 8);

/* x of a combat_bubble_pos entry that is not used (the attacker's entry when
 * the defender cannot counter-attack). */
enum combat_bubble_pos_sentinel {
    COMBAT_BUBBLE_POS_NONE = -1
};

#pragma pack()

#pragma pack(1)

/* data_fd2_animation_spell_palette_flash_table @ 0x51AAD -- the colour the
 * VGA DAC entry 0 is flashed to while a spell is cast, one entry per spell id
 * (36 spells), stored as three planes. */
typedef struct {
    uint8 r[SPELL_COUNT];  /* +0x00  red component, by spell id */
    uint8 g[SPELL_COUNT];  /* +0x24  green component, by spell id */
    uint8 b[SPELL_COUNT];  /* +0x48  blue component, by spell id */
} spell_palette_flash_table;

ASSERT_OFFSET(spell_palette_flash_table, r, 0x00);
ASSERT_OFFSET(spell_palette_flash_table, g, 0x24);
ASSERT_OFFSET(spell_palette_flash_table, b, 0x48);
ASSERT_SIZE(spell_palette_flash_table, 108);

#pragma pack()

/* Phase code passed as the 5th argument to the handlers of
 * data_fd2_battle_spell_cast_cinematic_phase_handler_table. The cast runs an
 * opening segment, one hit segment per target and a closing segment; each
 * segment starts with a BEGIN call, whose return value is the number of frames
 * of the segment, and then calls the handler twice per frame: BACK before the
 * caster sprite is drawn (the layer behind it) and FRONT after the sprites (the
 * layer in front), just before the frame is shown. */
enum spell_cast_phase {
    CAST_PHASE_OPEN_BEGIN  = 0,
    CAST_PHASE_OPEN_BACK   = 1,
    CAST_PHASE_OPEN_FRONT  = 2,
    CAST_PHASE_HIT_BEGIN   = 3,
    CAST_PHASE_HIT_BACK    = 4,
    CAST_PHASE_HIT_FRONT   = 5,  /* returns 1 on the frames where the damage lands */
    CAST_PHASE_CLOSE_BEGIN = 6,
    CAST_PHASE_CLOSE_BACK  = 7,
    CAST_PHASE_CLOSE_FRONT = 8
};

/* List scroll area of the town menus (fd2_animate_scroll_up_in_shop_dialog,
 * fd2_animate_scroll_down_in_shop_dialog): screen columns 10..293, rows
 * 115..194. A scroll moves the area's contents by MENU_LIST_SCROLL_STEP_ROWS
 * rows three times, then by MENU_LIST_SCROLL_LAST_STEP_ROWS rows, and fills
 * the uncovered rows with MENU_LIST_SCROLL_BG_COLOR. */
enum menu_list_scroll_geometry {
    MENU_LIST_SCROLL_WIDTH          = 0x11C, /* 284 bytes per row */
    MENU_LIST_SCROLL_LEFT           = 0x0A,  /* first column */
    MENU_LIST_SCROLL_TOP            = 0x73,  /* first row (115) */
    MENU_LIST_SCROLL_HEIGHT         = 0x50,  /* 80 rows */
    MENU_LIST_SCROLL_STEP_ROWS      = 6,     /* rows moved by each of the three staged shifts */
    MENU_LIST_SCROLL_LAST_STEP_ROWS = 8      /* rows moved by the final shift */
};

/* Panels of the party status overview screen, slid in and out by the
 * fd2_slide_panel_step_* functions: width in bytes per row and height in
 * rows. The wide panel width is shared by the main panel and the bottom
 * wide strip, both at column 0x4B. */
enum party_overview_panel_geometry {
    PARTY_OVERVIEW_WIDE_PANEL_WIDTH         = 0xAA,  /* 170 bytes per row: columns 0x4B..0xF4 */
    PARTY_OVERVIEW_TOP_PANEL_WIDTH          = 0x66,  /* 102 bytes per row: columns 0x6D..0xD2 */
    PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH       = 0x3F,  /* 63 bytes per row: columns 0x81..0xBF */
    PARTY_OVERVIEW_MAIN_PANEL_HEIGHT        = 0x75,  /* 117 rows from row 0x25 */
    PARTY_OVERVIEW_TOP_PANEL_HEIGHT         = 0x11,  /* 17 rows, from row 0x13 when in place */
    PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT = 0x10,  /* 16 rows, from row 0x9B when in place */
    PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT      = 0x0F   /* 15 rows, from row 0xAC when in place */
};

/* Number of background layers of the special cinematics; the layers are
 * shown in turn, frame % CINEMATIC_BG_LAYER_COUNT. */
enum cinematic_bg_layer {
    CINEMATIC_BG_LAYER_COUNT = 3
};

/* Entries of the offset tables of the spell cast animations (the lengths
 * of those tables); the rotation counters of the animations wrap at these
 * counts. */
enum summon_anim_table_size {
    SUMMON_MAIN_ANIM_COLOR_COUNT    = 12, /* colours of the main animation (its three per-colour tables) */
    SUMMON_VARIANT_A_X_OFFSET_COUNT = 10, /* x offsets of variant A */
    SUMMON_VARIANT_B_X_OFFSET_COUNT = 10, /* x offsets of variant B */
    SUMMON_VARIANT_D_X_OFFSET_COUNT = 10  /* x offsets of variant D */
};

/* Slots and sprite groups of the spell cast animations of src/anim/anisummn.c.
 * Each slot has its own frame counter; on a frame it draws sprite
 * (group start + frame counter) while 0 <= frame counter < the frame count. */
enum summon_anim_layout {
    SUMMON_PRE_ANIM_SLOT_COUNT          = 7,    /* slots of fd2_tick_summon_spell_setup_pre_animation_8slot: entries of its three slot tables */
    SUMMON_PRE_ANIM_FRAME_COUNT         = 0x10, /* its frames; the frame counter is the sprite index */
    SUMMON_MAIN_ANIM_SLOT_COUNT         = 12,   /* slots of the main animation */
    SUMMON_MAIN_ANIM_FRAME_COUNT        = 11,   /* frames of one colour's sprite group (groups start at 0, 11, 22) */
    SUMMON_VARIANT_A_SLOT_COUNT         = 6,
    SUMMON_VARIANT_A_FRAME_COUNT        = 7,    /* frames of each of its two sprite groups (sprites 0..6, 7..13) */
    SUMMON_VARIANT_B_SLOT_COUNT         = 6,
    SUMMON_VARIANT_B_FRAME_COUNT        = 6,    /* frames of each of its two sprite groups (sprites 0..5, 6..11) */
    SUMMON_VARIANT_C_SLOT_COUNT         = 5,
    SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE = 5,    /* extra effect a slot plays once from its frame 1: sprites 5..9 */
    SUMMON_VARIANT_C_EXTRA_END_SPRITE   = 10,   /* one past the last sprite of the extra effect */
    SUMMON_VARIANT_D_SLOT_COUNT         = 4,    /* slots seeded at the start; the frames advance only the first 3 */
    SUMMON_VARIANT_D_FRAME_COUNT        = 5,    /* its frames; the frame counter is the sprite index */
    SUMMON_VARIANT_E_SLOT_COUNT         = 16,
    SUMMON_VARIANT_E_FRAME_COUNT        = 8     /* frames of each sprite group (groups start at 0, 8, 16, 24) */
};

/* Cadence class of a job, the values of
 * data_fd2_audio_footstep_sfx_per_job_cadence_class_table (indexed by job id - 1)
 * as read by fd2_tick_walk_step_footstep_sfx. Classes 0 and 1 have their own
 * footstep period; every other value (the table also holds 2 and 3) uses
 * FOOTSTEP_SFX_PERIOD_OTHER. */
enum footstep_cadence_class {
    FOOTSTEP_CADENCE_CLASS_0 = 0,
    FOOTSTEP_CADENCE_CLASS_1 = 1
};

/* Footstep sound of fd2_tick_walk_step_footstep_sfx: played once every
 * <period> calls, by the cadence class of the walker's job. */
enum footstep_sfx_period {
    FOOTSTEP_SFX_PERIOD_FLYING        = 6, /* flying walker (fd2_check_char_is_flying) */
    FOOTSTEP_SFX_PERIOD_CLASS_0       = 6,
    FOOTSTEP_SFX_PERIOD_CLASS_1       = 4,
    FOOTSTEP_SFX_PERIOD_OTHER         = 9
};

/* Background of the town menu list scroll area: fd2_animate_scroll_up_in_shop_dialog
 * and fd2_animate_scroll_down_in_shop_dialog clear the rows they uncover to it, and
 * fd2_tile_blit_24x24_with_dialog_bg_fill paints the portrait cells' transparent runs with it. */
enum menu_list_scroll_color {
    MENU_LIST_SCROLL_BG_COLOR = 0x49  /* palette index */
};

/* Band fd2_animate_chapter_intro_dialog_wings paints into its backup of the
 * screen before drawing the wings over it: rows 0xA9..0xBC, columns 0xC9..0x130. */
enum chapter_intro_wing_band {
    CHAPTER_INTRO_WING_BAND_LEFT   = 0xC9,  /* first column */
    CHAPTER_INTRO_WING_BAND_TOP    = 0xA9,  /* first row */
    CHAPTER_INTRO_WING_BAND_WIDTH  = 0x68,  /* 104 bytes per row */
    CHAPTER_INTRO_WING_BAND_HEIGHT = 0x14,  /* 20 rows */
    CHAPTER_INTRO_WING_BAND_COLOR  = 0x4A   /* palette index */
};

/* One walking step scrolls the battle view by one tile in
 * WALK_STEP_FRAME_COUNT frames of WALK_STEP_PIXELS_PER_FRAME pixels. */
enum walk_step {
    WALK_STEP_FRAME_COUNT      = 6,
    WALK_STEP_PIXELS_PER_FRAME = TILE_SIZE / WALK_STEP_FRAME_COUNT /* 4 */
};

/* Floating damage numbers: three parallel queues of
 * FLOATING_DAMAGE_QUEUE_CAPACITY bytes; data_fd2_battle_spell_aoe_count_and_fx_queue_idx
 * is the number of used slots, and every number or miss mark takes
 * FLOATING_DAMAGE_SPRITES_PER_ENTRY slots. */
enum floating_damage_queue {
    FLOATING_DAMAGE_QUEUE_CAPACITY    = 200,
    FLOATING_DAMAGE_SPRITES_PER_ENTRY = 4
};

/* Chance in percent that a physical attack strikes one extra time
 * (fd2_animate_combat_hit_with_hp_drain, fd2_execute_combat_hit_cinematic). */
enum combat_extra_hit_rule {
    EXTRA_HIT_CHANCE_PERCENT = 3
};

/* Sprite id of a floating-damage queue slot that is not drawn. */
enum floating_damage_sprite_id {
    FLOATING_DAMAGE_SPRITE_NONE = 0
};

/* Floating damage numbers and miss marks: adjacent sprites of one entry are
 * FLOATING_DAMAGE_SPRITE_STEP_X pixels apart in the x offset queue. */
enum floating_damage_layout {
    FLOATING_DAMAGE_SPRITE_STEP_X = 5
};

/* palette_op of fd2_step_figani_pose_animation. FIGANI_POSE_ANIM_REWIND draws
 * nothing and resets both pose-loop counters to the start of the loop; any
 * other value is an rle_palette_op passed on to fd2_blit_indexed_sprite. */
enum figani_pose_anim_op {
    FIGANI_POSE_ANIM_REWIND = 0
};

/* Low byte of the palette_op fd2_play_spell_cast_sequence passes to
 * fd2_step_figani_pose_animation for a struck target on a hit frame: the
 * first of the TINT_RAMP_COLOR_COUNT palette entries of the tint ramp.
 * Bits 8-15 hold the shake step (8 down to 2), so the op is always a tint
 * (enum rle_palette_op). */
enum spell_hit_tint_ramp {
    SPELL_HIT_TINT_RAMP_EARLY_SPELLS = 0x20, /* spell_id 0..3 */
    SPELL_HIT_TINT_RAMP_LATER_SPELLS = 0xB0  /* spell_id 4 and up */
};

/* Stack slots fd2_play_spell_cast_sequence holds the targets' FIGANI pose
 * sheets in; all are cleared before the sheets of target_count targets
 * are loaded (target_count is not checked against it). */
enum spell_cast_figani_slots {
    SPELL_CAST_FIGANI_SLOT_COUNT = 30
};

/* Offset, in the COMPOSITE_AREA_PITCH-wide buffer of 270 rows of
 * fd2_play_spell_cast_sequence, of the 320x200 window its cast phases draw
 * in and copy to the screen: column SCREEN_WIDTH / 2 of row 30. Hit frames
 * draw the struck target up to 3 rows higher and up to 6 columns to either
 * side, and spells 3, 7 and 9 copy the backdrop one row higher on every
 * other frame. */
enum spell_cast_view {
    SPELL_CAST_VIEW_OFFSET = 30 * COMPOSITE_AREA_PITCH + SCREEN_WIDTH / 2
};

/* First palette entry fd2_animate_phase_banner_slide_in and
 * fd2_animate_phase_banner_slide_out dim: entries 0..0xF keep their base
 * colour while the turn banner fades, PHASE_BANNER_FADE_FIRST_INDEX..
 * VGA_DAC_LAST_INDEX are darkened. */
enum phase_banner_fade {
    PHASE_BANNER_FADE_FIRST_INDEX = 0x10
};

/* Palette index a battle cinematic draws the struck target in on an impact
 * frame (fd2_execute_combat_hit_cinematic and
 * fd2_execute_special_attack_skill): passed as the palette_op of
 * fd2_blit_indexed_sprite, a value <= 0xFF turns every opaque pixel into it
 * (silhouette). */
enum hit_flash_silhouette {
    HIT_FLASH_SILHOUETTE_COLOR = 0x21  /* palette index */
};

/* Animation stream of ANI.DAT (fd2_play_ani_file_animation_sequence): an
 * ANI_STREAM_HEADER_SIZE-byte ani_stream_header (frame count in frame_count),
 * then each frame as an ANI_FRAME_HEADER_SIZE-byte header (+0 uint16 raw
 * byte count, +2 uint16 decoded chunk count) followed by the raw bytes. */
enum ani_stream_layout {
    ANI_STREAM_HEADER_SIZE = 0xAD,
    ANI_FRAME_HEADER_SIZE  = 8
};

#pragma pack(1)

/* Header at the start of every animation stream of ANI.DAT.
 * fd2_play_ani_file_animation_sequence reads it whole and uses only
 * frame_count; the frames follow it. In ANI.DAT, +0x00..+0xA0 hold the
 * "AFM - Animation File Manager" version text and a title padded with
 * spaces, and +0xA7..+0xAC the uint16 values 0x140, 0xC8 and 0xFA00 in
 * every stream; the game reads none of them. */
typedef struct {
    uint8  reserved_00[0xA5];  /* +0x00  never read individually */
    int16  frame_count;        /* +0xA5  number of frames that follow the header */
    uint8  reserved_a7[6];     /* +0xA7  never read individually */
} ani_stream_header;

ASSERT_OFFSET(ani_stream_header, reserved_00, 0x00);
ASSERT_OFFSET(ani_stream_header, frame_count, 0xA5);
ASSERT_OFFSET(ani_stream_header, reserved_a7, 0xA7);
ASSERT_SIZE(ani_stream_header, ANI_STREAM_HEADER_SIZE);

#pragma pack()

/* Title attract scroll panel of fd2_title_attract_and_main_menu: the
 * ATTRACT_SCROLL_SEGMENT_COUNT FDOTHER.DAT images from
 * FDOTHER_ATTRACT_SCROLL_SEGMENTS on are drawn ATTRACT_SCROLL_SEGMENT_ROWS
 * rows apart into one SCREEN_PITCH-wide panel. The view starts at
 * ATTRACT_SCROLL_START_ROW, the bottom screenful of the panel, and moves one
 * row per frame up to row 0. After a row of
 * data_fd2_animation_title_attract_flash_trigger_rows the flash palette stays
 * until ATTRACT_FLASH_HOLD_ROWS rows have passed. */
enum attract_scroll {
    ATTRACT_SCROLL_SEGMENT_COUNT = 5,
    ATTRACT_SCROLL_SEGMENT_ROWS  = 0x93, /* 147 rows from one image to the next */
    ATTRACT_SCROLL_START_ROW     = ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS - SCREEN_HEIGHT, /* 0x217 */
    ATTRACT_FLASH_HOLD_ROWS      = 0xB
};

/* Frames of the status-screen panel slide drawn by
 * fd2_render_status_screen_slide_frame: frame index 0..
 * STATUS_SLIDE_FRAME_COUNT - 1, counted down to slide the panels in and up to
 * slide them out. */
enum status_slide_frame {
    STATUS_SLIDE_FRAME_COUNT = 0xC
};

/* Item chosen in the title main menu (fd2_title_attract_and_main_menu),
 * dispatched by fd2_main_menu_dispatcher. */
enum title_menu_choice {
    TITLE_MENU_NEW_GAME         = 0, /* chapter 1 from the start */
    TITLE_MENU_LOAD_SLOT        = 1, /* load a save slot record (fd2_save_slot_selector_ui) */
    TITLE_MENU_LOAD_BATTLE_SAVE = 2  /* load the battle save (fd2_load_save_and_init_engine); offered only when its chapter_id is not SAVE_SLOT_EMPTY */
};

/* ---- globals ---- */
/* Default backdrop number of the combat cinematics of each chapter, indexed by
 * chapter_id; used for chars that ignore terrain, 0 = none (use the backdrop of
 * the tile the char stands on). (.object2 const, byte[30]) */
extern const uint8 data_fd2_chapter_combat_cinematic_mode_per_chapter[30];   /* 0x52363 */

/* title attract scroll: rows at which a sound effect and a palette flash are triggered */
extern const int32 data_fd2_animation_title_attract_flash_trigger_rows[15];    /* 0x5204E */

/* game-clear credit-roll per-duel tables, 20 bytes each */
extern const uint8 data_fd2_chapter_ending_credit_roll_top_portrait_id_table[20];    /* 0x525DC  top-half portrait ids */
extern const uint8 data_fd2_chapter_ending_credit_roll_bottom_portrait_id_table[20]; /* 0x525F0  bottom-half portrait ids */
extern const uint8 data_fd2_chapter_ending_credit_roll_scripted_outcome_table[20];   /* 0x52604  scripted_cinematic mode per duel */

extern const uint8 data_fd2_battle_damage_number_format_buffer[5];      /* 0x52045  "    \0" template */
extern const uint8 data_fd2_battle_miss_indicator_sprite_ids[4];        /* 0x5204A  adjacent to format buffer; 4 sprite ids for the MISS indicator */
extern uint8  data_fd2_battle_floating_damage_sprite_id_queue[FLOATING_DAMAGE_QUEUE_CAPACITY];     /* 0x53C6C */
extern uint8  data_fd2_battle_floating_damage_x_offset_queue[FLOATING_DAMAGE_QUEUE_CAPACITY];      /* 0x53D34 */
extern uint8  data_fd2_battle_floating_damage_target_char_idx_queue[FLOATING_DAMAGE_QUEUE_CAPACITY]; /* 0x53DFC */
extern uint32 data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;   /* 0x540FF */
extern uint8 *data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr;      /* 0x54103 */
extern uint8 *data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;    /* 0x54107 */
/* Three parallax BG sub-layer heap pointers @ 0x5410B/0F/13, indexed as an
 * array of three pointers by the BG zoom/scroll cinematic readers (PUSH dword [idx*4 +
 * 0x5410B]). Defined as a real array so C guarantees ascending adjacency:
 * separate tentative scalars do NOT -- Watcom lays BSS/COMDEF objects in
 * REVERSE definition order, which inverts [1]/[2] and feeds garbage pointers
 * to the RLE blitter (the special-attack cinematic crash). */
extern uint8 *data_fd2_battle_special_cinematic_bg_layers[CINEMATIC_BG_LAYER_COUNT];           /* 0x5410B[3] */
/* Per-subframe defender-sprite shake offsets for the combat-hit cinematic;
 * indexed by a decaying shake counter (5..0). (.object2 const int[6]) */
extern const int32 data_fd2_battle_combat_hit_shake_x_offset_table[6];  /* 0x5255F */
extern const int32 data_fd2_battle_combat_hit_shake_y_offset_table[6];  /* 0x52577 */

extern combat_bubble_pos data_fd2_battle_combat_speech_bubble_pos_pairs[2]; /* 0x53A30  [0] = defender, [1] = attacker; [1].x == -1 means the defender cannot counter */

extern uint32 data_fd2_battle_compose_left_edge_clip_offset;            /* 0x53AED */
extern uint32 data_fd2_battle_compose_parallax_scroll_y_rows;          /* 0x53AF1 */
extern uint32 data_fd2_battle_compose_walk_step_sub_pixel_offset;     /* 0x53AF5 */
extern int32  data_fd2_battle_walk_anim_x_scroll_offset;                /* 0x53B07 -- signed: reader does signed /2 (SAR) and left-scroll stores negatives */
extern int32  data_fd2_battle_walk_anim_y_scroll_rows;                  /* 0x53B0B -- signed: reader does SAR EDX,0x1f + IDIV signed divide-by-3 */

/* chapter intro dialog corner offsets: table_a is signed (used with IDIV in the wing slide-in/out animation:
 * base + corner_offs[i]/divisor); table_b is sign-agnostic (additive). */
extern const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[4]; /* 0x526DA */
extern const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_b[4]; /* 0x526EA */

extern uint8 *data_fd2_audio_figani_sfx_bank_buf_ptr;                  /* 0x54117 */
extern uint8  data_fd2_audio_walk_step_sfx_cadence_counter;             /* 0x540FE */
extern uint8 *data_fd2_audio_figani_sfx_bank_defender_buf_ptr;          /* 0x5411B */

extern const uint8  data_fd2_audio_footstep_sfx_per_job_cadence_class_table[29]; /* 0x52618  29B */
extern const uint8 data_fd2_animation_status_overlay_flicker_color_template[30]; /* 0x51F15  per spell id; only passed to an argument its callee never reads */
extern const spell_palette_flash_table data_fd2_animation_spell_palette_flash_table; /* 0x51AAD */
extern const uint8 data_fd2_animation_spell_sprite_offset_table[33];    /* 0x51F33  per spell id: sprite index of frame 0 of the impact animation */
extern const uint8 data_fd2_animation_spell_frame_count_table[33];      /* 0x51F54  per spell id: frame count of the impact animation */
extern const uint8 data_fd2_animation_spell_sfx_id_table[33];        /* 0x51F75  per spell id: sample index in the spell sfx bank played on frame 0, 0 = none */
extern const uint8 data_fd2_animation_spell_overlay_blink_color_base_table[30]; /* 0x52006  per spell id: first palette index of the 8-colour blink ramp */
extern const uint8 data_fd2_animation_spell_projectile_y_offset_table[25]; /* 0x5202C */
extern uint8  data_fd2_battle_summon_minor_anim_state5_frame_counter;    /* 0x540FA */
extern uint8  data_fd2_battle_summon_minor_anim_alternating_blit_toggle; /* 0x540FB */
extern uint8  data_fd2_graphics_figani_pose_anim_subframe_idx;           /* 0x540FC */
extern uint8  data_fd2_graphics_figani_pose_anim_pose_idx;               /* 0x540FD */
extern uint8 *data_fd2_audio_summon_spell_sfx_bank_buf_ptr;             /* 0x5411F */
extern int32  data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[15]; /* 0x53F42 */
extern const uint8  data_fd2_battle_summon_spell_8slot_visibility_table[SUMMON_PRE_ANIM_SLOT_COUNT];            /* 0x523E1 */
extern const uint32 data_fd2_battle_summon_spell_8slot_x_offset_table[SUMMON_PRE_ANIM_SLOT_COUNT];              /* 0x523E8 */
extern const int32  data_fd2_battle_summon_spell_8slot_row_multiplier_table[SUMMON_PRE_ANIM_SLOT_COUNT];        /* 0x52404 */
extern int32  data_fd2_battle_summon_main_anim_12slot_frame_counter_array[SUMMON_MAIN_ANIM_SLOT_COUNT];    /* 0x53F81 */
extern int32  data_fd2_battle_summon_main_anim_12slot_color_idx_array[SUMMON_MAIN_ANIM_SLOT_COUNT];       /* 0x53FB1 */
extern uint8  data_fd2_battle_summon_main_anim_color_rotation_counter;           /* 0x53FE1 */
extern uint8  data_fd2_battle_summon_main_anim_terminate_flag;                   /* 0x53FE2 */
extern uint8  data_fd2_battle_summon_main_anim_odd_even_frame_toggle;            /* 0x53FE3 */
extern const int32 data_fd2_battle_summon_main_anim_12color_x_offset_table[SUMMON_MAIN_ANIM_COLOR_COUNT];        /* 0x52460 */
extern const uint8 data_fd2_battle_summon_main_anim_12color_v_offset_table[SUMMON_MAIN_ANIM_COLOR_COUNT];       /* 0x52490 */
extern const uint8 data_fd2_battle_summon_main_anim_12color_sprite_offset_table[SUMMON_MAIN_ANIM_COLOR_COUNT];  /* 0x5249C */
extern uint8  data_fd2_battle_summon_spell_anim_frame_idx;                      /* 0x53F7E */
extern uint8  data_fd2_battle_summon_spell_anim_aux_state_byte_unread;           /* 0x53F7F */
extern uint8  data_fd2_battle_summon_spell_sprite_anim_tick_counter;             /* 0x53F80 */
extern int32  data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[SUMMON_VARIANT_A_SLOT_COUNT]; /* 0x53FE4 */
extern int32  data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array[SUMMON_VARIANT_A_SLOT_COUNT];    /* 0x53FFC */
extern uint8  data_fd2_battle_summon_anim_variant_a_6slot_sprite_base_array[SUMMON_VARIANT_A_SLOT_COUNT];  /* 0x54014 */
extern uint8  data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter;      /* 0x5401A */
extern uint8  data_fd2_battle_summon_anim_variant_a_terminate_flag;              /* 0x5401B */
extern const int32 data_fd2_battle_summon_anim_variant_a_x_offset_table[SUMMON_VARIANT_A_X_OFFSET_COUNT];  /* 0x524A8 */
extern int32  data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[SUMMON_VARIANT_B_SLOT_COUNT]; /* 0x5401C */
extern int32  data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array[SUMMON_VARIANT_B_SLOT_COUNT];    /* 0x54034 */
extern uint8  data_fd2_battle_summon_anim_variant_b_6slot_sprite_base_array[SUMMON_VARIANT_B_SLOT_COUNT];  /* 0x5404C */
extern uint8  data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter;      /* 0x54052 */
extern uint8  data_fd2_battle_summon_anim_variant_b_terminate_flag;              /* 0x54053 */
extern const int32 data_fd2_battle_summon_anim_variant_b_x_offset_table[SUMMON_VARIANT_B_X_OFFSET_COUNT];  /* 0x524D0 */
extern int32  data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[SUMMON_VARIANT_D_SLOT_COUNT]; /* 0x54097 */
extern int32  data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array[SUMMON_VARIANT_D_SLOT_COUNT];    /* 0x540A7 */
extern uint8  data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter;      /* 0x540B7 */
extern uint8  data_fd2_battle_summon_anim_variant_d_terminate_flag;              /* 0x540B8 */
extern uint8  data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle;       /* 0x540B9 */
extern const int32 data_fd2_animation_summon_variant_d_x_offsets[SUMMON_VARIANT_D_X_OFFSET_COUNT]; /* 0x52511 */
extern const uint8 data_fd2_animation_summon_variant_e_16slot_sprite_base_table[SUMMON_VARIANT_E_SLOT_COUNT]; /* 0x52539 */
extern int32  data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[SUMMON_VARIANT_E_SLOT_COUNT]; /* 0x540BA */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[SUMMON_VARIANT_C_SLOT_COUNT];      /* 0x54054 */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[SUMMON_VARIANT_C_SLOT_COUNT];      /* 0x54068 */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[SUMMON_VARIANT_C_SLOT_COUNT]; /* 0x5407C */
extern uint8  data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[SUMMON_VARIANT_C_SLOT_COUNT]; /* 0x54090 */
extern uint8  data_fd2_battle_summon_anim_variant_c_angle_accumulator;           /* 0x54095 */
extern uint8  data_fd2_battle_summon_anim_variant_c_swap_done_latch;             /* 0x54096 */
extern const int32 data_fd2_animation_summon_variant_c_radial_5slot_offsets[5];  /* 0x524F8 */
extern const uint8 data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets[5]; /* 0x5250C */
extern const double data_fd2_animation_summon_radial_y_amplitude_scale;              /* 0x5022B (1.2 y-amplitude) */
extern const double data_fd2_animation_summon_radial_y_offset_30;                  /* 0x50233 (30.0) */

/* Cast-cinematic handlers of spells 0x00-0x09, indexed by spell id. Only these
 * ids reach the table: fd2_play_spell_cast_sequence sends 0x18 and 0x1C-0x1F to
 * fd2_execute_special_attack_skill and 0x20+ to fd2_execute_summon_spell_cast,
 * and its two callers pass only 0x00-0x09, 0x18 and 0x1C and above. Each entry takes (caster char index, sprite sheet, destination address,
 * destination pitch, phase code) and returns an int: the frame count of the
 * segment for the BEGIN phases, 1 on a damage frame for CAST_PHASE_HIT_FRONT.
 * The 5th argument is an enum spell_cast_phase value. */
extern int (*const data_fd2_battle_spell_cast_cinematic_phase_handler_table[10])(
    uint32, uint32, uint32, uint32, uint32); /* 0x523B9 */
extern uint16 data_fd2_animation_ani_decoder_target_size;               /* 0x52760  byte count of the whole pixel output area */
extern uint8 *data_fd2_animation_ani_decoder_dst_buf;                   /* 0x52762  base of the pixel output area */
extern uint8 *data_fd2_animation_ani_decoder_palette_buf;               /* 0x52766  base of the 0x300-byte palette output area */
extern void (*const data_fd2_animation_ani_decoder_frame_dispatch_table[10])(void);  /* 0x5276A */

/* ---- src/anim/anicine.c ---- */
void fd2_play_char_intro_zoom_anim(uint32 char_unit_id, uint32 mode_flag, uint32 char_sprite, uint32 char_sprite2, uint32 workspace, uint32 bg_sprite, uint32 name_banner_sprite);
void fd2_display_cinematic_image_with_fade(uint32 image1_idx, uint32 palette_idx,
                                           uint32 src_buf, int32 row_idx);
void fd2_play_full_combat_cinematic(uint32 attacker_idx, uint32 defender_idx);
int fd2_execute_combat_hit_cinematic(uint32 attacker_idx, uint32 defender_idx,
    uint32 figani_anim, uint32 silhouette, uint32 workbuf, uint32 dst,
    uint32 banner, uint32 sfx_bank);
void fd2_play_figani_char_intro_animation(uint32 char_idx);
void fd2_play_figani_animation_loop(uint32 caster_idx, uint32 spell_id,
                                    uint8 *caster_figani, uint8 *target_figani,
                                    uint32 workspace, uint32 dst_buf,
                                    uint32 bg_layer_a, uint32 bg_layer_b);
void fd2_step_figani_pose_animation(uint32 figani_data, uint32 palette_op,
                                    uint32 dst_buf, uint32 dst_stride);
void fd2_animate_spell_hit_cinematic(uint32 attacker_idx, uint32 dispatch_sprite_atlas,
                                     uint32 spell_sprite_atlas, int caster_sprite_atlas,
                                     uint32 base_workspace_offset, uint32 bg_workbuf,
                                     int hit_effect_sprite, int spell_type_idx);

/* ---- src/anim/anicombt.c ---- */
void fd2_animate_spell_impact_per_target(uint32, uint32, uint32, uint32);
void fd2_animate_status_effect_overlay_flicker(uint32, uint32, uint32, uint32);
void fd2_animate_spell_full_screen_flash(uint32, uint32, uint32, uint32);
void fd2_animate_spell_overlay_blink(uint32, uint32, uint32, uint32);
void fd2_show_damage_number(uint32 val, uint32 type, uint32 target);
void fd2_show_miss_indicator(uint32 target);
void fd2_animate_spell_projectile_paths(void);
void fd2_play_death_animation_and_mark_dead(void);
uint32 fd2_animate_combat_speech_bubbles(uint32 ci, uint32 ti);
int fd2_animate_combat_hit_with_hp_drain(uint32 a, uint32 d, uint32 st);
void fd2_animate_attack_hit_sequence(uint32 attacker_idx, uint32 defender_idx);
void fd2_animate_phase_banner_slide_in(uint32 banner_sprite_id);
void fd2_animate_phase_banner_slide_out(uint32 banner_sprite_id);

/* ---- src/anim/anidec.c ---- */
void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf, uint32 palette_buf);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_ani_decoder_set_target_buffer modify [eax ebx ecx edx];
void fd2_ani_decoder_decode_frame_bytes(uint16 count, uint32 src);
#pragma aux fd2_ani_decoder_decode_frame_bytes modify [eax ebx ecx edx];
void fd2_ani_decoder_chunk_palette_fill_byte(void);
void fd2_ani_decoder_chunk_palette_load_literal(void);
void fd2_ani_decoder_chunk_palette_load_rle(void);
void fd2_ani_decoder_chunk_palette_load_run_pairs(void);
void fd2_ani_decoder_chunk_row_fill_byte(void);
void fd2_ani_decoder_chunk_row_copy_literal(void);
void fd2_ani_decoder_chunk_row_decode_rle(void);
void fd2_ani_decoder_chunk_sparse_set_byte(void);
void fd2_ani_decoder_chunk_sparse_set_run_byte(void);
void fd2_ani_decoder_chunk_sparse_copy_literal(void);

/* ---- src/anim/aniend.c ---- */
void fd2_play_chapter_21_hidden_stage_unlock_cinematic(void);
void fd2_play_game_ending_cinematic(void);
void fd2_play_game_over_sequence(void);
int /* enum title_menu_choice */ fd2_title_attract_and_main_menu(void);
void fd2_play_final_chapter_30_ending(void);

/* ---- src/anim/anispell.c ---- */
void fd2_animate_bg_zoom_transition_in(uint32 char_unit_id, uint32 char_figani, uint32 clear_buf, uint32 workspace, uint32 terrain_bg);
void fd2_animate_bg_zoom_transition_out(uint32 char_unit_id, uint32 char_figani, uint32 name_banner_sprite, uint32 clear_buf, uint32 workspace, uint32 terrain_bg);
void fd2_play_class_promotion_cinematic(uint32 promoting_char_idx, uint32 target_class_id);
void fd2_cycle_sprite_anim_with_bg_frames(uint32 sprite_atlas, uint32 workspace, uint32 iter_count);
void fd2_play_ani_file_animation_sequence(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,
                                          uint32 skip_on_key_flag);
void fd2_play_spell_cast_sequence(uint32 ci, uint32 si, uint32 nt, uint32 tb);

/* ---- src/anim/anisummn.c ---- */
void fd2_tick_sprite_animation_step(uint8 *p_frame_idx, uint8 *p_tick, int dst_buf, int dst_stride, uint32 sheet_ptr);
int fd2_tick_summon_spell_minor_animation_state(uint32 sh, uint32 sa, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_anim_variant_d_3slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_anim_variant_e_16slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_anim_variant_a_6slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_anim_variant_b_6slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_spell_animation_state(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_spell_main_animation_state(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_spell_setup_pre_animation_8slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);
int fd2_tick_summon_anim_variant_c_5slot_radial(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 /* enum spell_cast_phase */ sc);

/* ---- src/anim/aniui.c ---- */
void fd2_animate_palette_flash_pulse_white(void);
void fd2_cinematic_warp_char_to_tile(uint32 char_id, uint32 tile_x, uint32 tile_y);
void fd2_animate_shop_transaction_feedback(void);
void fd2_animate_scroll_up_in_shop_dialog(void);
void fd2_animate_scroll_down_in_shop_dialog(void);
void fd2_tick_walk_step_footstep_sfx(uint32 walking_char_idx);
void fd2_animate_screen_shake(uint32 num_frames);
void fd2_animate_money_increment(uint32 delta);
void fd2_animate_money_decrement(uint32 delta);
void fd2_animate_chapter_intro_dialog_wings(uint32 open_or_close);
void fd2_animate_party_addition_with_appear_effect(uint32 target_race_id);

/* ---- src/anim/aniwalk.c ---- */
void fd2_tick_tile_event_animations(void);
void fd2_walk_step_down(uint32 char_idx);
void fd2_walk_step_left(uint32 char_idx);
void fd2_walk_step_up(uint32 char_idx);
void fd2_walk_step_right(uint32 char_idx);
void fd2_walk_path_animation_loop(uint32 char_idx, uint32 path_buf, uint32 step_count);
void fd2_slide_panel_step_left_main(uint32 src_buffer, uint32 frame_idx);
void fd2_slide_panel_step_right_main(uint32 src_buffer, uint32 frame_idx);
void fd2_slide_panel_step_top_small(uint32 src_buffer, uint32 frame_idx);
void fd2_slide_panel_step_bottom_main(uint32 src_buffer, uint32 frame_idx);
void fd2_slide_panel_step_bottom_small(uint32 src_buffer, uint32 frame_idx);
void fd2_slide_panel_up_partial_step(uint32 y_offset, uint32 dst_workspace, uint32 src_buffer);
void fd2_slide_panel_down_step(uint32 y_offset, uint32 dst_workspace, uint32 src_buffer);
void fd2_render_status_screen_slide_frame(uint32 frame_idx, uint32 workspace, uint32 src_buffer, int snapshot_b);

#endif /* ANIM_H */

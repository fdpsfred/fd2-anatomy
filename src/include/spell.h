#ifndef SPELL_H
#define SPELL_H

#include "common.h"
#include "gfx.h"

/* Types, constants, globals and prototypes of the src/spell/ subsystem. */

/* Damage multiplier of a special attack, in tenths: fd2_execute_special_attack_skill
 * picks one by spell id, base damage = caster ap * multiplier / 10 (signed). */
enum special_attack_multiplier {
    SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER       = 0xF,  /* 1.5x: spell 0x18 破龍擊 */
    SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH = 0x14, /* 2.0x: spell 0x1C 淒煌斬 */
    SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE        = 0xC,  /* 1.2x: spell 0x1D 熾炎刀 */
    SPECIAL_ATTACK_MULTIPLIER_DEFAULT              = 0x12  /* 1.8x: any other spell id (the caller passes 0x1E 音速刃 and 0x1F) */
};

/* Rule values of the summon spells (fd2_execute_summon_spell_cast). */
enum summon_spell_rule {
    SUMMON_SYLPH_HEAL_BASE = 0x320  /* 800: base_heal of the group HP heal of 風妖精 (spell 0x21), passed to fd2_cast_group_hp_heal_spell; the heal formula makes it 720 + (rng % 100) * 800 / 1000 before HP is capped at hp_max */
};

/* Warp animation (fd2_animate_warp_teleport_char and its two steps): the
 * circle drawn around the warping character by
 * fd2_render_filled_circle_band_anim. */
enum warp_circle_geometry {
    WARP_CIRCLE_RADIUS = 0xB /* 11 pixels: radius of the circle */
};

/* fd2_animate_warp_out_collapse counts frame_iter down from the last frame to
 * 0; the band top is (src_y / WARP_OUT_COLLAPSE_LAST_FRAME) * frame_iter
 * (signed), so the first frame drawn starts at src_y and the last at 0. */
enum warp_out_collapse_anim {
    WARP_OUT_COLLAPSE_LAST_FRAME = 5
};

/* highlighted_idx of fd2_draw_spell_selection_list when no cell is drawn in the
 * selected text colour: the list compares each cell index (0, 1, ...) with it,
 * and no cell index equals -1. */
enum spell_list_highlight {
    SPELL_LIST_NO_HIGHLIGHT = -1
};

/* Warp portal of fd2_animate_warp_portal_open_at: WARP_PORTAL_FRAME_COUNT
 * frames; frame n draws sprite WARP_PORTAL_FIRST_SPRITE + n of the sheet at
 * data_fd2_resource_portrait_sheet_ptr (FDOTHER_PORTRAIT_SPRITES). */
enum warp_portal_open_anim {
    WARP_PORTAL_FIRST_SPRITE = 0x72, /* sprite of frame 0 */
    WARP_PORTAL_FRAME_COUNT  = 0xB   /* 11 frames: sprites 0x72..0x7C */
};

/* Screen shake of fd2_cast_earthquake_spell_with_screen_shake. The slow shake
 * draws EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT frames, one per entry of each of its
 * three local arrays src_x_offsets, src_y_offsets and src_steps; the fast
 * tremor then cycles through the EARTHQUAKE_TREMOR_CYCLE entries of its table
 * of frame buffers. */
enum earthquake_shake_anim {
    EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT = 3,
    EARTHQUAKE_TREMOR_CYCLE           = 4
};

/* Radial sprite scatter of fd2_execute_aoe_spell_with_caster_portrait_radial_scatter
 * and fd2_scatter_sprite_around_origin_with_random_offset, in battle view
 * pixel coordinates. A sprite is drawn only when 0 < x < AOE_SCATTER_SPRITE_X_END
 * and 0 < y < AOE_SCATTER_SPRITE_Y_END. It rises 1..AOE_SCATTER_RISE_SPEED_COUNT
 * pixels per frame (picked at random when it is scattered) and is scattered
 * again once its y is below AOE_SCATTER_RESCATTER_Y. */
enum aoe_scatter_anim {
    AOE_SCATTER_SPRITE_X_END     = BATTLE_VIEW_WIDTH - 2,  /* 0x136 */
    AOE_SCATTER_SPRITE_Y_END     = BATTLE_VIEW_HEIGHT - 2, /* 0xBE */
    AOE_SCATTER_RISE_SPEED_COUNT = 8,
    AOE_SCATTER_RESCATTER_Y      = -10
};

/* Stack slots fd2_execute_special_attack_skill holds the targets' FIGANI pose
 * sheets in; all are cleared before the sheets of n_targets targets are
 * loaded (n_targets is not checked against it). */
enum special_attack_figani_slots {
    SPECIAL_ATTACK_FIGANI_SLOT_COUNT = 30
};

/* Parts fd2_execute_special_attack_skill takes a target's HP down in: after
 * the k-th impact frame of the cast animation the target's HP is its HP
 * before the attack minus k * damage / steps (signed division). */
enum special_attack_damage_steps {
    SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT              = 1, /* any spell id but 0x1C */
    SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH = 8  /* spell 0x1C 淒煌斬 */
};

/* Return value of fd2_spell_select_input_loop, one key of the battle spell
 * list; fd2_spell_selection_menu_main calls it again while it returns
 * SPELL_SELECT_PENDING. */
enum spell_select_result {
    SPELL_SELECT_CANCELLED = -1, /* Esc (or Delete) */
    SPELL_SELECT_PENDING   = 0,  /* cursor moved, other key, or not enough MP */
    SPELL_SELECT_CONFIRMED = 1   /* confirm key on a spell the caster has the MP for */
};

/* Return value of fd2_spell_selection_menu_main; its caller
 * fd2_player_inline_action_menu_dispatch opens the spell menu again on
 * SPELL_MENU_RETRY and goes back to the action menu on SPELL_MENU_CANCELLED. */
enum spell_menu_result {
    SPELL_MENU_CANCELLED = -1, /* Esc in the spell list */
    SPELL_MENU_RETRY     = 0,  /* target selection cancelled */
    SPELL_MENU_CAST      = 1   /* the spell was cast */
};

/* fd2_play_spell_palette_flash_with_sfx: times palette entry 0 flashes in the
 * spell's colour (one BIOS tick lit, one tick black). */
enum spell_palette_flash {
    SPELL_PALETTE_FLASH_COUNT = 4
};

/* Fraction of the target's AP (DP) that the AP-up (DP-up) spell adds, before
 * the +1 (fd2_cast_ap_boost_spell, FMUL at 0x227DF; fd2_cast_dp_boost_spell,
 * FMUL at 0x22924; the original's literals are the doubles at 0x50210 and
 * 0x50218). */
#define SPELL_AP_BOOST_FACTOR 0.15
#define SPELL_DP_BOOST_FACTOR 0.15

/* Radians per degree as the original wrote it, a 7-digit approximation of
 * pi/180 (fd2_scatter_sprite_around_origin_with_random_offset, FMUL at
 * 0x21DFC; the literal at 0x501F8). */
#define RADIAN_PER_DEGREE 0.0174532
/* Added to the y coordinate of a scattered area-spell sprite (same function,
 * FADD at 0x21E75; the literal at 0x50200). */
#define SCATTER_Y_OFFSET (-8.0)

/* ---- globals ---- */
extern uint32 data_fd2_battle_teleport_dest_world_x;                    /* 0x51CF9 */
extern uint32 data_fd2_battle_teleport_dest_world_y;                    /* 0x51CFD */
extern int32 data_fd2_battle_spell_aoe_count_and_fx_queue_idx;          /* 0x53EC4 */

extern const uint8 data_fd2_battle_special_attack_shake_x_offset_table[6];   /* 0x52549  per-sub-frame X-offset cache */

extern void (*const data_fd2_battle_spell_handler_table[28])(uint32, uint32, uint8 *); /* 0x51D01 */

/* ---- src/spell/spell.c ---- */
void fd2_spell_handler_id_0_via_targeted_blink(uint32 caster_idx, int32 target_count, uint8 *target_idx_array);
void fd2_spell_handler_id_1_via_targeted_blink(uint32 caster_idx, int32 target_count, uint8 *target_idx_array);
void fd2_spell_handler_id_2_via_targeted_blink(uint32 caster_idx, int32 target_count, uint8 *target_idx_array);
void fd2_spell_handler_id_3_via_targeted_blink(uint32 caster_idx, int32 target_count, uint8 *target_idx_array);
void fd2_spell_handler_id_4_via_full_screen_flash(int, int, uint8 *);
void fd2_spell_handler_id_5_via_full_screen_flash(int, int, uint8 *);
void fd2_spell_handler_id_6_via_full_screen_flash(int, int, uint8 *);
void fd2_spell_handler_id_7_via_full_screen_flash(int, int, uint8 *);
void fd2_spell_handler_id_8_via_targeted_blink(uint32 caster_idx, int32 target_count, uint8 *target_idx_array);
void fd2_cast_spell_0a_basic(int, int, uint8 *);
void fd2_cast_spell_0b_with_prefx(int, int, uint8 *);
void fd2_cast_spell_0c_with_prefx(int, int, uint8 *);
void fd2_cast_spell_0d_variant_b(int, int, uint8 *);
void fd2_cast_spell_0e_variant_b(int, int, uint8 *);
void fd2_cast_spell_0f_variant_b(int, int, uint8 *);
void fd2_cast_spell_10_variant_b(int, int, uint8 *);
void fd2_cast_spell_11_ap_boost(int, int, uint8 *);
void fd2_cast_spell_12_dp_boost(int, int, uint8 *);
void fd2_cast_spell_13_speed_boost(uint32, uint32, uint8 *);
void fd2_cast_spell_14_dispatch(uint32, uint32, uint8 *);
void fd2_cast_spell_15_dispatch(uint32, uint32, uint8 *);
void fd2_cast_spell_16_dispatch(int, int, uint8 *);
void fd2_cast_spell_1a_dispatch(int, int, uint8 *);
void fd2_cast_spell_1b_dispatch(int, int, uint8 *);

/* ---- src/spell/spellcin.c ---- */
void fd2_cast_earthquake_spell_with_screen_shake(uint32, uint32, uint32, uint8 *);
void fd2_execute_variant_b_heal_cast(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, int32 target_count, uint32 target_idx_array);
void fd2_cast_screen_wide_spell_with_fade(uint32 epicenter_tile_x, uint32 epicenter_tile_y, uint32 starting_radius, int radius_increment);
void fd2_play_rising_pre_cast_effect(int caster_idx, int radius, int radius_step);
void fd2_play_variant_b_slide_pre_effect(int radius, int radius_step);
void fd2_execute_aoe_spell_with_caster_portrait_radial_scatter(int, int, int, int, int, int, uint32 *);
void fd2_scatter_sprite_around_origin_with_random_offset(int scatter_range_max, int sprite_idx, int16 *sprite_x, int16 *sprite_y, uint8 *sprite_rise_speed, int origin_x, int origin_y);
void fd2_animate_warp_teleport_char(uint32, uint32, uint32, uint32, uint32);
void fd2_animate_warp_portal_open_at(uint32, uint32, uint32);
int  fd2_animate_warp_out_collapse(int, int, void *, uint32, uint32, int);
void fd2_animate_warp_in_expand(uint32, uint32, uint32, uint32, uint32, uint32 *, int);
void fd2_execute_special_attack_skill(uint32 caster_idx, uint32 spell_id, int n_targets, uint8 *target_idx_buf);
void fd2_execute_summon_spell_cast(uint32 caster_idx, uint32 spell_id, uint32 n_targets, int target_id_array);

/* ---- src/spell/spelleff.c ---- */
void fd2_cast_spell_17_teleport(uint32, uint32, uint32);
void fd2_execute_offensive_targeted_spell(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, int32 target_count, uint32 target_idx_array);
void fd2_execute_offensive_targeted_spell_variant_b(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, int32 target_count, uint32 target_idx_array);
void fd2_execute_offensive_full_screen_flash_spell(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, int32 target_count, uint32 target_idx_array);
void fd2_execute_offensive_single_target_spell_id_9(uint32 caster_idx, uint32 target_count, uint8 *target_idx_array);
void fd2_apply_status_effect_with_anim(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, uint32 target_count, uint32 target_idx_array, uint32 status_byte_offset);
void fd2_cast_status_inflict_spell_wrapper(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, uint32 target_count, uint32 target_idx_array, uint32 status_byte_offset);
void fd2_cast_ap_boost_spell(int, int, uint8 *);
void fd2_cast_dp_boost_spell(int, int, uint8 *);
void fd2_cast_speed_boost_spell(uint32, uint32, uint32);
void fd2_execute_reactivate_spell_id_25(int, int, uint8 *);
void fd2_apply_item_stat_modifier_with_anim(uint32, uint32, uint32, uint32, uint32, uint32, uint32);
void fd2_apply_attack_spell_damage(uint32 caster_idx, int32 target_count, uint32 target_idx_array, uint32 /* enum spell_id */ spell_id);
void fd2_cast_group_hp_heal_spell(uint32 caster_idx, int32 target_count, uint32 target_idx_array, int base_heal);
void fd2_cast_status_cure_spell(uint32 caster_idx, uint32 /* enum spell_id */ spell_id, uint32 target_count, uint32 target_idx_array, uint32 status_byte_offset);
void fd2_cast_status_inflict_spell(uint32, uint32, uint32, uint32, uint32);
void fd2_apply_use_effect_dispatch(uint32 ci, uint32 sl, uint32 n, uint32 buf);

/* ---- src/spell/spellsel.c ---- */
int /* enum spell_menu_result */ fd2_spell_selection_menu_main(uint32 caster_idx);
int /* enum spell_select_result */ fd2_spell_select_input_loop(uint32 caster_idx);
void fd2_draw_spell_selection_list(uint32 caster_idx, uint32 highlighted_idx, uint32 render_buf);
void fd2_play_spell_palette_flash_with_sfx(int spell_id);
void fd2_grant_spell_to_char(uint32 char_idx, uint32 spell_id);
int fd2_build_usable_spell_list(uint32 char_idx, uint32 out_buf);

#endif /* SPELL_H */

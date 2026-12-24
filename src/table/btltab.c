/*
 * btltab.c -- battle tables (.object2)
 *
 * Terrain modifiers, the size of the battle view, the handler tables of chapter events,
 * spells and spell cinematics, and the crit rate of each job.
 */

#include "fd2.h"

/* data_fd2_battle_tile_attr_ap_modifier_table @ 0x51A12
 *
 * AP modifier of each terrain class, in signed percent. Index: the terrain_class of the
 * unit's tile (tile_info.attr.terrain_class); for the attacker in the AI scoring this is
 * the tile it would attack from. The modified value is ap + ap * modifier / 100
 * (0x1EDA7-0x1EDBF).
 *
 * The damage calculations apply it only to units that do not fly
 * (fd2_check_char_is_flying returns 0; 0x1ED7E-0x1ED8C, 0x2A056-0x2A064). The AI
 * scoring in fd2_ai_score_physical_attack has the test the other way round and applies
 * it only to flying units (0x143C9-0x143D7, 0x14532-0x14540).
 * fd2_render_terrain_info_hud_panel shows the value of the tile under the cursor. */
const int32 data_fd2_battle_tile_attr_ap_modifier_table[6] = {
    5, 0, -5, -5, -5, 0
};

/* data_fd2_battle_tile_attr_dp_modifier_table @ 0x51A2A
 *
 * DP modifier of each terrain class, in signed percent. Index, formula and the units it
 * applies to are those of data_fd2_battle_tile_attr_ap_modifier_table
 * (0x1EDEC-0x1EE04). */
const int32 data_fd2_battle_tile_attr_dp_modifier_table[6] = {
    0, 0, 10, 10, -5, 0
};

/* data_fd2_battle_view_window_width_tiles @ 0x51A87
 *
 * Width of the battle view window in map tiles. Used with
 * data_fd2_battle_view_window_origin_x to skip what lies outside the window (most sprite
 * functions also accept one column more at each side, 0x12848-0x12865), to stop the
 * scrolling at the right edge of the map (0x13363-0x13374) and to find the centre of the
 * view for the zoom: width * 0x600 is half the window in 1/0x80 pixel (0x2007B-0x20088).
 *
 * Nothing writes it. It is not const because the original has it in the data object,
 * where the compiler puts a scalar only when it is not const. */
uint32 data_fd2_battle_view_window_width_tiles = BATTLE_VIEW_COLS;

/* data_fd2_battle_view_window_height_tiles @ 0x51A8B
 *
 * Height of the battle view window in map tiles, the y counterpart of
 * data_fd2_battle_view_window_width_tiles: tests against
 * data_fd2_battle_view_window_origin_y, the scroll stop at the bottom edge of the map
 * (0x12EF9-0x12F0A) and the zoom centre (0x200A1-0x200AE). Most sprite functions accept
 * one row above the window and two rows below it (0x1286B-0x12889).
 *
 * Never written, and not const for the same reason as the width. */
uint32 data_fd2_battle_view_window_height_tiles = BATTLE_VIEW_ROWS;

/* data_fd2_chapter_event_handler_table @ 0x51B91
 *
 * The chapter event handlers, indexed by event handler number; the two hex digits in a
 * handler's name are its index. The sources of the number:
 *  - a tile event: fd2_check_tile_event_post_action stores it in
 *    data_fd2_chapter_pending_event_handler_idx, and the loops that let a unit act
 *    call the handler after the action (0x1198A-0x119A3, 0x1711B-0x17134,
 *    0x1D87E-0x1D897, 0x1D94A-0x1D963, 0x1D9DA-0x1D9F3);
 *  - a pickup tile whose drop_record is neither DROP_ITEM nor DROP_GOLD (0x191CB-0x191D7,
 *    0x19429-0x19511);
 *  - a turn event of the current turn and phase (0x1A840-0x1A85A);
 *  - the DROP_EVENT record of a killed unit (0x1AC05-0x1AC1A).
 *
 * The argument is a runtime_char index: the unit that acted, the unit that searches the
 * pickup tile (0x19510) or the unit that receives the drops (0x1AC19). A turn event
 * passes 0 (0x1A858). */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_chapter_event_handler_table[90])(uint32) = {
    fd2_chapter_event_handler_00__ch1_dialog_with_state,
    fd2_chapter_event_handler_01__ch1_dialog_with_state,
    fd2_chapter_event_handler_02__ch1_dialog_with_state,
    fd2_chapter_event_handler_03__ch1_dialog_with_state,
    fd2_chapter_event_handler_04__ch1_hawat_berserk,
    fd2_chapter_event_handler_05__ch13_thunk,
    fd2_chapter_event_handler_06__ch2_reinforcement,
    fd2_chapter_event_handler_07__ch13_dialog_with_state,
    fd2_chapter_event_handler_08__ch13_first_time,
    fd2_chapter_event_handler_09__ch3_char_cond,
    fd2_chapter_event_handler_0a__ch14_first_time,
    fd2_chapter_event_handler_0b__ch4_dialog,
    fd2_chapter_event_handler_0c__ch4_orc_flee,
    fd2_chapter_event_handler_0d__ch15_dialog_with_state,
    fd2_chapter_event_handler_0e__ch5_dialog_with_state,
    fd2_chapter_event_handler_0f__ch5_dialog_with_state,
    fd2_chapter_event_handler_10__ch5_dialog,
    fd2_chapter_event_handler_11__ch5_dialog_with_state,
    fd2_chapter_event_handler_12__ch15_dialog_with_state,
    fd2_chapter_event_handler_13__ch5_boss_defeat,
    fd2_chapter_event_handler_14__ch6_dialog,
    fd2_chapter_event_handler_15__ch6_char_cond,
    fd2_chapter_event_handler_16__ch6_char_cond,
    fd2_chapter_event_handler_17__ch6_captain_defeat,
    fd2_chapter_event_handler_18__ch7_captain_defeat,
    fd2_chapter_event_handler_19__ch7_first_time,
    fd2_chapter_event_handler_1a__ch7_char_cond,
    fd2_chapter_event_handler_1b__ch8_cinematic,
    fd2_chapter_event_handler_1c__ch8_ai_ctrl,
    fd2_chapter_event_handler_1d__ch8_captain_defeat,
    fd2_chapter_event_handler_1e__ch9_laiting_defeat,
    fd2_chapter_event_handler_1f__ch9_reinforcement,
    fd2_chapter_event_handler_20__ch10_dialog,
    fd2_chapter_event_handler_21__ch10_dialog_with_state,
    fd2_chapter_event_handler_22__ch10_boss_defeat,
    fd2_chapter_event_handler_23__ch12_cinematic,
    fd2_chapter_event_handler_24__ch12_ai_ctrl,
    fd2_chapter_event_handler_25__ch12_orc_leader_defeat,
    fd2_chapter_event_handler_26__ch15_dialog,
    fd2_chapter_event_handler_27__ch15_eye_gem_drop,
    fd2_chapter_event_handler_28__ch17_dialog_with_state,
    fd2_chapter_event_handler_29__ch17_eye_gem_drop,
    fd2_chapter_event_handler_2a__ch18_dialog,
    fd2_chapter_event_handler_2b__ch18_ai_ctrl,
    fd2_chapter_event_handler_2c__ch19_ai_ctrl,
    fd2_chapter_event_handler_2d__ch19_ai_ctrl,
    fd2_chapter_event_handler_2e__ch19_reinforcement,
    fd2_chapter_event_handler_2f__ch21_turn_gated,
    fd2_chapter_event_handler_30__ch21_ai_ctrl,
    fd2_chapter_event_handler_31__ch22_turn_gated,
    fd2_chapter_event_handler_32__ch22_sara_recruit,
    fd2_chapter_event_handler_33__ch22_teleport_staff_drop,
    fd2_chapter_event_handler_34__ch23_portrait_cutscene,
    fd2_chapter_event_handler_35__ch23_mech_boss_defeat,
    fd2_chapter_event_handler_36__ch24_cinematic,
    fd2_chapter_event_handler_37__ch25_first_time,
    fd2_chapter_event_handler_38__ch25_dialog_with_state,
    fd2_chapter_event_handler_39__ch26_cinematic,
    fd2_chapter_event_handler_3a__ch26_pickup,
    fd2_chapter_event_handler_3b__ch26_ai_ctrl,
    fd2_chapter_event_handler_3c__ch26_ai_ctrl,
    fd2_chapter_event_handler_3d__ch26_ward_recruit,
    fd2_chapter_event_handler_3e__ch27_dyn_turn_event,
    fd2_chapter_event_handler_3f__ch27_portrait_cutscene,
    fd2_chapter_event_handler_40__ch27_mech_defeat_seq,
    fd2_chapter_event_handler_41__ch28_dyn_turn_event,
    fd2_chapter_event_handler_42__ch28_dialog_only,
    fd2_chapter_event_handler_43__ch28_arm_turn_event,
    fd2_chapter_event_handler_44__ch28_dialog_with_state,
    fd2_chapter_event_handler_45__ch28_dyn_turn_event,
    fd2_chapter_event_handler_46__ch28_dialog_with_state,
    fd2_chapter_event_handler_47__ch28_mech_defeat_seq,
    fd2_chapter_event_handler_48__ch29_portrait_cutscene,
    fd2_chapter_event_handler_49__ch29_dragon_down_1,
    fd2_chapter_event_handler_4a__ch29_dyn_turn_event,
    fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger,
    fd2_chapter_event_handler_4c__ch29_major_cinematic,
    fd2_chapter_event_handler_4d__ch29_dragon_down_2,
    fd2_chapter_event_handler_4e__ch29_dragon_down_3,
    fd2_chapter_event_handler_4f__ch29_dyn_turn_event,
    fd2_chapter_event_handler_50__ch30_ai_ctrl,
    fd2_chapter_event_handler_51__ch30_boss_defeat_pump,
    fd2_chapter_event_handler_52__ch30_major_cinematic,
    fd2_chapter_event_handler_53__ch30_final_boss_defeat,
    fd2_chapter_event_handler_54__ch27_ai_ctrl,
    fd2_chapter_event_handler_55__unref_sentinel,
    fd2_chapter_event_handler_56__unref_sentinel,
    fd2_chapter_event_handler_57__unref_sentinel,
    fd2_chapter_event_handler_58__unref_sentinel,
    fd2_chapter_event_handler_59__unref_sentinel
};
FD2_EXTERN_C_END

/* data_fd2_battle_spell_handler_table @ 0x51D01
 *
 * The functions that carry out a spell on the battle map, indexed by spell id
 * (enum spell_id, 0x00..0x1B). Arguments: caster index, number of targets, array of
 * target indices (runtime_char indices, one byte each). SPELL_DRAGON_BREAKER (0x18)
 * has the handler of SPELL_DIVINE_GRACE (0x10).
 *
 * fd2_spell_selection_menu_main uses the table for 0x09..0x1B except 0x18
 * (0x1D414-0x1D421), fd2_execute_ai_offensive_spell for ids from 0x0A, and for the lower
 * ones when data_fd2_ui_game_speed_flag is not 0 (0x153DE-0x153F0). Both hand the other
 * spells to fd2_play_spell_cast_sequence.
 *
 * The casts are needed because the handlers declare their parameters with different
 * types. */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_battle_spell_handler_table[28])(uint32, uint32, uint8 *) = {
    /* 0x00 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_0_via_targeted_blink,
    /* 0x01 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_1_via_targeted_blink,
    /* 0x02 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_2_via_targeted_blink,
    /* 0x03 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_3_via_targeted_blink,
    /* 0x04 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_4_via_full_screen_flash,
    /* 0x05 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_5_via_full_screen_flash,
    /* 0x06 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_6_via_full_screen_flash,
    /* 0x07 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_7_via_full_screen_flash,
    /* 0x08 */ (void (*)(uint32, uint32, uint8 *)) fd2_spell_handler_id_8_via_targeted_blink,
    /* 0x09 */ (void (*)(uint32, uint32, uint8 *)) fd2_execute_offensive_single_target_spell_id_9,
    /* 0x0a */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0a_basic,
    /* 0x0b */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0b_with_prefx,
    /* 0x0c */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0c_with_prefx,
    /* 0x0d */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0d_variant_b,
    /* 0x0e */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0e_variant_b,
    /* 0x0f */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_0f_variant_b,
    /* 0x10 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_10_variant_b,
    /* 0x11 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_11_ap_boost,
    /* 0x12 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_12_dp_boost,
    /* 0x13 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_13_speed_boost,
    /* 0x14 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_14_dispatch,
    /* 0x15 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_15_dispatch,
    /* 0x16 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_16_dispatch,
    /* 0x17 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_17_teleport,
    /* 0x18 */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_10_variant_b,
    /* 0x19 */ (void (*)(uint32, uint32, uint8 *)) fd2_execute_reactivate_spell_id_25,
    /* 0x1a */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_1a_dispatch,
    /* 0x1b */ (void (*)(uint32, uint32, uint8 *)) fd2_cast_spell_1b_dispatch
};
FD2_EXTERN_C_END

/* 0x51F96-0x52005 (112 bytes) is the initial value of
 * fd2_calc_magic_damage's local array job_damage_tenths. */

/* The 9 bytes at 0x52045-0x5204D are the initial values of two local
 * arrays, not globals: 0x52045-0x52049 ("    " and its NUL) is digits of
 * fd2_show_damage_number, copied into its frame with MOVSD + MOVSB
 * (0x1E0F2-0x1E0F8); 0x5204A-0x5204D is sprite_ids of
 * fd2_show_miss_indicator, read as one dword (0x1E1EE). */

/* data_fd2_battle_job_crit_rate_table @ 0x5239B
 *
 * Base critical hit chance of each job, in percent. Index: job_id - 1 (0x1ED38-0x1ED3D,
 * 0x2A00F-0x2A014), so entry 0 is JOB_SWORDSMAN and the last one JOB_UNKNOWN_1C;
 * JOB_DRAGON (0) has no entry. A weapon with ITEM_SPECIAL_CRIT_BONUS adds its
 * special_chance (0x1EE17-0x1EE20). A critical hit halves the defender's DP
 * (0x1EEF5-0x1EF6A). */
const uint8 data_fd2_battle_job_crit_rate_table[28] = {
    /* job 0x01 */  5, /* job 0x02 */  3, /* job 0x03 */  3, /* job 0x04 */  5,
    /* job 0x05 */  3, /* job 0x06 */  3, /* job 0x07 */  0, /* job 0x08 */ 18,
    /* job 0x09 */  5, /* job 0x0a */  3, /* job 0x0b */  3, /* job 0x0c */ 12,
    /* job 0x0d */  3, /* job 0x0e */  3, /* job 0x0f */ 12, /* job 0x10 */ 10,
    /* job 0x11 */  6, /* job 0x12 */  3, /* job 0x13 */  3, /* job 0x14 */  7,
    /* job 0x15 */  3, /* job 0x16 */  3, /* job 0x17 */ 30, /* job 0x18 */ 18,
    /* job 0x19 */  0, /* job 0x1a */  0, /* job 0x1b */  0, /* job 0x1c */  0
};

/* data_fd2_battle_spell_cast_cinematic_phase_handler_table @ 0x523B9
 *
 * Animation handlers of the full-screen spell cast, indexed by spell id 0x00..0x09.
 * fd2_play_spell_cast_sequence sends 0x18, 0x1C-0x1F and 0x20 and above to other
 * functions first (0x2A7B3-0x2A7FB), and its callers pass none of 0x0A..0x17 and
 * 0x19..0x1B (0x153DE, 0x1D414-0x1D421).
 *
 * Arguments: caster's runtime_char index, effect sprite sheet, destination address,
 * destination pitch, enum spell_cast_phase. The result matters in two cases: a BEGIN
 * phase returns the number of frames of its segment (0x2AC2F, 0x2B0C2, 0x2B16F), and
 * CAST_PHASE_HIT_FRONT returns 1 on a frame where damage lands (0x2AEC0).
 *
 * The casts are needed because the handlers declare their parameters with different
 * types; some take the phase as uint8. */
FD2_EXTERN_C_BEGIN
int (*const data_fd2_battle_spell_cast_cinematic_phase_handler_table[10])(
        uint32, uint32, uint32, uint32, uint32) = {
    /* 0 0x26152 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_spell_setup_pre_animation_8slot,
    /* 1 0x262EF */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_render_summon_aura_sprite_ring,
    /* 2 0x26528 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_spell_animation_state,
    /* 3 0x26795 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_spell_main_animation_state,
    /* 4 0x269D3 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_anim_variant_a_6slot,
    /* 5 0x26BFD */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_anim_variant_b_6slot,
    /* 6 0x26E39 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_anim_variant_c_5slot_radial,
    /* 7 0x272B8 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_anim_variant_d_3slot,
    /* 8 0x274B0 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_anim_variant_e_16slot,
    /* 9 0x275D6 */ (int (*)(uint32, uint32, uint32, uint32, uint32)) fd2_tick_summon_spell_minor_animation_state
};
FD2_EXTERN_C_END

/* 0x523E1-0x5241F (63 bytes) are the initial values of the three local
 * arrays back_layer, x_off and row_mul of
 * fd2_tick_summon_spell_setup_pre_animation_8slot; 0x52420-0x5243F and
 * 0x52440-0x5245F (src/table/btltab2.c) are those of x_off and row_mul of
 * fd2_render_summon_aura_sprite_ring. */

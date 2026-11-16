#ifndef ANIM_H
#define ANIM_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/anim/ subsystem. */

/* ---- globals ---- */
/* Per-chapter combat-cinematic terrain override byte for immune (flying/
 * lifted) classes; indexed by chapter id. (.object2 const, byte[30]) */
extern const uint8 data_fd2_chapter_combat_cinematic_mode_per_chapter[30];   /* 0x52363 */

/* ending cinematic scripted-frame table */
extern const int32 data_fd2_chapter_ending_music_trigger_frames[15];    /* 0x5204E  scroll-row thresholds for SFX/palette swaps */

/* game-clear credit-roll per-duel tables, 20 bytes each */
extern const uint8 data_fd2_chapter_ending_credit_roll_top_portrait_id_table[20];    /* 0x525DC  top-half portrait ids */
extern const uint8 data_fd2_chapter_ending_credit_roll_bottom_portrait_id_table[20]; /* 0x525F0  bottom-half portrait ids */
extern const uint8 data_fd2_chapter_ending_credit_roll_scripted_outcome_table[20];   /* 0x52604  scripted_cinematic mode per duel */

extern const uint8 data_fd2_battle_damage_number_format_buffer[5];      /* 0x52045  "    \0" template */
extern const uint8 data_fd2_battle_miss_indicator_sprite_ids[4];        /* 0x5204A  adjacent to format buffer; 4 sprite ids for the MISS indicator */
extern uint8  data_fd2_battle_floating_damage_sprite_id_queue[200];     /* 0x53C6C */
extern uint8  data_fd2_battle_floating_damage_x_offset_queue[200];      /* 0x53D34 */
extern uint8  data_fd2_battle_floating_damage_target_char_idx_queue[200]; /* 0x53DFC */
extern uint32 data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;   /* 0x540FF */
extern uint32 data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr;      /* 0x54103 */
extern uint32 data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;    /* 0x54107 */
/* Three parallax BG sub-layer heap pointers @ 0x5410B/0F/13, indexed as a
 * uint32[3] by the BG zoom/scroll cinematic readers (PUSH dword [idx*4 +
 * 0x5410B]). Defined as a real array so C guarantees ascending adjacency:
 * separate tentative scalars do NOT -- Watcom lays BSS/COMDEF objects in
 * REVERSE definition order, which inverts [1]/[2] and feeds garbage pointers
 * to the RLE blitter (the special-attack cinematic crash). */
extern uint32 data_fd2_battle_special_cinematic_bg_layers[3];           /* 0x5410B[3] */
/* Per-subframe defender-sprite shake offsets for the combat-hit cinematic;
 * indexed by a decaying shake counter (5..0). (.object2 const int[6]) */
extern const int32 data_fd2_battle_combat_hit_shake_x_offset_table[6];  /* 0x5255F */
extern const int32 data_fd2_battle_combat_hit_shake_y_offset_table[6];  /* 0x52577 */

extern int32  data_fd2_battle_combat_speech_bubble_pos_pairs[4];        /* 0x53A30  attacker/counter bubble (x,y) pairs; [2]=-1 means no counter */

extern uint32 data_fd2_battle_compose_left_edge_clip_offset;            /* 0x53AED */
extern uint32 data_fd2_battle_compose_parallax_scroll_y_rows;          /* 0x53AF1 */
extern uint32 data_fd2_battle_compose_walk_step_sub_pixel_offset;     /* 0x53AF5 */
extern int    data_fd2_battle_walk_anim_x_scroll_offset;                /* 0x53B07 -- signed: reader does signed /2 (SAR) and left-scroll stores negatives */
extern int    data_fd2_battle_walk_anim_y_scroll_rows;                  /* 0x53B0B -- signed: reader does SAR EDX,0x1f + IDIV signed divide-by-3 */

/* chapter intro dialog corner offsets: table_a is signed (used with IDIV in the wing slide-in/out animation:
 * base + corner_offs[i]/divisor); table_b is sign-agnostic (additive). */
extern const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[4]; /* 0x526DA */
extern const int32 data_fd2_ui_chapter_intro_dialog_corner_offset_table_b[4]; /* 0x526EA */

extern uint32 data_fd2_audio_figani_sfx_bank_buf_ptr;                  /* 0x54117 */
extern uint8  data_fd2_audio_walk_step_sfx_cadence_counter;             /* 0x540FE */
extern uint32 data_fd2_audio_figani_sfx_bank_defender_buf_ptr;          /* 0x5411B */

extern const uint8  data_fd2_audio_footstep_sfx_per_job_cadence_class_table[29]; /* 0x52618  29B */
extern const uint8 data_fd2_animation_status_overlay_flicker_color_template[30]; /* 0x51F15 */
extern const uint8 data_fd2_animation_spell_palette_flash_table[108];   /* 0x51AAD  36*3 RGB planes R/G/B */
extern const uint8 data_fd2_animation_spell_sprite_offset_table[33];    /* 0x51F33 */
extern const uint8 data_fd2_animation_spell_frame_count_table[33];      /* 0x51F54 */
extern const uint8 data_fd2_animation_spell_sfx_id_table[33];        /* 0x51F75 */
extern const uint8 data_fd2_animation_spell_overlay_blink_mask_table[30]; /* 0x52006 */
extern const uint8 data_fd2_animation_spell_projectile_y_offset_table[25]; /* 0x5202C */
extern uint8  data_fd2_battle_summon_minor_anim_state5_frame_counter;    /* 0x540FA */
extern uint8  data_fd2_battle_summon_minor_anim_alternating_blit_toggle; /* 0x540FB */
extern uint8  data_fd2_graphics_figani_pose_anim_subframe_idx;           /* 0x540FC */
extern uint8  data_fd2_graphics_figani_pose_anim_pose_idx;               /* 0x540FD */
extern uint32 data_fd2_audio_summon_spell_sfx_bank_buf_ptr;             /* 0x5411F */
extern int32  data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[15]; /* 0x53F42 */
extern const uint8  data_fd2_battle_summon_spell_8slot_visibility_table[7];            /* 0x523E1 */
extern const uint32 data_fd2_battle_summon_spell_8slot_y_offset_table[7];              /* 0x523E8 */
extern const int32  data_fd2_battle_summon_spell_8slot_row_multiplier_table[7];        /* 0x52404 */
extern int32  data_fd2_battle_summon_main_anim_12slot_frame_counter_array[12];    /* 0x53F81 */
extern int32  data_fd2_battle_summon_main_anim_12slot_color_idx_array[12];       /* 0x53FB1 */
extern uint8  data_fd2_battle_summon_main_anim_color_rotation_counter;           /* 0x53FE1 */
extern uint8  data_fd2_battle_summon_main_anim_terminate_flag;                   /* 0x53FE2 */
extern uint8  data_fd2_battle_summon_main_anim_odd_even_frame_toggle;            /* 0x53FE3 */
extern const int32 data_fd2_battle_summon_main_anim_12slot_y_offset_table[12];        /* 0x52460 */
extern const uint8 data_fd2_battle_summon_main_anim_12color_v_offset_table[12];       /* 0x52490 */
extern const uint8 data_fd2_battle_summon_main_anim_12color_sprite_offset_table[12];  /* 0x5249C */
extern uint8  data_fd2_battle_summon_spell_anim_phase_byte;                      /* 0x53F7E */
extern uint8  data_fd2_battle_summon_spell_anim_aux_state_byte_unread;           /* 0x53F7F */
extern uint8  data_fd2_battle_summon_spell_sprite_anim_tick_counter;             /* 0x53F80 */
extern int32  data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[6]; /* 0x53FE4 */
extern int32  data_fd2_battle_summon_anim_variant_a_6slot_color_idx_array[6];    /* 0x53FFC */
extern uint8  data_fd2_battle_summon_anim_variant_a_6slot_jitter_byte_array[6];  /* 0x54014 */
extern uint8  data_fd2_battle_summon_anim_variant_a_color_rotation_counter;      /* 0x5401A */
extern uint8  data_fd2_battle_summon_anim_variant_a_terminate_flag;              /* 0x5401B */
extern const int32 data_fd2_battle_summon_anim_variant_a_10color_y_offset_table[10];  /* 0x524A8 */
extern int32  data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[6]; /* 0x5401C */
extern int32  data_fd2_battle_summon_anim_variant_b_6slot_color_idx_array[6];    /* 0x54034 */
extern uint8  data_fd2_battle_summon_anim_variant_b_6slot_jitter_byte_array[6];  /* 0x5404C */
extern uint8  data_fd2_battle_summon_anim_variant_b_color_rotation_counter;      /* 0x54052 */
extern uint8  data_fd2_battle_summon_anim_variant_b_terminate_flag;              /* 0x54053 */
extern const int32 data_fd2_battle_summon_anim_variant_b_10color_y_offset_table[10];  /* 0x524D0 */
extern int32  data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[4]; /* 0x54097 */
extern int32  data_fd2_battle_summon_anim_variant_d_4slot_color_idx_array[4];    /* 0x540A7 */
extern uint8  data_fd2_battle_summon_anim_variant_d_color_rotation_counter;      /* 0x540B7 */
extern uint8  data_fd2_battle_summon_anim_variant_d_terminate_flag;              /* 0x540B8 */
extern uint8  data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle;       /* 0x540B9 */
extern const int32 data_fd2_animation_summon_variant_d_3slot_color_row_offsets[10]; /* 0x52511 */
extern const uint8 data_fd2_animation_summon_variant_e_16slot_sprite_base_table[16]; /* 0x52539 */
extern int32  data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[16]; /* 0x540BA */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[5];      /* 0x54054 */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[5];      /* 0x54068 */
extern int32  data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[5]; /* 0x5407C */
extern uint8  data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[5]; /* 0x54090 */
extern uint8  data_fd2_battle_summon_anim_variant_c_angle_accumulator;           /* 0x54095 */
extern uint8  data_fd2_battle_summon_anim_variant_c_swap_done_latch;             /* 0x54096 */
extern const int32 data_fd2_animation_summon_variant_c_radial_5slot_offsets[5];  /* 0x524F8 */
extern const uint8 data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets[5]; /* 0x5250C */
extern const double data_fd2_animation_summon_radial_y_amplitude_scale;              /* 0x5022B (1.2 y-amplitude) */
extern const double data_fd2_animation_summon_radial_y_offset_30;                  /* 0x50233 (30.0) */

/* 10-entry summon-spell tick dispatch table. Each entry takes
 * (sprite_handle, sprite_atlas, dst, stride, phase_code) and returns an int
 * frame count (e.g. fd2_tick_summon_spell_minor_animation_state @ 0x275D6,
 * entry #9). Dispatched by spell_type_idx for per-element palette flash /
 * tick advance in the spell-cast cinematic. */
extern int (*data_fd2_battle_spell_cast_cinematic_phase_handler_table[10])(
    uint32, uint32, uint32, uint32, uint32); /* 0x523B9 */
extern uint16 data_fd2_animation_ani_decoder_target_width;              /* 0x52760 */
extern uint32 data_fd2_animation_ani_decoder_dst_buf;                   /* 0x52762 */
extern uint32 data_fd2_animation_ani_decoder_src_buf;                   /* 0x52766 */
extern void (*data_fd2_animation_ani_decoder_frame_dispatch_table[10])(void);  /* 0x5276A */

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
void fd2_ani_decoder_set_target_buffer(uint16 width, uint32 dst_buf, uint32 src_buf);
void fd2_ani_decoder_decode_frame_bytes(uint16 count, uint32 src);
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
int fd2_title_attract_and_main_menu(void);
void fd2_play_final_chapter_30_ending(void);

/* ---- src/anim/anispell.c ---- */
void fd2_animate_bg_zoom_transition_in(uint32 char_unit_id, uint32 char_figani, uint32 clear_buf, uint32 workspace, uint32 terrain_bg);
void fd2_animate_bg_zoom_transition_out(uint32 char_unit_id, uint32 char_figani, uint32 name_banner_sprite, uint32 clear_buf, uint32 workspace, uint32 terrain_bg);
void fd2_play_class_promotion_cinematic(uint32 promoting_char_idx, uint32 target_class_id);
void fd2_cycle_sprite_anim_with_bg_frames(uint32 sprite_atlas, uint32 workspace, uint32 iter_count);
void fd2_play_ani_file_animation_sequence(uint32 anim_idx, uint32 per_frame_delay,
                                          uint32 skip_on_key_flag);
void fd2_play_spell_cast_sequence(uint32 ci, uint32 si, uint32 nt, uint32 tb);

/* ---- src/anim/anisummn.c ---- */
void fd2_tick_sprite_animation_step(uint8 *p_frame_idx, uint8 *p_tick, int dst_buf, int dst_stride, uint32 sheet_ptr);
int fd2_tick_summon_spell_minor_animation_state(uint32 sh, uint32 sa, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_anim_variant_d_3slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_anim_variant_e_16slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_anim_variant_a_6slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_anim_variant_b_6slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_spell_animation_state(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_spell_main_animation_state(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_spell_setup_pre_animation_8slot(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);
int fd2_tick_summon_anim_variant_c_5slot_radial(uint32 ci, uint32 sh, uint32 oy, uint32 rs, uint32 sc);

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

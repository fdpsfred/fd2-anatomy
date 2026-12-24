/*
 * btltab2.c -- battle summon-spell read-only data tables (.object2)
 *
 * Per-summon SFX-bank data for the summon-spell cinematic, indexed by
 * summon_idx = spell_id - 0x20. Other adjacent per-summon battle-animation
 * tables are emitted into this file as those symbols are individually processed.
 */

#include "fd2.h"

/* 0x52440-0x5245F (32 bytes) is the initial value of
 * fd2_render_summon_aura_sprite_ring's local array row_mul. */

/* The 72 bytes at 0x52460-0x524A7 are the initial values of local arrays,
 * not globals: x_offset, rows_up and first_sprite of
 * fd2_tick_summon_spell_main_animation_state, copied into its frame at
 * 0x267B2-0x267D7. */

/* The 40 bytes at 0x524A8-0x524CF are the initial values of a local array,
 * not a global: x_offset of fd2_tick_summon_anim_variant_a_6slot, copied
 * into its frame with REP MOVSD (0x269E6-0x269F2). */

/* data_fd2_battle_summon_anim_variant_b_x_offset_table @ 0x524D0
 *
 * Horizontal offsets in pixels at which fd2_tick_summon_anim_variant_b_6slot (cast
 * animation of SPELL_THUNDERBOLT) draws its slots, added to the destination address.
 * Index: the slot's entry in
 * data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array (0x26DD1-0x26DDF).
 * The function works on a copy in its frame, in which a caster on TEAM_ENEMY gets 0x8F
 * added to every entry (0x26C10-0x26C54). */
const int32 data_fd2_battle_summon_anim_variant_b_x_offset_table[SUMMON_VARIANT_B_X_OFFSET_COUNT] =
    { 30, 50, 70, 40, 80, 100, 70, 30, 60, 90 };

/* 0x52549-0x5254E (6 bytes) is the initial value of
 * fd2_execute_special_attack_skill's local array shake_x. */

/* 0x5255F-0x5258E (48 bytes) is the initial value of fd2_execute_combat_hit_cinematic's local arrays shake_x and shake_y. */

/* data_fd2_battle_combat_speech_bubble_pos_pairs @ 0x53A30
 *
 * Screen positions in pixels of the two combat panels of an AI unit's physical attack
 * without the cinematic, which is played when data_fd2_ui_game_speed_flag is not 0
 * (0x154F5-0x154FE). [0] is the defender's, [1] the attacker's. [1].x is
 * COMBAT_BUBBLE_POS_NONE when the defender cannot counter-attack; the attacker then has
 * no panel.
 *
 * fd2_animate_combat_speech_bubbles sets both entries at the start of each such attack
 * (0x1EB13-0x1EB4C) and returns the address of the array, which
 * fd2_execute_ai_physical_attack passes on to the functions that draw into the panels
 * (0x15558, 0x15585, 0x155A1, 0x155FA, 0x15603). */
combat_bubble_pos data_fd2_battle_combat_speech_bubble_pos_pairs[2];

/* data_fd2_battle_floating_damage_sprite_id_queue @ 0x53C6C
 *
 * First of three parallel arrays that queue the sprites floating over the units: damage
 * digits and the "MISS" mark. This one holds the sprite number in the sheet
 * data_fd2_ui_anim_sprite_sheet_ptr, or FLOATING_DAMAGE_SPRITE_NONE for a slot that is
 * not drawn. The others are data_fd2_battle_floating_damage_x_offset_queue and
 * data_fd2_battle_floating_damage_target_char_idx_queue.
 *
 * data_fd2_battle_spell_aoe_count_and_fx_queue_idx is the number of slots in use; the
 * spell and item effect functions set it to 0. fd2_show_damage_number and
 * fd2_show_miss_indicator append FLOATING_DAMAGE_SPRITES_PER_ENTRY slots per call
 * without a check against the capacity (0x1E1D0, 0x1E286), and
 * fd2_animate_spell_projectile_paths draws the slots without emptying the queue. */
uint8 data_fd2_battle_floating_damage_sprite_id_queue[FLOATING_DAMAGE_QUEUE_CAPACITY];

/* data_fd2_battle_floating_damage_x_offset_queue @ 0x53D34
 *
 * Pixels from the left edge of the target's tile to the sprite of the same slot of
 * data_fd2_battle_floating_damage_sprite_id_queue: 2, 7, 12, 17 for the four slots of a
 * number (0x1E183-0x1E193), 2, 8, 12, 17 for "MISS" (0x1E26D-0x1E284). */
uint8 data_fd2_battle_floating_damage_x_offset_queue[FLOATING_DAMAGE_QUEUE_CAPACITY];

/* data_fd2_battle_floating_damage_target_char_idx_queue @ 0x53DFC
 *
 * runtime_char index of the unit over which the sprite of the same slot of
 * data_fd2_battle_floating_damage_sprite_id_queue floats; its map position is read
 * when the sprite is drawn (0x1E01D-0x1E039). */
uint8 data_fd2_battle_floating_damage_target_char_idx_queue[FLOATING_DAMAGE_QUEUE_CAPACITY];

/* data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array @ 0x53FE4
 *
 * Frame counter of each slot of fd2_tick_summon_anim_variant_a_6slot, the cast
 * animation of SPELL_SHOCK. Signed: CAST_PHASE_OPEN_BEGIN sets slot i to -2 * i, so
 * that the slots start two frames apart (0x26A3B-0x26A47). Every FRONT phase draws the
 * slot while the counter is 0..SUMMON_VARIANT_A_FRAME_COUNT - 1 and then adds 1. At
 * SUMMON_VARIANT_A_FRAME_COUNT + 1 the slot starts again from 0, unless
 * data_fd2_battle_summon_anim_variant_a_terminate_flag is set; then the counter runs
 * on and the slot stays empty (0x26B7A-0x26BBE). */
int32 data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[SUMMON_VARIANT_A_SLOT_COUNT];

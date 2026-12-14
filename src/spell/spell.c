/*
 * spell.c — Spell handler dispatch functions
 *
 * 24 handlers registered in spell dispatch table @ 0x51D01.
 * All are thin wrappers that delegate to worker functions with
 * hardcoded spell_id / effect_id parameters.
 *
 * Pattern families:
 *   id 0-3,8:     fd2_execute_offensive_targeted_spell (blink overlay)
 *   id 4-7:       fd2_execute_offensive_full_screen_flash_spell
 *   id 0xA-0xC:   fd2_cast_earthquake_spell_with_screen_shake
 *   id 0xD-0x10:  fd2_execute_variant_b_heal_cast (HP recovery)
 *   id 0x11-0x13: stat boost wrappers (AP/DP/speed)
 *   id 0x14-0x15: fd2_apply_status_effect_with_anim
 *   id 0x16,0x1A-0x1B: fd2_cast_status_inflict_spell_wrapper
 *   id 0x17:      complex teleport spell
 */

#include "fd2.h"

/* === Targeted blink family (id 0-3, 8) === */

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_0_via_targeted_blink @ 0x21206
 *
 * Handler of SPELL_FIRE (火炎術) in data_fd2_battle_spell_handler_table:
 * passes the caster, the target count and the target array on to
 * fd2_execute_offensive_targeted_spell together with SPELL_FIRE.
 *
 *   caster_idx         runtime_char index of the caster.
 *   target_count       number of entries in the target array.
 *   target_idx_array   byte array of target runtime_char indices.
 *
 * The handlers of SPELL_BLAZE, SPELL_FLAME_DRAGON, SPELL_SKYFIRE and
 * SPELL_HOLY_BOLT push their own spell id and jump into this function's
 * call at 0x2121A (a tail the compiler merged; each of them is written out
 * in full here).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_0_via_targeted_blink(
    uint32 caster_idx, int32 target_count, uint8 *target_idx_array)
{
    fd2_execute_offensive_targeted_spell(
        caster_idx, SPELL_FIRE, target_count, (uint32)target_idx_array);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_1_via_targeted_blink @ 0x2134B
 *
 * Handler of SPELL_BLAZE (烈炎術) in data_fd2_battle_spell_handler_table:
 * passes the caster, the target count and the target array on to
 * fd2_execute_offensive_targeted_spell together with SPELL_BLAZE.
 * Parameters as fd2_spell_handler_id_0_via_targeted_blink, whose call at
 * 0x2121A it jumps into (0x2135F).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_1_via_targeted_blink(
    uint32 caster_idx, int32 target_count, uint8 *target_idx_array)
{
    fd2_execute_offensive_targeted_spell(
        caster_idx, SPELL_BLAZE, target_count, (uint32)target_idx_array);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_2_via_targeted_blink @ 0x21364
 *
 * Handler of SPELL_FLAME_DRAGON (炎龍術) in
 * data_fd2_battle_spell_handler_table: passes the caster, the target count
 * and the target array on to fd2_execute_offensive_targeted_spell together
 * with SPELL_FLAME_DRAGON. Parameters as
 * fd2_spell_handler_id_0_via_targeted_blink, whose call at 0x2121A it
 * jumps into (0x21378).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_2_via_targeted_blink(
    uint32 caster_idx, int32 target_count, uint8 *target_idx_array)
{
    fd2_execute_offensive_targeted_spell(
        caster_idx, SPELL_FLAME_DRAGON, target_count, (uint32)target_idx_array);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_3_via_targeted_blink @ 0x2137D
 *
 * Handler of SPELL_SKYFIRE (天火術) in data_fd2_battle_spell_handler_table:
 * passes the caster, the target count and the target array on to
 * fd2_execute_offensive_targeted_spell together with SPELL_SKYFIRE.
 * Parameters as fd2_spell_handler_id_0_via_targeted_blink, whose call at
 * 0x2121A it jumps into (0x21391).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_3_via_targeted_blink(
    uint32 caster_idx, int32 target_count, uint8 *target_idx_array)
{
    fd2_execute_offensive_targeted_spell(
        caster_idx, SPELL_SKYFIRE, target_count, (uint32)target_idx_array);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_8_via_targeted_blink @ 0x21494
 *
 * Handler of SPELL_HOLY_BOLT (聖光彈) in
 * data_fd2_battle_spell_handler_table: passes the caster, the target count
 * and the target array on to fd2_execute_offensive_targeted_spell together
 * with SPELL_HOLY_BOLT. Parameters as
 * fd2_spell_handler_id_0_via_targeted_blink, whose call at 0x2121A it
 * jumps into (0x214A8).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_8_via_targeted_blink(
    uint32 caster_idx, int32 target_count, uint8 *target_idx_array)
{
    fd2_execute_offensive_targeted_spell(
        caster_idx, SPELL_HOLY_BOLT, target_count, (uint32)target_idx_array);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_4_via_full_screen_flash @ 0x21396
 *
 * Handler of SPELL_SHOCK (電擊術) in data_fd2_battle_spell_handler_table:
 * passes its spell id to fd2_execute_offensive_full_screen_flash_spell,
 * which plays the impact and flash animations, deducts the MP and applies
 * the magic damage to every target.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * The handlers of SPELL_THUNDERBOLT, SPELL_THUNDERCLAP and
 * SPELL_DIVINE_THUNDER differ only in the spell id. The compiler merged
 * their common tail: they push the target array, the target count and
 * their spell id, then jump to 0x213AA in this function, which pushes the
 * caster, makes the call and returns (each of them is written out in full
 * here).
 *
 * No direct caller: reached only through entry 4 of
 * data_fd2_battle_spell_handler_table, which is called at 0x1541F
 * (fd2_execute_ai_offensive_spell) and 0x1D479
 * (fd2_spell_selection_menu_main).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_4_via_full_screen_flash(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_execute_offensive_full_screen_flash_spell(
        caster, SPELL_SHOCK, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_5_via_full_screen_flash @ 0x21449
 *
 * Handler of SPELL_THUNDERBOLT (落雷術) in
 * data_fd2_battle_spell_handler_table: passes its spell id to
 * fd2_execute_offensive_full_screen_flash_spell. Parameters and callers as
 * fd2_spell_handler_id_4_via_full_screen_flash (entry 5 of the table),
 * whose tail at 0x213AA (push of the caster, the call, return) it
 * jumps to (0x2145D).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_5_via_full_screen_flash(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_execute_offensive_full_screen_flash_spell(
        caster, SPELL_THUNDERBOLT, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_6_via_full_screen_flash @ 0x21462
 *
 * Handler of SPELL_THUNDERCLAP (轟雷術) in
 * data_fd2_battle_spell_handler_table: passes its spell id to
 * fd2_execute_offensive_full_screen_flash_spell. Parameters and callers as
 * fd2_spell_handler_id_4_via_full_screen_flash (entry 6 of the table),
 * whose tail at 0x213AA (push of the caster, the call, return) it
 * jumps to (0x21476).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_6_via_full_screen_flash(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_execute_offensive_full_screen_flash_spell(
        caster, SPELL_THUNDERCLAP, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_spell_handler_id_7_via_full_screen_flash @ 0x2147B
 *
 * Handler of SPELL_DIVINE_THUNDER (神雷術) in
 * data_fd2_battle_spell_handler_table: passes its spell id to
 * fd2_execute_offensive_full_screen_flash_spell. Parameters and callers as
 * fd2_spell_handler_id_4_via_full_screen_flash (entry 7 of the table),
 * whose tail at 0x213AA (push of the caster, the call, return) it
 * jumps to (0x2148F).
 * ---------------------------------------------------------------- */
void fd2_spell_handler_id_7_via_full_screen_flash(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_execute_offensive_full_screen_flash_spell(
        caster, SPELL_DIVINE_THUNDER, target_count, (uint32)target_indices);
}

/* === Earthquake family (id 0xA-0xC) === */

/* ----------------------------------------------------------------
 * fd2_cast_spell_0a_basic @ 0x21527
 *
 * Handler of spell 0xA (SPELL_STONE_BREAK, 碎岩術): hands everything to
 * the worker shared with 0xB and 0xC, with no pre-cast effect.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Calls fd2_cast_earthquake_spell_with_screen_shake(caster,
 * SPELL_STONE_BREAK, target_count, target_indices), which deducts the MP,
 * shakes the battle view and applies the spell to the targets.
 *
 * In the original the handlers of 0xB and 0xC push their own spell id
 * and the same three arguments, then jump into this call (0x2153B); the
 * rebuild gives each handler its own call.
 *
 * No direct caller: reached only through entry 0xA of
 * data_fd2_battle_spell_handler_table, which is called at 0x1541F
 * (fd2_execute_ai_offensive_spell) and 0x1D479
 * (fd2_spell_selection_menu_main).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0a_basic(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_cast_earthquake_spell_with_screen_shake(
        caster, SPELL_STONE_BREAK, target_count, target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_0b_with_prefx @ 0x2185F
 *
 * Handler of spell 0xB (SPELL_EARTHQUAKE, 地震術): a pre-cast effect,
 * then the worker shared with 0xA and 0xC.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Steps: play sample 2 of the status effect SFX bank once, play the
 * widening light around the caster (radius 0xF, growing by 0xA per frame),
 * then call fd2_cast_earthquake_spell_with_screen_shake(caster,
 * SPELL_EARTHQUAKE, target_count, target_indices).
 *
 * In the original that last call is the one of fd2_cast_spell_0a_basic:
 * this handler pushes its arguments and jumps to 0x2153B (JMP at 0x21895).
 *
 * No direct caller: reached only through entry 0xB of
 * data_fd2_battle_spell_handler_table (see fd2_cast_spell_0a_basic).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0b_with_prefx(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 2, 1);
    fd2_play_rising_pre_cast_effect(caster, 0xf, 0xa);
    fd2_cast_earthquake_spell_with_screen_shake(
        caster, SPELL_EARTHQUAKE, target_count, target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_0c_with_prefx @ 0x21A9E
 *
 * Handler of spell 0xC (SPELL_FISSURE, 裂地術): the same as
 * fd2_cast_spell_0b_with_prefx with a larger light (radius 0x1E, growing
 * by 0x10 per frame) and spell id SPELL_FISSURE.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * In the original the last call is the one of fd2_cast_spell_0a_basic:
 * this handler pushes its arguments and jumps to 0x2153B (JMP at 0x21AD4).
 *
 * No direct caller: reached only through entry 0xC of
 * data_fd2_battle_spell_handler_table (see fd2_cast_spell_0a_basic).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0c_with_prefx(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 2, 1);
    fd2_play_rising_pre_cast_effect(caster, 0x1e, 0x10);
    fd2_cast_earthquake_spell_with_screen_shake(
        caster, SPELL_FISSURE, target_count, target_indices);
}

/* === Variant-B HP recovery family (id 0xD-0x10) === */

/* ----------------------------------------------------------------
 * fd2_cast_spell_0d_variant_b @ 0x21AD9
 *
 * Handler of spell 0xD (SPELL_HEAL, 治療術): a pre-cast effect, then the
 * HP recovery worker shared with 0xE, 0xF and 0x10.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Steps: play sample 0xB of the status effect SFX bank once, play the
 * light closing in on the cursor tile (radius 1, growing by 2 per frame),
 * then call fd2_execute_variant_b_heal_cast(caster, SPELL_HEAL,
 * target_count, target_indices), which deducts the MP and heals the
 * targets.
 *
 * In the original the handlers of 0xE, 0xF and 0x10 push their own spell
 * id and the same three arguments, then jump into this call (0x21B0B);
 * the rebuild gives each handler its own call.
 *
 * No direct caller: reached only through entry 0xD of
 * data_fd2_battle_spell_handler_table, which is called at 0x1541F
 * (fd2_execute_ai_offensive_spell) and 0x1D479
 * (fd2_spell_selection_menu_main).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0d_variant_b(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0xb, 1);
    fd2_play_variant_b_slide_pre_effect(1, 2);
    fd2_execute_variant_b_heal_cast(
        caster, SPELL_HEAL, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_0e_variant_b @ 0x21B99
 *
 * Handler of spell 0xE (SPELL_RECOVER, 回復術): as
 * fd2_cast_spell_0d_variant_b with the pre-cast light at radius 2,
 * growing by 4 per frame, and SPELL_RECOVER.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * In the original the last call is the one of fd2_cast_spell_0d_variant_b:
 * this handler pushes its arguments and jumps to 0x21B0B (JMP at 0x21BCB).
 *
 * No direct caller: reached only through entry 0xE of
 * data_fd2_battle_spell_handler_table (see fd2_cast_spell_0d_variant_b).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0e_variant_b(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0xb, 1);
    fd2_play_variant_b_slide_pre_effect(2, 4);
    fd2_execute_variant_b_heal_cast(
        caster, SPELL_RECOVER, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_0f_variant_b @ 0x2211C
 *
 * Handler of spell 0xF (SPELL_REGENERATE, 再生術): as
 * fd2_cast_spell_0d_variant_b with the pre-cast light at radius 8,
 * growing by 4 per frame, and SPELL_REGENERATE.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * In the original the last call is the one of fd2_cast_spell_0d_variant_b:
 * this handler pushes its arguments and jumps to 0x21B0B (JMP at 0x2214E).
 *
 * No direct caller: reached only through entry 0xF of
 * data_fd2_battle_spell_handler_table (see fd2_cast_spell_0d_variant_b).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_0f_variant_b(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0xb, 1);
    fd2_play_variant_b_slide_pre_effect(8, 4);
    fd2_execute_variant_b_heal_cast(
        caster, SPELL_REGENERATE, target_count, (uint32)target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_10_variant_b @ 0x22153
 *
 * Handler of spell 0x10 (SPELL_DIVINE_GRACE, 神恩術): as
 * fd2_cast_spell_0d_variant_b with the pre-cast light at radius 6,
 * growing by 6 per frame, and SPELL_DIVINE_GRACE.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * In the original the last call is the one of fd2_cast_spell_0d_variant_b:
 * this handler pushes its arguments and jumps to 0x21B0B (JMP at 0x22185).
 *
 * No direct caller: reached only through data_fd2_battle_spell_handler_table
 * (see fd2_cast_spell_0d_variant_b), which holds this handler in two
 * entries: 0x10 and 0x18 (SPELL_DRAGON_BREAKER, 破龍擊). Dispatching spell
 * 0x18 through the table therefore casts SPELL_DIVINE_GRACE.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_10_variant_b(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0xb, 1);
    fd2_play_variant_b_slide_pre_effect(6, 6);
    fd2_execute_variant_b_heal_cast(
        caster, SPELL_DIVINE_GRACE, target_count, (uint32)target_indices);
}

/* === Stat boost wrappers (id 0x11-0x13) === */

/* ----------------------------------------------------------------
 * fd2_cast_spell_11_ap_boost @ 0x226EA
 *
 * Handler of spell 0x11 (SPELL_MAGIC_BLADE, 魔刃術): deducts the MP from the
 * caster and runs the AP boost on the targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Steps: empty the floating damage number queue (the boost appends one entry
 * per target), deduct the MP from the caster (no check that the caster has
 * enough), then hand all three arguments unchanged to
 * fd2_cast_ap_boost_spell, which does everything else.
 *
 * The spell id given to fd2_deduct_caster_mp is SPELL_MAGIC_ARMOR (0x12), not
 * this handler's own 0x11 (PUSH 0x12 at 0x226FE). The MP deducted is the same
 * either way: entries 0x11 and 0x12 of data_fd2_battle_spell_effect_table
 * both have mp_cost 5.
 *
 * No direct caller: reached only through entry 0x11 of
 * data_fd2_battle_spell_handler_table, which is called at 0x1541F
 * (fd2_execute_ai_offensive_spell) and 0x1D479
 * (fd2_spell_selection_menu_main).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_11_ap_boost(
    int caster, int target_count, uint8 *target_indices)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    /* SPELL_MAGIC_ARMOR as in the original (0x226FE), see the header. */
    fd2_deduct_caster_mp(caster, SPELL_MAGIC_ARMOR);
    fd2_cast_ap_boost_spell(caster, target_count, target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_12_dp_boost @ 0x2282F
 *
 * Handler of spell 0x12 (SPELL_MAGIC_ARMOR, 魔鎧術): deducts the MP from the
 * caster and runs the DP boost on the targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Steps: empty the floating damage number queue (the boost appends one entry
 * per target), deduct the MP of this handler's own spell from the caster (no
 * check that the caster has enough), then hand all three arguments unchanged
 * to fd2_cast_dp_boost_spell, which does everything else. The same worker
 * also serves the item effect USE_EFFECT_DP_UP and the summon 破壞神.
 *
 * No direct caller: reached only through entry 0x12 of
 * data_fd2_battle_spell_handler_table (0x51D49), which is called at 0x1541F
 * (fd2_execute_ai_offensive_spell) and 0x1D479
 * (fd2_spell_selection_menu_main).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_12_dp_boost(
    int caster, int target_count, uint8 *target_indices)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster, SPELL_MAGIC_ARMOR);
    fd2_cast_dp_boost_spell(caster, target_count, target_indices);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_13_speed_boost @ 0x22960
 *
 * Handler of spell 0x13 (SPELL_HASTE, 風行術): deducts the MP from the
 * caster and runs the hit/evade boost on the targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Steps: empty the floating damage number queue (the boost appends one entry
 * per target), deduct the MP from the caster (no check that the caster has
 * enough), then hand all three arguments unchanged to
 * fd2_cast_speed_boost_spell, which does everything else.
 *
 * Unlike the 0x11 and 0x12 handlers, which both pass SPELL_MAGIC_ARMOR, this
 * one passes its own spell id to fd2_deduct_caster_mp (PUSH 0x13 at 0x22974).
 *
 * No direct caller: reached only through entry 0x13 of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_13_speed_boost(
    uint32 caster, uint32 target_count, uint8 *target_indices)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster, SPELL_HASTE);
    /* fd2_cast_speed_boost_spell takes the array address as a uint32; the
     * original pushes the same dword unchanged (0x22982). */
    fd2_cast_speed_boost_spell(caster, target_count, (uint32)target_indices);
}

/* === Status cure family (id 0x14-0x15) === */

/* ----------------------------------------------------------------
 * fd2_cast_spell_14_dispatch @ 0x22A85
 *
 * Handler of spell 0x14 (SPELL_CURE_POISON, 解毒術): cures poison on the
 * targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Hands everything to fd2_apply_status_effect_with_anim, together with its
 * own spell id and the offset of the poison status byte inside runtime_char
 * (status_turns[STATUS_POISON], 0x25).
 *
 * The original's tail from 0x22A9B (push the caster, call, drop the five
 * arguments, return) is shared with fd2_cast_spell_15_dispatch, which jumps
 * into it.
 *
 * No direct caller: reached only through entry 0x14 of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_14_dispatch(
    uint32 caster, uint32 target_count, uint8 *target_indices)
{
    /* fd2_apply_status_effect_with_anim takes the array address as a uint32;
     * the original pushes the same dword unchanged (0x22A91). */
    fd2_apply_status_effect_with_anim(caster, SPELL_CURE_POISON, target_count,
        (uint32)target_indices,
        (offsetof(runtime_char, status_turns) + STATUS_POISON));
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_15_dispatch @ 0x22BC6
 *
 * Handler of spell 0x15 (SPELL_CURE_PARALYSIS, 袪麻術): cures paralysis on
 * the targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Same as fd2_cast_spell_14_dispatch with its own spell id and the offset of
 * the paralysis status byte (status_turns[STATUS_PARALYSIS], 0x26). The
 * original pushes the offset, the array, the count and the spell id, then
 * jumps (0x22BDC) into the shared tail of fd2_cast_spell_14_dispatch
 * (0x22A9B), which pushes the caster and makes the call.
 *
 * No direct caller: reached only through entry 0x15 of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_15_dispatch(
    uint32 caster, uint32 target_count, uint8 *target_indices)
{
    /* The array address is passed on as a uint32, unchanged (0x22BD2). */
    fd2_apply_status_effect_with_anim(caster, SPELL_CURE_PARALYSIS,
        target_count, (uint32)target_indices,
        (offsetof(runtime_char, status_turns) + STATUS_PARALYSIS));
}

/* === Status-inflicting spells (id 0x16, 0x1A, 0x1B) === */

/* ----------------------------------------------------------------
 * fd2_cast_spell_16_dispatch @ 0x22BE1
 *
 * Handler of spell 0x16 (SPELL_SILENCE, 封咒術): tries to seal the
 * targets' spells.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Hands the three arguments unchanged to
 * fd2_cast_status_inflict_spell_wrapper, together with its own spell id
 * and the offset of the silence turn counter inside runtime_char
 * (status_turns[STATUS_SILENCE], 0x27); the wrapper deducts the MP and
 * does everything else.
 *
 * In the original the last push and the call (0x22BF7-0x22C03) are a
 * tail shared with fd2_cast_spell_1a_dispatch and
 * fd2_cast_spell_1b_dispatch, which jump into it after pushing their own
 * values.
 *
 * No direct caller: reached only through entry 0x16 of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_16_dispatch(
    int caster, int target_count, uint8 *target_indices)
{
    /* The wrapper takes the array address as a uint32; the original pushes
     * the same dword unchanged (0x22BED). */
    fd2_cast_status_inflict_spell_wrapper(caster, SPELL_SILENCE,
        target_count, (uint32)target_indices,
        (offsetof(runtime_char, status_turns) + STATUS_SILENCE));
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_1a_dispatch @ 0x22CBF
 *
 * Handler of spell 0x1A (SPELL_POISON_STRIKE, 毒擊術): tries to poison
 * the targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Same as fd2_cast_spell_16_dispatch, with its own spell id and the
 * offset of the poison turn counter (status_turns[STATUS_POISON], 0x25).
 * In the original it pushes those and the two arguments, then jumps to
 * the shared tail of fd2_cast_spell_16_dispatch at 0x22BF7 (0x22CD5),
 * which pushes the caster and makes the call.
 *
 * No direct caller: reached only through entry 0x1A of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_1a_dispatch(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_cast_status_inflict_spell_wrapper(caster, SPELL_POISON_STRIKE,
        target_count, (uint32)target_indices,
        (offsetof(runtime_char, status_turns) + STATUS_POISON));
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_1b_dispatch @ 0x22E41
 *
 * Handler of spell 0x1B (SPELL_PARALYZE, 麻庳術): tries to paralyze the
 * targets.
 *
 *   caster          runtime_char index of the caster.
 *   target_count    number of targets.
 *   target_indices  byte array of the targets' runtime_char indices.
 *
 * Same as fd2_cast_spell_16_dispatch, with its own spell id and the
 * offset of the paralysis turn counter (status_turns[STATUS_PARALYSIS],
 * 0x26). In the original it pushes those and the two arguments, then
 * jumps to the shared tail of fd2_cast_spell_16_dispatch at 0x22BF7
 * (0x22E57), which pushes the caster and makes the call.
 *
 * No direct caller: reached only through entry 0x1B of
 * data_fd2_battle_spell_handler_table.
 * ---------------------------------------------------------------- */
void fd2_cast_spell_1b_dispatch(
    int caster, int target_count, uint8 *target_indices)
{
    fd2_cast_status_inflict_spell_wrapper(caster, SPELL_PARALYZE,
        target_count, (uint32)target_indices,
        (offsetof(runtime_char, status_turns) + STATUS_PARALYSIS));
}


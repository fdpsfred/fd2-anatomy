/*
 * spelleff.c — Spell/item effect appliers: use-effect dispatch, stat/status, targeted casts
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_apply_use_effect_dispatch @ 0x20C6F
 *
 * Applies the use effect of the item in inventory slot inv_slot of
 * unit caster_idx to the target_count units whose runtime_char
 * indices are the bytes at p_target_array. The item's item_effect
 * entry gives the effect code (use_effect, enum item_use_effect) and
 * its parameter (use_param, zero-extended), which is an amount or a
 * spell id depending on the code. A code outside 0x05-0x18 applies
 * nothing; the closing steps below still run.
 *
 * Each code is handed to one effect function, except
 * USE_EFFECT_RESTORE_MP and the magic damage codes
 * (USE_EFFECT_SPELL_DAMAGE, USE_EFFECT_BEAM_SPELL_DAMAGE), whose
 * per-target loop is here: a target with mp_max 0, or one that takes
 * no damage, gets the miss indicator, the others a floating number.
 * Both loops compare the index with target_count signed. The item is
 * removed by USE_EFFECT_HEAL_HP, the two cures, USE_EFFECT_RESTORE_MP
 * and the permanent stat raises (fd2_apply_item_stat_modifier_with_anim
 * removes it itself); the other codes keep it.
 *
 * USE_EFFECT_RAISE_MOVE_RANGE adds param to the 16-bit word at
 * move_range, which also overwrites exp; the exp byte of the first
 * target is saved before and written back after.
 *
 * Afterwards it clears data_fd2_battle_pending_xp_credit, frees the
 * status effect sounds, and plays the deaths and item drops the effect
 * caused, with caster_idx as the receiver of the drops.
 *
 * Callers: fd2_item_command_menu_dispatch (the player's item command)
 * and fd2_execute_ai_item_use (the AI's item action).
 * ---------------------------------------------------------------- */
void fd2_apply_use_effect_dispatch(uint32 caster_idx, uint32 inv_slot,
                                    uint32 target_count,
                                    uint32 p_target_array)
{
    const item_effect *entry;
    uint32 effect_param;
    uint8 effect_code;
    uint32 drops_buf[25];
    int pending_drops;
    runtime_char *first_target;
    uint32 saved_exp;
    int i;

    fd2_load_status_effect_sfx();
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    entry = fd2_get_item_effect_entry(
        fd2_get_inventory_slot_item_id(caster_idx, (int)inv_slot));
    effect_param = (uint16)entry->use_param;
    effect_code = entry->use_effect;

    if (effect_code == USE_EFFECT_HEAL_HP
            || effect_code == USE_EFFECT_HEAL_HP_KEEP_ITEM) {
        fd2_cast_group_hp_heal_spell(caster_idx, (int32)target_count,
                                     p_target_array, (int)effect_param);
        if (effect_code == USE_EFFECT_HEAL_HP) {
            fd2_remove_inventory_slot_at(caster_idx, inv_slot);
        }
    } else if (effect_code == USE_EFFECT_CURE_POISON) {
        fd2_cast_status_cure_spell(caster_idx, SPELL_CURE_POISON,
            target_count, p_target_array,
            offsetof(runtime_char, status_turns) + STATUS_POISON);
        if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
            fd2_animate_spell_projectile_paths();
        }
        fd2_remove_inventory_slot_at(caster_idx, inv_slot);
    } else if (effect_code == USE_EFFECT_CURE_PARALYSIS) {
        fd2_cast_status_cure_spell(caster_idx, SPELL_CURE_PARALYSIS,
            target_count, p_target_array,
            offsetof(runtime_char, status_turns) + STATUS_PARALYSIS);
        if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
            fd2_animate_spell_projectile_paths();
        }
        fd2_remove_inventory_slot_at(caster_idx, inv_slot);
    } else if (effect_code == USE_EFFECT_RAISE_AP) {
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, base_ap), inv_slot,
            target_count, p_target_array, SPELL_MAGIC_BLADE);
    } else if (effect_code == USE_EFFECT_RAISE_DP) {
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, base_dp), inv_slot,
            target_count, p_target_array, SPELL_MAGIC_ARMOR);
    } else if (effect_code == USE_EFFECT_RAISE_DX) {
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, base_dx), inv_slot,
            target_count, p_target_array, SPELL_HASTE);
    } else if (effect_code == USE_EFFECT_RESTORE_MP) {
        fd2_animate_spell_impact_per_target(caster_idx, SPELL_HEAL,
            target_count, p_target_array);
        fd2_animate_status_effect_overlay_flicker(caster_idx, SPELL_HEAL,
            target_count, p_target_array);
        /* The target byte is read again after each call (0x20DFF) and
         * the miss branch is written first (JNZ at 0x20E35), as in the
         * original; the (uint32) index keeps the byte in EAX (0x20E1B). */
        for (i = 0; i < (int)target_count; i++) {
            if (data_fd2_battle_runtime_char_array_ptr[
                    (uint32)((uint8 *)p_target_array)[i]].mp_max == 0) {
                fd2_show_miss_indicator(((uint8 *)p_target_array)[i]);
            } else {
                int restored;
                restored = fd2_apply_mp_heal_and_award_xp(
                    ((uint8 *)p_target_array)[i], (int)effect_param);
                fd2_show_damage_number((uint32)restored,
                    UI_SPRITE_FLOAT_DIGITS_GREEN, ((uint8 *)p_target_array)[i]);
            }
        }
        fd2_composite_battle_frame(0);
        fd2_animate_spell_projectile_paths();
        fd2_remove_inventory_slot_at(caster_idx, inv_slot);
    } else if (effect_code == USE_EFFECT_DX_UP) {
        fd2_cast_speed_boost_spell(caster_idx, target_count, p_target_array);
    } else if (effect_code == USE_EFFECT_PARALYZE) {
        fd2_cast_status_inflict_spell(caster_idx, SPELL_PARALYZE,
            target_count, p_target_array,
            offsetof(runtime_char, status_turns) + STATUS_PARALYSIS);
    } else if (effect_code == USE_EFFECT_DP_UP) {
        fd2_cast_dp_boost_spell((int)caster_idx, (int)target_count,
                                (uint8 *)p_target_array);
    } else if (effect_code == USE_EFFECT_AP_UP) {
        fd2_cast_ap_boost_spell((int)caster_idx, (int)target_count,
                                (uint8 *)p_target_array);
    } else if (effect_code == USE_EFFECT_RAISE_HP_MAX) {
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, hp_max), inv_slot,
            target_count, p_target_array, SPELL_HEAL);
    } else if (effect_code == USE_EFFECT_RAISE_MP_MAX) {
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, mp_max), inv_slot,
            target_count, p_target_array, SPELL_HEAL);
    } else if (effect_code == USE_EFFECT_RAISE_MOVE_RANGE) {
        /* The raise is a 16-bit ADD at move_range that also rewrites
         * exp; keep the first target's exp byte (0x20F25, 0x20F57). */
        first_target =
            &data_fd2_battle_runtime_char_array_ptr[*(uint8 *)p_target_array];
        saved_exp = first_target->exp;
        fd2_apply_item_stat_modifier_with_anim(caster_idx, effect_param,
            offsetof(runtime_char, move_range), inv_slot,
            target_count, p_target_array, SPELL_HASTE);
        first_target->exp = (uint8)saved_exp;
    } else if (effect_code == USE_EFFECT_SPELL_DAMAGE
            || effect_code == USE_EFFECT_BEAM_SPELL_DAMAGE) {
        fd2_animate_spell_impact_per_target(caster_idx, effect_param,
            target_count, p_target_array);
        fd2_animate_spell_overlay_blink(caster_idx, effect_param,
            target_count, p_target_array);
        /* Same shape as the MP loop: the target byte is read again
         * after the call (0x20FA7, 0x20FD7), miss branch first (JNZ at
         * 0x20FD5). */
        for (i = 0; i < (int)target_count; i++) {
            int damage;
            damage = fd2_calc_magic_damage(((uint8 *)p_target_array)[i],
                                           effect_param);
            if (damage == 0) {
                fd2_show_miss_indicator(((uint8 *)p_target_array)[i]);
            } else {
                fd2_show_damage_number((uint32)damage,
                    UI_SPRITE_FLOAT_DIGITS_WHITE, ((uint8 *)p_target_array)[i]);
            }
        }
        fd2_composite_battle_frame(0);
        fd2_animate_spell_projectile_paths();
    } else if (effect_code == USE_EFFECT_FLASH_SPELL_DAMAGE) {
        fd2_apply_attack_spell_damage(caster_idx, (int32)target_count,
            p_target_array, effect_param);
    } else if (effect_code == USE_EFFECT_SILENCE) {
        /* SPELL_SILENCE has the value of USE_EFFECT_SILENCE, so the
         * compiler pushes the compared code still in EAX (0x21024). */
        fd2_cast_status_inflict_spell(caster_idx, SPELL_SILENCE,
            target_count, p_target_array,
            offsetof(runtime_char, status_turns) + STATUS_SILENCE);
    } else if (effect_code == USE_EFFECT_TELEPORT) {
        fd2_cast_spell_17_teleport(caster_idx, target_count, p_target_array);
    }

    data_fd2_battle_pending_xp_credit = 0;
    fd2_stop_and_free_status_effect_sfx();
    pending_drops = fd2_collect_pending_death_drops((uint32)drops_buf);
    fd2_play_death_animation_and_mark_dead();
    fd2_process_battle_drop_entries(caster_idx, (uint32)pending_drops,
                                    (uint32)drops_buf);
}

/* ----------------------------------------------------------------
 * fd2_apply_item_stat_modifier_with_anim @ 0x21082  (6 call sites)
 *
 * Permanent stat raise of an item USE effect. Called only by
 * fd2_apply_use_effect_dispatch for USE_EFFECT_RAISE_AP / _DP / _DX /
 * _HP_MAX / _MP_MAX / _MOVE_RANGE, with field_offset the offsetof of
 * base_ap, base_dp, base_dx, hp_max, mp_max or move_range and
 * stat_delta the item's use_param.
 *
 * The item has no animation of its own: spell_id names the spell whose
 * show it borrows (SPELL_MAGIC_BLADE, SPELL_MAGIC_ARMOR, SPELL_HASTE or
 * SPELL_HEAL). It plays that spell's per-target impact and the
 * silhouette flicker over all target_count targets, then adds the low
 * 16 bits of stat_delta to the 16-bit word at field_offset of the
 * first target only, with no cap. For move_range (one byte) the word
 * also covers exp; the caller saves and restores exp around the call.
 * The whole stat_delta is shown above the first target in the white
 * floating digits, the frame is composited and the floating numbers
 * played, and the item is removed from slot inv_slot of caster_idx.
 *
 * fd2_recalculate_combat_stats re-derives the totals of caster_idx, not
 * of the target whose field was raised (0x210FC); when the two differ,
 * the target's hit, evade and AP/DP totals stay as they were until
 * something else recomputes them.
 * ---------------------------------------------------------------- */
void fd2_apply_item_stat_modifier_with_anim(
    uint32 caster_idx, uint32 stat_delta, uint32 field_offset,
    uint32 inv_slot, uint32 target_count,
    uint32 p_target_array, uint32 spell_id)
{
    uint8 target_id;
    uint32 target_rc;

    fd2_animate_spell_impact_per_target(
        caster_idx, spell_id, target_count, p_target_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_idx, spell_id, target_count, p_target_array);

    target_id = *(uint8 *)p_target_array;
    target_rc = (uint32)&data_fd2_battle_runtime_char_array_ptr[
                    (uint32)target_id];
    /* Spelled out instead of +=, which compiles to a longer sequence
     * than the original's address setup and ADD word ptr [EAX],DX
     * (0x210BB-0x210D8). */
    *(int16 *)(target_rc + field_offset) =
        *(int16 *)(target_rc + field_offset) + (int16)stat_delta;

    fd2_show_damage_number(stat_delta, UI_SPRITE_FLOAT_DIGITS_WHITE,
                           (uint32)target_id);
    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
    fd2_recalculate_combat_stats(caster_idx);
    fd2_remove_inventory_slot_at(caster_idx, inv_slot);
}

/* ----------------------------------------------------------------
 * fd2_apply_attack_spell_damage @ 0x2111A  (2 callers)
 *
 * Magic damage of spell spell_id on a group of targets, with the two-frame
 * flash animation and without any MP cost.
 *
 *   caster_idx         runtime_char index of the caster; only passed on to
 *                      the two animations.
 *   target_count       number of entries in the target array; the loop
 *                      compares it signed (0x2116C JGE).
 *   target_idx_array   address of the byte array of target runtime_char
 *                      indices.
 *   spell_id           spell whose animations and damage are used.
 *
 * Plays the impact animation and the flash animation of the spell, then
 * for every target lets fd2_calc_magic_damage roll the damage and subtract
 * it from HP: a return of 0 shows the miss indicator, any other value is
 * shown as a number in the white digits. Ends by composing the battle frame
 * and running the queued spell projectile paths. The function itself reads
 * or writes no game state; it does not clear
 * data_fd2_battle_spell_aoe_count_and_fx_queue_idx and does not deduct MP.
 *
 * The tail (compose the frame, run the projectile paths, restore the
 * registers and return) is the one at 0x21190 that the other spell workers
 * of this group jump into.
 *
 * Callers: fd2_apply_use_effect_dispatch (0x2100B, item use effect
 * USE_EFFECT_FLASH_SPELL_DAMAGE, spell_id = the item's use parameter) and
 * fd2_execute_summon_spell_cast (0x28594, spell_id = SPELL_SERAPH: the
 * damage of the 熾天使 summon).
 * ---------------------------------------------------------------- */
void fd2_apply_attack_spell_damage(uint32 caster_idx, int32 target_count,
                                   uint32 target_idx_array,
                                   uint32 /* enum spell_id */ spell_id)
{
    int32 i;
    int damage;

    fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_spell_full_screen_flash(caster_idx, spell_id, target_count, target_idx_array);

    /* Every use reads the target index from the array again (0x21172,
     * 0x21158, 0x21182). The miss branch is written first: the hit block is
     * the one placed before the loop increment (0x21180 JNZ 0x21158). */
    for (i = 0; i < target_count; i++) {
        damage = fd2_calc_magic_damage(((const uint8 *)target_idx_array)[i], spell_id);
        if (damage == 0) {
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        } else {
            fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE,
                                   ((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_execute_offensive_full_screen_flash_spell @ 0x213B7  (1 caller)
 *
 * Casting of an attack spell that shows the two-frame flash animation
 * (電擊術, 落雷術, 轟雷術, 神雷術).
 *
 *   caster_idx         runtime_char index of the caster.
 *   spell_id           the spell cast.
 *   target_count       number of entries in the target array; the loop
 *                      compares it signed (0x2141E JGE).
 *   target_idx_array   address of the byte array of target runtime_char
 *                      indices.
 *
 * Clears data_fd2_battle_spell_aoe_count_and_fx_queue_idx (the queue of
 * effects fd2_animate_spell_projectile_paths plays at the end), plays the
 * impact and flash animations of the spell, deducts the spell's MP from
 * the caster, then for every target lets fd2_calc_magic_damage roll the
 * damage and subtract it from HP: a return of 0 shows the miss indicator,
 * any other value is shown as a number in the white digits. Ends by
 * composing the battle frame and running the queued projectile paths.
 *
 * The same steps as fd2_execute_offensive_targeted_spell except the second
 * animation (fd2_animate_spell_full_screen_flash instead of
 * fd2_animate_spell_overlay_blink). The tail is the shared one at 0x21190
 * (0x2141E JGE).
 *
 * Caller: fd2_spell_handler_id_4_via_full_screen_flash (0x213AE), the
 * handler of SPELL_SHOCK, whose code the handlers of SPELL_THUNDERBOLT,
 * SPELL_THUNDERCLAP and SPELL_DIVINE_THUNDER jump into after pushing their
 * own spell id.
 * ---------------------------------------------------------------- */
void fd2_execute_offensive_full_screen_flash_spell(
    uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
    int32 target_count, uint32 target_idx_array)
{
    int32 i;
    int damage;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;

    fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_spell_full_screen_flash(caster_idx, spell_id, target_count, target_idx_array);
    fd2_deduct_caster_mp(caster_idx, spell_id);

    /* Every use reads the target index from the array again (0x2142B,
     * 0x2140C, 0x2143B). The miss branch is written first: the hit block is
     * the one placed before the loop increment (0x21439 JNZ 0x2140C). */
    for (i = 0; i < target_count; i++) {
        damage = fd2_calc_magic_damage(((const uint8 *)target_idx_array)[i], spell_id);
        if (damage == 0) {
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        } else {
            fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE,
                                   ((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_apply_status_effect_with_anim @ 0x22AA8
 *
 * Shared body of the two status-cure spells, SPELL_CURE_POISON
 * (fd2_cast_spell_14_dispatch) and SPELL_CURE_PARALYSIS
 * (fd2_cast_spell_15_dispatch).
 *
 *   caster_idx          runtime_char index of the caster.
 *   spell_id            the cure spell; picks the MP cost and the animations.
 *   target_count        number of targets.
 *   target_idx_array    address of the byte array of target runtime_char
 *                       indices.
 *   status_byte_offset  offset inside runtime_char of the status byte to cure
 *                       (offsetof(runtime_char, status_turns) + STATUS_POISON
 *                       or + STATUS_PARALYSIS).
 *
 * Empties the effect queue, deducts the spell's MP from the caster (no check
 * that the caster has enough), and lets fd2_cast_status_cure_spell animate
 * and cure the targets, which queues a number or a miss indicator per
 * target. When the queue is not empty it is played by
 * fd2_animate_spell_projectile_paths (a tail jump in the original, 0x22AEF).
 * All parameters are only forwarded.
 * ---------------------------------------------------------------- */
void fd2_apply_status_effect_with_anim(uint32 caster_idx,
    uint32 /* enum spell_id */ spell_id, uint32 target_count,
    uint32 target_idx_array, uint32 status_byte_offset)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster_idx, spell_id);
    fd2_cast_status_cure_spell(caster_idx, spell_id,
        target_count, target_idx_array, status_byte_offset);
    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
        fd2_animate_spell_projectile_paths();
    }
}

/* ----------------------------------------------------------------
 * fd2_cast_status_cure_spell @ 0x22AF6  (2 callers)
 *
 * Shared worker of the status-cure spells and items: plays the impact and
 * status-overlay animations on every target, then cures one status per
 * target and queues the results.
 *
 *   caster_idx          runtime_char index of the caster; only forwarded to
 *                       the two animation functions.
 *   spell_id            spell whose animations are played (SPELL_CURE_POISON
 *                       or SPELL_CURE_PARALYSIS).
 *   target_count        number of targets; the loop compares it signed.
 *   target_idx_array    address of the byte array of target runtime_char
 *                       indices.
 *   status_byte_offset  offset inside runtime_char of the status byte to cure:
 *                       offsetof(runtime_char, status_turns) + STATUS_POISON
 *                       or + STATUS_PARALYSIS. The callers pick the field,
 *                       so it stays a base + offset access.
 *
 * For each target the EXP level (level, plus ADVANCED_JOB_LEVEL_BONUS for an
 * advanced job) is computed first, before the status byte is tested, even
 * though only a cure uses it. A target whose status byte is 0 gets the miss
 * indicator. Otherwise the target is healed by
 * fd2_apply_hp_heal_and_award_xp(target, STATUS_CURE_HEAL_BASE): its formula
 * turns the base of 10 into 9 HP, and HP stays capped at hp_max. The healed
 * amount it returns is queued in green digits, the status byte is cleared and
 * EXP level * 4 is added to data_fd2_battle_pending_xp_credit.
 * Ends with fd2_composite_battle_frame(0).
 *
 * Callers: fd2_apply_status_effect_with_anim (spells SPELL_CURE_POISON and
 * SPELL_CURE_PARALYSIS, after the MP cost) and fd2_apply_use_effect_dispatch
 * (items with USE_EFFECT_CURE_POISON and USE_EFFECT_CURE_PARALYSIS).
 * ---------------------------------------------------------------- */
void fd2_cast_status_cure_spell(uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
                                uint32 target_count, uint32 target_idx_array,
                                uint32 status_byte_offset)
{
    int i;
    runtime_char *target;
    uint32 exp_level;
    uint8 *status_byte;
    int heal;

    fd2_animate_spell_impact_per_target(
        caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_idx, spell_id, target_count, target_idx_array);

    /* The target index is not kept in a local: each use reads the array
     * element again (0x22B4F, 0x22B8E, 0x22B9A, 0x22B38). */
    for (i = 0; i < (int)target_count; i++) {
        target = &data_fd2_battle_runtime_char_array_ptr[
                     ((const uint8 *)target_idx_array)[i]];
        exp_level = target->level;
        if (target->job_id > JOB_BASIC_LAST && target->job_id < JOB_ADVANCED_END) {
            exp_level += ADVANCED_JOB_LEVEL_BONUS;
        }
        status_byte = (uint8 *)target + status_byte_offset;
        /* Cure written first: the original jumps away to the miss branch,
         * which it places before the loop increment (0x22B8A JZ 0x22B38). */
        if (*status_byte != 0) {
            heal = fd2_apply_hp_heal_and_award_xp(
                ((const uint8 *)target_idx_array)[i], STATUS_CURE_HEAL_BASE);
            fd2_show_damage_number(heal, UI_SPRITE_FLOAT_DIGITS_GREEN,
                                   ((const uint8 *)target_idx_array)[i]);
            *status_byte = 0;
            data_fd2_battle_pending_xp_credit += exp_level * 4;
        } else {
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_cast_spell_17_teleport @ 0x2218A
 *
 * Handler of spell 0x17 (SPELL_TELEPORT): moves one character to the tile in
 * data_fd2_battle_teleport_dest_world_x / _y with a warp animation at each
 * end.
 *
 *   caster         runtime_char index of the caster; only passed on to
 *                  fd2_deduct_caster_mp.
 *   target_count   never read (no instruction accesses entry ESP+8).
 *   p_target_byte  address of the byte array of target runtime_char indices;
 *                  only element 0 is used, and it is read again from the
 *                  array at each use (0x22199, 0x221B3, 0x221F9, 0x2223B).
 *
 * Steps: pan the cursor to the target, deduct the spell's MP from the caster
 * (no check that the caster has enough), credit pending EXP, play the
 * leaving warp on the target's current tile while its position becomes
 * BATTLE_POS_OFF_MAP, pan the cursor to the destination tile with the cursor
 * overlay off (so the pan does not wait a tick per tile), play the arriving
 * warp there, which writes the destination into the target's position, and
 * turn the cursor overlay back on.
 *
 * The EXP credit is 10 x the level of the target (not of the caster), the
 * level counting ADVANCED_JOB_LEVEL_BONUS higher for an advanced job.
 *
 * The destination tile is not checked here: not against the map, and not for
 * another character standing on it.
 *
 * Callers: fd2_apply_use_effect_dispatch (0x2103E, USE_EFFECT_TELEPORT) and,
 * through entry 0x17 of data_fd2_battle_spell_handler_table,
 * fd2_execute_ai_offensive_spell (0x1541F) and fd2_spell_selection_menu_main
 * (0x1D479).
 * ---------------------------------------------------------------- */
void fd2_cast_spell_17_teleport(uint32 caster, uint32 target_count,
                               uint32 p_target_byte)
{
    runtime_char *target;
    uint32 exp_level;

    /* The target index is not kept in a local: every use reads element 0
     * of the array again (0x22199, 0x221B3, 0x221F9, 0x2223B). */
    fd2_pan_cursor_to_char((uint32)*(uint8 *)p_target_byte);
    fd2_deduct_caster_mp(caster, SPELL_TELEPORT);

    target = &data_fd2_battle_runtime_char_array_ptr[*(uint8 *)p_target_byte];
    exp_level = (uint32)target->level;
    if (target->job_id > JOB_BASIC_LAST && target->job_id < JOB_ADVANCED_END) {
        exp_level = exp_level + ADVANCED_JOB_LEVEL_BONUS;
    }
    data_fd2_battle_pending_xp_credit =
        data_fd2_battle_pending_xp_credit + exp_level * 10;

    /* Leaving warp: animated on the tile the target stands on. */
    fd2_animate_warp_teleport_char(
        (uint32)*(uint8 *)p_target_byte, BATTLE_POS_OFF_MAP, BATTLE_POS_OFF_MAP,
        (uint32)target->pos_x, (uint32)target->pos_y);

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;

    fd2_pan_cursor_to_tile_animated(
        (int)data_fd2_battle_teleport_dest_world_x,
        (int)data_fd2_battle_teleport_dest_world_y);

    /* Arriving warp: animated on the destination tile, which also becomes
     * the target's position. */
    fd2_animate_warp_teleport_char(
        (uint32)*(uint8 *)p_target_byte,
        data_fd2_battle_teleport_dest_world_x,
        data_fd2_battle_teleport_dest_world_y,
        data_fd2_battle_teleport_dest_world_x,
        data_fd2_battle_teleport_dest_world_y);

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
}

/* ----------------------------------------------------------------
 * fd2_cast_group_hp_heal_spell @ 0x211A4  (2 callers)
 *
 * HP recovery of base_heal on a group of targets, shown with the animations
 * of 治療術 (SPELL_HEAL) and without any MP cost.
 *
 *   caster_idx         runtime_char index of the caster; only passed on to
 *                      the two animations.
 *   target_count       number of entries in the target array; the loop
 *                      compares it signed (0x21202 JL).
 *   target_idx_array   address of the byte array of target runtime_char
 *                      indices.
 *   base_heal          base amount passed to fd2_apply_hp_heal_and_award_xp
 *                      for every target.
 *
 * Plays the impact animation and the status overlay flicker of SPELL_HEAL
 * (the spell id selects the animation; this function has no spell of its
 * own), then for every target lets fd2_apply_hp_heal_and_award_xp heal it
 * and credit the EXP, and shows the amount it returns (the heal before the
 * hp_max cap) as a number in the green digits. Ends by composing the
 * battle frame and running the queued spell projectile paths. It does not
 * clear data_fd2_battle_spell_aoe_count_and_fx_queue_idx.
 *
 * The tail is the shared one at 0x21190 (0x21204 JMP).
 *
 * Callers: fd2_apply_use_effect_dispatch (0x20CE0, item use effects
 * USE_EFFECT_HEAL_HP and USE_EFFECT_HEAL_HP_KEEP_ITEM, base_heal = the
 * item's use parameter) and fd2_execute_summon_spell_cast (0x285ED,
 * base_heal = SUMMON_SYLPH_HEAL_BASE: the recovery of the 風妖精 summon).
 * ---------------------------------------------------------------- */
void fd2_cast_group_hp_heal_spell(uint32 caster_idx, int32 target_count,
                                  uint32 target_idx_array, int base_heal)
{
    int32 i;
    int healed;

    fd2_animate_spell_impact_per_target(caster_idx, SPELL_HEAL, target_count, target_idx_array);
    fd2_animate_status_effect_overlay_flicker(caster_idx, SPELL_HEAL, target_count,
                                              target_idx_array);

    /* Both uses read the target index from the array (0x211E2, 0x211EF). */
    for (i = 0; i < target_count; i++) {
        healed = fd2_apply_hp_heal_and_award_xp(((const uint8 *)target_idx_array)[i], base_heal);
        fd2_show_damage_number(healed, UI_SPRITE_FLOAT_DIGITS_GREEN,
                               ((const uint8 *)target_idx_array)[i]);
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_execute_offensive_targeted_spell @ 0x21227  (1 caller)
 *
 * Casting of an attack spell whose targets blink in the spell's tint
 * (火炎術, 烈炎術, 炎龍術, 天火術, 聖光彈).
 *
 *   caster_idx         runtime_char index of the caster.
 *   spell_id           the spell cast.
 *   target_count       number of entries in the target array; the loop
 *                      compares it signed (0x2128E JGE).
 *   target_idx_array   address of the byte array of target runtime_char
 *                      indices.
 *
 * Clears data_fd2_battle_spell_aoe_count_and_fx_queue_idx (the queue of
 * effects fd2_animate_spell_projectile_paths plays at the end), plays the
 * impact and blink animations of the spell, deducts the spell's MP from
 * the caster, then for every target lets fd2_calc_magic_damage roll the
 * damage and subtract it from HP: a return of 0 shows the miss indicator,
 * any other value is shown as a number in the white digits. Ends by
 * composing the battle frame and running the queued projectile paths.
 *
 * The tail is the shared one at 0x21190 (0x2128E JGE).
 * fd2_execute_offensive_targeted_spell_variant_b is a second copy of this
 * function, and fd2_execute_offensive_full_screen_flash_spell differs only
 * in the second animation.
 *
 * Caller: fd2_spell_handler_id_0_via_targeted_blink (0x2121E), the handler
 * of SPELL_FIRE, whose code the handlers of SPELL_BLAZE,
 * SPELL_FLAME_DRAGON, SPELL_SKYFIRE and SPELL_HOLY_BOLT jump into after
 * pushing their own spell id.
 * ---------------------------------------------------------------- */
void fd2_execute_offensive_targeted_spell(uint32 caster_idx,
                                          uint32 /* enum spell_id */ spell_id,
                                          int32 target_count, uint32 target_idx_array)
{
    int32 i;
    int damage;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;

    fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_spell_overlay_blink(caster_idx, spell_id, target_count, target_idx_array);
    fd2_deduct_caster_mp(caster_idx, spell_id);

    /* Every use reads the target index from the array again (0x2129B,
     * 0x2127C, 0x212AB). The miss branch is written first: the hit block is
     * the one placed before the loop increment (0x212A9 JNZ 0x2127C). */
    for (i = 0; i < target_count; i++) {
        damage = fd2_calc_magic_damage(((const uint8 *)target_idx_array)[i], spell_id);
        if (damage == 0) {
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        } else {
            fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE,
                                   ((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_execute_offensive_single_target_spell_id_9 @ 0x214AD  (no callers)
 *
 * The handler of 咒殺術 (SPELL_DEATH_CURSE): entry 9 of
 * data_fd2_battle_spell_handler_table, which is its only reference.
 *
 *   caster_idx         runtime_char index of the caster.
 *   target_count       number of entries in the target array; only passed
 *                      on to the impact animation.
 *   target_idx_array   byte array of target runtime_char indices.
 *
 * Clears data_fd2_battle_spell_aoe_count_and_fx_queue_idx, plays the impact
 * animation of SPELL_DEATH_CURSE on every selected target and deducts its
 * MP, then lets fd2_calc_magic_damage roll the damage on the first target
 * only: a return of 0 shows the miss indicator, any other value is shown as
 * a number in the white digits. Ends by composing the battle frame and
 * running the queued spell projectile paths.
 *
 * The spell's area radius is 0, so the target array holds one unit. Unlike
 * fd2_execute_offensive_targeted_spell it has no second (blink) animation
 * and no target loop, and it returns with its own RET (0x21526) instead of
 * the shared tail at 0x21190.
 * ---------------------------------------------------------------- */
void fd2_execute_offensive_single_target_spell_id_9(uint32 caster_idx, uint32 target_count,
                                                    uint8 *target_idx_array)
{
    int damage;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;

    fd2_animate_spell_impact_per_target(caster_idx, SPELL_DEATH_CURSE, target_count,
                                        (uint32)target_idx_array);
    fd2_deduct_caster_mp(caster_idx, SPELL_DEATH_CURSE);

    /* Every use reads the target index from the array again (0x214E9,
     * 0x214F9, 0x21507). */
    damage = fd2_calc_magic_damage(target_idx_array[0], SPELL_DEATH_CURSE);
    if (damage == 0) {
        fd2_show_miss_indicator(target_idx_array[0]);
    } else {
        fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE, target_idx_array[0]);
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_execute_offensive_targeted_spell_variant_b @ 0x212B9  (no callers)
 *
 * A second copy of fd2_execute_offensive_targeted_spell: the instructions
 * are the same one for one, only 0x92 bytes further on. Nothing calls it
 * and its address is in no table (no reference to 0x212B9 in the program),
 * so it never runs. The source writes the function out again in full
 * (original_compiler.md: two functions with the same content, each written
 * once); the "variant_b" in its name means the second copy, not a
 * different behaviour.
 *
 * Parameters and steps as in fd2_execute_offensive_targeted_spell; the
 * tail is the shared one at 0x21190 (0x21320 JGE).
 * ---------------------------------------------------------------- */
void fd2_execute_offensive_targeted_spell_variant_b(
    uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
    int32 target_count, uint32 target_idx_array)
{
    int32 i;
    int damage;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;

    fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_spell_overlay_blink(caster_idx, spell_id, target_count, target_idx_array);
    fd2_deduct_caster_mp(caster_idx, spell_id);

    /* Every use reads the target index from the array again (0x2132D,
     * 0x2130E, 0x2133D). The miss branch is written first: the hit block is
     * the one placed before the loop increment (0x2133B JNZ 0x2130E). */
    for (i = 0; i < target_count; i++) {
        damage = fd2_calc_magic_damage(((const uint8 *)target_idx_array)[i], spell_id);
        if (damage == 0) {
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        } else {
            fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE,
                                   ((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_cast_ap_boost_spell @ 0x22721
 *
 * Effect of 魔刃術 (SPELL_MAGIC_BLADE, attack up) on a group of targets.
 * fd2_cast_spell_11_ap_boost calls it for the spell, the item effect
 * USE_EFFECT_AP_UP of fd2_apply_use_effect_dispatch and the summon 破壞神
 * (SPELL_DESTROYER) of fd2_execute_summon_spell_cast use it as well.
 *
 *   caster_unit_id   runtime_char index of the caster; only passed on to
 *                    the two animation functions, which do not read it
 *   num_targets      number of entries in target_id_array; the loop bound
 *                    is signed, so 0 or a negative count treats no target
 *   target_id_array  runtime_char index of each target, one byte each
 *
 * Plays the impact and the status overlay animations of SPELL_MAGIC_BLADE,
 * then for each target:
 *   - the level used for experience is the target's level, plus
 *     ADVANCED_JOB_LEVEL_BONUS when its job_id is an advanced job (above
 *     JOB_BASIC_LAST and below JOB_ADVANCED_END);
 *   - when status_turns[STATUS_AP_UP] is 0 the boost takes effect: one
 *     draw of fd2_advance_rng_state sets the timer to draw % 4 + 2 (2 to 5
 *     turns), the bonus is (int)(1.0 + ap * SPELL_AP_BOOST_FACTOR),
 *     truncated toward zero, it is queued as a green floating number and
 *     added to ap as a 16-bit sum (it wraps, there is no cap), and twice
 *     the level is added to data_fd2_battle_pending_xp_credit;
 *   - otherwise the boost does not stack: the MISS mark is queued, and
 *     neither the timer nor the experience changes.
 * Finally the battle frame is composited (the palette cycle advances) and
 * fd2_animate_spell_projectile_paths plays the queued numbers and marks.
 *
 * The target index is read from the array at each use instead of being
 * kept in a local: the original keeps the address of the entry in EDI
 * (0x227B2-0x227B6) and reads the byte again for each call (0x22762,
 * 0x227F1), and the level in the frame (0x22797); a local for the index
 * moves the level into a register.
 *
 * The original's loop exit (0x22773) leads into a tail that
 * fd2_cast_dp_boost_spell shares (0x2281B), which ends with a JMP to the
 * stack release at 0x1317D shared with other functions; the two functions
 * here each have their own end.
 * ---------------------------------------------------------------- */
void fd2_cast_ap_boost_spell(int caster_unit_id, int num_targets,
                             uint8 *target_id_array)
{
    int iter;
    runtime_char *target_rc;
    uint32 level_mod;

    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_MAGIC_BLADE,
        (uint32)num_targets, (uint32)target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_unit_id, SPELL_MAGIC_BLADE,
        (uint32)num_targets, (uint32)target_id_array);

    for (iter = 0; iter < num_targets; iter++) {
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        target_id_array[iter]];
        level_mod = target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST &&
            target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target_rc->status_turns[STATUS_AP_UP] == 0) {
            int bonus;
            target_rc->status_turns[STATUS_AP_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            bonus = (int)(1.0 + (double)target_rc->ap *
                          SPELL_AP_BOOST_FACTOR);
            fd2_show_damage_number((uint32)bonus,
                                   UI_SPRITE_FLOAT_DIGITS_GREEN,
                                   target_id_array[iter]);
            target_rc->ap = (uint16)(target_rc->ap + (int16)bonus);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 2;
        } else {
            fd2_show_miss_indicator(target_id_array[iter]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_cast_dp_boost_spell @ 0x22866
 *
 * Effect of 魔鎧術 (SPELL_MAGIC_ARMOR, defense up) on a group of targets.
 * fd2_cast_spell_12_dp_boost calls it for the spell, the item effect
 * USE_EFFECT_DP_UP of fd2_apply_use_effect_dispatch and the summon 破壞神
 * (SPELL_DESTROYER) of fd2_execute_summon_spell_cast use it as well.
 *
 *   caster_unit_id   runtime_char index of the caster; only passed on to
 *                    the two animation functions, which do not read it
 *   num_targets      number of entries in target_id_array; the loop bound
 *                    is signed, so 0 or a negative count treats no target
 *   target_id_array  runtime_char index of each target, one byte each
 *
 * The same steps as fd2_cast_ap_boost_spell with the animations of
 * SPELL_MAGIC_ARMOR, the timer status_turns[STATUS_DP_UP], the factor
 * SPELL_DP_BOOST_FACTOR and the stat dp:
 *   - the level used for experience is the target's level, plus
 *     ADVANCED_JOB_LEVEL_BONUS when its job_id is an advanced job (above
 *     JOB_BASIC_LAST and below JOB_ADVANCED_END);
 *   - when status_turns[STATUS_DP_UP] is 0 the boost takes effect: one
 *     draw of fd2_advance_rng_state sets the timer to draw % 4 + 2 (2 to 5
 *     turns), the bonus is (int)(1.0 + dp * SPELL_DP_BOOST_FACTOR),
 *     truncated toward zero, it is queued as a green floating number and
 *     added to dp as a 16-bit sum (it wraps, there is no cap), and twice
 *     the level is added to data_fd2_battle_pending_xp_credit;
 *   - otherwise the boost does not stack: the MISS mark is queued, and
 *     neither the timer nor the experience changes.
 * Finally the battle frame is composited (the palette cycle advances) and
 * fd2_animate_spell_projectile_paths plays the queued numbers and marks.
 *
 * The target index is read from the array at each use for the reason
 * given at fd2_cast_ap_boost_spell (0x228F7-0x228FB, 0x228A7, 0x22936).
 * The original has no end of its own: the loop exit (0x228B8) jumps into
 * the tail of fd2_cast_ap_boost_spell at 0x2281B.
 * ---------------------------------------------------------------- */
void fd2_cast_dp_boost_spell(int caster_unit_id, int num_targets,
                             uint8 *target_id_array)
{
    int iter;
    runtime_char *target_rc;
    uint32 level_mod;

    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_MAGIC_ARMOR,
        (uint32)num_targets, (uint32)target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_unit_id, SPELL_MAGIC_ARMOR,
        (uint32)num_targets, (uint32)target_id_array);

    for (iter = 0; iter < num_targets; iter++) {
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        target_id_array[iter]];
        level_mod = target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST &&
            target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target_rc->status_turns[STATUS_DP_UP] == 0) {
            int bonus;
            target_rc->status_turns[STATUS_DP_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            bonus = (int)(1.0 + (double)target_rc->dp *
                          SPELL_DP_BOOST_FACTOR);
            fd2_show_damage_number((uint32)bonus,
                                   UI_SPRITE_FLOAT_DIGITS_GREEN,
                                   target_id_array[iter]);
            target_rc->dp = (uint16)(target_rc->dp + (int16)bonus);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 2;
        } else {
            fd2_show_miss_indicator(target_id_array[iter]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_cast_speed_boost_spell @ 0x22997
 *
 * Effect of SPELL_HASTE (風行術), the item effect USE_EFFECT_DX_UP and the
 * SPELL_DESTROYER summon. Plays the impact and status-overlay animations
 * for SPELL_HASTE, then for each target that does not have the speed buff
 * yet (status_turns[STATUS_DX_UP] == 0):
 *   - sets status_turns[STATUS_DX_UP] to 2..5 turns (one RNG draw:
 *     signed rng % 4 + 2, 0x22A30-0x22A44);
 *   - adds STATUS_DX_UP_BONUS to hit and evade (16-bit wrap, no cap);
 *   - shows STATUS_DX_UP_BONUS in the green buff digits;
 *   - credits 2 * xp_level pending XP, where xp_level is the target's
 *     level plus ADVANCED_JOB_LEVEL_BONUS for an advanced job.
 * A target that already has the buff draws no RNG and shows the miss
 * indicator instead, so the buff never stacks.
 *
 * Unlike fd2_cast_ap_boost_spell / fd2_cast_dp_boost_spell the bonus is
 * a constant, not a fraction of the stat.
 *
 * caster_idx is never read here: it is only passed on to the two
 * animation functions, which ignore it.
 *
 * The original ends by jumping to the shared POP/RET tail at 0x22BBE
 * (inside fd2_composite_battle_frame_zero), and
 * fd2_cast_status_inflict_spell jumps into this body at 0x22A7B to reuse
 * the fd2_animate_spell_projectile_paths call; both are compiler tail
 * merging, written here as an ordinary end of function.
 *
 * Callers: fd2_apply_use_effect_dispatch (0x20E65),
 * fd2_cast_spell_13_speed_boost (0x2298E), fd2_execute_summon_spell_cast
 * (0x28643).
 * ---------------------------------------------------------------- */
void fd2_cast_speed_boost_spell(uint32 caster_idx, uint32 target_count,
                                uint32 target_idx_array)
{
    int i;
    uint8 target_idx;
    runtime_char *target;
    uint32 xp_level;

    fd2_animate_spell_impact_per_target(
        caster_idx, SPELL_HASTE, target_count, target_idx_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_idx, SPELL_HASTE, target_count, target_idx_array);

    for (i = 0; i < (int)target_count; i++) {
        target_idx = ((const uint8 *)target_idx_array)[i];
        target = &data_fd2_battle_runtime_char_array_ptr[(uint32)target_idx];
        xp_level = (uint32)target->level;
        if (target->job_id > (int)JOB_BASIC_LAST
            && target->job_id < (int)JOB_ADVANCED_END) {
            xp_level = xp_level + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target->status_turns[STATUS_DX_UP] == 0) {
            target->status_turns[STATUS_DX_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            target->hit = (uint16)(target->hit + STATUS_DX_UP_BONUS);
            target->evade = (uint16)(target->evade + STATUS_DX_UP_BONUS);
            fd2_show_damage_number(STATUS_DX_UP_BONUS,
                                   UI_SPRITE_FLOAT_DIGITS_GREEN,
                                   (uint32)target_idx);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + xp_level * 2;
        } else {
            fd2_show_miss_indicator((uint32)target_idx);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_execute_reactivate_spell_id_25 @ 0x22C04
 *
 * Effect of SPELL_REACTIVATE (行動術): lets a unit that has already acted
 * this turn act again. Empties the floating damage queue
 * (data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0), deducts the caster's
 * MP for SPELL_REACTIVATE, and plays the impact and status-overlay
 * animations for SPELL_REACTIVATE. Then for each target:
 *   - a target without CHARFLAG_ACTED in flags has nothing to re-enable
 *     and gets the miss indicator;
 *   - otherwise CHARFLAG_ACTED is cleared, so the unit may act again, and
 *     8 * xp_level pending XP is credited, where xp_level is the target's
 *     level plus ADVANCED_JOB_LEVEL_BONUS for an advanced job.
 * The spell draws no RNG. After compositing the battle frame,
 * fd2_animate_spell_projectile_paths draws the queued miss marks; it runs
 * only when the queue is not empty (fd2_show_miss_indicator queues nothing
 * for a unit outside the battle view).
 *
 * caster_idx is read only by fd2_deduct_caster_mp; the two animation
 * functions ignore it.
 *
 * No direct callers: reached only through entry SPELL_REACTIVATE of the
 * spell handler table in src/table/btltab.c (data xref at 0x51D65).
 * ---------------------------------------------------------------- */
void fd2_execute_reactivate_spell_id_25(int caster_idx, int target_count,
                                        uint8 *target_idx_array)
{
    int i;
    uint32 target_idx;
    runtime_char *target;
    uint32 xp_level;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp((uint32)caster_idx, SPELL_REACTIVATE);
    fd2_animate_spell_impact_per_target(
        (uint32)caster_idx, SPELL_REACTIVATE,
        (uint32)target_count, (uint32)target_idx_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_idx, SPELL_REACTIVATE,
        (uint32)target_count, (uint32)target_idx_array);

    /* target_idx is a uint32 so the byte is read with one MOVZX (0x22C63);
     * the (int) mask gives TEST byte (0x22C79), and the miss branch is the
     * else side because the original places it out of line (0x22C55). */
    for (i = 0; i < target_count; i++) {
        target_idx = target_idx_array[i];
        target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
        if (target->flags & (int)CHARFLAG_ACTED) {
            target->flags = (uint8)(target->flags & ~CHARFLAG_ACTED);
            xp_level = (uint32)target->level;
            if (target->job_id > (int)JOB_BASIC_LAST
                && target->job_id < (int)JOB_ADVANCED_END) {
                xp_level = xp_level + ADVANCED_JOB_LEVEL_BONUS;
            }
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + xp_level * 8;
        } else {
            fd2_show_miss_indicator(target_idx);
        }
    }

    fd2_composite_battle_frame(0);
    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
        fd2_animate_spell_projectile_paths();
    }
}


/* ----------------------------------------------------------------
 * fd2_cast_status_inflict_spell_wrapper @ 0x22CDA
 *
 * Shared body of the three status-inflicting spells cast by a unit:
 * SPELL_SILENCE (封咒術), SPELL_POISON_STRIKE (毒擊術) and SPELL_PARALYZE
 * (麻庳術).
 *
 *   caster_idx          runtime_char index of the caster.
 *   spell_id            the spell; picks the MP cost and the animations.
 *   target_count        number of targets.
 *   target_idx_array    address of the byte array of target runtime_char
 *                       indices.
 *   status_byte_offset  offset inside runtime_char of the turn counter of
 *                       the status to inflict
 *                       (offsetof(runtime_char, status_turns) + STATUS_SILENCE,
 *                       + STATUS_POISON or + STATUS_PARALYSIS).
 *
 * Empties the effect queue, deducts the spell's MP from the caster (no
 * check that the caster has enough), and lets
 * fd2_cast_status_inflict_spell animate and try to inflict the status on
 * the targets; that function also plays the queued results, so nothing
 * follows the call here. All parameters are only forwarded.
 *
 * Caller: fd2_cast_spell_16_dispatch, whose call is shared by
 * fd2_cast_spell_1a_dispatch and fd2_cast_spell_1b_dispatch in the
 * original (they jump into it at 0x22BF7).
 * ---------------------------------------------------------------- */
void fd2_cast_status_inflict_spell_wrapper(uint32 caster_idx,
    uint32 /* enum spell_id */ spell_id, uint32 target_count,
    uint32 target_idx_array, uint32 status_byte_offset)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster_idx, spell_id);
    fd2_cast_status_inflict_spell(caster_idx, spell_id,
        target_count, target_idx_array, status_byte_offset);
}


/* ----------------------------------------------------------------
 * fd2_cast_status_inflict_spell @ 0x22D1B
 *
 * Effect of the status-inflicting spells SPELL_POISON_STRIKE (毒擊術),
 * SPELL_SILENCE (封咒術) and SPELL_PARALYZE (麻庳術), the item effects
 * USE_EFFECT_SILENCE and USE_EFFECT_PARALYZE, and the SPELL_DARK_WRAITH
 * summon. Plays the impact and status-overlay animations for spell_id,
 * then for each target tries to inflict the status whose turn counter
 * sits status_offset bytes into the target's runtime_char. The status
 * lands only when all of these hold:
 *   - the target does not have it yet (the counter is 0);
 *   - the target's job is neither JOB_MECH nor JOB_UNKNOWN;
 *   - one RNG draw gives signed rng % 100 below
 *     STATUS_INFLICT_CHANCE_PERCENT (0x22DBA-0x22DCE).
 * When it lands, the target takes fd2_apply_damage_and_award_xp damage
 * with base STATUS_INFLICT_DAMAGE_BASE (shown in the white damage
 * digits), a second RNG draw sets the counter to 2..5 turns (signed
 * rng % 4 + 2, 0x22DED-0x22E01), and 8 * level pending XP is credited.
 * Otherwise the miss indicator is shown; a target that already has the
 * status or has an immune job draws no RNG.
 *
 * status_offset is a byte offset into runtime_char, not a status_slot
 * index: callers pass offsetof(runtime_char, status_turns) plus
 * STATUS_POISON, STATUS_PARALYSIS or STATUS_SILENCE (0x25, 0x26, 0x27).
 * The original adds it to the record address (0x22D9F-0x22DA3) and
 * keeps the result for both the test and the write, so the counter is
 * reached through status_turn = (uint8 *)target + status_offset.
 *
 * caster_idx is never read here and spell_id only picks the animations:
 * both are only passed on to the two animation functions.
 *
 * The original ends by jumping into fd2_cast_speed_boost_spell at
 * 0x22A7B (its fd2_animate_spell_projectile_paths call) when
 * data_fd2_battle_spell_aoe_count_and_fx_queue_idx is not 0, and
 * otherwise straight to the shared POP/RET tail at 0x22BBE (inside
 * fd2_composite_battle_frame_zero); both are compiler tail merging,
 * written here as an ordinary end of function.
 *
 * Callers: fd2_apply_use_effect_dispatch (0x20E87),
 * fd2_cast_status_inflict_spell_wrapper (0x22D12),
 * fd2_execute_summon_spell_cast (0x28664, 0x28686, 0x286A8).
 * ---------------------------------------------------------------- */
void fd2_cast_status_inflict_spell(uint32 caster_idx, uint32 spell_id,
                                   uint32 target_count,
                                   uint32 target_idx_array,
                                   uint32 status_offset)
{
    int i;
    runtime_char *target;
    uint8 job_id;
    uint8 *status_turn;
    int damage;

    fd2_animate_spell_impact_per_target(
        caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_idx, spell_id, target_count, target_idx_array);

    /* The target index is read from the array again for each call
     * (0x22DD2, 0x22DDE, 0x22D65, 0x22E1D) instead of being kept in a
     * local, and job_id is a uint8 local read before the status test
     * (0x22D9C, 0x22DAD): written that way to match the original. */
    for (i = 0; i < (int)target_count; i++) {
        target = &data_fd2_battle_runtime_char_array_ptr[
            ((const uint8 *)target_idx_array)[i]];
        job_id = target->job_id;
        status_turn = (uint8 *)target + status_offset;
        if (*status_turn == 0 && job_id != JOB_MECH && job_id != JOB_UNKNOWN) {
            if ((int)fd2_advance_rng_state() % 100
                < (int)STATUS_INFLICT_CHANCE_PERCENT) {
                damage = fd2_apply_damage_and_award_xp(
                    ((const uint8 *)target_idx_array)[i],
                    STATUS_INFLICT_DAMAGE_BASE);
                fd2_show_damage_number((uint32)damage,
                                       UI_SPRITE_FLOAT_DIGITS_WHITE,
                                       ((const uint8 *)target_idx_array)[i]);
                *status_turn = (uint8)((int)fd2_advance_rng_state() % 4 + 2);
                data_fd2_battle_pending_xp_credit =
                    data_fd2_battle_pending_xp_credit + target->level * 8;
            } else {
                /* failed roll: 0x22D65 */
                fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
            }
        } else {
            /* already afflicted or immune job: 0x22E16, merged by the
             * compiler into the call above */
            fd2_show_miss_indicator(((const uint8 *)target_idx_array)[i]);
        }
    }

    fd2_composite_battle_frame(0);
    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
        fd2_animate_spell_projectile_paths();
    }
}

/* ----------------------------------------------------------------
 * data_fd2_battle_spell_aoe_count_and_fx_queue_idx @ 0x53EC4  (4 bytes)
 *
 * Dual-purpose 32-bit battle-FX state cell, shared by the spell/item
 * effect, animation and summon code paths.
 *
 *   1) Per-cast AOE hit counter: the use-effect dispatcher resets it to 0
 *      at the start of a cast, and the cure/inflict helpers test it (!= 0)
 *      before replaying projectile-path animation.
 *   2) FX-queue write cursor: the damage-number and miss-indicator
 *      routines load it as a base index/offset (MOV EAX,[0x53EC4]) into the
 *      parallel FX queue byte arrays at 0x53C6C / 0x53D34 / 0x53DFC, write
 *      a 4-entry batch (some sprite-id slots may be 0 for blank digits),
 *      then advance it (ADD dword [0x53EC4],4).
 *
 * Accessed exclusively as a full 32-bit cell: written via
 * MOV dword ptr [0x53EC4],0 and ADD dword ptr [0x53EC4],4; read via
 * MOV EAX,[0x53EC4]. Used unsigned (a non-negative running index/count).
 * Zero-initialized at load; first touch on every path is a write (the
 * dispatcher's reset), so it carries no static non-zero seed.
 *
 * Writers: fd2_apply_use_effect_dispatch, fd2_show_damage_number,
 * fd2_show_miss_indicator, fd2_execute_summon_spell_cast and the
 * earthquake / variant / staged / status-clear casts. Readers: the same
 * plus fd2_animate_spell_projectile_paths and fd2_cast_status_inflict_spell.
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_spell_aoe_count_and_fx_queue_idx;

/* ----------------------------------------------------------------
 * data_fd2_battle_pending_xp_credit @ 0x53EC8  (4 bytes)
 *
 * Battle-wide pending experience accumulator. Damage/heal/status appliers
 * add the XP earned by an action into this cell; the level-up handler
 * (fd2_process_xp_and_level_up_for_char) later drains it.
 *
 *   - Writers accumulate: e.g. fd2_apply_damage_and_award_xp does
 *     ADD dword ptr [0x53EC8],EAX with the kill/damage XP value; the
 *     spell/item casts in this file add their per-action XP.
 *   - The level-up handler gates on it (!= 0), adds it (plus the carried
 *     remainder) to drive the level-up loop, mirrors it into
 *     data_fd2_dialog_last_action_value_param for the "gained N XP" dialog,
 *     then resets it to 0.
 *
 * Accessed exclusively as a full 32-bit cell (ADD/MOV dword ptr [0x53EC8]),
 * used unsigned (a non-negative running XP total that can exceed 255 since
 * per-kill XP = enemy_xp * level products are summed). Zero-initialized at
 * load; first touch on every path is a write (an accumulate or the
 * handler's reset), so it carries no static non-zero seed.
 *
 * Writers: fd2_apply_damage_and_award_xp, fd2_apply_hp_heal_and_award_xp,
 * fd2_execute_attack_damage_calculation, fd2_calculate_combat_hit_outcome,
 * the spell/item casts here (cast_status_inflict/cure, ap/dp/speed boost,
 * spell 17, status-clear holy word), and the chapter-event scripted credits.
 * Readers/drainers: fd2_process_xp_and_level_up_for_char.
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_pending_xp_credit;

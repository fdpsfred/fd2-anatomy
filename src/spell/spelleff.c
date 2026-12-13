/*
 * spelleff.c — Spell/item effect appliers: use-effect dispatch, stat/status, targeted casts
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_apply_use_effect_dispatch @ 0x20C6F  (2 callers)
 *
 * Top-level dispatcher for item/spell USE effects. Reads the item's
 * effect_code and dispatches to the appropriate handler. Effect codes
 * 5-0x18 are supported. Finalizes with XP reset + death/drop processing.
 * ---------------------------------------------------------------- */
void fd2_apply_use_effect_dispatch(uint32 caster_idx, uint32 inv_slot,
                                    uint32 target_count,
                                    uint32 p_target_array)
{
    uint8 item_id;
    const item_effect *item_entry;
    uint32 effect_param;
    uint8 effect_code;
    uint32 drops_buf[25];
    uint32 pending_drops;
    uint8 target_id;
    uint8 saved_exp_carry;

    fd2_load_status_effect_sfx();
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    item_id = fd2_get_inventory_slot_item_id(caster_idx, inv_slot);
    item_entry = fd2_get_item_effect_entry((uint32)item_id);
    effect_param = (uint32)(uint16)item_entry->use_param;
    effect_code = item_entry->use_effect;

    if (effect_code == USE_EFFECT_HEAL_HP || effect_code == USE_EFFECT_HEAL_HP_KEEP_ITEM) {
        fd2_cast_group_hp_heal_spell(
            caster_idx, target_count, p_target_array, effect_param);
        if (effect_code == USE_EFFECT_HEAL_HP) goto consume_item;
    } else if (effect_code == USE_EFFECT_CURE_POISON) {
        fd2_cast_status_cure_spell(
            caster_idx, SPELL_CURE_POISON, target_count, p_target_array, (offsetof(runtime_char, status_turns) + STATUS_POISON));
        if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
            fd2_animate_spell_projectile_paths();
        }
consume_item:
        fd2_remove_inventory_slot_at(caster_idx, inv_slot);
    } else if (effect_code == USE_EFFECT_CURE_PARALYSIS) {
        fd2_cast_status_cure_spell(
            caster_idx, SPELL_CURE_PARALYSIS, target_count, p_target_array, (offsetof(runtime_char, status_turns) + STATUS_PARALYSIS));
        if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
            fd2_animate_spell_projectile_paths();
        }
        goto consume_item;
    } else if (effect_code == USE_EFFECT_RAISE_AP) {
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, base_ap), inv_slot,
            target_count, p_target_array, SPELL_MAGIC_BLADE);
    } else if (effect_code == USE_EFFECT_RAISE_DP) {
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, base_dp), inv_slot,
            target_count, p_target_array, SPELL_MAGIC_ARMOR);
    } else if (effect_code == USE_EFFECT_RAISE_DX) {
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, base_dx), inv_slot,
            target_count, p_target_array, SPELL_HASTE);
    } else if (effect_code == USE_EFFECT_RESTORE_MP) {
        uint32 i;
        fd2_animate_spell_impact_per_target(
            caster_idx, SPELL_HEAL, target_count, p_target_array);
        fd2_animate_status_effect_overlay_flicker(
            caster_idx, SPELL_HEAL, target_count, p_target_array);
        for (i = 0; (int)i < (int)target_count; i++) {
            uint8 tid;
            tid = *((uint8 *)p_target_array + i);
            if (data_fd2_battle_runtime_char_array_ptr[
                    (uint32)tid].mp_max == 0) {
                fd2_show_miss_indicator((uint32)tid);
            } else {
                int heal;
                heal = fd2_apply_mp_heal_and_award_xp(
                           (uint32)tid, effect_param);
                fd2_show_damage_number((uint32)heal, UI_SPRITE_FLOAT_DIGITS_GREEN,
                                        (uint32)tid);
            }
        }
        fd2_composite_battle_frame(0);
        fd2_animate_spell_projectile_paths();
        goto consume_item;
    } else if (effect_code == USE_EFFECT_DX_UP) {
        fd2_cast_speed_boost_spell(
            caster_idx, target_count, p_target_array);
    } else if (effect_code == USE_EFFECT_PARALYZE) {
        fd2_cast_status_inflict_spell(
            caster_idx, SPELL_PARALYZE, target_count, p_target_array, (offsetof(runtime_char, status_turns) + STATUS_PARALYSIS));
    } else if (effect_code == USE_EFFECT_DP_UP) {
        fd2_cast_dp_boost_spell(
            caster_idx, target_count, p_target_array);
    } else if (effect_code == USE_EFFECT_AP_UP) {
        fd2_cast_ap_boost_spell(
            caster_idx, target_count, (uint8 *)p_target_array);
    } else if (effect_code == USE_EFFECT_RAISE_HP_MAX) {
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, hp_max), inv_slot,
            target_count, p_target_array, SPELL_HEAL);
    } else if (effect_code == USE_EFFECT_RAISE_MP_MAX) {
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, mp_max), inv_slot,
            target_count, p_target_array, SPELL_HEAL);
    } else if (effect_code == USE_EFFECT_RAISE_MOVE_RANGE) {
        target_id = *(uint8 *)p_target_array;
        /* Add effect_param to the MV budget (+0x3B). The helper does a
         * 16-bit ADD at +0x3B, which also touches +0x3C (exp_carry), so
         * snapshot and restore exp_carry to keep the XP carry intact. */
        saved_exp_carry = data_fd2_battle_runtime_char_array_ptr[
                       (uint32)target_id].exp;
        fd2_apply_item_stat_modifier_with_anim(
            caster_idx, effect_param, offsetof(runtime_char, move_range), inv_slot,
            target_count, p_target_array, SPELL_HASTE);
        data_fd2_battle_runtime_char_array_ptr[
            (uint32)target_id].exp = saved_exp_carry;
    } else if (effect_code == USE_EFFECT_SPELL_DAMAGE || effect_code == USE_EFFECT_BEAM_SPELL_DAMAGE) {
        uint32 j;
        fd2_animate_spell_impact_per_target(
            caster_idx, effect_param, target_count, p_target_array);
        fd2_animate_spell_overlay_blink(
            caster_idx, effect_param, target_count, p_target_array);
        for (j = 0; (int)j < (int)target_count; j++) {
            uint8 tid2;
            int dmg;
            tid2 = *((uint8 *)p_target_array + j);
            dmg = fd2_calc_magic_damage((uint32)tid2, effect_param);
            if (dmg != 0) {
                fd2_show_damage_number((uint32)dmg, UI_SPRITE_FLOAT_DIGITS_WHITE,
                                        (uint32)tid2);
            } else {
                fd2_show_miss_indicator((uint32)tid2);
            }
        }
        fd2_composite_battle_frame(0);
        fd2_animate_spell_projectile_paths();
    } else if (effect_code == USE_EFFECT_FLASH_SPELL_DAMAGE) {
        fd2_apply_attack_spell_damage(
            caster_idx, target_count, p_target_array, effect_param);
    } else if (effect_code == USE_EFFECT_SILENCE) {
        fd2_cast_status_inflict_spell(
            caster_idx, SPELL_SILENCE, target_count, p_target_array, (offsetof(runtime_char, status_turns) + STATUS_SILENCE));
    } else if (effect_code == USE_EFFECT_TELEPORT) {
        fd2_cast_spell_17_teleport(
            caster_idx, target_count, p_target_array);
    }

    data_fd2_battle_pending_xp_credit = 0;
    fd2_stop_and_free_status_effect_sfx();
    pending_drops = fd2_collect_pending_death_drops((uint32)drops_buf);
    fd2_play_death_animation_and_mark_dead();
    fd2_process_battle_drop_entries(
        caster_idx, pending_drops, (uint32)drops_buf);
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
 * Wrapper: reset aoe count, deduct MP, then delegate to
 * fd2_cast_status_cure_spell @ 0x22AF6. If any targets affected,
 * tail-calls fd2_animate_spell_projectile_paths.
 * ---------------------------------------------------------------- */
void fd2_apply_status_effect_with_anim(int caster_idx,
    int status_spell_id, int target_count,
    int p_target_array, int status_byte_offset)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster_idx, status_spell_id);
    fd2_cast_status_cure_spell(caster_idx, status_spell_id,
        target_count, p_target_array, status_byte_offset);
    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
        fd2_animate_spell_projectile_paths();
    }
}

/* ----------------------------------------------------------------
 * fd2_cast_status_cure_spell @ 0x22AF6  (2 callers)
 *
 * STATUS-CURE spell worker (Antidote / De-Paralyze family). Plays the
 * per-target impact + status-overlay-flicker animations, then for each
 * target in the byte array checks the status byte at the raw runtime_char
 * byte offset `sprite_id` (item effect 6 / antidote passes 0x25 = the
 * poison byte at pStatus_flags_block[4]; effect 7 / de-paralyze passes
 * 0x26 = bStatus_sleep_flag; sprite_id is a struct byte offset, not a
 * fixed status enum): if the byte is 0 the unit has no such status ->
 * draw the miss indicator; otherwise heal +10 HP via
 * fd2_apply_hp_heal_and_award_xp, draw the heal
 * number (green digits, 0x69), clear the status byte, and credit level_mod*4
 * pending XP (cure XP is 4x level_mod vs 2x for the AP/DP/speed buffs).
 * Closes with fd2_composite_battle_frame(0) + its own POP/RET epilogue.
 *
 * level_mod = target.status_flags_block[0] (the unit's level byte), +30 if
 * its job_id is an intermediate class (9..0x18). It is computed for every
 * target (asm 0x22B64..0x22B76, before the status-byte test) but only used
 * on the cure path; the pre-test computation is preserved here for fidelity.
 *
 * The status byte is addressed as a raw offset from the runtime_char base
 * (asm 0x22B79 MOV ESI,[sprite_id] / 0x22B7D ADD ESI,&rc[tid] /
 * 0x22B7F MOVZX [ESI]); the Ghidra decompiler renders it through its own
 * struct as pSprite_state[sprite_id-2], which is the same byte. Emitted
 * here as a byte pointer arithmetic from &runtime_char[target_id].
 *
 * heal is the per-target return of fd2_apply_hp_heal_and_award_xp: asm
 * 0x22B92 CALL leaves it in EAX, and only 0x22B9A MOVZX EBX intervenes
 * (writes EBX, not EAX) before 0x22BA0 PUSH EAX, so the inner return is
 * forwarded straight into fd2_show_damage_number as the displayed number.
 *
 * Callers: fd2_apply_status_effect_with_anim @ 0x22AA8 (delegates after MP
 * deduct, spells 0x14/0x15), and fd2_apply_use_effect_dispatch @ 0x20C6F
 * (item effects 6 / antidote and 7 / de-paralyze).
 * ---------------------------------------------------------------- */
void fd2_cast_status_cure_spell(uint32 caster, uint32 spell_id,
                                uint32 n_targets, uint32 p_targets,
                                uint32 sprite_id)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    uint8 *status_byte;
    uint32 level_mod;
    uint32 heal;

    fd2_animate_spell_impact_per_target(
        caster, spell_id, n_targets, p_targets);
    fd2_animate_status_effect_overlay_flicker(
        caster, spell_id, n_targets, p_targets);

    for (iter = 0; iter < (int)n_targets; iter++) {
        target_id = ((uint8 *)p_targets)[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        level_mod = (uint32)target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        status_byte = (uint8 *)target_rc + sprite_id;
        if (*status_byte == 0) {
            fd2_show_miss_indicator((uint32)target_id);
        } else {
            heal = (uint32)fd2_apply_hp_heal_and_award_xp(
                       (uint32)target_id, STATUS_CURE_HEAL_BASE);
            fd2_show_damage_number(heal, UI_SPRITE_FLOAT_DIGITS_GREEN, (uint32)target_id);
            *status_byte = 0;
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 4;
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
    if (target->job_id > (int)JOB_BASIC_LAST && target->job_id < (int)JOB_ADVANCED_END) {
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
 * fd2_execute_offensive_single_target_spell_id_9 @ 0x214AD (0 callers)
 *
 * Reached only through the spell dispatch table @ 0x51D01 (entry index
 * 9 = 0x51D01 + 0x24); no direct callers. spell_id literal 9 is baked
 * into the body. Dedicated SINGLE-TARGET offensive worker for spell 9
 * (咒殺術, an attack spell whose AoE radius is 0, so by design it can
 * only strike one unit). Unlike the looping siblings (0x21227 / 0x213B7)
 * it hits only target_id_array[0], has no per-target loop, plays NO
 * second (blink/flash) animation, and ends with its own explicit RET
 * instead of borrowing the 0x21190 shared epilogue.
 *
 * Resets the AoE/fx-queue counter, plays the per-target impact
 * animation (the 2nd parameter is the selected-target count, forwarded
 * as the impact animation's 3rd arg = n_targets so the sprite covers
 * every selected target even though only target[0] is damaged), deducts
 * the caster's MP for spell 9, then applies magic damage to target[0]:
 * a miss (damage 0) shows the miss indicator, otherwise the damage
 * number is drawn in the white digits (0x5E). Finishes by compositing the
 * battle frame and animating the projectile paths.
 *
 * damage is the return of fd2_calc_magic_damage: asm 0x214ED CALL leaves
 * it in EAX; on the hit path only 0x21507 MOVZX EBX / 0x2150B PUSH 0x5E
 * intervene before 0x2150D PUSH EAX (no EAX clobber between the TEST at
 * 0x214F5 and the PUSH), so the inner return IS the displayed number.
 * ---------------------------------------------------------------- */
void fd2_execute_offensive_single_target_spell_id_9(
    int caster_unit_id, int n_targets, uint8 *target_id_array)
{
    uint32 damage;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;

    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_DEATH_CURSE, (uint32)n_targets,
        (uint32)target_id_array);
    fd2_deduct_caster_mp((uint32)caster_unit_id, SPELL_DEATH_CURSE);

    damage = (uint32)fd2_calc_magic_damage(
                 (uint32)*target_id_array, SPELL_DEATH_CURSE);
    if (damage == 0) {
        fd2_show_miss_indicator((uint32)*target_id_array);
    } else {
        fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE, (uint32)*target_id_array);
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
 * fd2_cast_ap_boost_spell @ 0x22721  (3 callers)
 *
 * AP-boost (Attack-Up) spell/item effect. Plays the per-target impact
 * + status-overlay-flicker animations (sprite/effect id 0x11), then for
 * each target in the byte array applies a one-shot AP buff guarded by a
 * stack-protection timer:
 *   level_mod = target.status_flags_block[0] (the unit's level byte),
 *               +30 if its job_id is an intermediate class (9..0x18);
 *   if status_flags_block[1] (the AP-buff timer) is 0 (not yet boosted):
 *     advance the shared RNG and set the timer to (rng % 4) + 2 turns,
 *     compute delta = (int)(1.0 + ap * 0.15) (Watcom truncates toward
 *     zero), draw it as a heal-style number (green digits, 0x69), add it
 *     to the unit's ap word, and credit level_mod*2 pending XP;
 *   otherwise the unit is already boosted -> draw the miss indicator
 *   (no stacking). Closes with the standard composite + projectile
 *   animation pass.
 *
 * EAX-bug correction: at asm 0x227bc CALL fd2_advance_rng_state the EAX
 * return feeds 0x227c1 MOV EDX,EAX / SAR EDX,0x1f / IDIV EBX(=4), so the
 * timer is (rng_return % 4) + 2. The Ghidra decompiler instead printed
 * (int)uVar3 % 4 using the old flag value (==0) — wrong source. The RNG
 * return is the 16-bit seed zero-extended (always 0..0xFFFF, so signed
 * % 4 stays 0..3), giving a 2..5 turn timer.
 *
 * AP-boost factor 0.15 lives at 0x50210
 * (SPELL_AP_BOOST_FACTOR, IEEE754 0x3FC3333333333333);
 * the FILD/FMUL/FLD1/FADDP/__CHP/FISTP idiom at 0x227d3..0x227ee is the
 * Watcom (int) cast of (1.0 + ap*0.15) (__CHP @ 0x377a4 sets RC=truncate
 * then FRNDINTs).
 *
 * Pattern-A SHARED EPILOGUE: the loop-exit JGE 0x2281B leads into
 * PUSH 0 / fd2_composite_battle_frame / fd2_animate_spell_projectile_
 * paths / JMP 0x1317d (a RET-only POP stub shared across many battle
 * functions); emitted here as the two inlined calls + the implicit C
 * return. Sibling fd2_cast_dp_boost_spell @ 0x22866 (DP variant, id 0x12,
 * timer byte +0x23, dp word, factor 0x50218) tail-shares this same
 * epilogue via its own JGE 0x2281B; it is emitted separately with its
 * own equivalent epilogue (Layer-2 functional equivalence, the JMP
 * sharing is a compiler size optimization not reproduced in source).
 *
 * Callers: fd2_apply_use_effect_dispatch @ 0x20C6F (item effect 0x10),
 * fd2_cast_spell_11_ap_boost @ 0x226EA (spell 0x11), and
 * fd2_execute_summon_spell_cast @ 0x27FC9 (summon combo).
 * ---------------------------------------------------------------- */
void fd2_cast_ap_boost_spell(int caster_unit_id, int num_targets,
                             uint8 *target_id_array)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    uint32 level_mod;

    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_MAGIC_BLADE,
        (uint32)num_targets, (uint32)target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_unit_id, SPELL_MAGIC_BLADE,
        (uint32)num_targets, (uint32)target_id_array);

    for (iter = 0; iter < num_targets; iter++) {
        target_id = target_id_array[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        level_mod = (uint32)target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target_rc->status_turns[STATUS_AP_UP] == 0) {
            int delta;
            target_rc->status_turns[STATUS_AP_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            delta = (int)(1.0 + (double)target_rc->ap *
                          SPELL_AP_BOOST_FACTOR);
            fd2_show_damage_number((uint32)delta, UI_SPRITE_FLOAT_DIGITS_GREEN,
                                    (uint32)target_id);
            target_rc->ap = (uint16)(target_rc->ap + (int16)delta);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 2;
        } else {
            fd2_show_miss_indicator((uint32)target_id);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_cast_dp_boost_spell @ 0x22866  (3 callers)
 *
 * DP-boost (Defense-Up / "Shield") spell/item effect. Byte-for-byte
 * sibling of fd2_cast_ap_boost_spell @ 0x22721: identical loop body but
 * with the shield effect id 0x12, the dp word (asm field +0x4a), and the
 * DP-buff timer status_flags_block[2] (asm field +0x23). Plays the
 * per-target impact + status-overlay-flicker animations (id 0x12), then
 * for each target in the byte array applies a one-shot DP buff guarded by
 * its stack-protection timer:
 *   level_mod = target.status_flags_block[0] (the unit's level byte),
 *               +30 if its job_id is an intermediate class (9..0x18);
 *   if status_flags_block[2] (the DP-buff timer) is 0 (not yet boosted):
 *     advance the shared RNG and set the timer to (rng % 4) + 2 turns,
 *     compute delta = (int)(1.0 + dp * 0.15) (Watcom truncates toward
 *     zero), draw it as a heal-style number (green digits, 0x69), add it
 *     to the unit's dp word, and credit level_mod*2 pending XP;
 *   otherwise the unit is already boosted -> draw the miss indicator
 *   (no stacking). Closes with the standard composite + projectile
 *   animation pass.
 *
 * EAX-bug correction: at asm 0x22901 CALL fd2_advance_rng_state the EAX
 * return feeds 0x22906 MOV EDX,EAX / SAR EDX,0x1f / IDIV EBX(=4), so the
 * timer is (rng_return % 4) + 2. The Ghidra decompiler instead printed
 * (int)uVar3 % 4 using the old flag value (==0) -- wrong source. The RNG
 * return is the 16-bit seed zero-extended (always 0..0xFFFF, so signed
 * % 4 stays 0..3), giving a 2..5 turn timer.
 *
 * DP-boost factor 0.15 lives at 0x50218
 * (SPELL_DP_BOOST_FACTOR, IEEE754 0x3FC3333333333333,
 * the same 0.15 constant as the AP variant but a distinct .rodata copy);
 * the FILD/FMUL/FLD1/FADDP/__CHP/FISTP idiom at 0x22918..0x22933 is the
 * Watcom (int) cast of (1.0 + dp*0.15) (__CHP @ 0x377a4 sets RC=truncate
 * then FRNDINTs).
 *
 * Pattern-B shared epilogue: the loop-exit JGE 0x2281B jumps into the
 * tail of fd2_cast_ap_boost_spell (PUSH 0 / fd2_composite_battle_frame /
 * fd2_animate_spell_projectile_paths / JMP 0x1317d shared POP stub),
 * which both casters share by a compiler size optimization. Re-emitted
 * here as the two inlined calls + the implicit C return (Layer-2
 * functional equivalence; the JMP sharing is not reproduced in source).
 *
 * The third parameter keeps the original uint address contract (Ghidra
 * uint param_3, call sites pass a uint32); the per-target byte index is
 * read as ((uint8 *)target_id_array)[iter], matching the asm
 * *(byte *)(param_3 + iVar4).
 *
 * Callers: fd2_apply_use_effect_dispatch @ 0x20C6F (item effect 0x0F),
 * fd2_cast_spell_12_dp_boost @ 0x2282F (spell 0x12), and
 * fd2_execute_summon_spell_cast @ 0x27FC9 (summon combo).
 * ---------------------------------------------------------------- */
void fd2_cast_dp_boost_spell(int caster_unit_id, int num_targets,
                             uint32 target_id_array)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    uint32 level_mod;

    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_MAGIC_ARMOR,
        (uint32)num_targets, target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_unit_id, SPELL_MAGIC_ARMOR,
        (uint32)num_targets, target_id_array);

    for (iter = 0; iter < num_targets; iter++) {
        target_id = ((uint8 *)target_id_array)[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        level_mod = (uint32)target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target_rc->status_turns[STATUS_DP_UP] == 0) {
            int delta;
            target_rc->status_turns[STATUS_DP_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            delta = (int)(1.0 + (double)target_rc->dp *
                          SPELL_DP_BOOST_FACTOR);
            fd2_show_damage_number((uint32)delta, UI_SPRITE_FLOAT_DIGITS_GREEN,
                                    (uint32)target_id);
            target_rc->dp = (uint16)(target_rc->dp + (int16)delta);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 2;
        } else {
            fd2_show_miss_indicator((uint32)target_id);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_cast_speed_boost_spell @ 0x22997  (3 callers)
 *
 * Speed-boost ("Haste" / 風行術) spell/item effect. Same family as
 * fd2_cast_ap_boost_spell / fd2_cast_dp_boost_spell but uses the
 * speed effect id 0x13 and the dx-buff timer status_flags_block[3]
 * (asm field +0x24). Plays the per-target impact + status-overlay-
 * flicker animations (id 0x13), then for each target in the byte
 * array applies a one-shot speed buff guarded by its stack-protection
 * timer:
 *   level_mod = target.status_flags_block[0] (the unit's level byte),
 *               +30 if its job_id is an intermediate class (9..0x18);
 *   if status_flags_block[3] (the dx-buff timer) is 0 (not yet
 *   boosted):
 *     advance the shared RNG and set the timer to (rng % 4) + 2 turns,
 *     add a fixed +15 to dx_current (speed) and +15 to stat4_current
 *     (evade), draw the +15 as a heal-style number (green digits, 0x69),
 *     and credit level_mod*2 pending XP;
 *   otherwise the unit is already boosted -> draw the miss indicator
 *   (no stacking). Closes with the standard composite + projectile
 *   animation pass.
 *
 * Unlike the AP/DP variants there is no FPU scaling: the buff is a
 * flat +15 to both dx_current and stat4_current (asm 0x22A47/0x22A4C
 * ADD word ptr [...],0xf), and the displayed number is the same
 * constant 0xF.
 *
 * EAX-bug correction: at asm 0x22A30 CALL fd2_advance_rng_state the
 * EAX return feeds 0x22A35 MOV EDX,EAX / SAR EDX,0x1f / IDIV EBX(=4),
 * so the timer is (rng_return % 4) + 2. The Ghidra decompiler instead
 * printed (longlong)iVar4 % 4 using the __CHK probe return -- wrong
 * source. The RNG return is the 16-bit seed zero-extended (always
 * 0..0xFFFF, so signed % 4 stays 0..3), giving a 2..5 turn timer.
 *
 * Pattern-A shared epilogue: the loop-exit JGE 0x22A71 leads into
 * PUSH 0 / fd2_composite_battle_frame / fd2_animate_spell_projectile_
 * paths / JMP 0x22BBE (a shared POP/RET stub also reached by sibling
 * casters); emitted here as the two inlined calls + the implicit C
 * return (Layer-2 functional equivalence; the JMP sharing is a
 * compiler size optimization not reproduced in source). The
 * status-inflict spell fd2_cast_status_inflict_spell @ 0x22D1B
 * additionally JMPs into this body's tail (0x22A7B) to share the
 * projectile pass; it is emitted as its own separate function.
 *
 * The third parameter keeps the original uint address contract
 * (Ghidra uint param_3, call sites pass a uint32); the per-target
 * byte index is read as ((uint8 *)target_id_array)[iter], matching
 * the asm *(byte *)(param_3 + iVar5).
 *
 * Callers: fd2_apply_use_effect_dispatch @ 0x20C6F (item effect 0x0C),
 * fd2_cast_spell_13_speed_boost @ 0x22960 (spell 0x13), and
 * fd2_execute_summon_spell_cast @ 0x27FC9 (summon combo).
 * ---------------------------------------------------------------- */
void fd2_cast_speed_boost_spell(uint32 caster_unit_id, uint32 num_targets,
                                uint32 target_id_array)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    uint32 level_mod;

    fd2_animate_spell_impact_per_target(
        caster_unit_id, SPELL_HASTE, num_targets, target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_unit_id, SPELL_HASTE, num_targets, target_id_array);

    for (iter = 0; iter < (int)num_targets; iter++) {
        target_id = ((uint8 *)target_id_array)[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        level_mod = (uint32)target_rc->level;
        if (target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END) {
            level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
        }
        if (target_rc->status_turns[STATUS_DX_UP] == 0) {
            target_rc->status_turns[STATUS_DX_UP] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            target_rc->hit = (uint16)(target_rc->hit + STATUS_DX_UP_BONUS);
            target_rc->evade =
                (uint16)(target_rc->evade + STATUS_DX_UP_BONUS);
            fd2_show_damage_number(STATUS_DX_UP_BONUS, UI_SPRITE_FLOAT_DIGITS_GREEN, (uint32)target_id);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + level_mod * 2;
        } else {
            fd2_show_miss_indicator((uint32)target_id);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}


/* ----------------------------------------------------------------
 * fd2_execute_reactivate_spell_id_25 @ 0x22C04  (0 callers;
 * dispatched via the spell table @ 0x51D01, entry index 0x19 = 25,
 * data xref at 0x51D65)
 *
 * Worker for spell id 0x19 (25) = 行動術 ("act again"): lets a unit that has
 * already acted this turn act again. The runtime_char "acted" state is
 * flags bit-7 (flags & 0x80); the spell hits a unit only if it has acted,
 * and grants the re-action by clearing that bit. Resets the AoE/fx queue
 * index, deducts the caster's MP for spell 0x19, then plays the per-target
 * impact + status-overlay-flicker animations (id 0x19). For each target in
 * the byte array:
 *   if flags bit-7 is NOT set -> the unit has not acted yet, nothing to
 *   re-enable, draw the miss indicator;
 *   otherwise clear bit-7 (flags &= 0x7F) so the unit may act again, take
 *   status_value = status_flags_block[0] (the unit's level byte), add +30
 *   if its job_id is an intermediate class (9..0x18), and credit
 *   status_value*8 pending XP (the 8x multiplier is the highest reward tier,
 *   shared with the status-inflict worker; vs 4x cure / 2x buff). Closes
 *   with fd2_composite_battle_frame(0) followed by a conditional
 *   fd2_animate_spell_projectile_paths() when the AoE/fx queue index is
 *   non-zero.
 *
 * Naming note: the current symbol calls this "status_clear_holy_word", which
 * is a misnomer -- 0x19 is 行動術 (re-activate), not the heal spell 神恩術;
 * the bit it clears is specifically the "acted" bit. Pending Stage-2 rename
 * to fd2_execute_reactivate_spell_id_25.
 *
 * The third parameter is a byte array of target unit ids (Ghidra
 * byte *target_id_array); each entry is read as target_id_array[iter],
 * matching the asm MOVZX from *(byte *)(ESI + iter).
 * ---------------------------------------------------------------- */
void fd2_execute_reactivate_spell_id_25(int caster_unit_id,
    int num_targets, uint8 *target_id_array)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    uint32 status_value;

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp((uint32)caster_unit_id, SPELL_REACTIVATE);
    fd2_animate_spell_impact_per_target(
        (uint32)caster_unit_id, SPELL_REACTIVATE,
        (uint32)num_targets, (uint32)target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        (uint32)caster_unit_id, SPELL_REACTIVATE,
        (uint32)num_targets, (uint32)target_id_array);

    for (iter = 0; iter < num_targets; iter++) {
        target_id = target_id_array[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        if ((target_rc->flags & CHARFLAG_ACTED) == 0) {
            fd2_show_miss_indicator((uint32)target_id);
        } else {
            target_rc->flags = (uint8)(target_rc->flags & ~CHARFLAG_ACTED);
            status_value = (uint32)target_rc->level;
            if (target_rc->job_id > (int)JOB_BASIC_LAST && target_rc->job_id < (int)JOB_ADVANCED_END) {
                status_value = status_value + ADVANCED_JOB_LEVEL_BONUS;
            }
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit + status_value * 8;
        }
    }

    fd2_composite_battle_frame(0);
    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx != 0) {
        fd2_animate_spell_projectile_paths();
    }
}


/* ----------------------------------------------------------------
 * fd2_cast_status_inflict_spell_wrapper @ 0x22CDA  (1 caller)
 *
 * Thin wrapper for status-effect (inflict) spells. Resets the AoE/fx
 * queue index, deducts the caster's MP for the spell, then delegates to
 * the worker fd2_cast_status_inflict_spell @ 0x22D1B and returns. Unlike
 * the sister wrapper fd2_apply_status_effect_with_anim @ 0x22AA8 there is
 * no post-delegate animate tail here -- the worker itself handles the
 * projectile pass (its body tail at 0x22A7B re-enters the shared pass).
 *
 * The 4th param is the target-id byte-array pointer and the 5th is the
 * status sprite/byte offset; both are forwarded verbatim to the worker.
 * Ghidra mislabels the 4th formal as caster_idx; it is the target array
 * pointer per the sole caller (asm 0x22CDA..0x22D1A, RET).
 *
 * Sole caller: fd2_cast_spell_16_dispatch @ 0x22BE1 (spell id 0x16);
 * the sibling thunks for ids 0x1A/0x1B also reach it through that caller.
 * ---------------------------------------------------------------- */
void fd2_cast_status_inflict_spell_wrapper(int caster_idx,
    int status_spell_id, int target_count,
    int p_target_array, int status_byte_offset)
{
    data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0;
    fd2_deduct_caster_mp(caster_idx, status_spell_id);
    fd2_cast_status_inflict_spell(caster_idx, status_spell_id,
        target_count, p_target_array, status_byte_offset);
}


/* ----------------------------------------------------------------
 * fd2_cast_status_inflict_spell @ 0x22D1B  (3 callers)
 *
 * STATUS-INFLICT spell worker (sleep / silence / freeze / paralyze on
 * opponents). Plays the per-target impact + status-overlay-flicker
 * animations, then for each target in the byte array attempts to inflict
 * a status: the affliction lands only if the target does not already
 * carry that status (the status byte at struct offset
 * status_byte_offset is 0),
 * its job_id is not a boss/immune class (0x19 or 0x1A), and a ~50% RNG
 * roll (STATUS_INFLICT_CHANCE_PERCENT) succeeds. On a hit it deals a flat 10-HP bonus damage (drawn with
 * the white digits, 0x5E), sets the status byte to a (rng%4)+2 turn timer, and
 * credits status_flags_block[0]*8 pending XP (the 8x multiplier is the
 * highest reward tier). On any miss it draws the miss indicator. Closes
 * with fd2_composite_battle_frame(0) followed by a conditional
 * fd2_animate_spell_projectile_paths() when the AoE/fx queue index is
 * non-zero.
 *
 * The status byte is addressed by the raw struct byte offset
 * status_byte_offset (callers pass 0x26 = status_paralysis_flag for spell
 * 0x1B / 麻痺術, and 0x27 = combat_aux_block[0] for spell 0x16 / 封咒術),
 * so it is read and written as ((uint8 *)target_rc)[status_byte_offset],
 * matching the asm byte ptr [target_rc + status_byte_offset] (Ghidra
 * prints this as the artificial sprite_state[status_byte_offset-2];
 * sprite_state sits at +0x02 so that index resolves to the same
 * +status_byte_offset byte).
 *
 * The 4th param is the target-id byte-array pointer (Ghidra mislabels it
 * caster_idx); each entry is read as ((uint8 *)target_id_array)[iter],
 * matching the asm MOVZX from *(byte *)(p_targets + iter).
 *
 * EAX-bug corrections (two RNG sites): at asm 0x22DBA CALL
 * fd2_advance_rng_state the EAX return feeds 0x22DBF MOV EDX,EAX /
 * SAR EDX,0x1F / IDIV EBX(=100), so the success roll is
 * (rng_return % 100); and at 0x22DED the EAX return feeds the same
 * idiom with IDIV EBX(=4) so the timer is (rng_return % 4) + 2. The
 * Ghidra decompiler instead reused uVar4 (the job_id, then the
 * fd2_apply_damage_and_award_xp return) for both modulos -- wrong source.
 * The RNG return is the 16-bit seed zero-extended (always 0..0xFFFF), so
 * the signed modulos stay non-negative.
 *
 * Pattern-A shared epilogue / cross-fn body sharing: after the loop the
 * asm runs fd2_composite_battle_frame(0) then, when the AoE/fx queue
 * index is non-zero, JMPs (0x22E3C) into the body of
 * fd2_cast_speed_boost_spell @ 0x22997 at 0x22A7B to reuse its
 * fd2_animate_spell_projectile_paths() call + the shared POP/RET stub at
 * 0x22BBE; the AoE==0 case JMPs straight to 0x22BBE. Emitted here as the
 * two inlined calls under the explicit AoE guard plus the implicit C
 * return (Layer-2 functional equivalence; the JMP body-sharing is a
 * compiler size optimization not reproduced in source).
 *
 * Callers: fd2_apply_use_effect_dispatch @ 0x20C6F (item effects 0x0E /
 * 麻痺術 and 0x16 / 封咒術), fd2_cast_status_inflict_spell_wrapper @ 0x22CDA
 * (wrapper delegate), and fd2_execute_summon_spell_cast @ 0x27FC9
 * (summon combo).
 * ---------------------------------------------------------------- */
void fd2_cast_status_inflict_spell(uint32 caster_unit_id, uint32 spell_id,
                                   uint32 num_targets, uint32 target_id_array,
                                   uint32 status_byte_offset)
{
    int iter;
    uint8 target_id;
    runtime_char *target_rc;
    int damage;

    fd2_animate_spell_impact_per_target(
        caster_unit_id, spell_id, num_targets, target_id_array);
    fd2_animate_status_effect_overlay_flicker(
        caster_unit_id, spell_id, num_targets, target_id_array);

    for (iter = 0; iter < (int)num_targets; iter++) {
        target_id = ((uint8 *)target_id_array)[iter];
        target_rc = &data_fd2_battle_runtime_char_array_ptr[
                        (uint32)target_id];
        if (((uint8 *)target_rc)[status_byte_offset] == 0 &&
            target_rc->job_id != JOB_MECH && target_rc->job_id != JOB_UNKNOWN &&
            (int)fd2_advance_rng_state() % 100 < (int)STATUS_INFLICT_CHANCE_PERCENT) {
            damage = fd2_apply_damage_and_award_xp((uint32)target_id, STATUS_INFLICT_DAMAGE_BASE);
            fd2_show_damage_number((uint32)damage, UI_SPRITE_FLOAT_DIGITS_WHITE, (uint32)target_id);
            ((uint8 *)target_rc)[status_byte_offset] =
                (uint8)((int)fd2_advance_rng_state() % 4 + 2);
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit +
                target_rc->level * 8;
        } else {
            fd2_show_miss_indicator((uint32)target_id);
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

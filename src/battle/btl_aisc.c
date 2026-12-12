/*
 * btl_aisc.c — Battle AI: action scoring (physical attack / item use / spell)
 */

#include "fd2.h"
#include <stdlib.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_score_spell_candidate @ 0x15B77
 *
 * Scores one spell cast on one set of targets for the AI: the sum of a
 * per-target score that depends on the kind of spell.
 *
 * spell_id: the spell (enum spell_id), compared signed.
 * n_targets: number of entries in the target array, compared signed.
 * target_array_ptr: address of a uint8 array of runtime_char indices,
 *     the units the cast would affect.
 *
 * - Attack spells (below 治療術): AI_SCORE_SPELL_KO_TARGET for a target
 *   whose current HP is below the spell's damage, otherwise
 *   AI_SCORE_SPELL_DAMAGE_TARGET; the score is multiplied by 1.5 and
 *   truncated when the target is 索爾. From 碎岩術 on, flying targets
 *   (fd2_check_char_is_flying) score nothing.
 * - Healing spells (治療術 up to below 魔刃術):
 *   AI_SCORE_SPELL_HEAL_LOW_TARGET for a target below 1/3 of its maximum
 *   HP, AI_SCORE_SPELL_HEAL_HALF_TARGET below 1/2, otherwise 0; doubled
 *   when bit 0 of the target's ai_class is set.
 * - 魔刃術, 魔鎧術, 風行術: AI_SCORE_SPELL_BUFF_TARGET for each target
 *   whose turn counter of that buff is 0.
 * - 解毒術, 袪麻術: AI_SCORE_SPELL_CURE_TARGET for each poisoned,
 *   respectively paralysed, target.
 * - 封咒術: AI_SCORE_SPELL_SILENCE_TARGET for each target that is not
 *   silenced and has at least one spell to use.
 * - 毒擊術, 麻庳術: AI_SCORE_SPELL_AILMENT_TARGET for each target not
 *   yet poisoned, respectively paralysed.
 * - Every other spell scores 0.
 *
 * The spell's damage is read from the spell table for every spell,
 * though only the attack spells use it.
 *
 * Returns the summed score.
 * ---------------------------------------------------------------- */
int fd2_score_spell_candidate(uint32 spell_id, uint32 n_targets,
                               uint32 target_array_ptr)
{
    const uint8 *target_idx_array;
    const runtime_char *target;
    int total_score;
    int spell_damage;
    int hp_current;
    int hp_max;
    int target_score;
    int i;

    target_idx_array = (const uint8 *)target_array_ptr;
    total_score = 0;
    spell_damage = fd2_get_spell_effect_entry(spell_id)->damage;

    if ((int)spell_id < (int)SPELL_HEAL) {
        for (i = 0; i < (int)n_targets; i++) {
            if ((int)spell_id >= (int)SPELL_STONE_BREAK
                && fd2_check_char_is_flying(target_idx_array[i]) != 0) {
                continue;
            }
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
            if (target->hp_current < spell_damage) {
                target_score = AI_SCORE_SPELL_KO_TARGET;
            } else {
                target_score = AI_SCORE_SPELL_DAMAGE_TARGET;
            }
            if (target->char_id == CHAR_SOL) {
                /* The literal is a double, so is the product (FMUL qword at
                 * 0x15BC3). With the score cast to double the compiler builds
                 * an aligned stack frame, which the original does not have. */
                target_score = (int)((float)target_score *
                    AI_ENEMY_SPELL_SCORE_MULTIPLIER);
            }
            total_score += target_score;
        }
    } else if ((int)spell_id < (int)SPELL_MAGIC_BLADE) {
        for (i = 0; i < (int)n_targets; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
            hp_current = target->hp_current;
            hp_max = target->hp_max;
            if (hp_max / 3 > hp_current) {
                target_score = AI_SCORE_SPELL_HEAL_LOW_TARGET;
            } else if (hp_max / 2 > hp_current) {
                target_score = AI_SCORE_SPELL_HEAL_HALF_TARGET;
            } else {
                target_score = 0;
            }
            if (target->ai_class & 0x01) {
                target_score <<= 1;
            }
            total_score += target_score;
        }
    } else if ((int)spell_id < (int)SPELL_CURE_POISON) {
        /* The three buff spells map in order onto the first three
         * status_turns entries. */
        total_score = fd2_tally_chars_with_zero_at_field(
            (int)n_targets, target_array_ptr,
            (int)spell_id + (offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE),
            AI_SCORE_SPELL_BUFF_TARGET);
    } else if (spell_id == SPELL_CURE_POISON) {
        for (i = 0; i < (int)n_targets; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
            if (target->status_turns[STATUS_POISON] != 0) {
                total_score += AI_SCORE_SPELL_CURE_TARGET;
            }
        }
    } else if (spell_id == SPELL_CURE_PARALYSIS) {
        for (i = 0; i < (int)n_targets; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
            if (target->status_turns[STATUS_PARALYSIS] != 0) {
                total_score += AI_SCORE_SPELL_CURE_TARGET;
            }
        }
    } else if (spell_id == SPELL_SILENCE) {
        for (i = 0; i < (int)n_targets; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
            /* No output buffer: only count the target's usable spells. */
            if (target->status_turns[STATUS_SILENCE] == 0
                && fd2_build_usable_spell_list(target_idx_array[i], 0) != 0) {
                total_score += AI_SCORE_SPELL_SILENCE_TARGET;
            }
        }
    } else if (spell_id == SPELL_POISON_STRIKE) {
        total_score = fd2_tally_chars_with_zero_at_field(
            (int)n_targets, target_array_ptr,
            (offsetof(runtime_char, status_turns) + STATUS_POISON),
            AI_SCORE_SPELL_AILMENT_TARGET);
    } else if (spell_id == SPELL_PARALYZE) {
        total_score = fd2_tally_chars_with_zero_at_field(
            (int)n_targets, target_array_ptr,
            (offsetof(runtime_char, status_turns) + STATUS_PARALYSIS),
            AI_SCORE_SPELL_AILMENT_TARGET);
    }
    return total_score;
}

/* ----------------------------------------------------------------
 * fd2_score_item_candidate @ 0x15880
 *
 * Scores one item used on one set of targets for the AI: the sum of a
 * per-target score that depends on the item's use effect
 * (item_effect.use_effect). Called by fd2_ai_score_item_use for every
 * usable item and cast tile.
 *
 * item_id: the item (enum item_id); its item_effect entry is read.
 * n_targets: number of entries in the target array, compared signed.
 * target_array_ptr: address of a uint8 array of runtime_char indices,
 *     the units the item would affect.
 *
 * - USE_EFFECT_HEAL_HP, USE_EFFECT_HEAL_HP_KEEP_ITEM (group HP heal):
 *   AI_SCORE_ITEM_HEAL_LOW_TARGET for a target at or below 1/3 of its
 *   maximum HP, AI_SCORE_ITEM_HEAL_HALF_TARGET at or below 1/2,
 *   otherwise 0; tripled when the target's ai_class has
 *   AI_FLAG_HEAL_ITEM_PRIORITY set.
 * - USE_EFFECT_SPELL_DAMAGE, USE_EFFECT_FLASH_SPELL_DAMAGE,
 *   USE_EFFECT_BEAM_SPELL_DAMAGE (damage of the spell whose id is the
 *   use parameter): the threshold is that spell's damage, but for
 *   USE_EFFECT_BEAM_SPELL_DAMAGE the use parameter itself (the spell
 *   entry is still looked up and then ignored). AI_SCORE_ITEM_KO_TARGET
 *   for a target whose current HP is at most the threshold, otherwise
 *   AI_SCORE_ITEM_DAMAGE_TARGET.
 * - Every other use effect scores 0.
 *
 * Returns the summed score.
 * ---------------------------------------------------------------- */
int fd2_score_item_candidate(uint32 item_id, uint32 n_targets,
                              uint32 target_array_ptr)
{
    const item_effect *item;
    const runtime_char *target;
    int total_score;
    int use_param;
    int use_effect;
    int hp_current;
    int hp_max;
    int target_score;
    int i;

    total_score = 0;
    item = fd2_get_item_effect_entry(item_id);
    use_param = (uint16)item->use_param;
    use_effect = item->use_effect;

    if (use_effect == USE_EFFECT_HEAL_HP || use_effect == USE_EFFECT_HEAL_HP_KEEP_ITEM) {
        for (i = 0; i < (int)n_targets; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[((const uint8 *)target_array_ptr)[i]];
            hp_current = target->hp_current;
            hp_max = target->hp_max;
            if (hp_current <= hp_max / 3) {
                target_score = AI_SCORE_ITEM_HEAL_LOW_TARGET;
            } else if (hp_current <= hp_max / 2) {
                target_score = AI_SCORE_ITEM_HEAL_HALF_TARGET;
            } else {
                target_score = 0;
            }
            if (target->ai_class & (int)AI_FLAG_HEAL_ITEM_PRIORITY) {
                target_score *= 3;
            }
            total_score += target_score;
        }
    } else if (use_effect == USE_EFFECT_SPELL_DAMAGE
               || use_effect == USE_EFFECT_FLASH_SPELL_DAMAGE
               || use_effect == USE_EFFECT_BEAM_SPELL_DAMAGE) {
        /* use_param is the spell id here; it becomes the threshold. */
        const spell_effect *spell = fd2_get_spell_effect_entry(use_param);
        if (use_effect != USE_EFFECT_BEAM_SPELL_DAMAGE) {
            use_param = spell->damage;
        }
        for (i = 0; i < (int)n_targets; i++) {
            if (use_param < data_fd2_battle_runtime_char_array_ptr[((const uint8 *)target_array_ptr)[i]].hp_current) {
                target_score = AI_SCORE_ITEM_DAMAGE_TARGET;
            } else {
                target_score = AI_SCORE_ITEM_KO_TARGET;
            }
            total_score += target_score;
        }
    }
    return total_score;
}

/* ----------------------------------------------------------------
 * fd2_ai_score_offensive_spell @ 0x1598A
 *
 * AI spell planner: scores every spell of one unit on every tile the
 * spell can be cast at and keeps the best candidate in
 * data_fd2_battle_ai_best_spell_score, _target_x, _target_y and _id.
 * The paired executor is fd2_execute_ai_offensive_spell.
 *
 * caster_idx: runtime_char index of the unit that would cast.
 * team: the team of the acting side (enum team); only whether it is
 *     TEAM_ENEMY matters. For TEAM_ENEMY the spell's target_side is
 *     inverted (TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any
 *     other value TEAM_FILTER_ENEMY); otherwise it is used as stored.
 *
 * The best score is reset to 0 first, so the other three globals keep
 * their previous values unless a candidate replaces it. Nothing is
 * scored when the unit has learned no spell or is silenced
 * (status_turns[STATUS_SILENCE]); a spell whose mp_cost is above the
 * unit's current MP is skipped.
 *
 * Cast tiles of a spell: the tiles a range fill over the 龍 movement
 * cost row (every terrain costs 1) reaches within cast_range steps of
 * the caster, the caster's own tile included. The whole cast_range byte
 * is the step limit: unlike the item planner there is no straight-line
 * case, so 音速刃 (cast_range 0x14) fills 20 steps.
 *
 * Targets of one cast tile: the units within the spell's area around
 * the tile that pass the team filter. A tile with targets is scored by
 * fd2_score_spell_candidate. A score above the best so far (signed)
 * replaces it; an equal score replaces it when the spell's damage is
 * above that of the spell that set the best (signed). That damage is
 * not initialised: until a candidate has replaced the best, an equal
 * score (0, when the first scored candidates score 0) is compared with
 * whatever the stack slot held.
 *
 * When the unit has no spell or is silenced the cast tile buffer is
 * not freed. The buffer holds 200 tiles and
 * fd2_collect_unmarked_tile_positions does not check the count
 * (0x15A68): a fill that reaches more tiles writes past the block.
 *
 * Returns 0.
 * ---------------------------------------------------------------- */
int fd2_ai_score_offensive_spell(uint32 caster_idx, uint32 team)
{
    const runtime_char *caster;
    uint8 *move_cost_row;
    uint32 caster_x;
    uint32 caster_y;
    tile_pos *cast_tiles;
    int caster_mp;
    /* 12 bytes in the original frame (0x159F1 and caster_mp right after
     * it at 0x159ED); fd2_build_usable_spell_list does not check the size. */
    uint8 spell_ids[12];
    int n_spells;
    int spell_idx;
    const spell_effect *spell;
    int n_cast_tiles;
    int tile_idx;
    uint32 cast_x;
    uint32 cast_y;
    uint32 team_filter;
    int n_targets;
    uint8 target_idx_array[32];
    int score;
    int best_damage;

    data_fd2_battle_ai_best_spell_score = 0;
    move_cost_row = fd2_get_movement_cost_table_for_job(JOB_DRAGON);

    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    caster_x = caster->pos_x;
    caster_y = caster->pos_y;
    cast_tiles = (tile_pos *)malloc(AI_USE_RANGE_TILE_POS_BUFFER_SIZE);
    caster_mp = caster->mp_current;

    n_spells = fd2_build_usable_spell_list(caster_idx, (uint32)spell_ids);
    if (n_spells == 0 || caster->status_turns[STATUS_SILENCE] != 0) {
        return 0;
    }

    /* best_damage is not initialised: the original reads its stack slot
     * on a tie (0x15AEF) and writes it only at 0x15B1A. */
    for (spell_idx = 0; spell_idx < n_spells; spell_idx++) {
        spell = fd2_get_spell_effect_entry(spell_ids[spell_idx]);
        if ((int)spell->mp_cost > caster_mp) {
            continue;
        }

        fd2_init_movement_range_floodfill(
            (uint32)move_cost_row, caster_x, caster_y,
            (uint32)spell->cast_range,
            (uint32)data_fd2_battle_tile_map_ptr,
            (uint32)data_fd2_tile_attribute_flags_buffer_ptr);
        n_cast_tiles = fd2_collect_unmarked_tile_positions((uint32)cast_tiles);
        fd2_battle_reset_tile_transient_state(
            (uint32)data_fd2_battle_tile_map_ptr);

        for (tile_idx = 0; tile_idx < n_cast_tiles; tile_idx++) {
            cast_x = cast_tiles[tile_idx].x;
            cast_y = cast_tiles[tile_idx].y;

            if (team == TEAM_ENEMY) {
                if (spell->target_side == TEAM_FILTER_ENEMY) {
                    team_filter = TEAM_FILTER_NOT_ENEMY;
                } else {
                    team_filter = TEAM_FILTER_ENEMY;
                }
            } else {
                team_filter = spell->target_side;
            }

            n_targets = fd2_compute_aoe_targets(
                cast_x, cast_y, (uint32)target_idx_array,
                (uint32)spell->area, 0, team_filter);
            fd2_battle_reset_tile_transient_state(
                (uint32)data_fd2_battle_tile_map_ptr);

            if (n_targets != 0) {
                score = fd2_score_spell_candidate(spell_ids[spell_idx],
                                                  (uint32)n_targets,
                                                  (uint32)target_idx_array);
                if (score > data_fd2_battle_ai_best_spell_score
                    || (score == data_fd2_battle_ai_best_spell_score
                        && (int)spell->damage > best_damage)) {
                    data_fd2_battle_ai_best_spell_score = score;
                    data_fd2_battle_ai_best_spell_target_x = cast_x;
                    data_fd2_battle_ai_best_spell_target_y = cast_y;
                    data_fd2_battle_ai_best_spell_id = spell_ids[spell_idx];
                    best_damage = spell->damage;
                }
            }
        }
    }

    free(cast_tiles);
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_ai_score_item_use @ 0x1567E
 *
 * AI item planner: scores every usable item of one unit on every tile
 * the item can be aimed at and keeps the best candidate in
 * data_fd2_battle_ai_best_item_score, _target_x, _target_y and _slot.
 * The paired executor is fd2_execute_ai_item_use.
 *
 * caster_idx: runtime_char index of the unit that would use the item.
 * team: the team of the acting side (enum team); only whether it is
 *     TEAM_ENEMY matters. For TEAM_ENEMY the item's target_side is
 *     inverted (TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any
 *     other value TEAM_FILTER_ENEMY); otherwise it is used as stored.
 *
 * The best score is reset to 0 first, so the other three globals keep
 * their previous values unless a candidate scores above 0. Only the
 * first n inventory slots are examined, n being the number of non-empty
 * slots (fd2_count_occupied_inventory_slots); the SLOT_EMPTY flag of each
 * examined slot is not tested. An item without a use effect is skipped.
 *
 * Aim tiles of an item: for a flood-fill cast_range (below
 * RANGE_CODE_STRAIGHT_BASE) the tiles the range fill reaches within that
 * many steps of the caster, the caster's own tile included; for a
 * straight-line cast_range the tiles one step from the caster, one per
 * direction. They are found by letting fd2_compute_aoe_targets mark the
 * range on the tile map and collecting the marked tiles; the unit count
 * of that call is not used.
 *
 * Targets of one aim tile: for a flood-fill cast_range the units within
 * the item's area around the tile that pass the team filter; for a
 * straight-line cast_range the units that
 * fd2_scan_chars_along_line_with_team_filter finds on the
 * (cast_range - RANGE_CODE_STRAIGHT_BASE) tiles from the caster in the
 * direction of the aim tile. That scan always gets the filter value 0
 * (units not on TEAM_ENEMY), whatever the team filter is. A tile with
 * targets is scored by fd2_score_item_candidate; a score above the best
 * so far (signed) replaces it, so the earliest of equal candidates wins.
 *
 * The 龍 movement cost row is fetched first and not used. When the unit
 * has no item the aim tile buffer is not freed.
 *
 * Returns 0.
 * ---------------------------------------------------------------- */
int fd2_ai_score_item_use(uint32 caster_idx, uint32 team)
{
    const runtime_char *caster;
    uint32 caster_x;
    uint32 caster_y;
    tile_pos *aim_tiles;
    int n_items;
    int slot_idx;
    uint32 item_id;
    const item_effect *effect;
    uint8 aim_range;
    uint8 aim_exclude_radius;
    int n_aim_tiles;
    int tile_idx;
    uint32 aim_x;
    uint32 aim_y;
    uint32 team_filter;
    int n_targets;
    uint8 target_idx_array[32];
    int score;

    data_fd2_battle_ai_best_item_score = 0;
    fd2_get_movement_cost_table_for_job(JOB_DRAGON);

    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    caster_x = caster->pos_x;
    caster_y = caster->pos_y;
    aim_tiles = (tile_pos *)malloc(AI_USE_RANGE_TILE_POS_BUFFER_SIZE);
    n_items = fd2_count_occupied_inventory_slots(caster_idx);
    if (n_items == 0) {
        return 0;
    }

    for (slot_idx = 0; slot_idx < n_items; slot_idx++) {
        item_id = caster->inventory[slot_idx].item_id;
        effect = fd2_get_item_effect_entry((int)item_id);
        aim_exclude_radius = 0;
        aim_range = effect->cast_range;
        if ((int)aim_range > RANGE_CODE_STRAIGHT_BASE - 1) {
            /* Straight line: aim at the tiles one step from the caster. */
            aim_range = 1;
            aim_exclude_radius = 1;
        }
        if (effect->use_effect == 0) {
            continue;
        }

        fd2_compute_aoe_targets(caster_x, caster_y, 0, (uint32)aim_range,
                                (uint32)aim_exclude_radius, TEAM_FILTER_ENEMY);
        n_aim_tiles = fd2_collect_unmarked_tile_positions((uint32)aim_tiles);
        fd2_battle_reset_tile_transient_state(
            (uint32)data_fd2_battle_tile_map_ptr);

        for (tile_idx = 0; tile_idx < n_aim_tiles; tile_idx++) {
            aim_x = aim_tiles[tile_idx].x;
            aim_y = aim_tiles[tile_idx].y;

            if (team == TEAM_ENEMY) {
                if (effect->target_side == TEAM_FILTER_ENEMY) {
                    team_filter = TEAM_FILTER_NOT_ENEMY;
                } else {
                    team_filter = TEAM_FILTER_ENEMY;
                }
            } else {
                team_filter = effect->target_side;
            }

            /* The range code is read again into the same variable (0x1578F). */
            aim_range = effect->cast_range;
            if ((int)aim_range > RANGE_CODE_STRAIGHT_BASE - 1) {
                n_targets = fd2_scan_chars_along_line_with_team_filter(
                    aim_x, aim_y, (uint32)target_idx_array,
                    caster_x, caster_y,
                    (uint32)((int)aim_range - RANGE_CODE_STRAIGHT_BASE), 0);
            } else {
                n_targets = fd2_compute_aoe_targets(
                    aim_x, aim_y, (uint32)target_idx_array,
                    (uint32)effect->area, 0, team_filter);
            }
            fd2_battle_reset_tile_transient_state(
                (uint32)data_fd2_battle_tile_map_ptr);

            if (n_targets != 0) {
                score = fd2_score_item_candidate(item_id, (uint32)n_targets,
                                                 (uint32)target_idx_array);
                if (score > data_fd2_battle_ai_best_item_score) {
                    data_fd2_battle_ai_best_item_score = score;
                    data_fd2_battle_ai_best_item_target_x = aim_x;
                    data_fd2_battle_ai_best_item_target_y = aim_y;
                    data_fd2_battle_ai_best_item_slot = (uint32)slot_idx;
                }
            }
        }
    }

    free(aim_tiles);
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_ai_score_physical_attack @ 0x14237
 *
 * AI physical attack planner: scores an attack with the unit's equipped
 * weapon from every tile the unit can move to, on every unit the weapon
 * reaches from there, and keeps the best candidate in
 * data_fd2_battle_ai_best_physical_score, _target_x, _target_y and
 * _target_idx. The paired executor is fd2_execute_ai_physical_attack.
 *
 * caster_idx: runtime_char index of the unit that would attack.
 * team: the team of the acting side (enum team); passed on to
 *     fd2_mark_opposing_unit_tiles and
 *     fd2_mark_char_occupant_tiles_for_team. Otherwise only whether it
 *     is TEAM_ENEMY matters: the targets are the units not on TEAM_ENEMY
 *     (TEAM_FILTER_NOT_ENEMY) for TEAM_ENEMY, the TEAM_ENEMY units
 *     (TEAM_FILTER_ENEMY) for any other team.
 *
 * The best score is reset to 0 first, so the other three globals keep
 * their previous values unless a candidate replaces it. Nothing is
 * scored when the unit has no weapon equipped
 * (fd2_find_equipped_item_by_kind gives EQUIPPED_SLOT_NONE).
 *
 * Move tiles: the opposing units' tiles are marked
 * (fd2_mark_opposing_unit_tiles), then a range fill from the unit's tile
 * spends at most move_range over the movement cost row of the unit's
 * job, or of JOB_DRAGON_KNIGHT for a flying unit
 * (fd2_check_char_is_flying), and the tiles of the other units are
 * taken out (fd2_mark_char_occupant_tiles_for_team).
 *
 * Targets of one move tile: the units within the weapon's range around
 * the tile (range_max as the range, range_min as the excluded inner
 * radius) that pass the team filter.
 *
 * Score of one target: the estimated damage is the unit's AP minus the
 * target's DP. The terrain AP/DP modifier percentages
 * (data_fd2_battle_tile_attr_ap_modifier_table, _dp_) are added to the
 * unit's AP and DP for the terrain of the move tile, and to the target's
 * AP and DP for the terrain of its own tile, only when that unit IS
 * flying: the opposite of the damage formula
 * (fd2_execute_attack_damage_calculation), where flying units get no
 * terrain modifier. Score class 0 for an estimate at or below
 * AI_PHYSICAL_NEGLIGIBLE_DAMAGE, otherwise AI_SCORE_PHYSICAL_HIT; an
 * estimate above the target's current HP is doubled and gives
 * AI_SCORE_PHYSICAL_KO. Then, when the target could strike back at the
 * move tile (fd2_check_can_default_attack_target gives 1), the unit's
 * effective DP minus the target's effective AP is added to the
 * estimate, and the estimate is multiplied by 3/2 (truncated toward 0)
 * when the target is 索爾. A class above the best (signed) replaces
 * it; an equal class replaces it when the estimate is above that of the
 * best (signed), so the earliest of equal candidates wins.
 *
 * The four result globals keep the values of the previous evaluation
 * until a candidate replaces them. In the AI_CLASS_SCORED_ACTION path of
 * fd2_enemy_turn_action_dispatcher, fd2_execute_ai_offensive_spell
 * (0x13E1C) runs before this function (0x13E26) and passes
 * data_fd2_battle_ai_best_physical_target_idx to the drop processing
 * (0x15452): it gets the target of an earlier evaluation.
 *
 * Returns 0.
 * ---------------------------------------------------------------- */
int fd2_ai_score_physical_attack(uint32 caster_idx, uint32 team)
{
    const runtime_char *caster;
    const runtime_char *target;
    tile_info tile;
    int caster_ap;
    int caster_dp;
    int effective_ap;
    int effective_dp;
    uint32 range_min;
    uint32 range_max;
    uint32 move_range;
    uint32 caster_x;
    uint32 caster_y;
    uint8 *move_cost_row;
    void *unused_buf;
    tile_pos *move_tiles;
    uint8 *target_idx_array;
    uint32 team_filter;
    uint32 slot;
    int item_id;
    const item_effect *weapon;
    int n_move_tiles;
    int n_targets;
    int tile_idx;
    int target_i;
    uint32 move_x;
    uint32 move_y;
    uint32 target_idx;
    int target_ap;
    int target_dp;
    int damage;
    int score;
    int best_damage;

    best_damage = 0;
    team_filter = TEAM_FILTER_ENEMY;
    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    caster_ap = caster->ap;
    caster_dp = caster->dp;
    data_fd2_battle_ai_best_physical_score = 0;

    slot = fd2_find_equipped_item_by_kind(caster_idx, EQUIP_CLASS_WEAPON);
    if (slot == EQUIPPED_SLOT_NONE) {
        return 0;
    }

    item_id = fd2_get_inventory_slot_item_id(caster_idx, (int)slot);
    weapon = fd2_get_item_effect_entry(item_id);
    range_min = weapon->range_min;
    range_max = weapon->range_max;
    move_range = caster->move_range;
    caster_x = caster->pos_x;
    caster_y = caster->pos_y;

    if (fd2_check_char_is_flying(caster_idx) != 0) {
        move_cost_row = fd2_get_movement_cost_table_for_job(JOB_DRAGON_KNIGHT);
    } else {
        move_cost_row = fd2_get_movement_cost_table_for_job(caster->job_id);
    }

    /* Allocated and freed but never used (0x142F7, 0x145AB). */
    unused_buf = malloc(0x20);
    move_tiles = (tile_pos *)malloc(AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE);
    if (team == TEAM_ENEMY) {
        team_filter = TEAM_FILTER_NOT_ENEMY;
    }

    fd2_mark_opposing_unit_tiles(team);
    fd2_init_movement_range_floodfill(
        (uint32)move_cost_row, caster_x, caster_y, move_range,
        (uint32)data_fd2_battle_tile_map_ptr,
        (uint32)data_fd2_tile_attribute_flags_buffer_ptr);
    fd2_mark_char_occupant_tiles_for_team(caster_idx, team);
    n_move_tiles = fd2_collect_unmarked_tile_positions((uint32)move_tiles);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    target_idx_array = (uint8 *)malloc(TARGET_CANDIDATE_BUFFER_SIZE);

    for (tile_idx = 0; tile_idx < n_move_tiles; tile_idx++) {
        move_x = move_tiles[tile_idx].x;
        move_y = move_tiles[tile_idx].y;
        effective_ap = caster_ap;
        effective_dp = caster_dp;

        if (fd2_check_char_is_flying(caster_idx) != 0) {
            fd2_read_tile_attribute_at_pos(move_x, move_y, &tile);
            effective_ap = caster_ap
                + data_fd2_battle_tile_attr_ap_modifier_table[tile.attr.terrain_class]
                  * caster_ap / 100;
            effective_dp = caster_dp
                + data_fd2_battle_tile_attr_dp_modifier_table[tile.attr.terrain_class]
                  * caster_dp / 100;
        }

        n_targets = fd2_compute_aoe_targets(
            move_x, move_y, (uint32)target_idx_array,
            range_max, range_min, team_filter);
        fd2_battle_reset_tile_transient_state(
            (uint32)data_fd2_battle_tile_map_ptr);
        if (n_targets == 0) {
            continue;
        }

        for (target_i = 0; target_i < n_targets; target_i++) {
            target_idx = target_idx_array[target_i];
            target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
            target_ap = target->ap;
            target_dp = target->dp;

            if (fd2_check_char_is_flying(target_idx) != 0) {
                fd2_read_tile_attribute_at_pos(target->pos_x, target->pos_y,
                                               &tile);
                target_ap += data_fd2_battle_tile_attr_ap_modifier_table[tile.attr.terrain_class]
                             * target_ap / 100;
                target_dp += data_fd2_battle_tile_attr_dp_modifier_table[tile.attr.terrain_class]
                             * target_dp / 100;
            }

            damage = effective_ap - target_dp;
            /* Branch order as in the original: the JLE at 0x1458F jumps
             * to the score-0 side. */
            if (damage > AI_PHYSICAL_NEGLIGIBLE_DAMAGE) {
                score = AI_SCORE_PHYSICAL_HIT;
            } else {
                score = 0;
            }
            if (damage > target->hp_current) {
                damage *= 2;
                score = AI_SCORE_PHYSICAL_KO;
            }
            if (fd2_check_can_default_attack_target(target_idx, move_x,
                                                    move_y) == 1) {
                damage += effective_dp - target_ap;
            }
            if (target->char_id == CHAR_SOL) {
                damage = damage * 3 / 2;
            }
            if (score > data_fd2_battle_ai_best_physical_score
                || (score == data_fd2_battle_ai_best_physical_score
                    && damage > best_damage)) {
                best_damage = damage;
                data_fd2_battle_ai_best_physical_target_x = move_x;
                data_fd2_battle_ai_best_physical_target_y = move_y;
                data_fd2_battle_ai_best_physical_target_idx = target_idx;
                data_fd2_battle_ai_best_physical_score = score;
            }
        }
    }

    free(target_idx_array);
    free(unused_buf);
    free(move_tiles);
    return 0;
}

/* ----------------------------------------------------------------
 * Battle AI scratch state (zero-initialized BSS scalars).
 * fd2_ai_score_offensive_spell @ 0x1598A resets this to 0 at the start
 * of each evaluation pass, then accumulates the best offensive spell
 * candidate. Read by attack/turn dispatchers (compared signed).
 * ---------------------------------------------------------------- */

/* 0x53C23: best offensive-spell candidate score (signed max accumulator) */
int32 data_fd2_battle_ai_best_spell_score;

/* 0x53C27: best offensive-spell target tile X (zero-extended tile coord; full dword store @0x15AFF) */
uint32 data_fd2_battle_ai_best_spell_target_x;

/* 0x53C2B: best offensive-spell target tile Y (zero-extended tile coord; full dword store @0x15B08) */
uint32 data_fd2_battle_ai_best_spell_target_y;

/* 0x53C2F: chosen offensive-spell id (zero-extended spell id 0x00-0x23; full dword store @0x15B12;
            readers compare signed against 0xB/10 and index the spell handler table) */
int32 data_fd2_battle_ai_best_spell_id;

/* ----------------------------------------------------------------
 * Battle AI scratch state for offensive ITEM use (zero-initialized BSS scalars).
 * fd2_ai_score_item_use @ 0x1568F resets the score to 0 at the start of each
 * evaluation pass, then keeps the best item candidate. Read by attack/turn
 * dispatchers (compared signed against the spell/physical scores and 0x6).
 * ---------------------------------------------------------------- */

/* 0x53C33: best item candidate score (signed max accumulator).
            Writer @0x1568F (init 0) and @0x15808 (store best); attack dispatch
            @0x14F74.. compares it as a full signed dword against 0x6 and the
            sibling spell/physical scores. Item-use analogue of
            data_fd2_battle_ai_best_spell_score @0x53C23. */
int32 data_fd2_battle_ai_best_item_score;

/* 0x53C3F: best item candidate inventory slot index (zero-init BSS scalar).
            Writer @0x15823 stores the winning loop counter slot_iter as a full
            dword (MOV [0x53C3F],EAX) when a candidate beats the running best
            score; fd2_execute_ai_item_use reads it @0x1507C (passed to
            fd2_get_inventory_slot_item_id) and @0x152E9 (passed to
            fd2_apply_use_effect_dispatch) as the selected slot. Unsigned slot
            index. Item-use analogue of data_fd2_battle_ai_best_spell_slot. */
uint32 data_fd2_battle_ai_best_item_slot;

/* 0x53C43: best physical-attack target tile X coordinate (zero-init BSS scalar).
            Writer @0x144DD stores candidate_x as a full dword (MOV [0x53C43],EAX)
            when a candidate beats the running best score; fd2_execute_ai_physical_attack
            reads it @0x154C0 (PUSH dword [0x53C43]) and passes it to
            fd2_ai_walk_to_target_tile. Unsigned tile coordinate (byte value
            zero-extended into the dword slot). First member of the
            ai_best_physical_* result group (X @0x53C43, Y @0x53C47,
            idx @0x53C4B, score @0x53C4F). */
uint32 data_fd2_battle_ai_best_physical_target_x;

/* 0x53C47: best physical-attack target tile Y coordinate (zero-init BSS scalar).
            Writer @0x144E6 stores candidate_y as a full dword (MOV [0x53C47],EAX)
            when a candidate beats the running best score; fd2_execute_ai_physical_attack
            reads it @0x154BA (PUSH dword [0x53C47]) and passes it to
            fd2_ai_walk_to_target_tile. Unsigned tile coordinate (byte value
            zero-extended into the dword slot). Second member of the
            ai_best_physical_* result group (X @0x53C43, Y @0x53C47,
            idx @0x53C4B, score @0x53C4F). */
uint32 data_fd2_battle_ai_best_physical_target_y;

/* 0x53C4B: best physical-attack target runtime_char index (zero-init BSS scalar).
            Writer @0x144EF stores target_idx as a full dword (MOV [0x53C4B],EAX)
            when a candidate beats the running best score; the source value is the
            byte target-id zero-extended into the dword, so it is an unsigned index.
            fd2_execute_ai_physical_attack reads it as a full dword many times
            (PUSH dword [0x53C4B] @0x154D8/0x154E6/0x15522/.../0x15664) and passes
            it as the runtime_char index of the chosen target to the attack /
            animation / counter routines; runtime_char address is computed as
            idx*0x50 + data_fd2_battle_runtime_char_array_ptr. Third member of the
            ai_best_physical_* result group (X @0x53C43, Y @0x53C47,
            idx @0x53C4B, score @0x53C4F). */
uint32 data_fd2_battle_ai_best_physical_target_idx;

/* 0x53C4F: best physical-attack candidate score / priority class (zero-init BSS scalar).
            fd2_ai_score_physical_attack @0x14237 resets it to 0 at entry
            (MOV dword [0x53C4F],0x0 @0x1427E), then stores the winning score class
            score_class as a full dword (MOV [0x53C4F],EDI @0x144F4) when a candidate
            beats the running best (CMP EDI,[0x53C4F]; JG @0x144C5 -- signed compare).
            Values are the priority classes 0 (negligible) / 8 (normal hit) /
            0x12 (kill shot). fd2_attack_action_dispatch @0x14F62 reads it as a full
            dword and compares it signed against 0x6 and the sibling spell/physical
            scores to pick the winning action. Signed score accumulator, same shape
            as data_fd2_battle_ai_best_spell_score @0x53C23 and
            data_fd2_battle_ai_best_item_score @0x53C33. Fourth and last member of the
            ai_best_physical_* result group (X @0x53C43, Y @0x53C47,
            idx @0x53C4B, score @0x53C4F). */
int32 data_fd2_battle_ai_best_physical_score;

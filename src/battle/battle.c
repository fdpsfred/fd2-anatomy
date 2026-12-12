/*
 * battle.c — Battle system core: damage pipeline, stat calc, heal/XP
 *
 * Functions emitted from Ghidra decompilation + assembly verification.
 * Strict semantic preservation — logic matches original binary.
 *
 * KNOWN DECOMPILER BUG: Ghidra loses EAX tracking after CALL instructions.
 * Every fd2_advance_rng_state() call site was verified against assembly
 * to ensure the RNG return value is correctly used.
 */

#include "fd2.h"
#include <stdlib.h>

/* ----------------------------------------------------------------
 * fd2_advance_rng_state @ 0x4E893
 *
 * LFSR-style RNG: seed = ROL16(seed + 0x9014, 3).
 * Returns new seed in EAX (callers use return value).
 * ---------------------------------------------------------------- */
uint32 fd2_advance_rng_state(void)
{
    uint16 seed;
    seed = data_fd2_shared_rng_seed;
    seed = seed + 0x9014u;
    seed = (seed << 3) | (seed >> 13);
    data_fd2_shared_rng_seed = seed;
    return (uint32)seed;
}

/* ----------------------------------------------------------------
 * fd2_deduct_caster_mp @ 0x1CA89
 *
 * Subtracts the MP cost of spell spell_id (the mp_cost of its
 * data_fd2_battle_spell_effect_table entry) from the mp_current of
 * runtime_char[caster_idx]. The spell entry is fetched before the
 * caster's element is addressed.
 *
 * There is no lower bound: when mp_cost exceeds mp_current the
 * difference is stored modulo 0x10000. This function does not check
 * that the caster can afford the spell, and not every caller does
 * either (the teleport staff reaches fd2_cast_spell_17_teleport,
 * 0x2218A, without reading mp_current). Neither caster_idx nor
 * spell_id is range checked.
 *
 * Called by the spell handlers and cast paths (14 callers), each at its
 * own point of the cast: fd2_cast_spell_11_ap_boost before running the
 * boost, fd2_execute_offensive_full_screen_flash_spell after the
 * animations but before the damage. The spell id passed is not always
 * the handler's own: fd2_cast_spell_11_ap_boost passes
 * SPELL_MAGIC_ARMOR (0x226FE).
 * ---------------------------------------------------------------- */
void fd2_deduct_caster_mp(uint32 caster_idx, uint32 spell_id)
{
    const spell_effect *spell;
    runtime_char       *caster;
    uint32              mp;

    spell  = fd2_get_spell_effect_entry(spell_id);
    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    /* Subtracted in a 32-bit variable, as in the original (MOVZX both
       operands, SUB EBX,EDX, store BX; 0x1CAB7-0x1CAC1); `-=` directly on
       the field compiles to a 16-bit SUB on memory. */
    mp = caster->mp_current;
    mp -= spell->mp_cost;
    caster->mp_current = (uint16)mp;
}

/* ----------------------------------------------------------------
 * fd2_apply_hp_heal_and_award_xp @ 0x1C916  (3 callers)
 *
 * Apply HP heal to rc[target_idx] and accumulate heal XP.
 *   heal     = base*9/10 + (rng%100 * base)/1000   (90%..100% of base)
 *   hp_after = min(hp_max, hp_before + heal)
 * Heal XP only for player side (portrait_id < 0x4B), credited to
 * data_fd2_battle_pending_xp_credit:
 *   level_mod = target level (status_flags_block[0]); +30 if job 9..24
 *   credit += level_mod * 40 * hp_gained / hp_max  (full heal -> max XP)
 * Returns the actual heal amount (consumed by callers for the heal
 * number display via fd2_show_damage_number).
 * ---------------------------------------------------------------- */
int fd2_apply_hp_heal_and_award_xp(uint32 target_idx, uint32 base_heal)
{
    runtime_char *rc;
    uint16 hp_before;
    uint32 hp_max;
    uint32 base_heal_90;
    uint32 rng_val;
    uint32 extra_heal;
    uint32 hp_after;
    uint32 hp_gained;
    uint32 level_mod;

    rc = data_fd2_battle_runtime_char_array_ptr;
    hp_before = rc[target_idx].hp_current;
    hp_max = (uint32)rc[target_idx].hp_max;
    base_heal_90 = (int)(base_heal * 9) / 10;
    rng_val = fd2_advance_rng_state();
    extra_heal = (int)((int)(rng_val % 100) * (int)base_heal) / 1000;
    hp_after = (uint32)hp_before + base_heal_90 + extra_heal;
    if ((int)hp_max < (int)hp_after) {
        hp_after = hp_max;
    }
    hp_gained = hp_after - (uint32)rc[target_idx].hp_current;
    rc[target_idx].hp_current = (uint16)hp_after;
    level_mod = (uint32)rc[target_idx].level;
    if (((int)JOB_BASIC_LAST < rc[target_idx].job_id) && (rc[target_idx].job_id < (int)JOB_ADVANCED_END)) {
        level_mod = level_mod + ADVANCED_JOB_LEVEL_BONUS;
    }
    if (rc[target_idx].form_id < (int)UNIT_ALLY_END) {
        data_fd2_battle_pending_xp_credit =
            data_fd2_battle_pending_xp_credit +
            (int)(level_mod * 0x28 * hp_gained) / (int)hp_max;
    }
    return (int)(extra_heal + base_heal_90);
}

/* ----------------------------------------------------------------
 * fd2_apply_heal_spell_to_target @ 0x1C8ED  (1 caller)
 *
 * Returns the heal amount (EAX). The body tail-propagates the inner
 * heal fn's EAX: asm 0x1c90c CALL fd2_apply_hp_heal_and_award_xp then
 * ADD ESP,8 / POP EBX / RET (none touch EAX), so the inner return
 * (extra_heal + base_heal_90) IS this fn's return. The sole caller
 * fd2_execute_variant_b_heal_cast consumes it: @0x21b77 CALL, @0x21b86
 * PUSH EAX -> fd2_show_damage_number(heal_amount, 0x69, target_id).
 * ---------------------------------------------------------------- */
int fd2_apply_heal_spell_to_target(uint32 target_idx, uint32 spell_id)
{
    const spell_effect *spell_entry;
    spell_entry = fd2_get_spell_effect_entry(spell_id);
    return fd2_apply_hp_heal_and_award_xp(target_idx,
                                          (uint32)(int)*(const int16 *)&spell_entry->damage);
}

/* ----------------------------------------------------------------
 * fd2_apply_damage_and_award_xp @ 0x1C81F  (3 callers)
 *
 * Deal one hit of damage to a battle unit and credit the EXP it earns.
 *
 *   target_idx   slot index into data_fd2_battle_runtime_char_array_ptr
 *                (the unit taking the damage).
 *   base_damage  damage before the random spread.
 *
 * The damage dealt is base_damage * 9 / 10 plus
 * (rng % 100) * base_damage / 1000, i.e. 90% to 99.9% of base_damage
 * (all divisions signed, truncating toward zero; one RNG draw).
 * hp_current loses that much and stops at 0.
 *
 * Only a unit built from enemy_data (form_id at or above UNIT_ID_BASE)
 * gives EXP: its enemy_data.exp_per_level times its level when the hit
 * brings it down to 0 HP, otherwise that value times the damage dealt
 * over hp_max (signed). The EXP is added to
 * data_fd2_battle_pending_xp_credit.
 *
 * Returns the damage dealt (before HP is floored at 0).
 * ---------------------------------------------------------------- */
int fd2_apply_damage_and_award_xp(uint32 target_idx, uint32 base_damage)
{
    runtime_char *target;
    int hp;
    int hp_max;
    int min_damage;
    int damage;
    const enemy_data *enemy_entry;

    target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
    hp = target->hp_current;
    hp_max = target->hp_max;
    /* The 90% part and the total are two variables, as in the original
       (0x1C867, 0x1C895: both kept in EBP, HP in EDI); writing
       damage = ...; damage += ...; keeps HP on the stack instead. */
    min_damage = (int)(base_damage * 9) / 10;
    damage = min_damage + (int)fd2_advance_rng_state() % 100 * (int)base_damage / 1000;

    hp -= damage;
    if (hp < 0) {
        hp = 0;
    }
    target->hp_current = (uint16)hp;

    if (target->form_id >= (int)UNIT_ID_BASE) {
        enemy_entry = fd2_get_enemy_data_entry(target->form_id - (int)UNIT_ID_BASE);
        /* base_damage is not read again; the original keeps the EXP in its
           stack slot (0x1C8C7, 0x1C8DA, 0x1C8DE). */
        base_damage = enemy_entry->exp_per_level * target->level;
        if (hp != 0) {
            base_damage = (int)base_damage * damage / hp_max;
        }
        data_fd2_battle_pending_xp_credit += (int)base_damage;
    }
    return damage;
}

/* ----------------------------------------------------------------
 * fd2_calc_magic_damage @ 0x1C75E  (8 callers)
 *
 * Resolve one spell hit on one target and apply the damage.
 *
 *   target_idx  slot index into data_fd2_battle_runtime_char_array_ptr
 *               (the defender; the caster is not involved here).
 *   spell_id    spell whose spell_effect entry supplies the power and
 *               the hit rate.
 *
 * Steps, in the original's order:
 *   1. Base damage = spell power (spell_effect.damage, read signed)
 *      times the defender job's entry in
 *      data_fd2_battle_job_magic_resist_table (index job_id - 1), then
 *      signed-divided by 10 (the table is in tenths of full damage).
 *   2. Only the three earth spells SPELL_STONE_BREAK..SPELL_FISSURE
 *      (碎岩術, 地震術, 裂地術) ask fd2_check_char_is_flying first;
 *      a flying defender takes nothing and no RNG draw is made.
 *   3. One RNG draw: the hit lands when (rng % 100) < hit_rate (signed).
 *   4. On a hit, fd2_apply_damage_and_award_xp randomises the base
 *      damage (90%..99.9%), lowers HP and credits kill XP.
 *
 * Returns the damage actually applied, or 0 when an earth spell targets
 * a flying defender or the hit misses (callers show "miss" for 0).
 *
 * The original copies the whole resist table into a local array and
 * indexes the copy; this reads the global table directly. The two agree
 * for every job_id a unit can hold: the only field stores of
 * runtime_char.job_id copy it from the character base table (0x10E84,
 * 0x113B7), the enemy data table (0x10DDE) or the class promotion
 * table (0x31573), and none of those tables holds JOB_DRAGON (0), so
 * index -1 is never formed. Jobs JOB_BLANK and JOB_UNKNOWN_1C do occur
 * and read the table's last two entries.
 * ---------------------------------------------------------------- */
int fd2_calc_magic_damage(uint32 target_idx, uint32 spell_id)
{
    uint8 job_id;
    const spell_effect *spell_entry;
    int16 spell_power;
    int32 job_damage_tenths;
    int base_damage;
    uint32 hit_rate;
    uint32 roll;
    int is_flying;

    job_id = data_fd2_battle_runtime_char_array_ptr[target_idx].job_id;
    spell_entry = fd2_get_spell_effect_entry(spell_id);
    spell_power = *(const int16 *)&spell_entry->damage;
    job_damage_tenths = data_fd2_battle_job_magic_resist_table[(uint32)job_id - 1];
    base_damage = (int)((int)spell_power * (int)job_damage_tenths) / 10;
    hit_rate = (uint32)spell_entry->hit_rate;

    /* Signed range test: spell_id in SPELL_STONE_BREAK..SPELL_FISSURE. */
    if (((int)spell_id > (int)SPELL_DEATH_CURSE) && ((int)spell_id < (int)SPELL_HEAL)) {
        is_flying = fd2_check_char_is_flying(target_idx);
        if (is_flying != 0) {
            return 0;
        }
    }

    roll = fd2_advance_rng_state();
    if ((int)(roll % 100) >= (int)hit_rate) {
        return 0;
    }

    return fd2_apply_damage_and_award_xp(target_idx, (uint32)base_damage);
}

/* ----------------------------------------------------------------
 * fd2_face_char_toward_target @ 0x1F04A  (6 callers)
 *
 * Turn a battle unit to face another one.
 *
 *   actor_idx   slot index (data_fd2_battle_runtime_char_array_ptr)
 *               of the unit whose facing is set.
 *   target_idx  slot index of the unit to face; only its position
 *               is read.
 *
 * The axis with the larger distance wins: when the column distance
 * is larger the actor faces left or right, otherwise (including
 * equal distances) up or down.  On the chosen axis it faces left or
 * up only when the target is strictly on that side, so a target on
 * the same tile gives FACING_DOWN.
 * ---------------------------------------------------------------- */
void fd2_face_char_toward_target(uint32 actor_idx, uint32 target_idx)
{
    runtime_char *actor;
    runtime_char *target;
    int dist_x;
    int dist_y;

    actor = &data_fd2_battle_runtime_char_array_ptr[actor_idx];
    target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
    dist_x = abs(actor->pos_x - target->pos_x);
    dist_y = abs(actor->pos_y - target->pos_y);
    /* original 0x1F0A2-0x1F0DB: one store and return per direction */
    if (dist_x > dist_y) {
        if (actor->pos_x > target->pos_x) {
            actor->facing = FACING_LEFT;
        } else {
            actor->facing = FACING_RIGHT;
        }
    } else {
        if (actor->pos_y > target->pos_y) {
            actor->facing = FACING_UP;
        } else {
            actor->facing = FACING_DOWN;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_check_char_is_flying @ 0x1F183  (17 callers)
 *
 * Tell whether a battle unit is a flying unit, i.e. one that the
 * terrain under it does not affect.
 *
 *   char_idx  slot index into data_fd2_battle_runtime_char_array_ptr.
 *
 * Returns 1 when the unit's job is JOB_DRAGON_KNIGHT (龍騎士) or its
 * race is RACE_DRAGONKIN (龍人) or RACE_DEMON (魔族), and 0 otherwise.
 * 達克塞 (form_id CHAR_DAKSE) is excluded before the other tests and
 * always gives 0.
 *
 * Only these three fields are read; no status field is involved.
 * "Flying" is inferred from what the callers do with the result: a
 * flying unit moves with the movement cost table of JOB_DRAGON_KNIGHT
 * whatever its own job is, gets no terrain AP/DP modifier in the
 * damage formulas, takes nothing from the three earth spells (碎岩術,
 * 地震術, 裂地術), is skipped by fd2_redraw_terrain_tiles_under_chars,
 * and has its own footstep sound.
 * ---------------------------------------------------------------- */
int fd2_check_char_is_flying(uint32 char_idx)
{
    runtime_char *unit;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    if (unit->form_id != CHAR_DAKSE
        && (unit->job_id == JOB_DRAGON_KNIGHT
            || unit->race_id == RACE_DRAGONKIN
            || unit->race_id == RACE_DEMON)) {
        return 1;
    }
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_calculate_combat_hit_outcome @ 0x29F72  (1 caller)
 *
 * Pre-compute a single combat hit outcome into a 6-element uint
 * struct for fd2_execute_combat_hit_cinematic to play out frame by
 * frame. Same damage/hit/crit formula as
 * fd2_execute_attack_damage_calculation but pure pre-compute: it
 * does NOT write back defender HP (the cinematic applies damage
 * progressively).
 * Output[0..5]: [miss, crit, poison, reserved, double_hit, damage].
 *
 * Stat reads from runtime_char[attacker/defender]; adds per-side
 * terrain AP/DP % bonus unless the unit has terrain immunity.
 * Weapon class (item_effect.special_type) branches: 4=extra crit chance,
 * 3=double strike, 2=poison roll. Poison is applied on its own
 * chance roll (rand%100 < special_chance) BEFORE the hit/miss
 * roll, so it can land even on a miss: writes poison kind 2..5 into
 * defender.status_flags_block[4] (+0x25) and sets output[2].
 * When a player (team 2) hits an enemy unit (portrait >= 0x44),
 * accumulates pending XP into data_fd2_battle_pending_xp_credit
 * from the enemy's exp_reward, scaled down on a non-kill.
 * ---------------------------------------------------------------- */
void fd2_calculate_combat_hit_outcome(uint32 attacker_idx,
                                       uint32 defender_idx,
                                       combat_hit_outcome *outcome)
{
    uint8 *pAttacker;
    uint8 *pDefender;
    uint32 atk_ap;
    uint32 def_dp;
    uint32 def_hp_after;
    uint32 def_hp_max;
    uint32 atk_hit;
    uint32 def_evade;
    uint32 atk_job_idx;
    uint8 atk_level;
    uint8 def_level;
    uint32 weapon_slot;
    uint8 wpn_item_id;
    const item_effect *weapon_entry;
    uint8 weapon_class;
    uint32 wpn_special_chance;
    uint32 crit_total;
    uint32 damage;
    uint32 jitter_range;
    uint32 rng_val;
    uint8 tile_attr_buf[8];
    uint8 tile_id;
    const enemy_data *enemy_entry;

    damage = 0;
    outcome->miss_flag = 1;
    outcome->crit_flag = 0;
    outcome->poison_applied = 0;
    outcome->reserved_0c = 0;
    outcome->double_hit_flag = 0;
    outcome->damage_value = 0;

    pAttacker = (uint8 *)&data_fd2_battle_runtime_char_array_ptr[
                              attacker_idx];
    pDefender = (uint8 *)&data_fd2_battle_runtime_char_array_ptr[
                              defender_idx];
    atk_ap = (uint32)*(uint16 *)(pAttacker + 0x48);
    def_dp = (uint32)*(uint16 *)(pDefender + 0x4A);
    def_hp_after = (uint32)*(uint16 *)(pDefender + 0x40);
    def_hp_max = (uint32)*(uint16 *)(pDefender + 0x42);
    atk_hit = (uint32)*(uint16 *)(pAttacker + 0x4C);
    def_evade = (uint32)*(uint16 *)(pDefender + 0x4E);
    atk_job_idx = (uint32)pAttacker[0x20] - 1;
    atk_level = pAttacker[0x21];
    def_level = pDefender[0x21];

    weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);
    wpn_item_id = fd2_get_inventory_slot_item_id(
                      attacker_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry((uint32)wpn_item_id);
    weapon_class = weapon_entry->special_type;
    wpn_special_chance = (uint32)weapon_entry->special_chance;

    if (fd2_check_char_is_flying(attacker_idx) == 0) {
        fd2_read_tile_attribute_at_pos(
            (uint32)pAttacker[0], (uint32)pAttacker[1],
            (tile_info *)tile_attr_buf);
        tile_id = tile_attr_buf[5];
        atk_ap = atk_ap +
            (int)(data_fd2_battle_tile_attr_ap_modifier_table[tile_id]
                  * atk_ap) / 100;
    }
    if (fd2_check_char_is_flying(defender_idx) == 0) {
        fd2_read_tile_attribute_at_pos(
            (uint32)pDefender[0], (uint32)pDefender[1],
            (tile_info *)tile_attr_buf);
        tile_id = tile_attr_buf[5];
        def_dp = def_dp +
            (int)(data_fd2_battle_tile_attr_dp_modifier_table[tile_id]
                  * def_dp) / 100;
    }

    crit_total =
        (uint32)data_fd2_battle_job_crit_rate_table[atk_job_idx];

    if (weapon_class == ITEM_SPECIAL_CRIT_BONUS) {
        crit_total = crit_total + wpn_special_chance;
    } else if (weapon_class == ITEM_SPECIAL_POISON) {
        rng_val = fd2_advance_rng_state();
        if ((int)(rng_val % 100) < (int)wpn_special_chance) {
            rng_val = fd2_advance_rng_state();
            *(uint8 *)(pDefender + 0x25) =
                (uint8)((int)rng_val % (int)WEAPON_POISON_TURNS_SPREAD) + WEAPON_POISON_TURNS_MIN;
            outcome->poison_applied = 1;
        }
    } else if (weapon_class == ITEM_SPECIAL_DOUBLE_ATTACK) {
        outcome->double_hit_flag = 1;
    }

    rng_val = fd2_advance_rng_state();
    if ((int)(rng_val % 100)
        < (int)atk_hit - (int)def_evade) {
        outcome->miss_flag = 0;

        rng_val = fd2_advance_rng_state();
        if ((int)(rng_val % 100) < (int)crit_total) {
            def_dp = (int)def_dp / 2;
            outcome->crit_flag = 1;
        }

        damage = (int)((int)(atk_ap - def_dp) * 9) / 10;
        if ((int)damage < 0) {
            damage = 0;
        }
        jitter_range = (int)damage / 9;
        if (jitter_range != 0) {
            rng_val = fd2_advance_rng_state();
            damage = damage + (int)rng_val % (int)jitter_range;
        }
        def_hp_after = def_hp_after - damage;
        if ((int)def_hp_after < 0) {
            def_hp_after = 0;
        }
    }

    if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > (int)UNIT_ID_BASE - 1) {
        enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - (int)UNIT_ID_BASE);
        if ((pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END)
            || pAttacker[8] == CHAR_DAKSE) {
            atk_level = atk_level + ADVANCED_JOB_LEVEL_BONUS;
        }
        data_fd2_battle_pending_xp_credit =
            ((uint32)def_level * (uint32)enemy_entry->exp_per_level)
            / (uint32)atk_level;
        if (def_hp_after != 0) {
            data_fd2_battle_pending_xp_credit =
                (int)(data_fd2_battle_pending_xp_credit * damage)
                / (int)def_hp_max;
        }
    }

    outcome->damage_value = damage;
}

/* ----------------------------------------------------------------
 * fd2_flash_char_hit_sprite @ 0x2A289
 *
 * Paint a "character takes damage" flash overlay. Routes to the
 * correct screen position based on team (enemy→lower, ally→upper).
 * Chapter 24 / char 0x11 (Sumeti) overrides to enemy position.
 * ---------------------------------------------------------------- */
void fd2_flash_char_hit_sprite(uint32 workspace_buf,
                                uint32 char_unit_id)
{
    uint32 screen_off;

    if (data_fd2_battle_runtime_char_array_ptr[char_unit_id].team
        == 0) {
        screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 0, 154);
    } else {
        screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 171, 4);
    }
    if (data_fd2_chapter_current_chapter_id == CH25
        && char_unit_id == 0x11) {
        screen_off = PIXEL_ADDR(0, SCREEN_PITCH, 0, 154);
    }
    fd2_render_mini_char_status_panel(
        workspace_buf + screen_off, SCREEN_PITCH, char_unit_id);
}

/* ----------------------------------------------------------------
 * fd2_compute_combat_bubble_screen_pos @ 0x1EC2A  (2 callers)
 *
 * Compute where the pre-attack speech bubble of one combatant is drawn
 * and store it in *out_pos (signed screen pixels). The only caller,
 * fd2_animate_combat_speech_bubbles, fills
 * data_fd2_battle_combat_speech_bubble_pos_pairs[0] for the defender
 * and [1] for the attacker when the defender can counter-attack.
 *
 * The anchor is the char's tile inside the battle view window:
 *   x = (pos_x - view_origin_x) * TILE_SIZE + 4
 *   y = (pos_y - view_origin_y) * TILE_SIZE
 *
 * The facing then picks the side, kept inside the 320x200 screen:
 *   facing down or left (< FACING_UP): bubble above the char
 *     y -= 18, or y += 5 when y - 18 would be negative
 *     x -= 0x56 when x + 0x6C > 319, otherwise x += 0x1C
 *   facing up or right (>= FACING_UP): bubble below the char
 *     y += 0x16 when y + 0x25 <= 199, otherwise y += 5
 *     x -= 0x58 when x - 0x56 >= 0, otherwise x += 0x1C
 * The left-shift test checks 0x56 but shifts by 0x58.
 * ---------------------------------------------------------------- */
void fd2_compute_combat_bubble_screen_pos(combat_bubble_pos *out_pos,
                                           uint32 char_idx)
{
    runtime_char *rc;
    int raised_y;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    out_pos->x = ((int)rc->pos_x - (int)data_fd2_battle_view_window_origin_x)
                 * TILE_SIZE + 4;
    out_pos->y = ((int)rc->pos_y - (int)data_fd2_battle_view_window_origin_y)
                 * TILE_SIZE;

    if (rc->facing < (int)FACING_UP) {
        /* Above the char; drop to y + 5 when 18 pixels up leaves the
         * screen top. */
        raised_y = out_pos->y - 0x12;
        if (raised_y < 0) {
            out_pos->y += 5;
        } else {
            out_pos->y = raised_y;
        }
        /* 0x6C = the right shift 0x1C plus 0x50 pixels of room checked
         * to its right. */
        if (out_pos->x + 0x6C > (int)SCREEN_WIDTH - 1) {
            out_pos->x -= 0x56;
            return;
        }
    } else {
        /* Below the char; 0x25 = the down shift 0x16 plus 0xF pixels
         * of room checked below it. */
        if (out_pos->y + 0x25 <= (int)SCREEN_HEIGHT - 1) {
            out_pos->y += 0x16;
        } else {
            out_pos->y += 5;
        }
        if (out_pos->x - 0x56 >= 0) {
            out_pos->x -= 0x58;
            return;
        }
    }
    /* Right of the char; shared by both branches (0x1EC9D). */
    out_pos->x += 0x1C;
}

/* ----------------------------------------------------------------
 * fd2_apply_mp_heal_and_award_xp @ 0x1C9DD  (1 caller)
 *
 * Apply MP heal to rc[target_idx] and accumulate heal XP. MP twin of
 * fd2_apply_hp_heal_and_award_xp with the same 90%..100% RNG formula:
 *   heal     = base*9/10 + (rng%100 * base)/1000
 *   mp_after = min(mp_max, mp_before + heal)
 * Heal XP only for player side (portrait_id < 0x4B), credited to
 * data_fd2_battle_pending_xp_credit:
 *   credit += level(status_flags_block[0]) * 40 * mp_gained / mp_max
 * Unlike the HP version there is NO +30 mid-tier job bonus on level.
 * Returns the actual heal amount; the sole caller
 * (fd2_apply_use_effect_dispatch effect code B "回MP") feeds it to
 * fd2_show_damage_number for the MP-restore number display.
 * ---------------------------------------------------------------- */
int fd2_apply_mp_heal_and_award_xp(uint32 target_idx, uint32 base_heal)
{
    runtime_char *rc;
    uint16 mp_before;
    uint32 mp_max;
    uint32 base_heal_90;
    uint32 rng_val;
    uint32 extra_heal;
    uint32 mp_after;
    uint32 mp_gained;

    rc = data_fd2_battle_runtime_char_array_ptr;
    mp_before = rc[target_idx].mp_current;
    mp_max = (uint32)rc[target_idx].mp_max;
    base_heal_90 = (int)(base_heal * 9) / 10;
    rng_val = fd2_advance_rng_state();
    extra_heal = (int)((int)(rng_val % 100) * (int)base_heal) / 1000;
    mp_after = (uint32)mp_before + base_heal_90 + extra_heal;
    if ((int)mp_max < (int)mp_after) {
        mp_after = mp_max;
    }
    mp_gained = mp_after - (uint32)rc[target_idx].mp_current;
    rc[target_idx].mp_current = (uint16)mp_after;
    if (rc[target_idx].form_id < (int)UNIT_ALLY_END) {
        data_fd2_battle_pending_xp_credit =
            data_fd2_battle_pending_xp_credit +
            (int)((uint32)rc[target_idx].level
                  * 0x28 * mp_gained) / (int)mp_max;
    }
    return (int)(extra_heal + base_heal_90);
}

/* ----------------------------------------------------------------
 * fd2_get_inventory_slot_item_id @ 0x1B722
 *
 * Returns the item id held in inventory slot `slot` of unit `char_idx`,
 * zero-extended to 32 bits (MOVZX at 0x1B74C; every caller uses the whole
 * of EAX). The slot's flags byte is not looked at, so an empty slot gives
 * whatever id it still holds.
 *
 * Neither index is range-checked. Callers pass the result of
 * fd2_find_equipped_item_by_kind without testing it: for
 * EQUIPPED_SLOT_NONE (-1) the byte read is the one just before the
 * inventory, runtime_char.reserved_09, which the init functions set to 0,
 * so the unit is treated as holding ITEM_SHORT_SWORD (item 0).
 * ---------------------------------------------------------------- */
int fd2_get_inventory_slot_item_id(uint32 char_idx, int slot)
{
    /* The address is built from the unit's record as a byte pointer with a
     * signed slot and kept in a local, the way the original computes it:
     * slot * 2, plus the record, plus 0xB (0x1B735-0x1B74C). */
    const uint8 *item_id =
        (const uint8 *)&data_fd2_battle_runtime_char_array_ptr[char_idx]
        + slot * (int)sizeof(inventory_slot)
        + offsetof(runtime_char, inventory) + offsetof(inventory_slot, item_id);

    return *item_id;
}

/* ----------------------------------------------------------------
 * fd2_read_tile_attribute_at_pos @ 0x12E38
 *
 * Fills *info with what the battle map holds at tile (x, y): the tile id
 * and the tile event number of the battle_tile, then a copy of the
 * tile_attribute record of that tile id (its terrain class, pickup class,
 * animation and layer flags, and battle cinematic background).
 *
 * x and y are not range-checked.
 * ---------------------------------------------------------------- */
void fd2_read_tile_attribute_at_pos(uint32 x, uint32 y, tile_info *info)
{
    const battle_tile *tile;
    const tile_attribute *attr;
    uint16 tile_id;
    uint16 tile_event;

    tile = &data_fd2_battle_tile_map_ptr->tiles[y * data_fd2_battle_map_width_tiles + x];
    tile_id = tile->tile_word & BATTLE_TILE_ID_MASK;
    tile_event = (uint8)(tile->flags & BATTLE_TILE_EVENT_MASK);  /* masked as a byte (0x12E70) */
    info->tile_id = tile_id;
    info->tile_event = tile_event;

    /* Copied one byte at a time, as the original does. */
    attr = &data_fd2_tile_attribute_flags_buffer_ptr[(int16)tile_id];
    info->attr.flags = attr->flags;
    info->attr.terrain_class = attr->terrain_class;
    info->attr.cinematic_terrain = attr->cinematic_terrain;
    info->attr.reserved_03 = attr->reserved_03;
}

/* ----------------------------------------------------------------
 * fd2_recompute_runtime_char_total_stats @ 0x1145A  (2 callers)
 *
 * Re-derive the equipment totals of one record in the party roster
 * buffer (data_fd2_shared_menu_party_roster_buffer_ptr, runtime_char
 * layout; slot_idx is not range-checked). Called when a roster record
 * is built from base and growth data and when it is saved back to its
 * template.
 *
 * ap, dp, hit and evade are base_ap, base_dp, base_dx and base_dx plus
 * the ap, dp, ht and ev of every inventory slot flagged SLOT_EQUIPPED.
 * The sums are ints truncated to 16 bits when stored; nothing clamps
 * them. Unlike fd2_recalculate_combat_stats, status buffs are not
 * applied.
 *
 * The ending (from 0x114FB: the evade store and the epilogue) is
 * shared with fd2_recalculate_combat_stats, which jumps into it; the
 * compiler merges the common ending of the two functions, each written
 * out in full here.
 * ---------------------------------------------------------------- */
void fd2_recompute_runtime_char_total_stats(uint32 slot_idx)
{
    runtime_char *rc;
    const inventory_slot *slot;
    const item_effect *effect;
    int slot_iter;
    int ap_total;
    int dp_total;
    int hit_total;
    int evade_total;

    rc = &((runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr)[slot_idx];
    ap_total = rc->base_ap;
    dp_total = rc->base_dp;
    evade_total = rc->base_dx;
    hit_total = evade_total;
    for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
        /* The slot address is taken whole before reading (0x114A5-0x114AA). */
        slot = (const inventory_slot *)((const uint8 *)rc + slot_iter * (int)sizeof(inventory_slot)
                                        + offsetof(runtime_char, inventory));
        if (slot->flags & (int)SLOT_EQUIPPED) {
            effect = fd2_get_item_effect_entry(slot->item_id);
            ap_total += effect->ap;
            dp_total += effect->dp;
            hit_total += effect->ht;
            evade_total += effect->ev;
        }
    }
    rc->ap = (uint16)ap_total;
    rc->dp = (uint16)dp_total;
    rc->hit = (uint16)hit_total;
    rc->evade = (uint16)evade_total;
}

/* ----------------------------------------------------------------
 * fd2_recalculate_combat_stats @ 0x1B750  (12 callers)
 *
 * Re-derive the equipment and buff totals of battle unit char_idx
 * (data_fd2_battle_runtime_char_array_ptr; not range-checked). Called
 * when a unit is set up for battle or the chapter's battle data is
 * loaded, on level-up and promotion, when a buff expires, and after
 * equipping, using, buying, selling or handing over items.
 *
 * hit and evade both start from base_dx, plus STATUS_DX_UP_BONUS while
 * status_turns[STATUS_DX_UP] is not 0; then the ap, dp, ht and ev of
 * every inventory slot flagged SLOT_EQUIPPED are added to the AP, DP,
 * hit and evade totals. While status_turns[STATUS_AP_UP] (or
 * STATUS_DP_UP) is not 0 the AP (or DP) total, equipment included, is
 * multiplied by 1.15 and truncated toward zero. The sums are ints
 * truncated to 16 bits when stored; nothing clamps them.
 *
 * The original ends with a JMP into the ending of
 * fd2_recompute_runtime_char_total_stats (0x1B838 -> 0x114FB: the
 * evade store and the epilogue); the compiler merges the common
 * ending of the two functions, each written out in full here.
 * ---------------------------------------------------------------- */
void fd2_recalculate_combat_stats(uint32 char_idx)
{
    runtime_char *rc;
    const inventory_slot *slot;
    const item_effect *effect;
    int slot_iter;
    int ap_total;
    int dp_total;
    int hit_total;
    int evade_total;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    ap_total = rc->base_ap;
    dp_total = rc->base_dp;
    evade_total = rc->base_dx;
    if (rc->status_turns[STATUS_DX_UP] != 0) {
        evade_total += STATUS_DX_UP_BONUS;
    }
    hit_total = evade_total;
    for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
        /* The slot address is taken whole before reading (0x1B7AC-0x1B7B1). */
        slot = (const inventory_slot *)((const uint8 *)rc + slot_iter * (int)sizeof(inventory_slot)
                                        + offsetof(runtime_char, inventory));
        if (slot->flags & (int)SLOT_EQUIPPED) {
            effect = fd2_get_item_effect_entry(slot->item_id);
            ap_total += effect->ap;
            dp_total += effect->dp;
            hit_total += effect->ht;
            evade_total += effect->ev;
        }
    }
    /* 1.15 is the double at 0x5018D (data_fd2_battle_stat_buff_multiplier_115),
     * shared by both multiplies. The (float) cast gives the original's
     * FILD / FMUL / __CHP / FISTP without an aligned stack frame
     * (0x1B7EF-0x1B7FE, 0x1B80A-0x1B819). The totals stay within
     * 9 * 0x8000, well below 2^24, so the cast loses nothing. */
    if (rc->status_turns[STATUS_AP_UP] != 0) {
        ap_total = (int)((float)ap_total * 1.15);
    }
    if (rc->status_turns[STATUS_DP_UP] != 0) {
        dp_total = (int)((float)dp_total * 1.15);
    }
    rc->ap = (uint16)ap_total;
    rc->dp = (uint16)dp_total;
    rc->hit = (uint16)hit_total;
    rc->evade = (uint16)evade_total;
}

/* ----------------------------------------------------------------
 * fd2_check_can_counter_attack @ 0x1F0DC  (6 callers)
 *
 * Can runtime char `defender_idx` counter-attack runtime char
 * `attacker_idx`? Returns 1 if yes, -1 otherwise.
 *
 * The defender can counter only when all of these hold:
 *   - it is not paralyzed (status_turns[STATUS_PARALYSIS] == 0);
 *   - the two units are orthogonally adjacent (Manhattan distance of
 *     their tiles == MELEE_DISTANCE);
 *   - it has an equipped weapon (fd2_find_equipped_item_by_kind with
 *     EQUIP_CLASS_WEAPON does not return EQUIPPED_SLOT_NONE);
 *   - that weapon's range_min equals MELEE_DISTANCE, i.e. the weapon
 *     reaches an adjacent tile. A range_min of 0 also fails.
 * attacker_idx serves only as the reference point of the adjacency
 * test; the status and weapon checks read the defender.
 *
 * Cf. fd2_check_can_default_attack_target, which only rejects a
 * range_min above MELEE_DISTANCE.
 * ---------------------------------------------------------------- */
int fd2_check_can_counter_attack(uint32 attacker_idx, uint32 defender_idx)
{
    runtime_char *attacker;
    runtime_char *defender;
    uint32 dx_dist;
    uint32 dy_dist;
    uint32 weapon_slot;
    int weapon_id;
    const item_effect *weapon_entry;

    attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    if (defender->status_turns[STATUS_PARALYSIS] != 0) {
        return -1;
    }
    dx_dist = abs((int)attacker->pos_x - (int)defender->pos_x);
    dy_dist = abs((int)attacker->pos_y - (int)defender->pos_y);
    if (dx_dist + dy_dist != MELEE_DISTANCE) {
        return -1;
    }
    weapon_slot = fd2_find_equipped_item_by_kind(defender_idx, EQUIP_CLASS_WEAPON);
    if (weapon_slot == EQUIPPED_SLOT_NONE) {
        return -1;
    }
    /* The item id is passed on as the int the callee returns: the
     * original pushes EAX without narrowing it (0x1F16D). */
    weapon_id = fd2_get_inventory_slot_item_id(defender_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry(weapon_id);
    if (weapon_entry->range_min != (int)MELEE_DISTANCE) {
        return -1;
    }
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_check_can_default_attack_target @ 0x1DEBE  (1 caller)
 *
 * Can runtime char `char_idx`, standing where it is, make a melee
 * attack on tile (tile_x, tile_y)? Returns 1 if yes, -1 otherwise.
 *
 * The answer is no when the char is paralyzed
 * (status_turns[STATUS_PARALYSIS] != 0), when the tile is not
 * orthogonally adjacent (Manhattan distance != MELEE_DISTANCE), when
 * the char has no equipped weapon (fd2_find_equipped_item_by_kind with
 * EQUIP_CLASS_WEAPON returns EQUIPPED_SLOT_NONE; the -1 is returned
 * as-is), or when the weapon's range_min exceeds MELEE_DISTANCE, i.e.
 * a weapon that cannot reach an adjacent tile. A range_min of 0 passes
 * (signed JG at 0x1DF4E), unlike fd2_check_can_counter_attack, which
 * requires range_min == MELEE_DISTANCE.
 *
 * The sole caller, fd2_ai_score_physical_attack, passes (target_idx,
 * cand_x, cand_y): whether the target could strike back at the
 * attacker's candidate tile. A result of 1 adds the retaliation term
 * to that candidate's score.
 * ---------------------------------------------------------------- */
int fd2_check_can_default_attack_target(uint32 char_idx,
                                         uint32 tile_x, uint32 tile_y)
{
    runtime_char *rc;
    uint32 dx_dist;
    uint32 dy_dist;
    uint32 weapon_slot;
    int weapon_id;
    const item_effect *weapon_entry;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    if (rc->status_turns[STATUS_PARALYSIS] != 0) {
        return -1;
    }
    dx_dist = abs((int)tile_x - (int)rc->pos_x);
    dy_dist = abs((int)tile_y - (int)rc->pos_y);
    if (dx_dist + dy_dist != MELEE_DISTANCE) {
        return -1;
    }
    weapon_slot = fd2_find_equipped_item_by_kind(char_idx, EQUIP_CLASS_WEAPON);
    if (weapon_slot == EQUIPPED_SLOT_NONE) {
        return -1;
    }
    weapon_id = fd2_get_inventory_slot_item_id(char_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry(weapon_id);
    if (weapon_entry->range_min > (int)MELEE_DISTANCE) {
        return -1;
    }
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_execute_attack_damage_calculation @ 0x1ECC7  (1 caller)
 *
 * CORE PHYSICAL COMBAT FORMULA. Resolves one physical hit of attacker
 * against defender: gathers stats, applies terrain modifiers, rolls
 * hit/crit/poison, computes and applies damage to defender HP, and
 * stages the kill XP credit. Returns defender's HP after the hit.
 * Sole caller: fd2_animate_combat_hit_with_hp_drain (combat animation).
 *
 * Stats (runtime_char at +offset): AP +0x48, DP +0x4A, HP_cur +0x40,
 * HP_max +0x42, attacker HIT (offensive DX) +0x4C, defender EV
 * (evade, defensive DX) +0x4E, job_id +0x20, level +0x21, team +6,
 * portrait_id +7, char_id +8, poison-duration byte +0x25.
 *
 * Step 1 - terrain: weapon = item-effect entry of the equipped weapon;
 *   weapon_class = entry->special_type (1 normal / 2 poison / 4 always-crit),
 *   weapon_elem = entry->special_chance (crit-bonus % for class 4, poison-hit %
 *   for class 2). For each side not status-immune, look up the tile at
 *   its (x,y); AP/DP += stat * pct_table[tile_attr_buf[5]] / 100, using
 *   the MV table @0x51A12 for AP and DEF table @0x51A2A for DP.
 * Step 2 - crit/poison setup: base_crit = job_crit_table[job_id-1].
 *   class 4: total_crit = base_crit + weapon_elem. class 2: roll RNG,
 *   and if rng%100 < weapon_elem, apply poison -- defender[+0x25] =
 *   rng%4 + 2 (duration 2..5, from a *second* RNG roll) + green flash.
 * Step 3 - hit roll: roll RNG; HIT iff rng%100 < (HIT - EV). On HIT set
 *   hit/miss flag = 0; roll RNG for crit: if rng%100 < total_crit, white
 *   flash and DP /= 2. damage = (AP-DP)*9/10, clamped >=0; if damage>=9,
 *   add jitter rng % (damage/9). defender HP_cur = max(0, HP_cur-damage).
 *   (MISS leaves the flag at its entry default 1 and damage 0.)
 * Step 4 - apply HP; XP credit (only when attacker.team == TEAM_PLAYER
 *   and defender is an enemy portrait >= 0x44): enemy = enemy-data entry
 *   [portrait-0x44]; mid-tier jobs (9..24) or char_id 0x1C add +0x1E to
 *   the attacker level used as divisor; pending_xp = enemy[9] * def_level
 *   / atk_level, then (if defender survived) scaled * damage / HP_max.
 *
 * NOTE: this C is the assembly-verified ground truth. The Ghidra
 * decompiler mis-folded the RNG return value into the crit variable in
 * four spots; the correct (assembly) predicates/values are: poison-hit
 * uses rng%100 < weapon_elem; poison duration is rng%4 + 2 (NOT
 * (rng/4)%4); the hit roll uses rng%100 < (HIT-EV); the crit roll uses
 * rng%100 < total_crit; and the damage jitter is rng % (damage/9). Each
 * RNG-consuming step calls fd2_advance_rng_state() exactly once.
 * ---------------------------------------------------------------- */
int fd2_execute_attack_damage_calculation(int attacker_idx, int defender_idx)
{
    runtime_char *rc_arr;
    uint8 *pAttacker;
    uint8 *pDefender;
    uint32 attacker_AP;
    uint32 defender_DP;
    uint32 defender_HP_cur;
    uint32 defender_HP_max;
    uint32 attacker_DX;
    uint32 defender_DX;
    uint32 job_id_m1;
    uint8 attacker_level;
    uint8 defender_level;
    uint32 weapon_slot;
    uint8 weapon_item_id;
    const item_effect *weapon_entry;
    uint8 weapon_class;
    uint32 weapon_elem;
    uint32 base_crit_pct;
    uint32 total_crit_pct;
    int dx_diff;
    uint32 damage;
    uint32 jitter_range;
    int immunity;
    uint8 tile_attr_buf[8];
    uint8 tile_id;
    const enemy_data *enemy_entry;
    uint32 rng_val;

    damage = 0;
    data_fd2_battle_last_hit_or_miss_flag = 1;

    rc_arr = data_fd2_battle_runtime_char_array_ptr;
    pAttacker = (uint8 *)&rc_arr[attacker_idx];
    pDefender = (uint8 *)&rc_arr[defender_idx];

    attacker_AP = (uint32)*(uint16 *)(pAttacker + 0x48);
    defender_DP = (uint32)*(uint16 *)(pDefender + 0x4a);
    defender_HP_cur = (uint32)*(uint16 *)(pDefender + 0x40);
    defender_HP_max = (uint32)*(uint16 *)(pDefender + 0x42);
    attacker_DX = (uint32)*(uint16 *)(pAttacker + 0x4c);
    defender_DX = (uint32)*(uint16 *)(pDefender + 0x4e);
    job_id_m1 = (uint32)*(uint8 *)(pAttacker + 0x20) - 1;
    attacker_level = *(uint8 *)(pAttacker + 0x21);
    defender_level = *(uint8 *)(pDefender + 0x21);

    weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);
    weapon_item_id = fd2_get_inventory_slot_item_id(attacker_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry((uint32)weapon_item_id);
    weapon_class = weapon_entry->special_type;
    weapon_elem = (uint32)weapon_entry->special_chance;

    immunity = fd2_check_char_is_flying(attacker_idx);
    if (immunity == 0) {
        fd2_read_tile_attribute_at_pos(
            (uint32)pAttacker[0], (uint32)pAttacker[1], (tile_info *)tile_attr_buf);
        tile_id = tile_attr_buf[5];
        attacker_AP = attacker_AP +
            (int)(data_fd2_battle_tile_attr_ap_modifier_table[tile_id]
                  * attacker_AP) / 100;
    }
    immunity = fd2_check_char_is_flying(defender_idx);
    if (immunity == 0) {
        fd2_read_tile_attribute_at_pos(
            (uint32)pDefender[0], (uint32)pDefender[1], (tile_info *)tile_attr_buf);
        tile_id = tile_attr_buf[5];
        defender_DP = defender_DP +
            (int)(data_fd2_battle_tile_attr_dp_modifier_table[tile_id]
                  * defender_DP) / 100;
    }

    base_crit_pct = (uint32)data_fd2_battle_job_crit_rate_table[job_id_m1];
    total_crit_pct = base_crit_pct;

    if (weapon_class == ITEM_SPECIAL_CRIT_BONUS) {
        total_crit_pct = base_crit_pct + weapon_elem;
    }
    else if (weapon_class == ITEM_SPECIAL_POISON) {
        rng_val = fd2_advance_rng_state();
        if ((int)(rng_val % 100) < (int)weapon_elem) {
            rng_val = fd2_advance_rng_state();
            *(uint8 *)(pDefender + 0x25) =
                (uint8)((int)rng_val % (int)WEAPON_POISON_TURNS_SPREAD) + WEAPON_POISON_TURNS_MIN;
            fd2_set_full_vga_palette_to_color(1, 0x20, 0);
            delay(0x14);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            delay(0x28);
            fd2_set_full_vga_palette_to_color(1, 0x20, 0);
            delay(0x14);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
        }
    }

    rng_val = fd2_advance_rng_state();
    dx_diff = (int)attacker_DX - (int)defender_DX;
    if ((int)(rng_val % 100) < dx_diff) {
        data_fd2_battle_last_hit_or_miss_flag = 0;

        rng_val = fd2_advance_rng_state();
        if ((int)(rng_val % 100) < (int)total_crit_pct) {
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
            delay(0x14);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            delay(0x28);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
            delay(0x14);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            defender_DP = (int)defender_DP / 2;
        }

        damage = (int)((int)(attacker_AP - defender_DP) * 9) / 10;
        if ((int)damage < 0) {
            damage = 0;
        }
        jitter_range = (int)damage / 9;
        if (jitter_range != 0) {
            rng_val = fd2_advance_rng_state();
            damage = damage + (int)rng_val % (int)jitter_range;
        }

        defender_HP_cur = defender_HP_cur - damage;
        if ((int)defender_HP_cur < 0) {
            defender_HP_cur = 0;
        }
    }

    *(uint16 *)(pDefender + 0x40) = (uint16)defender_HP_cur;

    if (pAttacker[6] == TEAM_PLAYER && pDefender[7] > (int)UNIT_ID_BASE - 1) {
        enemy_entry = fd2_get_enemy_data_entry(pDefender[7] - (int)UNIT_ID_BASE);
        if ((pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END)
            || pAttacker[8] == CHAR_DAKSE) {
            attacker_level = attacker_level + ADVANCED_JOB_LEVEL_BONUS;
        }
        data_fd2_battle_pending_xp_credit =
            ((uint32)enemy_entry->exp_per_level * (uint32)defender_level)
            / (uint32)attacker_level;
        if (defender_HP_cur != 0) {
            data_fd2_battle_pending_xp_credit =
                (int)(data_fd2_battle_pending_xp_credit * damage)
                / (int)defender_HP_max;
        }
    }

    return (int)defender_HP_cur;
}

/* ----------------------------------------------------------------
 * fd2_find_equipped_item_by_kind @ 0x1B83D  (8 callers)
 *
 * Find the equipped item of one equip class in the inventory of
 * runtime_char[char_idx]. A unit has at most one equipped item per
 * class, and the class follows from the item id alone: ids below
 * EQUIP_CLASS_ARMOR_FIRST_ITEM are the weapon class, ids from it on
 * the armor class.
 *
 * kind is only tested for zero: EQUIP_CLASS_WEAPON (0) looks for the
 * weapon class, any other value for the armor class. All 8 callers
 * pass EQUIP_CLASS_WEAPON, so the armor search never runs.
 *
 * Returns the index of the first inventory slot whose flags have
 * SLOT_EQUIPPED set and whose item_id is of the requested class, or
 * EQUIPPED_SLOT_NONE when none of the INVENTORY_SLOT_COUNT slots
 * matches. The flags are tested for SLOT_EQUIPPED only: SLOT_EMPTY is
 * not looked at.
 *
 * EQUIPPED_SLOT_NONE is not a slot index: a caller that passes it on
 * to fd2_get_inventory_slot_item_id unchecked gets the byte before the
 * inventory (runtime_char.reserved_09) as the item id.
 * ---------------------------------------------------------------- */
uint32 fd2_find_equipped_item_by_kind(uint32 char_idx, uint32 /* enum equip_class */ kind)
{
    runtime_char *rc;
    inventory_slot *slot;
    int slot_idx;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    for (slot_idx = 0; slot_idx < (int)INVENTORY_SLOT_COUNT; slot_idx++) {
        /* 0x1B86D-0x1B872: the slot offset is added to the record before the
         * offset of the inventory member. */
        slot = (inventory_slot *)((uint8 *)rc + slot_idx * sizeof(inventory_slot)
                                  + offsetof(runtime_char, inventory));
        if (!(slot->flags & (int)SLOT_EQUIPPED)) {
            continue;
        }
        if ((kind == 0 && slot->item_id < EQUIP_CLASS_ARMOR_FIRST_ITEM)
            || (kind != 0 && slot->item_id >= EQUIP_CLASS_ARMOR_FIRST_ITEM)) {
            return slot_idx;
        }
    }
    return EQUIPPED_SLOT_NONE;
}

/* ----------------------------------------------------------------
 * fd2_check_char_is_dead @ 0x3453E  (33 callers)
 *
 * Report whether the unit in battlefield slot char_idx is dead: returns
 * the CHARFLAG_DEAD bit of its runtime_char.flags, 0 (alive) or 1 (dead).
 *
 * char_idx is a position in the battlefield runtime_char array (the one
 * data_fd2_battle_runtime_char_array_ptr points to), not a char_id: the
 * chapter scripts pass slot numbers that follow the deployment order of
 * the chapter's battle data. Counterpart of fd2_mark_char_as_dead.
 * ---------------------------------------------------------------- */
int fd2_check_char_is_dead(uint32 char_idx)
{
    /* (int): byte AND AL,1 then MOVZX, as at 0x3455F-0x34564 */
    return data_fd2_battle_runtime_char_array_ptr[char_idx].flags
         & (int)CHARFLAG_DEAD;
}

/* ----------------------------------------------------------------
 * Battle global data
 * ---------------------------------------------------------------- */

/*
 * data_fd2_battle_last_hit_or_miss_flag @ 0x53C6B
 *
 * Last physical-attack hit/miss result flag. Encoding: 0 = HIT, 1 = MISS.
 * Written by fd2_execute_attack_damage_calculation (set to 1 = MISS at
 * entry, then 0 = HIT when the hit roll succeeds), read by
 * fd2_animate_attack_hit_sequence to force the miss "whoosh" SFX and to
 * suppress the attack pose on a miss. Runtime state: always written before
 * read, so zero-initialized (the static value carries no semantics).
 * Accessed as a single byte (MOV/CMP byte ptr, MOVZX => unsigned).
 */
uint8 data_fd2_battle_last_hit_or_miss_flag;

/*
 * data_fd2_shared_rng_seed @ 0x627B8 (.object3)
 *
 * Shared 16-bit pseudorandom number generator state. The sole accessor
 * fd2_advance_rng_state reads it, applies seed = ROL16(seed + 0x9014, 3),
 * and writes it back (read-modify-write in place). No other code reads or
 * writes this address, so there is no explicit initializer: the seed starts
 * at the C default of 0, and the first advance yields ROL16(0x9014, 3) =
 * 0x80A4. Hence zero-initialized (BSS) runtime state.
 * Accessed as a whole 16-bit word (MOV AX,[..] / MOV [..],AX => unsigned).
 */
uint16 data_fd2_shared_rng_seed;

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
 * Battle global data
 *
 * Defined ahead of the functions: the inline assembly of
 * fd2_advance_rng_state names data_fd2_shared_rng_seed, and WPP386
 * rejects a definition that follows such a use (E042).
 * ---------------------------------------------------------------- */

/* data_fd2_battle_last_hit_or_miss_flag @ 0x53C6B
 *
 * Result of the last fd2_execute_attack_damage_calculation: 0 = hit, 1 = miss. That
 * function sets 1 on entry and 0 when the hit roll succeeds (0x1ECDA, 0x1EEDD).
 *
 * fd2_animate_attack_hit_sequence, which runs after it, plays the miss sound instead of
 * the weapon's on a miss and flashes the defender only on a hit. */
uint8 data_fd2_battle_last_hit_or_miss_flag;

/* data_fd2_shared_rng_seed @ 0x627B8
 *
 * State of the pseudorandom generator all random rolls of the game share. Only
 * fd2_advance_rng_state touches it: seed = ROL16(seed + 0x9014, 3), and the new seed is
 * the random number.
 *
 * It starts at 0; main then advances it rand() % 0x100 times (0x25D90-0x25DAF). Any
 * 16-bit value is a valid state. */
uint16 data_fd2_shared_rng_seed;

/* ----------------------------------------------------------------
 * fd2_advance_rng_state @ 0x4E893 (23 callers)
 *
 * Advances the game's shared pseudorandom generator and returns the
 * new state. The state is the 16-bit data_fd2_shared_rng_seed; one
 * step is seed = ROL16(seed + 0x9014, 3): a 16-bit add of the constant
 * 0x9014 followed by a 16-bit rotate left by 3 (an add-and-rotate
 * generator, not a linear feedback shift register). The new seed is
 * stored back and returned. Every random roll in the game (hit,
 * critical hit, damage spread, status turns, stat gains, animation
 * variety, portrait blinking) is one call; the same step, started
 * from 0xA5 in a register instead of this global, is the keystream
 * of fd2_save_crypt_buffer.
 *
 * Every 16-bit seed is valid input. The add wraps modulo 0x10000
 * (ADD AX,0x9014 at 0x4E89B) and the rotate keeps all 16 bits, so a
 * step is a bijection on the 65536 seeds. EAX is cleared before the
 * 16-bit load (0x4E893), so the return value is always 0..0xFFFF;
 * the callers' signed IDIV of it (for example 0x2D89B-0x2D89E) gives
 * the same result as an unsigned division.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the
 * XOR EAX,EAX before the 16-bit load and the rotate written as three
 * ROL AX,1 (0x4E89F, 0x4E8A2, 0x4E8A5) instead of one ROL AX,3 are not
 * what WPP386 9.5a produces from C. The default build keeps the whole
 * body as #pragma aux inline assembly that executes the original's
 * instructions one for one, with no stack probe; the portable C
 * version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. The body changes only EAX; the declaration in
 * battle.h (#pragma aux ... modify [eax ebx ecx edx]) is the one every
 * hand-written function called from C carries.
 *
 * Args: none.
 * Returns: the new seed, zero-extended to 32 bits.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint32 fd2_advance_rng_state(void)
{
    uint16 seed;

    seed = data_fd2_shared_rng_seed;
    seed = (uint16)(seed + 0x9014u);
    seed = (uint16)((seed << 3) | (seed >> 13));
    data_fd2_shared_rng_seed = seed;
    return (uint32)seed;
}
#else
extern uint32 fd2_advance_rng_state_body(void);
#pragma aux fd2_advance_rng_state_body = \
    "xor eax,eax" \
    "mov ax,data_fd2_shared_rng_seed" \
    "add ax,9014h" \
    "rol ax,1" \
    "rol ax,1" \
    "rol ax,1" \
    "mov data_fd2_shared_rng_seed,ax" \
    value [eax] \
    modify [eax];

#pragma off (check_stack)
uint32 fd2_advance_rng_state(void)
{
    return fd2_advance_rng_state_body();
}
#pragma on (check_stack)
#endif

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
 * either (傳送法杖 reaches fd2_cast_spell_17_teleport,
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
 * Restore HP to runtime_char[target_idx] and add the EXP the healer earns
 * for it to data_fd2_battle_pending_xp_credit.
 *
 * The amount is 90% of base_heal plus a random 0..9.9% of it, all in
 * signed integer division (one fd2_advance_rng_state draw):
 *   amount = base_heal * 9 / 10 + (rng % 100) * base_heal / 1000
 * HP becomes min(hp_current + amount, hp_max) (signed compare).
 *
 * The EXP is level * 40 scaled by the share of hp_max actually restored,
 * so a full heal of an empty unit earns level * 40. level is the target's
 * level, plus ADVANCED_JOB_LEVEL_BONUS when its job is an advanced job
 * (above JOB_BASIC_LAST and below JOB_ADVANCED_END). The EXP is credited
 * only when the target's form_id is below UNIT_ALLY_END; the level and
 * job are read either way.
 *
 * Returns the amount before the hp_max cap, not the HP actually
 * restored; the callers show it with fd2_show_damage_number.
 * ---------------------------------------------------------------- */
int fd2_apply_hp_heal_and_award_xp(uint32 target_idx, int base_heal)
{
    runtime_char *target;
    int hp;
    int hp_max;
    int base_amount;
    int roll;
    int random_amount;
    int hp_restored;
    int level;

    target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
    hp = target->hp_current;
    hp_max = target->hp_max;
    base_amount = base_heal * 9 / 10;
    /* int, so that % 100 is a signed IDIV as in the original (0x1C96F) */
    roll = (int)fd2_advance_rng_state();
    random_amount = roll % 100 * base_heal / 1000;
    hp = hp + base_amount + random_amount;
    if (hp > hp_max) {
        hp = hp_max;
    }
    /* hp_current is read again after the RNG call (0x1C990). */
    hp_restored = hp - target->hp_current;
    target->hp_current = (uint16)hp;

    level = target->level;
    if (target->job_id > (int)JOB_BASIC_LAST && target->job_id < (int)JOB_ADVANCED_END) {
        level += ADVANCED_JOB_LEVEL_BONUS;
    }
    if (target->form_id < (int)UNIT_ALLY_END) {
        data_fd2_battle_pending_xp_credit += level * 40 * hp_restored / hp_max;
    }
    return random_amount + base_amount;
}

/* ----------------------------------------------------------------
 * fd2_apply_heal_spell_to_target @ 0x1C8ED  (1 caller)
 *
 * Heal runtime_char[target_idx] with a healing spell: look up the
 * spell's entry in the spell effect table and pass its healing power
 * (the damage field) to fd2_apply_hp_heal_and_award_xp as base_heal.
 *
 *   target_idx   slot index of the unit being healed.
 *   spell_id     the spell being cast.
 *
 * Returns what fd2_apply_hp_heal_and_award_xp returns: the heal amount
 * before the hp_max cap. The only caller,
 * fd2_execute_variant_b_heal_cast, shows it with fd2_show_damage_number.
 * ---------------------------------------------------------------- */
int fd2_apply_heal_spell_to_target(uint32 target_idx, uint32 spell_id)
{
    const spell_effect *spell;

    spell = fd2_get_spell_effect_entry(spell_id);
    /* The damage field is uint16, but this read sign-extends it, as in
       the original (MOVSX EAX,word ptr [EAX]; 0x1C904). */
    return fd2_apply_hp_heal_and_award_xp(target_idx,
                                          *(const int16 *)&spell->damage);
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
 * hp_current loses that much and stops at 0. base_damage may be negative
 * (fd2_execute_special_attack_skill): hp_current then rises, not limited to hp_max, and
 * the EXP is negative.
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
 *      times the defender job's entry of job_damage_tenths (index
 *      job_id - 1), then signed-divided by 10. An entry is the part of
 *      the spell power the job takes, in tenths: 10 is full damage, and
 *      the magic resistance in percent is (10 - entry) * 10 (法師 7,
 *      30%; 大法師 5, 50%).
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
 * job_damage_tenths has an entry for every job_id a living unit can hold: the
 * only field stores of runtime_char.job_id copy it from the character
 * base table (0x10E84, 0x113B7), the enemy data table (0x10DDE) or the
 * class promotion table (0x31573), and none of those tables holds
 * JOB_NONE (0). An empty party slot is zeroed (0x10B06) but marked dead (0x10B13)
 * and never a target, so index -1 is never formed. Jobs JOB_BLANK and
 * JOB_UNKNOWN_1C do occur and read the last two entries.
 * ---------------------------------------------------------------- */
int fd2_calc_magic_damage(uint32 target_idx, uint32 spell_id)
{
    int32 job_damage_tenths[JOB_COUNT - 1] = {
        /* job 0x01 */ 10, /* job 0x02 */ 10, /* job 0x03 */ 10, /* job 0x04 */ 10,
        /* job 0x05 */  7, /* job 0x06 */  7, /* job 0x07 */ 10, /* job 0x08 */ 10,
        /* job 0x09 */ 10, /* job 0x0a */ 10, /* job 0x0b */  9, /* job 0x0c */ 10,
        /* job 0x0d */  5, /* job 0x0e */  5, /* job 0x0f */  8, /* job 0x10 */ 10,
        /* job 0x11 */  6, /* job 0x12 */  8, /* job 0x13 */ 10, /* job 0x14 */  9,
        /* job 0x15 */  5, /* job 0x16 */  5, /* job 0x17 */ 10, /* job 0x18 */  8,
        /* job 0x19 */  8, /* job 0x1a */  4, /* job 0x1b */ 10, /* job 0x1c */  7
    };
    int job_id;
    const spell_effect *spell_entry;
    int base_damage;
    int hit_rate;

    job_id = data_fd2_battle_runtime_char_array_ptr[target_idx].job_id;
    spell_entry = fd2_get_spell_effect_entry(spell_id);
    base_damage = *(const int16 *)&spell_entry->damage * job_damage_tenths[job_id - 1] / 10;
    hit_rate = spell_entry->hit_rate;

    /* Signed range test: spell_id in SPELL_STONE_BREAK..SPELL_FISSURE. */
    if ((int)spell_id > (int)SPELL_DEATH_CURSE && (int)spell_id < (int)SPELL_HEAL
        && fd2_check_char_is_flying(target_idx) != 0) {
        return 0;
    }

    if ((int)fd2_advance_rng_state() % 100 < hit_rate) {
        return fd2_apply_damage_and_award_xp(target_idx, (uint32)base_damage);
    }

    return 0;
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
 * Work out one physical strike of runtime_char[attacker_idx] on
 * runtime_char[defender_idx] in advance, for
 * fd2_execute_combat_hit_cinematic to play out frame by frame, and
 * write it to *outcome: miss_flag (1 = miss), crit_flag,
 * poison_applied, double_hit_flag and damage_value; reserved_0c is
 * only cleared. The same formulas as
 * fd2_execute_attack_damage_calculation, but the defender's
 * hp_current is not written back (the cinematic drains it) and there
 * are no screen flashes (the cinematic shows them from the flags).
 * The defender's status_turns[STATUS_POISON] and
 * data_fd2_battle_pending_xp_credit are the only writes outside
 * *outcome.
 *
 * Steps, in the original's order:
 *   1. The weapon is the item_effect entry of the attacker's equipped
 *      weapon. EQUIPPED_SLOT_NONE (no weapon) is passed on unchecked, so
 *      fd2_get_inventory_slot_item_id reads runtime_char.reserved_09
 *      (always 0) as the item id.
 *   2. Terrain: for each side that is not flying, the stat (attacker ap,
 *      defender dp) gains stat * modifier / 100, the modifier taken from
 *      data_fd2_battle_tile_attr_ap_modifier_table or
 *      data_fd2_battle_tile_attr_dp_modifier_table by the terrain_class
 *      of the unit's tile.
 *   3. The critical chance starts at the attacker job's entry in
 *      data_fd2_battle_job_crit_rate_table (index job_id - 1; no living unit
 *      holds JOB_NONE, see fd2_calc_magic_damage). A weapon special:
 *      ITEM_SPECIAL_CRIT_BONUS adds special_chance to it;
 *      ITEM_SPECIAL_POISON draws the RNG and, when rng % 100 <
 *      special_chance, sets the defender's status_turns[STATUS_POISON]
 *      to 2..5 from a second draw and sets poison_applied;
 *      ITEM_SPECIAL_DOUBLE_ATTACK sets double_hit_flag. The poison roll
 *      comes before the hit roll, so a missed strike can still poison.
 *   4. Hit roll: rng % 100 < hit - evade. On a hit miss_flag becomes 0,
 *      then the critical roll rng % 100 < critical chance sets crit_flag
 *      and halves the defender's dp. Damage = (ap - dp) * 9 / 10, at
 *      least 0; when damage / 9 is not 0, another draw adds
 *      rng % (damage / 9). The defender's HP after the strike (clamped
 *      at 0) is only used to tell whether the strike defeats it.
 *   5. EXP, only for a TEAM_PLAYER attacker and a defender whose form_id
 *      is UNIT_ID_BASE or above: exp_per_level of the defender's
 *      enemy_data entry times the defender's level, divided by the
 *      attacker's level, which has ADVANCED_JOB_LEVEL_BONUS added when
 *      the attacker's job is an advanced job (above JOB_BASIC_LAST and
 *      below JOB_ADVANCED_END) or the attacker is CHAR_DAKSE (8-bit sum).
 *      When the defender survives, that is scaled by damage / hp_max.
 *      The result overwrites data_fd2_battle_pending_xp_credit, so of a multiple strike only
 *      the last one counts.
 *
 * All divisions and remainders are signed, as in the original
 * (SAR EDX,0x1F / IDIV). The RNG is drawn 1 to 5 times. The original
 * returns with the damage left in EAX; its only caller does not read
 * it.
 * ---------------------------------------------------------------- */
void fd2_calculate_combat_hit_outcome(uint32 attacker_idx,
                                       uint32 defender_idx,
                                       combat_hit_outcome *outcome)
{
    runtime_char *attacker;
    runtime_char *defender;
    const item_effect *weapon;
    const enemy_data *enemy;
    tile_info tile;
    int attacker_ap;
    int defender_dp;
    int defender_hp;
    int defender_hp_max;
    int attacker_hit;
    int defender_evade;
    int job_idx;
    uint8 attacker_level;
    uint8 defender_level;
    int special_type;
    int special_chance;
    int crit_pct;
    int damage;
    int jitter_range;

    damage = 0;
    outcome->miss_flag = 1;
    outcome->crit_flag = 0;
    outcome->poison_applied = 0;
    outcome->reserved_0c = 0;
    outcome->double_hit_flag = 0;
    outcome->damage_value = 0;

    /* The defender is the array pointer advanced in place, as at 0x29FB8-0x29FDD
     * (the base loaded once, LEA for the attacker, then ADD for the defender). */
    attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    defender = data_fd2_battle_runtime_char_array_ptr;
    defender += defender_idx;
    attacker_ap = attacker->ap;
    defender_dp = defender->dp;
    defender_hp = defender->hp_current;
    defender_hp_max = defender->hp_max;
    attacker_hit = attacker->hit;
    defender_evade = defender->evade;
    job_idx = attacker->job_id - 1;
    attacker_level = attacker->level;
    defender_level = defender->level;

    weapon = fd2_get_item_effect_entry(fd2_get_inventory_slot_item_id(attacker_idx,
                 fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON)));
    special_type = weapon->special_type;
    special_chance = weapon->special_chance;

    if (fd2_check_char_is_flying(attacker_idx) == 0) {
        fd2_read_tile_attribute_at_pos(attacker->pos_x, attacker->pos_y, &tile);
        attacker_ap += data_fd2_battle_tile_attr_ap_modifier_table[tile.attr.terrain_class]
                       * attacker_ap / 100;
    }
    if (fd2_check_char_is_flying(defender_idx) == 0) {
        fd2_read_tile_attribute_at_pos(defender->pos_x, defender->pos_y, &tile);
        defender_dp += data_fd2_battle_tile_attr_dp_modifier_table[tile.attr.terrain_class]
                       * defender_dp / 100;
    }

    crit_pct = data_fd2_battle_job_crit_rate_table[job_idx];
    if (special_type == ITEM_SPECIAL_CRIT_BONUS) {
        crit_pct += special_chance;
    } else if (special_type == ITEM_SPECIAL_POISON) {
        if ((int)fd2_advance_rng_state() % 100 < special_chance) {
            defender->status_turns[STATUS_POISON] =
                (int)fd2_advance_rng_state() % WEAPON_POISON_TURNS_SPREAD + WEAPON_POISON_TURNS_MIN;
            outcome->poison_applied = 1;
        }
    } else if (special_type == ITEM_SPECIAL_DOUBLE_ATTACK) {
        outcome->double_hit_flag = 1;
    }

    if ((int)fd2_advance_rng_state() % 100 < attacker_hit - defender_evade) {
        outcome->miss_flag = 0;
        if ((int)fd2_advance_rng_state() % 100 < crit_pct) {
            defender_dp /= 2;
            outcome->crit_flag = 1;
        }
        damage = (attacker_ap - defender_dp) * 9 / 10;
        if (damage < 0) {
            damage = 0;
        }
        jitter_range = damage / 9;
        if (jitter_range != 0) {
            damage += (int)fd2_advance_rng_state() % jitter_range;
        }
        defender_hp -= damage;
        if (defender_hp < 0) {
            defender_hp = 0;
        }
    }

    if (attacker->team == TEAM_PLAYER && defender->form_id >= UNIT_ID_BASE) {
        enemy = fd2_get_enemy_data_entry(defender->form_id - UNIT_ID_BASE);
        if ((attacker->job_id > JOB_BASIC_LAST && attacker->job_id < JOB_ADVANCED_END)
            || attacker->char_id == CHAR_DAKSE) {
            attacker_level += ADVANCED_JOB_LEVEL_BONUS;
        }
        data_fd2_battle_pending_xp_credit =
            enemy->exp_per_level * defender_level / attacker_level;
        if (defender_hp != 0) {
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit * damage / defender_hp_max;
        }
    }

    outcome->damage_value = damage;
}

/* ----------------------------------------------------------------
 * fd2_render_mini_char_status_panel_by_team @ 0x2A289
 *
 * Paint the mini status panel of one unit into a 320-pitch (SCREEN_PITCH)
 * buffer through fd2_render_mini_char_status_panel; the combat and spell
 * cinematics call it to show the panels of the units taking part. The
 * function only picks where the panel goes.
 *
 * Panel position (pixel offset added to workspace_buf):
 *   team == TEAM_ENEMY     (0, 154), bottom-left
 *   any other team         (171, 4), top-right
 *   CH25 and unit slot 0x11: (0, 154) whatever its team. 0x11 is an index
 *   into the runtime_char array, not a char_id; the slot is fixed by the
 *   chapter's deployment data.
 *
 * Params (cdecl, 2 stack params; void return):
 *   workspace_buf  linear address of the destination buffer, pitch
 *                  SCREEN_PITCH
 *   char_unit_id   runtime_char array index of the unit, also passed on to
 *                  fd2_render_mini_char_status_panel
 *
 * The binary's __CHK(0x10) stack-probe prologue is compiler-generated and
 * omitted here.
 * ---------------------------------------------------------------- */
void fd2_render_mini_char_status_panel_by_team(uint32 workspace_buf,
                                               uint32 char_unit_id)
{
    uint32 screen_off;

    if (data_fd2_battle_runtime_char_array_ptr[char_unit_id].team
        == TEAM_ENEMY) {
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
 * fd2_compute_combat_panel_screen_pos @ 0x1EC2A  (2 callers)
 *
 * Compute where the combat panel of one combatant is drawn
 * and store it in *out_pos (signed screen pixels). The only caller,
 * fd2_animate_combat_panels_open, fills
 * data_fd2_battle_combat_panel_pos_pair[0] for the defender
 * and [1] for the attacker when the defender can counter-attack.
 *
 * The anchor is the char's tile inside the battle view window:
 *   x = (pos_x - view_origin_x) * TILE_SIZE + 4
 *   y = (pos_y - view_origin_y) * TILE_SIZE
 *
 * The facing then picks the side, kept inside the 320x200 screen:
 *   facing down or left (< FACING_UP): panel above the char
 *     y -= 18, or y += 5 when y - 18 would be negative
 *     x -= 0x56 when x + 0x6C > 319, otherwise x += 0x1C
 *   facing up or right (>= FACING_UP): panel below the char
 *     y += 0x16 when y + 0x25 <= 199, otherwise y += 5
 *     x -= 0x58 when x - 0x56 >= 0, otherwise x += 0x1C
 * The left-shift test checks 0x56 but shifts by 0x58.
 * ---------------------------------------------------------------- */
void fd2_compute_combat_panel_screen_pos(combat_panel_pos *out_pos,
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
 * Restore MP to runtime_char[target_idx] and add the EXP the healer earns
 * for it to data_fd2_battle_pending_xp_credit. The MP counterpart of
 * fd2_apply_hp_heal_and_award_xp, with the same amount formula (one
 * fd2_advance_rng_state draw, signed integer division):
 *   amount = base_heal * 9 / 10 + (rng % 100) * base_heal / 1000
 * MP becomes min(mp_current + amount, mp_max) (signed compare).
 *
 * The EXP is level * 40 scaled by the share of mp_max actually restored,
 * credited only when the target's form_id is below UNIT_ALLY_END. Unlike
 * the HP version the level gets no ADVANCED_JOB_LEVEL_BONUS, and it is
 * read only when the EXP is credited.
 *
 * Returns the amount before the mp_max cap; the sole caller, the
 * MP-restoring item effect of fd2_apply_use_effect_dispatch, shows it
 * with fd2_show_damage_number.
 *
 * The compiler ends this function by jumping into the body of
 * fd2_apply_hp_heal_and_award_xp to share its EXP division and return
 * (0x1CA84 to 0x1C9C7, 0x1CA6D to 0x1C9D5): the two have the same frame,
 * and the shared code divides by the same stack slot (here mp_max) and
 * returns the same sum.
 * ---------------------------------------------------------------- */
int fd2_apply_mp_heal_and_award_xp(uint32 target_idx, int base_heal)
{
    runtime_char *target;
    int mp;
    int mp_max;
    int base_amount;
    int roll;
    int random_amount;
    int mp_restored;
    int exp_gain;

    target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
    mp = target->mp_current;
    mp_max = target->mp_max;
    base_amount = base_heal * 9 / 10;
    /* int, so that % 100 is a signed IDIV as in the original (0x1CA37) */
    roll = (int)fd2_advance_rng_state();
    random_amount = roll % 100 * base_heal / 1000;
    mp = mp + base_amount + random_amount;
    if (mp > mp_max) {
        mp = mp_max;
    }
    /* mp_current is read again after the RNG call (0x1CA58). */
    mp_restored = mp - target->mp_current;
    target->mp_current = (uint16)mp;

    if (target->form_id < (int)UNIT_ALLY_END) {
        /* Two statements: written as one expression the compiler keeps
         * mp_max in a register instead of the stack slot the original
         * divides by (0x1C9CC, reached from 0x1CA84). */
        exp_gain = target->level * 40;
        exp_gain = exp_gain * mp_restored / mp_max;
        data_fd2_battle_pending_xp_credit += exp_gain;
    }
    return random_amount + base_amount;
}

/* ----------------------------------------------------------------
 * fd2_get_inventory_slot_item_id @ 0x1B722
 *
 * Returns the item id held in inventory slot `slot` of unit `char_idx`,
 * zero-extended to 32 bits (MOVZX at 0x1B74C; every caller uses the whole
 * of EAX). The slot's flags byte is not looked at, so an empty slot gives
 * whatever id it still holds.
 *
 * Neither index is range-checked. Four callers (0x1E89C, 0x1E9B4,
 * 0x1ED61, 0x2A039) pass the result of fd2_find_equipped_item_by_kind
 * without testing it: for EQUIPPED_SLOT_NONE (-1) the byte read is the one
 * just before the inventory, runtime_char.reserved_09, which the init
 * functions set to 0, so the unit is treated as holding ITEM_SHORT_SWORD
 * (item 0).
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
    attr = &data_fd2_tile_attribute_table_ptr[(int16)tile_id];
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
 * multiplied by STAT_BUFF_MULTIPLIER (1.15) and truncated toward zero.
 * The sums are ints truncated to 16 bits when stored; nothing clamps them.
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
    /* Both multiplies share the double at 0x5018D. The (float) cast gives the original's
     * FILD / FMUL / __CHP / FISTP without an aligned stack frame
     * (0x1B7EF-0x1B7FE, 0x1B80A-0x1B819). The totals stay within
     * 9 * 0x8000, well below 2^24, so the cast loses nothing. */
    if (rc->status_turns[STATUS_AP_UP] != 0) {
        ap_total = (int)((float)ap_total * STAT_BUFF_MULTIPLIER);
    }
    if (rc->status_turns[STATUS_DP_UP] != 0) {
        dp_total = (int)((float)dp_total * STAT_BUFF_MULTIPLIER);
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
 * Resolve one physical attack of runtime_char[attacker_idx] on
 * runtime_char[defender_idx] and apply it: lower the defender's
 * hp_current, possibly poison the defender, set
 * data_fd2_battle_last_hit_or_miss_flag (1 = miss, 0 = hit) and, when a
 * player unit attacks an enemy_data unit, stage the EXP in
 * data_fd2_battle_pending_xp_credit. Returns the defender's HP after the
 * attack (unchanged on a miss). Caller:
 * fd2_animate_combat_hit_with_hp_drain.
 *
 * Steps, in the original's order:
 *   1. The weapon is the item_effect entry of the attacker's equipped
 *      weapon. EQUIPPED_SLOT_NONE (no weapon) is passed on unchecked, so
 *      fd2_get_inventory_slot_item_id reads runtime_char.reserved_09
 *      (always 0) as the item id.
 *   2. Terrain: for each side that is not flying, the stat (attacker ap,
 *      defender dp) gains stat * modifier / 100, the modifier taken from
 *      data_fd2_battle_tile_attr_ap_modifier_table or
 *      data_fd2_battle_tile_attr_dp_modifier_table by the terrain_class
 *      of the unit's tile.
 *   3. The critical chance starts at the attacker job's entry in
 *      data_fd2_battle_job_crit_rate_table (index job_id - 1; no living unit
 *      holds JOB_NONE, see fd2_calc_magic_damage). A weapon special:
 *      ITEM_SPECIAL_CRIT_BONUS adds special_chance to it;
 *      ITEM_SPECIAL_POISON draws the RNG and, when rng % 100 <
 *      special_chance, sets the defender's status_turns[STATUS_POISON]
 *      to 2..5 from a second draw and flashes the screen green twice.
 *      Other specials do nothing here. The poison roll comes before the
 *      hit roll, so a missed attack can still poison.
 *   4. Hit roll: rng % 100 < hit - evade. On a hit the flag becomes 0,
 *      then the critical roll rng % 100 < critical chance flashes the
 *      screen white twice and halves the defender's dp. Damage =
 *      (ap - dp) * 9 / 10, at least 0; when damage / 9 is not 0, a
 *      third draw adds rng % (damage / 9). The defender's HP drops by
 *      the damage, clamped at 0.
 *   5. EXP, only for a TEAM_PLAYER attacker and a defender whose form_id
 *      is UNIT_ID_BASE or above: exp_per_level of the defender's
 *      enemy_data entry times the defender's level, divided by the
 *      attacker's level, which has ADVANCED_JOB_LEVEL_BONUS added when
 *      the attacker's job is an advanced job (above JOB_BASIC_LAST and
 *      below JOB_ADVANCED_END) or the attacker is CHAR_DAKSE (8-bit sum).
 *      When the defender survives, that is scaled by damage / hp_max.
 *      The result overwrites data_fd2_battle_pending_xp_credit, so of a multiple strike only
 *      the last one counts.
 *
 * All divisions and remainders are signed, as in the original
 * (SAR EDX,0x1F / IDIV). The RNG is drawn 1 to 5 times.
 * ---------------------------------------------------------------- */
int fd2_execute_attack_damage_calculation(int attacker_idx, int defender_idx)
{
    runtime_char *attacker;
    runtime_char *defender;
    const item_effect *weapon;
    const enemy_data *enemy;
    tile_info tile;
    int attacker_ap;
    int defender_dp;
    int defender_hp;
    int defender_hp_max;
    int attacker_hit;
    int defender_evade;
    int job_idx;
    uint8 attacker_level;
    uint8 defender_level;
    int special_type;
    int special_chance;
    int crit_pct;
    int damage;
    int jitter_range;

    damage = 0;
    data_fd2_battle_last_hit_or_miss_flag = 1;

    /* The defender is the array pointer advanced in place, as at 0x1ECEF-0x1ED06
     * (LEA EDI,[ESI+EAX] for the attacker, then ADD ESI,EAX); indexing the array
     * for both computes the attacker's address in EDI instead. */
    attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    defender = data_fd2_battle_runtime_char_array_ptr;
    defender += defender_idx;
    attacker_ap = attacker->ap;
    defender_dp = defender->dp;
    defender_hp = defender->hp_current;
    defender_hp_max = defender->hp_max;
    attacker_hit = attacker->hit;
    defender_evade = defender->evade;
    job_idx = attacker->job_id - 1;
    attacker_level = attacker->level;
    defender_level = defender->level;

    weapon = fd2_get_item_effect_entry(fd2_get_inventory_slot_item_id(attacker_idx,
                 fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON)));
    special_type = weapon->special_type;
    special_chance = weapon->special_chance;

    if (fd2_check_char_is_flying(attacker_idx) == 0) {
        fd2_read_tile_attribute_at_pos(attacker->pos_x, attacker->pos_y, &tile);
        attacker_ap += data_fd2_battle_tile_attr_ap_modifier_table[tile.attr.terrain_class]
                       * attacker_ap / 100;
    }
    if (fd2_check_char_is_flying(defender_idx) == 0) {
        fd2_read_tile_attribute_at_pos(defender->pos_x, defender->pos_y, &tile);
        defender_dp += data_fd2_battle_tile_attr_dp_modifier_table[tile.attr.terrain_class]
                       * defender_dp / 100;
    }

    crit_pct = data_fd2_battle_job_crit_rate_table[job_idx];
    if (special_type == ITEM_SPECIAL_CRIT_BONUS) {
        crit_pct += special_chance;
    } else if (special_type == ITEM_SPECIAL_POISON) {
        if ((int)fd2_advance_rng_state() % 100 < special_chance) {
            defender->status_turns[STATUS_POISON] =
                (int)fd2_advance_rng_state() % WEAPON_POISON_TURNS_SPREAD + WEAPON_POISON_TURNS_MIN;
            fd2_set_full_vga_palette_to_color(1, 0x20, 0);
            delay(20);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            delay(40);
            fd2_set_full_vga_palette_to_color(1, 0x20, 0);
            delay(20);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
        }
    }

    if ((int)fd2_advance_rng_state() % 100 < attacker_hit - defender_evade) {
        data_fd2_battle_last_hit_or_miss_flag = 0;
        if ((int)fd2_advance_rng_state() % 100 < crit_pct) {
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
            delay(20);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            delay(40);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
            delay(20);
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
            defender_dp /= 2;
        }
        damage = (attacker_ap - defender_dp) * 9 / 10;
        if (damage < 0) {
            damage = 0;
        }
        jitter_range = damage / 9;
        if (jitter_range != 0) {
            damage += (int)fd2_advance_rng_state() % jitter_range;
        }
        defender_hp -= damage;
        if (defender_hp < 0) {
            defender_hp = 0;
        }
    }
    defender->hp_current = defender_hp;

    if (attacker->team == TEAM_PLAYER && defender->form_id >= UNIT_ID_BASE) {
        enemy = fd2_get_enemy_data_entry(defender->form_id - UNIT_ID_BASE);
        if ((attacker->job_id > JOB_BASIC_LAST && attacker->job_id < JOB_ADVANCED_END)
            || attacker->char_id == CHAR_DAKSE) {
            attacker_level += ADVANCED_JOB_LEVEL_BONUS;
        }
        data_fd2_battle_pending_xp_credit =
            enemy->exp_per_level * defender_level / attacker_level;
        if (defender_hp != 0) {
            data_fd2_battle_pending_xp_credit =
                data_fd2_battle_pending_xp_credit * damage / defender_hp_max;
        }
    }
    return defender_hp;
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

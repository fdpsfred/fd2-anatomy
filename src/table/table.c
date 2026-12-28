/*
 * table.c — .object3 data table accessor functions
 *
 * 13 leaf functions that return pointers into the game's read-only
 * data tables in .object3. All are __cdecl, 1 stack arg, no side effects.
 *
 * Addresses: 0x4E48D..0x4E7F8 (.object1 tail cluster)
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_get_item_effect_entry @ 0x4E56C  (23 call sites in 22 functions)
 *
 * Returns the address of the 23-byte item_effect entry of item_id in
 * data_fd2_battle_item_effect_table, the only way the game reads that
 * table. The returned pointer is the start of the entry (its type field),
 * so a caller's read at returned pointer + k is the item_effect field at
 * +k.
 *
 * No range check: 0x4E577 MUL EDX keeps only the low 32 bits of
 * item_id * 0x17 in EAX, and 0x4E57F ADD EAX,EDX adds the table address,
 * so any 32-bit item_id gives table + 23 * item_id with the address
 * wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the entry size is loaded
 * as MOV EDX,0x17 (0x4E572) for an unsigned MUL instead of the IMUL the
 * compiler emits for a multiplication by a constant. The default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one; the portable C version, compiled
 * only with FD2_PORTABLE_C, is the readable form of the same body. The
 * original changes EAX and EDX (the high half of the product, 0x4E577;
 * then the table address, 0x4E579) without saving them.
 *
 * Args:    item_id  item id (read as a full 32-bit stack argument)
 * Returns: &data_fd2_battle_item_effect_table[item_id]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const item_effect *fd2_get_item_effect_entry(int item_id)
{
    return &data_fd2_battle_item_effect_table[item_id];
}
#else
extern const item_effect *fd2_get_item_effect_entry_body(void);
#pragma aux fd2_get_item_effect_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,17h" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_item_effect_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const item_effect *fd2_get_item_effect_entry(int item_id)
{
    return fd2_get_item_effect_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_spell_effect_entry @ 0x4E516  (11 callers)
 *
 * Returns the address of the 7-byte spell_effect entry of spell spell_id
 * in data_fd2_battle_spell_effect_table (SPELL_COUNT entries, spell ids
 * 0x00-0x23). Every caller pushes a spell id: a byte of a spell list
 * (fd2_draw_spell_selection_list 0x1CF7A, fd2_spell_selection_menu_main
 * 0x1D16C, fd2_spell_select_input_loop 0x1D693,
 * fd2_ai_score_offensive_spell 0x15A29), data_fd2_battle_ai_best_spell_id
 * (fd2_attack_action_dispatch 0x14FBA, fd2_execute_ai_offensive_spell
 * 0x15321), a stack argument (fd2_score_spell_candidate 0x15B8E,
 * fd2_calc_magic_damage 0x1C797, fd2_apply_heal_spell_to_target 0x1C8F8,
 * fd2_deduct_caster_mp 0x1CA94) or a register
 * (fd2_score_item_candidate 0x15938 pushes EBP), and clears it with
 * ADD ESP,4 after the call. The callers only read the entry.
 *
 * No range check: 0x4E521 MUL EDX keeps only the low 32 bits of
 * spell_id * 7 in EAX, and 0x4E529 ADD EAX,EDX adds the table address,
 * so any 32-bit spell_id gives table + 7 * spell_id with the address
 * wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, the entry size is loaded as
 * MOV EDX,7 (0x4E51C) for an unsigned MUL instead of the IMUL the
 * compiler emits for a multiplication by a constant, and the table
 * address is loaded with LEA EDX (0x4E523) and added with ADD EAX,EDX
 * encoded 03 C2. The default build keeps the whole body as #pragma aux
 * inline assembly that executes the original's instructions one for
 * one; the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The original changes EAX and EDX (the
 * high half of the product, 0x4E521; then the table address, 0x4E523)
 * without saving them; the declaration in table.h
 * (#pragma aux ... modify [eax ebx ecx edx]) covers both.
 *
 * Args:    spell_id  spell id, 0x00-0x23 (read as a full 32-bit stack
 *                    argument)
 * Returns: &data_fd2_battle_spell_effect_table[spell_id]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const spell_effect *fd2_get_spell_effect_entry(int spell_id)
{
    return &data_fd2_battle_spell_effect_table[spell_id];
}
#else
extern const spell_effect *fd2_get_spell_effect_entry_body(void);
#pragma aux fd2_get_spell_effect_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,7" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_spell_effect_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const spell_effect *fd2_get_spell_effect_entry(int spell_id)
{
    return fd2_get_spell_effect_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_enemy_data_entry @ 0x4E4FF  (4 callers)
 *
 * Returns the address of the idx-th 10-byte enemy_data entry of
 * data_fd2_battle_enemy_data_table. idx is the unit's id minus
 * UNIT_ID_BASE: all four callers first skip ids below UNIT_ID_BASE with a
 * signed CMP/JL, then subtract it and push the result
 * (fd2_init_runtime_char_for_battle 0x10D99-0x10DAC,
 * fd2_apply_damage_and_award_xp 0x1C8A7-0x1C8B4,
 * fd2_execute_attack_damage_calculation 0x1EFDF-0x1EFE8,
 * fd2_calculate_combat_hit_outcome 0x2A216-0x2A21F). The spawn code reads
 * the whole entry (the *_per_level fields times the spawn level, the rest
 * copied as is); the three combat callers read only exp_per_level.
 *
 * No range check: 0x4E50A MUL EDX keeps only the low 32 bits of idx * 10
 * in EAX, and 0x4E512 ADD EAX,EDX adds the table address, so any 32-bit
 * idx gives table + 10 * idx with the address wrapping modulo 2^32. The
 * callers check only the lower bound; ids above the last entry would
 * read past the table.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the entry size is loaded
 * as MOV EDX,0xA (0x4E505) for an unsigned MUL instead of the IMUL the
 * compiler emits for a multiplication by a constant. The default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one; the portable C version, compiled
 * only with FD2_PORTABLE_C, is the readable form of the same body. The
 * original changes EAX and EDX (the high half of the product, 0x4E50A;
 * then the table address, 0x4E50C) without saving them.
 *
 * Args:    idx  enemy data index, unit id - UNIT_ID_BASE (read as a full
 *               32-bit stack argument)
 * Returns: &data_fd2_battle_enemy_data_table[idx]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const enemy_data *fd2_get_enemy_data_entry(int idx)
{
    return &data_fd2_battle_enemy_data_table[idx];
}
#else
extern const enemy_data *fd2_get_enemy_data_entry_body(void);
#pragma aux fd2_get_enemy_data_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,0ah" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_enemy_data_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const enemy_data *fd2_get_enemy_data_entry(int idx)
{
    return fd2_get_enemy_data_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_char_base_entry @ 0x4E4E8  (2 callers)
 *
 * Returns the address of entry idx of data_fd2_battle_character_base_table
 * (CHARACTER_BASE_COUNT entries of 24 bytes, the starting attributes of a
 * character); idx is the char_id. Both callers,
 * fd2_init_runtime_char_for_battle (0x10E2C) and
 * fd2_init_runtime_char_from_base_growth (0x112D2), push the same value
 * on to fd2_get_char_growth_entry and fill a runtime character record
 * from the two entries.
 *
 * No range check: 0x4E4F3 MUL EDX keeps only the low 32 bits of
 * idx * 0x18 in EAX, and 0x4E4FB ADD EAX,EDX adds the table address, so
 * any 32-bit idx gives table + 0x18 * idx with the address wrapping
 * modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the multiplier is loaded
 * as MOV EDX,0x18 before the unsigned MUL (0x4E4EE-0x4E4F3). The default
 * build keeps the whole body as #pragma aux inline assembly that executes
 * the original's instructions one for one; the portable C version,
 * compiled only with FD2_PORTABLE_C, is the readable form of the same
 * body. The original changes EAX and EDX (the high half of the product,
 * 0x4E4F3; then the table address, 0x4E4F5) without saving them; the
 * declaration in table.h (#pragma aux ... modify [eax ebx ecx edx]) tells
 * every caller so.
 *
 * Args:    idx  char_id (read as a full 32-bit stack argument)
 * Returns: data_fd2_battle_character_base_table + 0x18 * idx
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const character_base *fd2_get_char_base_entry(uint32 idx)
{
    return &data_fd2_battle_character_base_table[idx];
}
#else
extern const character_base *fd2_get_char_base_entry_body(void);
#pragma aux fd2_get_char_base_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,18h" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_character_base_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const character_base *fd2_get_char_base_entry(uint32 idx)
{
    return fd2_get_char_base_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_char_growth_entry @ 0x4E4D1  (4 callers)
 *
 * Returns the address of the character_growth record for form id idx in
 * data_fd2_battle_character_growth_table (68 records: forms 0x00-0x43,
 * the characters and their promoted forms). Every caller passes a form
 * id: fd2_process_xp_and_level_up_for_char and
 * fd2_execute_class_promotion_with_dialog push runtime_char.form_id
 * (0x1E2F8-0x1E2FD, 0x31625-0x3162A), fd2_init_runtime_char_from_base_growth
 * its character id argument (0x112DE-0x112E2), and
 * fd2_init_runtime_char_for_battle a character id it has checked to be
 * below UNIT_ID_BASE (0x10D99, 0x10E36-0x10E3A). The callers only read
 * the record. fd2_process_xp_and_level_up_for_char also passes enemy forms
 * (0x44 and up) when an attack of an allied unit credits EXP to the enemy it hit
 * (0x15664-0x1566A), which reads past the 68 records.
 *
 * No range check: 0x4E4DC MUL EDX keeps only the low 32 bits of idx * 0xB
 * in EAX, and 0x4E4E4 ADD EAX,EDX adds the table address, so any 32-bit
 * idx gives table + 0xB * idx with the address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC and the sum is ADD EAX,EDX
 * encoded 03 C2. The default build keeps the whole body as #pragma aux
 * inline assembly that executes the original's instructions one for one;
 * the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The original changes EAX and EDX (the
 * high half of the product, 0x4E4DC; then the table address, 0x4E4DE)
 * without saving them; the declaration in table.h
 * (#pragma aux ... modify [eax ebx ecx edx]) covers both.
 *
 * Args:    idx  form id (read as a full 32-bit stack argument); only
 *               0x00-0x43 have a record
 * Returns: &data_fd2_battle_character_growth_table[idx]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const character_growth *fd2_get_char_growth_entry(int idx)
{
    return &data_fd2_battle_character_growth_table[idx];
}
#else
extern const character_growth *fd2_get_char_growth_entry_body(void);
#pragma aux fd2_get_char_growth_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,0bh" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_character_growth_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const character_growth *fd2_get_char_growth_entry(int idx)
{
    return fd2_get_char_growth_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_chapter_town_metadata_entry @ 0x4E4B9  (7 callers)
 *
 * Returns the address of the chapter_town_metadata_entry (town screen
 * variant, hidden-shop hotkey and the three shop item lists) for a
 * chapter id. chapter_id takes enum chapter_id values, which count from
 * 0 (CH01 = 0); the table has no entry for CH01, so entry 0 belongs to
 * CH02 and the entry is data_fd2_chapter_town_metadata_table
 * [chapter_id - CH02]. All seven callers push
 * data_fd2_chapter_current_chapter_id, which is at least CH02 by then:
 * a new game sets it to CH01 (0x25ED6) and the end-of-chapter handling
 * adds 1 to it (for example 0x231F2) before the chapter transition runs.
 *
 * No range check: 0x4E4BF DEC EAX and 0x4E4C5 MUL EDX keep only the low
 * 32 bits of (chapter_id - 1) * 0x1F in EAX, and 0x4E4CD ADD EAX,EDX
 * adds the table address, so any 32-bit chapter_id (CH01 included)
 * gives table + 0x1F * (chapter_id - 1) with the address wrapping
 * modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC and the table address is added
 * with ADD EAX,EDX encoded 03 C2 (0x4E4BA, 0x4E4CD), register-to-register
 * encodings the original compiler does not produce. The default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one; the portable C version, compiled
 * only with FD2_PORTABLE_C, is the readable form of the same body. The
 * original changes EAX and EDX (the high half of the product, 0x4E4C5;
 * then the table address, 0x4E4C7) without saving them; every caller is
 * C, so the declaration in table.h is
 * #pragma aux ... modify [eax ebx ecx edx].
 *
 * Args:    chapter_id  chapter id (enum chapter_id values; read as a full
 *                      32-bit stack argument)
 * Returns: data_fd2_chapter_town_metadata_table + 0x1F * (chapter_id - 1)
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const chapter_town_metadata_entry *fd2_get_chapter_town_metadata_entry(int /* enum chapter_id */ chapter_id)
{
    return &data_fd2_chapter_town_metadata_table[chapter_id - CH02];
}
#else
extern const chapter_town_metadata_entry *fd2_get_chapter_town_metadata_entry_body(void);
#pragma aux fd2_get_chapter_town_metadata_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "dec eax" \
    "mov edx,1fh" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_chapter_town_metadata_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const chapter_town_metadata_entry *fd2_get_chapter_town_metadata_entry(int /* enum chapter_id */ chapter_id)
{
    return fd2_get_chapter_town_metadata_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_spell_learning_entry @ 0x4E4A2  (1 caller)
 *
 * Returns the address of the idx-th 12-byte spell_learning_entry of
 * data_fd2_battle_spell_learning_table (six level/spell_id byte pairs).
 * The only caller, fd2_process_xp_and_level_up_for_char, passes the
 * character_growth.spell_learning_idx of the unit's growth entry
 * (0x1E4D5-0x1E4E5; it skips the call when the index is
 * SPELL_LEARNING_IDX_NONE) and reads the returned entry as bytes, which
 * is why the return type is uint8 *.
 *
 * No range check: 0x4E4AD MUL EDX keeps only the low 32 bits of idx * 12
 * in EAX, and 0x4E4B5 ADD EAX,EDX adds the table address, so any 32-bit
 * idx gives table + 12 * idx with the address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the entry size is loaded
 * as MOV EDX,0xC (0x4E4A8) for an unsigned MUL instead of the IMUL the
 * compiler emits for a multiplication by a constant. The default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one; the portable C version, compiled
 * only with FD2_PORTABLE_C, is the readable form of the same body. The
 * original changes EAX and EDX (the high half of the product, 0x4E4AD;
 * then the table address, 0x4E4AF) without saving them.
 *
 * Args:    idx  spell learning entry index (read as a full 32-bit stack
 *               argument)
 * Returns: &data_fd2_battle_spell_learning_table[idx]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint8 *fd2_get_spell_learning_entry(int idx)
{
    return (uint8 *)&data_fd2_battle_spell_learning_table[idx];
}
#else
extern uint8 *fd2_get_spell_learning_entry_body(void);
#pragma aux fd2_get_spell_learning_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,0ch" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_spell_learning_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
uint8 *fd2_get_spell_learning_entry(int idx)
{
    return fd2_get_spell_learning_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_class_promotion_data_entry @ 0x4E48D  (3 callers)
 *
 * Returns the class_promotion_data_entry of a promoted form: the entry of
 * data_fd2_battle_class_promotion_data_table at index
 * form_id - PROMOTED_FORM_BASE, one entry for each promoted form from
 * PROMOTED_FORM_BASE (0x20) to 0x43. The entry gives the job after the
 * promotion (job_id, read by fd2_run_class_promotion_menu_main at 0x31571
 * and fd2_render_promote_candidates_grid at 0x31128) and the movement
 * bonus (mv_bonus, read by fd2_execute_class_promotion_with_dialog at
 * 0x31708). All three callers pass the target form of a promotion.
 *
 * No range check: 0x4E493 SUB EAX,0x20 and 0x4E496 SHL EAX,1 work on
 * the full 32-bit argument and 0x4E49E ADD EAX,EDX adds the table
 * address, so any form_id gives table + 2 * (form_id - 0x20) with the
 * address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the sum is ADD EAX,EDX
 * encoded 03 C2. The default build keeps the whole body as #pragma aux
 * inline assembly that executes the original's instructions one for
 * one; the portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The original changes EAX and EDX (the
 * table address, 0x4E498) without saving them; the declaration in
 * table.h (#pragma aux ... modify [eax ebx ecx edx]) covers both.
 *
 * Args:    form_id  target form of the promotion (read as a full 32-bit
 *                   stack argument)
 * Returns: &data_fd2_battle_class_promotion_data_table
 *              [form_id - PROMOTED_FORM_BASE]
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id)
{
    return &data_fd2_battle_class_promotion_data_table[form_id - PROMOTED_FORM_BASE];
}
#else
extern const class_promotion_data_entry *fd2_get_class_promotion_data_entry_body(void);
#pragma aux fd2_get_class_promotion_data_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "sub eax,20h" \
    "shl eax,1" \
    "lea edx,dword ptr data_fd2_battle_class_promotion_data_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id)
{
    return fd2_get_class_promotion_data_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_attack_anim_pattern_for_weapon @ 0x4E52D  (1 caller)
 *
 * Returns the attack-hit animation script for a weapon: the pointer
 * stored in data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 at
 * index weapon_type, which points at one attack_anim_script (a step
 * count followed by that many sprite / sound steps) in
 * data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b. The only
 * caller, fd2_animate_attack_hit_sequence, passes the type field of the
 * attacker's weapon (an enum item_type value read with MOVZX at
 * 0x1E9C5); the table has one entry for each type from 0 to
 * ITEM_TYPE_WEAPON_LAST.
 *
 * No range check: 0x4E533 SHL EBX,2 / 0x4E536 MOV EAX,[EBX+0x61955]
 * reads the dword at table + 4 * weapon_type for any 32-bit value, the
 * address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the index is computed in
 * EBX, which the original changes without saving (0x4E530). The default
 * build keeps the whole body as #pragma aux inline assembly that executes
 * the original's instructions one for one; the portable C version,
 * compiled only with FD2_PORTABLE_C, is the readable form of the same
 * body. Neither version saves EBX, and the declaration in table.h
 * (#pragma aux ... modify [eax ebx ecx edx]) tells every caller so.
 *
 * Args:    weapon_type  item type of the weapon (enum item_type values;
 *                       read as a full 32-bit stack argument)
 * Returns: the script pointer stored in the table entry
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon(int weapon_type)
{
    return data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[weapon_type];
}
#else
extern const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon_body(void);
#pragma aux fd2_get_attack_anim_pattern_for_weapon_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov ebx,[ebp+8]" \
    "shl ebx,2" \
    "mov eax,[ebx+data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21]" \
    "pop ebp" \
    value [eax] \
    modify [eax ebx];

#pragma off (check_stack)
const attack_anim_script *fd2_get_attack_anim_pattern_for_weapon(int weapon_type)
{
    return fd2_get_attack_anim_pattern_for_weapon_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_job_allowed_items_table_entry @ 0x4E53E  (1 caller)
 *
 * Returns the address of the 7-byte job_allowed_items_entry of job job_id
 * in data_fd2_battle_job_allowed_items_table (one row for each job id,
 * JOB_COUNT rows). The only caller, fd2_check_job_can_equip_item, passes
 * the job_id of a runtime character read with MOVZX (0x1C1E2) and reads
 * the returned row as bytes: the JOB_ALLOWED_ITEM_TYPE_SLOTS item types
 * at offsets 0-5 (CMP EAX,6 / JGE at 0x1C206), never reserved_06. That is
 * why the return type is uint8 *.
 *
 * No range check: 0x4E549 MUL EDX keeps only the low 32 bits of
 * job_id * 7 in EAX, and 0x4E551 ADD EAX,EDX adds the table address, so
 * any 32-bit job_id gives table + 7 * job_id with the address wrapping
 * modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, the sum is ADD EAX,EDX
 * encoded 03 C2, and the row size is loaded as MOV EDX,7 (0x4E544) for an
 * unsigned MUL instead of the IMUL the compiler emits for a
 * multiplication by a constant. The default build keeps the whole body as
 * #pragma aux inline assembly that executes the original's instructions
 * one for one; the portable C version, compiled only with FD2_PORTABLE_C,
 * is the readable form of the same body. The original changes EAX and EDX
 * (the high half of the product, 0x4E549; then the table address,
 * 0x4E54B) without saving them; the declaration in table.h
 * (#pragma aux ... modify [eax ebx ecx edx]) tells the caller so.
 *
 * Args:    job_id  job id (read as a full 32-bit stack argument)
 * Returns: &data_fd2_battle_job_allowed_items_table[job_id], as bytes
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint8 *fd2_get_job_allowed_items_table_entry(int job_id)
{
    return (uint8 *)&data_fd2_battle_job_allowed_items_table[job_id];
}
#else
extern uint8 *fd2_get_job_allowed_items_table_entry_body(void);
#pragma aux fd2_get_job_allowed_items_table_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,7" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_job_allowed_items_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
uint8 *fd2_get_job_allowed_items_table_entry(int job_id)
{
    return fd2_get_job_allowed_items_table_entry_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_movement_cost_table_for_job @ 0x4E555  (8 callers)
 *
 * Returns the address of row job_id of data_fd2_battle_movement_cost_table
 * (JOB_COUNT rows of 0x14 bytes, one movement cost byte per terrain
 * class). Callers hand the row to the movement-range flood fill and the
 * path search as their cost table. Callers pass a unit's job_id or,
 * under their own conditions, borrow another job's row: JOB_SWORDSMAN
 * (0x116C4, 0x14175, 0x14BD5), JOB_GLADIATOR (0x18902),
 * JOB_DRAGON_KNIGHT (0x116D6, 0x14167, 0x142E1, 0x14BC7, 0x188F2), and
 * JOB_NONE pushed as a constant (0x14852, 0x15699, 0x159A5).
 *
 * No range check: 0x4E560 MUL EDX keeps only the low 32 bits of
 * job_id * 0x14 in EAX, and 0x4E568 ADD EAX,EDX adds the table address,
 * so any 32-bit job_id gives table + 0x14 * job_id with the address
 * wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the multiplier is loaded
 * as MOV EDX,0x14 before the unsigned MUL (0x4E55B-0x4E560). The default
 * build keeps the whole body as #pragma aux inline assembly that executes
 * the original's instructions one for one; the portable C version,
 * compiled only with FD2_PORTABLE_C, is the readable form of the same
 * body. The original changes EAX and EDX (the high half of the product,
 * 0x4E560; then the table address, 0x4E562) without saving them; the
 * declaration in table.h (#pragma aux ... modify [eax ebx ecx edx]) tells
 * every caller so.
 *
 * Args:    job_id  job id (enum job_id values; read as a full 32-bit
 *                  stack argument)
 * Returns: data_fd2_battle_movement_cost_table + 0x14 * job_id
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint8 *fd2_get_movement_cost_table_for_job(int job_id)
{
    /* 0x4E560 is an unsigned MUL: the row offset is the low 32 bits of
     * job_id * 0x14 for any 32-bit value. */
    return (uint8 *)data_fd2_battle_movement_cost_table + (uint32)job_id * 0x14;
}
#else
extern uint8 *fd2_get_movement_cost_table_for_job_body(void);
#pragma aux fd2_get_movement_cost_table_for_job_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "mov edx,14h" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_battle_movement_cost_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
uint8 *fd2_get_movement_cost_table_for_job(int job_id)
{
    return fd2_get_movement_cost_table_for_job_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_cutscene_event_script @ 0x4E7F8  (1 caller)
 *
 * Returns the cutscene script of an event: the pointer stored in
 * data_fd2_chapter_cutscene_event_script_ptr_table_106 at index event_id,
 * which points at that event's script byte stream (enum
 * cutscene_script_layout). The table has 106 entries, one for each event
 * id from 0 to 105. The only caller, fd2_cutscene_event_trigger, passes
 * its own event id argument (0x1367B) and interprets the returned bytes.
 *
 * No range check: 0x4E7FE SHL EAX,2 / 0x4E801 MOV EAX,[EAX+0x627D8]
 * reads the dword at table + 4 * event_id for any 32-bit value, the
 * address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC (0x4E7F9), and the index is
 * scaled with a separate SHL EAX,2 instead of the [EAX*4+table]
 * addressing the original compiler produces for the same C. The default
 * build keeps the whole body as #pragma aux inline assembly that executes
 * the original's instructions one for one; the portable C version,
 * compiled only with FD2_PORTABLE_C, is the readable form of the same
 * body. The original changes only EAX; every caller is C, so the
 * declaration in table.h is #pragma aux ... modify [eax ebx ecx edx].
 *
 * Args:    event_id  cutscene event id (0..105; read as a full 32-bit
 *                    stack argument)
 * Returns: the script pointer stored in the table entry
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
const uint8 *fd2_get_cutscene_event_script(int event_id)
{
    return data_fd2_chapter_cutscene_event_script_ptr_table_106[event_id];
}
#else
extern const uint8 *fd2_get_cutscene_event_script_body(void);
#pragma aux fd2_get_cutscene_event_script_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov eax,[ebp+8]" \
    "shl eax,2" \
    "mov eax,[eax+data_fd2_chapter_cutscene_event_script_ptr_table_106]" \
    "pop ebp" \
    value [eax] \
    modify [eax];

#pragma off (check_stack)
const uint8 *fd2_get_cutscene_event_script(int event_id)
{
    return fd2_get_cutscene_event_script_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_get_password_answer_entry @ 0x4DB84  (no callers)
 *
 * Returns the address of the idx-th 3-byte record of
 * data_fd2_ui_password_answer_table (100 records of three 6-bit values,
 * inferred to be the answers of the password screen). The
 * original has no caller: no CALL, jump or fixup refers to the entry
 * 0x4DB84, and no table holds its address.
 *
 * No range check: 0x4DB90 MUL EDX keeps only the low 32 bits of idx * 3
 * in EAX, and 0x4DB98 ADD EAX,EDX adds the table address, so any 32-bit
 * idx gives table + 3 * idx with the address wrapping modulo 2^32.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the frame
 * is set up with MOV EBP,ESP encoded 8B EC, and the multiplier 3 is loaded
 * as XOR EAX,EAX followed by the 16-bit MOV AX,3 (0x4DB8A-0x4DB8C) before
 * the MUL. The default build keeps the whole body as #pragma aux inline
 * assembly that executes the original's instructions one for one; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the readable
 * form of the same body. The original changes EAX and EDX (the high half
 * of the product, 0x4DB90; then the table address, 0x4DB92) without
 * saving them; both are in the default set a caller may lose, so with no
 * C caller to show otherwise the declaration in table.h has no
 * #pragma aux modify line.
 *
 * Args:    idx  record index (read as a full 32-bit stack argument)
 * Returns: data_fd2_ui_password_answer_table + 3 * idx
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint8 *fd2_get_password_answer_entry(int idx)
{
    return (uint8 *)(data_fd2_ui_password_answer_table + idx * 3);
}
#else
extern uint8 *fd2_get_password_answer_entry_body(void);
#pragma aux fd2_get_password_answer_entry_body = \
    "push ebp" \
    "mov ebp,esp" \
    "mov edx,[ebp+8]" \
    "xor eax,eax" \
    "mov ax,3" \
    "mul edx" \
    "lea edx,dword ptr data_fd2_ui_password_answer_table" \
    "add eax,edx" \
    "pop ebp" \
    value [eax] \
    modify [eax edx];

#pragma off (check_stack)
uint8 *fd2_get_password_answer_entry(int idx)
{
    return fd2_get_password_answer_entry_body();
}
#pragma on (check_stack)
#endif

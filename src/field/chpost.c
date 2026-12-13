/*
 * chpost.c — per-chapter turn-cycle post-action handlers
 *            (data_fd2_chapter_post_action_handler_table entries)
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_chapter_02_post_action @ 0x206C5  (dispatched, 0 direct callers)
 *
 * Chapter 2 (Rhode Town) turn-cycle post-action handler. Reached via
 * data_fd2_chapter_post_action_handler_table[1] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch sites push one cdecl
 * arg and clean it with ADD ESP,4; event_arg is unused by the body.
 *
 * Runs the default win/lose check, then adds a defeat override that
 * fires only when all 6 villagers at runtime_char[5..0xA] are dead:
 * the loop returns as soon as one of them is alive, leaving the end
 * code from fd2_check_battle_end_condition intact. Only after every
 * slot 5..0xA has CHARFLAG_DEAD set is data_fd2_battle_end_code
 * overwritten with BATTLE_END_DEFEAT. The slot range is the same one
 * fd2_chapter_02_end scans for the hidden reward.
 * ---------------------------------------------------------------- */
void fd2_chapter_02_post_action(uint32 event_arg)
{
    int i;

    (void)event_arg;

    fd2_check_battle_end_condition();

    /* i < 0xb and the (int) mask match CMP EDX,0xB / JGE (0x206DD) and
     * TEST byte [EBX+EAX+5],1 (0x206F2). */
    for (i = 5; i < 0xb; i++) {
        if ((data_fd2_battle_runtime_char_array_ptr[i].flags & (int)CHARFLAG_DEAD) == 0) {
            return;
        }
    }
    data_fd2_battle_end_code = BATTLE_END_DEFEAT;
}

/* ----------------------------------------------------------------
 * fd2_chapter_10_post_action @ 0x20707  (dispatched, 0 direct callers)
 *
 * Chapter 10 turn-cycle post-action handler. Reached only
 * through data_fd2_chapter_post_action_handler_table[9] (entry @ 0x51B3D),
 * indexed by data_fd2_chapter_current_chapter_id. Every dispatch site
 * pushes one cdecl argument and cleans it afterwards; the body never
 * reads it.
 *
 * Runs the default win/lose check, then adds a chapter-specific defeat
 * condition: if runtime_char[0x32] (卡納恩三世) or runtime_char[0x33]
 * (索菲亞) is dead, data_fd2_battle_end_code is overwritten with
 * BATTLE_END_DEFEAT. Both units are the NPCs that fd2_chapter_10_init
 * starts paralyzed. The || short-circuits exactly like the original:
 * slot 0x33 is checked only while slot 0x32 is alive. The two slot
 * numbers stay literal: they come from the chapter's deployment order
 * and have no reusable name.
 * ---------------------------------------------------------------- */
void fd2_chapter_10_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    if (fd2_check_char_is_dead(0x32) != 0 ||
        fd2_check_char_is_dead(0x33) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_12_post_action @ 0x2073D  (dispatched, 0 direct callers)
 *
 * Chapter 12 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[11] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch site pushes one cdecl
 * argument and cleans it with ADD ESP,4; the body never reads it.
 *
 * Runs the default win/lose check, then adds one extra defeat condition:
 * if the allied NPC Miastod (character id 0x11) is dead, the battle end
 * code is overwritten with BATTLE_END_DEFEAT.
 *
 * Battle slot 0xE is an index into the battle runtime_char array, not a
 * character id (character id 0xE is Shan). Chapter 12's FDFIELD.DAT
 * battle header gives 14 player slots (0..0xD); the deployment records
 * are appended after them and fd2_chapter_12_init spawns group 1 first,
 * whose first record is Miastod, so he lands in slot 0xE. The value is
 * fixed by that chapter's data, so it stays a literal.
 * ---------------------------------------------------------------- */
void fd2_chapter_12_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* battle slot 0xE = Miastod (see header) */
    if (fd2_check_char_is_dead(0xE) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_13_post_action @ 0x20765  (dispatched, 0 direct callers)
 *
 * Chapter 13 (Battle of Hasmir) turn-cycle post-action handler. Reached
 * only through data_fd2_chapter_post_action_handler_table[12] (entry
 * @ 0x51B49), indexed by data_fd2_chapter_current_chapter_id. Every
 * dispatch site pushes one cdecl argument and cleans it afterwards; the
 * body never reads it.
 *
 * Runs the default win/lose check, then adds two chapter-specific defeat
 * conditions. Each one overwrites data_fd2_battle_end_code with
 * BATTLE_END_DEFEAT and shows its own page of the chapter text:
 *
 *   1. All 12 allied elves in runtime_char slots 0xF..0x1A are dead:
 *      page 10. The loop never exits early; it only records whether
 *      any of the 12 is still alive.
 *   2. The turn counter is above 5 and runtime_char slot 0x3B (Hawat,
 *      who arrives as a reinforcement at the end of the player's turn 4)
 *      is dead: page 2. The turn compare is signed (JLE @ 0x207DC),
 *      matching the int32 counter.
 *
 * Both conditions are checked on every call, so when both hold, both
 * pages are shown. The slot numbers, the slot count and the turn
 * threshold come from the chapter's deployment data and story, so they
 * stay literal (see chapters/chapter_13.md).
 * ---------------------------------------------------------------- */
void fd2_chapter_13_post_action(uint32 event_arg)
{
    int i;
    /* uint8: the original keeps this flag as a byte on the stack
     * (MOV byte [ESP],0 @ 0x20773, MOVZX @ 0x2079C); an int goes to ESI. */
    uint8 any_elf_alive;

    (void)event_arg;

    any_elf_alive = 0;

    fd2_check_battle_end_condition();

    /* elves: runtime_char slots 0xF..0x1A */
    for (i = 0; i < 0xC; i++) {
        if (fd2_check_char_is_dead(i + 0xF) == 0) {
            any_elf_alive = 1;
        }
    }

    if (any_elf_alive == 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }

    /* slot 0x3B = Hawat */
    if (data_fd2_battle_turn_counter > 5 && fd2_check_char_is_dead(0x3B) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_15_post_action @ 0x20822  (dispatched, 0 direct callers)
 *
 * Chapter 15 turn-cycle post-action handler. Reached only
 * through data_fd2_chapter_post_action_handler_table[14] (entry @ 0x51B51),
 * indexed by data_fd2_chapter_current_chapter_id. Every dispatch site
 * pushes one cdecl argument and cleans it afterwards; the body never
 * reads it.
 *
 * Runs the default win/lose check, then adds a chapter-specific defeat
 * condition: if runtime_char[0x40] (塞可邦勒, the allied NPC who joins
 * the party in fd2_chapter_15_end) is dead, data_fd2_battle_end_code is
 * overwritten with BATTLE_END_DEFEAT. The slot number stays literal: it
 * comes from the chapter's deployment order and has no reusable name.
 * ---------------------------------------------------------------- */
void fd2_chapter_15_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    if (fd2_check_char_is_dead(0x40) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_16_post_action @ 0x2084A  (dispatched, 0 direct callers)
 *
 * Chapter 16 turn-cycle post-action handler. Reached only
 * through data_fd2_chapter_post_action_handler_table[15] (entry @ 0x51B55),
 * indexed by data_fd2_chapter_current_chapter_id. Every dispatch site
 * pushes one cdecl argument and cleans it afterwards; the body never
 * reads it.
 *
 * Runs the default win/lose check, then adds a chapter-specific defeat
 * condition: if runtime_char[0x41] (蜜蒂, fighting as an allied NPC this
 * chapter) is dead, data_fd2_battle_end_code is overwritten with
 * BATTLE_END_DEFEAT. Slot 0x41 is a runtime_char index, not the char id
 * CHAR_MITTI; it stays literal because it comes from the chapter's
 * deployment order and has no reusable name. Same shape as chapter 15
 * with slot 0x41 instead of 0x40.
 * ---------------------------------------------------------------- */
void fd2_chapter_16_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    if (fd2_check_char_is_dead(0x41) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_17_post_action @ 0x20872  (dispatched, 0 direct callers)
 *
 * Chapter 17 turn-cycle post-action handler. Reached only through
 * data_fd2_chapter_post_action_handler_table[16] (entry @ 0x51B59),
 * indexed by data_fd2_chapter_current_chapter_id. Every dispatch site
 * pushes one cdecl argument and cleans it afterwards; the body never
 * reads it.
 *
 * Runs the default win/lose check, then adds one defeat condition that
 * only applies when 蜜蒂 (CHAR_MITTI) did not join the party in
 * chapter 16: if the party roster has no CHAR_MITTI and battle slot 0x34
 * is dead, dialog page 2 of the chapter text is shown and
 * data_fd2_battle_end_code is overwritten with BATTLE_END_DEFEAT (the
 * dialog comes first, then the write). The roster check comes first and
 * short-circuits: while 蜜蒂 is in the party, slot 0x34 is not looked at.
 *
 * Battle slot 0x34 is an index into the battle runtime_char array, not a
 * character id. Chapter 17's FDFIELD.DAT battle setup has 16 party
 * slots (0..0xF) followed by 36 spawn records of spawn group 0 (slots
 * 0x10..0x33); the next record, the only one of spawn group 1, is 蜜蒂
 * (char id CHAR_MITTI) on the player side. fd2_chapter_17_init places
 * group 1 only when the roster has no CHAR_MITTI, so in exactly that
 * case she lands in slot 0x34 and fights as a guest; otherwise the slot
 * belongs to a later spawn group. The slot and the dialog page are fixed
 * by that chapter's data, so they stay literals.
 * ---------------------------------------------------------------- */
void fd2_chapter_17_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {
        /* battle slot 0x34 = guest 蜜蒂 (see header) */
        if (fd2_check_char_is_dead(0x34) != 0) {
            fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 2, SCREEN_BASE, SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            data_fd2_battle_end_code = BATTLE_END_DEFEAT;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_18_post_action @ 0x208CF  (dispatched, 0 direct callers)
 *
 * Chapter 18 (CH18, 遙遠的彼岸) turn-cycle post-action handler. Reached
 * only through data_fd2_chapter_post_action_handler_table[17] (entry @
 * 0x51B5D), indexed by data_fd2_chapter_current_chapter_id. Every dispatch
 * site pushes one cdecl argument and cleans it afterwards; the body never
 * reads it.
 *
 * Unlike the other handlers in this file, it does not call the default
 * fd2_check_battle_end_condition: the whole win/lose decision is made here
 * with two independent writes to data_fd2_battle_end_code, in this order:
 *
 *   1. If runtime_char[0] (索爾), runtime_char[0x10] (約拿) or
 *      runtime_char[0x11] (蘭斯洛特) is dead, write BATTLE_END_DEFEAT.
 *      The || short-circuits exactly like the original: each slot is
 *      checked only while the slots before it are alive.
 *   2. If runtime_char[0x34] (the 黑暗騎士 leading the enemy) is dead,
 *      write BATTLE_END_VICTORY. This check always runs after step 1, so
 *      when both hold in the same call the code left behind is
 *      BATTLE_END_VICTORY.
 *
 * Slots 0x10, 0x11 and 0x34 are spawn records 0, 1 and 0x24 of the
 * chapter's deployment data: the battle-start spawn group is appended in
 * record order after the chapter's 16 party slots. The four slot
 * numbers stay literal: they come from the chapter's deployment order and
 * have no reusable name.
 * ---------------------------------------------------------------- */
void fd2_chapter_18_post_action(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(0) != 0 ||
        fd2_check_char_is_dead(0x10) != 0 ||
        fd2_check_char_is_dead(0x11) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }

    if (fd2_check_char_is_dead(0x34) != 0) {
        data_fd2_battle_end_code = BATTLE_END_VICTORY;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_19_post_action @ 0x20926  (dispatched, 0 direct callers)
 *
 * Chapter 19 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[18] (entry @ 0x51B61),
 * indexed by data_fd2_chapter_current_chapter_id. Every dispatch site
 * pushes one cdecl argument and cleans it with ADD ESP,4 (for example
 * 0x1197A PUSH ESI / 0x11982 ADD ESP,4); the body never reads it.
 *
 * Runs the default win/lose check, then adds one extra defeat
 * condition: from turn 7 on (data_fd2_battle_turn_counter > 6, a signed
 * compare), if Banarosia in battle slot 0x40 is dead, the battle end
 * code is overwritten with BATTLE_END_DEFEAT.
 *
 * Battle slot 0x40 is an index into the battle runtime_char array, not
 * a character id. Chapter 19's FDFIELD.DAT battle setup has 16 party
 * slots (0..0xF) followed by 48 spawn records of spawn group 0 (slots
 * 0x10..0x3F); the next record, the only one of spawn group 1, is
 * Banarosia (CHAR_BANAROSIA). The chapter's turn-6 event
 * fd2_chapter_event_handler_2e__ch19_reinforcement places group 1, so
 * he lands in slot 0x40 and the slot is only filled from then on. Both
 * the slot and the turn threshold are fixed by that chapter's data, so
 * they stay literals.
 * ---------------------------------------------------------------- */
void fd2_chapter_19_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* Banarosia joins at the end of turn 6 (see header) */
    if (data_fd2_battle_turn_counter > 6) {
        /* battle slot 0x40 = Banarosia (see header) */
        if (fd2_check_char_is_dead(0x40) != 0) {
            data_fd2_battle_end_code = BATTLE_END_DEFEAT;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_20_post_action @ 0x20957  (dispatched, 0 direct callers)
 *
 * Chapter 20 turn-cycle post-action handler — the largest non-default
 * handler in this file. Reached via
 * data_fd2_chapter_post_action_handler_table[19] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch site invokes the handler
 * with no real arguments; event_arg is the Watcom __CHK-prologue artifact
 * and is unused by the body.
 *
 * A large multi-faction battle: three protected sides and three enemy
 * groups. Runs the default win/lose check, then layers three independent
 * stages on top, each writing game_event_flag (0x53ECC):
 *
 *   Stage 1 — NPC group extinction (LOSE + dialog). Scan the 8-slot NPC
 *     group runtime_char[0x35..0x3C] (loop i in 0x26..0x2D, slot i + 0xF).
 *     The loop does NOT early-exit; it sets a "some slot still alive" flag
 *     the instant any slot reports alive (fd2_check_char_is_dead == 0) and
 *     runs to completion. If every slot is dead, set the flag to 1 (game
 *     over) and show data_fd2_current_chapter_text_ptr page 10. Flag is written before
 *     the dialog call.
 *
 *   Stage 2 — key-char extinction (LOSE). If the hero runtime_char[0] OR
 *     the boss-ally runtime_char[0x34] is dead, set the flag to 1. The OR
 *     short-circuits: [0x34] is only tested when [0] is alive.
 *
 *   Stage 3 — enemy wipe (WIN). Reset the "alive" flag, then scan two
 *     enemy ranges as a union: runtime_char[0x24..0x33] (loop i in
 *     0x15..0x24) and runtime_char[0x3D..0x52] (loop i in 0x2E..0x43),
 *     each slot i + 0xF. Neither loop early-exits. If no slot in either
 *     range is alive (all three enemy groups wiped), set the flag to 2
 *     (WIN). Because stage 3 runs after stages 1-2, a full enemy wipe
 *     overrides a LOSE produced earlier (win-overrides-loss).
 *
 * Deadness is queried through fd2_check_char_is_dead (runtime_char[idx].flags
 * bit0) for every slot; the body reads no bFlags inline. The dialog call uses
 * the chapter's standard glyph geometry (render base 0xA0000, pitch 0x140,
 * glyph params 0xCD/0x4C/0x4A, height 0x13) with blink_flag = 1.
 * ---------------------------------------------------------------- */
void fd2_chapter_20_post_action(uint32 event_arg)
{
    int i;
    int some_alive;

    (void)event_arg;

    fd2_check_battle_end_condition();

    some_alive = 0;
    for (i = 0x26; i < 0x2E; i++) {
        if (fd2_check_char_is_dead(i + 0xF) == 0) {
            some_alive = 1;
        }
    }
    if (some_alive == 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 10, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    }

    if (fd2_check_char_is_dead(0) != 0 ||
        fd2_check_char_is_dead(0x34) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }

    some_alive = 0;
    for (i = 0x15; i < 0x25; i++) {
        if (fd2_check_char_is_dead(i + 0xF) == 0) {
            some_alive = 1;
        }
    }
    for (i = 0x2E; i < 0x44; i++) {
        if (fd2_check_char_is_dead(i + 0xF) == 0) {
            some_alive = 1;
        }
    }
    if (some_alive == 0) {
        data_fd2_battle_end_code = BATTLE_END_VICTORY;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_21_post_action @ 0x20A51  (dispatched, 0 direct callers)
 *
 * Chapter 21 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[20] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch site pushes one cdecl
 * argument and cleans it with ADD ESP,4 (0x1197A / 0x11982); the body
 * never reads it.
 *
 * Runs the default win/lose check, then adds one extra defeat condition:
 * if Sylpha (character id 0x18) or Roland (character id 0x17) is dead,
 * the battle end code is overwritten with BATTLE_END_DEFEAT. The OR
 * short-circuits: slot 0x11 is only tested when slot 0x10 is alive.
 *
 * Battle slots 0x10 and 0x11 are indices into the battle runtime_char
 * array, not character ids. Chapter 21's FDFIELD.DAT battle header gives
 * 16 player slots (0..0xF); fd2_load_chapter_battle_data then spawns
 * group 0 in record order into the following slots, and its first two
 * records are Sylpha and Roland, so they land in slots 0x10 and 0x11.
 * The values are fixed by that chapter's data, so they stay literals.
 * ---------------------------------------------------------------- */
void fd2_chapter_21_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* battle slot 0x10 = Sylpha, 0x11 = Roland (see header) */
    if (fd2_check_char_is_dead(0x10) != 0 ||
        fd2_check_char_is_dead(0x11) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_22_27_28_post_action_shared @ 0x20A87  (dispatched, 0 direct callers)
 *
 * Shared turn-cycle post-action handler for chapters 22, 27 and 28,
 * reached only through data_fd2_chapter_post_action_handler_table[21],
 * [26] and [27] (table @ 0x51B19, indexed by current_chapter_id); all
 * three entries point here. The dispatch site pushes one cdecl argument
 * (0x1197A PUSH ESI) and cleans it with ADD ESP,4 (0x11982); the body
 * never reads it.
 *
 * Runs the default win/lose check, then adds one extra defeat condition:
 * if the ally in battle slot 1 is dead, the battle end code is
 * overwritten with BATTLE_END_DEFEAT.
 *
 * Battle slot 1 is an index into the battle runtime_char array, not a
 * character id (character id 1 is Hanno). Before these battles the
 * party-confirm menu calls fd2_pin_required_char_to_party_slot1, which
 * moves the chapter's required ally into party slot 1: Sylpha in
 * chapter 22, Yuni in chapters 27 and 28. The three chapters share this
 * handler because the check has the same shape, not because slot 1
 * holds the same character. The slot number is fixed by that pin, so it
 * stays a literal.
 * ---------------------------------------------------------------- */
void fd2_chapter_22_27_28_post_action_shared(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* battle slot 1 = the pinned required ally (see header) */
    if (fd2_check_char_is_dead(1) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_23_post_action @ 0x20AAF  (dispatched, 0 direct callers)
 *
 * Chapter 23 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[22] (entry @ 0x51B71 of the
 * table @ 0x51B19, indexed by data_fd2_chapter_current_chapter_id). The
 * dispatch site pushes one cdecl argument (0x1197A PUSH ESI) and cleans
 * it with ADD ESP,4 (0x11982); the body never reads it.
 *
 * Like chapter 18, it does not call the default
 * fd2_check_battle_end_condition: the whole win/lose decision is made
 * here with two independent writes to data_fd2_battle_end_code, in this
 * order:
 *
 *   1. If battle slot 0, 1, 0x10 (Karis) or 0x11 (Rodman) is dead, write
 *      BATTLE_END_DEFEAT. The || short-circuits exactly like the
 *      original: each slot is checked only while the slots before it
 *      are alive.
 *   2. If battle slot 0x12 (the Mech Captain leading the enemy) is dead,
 *      write BATTLE_END_VICTORY. This check always runs after step 1, so
 *      when both hold in the same call the code left behind is
 *      BATTLE_END_VICTORY.
 *
 * The slot numbers are indices into the battle runtime_char array, not
 * character ids. Slots 0 and 1 are the first two of the chapter's 16
 * party slots, filled from the party roster in order. Slots 0x10 and
 * 0x11 are spawn records 0 and 1 of the chapter's FDFIELD.DAT deployment
 * data (spawn group 0, appended after the party slots when the battle
 * data is loaded); slot 0x12 is spawn record 2, the first record of
 * spawn group 1, which fd2_chapter_23_init places next. All five values
 * come from that chapter's data and stay literal.
 * ---------------------------------------------------------------- */
void fd2_chapter_23_post_action(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(0) != 0 ||
        fd2_check_char_is_dead(1) != 0 ||
        fd2_check_char_is_dead(0x10) != 0 ||
        fd2_check_char_is_dead(0x11) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }

    if (fd2_check_char_is_dead(0x12) != 0) {
        data_fd2_battle_end_code = BATTLE_END_VICTORY;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_25_post_action @ 0x20B14  (dispatched, 0 direct callers)
 *
 * Chapter 25 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[24] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch site pushes one cdecl
 * argument (0x1197A PUSH ESI) and cleans it with ADD ESP,4 (0x11982);
 * the body never reads it.
 *
 * Runs the default win/lose check, then adds one extra defeat condition:
 * if Saint Kolas (character id 0x1A) is dead, the battle end code is
 * overwritten with BATTLE_END_DEFEAT.
 *
 * Battle slot 0x10 is an index into the battle runtime_char array, not a
 * character id (character id 0x10 is Kailas). Chapter
 * 25's FDFIELD.DAT battle header gives 16 player slots (0..0xF), so
 * fd2_load_chapter_battle_data starts the free-slot count at 0x10 and
 * then places spawn group 0, whose first record is Saint Kolas (player
 * team, level 18); he lands in slot 0x10. The value is fixed by that
 * chapter's data, so it stays a literal.
 * ---------------------------------------------------------------- */
void fd2_chapter_25_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* battle slot 0x10 = Saint Kolas (see header) */
    if (fd2_check_char_is_dead(0x10) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_26_post_action @ 0x20B3C  (dispatched, 0 direct callers)
 *
 * Chapter 26 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[25] (entry @ 0x51B7D of the
 * table @ 0x51B19, indexed by data_fd2_chapter_current_chapter_id). The
 * dispatch site pushes one cdecl argument (0x1197A PUSH ESI) and cleans
 * it with ADD ESP,4 (0x11982); the body never reads it.
 *
 * Runs the default win/lose check, then adds two extra defeat
 * conditions: if the ally in battle slot 1 or the ally in battle slot 2
 * is dead, the battle end code is overwritten with BATTLE_END_DEFEAT.
 * The OR short-circuits: slot 2 is only tested while slot 1 is alive.
 *
 * Battle slots 1 and 2 are indices into the battle runtime_char array,
 * not character ids. Before this battle the party-confirm menu pins
 * Yuni and then Azimegi to party slot 1 (0x31D28-0x31D39, two calls to
 * fd2_pin_required_char_to_party_slot1, which shifts the other members
 * down by one), so Azimegi ends in slot 1 and Yuni in slot 2. The slot
 * numbers are fixed by those pins, so they stay literals.
 * ---------------------------------------------------------------- */
void fd2_chapter_26_post_action(uint32 event_arg)
{
    (void)event_arg;

    fd2_check_battle_end_condition();

    /* battle slot 1 = Azimegi, slot 2 = Yuni (see header) */
    if (fd2_check_char_is_dead(1) != 0 ||
        fd2_check_char_is_dead(2) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_29_post_action @ 0x20B72  (dispatched, 0 direct callers)
 *
 * Chapter 29 turn-cycle post-action handler, reached only through
 * data_fd2_chapter_post_action_handler_table[28] (entry @ 0x51B89 of the
 * table @ 0x51B19, indexed by data_fd2_chapter_current_chapter_id). The
 * dispatch site pushes one cdecl argument (0x1197A PUSH ESI) and cleans
 * it with ADD ESP,4 (0x11982); the body never reads it.
 *
 * Like chapters 18 and 23, it does not call the default
 * fd2_check_battle_end_condition: the whole win/lose decision is made
 * here with three independent writes to data_fd2_battle_end_code, in
 * this order:
 *
 *   1. If chapter event state bytes 0x12, 0x13 and 0x14 are all nonzero,
 *      write BATTLE_END_VICTORY. The drop events of the three chapter 29
 *      dragons set these bytes (handlers 0x49, 0x4D and 0x4E), so this
 *      means all three dragons are down. The && short-circuits like the
 *      original: the first zero byte skips the rest.
 *   2. If battle slot 0 (the protagonist) is dead, write
 *      BATTLE_END_DEFEAT.
 *   3. If battle slot 1 is dead, show page 9 of the chapter text and
 *      write BATTLE_END_DEFEAT.
 *
 * Steps 2 and 3 run after step 1, so a defeat written there replaces a
 * victory written in the same call.
 *
 * The slot numbers are indices into the battle runtime_char array, not
 * character ids. Before this battle the party-confirm menu calls
 * fd2_pin_required_char_to_party_slot1 with Yuni (every chapter after
 * chapter 26), so slot 1 holds Yuni. The event byte indices, slot numbers
 * and page number are fixed by the chapter's data, so they stay literals.
 * ---------------------------------------------------------------- */
void fd2_chapter_29_post_action(uint32 event_arg)
{
    (void)event_arg;

    /* event state bytes 0x12-0x14 = the three dragons are down (see header) */
    if (data_fd2_field_map_tile_event_consumed_flags_ptr[0x12] != 0 &&
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x13] != 0 &&
        data_fd2_field_map_tile_event_consumed_flags_ptr[0x14] != 0) {
        data_fd2_battle_end_code = BATTLE_END_VICTORY;
    }

    if (fd2_check_char_is_dead(0) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }

    /* battle slot 1 = Yuni (see header) */
    if (fd2_check_char_is_dead(1) != 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_30_post_action @ 0x20BF5  (dispatched, 0 direct callers)
 *
 * Chapter 30 (final battle) turn-cycle post-action handler. Reached via
 * data_fd2_chapter_post_action_handler_table[29] (table @ 0x51B19,
 * indexed by current_chapter_id). The dispatch site invokes the handler
 * with no real arguments; event_arg is the Watcom __CHK-prologue artifact
 * and is unused by the body.
 *
 * Like chapters 18/23/29, chapter 30 does NOT call the default
 * fd2_check_battle_end_condition — it implements the full win/lose decision
 * itself with three sequential, independent flag writes to game_event_flag
 * (0x53ECC), in this exact order (later writes override earlier):
 *
 *   1. WIN: if the final boss (空魔神) runtime_char[0x14] is dead, set the
 *      flag to 2.
 *   2. LOSE: if the protagonist (索爾) runtime_char[0] is dead, set the flag
 *      to 1. This runs after step 1, so a protagonist death overrides a WIN.
 *   3. LOSE + dialog: if the second main (悠妮) runtime_char[1] is dead, show
 *      data_fd2_current_chapter_text_ptr page 7 (the special "lost ally" ending text) and
 *      set the flag to 1. Runs after steps 1-2.
 *
 * Because the WIN stage is written FIRST and the two LOSE stages run after,
 * a protagonist/ally death OVERRIDES a boss-kill WIN (lose-overrides-win,
 * the inverse of chapters 18/23 which write WIN last). Deadness is queried
 * through fd2_check_char_is_dead (runtime_char[idx].flags bit0) for all three
 * slots; the body reads no bFlags inline. The dialog call uses the chapter's
 * standard glyph geometry (render base 0xA0000, pitch 0x140, glyph params
 * 0xCD/0x4C/0x4A, height 0x13) with blink_flag = 1.
 * ---------------------------------------------------------------- */
void fd2_chapter_30_post_action(uint32 event_arg)
{
    (void)event_arg;

    if (fd2_check_char_is_dead(0x14) != 0) {
        data_fd2_battle_end_code = BATTLE_END_VICTORY;
    }

    if (fd2_check_char_is_dead(0) != 0) {
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }

    if (fd2_check_char_is_dead(1) != 0) {
        fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, 7, SCREEN_BASE, SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_end_code = BATTLE_END_DEFEAT;
    }
}

/* ----------------------------------------------------------------
 * data_fd2_battle_end_code @ 0x53ECC  (4-byte dword)
 *
 * Battle end code (enum battle_end_code); it has no chapter event use. Set by
 * fd2_check_battle_end_condition and the per-chapter post-action handlers
 * in this file, and read by main (chapter-clear vs chapter-switch
 * dispatch) and fd2_run_full_turn_cycle (NPC/enemy/new-turn phase gate).
 *
 * Values:  0 = BATTLE_END_CONTINUE: battle continues
 *          1 = BATTLE_END_DEFEAT: protagonist dead -> game over
 *          2 = BATTLE_END_VICTORY: all enemies dead -> chapter end
 *
 * Zero-initialized in the image; every access is a full 32-bit dword
 * (MOV/CMP dword ptr [0x53ECC]); first runtime use is always a write.
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_end_code; /* enum battle_end_code */

/*
 * misc.c — Miscellaneous utility functions
 */

#include "fd2.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <conio.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_debug_print_ans_and_length @ 0x16F0B
 *
 * Debugging aid left in the executable: nothing calls it. Converts value
 * to its decimal text, prints that text and the number of characters in
 * it on the text console (" Ans = <text>,   Length = <count>"), then
 * blocks in getch() until a key is pressed; the key is discarded.
 *
 * value is the integer to print. Returns nothing.
 * ---------------------------------------------------------------- */
void fd2_debug_print_ans_and_length(int value)
{
    char decimal_text[20];

    sprintf(decimal_text, "%d", value);
    printf(" Ans = %s,   Length = %d\n", decimal_text, strlen(decimal_text));
    getch();
}

/* ----------------------------------------------------------------
 * fd2_any_char_has_item @ 0x24B14  (3 callers)
 *
 * Returns 1 if any character in runtime_char_array[0..15] holds the
 * given item_id, else -1 (PARTY_LACKS_ITEM). Scans chars 0..15, calling
 * fd2_find_inventory_slot_with_item(char_idx, item_id) on each; on the
 * first char whose search returns a slot (!= -1) it returns 1 (PARTY_HAS_ITEM) at once,
 * otherwise -1 after all 16 chars miss. Used to detect plot-critical
 * items in party inventory (e.g. 天空之鑰 / ITEM_SKY_KEY) for story branches:
 * fd2_chapter_23_end, fd2_chapter_27_end, fd2_chapter_27_init.
 * ---------------------------------------------------------------- */
int /* enum party_item_result */ fd2_any_char_has_item(int item_id)
{
    int char_idx;

    for (char_idx = 0; char_idx < 0x10; char_idx++) {
        if (fd2_find_inventory_slot_with_item(char_idx, item_id) != INVENTORY_SLOT_NOT_FOUND) {
            return PARTY_HAS_ITEM;
        }
    }
    return PARTY_LACKS_ITEM;
}

/* ----------------------------------------------------------------
 * fd2_find_template_char_by_id @ 0x24BDE  (1 caller)
 *
 * Reports whether the party roster holds the character char_id.
 * Scans the roster entries 0 .. data_fd2_shared_menu_party_member_count-1
 * (runtime_char records in the buffer that
 * data_fd2_shared_menu_party_roster_buffer_ptr points to) and compares
 * each entry's char_id with the argument. Returns 1 at the first match,
 * 0 when no entry matches (also when the count is 0 or negative).
 *
 * char_id takes the values of enum char_id. It is compared as a full
 * 32-bit value with the zero-extended byte, so a value above 0xFF never
 * matches. The parameter carries no enum comment: enum char_id is
 * annotated on its one-byte storage (runtime_char), and an enum is
 * annotated on one width only.
 *
 * Same instruction sequence as fd2_check_party_has_char_id @ 0x33499;
 * the two copies live in different parts of the executable. The only
 * caller is fd2_chapter_23_end (0x24838), which asks whether 蜜蒂
 * (CHAR_MITTI) is in the party.
 * ---------------------------------------------------------------- */
int fd2_find_template_char_by_id(uint32 char_id)
{
    int i;

    for (i = 0; i < data_fd2_shared_menu_party_member_count; i++) {
        /* The roster pointer is read through its address as a runtime_char *:
         * converting the uint32 value instead adds the pointer to i * 0x50
         * (ADD EAX,[ptr]) where the original (0x24BFA-0x24C0A) keeps
         * i * 0x50 in EBX and addresses [EBX+EAX+8]. */
        if ((*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[i].char_id == char_id) {
            return 1;
        }
    }
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_check_party_has_char_id @ 0x33499  (7 callers)
 *
 * Reports whether the party roster holds the character char_id.
 * Scans the roster entries 0 .. data_fd2_shared_menu_party_member_count-1
 * (runtime_char records in the buffer that
 * data_fd2_shared_menu_party_roster_buffer_ptr points to) and compares
 * each entry's char_id with the argument. Returns 1 at the first match,
 * 0 when no entry matches (also when the count is 0 or negative).
 *
 * char_id takes the values of enum char_id. It is compared as a full
 * 32-bit value with the zero-extended byte, so a value above 0xFF never
 * matches. The parameter carries no enum comment: enum char_id is
 * annotated on its one-byte storage (runtime_char), and an enum is
 * annotated on one width only.
 *
 * Same instruction sequence as fd2_find_template_char_by_id @ 0x24BDE;
 * the two copies live in different parts of the executable. Unlike
 * fd2_require_char_id_in_active_party, it looks at the roster rather
 * than the battle runtime_char array and has no side effect.
 *
 * Callers ask about 凱麗 (CHAR_KELLY: fd2_chapter_15_init,
 * fd2_chapter_15_end) or 蜜蒂 (CHAR_MITTI: fd2_chapter_17_init,
 * fd2_chapter_17_end, fd2_chapter_17_post_action,
 * fd2_run_recruitment_or_branch_screen,
 * fd2_render_party_status_overview_content).
 * ---------------------------------------------------------------- */
uint32 fd2_check_party_has_char_id(uint32 char_id)
{
    int i;

    for (i = 0; i < data_fd2_shared_menu_party_member_count; i++) {
        /* The roster pointer is read through its address as a runtime_char *:
         * converting the uint32 value instead adds the pointer to i * 0x50
         * (ADD EAX,[ptr]) where the original (0x334B5-0x334C5) keeps
         * i * 0x50 in EBX and addresses [EBX+EAX+8]. */
        if ((*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[i].char_id == char_id) {
            return 1;
        }
    }
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_require_char_id_in_active_party @ 0x31DBE  (2 callers)
 *
 * Verifies a required char_id is in the active battle party
 * (runtime_char_array slots 1..max_chars). If missing, shows a
 * "you need [char-name]" portrait error dialog and returns 0; if
 * present, returns 1 with no dialog.
 *
 * max_chars = active-party iteration cap (caller passes 0x0F or
 * 0x13). req_char_id = required char_id (low byte). The scan checks
 * slots [1..max_chars]: slot 0 is the lord (always present, not
 * checked); slots 1..max_chars are the player-selected party from
 * the recruitment screen.
 *
 * On a miss it loads chapter portrait 0x4B, sets the dynamic per-char
 * portrait slot to (req_char_id & 0xFF) + 1, renders the "you need
 * [name]" dialog scene, raises the battle-tile-map input guard,
 * waits for an input dialog with blink, lowers the guard, then slides
 * the dialog out.
 *
 * Distinct from fd2_check_party_has_char_id @ 0x33499 (template/menu
 * scope, no side effect); this one checks the active battle scope and
 * emits an error dialog.
 *
 * Caller: fd2_run_recruitment_or_branch_screen @ 0x31CC2 / 0x31CFF
 * (required-class gate after commit).
 *
 * Cdecl, 2 stack params; char return. The binary's __CHK(0x30)
 * stack-probe prologue is compiler-generated and omitted here. EBX is
 * callee-saved.
 * ---------------------------------------------------------------- */
char fd2_require_char_id_in_active_party(uint32 max_chars, uint32 req_char_id)
{
    uint8 found;
    int iter;

    found = 0;
    for (iter = 0; iter < (int32)max_chars; iter++) {
        if (data_fd2_battle_runtime_char_array_ptr[iter + 1].char_id ==
            (uint8)req_char_id) {
            found = 1;
        }
    }
    if (found == 0) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        data_fd2_dialog_last_action_text_id_param = (req_char_id & 0xFF) + 1;
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHAR_MUST_DEPLOY,
                                 PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
                                 SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        data_fd2_battle_tile_map_ptr = (battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;
        fd2_wait_for_input_dialog_with_blink(0);
        data_fd2_battle_tile_map_ptr = 0;
        fd2_close_intro_dialog_with_slide_out();
    }
    return (char)found;
}

/* ----------------------------------------------------------------
 * fd2_count_selected_chars @ 0x320CE  (2 callers)
 *
 * Counts the members picked on the recruitment screen. sel_state is the
 * address of the screen's selection byte array: byte i belongs to menu
 * roster entry i + 1 (entry 0, the lord, is never listed), so the array
 * has data_fd2_shared_menu_party_member_count - 1 bytes, and a non-zero
 * byte means the member is picked. Returns the number of non-zero bytes.
 *
 * Callers:
 *   - fd2_render_recruitment_select_screen draws the "remaining" counter
 *     as the cap minus this count.
 *   - fd2_run_recruitment_or_branch_screen accepts the selection once the
 *     count reaches the cap after a toggle.
 *
 * In the original the loop exits into the MOV EAX,EBX / POP EBX / RET
 * tail of fd2_chapter_intro_menu_input_loop (0x2D85B), which lives in
 * another source file; here the function has its own.
 * ---------------------------------------------------------------- */
int fd2_count_selected_chars(uint32 sel_state)
{
    int count;
    int i;

    count = 0;
    for (i = 0; i < data_fd2_shared_menu_party_member_count - 1; i++) {
        /* Truth test, not "!= 0": the original compares the byte in
         * memory with 0 (CMP byte [ECX+EAX],0 at 0x320F3). */
        if (((const uint8 *)sel_state)[i]) {
            count++;
        }
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_reorder_party_by_selection @ 0x320FC  (1 caller)
 *
 * Reorders the party roster (the runtime_char records in the buffer
 * that data_fd2_shared_menu_party_roster_buffer_ptr points to) after the
 * recruitment screen: the members the player selected move to the front
 * and the others follow them. Entry 0 stays where it is; selected[i]
 * is the selection flag of roster entry i + 1, nonzero when selected.
 *
 * The whole roster buffer (ROSTER_CHAR_CAPACITY records) is first copied
 * into a heap snapshot. Two passes then walk the flags of entries
 * 1 .. member_count - 1 in order: the first copies every selected
 * entry from the snapshot into the next output slot, the second copies
 * every unselected one. Both passes share the output slot, which starts
 * at 1, so the selected entries keep their relative order in slots
 * 1 .. K and the unselected ones keep theirs after them. The snapshot
 * is freed before returning.
 *
 * The only caller is fd2_run_recruitment_or_branch_screen (0x31A74),
 * once the number of selected members reaches the required count; it
 * passes its own selection_state array.
 * ---------------------------------------------------------------- */
void fd2_reorder_party_by_selection(const uint8 *selected)
{
    runtime_char *snapshot;
    int iter;
    int out_slot;

    out_slot = 1;
    snapshot = (runtime_char *)malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    memmove(snapshot, (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
            ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);

    /* The roster pointer is read through its address as a runtime_char *:
     * converting the uint32 value instead adds it straight from memory
     * (ADD EAX,[ptr]) where the original (0x32167-0x3216D, 0x321AE-0x321B4)
     * loads it into EDX first and adds the register. */
    for (iter = 0; iter < data_fd2_shared_menu_party_member_count - 1; iter++) {
        /* Truth test, not != 0: the original tests the byte in memory
         * (0x32145 CMP byte ptr [EBX+EBP],0). */
        if (selected[iter]) {
            memmove(&(*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[out_slot],
                    &snapshot[iter + 1], RUNTIME_CHAR_SIZE);
            out_slot++;
        }
    }

    for (iter = 0; iter < data_fd2_shared_menu_party_member_count - 1; iter++) {
        if (selected[iter] == 0) {
            memmove(&(*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[out_slot],
                    &snapshot[iter + 1], RUNTIME_CHAR_SIZE);
            out_slot++;
        }
    }

    free(snapshot);
}

/* ----------------------------------------------------------------
 * fd2_pin_required_char_to_party_slot1 @ 0x321C8  (1 caller)
 *
 * Pins the character whose char_id == char_id into menu/template
 * roster slot 1 and shifts the remaining non-lord chars down to slots
 * 2..N-1. Slot 0 (the lord) is never touched.
 *
 * It scans the active battle roster
 * (data_fd2_battle_runtime_char_array_ptr) over slots
 * [1, menu_party_member_count) for the entry whose char_id byte
 * (+0x08) matches char_id, recording match_idx (the loop runs to the
 * end with no early-out, so the LAST match wins; char_ids are unique in
 * practice so 0 or 1 match exists). It snapshots the template roster
 * (data_fd2_shared_menu_party_roster_buffer_ptr, 0x50-byte entries)
 * into a 0xA00-byte temp (0xA00/0x50 = 0x20 = 32 entries), copies the
 * matched snapshot entry into roster slot 1, then packs every other
 * snapshot entry [1..N-1] (skipping match_idx) into slots 2.. in order.
 * The temp is freed.
 *
 * It then reloads the portrait sprite cache to match the new roster
 * order: free(data_fd2_portrait_sprite_cache); reopen FDICON.B24; reset
 * portrait_cache_count to 0; for each roster slot [0, member_count)
 * call fd2_load_portrait_to_cache(roster[slot].portrait_id (+0x07), fp);
 * fclose(fp).
 *
 * char_id = required char_id (low byte; this is a char_id, NOT a
 * class/job id). The runtime roster slot i and template roster slot i
 * reference the same char, so the search index maps directly to the
 * reorder index.
 *
 * Caller: fd2_run_recruitment_or_branch_screen @ 0x31D2A / 0x31D34
 * (post-confirm, after the required-char-id check passes).
 *
 * Cdecl, 1 stack param; void return. The binary's __CHK(0x20) stack-
 * probe prologue is compiler-generated and omitted here. EBX/ESI are
 * callee-saved.
 * ---------------------------------------------------------------- */
void fd2_pin_required_char_to_party_slot1(uint32 char_id)
{
    void *snapshot;
    int iter;
    FILE *fp;
    uint8 match_idx;
    uint8 out_slot;

    match_idx = 0;
    out_slot = 2;

    for (iter = 1; iter < (int32)data_fd2_shared_menu_party_member_count;
         iter++) {
        if (data_fd2_battle_runtime_char_array_ptr[iter].char_id ==
            (uint8)char_id) {
            match_idx = (uint8)iter;
        }
    }

    snapshot = malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    memmove(snapshot,
            (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
            ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    memmove((void *)(data_fd2_shared_menu_party_roster_buffer_ptr + RUNTIME_CHAR_SIZE),
            (void *)((uint32)match_idx * 0x50 + (uint32)snapshot), RUNTIME_CHAR_SIZE);

    for (iter = 1; iter < (int32)data_fd2_shared_menu_party_member_count;
         iter++) {
        if ((uint32)iter != match_idx) {
            memmove((void *)((uint32)out_slot * 0x50 +
                             data_fd2_shared_menu_party_roster_buffer_ptr),
                    (void *)((uint32)iter * 0x50 + (uint32)snapshot), RUNTIME_CHAR_SIZE);
            out_slot++;
        }
    }

    free(snapshot);

    free((void *)data_fd2_portrait_sprite_cache);
    fp = fopen("FDICON.B24", "rb");
    data_fd2_resource_portrait_cache_count = 0;
    for (iter = 0;
         iter < (int32)data_fd2_shared_menu_party_member_count; iter++) {
        fd2_load_portrait_to_cache(
            *(uint8 *)(data_fd2_shared_menu_party_roster_buffer_ptr +
                       iter * 0x50 + 7),
            (uint32)fp);
    }
    fclose(fp);
}

/* ----------------------------------------------------------------
 * fd2_delay_400ms @ 0x353CC
 *
 * Waits 400 milliseconds through the CRT delay(ms) @ 0x375B2.
 *
 * No instruction in the original calls 0x353CC. It is entered three ways:
 *   - JMP 0x353CC at 0x35893, the tail of
 *     fd2_cinematic_chapter_portrait_dump_with_white_flash (its src/ writes
 *     the tail as a call to this function);
 *   - falling through from fd2_chapter_event_handler_36__ch24_cinematic,
 *     whose last pan ends at 0x353C9 just before this entry;
 *   - the CALL at 0x353D1 (with its cleanup and RET) is also reached by
 *     JMP from fd2_chapter_event_handler_1b__ch8_cinematic (0x34A09, after
 *     PUSH 0x64) and fd2_chapter_event_handler_1f__ch9_reinforcement
 *     (0x34BDD, after PUSH 0xC8), which src/ writes as inline delay calls.
 * ---------------------------------------------------------------- */
void fd2_delay_400ms(void)
{
    delay(400);
}

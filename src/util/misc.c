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
 * Reports whether any of the character slots 0..15 carries item_id in
 * its inventory. Calls fd2_find_inventory_slot_with_item(char_idx,
 * item_id) for each slot in order and returns PARTY_HAS_ITEM (1) as soon
 * as one search finds a slot; returns PARTY_LACKS_ITEM (-1) when all 16
 * searches return INVENTORY_SLOT_NOT_FOUND.
 *
 * item_id takes the values of enum item_id (annotated on its one-byte
 * storage, so the int parameter carries no enum comment). All three
 * callers ask for 天空之鑰 (ITEM_SKY_KEY) to pick a story branch:
 * fd2_chapter_23_end, fd2_chapter_27_end and fd2_chapter_27_init.
 * ---------------------------------------------------------------- */
int /* enum party_item_result */ fd2_any_char_has_item(int item_id)
{
    int char_idx;

    /* 0x10 (0x24B29) stays a literal: it is the party slot count of
     * chapters 23 and 27, the only callers, written into the code. The
     * party slot count comes from each chapter's deployment data (4..20),
     * so it is not a fixed rule constant. */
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
 * Checks that the character req_char_id is among the members picked on
 * the recruitment screen. Returns 1 when it is; otherwise shows the
 * error dialog "<name> must deploy in this chapter" and returns 0.
 *
 * The scan reads records 1 .. max_chars through
 * data_fd2_battle_runtime_char_array_ptr. Before calling the
 * recruitment screen, fd2_chapter_transition_menu and
 * fd2_enter_town_facility point that
 * pointer at the party roster buffer, and fd2_reorder_party_by_selection
 * has just moved the picked members to roster entries 1 .. max_chars,
 * so the scan covers exactly the picked members. Entry 0 (the lord) is
 * never picked and is not scanned. max_chars is the number of members
 * to pick (RECRUIT_SELECT_COUNT or RECRUIT_SELECT_COUNT_CH28),
 * compared as a signed value; req_char_id is compared with each
 * record's char_id. The loop does not stop at the first match. The
 * 1-byte found flag is returned zero-extended to the whole EAX
 * (0x31E77), so the caller uses the full register.
 *
 * On a miss:
 *   - opens the dialog with the system speaker's portrait
 *     (UNIT_SYSTEM_SPEAKER);
 *   - stores req_char_id + 1 in
 *     data_fd2_dialog_last_action_text_id_param: the
 *     EMBED_LAST_ACTION_TEXT code of text page
 *     GAME_TEXT_CHAR_MUST_DEPLOY inserts that page, and page
 *     char_id + 1 is the character's name;
 *   - shows the page in the right-hand portrait dialog text area;
 *   - paints portrait frame 0;
 *   - waits for a key with data_fd2_battle_tile_map_ptr set to
 *     BATTLE_TILE_MAP_DIALOG_ONLY, then sets it to 0 rather than
 *     restoring the value it had (0x31E54 / 0x31E68); the chapter
 *     transition code that opens the recruitment screen has already
 *     freed the tile map and set the pointer to 0;
 *   - slides the dialog out.
 *
 * fd2_check_party_has_char_id @ 0x33499 answers a similar question for
 * the whole roster, with no dialog.
 *
 * Caller: fd2_run_recruitment_or_branch_screen (calls at 0x31CB9 and
 * 0x31CCA), once the selection is confirmed; it asks for the chapter's
 * required member.
 * ---------------------------------------------------------------- */
int fd2_require_char_id_in_active_party(uint32 max_chars, uint8 /* enum char_id */ req_char_id)
{
    uint8 found;
    int i;

    found = 0;
    for (i = 0; i < (int32)max_chars; i++) {
        if (data_fd2_battle_runtime_char_array_ptr[i + 1].char_id == req_char_id) {
            found = 1;
        }
    }
    if (found == 0) {
        fd2_dialog_open_speaker_portrait(UNIT_SYSTEM_SPEAKER);
        data_fd2_dialog_last_action_text_id_param = req_char_id + 1;
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHAR_MUST_DEPLOY,
                                 PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
                                 SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        data_fd2_battle_tile_map_ptr = (battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;
        fd2_wait_for_input_dialog_with_blink(0);
        data_fd2_battle_tile_map_ptr = 0;
        fd2_close_intro_dialog_with_slide_out();
    }
    return found;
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
 * tail of fd2_town_facility_menu_input_loop (0x2D85B), which lives in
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
 * Moves the character whose char_id is char_id into slot 1 of the party
 * roster (the runtime_char records in the buffer that
 * data_fd2_shared_menu_party_roster_buffer_ptr points to) and shifts the
 * other members after it, keeping their order. Slot 0 (the lord) stays
 * where it is.
 *
 * The match is found in the battle runtime_char array, not in the
 * roster: slots 1 .. member_count - 1 of
 * data_fd2_battle_runtime_char_array_ptr are compared by char_id, and
 * slot i there is the same character as roster slot i. The loop has no
 * early exit, so the last match wins. With no match match_idx stays 0:
 * slot 1 then receives a copy of the lord and every other member moves
 * down one slot, so the last one falls off the member count.
 *
 * The whole roster buffer (ROSTER_CHAR_CAPACITY records) is copied into
 * a heap snapshot first. The matched record goes to slot 1; then every
 * snapshot record 1 .. member_count - 1 except the match is copied in
 * order from slot 2 on. The snapshot is freed.
 *
 * The roster order decides which sprite fills each slot of the
 * FDICON.B24 sprite cache, so the cache is rebuilt: the old cache is
 * freed, the count reset to 0, and fd2_load_map_sprites_to_cache loads the
 * form_id of every roster slot 0 .. member_count - 1 in order. The
 * fopen result is used without a NULL check.
 *
 * char_id is a uint8: the caller pushes a dword, but the original reads
 * only its low byte (0x321D7 MOV CL,byte ptr [ESP+0x14]). The only
 * caller is fd2_run_recruitment_or_branch_screen (0x31D2A, 0x31D34):
 * after the party is confirmed it pins the character the chapter
 * requires (chapter 26 pins Yuni, then Azimegi).
 * ---------------------------------------------------------------- */
void fd2_pin_required_char_to_party_slot1(uint8 /* enum char_id */ char_id)
{
    runtime_char *snapshot;
    int iter;
    FILE *fp;
    uint8 match_idx;
    uint8 out_slot;

    match_idx = 0;
    out_slot = 2;
    for (iter = 1; iter < data_fd2_shared_menu_party_member_count; iter++) {
        if (data_fd2_battle_runtime_char_array_ptr[iter].char_id == char_id) {
            match_idx = (uint8)iter;
        }
    }

    snapshot = (runtime_char *)malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    memmove(snapshot, (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
            ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);

    /* Both destinations are byte offsets from the roster pointer, read
     * through its address as a uint8 *. With that form the packing loop
     * computes out_slot * 0x50 in EDX and loads the pointer into EAX as
     * the original does (0x3228B-0x3229A); writing either destination as
     * a runtime_char * index or the uint32 value plus an offset computes
     * in EAX and loads the pointer into EDX, or adds it from memory.
     * Slot 1 is the pointer plus one record (0x3224E-0x32253). */
    memmove(*(uint8 **)&data_fd2_shared_menu_party_roster_buffer_ptr + RUNTIME_CHAR_SIZE,
            &snapshot[match_idx], RUNTIME_CHAR_SIZE);
    for (iter = 1; iter < data_fd2_shared_menu_party_member_count; iter++) {
        if (iter != match_idx) {
            memmove(*(uint8 **)&data_fd2_shared_menu_party_roster_buffer_ptr
                        + out_slot * RUNTIME_CHAR_SIZE,
                    &snapshot[iter], RUNTIME_CHAR_SIZE);
            out_slot++;
        }
    }

    free(snapshot);

    free(data_fd2_map_sprite_cache);
    fp = fopen("FDICON.B24", "rb");
    data_fd2_resource_map_sprite_cache_count = 0;
    /* form_id of roster slot iter, as a byte offset from the roster
     * pointer with the field offset first: the original loads the pointer
     * into ECX before computing iter * 0x50 (0x322E5-0x322F5); the other
     * forms load it after the index or add it from memory. */
    for (iter = 0; iter < data_fd2_shared_menu_party_member_count; iter++) {
        fd2_load_map_sprites_to_cache(
            *(*(uint8 **)&data_fd2_shared_menu_party_roster_buffer_ptr
              + offsetof(runtime_char, form_id) + iter * RUNTIME_CHAR_SIZE),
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
 *     fd2_cinematic_place_spawn_group_with_white_flash (its src/ writes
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

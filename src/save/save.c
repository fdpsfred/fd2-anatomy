/*
 * save.c — FD2 chapter-end persistence of battle-runtime char state.
 */

#include "fd2.h"
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_save_runtime_char_to_template @ 0x11506 (24 callers)
 *
 * Writes the battlefield state of every unit back into the party
 * roster at chapter end. Every unit in the battlefield array (all
 * teams) is matched against every roster entry by char_id; for each
 * match the whole runtime_char record is copied over the roster
 * entry, then:
 *   - every status_turns slot (AP/DP/DX boosts, poison, paralysis,
 *     silence) is cleared;
 *   - every flag except CHARFLAG_DEAD is cleared;
 *   - hp_current is refilled to hp_max unless the unit is dead;
 *   - mp_current is always refilled to mp_max;
 *   - fd2_recompute_runtime_char_total_stats rederives the totals
 *     of that roster entry.
 *
 * Exception: when the matched unit is 索爾 (CHAR_SOL) and he is dead
 * on the battlefield (fd2_check_char_is_dead), his roster entry is
 * left untouched.
 *
 * Called at the end of chapters 1-29; the endings of chapters 6, 8, 9, 22
 * and 28 reach the call in code shared with another chapter's ending.
 * ---------------------------------------------------------------- */
void fd2_save_runtime_char_to_template(void)
{
    int unit_idx;
    int roster_idx;
    runtime_char *unit;
    runtime_char *roster_entry;

    for (unit_idx = 0; unit_idx < data_fd2_battle_runtime_char_count; unit_idx++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[unit_idx];

        for (roster_idx = 0; roster_idx < data_fd2_shared_menu_party_member_count;
             roster_idx++) {
            /* The roster pointer is read through its address as a
             * runtime_char *: converting the uint32 value instead adds it
             * straight from memory, where the original loads it into EAX
             * first (0x1154E-0x11553). */
            roster_entry =
                &(*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[roster_idx];

            if (unit->char_id != roster_entry->char_id) {
                continue;
            }
            if (unit->char_id == CHAR_SOL
                && fd2_check_char_is_dead((uint32)unit_idx) != 0) {
                continue;
            }
            memmove(roster_entry, unit, RUNTIME_CHAR_SIZE);
            memset(roster_entry->status_turns, 0, sizeof(roster_entry->status_turns));
            roster_entry->flags &= CHARFLAG_DEAD;
            if (roster_entry->flags != CHARFLAG_DEAD) {
                roster_entry->hp_current = roster_entry->hp_max;
            }
            roster_entry->mp_current = roster_entry->mp_max;
            fd2_recompute_runtime_char_total_stats((uint32)roster_idx);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_save_compute_checksum @ 0x4dbb9 (4 callers)
 *
 * Computes the checksum of the FD2.SAV save buffer: the sum of every
 * byte except the last 4, each byte zero-extended and added into a
 * 32-bit total that wraps on overflow. The last 4 bytes are the uint32
 * checksum field itself (SAVE_FILE_CHECKSUM_OFFSET). The two save
 * paths store the result there; of the loads only the title menu (0x1FDE4) and the battle
 * save (0x100AD) compare it. All four callers pass size = SAVE_FILE_SIZE, so the sum covers
 * bytes 0 to SAVE_FILE_CHECKSUM_OFFSET - 1.
 *
 * Extreme inputs: the byte count is size - 4 in the 32-bit ECX
 * (0x4DBC6 SUB ECX,4) and the loop tests it at the end (0x4DBD0 LOOP),
 * so size == 4 sums 2^32 bytes and any size below 4 wraps to a count
 * near 2^32; there is no check on size or on the buffer bounds.
 *
 * Hand-written assembly in the original (no __CHK stack probe): it
 * builds its own PUSH EBP / MOV EBP,ESP frame, sums with a LODSB /
 * ADD EBX,EAX / LOOP string loop (0x4DBCD-0x4DBD0) that WPP386 cannot
 * produce from portable C, and accumulates in EBX without restoring it.
 * The default build is the whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one; the portable
 * C version is compiled only with FD2_PORTABLE_C. Neither version saves
 * EBX, and the declaration in save.h (modify [eax ebx ecx edx]) tells
 * every caller so. The original also copies the buffer address into EDI
 * (0x4DBC1) and never reads it before restoring EDI. LODSB steps ESI by
 * the direction flag, so the two versions agree when the flag is clear,
 * as it always is in the game.
 *
 * Args: buf = address of the byte buffer; size = its total length,
 * including the 4 trailing checksum bytes.
 * Returns: the 32-bit byte sum.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    uint8 *cursor;
    uint32 remaining;
    uint32 checksum;

    cursor = (uint8 *)buf;
    remaining = size - 4;   /* the uint32 checksum field at the end is not summed */
    checksum = 0;
    do {
        checksum = checksum + *cursor;
        remaining = remaining - 1;
        cursor = cursor + 1;
    } while (remaining != 0);
    return checksum;
}
#else
extern uint32 fd2_save_compute_checksum_body(void);
#pragma aux fd2_save_compute_checksum_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push esi" \
    "push edi" \
    "mov esi,[ebp+8]" \
    "mov edi,esi" \
    "mov ecx,[ebp+0ch]" \
    "sub ecx,4" \
    "xor ebx,ebx" \
    "xor eax,eax" \
    "C1: lodsb" \
    "add ebx,eax" \
    "loop C1" \
    "mov eax,ebx" \
    "pop edi" \
    "pop esi" \
    "pop ebp" \
    value [eax] \
    modify [eax ebx ecx];

#pragma off (check_stack)
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    return fd2_save_compute_checksum_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_save_crypt_buffer @ 0x4DBD8 (6 callers)
 *
 * Encrypts or decrypts the FD2.SAV image in place. A 16-bit keystream
 * state starts at 0xA5 (0x4DBE5) and, before each byte, takes one step
 * state = ROL16(state + 0x9014, 3) (0x4DBEA, 0x4DBEF), the same step as
 * fd2_advance_rng_state but on a register copy that never touches
 * data_fd2_shared_rng_seed. The low byte of the new state is XORed into
 * the buffer byte (0x4DBF3). The keystream depends only on the fixed
 * starting state, so the routine is its own inverse: the callers run
 * it once after reading the file (decrypt) and before writing it
 * (encrypt). fd2_save_current_state_to_slot runs it once more after the
 * write to get the plain image back (0x3016F); the save command of the
 * battle menu frees the buffer after the write instead (0x1A131).
 * The three keystream parameters are kept as literals, like the step
 * constants of fd2_advance_rng_state.
 *
 * Edge cases: the loop tests its count at the bottom (LOOP at 0x4DBF6)
 * on the 32-bit ECX, so size 0 processes 2^32 bytes; there is no range
 * check on buf or size. Every caller passes SAVE_FILE_SIZE.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the
 * body is an LODSB / 16-bit ADD DX / ROL DX,3 / XOR AL,DL / STOSB /
 * LOOP string-instruction loop with ESI and EDI both pointing at the
 * buffer, which WPP386 9.5a does not produce from C. The default build
 * keeps the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The body saves ESI and EDI and
 * changes EAX, ECX and EDX; the declaration in save.h (#pragma aux ...
 * modify [eax ebx ecx edx]) is the one every hand-written function
 * called from C carries. There is no return value: the original leaves
 * the last encrypted byte in AL and the last keystream state in DX,
 * which no caller reads, and the portable C version does not reproduce
 * them. Both versions match only with the direction flag clear on
 * entry, as the C runtime keeps it.
 *
 * Args: buf  = address of the byte buffer, read and written in place
 *       size = number of bytes to process
 * Returns: nothing.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_save_crypt_buffer(uint32 buf, uint32 size)
{
    uint16 key_state;
    uint8 *cursor;

    key_state = 0xa5;
    cursor = (uint8 *)buf;
    do {
        key_state = (uint16)(key_state + 0x9014);
        key_state = (uint16)((key_state << 3) | (key_state >> 13));
        *cursor = (uint8)(*cursor ^ (uint8)key_state);
        size = size - 1;
        cursor = cursor + 1;
    } while (size != 0);
}
#else
extern void fd2_save_crypt_buffer_body(void);
#pragma aux fd2_save_crypt_buffer_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push esi" \
    "push edi" \
    "mov esi,[ebp+8]" \
    "mov edi,esi" \
    "mov ecx,[ebp+0ch]" \
    "mov dx,0a5h" \
    "S1: lodsb" \
    "add dx,9014h" \
    "rol dx,3" \
    "xor al,dl" \
    "stosb" \
    "loop S1" \
    "pop edi" \
    "pop esi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_save_crypt_buffer(uint32 buf, uint32 size)
{
    fd2_save_crypt_buffer_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_battle_reset_tile_transient_state @ 0x4DBFC (15 callers)
 *
 * Clears the battle marks of every tile of a battle tile map in place,
 * keeping only the map data loaded from FDFIELD.DAT. Every caller passes
 * data_fd2_battle_tile_map_ptr. For each battle_tile:
 *   - range_mark = BATTLE_TILE_NOT_IN_RANGE (no movement or target range);
 *   - flags &= BATTLE_TILE_EVENT_MASK: keeps the tile event number and
 *     clears bits 5-7 (BATTLE_TILE_FLAG_UNIT, BATTLE_TILE_FLAG_UNIT_ADJACENT
 *     and bit 5);
 *   - the high byte of tile_word &= BATTLE_TILE_ID_MASK >> 8: keeps the two
 *     high tile-id bits and clears the path weight
 *     (BATTLE_TILE_PATH_WEIGHT_MASK); the low byte is neither read nor
 *     written.
 * The header is only read.
 *
 * The tile count is the 8-bit MUL of the low bytes of width and height
 * (0x4DC07-0x4DC0C, AX = AL * AH after XOR EAX,EAX), so it is at most
 * 255 * 255 and the high bytes of both header words are ignored. The
 * loop tests at the end with a 32-bit LOOP (0x4DC2D): a product of 0
 * (width or height with a low byte of 0) runs it 2^32 times, writing far
 * past the map. Nothing checks the dimensions; every caller passes a
 * loaded map.
 *
 * Hand-written assembly in the original (no __CHK stack probe): MOV
 * EBP,ESP and XOR EAX,EAX / MOV ECX,EAX are encoded 8B EC, 33 C0, 8B C8;
 * ESI and EBX are pushed and popped but never used; 0xFF is loaded into
 * AL once before the loop, the tile is addressed as [EDI+1..3] and
 * advanced by ADD EDI,4, and the loop is a LOOP. The default build keeps
 * the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. The original changes EAX and ECX without saving them
 * and restores EDI, ESI and EBX; the declaration in save.h is the
 * #pragma aux ... modify [eax ebx ecx edx] line every C-called
 * hand-written function carries. No value is returned.
 *
 * Args:    tile_map  address of the battle_tile_map
 * Returns: nothing
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_battle_reset_tile_transient_state(uint32 tile_map)
{
    uint8 *map;
    uint8 *tile;
    uint32 tile_count;

    map = (uint8 *)tile_map;
    /* 8-bit MUL of the low bytes of width and height (0x4DC0C). */
    tile_count = (uint16)(map[offsetof(battle_tile_map, width)] * map[offsetof(battle_tile_map, height)]);
    tile = map + offsetof(battle_tile_map, tiles);
    do {
        tile[offsetof(battle_tile, range_mark)] = BATTLE_TILE_NOT_IN_RANGE;
        tile[offsetof(battle_tile, flags)] = (uint8)(tile[offsetof(battle_tile, flags)] & BATTLE_TILE_EVENT_MASK);
        /* High byte of tile_word only (0x4DC21-0x4DC27). */
        tile[offsetof(battle_tile, tile_word) + 1] = (uint8)(tile[offsetof(battle_tile, tile_word) + 1] & (BATTLE_TILE_ID_MASK >> 8));
        tile_count = tile_count - 1;
        tile = tile + sizeof(battle_tile);
    } while (tile_count != 0);
}
#else
extern void fd2_battle_reset_tile_transient_state_body(void);
#pragma aux fd2_battle_reset_tile_transient_state_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push edi" \
    "push esi" \
    "push ebx" \
    "mov edi,[ebp+8]" \
    "xor eax,eax" \
    "mov al,[edi]" \
    "mov ah,[edi+2]" \
    "mul ah" \
    "mov ecx,eax" \
    "add edi,4" \
    "mov al,0ffh" \
    "R1: mov [edi+3],al" \
    "mov ah,[edi+2]" \
    "and ah,1fh" \
    "mov [edi+2],ah" \
    "mov ah,[edi+1]" \
    "and ah,3" \
    "mov [edi+1],ah" \
    "add edi,4" \
    "loop R1" \
    "pop ebx" \
    "pop esi" \
    "pop edi" \
    "pop ebp" \
    modify [eax ecx];

#pragma off (check_stack)
void fd2_battle_reset_tile_transient_state(uint32 tile_map)
{
    fd2_battle_reset_tile_transient_state_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_save_current_state_to_slot @ 0x30012 (2 callers)
 *
 * The save command: lets the player pick one of the SAVE_SLOT_COUNT
 * slots of FD2.SAV and writes the current party roster and scalar game
 * state into it, as many times as the player wants. __cdecl, void
 * return. One stack argument, use_dialog_blink_wait: only its low byte
 * is used (MOVZX at 0x30090), passed on unchanged as the slot selector's
 * key-reading mode (0: the selector reads keys itself with INT 16h;
 * non-zero: it waits through fd2_wait_for_input_dialog_with_blink).
 * fd2_chapter_transition_menu passes 0 (0x2CCB4);
 * fd2_run_town_tavern_menu pushes EAX at 0x2FD92, which is 1
 * there: it passed CMP EAX,1 at 0x2FD6E and equals
 * data_fd2_ui_menu_cursor_idx (TAVERN_OPTION_SAVE) by the compare at
 * 0x2FD8A; the C source passes the literal 1.
 *
 * Flow:
 *   1. Allocate a SAVE_FILE_SIZE buffer (the result is not checked) and
 *      read FD2.SAV into it, decrypting it in place
 *      (fd2_save_crypt_buffer). When the file cannot be opened the whole
 *      buffer is filled with SAVE_SLOT_EMPTY, so every slot shows as
 *      empty.
 *   2. Reset data_fd2_ui_menu_cursor_idx to slot 0 once, then loop:
 *      fd2_save_slot_selector_ui leaves the chosen slot in
 *      data_fd2_ui_menu_cursor_idx and returns MENU_SELECT_CONFIRMED, or
 *      MENU_SELECT_CANCELLED on Esc. The next round starts on the slot
 *      chosen last.
 *   3. On a confirmed slot: copy the whole party roster into the slot
 *      record, store the chapter id, member count, gold and the four
 *      option flags after it (the rest of the record is not written),
 *      then open FD2.SAV for writing (the result is not checked), store
 *      the checksum of the plaintext at SAVE_FILE_CHECKSUM_OFFSET,
 *      encrypt, write the whole buffer, close, and decrypt again so the
 *      buffer is plaintext for the next round.
 *   4. In a chapter with a town (flag 0 in
 *      data_fd2_chapter_no_town_flag_table) close the selector
 *      panel and show the "saved" message (GAME_TEXT_RECORD_SAVED) with
 *      the camp speaker's portrait, waiting for a key.
 *   5. Every round ends with fd2_close_intro_dialog_with_slide_out; the
 *      loop repeats until the selector returns MENU_SELECT_CANCELLED,
 *      then the buffer is freed.
 * ---------------------------------------------------------------- */
void fd2_save_current_state_to_slot(uint32 use_dialog_blink_wait)
{
    uint8 *save_buf;
    FILE *fp;
    int /* enum menu_select_result */ slot_result;
    uint8 *slot;   /* the chosen save_slot_record, then its chapter_id */

    save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
    fp = fopen("FD2.SAV", "rb");
    /* 0x30047: the read comes first and JZ jumps to the memset after it. */
    if (fp != NULL) {
        fread(save_buf, 1, SAVE_FILE_SIZE, fp);
        fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
        fclose(fp);
    } else {
        memset(save_buf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        slot_result = fd2_save_slot_selector_ui((uint32)save_buf,
                                                (uint8)use_dialog_blink_wait);
        if (slot_result != MENU_SELECT_CANCELLED) {
            /* 0x300AA-0x300C6: the product first, then LEA of the area start. */
            slot = data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE
                   + (save_buf + SAVE_SLOT_AREA_OFFSET);
            memmove(slot, (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                    ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
            /* 0x300DC: the original advances the slot pointer itself past the
               roster to chapter_id (ADD EBX,0xA00) and stores the scalar fields
               of save_slot_record relative to that. */
            slot += offsetof(save_slot_record, chapter_id);
            slot[0] = (uint8)data_fd2_chapter_current_chapter_id;
            slot[offsetof(save_slot_record, party_member_count) - offsetof(save_slot_record, chapter_id)] =
                (uint8)data_fd2_shared_menu_party_member_count;
            *(int32 *)(slot + offsetof(save_slot_record, party_gold) - offsetof(save_slot_record, chapter_id)) =
                data_fd2_shared_party_total_gold;
            slot[offsetof(save_slot_record, terrain_hud_user_enabled) - offsetof(save_slot_record, chapter_id)] =
                data_fd2_ui_terrain_hud_user_enabled;
            slot[offsetof(save_slot_record, game_speed_flag) - offsetof(save_slot_record, chapter_id)] =
                data_fd2_ui_game_speed_flag;
            slot[offsetof(save_slot_record, bgm_enabled_flag) - offsetof(save_slot_record, chapter_id)] =
                data_fd2_audio_bgm_enabled_flag;
            slot[offsetof(save_slot_record, sfx_enabled_flag) - offsetof(save_slot_record, chapter_id)] =
                data_fd2_audio_sfx_enabled_flag;

            fp = fopen("FD2.SAV", "wb");
            *(uint32 *)(save_buf + SAVE_FILE_CHECKSUM_OFFSET) =
                fd2_save_compute_checksum((uint32)save_buf, SAVE_FILE_SIZE);
            fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
            fwrite(save_buf, 1, SAVE_FILE_SIZE, fp);
            fclose(fp);
            fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);

            /* 0x3017C: CMP byte [..],0 is the !x form; flag 0 is a chapter with a town. */
            if (!data_fd2_chapter_no_town_flag_table[data_fd2_chapter_current_chapter_id]) {
                fd2_close_intro_dialog_with_slide_out();
                fd2_dialog_open_speaker_portrait(
                    data_fd2_ui_town_menu_speaker_portrait_id_table[0]);
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_RECORD_SAVED,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
            }
        }
        fd2_close_intro_dialog_with_slide_out();
    } while (slot_result != MENU_SELECT_CANCELLED);

    free(save_buf);
}

/* ----------------------------------------------------------------
 * fd2_load_state_from_selected_slot @ 0x301f4 (1 caller)
 *
 * The tavern's load option: lets the player pick an FD2.SAV slot and
 * restores the game state stored in it, the inverse of
 * fd2_save_current_state_to_slot. Takes no arguments and returns
 * nothing. Its only caller is fd2_run_town_tavern_menu, for
 * TAVERN_OPTION_LOAD.
 *
 * The whole save file is read into a SAVE_FILE_SIZE heap buffer and
 * decrypted with fd2_save_crypt_buffer; when FD2.SAV cannot be opened
 * the buffer is filled with SAVE_SLOT_EMPTY instead, so every slot
 * reads as empty. The cursor starts on slot 0 and the slot selector
 * (fd2_save_slot_selector_ui, reading keys through the blinking dialog
 * wait) runs again after each pick; the selector's panel is closed
 * with fd2_close_intro_dialog_with_slide_out right after every pick.
 * For the picked slot (left in data_fd2_ui_menu_cursor_idx):
 *   - empty slot (chapter_id == SAVE_SLOT_EMPTY): nothing is shown,
 *     the selector runs again;
 *   - the stored chapter has no town menu
 *     (data_fd2_chapter_no_town_flag_table nonzero): the
 *     tavern keeper says GAME_TEXT_LOAD_NOT_IN_SHOP and the selector
 *     runs again;
 *   - otherwise the slot's roster is copied over the party roster
 *     buffer and its scalar fields (chapter id, member count, gold,
 *     terrain HUD switch, game speed, BGM and SFX switches) are copied
 *     into their globals. The map sprite cache is freed and
 *     rebuilt from FDICON.B24 with the form_id of every roster member
 *     (the cache pointer is not cleared after free; the
 *     fd2_load_map_sprites_to_cache call for the first member allocates
 *     it again), the active town metadata entry is fetched for
 *     the loaded chapter, and the tavern keeper says
 *     GAME_TEXT_RECORD_LOADED. slot_result is then set to
 *     MENU_SELECT_CANCELLED so the loop ends.
 * Either message closes the dialog with the slide-out before the loop
 * test. Esc in the selector (MENU_SELECT_CANCELLED) ends the loop
 * without restoring anything. The buffer is freed on exit.
 *
 * The two message paths are written as two complete call sequences;
 * the compiler merges their common tail, so the original pushes only
 * the text page on each path and jumps into the shared rest of the
 * fd2_display_dialog_scene call at 0x303FA.
 * ---------------------------------------------------------------- */
void fd2_load_state_from_selected_slot(void)
{
    uint8 *save_buf;
    FILE *fp;
    uint32 slot_result;
    uint8 *slot;
    int32  i;

/* Offset of a slot record field from chapter_id, the first field after
 * the roster: slot points at chapter_id once the roster is copied. */
#define SLOT_STATE_OFFSET(field) \
    (offsetof(save_slot_record, field) - offsetof(save_slot_record, chapter_id))

    save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
    fp = fopen("FD2.SAV", "rb");
    /* The read path first, as in the original (0x30228 JZ to the memset
     * at 0x30254). */
    if (fp != NULL) {
        fread(save_buf, 1, SAVE_FILE_SIZE, fp);
        fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
        fclose(fp);
    } else {
        memset(save_buf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        slot_result = (uint32)fd2_save_slot_selector_ui((uint32)save_buf, 1);
        fd2_close_intro_dialog_with_slide_out();
        if (slot_result == MENU_SELECT_CANCELLED) {
            continue;
        }
        /* The area offset is added to the buffer first and the slot offset
         * after it (0x302A5 LEA EBX,[EDI+0x312B] / 0x302AB ADD EBX,EAX). */
        slot = save_buf + SAVE_SLOT_AREA_OFFSET + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE;
        if (((save_slot_record *)slot)->chapter_id == SAVE_SLOT_EMPTY) {
            continue;
        }
        /* Tested as a truth value: CMP byte [EAX+0x526B9],0 at 0x302BF. */
        if (data_fd2_chapter_no_town_flag_table[((save_slot_record *)slot)->chapter_id]) {
            fd2_dialog_open_speaker_portrait(
                (uint32)data_fd2_ui_town_menu_speaker_portrait_id_table[TOWN_MENU_TAVERN]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LOAD_NOT_IN_SHOP,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(0);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        memmove((void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                (void *)slot, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
        /* slot itself is advanced past the roster and the fields are read
         * relative to it (0x3030D ADD EBX,0xA00, then [EBX] .. [EBX+9]). */
        slot += offsetof(save_slot_record, chapter_id);
        data_fd2_chapter_current_chapter_id = slot[SLOT_STATE_OFFSET(chapter_id)];
        data_fd2_shared_menu_party_member_count = slot[SLOT_STATE_OFFSET(party_member_count)];
        data_fd2_shared_party_total_gold = *(int32 *)(slot + SLOT_STATE_OFFSET(party_gold));
        data_fd2_ui_terrain_hud_user_enabled = slot[SLOT_STATE_OFFSET(terrain_hud_user_enabled)];
        data_fd2_ui_game_speed_flag = slot[SLOT_STATE_OFFSET(game_speed_flag)];
        data_fd2_audio_bgm_enabled_flag = slot[SLOT_STATE_OFFSET(bgm_enabled_flag)];
        data_fd2_audio_sfx_enabled_flag = slot[SLOT_STATE_OFFSET(sfx_enabled_flag)];

        if (data_fd2_map_sprite_cache != 0) {
            free((void *)data_fd2_map_sprite_cache);
        }
        fp = fopen("FDICON.B24", "rb");
        data_fd2_resource_map_sprite_cache_count = 0;
        for (i = 0; i < data_fd2_shared_menu_party_member_count; i++) {
            /* Byte-pointer arithmetic on the roster buffer: the original
             * loads the pointer into ECX and reads [ECX+EAX+7] (0x30386,
             * 0x30396); indexing it as a runtime_char array adds the
             * global to EAX instead. */
            fd2_load_map_sprites_to_cache(
                *((uint8 *)data_fd2_shared_menu_party_roster_buffer_ptr
                  + offsetof(runtime_char, form_id) + i * RUNTIME_CHAR_SIZE),
                (uint32)fp);
        }
        fclose(fp);
        data_fd2_chapter_town_active_metadata_entry_ptr =
            fd2_get_chapter_town_metadata_entry(
                data_fd2_chapter_current_chapter_id);
        slot_result = MENU_SELECT_CANCELLED;
        fd2_dialog_open_speaker_portrait(
            (uint32)data_fd2_ui_town_menu_speaker_portrait_id_table[TOWN_MENU_TAVERN]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_RECORD_LOADED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(0);
        fd2_close_intro_dialog_with_slide_out();
    } while (slot_result != MENU_SELECT_CANCELLED);

    free(save_buf);

#undef SLOT_STATE_OFFSET
}

/* ----------------------------------------------------------------
 * fd2_save_slot_selector_ui @ 0x30550 (3 callers)
 *
 * The four-slot save / load picker. __cdecl, two arguments:
 *   sav_decrypted_buf      the decrypted FD2.SAV image; only passed on to
 *                          fd2_render_save_slot_grid, which reads each
 *                          slot's chapter byte from it.
 *   use_dialog_blink_wait  how keys are read. 0: this function reads
 *                          them itself with INT 16h AH=10h (keypad Enter
 *                          and Insert become Enter, Delete becomes Esc).
 *                          Non-zero: fd2_wait_for_input_dialog_with_blink(0)
 *                          reads them, which keeps the speaker portrait
 *                          blinking and draws no prompt arrow.
 * The title menu's load (fd2_main_menu_dispatcher, 0x26019) and the save prompt of
 * chapters without a town (fd2_save_current_state_to_slot(0), 0x2CCB4) pass 0;
 * the tavern's save and load pass 1 (0x2FD92, 0x30271).
 *
 * Returns MENU_SELECT_CONFIRMED on Enter or Space, with the chosen slot
 * (0..SAVE_SLOT_COUNT - 1) left in data_fd2_ui_menu_cursor_idx, and
 * MENU_SELECT_CANCELLED on Esc. The cursor starts wherever the caller
 * left data_fd2_ui_menu_cursor_idx.
 *
 * Opening: allocates the three SCREEN_SIZE slide buffers, snapshots the
 * screen into data_fd2_ui_slide_bg_snapshot_buf_ptr, copies it to
 * data_fd2_ui_slide_composed_target_buf_ptr, draws the panel frame
 * sprite (atlas offset-table entry at +0x46) and the slot rows into that
 * copy, plays COMMON_SFX_PANEL_SLIDE_IN and slides the panel in over six
 * frames (frames 5 down to 0, top row frame * 13 + 0x70).
 *
 * Loop: Down / Up move the cursor unless it is on the last / first slot,
 * play COMMON_SFX_SELECT and redraw the rows straight onto SCREEN_BASE
 * (the composed copy is not updated). Other keys are ignored.
 *
 * The three slide buffers are not freed here; the caller's
 * fd2_close_intro_dialog_with_slide_out slides the panel out with them
 * and frees them.
 *
 * The original has no epilogue of its own: on leaving the loop it JMPs
 * (0x3072A) into the shared tail of fd2_load_chapter_shop_item_ids at
 * 0x2D3F8 (MOV EAX,ESI / POP EBP,EDI,ESI,EBX / RET), which is in another
 * source file here, so this function returns normally.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_save_slot_selector_ui(uint32 sav_decrypted_buf, uint32 use_dialog_blink_wait)
{
    uint32 scancode;
    int32  frame;
    int    result;
    uint32 panel_sprite;

    result = MENU_SELECT_PENDING;
    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    /* Kept in a local: the original computes the sprite address before
       pushing the pitch argument (0x305CF-0x305DC); written inline in
       the call, the pitch is pushed first. */
    panel_sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
        *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        panel_sprite, SCREEN_PITCH);
    fd2_render_save_slot_grid(data_fd2_ui_menu_cursor_idx,
                              (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
                              (uint8 *)sav_decrypted_buf);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_PANEL_SLIDE_IN, 1);
    for (frame = DIALOG_SLIDE_OUT_FRAME_END - 1; frame >= 0; frame--) {
        fd2_slide_panel_down_step((uint32)(frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        /* The helper path is written first: the original tests it first
           and jumps over it to the INT 16h read (0x3063E-0x3064C). */
        if (use_dialog_blink_wait != 0) {
            scancode = fd2_wait_for_input_dialog_with_blink(0);
        } else {
#ifdef FD2_REPLAY
            fd2_replay_pump();   /* non-polling read: ensure a scripted key is ready */
#endif
            data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
            int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                         (union REGS *)&data_fd2_input_last_key_pressed);
            if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
                || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
                data_fd2_input_key_input_mode = SCANCODE_ENTER;
            }
            if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
                data_fd2_input_key_input_mode = SCANCODE_ESC;
            }
            scancode = (uint32)data_fd2_input_key_input_mode;
        }

        if (scancode == SCANCODE_DOWN && data_fd2_ui_menu_cursor_idx != SAVE_SLOT_COUNT - 1) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_SELECT, 1);
            data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 1;
            fd2_render_save_slot_grid(data_fd2_ui_menu_cursor_idx, SCREEN_BASE,
                                      (uint8 *)sav_decrypted_buf);
        } else if (scancode == SCANCODE_UP && data_fd2_ui_menu_cursor_idx != 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_SELECT, 1);
            data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 1;
            fd2_render_save_slot_grid(data_fd2_ui_menu_cursor_idx, SCREEN_BASE,
                                      (uint8 *)sav_decrypted_buf);
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }

        if (result != MENU_SELECT_PENDING) {
            return result;
        }
    } while (1);
}

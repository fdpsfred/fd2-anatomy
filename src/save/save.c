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
 * Called by the chapter_NN_end handlers of chapters 1-5, 7, 10-21,
 * 23-27 and 29.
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
            roster_entry =
                &((runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr)[roster_idx];

            if (unit->char_id != roster_entry->char_id) {
                continue;
            }
            if (roster_entry->char_id == CHAR_SOL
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
 * Sums all bytes in buf[0..len-5] as a u32 (excludes last 4 bytes
 * which hold the checksum itself). __cdecl: buf = byte buffer,
 * len = total length including the 4 trailing checksum bytes.
 * Returns the natural u32-wrap byte sum (no overflow handling).
 *
 * Original body: SUB ECX,4 (len-4), then LODSB / ADD EBX,EAX / LOOP,
 * returning the sum in EAX. do-while means len <= 4 underflows; callers
 * must pass len > 4 (FD2.SAV uses len = 0x59CB, checksum field at +0x59C7).
 *
 * Hand-written assembly in the original (no __CHK stack probe), one of
 * a three-function cluster with fd2_apply_palette_remap_run @
 * gfx/palette.c and fd2_save_crypt_buffer below. WPP386 9.5a cannot
 * produce the LODSB / LOOP body from portable C, and the instruction
 * count is part of the load and save timing. So the default build keeps
 * the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the portable
 * C version, compiled only with FD2_PORTABLE_C, is the readable form of
 * the same body. The original accumulates in EBX and does not restore
 * it; neither version saves it either, and the declaration in save.h
 * (#pragma aux ... modify [eax ebx ecx edx]) tells every caller so.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    uint8 *pBuf;
    uint32 remaining;
    uint32 checksum;

    pBuf = (uint8 *)buf;
    remaining = size - 4;
    checksum = 0;
    do {
        checksum = checksum + *pBuf;
        remaining = remaining - 1;
        pBuf = pBuf + 1;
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
    modify [eax ebx ecx edx];

#pragma off (check_stack)
uint32 fd2_save_compute_checksum(uint32 buf, uint32 size)
{
    return fd2_save_compute_checksum_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_save_crypt_buffer @ 0x4dbd8 (6 callers)
 *
 * In-place XOR cipher for FD2.SAV: applied identically on write
 * (encrypt) and read (decrypt) -- an involution. __cdecl:
 * buf = byte buffer, size = length (must be > 0). void return.
 *
 * scramble_state starts at 0xA5; each iteration advances it via
 * ROL16(state + 0x9014, 3) (16-bit add then a hardware ROL DX,3; the
 * portable C version expresses the rotate as shift+OR) and XORs the
 * low byte of the new state into the current buffer byte. Because XOR
 * is self-inverse and the keystream is deterministic from the constant
 * seed, the same routine encrypts (write path) and decrypts (read
 * path).
 *
 * NOTE: do-while means size == 0 underflows; callers must pass
 * size >= 1.
 *
 * Hand-written assembly in the original (no __CHK stack probe), the
 * third of the cluster with fd2_apply_palette_remap_run @ gfx/palette.c
 * and fd2_save_compute_checksum above: MOV DX,0A5 / LODSB / ADD DX,9014
 * / ROL DX,3 / XOR AL,DL / STOSB / LOOP (16-bit DX keystream, ECX
 * counter). WPP386 9.5a cannot produce that body from portable C, and
 * the instruction count is part of the load and save timing. So the
 * default build keeps the whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one, with no stack
 * probe; the portable C version, compiled only with FD2_PORTABLE_C, is
 * the readable form of the same body.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_save_crypt_buffer(uint32 buf, uint32 size)
{
    uint16 scramble_state;
    uint8 *pBuf;

    scramble_state = 0xa5;
    pBuf = (uint8 *)buf;
    do {
        scramble_state = (uint16)(((scramble_state + 0x9014) << 3) |
                                  ((uint16)(scramble_state + 0x9014) >> 0xd));
        *pBuf = (uint8)(*pBuf ^ (uint8)scramble_state);
        size = size - 1;
        pBuf = pBuf + 1;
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
 * fd2_battle_reset_tile_transient_state @ 0x4dbfc (15 callers)
 *
 * In-place per-tile field clamp/reset over a battle tile-map buffer.
 * __cdecl, one arg: tile_map = byte buffer base. void return.
 *
 * The buffer has a 4-byte header followed by (header[0] * header[2])
 * tile records of 4 bytes each:
 *   header[0] = map width, header[2] = map height -> tile_count =
 *               width * height (8-bit MUL, result fits in 16 bits).
 *   records start at tile_map + 4.
 * For each tile record the routine clamps three of its four bytes:
 *   rec[1] &= 0x03    (keep low 2 bits)
 *   rec[2] &= 0x1F    (keep low 5 bits — clears the 0x40 "occupied"
 *                      and 0x80 attribute bits read by callers)
 *   rec[3]  = 0xFF    (force to 0xFF)
 *   rec[0] is left untouched.
 * Header bytes 0/2 are read for the count but not modified.
 *
 * The Ghidra decompiler renders this as a 16-bit "rolling state"
 * LFSR with CONCAT11/&0x1FFF/&0x3FF/>>8 cascades, but that form is
 * algebraically identical to the three masks above (the disassembly
 * loads AL=0xFF once outside the loop and only ever stores it; each
 * mask byte is freshly loaded from memory, AND-ed, and stored back —
 * there is no carried state). The function's immediate constants are
 * exactly 0x03 / 0x04 / 0xFF / 0x1F, confirming the simple-mask form.
 *
 * NOTE: do-while means tile_count == 0 (degenerate 0-area map)
 * underflows the counter; callers always pass a loaded map with
 * valid non-zero dimensions.
 * ---------------------------------------------------------------- */
void fd2_battle_reset_tile_transient_state(uint32 tile_map)
{
    uint8 *pTile;
    uint32 tile_count;

    pTile = (uint8 *)tile_map;
    tile_count = (uint16)((uint16)pTile[offsetof(battle_tile_map, width)] * (uint16)pTile[offsetof(battle_tile_map, height)]);
    pTile = pTile + offsetof(battle_tile_map, tiles);
    do {
        pTile[offsetof(battle_tile, range_mark)] = BATTLE_TILE_NOT_IN_RANGE;
        pTile[offsetof(battle_tile, flags)] = (uint8)(pTile[offsetof(battle_tile, flags)] & BATTLE_TILE_EVENT_MASK);
        pTile[offsetof(battle_tile, tile_word) + 1] = (uint8)(pTile[offsetof(battle_tile, tile_word) + 1] & (BATTLE_TILE_ID_MASK >> 8));
        tile_count = tile_count - 1;
        pTile = pTile + sizeof(battle_tile);
    } while (tile_count != 0);
}

/* ----------------------------------------------------------------
 * fd2_save_current_state_to_slot @ 0x30012 (2 callers)
 *
 * Write the current game-state globals into a user-selected slot of
 * FD2.SAV, with checksum and crypto-buffer transform. __cdecl, one
 * arg: prompt_flag (1 = explicit save menu, 0 = battle-chapter auto
 * save) forwarded as the slot-selector's "save mode". void return.
 * Called by fd2_run_chapter_intro_menu_typeB(1) and
 * fd2_chapter_transition_menu(0).
 *
 * Flow:
 *   1. malloc(0x59CB); read FD2.SAV ("rb"): on fopen failure fill the
 *      buffer with 0xFF, else fread + decrypt + close.
 *   2. cursor_idx = 0, then loop: ask the slot selector (returns 1 on
 *      commit, -1 on cancel; the chosen 0..3 slot is left in
 *      cursor_idx). On cancel the body is skipped.
 *   3. slot_base = pBuf + cursor_idx * 0xA28 + 0x312B; the scalar
 *      header lives at slot_base + 0xA00.
 *   4. memmove the 0xA00-byte template/menu roster into the slot, then
 *      store the 7 scalar fields (chapter id / member count / gold u32
 *      / terrain-hud / game speed / bgm / sfx flags).
 *   5. fopen("wb"); recompute checksum into pBuf[0x59C7..0x59CA];
 *      re-encrypt; fwrite the whole buffer; close; decrypt again so the
 *      in-memory buffer stays plaintext for a possible next iteration.
 *   6. When per_chapter_category[current_chapter_id] == 0 (story
 *      chapter) show the "saved" confirmation dialog + blink wait.
 *   7. Always close the intro dialog; repeat the loop until the user
 *      cancels (-1); then free the buffer.
 *
 * NOTE: cursor_idx is reset to 0 once before the loop; the selector
 * leaves the user's chosen slot there, so each iteration writes the
 * slot the selector last navigated to.
 * ---------------------------------------------------------------- */
void fd2_save_current_state_to_slot(uint32 prompt_flag)
{
    uint8 *pBuf;
    FILE *fp;
    uint32 slot_result;
    save_slot_record *slot_base;
    uint32 checksum;

    pBuf = (uint8 *)malloc(SAVE_FILE_SIZE);
    fp = fopen("FD2.SAV", "rb");
    if (fp == NULL) {
        memset(pBuf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);
    } else {
        fread(pBuf, 1, SAVE_FILE_SIZE, fp);
        fd2_save_crypt_buffer((uint32)pBuf, SAVE_FILE_SIZE);
        fclose(fp);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        slot_result = (uint32)fd2_save_slot_selector_ui((uint32)pBuf,
                                                        prompt_flag & 0xff);
        if (slot_result != MENU_SELECT_CANCELLED) {
            slot_base = (save_slot_record *)(pBuf + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE + SAVE_SLOT_AREA_OFFSET);
            memmove((void *)slot_base->roster,
                    (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                    ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
            slot_base->chapter_id = (uint8)data_fd2_chapter_current_chapter_id;
            slot_base->party_member_count = (uint8)data_fd2_shared_menu_party_member_count;
            slot_base->party_gold = data_fd2_shared_party_total_gold;
            slot_base->terrain_hud_user_enabled = data_fd2_ui_terrain_hud_user_enabled;
            slot_base->game_speed_flag = data_fd2_ui_game_speed_flag;
            slot_base->bgm_enabled_flag = data_fd2_audio_bgm_enabled_flag;
            slot_base->sfx_enabled_flag = data_fd2_audio_sfx_enabled_flag;

            fp = fopen("FD2.SAV", "wb");
            checksum = fd2_save_compute_checksum((uint32)pBuf, SAVE_FILE_SIZE);
            *(uint32 *)(pBuf + SAVE_FILE_CHECKSUM_OFFSET) = checksum;
            fd2_save_crypt_buffer((uint32)pBuf, SAVE_FILE_SIZE);
            fwrite(pBuf, 1, SAVE_FILE_SIZE, fp);
            fclose(fp);
            fd2_save_crypt_buffer((uint32)pBuf, SAVE_FILE_SIZE);

            if (data_fd2_chapter_per_chapter_category_table
                    [data_fd2_chapter_current_chapter_id] == 0) {
                fd2_close_intro_dialog_with_slide_out();
                fd2_dialog_open_speaker_portrait(
                    (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_RECORD_SAVED,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
            }
        }
        fd2_close_intro_dialog_with_slide_out();
    } while (slot_result != MENU_SELECT_CANCELLED);

    free(pBuf);
}

/* ----------------------------------------------------------------
 * fd2_load_state_from_selected_slot @ 0x301f4 (1 caller)
 *
 * Restore game state from a user-selected FD2.SAV slot — inverse of
 * fd2_save_current_state_to_slot @ 0x30012. __cdecl, void return.
 * Called by fd2_run_chapter_intro_menu_typeB (option 2 = ロード).
 *
 * Flow:
 *   1. malloc(0x59CB); read FD2.SAV ("rb"): on fopen failure fill the
 *      buffer with 0xFF, else fread + decrypt + close.
 *   2. cursor_idx = 0, then loop: ask the slot selector (mode 1; the
 *      chosen 0..3 slot is left in cursor_idx; returns -1 on cancel).
 *      Always close the intro dialog after the selector. On cancel
 *      (-1) the body is skipped and the loop exits.
 *   3. slot_base = pBuf + cursor_idx * 0xA28 + 0x312B; the chapter
 *      header byte lives at slot_base + 0xA00.
 *   4. If the slot is empty (slot_base[0xA00] == 0xFF) silently
 *      re-prompt. Else if that chapter's category is non-zero (not a
 *      story chapter) show the error dialog (text 0x1DF) and re-prompt.
 *   5. On a loadable slot (category == 0): memmove the 0xA00-byte
 *      template/menu roster out of the slot, restore the 8 scalar
 *      fields (chapter id / member count / gold u32 / terrain-hud /
 *      game speed / bgm / sfx flags), free the old portrait sprite
 *      cache, reopen FDICON.B24 and rebuild the per-member portrait
 *      cache (roster[i].bPortrait_id at +7), refresh the active
 *      chapter intro metadata entry, set slot_result = -1 to end the
 *      loop, then show the "loaded" confirmation dialog (text 0x1DE)
 *      + blink wait.
 *   6. free the buffer.
 *
 * NOTE: cursor_idx is reset to 0 once before the loop; the selector
 * leaves the user's chosen slot there. slot_result doubles as the
 * loop sentinel — it is forced to -1 only after a successful restore,
 * so empty/non-story selections fall through and re-prompt.
 * ---------------------------------------------------------------- */
void fd2_load_state_from_selected_slot(void)
{
    uint8 *pBuf;
    FILE *fp;
    uint32 slot_result;
    save_slot_record *slot_base;
    int32  i;
    uint32 text_id;

    pBuf = (uint8 *)malloc(SAVE_FILE_SIZE);
    fp = fopen("FD2.SAV", "rb");
    if (fp == NULL) {
        memset(pBuf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);
    } else {
        fread(pBuf, 1, SAVE_FILE_SIZE, fp);
        fd2_save_crypt_buffer((uint32)pBuf, SAVE_FILE_SIZE);
        fclose(fp);
    }

    data_fd2_ui_menu_cursor_idx = 0;
    do {
        slot_result = (uint32)fd2_save_slot_selector_ui((uint32)pBuf, 1);
        fd2_close_intro_dialog_with_slide_out();
        if (slot_result != MENU_SELECT_CANCELLED) {
            slot_base = (save_slot_record *)(pBuf + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE + SAVE_SLOT_AREA_OFFSET);
            if (slot_base->chapter_id != SAVE_SLOT_EMPTY) {
                if (data_fd2_chapter_per_chapter_category_table
                        [slot_base->chapter_id] == 0) {
                    memmove((void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                            (void *)slot_base->roster, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
                    data_fd2_chapter_current_chapter_id = slot_base->chapter_id;
                    data_fd2_shared_menu_party_member_count = slot_base->party_member_count;
                    data_fd2_shared_party_total_gold =
                        slot_base->party_gold;
                    data_fd2_ui_terrain_hud_user_enabled = slot_base->terrain_hud_user_enabled;
                    data_fd2_ui_game_speed_flag = slot_base->game_speed_flag;
                    data_fd2_audio_bgm_enabled_flag = slot_base->bgm_enabled_flag;
                    data_fd2_audio_sfx_enabled_flag = slot_base->sfx_enabled_flag;

                    if (data_fd2_portrait_sprite_cache != 0) {
                        free((void *)data_fd2_portrait_sprite_cache);
                    }
                    fp = fopen("FDICON.B24", "rb");
                    data_fd2_resource_portrait_cache_count = 0;
                    for (i = 0;
                         i < (int32)data_fd2_shared_menu_party_member_count;
                         i++) {
                        fd2_load_portrait_to_cache(
                            (uint32)*(uint8 *)(
                                data_fd2_shared_menu_party_roster_buffer_ptr +
                                i * 0x50 + 7),
                            (uint32)fp);
                    }
                    fclose(fp);
                    data_fd2_chapter_intro_active_metadata_entry_ptr =
                        (const chapter_intro_metadata_entry *)fd2_get_chapter_intro_metadata_entry(
                            data_fd2_chapter_current_chapter_id);
                    slot_result = MENU_SELECT_CANCELLED;
                    fd2_dialog_open_speaker_portrait(
                        (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
                    text_id = GAME_TEXT_RECORD_LOADED;
                } else {
                    fd2_dialog_open_speaker_portrait(
                        (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
                    text_id = GAME_TEXT_LOAD_NOT_IN_SHOP;
                }
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, text_id,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_intro_dialog_with_slide_out();
            }
        }
    } while (slot_result != MENU_SELECT_CANCELLED);

    free(pBuf);
}

/* ----------------------------------------------------------------
 * fd2_save_slot_selector_ui @ 0x30550 (3 callers)
 *
 * 4-slot save-file picker UI. __cdecl, two args:
 *   sav_decrypted_buf = plaintext FD2.SAV image (forwarded to the
 *                       grid renderer for per-slot summaries),
 *   manual_mode       = 0 -> read keys via direct BIOS int 16h;
 *                       nonzero -> poll-and-blink input helper.
 * Returns 1 on commit (chosen slot left in data_fd2_ui_menu_cursor_idx,
 * 0..3) and -1 on cancel.
 *
 * Allocates 3 x 64000-byte workspace buffers, snapshots the live VGA
 * framebuffer (0xA0000) into b, clones it to c, blits the panel-header
 * sprite into c, paints the initial slot grid into c, then reveals the
 * panel with a 6-frame slide-down. After setup it runs an Up/Down
 * navigation loop until the user commits or cancels.
 *
 * The workspace buffers a/b/c are NOT freed here — the caller frees
 * them via fd2_close_intro_dialog_with_slide_out (same 3-buffer state).
 *
 * Callers: fd2_main_menu_dispatcher @ 0x25EBB,
 *          fd2_save_current_state_to_slot    @ 0x30012,
 *          fd2_load_state_from_selected_slot @ 0x301F4.
 *
 * NOTE: the binary tail-JMPs into a shared epilogue at 0x2D3F8 that
 * does MOV EAX,ESI / POP EBP,EDI,ESI,EBX / RET; ESI holds the result,
 * so this is functionally identical to "return result;".
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_save_slot_selector_ui(uint32 sav_decrypted_buf, uint32 manual_mode)
{
    uint32 scancode;
    int32  intro_iter;
    int    result;

    result = MENU_SELECT_PENDING;
    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
            *(uint32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46),
        SCREEN_PITCH);
    fd2_render_save_slot_grid(data_fd2_ui_menu_cursor_idx,
                              (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
                              (uint8 *)sav_decrypted_buf);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_PANEL_SLIDE_IN, 1);
    for (intro_iter = DIALOG_SLIDE_OUT_FRAME_END - 1; intro_iter >= 0; intro_iter--) {
        fd2_slide_panel_down_step((uint32)(intro_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        if (manual_mode == 0) {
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
        } else {
            scancode = (uint32)(uint8)fd2_wait_for_input_dialog_with_blink(0);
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

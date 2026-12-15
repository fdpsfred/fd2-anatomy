/*
 * promote.c — Church-revive and class-promotion menu helpers
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_build_dead_chars_list_for_revive @ 0x309FF  (1 caller)
 *
 * Collect the party members who are currently dead, i.e. the
 * candidates of the church revive service. Walks the runtime_char
 * slots 0 .. data_fd2_shared_menu_party_member_count - 1 and appends
 * the slot number of every slot whose CHARFLAG_DEAD bit is set
 * (fd2_check_char_is_dead) to out_list_buf, one byte per entry.
 * Returns the number of entries written.
 *
 * Sole caller: fd2_run_revive_menu_main (call at 0x30DD5), which
 * passes a 32-byte buffer in its own frame; nothing here bounds the
 * writes beyond the party member count.
 *
 * count is a one-byte local (byte store, byte INC, MOVZX on read), so
 * the returned count wraps at 256, and each entry is the low byte of
 * the slot number. The slot loop compares signed (JGE at 0x30A21).
 * ---------------------------------------------------------------- */
int fd2_build_dead_chars_list_for_revive(uint8 *out_list_buf)
{
    uint8 count;
    int slot;

    count = 0;
    for (slot = 0; slot < data_fd2_shared_menu_party_member_count; slot++) {
        /* == 1 rather than != 0: CMP EAX,1 at 0x30A2C */
        if (fd2_check_char_is_dead((uint32)slot) == 1) {
            out_list_buf[count] = (uint8)slot;
            count++;
        }
    }
    return (int)count;
}

/* ----------------------------------------------------------------
 * fd2_revive_member_select_loop @ 0x30C22  (1 caller)
 *
 * Candidate picker of the church revive service. candidate_idx_list holds
 * candidate_count runtime_char slot numbers, one byte each (the dead
 * members collected by fd2_build_dead_chars_list_for_revive). Sole
 * caller: fd2_run_revive_menu_main (call at 0x30E90), which treats
 * MENU_SELECT_CANCELLED as leaving the service.
 *
 * Returns (enum menu_select_result):
 *   MENU_SELECT_CONFIRMED  Enter or Space; the chosen list position is
 *                          left in data_fd2_ui_menu_cursor_idx.
 *   MENU_SELECT_CANCELLED  Esc.
 *
 * Opening: allocates the three SCREEN_SIZE slide buffers, snapshots the
 * screen into data_fd2_ui_slide_bg_snapshot_buf_ptr, copies it to
 * data_fd2_ui_slide_composed_target_buf_ptr, resets the cursor and the
 * scroll offset, publishes the list and its length in
 * data_fd2_ui_menu_candidate_array_ptr / data_fd2_ui_menu_list_item_count,
 * draws the panel sprite (atlas offset-table entry at +0x46) and the
 * portrait row into the composed copy, and slides the panel in over six
 * frames (frames 5 down to 0, top row frame * 13 + 0x70).
 *
 * Loop: fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW)
 * returns the scancode. Up / Down move the cursor unless it is on the
 * first / last candidate; the row shows MENU_PORTRAIT_ROW_VISIBLE_CELLS
 * cells, so a cursor that leaves the visible cells scrolls the list one
 * cell with the matching scroll animation. The row is then redrawn
 * straight onto SCREEN_BASE. Other keys are ignored. The bound tests are
 * signed (JGE 0x30D44, JLE 0x30D76, JL 0x30D8C).
 *
 * The three slide buffers are not freed here; the caller's
 * fd2_close_intro_dialog_with_slide_out slides the panel out with them
 * and frees them. Unlike the class-promotion picker
 * fd2_promote_member_select_loop, there is no target-class list.
 *
 * The original has no epilogue of its own: on leaving the loop it JMPs
 * (0x30DBE) into the shared tail of fd2_load_chapter_shop_item_ids at
 * 0x2D3F8 (MOV EAX,ESI / POP EBP,EDI,ESI,EBX / RET), which is in another
 * source file here, so this function returns normally.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list)
{
    int    result;
    int    frame;
    int    scancode;
    uint32 panel_sprite;

    result = MENU_SELECT_PENDING;

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    data_fd2_ui_menu_scroll_offset = 0;
    data_fd2_ui_menu_cursor_idx = 0;
    data_fd2_ui_menu_candidate_array_ptr = candidate_idx_list;
    data_fd2_ui_menu_list_item_count = candidate_count;

    /* Kept in a local: the original computes the sprite address before
       pushing the pitch argument (0x30CB9-0x30CC6); written inline in
       the call, the pitch is pushed first. */
    panel_sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
        *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        panel_sprite, SCREEN_PITCH);
    fd2_render_promote_members_grid(candidate_count,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
        data_fd2_ui_menu_cursor_idx, candidate_idx_list);
    for (frame = 5; frame >= 0; frame--) {
        fd2_slide_panel_down_step((uint32)(frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW);
        if (scancode == SCANCODE_UP) {
            if (data_fd2_ui_menu_cursor_idx != 0) {
                data_fd2_ui_menu_cursor_idx--;
                if (data_fd2_ui_menu_cursor_idx < data_fd2_ui_menu_scroll_offset) {
                    data_fd2_ui_menu_scroll_offset--;
                    fd2_animate_scroll_down_in_shop_dialog();
                }
                fd2_render_promote_members_grid(candidate_count, SCREEN_BASE,
                    data_fd2_ui_menu_cursor_idx, candidate_idx_list);
            }
        } else if (scancode == SCANCODE_DOWN) {
            if (data_fd2_ui_menu_cursor_idx < (int)(candidate_count - 1)) {
                data_fd2_ui_menu_cursor_idx++;
                if (data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >=
                        MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
                    data_fd2_ui_menu_scroll_offset++;
                    fd2_animate_scroll_up_in_shop_dialog();
                }
                fd2_render_promote_members_grid(candidate_count, SCREEN_BASE,
                    data_fd2_ui_menu_cursor_idx, candidate_idx_list);
            }
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);

    return result;
}

/* ----------------------------------------------------------------
 * fd2_run_revive_menu_main @ 0x30DC3  (1 caller)
 *
 * CHURCH REVIVE main menu loop. Picks a dead party member, charges a
 * per-level fee, then revives them (clears bFlags + restores HP_current
 * to HP_max). Sole caller: fd2_run_chapter_intro_menu_typeC @ 0x3072F
 * (option 2 = 復活 at the town chapter).
 *
 * Outer loop:
 *   - Build list of dead chars; if none, show "no one is dead" (FDTXT
 *     0x24C) and return.
 *   - Greeting "revive whom?" (0x24D), then run the candidate picker.
 *     Esc (-1) exits.
 *   - Compute price = char.bLevel * per_job_revive_cost_table[job_id - 1]
 *     (@ 0x5266B) -- the SAME table and index the candidate-grid renderer
 *     fd2_render_promote_members_grid quotes from, so the confirmed /
 *     charged price always matches the listed one. The asm folds the -1
 *     into the base: MOVSX ESI, word ptr [job_id*2 + 0x52669], where
 *     0x52669 == cost_table - 2 lands inside the preceding int16[6]
 *     shop "inventory full" dialog-id table @ 0x5265F. That folded base
 *     is an encoding artifact, NOT an overflow read of the neighbour.
 *     Store dialog substitution params (sprite id = bChar_id + 1,
 *     value = price).
 *   - Confirm "pay X gold?" (0x24E). On yes (cursor 0) with enough
 *     gold: deduct, clear bFlags, full-restore HP, redraw money panel,
 *     play revive fanfare (BGM 0x11) then return to ambient (BGM 0x0B),
 *     loop again. Not enough gold -> show 0x1F8.
 *
 * void __cdecl with the __CHK(0x50) stack-probe prologue (compiler-
 * injected, not part of the source). EBX holds the dead-char count
 * (callee-saved), reused as the chosen runtime_char pointer once a
 * candidate is picked; ESI holds the typewriter result. The trailing
 * ADD ESP / POP ESI / POP EBX / RET is the function's own epilogue.
 *
 * The three return-value CALLs (build_dead_chars_list, the picker, and
 * the typewriter loop) each have an explicit MOV reg,EAX after them in
 * the assembly, so the return values are genuinely consumed (not the
 * Ghidra EAX-tracking artifact). count==0 branch passes that 0 count
 * straight through to the two dialog helpers.
 * ---------------------------------------------------------------- */
/* ----------------------------------------------------------------
 * fd2_promote_member_select_loop @ 0x311DC  (1 caller)
 *
 * Candidate picker of the class-promotion service. char_list_ptr holds
 * char_count runtime_char slot numbers, one byte each, and
 * target_form_list the parallel form each candidate would promote to
 * (both built by fd2_build_promotion_candidates_with_targets). Sole
 * caller: fd2_run_class_promotion_menu_main (call at 0x31463), which
 * treats MENU_SELECT_CANCELLED as leaving the service and otherwise reads
 * both lists at data_fd2_ui_menu_cursor_idx.
 *
 * Returns (enum menu_select_result):
 *   MENU_SELECT_CONFIRMED  Enter or Space; the chosen list position is
 *                          left in data_fd2_ui_menu_cursor_idx.
 *   MENU_SELECT_CANCELLED  Esc.
 *
 * Opening: allocates the three SCREEN_SIZE slide buffers, snapshots the
 * screen into data_fd2_ui_slide_bg_snapshot_buf_ptr, copies it to
 * data_fd2_ui_slide_composed_target_buf_ptr, resets the cursor and the
 * scroll offset, publishes the list and its length in
 * data_fd2_ui_menu_candidate_array_ptr / data_fd2_ui_menu_list_item_count,
 * draws the panel sprite (atlas offset-table entry at +0x46) and the
 * candidate row (current form -> target form) into the composed copy,
 * and slides the panel in over six frames (frames 5 down to 0, top row
 * frame * 13 + 0x70).
 *
 * Loop: fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW)
 * returns the scancode. Up / Down move the cursor unless it is on the
 * first / last candidate; the row shows MENU_PORTRAIT_ROW_VISIBLE_CELLS
 * cells, so a cursor that leaves the visible cells scrolls the list one
 * cell with the matching scroll animation. The row is then redrawn
 * straight onto SCREEN_BASE (the composed copy is not updated). Other
 * keys are ignored. The bound tests are signed (JGE 0x31302, JLE
 * 0x31338, JL 0x3134E).
 *
 * The three slide buffers are not freed here; the caller's
 * fd2_close_intro_dialog_with_slide_out slides the panel out with them
 * and frees them. This is fd2_revive_member_select_loop with the extra
 * target-form list, drawn by fd2_render_promote_candidates_grid.
 *
 * The original has no epilogue of its own: on leaving the loop it JMPs
 * (0x31380) into the shared tail of fd2_load_chapter_shop_item_ids at
 * 0x2D3F8 (MOV EAX,ESI / POP EBP,EDI,ESI,EBX / RET), which is in another
 * source file here, so this function returns normally.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_promote_member_select_loop(int char_count, void *char_list_ptr,
                                   void *target_form_list)
{
    int    result;
    int    frame_iter;
    int    scancode;
    uint32 panel_sprite;

    result = MENU_SELECT_PENDING;

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    data_fd2_ui_menu_scroll_offset = 0;
    data_fd2_ui_menu_cursor_idx = 0;
    data_fd2_ui_menu_candidate_array_ptr = (uint8 *)char_list_ptr;
    data_fd2_ui_menu_list_item_count = char_count;

    /* Kept in a local: the original computes the sprite address before
       pushing the pitch argument (0x31273-0x31280); written inline in
       the call, the pitch is pushed first. */
    panel_sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
        *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        panel_sprite, SCREEN_PITCH);
    fd2_render_promote_candidates_grid(char_count,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
        data_fd2_ui_menu_cursor_idx, (uint8 *)char_list_ptr,
        (uint8 *)target_form_list);
    for (frame_iter = 5; frame_iter >= 0; frame_iter--) {
        fd2_slide_panel_down_step((uint32)(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),
                                  (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                                  (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_PORTRAIT_ROW);
        if (scancode == SCANCODE_UP) {
            if (data_fd2_ui_menu_cursor_idx != 0) {
                data_fd2_ui_menu_cursor_idx--;
                if (data_fd2_ui_menu_cursor_idx < data_fd2_ui_menu_scroll_offset) {
                    data_fd2_ui_menu_scroll_offset--;
                    fd2_animate_scroll_down_in_shop_dialog();
                }
                fd2_render_promote_candidates_grid(char_count, SCREEN_BASE,
                    data_fd2_ui_menu_cursor_idx, (uint8 *)char_list_ptr,
                    (uint8 *)target_form_list);
            }
        } else if (scancode == SCANCODE_DOWN) {
            if (data_fd2_ui_menu_cursor_idx < char_count - 1) {
                data_fd2_ui_menu_cursor_idx++;
                if (data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset >=
                        MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
                    data_fd2_ui_menu_scroll_offset++;
                    fd2_animate_scroll_up_in_shop_dialog();
                }
                fd2_render_promote_candidates_grid(char_count, SCREEN_BASE,
                    data_fd2_ui_menu_cursor_idx, (uint8 *)char_list_ptr,
                    (uint8 *)target_form_list);
            }
        } else if (scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE) {
            result = MENU_SELECT_CONFIRMED;
        } else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);

    return result;
}

/* ----------------------------------------------------------------
 * fd2_execute_class_promotion_with_dialog @ 0x31602  (1 caller)
 *
 * Finish a class promotion: show the "the job changed to <job>" dialog,
 * roll and show the stat gains of the new form, add the promotion's
 * movement bonus, then restart the member at level 1 with full HP/MP.
 * char_idx is the member's runtime_char index. Sole caller:
 * fd2_run_class_promotion_menu_main (0x315E7), which has already
 * consumed the key item, played the promotion cinematic and written the
 * new job_id (+0x20) and form_id (+0x07) into the record.
 *
 * Sequence:
 *   1. growth = fd2_get_char_growth_entry(form_id): the character_growth
 *      record of the new form (0x31625-0x3162F).
 *   2. Open the speaker portrait of the new form, set the embedded page
 *      data_fd2_dialog_last_action_text_id_param to the job-name page
 *      job_id + GAME_TEXT_JOB_NAME_BASE, show GAME_TEXT_JOB_CHANGED on
 *      line 0 of the right-portrait dialog and paint the portrait.
 *   3. Five fd2_roll_stat_gain_and_show_message calls, one per stat:
 *        base_ap  &growth->ap  GAME_TEXT_AP_INCREASED
 *        base_dp  &growth->dp  GAME_TEXT_DP_INCREASED
 *        base_dx  &growth->dx  GAME_TEXT_DX_INCREASED
 *        hp_max   &growth->hp  GAME_TEXT_HP_MAX_INCREASED
 *        mp_max   &growth->mp  GAME_TEXT_MP_MAX_INCREASED
 *      The first message goes on line 1; each call returns the line of
 *      the next message, which is passed to the following call. The last
 *      return value is the line of the movement message below.
 *   4. promotion = fd2_get_class_promotion_data_entry(form_id). When its
 *      mv_bonus is not 0: store it in data_fd2_dialog_last_action_value_param,
 *      show GAME_TEXT_MOVE_INCREASED on that line, wait for a key, and add
 *      the low byte of data_fd2_dialog_last_action_value_param (not the
 *      table entry again, 0x31759) to move_range.
 *   5. fd2_recalculate_combat_stats re-derives AP/DP/hit/evade from the
 *      new base stats, then the dialog slides out.
 *   6. level = 1, exp = 0, hp_current = hp_max, mp_current = mp_max, and
 *      the keyboard buffer is cleared.
 *
 * The key code returned by fd2_wait_for_input_dialog_with_blink is not
 * used (0x31759 overwrites AL).
 * ---------------------------------------------------------------- */
void fd2_execute_class_promotion_with_dialog(uint32 char_idx)
{
    const character_growth *growth;
    const class_promotion_data_entry *promotion;
    int line;
    runtime_char *unit;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    growth = fd2_get_char_growth_entry((int)unit->form_id);
    fd2_clear_keyboard_buffer();
    fd2_dialog_open_speaker_portrait((uint32)unit->form_id);
    data_fd2_dialog_last_action_text_id_param =
        (uint32)unit->job_id + GAME_TEXT_JOB_NAME_BASE;
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_JOB_CHANGED,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
        SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);
    fd2_clear_keyboard_buffer();

    line = fd2_roll_stat_gain_and_show_message(
        &unit->base_ap, &growth->ap, GAME_TEXT_AP_INCREASED, 1);
    line = fd2_roll_stat_gain_and_show_message(
        &unit->base_dp, &growth->dp, GAME_TEXT_DP_INCREASED, line);
    line = fd2_roll_stat_gain_and_show_message(
        &unit->base_dx, &growth->dx, GAME_TEXT_DX_INCREASED, line);
    line = fd2_roll_stat_gain_and_show_message(
        (int16 *)&unit->hp_max, &growth->hp, GAME_TEXT_HP_MAX_INCREASED, line);
    line = fd2_roll_stat_gain_and_show_message(
        (int16 *)&unit->mp_max, &growth->mp, GAME_TEXT_MP_MAX_INCREASED, line);

    promotion = (const class_promotion_data_entry *)fd2_get_class_promotion_data_entry(
        (int)unit->form_id);
    if (promotion->mv_bonus != 0) {
        data_fd2_dialog_last_action_value_param = (int32)promotion->mv_bonus;
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_MOVE_INCREASED,
            (uint32)(line * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)
                     + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_wait_for_input_dialog_with_blink(0);
        unit->move_range += (uint8)data_fd2_dialog_last_action_value_param;
    }

    fd2_recalculate_combat_stats(char_idx);
    fd2_close_intro_dialog_with_slide_out();
    unit->level = 1;
    unit->exp = 0;
    unit->hp_current = unit->hp_max;
    unit->mp_current = unit->mp_max;
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_build_promotion_candidates_with_targets @ 0x31793  (1 caller)
 *
 * Build the list of party members who can promote, together with the form
 * (runtime_char.form_id, enum char_id) each one would promote to. Walks the
 * party in order; a member is a candidate when its level is at least
 * PROMOTION_MIN_LEVEL, its form is one of the basic forms
 * 0 .. PROMOTABLE_FORM_COUNT - 1 and it is not 蘭斯洛特 (CHAR_LANCELOT).
 * For the n-th candidate:
 *   out_chars[n]        = its runtime_char index;
 *   out_target_forms[n] = form + PROMOTED_FORM_BASE (default promotion),
 *     replaced by form + PROMOTED_FORM_KEY_ITEM_BASE when the member holds
 *     the form's key item
 *     (data_fd2_ui_per_basic_portrait_class_change_key_item_id_table[form]),
 *     and for 悠妮 (CHAR_YUNI) replaced again by CHAR_YUNI_SUMMONER when she
 *     holds 精靈契印 (ITEM_SPIRIT_PACT_SEAL).
 * Forms whose key-item entry is 0xFF are searched for item 0xFF like any
 * other id.
 *
 * Args (cdecl, 2x on stack; the caller pops them):
 *   out_chars        -- byte buffer for the candidates' runtime_char indices
 *   out_target_forms -- byte buffer for the candidates' target forms
 * Neither buffer is bounds-checked: the number of entries is limited only
 * by data_fd2_shared_menu_party_member_count (the caller's buffers hold 32).
 * Returns the number of candidates, kept as a byte and returned
 * zero-extended (0x31853).
 *
 * The rejections are written as continue statements: the loop is laid out
 * with the increment ahead of the test (0x317B8-0x317C6), which WPP386
 * produces only for a for loop whose body contains continue.
 *
 * Caller: fd2_run_class_promotion_menu_main (0x3139E).
 * ---------------------------------------------------------------- */
int fd2_build_promotion_candidates_with_targets(uint8 *out_chars,
                                                uint8 *out_target_forms)
{
    uint8 count;
    int char_idx;
    int form_id;
    runtime_char *unit;

    count = 0;
    for (char_idx = 0; char_idx < data_fd2_shared_menu_party_member_count; char_idx++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        form_id = unit->form_id;
        if (unit->level < PROMOTION_MIN_LEVEL) {
            continue;
        }
        if (form_id >= PROMOTABLE_FORM_COUNT) {
            continue;
        }
        if (form_id == CHAR_LANCELOT) {
            continue;
        }
        out_chars[count] = (uint8)char_idx;
        out_target_forms[count] = (uint8)(form_id + PROMOTED_FORM_BASE);
        if (fd2_find_inventory_slot_with_item(char_idx,
                data_fd2_ui_per_basic_portrait_class_change_key_item_id_table[form_id])
            != INVENTORY_SLOT_NOT_FOUND) {
            out_target_forms[count] = (uint8)(form_id + PROMOTED_FORM_KEY_ITEM_BASE);
        }
        if (form_id == CHAR_YUNI) {
            if (fd2_find_inventory_slot_with_item(char_idx, ITEM_SPIRIT_PACT_SEAL)
                != INVENTORY_SLOT_NOT_FOUND) {
                out_target_forms[count] = CHAR_YUNI_SUMMONER;
            }
        }
        count++;
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_run_class_promotion_menu_main @ 0x31385  (1 caller)
 *
 * CLASS PROMOTION main menu (church / promotion service). Sole caller:
 * fd2_run_chapter_intro_menu_typeC @ 0x3072F (town promotion option).
 *
 * Outer loop:
 *   1. fd2_build_promotion_candidates_with_targets builds the parallel
 *      candidate_chars[] / target_classes[] lists (eligibility checked
 *      inside that helper: level>=20, basic class only, key-item check).
 *   2. If count==0: load chapter type-C portrait, show "no one is ready"
 *      dialog (page 0x24F), wait input, slide out, return.
 *   3. Show "promote whom?" prompt (page 0x250), wait input(blink=1),
 *      slide out, clear keyboard buffer.
 *   4. fd2_promote_member_select_loop -> 1=commit / -1=cancel; cancel
 *      returns from the menu.
 *   5. Reload chapter portrait, fetch candidate_chars[cursor_idx] and
 *      target_classes[cursor_idx], set last_action_sprite_id =
 *      char.portrait_id+1, show "ready to become [class]?" dialog
 *      (page 0x252) via fd2_dialog_yes_no_prompt_loop. Loop back to
 *      the top if the typewriter returns -1 (cancel) or cursor_idx!=0
 *      (NO selected; yes=row 0, no=row 1).
 *   6. Consume the required item: class_id==0x34 (劍士/Lord direct path)
 *      consumes 精靈契印 (ITEM_SPIRIT_PACT_SEAL); class_id>0x31 consumes the key item read
 *      from data_fd2_ui_per_basic_portrait_class_change_key_item_id_table
 *      [char.portrait_id]; class_id<=0x31 (the 0x20..0x31 tier-1 upgrade)
 *      consumes nothing.
 *   7. fd2_set_bgm_track_with_fade(0x10,1) promotion fanfare,
 *      fd2_play_class_promotion_cinematic(char_idx,class_id),
 *      fd2_set_bgm_track_with_fade(0xB,0).
 *   8. rt_chars[idx].job_id = *fd2_get_class_promotion_data_entry(class_id);
 *      rt_chars[idx].portrait_id = target_classes[cursor_idx]. Free the
 *      portrait sprite cache if set, reopen FDICON.B24, reset the portrait
 *      cache count, reload every party portrait
 *      (fd2_load_portrait_to_cache(roster[7 + i*0x50])), fclose.
 *   9. fd2_execute_class_promotion_with_dialog(char_idx) (stat gains +
 *      spell unlock + HP/MP restore), clear keyboard, loop back to step 1.
 *
 * void __cdecl with the __CHK(0x7c) stack-probe prologue (compiler-
 * injected, not part of the source). The frame holds two parallel
 * 32-entry byte arrays (target_classes[], candidate_chars[]) plus the
 * stashed class_id. EDI caches char_idx, ESI the &rt_chars[idx] pointer
 * (and is also reused as the portrait reload counter); the trailing
 * ADD ESP / POP EBP,EDI,ESI,EBX / RET is the function's own epilogue.
 *
 * EAX-tracking notes (verified against the asm):
 *   - fd2_build_promotion_candidates_with_targets returns its byte count
 *     zero-extended (epilogue MOVZX EAX,[count]); TEST EAX,EAX is a true
 *     count==0 test and the value is forwarded as a plain count.
 *   - fd2_promote_member_select_loop (MOV ESI,EAX) and
 *     fd2_dialog_yes_no_prompt_loop (MOV EBX,EAX) genuinely consume EAX.
 *   - fd2_find_inventory_slot_with_item's result is passed straight into
 *     fd2_remove_inventory_slot_at, and fd2_get_class_promotion_data_entry
 *     returns a pointer that is immediately dereferenced (MOV AL,[EAX]).
 * ---------------------------------------------------------------- */
void fd2_run_class_promotion_menu_main(void)
{
    uint8 candidate_count;
    int sel;
    int typewriter_ret;
    uint32 char_idx;
    uint32 class_id;
    uint32 item_id;
    int do_consume;
    uint32 slot;
    uint8 *promo_entry;
    FILE *fp;
    int i;
    runtime_char *rt_chars;
    uint8 target_classes[32];
    uint8 candidate_chars[32];

    do {
        do {
            candidate_count = fd2_build_promotion_candidates_with_targets(
                candidate_chars, target_classes);
            if (candidate_count == 0) {
                fd2_dialog_open_speaker_portrait(
                    (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_NO_ONE_TO_PROMOTE,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                    SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_intro_dialog_with_slide_out();
                return;
            }

            fd2_dialog_open_speaker_portrait(
                (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_PROMOTE_WHOM,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            fd2_clear_keyboard_buffer();

            sel = fd2_promote_member_select_loop((int)candidate_count,
                candidate_chars, target_classes);
            fd2_close_intro_dialog_with_slide_out();
            if (sel == MENU_SELECT_CANCELLED) {
                return;
            }

            fd2_dialog_open_speaker_portrait(
                (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
            rt_chars = data_fd2_battle_runtime_char_array_ptr;
            char_idx = (uint32)candidate_chars[data_fd2_ui_menu_cursor_idx];
            class_id = (uint32)target_classes[data_fd2_ui_menu_cursor_idx];
            data_fd2_dialog_last_action_text_id_param =
                (uint32)rt_chars[char_idx].form_id + 1;

            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_PROMOTE_CONFIRM,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_clear_keyboard_buffer();
            typewriter_ret = fd2_dialog_yes_no_prompt_loop();
            fd2_animate_dialog_page_advance_collapse();
            fd2_close_intro_dialog_with_slide_out();
        } while (typewriter_ret == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES);

        do_consume = 0;
        item_id = 0;
        if (class_id == CHAR_YUNI_SUMMONER) {
            item_id = ITEM_SPIRIT_PACT_SEAL;
            do_consume = 1;
        }
        else if (class_id > PROMOTED_FORM_KEY_ITEM_BASE - 1) {
            item_id = (uint32)data_fd2_ui_per_basic_portrait_class_change_key_item_id_table
                [rt_chars[char_idx].form_id];
            do_consume = 1;
        }
        if (do_consume) {
            slot = (uint32)fd2_find_inventory_slot_with_item(char_idx, item_id);
            fd2_remove_inventory_slot_at(char_idx, slot);
        }

        fd2_set_bgm_track_with_fade(BGM_TRACK_PROMOTION, 1);
        fd2_play_class_promotion_cinematic(char_idx, class_id);
        fd2_set_bgm_track_with_fade(BGM_TRACK_TOWN, BGM_LOOP_FOREVER);

        promo_entry = fd2_get_class_promotion_data_entry((int)class_id);
        rt_chars[char_idx].job_id = *promo_entry;
        rt_chars[char_idx].form_id = (uint8)class_id;

        if (data_fd2_portrait_sprite_cache != 0) {
            free((void *)data_fd2_portrait_sprite_cache);
        }
        fp = fopen("FDICON.B24", "rb");
        data_fd2_resource_portrait_cache_count = 0;
        for (i = 0; i < (int)data_fd2_shared_menu_party_member_count; i++) {
            fd2_load_portrait_to_cache(
                (uint32)*(uint8 *)(data_fd2_shared_menu_party_roster_buffer_ptr
                                   + 7 + i * 0x50),
                (uint32)fp);
        }
        fclose(fp);

        fd2_execute_class_promotion_with_dialog(char_idx);
        fd2_clear_keyboard_buffer();
    } while (1);
}

/* ----------------------------------------------------------------
 * fd2_run_recruitment_or_branch_screen @ 0x318AD  (2 callers)
 *
 * Recruitment screen: the player picks exactly RECRUIT_SELECT_COUNT
 * members (RECRUIT_SELECT_COUNT_CH28 from CH28 on) for the next battle
 * out of roster entries 1 .. data_fd2_shared_menu_party_member_count - 1,
 * shown as a grid of RECRUIT_GRID_COLUMNS cells per row; cell i is roster
 * entry i + 1, and roster entry 0 is not on the grid. Returns 1 when the
 * pick is accepted and the player answers yes to "enter the
 * battlefield?", else 0; both callers (fd2_chapter_transition_menu,
 * fd2_chapter_transition_with_intro) open the screen again on 0.
 *
 *   - selection_state holds one byte per cell, 1 while that member is
 *     picked. Only its first 0x1E cells are cleared, but a full roster of
 *     ROSTER_CHAR_CAPACITY members also uses cell 0x1E.
 *   - Allocates four SCREEN_SIZE buffers: the three slide buffers
 *     (data_fd2_ui_slide_anim_accumulator_buf_ptr,
 *     data_fd2_ui_slide_bg_snapshot_buf_ptr,
 *     data_fd2_ui_slide_composed_target_buf_ptr) and the panel buffer.
 *     Copies the screen to the background snapshot and the snapshot to the
 *     panel buffer, draws sprites 0x14 and 0x15 of
 *     data_fd2_ui_anim_sprite_sheet_ptr (offset-table entries at +0x56 and
 *     +0x5A) and UI_SPRITE_RECRUIT_LEFT_PANEL onto the panel buffer, and
 *     renders the grid over it with fd2_render_recruitment_select_screen.
 *   - Slides the panel in: frames STATUS_SLIDE_FRAME_COUNT - 1 down to 0,
 *     COMMON_SFX_PANEL_SLIDE_IN at the first frame and at frame 5.
 *   - Reads keys while the result is MENU_SELECT_PENDING. Each key test is
 *     a separate if, so Enter also moves the cursor as Right does:
 *       Esc   - result MENU_SELECT_CANCELLED.
 *       Enter - COMMON_SFX_SELECT and toggles the cell under the cursor;
 *               once fd2_count_selected_chars reaches the pick count,
 *               result MENU_SELECT_CONFIRMED and
 *               fd2_reorder_party_by_selection moves the picked members to
 *               roster entries 1 .. pick count.
 *       Left, Right - one cell, wrapping between the first and the last.
 *       Up    - one row up unless on the first row.
 *       Down  - one row down while that row has a cell below the cursor.
 *     Every move plays COMMON_SFX_CURSOR_MOVE. The grid is rendered again
 *     and copied to the screen after every key.
 *   - Slides the panel out (frames 0 .. STATUS_SLIDE_FRAME_COUNT - 1,
 *     COMMON_SFX_PANEL_SLIDE_OUT at frames 0 and 7), restores the screen
 *     from the background snapshot and frees the four buffers.
 *   - On MENU_SELECT_CONFIRMED, reloads the portrait cache from FDICON.B24
 *     in the new roster order and checks the chapter's required members
 *     among the picked ones with fd2_require_char_id_in_active_party,
 *     which shows an error dialog and returns 0 when one is missing:
 *       CH17 with 蜜蒂 in the roster: CHAR_MITTI;
 *       CH18, CH20 and from CH27 on: CHAR_YUNI;
 *       CH19: CHAR_KAILAS;  CH21: CHAR_JONAH;  CH22, CH23: CHAR_SYLPHA;
 *       CH26: CHAR_YUNI, then CHAR_AZIMEGI;  other chapters: none.
 *   - When the checks pass, fd2_pin_required_char_to_party_slot1 moves the
 *     required member to roster entry 1 (CH26 pins 悠妮 and then 亞齊梅吉,
 *     who ends in entry 1; CH17 and CH19 pin nobody), and a yes/no dialog
 *     asks GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM. While it waits,
 *     data_fd2_battle_tile_map_ptr is BATTLE_TILE_MAP_DIALOG_ONLY;
 *     afterwards it is set to 0, the value both callers leave it at. The
 *     answer is yes when the prompt was not cancelled and
 *     data_fd2_ui_menu_cursor_idx is 0 (the yes option).
 * ---------------------------------------------------------------- */
int fd2_run_recruitment_or_branch_screen(void)
{
    uint8 selection_state[32];
    void *panel_buf;
    uint32 sprite;
    int max_chars;
    int cursor_idx;
    int result_flag;
    int scancode;
    int typewriter_ret;
    int i;
    FILE *fp;

    max_chars = RECRUIT_SELECT_COUNT;
    result_flag = MENU_SELECT_PENDING;
    cursor_idx = 0;
    memset(selection_state, 0, 0x1e);
    if (data_fd2_chapter_current_chapter_id > CH27) {
        max_chars = RECRUIT_SELECT_COUNT_CH28;
    }

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    panel_buf = malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);

    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove(panel_buf, (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    /* sprites 0x14 and 0x15: the entries at +0x56 and +0x5A of the
     * sheet's offset table (6-byte header, then 4 bytes per sprite). The
     * sprite address is computed before the pitch is pushed (0x3195F,
     * 0x3197F), which a separate statement gives. */
    sprite = data_fd2_ui_anim_sprite_sheet_ptr;
    sprite += *(int32 *)(sprite + 0x56);
    fd2_dialog_sprite_blit_normal(
        (uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, 0x5c, 7),
        sprite, SCREEN_PITCH);
    sprite = data_fd2_ui_anim_sprite_sheet_ptr;
    sprite += *(int32 *)(sprite + 0x5a);
    fd2_dialog_sprite_blit_normal(
        (uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E),
        sprite, SCREEN_PITCH);
    fd2_blit_indexed_sprite_rle((uint32)panel_buf + PIXEL_ADDR(0, SCREEN_PITCH, 5, 7), SCREEN_PITCH,
        data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_RECRUIT_LEFT_PANEL);

    fd2_render_recruitment_select_screen((uint32)panel_buf, max_chars,
        (uint32)selection_state, cursor_idx);

    for (i = STATUS_SLIDE_FRAME_COUNT - 1; i >= 0; i--) {
        if (i == STATUS_SLIDE_FRAME_COUNT - 1 || i == 5) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_PANEL_SLIDE_IN, 1);
        }
        fd2_render_status_screen_slide_frame((uint32)i,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    fd2_clear_keyboard_buffer();
    do {
        scancode = fd2_wait_input_with_recruitment_repaint((uint32)panel_buf,
            max_chars, (uint32)selection_state, cursor_idx);
        if (scancode == SCANCODE_ESC) {
            result_flag = MENU_SELECT_CANCELLED;
        }
        if (scancode == SCANCODE_ENTER) {
            fd2_play_sfx_sample_from_bank(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_SELECT, 1);
            selection_state[cursor_idx] = selection_state[cursor_idx] ^ 1;
            scancode = SCANCODE_RIGHT;
            if (fd2_count_selected_chars((uint32)selection_state) == max_chars) {
                result_flag = MENU_SELECT_CONFIRMED;
                fd2_reorder_party_by_selection(selection_state);
            }
        }
        if (scancode == SCANCODE_LEFT) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_CURSOR_MOVE, 1);
            cursor_idx--;
            if (cursor_idx == -1) {
                /* the last cell: roster entry member_count - 1 */
                cursor_idx = data_fd2_shared_menu_party_member_count - 2;
            }
        }
        if (scancode == SCANCODE_RIGHT) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_CURSOR_MOVE, 1);
            cursor_idx++;
            /* past the last cell: x ^ x clears the cursor to cell 0 (0x31AC4) */
            if (cursor_idx == data_fd2_shared_menu_party_member_count - 1) {
                cursor_idx = cursor_idx ^ (data_fd2_shared_menu_party_member_count - 1);
            }
        }
        if (scancode == SCANCODE_UP && cursor_idx > RECRUIT_GRID_COLUMNS - 1) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_CURSOR_MOVE, 1);
            cursor_idx -= RECRUIT_GRID_COLUMNS;
        }
        /* cursor_idx + RECRUIT_GRID_COLUMNS stays below the cell count
         * member_count - 1 */
        if (scancode == SCANCODE_DOWN &&
            cursor_idx < data_fd2_shared_menu_party_member_count - (RECRUIT_GRID_COLUMNS + 1)) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_CURSOR_MOVE, 1);
            cursor_idx += RECRUIT_GRID_COLUMNS;
        }
        fd2_render_recruitment_select_screen((uint32)panel_buf,
            max_chars, (uint32)selection_state, cursor_idx);
        memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_SIZE);
    } while (result_flag == MENU_SELECT_PENDING);

    /* tested against the last frame: CMP 0xB / JG (0x31B5E) */
    for (i = 0; i <= STATUS_SLIDE_FRAME_COUNT - 1; i++) {
        if (i == 0 || i == 7) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_PANEL_SLIDE_OUT, 1);
        }
        fd2_render_status_screen_slide_frame((uint32)i,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }
    memmove((void *)SCREEN_BASE,
        (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free(panel_buf);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);

    if (result_flag == MENU_SELECT_CONFIRMED) {
        /* the portrait cache follows the roster order */
        free((void *)data_fd2_portrait_sprite_cache);
        fp = fopen("FDICON.B24", "rb");
        data_fd2_resource_portrait_cache_count = 0;
        for (i = 0; i < data_fd2_shared_menu_party_member_count; i++) {
            fd2_load_portrait_to_cache(
                ((runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr)[i].form_id,
                (uint32)fp);
        }
        fclose(fp);

        if (data_fd2_chapter_current_chapter_id == CH17 &&
            fd2_check_party_has_char_id(CHAR_MITTI) != 0) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_MITTI);
        }
        else if (data_fd2_chapter_current_chapter_id == CH18 ||
                 data_fd2_chapter_current_chapter_id == CH20 ||
                 data_fd2_chapter_current_chapter_id > CH26) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_YUNI);
        }
        else if (data_fd2_chapter_current_chapter_id == CH19) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_KAILAS);
        }
        else if (data_fd2_chapter_current_chapter_id == CH21) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_JONAH);
        }
        else if (data_fd2_chapter_current_chapter_id == CH22 ||
                 data_fd2_chapter_current_chapter_id == CH23) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_SYLPHA);
        }
        else if (data_fd2_chapter_current_chapter_id == CH26) {
            result_flag = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_YUNI);
            if (result_flag != 0) {
                result_flag = fd2_require_char_id_in_active_party((uint32)max_chars,
                    CHAR_AZIMEGI);
            }
        }
    }

    if (result_flag == MENU_SELECT_CONFIRMED) {
        if (data_fd2_chapter_current_chapter_id == CH18 ||
            data_fd2_chapter_current_chapter_id == CH20 ||
            data_fd2_chapter_current_chapter_id > CH26) {
            fd2_pin_required_char_to_party_slot1(CHAR_YUNI);
        }
        else if (data_fd2_chapter_current_chapter_id == CH21) {
            fd2_pin_required_char_to_party_slot1(CHAR_JONAH);
        }
        else if (data_fd2_chapter_current_chapter_id == CH22 ||
                 data_fd2_chapter_current_chapter_id == CH23) {
            fd2_pin_required_char_to_party_slot1(CHAR_SYLPHA);
        }
        else if (data_fd2_chapter_current_chapter_id == CH26) {
            fd2_pin_required_char_to_party_slot1(CHAR_YUNI);
            fd2_pin_required_char_to_party_slot1(CHAR_AZIMEGI);
        }

        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        data_fd2_battle_tile_map_ptr = (battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;
        fd2_clear_keyboard_buffer();
        typewriter_ret = fd2_dialog_yes_no_prompt_loop();
        data_fd2_battle_tile_map_ptr = 0;
        fd2_animate_dialog_page_advance_collapse();
        fd2_close_intro_dialog_with_slide_out();
        if (typewriter_ret == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx != 0) {
            result_flag = 0;
        }
    }
    else {
        /* Esc, or a required member missing */
        result_flag = 0;
    }
    return result_flag;
}

void fd2_run_revive_menu_main(void)
{
    int dead_count;
    int sel;
    int typewriter_ret;
    uint8 chosen_idx;
    runtime_char *rc;
    uint8 candidate_chars[32];

    do {
        dead_count = fd2_build_dead_chars_list_for_revive(candidate_chars);
        if (dead_count == 0) {
            fd2_dialog_open_speaker_portrait(
                (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_NO_ONE_TO_REVIVE,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(0);
            fd2_close_intro_dialog_with_slide_out();
            return;
        }

        fd2_dialog_open_speaker_portrait(
            (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_REVIVE_WHOM,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(1);
        fd2_close_intro_dialog_with_slide_out();

        sel = fd2_revive_member_select_loop((uint32)dead_count,
                                              candidate_chars);
        fd2_close_intro_dialog_with_slide_out();
        if (sel == MENU_SELECT_CANCELLED) {
            return;
        }

        fd2_dialog_open_speaker_portrait(
            (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[4]);
        rc = data_fd2_battle_runtime_char_array_ptr;
        chosen_idx = candidate_chars[data_fd2_ui_menu_cursor_idx];
        data_fd2_dialog_last_action_text_id_param =
            (uint32)rc[chosen_idx].char_id + 1;
        data_fd2_dialog_last_action_value_param =
            (uint32)rc[chosen_idx].level *
            (int32)data_fd2_ui_per_job_revive_or_promote_cost_table
                [rc[chosen_idx].job_id - 1];

        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_REVIVE_COST_CONFIRM,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        typewriter_ret = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if (typewriter_ret != DIALOG_PROMPT_CANCELLED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
            if ((int32)data_fd2_dialog_last_action_value_param <=
                    (int32)data_fd2_shared_party_total_gold) {
                fd2_animate_money_decrement(
                    data_fd2_dialog_last_action_value_param);
                rc[chosen_idx].flags = 0;
                rc[chosen_idx].hp_current = rc[chosen_idx].hp_max;
                fd2_dialog_sprite_blit_normal(
                    (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 5, 95),
                    (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr +
                        *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                                   + 10),
                    SCREEN_PITCH);
                fd2_render_decimal_number_to_buffer(
                    (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 16, 99), SCREEN_PITCH,
                    data_fd2_shared_party_total_gold, UI_SPRITE_DIGITS_WHITE, GOLD_DISPLAY_DIGITS);
                fd2_close_intro_dialog_with_slide_out();
                fd2_set_bgm_track_with_fade(BGM_TRACK_REVIVE, 1);
                fd2_animate_shop_transaction_feedback();
                fd2_set_bgm_track_with_fade(BGM_TRACK_TOWN, 1);
                continue;
            }
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_NOT_ENOUGH_GOLD,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
        }
        fd2_close_intro_dialog_with_slide_out();
    } while (1);
}

/* ----------------------------------------------------------------
 * UI slide-in/out animation render-workspace pointer (BSS, zero at rest).
 *
 * data_fd2_ui_slide_anim_accumulator_buf_ptr @ 0x53C5B (.object2)
 *   Per-frame interpolated 320x200 (mode 13h) image buffer used by the
 *   menu slide-in/slide-out transitions (status / portrait / shop /
 *   promote / save / spell-select / chapter-intro). Assigned at runtime
 *   via malloc(64000) by each opener and free()d on close; never
 *   statically initialized, so it lives in BSS and rests at 0.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_ui_slide_anim_accumulator_buf_ptr;

/* data_fd2_ui_slide_bg_snapshot_buf_ptr @ 0x53C5F (.object2)
 *   Pristine 320x200 background snapshot captured from VGA (0xA0000) at
 *   the start of each slide transition and used to restore the backdrop
 *   between frames. Same lifecycle as the accumulator above: assigned via
 *   malloc(64000) by each opener, free()d on close, never
 *   statically initialized -> lives in BSS, rests at 0. */
uint8 *data_fd2_ui_slide_bg_snapshot_buf_ptr;

/* data_fd2_ui_slide_composed_target_buf_ptr @ 0x53C63 (.object2)
 *   Fully composed 320x200 target image for the slide transition: the
 *   background snapshot is copied in, then the status panel / inventory
 *   grid / portrait / shop / promote content is rendered on top, giving
 *   the final frame the animation slides toward. Same lifecycle as the
 *   two pointers above: assigned via malloc(64000) by each opener,
 *   free()d on close, never statically initialized -> lives in BSS, rests
 *   at 0. */
uint8 *data_fd2_ui_slide_composed_target_buf_ptr;

/* data_fd2_ui_menu_candidate_array_ptr @ 0x54143 (.object2)
 *   Universal scrollable-menu candidate pointer: points at the byte array
 *   of valid candidate ids currently shown in the active menu/grid. Paired
 *   with the visible-row count @ 0x5413F. Each menu flow assigns it to a
 *   local byte[] up front (writers: fd2_run_buy_item_menu sets it to the
 *   equip-eligible char-id list; fd2_revive_member_select_loop and
 *   fd2_promote_member_select_loop set it to the promotable-member /
 *   candidate-class list); the chapter-intro panel renderer reads it back
 *   as candidate_array_ptr[scroll_offset + i] (a byte index into the
 *   portrait/sprite cache). Asm: store at 0x2F24C is MOV [0x54143],EAX with
 *   EAX = ESP (address of a stack-local byte[32]) -> a single 4-byte
 *   pointer slot; reads are byte-wide. Never statically initialized -> lives
 *   in BSS, rests at 0. (Ghidra previously mis-labeled this as
 *   chapter_intro_face_table_ptr after its first-observed chapter-face use.) */
uint8 *data_fd2_ui_menu_candidate_array_ptr;

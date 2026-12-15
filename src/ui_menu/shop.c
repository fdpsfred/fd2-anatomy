/*
 * shop.c — Shop / give-item screen: panel open animation + navigation loop.
 *
 * fd2_open_shop_dialog_panel @ 0x2E0BD (3 callers: fd2_run_buy_item_menu,
 *   fd2_run_sell_item_menu, fd2_run_give_item_menu)
 * fd2_shop_menu_input_loop @ 0x2DF6B (3 callers: fd2_run_buy_item_menu,
 *   fd2_run_sell_item_menu, fd2_run_give_item_menu)
 * fd2_pick_stat_compare_color @ 0x2EF8F (1 caller:
 *   fd2_render_party_roster_with_item_stat_preview)
 * fd2_run_buy_item_menu @ 0x2F0B0 (1 caller: fd2_run_chapter_intro_menu_main)
 * fd2_run_sell_item_menu @ 0x2F642 (1 caller: fd2_run_chapter_intro_menu_main)
 * fd2_run_equip_member_menu @ 0x2F883 (1 caller: fd2_run_chapter_intro_menu_main)
 * fd2_run_give_item_menu @ 0x2F8EA (2 callers: fd2_run_chapter_intro_menu_main,
 *   fd2_run_chapter_intro_menu_typeC)
 */

#include "fd2.h"
#include <stdlib.h>
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_pick_stat_compare_color @ 0x2EF8F  (1 caller)
 *
 * Pick the digit set used to draw one stat of the item-preview roster:
 * the member's current stat against the stat with the previewed item
 * equipped, compared signed. The result is a value of enum ui_sprite,
 * the first sprite ('0') of a digit set in the UI sprite sheet:
 *   current == preview -> UI_SPRITE_DIGITS_WHITE  (0x2EFA3, no change)
 *   current <  preview -> UI_SPRITE_DIGITS_GREEN  (0x2EFAB, stat goes up)
 *   current >  preview -> UI_SPRITE_DIGITS_YELLOW (0x2EFB1, stat goes down)
 *
 * The sole caller fd2_render_party_roster_with_item_stat_preview calls it
 * once per compared stat of each listed member and passes the result as
 * the digit-set argument of fd2_render_decimal_number_to_buffer for both
 * the current and the preview value. Stack call: the caller pushes
 * preview_stat then current_stat and removes both with ADD ESP,8.
 * ---------------------------------------------------------------- */
uint32 fd2_pick_stat_compare_color(int current_stat, int preview_stat)
{
    if (current_stat == preview_stat) {
        return UI_SPRITE_DIGITS_WHITE;
    }
    if (current_stat < preview_stat) {
        return UI_SPRITE_DIGITS_GREEN;
    }
    return UI_SPRITE_DIGITS_YELLOW;
}

/* ----------------------------------------------------------------
 * fd2_shop_menu_input_loop @ 0x2DF6B  (3 callers)
 *
 * Item selection on the buy, sell and give-item screens. The items are
 * laid out as a grid of MENU_GRID_COLUMNS columns, of which
 * MENU_GRID_VISIBLE_CELLS cells (3 rows) are visible at a time;
 * data_fd2_ui_menu_cursor_idx is the selected item and
 * data_fd2_ui_menu_scroll_offset the first visible cell. The caller sets
 * both and opens the panel with fd2_open_shop_dialog_panel first.
 *
 * Each pass waits for one key with
 * fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_SCROLL_ARROWS),
 * which keeps the grid's scroll arrows animated, and handles it:
 *   Right: unless on the last item, move to the next one.
 *   Left:  unless on the first item, move to the previous one.
 *   Up:    unless in the first row, move one row up.
 *   Down:  if item_count - MENU_GRID_COLUMNS is above the cursor, move one
 *          row down (the cursor never moves past the last item).
 *   Enter or Space: return MENU_SELECT_CONFIRMED.
 *   Esc:   return MENU_SELECT_CANCELLED.
 * Other keys are ignored. A move plays COMMON_SFX_CURSOR_MOVE from the
 * data_fd2_audio_fdother_sfx_bank_buf_ptr bank before moving. When the
 * cursor ends up below the visible cells, the view scrolls down one row
 * (fd2_animate_scroll_up_in_shop_dialog: the items slide up); when it
 * ends up above them, the view scrolls up one row
 * (fd2_animate_scroll_down_in_shop_dialog). The grid is then redrawn
 * directly on the screen with fd2_render_shop_item_grid. The cursor stays
 * in data_fd2_ui_menu_cursor_idx for the caller.
 *
 * item_id_array is only passed on to fd2_render_shop_item_grid, together
 * with the low byte of sell_mode_flag (0 when buying, 1 when selling or
 * giving: prices shown at 3/4).
 *
 * All the cursor comparisons are signed (0x2DFC6 JL, 0x2E029 JGE,
 * 0x2E045 JL, 0x2E074 JLE). Stack call: the callers push three arguments
 * and remove them with ADD ESP,0xC.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag)
{
    int scancode;
    int result;

    result = MENU_SELECT_PENDING;
    do {
        scancode = fd2_wait_input_with_chapter_dialog_blink(MENU_PANEL_SCROLL_ARROWS);
        if (scancode == SCANCODE_RIGHT) {
            if (item_count - 1 != data_fd2_ui_menu_cursor_idx) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + 1;
scroll_down_check:
                /* >= rather than > VISIBLE_CELLS - 1: CMP EAX,0x6 / JL at 0x2DFC3 */
                if (data_fd2_ui_menu_cursor_idx - data_fd2_ui_menu_scroll_offset
                        >= MENU_GRID_VISIBLE_CELLS) {
                    data_fd2_ui_menu_scroll_offset =
                        data_fd2_ui_menu_scroll_offset + MENU_GRID_COLUMNS;
                    fd2_animate_scroll_up_in_shop_dialog();
                }
redraw_grid:
                /* the (uint8) cast reads the low byte from the argument slot on
                   each redraw: MOVZX EAX,byte ptr [ESP+0x18] at 0x2DFD4 */
                fd2_render_shop_item_grid(item_count, item_id_array,
                    data_fd2_ui_menu_cursor_idx, SCREEN_BASE, (uint8)sell_mode_flag);
            }
        }
        else if (scancode == SCANCODE_LEFT) {
            if (data_fd2_ui_menu_cursor_idx != 0) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - 1;
scroll_up_check:
                if (data_fd2_ui_menu_cursor_idx < data_fd2_ui_menu_scroll_offset) {
                    data_fd2_ui_menu_scroll_offset =
                        data_fd2_ui_menu_scroll_offset - MENU_GRID_COLUMNS;
                    fd2_animate_scroll_down_in_shop_dialog();
                }
                goto redraw_grid;
            }
        }
        else if (scancode == SCANCODE_UP) {
            /* >= rather than > COLUMNS - 1: CMP [cursor],0x2 / JL at 0x2E03E */
            if (data_fd2_ui_menu_cursor_idx >= MENU_GRID_COLUMNS) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx - MENU_GRID_COLUMNS;
                goto scroll_up_check;
            }
        }
        else if (scancode == SCANCODE_DOWN) {
            if (data_fd2_ui_menu_cursor_idx < (int)(item_count - MENU_GRID_COLUMNS)) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_cursor_idx + MENU_GRID_COLUMNS;
                goto scroll_down_check;
            }
        }
        else if ((scancode == SCANCODE_ENTER) || (scancode == SCANCODE_SPACE)) {
            result = MENU_SELECT_CONFIRMED;
        }
        else if (scancode == SCANCODE_ESC) {
            result = MENU_SELECT_CANCELLED;
        }
    } while (result == MENU_SELECT_PENDING);
    return result;
}

/* ----------------------------------------------------------------
 * fd2_open_shop_dialog_panel @ 0x2E0BD  (3 callers)
 *
 * Slide the item panel of the buy, sell and give-item screens up from the
 * bottom of the screen. fd2_run_buy_item_menu passes sell_mode_flag 0;
 * fd2_run_sell_item_menu and fd2_run_give_item_menu pass 1, which makes
 * fd2_render_shop_item_grid show 3/4 of each price.
 *
 * The three screen-sized buffers it allocates are the ones
 * fd2_close_intro_dialog_with_slide_out uses and frees when the panel
 * slides out again:
 *   data_fd2_ui_slide_anim_accumulator_buf_ptr  frame being composed
 *   data_fd2_ui_slide_bg_snapshot_buf_ptr       the screen before the panel
 *   data_fd2_ui_slide_composed_target_buf_ptr   the screen with the panel
 * The composed screen is the snapshot with the panel background (sprite
 * 0x10 of the menu-screen atlas) drawn at row 0x70, column
 * WIDE_PANEL_MARGIN, and
 * the item grid with the current cursor drawn over it. The slide takes 6
 * frames with the panel top at rows 0xB1, 0xA4, 0x97, 0x8A, 0x7D and 0x70.
 *
 * None of the malloc results is checked for NULL (0x2E0D5, 0x2E0E7,
 * 0x2E0F9).
 * ---------------------------------------------------------------- */
void fd2_open_shop_dialog_panel(uint32 item_count, uint8 *item_id_array,
                                uint32 sell_mode_flag)
{
    uint32 panel_sprite;
    int frame;

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);

    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    /* Atlas offset 0x46 is entry 0x10 of the sprite offset table that
     * starts at +6 (6 + 0x10 * 4): the panel background. A local, since
     * the original computes it before pushing the stride (0x2E12F-0x2E137);
     * written inline in the call, the stride is pushed first. */
    panel_sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                 + *(uint32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr + 0x46);
    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70),
        panel_sprite, SCREEN_PITCH);

    /* Only the low byte of the flag is passed: the cast gives the original
     * MOVZX at 0x2E150, where "& 0xff" gives MOV and AND. */
    fd2_render_shop_item_grid(item_count, item_id_array,
        data_fd2_ui_menu_cursor_idx,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr, (uint8)sell_mode_flag);

    for (frame = 5; frame >= 0; frame--) {
        fd2_slide_panel_down_step(
            frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }
}

/* ----------------------------------------------------------------
 * fd2_run_buy_item_menu @ 0x2F0B0  (1 caller: fd2_run_chapter_intro_menu_main)
 *
 * Top-level loop for the BUY branch of the chapter-intro shop menu. Each
 * iteration: open the item-grid panel, run the cursor loop, and on a commit
 * walk the buy flow (eligibility filter -> "buy for whom?" confirm ->
 * affordability -> recipient roster select -> inventory-full check -> add item
 * -> optional auto-equip -> transaction + money-drop animation). Esc on the
 * item grid exits.
 *
 *   shop_item_count     number of items offered this visit
 *   shop_item_id_array  byte array of item ids (indexed by the saved cursor)
 *
 * Per-shop-tier dialog text ids are pulled from five short[6] tables, indexed
 * by data_fd2_chapter_intro_menu_cursor_state (the shop variant, 0..5). Four of
 * them are snapshotted into local arrays up front (matching the binary's MOVSD
 * block copies); the inventory-full table is read straight from the global:
 *   buy_for     (0x526FA) -> "buy for whom?" confirmation
 *   no_money    (0x52706) -> "can't afford"
 *   no_equip    (0x52712) -> "no one can equip this"
 *   auto_equip  (0x5271E) -> "auto-equip the gear just bought?"
 *   inv_full    (0x5265F) -> "inventory is full"
 *
 * Item category: fd2_get_item_effect_entry(item_id)->type < 0x20 means gear (an
 * equip eligibility scan + stat-preview roster + auto-equip prompt apply); >=
 * 0x20 is a consumable (whole party eligible, plain roster select, no equip).
 * Price is the 16-bit field item_entry->price.
 *
 * The binary's __CHK(0x90) stack-probe prologue is compiler-injected and not
 * part of the source, so it is omitted (as in the sibling shop functions). The
 * decompiler's frame_pad[4004] / in_stack_00000000 are __CHK artifacts and not
 * real locals (the real frame is the 0x58 declared below).
 *
 * EAX-bug notes (each "CALL then use return" point checked against asm):
 *   - fd2_get_item_effect_entry returns the item-effect pointer (EBX), used for
 *     the type byte and the price word.
 *   - fd2_shop_menu_input_loop / both roster select loops return the full int
 *     selection (-1 cancel / 1 commit), captured as int (no byte narrowing).
 *   - fd2_dialog_yes_no_prompt_loop returns the yes/no choice (-1 / else);
 *     the actual yes/no is then read from data_fd2_ui_menu_cursor_idx.
 *   - In the auto-equip branch the slot index is fd2_count_usable_inventory_
 *     slots(recipient) - 1 (the asm SUB EAX,ESI has ESI == 1 here, the commit
 *     result, which is provably 1 on this path).
 *
 * The gold-vs-price test is SIGNED (asm JGE), so both sides are cast to int.
 * ---------------------------------------------------------------- */
void fd2_run_buy_item_menu(uint32 shop_item_count, uint8 *shop_item_id_array)
{
    int16   buy_for_table[6];
    int16   no_money_table[6];
    int16   no_equip_table[6];
    int16   auto_equip_table[6];
    uint8   eligible_chars[32];
    const item_effect *item_entry;
    uint32  item_id;
    uint32  candidate_count;
    uint32  scan_iter;
    uint32  saved_visible_count;
    uint32  buy_char_idx;
    int     menu_choice;
    int     confirm_choice;
    int     auto_equip_choice;
    int     select_result;
    int     slot_count;
    uint8   recipient;

    memcpy(no_equip_table, data_fd2_dialog_shop_no_equip_dialog_text_id_table,
           sizeof(no_equip_table));
    memcpy(buy_for_table, data_fd2_dialog_shop_buy_for_dialog_text_id_table,
           sizeof(buy_for_table));
    memcpy(auto_equip_table,
           data_fd2_dialog_shop_auto_equip_dialog_text_id_table,
           sizeof(auto_equip_table));
    memcpy(no_money_table, data_fd2_dialog_shop_no_money_dialog_text_id_table,
           sizeof(no_money_table));

    for (;;) {
        data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_saved_cursor_idx;
        data_fd2_ui_menu_scroll_offset = data_fd2_ui_menu_saved_scroll_offset;
        fd2_open_shop_dialog_panel(shop_item_count, shop_item_id_array, 0);
        menu_choice = fd2_shop_menu_input_loop(shop_item_count,
                                               shop_item_id_array, 0);
        data_fd2_ui_menu_saved_cursor_idx = data_fd2_ui_menu_cursor_idx;
        data_fd2_ui_menu_saved_scroll_offset = data_fd2_ui_menu_scroll_offset;
        fd2_close_intro_dialog_with_slide_out();
        if (menu_choice == MENU_SELECT_CANCELLED) {
            return;
        }

        item_id = *(uint8 *)(data_fd2_ui_menu_saved_cursor_idx
                             + shop_item_id_array);
        data_fd2_dialog_last_action_text_id_param = item_id + GAME_TEXT_ITEM_NAME_BASE;
        item_entry = fd2_get_item_effect_entry(item_id);
        data_fd2_dialog_last_action_value_param =
            item_entry->price;

        candidate_count = 0;
        for (scan_iter = 0;
             (int)scan_iter < (int)data_fd2_shared_menu_party_member_count;
             scan_iter++) {
            if (item_entry->type < (int)ITEM_TYPE_CONSUMABLE) {
                if (fd2_check_job_can_equip_item(scan_iter, item_id) != 1) {
                    continue;
                }
            }
            eligible_chars[candidate_count] = (uint8)scan_iter;
            candidate_count++;
        }

        if (item_entry->type < (int)ITEM_TYPE_CONSUMABLE && candidate_count == 0) {
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                no_equip_table[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        saved_visible_count = data_fd2_ui_menu_list_item_count;
        data_fd2_ui_menu_list_item_count = candidate_count;
        data_fd2_ui_menu_candidate_array_ptr = eligible_chars;

        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            buy_for_table[data_fd2_ui_town_menu_cursor],
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        confirm_choice = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();
        if (confirm_choice == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_NO) {
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        if ((int)data_fd2_shared_party_total_gold
                < (int)data_fd2_dialog_last_action_value_param) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                no_money_table[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_close_intro_dialog_with_slide_out();

        if (item_entry->type < (int)ITEM_TYPE_CONSUMABLE) {
            select_result = fd2_party_roster_class_select_loop(candidate_count,
                (uint32)eligible_chars, item_id);
        } else {
            data_fd2_ui_menu_list_item_count =
                data_fd2_shared_menu_party_member_count;
            select_result = fd2_party_roster_single_select_loop();
        }
        data_fd2_ui_menu_list_item_count = saved_visible_count;
        fd2_close_intro_dialog_with_slide_out();
        if (select_result != MENU_SELECT_CONFIRMED) {
            continue;
        }

        recipient = eligible_chars[data_fd2_ui_menu_cursor_idx];
        if (fd2_count_occupied_inventory_slots(recipient) == INVENTORY_SLOT_COUNT) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[recipient].form_id
                + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                data_fd2_dialog_shop_inventory_full_dialog_text_id_table[
                    data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_add_item_to_inventory(recipient, item_id);
        if (item_entry->type < (int)ITEM_TYPE_CONSUMABLE) {
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                auto_equip_table[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            buy_char_idx = recipient;
            auto_equip_choice = fd2_dialog_yes_no_prompt_loop();
            fd2_animate_dialog_page_advance_collapse();
            if (auto_equip_choice != DIALOG_PROMPT_CANCELLED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
                slot_count = fd2_count_occupied_inventory_slots(buy_char_idx);
                fd2_equip_item_in_slot(buy_char_idx, slot_count - 1);
                fd2_recalculate_combat_stats(buy_char_idx);
            }
            fd2_close_intro_dialog_with_slide_out();
        }
        fd2_animate_shop_transaction_feedback();
        fd2_animate_money_decrement(data_fd2_dialog_last_action_value_param);
    }
}

/* ----------------------------------------------------------------
 * fd2_run_sell_item_menu @ 0x2F642  (1 caller: fd2_run_chapter_intro_menu_main)
 *
 * Top-level loop for the SELL branch of the chapter-intro shop menu. The mirror
 * of fd2_run_buy_item_menu: it picks the seller char FIRST, builds that char's
 * inventory list, then runs the item grid; on a commit it sells the chosen item
 * at 75% of its base price (price * 3 / 4). Esc on the seller roster exits.
 *
 * Per iteration:
 *   1. data_fd2_ui_menu_visible_item_count = party_member_count, then
 *      fd2_party_roster_single_select_loop() picks the seller. -1 (Esc) returns.
 *   2. Build the seller's inventory id list: for slot 0..7, skip slots whose
 *      flag byte (inventory_slots[slot*2]) has bit 0x80 set (empty); otherwise
 *      append the item id (inventory_slots[slot*2+1]) to a local 8-byte list.
 *   3. If the list is empty, show the "nothing to sell" reject dialog (second
 *      table) and loop back to the seller roster.
 *   4. Otherwise reset cursor/scroll, open the sell-mode item panel (sell_mode=1
 *      shows 75% price), and run the shop input loop (sell_mode=1). -1 (Esc)
 *      loops back to the seller roster.
 *   5. On commit, read the chosen slot's item id via
 *      fd2_get_inventory_slot_item_id(seller, cursor), set the portrait param
 *      (item_id + 0xB5), and compute the sale price = item_entry->price * 3 / 4
 *      (signed >>2) into data_fd2_dialog_last_action_value_param.
 *   6. Show the "sell?" yes/no confirm dialog (first table); cancel / "no"
 *      (cursor == 1) loops back. On "yes": transaction feedback, a money-gain
 *      animation of the sale price, remove the slot, and recompute combat stats.
 *
 * Per-shop-tier dialog text ids come from two short[6] tables indexed by
 * data_fd2_chapter_intro_menu_cursor_state (the shop variant, 0..5), snapshotted
 * up front into local arrays (matching the binary's MOVSD block copies):
 *   sell_for   (0x5272A) -> "what would you sell?" confirm
 *   no_items   (0x52736) -> "you have nothing to sell" reject
 *
 * Price is the 16-bit field item_entry->price (same field the buy sibling
 * reads); fd2_get_item_effect_entry returns the item-effect pointer.
 *
 * The binary's __CHK(0x54) stack-probe prologue is compiler-injected and not
 * part of the source, so it is omitted (as in the sibling shop functions). The
 * decompiler's frame_pad[4036] / in_stack_00000000 are __CHK artifacts and not
 * real locals.
 *
 * EAX-bug notes (each "CALL then use return" point checked against asm):
 *   - fd2_party_roster_single_select_loop returns the full int selection
 *     (-1 cancel), captured as int (no byte narrowing). The seller index is
 *     then read from data_fd2_ui_menu_cursor_idx.
 *   - fd2_get_inventory_slot_item_id returns a clean zero-extended byte (its
 *     tail is MOVZX EAX,[..]; RET), so item_id + 0xB5 and the price word
 *     both use the byte value unambiguously.
 *   - fd2_shop_menu_input_loop returns the full int (-1 cancel / 1 commit).
 *   - fd2_dialog_yes_no_prompt_loop returns the yes/no choice (-1 / else);
 *     the actual yes/no is then read from data_fd2_ui_menu_cursor_idx (== 1 is
 *     "no").
 *
 * The sale price is a plain signed integer (price*3)>>2 (asm SHL/SUB then SAR),
 * which floors toward zero for the always-non-negative price*3.
 * ---------------------------------------------------------------- */
void fd2_run_sell_item_menu(void)
{
    int16   sell_for_table[6];
    int16   no_items_table[6];
    uint8   char_inventory[8];
    const item_effect *item_entry;
    uint32  seller;
    uint32  slot_idx;
    uint8   item_id;
    int     select_result;
    uint32  inv_count;
    int     slot_iter;
    int     menu_result;
    int     confirm_choice;

    memcpy(sell_for_table, data_fd2_dialog_shop_sell_for_dialog_text_id_table,
           sizeof(sell_for_table));
    memcpy(no_items_table,
           data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table,
           sizeof(no_items_table));

    for (;;) {
        data_fd2_ui_menu_list_item_count =
            data_fd2_shared_menu_party_member_count;
        select_result = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        if (select_result == MENU_SELECT_CANCELLED) {
            return;
        }
        seller = data_fd2_ui_menu_cursor_idx;

        inv_count = 0;
        for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
            if ((data_fd2_battle_runtime_char_array_ptr[seller]
                     .inventory[slot_iter].flags & SLOT_EMPTY) == 0) {
                char_inventory[inv_count] =
                    data_fd2_battle_runtime_char_array_ptr[seller]
                        .inventory[slot_iter].item_id;
                inv_count++;
            }
        }

        if (inv_count == 0) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[seller].form_id + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                no_items_table[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        data_fd2_ui_menu_cursor_idx = 0;
        data_fd2_ui_menu_scroll_offset = 0;
        fd2_open_shop_dialog_panel(inv_count, char_inventory, 1);
        data_fd2_ui_menu_list_item_count = inv_count;
        menu_result = fd2_shop_menu_input_loop(inv_count,
                                               char_inventory, 1);
        if (menu_result == MENU_SELECT_CANCELLED) {
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }
        slot_idx = data_fd2_ui_menu_cursor_idx;
        fd2_close_intro_dialog_with_slide_out();

        item_id = fd2_get_inventory_slot_item_id(seller,
                                                 data_fd2_ui_menu_cursor_idx);
        data_fd2_dialog_last_action_text_id_param = item_id + (int)GAME_TEXT_ITEM_NAME_BASE;
        item_entry = fd2_get_item_effect_entry(item_id);
        data_fd2_dialog_last_action_value_param =
            (uint32)((int)((uint32)item_entry->price * 3) >> 2);

        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            sell_for_table[data_fd2_ui_town_menu_cursor],
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        confirm_choice = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();
        if (confirm_choice == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_NO) {
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_close_intro_dialog_with_slide_out();
        fd2_animate_shop_transaction_feedback();
        fd2_animate_money_increment(data_fd2_dialog_last_action_value_param);
        fd2_remove_inventory_slot_at(seller, slot_idx);
        fd2_recalculate_combat_stats(seller);
    }
}

/* ----------------------------------------------------------------
 * fd2_run_equip_member_menu @ 0x2F883  (1 caller:
 *   fd2_run_chapter_intro_menu_main, option idx 2 = 裝備)
 *
 * Top-level loop for the EQUIP branch of the chapter-intro shop menu. Each
 * iteration: present the full party roster, let the player pick a member, run
 * that member's 8-slot equip/unequip inventory submenu, then reload the chapter
 * speaker portrait. Esc on the roster exits the loop.
 *
 * Per iteration:
 *   1. data_fd2_ui_menu_visible_item_count = party_member_count, then
 *      fd2_party_roster_single_select_loop() picks the member; the selection is
 *      kept (signed -1 means Esc).
 *   2. fd2_close_intro_dialog_with_slide_out() tears down the roster panel.
 *   3. Snapshot data_fd2_dialog_active_portrait_blit_offset (the equip submenu
 *      clobbers it) — done after the Esc check, since the snapshot is unused on
 *      the exit path (matching the binary's MOV-after-JZ ordering).
 *   4. On Esc (selection == -1) return.
 *   5. fd2_equip_unequip_inventory_menu(data_fd2_ui_menu_cursor_idx) runs the
 *      per-member equip UI for the member left in the cursor global.
 *   6. Restore data_fd2_dialog_active_portrait_blit_offset.
 *   7. Reload the chapter speaker portrait sprite from DATO.DAT (path string
 *      0x51A70, the 80x80 portrait archive) into data_fd2_portrait_sprite_buf_ptr,
 *      indexed by
 *      data_fd2_chapter_intro_menu_speaker_portrait_id_table[
 *      data_fd2_chapter_intro_menu_cursor_state].
 *
 * The binary's __CHK(0x14) stack-probe prologue is compiler-injected and not
 * part of the source, so it is omitted (as in the sibling shop functions). The
 * decompiler's in_stack_* are __CHK artifacts and not real locals.
 *
 * EAX-bug notes (each "CALL then use return" point checked against asm):
 *   - fd2_party_roster_single_select_loop returns the full int selection
 *     (asm MOV EBX,EAX then CMP EBX,-1), captured as int (no byte narrowing).
 *     The chosen member is then read from data_fd2_ui_menu_cursor_idx.
 *   - fd2_load_dat_resource returns the freshly loaded sprite buffer pointer
 *     (asm MOV [0x53A85],EAX), stored straight into the portrait buffer global.
 * ---------------------------------------------------------------- */
void fd2_run_equip_member_menu(void)
{
    int    select_result;
    uint32 saved_blit_offset;

    for (;;) {
        data_fd2_ui_menu_list_item_count =
            data_fd2_shared_menu_party_member_count;
        select_result = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        saved_blit_offset = data_fd2_dialog_active_portrait_blit_offset;
        if (select_result == MENU_SELECT_CANCELLED) {
            return;
        }

        fd2_equip_unequip_inventory_menu(data_fd2_ui_menu_cursor_idx);
        data_fd2_dialog_active_portrait_blit_offset = saved_blit_offset;

        data_fd2_portrait_sprite_buf_ptr =
            (uint8 *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_dato_dat,
                (uint32)data_fd2_portrait_sprite_buf_ptr,
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
    }
}

/* ----------------------------------------------------------------
 * fd2_run_give_item_menu @ 0x2F8EA  (2 callers: fd2_run_chapter_intro_menu_main
 *   option "贈" = the default/else dispatch branch i.e. cursor idx 3, and
 *   fd2_run_chapter_intro_menu_typeC option "贈" = cursor idx 1)
 *
 * GIVE / TRADE an item between two party members. Each iteration runs a six-step
 * flow with TWO roster selects (source then target):
 *   1. Open the chapter-speaker portrait + the "give: pick a source" prompt
 *      dialog (text page 0x200), then pick the SOURCE member via
 *      fd2_party_roster_single_select_loop(). Esc (-1) exits the loop.
 *   2. Build the source's inventory id list: for slot 0..7, skip slots whose
 *      flag byte (inventory_slots[slot*2]) has bit 0x80 set (empty); otherwise
 *      append the item id (inventory_slots[slot*2+1]) to a local 8-byte list.
 *   3. If the list is empty, show the "nothing to give" reject dialog (fixed
 *      page 0x1FF) and loop back to the source roster.
 *   4. Otherwise reset cursor/scroll, open the sell-mode item panel (sell_mode=1
 *      is layout-only here) and run the shop input loop (sell_mode=1). Esc (-1)
 *      loops back to the source roster.
 *   5. Show the "give to whom?" prompt dialog (fixed page 0x1FE; an informational
 *      portrait+dialog, NOT a yes/no confirm), then pick the TARGET member.
 *      Esc (-1) loops back to the source roster.
 *   6. If the target already holds 8 items, show the "target inventory full"
 *      reject dialog (data_fd2_dialog_shop_inventory_full_dialog_text_id_table[
 *      data_fd2_chapter_intro_menu_cursor_state]) and loop back. Otherwise read
 *      the chosen item from the source slot, remove it from the source, add it
 *      (unequipped) to the target, and recompute the SOURCE's combat stats (the
 *      target is not recomputed because the item is added unequipped).
 *
 * Slot/list-index identity: the shop cursor indexes the compacted display list,
 * but the transfer passes that cursor straight to fd2_get_inventory_slot_item_id
 * / fd2_remove_inventory_slot_at as a raw slot index. This is correct because
 * inventories are kept gap-free (remove shifts later slots up, add fills the
 * first free slot), so the compacted-list index always equals the raw slot.
 *
 * The two reject dialogs read the member's char_id (runtime struct +0x08), not
 * the portrait_id (+0x07) that the sibling sell menu uses, into
 * data_fd2_dialog_last_action_text_id_param (matching the binary's MOVZX +8).
 *
 * The binary's __CHK(0x3C) stack-probe prologue is compiler-injected and not
 * part of the source, so it is omitted (as in the sibling shop functions). The
 * decompiler's in_stack_* are __CHK artifacts and not real locals; the real
 * frame is the 8-byte inventory list below.
 *
 * EAX-bug notes (each "CALL then use return" point checked against asm):
 *   - both fd2_party_roster_single_select_loop calls return the full int
 *     selection (asm MOV EBX,EAX then CMP EBX,-1), captured as int (no byte
 *     narrowing). The source / target index is then read from
 *     data_fd2_ui_menu_cursor_idx.
 *   - fd2_shop_menu_input_loop returns the full int (-1 cancel / 1 commit); the
 *     chosen slot is read from data_fd2_ui_menu_cursor_idx after it returns.
 *   - fd2_get_inventory_slot_item_id returns a clean zero-extended byte (tail is
 *     MOVZX EAX,[..]; RET); its value is saved into give_item_id BEFORE the
 *     intervening fd2_remove_inventory_slot_at call (asm MOV EBX,EAX) and then
 *     forwarded to fd2_add_item_to_inventory, so no EAX clobber hazard.
 * ---------------------------------------------------------------- */
void fd2_run_give_item_menu(void)
{
    uint8  inv_list[8];
    uint32 source;
    uint32 selected_slot;
    uint32 inv_count;
    int    slot_iter;
    int    src_select;
    int    item_select;
    int    tgt_select;
    uint8  give_item_id;

    for (;;) {
        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_GIVE_WHOSE_ITEM,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(1);
        fd2_close_intro_dialog_with_slide_out();

        data_fd2_ui_menu_list_item_count =
            data_fd2_shared_menu_party_member_count;
        src_select = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        source = data_fd2_ui_menu_cursor_idx;
        if (src_select == MENU_SELECT_CANCELLED) {
            return;
        }

        inv_count = 0;
        for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
            if ((data_fd2_battle_runtime_char_array_ptr[source]
                     .inventory[slot_iter].flags & SLOT_EMPTY) == 0) {
                inv_list[inv_count] =
                    data_fd2_battle_runtime_char_array_ptr[source]
                        .inventory[slot_iter].item_id;
                inv_count++;
            }
        }

        if (inv_count == 0) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[
                    data_fd2_ui_menu_cursor_idx].char_id + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_GIVER_HAS_NOTHING,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        data_fd2_ui_menu_cursor_idx = 0;
        data_fd2_ui_menu_scroll_offset = 0;
        fd2_open_shop_dialog_panel(inv_count, inv_list, 1);
        data_fd2_ui_menu_list_item_count = inv_count;
        item_select = fd2_shop_menu_input_loop(inv_count, inv_list, 1);
        selected_slot = data_fd2_ui_menu_cursor_idx;
        if (item_select == MENU_SELECT_CANCELLED) {
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_close_intro_dialog_with_slide_out();
        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_GIVE_TO_WHOM,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(1);
        fd2_close_intro_dialog_with_slide_out();
        tgt_select = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        if (tgt_select == MENU_SELECT_CANCELLED) {
            continue;
        }

        if (fd2_count_occupied_inventory_slots(data_fd2_ui_menu_cursor_idx) == INVENTORY_SLOT_COUNT) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[
                    data_fd2_ui_menu_cursor_idx].char_id + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                data_fd2_dialog_shop_inventory_full_dialog_text_id_table[
                    data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        give_item_id = fd2_get_inventory_slot_item_id(source, selected_slot);
        fd2_remove_inventory_slot_at(source, selected_slot);
        fd2_add_item_to_inventory(data_fd2_ui_menu_cursor_idx, give_item_id);
        fd2_recalculate_combat_stats(source);
    }
}

/* ----------------------------------------------------------------
 * data_fd2_dialog_last_action_text_id_param @ 0x53AD9  (.object2, uint32)
 *
 * Transient dialog-VM parameter: the FDTXT page/text index used by the
 * dialog interpreter (fd2_display_dialog_scene @ 0x16067) when it hits the
 * -4 RECURSIVE opcode (it loads this and re-enters itself with it as the
 * page_idx). Writers across the shop / give / promote / revive / battle-drop
 * / tile-event paths set it (typically item_id+0xB5, portrait_id+1, or
 * char_id+1) immediately before invoking the dialog scene, so first access
 * on every code path is a write -- the binary image is statically zero, so
 * this is a zero-initialized (BSS) scalar, not a constant table.
 * ---------------------------------------------------------------- */
uint32 data_fd2_dialog_last_action_text_id_param;

/* ----------------------------------------------------------------
 * data_fd2_ui_menu_scroll_offset @ 0x5412F  (.object2, int32)
 *
 * First visible cell of the scrolling menu list on screen, counted in
 * cells (enum menu_list_geometry). The shop item and party roster grids
 * scroll by MENU_GRID_COLUMNS and show MENU_GRID_VISIBLE_CELLS cells
 * from it; the member portrait row shows MENU_PORTRAIT_ROW_VISIBLE_CELLS
 * cells and scrolls by one. Every menu loop that uses it writes 0 to it
 * during setup before the first read; fd2_run_buy_item_menu reloads it
 * from data_fd2_ui_menu_saved_scroll_offset and writes it back, so the
 * list position survives the panel re-opens. Compared with the cursor
 * index by signed compares (JL/JGE). Zero-initialized (.bss).
 * ---------------------------------------------------------------- */
int32 data_fd2_ui_menu_scroll_offset;

/* ----------------------------------------------------------------
 * data_fd2_ui_menu_list_item_count @ 0x5413F  (.object2, int32)
 *
 * Number of entries of the scrolling menu list on screen (all of them,
 * not only the visible cells). Every menu loop sets it during setup
 * before the first read to the length of its own list (party members,
 * shop items, inventory entries, revive candidates, promotion classes).
 * fd2_run_buy_item_menu saves the previous value (MOV EDI,[0x5413F]) and
 * restores it (MOV [0x5413F],EDI) around the recipient-select sub-loop.
 * fd2_render_chapter_intro_dialog_panels compares it with scroll offset
 * + visible cells (signed JGE) to decide whether a next page exists, and
 * clamps the portrait row to at most MENU_PORTRAIT_ROW_VISIBLE_CELLS
 * entries. Zero-initialized (.bss).
 * ---------------------------------------------------------------- */
int32 data_fd2_ui_menu_list_item_count;

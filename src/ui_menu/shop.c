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
 * The BUY option of a town shop. Each round opens the item grid of the shop
 * (shop_item_count items, ids in shop_item_id_array; sell_mode_flag 0) at
 * the saved cursor and scroll position, runs its cursor loop and saves the
 * position again. Esc on the grid returns; picking an item walks the purchase:
 *
 *   1. The picked item's name page (id + GAME_TEXT_ITEM_NAME_BASE) and price
 *      become the text parameters of the shop dialogs.
 *   2. The candidates: every party member for a consumable, only the members
 *      whose job can equip it for gear (type below ITEM_TYPE_CONSUMABLE).
 *      Gear nobody can equip shows the "no one can equip" page and ends the
 *      round.
 *   3. The "buy for <price>?" yes/no prompt; cancel or No ends the round.
 *   4. Gold below the price shows "not enough money" two lines lower in the
 *      same dialog and ends the round (the gold test is signed, 0x2F2D1).
 *   5. The recipient pick: the roster with the stat preview for gear, the
 *      plain roster of the whole party for a consumable; cancel ends the
 *      round.
 *   6. A recipient with all INVENTORY_SLOT_COUNT slots taken gets the
 *      "<name> cannot carry any more" page (name page = form_id + 1) and the
 *      round ends; otherwise the item is added.
 *   7. For gear, the "equip it now?" prompt; Yes equips the new last slot and
 *      recomputes the combat stats.
 *   8. The purchase animation and the gold count-down by the price.
 *
 * Every dialog page is chosen by data_fd2_ui_town_menu_cursor (enum
 * town_menu_option: weapon shop, item shop or mystery shop), and every
 * dialog but "not enough money" first opens that shop's speaker portrait.
 * Four page tables are local arrays whose initial values the original keeps
 * at 0x526FA (buy for), 0x52706 (not enough money), 0x52712 (no one can
 * equip) and 0x5271E (equip now), copied to the frame with MOVSD on entry
 * (0x2F0C5-0x2F0F4); the "cannot carry" table at 0x5265F is a global read
 * in place (0x2F3C1). The picked item id is read again from
 * shop_item_id_array at each use, as in the original (0x2F117, 0x2F20B,
 * 0x2F21B, 0x2F31C, 0x2F3ED).
 *
 * The candidate list (frame -0x68, 32 bytes) is published through
 * data_fd2_ui_menu_candidate_array_ptr and data_fd2_ui_menu_list_item_count
 * for the roster loops. The list count is put back only after the recipient
 * pick (0x2F342): the cancel / No and "not enough money" paths leave it at
 * the candidate count, and the pointer still points into the dead frame
 * after the return.
 * ---------------------------------------------------------------- */
void fd2_run_buy_item_menu(uint32 shop_item_count, uint8 *shop_item_id_array)
{
    uint8   candidates[32];
    int16   buy_for_page[6] = {
        0x0001,                            /* TOWN_MENU_TAVERN (not read) */
        GAME_TEXT_BUY_PRICE_PROMPT,        /* TOWN_MENU_WEAPON_SHOP */
        0x0001,                            /* TOWN_MENU_EXIT (not read) */
        GAME_TEXT_PRICE_CONFIRM,           /* TOWN_MENU_ITEM_SHOP */
        0x0001,                            /* TOWN_MENU_CHURCH (not read) */
        GAME_TEXT_PRICE_CONFIRM            /* TOWN_MENU_MYSTERY_SHOP */
    };
    int16   no_money_page[6] = {
        0x0001,                            /* TOWN_MENU_TAVERN (not read) */
        GAME_TEXT_NOT_ENOUGH_GOLD,         /* TOWN_MENU_WEAPON_SHOP */
        0x0001,                            /* TOWN_MENU_EXIT (not read) */
        GAME_TEXT_NOT_ENOUGH_GOLD_POLITE,  /* TOWN_MENU_ITEM_SHOP */
        0x0001,                            /* TOWN_MENU_CHURCH (not read) */
        GAME_TEXT_NOT_ENOUGH_GOLD_POLITE   /* TOWN_MENU_MYSTERY_SHOP */
    };
    int16   no_equip_page[6] = {
        0x0001,                            /* TOWN_MENU_TAVERN (not read) */
        GAME_TEXT_NO_ONE_CAN_EQUIP,        /* TOWN_MENU_WEAPON_SHOP */
        0x0001,                            /* TOWN_MENU_EXIT (not read) */
        GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP,  /* TOWN_MENU_ITEM_SHOP */
        0x0001,                            /* TOWN_MENU_CHURCH (not read) */
        GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP   /* TOWN_MENU_MYSTERY_SHOP */
    };
    int16   equip_now_page[6] = {
        0x0001,                            /* TOWN_MENU_TAVERN (not read) */
        GAME_TEXT_EQUIP_NOW_PROMPT,        /* TOWN_MENU_WEAPON_SHOP */
        0x0001,                            /* TOWN_MENU_EXIT (not read) */
        GAME_TEXT_EQUIP_NOW_PROMPT,        /* TOWN_MENU_ITEM_SHOP */
        0x0001,                            /* TOWN_MENU_CHURCH (not read) */
        GAME_TEXT_EQUIP_NOW_PROMPT         /* TOWN_MENU_MYSTERY_SHOP */
    };
    const item_effect *item;
    uint32  candidate_count;
    /* One variable for the list count saved over the roster pick and, later,
     * the buyer, as in the original (EDI at 0x2F23E and 0x2F45F); two
     * variables move the saved count to the stack. */
    int32   kept;
    int     menu_result;
    int     roster_result;
    int     answer;
    int     char_idx;

    for (;;) {
        data_fd2_ui_menu_cursor_idx = data_fd2_ui_menu_saved_cursor_idx;
        data_fd2_ui_menu_scroll_offset = data_fd2_ui_menu_saved_scroll_offset;
        fd2_open_shop_dialog_panel(shop_item_count, shop_item_id_array, 0);
        menu_result = fd2_shop_menu_input_loop(shop_item_count,
                                               shop_item_id_array, 0);
        data_fd2_ui_menu_saved_cursor_idx = data_fd2_ui_menu_cursor_idx;
        data_fd2_ui_menu_saved_scroll_offset = data_fd2_ui_menu_scroll_offset;
        fd2_close_intro_dialog_with_slide_out();
        if (menu_result == MENU_SELECT_CANCELLED) {
            return;
        }

        data_fd2_dialog_last_action_text_id_param =
            shop_item_id_array[data_fd2_ui_menu_saved_cursor_idx]
            + GAME_TEXT_ITEM_NAME_BASE;
        item = fd2_get_item_effect_entry(
            shop_item_id_array[data_fd2_ui_menu_saved_cursor_idx]);
        data_fd2_dialog_last_action_value_param = item->price;

        /* Everyone can carry a consumable; gear goes only to the members
         * whose job can equip it. The test reads the type twice like the
         * original (0x2F10A, 0x2F12D); a plain "gear && cannot equip" test
         * reads it once. */
        candidate_count = 0;
        for (char_idx = 0; char_idx < data_fd2_shared_menu_party_member_count;
             char_idx++) {
            if (!((item->type < (int)ITEM_TYPE_CONSUMABLE
                   && fd2_check_job_can_equip_item(char_idx,
                          shop_item_id_array[data_fd2_ui_menu_saved_cursor_idx])
                      == 1)
                  || item->type >= (int)ITEM_TYPE_CONSUMABLE)) {
                continue;
            }
            candidates[candidate_count] = (uint8)char_idx;
            candidate_count++;
        }

        if (item->type < (int)ITEM_TYPE_CONSUMABLE && candidate_count == 0) {
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                no_equip_page[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        kept = data_fd2_ui_menu_list_item_count;
        data_fd2_ui_menu_list_item_count = candidate_count;
        data_fd2_ui_menu_candidate_array_ptr = candidates;

        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            buy_for_page[data_fd2_ui_town_menu_cursor],
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        answer = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();
        if (answer == DIALOG_PROMPT_CANCELLED
                || data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_NO) {
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        if (data_fd2_shared_party_total_gold
                < data_fd2_dialog_last_action_value_param) {
            /* Two lines below "buy for whom?", in the same dialog. */
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                no_money_page[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_close_intro_dialog_with_slide_out();
        if (item->type < (int)ITEM_TYPE_CONSUMABLE) {
            roster_result = fd2_party_roster_class_select_loop(candidate_count,
                (uint32)candidates,
                shop_item_id_array[data_fd2_ui_menu_saved_cursor_idx]);
            /* Restored in both branches; the compiler merges the two stores
             * into the one at 0x2F342, and the extra use keeps kept in EDI. */
            data_fd2_ui_menu_list_item_count = kept;
        } else {
            data_fd2_ui_menu_list_item_count =
                data_fd2_shared_menu_party_member_count;
            roster_result = fd2_party_roster_single_select_loop();
            data_fd2_ui_menu_list_item_count = kept;
        }
        fd2_close_intro_dialog_with_slide_out();
        if (roster_result != MENU_SELECT_CONFIRMED) {
            continue;
        }

        if (fd2_count_occupied_inventory_slots(
                candidates[data_fd2_ui_menu_cursor_idx])
                == INVENTORY_SLOT_COUNT) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[
                    candidates[data_fd2_ui_menu_cursor_idx]].form_id + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                data_fd2_dialog_shop_inventory_full_dialog_text_id_table[
                    data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(1);
            fd2_close_intro_dialog_with_slide_out();
            continue;
        }

        fd2_add_item_to_inventory(candidates[data_fd2_ui_menu_cursor_idx],
            shop_item_id_array[data_fd2_ui_menu_saved_cursor_idx]);
        if (item->type < (int)ITEM_TYPE_CONSUMABLE) {
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                equip_now_page[data_fd2_ui_town_menu_cursor],
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_paint_portrait_to_dialog_area(0);
            kept = candidates[data_fd2_ui_menu_cursor_idx];
            answer = fd2_dialog_yes_no_prompt_loop();
            fd2_animate_dialog_page_advance_collapse();
            if (answer != DIALOG_PROMPT_CANCELLED
                    && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
                /* The item just added is in the last occupied slot. The
                 * original subtracts ESI, the roster result known to be 1
                 * here (0x2F48C). */
                fd2_equip_item_in_slot(kept,
                    fd2_count_occupied_inventory_slots(kept) - 1);
                fd2_recalculate_combat_stats(kept);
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
 * The SELL option of a town shop. Unlike fd2_run_buy_item_menu it picks the
 * seller first, lists that character's items, and sells the chosen one for
 * 3/4 of its price. Esc on the seller roster leaves the menu.
 *
 * Per iteration:
 *   1. Show the whole party (data_fd2_ui_menu_list_item_count = party size) and
 *      let fd2_party_roster_single_select_loop pick the seller; the seller is
 *      the roster cursor data_fd2_ui_menu_cursor_idx.
 *   2. Collect the item ids of the seller's non-empty inventory slots (slot flag
 *      without SLOT_EMPTY) into a local list, in slot order.
 *   3. Empty list: the shopkeeper says the seller has nothing to sell (the
 *      seller's name is the dialog parameter, form_id + 1), then back to 1.
 *   4. Open the item list in sell mode (sell_mode_flag 1: prices shown at 3/4)
 *      with the cursor and scroll reset; Esc goes back to 1.
 *   5. The chosen list index is used directly as the inventory slot index
 *      (for reading the item id and for the removal); the two agree while the
 *      occupied slots are packed at the front, which
 *      fd2_remove_inventory_slot_at keeps by closing the gap. Its item
 *      name (GAME_TEXT_ITEM_NAME_BASE + item id) and sale price price * 3 / 4
 *      become the dialog parameters of the "sell for <price>?" prompt.
 *   6. Cancel or DIALOG_CHOICE_NO goes back to 1. Otherwise play the
 *      transaction feedback, add the price to the party gold, remove the item
 *      from the slot and recompute the seller's combat stats.
 *
 * The two dialog page tables are indexed by the town menu option
 * data_fd2_ui_town_menu_cursor (the current shop). Both are copied whole to
 * the stack at entry (three MOVSD each, 0x2F659 and 0x2F665) and only the
 * copies are read; the struct assignment gives that copy, memcpy would call
 * the library function.
 * ---------------------------------------------------------------- */
void fd2_run_sell_item_menu(void)
{
    /* One page per enum town_menu_option, like the two tables copied in. */
    struct shop_text_pages { int16 page[6]; };
    struct shop_text_pages sell_for_pages;
    struct shop_text_pages nothing_to_sell_pages;
    uint8   char_inventory[INVENTORY_SLOT_COUNT];
    const item_effect *item_entry;
    const runtime_char *seller_char;
    const inventory_slot *slot;
    uint32  seller;
    uint32  slot_idx;
    int     item_id;
    int     select_result;
    uint32  inv_count;
    int     slot_iter;
    int     menu_result;
    int     confirm_choice;

    sell_for_pages = *(const struct shop_text_pages *)
        data_fd2_dialog_shop_sell_for_dialog_text_id_table;
    nothing_to_sell_pages = *(const struct shop_text_pages *)
        data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table;

    for (;;) {
        data_fd2_ui_menu_list_item_count =
            data_fd2_shared_menu_party_member_count;
        select_result = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        if (select_result == MENU_SELECT_CANCELLED) {
            return;
        }
        seller = data_fd2_ui_menu_cursor_idx;
        seller_char = &data_fd2_battle_runtime_char_array_ptr[seller];

        inv_count = 0;
        for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
            /* The record pointer is computed once before the loop (0x2F741)
             * and the slot address as slot * 2, + record, + 0xA
             * (0x2F673-0x2F678); indexing data_fd2_battle_runtime_char_
             * array_ptr[seller].inventory[slot_iter] in the loop instead
             * reloads the array pointer and multiplies on every slot. */
            slot = (const inventory_slot *)(slot_iter * (int)sizeof(inventory_slot)
                + (const uint8 *)seller_char + offsetof(runtime_char, inventory));
            if (slot->flags & (int)SLOT_EMPTY) {
                continue;
            }
            char_inventory[inv_count] = slot->item_id;
            inv_count++;
        }

        if (inv_count == 0) {
            data_fd2_dialog_last_action_text_id_param =
                data_fd2_battle_runtime_char_array_ptr[seller].form_id + 1;
            fd2_dialog_open_speaker_portrait(
                data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                    data_fd2_ui_town_menu_cursor]);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                nothing_to_sell_pages.page[data_fd2_ui_town_menu_cursor],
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
            item_entry->price * 3 / 4;

        fd2_dialog_open_speaker_portrait(
            data_fd2_chapter_intro_menu_speaker_portrait_id_table[
                data_fd2_ui_town_menu_cursor]);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            sell_for_pages.page[data_fd2_ui_town_menu_cursor],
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
 * fd2_run_equip_member_menu @ 0x2F883  (1 caller)
 *
 * The SHOP_OPTION_EQUIP service of the town menu: sole caller
 * fd2_run_chapter_intro_menu_main. Repeats until the player presses Esc
 * on the roster:
 *
 *   1. Publishes the party size as data_fd2_ui_menu_list_item_count and
 *      lets the player pick a member with
 *      fd2_party_roster_single_select_loop; the chosen roster position is
 *      left in data_fd2_ui_menu_cursor_idx.
 *   2. fd2_close_intro_dialog_with_slide_out slides the roster panel out
 *      whatever the result; MENU_SELECT_CANCELLED then leaves.
 *   3. fd2_equip_unequip_inventory_menu runs the equip screen of that
 *      member. It draws the status screen, whose
 *      fd2_render_status_screen_static_layout overwrites
 *      data_fd2_dialog_active_portrait_blit_offset (0x17EFA), so the value
 *      is saved before the call and restored after it.
 *   4. Reloads the town speaker's portrait from DATO.DAT into
 *      data_fd2_portrait_sprite_buf_ptr (fd2_load_dat_resource frees the
 *      old buffer): entry data_fd2_ui_town_menu_cursor of
 *      data_fd2_chapter_intro_menu_speaker_portrait_id_table.
 *
 * The original has no epilogue of its own: on Esc it JZs (0x2F8A7) into
 * the shared tail of fd2_run_sell_item_menu at 0x2F881 (POP EBX / RET).
 * ---------------------------------------------------------------- */
void fd2_run_equip_member_menu(void)
{
    int /* enum menu_select_result */ select_result;
    uint32 saved_blit_offset;

    for (;;) {
        data_fd2_ui_menu_list_item_count =
            data_fd2_shared_menu_party_member_count;
        select_result = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        if (select_result == MENU_SELECT_CANCELLED) {
            return;
        }

        saved_blit_offset = data_fd2_dialog_active_portrait_blit_offset;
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

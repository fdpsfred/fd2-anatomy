/*
 * dlgtab.c -- read-only data tables of the dialogs (.object2)
 *
 * Sprite groups of the Yes / No prompt and text pages of the shop menus.
 */

#include "fd2.h"

/* data_fd2_dialog_advance_collapse_template @ 0x51EE5
 *
 * Sprite groups of the two option boxes of the Yes / No prompt, indexed by
 * dialog choice (DIALOG_CHOICE_YES, DIALOG_CHOICE_NO). Group g is entries g * 3
 * and up of the offset table at the start of data_fd2_menu_dialog_box_sprite_sheet_ptr,
 * one entry per picture of the box.
 *
 * Initial value of box_sprite in fd2_animate_dialog_page_advance_collapse, which moves
 * the boxes together and always draws picture 0 (0x198A5). */
const int32 data_fd2_dialog_advance_collapse_template[2] = { 0x10, 0x11 };

/* data_fd2_dialog_prompt_expand_template @ 0x51EED
 *
 * The same two sprite groups as data_fd2_dialog_advance_collapse_template, as the
 * initial value of box_sprite in fd2_dialog_yes_no_prompt_loop. That function moves the
 * boxes apart with picture 0 and then, while it waits for a key, alternates the box of
 * the current choice between pictures 0 and 1 (0x19D0A-0x19D2C). */
const int32 data_fd2_dialog_prompt_expand_template[2] = { 0x10, 0x11 };

/* data_fd2_dialog_shop_inventory_full_dialog_text_id_table @ 0x5265F
 *
 * FDTXT.DAT page that says the chosen party member cannot carry any more, indexed by
 * enum town_menu_option (data_fd2_ui_town_menu_cursor). Read when the receiver has no
 * free inventory slot: by fd2_run_buy_item_menu in the three shops and by
 * fd2_run_give_item_menu in the shops and the church.
 *
 * The tavern and the exit open neither menu (0x2D28C-0x2D2EB), so their entries, page 1,
 * are never read.
 *
 * The read at 0x30EE1 with base 0x52669 is not of this table: it is
 * data_fd2_ui_per_job_revive_or_promote_cost_table[job_id - 1] with the -1 folded into
 * the address. */
const int16 data_fd2_dialog_shop_inventory_full_dialog_text_id_table[6] = {
    0x0001,                       /* TOWN_MENU_TAVERN (not read) */
    GAME_TEXT_CANNOT_CARRY_MORE,  /* TOWN_MENU_WEAPON_SHOP */
    0x0001,                       /* TOWN_MENU_EXIT (not read) */
    GAME_TEXT_CANNOT_CARRY_MORE,  /* TOWN_MENU_ITEM_SHOP */
    GAME_TEXT_CANNOT_CARRY_MORE,  /* TOWN_MENU_CHURCH */
    GAME_TEXT_CANNOT_CARRY_MORE   /* TOWN_MENU_MYSTERY_SHOP */
};

/* 0x526FA-0x52729 (48 bytes) is the initial value of fd2_run_buy_item_menu's
 * local arrays buy_for_page, no_money_page, no_equip_page and equip_now_page. */

/* data_fd2_dialog_shop_sell_for_dialog_text_id_table @ 0x5272A
 *
 * FDTXT.DAT page of the question whether to sell the chosen item for the shown price,
 * indexed by enum town_menu_option (data_fd2_ui_town_menu_cursor). Initial value of
 * sell_for_pages in fd2_run_sell_item_menu, which reads the copy (0x2F80C). Only the
 * three shops open that menu; the item shop has its own wording. */
const int16 data_fd2_dialog_shop_sell_for_dialog_text_id_table[6] = {
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_TAVERN (not read) */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_WEAPON_SHOP */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_EXIT (not read) */
    GAME_TEXT_SELL_VALUE_PROMPT,  /* TOWN_MENU_ITEM_SHOP */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_CHURCH (not read) */
    GAME_TEXT_SELL_PRICE_PROMPT   /* TOWN_MENU_MYSTERY_SHOP */
};

/* data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table @ 0x52736
 *
 * FDTXT.DAT page that says the chosen party member has nothing to sell, indexed like
 * data_fd2_dialog_shop_sell_for_dialog_text_id_table; the page is the same for every
 * option. Initial value of nothing_to_sell_pages in fd2_run_sell_item_menu, which reads
 * the copy when the member's inventory is empty (0x2F6DE). */
const int16 data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table[6] = {
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL,
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL,
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL
};

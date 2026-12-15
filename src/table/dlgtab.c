/*
 * dlgtab.c -- text-dialog read-only data tables (.object2)
 *
 * Constant templates consumed by the dialog page-advance / Yes-No prompt
 * animation primitives. Read-only; no writers.
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * data_fd2_dialog_advance_collapse_template @ 0x51EE5  (8 bytes, int32[2])
 * data_fd2_dialog_prompt_expand_template    @ 0x51EED  (8 bytes, int32[2])
 *
 * Sprite group numbers {0x10, 0x11} of the two option boxes of the dialog
 * confirmation prompt. A group is three consecutive entries of the offset
 * table at the start of data_fd2_menu_dialog_box_sprite_sheet_ptr: a reader
 * fetches entry group * 3 plus a frame number.
 *
 * Each table is the initial value of a local array of its one reader, which
 * copies it with two MOVSD:
 *   data_fd2_dialog_advance_collapse_template
 *       fd2_animate_dialog_page_advance_collapse (MOV ESI,0x51EE5 @ 0x197F8).
 *       The two box offsets start at -16 / +16 and step by 4 per frame to 0.
 *   data_fd2_dialog_prompt_expand_template
 *       fd2_dialog_yes_no_prompt_loop (MOV ESI,0x51EED @ 0x19966).
 *       The two box offsets start at 0 and step by 4 per frame to -16 / +16.
 * The offsets are locals set in code, not part of these tables.
 * Read-only; no writers.
 */
const int32 data_fd2_dialog_advance_collapse_template[2] = { 0x10, 0x11 };
const int32 data_fd2_dialog_prompt_expand_template[2] = { 0x10, 0x11 };

/* ----------------------------------------------------------------
 * data_fd2_dialog_shop_inventory_full_dialog_text_id_table @ 0x5265F (12 bytes, int16[6])
 *
 * Per-shop-tier FDTXT dialog page text-id for the "inventory is full" reject
 * message in the chapter-intro shop menu. Indexed by the shop-tier radio
 * state data_fd2_ui_town_menu_cursor (0..5).
 *
 * Readers (both index [cursor_state] and pass the int16 as the FDTXT page id
 * to fd2_display_dialog_scene):
 *   fd2_run_buy_item_menu  @ 0x2F3C1  (inventory-full on buy)
 *   fd2_run_give_item_menu @ 0x2FB4E  (inventory-full on give)
 * The sibling page tables -- the initial values of fd2_run_buy_item_menu's
 * local arrays at 0x526FA.. and the two sell tables at 0x5272A / 0x52736 read
 * by fd2_run_sell_item_menu -- are read with the same MOVSX word
 * [base + cursor_state*2], confirming the int16 stride.
 * Read-only constant table; no writers.
 *
 * NOTE: this table has exactly 6 elements and no reader indexes past them.
 * The adjacent symbol data_fd2_ui_per_job_revive_or_promote_cost_table
 * @ 0x5266B is a SEPARATE symbol with its own xrefs, NOT an overflow alias
 * of this one. fd2_run_revive_menu_main reads that cost table through the
 * compiler-folded base [job_id*2 + 0x52669] (== cost_table - 2), which
 * Ghidra renders as an index into the tail of THIS table; transcribing it
 * that way is wrong, because the two symbols are only adjacent in the
 * original image and the linker is free to separate them on a rebuild.
 */
/* Indexed by enum town_menu_option. 0x0001 fills the options whose menus
 * never reach the reader (only the shops and the church open the give menu);
 * page 1 is a character name page, not shop dialog. */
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

/* ----------------------------------------------------------------
 * data_fd2_dialog_shop_sell_for_dialog_text_id_table @ 0x5272A (12 bytes, int16[6])
 *
 * Per-shop-tier FDTXT dialog page text-id for the "sell this for <price>?"
 * yes/no confirmation prompt in the chapter-intro shop SELL flow. Indexed by
 * the shop-tier radio state data_fd2_ui_town_menu_cursor (0..5).
 *
 * Sole reader fd2_run_sell_item_menu @ 0x2F654 block-copies the 12 bytes into a
 * stack-local buffer (3x MOVSD from 0x5272A), then on the sale-confirm branch
 * reads it back as a signed 16-bit word: MOVSX EAX, word ptr [ESP +
 * cursor_state*2 + 0x1c] @ 0x2F80C, and passes the value as the FDTXT page id to
 * fd2_display_dialog_scene. The *2 stride + MOVSX word confirms int16 (signed)
 * elements; index range 0..5 gives the 6-element dimension. (Sell-only: the
 * confirm prompt is reached only from the sell flow, so this table has a single
 * reader.)
 * Read-only constant table; no writers.
 */
/* Indexed by enum town_menu_option; only the three shops reach the reader. */
const int16 data_fd2_dialog_shop_sell_for_dialog_text_id_table[6] = {
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_TAVERN (not read) */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_WEAPON_SHOP */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_EXIT (not read) */
    GAME_TEXT_SELL_VALUE_PROMPT,  /* TOWN_MENU_ITEM_SHOP */
    GAME_TEXT_SELL_PRICE_PROMPT,  /* TOWN_MENU_CHURCH (not read) */
    GAME_TEXT_SELL_PRICE_PROMPT   /* TOWN_MENU_MYSTERY_SHOP */
};

/* ----------------------------------------------------------------
 * data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table @ 0x52736 (12 bytes, int16[6])
 *
 * Per-shop-tier FDTXT dialog page text-id for the "you have nothing to sell"
 * reject prompt shown when the selected character's inventory is empty in the
 * chapter-intro shop SELL flow. Indexed by the shop-tier radio state
 * data_fd2_ui_town_menu_cursor (0..5).
 *
 * Sole reader fd2_run_sell_item_menu @ 0x2F660 block-copies the 12 bytes into a
 * stack-local buffer (3x MOVSD from 0x52736), then -- only on the empty-inventory
 * branch -- reads it back as a signed 16-bit word: MOVSX EAX, word ptr [ESP +
 * cursor_state*2 + 0x28] @ 0x2F6DE, and passes the value as the FDTXT page id to
 * fd2_display_dialog_scene. The *2 stride + MOVSX word confirms int16 (signed)
 * elements; index range 0..5 gives the 6-element dimension. (Sell-only: the
 * nothing-to-sell prompt is reached only from the sell flow, so this table has a
 * single reader.)
 * All six entries are GAME_TEXT_NOTHING_TO_SELL (page 0x1FD).
 * Read-only constant table; no writers.
 */
const int16 data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table[6] = {
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL,
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL,
    GAME_TEXT_NOTHING_TO_SELL, GAME_TEXT_NOTHING_TO_SELL
};

/*
 * rndmenu.c — chapter-intro / transition menu overlay rendering
 */

#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_render_chapter_intro_dialog_panels @ 0x2D9FE
 *
 * Draws the animated part of a town menu on the screen, one call per
 * animation step. Sole caller: fd2_wait_input_with_chapter_dialog_blink
 * @ 0x2D85F, which draws it once before it polls for a key (0x2D8BB) and
 * again after every advance of the panel frame
 * data_fd2_chapter_intro_dialog_anim_frame_idx (0..3, 0x2D942).
 *
 * corner_offs_ptr points to four int32 byte offsets, one per option of the
 * four-way menu, counted from column 240, row 169 of the screen; only
 * MENU_PANEL_CORNER_CURSOR reads it.
 *
 * Every call first advances the portrait animation step
 * data_fd2_chapter_intro_dialog_subframe_anim_counter when the panel frame
 * is odd; it cycles through 0..3 and the steps show portrait frames
 * 0,1,2,1. The rest depends on mode (enum menu_panel_mode); any other
 * value draws nothing.
 *
 *   MENU_PANEL_CORNER_CURSOR - the option under data_fd2_ui_menu_cursor_idx:
 *     sprite MENU_SCREEN_SPRITE_CORNER_FIRST + 2 * cursor, or the lit one
 *     after it while the panel frame is 2 or 3.
 *   MENU_PANEL_SCROLL_ARROWS - the arrows of a list that shows
 *     MENU_GRID_VISIBLE_CELLS cells at once. The upper one at (298,120) is
 *     active when the list is scrolled down, the lower one at (298,181)
 *     when entries remain below the visible cells. An active arrow
 *     alternates between the two sprites from MENU_SCREEN_SPRITE_SCROLL_UP
 *     or MENU_SCREEN_SPRITE_SCROLL_DOWN, an inactive one is
 *     MENU_SCREEN_SPRITE_SCROLL_NONE.
 *   MENU_PANEL_ROSTER_GRID - fd2_render_party_roster_grid with the cursor's
 *     member highlighted, then the same arrows.
 *   MENU_PANEL_PORTRAIT_ROW - the arrows of a list that shows
 *     MENU_PORTRAIT_ROW_VISIBLE_CELLS entries at once, then the portraits
 *     of the visible entries, one below the other from (14,117) every
 *     MENU_LIST_ROW_HEIGHT rows. Each byte of
 *     data_fd2_ui_menu_candidate_array_ptr is a member's runtime_char
 *     index, which is also its portrait cache slot.
 *
 * The sprites come from the menu-screen atlas
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr through its offset table at
 * +6 (4 bytes per sprite, counted from the start of the atlas).
 * ---------------------------------------------------------------- */
void fd2_render_chapter_intro_dialog_panels(uint32 corner_offs_ptr, uint32 /* enum menu_panel_mode */ mode)
{
    int    frame;       /* portrait frame; with MENU_PANEL_CORNER_CURSOR the option's first sprite */
    int    sprite_idx;
    uint32 sprite;
    int    portrait_count;
    int    i;
    uint32 cache_slot;
    uint32 portrait;

    if (data_fd2_chapter_intro_dialog_anim_frame_idx & 1) {
        data_fd2_chapter_intro_dialog_subframe_anim_counter++;
    }
    if (data_fd2_chapter_intro_dialog_subframe_anim_counter == 4) {
        data_fd2_chapter_intro_dialog_subframe_anim_counter = 0;
    }

    /* No mode uses this value: the portrait row computes it again. The
     * original still loads the counter and compares it with 3 here, with
     * nothing depending on the result (0x2DA32-0x2DA38). */
    frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
    if (frame == 3) {
        frame = 1;
    }
    /* Computed before the mode is tested (0x2DA3B-0x2DA47). */
    sprite_idx = data_fd2_chapter_intro_dialog_anim_frame_idx / 2;

    /* Every sprite address below is the atlas pointer with the sprite's
     * offset-table entry added in a second statement. Written as one sum,
     * the arrows give the portrait row's loop at the end other registers
     * than the original's (0x2DC01, 0x2DC2C). */
    if (mode == MENU_PANEL_CORNER_CURSOR) {
        /* Kept in the variable of the portrait frame, as the original's
         * EDI is (0x2DA4D-0x2DA58); a variable of its own goes to
         * another register. */
        frame = data_fd2_ui_menu_cursor_idx * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST;
        sprite_idx += frame;
        sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
        sprite += *(int32 *)(sprite + 6 + sprite_idx * 4);
        fd2_blit_sprite_with_stride_setup(
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169)
                + ((const int32 *)corner_offs_ptr)[data_fd2_ui_menu_cursor_idx],
            sprite, SCREEN_PITCH);
    } else if (mode == MENU_PANEL_SCROLL_ARROWS || mode == MENU_PANEL_ROSTER_GRID) {
        if (mode == MENU_PANEL_ROSTER_GRID) {
            fd2_render_party_roster_grid(data_fd2_ui_menu_cursor_idx, SCREEN_BASE);
        }

        if (data_fd2_ui_menu_scroll_offset != 0) {
            sprite_idx = data_fd2_chapter_intro_dialog_anim_frame_idx / 2 + MENU_SCREEN_SPRITE_SCROLL_UP;
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + sprite_idx * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120), sprite, SCREEN_PITCH);
        } else {
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + MENU_SCREEN_SPRITE_SCROLL_NONE * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120), sprite, SCREEN_PITCH);
        }
        if (data_fd2_ui_menu_scroll_offset + MENU_GRID_VISIBLE_CELLS
                < data_fd2_ui_menu_list_item_count) {
            sprite_idx = data_fd2_chapter_intro_dialog_anim_frame_idx / 2 + MENU_SCREEN_SPRITE_SCROLL_DOWN;
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + sprite_idx * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181), sprite, SCREEN_PITCH);
        } else {
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + MENU_SCREEN_SPRITE_SCROLL_NONE * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181), sprite, SCREEN_PITCH);
        }
    } else if (mode == MENU_PANEL_PORTRAIT_ROW) {
        if (data_fd2_ui_menu_scroll_offset != 0) {
            sprite_idx = data_fd2_chapter_intro_dialog_anim_frame_idx / 2 + MENU_SCREEN_SPRITE_SCROLL_UP;
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + sprite_idx * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120), sprite, SCREEN_PITCH);
        } else {
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + MENU_SCREEN_SPRITE_SCROLL_NONE * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120), sprite, SCREEN_PITCH);
        }
        if (data_fd2_ui_menu_scroll_offset + MENU_PORTRAIT_ROW_VISIBLE_CELLS
                < data_fd2_ui_menu_list_item_count) {
            sprite_idx = data_fd2_chapter_intro_dialog_anim_frame_idx / 2 + MENU_SCREEN_SPRITE_SCROLL_DOWN;
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + sprite_idx * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181), sprite, SCREEN_PITCH);
        } else {
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
            sprite += *(int32 *)(sprite + 6 + MENU_SCREEN_SPRITE_SCROLL_NONE * 4);
            fd2_dialog_sprite_blit_normal(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181), sprite, SCREEN_PITCH);
        }

        portrait_count = data_fd2_ui_menu_list_item_count;
        if (portrait_count > MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
            portrait_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;
        }
        frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
        if (frame == 3) {
            frame = 1;
        }
        for (i = 0; i < portrait_count; i++) {
            cache_slot = data_fd2_ui_menu_candidate_array_ptr[data_fd2_ui_menu_scroll_offset + i];
            /* The table entry is read through a byte address: indexing the
             * slot's part of the table as an int32 array swaps the
             * registers of the original (0x2DC01-0x2DC25). */
            portrait = *(const int32 *)(data_fd2_portrait_sprite_cache
                           + cache_slot * (PORTRAIT_CACHE_SLOT_FRAME_COUNT * sizeof(int32))
                           + frame * 4)
                     + (uint32)data_fd2_portrait_sprite_cache;
            fd2_tile_blit_24x24_with_dialog_bg_fill(
                portrait,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0)
                    + (i * MENU_LIST_ROW_HEIGHT + 0x75) * SCREEN_PITCH,
                SCREEN_PITCH);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_render_chapter_intro_overlay @ 0x2CF71  (1 caller)
 *
 * Redraws one frame of the town screen shown between chapters and
 * pushes it to the VGA screen. Sole caller: fd2_chapter_transition_menu
 * @ 0x2CAD7, which draws a frame before the fade-in, on every pass of its
 * key loop and on every animation step.
 *
 *   1. Restore the whole work area from the town picture the caller
 *      composed in data_fd2_battle_scene_tile_gfx_ptr.
 *   2. Draw the menu panel sprite (FDOTHER.DAT entry 10) at screen
 *      (248,166).
 *   3. Draw the sign of the selected facility, FDTXT page
 *      GAME_TEXT_TOWN_SIGN_BASE + data_fd2_ui_town_menu_cursor, at
 *      screen (256,172).
 *   4. Draw the portrait in cache slot 0 (party roster member 0, loaded
 *      first by the caller) at the spot of the selected facility. The
 *      animation step 0,1,2,3 shows frames 0,1,2,1. The spot inside the
 *      battle view is entry town_variant * 6 + cursor of the two pose
 *      tables: x_column is the byte column, y_row the row.
 *   5. Push the battle view of the work area to the screen at (4,4).
 * ---------------------------------------------------------------- */
void fd2_render_chapter_intro_overlay(void)
{
    const chapter_intro_metadata_entry *chapter_meta;
    uint8  town_variant;
    uint32 frame;
    uint32 pose_idx;

    chapter_meta = fd2_get_chapter_intro_metadata_entry(
        data_fd2_chapter_current_chapter_id);
    town_variant = chapter_meta->category;

    memmove((void *)data_fd2_graphics_work_area_ptr,
            (void *)data_fd2_battle_scene_tile_gfx_ptr, WORK_AREA_SIZE);

    fd2_dialog_sprite_blit_normal(
        (uint32)data_fd2_graphics_work_area_ptr
            + PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 248, 166),
        (uint32)data_fd2_chapter_intro_menu_overlay_buf_ptr,
        WORK_AREA_PITCH);

    fd2_display_dialog_scene(
        (uint32)data_fd2_all_game_text_ptr,
        data_fd2_ui_town_menu_cursor + GAME_TEXT_TOWN_SIGN_BASE,
        (uint32)data_fd2_graphics_work_area_ptr
            + PIXEL_ADDR(WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH, 256, 172),
        WORK_AREA_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
        DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 0);

    frame = data_fd2_chapter_intro_dialog_anim_frame_idx;
    if (data_fd2_chapter_intro_dialog_anim_frame_idx == 3) {
        frame = 1;
    }

    /* Each town variant has one pose per town_menu_option. */
    pose_idx = (uint32)town_variant * 6 + data_fd2_ui_town_menu_cursor;

    fd2_tile_blit_24x24_passthrough(
        *(int32 *)((uint32)data_fd2_portrait_sprite_cache + frame * 4)
            + (uint32)data_fd2_portrait_sprite_cache,
        (uint32)data_fd2_graphics_work_area_ptr
            + (uint32)data_fd2_chapter_intro_portrait_pose_y_row_table[pose_idx] * WORK_AREA_PITCH
            + data_fd2_chapter_intro_portrait_pose_x_column_table[pose_idx]
            + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH);

    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
}

/* ----------------------------------------------------------------
 * fd2_render_shop_item_grid @ 0x2DC55  (2 callers)
 *
 * Draws one page of a shop item list: up to MENU_GRID_VISIBLE_CELLS
 * cells, MENU_GRID_COLUMNS per row. Each cell shows the category box,
 * the item name, its main value with the value icon and the price with
 * the coin icon. Callers: fd2_shop_menu_input_loop and
 * fd2_open_shop_dialog_panel.
 *
 * item_count     number of items in item_id_array (signed compares).
 * item_id_array  item ids of the whole list; the page starts at
 *                data_fd2_ui_menu_scroll_offset.
 * highlight_slot list index whose name is drawn in the selected colour.
 * surface_offset base of the 320-byte-pitch destination (0xA0000 or a
 *                composition buffer).
 * sell_mode_flag only its low byte is read: when non-zero the shown
 *                price is the selling price, price * 3 / 4.
 *
 * A full page holds 6 cells; when the page would run past the end of a
 * list longer than 6, only 5 are drawn.
 *
 * Cell geometry (cell index n): column x = n % 2 * 0x94 + 10, top row
 * y = n / 2 * MENU_LIST_ROW_HEIGHT + 0x77.
 *
 * Main value by item type: below ITEM_TYPE_ARMOR_FIRST (weapons) the AP
 * bonus, below ITEM_TYPE_CONSUMABLE (armor) the DP bonus; a consumable
 * with USE_EFFECT_HEAL_HP or USE_EFFECT_RESTORE_MP shows use_param with
 * the HP or MP icon; anything else gets the UI_SPRITE_VALUE_UNKNOWN
 * mark and no number.
 * ---------------------------------------------------------------- */
void fd2_render_shop_item_grid(uint32 item_count, uint8 *item_id_array,
                               uint32 highlight_slot, int32 surface_offset,
                               int32 sell_mode_flag)
{
    int32 draw_count;
    int32 cell;
    int32 item_id;
    const item_effect *item_entry;
    int32 col_x;
    int32 row_y;
    int32 type;
    uint32 category_box;
    int32 fill_color;
    int32 value_x;
    int32 value_icon_x;
    int32 value_icon_dst;
    int32 value_dst;
    int32 price;

    draw_count = item_count;
    if ((int32)item_count > (int)MENU_GRID_VISIBLE_CELLS) {
        draw_count = MENU_GRID_VISIBLE_CELLS;
        if (data_fd2_ui_menu_scroll_offset + (int)MENU_GRID_VISIBLE_CELLS > (int32)item_count) {
            draw_count = MENU_GRID_VISIBLE_CELLS - 1;
        }
    }

    for (cell = 0; cell < draw_count; cell++) {
        item_id = item_id_array[data_fd2_ui_menu_scroll_offset + cell];
        item_entry = fd2_get_item_effect_entry(item_id);
        col_x = cell % (int)MENU_GRID_COLUMNS * 0x94 + 10;
        row_y = cell / (int)MENU_GRID_COLUMNS * (int)MENU_LIST_ROW_HEIGHT + 0x77;

        if (item_entry->type < (int)ITEM_TYPE_ARMOR_FIRST) {
            category_box = UI_SPRITE_ITEM_BOX_WEAPON;
        } else if (item_entry->type < (int)ITEM_TYPE_CONSUMABLE) {
            category_box = UI_SPRITE_ITEM_BOX_ARMOR;
        } else {
            category_box = UI_SPRITE_ITEM_BOX_OTHER;
        }
        fd2_blit_sheet_sprite_at_offset(surface_offset + col_x + row_y * SCREEN_PITCH,
                                        SCREEN_PITCH, data_fd2_ui_anim_sprite_sheet_ptr,
                                        category_box);

        fill_color = DIALOG_TEXT_FILL_COLOR;
        if (data_fd2_ui_menu_scroll_offset + cell == highlight_slot) {
            fill_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                                 item_id + GAME_TEXT_ITEM_NAME_BASE,
                                 surface_offset + col_x + 0x1C + (row_y + 3) * SCREEN_PITCH,
                                 SCREEN_PITCH, fill_color, DIALOG_TEXT_SHADOW_COLOR,
                                 DIALOG_TEXT_BG_NONE, 0, 0);

        /* The two x positions get their own temporaries as in the
         * original (0x2DD35-0x2DD45, frame 0x1C). */
        type = item_entry->type;
        value_x = surface_offset + col_x + 0x76;
        value_icon_x = surface_offset + col_x + 0x5F;
        value_dst = value_x + (row_y + 2) * SCREEN_PITCH;
        value_icon_dst = value_icon_x + (row_y + 2) * SCREEN_PITCH;
        if (type < (int)ITEM_TYPE_ARMOR_FIRST) {
            fd2_blit_sheet_sprite_at_offset(value_icon_dst, SCREEN_PITCH,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_AP);
            fd2_render_decimal_number_to_buffer(value_dst, SCREEN_PITCH, item_entry->ap,
                                                UI_SPRITE_DIGITS_GREEN, 3);
        } else if (type < (int)ITEM_TYPE_CONSUMABLE) {
            fd2_blit_sheet_sprite_at_offset(value_icon_dst, SCREEN_PITCH,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_DP);
            fd2_render_decimal_number_to_buffer(value_dst, SCREEN_PITCH, item_entry->dp,
                                                UI_SPRITE_DIGITS_GREEN, 3);
        } else if (type == ITEM_TYPE_CONSUMABLE && item_entry->use_effect == USE_EFFECT_HEAL_HP) {
            fd2_blit_sheet_sprite_at_offset(value_icon_dst, SCREEN_PITCH,
                                            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_ICON_HP);
            fd2_render_decimal_number_to_buffer(value_dst, SCREEN_PITCH, item_entry->use_param,
                                                UI_SPRITE_DIGITS_GREEN, 3);
        } else if (item_entry->type == ITEM_TYPE_CONSUMABLE
                   && item_entry->use_effect == USE_EFFECT_RESTORE_MP) {
            /* The original reads type again (0x2DDEF) and recomputes both
             * destinations here (0x2DE0D-0x2DE55) instead of using the two
             * computed above. */
            fd2_blit_sheet_sprite_at_offset(surface_offset + col_x + 0x5F + (row_y + 2) * SCREEN_PITCH,
                                            SCREEN_PITCH, data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_ICON_MP);
            fd2_render_decimal_number_to_buffer(surface_offset + col_x + 0x76 + (row_y + 2) * SCREEN_PITCH,
                                                SCREEN_PITCH, item_entry->use_param,
                                                UI_SPRITE_DIGITS_GREEN, 3);
        } else {
            fd2_blit_indexed_sprite_rle(surface_offset + col_x + 0x5F + (row_y + 4) * SCREEN_PITCH,
                                        SCREEN_PITCH, data_fd2_ui_anim_sprite_sheet_ptr,
                                        UI_SPRITE_VALUE_UNKNOWN);
        }

        fd2_blit_sheet_sprite_at_offset(surface_offset + col_x + 0x5F + (row_y + 0xC) * SCREEN_PITCH,
                                        SCREEN_PITCH, (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr,
                                        MENU_SCREEN_SPRITE_GOLD);
        price = item_entry->price;
        if ((uint8)sell_mode_flag != 0) {      /* low byte only (0x2DEBB) */
            price = price * 3 / 4;
        }
        fd2_render_decimal_number_to_buffer(col_x + surface_offset + 0x68 + (row_y + 0xC) * SCREEN_PITCH,
                                            SCREEN_PITCH, price, UI_SPRITE_DIGITS_YELLOW, 5);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_party_roster_grid @ 0x2EA90  (2 callers)
 *
 * Draws the party member grid of the town menus that pick one member:
 * up to MENU_GRID_VISIBLE_CELLS cells in MENU_GRID_COLUMNS columns, each
 * showing a member's portrait and name. fd2_party_roster_single_select_loop
 * @ 0x2E6B8 draws it into its slide-in buffer and redraws it on the
 * screen after every cursor move; fd2_render_chapter_intro_dialog_panels
 * @ 0x2D9FE (MENU_PANEL_ROSTER_GRID) redraws it on the screen at every
 * animation step while the menu waits for a key.
 *
 * Cell i shows party member data_fd2_ui_menu_scroll_offset + i, which is
 * both the runtime_char index and the portrait cache slot. The member
 * equal to highlight_idx (the callers' cursor) gets its name in
 * DIALOG_TEXT_SELECTED_FILL_COLOR. surface_offset is the top-left of the
 * SCREEN_PITCH-wide target (screen or buffer).
 *
 * The list scrolls by whole rows of MENU_GRID_COLUMNS members, so a page
 * that runs past the end of the list lacks exactly one member and draws
 * MENU_GRID_VISIBLE_CELLS - 1 cells.
 *
 * Cell i has its top left at x = (i % MENU_GRID_COLUMNS) * 0x84,
 * y = 0x75 + (i / MENU_GRID_COLUMNS) * MENU_LIST_ROW_HEIGHT:
 *   - portrait at x + 0x0E; the animation step 0,1,2,3 of
 *     data_fd2_chapter_intro_dialog_subframe_anim_counter shows frames
 *     0,1,2,1;
 *   - name (FDTXT page char_id + 1) at (x + 0x28, y + 4).
 * ---------------------------------------------------------------- */
void fd2_render_party_roster_grid(uint32 highlight_idx, uint32 surface_offset)
{
    uint32 blink_frame;
    int32  draw_count;
    int32  cell;
    uint32 char_idx;
    int32  col_x;
    int32  row_y;
    uint32 portrait_src;
    uint32 name_color;
    runtime_char *member;

    blink_frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
    if (data_fd2_chapter_intro_dialog_subframe_anim_counter == 3) {
        blink_frame = 1;
    }

    draw_count = data_fd2_shared_menu_party_member_count;
    if (data_fd2_shared_menu_party_member_count > MENU_GRID_VISIBLE_CELLS) {
        draw_count = MENU_GRID_VISIBLE_CELLS;
        if (data_fd2_ui_menu_scroll_offset + MENU_GRID_VISIBLE_CELLS
            > data_fd2_shared_menu_party_member_count) {
            draw_count = MENU_GRID_VISIBLE_CELLS - 1;
        }
    }

    for (cell = 0; cell < draw_count; cell++) {
        char_idx = data_fd2_ui_menu_scroll_offset + cell;
        /* &data_fd2_battle_runtime_char_array_ptr[char_idx] as an integer
         * sum: indexing the array puts col_x on the stack and row_y in a
         * register, the original has them the other way round
         * (0x2EB57-0x2EB72). */
        member = (runtime_char *)((uint32)data_fd2_battle_runtime_char_array_ptr
                                  + char_idx * sizeof(runtime_char));
        col_x = (cell % MENU_GRID_COLUMNS) * 0x84;
        row_y = (cell / MENU_GRID_COLUMNS) * MENU_LIST_ROW_HEIGHT + 0x75;

        /* Entry blink_frame of the slot's part of the cache's offset
         * table. The byte offset of the slot is written out because one
         * flat index (slot * frame count + frame) compiles differently
         * from the original (0x2EB76-0x2EB8F). */
        portrait_src = ((const int32 *)(data_fd2_portrait_sprite_cache
                            + char_idx * (PORTRAIT_CACHE_SLOT_FRAME_COUNT
                                          * sizeof(int32))))[blink_frame]
                     + (uint32)data_fd2_portrait_sprite_cache;
        fd2_tile_blit_24x24_with_dialog_bg_fill(
            portrait_src, row_y * SCREEN_PITCH + surface_offset + 0xe + col_x,
            SCREEN_PITCH);

        name_color = DIALOG_TEXT_FILL_COLOR;
        if (data_fd2_ui_menu_scroll_offset + cell == highlight_idx) {
            name_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, member->char_id + 1,
            (row_y + 4) * SCREEN_PITCH + surface_offset + 0x28 + col_x,
            SCREEN_PITCH, name_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_party_roster_with_item_stat_preview @ 0x2EBE0  (1 caller)
 *
 * Draws the member list of the buy menu's "who gets the bought item"
 * panel: one column of up to MENU_PORTRAIT_ROW_VISIBLE_CELLS rows, each
 * showing a member's portrait and name and, for attack, defense, hit and
 * evasion, the current value next to the value the member would have
 * with the item equipped. Sole caller: fd2_party_roster_class_select_loop
 * @ 0x2E8CF, which draws it into its slide-in buffer and redraws it on
 * the screen after every cursor move.
 *
 * candidate_count members are listed in candidate_array_ptr, a byte array
 * of runtime_char indices; row i shows entry data_fd2_ui_menu_scroll_offset
 * + i. The row whose list position equals highlight_idx (the caller's
 * cursor) gets its name in DIALOG_TEXT_SELECTED_FILL_COLOR. surface_offset
 * is the top-left of the SCREEN_PITCH-wide target (screen or buffer).
 *
 * Row i has its top at y = 0x75 + i * MENU_LIST_ROW_HEIGHT:
 *   - portrait at x = 0x0E, from the member's portrait cache slot (cache
 *     slot = runtime_char index); the animation step 0,1,2,3 of
 *     data_fd2_chapter_intro_dialog_subframe_anim_counter shows frames
 *     0,1,2,1;
 *   - name (FDTXT page char_id + 1) at (0x28, y + 4);
 *   - attack and hit on line y + 3, defense and evasion on line y + 0xC.
 *     Each stat is a label sprite, the current value (3 digits), an arrow
 *     sprite one row lower and the preview value (3 digits), at x offsets
 *     0x7A, 0x89, 0x9D, 0xA5 (attack, defense) and 0xC4, 0xD6, 0xEA, 0xF2
 *     (hit, evasion). fd2_pick_stat_compare_color picks one digit set
 *     for both numbers of a stat: white unchanged, green up, yellow down.
 *
 * The label and arrow sprites come from the menu-screen atlas
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr through its offset table
 * at +6 (4 bytes per sprite): sprite 0x12 attack (+0x4E), 0x13 defense
 * (+0x52), 0x14 hit (+0x56), 0x15 evasion (+0x5A), 0x16 arrow (+0x5E).
 * ---------------------------------------------------------------- */
void fd2_render_party_roster_with_item_stat_preview(uint32 candidate_count,
                                                    uint32 candidate_array_ptr,
                                                    uint32 item_id,
                                                    int32 highlight_idx,
                                                    int32 surface_offset)
{
    equip_preview_stats preview;
    uint32 blink_frame;
    uint32 draw_count;
    uint32 row;
    uint32 char_idx;
    uint32 cur_ap;
    uint32 cur_dp;
    uint32 cur_hit;
    uint32 cur_evade;
    uint32 row_y;
    uint32 portrait_src;
    uint8  name_color;
    uint32 upper_line;          /* surface_offset + (row_y + 3) * pitch: attack, hit */
    uint32 name_line;           /* row_y + 4: name; arrows of the upper line */
    uint32 lower_line;          /* row_y + 0xC: defense, evasion */
    uint32 lower_arrow_line;    /* row_y + 0xD: arrows of the lower line */
    uint32 digit_set;           /* ui_sprite value: first digit sprite of the set */
    uint32 atlas;
    runtime_char *rt_chars;

    blink_frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
    if (data_fd2_chapter_intro_dialog_subframe_anim_counter == 3) {
        blink_frame = 1;
    }

    draw_count = candidate_count;
    if ((int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;
    }

    for (row = 0; (int32)row < (int32)draw_count; row++) {
        char_idx = (uint32)*(uint8 *)(data_fd2_ui_menu_scroll_offset + row
                                      + candidate_array_ptr);

        fd2_compute_equipped_stats_with_item_preview(char_idx, item_id, &preview);

        rt_chars = data_fd2_battle_runtime_char_array_ptr;
        cur_ap    = (uint32)rt_chars[char_idx].ap;
        cur_dp    = (uint32)rt_chars[char_idx].dp;
        cur_hit   = (uint32)rt_chars[char_idx].hit;
        cur_evade = (uint32)rt_chars[char_idx].evade;
        row_y = row * MENU_LIST_ROW_HEIGHT + 0x75;

        /* Offset-table entry blink_frame of cache slot char_idx
         * (PORTRAIT_CACHE_SLOT_FRAME_COUNT entries of 4 bytes per slot). */
        portrait_src = *(int32 *)((uint32)data_fd2_portrait_sprite_cache
                                  + char_idx * 0x30 + blink_frame * 4)
                     + (uint32)data_fd2_portrait_sprite_cache;
        fd2_tile_blit_24x24_with_dialog_bg_fill(
            portrait_src, row_y * 0x140 + surface_offset + 0xe, SCREEN_PITCH);

        name_color = DIALOG_TEXT_FILL_COLOR;
        if ((int32)(data_fd2_ui_menu_scroll_offset + row) == highlight_idx) {
            name_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }

        upper_line       = surface_offset + (row_y + 3) * 0x140;
        name_line        = surface_offset + (row_y + 4) * 0x140;
        lower_line       = surface_offset + (row_y + 0xc) * 0x140;
        lower_arrow_line = surface_offset + (row_y + 0xd) * 0x140;

        atlas = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            rt_chars[char_idx].char_id + 1,
            name_line + 0x28, SCREEN_PITCH, name_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);

        /* Attack: label sprite 0x12. */
        digit_set = fd2_pick_stat_compare_color((int32)cur_ap, preview.ap);
        fd2_dialog_sprite_blit_normal(
            upper_line + 0x7a, atlas + *(int32 *)(atlas + 0x4e), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            upper_line + 0x89, SCREEN_PITCH, cur_ap, digit_set, 3);
        fd2_dialog_sprite_blit_normal(
            name_line + 0x9d, atlas + *(int32 *)(atlas + 0x5e), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            upper_line + 0xa5, SCREEN_PITCH, preview.ap, digit_set, 3);

        /* Defense: label sprite 0x13. */
        digit_set = fd2_pick_stat_compare_color((int32)cur_dp, preview.dp);
        fd2_dialog_sprite_blit_normal(
            lower_line + 0x7a, atlas + *(int32 *)(atlas + 0x52), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            lower_line + 0x89, SCREEN_PITCH, cur_dp, digit_set, 3);
        fd2_dialog_sprite_blit_normal(
            lower_arrow_line + 0x9d, atlas + *(int32 *)(atlas + 0x5e), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            lower_line + 0xa5, SCREEN_PITCH, preview.dp, digit_set, 3);

        /* Hit: label sprite 0x14. */
        digit_set = fd2_pick_stat_compare_color((int32)cur_hit, preview.hit);
        fd2_dialog_sprite_blit_normal(
            upper_line + 0xc4, atlas + *(int32 *)(atlas + 0x56), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            upper_line + 0xd6, SCREEN_PITCH, cur_hit, digit_set, 3);
        fd2_dialog_sprite_blit_normal(
            name_line + 0xea, atlas + *(int32 *)(atlas + 0x5e), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            upper_line + 0xf2, SCREEN_PITCH, preview.hit, digit_set, 3);

        /* Evasion: label sprite 0x15. */
        digit_set = fd2_pick_stat_compare_color((int32)cur_evade, preview.evade);
        fd2_dialog_sprite_blit_normal(
            lower_line + 0xc4, atlas + *(int32 *)(atlas + 0x5a), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            lower_line + 0xd6, SCREEN_PITCH, cur_evade, digit_set, 3);
        fd2_dialog_sprite_blit_normal(
            lower_arrow_line + 0xea, atlas + *(int32 *)(atlas + 0x5e), SCREEN_PITCH);
        fd2_render_decimal_number_to_buffer(
            lower_line + 0xf2, SCREEN_PITCH, preview.evade, digit_set, 3);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_save_slot_grid @ 0x30437  (1 caller)
 *
 * Draws the SAVE_SLOT_COUNT rows of the save / load slot picker. Sole
 * caller: fd2_save_slot_selector_ui @ 0x30550, from two call sites: once
 * into its compose buffer when the picker opens (0x305FD) and once onto
 * the screen (SCREEN_BASE) after every cursor move (0x306CF).
 *
 * highlight_slot is the caller's cursor: that row is drawn with glyph
 * fill DIALOG_TEXT_SELECTED_FILL_COLOR, the others with
 * DIALOG_TEXT_FILL_COLOR. surface_offset is the top-left of the
 * SCREEN_PITCH-wide target. sav_decrypted_buf is the decrypted FD2.SAV
 * buffer; row n reads the chapter byte of slot record n
 * (save_slot_record at SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE).
 *
 * Row n has its top at y = 0x77 + n * 0x13 and shows, all in FDTXT
 * entry 0 (data_fd2_all_game_text_ptr):
 *   - the slot number n + 1 at x = 0x0A: page GAME_TEXT_SAVE_SLOT_NUMBER
 *     prints data_fd2_dialog_last_action_value_param through
 *     DIALOG_OP_EMBED_NUMBER;
 *   - an empty slot (chapter byte SAVE_SLOT_EMPTY): the text
 *     GAME_TEXT_NO_SAVE_RECORD at x = 0x58;
 *   - otherwise the chapter title (page chapter_id +
 *     GAME_TEXT_CHAPTER_TITLE_BASE) at x = 0x28 and the place name (page
 *     chapter_id + GAME_TEXT_CHAPTER_SUBTITLE_BASE) at x = 0x82.
 * ---------------------------------------------------------------- */
void fd2_render_save_slot_grid(uint32 highlight_slot, uint32 surface_offset,
                               uint8 *sav_decrypted_buf)
{
    uint32 slot_iter;
    save_slot_record *slot;
    uint32 fill_color;
    uint32 slot_row_off;
    uint32 row_pos;
    uint32 chapter_id;

    for (slot_iter = 0; (int32)slot_iter < (int)SAVE_SLOT_COUNT; slot_iter++) {
        slot = (save_slot_record *)(sav_decrypted_buf + SAVE_SLOT_AREA_OFFSET
                                    + slot_iter * SAVE_SLOT_SIZE);

        if (slot_iter == highlight_slot) {
            fill_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        } else {
            fill_color = DIALOG_TEXT_FILL_COLOR;
        }
        slot_row_off = slot_iter * 0x13;  /* before the value store, as at 0x30451 */
        data_fd2_dialog_last_action_value_param = slot_iter + 1;

        /* row_pos is assigned inside the argument list: the original
         * computes it after pushing the later arguments (0x3046B). */
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_SAVE_SLOT_NUMBER,
            (row_pos = surface_offset + (slot_row_off + 0x77) * SCREEN_PITCH) + 0xa,
            SCREEN_PITCH, fill_color, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);

        chapter_id = (uint32)slot->chapter_id;
        if (chapter_id == SAVE_SLOT_EMPTY) {
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr, GAME_TEXT_NO_SAVE_RECORD, row_pos + 0x58,
                SCREEN_PITCH, fill_color, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
        } else {
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr, chapter_id + GAME_TEXT_CHAPTER_TITLE_BASE,
                row_pos + 0x28, SCREEN_PITCH, fill_color, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_NONE, 0, 0);
            /* The original reads the chapter byte again after the call
             * (0x3053E) instead of reusing chapter_id. */
            fd2_display_dialog_scene(
                (uint32)data_fd2_all_game_text_ptr,
                (uint32)slot->chapter_id + GAME_TEXT_CHAPTER_SUBTITLE_BASE,
                row_pos + 0x82, SCREEN_PITCH, fill_color, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_NONE, 0, 0);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_render_promote_members_grid @ 0x30A47  (1 caller)
 *
 * Draws the member list of the church's revive panel: one column of up
 * to MENU_PORTRAIT_ROW_VISIBLE_CELLS rows, each showing a fallen
 * member's portrait, name, race and job and the revive price with a coin
 * before it. Sole caller: fd2_revive_member_select_loop @ 0x30C22, which
 * draws it into its slide-in buffer and redraws it on the screen after
 * every cursor move. Class promotion draws its own list with
 * fd2_render_promote_candidates_grid @ 0x31019.
 *
 * candidate_count members are listed in candidate_idx_list, a byte array
 * of runtime_char indices; row i shows entry data_fd2_ui_menu_scroll_offset
 * + i. The row whose list position equals highlight_idx (the caller's
 * cursor) gets its text in DIALOG_TEXT_SELECTED_FILL_COLOR. surface_offset
 * is the top-left of the SCREEN_PITCH-wide target (screen or buffer).
 *
 * Row i has its top at y = 0x75 + i * MENU_LIST_ROW_HEIGHT:
 *   - portrait at x = 0x0E, from the member's portrait cache slot (cache
 *     slot = runtime_char index); the animation step 0,1,2,3 of
 *     data_fd2_chapter_intro_dialog_subframe_anim_counter shows frames
 *     0,1,2,1;
 *   - on line y + 4: name (FDTXT page char_id + 1) at x = 0x28, race at
 *     x = 0x82, job at x = 0xAF;
 *   - on line y + 8: coin sprite MENU_SCREEN_SPRITE_GOLD at x = 0xDC and
 *     the price, 5 yellow digits, at x = 0xE4. The price is level times
 *     the job's entry of data_fd2_ui_per_job_revive_or_promote_cost_table,
 *     the same price fd2_run_revive_menu_main charges.
 * ---------------------------------------------------------------- */
void fd2_render_promote_members_grid(uint32 candidate_count,
                                     uint32 surface_offset,
                                     uint32 highlight_idx,
                                     uint8 *candidate_idx_list)
{
    uint32 blink_frame;
    uint32 draw_count;
    uint32 row;
    uint32 char_idx;
    uint8  job_id;
    uint8  level;
    uint32 row_offset;          /* row * MENU_LIST_ROW_HEIGHT; the row top is 0x75 below */
    uint32 portrait_src;
    uint8  text_color;
    uint32 text_line;           /* row top + 4: name, race, job */
    uint32 price_line;          /* row top + 8: coin and price */
    runtime_char *rt_chars;

    blink_frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
    if (data_fd2_chapter_intro_dialog_subframe_anim_counter == 3) {
        blink_frame = 1;
    }

    draw_count = candidate_count;
    if ((int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;
    }

    /* The runtime_char array pointer is read in the loop condition:
     * reading it at the top of the body compiles differently, this form
     * matches the original at 0x30B7D-0x30BA4. */
    for (row = 0; (rt_chars = data_fd2_battle_runtime_char_array_ptr,
                   (int32)row < (int32)draw_count); row++) {
        char_idx = (uint32)candidate_idx_list[data_fd2_ui_menu_scroll_offset
                                              + row];
        job_id = rt_chars[char_idx].job_id;
        level  = rt_chars[char_idx].level;
        row_offset = row * MENU_LIST_ROW_HEIGHT;

        /* Offset-table entry blink_frame of cache slot char_idx
         * (PORTRAIT_CACHE_SLOT_FRAME_COUNT entries of 4 bytes per slot). */
        portrait_src = *(int32 *)((uint32)data_fd2_portrait_sprite_cache
                                  + char_idx * 0x30 + blink_frame * 4)
                     + (uint32)data_fd2_portrait_sprite_cache;
        fd2_tile_blit_24x24_with_dialog_bg_fill(
            portrait_src,
            (row_offset + 0x75) * 0x140 + surface_offset + 0xe,
            SCREEN_PITCH);

        text_color = DIALOG_TEXT_FILL_COLOR;
        if (data_fd2_ui_menu_scroll_offset + row == highlight_idx) {
            text_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }

        text_line = surface_offset + (row_offset + 0x79) * 0x140;
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            rt_chars[char_idx].char_id + 1,
            text_line + 0x28, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            rt_chars[char_idx].race_id + GAME_TEXT_RACE_NAME_BASE,
            text_line + 0x82, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            rt_chars[char_idx].job_id + GAME_TEXT_JOB_NAME_BASE,
            text_line + 0xaf, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);

        price_line = surface_offset + (row_offset + 0x7d) * 0x140;
        fd2_blit_sheet_sprite_at_offset(
            price_line + 0xdc, SCREEN_PITCH,
            (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, MENU_SCREEN_SPRITE_GOLD);
        /* Job ids start at 1, the price table at job 1. */
        fd2_render_decimal_number_to_buffer(
            price_line + 0xe4, SCREEN_PITCH,
            (int32)data_fd2_ui_per_job_revive_or_promote_cost_table[job_id - 1]
                * (uint32)level,
            UI_SPRITE_DIGITS_YELLOW, 5);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_promote_candidates_grid @ 0x31019  (1 caller)
 *
 * Draws the member list of the class-promotion menu: one column of up to
 * MENU_PORTRAIT_ROW_VISIBLE_CELLS rows, each showing a member's portrait,
 * name and current job, the "promotes into" label and the job the member
 * would get from the promotion. Sole caller: fd2_promote_member_select_loop
 * @ 0x311DC, which draws it into its slide-in buffer and redraws it on the
 * screen after every cursor move.
 *
 * candidate_count members are listed in candidate_idx_list, a byte array
 * of runtime_char indices; target_form_list is the parallel byte array of
 * the forms the members would be promoted to. Row i shows entry
 * data_fd2_ui_menu_scroll_offset + i of both lists. The row whose list
 * position equals highlight_idx (the caller's cursor) gets its text in
 * DIALOG_TEXT_SELECTED_FILL_COLOR. surface_offset is the top-left of the
 * SCREEN_PITCH-wide target (screen or buffer).
 *
 * Row i has its top at y = 0x75 + i * MENU_LIST_ROW_HEIGHT:
 *   - portrait at x = 0x0E, from the member's portrait cache slot (cache
 *     slot = runtime_char index); the animation step 0,1,2,3 of
 *     data_fd2_chapter_intro_dialog_subframe_anim_counter shows frames
 *     0,1,2,1;
 *   - four FDTXT pages on line y + 4:
 *       name                char_id + 1                       x = 0x28
 *       current job         job_id + GAME_TEXT_JOB_NAME_BASE  x = 0x82
 *       "promotes into"     GAME_TEXT_PROMOTE_INTO            x = 0xAF
 *       job after promotion class_promotion_data_entry.job_id
 *                           + GAME_TEXT_JOB_NAME_BASE         x = 0xEF
 *     where the entry is fd2_get_class_promotion_data_entry(target form).
 * ---------------------------------------------------------------- */
void fd2_render_promote_candidates_grid(uint32 candidate_count,
                                        uint32 surface_offset,
                                        uint32 highlight_idx,
                                        uint8 *candidate_idx_list,
                                        uint8 *target_form_list)
{
    uint32 blink_frame;
    uint32 draw_count;
    uint32 row;
    uint32 char_idx;
    uint32 row_y;
    uint32 cache;
    uint32 portrait_src;
    uint32 text_color;
    uint32 text_line;           /* surface_offset + (row_y + 4) * pitch */
    const class_promotion_data_entry *promotion;
    runtime_char *member;

    blink_frame = data_fd2_chapter_intro_dialog_subframe_anim_counter;
    if (data_fd2_chapter_intro_dialog_subframe_anim_counter == 3) {
        blink_frame = 1;
    }

    draw_count = candidate_count;
    if ((int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS) {
        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;
    }

    for (row = 0; (int32)row < (int32)draw_count; row++) {
        char_idx = (uint32)candidate_idx_list[data_fd2_ui_menu_scroll_offset
                                              + row];
        member = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        row_y = row * MENU_LIST_ROW_HEIGHT + 0x75;

        /* Offset-table entry blink_frame of cache slot char_idx
         * (PORTRAIT_CACHE_SLOT_FRAME_COUNT entries of 4 bytes per slot).
         * The cache start goes through a local: the original reads the
         * global once (0x3117E) and adds the loaded offset to it last
         * (0x3118B-0x3118E). */
        cache = (uint32)data_fd2_portrait_sprite_cache;
        portrait_src = cache
                     + *(int32 *)(cache + char_idx * 0x30 + blink_frame * 4);
        fd2_tile_blit_24x24_with_dialog_bg_fill(
            portrait_src, row_y * 0x140 + surface_offset + 0xe, SCREEN_PITCH);

        text_color = DIALOG_TEXT_FILL_COLOR;
        if (data_fd2_ui_menu_scroll_offset + row == highlight_idx) {
            text_color = DIALOG_TEXT_SELECTED_FILL_COLOR;
        }

        /* text_line is assigned inside the first call's arguments: the
         * original computes it after pushing the arguments to its right
         * (0x3106A-0x31081); a separate statement before the call moves
         * the computation ahead of all the pushes. */
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            member->char_id + 1,
            (text_line = surface_offset + (row_y + 4) * 0x140) + 0x28,
            SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            member->job_id + GAME_TEXT_JOB_NAME_BASE,
            text_line + 0x82, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_PROMOTE_INTO,
            text_line + 0xaf, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);

        promotion = fd2_get_class_promotion_data_entry(
            (int)target_form_list[data_fd2_ui_menu_scroll_offset + row]);
        fd2_display_dialog_scene(
            (uint32)data_fd2_all_game_text_ptr,
            promotion->job_id + GAME_TEXT_JOB_NAME_BASE,
            text_line + 0xef, SCREEN_PITCH, text_color, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_NONE, 0, 0);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_recruitment_select_screen @ 0x31E80
 *
 * Composes one frame of the recruitment / chapter-branch party-select
 * screen into the composed-target working surface
 * (data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_SIZE bytes); the
 * callers then copy the surface to the screen.
 *
 *   panel_buf      - prebuilt base panel (header banner and grid frame),
 *                    SCREEN_SIZE bytes, copied over the surface first.
 *   required_count - members that must be picked (RECRUIT_SELECT_COUNT
 *                    or RECRUIT_SELECT_COUNT_CH28).
 *   sel_state      - one byte per grid cell, nonzero when that member is
 *                    picked.
 *   cursor_idx     - grid cell under the cursor (signed: divided with
 *                    IDIV, and cell i shows runtime char i + 1).
 *
 * Frame composition:
 *   1. Restore the base panel.
 *   2. required_count as 2 digits; below it, required_count minus the
 *      picked count. fd2_count_selected_chars is called twice and only
 *      the second result is used.
 *   3. Advance the chapter ambient palette animation and take its phase
 *      0..3 as the portrait frame, with 3 shown as 1 (frames 0,1,2,1).
 *   4. Stat panel of the cursor's member (runtime char cursor_idx + 1).
 *   5. Cursor brackets (CURSOR_SPRITE_BRACKETS of the cursor sprite
 *      sheet) at the cursor's cell.
 *   6. Cells 0 .. data_fd2_shared_menu_party_member_count - 2: the
 *      portrait of cache slot cell + 1 at the current frame; a picked
 *      member drawn in full colour 3 rows lower, the others dimmed to
 *      grayscale.
 *
 * Callers (3): fd2_run_recruitment_or_branch_screen @ 0x319CC, 0x31B16;
 *              fd2_wait_input_with_recruitment_repaint @ 0x3204C.
 * ---------------------------------------------------------------- */
void fd2_render_recruitment_select_screen(uint32 panel_buf,
                                          int32 required_count,
                                          uint32 sel_state,
                                          int32 cursor_idx)
{
    /* Each of these three holds two values in turn, as the original's
     * registers do; separate variables compile to other registers. */
    int    cell;        /* remaining count (ESI at 0x31EDB), then the grid cell (0x31F79) */
    int    frame;
    uint32 sprite;      /* cursor brackets (EBX at 0x31F27), then the portrait index and sprite (0x31FBB) */
    uint32 cell_offset; /* surface offset of the cursor's cell (0x31F61), then of each cell (0x31FB9) */

    memmove(data_fd2_ui_slide_composed_target_buf_ptr, (void *)panel_buf, SCREEN_SIZE);

    fd2_render_decimal_number_to_buffer(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 61, 35),
        SCREEN_PITCH, required_count, UI_SPRITE_DIGITS_WHITE, 2);

    fd2_count_selected_chars(sel_state);
    cell = required_count - fd2_count_selected_chars(sel_state);
    fd2_render_decimal_number_to_buffer(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, 61, 73),
        SCREEN_PITCH, cell, UI_SPRITE_DIGITS_GREEN, 2);

    fd2_tick_chapter_palette_animation();
    frame = data_fd2_graphics_chapter_ambient_palette_anim_idx;
    if (frame == CHAR_SPRITE_FRAMES_PER_FACING) {
        frame = 1;
    }

    fd2_render_full_char_stat_panel(cursor_idx + 1,
                                    (uint32)data_fd2_ui_slide_composed_target_buf_ptr);

    sprite = data_fd2_cursor_highlight_sprite_sheet_ptr
           + *(int32 *)(data_fd2_cursor_highlight_sprite_sheet_ptr + sizeof(tile_sheet_header)
                        + CURSOR_SPRITE_BRACKETS * sizeof(int32));
    cell_offset = cursor_idx % (int)RECRUIT_GRID_COLUMNS * (int)RECRUIT_GRID_COLUMN_WIDTH + 0x17
                + (cursor_idx / (int)RECRUIT_GRID_COLUMNS * (int)RECRUIT_GRID_ROW_HEIGHT + 0x68) * SCREEN_PITCH;
    fd2_tile_blit_24x24_passthrough(
        sprite, (uint32)data_fd2_ui_slide_composed_target_buf_ptr + cell_offset, SCREEN_PITCH);

    for (cell = 0; cell < data_fd2_shared_menu_party_member_count - 1; cell++) {
        cell_offset = cell % (int)RECRUIT_GRID_COLUMNS * (int)RECRUIT_GRID_COLUMN_WIDTH + 0x17
                    + (cell / (int)RECRUIT_GRID_COLUMNS * (int)RECRUIT_GRID_ROW_HEIGHT + 100) * SCREEN_PITCH;
        /* Cache slot cell + 1 holds the portrait of runtime char cell + 1.
         * The index is a statement of its own so that the slot's
         * PORTRAIT_CACHE_SLOT_FRAME_COUNT is added before the load
         * (0x31FC0) instead of folded into the displacement. */
        sprite = cell * (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT + frame
               + (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT;
        sprite = (uint32)data_fd2_portrait_sprite_cache
               + ((int32 *)data_fd2_portrait_sprite_cache)[sprite];
        /* Picked: full colour, 3 rows lower. Not picked: dimmed; the
         * pointer form keeps the address apart from the other branch's
         * (0x31FD7, 0x31FF4). */
        if (*(uint8 *)(sel_state + cell)) {
            fd2_tile_blit_24x24_passthrough(
                sprite,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr + cell_offset + 3 * SCREEN_PITCH,
                SCREEN_PITCH);
        } else {
            fd2_tile_blit_24x24_dimmed_grayscale(
                sprite, (uint32)(data_fd2_ui_slide_composed_target_buf_ptr + cell_offset), SCREEN_PITCH);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_render_battle_scene_with_portrait_grid_layout @ 0x34010
 *
 * Compose a battle preview screen on a copy of the background
 * src_framebuffer and show it. Every tile is a 24x24 RLE tile drawn
 * with fd2_blit_24x24_tile_to_battle_grid_position into a private
 * malloc'd SCREEN_SIZE canvas with pitch SCREEN_PITCH, in this order:
 *   - the chapter number chapter_id printed with "%02d" (format string
 *     at 0x502E8), each of its two digits d as tile
 *     BATTLE_PREVIEW_DIGIT_TILE_BASE + d of tile_atlas_base, tens at
 *     (0x96, 0x4B) and ones at (0xA2, 0x4B);
 *   - the BATTLE_PREVIEW_PLAYER_TILE_COUNT tiles whose indices are the
 *     bytes of player_tiles, tile i at (i * 0x19 + 0x56, 0x84);
 *   - the enemy_count tiles whose indices are the bytes of enemy_tiles,
 *     tile i at (i * 0x20 + 0x74, 0x61);
 *   - the cursor brackets (CURSOR_SPRITE_BRACKETS of the sheet at
 *     data_fd2_cursor_highlight_sprite_sheet_ptr) on player slot
 *     cursor_slot, at (cursor_slot * 0x19 + 0x56, 0x84).
 * The canvas is then copied to SCREEN_BASE and freed. Tile indices are
 * not range-checked; nothing is returned.
 *
 * Both loops count with a single byte, so an enemy_count above 255
 * never ends the enemy loop (the index wraps). Only the first two
 * characters "%02d" prints are drawn; a chapter_id that prints with more
 * than three characters is written past the 4-byte digits buffer.
 *
 * The original has no caller: no CALL, jump or fixup refers to the
 * entry 0x34010.
 * ---------------------------------------------------------------- */
void fd2_render_battle_scene_with_portrait_grid_layout(
    uint32 tile_atlas_base, uint32 src_framebuffer, uint32 chapter_id,
    uint8 *player_tiles, int32 enemy_count, uint8 *enemy_tiles,
    int32 cursor_slot)
{
    void  *canvas;
    char   digits[4];
    /* One byte on the frame for both loops (MOV byte ptr [ESP+4],0 /
     * INC byte ptr / MOVZX, 0x340AC-0x3410B). */
    uint8  i;

    canvas = malloc(SCREEN_SIZE);
    memmove(canvas, (void *)src_framebuffer, SCREEN_SIZE);

    /* Both digits are turned into values in place before the first is
     * drawn (0x34071-0x3407B). */
    sprintf(digits, "%02d", chapter_id);
    digits[0] = (char)(digits[0] - '0');
    digits[1] = (char)(digits[1] - '0');

    fd2_blit_24x24_tile_to_battle_grid_position(
        tile_atlas_base, (uint8)digits[0] + BATTLE_PREVIEW_DIGIT_TILE_BASE,
        (uint32)canvas, SCREEN_PITCH, 0x96, 0x4b);
    fd2_blit_24x24_tile_to_battle_grid_position(
        tile_atlas_base, (uint8)digits[1] + BATTLE_PREVIEW_DIGIT_TILE_BASE,
        (uint32)canvas, SCREEN_PITCH, 0xa2, 0x4b);

    for (i = 0; i < (int)BATTLE_PREVIEW_PLAYER_TILE_COUNT; i++) {
        fd2_blit_24x24_tile_to_battle_grid_position(
            tile_atlas_base, (uint32)player_tiles[i], (uint32)canvas,
            SCREEN_PITCH, i * 0x19 + 0x56, 0x84);
    }

    for (i = 0; i < enemy_count; i++) {
        fd2_blit_24x24_tile_to_battle_grid_position(
            tile_atlas_base, (uint32)enemy_tiles[i], (uint32)canvas,
            SCREEN_PITCH, i * 0x20 + 0x74, 0x61);
    }

    fd2_blit_24x24_tile_to_battle_grid_position(
        data_fd2_cursor_highlight_sprite_sheet_ptr, CURSOR_SPRITE_BRACKETS,
        (uint32)canvas, SCREEN_PITCH, cursor_slot * 0x19 + 0x56, 0x84);

    memmove((void *)SCREEN_BASE, canvas, SCREEN_SIZE);
    free(canvas);
}

/* ----------------------------------------------------------------
 * Module data definitions (owned by this translation unit)
 * ---------------------------------------------------------------- */

/* data_fd2_chapter_intro_dialog_subframe_anim_counter @ 0x54153
 *
 * Animation phase of the character sprites (data_fd2_portrait_sprite_cache)
 * in the menu screens, 0..3; phase 3 shows frame 1, so the frames run
 * 0, 1, 2, 1. fd2_render_chapter_intro_dialog_panels steps it on each call
 * that finds data_fd2_chapter_intro_dialog_anim_frame_idx odd. The party roster and
 * promotion grids only read it. */
uint32 data_fd2_chapter_intro_dialog_subframe_anim_counter;

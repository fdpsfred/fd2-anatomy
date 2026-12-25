/*
 * status.c — Status screen and item stat preview helpers
 */

#include "fd2.h"
#include <stdlib.h>
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_compute_equipped_stats_with_item_preview @ 0x2EFB7  (1 caller)
 *
 * Computes the AP, DP, hit and evade a unit would have with item_id
 * equipped and writes them to *stats_out. char_idx indexes
 * data_fd2_battle_runtime_char_array_ptr and is not range-checked.
 *
 * Each total starts from the unit's base stat plus the previewed
 * item's bonus: base_ap + ap, base_dp + dp, base_dx + ht and
 * base_dx + ev (hit and evade share the base_dx base). The loop then
 * adds the bonuses of every SLOT_EQUIPPED item of the other class:
 * a type up to ITEM_TYPE_WEAPON_LAST is a weapon, any type above it
 * counts as armor here. Equipped items of the previewed item's own
 * class are left out, as the previewed item would replace them.
 *
 * The item effect entry of every slot is fetched before its flags
 * are tested, also for slots that are not equipped. Nothing but
 * *stats_out is written; the totals are stored as 32-bit values.
 * ---------------------------------------------------------------- */
void fd2_compute_equipped_stats_with_item_preview(uint32 char_idx,
                                                   uint32 item_id,
                                                   equip_preview_stats *stats_out)
{
    runtime_char *unit;
    const item_effect *preview_effect;
    const item_effect *slot_effect;
    inventory_slot *slot;
    int preview_type;
    int ap;
    int dp;
    int hit;
    int evade;
    int slot_idx;

    preview_effect = fd2_get_item_effect_entry(item_id);
    preview_type = (int)preview_effect->type;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    ap    = (int)unit->base_ap + (int)preview_effect->ap;
    dp    = (int)unit->base_dp + (int)preview_effect->dp;
    hit   = (int)unit->base_dx + (int)preview_effect->ht;
    evade = (int)unit->base_dx + (int)preview_effect->ev;

    for (slot_idx = 0; slot_idx < (int)INVENTORY_SLOT_COUNT; slot_idx++) {
        slot = &unit->inventory[slot_idx];
        slot_effect = fd2_get_item_effect_entry((int)slot->item_id);
        if ((slot->flags & (int)SLOT_EQUIPPED) == 0) {
            continue;
        }
        /* Keep only the equipped items of the class the previewed item
         * does not belong to. */
        if ((preview_type <= (int)ITEM_TYPE_WEAPON_LAST
             && (int)slot_effect->type > (int)ITEM_TYPE_WEAPON_LAST)
            || (preview_type > (int)ITEM_TYPE_WEAPON_LAST
                && (int)slot_effect->type <= (int)ITEM_TYPE_WEAPON_LAST)) {
            ap    += (int)slot_effect->ap;
            dp    += (int)slot_effect->dp;
            hit   += (int)slot_effect->ht;
            evade += (int)slot_effect->ev;
        }
    }

    stats_out->ap    = (int32)ap;
    stats_out->dp    = (int32)dp;
    stats_out->hit   = (int32)hit;
    stats_out->evade = (int32)evade;
}

/* ----------------------------------------------------------------
 * fd2_check_job_can_equip_item @ 0x1C1C3
 *
 * Whether the job of runtime_char[char_idx] may equip item item_id:
 * returns 1 when the item's type is one of the JOB_ALLOWED_ITEM_TYPE_SLOTS
 * item types listed in the job's row of
 * data_fd2_battle_job_allowed_items_table, else 0. Byte 6 of the row
 * (reserved_06) is not scanned. An empty slot holds 0xFF, which is no
 * item type, so it never matches.
 *
 * The job row is fetched before the item entry. Neither char_idx nor
 * item_id is range checked.
 *
 * Callers use the result as a boolean: fd2_equip_unequip_inventory_menu
 * (0x1C068, TEST EAX,EAX) and fd2_run_buy_item_menu (0x2F128, CMP EAX,1).
 * ---------------------------------------------------------------- */
int fd2_check_job_can_equip_item(uint32 char_idx, uint32 item_id)
{
    uint8 *allowed_types;
    uint8  item_type;   /* enum item_type */
    int    slot;

    allowed_types = fd2_get_job_allowed_items_table_entry(
        (int)data_fd2_battle_runtime_char_array_ptr[char_idx].job_id);
    item_type = fd2_get_item_effect_entry(item_id)->type;

    for (slot = 0; slot < (int)JOB_ALLOWED_ITEM_TYPE_SLOTS; slot++) {
        if (item_type == allowed_types[slot]) {
            return 1;
        }
    }
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_count_occupied_inventory_slots @ 0x1B8A6
 *
 * Count the inventory slots of runtime_char[char_idx] that hold an item:
 * the slots whose flags do not have SLOT_EMPTY set. Returns 0 (no item)
 * to INVENTORY_SLOT_COUNT (inventory full).
 *
 * The item menus, the shops, the pickup events and the AI item scoring
 * use the count as "has any item", as "inventory full" or as the number
 * of slots to walk.
 * ---------------------------------------------------------------- */
int fd2_count_occupied_inventory_slots(uint32 char_idx)
{
    runtime_char   *unit;
    inventory_slot *entry;
    int             count;
    int             slot;

    count = 0;
    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    for (slot = 0; slot < INVENTORY_SLOT_COUNT; slot++) {
        /* &unit->inventory[slot], kept in a pointer and computed with the
         * slot offset first and the member offset last: 0x1B8D3-0x1B8D8 */
        entry = (inventory_slot *)((uint8 *)unit + slot * (int)sizeof(inventory_slot) + offsetof(runtime_char, inventory));
        if (entry->flags & (int)SLOT_EMPTY) {
            continue;
        }
        count++;
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_add_item_to_inventory @ 0x1BB8C
 *
 * Put item item_id into the first empty inventory slot of battle unit
 * char_idx.
 *
 * The slots are scanned from slot 0. The first one whose flags have
 * SLOT_EMPTY set gets flags 0 (it holds an item that is not equipped)
 * and the low byte of item_id; the other slots are left as they are.
 * When none of the INVENTORY_SLOT_COUNT slots is empty nothing is
 * written.
 *
 * char_idx is not checked against the unit count, and item_id is not
 * checked against ITEM_COUNT.
 *
 * Returns INVENTORY_ADD_DONE when the item was stored and
 * INVENTORY_ADD_FULL when every slot already holds an item.
 * ---------------------------------------------------------------- */
int /* enum inventory_add_result */ fd2_add_item_to_inventory(uint32 char_idx, uint32 item_id)
{
    runtime_char *unit;
    inventory_slot *slot;
    int i;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    for (i = 0; i < (int)INVENTORY_SLOT_COUNT; i++) {
        /* &unit->inventory[i]; the original adds the offset of inventory
         * last (0x1BBB7-0x1BBBC). */
        slot = (inventory_slot *)((uint8 *)unit + i * sizeof(inventory_slot)
                                  + offsetof(runtime_char, inventory));
        /* (int): the original tests the byte in memory (0x1BBBF). */
        if (slot->flags & (int)SLOT_EMPTY) {
            slot->flags = 0;
            slot->item_id = (uint8)item_id;
            return INVENTORY_ADD_DONE;
        }
    }
    return INVENTORY_ADD_FULL;
}

/* ----------------------------------------------------------------
 * fd2_open_status_screen_with_slide_in @ 0x17E0B
 *
 * Slide the status screen of battle unit char_idx onto the screen.
 *
 * Three SCREEN_SIZE buffers are allocated and left for the caller,
 * which slides the screen out again and frees them itself
 * (fd2_open_char_status_screen, fd2_inventory_selection_modal_dispatch,
 * fd2_equip_unequip_inventory_menu): data_fd2_ui_slide_anim_accumulator_buf_ptr is the work
 * buffer of the slide, data_fd2_ui_slide_bg_snapshot_buf_ptr keeps the
 * screen as it was, and data_fd2_ui_slide_composed_target_buf_ptr
 * holds that screen with the status layout
 * (fd2_render_status_screen_static_layout) and the inventory grid
 * without a highlight (fd2_render_inventory_item_grid) drawn on it.
 *
 * The slide is STATUS_SLIDE_FRAME_COUNT frames of
 * fd2_render_status_screen_slide_frame, the frame number counted down
 * to 0. COMMON_SFX_PANEL_SLIDE_IN is played before the first frame and
 * before frame 5. The keyboard buffer is cleared at the end.
 * ---------------------------------------------------------------- */
void fd2_open_status_screen_with_slide_in(uint32 char_idx)
{
    int frame;

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);

    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    fd2_render_status_screen_static_layout(char_idx,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    fd2_render_inventory_item_grid(char_idx, INVENTORY_GRID_NO_HIGHLIGHT,
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr);

    for (frame = STATUS_SLIDE_FRAME_COUNT - 1; frame >= 0; frame--) {
        if (frame == STATUS_SLIDE_FRAME_COUNT - 1 || frame == 5) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_PANEL_SLIDE_IN, 1);
        }
        fd2_render_status_screen_slide_frame((uint32)frame,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_open_char_status_screen @ 0x17AED
 *
 * Show the character status screen of battle unit char_idx and return
 * when the player has dismissed it.
 *
 *   1. fd2_open_status_screen_with_slide_in slides the screen in and
 *      leaves the three slide buffers for this function; then any key is
 *      awaited (the scan code is not looked at, here and in step 2).
 *   2. Only when the unit has learned a spell
 *      (fd2_build_usable_spell_list counting without an output buffer):
 *      the lower panel, which holds the inventory, slides down off the
 *      finished screen; the empty panel and the spell list, without a
 *      highlight, are drawn over it in
 *      data_fd2_ui_slide_composed_target_buf_ptr; the panel slides back
 *      up and any key is awaited again. The two upper panels stay at rest.
 *   3. The whole screen slides out (fd2_render_status_screen_slide_frame,
 *      frames 0 to STATUS_SLIDE_FRAME_COUNT - 1), the screen is restored
 *      from data_fd2_ui_slide_bg_snapshot_buf_ptr and the three buffers
 *      are freed. Their pointers are not cleared.
 *
 * Every frame of step 2 is composed in
 * data_fd2_ui_slide_anim_accumulator_buf_ptr (background, left panel,
 * right panel, lower panel) and copied to the screen. Nothing waits
 * between the frames, so the slides run as fast as the copying does.
 *
 * COMMON_SFX_PANEL_SLIDE_OUT is played before the lower panel slides down
 * and before frames 0 and 7 of the slide out; COMMON_SFX_PANEL_SLIDE_IN
 * before the lower panel slides back up.
 *
 * Called by fd2_game_main_loop, for the unit under the cursor (Space or
 * Enter on a unit that cannot be given orders, F2 or Home on any), and by
 * fd2_run_status_screen_member_menu.
 *
 * In the original the last free pushes its argument and jumps (0x17D6A)
 * to the tail of fd2_cleanup_dialog_sprite_buffer at 0x15E94 (CALL free,
 * ADD ESP 4, POP EBX, RET); the rebuilt function has its own tail.
 * ---------------------------------------------------------------- */
void fd2_open_char_status_screen(uint32 char_idx)
{
    int frame;
    uint32 panel_sprite;

    fd2_open_status_screen_with_slide_in(char_idx);
    fd2_wait_for_input_dialog_with_blink(0);

    if (fd2_build_usable_spell_list(char_idx, 0) != 0) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
            COMMON_SFX_PANEL_SLIDE_OUT, 1);

        /* The upper panels rest at column 5 (left) and row 7 (right), the
         * lower panel at row 0x5E. Written as <= as the original compares
         * (0x17BB5 CMP EBX,6 / JLE). */
        for (frame = 0; frame <= (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1; frame++) {
            memmove((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                    (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
            fd2_paint_status_panel_layer_left(5,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_paint_status_panel_layer_right(7,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_slide_panel_up_partial_step((uint32)(frame * 0x10 + 0x5E),
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            memmove((void *)SCREEN_BASE,
                    (void *)data_fd2_ui_slide_anim_accumulator_buf_ptr, SCREEN_SIZE);
        }

        /* The last frame still shows the top rows of the lower panel; this
         * one is drawn without it. */
        memmove((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
        fd2_paint_status_panel_layer_left(5,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
        fd2_paint_status_panel_layer_right(7,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_ui_slide_anim_accumulator_buf_ptr, SCREEN_SIZE);

        /* Offset-table entry 0x15 at +6 + 0x15 * 4 = +0x5A (0x17C1C): the
         * empty lower panel. */
        panel_sprite = data_fd2_ui_anim_sprite_sheet_ptr
                       + *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 0x5A);
        fd2_dialog_sprite_blit_normal(
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr
                + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E),
            panel_sprite, SCREEN_PITCH);
        fd2_draw_spell_selection_list(char_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);

        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
            COMMON_SFX_PANEL_SLIDE_IN, 1);
        for (frame = STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1; frame >= 0; frame--) {
            memmove((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                    (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
            fd2_paint_status_panel_layer_left(5,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_paint_status_panel_layer_right(7,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_slide_panel_up_partial_step((uint32)(frame * 0x10 + 0x5E),
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            memmove((void *)SCREEN_BASE,
                    (void *)data_fd2_ui_slide_anim_accumulator_buf_ptr, SCREEN_SIZE);
        }

        fd2_wait_for_input_dialog_with_blink(0);
    }

    /* Written as <= as the original compares (0x17D0E CMP EBX,0xB / JG). */
    for (frame = 0; frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1; frame++) {
        if (frame == 0 || frame == 7) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_PANEL_SLIDE_OUT, 1);
        }
        fd2_render_status_screen_slide_frame(
            (uint32)frame,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);
}

/* ----------------------------------------------------------------
 * fd2_close_battle_dialog_with_slide_out @ 0x196CB
 *   (10 callers, 24 call sites and one tail jump)
 *
 * Close the bottom portrait dialog box of the battle field that
 * fd2_dialog_open_speaker_portrait slid in: slide it down off the
 * screen, put the screen back, release the three slide workspaces the
 * opener allocated and recomposite the battle view.
 *
 *   1. Frames f = 1 .. DIALOG_SLIDE_OUT_FRAME_END - 1 (five frames): each
 *      one calls fd2_slide_panel_down_step with the box's top row at
 *      DIALOG_FRAME_BOTTOM_ROW + f * DIALOG_SLIDE_ROWS_PER_FRAME
 *      (rows 0x7D, 0x8A, 0x97, 0xA4, 0xB1; the callee clips at the
 *      bottom of the screen). Frame 0, the box at rest, was the last
 *      frame of the opener's slide in and is not drawn again.
 *   2. Copy the background snapshot back to VGA memory, one whole
 *      screen.
 *   3. Free the animation accumulator, the background snapshot and the
 *      composed box image, in that order. The three pointers are not
 *      cleared and keep the freed addresses.
 *   4. fd2_composite_battle_frame(0) redraws the battle view and
 *      advances the palette cycle animation.
 *
 * Steps 1 to 3 are the same as fd2_close_intro_dialog_with_slide_out,
 * which closes the same box on the town screens.
 * fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger reaches this
 * function by a tail jump (0x35D03) instead of a call.
 * ---------------------------------------------------------------- */
void fd2_close_battle_dialog_with_slide_out(void)
{
    int32 frame_iter;

    for (frame_iter = 1; frame_iter < DIALOG_SLIDE_OUT_FRAME_END; frame_iter++) {
        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    memmove((void *)SCREEN_BASE, data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free(data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free(data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free(data_fd2_ui_slide_composed_target_buf_ptr);

    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_open_party_status_overview_screen @ 0x1B1E7
 *
 * The STATUS entry of the field menu: slide the overview panels
 * (fd2_render_party_status_overview_content) over the battle view,
 * keep the battle view animating under them until a key is pressed,
 * and slide them out again.
 *
 * snapshot is a black screen with the current battle view drawn at
 * BATTLE_VIEW_SCREEN_OFFSET; panel holds the overview content. Each
 * frame of a slide copies snapshot to the start of the work area, lets
 * the four slide steps draw their part of panel over it and copies the
 * result to the screen. The slide in runs frames 0 to
 * PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 with
 * fd2_slide_panel_step_right_main as its first step; the slide out
 * runs the frames backwards with fd2_slide_panel_step_left_main
 * instead.
 *
 * While waiting, each pass that finds the BIOS tick different from
 * last_tick advances the palette animations, composes the battle view
 * again, draws the overview content over it in the work area and
 * copies the view to the screen. last_tick is never assigned: the
 * original compares the tick with EBP, which it never writes
 * (0x1B2FE), so the value is whatever the caller left there and the
 * redraw runs on practically every pass. The key that ends the wait is
 * not read; the keyboard buffer is cleared after the wait and again at
 * the end, after the screen is restored from snapshot and both buffers
 * are freed.
 * ---------------------------------------------------------------- */
void fd2_open_party_status_overview_screen(void)
{
    uint32 snapshot;
    uint32 panel;
    int frame;
    uint8 key_pending;
    int32 last_tick;    /* never assigned, see the header */

    snapshot = (uint32)malloc(SCREEN_SIZE);
    panel = (uint32)malloc(SCREEN_SIZE);
    memset((void *)snapshot, 0, SCREEN_SIZE);

    fd2_composite_battle_tile_map(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);
    fd2_composite_all_chars_overlay();
    fd2_blit_rectangle(snapshot + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    fd2_render_party_status_overview_content(panel, SCREEN_PITCH);

    for (frame = 0; frame < (int)PARTY_OVERVIEW_SLIDE_FRAME_COUNT; frame++) {
        memmove((void *)data_fd2_graphics_work_area_ptr,
                (void *)snapshot, SCREEN_SIZE);
        fd2_slide_panel_step_right_main(panel, (uint32)frame);
        fd2_slide_panel_step_top_small(panel, (uint32)frame);
        fd2_slide_panel_step_bottom_main(panel, (uint32)frame);
        fd2_slide_panel_step_bottom_small(panel, (uint32)frame);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    do {
        key_pending = (uint8)fd2_check_keyboard_buffer_nonempty();
        if ((int32)(int16)BIOS_TICK_WORD != last_tick) {
            fd2_tick_map_anim_phases();
            fd2_update_palette_cycle_anim();
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
            fd2_composite_all_chars_overlay();
            fd2_render_party_status_overview_content(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_SCREEN_OFFSET, WORK_AREA_PITCH);
            fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        }
    } while (key_pending == 0);

    fd2_clear_keyboard_buffer();

    for (frame = PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1; frame >= 0; frame--) {
        memmove((void *)data_fd2_graphics_work_area_ptr,
                (void *)snapshot, SCREEN_SIZE);
        fd2_slide_panel_step_left_main(panel, (uint32)frame);
        fd2_slide_panel_step_top_small(panel, (uint32)frame);
        fd2_slide_panel_step_bottom_main(panel, (uint32)frame);
        fd2_slide_panel_step_bottom_small(panel, (uint32)frame);
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    memmove((void *)SCREEN_BASE, (void *)snapshot, SCREEN_SIZE);
    free((void *)snapshot);
    free((void *)panel);
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_remove_inventory_slot_at @ 0x1B8E7  (10 callers)
 *
 * Removes the item in inventory slot `slot` of the unit at char_idx in
 * data_fd2_battle_runtime_char_array_ptr and closes the gap: the slots
 * after it move down by one, so the items that follow keep their order
 * and the removal leaves no empty slot between them.
 *
 * The move is one memmove of the INVENTORY_SLOT_COUNT - 1 - slot slots
 * that follow `slot`. The last slot then gets flags = SLOT_EMPTY whole,
 * whichever slot was removed; its item_id keeps the old value. Removing
 * the last slot moves nothing and only marks it empty.
 *
 * Neither argument is range-checked. A slot beyond the last one makes
 * the byte count wrap to a huge unsigned value.
 * ---------------------------------------------------------------- */
void fd2_remove_inventory_slot_at(uint32 char_idx, uint32 slot)
{
    runtime_char *unit;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    /* Destination is &unit->inventory[slot], source the slot after it.
     * 0x1B914-0x1B920: the original adds slot * sizeof(inventory_slot) to
     * the unit first and the member offset last, in both arguments. */
    memmove((uint8 *)unit + slot * sizeof(inventory_slot)
                + offsetof(runtime_char, inventory),
            (uint8 *)unit + slot * sizeof(inventory_slot)
                + offsetof(runtime_char, inventory) + sizeof(inventory_slot),
            (INVENTORY_SLOT_COUNT - 1 - slot) * sizeof(inventory_slot));
    unit->inventory[INVENTORY_SLOT_COUNT - 1].flags = SLOT_EMPTY;
}

/* ----------------------------------------------------------------
 * fd2_inventory_selection_modal_dispatch @ 0x1B932
 *
 * Let the player pick one item of battle unit char_idx. The status
 * screen slides in (fd2_open_status_screen_with_slide_in), the cursor
 * starts at 0, and fd2_inventory_grid_input_step is called until its
 * result is no longer INVENTORY_SELECT_PENDING.
 *
 * usable_only is passed on to fd2_inventory_grid_input_step: when it is
 * not 0, only an item with a use effect can be confirmed. "Use" in the
 * item command menu passes 1; give, drop and the item swaps pass 0.
 *
 * The screen then slides out (fd2_render_status_screen_slide_frame,
 * frames 0 to STATUS_SLIDE_FRAME_COUNT - 1, with no wait between two
 * frames and no sound), is restored from the snapshot taken before the
 * slide in, and the three slide buffers are freed.
 *
 * Returns 1 when an item was confirmed; its position is left in
 * data_fd2_ui_menu_cursor_idx. Returns 0 when the player pressed Esc.
 * ---------------------------------------------------------------- */
int fd2_inventory_selection_modal_dispatch(uint32 char_idx, uint32 usable_only)
{
    int result;
    int frame;

    fd2_open_status_screen_with_slide_in(char_idx);
    data_fd2_ui_menu_cursor_idx = 0;
    do {
        result = fd2_inventory_grid_input_step(char_idx, usable_only);
    } while (result == INVENTORY_SELECT_PENDING);

    /* Written as <= as the original compares (0x1B98A CMP EBX,0xB / JLE). */
    for (frame = 0; frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1; frame++) {
        fd2_render_status_screen_slide_frame(
            (uint32)frame,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);

    return result != INVENTORY_SELECT_CANCELLED;
}

/* ----------------------------------------------------------------
 * fd2_item_command_menu_dispatch @ 0x1BBDC
 *
 * The item command menu of battle unit char_idx, opened from the "Item"
 * entry of the action menu (fd2_player_inline_action_menu_dispatch, the
 * only caller). Returns an enum item_menu_result.
 *
 * With no item in the inventory the menu is not opened and the result is
 * ITEM_MENU_CANCELLED. Otherwise the four-way menu is shown with sprite
 * groups 8..11 on the four slots: up Use, left Give, right Sort/Equip,
 * down Drop. Give is disabled when no unit of the player's team stands on
 * the four tiles next to the cursor. Esc in the menu returns
 * ITEM_MENU_CANCELLED. The cursor position is kept as the tile the cursor
 * pans back to after a Give.
 *
 * Use: the item is picked among the usable ones. Its use effect
 * (item_effect) gives the target pick: the cursor overlay of its area, the
 * candidates within its cast range on its target side (a teleport effect
 * leaves out the user's own tile), then the units in its area around the
 * chosen tile. A teleport effect (the Teleport Staff) needs the user to be
 * Sylpha (CHAR_SYLPHA) with mp_max at least TELEPORT_STAFF_MIN_MP_MAX,
 * and then a destination tile; the destination is stored for the effect
 * and the cursor pans back to the user. When a target was chosen the
 * effect is applied, the user's action is over and the result is
 * ITEM_MENU_USED; otherwise the cursor pans back to the user and the
 * item pick starts again. Esc in the item pick returns ITEM_MENU_RETRY.
 *
 * Give: the item is picked, then a unit of the player's team next to the
 * user. If the recipient has a free slot the item moves there; if not, an
 * item of the recipient is picked and the two items are exchanged. A
 * completed give sets
 * data_fd2_battle_player_item_given_flag. Sort/Equip opens
 * fd2_equip_unequip_inventory_menu. Drop removes the picked item. Give and
 * Drop recompute the user's combat stats even when nothing was picked, but not the
 * recipient's when an equipped item was taken; all three return ITEM_MENU_RETRY.
 *
 * The two local arrays are copied whole from their initial values at
 * 0x51F05 and 0x53F32 (REP MOVSD, 0x1BBF1-0x1BC0F). The teleport test
 * is kept in a uint8 before the candidate search, as in the original
 * (SETE DL at 0x1BD21, widened at 0x1BD29); passed straight as an
 * argument the comparison makes the compiler give the function an EBP
 * frame. The candidate counts are kept in a variable: the original
 * finds them before pushing any argument of the target pick
 * (0x1BD43-0x1BD4E, 0x1BECF-0x1BED8). Give and
 * Sort/Equip return on their own so that they share the stat-recompute
 * tail and Drop falls through to the common return (0x1BFB7, 0x1BFCB).
 * ---------------------------------------------------------------- */
int /* enum item_menu_result */ fd2_item_command_menu_dispatch(uint32 char_idx)
{
    uint8 targets[52];
    int32 sprite_groups[MENU_SLOT_COUNT] = { 8, 9, 10, 11 };
    int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
    int give_result;
    uint32 giver_slot;
    int32 menu_x;
    int32 menu_y;
    uint32 n_affected;
    const item_effect *item;
    runtime_char *user;
    uint8 *candidates;
    int recipient_idx;
    int item_id;
    int swapped_item_id;
    int adjacent_allies;
    uint8 exclude_center;
    int n_in_range;
    int menu_result;
    int picked;
    int target_result;

    if (fd2_count_occupied_inventory_slots(char_idx) == 0) {
        return ITEM_MENU_CANCELLED;
    }

    adjacent_allies = fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, 0, 1, 1, TEAM_FILTER_PLAYER);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    if (adjacent_allies == 0) {
        slot_disabled[MENU_SLOT_LEFT] = 1;
    }

    fd2_select_first_enabled_menu_slot(slot_disabled);
    fd2_open_cross_menu_with_slide(sprite_groups, slot_disabled);
    do {
        menu_result = fd2_settings_menu_input_step(sprite_groups, slot_disabled);
    } while (menu_result == MENU_SELECT_PENDING);
    fd2_close_cross_menu_with_slide(sprite_groups, slot_disabled);
    fd2_composite_battle_frame(0);

    menu_x = (int32)data_fd2_battle_cursor_world_x;
    menu_y = (int32)data_fd2_battle_cursor_world_y;
    if (menu_result == MENU_SELECT_CANCELLED) {
        return menu_result;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        do {
            picked = fd2_inventory_selection_modal_dispatch(char_idx, 1);
            if (picked != 0) {
                item = fd2_get_item_effect_entry(fd2_get_inventory_slot_item_id(
                    char_idx, data_fd2_ui_menu_cursor_idx));
                data_fd2_battle_cursor_overlay_mode =
                    (uint32)item->area + CURSOR_OVERLAY_AREA_0;
                exclude_center = item->use_effect == USE_EFFECT_TELEPORT;
                n_in_range = fd2_compute_aoe_targets(
                    data_fd2_battle_cursor_world_x,
                    data_fd2_battle_cursor_world_y, (uint32)targets,
                    (uint32)item->cast_range,
                    (uint32)exclude_center,
                    (uint32)item->player_target_side);
                target_result = fd2_wait_for_action_target_input(
                    (int)item->player_target_side, (uint32)n_in_range, targets);
                fd2_battle_reset_tile_transient_state(
                    (uint32)data_fd2_battle_tile_map_ptr);

                data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
                n_affected = (uint32)fd2_compute_aoe_targets(
                    data_fd2_battle_cursor_world_x,
                    data_fd2_battle_cursor_world_y, (uint32)targets,
                    (uint32)item->area, 0, (uint32)item->player_target_side);
                fd2_battle_reset_tile_transient_state(
                    (uint32)data_fd2_battle_tile_map_ptr);

                if (item->use_effect == USE_EFFECT_TELEPORT) {
                    user = &data_fd2_battle_runtime_char_array_ptr[char_idx];
                    if (user->char_id != CHAR_SYLPHA
                        || user->mp_max < (int)TELEPORT_STAFF_MIN_MP_MAX) {
                        target_result = TARGET_RESULT_CANCELLED;
                    }
                    if (target_result != TARGET_RESULT_CANCELLED) {
                        target_result = fd2_wait_for_action_target_input(
                            TARGET_SELECT_TELEPORT_DEST, (uint32)targets[0],
                            (uint8 *)0);
                    }
                    if (target_result != TARGET_RESULT_CANCELLED) {
                        data_fd2_battle_teleport_dest_world_x =
                            data_fd2_battle_cursor_world_x;
                        data_fd2_battle_teleport_dest_world_y =
                            data_fd2_battle_cursor_world_y;
                        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
                        fd2_pan_cursor_to_char(char_idx);
                        data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
                    }
                }

                if (target_result != TARGET_RESULT_CANCELLED) {
                    fd2_apply_use_effect_dispatch(char_idx,
                        data_fd2_ui_menu_cursor_idx, n_affected,
                        (uint32)targets);
                    fd2_mark_char_acted_this_turn(char_idx);
                    return ITEM_MENU_USED;
                }

                data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
                fd2_pan_cursor_to_char(char_idx);
                data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
                picked = 1;     /* pick an item again */
            }
        } while (picked == 1);
        return ITEM_MENU_RETRY;
    }
    else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_LEFT) {
        if (fd2_inventory_selection_modal_dispatch(char_idx, 0) != 0) {
            candidates = (uint8 *)malloc(TARGET_CANDIDATE_BUFFER_SIZE);
            n_in_range = fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
                data_fd2_battle_cursor_world_y, (uint32)candidates, 1, 1,
                TEAM_FILTER_PLAYER);
            give_result = fd2_wait_for_action_target_input(TEAM_FILTER_PLAYER,
                (uint32)n_in_range, candidates);
            recipient_idx = fd2_find_char_at_cursor_pos();
            fd2_battle_reset_tile_transient_state(
                (uint32)data_fd2_battle_tile_map_ptr);
            fd2_pan_cursor_to_tile_animated(menu_x, menu_y);
            free(candidates);

            if (give_result != TARGET_RESULT_CANCELLED) {
                item_id = fd2_get_inventory_slot_item_id(char_idx,
                    data_fd2_ui_menu_cursor_idx);
                if (fd2_add_item_to_inventory(recipient_idx, (uint32)item_id)
                        != INVENTORY_ADD_FULL) {
                    fd2_remove_inventory_slot_at(char_idx,
                        data_fd2_ui_menu_cursor_idx);
                    data_fd2_battle_player_item_given_flag = 1;
                }
                else {
                    giver_slot = data_fd2_ui_menu_cursor_idx;
                    if (fd2_inventory_selection_modal_dispatch(recipient_idx, 0)
                            != 0) {
                        swapped_item_id = fd2_get_inventory_slot_item_id(
                            recipient_idx, data_fd2_ui_menu_cursor_idx);
                        fd2_remove_inventory_slot_at(recipient_idx,
                            data_fd2_ui_menu_cursor_idx);
                        fd2_add_item_to_inventory(recipient_idx, (uint32)item_id);
                        fd2_remove_inventory_slot_at(char_idx, giver_slot);
                        fd2_add_item_to_inventory(char_idx,
                            (uint32)swapped_item_id);
                        data_fd2_battle_player_item_given_flag = 1;
                    }
                }
            }
        }
        fd2_recalculate_combat_stats(char_idx);
        return ITEM_MENU_RETRY;
    }
    else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
        fd2_equip_unequip_inventory_menu(char_idx);
        return ITEM_MENU_RETRY;
    }
    else {
        if (fd2_inventory_selection_modal_dispatch(char_idx, 0) != 0) {
            fd2_remove_inventory_slot_at(char_idx, data_fd2_ui_menu_cursor_idx);
        }
        fd2_recalculate_combat_stats(char_idx);
    }
    return ITEM_MENU_RETRY;
}

/* ----------------------------------------------------------------
 * fd2_inventory_grid_input_step @ 0x1B9DE
 *
 * One key press in the inventory grid of battle unit char_idx. The
 * grid is drawn on the screen with the slot data_fd2_ui_menu_cursor_idx
 * highlighted, a key is waited for, and the cursor is moved or the
 * choice returned (enum inventory_select_result); callers call again
 * while the result is INVENTORY_SELECT_PENDING.
 *
 * The cursor counts the slots that hold an item, in slot order; the
 * grid shows them in two columns of four. With n such slots:
 *
 *   Up     one back; from 0 it wraps to n - 1.
 *   Down   one forward; from n - 1 it wraps to 0.
 *   Left   4 back when the cursor is 4 or more.
 *   Right  4 forward when the cursor is 3 or less and less than n - 4.
 *   Enter, Space
 *          INVENTORY_SELECT_CONFIRMED. With usable_only not 0 this
 *          needs the item under the cursor to have a use effect
 *          (item_effect.use_effect not 0); otherwise the result is
 *          INVENTORY_SELECT_PENDING. The item is read from the slot
 *          whose index is the cursor, which is the item under the
 *          cursor only while no empty slot precedes it.
 *   Esc    INVENTORY_SELECT_CANCELLED.
 *
 * Every cursor move plays COMMON_SFX_CURSOR_MOVE. All comparisons of
 * the cursor are signed: with no item at all Up leaves the cursor at
 * -1.
 * ---------------------------------------------------------------- */
int /* enum inventory_select_result */ fd2_inventory_grid_input_step(uint32 char_idx, uint32 usable_only)
{
    const runtime_char *unit;
    int held;
    int last;
    int slot;
    int key;

    held = 0;
    fd2_render_inventory_item_grid(char_idx, data_fd2_ui_menu_cursor_idx,
                                   SCREEN_BASE);

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    for (slot = 0; slot < (int)INVENTORY_SLOT_COUNT; slot++) {
        if (unit->inventory[slot].flags & (int)SLOT_EMPTY) {
            continue;
        }
        held++;
    }

    key = fd2_wait_for_input_dialog_with_blink(0);
    last = held - 1;

    if (key == SCANCODE_UP) {
        if (data_fd2_ui_menu_cursor_idx == 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = last;
            return INVENTORY_SELECT_PENDING;
        }
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                 COMMON_SFX_CURSOR_MOVE, 1);
        data_fd2_ui_menu_cursor_idx--;
        return INVENTORY_SELECT_PENDING;
    } else if (key == SCANCODE_DOWN) {
        if (last == data_fd2_ui_menu_cursor_idx) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx = 0;
            return INVENTORY_SELECT_PENDING;
        }
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                 COMMON_SFX_CURSOR_MOVE, 1);
        data_fd2_ui_menu_cursor_idx++;
        return INVENTORY_SELECT_PENDING;
    } else if (key == SCANCODE_LEFT) {
        if (data_fd2_ui_menu_cursor_idx >= 4) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx -= 4;
            return INVENTORY_SELECT_PENDING;
        }
    } else if (key == SCANCODE_RIGHT) {
        if (data_fd2_ui_menu_cursor_idx <= 3
            && held - 4 > data_fd2_ui_menu_cursor_idx) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_CURSOR_MOVE, 1);
            data_fd2_ui_menu_cursor_idx += 4;
            return INVENTORY_SELECT_PENDING;
        }
    } else if (key == SCANCODE_ENTER || key == SCANCODE_SPACE) {
        if (usable_only == 0) {
            return INVENTORY_SELECT_CONFIRMED;
        }
        if (fd2_get_item_effect_entry(
                unit->inventory[data_fd2_ui_menu_cursor_idx].item_id)->use_effect != 0) {
            return INVENTORY_SELECT_CONFIRMED;
        }
        return INVENTORY_SELECT_PENDING;
    } else if (key == SCANCODE_ESC) {
        return INVENTORY_SELECT_CANCELLED;
    }
    return INVENTORY_SELECT_PENDING;
}

/* ----------------------------------------------------------------
 * fd2_equip_unequip_inventory_menu @ 0x1BFFE
 *
 * The equip menu of battle unit char_idx: the status screen slides in,
 * the player picks items in the inventory grid, and each item the
 * unit's job can equip is equipped in its slot
 * (fd2_equip_item_in_slot), after which the stats are recalculated and
 * the status layout and the grid are drawn again through the work
 * area.
 *
 * The menu ends on Esc, or when a slot is confirmed while
 * fd2_count_occupied_inventory_slots is 0. An item the job cannot equip
 * is ignored. The item id under the cursor is fetched after every
 * choice, Esc included, before the result is looked at.
 *
 * On leaving, the status screen slides out
 * (fd2_render_status_screen_slide_frame, frames 0 to
 * STATUS_SLIDE_FRAME_COUNT - 1, without the sounds that
 * fd2_open_char_status_screen plays in its slide out), the screen is restored from
 * the snapshot and the three slide buffers are freed.
 * ---------------------------------------------------------------- */
void fd2_equip_unequip_inventory_menu(uint32 char_idx)
{
    int result;
    uint32 item_id;
    int frame;

    fd2_open_status_screen_with_slide_in(char_idx);
    data_fd2_ui_menu_cursor_idx = 0;

    while (1) {
        do {
            result = fd2_inventory_grid_input_step(char_idx, 0);
        } while (result == INVENTORY_SELECT_PENDING);

        item_id = fd2_get_inventory_slot_item_id(char_idx,
            data_fd2_ui_menu_cursor_idx);

        if (result == INVENTORY_SELECT_CANCELLED) {
            break;
        }
        if (fd2_count_occupied_inventory_slots(char_idx) == 0) {
            break;
        }
        if (fd2_check_job_can_equip_item(char_idx, item_id) != 0) {
            fd2_equip_item_in_slot(char_idx, data_fd2_ui_menu_cursor_idx);
            fd2_recalculate_combat_stats(char_idx);
            memmove((void *)data_fd2_graphics_work_area_ptr,
                    (void *)SCREEN_BASE, SCREEN_SIZE);
            fd2_render_status_screen_static_layout(char_idx,
                (uint32)data_fd2_graphics_work_area_ptr);
            fd2_render_inventory_item_grid(char_idx, INVENTORY_GRID_NO_HIGHLIGHT,
                (uint32)data_fd2_graphics_work_area_ptr);
            memmove((void *)SCREEN_BASE,
                    (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        }
    }

    /* Written as <= as the original compares (0x1C0F9 CMP EBX,0xB / JLE). */
    for (frame = 0; frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1; frame++) {
        fd2_render_status_screen_slide_frame(
            (uint32)frame,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (uint32)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);
}

/* ----------------------------------------------------------------
 * fd2_equip_item_in_slot @ 0x1C142  (2 callers)
 *
 * Equip the item in inventory slot slot_idx of battle unit char_idx
 * (data_fd2_battle_runtime_char_array_ptr; neither index is
 * range-checked). A unit wears at most one item of each equip class,
 * and the class depends only on the item id: ids below
 * EQUIP_CLASS_ARMOR_FIRST_ITEM are the weapon class, ids from it on
 * the armor class (0x80..0xBF are the armors, 0xC0..0xD6 the
 * consumables and special items). The item table is not read, so the
 * armors 0x7B, 0x7C and 0x7F fall in the weapon class.
 *
 * Every equipped slot whose item is in the same class as the new one
 * has its flags byte cleared (unequipped), the chosen slot included if
 * it was already equipped; then the chosen slot's flags byte is set to
 * SLOT_EQUIPPED. Whether that slot holds an item is not checked.
 *
 * Callers: fd2_equip_unequip_inventory_menu, fd2_run_buy_item_menu.
 * ---------------------------------------------------------------- */
void fd2_equip_item_in_slot(uint32 char_idx, uint32 slot_idx)
{
    runtime_char *rc;
    inventory_slot *slot;
    int item_id;
    int slot_iter;

    rc = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    item_id = fd2_get_inventory_slot_item_id(char_idx, slot_idx);
    for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter++) {
        /* The slot address is taken whole before reading (0x1C17D-0x1C182). */
        slot = (inventory_slot *)((uint8 *)rc + slot_iter * (int)sizeof(inventory_slot)
                                  + offsetof(runtime_char, inventory));
        if ((slot->flags & (int)SLOT_EQUIPPED)
            && ((item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM
                 && slot->item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM)
                || (item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM
                    && slot->item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM))) {
            slot->flags = 0;
        }
    }
    rc->inventory[slot_idx].flags = SLOT_EQUIPPED;
}

/* ----------------------------------------------------------------
 * fd2_give_item_to_first_player_char @ 0x1C220  (2 callers)
 *
 * Put item_id into the backpack of the first TEAM_PLAYER unit that still
 * has an empty slot. Walks the runtime char array from index 0 to
 * data_fd2_battle_runtime_char_count - 1, skips units of other teams,
 * and returns as soon as fd2_add_item_to_inventory places the item
 * (anything but INVENTORY_ADD_FULL). When every player unit's backpack
 * is full the item is not given and nothing is shown.
 *
 * Callers: fd2_chapter_02_end (ITEM_POWER_POTION) and
 * fd2_chapter_21_end (ITEM_SKY_KEY, after taking six items, so there is always room).
 *
 * The array pointer is read from the global on every pass, not kept in
 * a local: the original reloads it after each call (0x1C247).
 * ---------------------------------------------------------------- */
void fd2_give_item_to_first_player_char(uint32 item_id)
{
    int char_idx;

    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        if (data_fd2_battle_runtime_char_array_ptr[char_idx].team == TEAM_PLAYER
            && fd2_add_item_to_inventory(char_idx, item_id) != INVENTORY_ADD_FULL) {
            return;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_run_status_screen_member_menu @ 0x2FFA5  (2 callers)
 *
 * Status-screen viewer loop for party members. Each iteration picks a
 * member via the standard party-roster select, opens that member's
 * status screen, then puts the facility speaker back: the status screen
 * (fd2_render_status_screen_static_layout) loads the member's portrait
 * into data_fd2_portrait_sprite_buf_ptr and moves the portrait blit
 * offset, so the saved offset is restored and the speaker's portrait
 * (data_fd2_ui_town_menu_speaker_portrait_id_table[0]) is
 * reloaded from DATO.DAT. Loops until Esc.
 *
 * Called from the tavern and church facility screens
 * (TAVERN_OPTION_STATUS, CHURCH_OPTION_STATUS).
 *
 * The loop is written as a do-while that tests the selection twice, as
 * the original does: the body is skipped when the roster select was
 * cancelled (0x2FFD0, sel kept in EBX) and the loop condition tests the
 * same value again (0x30009, a second copy in ESI). The second test can
 * only fail on the cancelled path, so the loop ends exactly on Esc.
 * The portrait blit offset is read after every selection but written
 * back only after the status screen returns; on Esc the value read is
 * unused (0x2FFCA, 0x2FFE3).
 * ---------------------------------------------------------------- */
void fd2_run_status_screen_member_menu(void)
{
    int sel;
    uint32 saved_blit_offset;

    data_fd2_ui_menu_list_item_count = data_fd2_shared_menu_party_member_count;
    do {
        sel = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        saved_blit_offset = data_fd2_dialog_active_portrait_blit_offset;
        if (sel != MENU_SELECT_CANCELLED) {
            fd2_open_char_status_screen(data_fd2_ui_menu_cursor_idx);
            data_fd2_dialog_active_portrait_blit_offset = saved_blit_offset;
            data_fd2_portrait_sprite_buf_ptr = (uint8 *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_dato_dat,
                (uint32)data_fd2_portrait_sprite_buf_ptr,
                (uint32)data_fd2_ui_town_menu_speaker_portrait_id_table[0]);
        }
    } while (sel != MENU_SELECT_CANCELLED);
}

/* ----------------------------------------------------------------
 * fd2_find_inventory_slot_with_item @ 0x31860
 *
 * Search the inventory of runtime_char[char_idx] for item_id. Only the
 * first fd2_count_occupied_inventory_slots(char_idx) slots are read (one
 * fd2_get_inventory_slot_item_id call per slot) and the SLOT_EMPTY flag
 * is never tested, so the answer is exact only while the occupied slots
 * are the first ones: otherwise an occupied slot past the count is
 * missed and an empty slot inside it is matched on the id it still
 * holds. Returns the first matching slot index, or
 * INVENTORY_SLOT_NOT_FOUND when the char holds no item or none of the
 * scanned slots matches.
 *
 * The item id comes back zero-extended from one byte, so the 32-bit
 * compare against item_id (0x31898) is a plain id test.
 *
 * Callers use it as a "does this char carry the item" test (key items
 * for class promotion, the 精靈契印 for 悠妮's summoner path, the
 * chapter 21 collection items, the chapter 26 event item) and to find
 * the slot to remove.
 * ---------------------------------------------------------------- */
int fd2_find_inventory_slot_with_item(uint32 char_idx, uint32 item_id)
{
    int occupied_count;
    int slot;

    occupied_count = fd2_count_occupied_inventory_slots(char_idx);
    if (occupied_count != 0) {
        for (slot = 0; slot < occupied_count; slot++) {
            if (fd2_get_inventory_slot_item_id(char_idx, slot) == item_id) {
                return slot;
            }
        }
    }
    return INVENTORY_SLOT_NOT_FOUND;
}

/* data_fd2_battle_teleport_dest_world_x @ 0x51CF9
 *
 * Tile X of the destination of the teleport spell (spell 0x17, also cast by an
 * item), read by fd2_cast_spell_17_teleport. The item menu (0x1BE06) and the spell
 * menu (0x1D250) store the cursor tile here once the player has confirmed the
 * destination.
 *
 * The initial value is never used. The AI does not set a destination, but it does
 * not teleport either: it casts a spell or uses an item only when the score is at
 * least AI_SCORE_ACTION_THRESHOLD (0x1534F, 0x14F62), and fd2_score_spell_candidate
 * and fd2_score_item_candidate give teleport 0 (0x15D83, 0x15936). */
uint32 data_fd2_battle_teleport_dest_world_x = 0x12;

/* data_fd2_battle_teleport_dest_world_y @ 0x51CFD
 *
 * Tile Y of the teleport destination; see data_fd2_battle_teleport_dest_world_x. */
uint32 data_fd2_battle_teleport_dest_world_y = 0x12;

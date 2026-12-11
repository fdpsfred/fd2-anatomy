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
 * fd2_check_job_can_equip_item @ 0x1C1C3  (2 callers)
 *
 * Job/equipment compatibility check. Returns 1 if char_idx's job
 * permits equipping item_id, else 0.
 *
 *   allowed_types = fd2_get_job_allowed_items_table_entry(
 *                       runtime_char[char_idx].job_id)   // 7-byte list
 *   item_category = fd2_get_item_effect_entry(item_id)->type
 *   for i in 0..6: if item_category == allowed_types[i] return 1
 *   return 0
 *
 * Only the first 6 of the 7-byte allowed-items list are scanned
 * (loop bound is 6, matching asm CMP EAX,6 / JGE).
 *
 * Callers: fd2_equip_unequip_inventory_menu (modal confirm),
 * fd2_run_buy_item_menu (pre-purchase check).
 * int __cdecl with the __CHK(0x10) stack-probe prologue.
 * ---------------------------------------------------------------- */
int fd2_check_job_can_equip_item(uint32 char_idx, uint32 item_id)
{
    uint8 *allowed_types;
    uint8 item_category;
    uint32 type_iter;

    allowed_types = fd2_get_job_allowed_items_table_entry(
        (int)data_fd2_battle_runtime_char_array_ptr[char_idx].job_id);
    item_category = fd2_get_item_effect_entry(item_id)->type;

    for (type_iter = 0; (int)type_iter < (int)JOB_ALLOWED_ITEM_TYPE_SLOTS; type_iter++) {
        if (item_category == allowed_types[type_iter]) {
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
 * Three SCREEN_SIZE buffers are allocated and left for the function
 * that slides the screen out again and frees them
 * (fd2_close_status_screen_with_slide_out and the menus that close it
 * themselves): data_fd2_ui_slide_anim_accumulator_buf_ptr is the work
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
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_open_char_status_screen @ 0x17AED  (2 callers)
 *
 * Display character status screen modal. Reached on Space/Enter for the
 * player's own character and on F2/F4 for any character (both via
 * fd2_game_main_loop), and from fd2_run_status_screen_member_menu.
 *
 * Pipeline:
 *   1. fd2_open_status_screen_with_slide_in(char_idx) — populate stat
 *      display (HP/MP/AP/DP/EXP/Level) with slide-in animation.
 *   2. fd2_wait_for_input_dialog_with_blink(0) — wait for ACK.
 *   3. spell_count = fd2_build_usable_spell_list(char_idx, NULL).
 *
 *   If the character has usable spells, play a 7-frame slide-in of the
 *   spell-list panel, render it read-only, then a 7-frame slide-out, with
 *   open/ready SFX bracketing.
 *
 *   The outro (always runs, frames 0..11) slides the status screen away.
 *   SFX fires on frame 0 and frame 7.
 *
 *   Cleanup restores the underlying screen snapshot to VRAM and frees the
 *   three workspace buffers.
 *
 * Globals:
 *   render_workspace_a @ 0x53C5B — working composite (64000B, mode 13h)
 *   render_workspace_b @ 0x53C5F — underlying screen snapshot
 *   render_workspace_c @ 0x53C63 — UI overlay buffer
 *   fdother_resource_buffer @ 0x53EEC — SFX bank
 *   ui_anim_sprite_sheet @ 0x53A81 — sprite sheet base for status panel
 *
 * void __cdecl with the __CHK(0x18) stack-probe prologue. In the original
 * the last free (of data_fd2_ui_slide_composed_target_buf_ptr) pushes its
 * argument and JMPs (0x17D6A) to the tail of
 * fd2_cleanup_dialog_sprite_buffer at 0x15E94 (CALL free, ADD ESP 4,
 * POP EBX, RET); the rebuilt function has its own tail.
 * ---------------------------------------------------------------- */
void fd2_open_char_status_screen(uint32 char_idx)
{
    uint32 sprite_addr;
    uint32 intro_iter;
    int outro_back_iter;
    uint32 outro_iter;

    fd2_open_status_screen_with_slide_in(char_idx);
    fd2_wait_for_input_dialog_with_blink(0);

    if (fd2_build_usable_spell_list(char_idx, 0) != 0) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_PANEL_SLIDE_OUT, 1);

        for (intro_iter = 0; (int)intro_iter < (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT; intro_iter++) {
            memmove((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                    (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
            fd2_paint_status_panel_layer_left(5,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_paint_status_panel_layer_right(7,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_slide_panel_up_partial_step(intro_iter * 0x10 + 0x5E,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            memmove((void *)SCREEN_BASE,
                    (void *)data_fd2_ui_slide_anim_accumulator_buf_ptr, SCREEN_SIZE);
        }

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

        sprite_addr = data_fd2_ui_anim_sprite_sheet_ptr +
            (uint32)*(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + 0x5A);
        fd2_dialog_sprite_blit_normal(
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E),
            sprite_addr, SCREEN_PITCH);
        fd2_draw_spell_selection_list(char_idx, (uint32)SPELL_LIST_NO_HIGHLIGHT,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_PANEL_SLIDE_IN, 1);

        for (outro_back_iter = STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1; outro_back_iter >= 0; outro_back_iter--) {
            memmove((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                    (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
            fd2_paint_status_panel_layer_left(5,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_paint_status_panel_layer_right(7,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            fd2_slide_panel_up_partial_step(outro_back_iter * 0x10 + 0x5E,
                (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
                (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
            memmove((void *)SCREEN_BASE,
                    (void *)data_fd2_ui_slide_anim_accumulator_buf_ptr, SCREEN_SIZE);
        }

        fd2_wait_for_input_dialog_with_blink(0);
    }

    for (outro_iter = 0; (int)outro_iter < (int)STATUS_SLIDE_FRAME_COUNT; outro_iter++) {
        if (outro_iter == 0 || outro_iter == 7) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                COMMON_SFX_PANEL_SLIDE_OUT, 1);
        }
        fd2_render_status_screen_slide_frame(outro_iter,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);
}

/* ----------------------------------------------------------------
 * fd2_close_status_screen_with_slide_out @ 0x196CB  (10 callers)
 *
 * Close the dialog/status panel opened by the status/portrait routines;
 * counterpart of fd2_open_status_screen_with_slide_in.
 *
 * Pipeline:
 *   1. 5-frame slide-down (frame_iter 1..5): each frame drives
 *      fd2_slide_panel_down_step(frame_iter*0xD + 0x70, accumulator, target)
 *      which slides the panel rows out and blits to mode-13h VRAM.
 *   2. memmove(0xA0000, bg_snapshot, 64000) — restore the underlying
 *      screen snapshot to VRAM.
 *   3. free the three 64000-byte workspaces (a / b / c).
 *   4. fd2_composite_battle_frame(0) — recomposite the battle/field scene.
 *
 * Globals (allocated by the open counterpart, freed here):
 *   render_workspace_a @ 0x53C5B — per-frame animation accumulator
 *   render_workspace_b @ 0x53C5F — underlying screen snapshot
 *   render_workspace_c @ 0x53C63 — composed status-panel target image
 *
 * void __cdecl with the __CHK(0x14) stack-probe prologue (compiler-injected,
 * not part of the source). EBX is the loop counter (callee-saved); the
 * trailing POP EBX + RET is the shared epilogue.
 * ---------------------------------------------------------------- */
void fd2_close_status_screen_with_slide_out(void)
{
    uint32 frame_iter;

    for (frame_iter = 1; (int)frame_iter < (int)DIALOG_SLIDE_OUT_FRAME_END; frame_iter++) {
        fd2_slide_panel_down_step(frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);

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
            fd2_tick_chapter_palette_animation();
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
 * fd2_inventory_selection_modal_dispatch @ 0x1B932  (3 callers)
 *
 * Open the character inventory-selection modal: show char_idx's status
 * screen + inventory grid (slide-in), then loop processing directional /
 * confirm input until a slot is chosen or Esc is pressed, then play the
 * 12-frame close-screen outro, restore the saved VGA snapshot to 0xA0000,
 * free the three slide workspace buffers, and return whether the user
 * confirmed (chosen slot index left in data_fd2_ui_menu_cursor_idx).
 *
 * gate_flag is forwarded to the grid input step:
 *   1 = only usable items selectable (item command "use"/"equip")
 *   0 = any slot selectable (swap / give / sort)
 *
 * fd2_inventory_grid_input_step returns 0 while still in the grid, a non-
 * -1 value once a slot is confirmed, and -1 on Esc cancel; the modal
 * returns (result != -1) as a 0/1 boolean.
 *
 * Callers: tile-event swap, battle drop swap, item command menu.
 *
 * int __cdecl with the __CHK(0x20) stack-probe prologue (compiler-injected,
 * not part of the source). EBX/ESI/EDI are callee-saved.
 * ---------------------------------------------------------------- */
int fd2_inventory_selection_modal_dispatch(uint32 char_idx, uint32 gate_flag)
{
    uint32 input_result;
    uint32 outro_iter;

    fd2_open_status_screen_with_slide_in(char_idx);
    data_fd2_ui_menu_cursor_idx = 0;
    do {
        input_result = (uint32)fd2_inventory_grid_input_step(char_idx, gate_flag);
    } while (input_result == (uint32)INVENTORY_SELECT_PENDING);

    for (outro_iter = 0; (int)outro_iter < (int)STATUS_SLIDE_FRAME_COUNT; outro_iter++) {
        fd2_render_status_screen_slide_frame(
            outro_iter,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr,
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    }

    memmove((void *)SCREEN_BASE,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);
    free((void *)data_fd2_ui_slide_anim_accumulator_buf_ptr);
    free((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr);
    free((void *)data_fd2_ui_slide_composed_target_buf_ptr);

    return input_result != (uint32)INVENTORY_SELECT_CANCELLED;
}

/* ----------------------------------------------------------------
 * fd2_item_command_menu_dispatch @ 0x1BBDC  (1 caller:
 *                                  fd2_player_inline_action_menu_dispatch)
 *
 * 4-way item command popup (Use / Give / Sort-Equip / Drop) opened when
 * the player picks "Item" in the inline action submenu during their turn.
 *
 * Setup: copy the 4-int options template @ 0x51F05 ({8,9,10,11}) into
 * menu_options and the 4-int state template @ 0x53F32 ({0,0,0,0}) into
 * menu_state. If the character has no usable inventory slots, return -1
 * (do not open the menu). Pre-disable "Give" (menu_state[1]=1) when there
 * is no adjacent ally tile (fd2_compute_aoe_targets cursor, range 1, kind 3
 * == 0). Render the menu and loop settings-menu input until non-zero; close
 * it, recomposite, and snapshot the cursor world position (target_x/y).
 *
 * On menu cancel (input_result == -1): return -1.
 *
 * Dispatch on data_fd2_ui_menu_cursor_idx:
 *   0 = USE (loops until commit or modal cancel):
 *       Pick a usable inventory slot (modal gate=1). On commit, look up the
 *       item entry; battle_anim_phase = item->area+2; compute the AoE target
 *       set (range=item->cast_range, is_spell = item->use_effect==0x17,
 *       kind=item->player_target_side) and wait for a target
 *       (mode=item->player_target_side). battle_anim_phase=1; compute the
 *       apply AoE (range=item->area, kind=item->player_target_side) into
 *       final_aoe.
 *       If the item is a spellbook (item->use_effect==0x17): require the caster to
 *       be job_id 0x18 (Magician) with mp_max >= 0x14, else target=-1; on
 *       success wait again (mode 6), then stash the cursor as the teleport
 *       destination and pan to the caster (anim_phase 0->1). If target!=-1:
 *       apply the use effect, mark the caster acted, return 1. Otherwise pan
 *       back (anim_phase 0->1) and re-prompt. Modal cancel returns 0.
 *   1 = GIVE: pick a slot (gate=0). Compute adjacent-ally AoE into a 100-byte
 *       malloc buffer, wait (mode 3) for the recipient, find the char under
 *       the cursor, pan back to the origin tile, free the buffer. If a target
 *       was chosen, add this slot's item to the recipient; if the recipient
 *       is full (-1) open their inventory modal to pick a slot to swap (remove
 *       recipient slot + add my item + remove my slot + add the swapped item),
 *       else just remove my slot. Set player_action_result_code = 1.
 *       Always recalc combat stats, return 0.
 *   2 = SORT/EQUIP: fd2_equip_unequip_inventory_menu, return 0.
 *   3 = DROP: pick a slot (gate=0); if confirmed remove it. Recalc, return 0.
 *
 * Returns an enum item_menu_result: ITEM_MENU_USED (turn used), ITEM_MENU_RETRY
 * (the caller opens this menu again), ITEM_MENU_CANCELLED (no items, or Esc).
 *
 * int __cdecl (Ghidra types the return undefined4; the sole caller consumes
 * it as int -1/0/1) with the __CHK(0x94) stack-probe prologue (compiler-
 * injected, omitted under -s). EBX/ESI/EDI/EBP are callee-saved; EBP holds
 * char_idx, ESI/EDI are scratch. EAX-bug notes: every CALL whose EAX is
 * reused below is a genuine return value verified against the disassembly —
 * the modal commit flag (MOV EDI,EAX), the item entry pointer (MOV ESI,EAX),
 * fd2_compute_aoe_targets' count passed straight into the target-input call,
 * the target result (MOV EDI,EAX), the give recipient index (MOV ESI,EAX),
 * the add-item result (CMP EAX,-1), and the swapped item id (MOV EBX,EAX).
 * ---------------------------------------------------------------- */
int fd2_item_command_menu_dispatch(uint32 char_idx)
{
    int32 menu_options[4];
    int32 menu_state[MENU_SLOT_COUNT];
    uint8 target_buf[52];
    runtime_char *rc;
    const item_effect *item_entry;
    uint8 item_id;
    uint8 swapped_item_id;
    uint32 saved_my_slot;
    int32 target_x;
    int32 target_y;
    uint32 final_aoe;
    uint32 give_buf;
    int target_char_idx;
    int input_result;
    int modal_committed;
    int target_result;
    int give_target_result;
    int add_result;

    menu_options[0] = data_fd2_ui_item_command_menu_template[0];
    menu_options[1] = data_fd2_ui_item_command_menu_template[1];
    menu_options[2] = data_fd2_ui_item_command_menu_template[2];
    menu_options[3] = data_fd2_ui_item_command_menu_template[3];

    menu_state[0] = data_fd2_ui_item_command_menu_state_template[0];
    menu_state[1] = data_fd2_ui_item_command_menu_state_template[1];
    menu_state[2] = data_fd2_ui_item_command_menu_state_template[2];
    menu_state[3] = data_fd2_ui_item_command_menu_state_template[3];

    if (fd2_count_occupied_inventory_slots(char_idx) == 0) {
        return ITEM_MENU_CANCELLED;
    }

    if (fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
            data_fd2_battle_cursor_world_y, 0, 1, 1, TEAM_FILTER_PLAYER) == 0) {
        menu_state[1] = 1;
    }
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    fd2_select_first_enabled_menu_slot(menu_state);
    fd2_open_settings_dialog_with_slide(menu_options, menu_state);
    do {
        input_result = fd2_settings_menu_input_step(menu_options, menu_state);
    } while (input_result == MENU_SELECT_PENDING);
    fd2_close_settings_dialog_with_slide(menu_options, menu_state);
    fd2_composite_battle_frame(0);

    target_y = (int32)data_fd2_battle_cursor_world_y;
    target_x = (int32)data_fd2_battle_cursor_world_x;
    if (input_result == MENU_SELECT_CANCELLED) {
        return ITEM_MENU_CANCELLED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        do {
            modal_committed =
                fd2_inventory_selection_modal_dispatch(char_idx, 1);
            if (modal_committed == 0) {
                return ITEM_MENU_RETRY;
            }

            item_id = fd2_get_inventory_slot_item_id(char_idx,
                data_fd2_ui_menu_cursor_idx);
            item_entry = fd2_get_item_effect_entry((int)item_id);
            data_fd2_battle_cursor_overlay_mode = (uint32)item_entry->area + CURSOR_OVERLAY_AREA_0;
            target_result = fd2_wait_for_action_target_input(
                (int)item_entry->player_target_side,
                (uint32)fd2_compute_aoe_targets(
                    data_fd2_battle_cursor_world_x,
                    data_fd2_battle_cursor_world_y, (uint32)target_buf,
                    (uint32)item_entry->cast_range,
                    (uint32)(item_entry->use_effect == USE_EFFECT_TELEPORT),
                    (uint32)item_entry->player_target_side),
                target_buf);
            fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
            final_aoe = (uint32)fd2_compute_aoe_targets(
                data_fd2_battle_cursor_world_x,
                data_fd2_battle_cursor_world_y, (uint32)target_buf,
                (uint32)item_entry->area, 0, (uint32)item_entry->player_target_side);
            fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

            if (item_entry->use_effect == USE_EFFECT_TELEPORT) {
                rc = data_fd2_battle_runtime_char_array_ptr;
                if (rc[char_idx].char_id != CHAR_SYLPHA
                    || rc[char_idx].mp_max < (int)TELEPORT_STAFF_MIN_MP_MAX) {
                    target_result = TARGET_RESULT_CANCELLED;
                }
                if (target_result != TARGET_RESULT_CANCELLED) {
                    target_result = fd2_wait_for_action_target_input(
                        TARGET_SELECT_TELEPORT_DEST, (uint32)target_buf[0], (uint8 *)0);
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
                    data_fd2_ui_menu_cursor_idx, final_aoe,
                    (uint32)target_buf);
                fd2_mark_char_acted_this_turn(char_idx);
                return ITEM_MENU_USED;
            }

            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
            fd2_pan_cursor_to_char(char_idx);
            data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
        } while (1);
    }

    if (data_fd2_ui_menu_cursor_idx != MENU_SLOT_LEFT) {
        if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
            fd2_equip_unequip_inventory_menu(char_idx);
            return ITEM_MENU_RETRY;
        }
        if (fd2_inventory_selection_modal_dispatch(char_idx, 0) != 0) {
            fd2_remove_inventory_slot_at(char_idx,
                data_fd2_ui_menu_cursor_idx);
        }
        fd2_recalculate_combat_stats(char_idx);
        return ITEM_MENU_RETRY;
    }

    if (fd2_inventory_selection_modal_dispatch(char_idx, 0) != 0) {
        give_buf = (uint32)malloc(TARGET_CANDIDATE_BUFFER_SIZE);
        give_target_result = fd2_wait_for_action_target_input(TEAM_FILTER_PLAYER,
            (uint32)fd2_compute_aoe_targets(data_fd2_battle_cursor_world_x,
                data_fd2_battle_cursor_world_y, give_buf, 1, 1, TEAM_FILTER_PLAYER),
            (uint8 *)give_buf);
        target_char_idx = fd2_find_char_at_cursor_pos();
        fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
        fd2_pan_cursor_to_tile_animated(target_x, target_y);
        free((void *)give_buf);

        if (give_target_result != TARGET_RESULT_CANCELLED) {
            item_id = fd2_get_inventory_slot_item_id(char_idx,
                data_fd2_ui_menu_cursor_idx);
            add_result = fd2_add_item_to_inventory(target_char_idx,
                (uint32)item_id);
            if (add_result == INVENTORY_ADD_FULL) {
                saved_my_slot = data_fd2_ui_menu_cursor_idx;
                if (fd2_inventory_selection_modal_dispatch(target_char_idx, 0)
                        == 0) {
                    goto recalc_and_exit;
                }
                swapped_item_id = fd2_get_inventory_slot_item_id(
                    target_char_idx, data_fd2_ui_menu_cursor_idx);
                fd2_remove_inventory_slot_at(target_char_idx,
                    data_fd2_ui_menu_cursor_idx);
                fd2_add_item_to_inventory(target_char_idx, (uint32)item_id);
                fd2_remove_inventory_slot_at(char_idx, saved_my_slot);
                fd2_add_item_to_inventory(char_idx, (uint32)swapped_item_id);
            }
            else {
                fd2_remove_inventory_slot_at(char_idx,
                    data_fd2_ui_menu_cursor_idx);
            }
            data_fd2_battle_player_action_result_code = 1;
        }
    }
recalc_and_exit:
    fd2_recalculate_combat_stats(char_idx);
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
int fd2_inventory_grid_input_step(uint32 char_idx, uint32 usable_only)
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
 * STATUS_SLIDE_FRAME_COUNT - 1, without the sounds of
 * fd2_close_status_screen_with_slide_out), the screen is restored from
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
            (int)data_fd2_ui_slide_bg_snapshot_buf_ptr);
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
 * Mark inventory slot `slot_idx` of runtime_char[char_idx] as equipped,
 * first auto-unequipping any same-category item already equipped. This
 * enforces the "one weapon + one spellbook" rule (at most one equipped
 * item per category).
 *
 * Each slot is 2 bytes (inventory_slots[i*2]=flag, [i*2+1]=item_id);
 * there are 8 slots (indices 0..7). Flag bit 0x40 = equipped.
 *
 * The category split point is item_id 0x80 (see assets/items.md):
 *   0x00..0x7F = weapons/armor/items (physical),
 *   0x80..0xD6 = spellbooks/spells (magical).
 * Two items are "same category" iff both < 0x80 or both >= 0x80.
 *
 * Algorithm:
 *   item_id = fd2_get_inventory_slot_item_id(char_idx, slot_idx)
 *   for each of the 8 slots: if it is equipped (flag & 0x40) and holds a
 *     same-category item, clear its flag (unequip).
 *   then mark slot_idx as equipped (flag = 0x40).
 *
 * Callers: fd2_equip_unequip_inventory_menu, fd2_run_buy_item_menu.
 *
 * void __cdecl with the __CHK(0x14) stack-probe prologue (compiler-
 * injected, omitted under -s). EBX holds the chosen item_id (callee-
 * saved); ESI is the runtime_char base pointer; the trailing POP ESI /
 * POP EBX / RET is the shared epilogue.
 * ---------------------------------------------------------------- */
void fd2_equip_item_in_slot(uint32 char_idx, uint32 slot_idx)
{
    runtime_char *rc;
    uint8 item_id;
    uint32 scan_iter;

    rc = data_fd2_battle_runtime_char_array_ptr;
    item_id = fd2_get_inventory_slot_item_id(char_idx, slot_idx);

    for (scan_iter = 0; (int)scan_iter < (int)INVENTORY_SLOT_COUNT; scan_iter++) {
        if ((rc[char_idx].inventory[scan_iter].flags & SLOT_EQUIPPED) != 0
            && ((item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM
                 && rc[char_idx].inventory[scan_iter].item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM)
                || (item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM
                    && rc[char_idx].inventory[scan_iter].item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM))) {
            rc[char_idx].inventory[scan_iter].flags = 0;
        }
    }

    rc[char_idx].inventory[slot_idx].flags = SLOT_EQUIPPED;
}

/* ----------------------------------------------------------------
 * fd2_give_item_to_first_player_char @ 0x1C220  (2 callers)
 *
 * Give item_id to the first player-side character (team == 2) whose
 * inventory still has a free slot. Scans runtime_char[0 ..
 * party_member_count-1] in order; for each player character it tries
 * fd2_add_item_to_inventory(char_idx, item_id), and stops as soon as
 * one succeeds (return value != -1). If every player character's
 * backpack is full, the function returns silently (item lost).
 *
 * team encoding: 0 = enemy, 1 = neutral NPC, 2 = player.
 * fd2_add_item_to_inventory returns -1 = backpack full, 1 = added.
 *
 * Callers: fd2_chapter_02_end (story gift), fd2_chapter_21_end
 * (Sky Key hidden-stage key).
 *
 * void __cdecl with the __CHK(0x14) stack-probe prologue (compiler-
 * injected, not part of the source). EBX is the loop counter / char
 * index (callee-saved), ESI holds item_id; the trailing POP ESI /
 * POP EBX / RET is the shared epilogue. The CMP EAX,-1 after the
 * fd2_add_item_to_inventory CALL is a genuine return-value test.
 * ---------------------------------------------------------------- */
void fd2_give_item_to_first_player_char(uint32 item_id)
{
    runtime_char *rc;
    uint32 char_idx;

    rc = data_fd2_battle_runtime_char_array_ptr;
    for (char_idx = 0;
         (int)char_idx < (int)data_fd2_battle_runtime_char_count;
         char_idx++) {
        if (rc[char_idx].team == TEAM_PLAYER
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
 * status screen, then reloads the DATO.DAT portrait sheet (which the
 * status screen overwrote) before looping again. Loops until Esc.
 *
 * Called from the chapter-intro menus (option 0 = 状態).
 *
 * void __cdecl with the __CHK(0x1c) stack-probe prologue (compiler-
 * injected, not part of the source). EBX and ESI both hold the
 * roster-select return value; EBX gates the in-body break and ESI the
 * loop-back test — both compare against -1, so the trailing
 * "while (sel != -1)" is the same value already broken on, i.e. an
 * infinite loop with an Esc break. EDI saves dialog_portrait_mode
 * across the status submenu; it is restored only on the non-Esc path.
 * The CALL fd2_load_dat_resource return value is stored back into
 * data_fd2_portrait_sprite_buf_ptr (genuine return use).
 * ---------------------------------------------------------------- */
void fd2_run_status_screen_member_menu(void)
{
    int sel;
    uint32 saved_portrait_mode;

    data_fd2_ui_menu_list_item_count = data_fd2_shared_menu_party_member_count;
    for (;;) {
        sel = fd2_party_roster_single_select_loop();
        fd2_close_intro_dialog_with_slide_out();
        saved_portrait_mode = data_fd2_dialog_active_portrait_blit_offset;
        if (sel == MENU_SELECT_CANCELLED) {
            break;
        }
        fd2_open_char_status_screen(data_fd2_ui_menu_cursor_idx);
        data_fd2_dialog_active_portrait_blit_offset = saved_portrait_mode;
        data_fd2_portrait_sprite_buf_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_dato_dat,
            (uint32)data_fd2_portrait_sprite_buf_ptr,
            (uint32)data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]);
    }
}

/* ----------------------------------------------------------------
 * fd2_find_inventory_slot_with_item @ 0x31860  (5 callers)
 *
 * Search runtime_char[char_idx]'s inventory for a slot holding item_id.
 * Iterates over the per-char usable slot count returned by
 * fd2_count_occupied_inventory_slots(char_idx); for each slot it reads the
 * slot's item id via fd2_get_inventory_slot_item_id(char_idx, slot) and
 * returns the first slot index whose item id equals item_id. Returns -1
 * when the usable count is 0 or no slot matches.
 *
 * Used to detect whether a char carries a specific key item (promotion
 * key, plot item, the Sword that triggers the Lord-class path).
 *
 * Callers: fd2_run_class_promotion_menu_main,
 * fd2_build_promotion_candidates_with_targets, fd2_any_char_has_item,
 * fd2_chapter_21_end, fd2_chapter_event_handler_3d__ch26_wode_recruit.
 *
 * int __cdecl with the __CHK(0x1c) stack-probe prologue (compiler-
 * injected, not part of the source). fd2_get_inventory_slot_item_id
 * returns a zero-extended byte (MOVZX), so the full-EAX compare in the
 * asm is exactly a byte == item_id test.
 * ---------------------------------------------------------------- */
int fd2_find_inventory_slot_with_item(uint32 char_idx, uint32 item_id)
{
    int slot_count;
    uint32 slot_iter;

    slot_count = fd2_count_occupied_inventory_slots(char_idx);
    if (slot_count != 0) {
        for (slot_iter = 0; (int)slot_iter < slot_count; slot_iter++) {
            if (fd2_get_inventory_slot_item_id(char_idx, slot_iter) == item_id) {
                return (int)slot_iter;
            }
        }
    }
    return INVENTORY_SLOT_NOT_FOUND;
}

/* ---- battle teleport-spell destination ----
 * Written (= cursor_world_x/y) by fd2_item_command_menu_dispatch (0x1BE06,
 * 0x1BE10) and fd2_spell_selection_menu_main (0x1D250, 0x1D25A), read only by
 * fd2_cast_spell_17_teleport (0x2220F-0x22235). The enemy AI reaches the spell
 * handlers by spell id without going through either writer (0x1541F), so the
 * image values are what a teleport cast before any player teleport reads:
 * 0x12 in both (bytes at 0x51CF9: 12 00 00 00 12 00 00 00). */
uint32 data_fd2_battle_teleport_dest_world_x = 0x12;
uint32 data_fd2_battle_teleport_dest_world_y = 0x12;

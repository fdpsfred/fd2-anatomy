/*
 * menucfg.c — Game options / settings menu loop
 */

#include "fd2.h"
#include <stdlib.h>

/* ----------------------------------------------------------------
 * fd2_game_options_menu_loop @ 0x1728C  (1 caller: fd2_field_command_menu_loop)
 *
 * Game options menu: a four-slot cross dialog whose slots toggle background
 * music (up), sound effects (left), game speed (right) and the terrain info
 * panel (down).
 *
 * Each slot shows one sprite group of the menu dialog sprite sheet; the
 * sprite of a slot is group * 3 + disabled * 2. sprite_groups and
 * slot_disabled start from the 16-byte templates at 0x51EAF and 0x53F02
 * (copied with REP MOVSD). No option is ever disabled here, and every pass
 * of the loop recomputes all four groups from the current toggles before
 * the dialog opens (the next group shows the other state), so the copied
 * sprite groups are never read.
 *
 * Every pass opens the dialog with its slide-in animation, polls
 * fd2_settings_menu_input_step until the player confirms or cancels, and
 * closes it again. Cancel returns; confirm toggles the option under the
 * cursor and shows the dialog again. Turning background music on or off
 * fades the BGM sequence to full volume or to silence over 1000 ms.
 *
 * void __cdecl with the __CHK(0x3c) stack-probe prologue. The original
 * returns through the shared epilogue of fd2_field_command_menu_loop
 * (JZ 0x16FDD at 0x17355).
 * ---------------------------------------------------------------- */
void fd2_game_options_menu_loop(void)
{
    int32 sprite_groups[MENU_SLOT_COUNT] = {
        OPTIONS_SPRITE_GROUP_BGM_ON, OPTIONS_SPRITE_GROUP_SFX_ON,
        OPTIONS_SPRITE_GROUP_SPEED_NORMAL, OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON
    };
    int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
    int input_result;
    int bgm_group;

    data_fd2_ui_menu_cursor_idx = 0;

    while (1) {
        /* Through a local, as the original keeps every group in EAX
         * (0x172C4-0x172D6); written straight into the array it lands in EBX. */
        bgm_group = OPTIONS_SPRITE_GROUP_BGM_ON
            + (data_fd2_audio_bgm_enabled_flag == 0);
        sprite_groups[MENU_SLOT_UP] = bgm_group;
        sprite_groups[MENU_SLOT_LEFT] = OPTIONS_SPRITE_GROUP_SFX_ON
            + (data_fd2_audio_sfx_enabled_flag == 0);
        sprite_groups[MENU_SLOT_RIGHT] = OPTIONS_SPRITE_GROUP_SPEED_NORMAL
            + (data_fd2_ui_game_speed_flag != 0);
        sprite_groups[MENU_SLOT_DOWN] = OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON
            + (data_fd2_ui_terrain_hud_user_enabled == 0);

        fd2_open_settings_dialog_with_slide(sprite_groups, slot_disabled);
        do {
            input_result = fd2_settings_menu_input_step(sprite_groups,
                slot_disabled);
        } while (input_result == MENU_SELECT_PENDING);
        fd2_close_settings_dialog_with_slide(sprite_groups, slot_disabled);

        if (input_result == MENU_SELECT_CANCELLED) {
            return;
        }

        if (data_fd2_ui_menu_cursor_idx == 0) {
            data_fd2_audio_bgm_enabled_flag = !data_fd2_audio_bgm_enabled_flag;
            /* Two calls, as the original pushes the zero flag for the
             * silent volume and 0x7F on the other path (0x17376-0x1739A). */
            if (data_fd2_audio_bgm_enabled_flag == 0) {
                AIL_set_sequence_volume(data_fd2_audio_bgm_sequence_handle,
                    0, 1000);
            } else {
                AIL_set_sequence_volume(data_fd2_audio_bgm_sequence_handle,
                    BGM_VOLUME_FULL, 1000);
            }
        } else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
            data_fd2_ui_game_speed_flag ^= 1;
        } else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_DOWN) {
            data_fd2_ui_terrain_hud_user_enabled ^= 1;
        } else if (data_fd2_audio_sfx_enabled_flag) { /* CMP byte, 0 @ 0x173C6 */
            data_fd2_audio_sfx_enabled_flag = 0;
        } else {
            data_fd2_audio_sfx_enabled_flag = 1;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_open_settings_dialog_with_slide @ 0x1741C  (5 callers:
 *   fd2_field_command_menu_loop, fd2_field_menu_status_save_load_quit_dispatch,
 *   fd2_game_options_menu_loop, fd2_item_command_menu_dispatch,
 *   fd2_player_inline_action_menu_dispatch)
 *
 * Open a cross menu: play the menu sound, compose the battlefield view
 * (tiles, units and the terrain info panel) in the work area, back up the
 * area of the menu and slide its four option sprites away from the cursor
 * tile in 4 frames. The counterpart of fd2_close_settings_dialog_with_slide.
 *
 * All four slots (enum menu_slot) start at the same offset, 2 rows below the
 * top left pixel of the cursor tile. Every frame first moves the up and down
 * sprites 5 rows and the left and right sprites 6 pixels outwards, so the
 * starting position itself is not drawn. It then restores the area of the
 * menu in the work area from the backup, draws the four sprites, draws the
 * unit standing on the cursor tile, if any, again over them and copies the
 * battlefield view to the screen. The frames are not timed: nothing waits
 * between them.
 *
 * In the last frame the left and right sprites are at their offsets in the
 * open menu (enum settings_dialog_corner_offset), but the up and down
 * sprites are still 2 rows closer to the tile (-0x2010 and 0x2730). They
 * reach their places when fd2_repaint_settings_dialog_borders draws the menu.
 *
 * sprite_groups and disabled_flags are the int32[MENU_SLOT_COUNT] arrays of
 * the cross menu; they are only read. The sprite number in the menu dialog
 * sprite sheet is sprite_groups[slot] * 3 + disabled_flags[slot] * 2: a group
 * holds three sprites, the enabled option first and the disabled option third.
 *
 * void __cdecl with the __CHK(0x44) stack-probe prologue; it ends in the
 * epilogue shared with other functions at 0x13FCC.
 * ---------------------------------------------------------------- */
void fd2_open_settings_dialog_with_slide(int32 *sprite_groups, int32 *disabled_flags)
{
    int32 slot_offsets[MENU_SLOT_COUNT];
    int cursor_char_idx;
    uint32 cursor_tile;
    int frame;
    int slot;
    int sprite;
    uint32 sprite_addr;

    cursor_char_idx = fd2_find_char_at_cursor_pos();

    /* Top left pixel of the cursor tile in the work area. Pointer arithmetic
     * gives the order of the original (0x1743A-0x1746A). */
    cursor_tile = (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
        data_fd2_battle_cursor_screen_x * (int)TILE_SIZE +
        data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH));

    slot_offsets[MENU_SLOT_UP]    = 2 * WORK_AREA_PITCH;
    slot_offsets[MENU_SLOT_LEFT]  = 2 * WORK_AREA_PITCH;
    slot_offsets[MENU_SLOT_RIGHT] = 2 * WORK_AREA_PITCH;
    slot_offsets[MENU_SLOT_DOWN]  = 2 * WORK_AREA_PITCH;

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
        COMMON_SFX_SETTINGS_DIALOG, 1);
    fd2_tick_chapter_palette_animation();

    fd2_composite_battle_tile_map(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);
    fd2_composite_all_chars_overlay();
    fd2_render_terrain_info_hud_panel(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH);
    fd2_backup_dialog_area_to_buffer();

    for (frame = 0; frame < 4; frame++) {
        slot_offsets[MENU_SLOT_UP]    -= 5 * WORK_AREA_PITCH;
        slot_offsets[MENU_SLOT_LEFT]  -= 6;
        slot_offsets[MENU_SLOT_RIGHT] += 6;
        slot_offsets[MENU_SLOT_DOWN]  += 5 * WORK_AREA_PITCH;

        fd2_restore_dialog_area_from_buffer();

        for (slot = 0; slot < (int)MENU_SLOT_COUNT; slot++) {
            sprite = sprite_groups[slot] * 3 + disabled_flags[slot] * 2;
            /* The sprite sheet starts with a table of dword offsets of its
             * sprites from the start of the sheet. Two statements, as the
             * original reads the offset and then adds the start of the sheet
             * to it (0x17519-0x1751C). */
            sprite_addr = *(int32 *)(data_fd2_menu_dialog_box_sprite_sheet_ptr +
                sprite * (int)sizeof(int32));
            sprite_addr += (uint32)data_fd2_menu_dialog_box_sprite_sheet_ptr;
            fd2_blit_sprite_with_stride_setup(cursor_tile + slot_offsets[slot],
                sprite_addr, WORK_AREA_PITCH);
        }

        if (cursor_char_idx != CHAR_IDX_NONE) {
            fd2_paint_char_sprite_at_world_pos(cursor_char_idx);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    }
}

/* ----------------------------------------------------------------
 * fd2_close_settings_dialog_with_slide @ 0x176B4  (5 callers:
 *   fd2_field_command_menu_loop, fd2_field_menu_status_save_load_quit_dispatch,
 *   fd2_game_options_menu_loop, fd2_item_command_menu_dispatch,
 *   fd2_player_inline_action_menu_dispatch)
 *
 * Close a cross menu: play the menu sound and slide its four option sprites
 * towards the cursor tile in 4 frames. The counterpart of
 * fd2_open_settings_dialog_with_slide.
 *
 * Each slot (enum menu_slot) starts at its offset in the open menu (enum
 * settings_dialog_corner_offset, from the top left pixel of the cursor tile).
 * Every frame first moves the up and down sprites 5 rows and the left and
 * right sprites 6 pixels inwards, so the starting position itself is not
 * drawn. It then restores the area of the menu in the work area from the
 * backup taken by the open slide, draws the four sprites, draws the unit
 * standing on the cursor tile, if any, again over them and copies the
 * battlefield view to the screen. The frames are not timed: nothing waits
 * between them.
 *
 * After the last frame the area is restored once more, in the work area
 * only: the screen keeps the last frame until the caller draws again. Keys
 * pressed in the meantime are discarded.
 *
 * sprite_groups and disabled_flags are the int32[MENU_SLOT_COUNT] arrays of
 * the cross menu; they are only read. The sprite number in the menu dialog
 * sprite sheet is sprite_groups[slot] * 3 + disabled_flags[slot] * 2: a group
 * holds three sprites, the enabled option first and the disabled option third.
 *
 * void __cdecl with the __CHK(0x44) stack-probe prologue; it ends in the
 * epilogue shared with other functions at 0x13FCC.
 * ---------------------------------------------------------------- */
void fd2_close_settings_dialog_with_slide(int32 *sprite_groups, int32 *disabled_flags)
{
    int32 slot_offsets[MENU_SLOT_COUNT];
    int cursor_char_idx;
    uint32 cursor_tile;
    int frame;
    int slot;
    int sprite;
    uint32 sprite_addr;

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
        COMMON_SFX_SETTINGS_DIALOG, 1);
    cursor_char_idx = fd2_find_char_at_cursor_pos();

    /* Top left pixel of the cursor tile in the work area. Pointer arithmetic
     * gives the order of the original (0x176E4-0x17713); additions on
     * uint32 do not. */
    cursor_tile = (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
        data_fd2_battle_cursor_screen_x * (int)TILE_SIZE +
        data_fd2_battle_cursor_screen_y * (int)(TILE_SIZE * WORK_AREA_PITCH));

    slot_offsets[MENU_SLOT_UP]    = SETTINGS_CORNER_OFFSET_UP;
    slot_offsets[MENU_SLOT_LEFT]  = SETTINGS_CORNER_OFFSET_LEFT;
    slot_offsets[MENU_SLOT_RIGHT] = SETTINGS_CORNER_OFFSET_RIGHT;
    slot_offsets[MENU_SLOT_DOWN]  = SETTINGS_CORNER_OFFSET_DOWN;

    for (frame = 0; frame < 4; frame++) {
        slot_offsets[MENU_SLOT_UP]    += 5 * WORK_AREA_PITCH;
        slot_offsets[MENU_SLOT_LEFT]  += 6;
        slot_offsets[MENU_SLOT_RIGHT] -= 6;
        slot_offsets[MENU_SLOT_DOWN]  -= 5 * WORK_AREA_PITCH;

        fd2_restore_dialog_area_from_buffer();

        for (slot = 0; slot < (int)MENU_SLOT_COUNT; slot++) {
            sprite = sprite_groups[slot] * 3 + disabled_flags[slot] * 2;
            /* The sprite sheet starts with a table of dword offsets of its
             * sprites from the start of the sheet. Two statements, as the
             * original reads the offset and then adds the start of the sheet
             * to it (0x17761-0x17764). */
            sprite_addr = *(int32 *)(data_fd2_menu_dialog_box_sprite_sheet_ptr +
                sprite * (int)sizeof(int32));
            sprite_addr += (uint32)data_fd2_menu_dialog_box_sprite_sheet_ptr;
            fd2_blit_sprite_with_stride_setup(cursor_tile + slot_offsets[slot],
                sprite_addr, WORK_AREA_PITCH);
        }

        if (cursor_char_idx != CHAR_IDX_NONE) {
            fd2_paint_char_sprite_at_world_pos(cursor_char_idx);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    }

    fd2_restore_dialog_area_from_buffer();
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_select_first_enabled_menu_slot @ 0x173E7
 *
 * Put the cross-menu cursor on the first slot that can be chosen.
 *
 * menu_state is the slot-disable array of a cross menu:
 * MENU_SLOT_COUNT int32 entries in enum menu_slot order, zero for a
 * slot that can be chosen and non-zero for a disabled one. It is only
 * read. data_fd2_ui_menu_cursor_idx is set to the lowest slot number
 * whose entry is zero; when all four entries are non-zero it is left
 * at MENU_SLOT_COUNT, which is not a slot. The cursor is advanced in
 * the global itself, so it is written once for every slot passed.
 * Nothing is returned.
 *
 * Called before a cross menu is opened, after the caller has disabled
 * the options that cannot be carried out:
 * fd2_player_inline_action_menu_dispatch (twice) and
 * fd2_item_command_menu_dispatch.
 * ---------------------------------------------------------------- */
void fd2_select_first_enabled_menu_slot(int32 *menu_state)
{
    /* A signed comparison of the int32 cursor (JGE at 0x1740E). */
    for (data_fd2_ui_menu_cursor_idx = 0;
         data_fd2_ui_menu_cursor_idx < MENU_SLOT_COUNT;
         data_fd2_ui_menu_cursor_idx++) {
        if (menu_state[data_fd2_ui_menu_cursor_idx] == 0) {
            break;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_settings_menu_input_step @ 0x177FC  (5 callers:
 *   fd2_field_command_menu_loop, fd2_field_menu_status_save_load_quit_dispatch,
 *   fd2_game_options_menu_loop, fd2_item_command_menu_dispatch,
 *   fd2_player_inline_action_menu_dispatch)
 *
 * Handle one key press of an open cross menu (four option sprites around
 * the cursor tile, one per enum menu_slot). The callers call it until the
 * result is not MENU_SELECT_PENDING.
 *
 * Waits for a key with fd2_wait_input_with_dialog_repaint, which keeps the
 * battlefield and the menu drawn while it waits and folds Delete into Esc
 * and Insert and keypad Enter into Enter. Then:
 *  - Esc returns MENU_SELECT_CANCELLED;
 *  - Space or Enter returns MENU_SELECT_CONFIRMED; the chosen slot is the
 *    one in data_fd2_ui_menu_cursor_idx;
 *  - an arrow key moves the menu cursor to the slot in that direction
 *    (data_fd2_ui_menu_cursor_idx = MENU_SLOT_UP / LEFT / RIGHT / DOWN)
 *    unless that slot is disabled, and returns MENU_SELECT_PENDING;
 *  - any other key returns MENU_SELECT_PENDING.
 *
 * sprite_groups and disabled_flags are the int32[MENU_SLOT_COUNT] arrays of
 * the cross menu (option sprite group and disabled flag of each slot; a
 * disabled flag of 0 means the slot can be selected). Both are passed on to
 * fd2_wait_input_with_dialog_repaint for drawing; only disabled_flags is
 * read here.
 *
 * int __cdecl with the __CHK(0x10) stack-probe prologue.
 * ---------------------------------------------------------------- */
int /* enum menu_select_result */ fd2_settings_menu_input_step(int32 *sprite_groups, int32 *disabled_flags)
{
    int scancode;

    scancode = fd2_wait_input_with_dialog_repaint((uint32)sprite_groups,
        (uint32)disabled_flags);

    if (scancode == SCANCODE_ESC) {
        return MENU_SELECT_CANCELLED;
    }
    if (scancode == SCANCODE_SPACE || scancode == SCANCODE_ENTER) {
        return MENU_SELECT_CONFIRMED;
    }

    if (scancode == SCANCODE_UP) {
        if (disabled_flags[MENU_SLOT_UP] == 0) {
            data_fd2_ui_menu_cursor_idx = 0;
        }
    } else if (scancode == SCANCODE_DOWN) {
        if (disabled_flags[MENU_SLOT_DOWN] == 0) {
            data_fd2_ui_menu_cursor_idx = MENU_SLOT_DOWN;
        }
    } else if (scancode == SCANCODE_LEFT) {
        if (disabled_flags[MENU_SLOT_LEFT] == 0) {
            data_fd2_ui_menu_cursor_idx = MENU_SLOT_LEFT;
        }
    } else if (scancode == SCANCODE_RIGHT) {
        if (disabled_flags[MENU_SLOT_RIGHT] == 0) {
            data_fd2_ui_menu_cursor_idx = MENU_SLOT_RIGHT;
        }
    }
    return MENU_SELECT_PENDING;
}

/* ----------------------------------------------------------------
 * fd2_repaint_settings_dialog_borders @ 0x179D5  (1 caller:
 *   fd2_wait_input_with_dialog_repaint)
 *
 * Draw the four option sprites of an open cross menu around the cursor tile.
 * The caller redraws the battlefield view into the work area every frame
 * while it waits for a key, then calls this to put the menu back on top.
 *
 * Each slot (enum menu_slot) has its sprite at a fixed offset from the top
 * left pixel of the cursor tile (enum settings_dialog_corner_offset: above,
 * left of, right of and below the tile). The sprite number in the menu
 * dialog sprite sheet is sprite_groups[slot] * 3 + disabled_flags[slot] * 2:
 * a group holds three sprites, the enabled option first and the disabled
 * option third. The slot under the menu cursor (data_fd2_ui_menu_cursor_idx)
 * adds the blink phase (0 or 1, data_fd2_dialog_blink_phase_oscillator,
 * advanced by the caller), so it alternates between the first two sprites of
 * its group. The unit standing on the cursor tile, if any, is drawn again
 * over the sprites.
 *
 * sprite_groups and disabled_flags are the int32[MENU_SLOT_COUNT] arrays of
 * the cross menu, passed down from fd2_settings_menu_input_step through the
 * caller; a disabled flag of 0 means the slot can be selected.
 *
 * void __cdecl with the __CHK(0x38) stack-probe prologue; it ends in the
 * epilogue shared with other functions at 0x13FCC.
 * ---------------------------------------------------------------- */
void fd2_repaint_settings_dialog_borders(const int32 *sprite_groups,
                                         const int32 *disabled_flags)
{
    int32 slot_offsets[MENU_SLOT_COUNT];
    int cursor_char_idx;
    uint8 *view_origin;
    int cursor_col;
    int cursor_row;
    int slot;
    int sprite;
    uint8 *sprite_data;
    int32 sprite_offset;

    cursor_char_idx = fd2_find_char_at_cursor_pos();

    view_origin = data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET;
    /* Top left pixel of the cursor tile in the view: byte column and pixel row. */
    cursor_col = data_fd2_battle_cursor_screen_x * TILE_SIZE;
    cursor_row = data_fd2_battle_cursor_screen_y * TILE_SIZE;
    slot_offsets[MENU_SLOT_UP]    = SETTINGS_CORNER_OFFSET_UP;
    slot_offsets[MENU_SLOT_LEFT]  = SETTINGS_CORNER_OFFSET_LEFT;
    slot_offsets[MENU_SLOT_RIGHT] = SETTINGS_CORNER_OFFSET_RIGHT;
    slot_offsets[MENU_SLOT_DOWN]  = SETTINGS_CORNER_OFFSET_DOWN;

    for (slot = 0; slot < (int)MENU_SLOT_COUNT; slot++) {
        sprite = sprite_groups[slot] * 3 + disabled_flags[slot] * 2;
        if (slot == data_fd2_ui_menu_cursor_idx) {
            sprite += data_fd2_dialog_blink_phase_oscillator;
        }
        /* The sprite sheet starts with a table of dword offsets of its
         * sprites from the start of the sheet. */
        sprite_data = ((int32 *)data_fd2_menu_dialog_box_sprite_sheet_ptr)[sprite] +
            data_fd2_menu_dialog_box_sprite_sheet_ptr;
        sprite_offset = cursor_col + cursor_row * WORK_AREA_PITCH + slot_offsets[slot];
        fd2_blit_sprite_with_stride_setup((uint32)(view_origin + sprite_offset),
            (uint32)sprite_data, WORK_AREA_PITCH);
    }

    if (cursor_char_idx != CHAR_IDX_NONE) {
        fd2_paint_char_sprite_at_world_pos(cursor_char_idx);
    }
}

/* ----------------------------------------------------------------
 * fd2_maybe_load_speed_mode_sfx_bank @ 0x1A7BD  (1 caller:
 *   fd2_run_full_turn_cycle)
 *
 * Loads the fast-mode attack-hit SFX bank before an AI team's turn.
 *
 * When data_fd2_ui_game_speed_flag is non-zero (fast mode, toggled in the
 * game options menu), loads FDOTHER.DAT resource
 * FDOTHER_SPEED_MODE_HIT_SFX_BANK into a new buffer and stores it in
 * data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr. Nothing is freed
 * first (second argument 0). fd2_animate_attack_hit_sequence plays its hit
 * sounds from this bank. When the flag is zero nothing happens and the
 * pointer keeps its previous value.
 *
 * The only caller is fd2_run_full_turn_cycle, before the NPC turn and
 * before the ENEMY turn; fd2_maybe_free_speed_mode_sfx_bank frees the
 * bank after each of those turns.
 *
 * No parameters, no return value.
 * ---------------------------------------------------------------- */
void fd2_maybe_load_speed_mode_sfx_bank(void)
{
    if (data_fd2_ui_game_speed_flag != 0) {
        /* 0x1A7D0: the original clears the pointer before the load
         * overwrites it; the cleared value is never read. */
        data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr = 0;
        data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_SPEED_MODE_HIT_SFX_BANK);
    }
}

/* ----------------------------------------------------------------
 * fd2_maybe_free_speed_mode_sfx_bank @ 0x1A7F1
 *
 * Releases the fast-mode attack-hit SFX bank that
 * fd2_maybe_load_speed_mode_sfx_bank loaded.
 *
 * When data_fd2_ui_game_speed_flag is non-zero (fast mode), the buffer at
 * data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr is passed to free().
 * The flag is read again here rather than remembered from the load, and
 * the pointer is left holding the freed address; the next load overwrites
 * it. When the flag is zero nothing happens.
 *
 * The only caller is fd2_run_full_turn_cycle, from two call sites: after
 * the NPC turn (0x1A4F0) and after the ENEMY turn (0x1A594), each paired
 * with a fd2_maybe_load_speed_mode_sfx_bank call before that turn.
 *
 * In the original, the `CALL free; ADD ESP,4; RET` tail at 0x1A80A is also
 * the tail of fd2_stop_and_free_status_effect_sfx, which pushes its own
 * pointer and jumps there from 0x1D518 (compiler tail merging).
 *
 * No parameters, no return value.
 * ---------------------------------------------------------------- */
void fd2_maybe_free_speed_mode_sfx_bank(void)
{
    if (data_fd2_ui_game_speed_flag != 0) {
        free(data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr);
    }
}

/* ----------------------------------------------------------------
 * data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr @ 0x53B0F  (4 bytes, .object2)
 *
 * Speed-mode attack-hit SFX sample bank pointer (NOT a walk-animation
 * overlay -- the only reader uses it solely as an SFX bank base). Holds
 * FDOTHER.DAT resource index 0x40, the SFX sample bank used for weapon
 * attack-hit sounds while fast/speed mode is on. Sibling of the audio-domain
 * SFX banks (data_fd2_audio_fdother_sfx_bank_buf_ptr = FDOTHER.DAT[0x1F],
 * the default bank loaded at startup); this one is loaded lazily only in
 * fast mode and holds index 0x40 instead.
 *
 * NULL in the initial image (zero-bss); first touched by a write. When fast
 * mode is on, fd2_maybe_load_speed_mode_sfx_bank stores NULL then assigns the
 * fd2_load_dat_resource(FDOTHER.DAT, 0, 0x40) result here;
 * fd2_maybe_free_speed_mode_sfx_bank frees it; fd2_animate_attack_hit_sequence
 * passes it as the sfx_table_base (arg1) to fd2_play_sfx_with_handle. When
 * fast mode is off it stays NULL and is never read. Accessor: MOV dword ptr
 * [0x53B0F] (32-bit), a single pointer-sized SFX-bank handle.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr;

/*
 * menufld.c — Field-map tile interaction handlers (treasure / gold / event tiles)
 *             + the field command-menu Save/Load/Quit dispatcher.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dos.h>
#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_handle_tile_event_interaction @ 0x190AC
 *   (1 caller: fd2_player_inline_action_menu_dispatch @ 0x1908B)
 *
 * Chest / buried-treasure interaction of the unit char_idx on the cursor
 * tile. The tile's tile_attribute.flags must carry a pickup class
 * (TILE_ATTR_PICKUP_MASK) and the tile event number must not be marked
 * taken in data_fd2_field_map_tile_event_consumed_flags_ptr; otherwise the
 * function returns at once.
 *
 * The unit's portrait asks "open the chest?" (TILE_ATTR_PICKUP_CHEST set)
 * or "dig the treasure?". Unless the prompt is confirmed on the yes box,
 * GAME_TEXT_CANCELLED is shown on the second line and nothing changes.
 * Otherwise COMMON_SFX_TREASURE plays and the pickup record of the tile
 * event number (chapter_battle_setup.pickups) decides:
 *   - DROP_ITEM: the item goes into the unit's inventory and the event is
 *     marked taken. With a full inventory the unit may swap one of its items
 *     for it: the swapped-out item then becomes the record's param and the
 *     event stays untaken, so the tile can be opened again; declining or
 *     cancelling the selection puts the item back.
 *   - DROP_GOLD: param is added to data_fd2_shared_party_total_gold and the
 *     event is marked taken. With param 0 the "empty" page is shown and
 *     data_fd2_dialog_last_action_value_param is not written, yet its old
 *     value is still added to the gold (0x19432, 0x194E3).
 *   - any other kind: param indexes data_fd2_chapter_event_handler_table,
 *     whose handler gets char_idx (0x19510); the event is not marked taken
 *     here and the index is not range-checked.
 * Every path that marks the event taken redraws the tile-event animations.
 *
 * char_idx: index into data_fd2_battle_runtime_char_array_ptr.
 * ---------------------------------------------------------------- */
void fd2_handle_tile_event_interaction(uint32 char_idx)
{
    tile_info     cursor_tile;
    int           tile_event;
    uint32        attr_flags;
    runtime_char *ch;
    int           prompt_result;
    uint32        pickup_param;
    int           pickup_kind;
    int           swap_result;
    int           swapped_item_id;

    fd2_read_tile_attribute_at_pos(data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, &cursor_tile);
    /* 0x190D8 MOVSX: the event number is read as a signed word */
    tile_event = (int16)cursor_tile.tile_event;
    attr_flags = cursor_tile.attr.flags;
    if ((attr_flags & TILE_ATTR_PICKUP_MASK) == 0)
        return;
    if (data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] != 0)
        return;

    ch = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    fd2_clear_keyboard_buffer();
    fd2_dialog_open_speaker_portrait(ch->form_id);
    if (attr_flags & TILE_ATTR_PICKUP_CHEST)
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHEST_OPEN_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    else
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_TREASURE_DIG_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);
    prompt_result = fd2_dialog_yes_no_prompt_loop();
    fd2_animate_dialog_page_advance_collapse();

    if (prompt_result == DIALOG_PROMPT_CONFIRMED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
        fd2_play_sfx_sample_from_bank((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
            COMMON_SFX_TREASURE, 1);
        delay(300);
        pickup_param = data_fd2_tile_event_data_table_ptr->pickups[tile_event].param;
        pickup_kind = data_fd2_tile_event_data_table_ptr->pickups[tile_event].kind;
        if (pickup_kind == DROP_ITEM) {
            data_fd2_dialog_last_action_text_id_param = pickup_param + GAME_TEXT_ITEM_NAME_BASE;
            if (attr_flags & TILE_ATTR_PICKUP_CHEST)
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHEST_ITEM_FOUND,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                    DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            else
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_TREASURE_ITEM_FOUND,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                    DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            if (fd2_add_item_to_inventory(char_idx, pickup_param) != INVENTORY_ADD_FULL) {
                data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] = 1;
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_battle_dialog_with_slide_out();
                fd2_tick_tile_event_animations();
            } else {
                /* inventory full: offer to swap an item for it */
                fd2_paint_portrait_to_dialog_area(0);
                fd2_wait_for_input_dialog_with_blink(0);
                fd2_close_battle_dialog_with_slide_out();
                delay(100);
                fd2_dialog_open_speaker_portrait(ch->form_id);
                fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_BAG_FULL_SWAP_PROMPT,
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                    DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                fd2_paint_portrait_to_dialog_area(0);
                prompt_result = fd2_dialog_yes_no_prompt_loop();
                fd2_animate_dialog_page_advance_collapse();
                if (prompt_result == DIALOG_PROMPT_CONFIRMED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
                    fd2_close_battle_dialog_with_slide_out();
                    swap_result = fd2_inventory_selection_modal_dispatch(char_idx, 0);
                    if (swap_result != 0) {
                        swapped_item_id = fd2_get_inventory_slot_item_id(char_idx,
                            data_fd2_ui_menu_cursor_idx);
                        fd2_remove_inventory_slot_at(char_idx, data_fd2_ui_menu_cursor_idx);
                        fd2_add_item_to_inventory(char_idx, pickup_param);
                        /* the swapped-out item stays in the chest; the event is not marked taken */
                        data_fd2_tile_event_data_table_ptr->pickups[tile_event].param = swapped_item_id;
                        delay(100);
                        fd2_dialog_open_speaker_portrait(ch->form_id);
                        data_fd2_dialog_drop_swap_text_id_param = swapped_item_id + GAME_TEXT_ITEM_NAME_BASE;
                        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ITEM_SWAPPED,
                            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                        fd2_paint_portrait_to_dialog_area(0);
                        fd2_wait_for_input_dialog_with_blink(0);
                        fd2_close_battle_dialog_with_slide_out();
                    } else {
                        delay(100);
                        fd2_dialog_open_speaker_portrait(ch->form_id);
                        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ITEM_PUT_BACK,
                            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                        delay(200);
                        fd2_close_battle_dialog_with_slide_out();
                    }
                } else {
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ITEM_PUT_BACK,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                    delay(200);
                    fd2_close_battle_dialog_with_slide_out();
                }
            }
        } else if (pickup_kind == DROP_GOLD) {
            if (pickup_param == 0) {
                if (attr_flags & TILE_ATTR_PICKUP_CHEST)
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHEST_EMPTY,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                else
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_TREASURE_EMPTY,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            } else {
                data_fd2_dialog_last_action_value_param = pickup_param;
                if (attr_flags & TILE_ATTR_PICKUP_CHEST)
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CHEST_GOLD_FOUND,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
                else
                    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_TREASURE_GOLD_FOUND,
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            }
            fd2_paint_portrait_to_dialog_area(0);
            fd2_wait_for_input_dialog_with_blink(0);
            fd2_close_battle_dialog_with_slide_out();
            /* with param 0 this adds the value left by an earlier pickup or drop */
            data_fd2_shared_party_total_gold += data_fd2_dialog_last_action_value_param;
            data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] = 1;
            fd2_tick_tile_event_animations();
        } else {
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            data_fd2_chapter_event_handler_table[pickup_param](char_idx);
        }
    } else {
        delay(100);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CANCELLED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
    }
}

/* ----------------------------------------------------------------
 * fd2_field_menu_status_save_load_quit_dispatch @ 0x19DF7
 *   (1 caller: fd2_field_command_menu_loop, cursor-0 branch @ 0x16FED)
 *
 * Field command-menu sub-dispatcher: pops up a 4-option cross-shape window
 * (Status / Save / Load / Quit) and dispatches the chosen option.
 *
 * Setup:
 *   menu_options[0..3] = data_fd2_ui_field_status_save_load_quit_menu_template (0x51EF5)
 *   menu_state[0..3]   = data_fd2_ui_save_load_menu_state_template    (0x53F22, all 0)
 *   Probe FD2.SAV ("rb"): if it does NOT open, gray the Load option
 *     (menu_state[2] = 1); if it does open, malloc+fread+free (probe only).
 *   Scan the party: any char with (flags & 1)==0 && (flags & 0x80)!=0 grays
 *     the Save option (menu_state[1] = 1) — a unit acted but is still alive,
 *     so the field turn is mid-flight and saving is disallowed.
 *   Open the slide-in dialog, poll fd2_settings_menu_input_step until non-zero,
 *     close the dialog, recomposite. input_result == -1 (Esc) -> return 0.
 *
 * Dispatch on data_fd2_ui_menu_cursor_idx:
 *   0 STATUS: fd2_open_party_status_overview_screen(); return 1.
 *   1 SAVE  : portrait 0x4B, dialog 0x19A prompt, typewriter. On YES
 *             (typewriter==1 && cursor==0): assemble the FD2.SAV snapshot into a
 *             0x59CB buffer (probe-read the old file or stamp empty-slot markers,
 *             then copy live engine state at the fixed offsets), checksum @ +0x59C7,
 *             encrypt, write FD2.SAV ("wb"); dialog 0x19B "saved". On NO or the
 *             gate failing: dialog 0x19C "cancelled". Then return 1.
 *   2 LOAD  : portrait 0x4B, dialog 0x19D prompt, typewriter. On YES: dialog 0x19E
 *             "loading", fade BGM off, fd2_load_save_and_init_engine(); else
 *             dialog 0x19C. Then return 1.
 *   3 QUIT  : portrait 0x4B, dialog 0x19F prompt, typewriter. On YES: dialog 0x1A0
 *             "quitting", fade BGM off, close -> return -1. On NO: dialog 0x19C,
 *             close -> return 1.
 *
 * The body tail-jumps into fd2_field_command_menu_loop's epilogue (JMP 0x16FDD /
 * 0x16FD8); the recovered return values (0 / 1 / -1) are emitted directly.
 *
 * Returns: 0 = Esc-cancelled selection; 1 = Status/Save/Load done OR any
 *          Save/Load/Quit sub-prompt answered NO; -1 = Quit confirmed.
 *
 * int __cdecl with the __CHK(0x54) stack-probe prologue.
 * ---------------------------------------------------------------- */
int /* enum field_command_result */ fd2_field_menu_status_save_load_quit_dispatch(void)
{
    int32   menu_options[4];
    int32   menu_state[MENU_SLOT_COUNT];
    int     input_result;
    int     i;
    FILE   *probe_fp;
    void   *probe_buf;
    uint8  *save_buf;
    FILE   *save_fp;
    int     typewriter_result;
    uint32  checksum;
    uint32  result_text_id;

    menu_options[0] = data_fd2_ui_field_status_save_load_quit_menu_template[0];
    menu_options[1] = data_fd2_ui_field_status_save_load_quit_menu_template[1];
    menu_options[2] = data_fd2_ui_field_status_save_load_quit_menu_template[2];
    menu_options[3] = data_fd2_ui_field_status_save_load_quit_menu_template[3];

    menu_state[0] = data_fd2_ui_save_load_menu_state_template[0];
    menu_state[1] = data_fd2_ui_save_load_menu_state_template[1];
    menu_state[2] = data_fd2_ui_save_load_menu_state_template[2];
    menu_state[3] = data_fd2_ui_save_load_menu_state_template[3];

    probe_fp = fopen("FD2.SAV", "rb");
    if (probe_fp == NULL) {
        menu_state[2] = 1;                  /* no save file -> gray Load */
    } else {
        probe_buf = malloc(SAVE_FILE_SIZE);
        fread(probe_buf, 1, SAVE_FILE_SIZE, probe_fp);
        fclose(probe_fp);
        free(probe_buf);
    }

    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        if ((data_fd2_battle_runtime_char_array_ptr[i].flags & CHARFLAG_DEAD) == 0 &&
            (data_fd2_battle_runtime_char_array_ptr[i].flags & CHARFLAG_ACTED) != 0) {
            menu_state[1] = 1;              /* turn mid-flight -> gray Save */
        }
    }

    fd2_open_settings_dialog_with_slide(menu_options, menu_state);
    do {
        input_result = fd2_settings_menu_input_step(menu_options, menu_state);
    } while (input_result == MENU_SELECT_PENDING);
    fd2_close_settings_dialog_with_slide(menu_options, menu_state);
    fd2_composite_battle_frame(0);

    if (input_result == MENU_SELECT_CANCELLED) {
        return FIELD_COMMAND_REOPEN;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        fd2_open_party_status_overview_screen();
        return FIELD_COMMAND_CLOSED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_LEFT) {
        /* SAVE */
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_BATTLE_SAVE_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        typewriter_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if (typewriter_result != DIALOG_PROMPT_CONFIRMED || data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES) {
            result_text_id = GAME_TEXT_CANCELLED;        /* cancelled */
        } else {
            save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
            probe_fp = fopen("FD2.SAV", "rb");
            if (probe_fp == NULL) {
                save_buf[SAVE_SLOT_AREA_OFFSET + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;   /* empty-slot markers */
                save_buf[SAVE_SLOT_AREA_OFFSET + 1 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
                save_buf[SAVE_SLOT_AREA_OFFSET + 2 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
                save_buf[SAVE_SLOT_AREA_OFFSET + 3 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
            } else {
                fread(save_buf, 1, SAVE_FILE_SIZE, probe_fp);
                fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
                fclose(probe_fp);
            }

            memmove(save_buf,
                (void *)data_fd2_tile_event_data_table_ptr, sizeof(chapter_battle_setup));
            memmove(((save_battle_state *)save_buf)->roster,
                (void *)data_fd2_shared_menu_party_roster_buffer_ptr, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
            memmove(((save_battle_state *)save_buf)->battle_chars,
                (void *)data_fd2_battle_runtime_char_array_ptr,
                data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);
            memmove(((save_battle_state *)save_buf)->tile_event_flags,
                (void *)data_fd2_field_map_tile_event_consumed_flags_ptr, TILE_EVENT_FLAGS_SIZE);

            ((save_battle_state *)save_buf)->scalars.turn_counter = (uint8)data_fd2_battle_turn_counter;
            ((save_battle_state *)save_buf)->scalars.runtime_char_count = (uint8)data_fd2_battle_runtime_char_count;
            ((save_battle_state *)save_buf)->scalars.chapter_id = (uint8)data_fd2_chapter_current_chapter_id;
            ((save_battle_state *)save_buf)->scalars.view_window_origin_x = (uint8)data_fd2_battle_view_window_origin_x;
            ((save_battle_state *)save_buf)->scalars.view_window_origin_y = (uint8)data_fd2_battle_view_window_origin_y;
            ((save_battle_state *)save_buf)->scalars.cursor_world_x = (uint8)data_fd2_battle_cursor_world_x;
            ((save_battle_state *)save_buf)->scalars.cursor_world_y = (uint8)data_fd2_battle_cursor_world_y;
            ((save_battle_state *)save_buf)->scalars.cursor_screen_x = (uint8)data_fd2_battle_cursor_screen_x;
            ((save_battle_state *)save_buf)->scalars.cursor_screen_y = (uint8)data_fd2_battle_cursor_screen_y;
            ((save_battle_state *)save_buf)->scalars.party_member_count = (uint8)data_fd2_shared_menu_party_member_count;
            ((save_battle_state *)save_buf)->scalars.party_gold = data_fd2_shared_party_total_gold;
            ((save_battle_state *)save_buf)->scalars.game_speed_flag = data_fd2_ui_game_speed_flag;
            ((save_battle_state *)save_buf)->scalars.terrain_hud_user_enabled = data_fd2_ui_terrain_hud_user_enabled;
            ((save_battle_state *)save_buf)->scalars.bgm_enabled_flag = data_fd2_audio_bgm_enabled_flag;
            ((save_battle_state *)save_buf)->scalars.sfx_enabled_flag = data_fd2_audio_sfx_enabled_flag;

            save_fp = fopen("FD2.SAV", "wb");
            checksum = fd2_save_compute_checksum((uint32)save_buf, SAVE_FILE_SIZE);
            *(uint32 *)(save_buf + SAVE_FILE_CHECKSUM_OFFSET) = checksum;
            fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
            fwrite(save_buf, 1, SAVE_FILE_SIZE, save_fp);
            fclose(save_fp);
            free(save_buf);
            result_text_id = GAME_TEXT_BATTLE_SAVED;        /* saved */
        }
    } else if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
        /* LOAD */
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_BATTLE_LOAD_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        typewriter_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if (typewriter_result == DIALOG_PROMPT_CONFIRMED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_PLEASE_WAIT,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
            fd2_load_save_and_init_engine();
            fd2_clear_keyboard_buffer();
            return FIELD_COMMAND_CLOSED;
        }
        result_text_id = GAME_TEXT_CANCELLED;            /* cancelled */
    } else {
        /* QUIT */
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        typewriter_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if (typewriter_result == DIALOG_PROMPT_CONFIRMED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_LEAVE_BATTLEFIELD_REPLY,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146),
                SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1);
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            return FIELD_COMMAND_LEAVE_BATTLEFIELD;
        }
        /* QUIT-NO tail-jumps into the caller's shared "cancelled" epilogue
         * (0x1716F): dialog 0x19C, delay, close, return 1 — and, unlike the
         * Save/Load cancel tail, WITHOUT the trailing clear-keyboard call. */
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_CANCELLED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146),
            SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        return FIELD_COMMAND_CLOSED;
    }

    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, result_text_id,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    delay(200);
    fd2_close_battle_dialog_with_slide_out();
    fd2_clear_keyboard_buffer();
    return FIELD_COMMAND_CLOSED;
}

/* ----------------------------------------------------------------
 * fd2_open_tactical_overview_zoom @ 0x2000A  (1 caller: fd2_game_main_loop)
 *
 * TACTICAL OVERVIEW: a smooth-scaling zoom-out battlefield preview
 * centered on the cursor, with every unit drawn as a 1-byte
 * team-tinted square and a separate cursor square.
 *
 * Setup:
 *   Save data_fd2_battle_scene_tile_gfx_ptr, rebuild the tile cache at 24px
 *   (fd2_convert_battle_tiles_to_24px). Copy the 3-entry team-color
 *   base table. Pick zoom_level (4 for short maps <=0x28 tall, else 3)
 *   and scroll_origin (0x280 / 0x380). Compute the fixed-point camera
 *   base/max from the viewport window and map dimensions (16:6 fixed
 *   point: origin*0xC00 + max*0x600; max = dim*0x600). malloc a
 *   0x4000 per-tile sprite-pointer table and fill it with pointers
 *   into the 24px cache (one per (ix,iy) tile, stride 0x40 rows).
 *
 * Intro 7-frame zoom-in (iVar6 = 1..7): interpolate the camera between
 *   base and max by ratio (iVar6+1)/8 (signed div-by-8 truncating toward
 *   zero, exactly what the binary's SHL/SBB/SAR idiom computes), with
 *   scale = scroll_origin*iVar6/7 + 0x80; blit the scaled map then
 *   memmove it to the VGA framebuffer at 0xA0000. Clear keyboard.
 *
 * Display loop (repaint every >=2 BIOS ticks until a key is pressed):
 *   Compute half-extents for centering. For each live party member
 *   (skip dead / portrait 0x79 / archetype 0x0A), draw a square at the
 *   unit's scaled map position with fd2_fill_screen_rect_with_byte, which
 *   fills (zoom_level - 1) x (zoom_level - 1) pixels (3 x 3 or 2 x 2), tinted
 *   team_color[team] + anim_phase. Then draw the cursor square tinted
 *   anim_phase + 0x18. Bounce anim_phase in 0..7 and latch last_tick.
 *
 * On exit: consume the scancode via INT 16h; run a 6-frame zoom-out
 *   (reverse interpolation using ratio (iVar6+1)); free the tile table
 *   and the 24px cache; restore the original data_fd2_battle_scene_tile_gfx_ptr; and
 *   recomposite the battle frame.
 *
 * void __cdecl with the __CHK(0x60) stack-probe prologue (compiler-
 * injected, omitted). The repaint cadence reads the BIOS timer-tick
 * counter at fixed linear 0x46C as a signed word (BIOS_TICK_WORD).
 * ---------------------------------------------------------------- */
void fd2_open_tactical_overview_zoom(void)
{
    int32   team_color_table[3];
    uint8   attr_buf[20];
    uint32  saved_tile_cache;
    uint32  zoom_level;
    uint32  scroll_origin;
    int     anim_phase;
    int     anim_dir;
    uint32  src_cx_fp_base;
    uint32  src_cy_fp_base;
    int     src_cx_fp_max;
    int     src_cy_fp;
    uint32 *tile_data_table;
    int     ix;
    int     iy;
    int     frame;
    int     ratio;
    int     last_tick;
    int     half_w;
    int     half_h;
    int     i;
    runtime_char *rt;

    zoom_level = TACTICAL_OVERVIEW_TILE_PIXELS;
    team_color_table[0] = data_fd2_ui_tactical_overview_team_colors_table[0];
    team_color_table[1] = data_fd2_ui_tactical_overview_team_colors_table[1];
    team_color_table[2] = data_fd2_ui_tactical_overview_team_colors_table[2];
    scroll_origin = TACTICAL_OVERVIEW_ZOOM_STEP_RANGE;
    anim_phase = TACTICAL_OVERVIEW_COLOR_PHASE_MAX;
    anim_dir = -1;
    saved_tile_cache = (uint32)data_fd2_battle_scene_tile_gfx_ptr;
    data_fd2_battle_scene_tile_gfx_ptr = fd2_convert_battle_tiles_to_24px();

    if ((int)data_fd2_battle_map_height_tiles > (int)TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS) {
        zoom_level = TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS;
        scroll_origin = TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE;
    }

    src_cx_fp_base = data_fd2_battle_view_window_origin_x * 0xc00 +
                     data_fd2_battle_view_window_width_tiles * 0x600;
    src_cy_fp_base = data_fd2_battle_view_window_origin_y * 0xc00 +
                     data_fd2_battle_view_window_height_tiles * 0x600;
    src_cx_fp_max = (int)(data_fd2_battle_map_width_tiles * 0x600);
    src_cy_fp = (int)(data_fd2_battle_map_height_tiles * 0x600);

    tile_data_table = (uint32 *)malloc(SCALED_TILE_TABLE_SIZE);
    for (iy = 0; iy < (int)data_fd2_battle_map_height_tiles; iy++) {
        for (ix = 0; ix < (int)data_fd2_battle_map_width_tiles; ix++) {
            fd2_read_tile_attribute_at_pos((uint32)ix, (uint32)iy,
                (tile_info *)attr_buf);
            tile_data_table[iy * SCALED_TILE_TABLE_COLS + ix] =
                (uint32)data_fd2_battle_scene_tile_gfx_ptr +
                (uint32)(*(uint16 *)attr_buf) * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header);
        }
    }

    /* Intro zoom-in: ratio (frame+1)/8, scale frame/7. */
    for (frame = 1; frame < 8; frame++) {
        ratio = frame + 1;
        fd2_blit_scaled_tile_map_view(
            (uint32)((src_cx_fp_max - (int)src_cx_fp_base) * ratio / 8 +
                     (int)src_cx_fp_base),
            (uint32)((src_cy_fp - (int)src_cy_fp_base) * ratio / 8 +
                     (int)src_cy_fp_base),
            (uint32)((int)scroll_origin * frame / 7 + SCALED_BLIT_FP_PIXEL),
            (uint32)tile_data_table);
        memmove((void *)SCREEN_BASE,
            (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    fd2_clear_keyboard_buffer();
    /* last_tick is intentionally left uninitialized: the binary seeds it
       with garbage so the very first qualifying tick forces a repaint. */
    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        if (((int)(int16)BIOS_TICK_WORD - last_tick > (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1) ||
            ((int)(int16)BIOS_TICK_WORD - last_tick < 0)) {
            half_w = (int)(data_fd2_battle_map_width_tiles * zoom_level) / 2;
            half_h = (int)(data_fd2_battle_map_height_tiles * zoom_level) / 2;
            for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
                rt = &data_fd2_battle_runtime_char_array_ptr[i];
                if ((rt->flags & CHARFLAG_DEAD) == 0 && rt->form_id != UNIT_SWAMP_MONSTER &&
                    rt->race_id != RACE_DRAGON) {
                    fd2_fill_screen_rect_with_byte(
                        (rt->pos_x * zoom_level + SCREEN_WIDTH / 2) - half_w,
                        (rt->pos_y * zoom_level + SCREEN_HEIGHT / 2) - half_h,
                        (uint32)(team_color_table[rt->team] + anim_phase),
                        zoom_level);
                }
            }
            fd2_fill_screen_rect_with_byte(
                (data_fd2_battle_cursor_world_x * zoom_level + SCREEN_WIDTH / 2) - half_w,
                (data_fd2_battle_cursor_world_y * zoom_level + SCREEN_HEIGHT / 2) - half_h,
                (uint32)(anim_phase + TACTICAL_OVERVIEW_CURSOR_COLOR_BASE),
                zoom_level);
            anim_phase += anim_dir;
            if (anim_phase < 0 || anim_phase > (int)TACTICAL_OVERVIEW_COLOR_PHASE_MAX) {
                anim_dir = -anim_dir;
                anim_phase += anim_dir;
            }
            last_tick = (int)(int16)BIOS_TICK_WORD;
        }
    }

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                 (union REGS *)&data_fd2_input_last_key_pressed);

    /* Outro zoom-out: reverse interpolation, ratio (frame+1)/8. */
    for (frame = 6; frame > 0; frame--) {
        ratio = frame + 1;
        fd2_blit_scaled_tile_map_view(
            (uint32)((src_cx_fp_max - (int)src_cx_fp_base) * ratio / 8 +
                     (int)src_cx_fp_base),
            (uint32)((src_cy_fp - (int)src_cy_fp_base) * ratio / 8 +
                     (int)src_cy_fp_base),
            (uint32)((int)scroll_origin * frame / 7 + SCALED_BLIT_FP_PIXEL),
            (uint32)tile_data_table);
        memmove((void *)SCREEN_BASE,
            (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    free((void *)tile_data_table);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = (void *)saved_tile_cache;
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * Field-map tile-event dialog state (zero-initialized at startup).
 *
 * data_fd2_dialog_drop_swap_text_id_param @ 0x53ADD
 *   Staging holder for the "drop/swap" sub-dialog text id. Written by
 *   fd2_handle_tile_event_interaction (above) as (swapped_out_item_id +
 *   0xB5) right before the full-bag swap dialog (text 0x1A9) is shown,
 *   then consumed by the dialog VM (fd2_display_dialog_scene) on the
 *   recursive sub-dialog opcode (-5) as the page/text id. 32-bit; both
 *   the writer (MOV [0x53ADD],EAX) and reader (PUSH dword [0x53ADD])
 *   access the full dword.
 * ---------------------------------------------------------------- */
uint32 data_fd2_dialog_drop_swap_text_id_param;

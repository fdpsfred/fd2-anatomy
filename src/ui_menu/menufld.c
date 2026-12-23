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
 *   (1 caller: fd2_field_command_menu_loop, MENU_SLOT_UP @ 0x16FED)
 *
 * Status / save / load / leave submenu of the field command menu. Before
 * the menu opens, MENU_SLOT_RIGHT (load) is disabled when FD2.SAV cannot be
 * opened (an existing file is read once into a scratch buffer and freed),
 * and MENU_SLOT_LEFT (save) is disabled while a living battle unit has
 * already acted this turn. The chosen slot then runs:
 *   MENU_SLOT_UP    the party status screen,
 *   MENU_SLOT_LEFT  "record the battle?": on yes the battle save
 *                   (save_battle_state) is built in a SAVE_FILE_SIZE buffer
 *                   that starts as the decrypted old FD2.SAV, or with every
 *                   slot record marked SAVE_SLOT_EMPTY when there is none;
 *                   the checksum is stored, the buffer encrypted and written
 *                   back, and GAME_TEXT_BATTLE_SAVED is shown,
 *   MENU_SLOT_RIGHT "load the battle?": on yes the BGM fades out and
 *                   fd2_load_save_and_init_engine reloads the battle save,
 *   MENU_SLOT_DOWN  "leave the battlefield?": on yes the BGM fades out and
 *                   FIELD_COMMAND_LEAVE_BATTLEFIELD is returned.
 * A declined prompt shows GAME_TEXT_CANCELLED (save and load @ 0x1A157).
 * Save and load end by clearing the keyboard buffer; leave does not.
 *
 * The sprite groups and the disabled flags are local arrays whose initial
 * values the compiler keeps at 0x51EF5 and 0x53F22 (REP MOVSD @ 0x19E15,
 * 0x19E23). The original has no epilogue of its own: every return jumps
 * into the one of fd2_field_command_menu_loop (0x16FD8, 0x16FDD), and a
 * declined leave prompt into that function's cancel block (0x1716F).
 * ---------------------------------------------------------------- */
int /* enum field_command_result */ fd2_field_menu_status_save_load_quit_dispatch(void)
{
    int32 sprite_groups[MENU_SLOT_COUNT] = { 12, 13, 14, 15 };
    int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
    int input_result;
    int dialog_result;
    int char_idx;
    runtime_char *pchar;
    FILE *save_fp;
    void *probe_buf;
    uint8 *save_bytes;
    save_battle_state *save;
    save_battle_scalars *scalars;

    save_fp = fopen("FD2.SAV", "rb");
    if (save_fp != NULL) {
        probe_buf = malloc(SAVE_FILE_SIZE);
        fread(probe_buf, 1, SAVE_FILE_SIZE, save_fp);
        fclose(save_fp);
        free(probe_buf);
    } else {
        slot_disabled[MENU_SLOT_RIGHT] = 1;
    }

    for (char_idx = 0; char_idx < (int)data_fd2_battle_runtime_char_count;
         char_idx++) {
        pchar = data_fd2_battle_runtime_char_array_ptr + char_idx;
        if ((pchar->flags & (int)CHARFLAG_DEAD) != 0) {
            continue;
        }
        if ((pchar->flags & (int)CHARFLAG_ACTED) == 0) {
            continue;
        }
        slot_disabled[MENU_SLOT_LEFT] = 1;
    }

    fd2_open_settings_dialog_with_slide(sprite_groups, slot_disabled);
    do {
        input_result = fd2_settings_menu_input_step(sprite_groups,
            slot_disabled);
    } while (input_result == MENU_SELECT_PENDING);
    fd2_close_settings_dialog_with_slide(sprite_groups, slot_disabled);
    fd2_composite_battle_frame(0);

    if (input_result == MENU_SELECT_CANCELLED) {
        return FIELD_COMMAND_REOPEN;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_UP) {
        fd2_open_party_status_overview_screen();
        return FIELD_COMMAND_CLOSED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_LEFT) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_BATTLE_SAVE_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        dialog_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if ((dialog_result == DIALOG_PROMPT_CONFIRMED)
                && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {
            save_bytes = (uint8 *)malloc(SAVE_FILE_SIZE);
            save = (save_battle_state *)save_bytes;
            save_fp = fopen("FD2.SAV", "rb");
            if (save_fp != NULL) {
                fread(save_bytes, 1, SAVE_FILE_SIZE, save_fp);
                fd2_save_crypt_buffer((uint32)save_bytes, SAVE_FILE_SIZE);
                fclose(save_fp);
            } else {
                save_bytes[SAVE_SLOT_AREA_OFFSET + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
                save_bytes[SAVE_SLOT_AREA_OFFSET + 1 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
                save_bytes[SAVE_SLOT_AREA_OFFSET + 2 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
                save_bytes[SAVE_SLOT_AREA_OFFSET + 3 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)] = SAVE_SLOT_EMPTY;
            }

            memmove(save,
                (void *)data_fd2_tile_event_data_table_ptr,
                sizeof(chapter_battle_setup));
            memmove(save->roster,
                (void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
            memmove(save->battle_chars,
                (void *)data_fd2_battle_runtime_char_array_ptr,
                data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);
            memmove(save->tile_event_flags,
                (void *)data_fd2_field_map_tile_event_consumed_flags_ptr,
                TILE_EVENT_FLAGS_SIZE);

            scalars = &save->scalars;
            scalars->turn_counter = (uint8)data_fd2_battle_turn_counter;
            scalars->runtime_char_count = (uint8)data_fd2_battle_runtime_char_count;
            scalars->chapter_id = (uint8)data_fd2_chapter_current_chapter_id;
            scalars->view_window_origin_x = (uint8)data_fd2_battle_view_window_origin_x;
            scalars->view_window_origin_y = (uint8)data_fd2_battle_view_window_origin_y;
            scalars->cursor_world_x = (uint8)data_fd2_battle_cursor_world_x;
            scalars->cursor_world_y = (uint8)data_fd2_battle_cursor_world_y;
            scalars->cursor_screen_x = (uint8)data_fd2_battle_cursor_screen_x;
            scalars->cursor_screen_y = (uint8)data_fd2_battle_cursor_screen_y;
            scalars->party_member_count = (uint8)data_fd2_shared_menu_party_member_count;
            scalars->party_gold = data_fd2_shared_party_total_gold;
            scalars->game_speed_flag = data_fd2_ui_game_speed_flag;
            scalars->terrain_hud_user_enabled = data_fd2_ui_terrain_hud_user_enabled;
            scalars->bgm_enabled_flag = data_fd2_audio_bgm_enabled_flag;
            scalars->sfx_enabled_flag = data_fd2_audio_sfx_enabled_flag;

            save_fp = fopen("FD2.SAV", "wb");
            *(uint32 *)((uint8 *)save + SAVE_FILE_CHECKSUM_OFFSET) =
                fd2_save_compute_checksum((uint32)save, SAVE_FILE_SIZE);
            fd2_save_crypt_buffer((uint32)save, SAVE_FILE_SIZE);
            fwrite(save, 1, SAVE_FILE_SIZE, save_fp);
            fclose(save_fp);
            free(save);

            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_BATTLE_SAVED,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        } else {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_CANCELLED,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        }
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        fd2_clear_keyboard_buffer();
        return FIELD_COMMAND_CLOSED;
    }

    if (data_fd2_ui_menu_cursor_idx == MENU_SLOT_RIGHT) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_BATTLE_LOAD_PROMPT,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        dialog_result = fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();

        if ((dialog_result == DIALOG_PROMPT_CONFIRMED)
                && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                GAME_TEXT_PLEASE_WAIT,
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
                DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
            delay(200);
            fd2_close_battle_dialog_with_slide_out();
            fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
            fd2_load_save_and_init_engine();
            fd2_clear_keyboard_buffer();
            return FIELD_COMMAND_CLOSED;
        }
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_CANCELLED,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        fd2_clear_keyboard_buffer();
        return FIELD_COMMAND_CLOSED;
    }

    fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
        GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
        DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    fd2_paint_portrait_to_dialog_area(0);
    dialog_result = fd2_dialog_yes_no_prompt_loop();
    fd2_animate_dialog_page_advance_collapse();

    if ((dialog_result == DIALOG_PROMPT_CONFIRMED)
            && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
            GAME_TEXT_LEAVE_BATTLEFIELD_REPLY,
            PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
            DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
            DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1);
        delay(200);
        fd2_close_battle_dialog_with_slide_out();
        return FIELD_COMMAND_LEAVE_BATTLEFIELD;
    }
    /* The original jumps here into fd2_field_command_menu_loop's cancel
     * block (0x1A2A8 -> 0x1716F), which does not clear the keyboard. */
    fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
        GAME_TEXT_CANCELLED,
        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146), SCREEN_PITCH,
        DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
        DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
    delay(200);
    fd2_close_battle_dialog_with_slide_out();
    return FIELD_COMMAND_CLOSED;
}

/* ----------------------------------------------------------------
 * fd2_open_tactical_overview_zoom @ 0x2000A (1 caller)
 *
 * The tactical overview of the battlefield, opened by F1 or Page Up in
 * fd2_game_main_loop: the map shrinks to its overview size, squares of cycling
 * colour mark the units and the cursor until a key is pressed, then the
 * map grows back.
 *
 * The battle scene tiles are swapped for a copy unpacked to TILE_SIZE x
 * TILE_SIZE bytes each (fd2_convert_battle_tiles_to_24px) and a table of
 * pointers to the image of every map tile is built for
 * fd2_blit_scaled_tile_map_view. The final size of a map tile is
 * TACTICAL_OVERVIEW_TILE_PIXELS screen pixels, or
 * TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS on maps taller than
 * TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS.
 *
 * Shrinking takes 7 frames, k = 1 to 7: the point drawn at the centre
 * of the view moves from the centre of the battle view window to the
 * centre of the map, (k + 1) / 8 of the way in frame k, and the source
 * step per screen pixel grows to SCALED_BLIT_FP_PIXEL (1:1) plus k / 7
 * of the step range. Growing back draws frames 6 to 1. No frame waits
 * for a timer: the length of both animations is the time taken to draw
 * them.
 *
 * While the overview is shown the squares are drawn directly on the
 * screen whenever the BIOS tick is at least
 * TACTICAL_OVERVIEW_REPAINT_TICKS past the last repaint or has gone
 * back. Dead units, UNIT_SWAMP_MONSTER and units of race RACE_DRAGON get
 * no square. The side of a square is one pixel less than that of a map
 * tile: fd2_fill_screen_rect_with_byte draws size - 1 rows and columns.
 * Its colour is the base of the unit's team, or
 * TACTICAL_OVERVIEW_CURSOR_COLOR_BASE for the cursor, plus a phase that
 * moves one step per repaint and bounces between 0 and
 * TACTICAL_OVERVIEW_COLOR_PHASE_MAX.
 *
 * The key that ends the overview is taken out of the BIOS buffer; the
 * original tiles are restored and the battle view is drawn again before
 * returning.
 * ---------------------------------------------------------------- */
void fd2_open_tactical_overview_zoom(void)
{
    int tile_pixels = TACTICAL_OVERVIEW_TILE_PIXELS;  /* set before the array is copied, as at 0x2001B-0x20029 */
    int32 team_colors[3] = { 0x20, 0x50, 0x48 };      /* square colour base by team: enemy, NPC, player */
    tile_info tile;
    void *saved_tile_gfx;
    int zoom_step_range = TACTICAL_OVERVIEW_ZOOM_STEP_RANGE;
    int color_phase = TACTICAL_OVERVIEW_COLOR_PHASE_MAX;
    int color_phase_step = -1;
    int view_center_x;
    int view_center_y;
    int map_center_x;
    int map_center_y;
    uint32 *tile_table;
    int last_tick;
    int elapsed;
    int x;
    int y;
    int frame;
    int i;

    saved_tile_gfx = data_fd2_battle_scene_tile_gfx_ptr;
    data_fd2_battle_scene_tile_gfx_ptr = fd2_convert_battle_tiles_to_24px();

    if ((int)data_fd2_battle_map_height_tiles > (int)TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS) {
        tile_pixels = TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS;
        zoom_step_range = TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE;
    }

    view_center_x = data_fd2_battle_view_window_origin_x * SCALED_BLIT_FP_TILE
        + data_fd2_battle_view_window_width_tiles * (SCALED_BLIT_FP_TILE / 2);
    view_center_y = data_fd2_battle_view_window_origin_y * SCALED_BLIT_FP_TILE
        + data_fd2_battle_view_window_height_tiles * (SCALED_BLIT_FP_TILE / 2);
    map_center_x = data_fd2_battle_map_width_tiles * (SCALED_BLIT_FP_TILE / 2);
    map_center_y = data_fd2_battle_map_height_tiles * (SCALED_BLIT_FP_TILE / 2);

    tile_table = (uint32 *)malloc(SCALED_TILE_TABLE_SIZE);
    for (y = 0; y < (int)data_fd2_battle_map_height_tiles; y++) {
        for (x = 0; x < (int)data_fd2_battle_map_width_tiles; x++) {
            fd2_read_tile_attribute_at_pos(x, y, &tile);
            /* header offset added to the pointer first (0x20108-0x2011B) */
            tile_table[y * SCALED_TILE_TABLE_COLS + x] =
                (uint32)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr + sizeof(tile_sheet_header))
                + (uint32)tile.tile_id * (TILE_SIZE * TILE_SIZE);
        }
    }

    /* shrink the map to its overview size */
    for (frame = 1; frame < 8; frame++) {
        fd2_blit_scaled_tile_map_view(
            (map_center_x - view_center_x) * (frame + 1) / 8 + view_center_x,
            (map_center_y - view_center_y) * (frame + 1) / 8 + view_center_y,
            zoom_step_range * frame / 7 + SCALED_BLIT_FP_PIXEL,
            (uint32)tile_table);
        memmove((void *)SCREEN_BASE, data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    fd2_clear_keyboard_buffer();
    /* last_tick has no value before the first repaint; the original reads it
       uninitialized too (0x201E1), so the first repaint may come at once or
       later. */
    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        elapsed = (int16)BIOS_TICK_WORD - last_tick;
        if (elapsed >= (int)TACTICAL_OVERVIEW_REPAINT_TICKS || elapsed < 0) {
            /* half the map size is written out in both calls: the original
               computes it in the loop test, once per pass (0x201F3-0x2021B) */
            for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
                if (data_fd2_battle_runtime_char_array_ptr[i].flags & (int)CHARFLAG_DEAD) {
                    continue;
                }
                if (data_fd2_battle_runtime_char_array_ptr[i].form_id == UNIT_SWAMP_MONSTER) {
                    continue;
                }
                if (data_fd2_battle_runtime_char_array_ptr[i].race_id == RACE_DRAGON) {
                    continue;
                }
                fd2_fill_screen_rect_with_byte(
                    data_fd2_battle_runtime_char_array_ptr[i].pos_x * tile_pixels + SCREEN_WIDTH / 2
                        - (int)(data_fd2_battle_map_width_tiles * tile_pixels) / 2,
                    data_fd2_battle_runtime_char_array_ptr[i].pos_y * tile_pixels + SCREEN_HEIGHT / 2
                        - (int)(data_fd2_battle_map_height_tiles * tile_pixels) / 2,
                    team_colors[data_fd2_battle_runtime_char_array_ptr[i].team] + color_phase, tile_pixels);
            }
            fd2_fill_screen_rect_with_byte(
                data_fd2_battle_cursor_world_x * tile_pixels + SCREEN_WIDTH / 2
                    - (int)(data_fd2_battle_map_width_tiles * tile_pixels) / 2,
                data_fd2_battle_cursor_world_y * tile_pixels + SCREEN_HEIGHT / 2
                    - (int)(data_fd2_battle_map_height_tiles * tile_pixels) / 2,
                color_phase + TACTICAL_OVERVIEW_CURSOR_COLOR_BASE, tile_pixels);
            color_phase += color_phase_step;
            if (color_phase < 0 || color_phase > (int)TACTICAL_OVERVIEW_COLOR_PHASE_MAX) {
                color_phase_step = -color_phase_step;
                color_phase += color_phase_step;
            }
            last_tick = (int16)BIOS_TICK_WORD;
        }
    }

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
           (union REGS *)&data_fd2_input_last_key_pressed);

    /* grow it back */
    for (frame = 6; frame > 0; frame--) {
        fd2_blit_scaled_tile_map_view(
            (map_center_x - view_center_x) * (frame + 1) / 8 + view_center_x,
            (map_center_y - view_center_y) * (frame + 1) / 8 + view_center_y,
            zoom_step_range * frame / 7 + SCALED_BLIT_FP_PIXEL,
            (uint32)tile_table);
        memmove((void *)SCREEN_BASE, data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    free(tile_table);
    free(data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = saved_tile_gfx;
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

/*
 * main.c -- FD2 game entry point and main-menu dispatcher.
 */

#include "fd2.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * main @ 0x25BF4  (1 caller: __CMain @ 0x45D4B)
 *
 * FD2 game entry point. __CMain pushes argc and argv (0x45D80,
 * 0x45D86) and passes the EAX left at return to exit as the DOS exit
 * code (0x45D94). The body reads neither argument and sets no return
 * value: EAX at return is whatever the final int386 (text mode) left
 * there, in the original and in this build alike, so main is declared
 * void main(void). The original ends with a JMP into the epilogue at
 * 0x16F04 that it shares with another function; this build has its own
 * ADD ESP / POP / RET epilogue, which does not change EAX.
 *
 * NAMING (rebuild special case): this is literally `main`, the C entry
 * point the Watcom CRT startup calls, and the one game function exempt
 * from the `fd2_` prefix. Because the TEST build also links the test
 * runner's own main() (tests/testmain.c), genbuild compiles only this
 * file with -Dmain=fd2_main there; fd2.exe compiles it as `main`.
 *
 * One-time setup: AIL startup, the MIDI driver with one sequence
 * handle and the digital driver with two sample handles (each driver's
 * available flag is set only when it installs), the seven FDOTHER.DAT
 * resources and the FDTXT.DAT text bank, three work buffers (tile event
 * consumed flags, graphics work area, shared party roster), VGA mode
 * 13h through INT 10h, the ambient palette animation tick latch from
 * the BIOS tick word, and an RNG warm-up of rand() % 0x100 calls to
 * fd2_advance_rng_state.
 *
 * Outer loop: play the title BGM and run fd2_main_menu_dispatcher.
 * MAIN_MENU_PLAY runs the play loop; MAIN_MENU_BACK shows the title
 * menu again; MAIN_MENU_QUIT leaves.
 *
 * Play loop: run fd2_game_main_loop, then act on
 * data_fd2_battle_end_code:
 *   BATTLE_END_DEFEAT: play the game over sequence and go back to the
 *     title menu (PLAY_LOOP_TO_TITLE).
 *   BATTLE_END_VICTORY: stop the BGM with a fade, run the chapter's end
 *     handler, then fd2_chapter_transition_menu. When that returns 0
 *     run the next chapter's init handler, start its player-turn BGM
 *     and stay in the play loop; a nonzero result (the town menu ended
 *     the game) leaves the play loop and the program.
 * Both clear data_fd2_ui_play_active_flag while they run and the battle
 * end code afterwards. fd2_game_main_loop's PLAY_LOOP_QUIT leaves the
 * program. On leaving: AIL shutdown and back to text mode 3.
 * ---------------------------------------------------------------- */
void main(void)
{
    int /* enum main_menu_result */ menu_result;
    int /* enum play_loop_result */ play_result;
    int calibration_iter;
    int rng_warmup_count;

    AIL_startup();

    data_fd2_audio_bgm_driver_handle = AIL_install_MDI_INI();
    if (data_fd2_audio_bgm_driver_handle != NULL) {
        data_fd2_audio_bgm_driver_available_flag = 1;
        data_fd2_audio_bgm_sequence_handle =
            AIL_allocate_sequence_handle(
                data_fd2_audio_bgm_driver_handle);
    }

    data_fd2_audio_sfx_dig_driver_handle = AIL_install_DIG_INI();
    if (data_fd2_audio_sfx_dig_driver_handle != NULL) {
        data_fd2_audio_sfx_driver_available_flag = 1;
        data_fd2_audio_sfx_sample_handle_0 =
            AIL_allocate_sample_handle(
                data_fd2_audio_sfx_dig_driver_handle);
        data_fd2_audio_sfx_sample_handle_1 =
            AIL_allocate_sample_handle(
                data_fd2_audio_sfx_dig_driver_handle);
    }

    /* Each load passes the buffer's current pointer as the destination
     * argument and stores the returned buffer back into it. */
    data_fd2_audio_fdother_sfx_bank_buf_ptr =
        (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, FDOTHER_COMMON_SFX_BANK));
    data_fd2_cursor_highlight_sprite_sheet_ptr =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_cursor_highlight_sprite_sheet_ptr, FDOTHER_CURSOR_SPRITES);
    data_fd2_menu_dialog_box_sprite_sheet_ptr =
        (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_menu_dialog_box_sprite_sheet_ptr, FDOTHER_MENU_DIALOG_BOX_SPRITES));
    data_fd2_tile_anim_table_base =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_tile_anim_table_base, FDOTHER_PALETTE_REMAP_TABLES);
    data_fd2_chinese_font_sheet =
        (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_chinese_font_sheet, FDOTHER_CHINESE_FONT);
    data_fd2_ui_anim_sprite_sheet_ptr =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_ui_anim_sprite_sheet_ptr, FDOTHER_UI_ANIM_SPRITES);
    data_fd2_all_game_text_ptr =
        (int16 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdtxt_dat,
            (uint32)data_fd2_all_game_text_ptr, FDTXT_ALL_GAME_TEXT);
    data_fd2_resource_portrait_sheet_ptr =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_resource_portrait_sheet_ptr, FDOTHER_PORTRAIT_SPRITES);

    data_fd2_field_map_tile_event_consumed_flags_ptr = (uint8 *)malloc(TILE_EVENT_FLAGS_SIZE);
    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    data_fd2_shared_menu_party_roster_buffer_ptr = (uint32)malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);

    data_fd2_input_int16_regs.w.ax = VIDEO_MODE_VGA_320X200;
    int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);

    data_fd2_graphics_chapter_ambient_palette_anim_tick_latch =
        (uint32)(int32)(int16)BIOS_TICK_WORD;
#ifdef FD2_REPLAY
    rng_warmup_count = 0;   /* deterministic warm-up; script SEED sets state */
#else
    rng_warmup_count = rand() % 0x100;
#endif
    for (calibration_iter = 0; calibration_iter < rng_warmup_count; calibration_iter++) {
        fd2_advance_rng_state();
    }

#ifdef FD2_REPLAY
    fd2_replay_init();
#endif
    do {
        fd2_set_bgm_track_with_fade(BGM_TRACK_TITLE, BGM_LOOP_FOREVER);
        menu_result = fd2_main_menu_dispatcher();
        if (menu_result == MAIN_MENU_PLAY) {
            do {
                play_result = fd2_game_main_loop();
                if (data_fd2_battle_end_code == BATTLE_END_DEFEAT) {
                    data_fd2_ui_play_active_flag = 0;
                    fd2_play_game_over_sequence();
                    data_fd2_ui_play_active_flag = 1;
                    data_fd2_battle_end_code = BATTLE_END_CONTINUE;
                    play_result = PLAY_LOOP_TO_TITLE;
                } else if (data_fd2_battle_end_code == BATTLE_END_VICTORY) {
                    data_fd2_ui_play_active_flag = 0;
                    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1);
                    data_fd2_chapter_end_handler_table
                        [data_fd2_chapter_current_chapter_id]();
                    /* 0 stays in the play loop; nonzero leaves the program */
                    play_result = fd2_chapter_transition_menu();
                    if (play_result == 0) {
                        data_fd2_chapter_init_handler_table
                            [data_fd2_chapter_current_chapter_id]();
                        fd2_set_bgm_track_with_fade(
                            (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track
                                [data_fd2_chapter_current_chapter_id], BGM_LOOP_FOREVER);
                    } else {
                        menu_result = MAIN_MENU_QUIT;
                    }
                    data_fd2_ui_play_active_flag = 1;
                    data_fd2_battle_end_code = BATTLE_END_CONTINUE;
                    fd2_clear_keyboard_buffer();
                }
            } while (play_result == PLAY_LOOP_CONTINUE);
            if (play_result == PLAY_LOOP_QUIT) {
                menu_result = MAIN_MENU_QUIT;
            }
        } else if (menu_result == MAIN_MENU_BACK) {
            menu_result = MAIN_MENU_PLAY;
        }
    } while (menu_result == MAIN_MENU_PLAY);

    AIL_shutdown();
    data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
    int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);
}

/* ----------------------------------------------------------------
 * fd2_main_menu_dispatcher @ 0x25EBB
 *
 * Runs the title screen and its menu (fd2_title_attract_and_main_menu)
 * and starts the game the player picked. Called only by main's outer
 * loop (0x25DBD), no parameters.
 *
 *   TITLE_MENU_NEW_GAME: black out the palette, reload the base
 *     palette, set chapter CH01 with an empty party, run the chapter
 *     init handler and start the chapter's player-turn BGM. Returns
 *     MAIN_MENU_PLAY.
 *   TITLE_MENU_LOAD_SLOT: load the camp menu atlas and the base
 *     palette, clear the screen, read FD2.SAV into a buffer (filled
 *     with SAVE_SLOT_EMPTY when the file does not exist) and run the
 *     save slot selector until the player cancels or picks a slot that
 *     is not empty. A picked slot's roster and scalar fields are copied
 *     into their globals; then fd2_chapter_transition_menu runs, and
 *     when it returns 0 the chapter init handler and the chapter's BGM
 *     follow. Returns MAIN_MENU_BACK when the pick was cancelled
 *     (fd2_save_slot_selector_ui's MENU_SELECT_CANCELLED), otherwise
 *     the result of fd2_chapter_transition_menu as it is: 0 is
 *     MAIN_MENU_PLAY, 1 (the town menu ended the game) is
 *     MAIN_MENU_QUIT.
 *   any other choice (TITLE_MENU_LOAD_BATTLE_SAVE): stop the BGM with a
 *     fade, restore the battle save with fd2_load_save_and_init_engine
 *     and start the restored chapter's player-turn BGM. Returns
 *     MAIN_MENU_PLAY.
 *
 * The save buffer is not checked after malloc, and the chapter id read
 * from a slot is only compared with SAVE_SLOT_EMPTY before it indexes
 * the chapter init and BGM tables.
 * ---------------------------------------------------------------- */
int /* enum main_menu_result */ fd2_main_menu_dispatcher(void)
{
    int menu_choice;
    uint8 *save_buf;
    FILE *fp;
    uint8 *slot;
    int slot_result;

/* Offset of a slot record field from chapter_id, the first field after
 * the roster: slot points at chapter_id once the roster is copied. */
#define SLOT_STATE_OFFSET(field) \
    (offsetof(save_slot_record, field) - offsetof(save_slot_record, chapter_id))

    menu_choice = fd2_title_attract_and_main_menu();

    if (menu_choice == TITLE_MENU_NEW_GAME) {
        fd2_play_palette_fade_to_black();
        data_fd2_chapter_current_chapter_id = CH01;
        data_fd2_vga_palette_data_ptr =
            (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_BASE_PALETTE);
        data_fd2_shared_menu_party_member_count = 0;
        data_fd2_ui_play_active_flag = 0;
        data_fd2_chapter_init_handler_table
            [data_fd2_chapter_current_chapter_id]();
        fd2_set_bgm_track_with_fade(
            (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track
                [data_fd2_chapter_current_chapter_id], BGM_LOOP_FOREVER);
        data_fd2_ui_play_active_flag = 1;
        fd2_clear_keyboard_buffer();
        return MAIN_MENU_PLAY;
    }

    if (menu_choice == TITLE_MENU_LOAD_SLOT) {
        data_fd2_ui_menu_screen_sprite_atlas_buf_ptr =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr,
                FDOTHER_CAMP_MENU_ATLAS));
        fd2_play_palette_fade_to_black();
        data_fd2_vga_palette_data_ptr =
            (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_BASE_PALETTE);
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);

        save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
        fp = fopen("FD2.SAV", "rb");
        /* The read path first, as in the original (0x25FCD JZ to the
         * memset at 0x25FF9). */
        if (fp != NULL) {
            fread(save_buf, 1, SAVE_FILE_SIZE, fp);
            fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
            fclose(fp);
        } else {
            memset(save_buf, SAVE_SLOT_EMPTY, SAVE_FILE_SIZE);
        }

        data_fd2_ui_menu_cursor_idx = 0;
        do {
            slot_result = fd2_save_slot_selector_ui((uint32)save_buf, 0);
            if (slot_result != MENU_SELECT_CANCELLED) {
                /* The area offset is added to the buffer first and the
                 * slot offset after it (0x26042 LEA EAX,[EDI+0x312B] /
                 * 0x26048 ADD EBX,EAX). */
                slot = save_buf + SAVE_SLOT_AREA_OFFSET
                    + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE;
                memmove((void *)data_fd2_shared_menu_party_roster_buffer_ptr,
                        (void *)slot, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
                /* slot itself is advanced past the roster and the fields
                 * are read relative to it (0x2605E ADD EBX,0xA00, then
                 * [EBX] .. [EBX+9]). */
                slot += offsetof(save_slot_record, chapter_id);
                data_fd2_chapter_current_chapter_id = slot[SLOT_STATE_OFFSET(chapter_id)];
                data_fd2_shared_menu_party_member_count = slot[SLOT_STATE_OFFSET(party_member_count)];
                data_fd2_shared_party_total_gold = *(int32 *)(slot + SLOT_STATE_OFFSET(party_gold));
                data_fd2_ui_terrain_hud_user_enabled = slot[SLOT_STATE_OFFSET(terrain_hud_user_enabled)];
                data_fd2_ui_game_speed_flag = slot[SLOT_STATE_OFFSET(game_speed_flag)];
                data_fd2_audio_bgm_enabled_flag = slot[SLOT_STATE_OFFSET(bgm_enabled_flag)];
                data_fd2_audio_sfx_enabled_flag = slot[SLOT_STATE_OFFSET(sfx_enabled_flag)];
                /* An empty slot was picked: run the selector again. */
                if (data_fd2_chapter_current_chapter_id == SAVE_SLOT_EMPTY)
                    slot_result = MENU_SELECT_PENDING;
            }
            fd2_close_intro_dialog_with_slide_out();
        } while (slot_result == MENU_SELECT_PENDING);

        free(save_buf);
        free((void *)(uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr);
        data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = 0;

        if (slot_result == MENU_SELECT_CONFIRMED) {
            data_fd2_ui_play_active_flag = 0;
            slot_result = fd2_chapter_transition_menu();
            if (slot_result == 0) {
                data_fd2_chapter_init_handler_table
                    [data_fd2_chapter_current_chapter_id]();
                fd2_set_bgm_track_with_fade(
                    (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track
                        [data_fd2_chapter_current_chapter_id],
                    BGM_LOOP_FOREVER);
            }
            data_fd2_ui_play_active_flag = 1;
        }

        fd2_clear_keyboard_buffer();
        /* MENU_SELECT_CANCELLED is MAIN_MENU_BACK; after a confirmed pick
         * this is fd2_chapter_transition_menu's 0 or 1, which main takes
         * as MAIN_MENU_PLAY or MAIN_MENU_QUIT. */
        return slot_result;
    }

    /* TITLE_MENU_LOAD_BATTLE_SAVE: the loop count is not used when the
     * BGM is stopped. */
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);
    fd2_load_save_and_init_engine();
    fd2_set_bgm_track_with_fade(
        (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track
            [data_fd2_chapter_current_chapter_id], BGM_LOOP_FOREVER);
    return MAIN_MENU_PLAY;

#undef SLOT_STATE_OFFSET
}

/* ----------------------------------------------------------------
 * fd2_load_save_and_init_engine @ 0x10010
 *
 * Load the battle save: read FD2.SAV, decrypt it and copy the battle
 * save (save_battle_state) back into the engine, reload the resources
 * of the saved chapter and play the turn-number banner.
 *
 * A checksum that does not match the one stored at
 * SAVE_FILE_CHECKSUM_OFFSET only shows the "save corrupted" message
 * with the portrait of UNIT_UNUSED_4B and waits for a key; the load
 * then goes on with the same buffer.
 *
 * The three allocations (the file buffer, the chapter battle setup and
 * the battle character array) end the program when they fail: text
 * mode through INT 10h, the message, exit(1). The roster buffer, the
 * consumed tile-event flags and the resource buffers handed to
 * fd2_load_dat_resource are the ones the engine already owns. The
 * portrait cache is rebuilt by loading the form of every saved battle
 * character, each record getting its cache slot, and is then written
 * to FD2.TMP. The spawn position table is loaded and freed again
 * without being read.
 *
 * The banner: with the cursor overlay off, the battle frame is
 * composed and faded in. Nine frames of the turn-number banner
 * (UI_SPRITE_TURN_BANNER_FIRST onward) are drawn on the screen at
 * (0x78, 0x54), 70 ms each, the last three with the turn counter drawn
 * over them, the last one held 500 ms more. The finished banner then
 * drops out of the battle view in the work area: four steps at
 * step * step rows below its place for step 2, 3, 4 and 9, each copied
 * to the screen and held for one BIOS tick. Every frame restores what
 * it covered. A last composed frame is held 200 ms before the cursor
 * overlay is switched back on and the keyboard buffer is cleared.
 * ---------------------------------------------------------------- */
void fd2_load_save_and_init_engine(void)
{
    save_battle_state *save;
    save_battle_scalars *scalars;
    FILE *fp;
    FILE *icon_fp;
    uint32 tile_resource;
    uint32 backup;
    int i;
    int drop;

    save = (save_battle_state *)malloc(SAVE_FILE_SIZE);
    if (save == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);
        printf(data_fd2_string_save_load_oom_msg_load_pbuf);
        exit(1);
    }

    fp = fopen("FD2.SAV", "rb");
    fread(save, 1, SAVE_FILE_SIZE, fp);
    fclose(fp);
    fd2_save_crypt_buffer((uint32)save, SAVE_FILE_SIZE);
    scalars = &save->scalars;    /* taken here, before the checksum (0x100A1) */
    if (fd2_save_compute_checksum((uint32)save, SAVE_FILE_SIZE)
            != *(uint32 *)((uint8 *)save + SAVE_FILE_CHECKSUM_OFFSET)) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_BATTLE_SAVE_CORRUPTED,
                                 PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127), SCREEN_PITCH,
                                 DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR,
                                 DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        fd2_wait_for_input_dialog_with_blink(0);
        fd2_close_battle_dialog_with_slide_out();
    }

    fd2_play_palette_fade_to_black();
    memmove((void *)data_fd2_shared_menu_party_roster_buffer_ptr, save->roster,
            ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    data_fd2_vga_palette_data_ptr =
        (vga_dac_color *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_BASE_PALETTE);
    data_fd2_chapter_current_chapter_id = (uint32)scalars->chapter_id;
    data_fd2_chapter_char_spawn_pos_table =
        (char_spawn_pos_table *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdfield_dat,
            (uint32)data_fd2_chapter_char_spawn_pos_table,
            data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE);

    if (data_fd2_tile_event_data_table_ptr != 0)
        free((void *)data_fd2_tile_event_data_table_ptr);
    data_fd2_tile_event_data_table_ptr = (chapter_battle_setup *)malloc(sizeof(chapter_battle_setup));
    if (data_fd2_tile_event_data_table_ptr == 0) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);
        printf(data_fd2_string_save_load_oom_msg_tile_event);
        exit(1);
    }
    memmove((void *)data_fd2_tile_event_data_table_ptr, save, sizeof(chapter_battle_setup));

    fd2_load_chapter_background_layers();
    data_fd2_current_chapter_text_ptr =
        (int16 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdtxt_dat,
            (uint32)data_fd2_current_chapter_text_ptr,
            data_fd2_chapter_current_chapter_id + 1);
    data_fd2_battle_tile_map_ptr =
        (battle_tile_map *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdfield_dat,
            (uint32)data_fd2_battle_tile_map_ptr,
            data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER);
    data_fd2_battle_map_width_tiles = (int)data_fd2_battle_tile_map_ptr->width;
    data_fd2_battle_map_height_tiles = (int)data_fd2_battle_tile_map_ptr->height;
    tile_resource = (uint32)data_fd2_tile_event_data_table_ptr->tile_set_id * FDSHAP_RESOURCES_PER_TILE_SET;
    data_fd2_battle_scene_tile_gfx_ptr =
        (void *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdshap_dat,
            (uint32)data_fd2_battle_scene_tile_gfx_ptr, tile_resource);
    data_fd2_tile_attribute_flags_buffer_ptr =
        (tile_attribute *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdshap_dat,
            (uint32)data_fd2_tile_attribute_flags_buffer_ptr, tile_resource + FDSHAP_TILE_ATTRIBUTES);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    data_fd2_battle_party_slot_count = (uint32)data_fd2_tile_event_data_table_ptr->party_slot_count;
    data_fd2_resource_field_char_record_count = (uint32)data_fd2_tile_event_data_table_ptr->spawn_record_count;
    data_fd2_battle_runtime_char_count = (uint32)scalars->runtime_char_count;

    if (data_fd2_battle_runtime_char_array_ptr != NULL)
        free(data_fd2_battle_runtime_char_array_ptr);
    data_fd2_battle_runtime_char_array_ptr =
        (runtime_char *)malloc(BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    if (data_fd2_battle_runtime_char_array_ptr == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);
        printf(data_fd2_string_save_load_oom_msg_runtime_char);
        exit(1);
    }
    memmove(data_fd2_battle_runtime_char_array_ptr, save->battle_chars,
            data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);
    memmove((void *)data_fd2_field_map_tile_event_consumed_flags_ptr, save->tile_event_flags,
            TILE_EVENT_FLAGS_SIZE);

    if (data_fd2_portrait_sprite_cache != 0)
        free((void *)data_fd2_portrait_sprite_cache);
    icon_fp = fopen("FDICON.B24", "rb");
    data_fd2_resource_portrait_cache_count = 0;
    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].sprite_slot =
            (uint8)fd2_load_portrait_to_cache(
                (uint32)data_fd2_battle_runtime_char_array_ptr[i].form_id, (uint32)icon_fp);
    }
    fclose(icon_fp);

    fp = fopen("FD2.TMP", "wb");
    fwrite((void *)data_fd2_portrait_sprite_cache, 1, PORTRAIT_CACHE_SIZE, fp);
    fclose(fp);

    data_fd2_battle_turn_counter = (uint32)scalars->turn_counter;
    data_fd2_battle_view_window_origin_x = (uint32)scalars->view_window_origin_x;
    data_fd2_battle_view_window_origin_y = (uint32)scalars->view_window_origin_y;
    data_fd2_battle_cursor_world_x = (uint32)scalars->cursor_world_x;
    data_fd2_battle_cursor_world_y = (uint32)scalars->cursor_world_y;
    data_fd2_battle_cursor_screen_x = (uint32)scalars->cursor_screen_x;
    data_fd2_battle_cursor_screen_y = (uint32)scalars->cursor_screen_y;
    data_fd2_shared_menu_party_member_count = (uint32)scalars->party_member_count;
    data_fd2_shared_party_total_gold = scalars->party_gold;
    data_fd2_ui_game_speed_flag = scalars->game_speed_flag;
    data_fd2_ui_terrain_hud_user_enabled = scalars->terrain_hud_user_enabled;
    data_fd2_audio_bgm_enabled_flag = scalars->bgm_enabled_flag;
    data_fd2_audio_sfx_enabled_flag = scalars->sfx_enabled_flag;

    free(save);
    free((void *)data_fd2_chapter_char_spawn_pos_table);
    data_fd2_chapter_char_spawn_pos_table = 0;

    fd2_set_bgm_track_with_fade(
        (uint32)data_fd2_audio_per_chapter_player_turn_bgm_track
            [data_fd2_chapter_current_chapter_id], BGM_LOOP_FOREVER);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_tick_tile_event_animations();
    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();

    /* The banner builds up on the screen, frame by frame. */
    for (i = 0; i < 9; i++) {
        backup = fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, SCREEN_BASE, SCREEN_PITCH, 0x78, 0x54,
            (uint32)(i + UI_SPRITE_TURN_BANNER_FIRST));
        if (i > 6) {
            fd2_render_decimal_number_to_buffer(
                PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91), SCREEN_PITCH,
                data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);
        }
        delay(70);
        if (i == 8)
            delay(500);
        fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)backup, SCREEN_BASE, SCREEN_PITCH);
    }

    /* The finished banner drops out of the battle view: steps 2, 3, 4, 9. */
    for (i = 2; i < 6; i++) {
        if (i == 5)
            i = 9;
        drop = i * i;
        backup = fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            0x74, (uint32)(drop + 0x54), UI_SPRITE_TURN_BANNER_LAST);
        /* The row offset is the left operand of the sum (0x10565-0x10578). */
        fd2_render_decimal_number_to_buffer(
            (drop + 0x5A) * WORK_AREA_PITCH
                + ((uint32)data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET + 0xA7)),
            WORK_AREA_PITCH, data_fd2_battle_turn_counter, UI_SPRITE_DIGITS_GREEN, 3);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
        fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)backup,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH);
    }

    fd2_composite_battle_frame(0);
    delay(200);
    data_fd2_battle_current_active_char_idx = 0;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * Owned global data
 * ---------------------------------------------------------------- */

/*
 * data_fd2_battle_map_height_tiles @ 0x53AC5 -- height of the current battle map
 * in tiles. Companion of data_fd2_battle_map_width_tiles @ 0x53AC1. Loaded at
 * chapter/save-load time from the FDFIELD.DAT tile-map header: both writers
 * (fd2_load_chapter_battle_data @ 0x10932 and
 * fd2_load_save_and_init_engine @ 0x1022e) do
 *   data_fd2_battle_map_height_tiles = (int)*(short *)(_battle_tile_map + 2);
 * i.e. read the second 16-bit field of the decrypted tile map (MOVSX, signed)
 * and widen it into this 32-bit slot. It is then consumed by ~17 readers as the
 * row count / y-axis bottom-edge limit for tile-grid traversal, e.g. cursor
 * clamping uses `data_fd2_battle_map_height_tiles - 1`. Every access is a full 32-bit
 * dword load/store and the value is a small positive tile count. Zero-initialized
 * in the image; the first use is the load-time write, so this is a zero-init
 * (BSS) scalar.
 */
int32 data_fd2_battle_map_height_tiles;

/*
 * data_fd2_resource_portrait_sheet_ptr @ 0x53AD1 -- base pointer of the loaded
 * portrait / combat-panel sprite sheet (FDOTHER.DAT resource index 6). Holds the
 * malloc'd resource buffer returned by fd2_load_dat_resource; stored as a 32-bit
 * address slot (uint32), matching the engine-wide convention for DAT resource
 * pointers (siblings data_fd2_ui_anim_sprite_sheet_ptr / data_fd2_all_game_text_ptr
 * in the same main load block). The sole writer main @ 0x25BF4 does
 *   data_fd2_resource_portrait_sheet_ptr =
 *       fd2_load_dat_resource(<FDOTHER.DAT name>, data_fd2_resource_portrait_sheet_ptr, 6);
 * passing the prior value (NULL on first call) so the loader frees-then-reloads.
 * Readers (fd2_render_combat_combatant_panels @ 0x1E66C, the combat/spell animation
 * routines in anicombt.c / rndscene.c / spellcin.c) treat it as the sprite-sheet
 * base address: passed directly to fd2_alloc_and_blit_indexed_sprite_chunk, and
 * indexed via the in-buffer offset table, e.g.
 *   *(uint32 *)(data_fd2_resource_portrait_sheet_ptr + 6 + idx*4)
 *       + data_fd2_resource_portrait_sheet_ptr
 * to resolve each packed sub-sprite. Zero-initialized in the image; the first use
 * is the load-time write, so this is a zero-init (BSS) pointer slot.
 */
uint32 data_fd2_resource_portrait_sheet_ptr;

/*
 * data_fd2_field_map_tile_event_consumed_flags_ptr @ 0x53AD5 -- base pointer of
 * the per-tile-event "consumed" flag block: a 32-byte heap array of one-byte
 * booleans (one slot per field-map tile event), recording which events have
 * already been triggered so they fire only once. Stored as a 32-bit address slot
 * (uint32), matching the engine-wide convention for malloc'd buffer pointers
 * (siblings data_fd2_large_game_state_buffer_ptr / data_fd2_resource_portrait_sheet_ptr).
 * The sole writer main @ 0x25BF4 does
 *   data_fd2_field_map_tile_event_consumed_flags_ptr = (uint32)malloc(0x20);
 * allocating the 32-byte block once at startup. fd2_load_save_and_init_engine
 * @ 0x10010 then memmove's 0x20 bytes from the save buffer (pBuf + 0x30A3) into
 * it to restore per-event state on load. Readers index it as a byte array,
 *   MOV EAX,[0x53AD5]; MOVZX EAX,byte ptr [tile_id + EAX]; TEST EAX,EAX
 * (e.g. fd2_handle_tile_event_interaction @ 0x190F1, fd2_tick_tile_event_animations
 * @ 0x122A8), and writers set a flag with
 *   MOV byte ptr [tile_id + EAX],0x1
 * (fd2_handle_tile_event_interaction @ 0x19246/0x194EE); the ~60 chapter event
 * handlers test/set individual slots the same way. Element stride is 1 byte; the
 * index is the tile's 5-bit terrain_class (0..31), which is why the block is
 * exactly 32 bytes -- one consumed-flag slot per terrain_class. Zero-initialized
 * in the image; the first use is the startup malloc write, so this is a zero-init
 * (BSS) pointer slot.
 */
uint8 *data_fd2_field_map_tile_event_consumed_flags_ptr;

/*
 * data_fd2_ui_game_speed_flag @ 0x53AF9 -- one-byte game-speed toggle set from the
 * options menu (Slow = 0 / Fast = 1). Single-byte boolean accessed only at 8-bit
 * width: the options menu fd2_game_options_menu_loop @ 0x172F0 renders the label as
 *   menu_slot_2_speed = 0x16 + (data_fd2_ui_game_speed_flag != 0)   (Slow 0x16 / Fast 0x17)
 * and toggles it with data_fd2_ui_game_speed_flag ^= 1; the battle AI gates the fast
 * (animation-skipping) cast path on it, e.g. fd2_execute_ai_offensive_spell @ 0x153E7
 *   if (spell_id < 10 && data_fd2_ui_game_speed_flag == '\0') play full cast sequence
 * and likewise fd2_execute_ai_physical_attack @ 0x154F5. The flag is persisted in the
 * save slot: fd2_load_save_and_init_engine @ 0x10010 restores it with a byte copy
 *   MOV AL,byte ptr [ESI + 0xE]; MOV [0x53AF9],AL
 * fd2_load_state_from_selected_slot @ 0x30337 does data_fd2_ui_game_speed_flag =
 * *(uint8 *)(slot_base + 0xA07), and fd2_save_current_state_to_slot @ 0x30101 /
 * fd2_main_menu_dispatcher @ 0x26088 read/write it back. Zero in the image;
 * the first runtime touch is the engine-init byte write that loads it from the saved
 * default state, so this is a zero-init (BSS) byte flag.
 */
uint8 data_fd2_ui_game_speed_flag;

/*
 * data_fd2_resource_field_char_record_count @ 0x53BE3 -- per-chapter count of
 * field-character spawn records (the chapter's NPC/enemy definitions). Taken from
 * the third byte of the loaded FDFIELD.DAT tile-event table (tile_event_data_table[2]).
 * Distinct from the portrait sprite cache: the actual portrait-cache fill
 * counter is the separate sibling data_fd2_resource_portrait_cache_count
 * @ 0x53BDF (driven by fd2_load_portrait_to_cache).
 * Stored as a 32-bit scalar (uint32). Both writers widen a zero-extended byte into
 * the full dword slot:
 *   fd2_load_chapter_battle_data @ 0x10991  MOVZX EAX,byte ptr [EAX+2]; MOV [0x53BE3],EAX
 *   fd2_load_save_and_init_engine @ 0x10291 (same MOVZX byte -> MOV dword) i.e.
 *   data_fd2_resource_field_char_record_count = (uint32)tile_event_data_table[2];
 * so the value is an unsigned record count. It is consumed at 32-bit width in two
 * dual roles:
 *   - As a loop bound: fd2_load_chapter_portraits_and_dump_tmp @ 0x10BCC scans the
 *     tile-event records (stride 0x1A, spawn group byte at +0x98) for indices 0..count and
 *     spawns each entry of the requested spawn group via fd2_init_runtime_char_for_battle.
 *   - As a position-table index base: fd2_load_chapter_battle_data @ 0x10A5B does
 *     IMUL EAX,dword ptr [0x53BE3],0x6 to seed the field-position pointer
 *     (char_spawn_pos_table + count*6 + 2); player-party positions begin
 *     after these N field-character position records.
 * Every access is a full dword load/store of a small positive count. Zero-initialized
 * in the image; the first use on every path is the load-time write, so this is a
 * zero-init (BSS) scalar.
 */
int32 data_fd2_resource_field_char_record_count;

/*
 * data_fd2_battle_party_slot_count @ 0x53BE7 -- number of party slots of the
 * chapter (chapter battle setup block +1), taken from the second byte of the
 * loaded FDFIELD.DAT tile-event table (tile_event_data_table[1]). It bounds the
 * loop that fills the party runtime_char entries; it is not a portrait cache size. The actual portrait-cache fill counter is the
 * separate sibling data_fd2_resource_portrait_cache_count @ 0x53BDF. Sibling also of
 * data_fd2_resource_field_char_record_count @ 0x53BE3 in the same load block; both
 * writers widen a zero-extended byte into the full dword slot:
 *   fd2_load_chapter_battle_data    @ 0x10987 MOVZX EDX,byte ptr [EAX+1]
 *                                   @ 0x1098B MOV dword ptr [0x53BE7],EDX
 *   fd2_load_save_and_init_engine   @ 0x10287 (same MOVZX byte -> MOV dword) i.e.
 *   data_fd2_battle_party_slot_count = (uint32)tile_event_data_table[1];
 * The value is immediately copied into data_fd2_battle_runtime_char_count and is
 * consumed at 32-bit width as a signed loop bound: fd2_load_chapter_battle_data
 * @ 0x10AD9 does CMP EBP,dword ptr [0x53BE7]; JGE (the per-slot runtime_char fill
 * loop). Every access is a full dword load/store of a small positive count.
 * Zero-initialized in the image; the first use on every path is the load-time
 * write, so this is a zero-init (BSS) scalar.
 */
int32 data_fd2_battle_party_slot_count;

/*
 * data_fd2_battle_runtime_char_count @ 0x53BEB -- number of used entries of the
 * runtime char array in the current battle (the full roster across all teams:
 * player team 2, enemy team 0, NPC team 1 -- not only the player's party; readers
 * such as fd2_check_battle_end_condition iterate 0..count and test bTeam to find
 * enemies). Established at chapter/save load time and then consumed throughout the
 * battle as both a loop bound and the runtime_char_array element count. Every
 * access is a full 32-bit dword load/store of a small positive count;
 * it is widened from a byte at write time and used signed as a loop bound, so the
 * declared width is int32 (not byte). Writers, in order of init:
 *   fd2_load_chapter_battle_data  @ 0x1099A  data_fd2_battle_runtime_char_count =
 *                                            data_fd2_battle_party_slot_count;
 *                                            (the FDFIELD.DAT tile_event_data_table[1] count)
 *   fd2_load_save_and_init_engine @ 0x1029A  = (uint32)pBuf[0x30C4]; i.e. the saved
 *                                            party_member_count byte from FD2.SAV +0x30C4
 *   fd2_init_runtime_char_for_battle @ 0x1100B  INC dword ptr [0x53BEB] -- post-add
 *                                            increment when a member is appended.
 * Representative reads (all dword): fd2_init_runtime_char_for_battle @ 0x10C69 uses
 *   MOV EBX,dword ptr [0x53BEB]; (member_count*0x50) to index runtime_char_array
 *   (data_fd2_battle_runtime_char_array_ptr @ 0x53A45, 0x50-byte stride), and
 *   @ 0x10FFD PUSH dword ptr [0x53BEB] passes it as a count argument. Zero in the
 *   image; the first use on every path is the load-time write, so this is a
 *   zero-init (BSS) scalar.
 */
int32 data_fd2_battle_runtime_char_count;

/*
 * data_fd2_battle_turn_counter @ 0x53BEF -- current battle turn number (starts at
 * 1, +1 each completed player->NPC->enemy->player cycle). A full 32-bit dword slot:
 * every store is a MOV dword and reads use the whole 32-bit value (rendered as a
 * decimal "TURN N", compared as both unsigned and (int32) by chapter turn-gated
 * event handlers). Writers:
 *   fd2_init_battle_state_for_chapter @ 0x2066E  MOV dword ptr [0x53BEF],1
 *                                                (data_fd2_battle_turn_counter = 1)
 *   fd2_run_full_turn_cycle           @ 0x1A5B9  data_fd2_battle_turn_counter += 1
 *                                                (new-player-turn phase)
 *   fd2_load_save_and_init_engine     @ 0x103DF  restored from FD2.SAV (pBuf[0x30C3])
 * Representative read: fd2_run_full_turn_cycle @ 0x1A668 passes it to
 *   fd2_render_decimal_number_to_buffer(..., data_fd2_battle_turn_counter, 0x2A, 3).
 * Zero in the image; the first use on every path is the chapter/load-time write, so
 * this is a zero-init (BSS) scalar. Storage width is uint32; signed vs unsigned is
 * a per-callsite cast (matches the battle.h extern).
 */
int32 data_fd2_battle_turn_counter;

/*
 * data_fd2_shared_party_total_gold @ 0x53BF3 -- the party's gold/money total. A
 * full 32-bit dword slot: every store is a MOV/ADD/SUB dword and reads use the whole
 * 32-bit value. The type is SIGNED int32, proven by caller usage (storage authority,
 * not the per-callsite-cast pattern of the turn counter): the shop affordability test
 * in fd2_run_buy_item_menu does
 *   @ 0x2F2C6  MOV EAX,[0x53BF3]; CMP EAX,[price]; JGE ...
 * where JGE is the signed conditional (an unsigned compare would emit JAE); and both
 * money animators render it with a signed sprintf("%0.8d", gold). No unsigned compare
 * of this global exists at any reader.
 * Writers:
 *   fd2_chapter_01_init               @ 0x32969  MOV dword ptr [0x53BF3],0 (start gold)
 *   fd2_load_save_and_init_engine     @ 0x10426  restored from FD2.SAV
 *   fd2_main_menu_dispatcher @ 0x26078  restored on continue
 *   fd2_load_state_from_selected_slot @ 0x30327  restored from save slot
 *   fd2_animate_money_increment       @ 0x2D43A  gold += delta (ADD dword)
 *   fd2_animate_money_decrement       @ 0x2D551  gold -= delta (SUB dword)
 *   fd2_handle_tile_event_interaction @ 0x194E8  field-event gold gain (READ_WRITE)
 *   fd2_process_battle_drop_entries   @ 0x1ABFD  battle-drop gold gain (READ_WRITE)
 * Zero in the image; the first use on every path is a chapter/load-time write, so this
 * is a zero-init (BSS) scalar.
 */
int32 data_fd2_shared_party_total_gold;

/*
 * data_fd2_shared_menu_party_roster_buffer_ptr @ 0x53BF7 -- base pointer of the
 * out-of-battle "menu / template" party roster: a heap buffer of 0xA00 bytes =
 * 32 entries of 0x50-byte runtime_char (the permanent recruited party, distinct
 * from data_fd2_battle_runtime_char_array_ptr @ 0x53A45 which is the per-chapter
 * active-battle copy). Stored as a 32-bit address slot (uint32), matching the
 * engine-wide convention for malloc'd buffer pointers (siblings
 * data_fd2_large_game_state_buffer_ptr / data_fd2_field_map_tile_event_consumed_flags_ptr).
 * The sole writer main @ 0x25BF4 does
 *   data_fd2_shared_menu_party_roster_buffer_ptr = (uint32)malloc(0xA00);
 * allocating the buffer once at startup. Readers (~28 sites across the
 * menu/save/load/recruit/promotion code) all treat it as the base of an array of
 * 0x50-byte runtime_char records walked with member_count
 * (data_fd2_shared_menu_party_member_count @ 0x53BFB):
 *   fd2_find_char_by_id_or_template @ 0x12CBB
 *     pChar = data_fd2_shared_menu_party_roster_buffer_ptr;
 *     for (i = 0; i < member_count; i++) { if (*(byte *)(pChar+8)==id) ...; pChar += 0x50; }
 *   fd2_init_runtime_char_from_base_growth @ 0x112C6
 *     slot = data_fd2_shared_menu_party_roster_buffer_ptr + member_count * 0x50;
 *     (then fills the 0x50-byte runtime_char slot field-by-field)
 *   fd2_reorder_party_by_selection @ 0x32127
 *     memmove(tmp, data_fd2_shared_menu_party_roster_buffer_ptr, 0xA00); (snapshot all 32 slots)
 *     memmove(roster + out*0x50, tmp + (i+1)*0x50, 0x50); (reorder by 0x50 stride)
 * The whole buffer is also block-copied to/from the save image as one 0xA00 chunk
 * (fd2_main_menu_dispatcher @ 0x26050 memmove from FD2.SAV slot,
 * fd2_save_current_state_to_slot / fd2_load_state_from_selected_slot the reverse).
 * Element stride is 0x50 (runtime_char); the index is the menu party member count.
 * Zero-initialized in the image; the first use is the startup malloc write, so this
 * is a zero-init (BSS) pointer slot.
 */
uint32 data_fd2_shared_menu_party_roster_buffer_ptr;

/*
 * data_fd2_shared_menu_party_member_count @ 0x53BFB -- number of members in the
 * out-of-battle "menu / template" party roster (the live count of recruited
 * characters held in data_fd2_shared_menu_party_roster_buffer_ptr @ 0x53BF7).
 * A full 32-bit dword slot: every store is a MOV/INC dword and every read uses
 * the whole 32-bit value, so the type is uint32 (the value range is small, a
 * party member count, but storage and access width are 32-bit). It serves dual
 * duty as both the roster element count and the append index.
 * Writers:
 *   fd2_main_menu_dispatcher @ 0x25EFA  MOV dword ptr [0x53BFB],0 (new-game reset)
 *   fd2_main_menu_dispatcher @ 0x26070  restored from FD2.SAV slot byte
 *   fd2_load_save_and_init_engine     @ 0x1041E  restored from FD2.SAV (= pBuf[0x30CC])
 *   fd2_load_state_from_selected_slot @ 0x3031F  restored from save slot
 *   fd2_init_runtime_char_from_base_growth @ 0x1144C  INC dword (append a new member, READ_WRITE)
 * Index/count reads (representative):
 *   fd2_init_runtime_char_from_base_growth @ 0x112B6
 *     slot = roster_buffer_ptr + member_count * 0x50; (member_count used as append index)
 *   fd2_find_char_by_id_or_template @ 0x12CC9
 *     for (i = 0; i < member_count; i++) { ...; pChar += 0x50; } (member_count used as loop bound)
 * Zero in the image; the first use on every path is a write (the new-game reset
 * to 0, or a load-time restore from the save buffer), so this is a zero-init
 * (BSS) scalar.
 */
int32 data_fd2_shared_menu_party_member_count;

/*
 * data_fd2_graphics_chapter_ambient_palette_anim_tick_latch @ 0x53C0F -- the
 * BIOS-tick snapshot used to pace the slow chapter ambient-palette animation
 * cycle (data_fd2_graphics_chapter_ambient_palette_anim_idx @ 0x53C0B). Holds
 * the value of the BDA tick counter at word [0x46C], sign-extended to 32 bits;
 * every access is a full 32-bit dword (MOV/SUB), so the type is a 4-byte slot.
 * The latch is read via signed elapsed-tick deltas (SUB EAX,[0x53C0F] then a
 * signed CMP/JG/JGE against 4), so it behaves as a signed timer snapshot, but
 * storage and access width are 32-bit (kept uint32 to match the slot width).
 * Writers:
 *   main @ 0x25D8B  MOV [0x53C0F],EAX  (startup: latch = (int32)*(int16*)0x46C)
 *   fd2_tick_chapter_palette_animation @ 0x129CD  re-latch to the current tick
 *     when it advances the ambient-palette index
 * Readers:
 *   fd2_tick_chapter_palette_animation @ 0x1298F, 0x129A2
 *     advance when (int16)tick - latch > 4, or when (int16)tick - latch < 0;
 *     each of the two tests reads the tick word again.
 * Zero in the image; the first use on every path is the startup write in main
 * (latched before the animation tick ever reads it), so this is a zero-init (BSS)
 * scalar.
 */
uint32 data_fd2_graphics_chapter_ambient_palette_anim_tick_latch;

/*
 * data_fd2_audio_bgm_sequence_handle @ 0x53ED0 -- the AIL (Miles Sound
 * System) sequence handle used for all BGM playback. Allocated once at
 * startup and then handed to every AIL sequence call as an opaque 4-byte
 * handle. Every access is a full 32-bit dword (the writer stores EAX, every
 * reader does PUSH dword ptr [0x53ED0]), so the slot is a 4-byte value;
 * declared void * to match the opaque handle width (the byte_data size hint
 * was wrong -- caller width is dword, not byte).
 * Writer:
 *   main @ 0x25C26  MOV [0x53ED0],EAX
 *     handle = AIL_allocate_sequence_handle(data_fd2_audio_bgm_driver_handle),
 *     done only when the MDI driver installed successfully.
 * Readers (all in fd2_set_bgm_track_with_fade @ 0x259AA..0x25A86, passed as
 * the sequence argument):
 *   AIL_set_sequence_volume / AIL_stop_sequence / AIL_init_sequence /
 *   AIL_start_sequence / AIL_set_sequence_loop_count.
 * Also read once in fd2_game_options_menu_loop @ 0x17380 for live volume.
 * Zero in the image; the first write on every path is the startup allocation
 * in main (before any BGM playback reads it), so this is a zero-init (BSS)
 * scalar.
 */
void *data_fd2_audio_bgm_sequence_handle;

/*
 * data_fd2_audio_bgm_driver_handle @ 0x53ED8 -- the AIL (Miles Sound System)
 * MDI driver handle for BGM. Installed once at startup and then used only as
 * the opaque mdi_driver argument to AIL_allocate_sequence_handle. Every access
 * is a full 32-bit pointer; declared void * to match the install return value
 * and the AIL_allocate_sequence_handle(void *mdi_driver) parameter type.
 * Writer:
 *   main @ 0x25C0D  MOV [0x53ED8],EAX
 *     data_fd2_audio_bgm_driver_handle = (void *)AIL_install_MDI_INI().
 * Reader (same function, gated on a non-NULL install):
 *   main @ 0x25C1D  passes the handle to
 *     data_fd2_audio_bgm_sequence_handle = AIL_allocate_sequence_handle(handle);
 *     it also sets data_fd2_audio_bgm_driver_available_flag = 1.
 * Zero in the image; the first access is the startup install write, so this is
 * a zero-init (BSS) scalar pointer.
 */
void *data_fd2_audio_bgm_driver_handle;

/*
 * data_fd2_audio_sfx_dig_driver_handle @ 0x53EDC -- the AIL (Miles Sound
 * System) DIG driver handle for digital SFX. Installed once at startup and
 * then used only as the opaque dig_driver argument to
 * AIL_allocate_sample_handle (twice, for the two SFX channels). Every access
 * is a full 32-bit pointer; declared void * to match the install return value
 * and the AIL_allocate_sample_handle(void *dig_driver) parameter type.
 * Writer:
 *   main @ 0x25C32  MOV [0x53EDC],EAX
 *     data_fd2_audio_sfx_dig_driver_handle = (uint32)AIL_install_DIG_INI().
 * Readers (same function, gated on a non-NULL install):
 *   main @ 0x25C50  passes the handle to AIL_allocate_sample_handle for
 *     data_fd2_audio_sfx_sample_handle_1 (channel 1); the channel-0 allocation
 *     at 0x25C42 reuses the value still live in EAX from the install. It also
 *     sets data_fd2_audio_sfx_driver_available_flag = 1.
 * Zero in the image; the first access is the startup install write, so this is
 * a zero-init (BSS) scalar handle.
 */
void *data_fd2_audio_sfx_dig_driver_handle;

/*
 * data_fd2_audio_sfx_sample_handle_0 @ 0x53EE4 -- the AIL (Miles Sound
 * System) sample handle for SFX channel 0. Allocated once at startup from
 * the DIG driver and then used only as the opaque sample handle argument to
 * the AIL one-shot sample calls. Every access is a full 32-bit dword; kept
 * uint32 to match the handle width (the byte_data size hint was wrong --
 * caller width is dword, not byte).
 * Writer:
 *   main @ 0x25C4B  MOV [0x53EE4],EAX
 *     data_fd2_audio_sfx_sample_handle_0 = AIL_allocate_sample_handle(
 *         data_fd2_audio_sfx_dig_driver_handle); gated on a non-NULL DIG
 *     install (the value is the return still live in EAX from the install).
 * Readers:
 *   fd2_play_sfx_with_handle @ 0x25AC7/0x25AFD/0x25B12/0x25B24/0x25B32
 *     passes the handle to AIL_stop_sample, AIL_init_sample,
 *     AIL_set_sample_address, AIL_set_sample_loop_count, AIL_start_sample.
 * Zero in the image; the first access is the startup allocation write, so
 * this is a zero-init (BSS) scalar handle.
 */
void *data_fd2_audio_sfx_sample_handle_0;

/*
 * data_fd2_audio_sfx_sample_handle_1 @ 0x53EE8 -- the AIL (Miles Sound
 * System) sample handle for SFX channel 1. Allocated once at startup from
 * the DIG driver and then used only as the opaque sample handle argument to
 * the AIL one-shot sample calls. Every access is a full 32-bit dword; kept
 * uint32 to match the handle width and the sibling channel-0 handle (the
 * byte_data size hint was wrong -- caller width is dword, not byte).
 * Writer:
 *   main @ 0x25C5E  MOV [0x53EE8],EAX
 *     data_fd2_audio_sfx_sample_handle_1 = AIL_allocate_sample_handle(
 *         data_fd2_audio_sfx_dig_driver_handle); gated on a non-NULL DIG
 *     install.
 * Readers:
 *   fd2_play_sfx_sample_from_bank @ 0x25B76/0x25BAC/0x25BC1/0x25BD3/0x25BE1
 *     passes the handle by value to AIL_stop_sample, AIL_init_sample,
 *     AIL_set_sample_address (cast to int), AIL_set_sample_loop_count,
 *     AIL_start_sample.
 * Zero in the image; the first access is the startup allocation write, so
 * this is a zero-init (BSS) scalar handle.
 */
void *data_fd2_audio_sfx_sample_handle_1;

/*
 * data_fd2_audio_fdother_sfx_bank_buf_ptr @ 0x53EEC -- base pointer of the
 * loaded SFX sample bank (FDOTHER.DAT resource index 0x1F). Holds the malloc'd
 * resource buffer returned by fd2_load_dat_resource; stored as a 32-bit address
 * slot, declared as a byte pointer to the raw resource (the sprite sheet
 * siblings data_fd2_resource_portrait_sheet_ptr / data_fd2_ui_anim_sprite_sheet_ptr stay uint32).
 * The sole writer main @ 0x25BF4 does
 *   data_fd2_audio_fdother_sfx_bank_buf_ptr =
 *       fd2_load_dat_resource(<FDOTHER.DAT name>,
 *           data_fd2_audio_fdother_sfx_bank_buf_ptr, 0x1F);
 * passing the prior value (NULL on first call) so the loader frees-then-reloads.
 * Every reader (~50 sites across battle / field / menu / dialog / save / anim)
 * passes it as the bank_base_ptr (first) argument of the two AIL one-shot
 * dispatchers, which treat it as the base of the in-bank sample directory:
 *   fd2_play_sfx_with_handle(data_fd2_audio_fdother_sfx_bank_buf_ptr, sfx_id, loop)
 *   fd2_play_sfx_sample_from_bank @ 0x25B76 (param_1 = bank base):
 *     entry         = param_1 + sample_index*4;   (4-byte directory stride)
 *     sample_offset = *(uint *)(entry + 6);
 *     sample_end    = *(uint *)(entry + 10);
 *     AIL_set_sample_address(handle, param_1 + sample_offset,
 *                            sample_end - sample_offset);
 * i.e. the sample PCM lives at bank_base + per-entry offset. Every access is a
 * full 32-bit dword load/store of the buffer address. Zero-initialized in the
 * image; the first use is the startup load-time write, so this is a zero-init
 * (BSS) pointer slot.
 */
uint8 *data_fd2_audio_fdother_sfx_bank_buf_ptr;

/*
 * data_fd2_audio_bgm_driver_available_flag @ 0x53EF0 -- boolean "MDI (BGM)
 * driver installed" flag. Set to 1 once at startup only when the Miles MDI
 * driver installs successfully, and then tested as a gate before any BGM
 * track load/playback. Every access is byte-width, so the slot is a single
 * uint8 used as a boolean (the byte_data size hint is correct here).
 * Writer:
 *   main @ 0x25C16  MOV byte ptr [0x53EF0],0x1
 *     done only inside the AIL_install_MDI_INI() != NULL branch (right after
 *     storing data_fd2_audio_bgm_driver_handle and allocating
 *     data_fd2_audio_bgm_sequence_handle).
 * Reader:
 *   fd2_set_bgm_track_with_fade @ 0x259BA  CMP byte ptr [0x53EF0],0
 *     if non-zero (driver present) the function proceeds to stop/load/init/
 *     start the requested FDMUS.DAT sequence; if zero it skips all BGM work.
 * Zero in the image; the value 1 is written only at runtime when the driver
 * installs (the image never carries a non-zero initializer), so this is a
 * zero-init (BSS) byte flag.
 */
uint8 data_fd2_audio_bgm_driver_available_flag;

/*
 * data_fd2_audio_sfx_driver_available_flag @ 0x53EF1 -- boolean "DIG (SFX)
 * driver installed" flag. Set to 1 once at startup only when the Miles DIG
 * driver installs successfully, and then tested as a gate before any one-shot
 * SFX sample playback. Every access is byte-width, so the slot is a single
 * uint8 used as a boolean (the byte_data size hint is correct here).
 * Writer:
 *   main @ 0x25C3B  MOV byte ptr [0x53EF1],0x1
 *     done only inside the AIL_install_DIG_INI() != 0 branch (right after
 *     storing data_fd2_audio_sfx_dig_driver_handle and allocating
 *     data_fd2_audio_sfx_sample_handle_0 / data_fd2_audio_sfx_sample_handle_1).
 * Readers (byte gate, CMP byte ptr [0x53EF1],0):
 *   fd2_play_sfx_with_handle      @ 0x25AA4
 *   fd2_play_sfx_sample_from_bank @ 0x25B53
 *     each proceeds to AIL stop/init/set-address/start the requested sample
 *     only when this flag (and the SFX-enabled flag) is non-zero; otherwise it
 *     is a silent no-op.
 * Zero in the image; the value 1 is written only at runtime when the driver
 * installs (the image never carries a non-zero initializer), so this is a
 * zero-init (BSS) byte flag.
 */
uint8 data_fd2_audio_sfx_driver_available_flag;

/*
 * data_fd2_ui_terrain_hud_user_enabled @ 0x51AAB -- user toggle for the
 * battle terrain-info HUD panel. uint8 boolean; ships enabled (image value 1).
 * Gated by the options menu and restored from FD2.SAV (+0xA06 / +0x30D2).
 */
uint8 data_fd2_ui_terrain_hud_user_enabled = 1;

/*
 * data_fd2_ui_play_active_flag @ 0x51AAC -- "gameplay active" gate. uint8
 * boolean; ships set (image value 1). Sole reader is the terrain-info HUD
 * panel render in fd2_render_terrain_info_hud_panel (gfx/rndstat.c): the
 * panel is suppressed while this flag is 0. Cleared (0) then re-set (1) around
 * any transition where that HUD must not draw -- the player-turn -> enemy-turn
 * cycle (fd2_check_all_player_acted_or_incapacitated / fd2_field_command_menu_loop),
 * chapter init/end + clear fanfare here in main, and the chapter
 * transition / save-load paths in fd2_main_menu_dispatcher.
 */
uint8 data_fd2_ui_play_active_flag = 1;

/*
 * data_fd2_audio_bgm_enabled_flag @ 0x51E61 -- user "music on" option. uint8
 * boolean; ships enabled (image value 1). Restored from FD2.SAV (+0xA08 /
 * +0x30D3); gates BGM track changes.
 */
uint8 data_fd2_audio_bgm_enabled_flag = 1;

/*
 * data_fd2_audio_sfx_enabled_flag @ 0x51E62 -- user "sound effects on" option.
 * uint8 boolean; ships enabled (image value 1). Restored from FD2.SAV (+0xA09 /
 * +0x30D4); gates one-shot SFX playback.
 */
uint8 data_fd2_audio_sfx_enabled_flag = 1;

/*
 * data_fd2_cursor_highlight_sprite_sheet_ptr @ 0x53A4D  (.object2, pointer)
 *
 * Cursor / highlight tiles: FDOTHER.DAT resource 1, loaded once by main. The
 * buffer starts with three uint16 -- sprite width (24), height (24) and
 * sprite count (never read) -- followed at +6 by a table of 4-byte offsets,
 * one per 24x24 RLE tile, counted from the start of the buffer:
 *   tile = base + *(int32 *)(base + 6 + tile_idx * 4)
 * fd2_blit_24x24_at_window_relative_pos draws the tile its caller names;
 * fd2_render_recruitment_select_screen and
 * fd2_render_battle_scene_with_portrait_grid_layout draw tile 0.
 * Declared as an address (uint32): as a pointer, the compiler loads the
 * tile index before this global in fd2_blit_24x24_at_window_relative_pos,
 * where the original loads the global first.
 */
uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;

/*
 * data_fd2_tile_event_data_table_ptr @ 0x53A55  (.object2, pointer)
 *
 * Battle setup of the current chapter (chapter_battle_setup): FDFIELD.DAT
 * resource chapter * 3 + 1, loaded by fd2_load_chapter_battle_data; loading a
 * game instead allocates sizeof(chapter_battle_setup) bytes and copies the
 * block saved at the start of FD2.SAV. It holds the tile set id, the turn
 * events, the tile events (indexed by the tile event number in
 * battle_tile.flags) and the unit spawn records. Zero until the first load;
 * freed and cleared on a chapter transition.
 */
chapter_battle_setup *data_fd2_tile_event_data_table_ptr;

/*
 * data_fd2_vga_palette_data_ptr @ 0x53A65  (.object2, pointer)
 *
 * Base palette: VGA_DAC_ENTRY_COUNT vga_dac_color entries loaded from
 * FDOTHER.DAT (resource 0 on the new-game, continue and load paths; the
 * cinematics and the ending load other palettes, some of them saving and
 * restoring the previous pointer). The palette routines read entry idx as
 * the source colour of their fade, flash and tint writes to the DAC. Zero
 * until the first load.
 */
vga_dac_color *data_fd2_vga_palette_data_ptr;

/*
 * data_fd2_tile_attribute_flags_buffer_ptr @ 0x53A69  (.object2, pointer)
 *
 * Tile attributes of the current battle: FDSHAP.DAT resource
 * tile_set_id * 2 + 1, one tile_attribute per tile id of the tile sheet
 * (the low 10 bits of battle_tile.tile_word). Read by the tile compositor
 * (flags), fd2_read_tile_attribute_at_pos (all four bytes) and the path
 * search (terrain_class). Zero until the first load; reloaded with the tile
 * sheet.
 */
tile_attribute *data_fd2_tile_attribute_flags_buffer_ptr;

/*
 * data_fd2_tile_anim_table_base @ 0x53A6D -- the palette-remap tables
 * (FDOTHER.DAT resource 3; layout at enum palette_remap_ramp). Zero-init
 * (BSS), loaded once at startup in main(). Every reader takes table i as
 *   base + *(int32 *)(base + 6 + i * 4)
 * and passes it to a blitter as a 256-byte palette-remap table: the battle
 * tile animation and the spell-cast animations share it.
 *
 * Kept as uint32 although it addresses a byte buffer: declared as a pointer,
 * the six table lookups in spellcin.c no longer compile to the original
 * instruction order.
 */
uint32 data_fd2_tile_anim_table_base;

/*
 * data_fd2_chinese_font_sheet @ 0x53A75 -- the Chinese glyph sheet
 * (FDOTHER.DAT resource 4: 1bpp 16x16 glyphs, 32 bytes each). Zero-init
 * (BSS), written once at startup in main(). Game-mutable (not const).
 *
 * Passed as the font_data argument to fd2_blit_glyph_1bpp_with_outline, which
 * indexes into the sheet by glyph id to render each character (the dialog VM
 * fd2_display_dialog_scene uses it for both the literal-number path and the
 * general text path).
 */
uint8 *data_fd2_chinese_font_sheet;

/*
 * data_fd2_current_chapter_text_ptr @ 0x53A79  (.object2, pointer)
 *
 * The current chapter's FDTXT.DAT text resource (entry chapter_id + 1; entry 31
 * holds the ending text after chapter 30), reloaded with fd2_load_dat_resource
 * whenever a chapter's battle data is loaded. The resource is a sequence of
 * 16-bit words: a table of byte offsets indexed by page number, followed by the
 * dialog opcode streams. Passed as the text_base argument of
 * fd2_display_dialog_scene. Zero until the first chapter load fills it in.
 */
int16 *data_fd2_current_chapter_text_ptr;

/*
 * data_fd2_all_game_text_ptr @ 0x53A7D  (.object2, pointer)
 *
 * Game-wide text bank: FDTXT.DAT entry 0, loaded once at startup by main
 * (the previous value is passed back to the loader, which frees it before
 * reloading). The buffer is a run of int16 words: a table indexed by page
 * number (enum game_text_page) whose entries are byte offsets from the start
 * of the buffer, followed by the pages' int16 dialog opcode streams. Every
 * reader passes it as the text_base of fd2_display_dialog_scene. The text of
 * the current chapter is in data_fd2_current_chapter_text_ptr. Zero until the
 * startup load fills it in.
 */
int16 *data_fd2_all_game_text_ptr;

/*
 * data_fd2_ui_anim_sprite_sheet_ptr @ 0x53A81 -- base pointer of the UI/menu
 * animation sprite sheet (FDOTHER.DAT resource index 5). Holds the malloc'd
 * resource buffer returned by fd2_load_dat_resource; uint32 address slot,
 * zero-init (BSS), matching the engine-wide convention for DAT resource
 * pointers (siblings data_fd2_resource_portrait_sheet_ptr /
 * data_fd2_all_game_text_ptr in the same main load block). Sole writer main @
 * 0x25BF4 does
 *   data_fd2_ui_anim_sprite_sheet_ptr =
 *       fd2_load_dat_resource(<FDOTHER.DAT name>,
 *                             data_fd2_ui_anim_sprite_sheet_ptr, 5);
 * (passing the prior value so the loader frees-then-reloads). ~70 readers pass
 * it as the sprite-sheet argument of the blit helpers
 * (fd2_blit_sheet_sprite_at_offset / fd2_alloc_and_blit_indexed_sprite_chunk):
 * the dialog/window frame is composed from 17 tiles in this sheet (corners,
 * stretchable edges, center fill), and the rest of the menu UI, status/inventory
 * panels, HP/phase banners, projectile animations, shop and recruitment screens
 * index further sprites out of it.
 */
uint32 data_fd2_ui_anim_sprite_sheet_ptr;

/*
 * data_fd2_menu_dialog_box_sprite_sheet_ptr @ 0x53A89 -- base pointer of the dialog/menu
 * box sprite sheet (FDOTHER.DAT resource index 2), a sibling resource pointer of
 * data_fd2_ui_anim_sprite_sheet_ptr in the same main load block. Byte pointer
 * slot; zero-init (BSS), filled once by the sole writer main @ 0x25BF4:
 *   data_fd2_menu_dialog_box_sprite_sheet_ptr =
 *       fd2_load_dat_resource(<FDOTHER.DAT name>,
 *                             data_fd2_menu_dialog_box_sprite_sheet_ptr, 2);
 * (the prior value is passed so the loader frees-then-reloads). The buffer begins
 * with an int32 offset table; a sprite's pixel data is
 *   data_fd2_menu_dialog_box_sprite_sheet_ptr
 *     + *(int32 *)(data_fd2_menu_dialog_box_sprite_sheet_ptr + index * stride)
 * where readers use stride 4 (index*4: settings-panel 4-corner blit in
 * fd2_open/close_settings_dialog_with_slide) or 0xC (3 ints/entry: the 2 Yes/No
 * box corners in the page-advance / typewriter dialog). The sheet supplies the
 * dialog/menu box corner+border sprites.
 */
uint8 *data_fd2_menu_dialog_box_sprite_sheet_ptr;

/*
 * data_fd2_input_int16_regs @ 0x53A8D -- the shared 28-byte union REGS scratch
 * every int386() INT 10h/16h call reuses (video-mode set, keyboard read). Its
 * two byte aliases data_fd2_input_last_key_pressed (byte 0 = AL / ascii) and
 * data_fd2_input_key_input_mode (byte 1 = AH / scancode) are macros over this
 * union in input.h, which preserves the vendor union-REGS overlap the original
 * relies on (see that comment). zero-init (BSS).
 */
union REGS data_fd2_input_int16_regs;

/*
 * data_fd2_battle_map_width_tiles @ 0x53AC1 -- width of the current battle map in
 * tiles. Companion of data_fd2_battle_map_height_tiles @ 0x53AC5. Loaded at
 * chapter\save-load time from the FDFIELD.DAT tile-map header: both writers
 * (fd2_load_chapter_battle_data @ 0x10932 and
 * fd2_load_save_and_init_engine @ 0x1022e) do
 *   data_fd2_battle_map_width_tiles = (int)*(short *)_battle_tile_map;
 * i.e. read the first 16-bit field of the decrypted tile map (MOVSX, signed) and
 * widen it into this 32-bit slot. It is then consumed by many readers as the
 * row-major column stride for tile-grid addressing -- e.g. the render loop indexes
 * `((row + win_y) * data_fd2_battle_map_width_tiles + win_x) * 4` -- and as the
 * right-edge limit for cursor clamping (`data_fd2_battle_map_width_tiles - 1`).
 * uint32; zero-init (BSS) scalar.
 */
int32 data_fd2_battle_map_width_tiles;

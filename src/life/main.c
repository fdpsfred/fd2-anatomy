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
 * code (0x45D94). The original's main has parameters: it links
 * __Init_Argv (0x46114), which Watcom's compilers bring in (through
 * _argc) only for a main with parameters. Their number and types are
 * inferred from what __CMain passes; the body reads neither. EAX at
 * return is whatever the final int386 (text mode) left there, in the
 * original and in this build alike, so main is void. The original ends
 * with a JMP into the epilogue at 0x16F04 it shares with another function.
 *
 * NAMING (rebuild special case): `main` is the C entry point the CRT
 * startup calls and the one game function exempt from the `fd2_`
 * prefix. The TEST build has its own main() (tests/testmain.c) and
 * compiles this file with -Dmain=fd2_main (tests/genbuild.py).
 *
 * One-time setup: AIL startup, the MIDI driver with one sequence
 * handle and the digital driver with two sample handles (each driver's
 * available flag is set only when it installs), the seven FDOTHER.DAT
 * resources and the FDTXT.DAT text bank, three work buffers (chapter event
 * state, graphics work area, shared party roster), VGA mode
 * 13h through INT 10h, the ambient animation tick latch from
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
void main(int argc, char **argv)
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
    data_fd2_graphics_palette_remap_tables_base =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_graphics_palette_remap_tables_base, FDOTHER_PALETTE_REMAP_TABLES);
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
    data_fd2_resource_effect_sheet_ptr =
        fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            data_fd2_resource_effect_sheet_ptr, FDOTHER_EFFECT_SPRITES);

    data_fd2_chapter_event_state_ptr = (uint8 *)malloc(CHAPTER_EVENT_STATE_SIZE);
    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    data_fd2_shared_menu_party_roster_buffer_ptr = (uint32)malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);

    data_fd2_input_int16_regs.w.ax = VIDEO_MODE_VGA_320X200;
    int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);

    data_fd2_graphics_ambient_anim_tick_latch =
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
 *     is not empty. A picked slot's roster and scalar fields are copied into
 *     their globals, even an empty one's, before it is found empty (0x2604A-0x2609D);
 *     then fd2_chapter_transition_menu runs, and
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
 * with the portrait of UNIT_SYSTEM_SPEAKER and waits for a key; the load
 * then goes on with the same buffer.
 *
 * The three allocations (the file buffer, the chapter battle setup and
 * the battle character array) end the program when they fail: text
 * mode through INT 10h, the message, exit(1). The roster buffer, the
 * chapter event state bytes and the resource buffers handed to
 * fd2_load_dat_resource are the ones the engine already owns. The
 * map sprite cache is rebuilt by loading the form of every saved battle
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
        fd2_dialog_open_speaker_portrait(UNIT_SYSTEM_SPEAKER);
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

    if (data_fd2_chapter_battle_setup_ptr != 0)
        free((void *)data_fd2_chapter_battle_setup_ptr);
    data_fd2_chapter_battle_setup_ptr = (chapter_battle_setup *)malloc(sizeof(chapter_battle_setup));
    if (data_fd2_chapter_battle_setup_ptr == 0) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs, &data_fd2_input_int16_regs);
        printf(data_fd2_string_save_load_oom_msg_tile_event);
        exit(1);
    }
    memmove((void *)data_fd2_chapter_battle_setup_ptr, save, sizeof(chapter_battle_setup));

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
    tile_resource = (uint32)data_fd2_chapter_battle_setup_ptr->tile_set_id * FDSHAP_RESOURCES_PER_TILE_SET;
    data_fd2_battle_scene_tile_gfx_ptr =
        (void *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdshap_dat,
            (uint32)data_fd2_battle_scene_tile_gfx_ptr, tile_resource);
    data_fd2_tile_attribute_table_ptr =
        (tile_attribute *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdshap_dat,
            (uint32)data_fd2_tile_attribute_table_ptr, tile_resource + FDSHAP_TILE_ATTRIBUTES);
    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);
    data_fd2_battle_party_slot_count = (uint32)data_fd2_chapter_battle_setup_ptr->party_slot_count;
    data_fd2_chapter_spawn_record_count = (uint32)data_fd2_chapter_battle_setup_ptr->spawn_record_count;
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
    memmove((void *)data_fd2_chapter_event_state_ptr, save->chapter_event_state,
            CHAPTER_EVENT_STATE_SIZE);

    if (data_fd2_map_sprite_cache != 0)
        free((void *)data_fd2_map_sprite_cache);
    icon_fp = fopen("FDICON.B24", "rb");
    data_fd2_resource_map_sprite_cache_count = 0;
    for (i = 0; i < (int)data_fd2_battle_runtime_char_count; i++) {
        data_fd2_battle_runtime_char_array_ptr[i].sprite_slot =
            (uint8)fd2_load_map_sprites_to_cache(
                (uint32)data_fd2_battle_runtime_char_array_ptr[i].form_id, (uint32)icon_fp);
    }
    fclose(icon_fp);

    fp = fopen("FD2.TMP", "wb");
    fwrite((void *)data_fd2_map_sprite_cache, 1, MAP_SPRITE_CACHE_SIZE, fp);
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
    data_fd2_battle_next_ready_unit_search_idx = 0;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * Owned global data
 * ---------------------------------------------------------------- */

/* data_fd2_battle_map_height_tiles @ 0x53AC5
 *
 * Height of the current battle map in tiles. Copied from battle_tile_map.height
 * (int16, sign-extended) when a chapter's battle data or the battle save is loaded
 * (0x10932, 0x1022E).
 *
 * The width is data_fd2_battle_map_width_tiles. fd2_chapter_23_end loads another map
 * for its scene and changes neither of the two. */
int32 data_fd2_battle_map_height_tiles;

/* data_fd2_resource_effect_sheet_ptr @ 0x53AD1
 *
 * Address of the effect sprite sheet, FDOTHER.DAT resource FDOTHER_EFFECT_SPRITES,
 * loaded once by main. It holds the combat panel (enum effect_sheet_sprite), the warp
 * portal (enum warp_portal_open_anim) and the hit and spell effect frames.
 *
 * "LMI1", uint16 sprite count, then at +6 one 4-byte offset per sprite, counted from the
 * start of the buffer.
 *
 * uint32 because, when it is a pointer, the compiler adds the 6 of the table reads in an
 * instruction of its own, e.g. in fd2_animate_spell_impact_per_target (0x1C688). */
uint32 data_fd2_resource_effect_sheet_ptr;

/* data_fd2_chapter_event_state_ptr @ 0x53AD5
 *
 * CHAPTER_EVENT_STATE_SIZE state bytes of the current chapter, indexed by the tile event
 * number (battle_tile.flags & BATTLE_TILE_EVENT_MASK). Allocated once by main, cleared
 * at the chapter start (0x2060B) and kept in save_battle_state.chapter_event_state.
 *
 * Nonzero at a pickup tile: the pickup is taken (0x1924B, 0x194F3; by an AI unit
 * 0x13D05). fd2_tick_tile_event_animations then draws a chest open, as the next tile id
 * (0x122A2-0x122CD).
 *
 * The chapter event handlers use bytes of their own as once-only marks, counters or a
 * spawn group number, mostly from index 0x10 up (e.g. 0x34B57, 0x34E36). */
uint8 *data_fd2_chapter_event_state_ptr;

/* data_fd2_ui_game_speed_flag @ 0x53AF9
 *
 * Game speed option: 0 = normal, 1 = fast. Toggled in fd2_game_options_menu_loop
 * (0x173A5) and kept in both the save slots and the battle save.
 * An empty save slot picked in the load menu leaves its own byte here
 * (fd2_main_menu_dispatcher), usually 0xFF; the toggle is XOR 1, so any value
 * above 1 never becomes 0 and the option cannot be turned off.
 *
 * When set, AI units act on the map without the combat cinematic: a physical attack
 * (0x154F5) and a spell with an id below 0xA (0x153DE-0x15426; higher ids always do).
 * The sounds for it are the bank data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr. */
uint8 data_fd2_ui_game_speed_flag;

/* data_fd2_chapter_spawn_record_count @ 0x53BE3
 *
 * Copy of chapter_battle_setup.spawn_record_count: the used entries of spawn_records,
 * which are scanned for one spawn group at a time (0x10BCC).
 *
 * The spawn position table has one entry per record in the same order; the positions of
 * the party slots follow them (0x10A5B). */
int32 data_fd2_chapter_spawn_record_count;

/* data_fd2_battle_party_slot_count @ 0x53BE7
 *
 * Copy of chapter_battle_setup.party_slot_count: the entries at the start of
 * data_fd2_battle_runtime_char_array_ptr that fd2_load_chapter_battle_data fills from
 * the party roster.
 *
 * A slot without a party member still takes its entry, zeroed and marked absent
 * (0x10B06-0x10B13). */
int32 data_fd2_battle_party_slot_count;

/* data_fd2_battle_runtime_char_count @ 0x53BEB
 *
 * Used entries of data_fd2_battle_runtime_char_array_ptr: the units of all teams,
 * including dead and absent ones.
 *
 * Starts as data_fd2_battle_party_slot_count (0x1099A); fd2_init_runtime_char_for_battle
 * adds 1 per spawned unit (0x1100B) without checking BATTLE_CHAR_CAPACITY. Restored from
 * the battle save. */
int32 data_fd2_battle_runtime_char_count;

/* data_fd2_battle_turn_counter @ 0x53BEF
 *
 * Number of the current battle turn: 1 at the chapter start (0x2066E), +1 in
 * fd2_run_full_turn_cycle after the enemy phase (0x1A5B9). Compared with
 * chapter_battle_setup.turn_events[].turn (0x1A844).
 *
 * The battle save keeps only the low byte. */
int32 data_fd2_battle_turn_counter;

/* data_fd2_shared_party_total_gold @ 0x53BF3
 *
 * Gold of the party. Signed: the price checks compare it as signed (0x2F2C6, 0x30F44).
 *
 * fd2_chapter_01_init sets it to 0 (0x32969). Kept in both the save slots and the battle
 * save. */
int32 data_fd2_shared_party_total_gold;

/* data_fd2_shared_menu_party_roster_buffer_ptr @ 0x53BF7
 *
 * Address of the permanent party: ROSTER_CHAR_CAPACITY runtime_char records, allocated
 * once by main. data_fd2_shared_menu_party_member_count of them are used.
 *
 * fd2_load_chapter_battle_data copies members into the battle array, and
 * fd2_save_runtime_char_to_template copies them back by character id (0x11555-0x11576).
 * Between two battles the town menu (0x2D195) and the sortie screen (0x2CCD1, 0x2D166)
 * point data_fd2_battle_runtime_char_array_ptr at this buffer.
 *
 * uint32 because several functions, such as fd2_init_runtime_char_from_base_growth,
 * compile differently when it is a pointer. */
uint32 data_fd2_shared_menu_party_roster_buffer_ptr;

/* data_fd2_shared_menu_party_member_count @ 0x53BFB
 *
 * Used entries of data_fd2_shared_menu_party_roster_buffer_ptr, and so the index of the
 * next new member: fd2_init_runtime_char_from_base_growth fills that entry and adds 1
 * (0x112B6, 0x1144C) without checking ROSTER_CHAR_CAPACITY.
 *
 * Set to 0 for a new game (0x25EFA). The saves keep it as a byte. */
int32 data_fd2_shared_menu_party_member_count;

/* data_fd2_graphics_ambient_anim_tick_latch @ 0x53C0F
 *
 * BIOS tick word, sign-extended, at the last advance of
 * data_fd2_graphics_ambient_anim_phase. Set by main (0x25D8B) and by
 * fd2_tick_map_anim_phases (0x129CD).
 *
 * The index advances when more than 4 ticks have passed or the difference is negative,
 * i.e. the tick word went back (0x12995-0x129AA). */
uint32 data_fd2_graphics_ambient_anim_tick_latch;

/* data_fd2_audio_bgm_sequence_handle @ 0x53ED0
 *
 * AIL sequence handle that plays all music, allocated once by main on
 * data_fd2_audio_bgm_driver_handle.
 *
 * NULL without a MIDI driver; BGM_TRACK_STOP (0x259AA) and the options menu (0x17380)
 * pass it to AIL_set_sequence_volume even then. */
void *data_fd2_audio_bgm_sequence_handle;

/* data_fd2_audio_bgm_driver_handle @ 0x53ED8
 *
 * AIL MIDI driver of the music, from AIL_install_MDI_INI; NULL when none was installed.
 * Only main uses it, to allocate data_fd2_audio_bgm_sequence_handle. */
void *data_fd2_audio_bgm_driver_handle;

/* data_fd2_audio_sfx_dig_driver_handle @ 0x53EDC
 *
 * AIL digital driver of the sound effects, from AIL_install_DIG_INI; NULL when none was
 * installed. Only main uses it, to allocate the two sample handles. */
void *data_fd2_audio_sfx_dig_driver_handle;

/* data_fd2_audio_sfx_sample_handle_0 @ 0x53EE4
 *
 * AIL sample handle of fd2_play_sfx_with_handle, which plays most sound effects. NULL
 * without a digital driver.
 *
 * A new sound stops the previous one on the same handle. The second handle,
 * data_fd2_audio_sfx_sample_handle_1, lets another sound play at the same time. */
void *data_fd2_audio_sfx_sample_handle_0;

/* data_fd2_audio_sfx_sample_handle_1 @ 0x53EE8
 *
 * AIL sample handle of fd2_play_sfx_sample_from_bank; see
 * data_fd2_audio_sfx_sample_handle_0. */
void *data_fd2_audio_sfx_sample_handle_1;

/* data_fd2_audio_fdother_sfx_bank_buf_ptr @ 0x53EEC
 *
 * Bank of the common sound effects (enum common_sfx), FDOTHER.DAT resource
 * FDOTHER_COMMON_SFX_BANK, loaded once by main.
 *
 * At +6 a table of uint32 offsets from the start of the bank: sample i runs from offset
 * i to offset i + 1 (0x25AE7-0x25AF8). */
uint8 *data_fd2_audio_fdother_sfx_bank_buf_ptr;

/* data_fd2_audio_bgm_driver_available_flag @ 0x53EF0
 *
 * 1 when main could install the MIDI driver. While it is 0, fd2_set_bgm_track_with_fade
 * loads and starts no track (0x259BA). */
uint8 data_fd2_audio_bgm_driver_available_flag;

/* data_fd2_audio_sfx_driver_available_flag @ 0x53EF1
 *
 * 1 when main could install the digital driver. While it is 0, both sound effect players
 * return at once (0x25AA4, 0x25B53). */
uint8 data_fd2_audio_sfx_driver_available_flag;

/* data_fd2_ui_terrain_hud_user_enabled @ 0x51AAB
 *
 * Terrain panel option: 1 = fd2_render_terrain_info_hud_panel draws the panel, 0 = off.
 * Toggled in fd2_game_options_menu_loop (0x173BA) and kept in both the save slots and the
 * battle save. Like data_fd2_ui_game_speed_flag it cannot be turned off after an empty save
 * slot has left a value above 1 here.
 *
 * The panel also needs data_fd2_ui_play_active_flag. */
uint8 data_fd2_ui_terrain_hud_user_enabled = 1;

/* data_fd2_ui_play_active_flag @ 0x51AAC
 *
 * 0 hides the terrain panel whatever the player's option is; its only reader is
 * fd2_render_terrain_info_hud_panel (0x1AD1B).
 *
 * It is 0 while the player has no control of the battle map: from the end of the player's
 * turn through the other phases (0x135B4-0x135D4, 0x170BA-0x17163, 0x1726B-0x17277), from
 * the end of a battle until the next chapter has started or the game over sequence is done
 * (0x25E0B-0x25E5E, 0x25DDE-0x25DEA), and while a new game or a loaded save slot starts its
 * chapter (0x25F04-0x25F2E, 0x260DE-0x26112). */
uint8 data_fd2_ui_play_active_flag = 1;

/* data_fd2_audio_bgm_enabled_flag @ 0x51E61
 *
 * Music option: 1 = on, 0 = off. Toggled in fd2_game_options_menu_loop, which fades the
 * playing track to BGM_VOLUME_FULL or 0 (0x17364-0x1739A). Kept in both the save slots
 * and the battle save.
 *
 * When it is 0, tracks are still loaded and started, at volume 0 (0x25A3A, 0x25A70). */
uint8 data_fd2_audio_bgm_enabled_flag = 1;

/* data_fd2_audio_sfx_enabled_flag @ 0x51E62
 *
 * Sound effect option: 1 = on, 0 = both sound effect players return at once (0x25AB1,
 * 0x25B60). Toggled in fd2_game_options_menu_loop and kept in both the save slots and
 * the battle save. */
uint8 data_fd2_audio_sfx_enabled_flag = 1;

/* data_fd2_cursor_highlight_sprite_sheet_ptr @ 0x53A4D
 *
 * Address of the cursor and area outline sprites (enum cursor_sprite), FDOTHER.DAT
 * resource FDOTHER_CURSOR_SPRITES, loaded once by main.
 *
 * uint16 width 24, height 24 and sprite count (never read), then at +6 one 4-byte offset
 * per 24x24 sprite, counted from the start of the buffer (0x12783).
 *
 * uint32 because, when it is a pointer, the compiler loads the sprite index before this
 * global in fd2_blit_24x24_at_window_relative_pos (0x12779). */
uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;

/* data_fd2_chapter_battle_setup_ptr @ 0x53A55
 *
 * Battle setup of the current chapter: the tile events and also the turn events, the
 * pickups and the unit spawn records. FDFIELD.DAT resource chapter id *
 * FDFIELD_RESOURCES_PER_CHAPTER + 1 (0x10907); when the battle save is loaded, a new
 * block with a copy of save_battle_state.battle_setup (0x1018B-0x101CF).
 *
 * Not const: a pickup takes the item the unit leaves behind (0x19357), and chapter event
 * handlers set turn_events[].turn to arm later events (0x34AB4, 0x34AC5).
 *
 * fd2_chapter_transition_menu frees the block and sets this to 0 (0x2CB25-0x2CB3C). */
chapter_battle_setup *data_fd2_chapter_battle_setup_ptr;

/* data_fd2_vga_palette_data_ptr @ 0x53A65
 *
 * Current base palette, VGA_DAC_ENTRY_COUNT entries with 6-bit components. The palette
 * functions take the source colours of their DAC writes and fades from it.
 *
 * FDOTHER.DAT resource FDOTHER_BASE_PALETTE for maps and menus; the title and some
 * cinematics load others. fd2_play_game_ending_cinematic keeps the old pointer while the
 * credits palette is in place and then restores it (0x2C24B, 0x2C33B). */
vga_dac_color *data_fd2_vga_palette_data_ptr;

/* data_fd2_tile_attribute_table_ptr @ 0x53A69
 *
 * Tile attributes of the current map, indexed by the tile id (battle_tile.tile_word &
 * BATTLE_TILE_ID_MASK). FDSHAP.DAT resource tile set id * FDSHAP_RESOURCES_PER_TILE_SET +
 * FDSHAP_TILE_ATTRIBUTES (0x1096F, 0x1026B).
 *
 * Always loaded together with the tile images, data_fd2_battle_scene_tile_gfx_ptr. */
tile_attribute *data_fd2_tile_attribute_table_ptr;

/* data_fd2_graphics_palette_remap_tables_base @ 0x53A6D
 *
 * Address of the palette-remap tables (layout at enum palette_remap_ramp), FDOTHER.DAT
 * resource FDOTHER_PALETTE_REMAP_TABLES, loaded once by main. Used to tint the marked
 * tiles of the battle map and by the spell and warp effects.
 *
 * uint32 because the table lookups in spellcin.c compile to another instruction order
 * when it is a pointer. */
uint32 data_fd2_graphics_palette_remap_tables_base;

/* data_fd2_chinese_font_sheet @ 0x53A75
 *
 * Font of the dialog text, FDOTHER.DAT resource FDOTHER_CHINESE_FONT, loaded once by
 * main: 1bpp 16x16 glyphs of 32 bytes, indexed by the glyph codes of the text.
 *
 * Glyphs 0 to 9 are the digits: fd2_display_dialog_scene draws a number with the digit
 * value as the glyph index (0x1610A-0x16113). */
uint8 *data_fd2_chinese_font_sheet;

/* data_fd2_current_chapter_text_ptr @ 0x53A79
 *
 * Dialog text of the current chapter: FDTXT.DAT entry chapter id + 1, loaded with the
 * battle data (0x108AF, 0x101E1).
 *
 * An int16 table, indexed by page number, of byte offsets from the start of the buffer,
 * then the int16 text codes and opcodes of the pages (enum dialog_opcode).
 *
 * Entries beyond the 30 chapters: fd2_play_final_chapter_30_ending loads entry 31 (enum
 * ending_text_page, 0x2C435), and fd2_chapter_01_init loads entries 33 and 32 for its
 * prologue scenes (0x32326, 0x3252E). */
int16 *data_fd2_current_chapter_text_ptr;

/* data_fd2_all_game_text_ptr @ 0x53A7D
 *
 * Text used in every chapter (enum game_text_page), FDTXT.DAT entry FDTXT_ALL_GAME_TEXT,
 * loaded once by main. Same layout as data_fd2_current_chapter_text_ptr. */
int16 *data_fd2_all_game_text_ptr;

/* data_fd2_ui_anim_sprite_sheet_ptr @ 0x53A81
 *
 * Address of the user interface sprites (enum ui_sprite), FDOTHER.DAT resource
 * FDOTHER_UI_ANIM_SPRITES, loaded once by main: dialog frame, status and inventory
 * panels, digits and others.
 *
 * "LMI1", uint16 sprite count, then at +6 one 4-byte offset per sprite, counted from the
 * start of the buffer.
 *
 * uint32 because, when it is a pointer, the compiler adds the 6 of the table reads in an
 * instruction of its own, e.g. in fd2_render_signed_modifier_with_icon. */
uint32 data_fd2_ui_anim_sprite_sheet_ptr;

/* data_fd2_menu_dialog_box_sprite_sheet_ptr @ 0x53A89
 *
 * Sprites of the four-way command and option menus and of the yes/no prompt, FDOTHER.DAT
 * resource FDOTHER_MENU_DIALOG_BOX_SPRITES, loaded once by main.
 *
 * Starts with an int32 table of offsets from the start of the buffer (0x17513), without a
 * header in front. Each option has three sprites, group * 3 + n: n = 0 normal, 1 the
 * other blink frame of the selected option, 2 disabled (0x174FF-0x17511). */
uint8 *data_fd2_menu_dialog_box_sprite_sheet_ptr;

/* data_fd2_input_int16_regs @ 0x53A8D
 *
 * Registers of every int386 call of the game, used as input and output: INT 10h for the
 * video mode and INT 16h for the keyboard.
 *
 * After a key read, AL is the character and AH the scan code
 * (data_fd2_input_last_key_pressed and data_fd2_input_key_input_mode in input.h). The
 * input functions replace AH to treat one key as another (0x11B25, 0x11B38). */
union REGS data_fd2_input_int16_regs;

/* data_fd2_battle_map_width_tiles @ 0x53AC1
 *
 * Width of the current battle map in tiles, and so the row stride of the map: tile index
 * = y * width + x. Copied from battle_tile_map.width together with
 * data_fd2_battle_map_height_tiles. */
int32 data_fd2_battle_map_width_tiles;

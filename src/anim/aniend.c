/*
 * aniend.c — GAME CLEAR ending cutscene + post-game clear-record menu.
 *
 * The post-victory lifecycle screen: plays the multi-phase ending cinematic
 * (title splash, mid ANI, vertical credit scroll with scripted SFX/palette
 * swaps, red fade-out), reveals the clear-status panel, reads FD2.SAV to
 * decide whether the menu has 2 or 3 options, then runs the up/down/commit
 * menu loop and returns the chosen index.
 */

#include "fd2.h"
#include <dos.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

/* ----------------------------------------------------------------
 * fd2_title_attract_and_main_menu @ 0x1F894  (1 caller)
 *
 * Title-screen attract cinematic + main menu. Despite the "ending" art it
 * draws from, this is the top-level menu screen, not a post-clear-only path.
 *
 * Sole caller: fd2_main_menu_dispatcher @ 0x25EBB, called
 * UNCONDITIONALLY at the top of the dispatcher (call site 0x25EC8) on every
 * return to the top level. Its EAX return selects the dispatcher branch:
 *   0 -> NEW GAME ; 1 -> CONTINUE (save-slot loader) ; 2 -> continue an
 *   already-completed game (full engine reload). The 3rd option only appears
 *   when FD2.SAV holds a finished save (Phase 8).
 *
 * Phases (see plate @ 0x1F894 for full per-address breakdown):
 *   1  Setup: copy ending_music_trigger_frames[15] to stack.
 *   2  Title splash: FDOTHER.DAT[0x4A] sprite + [0x4C] palette, fade in/out.
 *   3  Mid ANI: ANI sequence 3, palette FDOTHER.DAT[0x63].
 *   4  Build 234KB scroll panel from FDOTHER.DAT[0x45..0x49] (5 segments).
 *   5  Scroll credits down from row 0x217..0; scripted cinematic inserts +
 *      music_trigger_frames-driven SFX/palette swaps; early-skip on keypress.
 *   6  Red-tint fade to black.
 *   7  Clear-status panel: FDOTHER.DAT[7] sprite + [8] palette, zoom-in ANI.
 *   8  FD2.SAV read: decrypt + checksum; if ok menu_options=2, and if
 *      current_chapter_id (save[0x30C5]) != 0xFF then menu_options=3.
 *   9  Menu loop: INT 16h key read; up/down move cursor (wrap), Enter/Space/
 *      0xE0/0x52 commit.
 *  10  Commit highlight blink (4x).
 *  11  Cleanup; tail-jumps the shared epilogue -> returns active_idx_var.
 *
 * Returns: final menu selection (0..menu_options-1).
 *
 * NOTE: the decompiler tracks the [0x53A65] global (data_fd2_vga_palette_data_ptr)
 * as a stale local ("frame_buf"); every such site is the palette-data global,
 * which is both passed as the load buffer and assigned the load result.
 * ---------------------------------------------------------------- */
int /* enum title_menu_choice */ fd2_title_attract_and_main_menu(void)
{
    uint8 *sfx_bank;
    uint8 *scroll_segment_buf;   /* title sprite reused as 5-segment loader buf */
    uint8 *panel_buf;            /* 234KB assembled vertical-scroll image       */
    uint8 *ptr_00;               /* clear-status panel sprite sheet             */
    uint8 *save_buf;
    int music_trigger_frames[sizeof(data_fd2_animation_title_attract_flash_trigger_rows) / sizeof(int32)];
    int menu_options;
    int exit_flag;
    int active_idx_var;
    int next_idx;
    int i;
    int iVar4;
    int uVar5;
    uint32 row_offset;
    uint32 checksum;
    uint32 anim_idx;
    uint32 ms_per_frame;
    uint32 palette_idx_arg;
    uint32 img_a;
    uint32 img_b;
    uint8 music_step;
    uint8 music_idx;
    int k;

    menu_options = 1;
    exit_flag = 0;
    music_step = ATTRACT_FLASH_HOLD_ROWS + 1;   /* no flash in progress */
    music_idx = 0;
    active_idx_var = 0;

    for (k = 0; k < (int)(sizeof(data_fd2_animation_title_attract_flash_trigger_rows) / sizeof(int32)); k++) {
        music_trigger_frames[k] = data_fd2_animation_title_attract_flash_trigger_rows[k];
    }

    /* Phase 2 -- title splash */
    sfx_bank = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_TITLE_SFX_BANK);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_TITLE_SPLASH_PALETTE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    scroll_segment_buf = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_TITLE_SPLASH_IMAGE);
    fd2_rle_blit_sprite((uint32)scroll_segment_buf, 0, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    fd2_wait_n_bios_ticks(1);
    fd2_wait_n_bios_ticks(0x1E);
    fd2_play_palette_fade_to_black();

    /* Phase 3 -- mid ANI */
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_ANI_PALETTE);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_play_ani_file_animation_sequence(ANI_TITLE_ATTRACT, 0x5A, 1);
    fd2_play_palette_fade_to_black();

    /* Phase 4 -- build scrollable panel */
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    panel_buf = (uint8 *)malloc(ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);
    memset(panel_buf, 0, ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);
    for (iVar4 = 0; iVar4 < (int)ATTRACT_SCROLL_SEGMENT_COUNT; iVar4++) {
        scroll_segment_buf = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)scroll_segment_buf, iVar4 + FDOTHER_ATTRACT_SCROLL_SEGMENTS);
        fd2_rle_blit_sprite((uint32)scroll_segment_buf, 0, iVar4 * ATTRACT_SCROLL_SEGMENT_ROWS,
                            (uint32)panel_buf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    }
    fd2_clear_keyboard_buffer();
    if (data_fd2_battle_runtime_char_array_ptr != (runtime_char *)0) {
        free(data_fd2_battle_runtime_char_array_ptr);
    }
    data_fd2_battle_runtime_char_array_ptr = (runtime_char *)malloc(2 * RUNTIME_CHAR_SIZE);

    /* Phase 5 -- scrolling-credit countdown */
    for (iVar4 = ATTRACT_SCROLL_START_ROW; iVar4 >= 0; iVar4--) {
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH,
                           (uint32)panel_buf + (uint32)(iVar4 * 0x140),
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        if (iVar4 == ATTRACT_SCROLL_START_ROW) {
            fd2_play_palette_fade_in();
        }
        row_offset = (uint32)(iVar4 * 0x140);
        if (iVar4 == 0x19) {
            palette_idx_arg = FDOTHER_BASE_PALETTE;
            ms_per_frame = 0xF;
            anim_idx = ANI_HIDDEN_STAGE_UNLOCK;
            fd2_load_and_fade_in_cinematic_image(anim_idx, ms_per_frame, palette_idx_arg);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)panel_buf + row_offset,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_play_palette_fade_in();
        } else {
            if (iVar4 == 0x14A) {
                fd2_play_palette_fade_to_black();
                fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_1_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);
                palette_idx_arg = FDOTHER_BASE_PALETTE;
                ms_per_frame = 0x32;
                anim_idx = ANI_ATTRACT_INSERT_1_PART_2;
                fd2_load_and_fade_in_cinematic_image(anim_idx, ms_per_frame, palette_idx_arg);
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)panel_buf + row_offset,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                    (uint32)data_fd2_string_resource_filename_fdother_dat,
                    (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
                fd2_play_palette_fade_in();
            } else if (iVar4 == 0xD2) {
                fd2_play_palette_fade_to_black();
                fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_2_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);
                palette_idx_arg = FDOTHER_BASE_PALETTE;
                ms_per_frame = 0x32;
                anim_idx = ANI_ATTRACT_INSERT_2_PART_2;
                fd2_load_and_fade_in_cinematic_image(anim_idx, ms_per_frame, palette_idx_arg);
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)panel_buf + row_offset,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                    (uint32)data_fd2_string_resource_filename_fdother_dat,
                    (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
                fd2_play_palette_fade_in();
            } else if (iVar4 == 0x6E) {
                fd2_play_palette_fade_to_black();
                palette_idx_arg = FDOTHER_ATTRACT_ANI_PALETTE;
                ms_per_frame = 0x5A;
                anim_idx = ANI_ATTRACT_INSERT_3;
                fd2_load_and_fade_in_cinematic_image(anim_idx, ms_per_frame, palette_idx_arg);
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)panel_buf + row_offset,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                    (uint32)data_fd2_string_resource_filename_fdother_dat,
                    (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
                fd2_play_palette_fade_in();
            } else if (iVar4 == 0x1C2) {
                img_b = FDOTHER_ATTRACT_ANI_PALETTE;
                img_a = FDOTHER_ATTRACT_OPENING_IMAGE;
                fd2_display_cinematic_image_with_fade(img_a, img_b,
                                                      (uint32)panel_buf, iVar4);
            } else if (iVar4 == 10) {
                img_b = FDOTHER_TITLE_SPLASH_PALETTE;
                img_a = FDOTHER_ATTRACT_CLOSING_IMAGE;
                fd2_display_cinematic_image_with_fade(img_a, img_b,
                                                      (uint32)panel_buf, iVar4);
            }
        }
        if (iVar4 == music_trigger_frames[music_idx]) {
            music_step = 0;
            fd2_play_sfx_with_handle((uint32)sfx_bank, 0, 1);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_FLASH_PALETTE);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
            music_idx = music_idx + 1;
        }
        if (music_step == ATTRACT_FLASH_HOLD_ROWS) {
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
        }
        music_step = music_step + 1;
        delay(0x1E);
        if (iVar4 == 0) {
            delay(1000);
        }
        if (fd2_check_keyboard_buffer_nonempty() != 0) {
            break;
        }
    }

    /* Phase 6 -- wash the screen from the scroll palette into solid red */
    for (uVar5 = PALETTE_BLEND_FULL; uVar5 >= 0; uVar5--) {
        fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX, (uint32)uVar5, 0x3F, 0, 0);
        delay(8);
    }
    delay(100);
    fd2_clear_keyboard_buffer();
    free(panel_buf);
    free(scroll_segment_buf);

    /* Phase 7 -- clear-status panel reveal */
    ptr_00 = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_TITLE_MENU_SPRITES);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_TITLE_MENU_PALETTE);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_play_ani_file_animation_sequence(ANI_TITLE_MENU_REVEAL, 0xF, 1);
    fd2_play_sfx_sample_from_bank((uint32)sfx_bank, 3, 1);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, (uint32)ptr_00, 0);
    for (uVar5 = 0; uVar5 < (int)PALETTE_BLEND_FULL + 1; uVar5++) {
        fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX, (uint32)uVar5, 0x38, 0x3C, 0x3F);
        delay(8);
    }
    fd2_clear_keyboard_buffer();

    /* Phase 8 -- FD2.SAV read for completion check */
    save_buf = (uint8 *)fopen("FD2.SAV", "rb");
    if (save_buf != (uint8 *)0) {
        FILE *fp;
        fp = (FILE *)save_buf;
        save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
        fread(save_buf, 1, SAVE_FILE_SIZE, fp);
        fclose(fp);
        fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
        checksum = fd2_save_compute_checksum((uint32)save_buf, SAVE_FILE_SIZE);
        if (checksum == *(uint32 *)(save_buf + SAVE_FILE_CHECKSUM_OFFSET)) {
            menu_options = 2;
            /* chapter byte of the field-menu state block; SAVE_SLOT_EMPTY when never written */
            if (((save_battle_state *)save_buf)->scalars.chapter_id != SAVE_SLOT_EMPTY) {
                menu_options = 3;
            }
        }
        free(save_buf);
    }

    /* Phase 9 -- 3/2-option menu loop.
       active_idx_var (the EBP state register) is mutated in place by each
       arrow branch; the commit branch sets exit_flag. The middle arg
       0xFFFFFFFF passed in Phase 10 is the "no highlight" sentinel. */
    fd2_render_title_menu_options((uint32)ptr_00, 0, menu_options);
    while (exit_flag == 0) {
        fd2_render_title_menu_options((uint32)ptr_00, active_idx_var, menu_options);
#ifdef FD2_REPLAY
        fd2_replay_pump();   /* non-polling read: ensure a scripted key is ready */
#endif
        data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
        int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                     (union REGS *)&data_fd2_input_last_key_pressed);
        next_idx = menu_options - 1;
        if (data_fd2_input_key_input_mode == SCANCODE_UP) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 2, 1);
            if (active_idx_var != 0) {
                active_idx_var = active_idx_var - 1;
            } else {
                active_idx_var = next_idx;
            }
        } else if (data_fd2_input_key_input_mode == SCANCODE_DOWN) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 2, 1);
            if (active_idx_var == next_idx) {
                active_idx_var = active_idx_var ^ next_idx;
            } else {
                active_idx_var = active_idx_var + 1;
            }
        } else if (data_fd2_input_last_key_pressed == '\r'
                   || data_fd2_input_last_key_pressed == ' '
                   || data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
                   || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 1, 1);
            exit_flag = 1;
        }
    }

    /* Phase 10 -- commit highlight blink */
    for (i = 0; i < 4; i++) {
        fd2_render_title_menu_options((uint32)ptr_00, TITLE_MENU_NO_HIGHLIGHT, menu_options);
        delay(0x50);
        fd2_render_title_menu_options((uint32)ptr_00, active_idx_var, menu_options);
        delay(0x50);
    }

    /* Phase 11 -- cleanup + tail */
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    free(ptr_00);
    fd2_play_sfx_with_handle((uint32)sfx_bank, SFX_STOP, 1);
    free(sfx_bank);
    return active_idx_var;
}

/* ----------------------------------------------------------------
 * fd2_play_game_over_sequence @ 0x22E5C  (1 caller)
 *
 * Plays the game-over screen after a lost battle. The sole caller is main
 * (call site 0x25BF4), when data_fd2_battle_end_code is BATTLE_END_DEFEAT:
 * the protagonist (Sol, entry 0 of the runtime char array) died
 * (fd2_check_battle_end_condition), or a chapter's post-action handler
 * declared defeat. main then resets the end code and goes back to the
 * title menu.
 *
 * Sequence:
 *   - fade the BGM out and wait 1 BIOS tick
 *   - fade the palette to black, load the game-over sprite sheet
 *     (FDOTHER.DAT resource FDOTHER_GAME_OVER_SPRITES)
 *   - clear the screen, draw sprite 0, fade the palette back in,
 *     hold 9 ticks
 *   - draw sprite 1 over sprite 0 (no clear in between), hold 36 ticks
 *   - free the sprite sheet
 *
 * The original ends with PUSH EBX / JMP 0x15E94, reusing the free() call and
 * epilogue of fd2_cleanup_dialog_sprite_buffer (0x22EF0-0x22EF1); the plain
 * free() call below does the same.
 * ---------------------------------------------------------------- */
void fd2_play_game_over_sequence(void)
{
    uint32 sprite_sheet;

    /* The loop count 1 is unused: BGM_TRACK_STOP takes the fade-out branch
     * of fd2_set_bgm_track_with_fade (0x259A1) before the count is read. */
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1);
    fd2_wait_n_bios_ticks(1);
    fd2_play_palette_fade_to_black();
    sprite_sheet = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_GAME_OVER_SPRITES);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_blit_indexed_sprite(sprite_sheet, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    fd2_wait_n_bios_ticks(9);
    fd2_blit_indexed_sprite(sprite_sheet, 1, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_wait_n_bios_ticks(36);
    free((void *)sprite_sheet);
}

/* ----------------------------------------------------------------
 * fd2_play_chapter_21_hidden_stage_unlock_cinematic @ 0x24336  (1 caller)
 *
 * Chapter-21 hidden-stage UNLOCK cinematic (not a chapter intro: it runs at
 * chapter-21 END, after the player is granted item 100 = sky key / 天空之鑰).
 *
 * Sole caller: fd2_chapter_21_end @ 0x240FA (call site 0x242C9), reached only
 * after the chapter-21 hidden-stage 6-item collection unlock (items 0xD1..0xD6).
 * Plays a 101-frame (0x65) sprite slideshow off FDOTHER.DAT[0x22], with a
 * mid-show white flash between the two frame phases.
 *
 * Sequence:
 *   - pan cursor/window to (0xE, 8)
 *   - malloc a 64000-byte workspace, snapshot the live VGA framebuffer into it
 *   - load FDOTHER.DAT[0x22] sprite sheet, blit base frame 0 into the workspace
 *   - Phase 1 (frames 1..0x44, with palette cycling each frame):
 *       copy workspace -> large_game_state_buffer, blit frame, copy to 0xA0000,
 *       advance palette cycle, hold 3 ticks, drain keyboard
 *   - play ANI sequence 0; flash white (palette +0x3F, hold 100), restore
 *     (palette +0, hold 500)
 *   - Phase 2 (frames 0x45..0x64, no palette cycling): same blit/copy, hold 3
 *     ticks, drain keyboard
 *   - free workspace + sprite sheet, then composite battle frame 0
 *
 * The large_game_state_buffer global holds a scratch address used as the blit
 * scratch (read/written as a raw far buffer, like 0xA0000). The tail call to
 * fd2_composite_battle_frame_zero compiles (in the original) into a JMP that
 * replaces the epilogue; the plain call below is the functional equivalent.
 * ---------------------------------------------------------------- */
void fd2_play_chapter_21_hidden_stage_unlock_cinematic(void)
{
    void *workspace;
    uint32 sheet;
    uint32 sprite_idx;

    fd2_pan_cursor_and_window(0xE, 8);
    workspace = malloc(SCREEN_SIZE);
    memmove(workspace, (void *)SCREEN_BASE, SCREEN_SIZE);
    sheet = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM);
    fd2_blit_indexed_sprite(sheet, 0, (int)workspace, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);

    /* Phase 1 — frames 1..0x44 with palette cycling */
    for (sprite_idx = 1; (int)sprite_idx < 0x45; sprite_idx++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, workspace, SCREEN_SIZE);
        fd2_blit_indexed_sprite(sheet, sprite_idx,
                                (int)data_fd2_graphics_work_area_ptr, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        memmove((void *)SCREEN_BASE, (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_update_palette_cycle_anim();
        fd2_wait_n_bios_ticks(3);
        fd2_clear_keyboard_buffer();
    }

    fd2_play_ani_file_animation_sequence(ANI_HIDDEN_STAGE_UNLOCK, 0xF, 0);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
    delay(100);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    delay(500);

    /* Phase 2 — frames 0x45..0x64 without palette cycling */
    for (; (int)sprite_idx < 0x65; sprite_idx++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, workspace, SCREEN_SIZE);
        fd2_blit_indexed_sprite(sheet, sprite_idx,
                                (int)data_fd2_graphics_work_area_ptr, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        memmove((void *)SCREEN_BASE, (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_wait_n_bios_ticks(3);
        fd2_clear_keyboard_buffer();
    }

    free(workspace);
    free((void *)sheet);
    fd2_composite_battle_frame_zero();
}

/* ----------------------------------------------------------------
 * fd2_play_game_ending_cinematic @ 0x2BCE5  (2 callers)
 *
 * Callers: fd2_chapter_27_end @ 0x250CC (BAD path — no sky key, 悠妮 alone
 *          game over, short ending) and fd2_chapter_30_end @ 0x25757 (GOOD
 *          path — final boss killed, full ending + 20-char credit roll).
 *
 * The whole branch structure pivots on current_chapter_id == 0x1A: the BAD
 * path takes the == 0x1A side of every dialog dispatch; the GOOD path takes
 * the else side and reaches the post-fd2_play_final_chapter_30_ending credit
 * roll (the BAD path's chapter_27_end never sets up the conditions to reach
 * here with a non-0x1A id... but the code itself runs the same tail either
 * way once invoked — faithfully reproduced).
 *
 * Phases (see plate @ 0x2BCE5 for the full per-address breakdown):
 *   - copy the three 20-byte per-duel credit-roll tables to the stack
 *   - malloc a 320KB scroll workspace + a 64000-byte VGA backup
 *   - title frame (FDOTHER.DAT[0x36] frame 0), fade in, mid ANI seq 2
 *   - highlight frame 9 + fade-down, dialog dispatch 1
 *   - 3x full palette fade, sprite cycling 0x0C..0x6C, dialog dispatch 2
 *   - 0x28-iteration horizontal-scroll duel intro (var_14/var_18 offsets)
 *   - dialog dispatch 3
 *   - 200-iteration scroll with a trailing palette fade-out (rows >0x87)
 *   - fd2_play_final_chapter_30_ending()
 *   - BGM transition image (FDOTHER.DAT[0x3C]), credits BGM
 *   - 20-char credit roll: per duel, derive runtime_char[0]/[1] team+portrait
 *     from the top/bottom tables (TEAM_PLAYER if id < UNIT_ENEMY_ID_BASE, else TEAM_ENEMY) and the
 *     scripted-cinematic mode from the scripted table, run a scripted duel,
 *     then show the credit sprite frame and fade
 *   - final ending image (FDOTHER.DAT[0x3B])
 *
 * Resource handles in the credit roll, exactly as the machine code uses them
 * (note these run opposite to the obvious name->index reading): res_3a =
 * FDOTHER.DAT[0x3A] is the sprite atlas passed to fd2_blit_indexed_sprite,
 * while res_39 = FDOTHER.DAT[0x39] is assigned to the VGA palette-data global
 * (and is the one freed after the loop); res_3a is intentionally leaked, as
 * in the original. The EBP-saved data_fd2_vga_palette_data_ptr is restored at
 * the top of every credit-roll iteration (and once after the loop).
 *
 * data_fd2_vga_palette_data_ptr is the 0x53A65 global; the decompiler tracks
 * it as a stale local in places, but every such site is this palette-data
 * global.
 * ---------------------------------------------------------------- */
void fd2_play_game_ending_cinematic(void)
{
    uint8 *workspace;          /* 320KB scroll/compose workspace               */
    void  *vga_backup;         /* 64000-byte snapshot of the title frame       */
    uint8 *sheet;              /* FDOTHER.DAT[0x36] character-endings atlas     */
    uint32 res_3a;             /* FDOTHER.DAT[0x3A] — credit-roll blit atlas    */
    uint32 res_39;             /* FDOTHER.DAT[0x39] — assigned to palette ptr   */
    uint32 res_3b;             /* FDOTHER.DAT[0x3B] — final ending image        */
    uint32 res_3c;             /* FDOTHER.DAT[0x3C] — BGM-transition image      */
    uint32 saved_palette_ptr;  /* EBP — saved data_fd2_vga_palette_data_ptr     */
    uint8  top_tbl[20];        /* top-half portrait ids per duel                */
    uint8  bottom_tbl[20];     /* bottom-half portrait ids per duel             */
    uint8  scripted_tbl[20];   /* scripted_cinematic mode per duel              */
    uint32 v;                  /* palette brightness sweep                      */
    uint32 brightness_sub;     /* 200-loop fade-out accumulator                 */
    uint32 sprite_idx;
    uint32 portrait_id;
    uint32 page_idx;
    int32  off_down;           /* var_14 — descending sprite x offset           */
    int32  off_up;             /* var_18 — ascending sprite x offset            */
    int    i;
    int    k;

    /* copy the three 20-byte per-duel tables to the stack */
    for (k = 0; k < 20; k++) {
        top_tbl[k] = data_fd2_chapter_ending_credit_roll_top_portrait_id_table[k];
    }
    for (k = 0; k < 20; k++) {
        bottom_tbl[k] = data_fd2_chapter_ending_credit_roll_bottom_portrait_id_table[k];
    }
    for (k = 0; k < 20; k++) {
        scripted_tbl[k] = data_fd2_chapter_ending_credit_roll_scripted_outcome_table[k];
    }

    off_down = 0x122;
    off_up   = 0x50;

    workspace  = (uint8 *)malloc(COMPOSITE_AREA_SIZE);
    vga_backup = malloc(SCREEN_SIZE);
    memset(vga_backup, 0, SCREEN_SIZE);

    /* title frame, fade out/in, mid ANI */
    sheet = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_ENDING_SPRITES);
    fd2_blit_indexed_sprite((uint32)sheet, 0, (int)vga_backup, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_to_black();
    memmove((void *)SCREEN_BASE, vga_backup, SCREEN_SIZE);
    fd2_play_palette_fade_in();
    delay(1000);
    fd2_play_ani_file_animation_sequence(ANI_GAME_ENDING, 100, 0);

    /* highlight frame 9 + fade-down */
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
    memmove((void *)SCREEN_BASE, vga_backup, SCREEN_SIZE);
    fd2_blit_indexed_sprite((uint32)sheet, 9, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    for (v = VGA_DAC_COMPONENT_MAX; (int)v >= 0; v--) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, v);
        delay(4);
    }
    delay(2000);

    /* dialog dispatch 1 */
    if (data_fd2_chapter_current_chapter_id == CH27) {
        page_idx = 0x11;
        portrait_id   = CHAR_ARES;
    } else {
        fd2_show_portrait_dialog_with_input(CHAR_LORNA_HOLY_KNIGHT, 2);
        fd2_show_portrait_dialog_with_input(CHAR_JONAH, 3);
        fd2_show_portrait_dialog_with_input(CHAR_SAINT_KOLAS, 4);
        fd2_show_portrait_dialog_with_input(UNIT_THUNDER_DRAGON, 5);
        page_idx = 6;
        portrait_id   = CHAR_SOL_SWORD_MASTER;
    }
    fd2_show_portrait_dialog_with_input(portrait_id, page_idx);
    delay(500);

    /* 3x full palette fade + 200ms hold */
    for (i = 0; i < 3; i++) {
        for (v = VGA_DAC_COMPONENT_MAX; (int)v >= 0; v--) {
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, v);
            delay(4);
        }
        delay(200);
    }

    /* sprite cycling 0x0C..0x6C */
    for (sprite_idx = 0xC; (int)sprite_idx < 0x6D; sprite_idx++) {
        fd2_blit_indexed_sprite((uint32)sheet, sprite_idx, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        delay(0x14);
    }
    memmove((void *)SCREEN_BASE, vga_backup, SCREEN_SIZE);

    /* dialog dispatch 2 */
    if (data_fd2_chapter_current_chapter_id == CH27) {
        fd2_show_portrait_dialog_with_input(CHAR_JONAH, 0x12);
        fd2_show_portrait_dialog_with_input(CHAR_SYLPHA, 0x13);
        page_idx = 0x14;
        portrait_id   = CHAR_SAINT_KOLAS;
    } else {
        page_idx = 7;
        portrait_id   = CHAR_BECKWITH_SNIPER;
    }
    fd2_show_portrait_dialog_with_input(portrait_id, page_idx);
    delay(2000);

    /* 0x28-iteration horizontal-scroll duel intro */
    for (i = 0; i < 0x28; i++) {
        fd2_blit_rectangle((uint32)workspace + PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0), COMPOSITE_AREA_PITCH, (uint32)vga_backup,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite((uint32)sheet, i % 4 + 1,
                                off_down + (int)workspace, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)sheet, i % 4 + 5,
                                off_up + (int)workspace, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        off_up = off_up + 2;
        if (i < 0x19) {
            off_down = off_down - 4;
        } else {
            off_down = off_down - 2;
        }
        delay(0x14);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace + PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH / 2, 0),
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }

    memmove(workspace, vga_backup, SCREEN_SIZE);
    fd2_blit_indexed_sprite((uint32)sheet, 1, (int)workspace, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_indexed_sprite((uint32)sheet, 5, (int)workspace, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);

    /* dialog dispatch 3 */
    if (data_fd2_chapter_current_chapter_id == CH27) {
        fd2_show_portrait_dialog_with_input(CHAR_SOL_SWORD_MASTER, 0x15);
        fd2_show_portrait_dialog_with_input(CHAR_ARES_HOLY_KNIGHT, 0x16);
        page_idx = 0x17;
        portrait_id   = CHAR_SOL_SWORD_MASTER;
    } else {
        fd2_show_portrait_dialog_with_input(CHAR_SOL_SWORD_MASTER, 8);
        page_idx = 9;
        portrait_id   = CHAR_ARES_HOLY_KNIGHT;
    }
    fd2_show_portrait_dialog_with_input(portrait_id, page_idx);

    /* 200-iteration scroll with trailing palette fade-out (rows > 0x87) */
    brightness_sub = 0;
    for (i = 0; i < 200; i++) {
        memmove(workspace, vga_backup, SCREEN_SIZE);
        fd2_blit_indexed_sprite((uint32)sheet, i % 4 + 1, (int)workspace, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)sheet, i % 4 + 5, (int)workspace, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        delay(0x14);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        if (i > 0x87) {
            brightness_sub = brightness_sub + 1;
        }
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, brightness_sub);
    }

    free(workspace);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);

    fd2_play_final_chapter_30_ending();

    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1);
    fd2_wait_n_bios_ticks(0x32);
    res_3c = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_ENDING_CREDITS_INTRO_IMAGE);
    fd2_rle_blit_sprite(res_3c, 0, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    fd2_set_bgm_track_with_fade(BGM_TRACK_TITLE, BGM_LOOP_FOREVER);
    fd2_wait_n_bios_ticks(0x50);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);

    res_3a = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, res_3c, FDOTHER_ENDING_CREDITS_SPRITES);
    /* the 0x39 load's buf arg is the still-zero res_39 slot, not res_3a
       (matches the machine code's [ESP+0x40]==0 at this point) */
    res_39 = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_ENDING_CREDITS_PALETTE);

    /* 20-char credit roll (good ending only reaches the post-final tail) */
    saved_palette_ptr = (uint32)data_fd2_vga_palette_data_ptr;
    for (v = 0; (int)v < (int)sizeof(data_fd2_chapter_ending_credit_roll_top_portrait_id_table); v++) {
        data_fd2_vga_palette_data_ptr = (vga_dac_color *)saved_palette_ptr;

        if (top_tbl[v] < (int)UNIT_ENEMY_ID_BASE) {
            data_fd2_battle_runtime_char_array_ptr->team = TEAM_PLAYER;
        } else {
            data_fd2_battle_runtime_char_array_ptr->team = TEAM_ENEMY;
        }
        data_fd2_battle_runtime_char_array_ptr->form_id = top_tbl[v];

        if (bottom_tbl[v] < (int)UNIT_ENEMY_ID_BASE) {
            data_fd2_battle_runtime_char_array_ptr[1].team = TEAM_PLAYER;
        } else {
            data_fd2_battle_runtime_char_array_ptr[1].team = TEAM_ENEMY;
        }
        data_fd2_battle_runtime_char_array_ptr[1].form_id = bottom_tbl[v];

        data_fd2_battle_scripted_cinematic_mode_or_terrain_idx = scripted_tbl[v];
        fd2_play_full_combat_cinematic(0, 1);

        data_fd2_vga_palette_data_ptr = (vga_dac_color *)res_39;
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
        fd2_wait_n_bios_ticks(0x14);
        fd2_blit_indexed_sprite(res_3a, v, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_wait_n_bios_ticks(0x4E);
        fd2_play_palette_fade_to_black();
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    }
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)saved_palette_ptr;

    free((void *)res_39);
    fd2_wait_n_bios_ticks(0x32);
    res_3b = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, res_3a, FDOTHER_ENDING_FINAL_IMAGE);
    fd2_rle_blit_sprite(res_3b, 0, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    free((void *)res_3b);
}


/* ----------------------------------------------------------------
 * fd2_play_final_chapter_30_ending @ 0x2C405  (1 caller)
 *
 * Sole caller: fd2_play_game_ending_cinematic @ 0x2BCE5 (call site 0x2C18F,
 * just before the 20-character credit roll).
 *
 * Final chapter-30 ending: the farewell narration, then one card for every
 * party member with the pose show, the portrait, the name, the job and the
 * character's epilogue.
 *   - Loads the CH30_ENDING_MAP battle data and sets the dialog portrait
 *     blit offset to row 10, column 8.
 *   - Draws text page ENDING_TEXT_FAREWELL_NARRATION into a 700-row
 *     workspace and scrolls it up one row per tick for 500 ticks. The
 *     palette darkens by 1 every 5 ticks during the first 200 ticks (down
 *     to 0) and brightens by 1 every 5 ticks after tick 300.
 *   - Draws the FDOTHER_CH30_ENDING_BACKDROP image into the backdrop buffer
 *     and starts BGM_TRACK_FINAL_ENDING.
 *   - Walks the party from the last member down to index 0. Indexes 0 and
 *     1 show each other's character, so the card of party slot 0 comes
 *     last. For every card:
 *       * loads the idle and attack FIGANI.DAT sheets of the member's form,
 *         plays the intro zoom, holds the idle pose for 20 ticks, then plays
 *         the first part of the attack sheet with each frame's hold_count;
 *       * copies the backdrop, loads the DATO.DAT portrait and draws the
 *         portrait frame;
 *       * runs 220 ticks (440 for the last card, loop index 0). Every tick
 *         redraws the card: the portrait (eyes closed while the blink
 *         countdown is below 2), the idle pose, the name and job labels and
 *         values, and the epilogue page char_id + ENDING_TEXT_CHAR_EPILOGUE_BASE.
 *         From tick 220 on the epilogue is replaced by ENDING_TEXT_FINAL_CODA,
 *         so only the last card shows it;
 *       * fades to black.
 *   - A key press during a card sets the loop index to 1 without ending
 *     the card. The next card is then the last one (index 0), so the key
 *     skips every card in between; pressed during the last card it shows
 *     the last card once more.
 *
 * Resources: TAI.DAT[TAI_EMPTY] (name banner of the intro zoom: draws
 * nothing), FDOTHER.DAT[FDOTHER_CH30_ENDING_BACKDROP],
 * FIGANI.DAT[form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE / _ATTACK],
 * DATO.DAT[form_id].
 *
 * The idle sheet of the last card is never freed (0x2C9AE-0x2C9E4 free
 * the other buffers only). The original ends with JMP 0x28A64 into the
 * epilogue of fd2_play_figani_char_intro_animation, which has the same
 * frame and saved registers; this function has its own epilogue.
 * ---------------------------------------------------------------- */
void fd2_play_final_chapter_30_ending(void)
{
    uint8            *workspace;       /* scroll workspace, then the card composite area */
    void             *backdrop;        /* full-screen backdrop image */
    void             *card_bg;         /* backdrop with the portrait frame of one card */
    uint32            banner_sprite;   /* TAI.DAT[TAI_EMPTY] */
    uint32            backdrop_image;  /* FDOTHER.DAT RLE image, freed once drawn */
    anim_sheet       *attack_sheet;
    anim_sheet       *idle_sheet;
    runtime_char     *member;
    const anim_frame *frame;
    uint32            portrait_frame;
    int               i;               /* scroll tick, then the party loop index (one stack slot, 0x2C492, 0x2C5DD) */
    int               t;
    int               tick_count;
    uint8             form_id;
    uint8             blink_countdown;
    /* One byte variable that holds, in turn, the palette brightness
     * subtract, the party slot, the portrait frame offset and the epilogue
     * page: the original keeps all four in BL (0x2C490, 0x2C5F9, 0x2C7FB,
     * 0x2C8EF); four separate variables move the first one to the stack. */
    uint8             shared_byte;

    attack_sheet = (anim_sheet *)0;
    banner_sprite = 0;
    idle_sheet = (anim_sheet *)0;
    backdrop_image = 0;      /* kept in EBP; also the zero of later arguments (0x2C42E) */
    blink_countdown = 0;

    fd2_load_chapter_battle_data(CH30_ENDING_MAP);
    data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 8, 10);

    workspace = (uint8 *)malloc(SCREEN_PITCH * 700);
    memset(workspace, 0, SCREEN_PITCH * 700);
    fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, ENDING_TEXT_FAREWELL_NARRATION,
                             (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 48, 240), SCREEN_PITCH,
                             DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE,
                             ENDING_SCROLL_LINE_HEIGHT, 0);

    shared_byte = 0x28;      /* brightness subtract */
    for (i = 0; i < 500; i++) {
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, shared_byte);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace + i * SCREEN_PITCH,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        if (i < 200 && shared_byte && i % 5 == 0) {   /* truth test: TEST BL,BL at 0x2C501 */
            shared_byte--;
        }
        if (i > 300 && i % 5 == 0) {
            shared_byte++;
        }
        fd2_wait_n_bios_ticks(1);
    }
    free(workspace);

    workspace = (uint8 *)malloc(COMPOSITE_AREA_SIZE);
    backdrop = malloc(SCREEN_SIZE);
    card_bg = malloc(SCREEN_SIZE);

    /* both loads pass the still-zero variable as the buffer to free (0x2C586, 0x2C59D) */
    banner_sprite = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_tai_dat,
                                          banner_sprite, TAI_EMPTY);
    backdrop_image = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_fdother_dat,
                                           backdrop_image, FDOTHER_CH30_ENDING_BACKDROP);
    fd2_rle_blit_sprite(backdrop_image, 0, 0, (uint32)backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    free((void *)backdrop_image);
    fd2_set_bgm_track_with_fade(BGM_TRACK_FINAL_ENDING, BGM_LOOP_FOREVER);

    for (i = data_fd2_shared_menu_party_member_count - 1; i >= 0; i--) {
        /* party slot; indexes 0 and 1 trade characters, so slot 0 gets the last card */
        if (i == 0) {
            shared_byte = 1;
        } else if (i == 1) {
            shared_byte = 0;
        } else {
            shared_byte = (uint8)i;
        }
        member = &data_fd2_battle_runtime_char_array_ptr[shared_byte];
        form_id = member->form_id;

        /* form_id * FIGANI_SHEETS_PER_FORM written in both calls: the original
         * computes it once and adds 1 with INC EAX (0x2C62B-0x2C634) */
        attack_sheet = (anim_sheet *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat,
            (uint32)attack_sheet, form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
        idle_sheet = (anim_sheet *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat,
            (uint32)idle_sheet, form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);

        /* the zoom gets the loop index, not the slot */
        fd2_play_char_intro_zoom_anim((uint32)i, 1, (uint32)idle_sheet, 0, (uint32)workspace,
                                      (uint32)backdrop, banner_sprite);
        fd2_step_figani_pose_animation(idle_sheet, FIGANI_POSE_ANIM_REWIND,
                                       (uint32)workspace, SCREEN_PITCH);

        for (t = 0; t < 0x14; t++) {
            fd2_blit_rectangle((uint32)workspace, SCREEN_PITCH, (uint32)backdrop,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_step_figani_pose_animation(idle_sheet, RLE_PALETTE_OP_PASSTHROUGH,
                                           (uint32)workspace, SCREEN_PITCH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(1);
        }

        for (t = 0; t < attack_sheet->first_part_frame_count; t++) {
            frame = (const anim_frame *)((uint8 *)attack_sheet + attack_sheet->frame_offsets[t]);
            fd2_blit_rectangle((uint32)workspace, SCREEN_PITCH, (uint32)backdrop,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_blit_indexed_sprite((uint32)attack_sheet, (uint32)t, (uint32)workspace,
                                    SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(frame->hold_count);
        }

        memmove(card_bg, backdrop, SCREEN_SIZE);
        data_fd2_portrait_sprite_buf_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_dato_dat,
            (uint32)data_fd2_portrait_sprite_buf_ptr, form_id);
        fd2_assemble_dialog_frame_layered((uint32)card_bg, SCREEN_PITCH, 5, PORTRAIT_FRAME_TOP_ROW,
                                          PORTRAIT_FRAME_CELLS, PORTRAIT_FRAME_CELLS);

        if (i != 0) {
            tick_count = 0xDC;
        } else {
            tick_count = 0x1B8;
        }

        for (t = 0; t < tick_count; t++) {
            fd2_blit_rectangle((uint32)workspace, SCREEN_PITCH, (uint32)card_bg,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);

            if (!blink_countdown) {   /* truth test: CMP byte [ESP+0x1C],0 at 0x2C991 */
                blink_countdown = (uint8)((fd2_advance_rng_state() & 0x1F) + 0x28);
            } else {
                blink_countdown--;
            }
            /* frame offset: portrait frame 0 has the eyes open, frame 3 (offset 0xC) closed */
            if (blink_countdown < 2) {
                shared_byte = 0xC;
            } else {
                shared_byte = 0;
            }
            portrait_frame = (uint32)data_fd2_portrait_sprite_buf_ptr
                + *(int32 *)(data_fd2_portrait_sprite_buf_ptr + shared_byte);
            fd2_dialog_sprite_blit_normal(data_fd2_dialog_active_portrait_blit_offset + (uint32)workspace,
                                          portrait_frame, SCREEN_PITCH);
            fd2_step_figani_pose_animation(idle_sheet, RLE_PALETTE_OP_PASSTHROUGH,
                                           (uint32)workspace, SCREEN_PITCH);

            fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, ENDING_TEXT_NAME_LABEL,
                                     (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 105, 18), SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, member->char_id + 1,
                                     (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 155, 18), SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
            fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, ENDING_TEXT_JOB_LABEL,
                                     (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 105, 38), SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
            fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr,
                                     member->job_id + GAME_TEXT_JOB_NAME_BASE,
                                     (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 155, 38), SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE, 0, 0);
            /* epilogue page */
            if (t < 0xDC) {
                shared_byte = (uint8)(member->char_id + ENDING_TEXT_CHAR_EPILOGUE_BASE);
            } else {
                shared_byte = ENDING_TEXT_FINAL_CODA;
            }
            fd2_display_dialog_scene((uint32)data_fd2_current_chapter_text_ptr, shared_byte,
                                     (uint32)workspace + PIXEL_ADDR(0, SCREEN_PITCH, 8, 100), SCREEN_PITCH,
                                     DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_NONE,
                                     ENDING_EPILOGUE_LINE_HEIGHT, 0);

            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workspace,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(1);

            /* a key moves the loop to index 1 but lets this card run out */
            if (fd2_check_keyboard_buffer_nonempty() != 0) {
                i = 1;
                fd2_clear_keyboard_buffer();
            }
        }
        fd2_play_palette_fade_to_black();
    }

    free(backdrop);
    free(card_bg);
    free(attack_sheet);
    free((void *)banner_sprite);
    free(workspace);
}

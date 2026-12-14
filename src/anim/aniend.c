/*
 * aniend.c -- title attract sequence and main menu, game-over screen,
 * chapter-21 hidden stage unlock cinematic and the game ending.
 */

#include "fd2.h"
#include <dos.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

/* ----------------------------------------------------------------
 * fd2_title_attract_and_main_menu @ 0x1F894  (1 caller)
 *
 * Plays the title attract sequence, then runs the title main menu and
 * returns the chosen option, a value of enum title_menu_choice. The only
 * caller, fd2_main_menu_dispatcher (0x25EC8), calls it each time the game
 * returns to the title.
 *
 * Steps, in the original's order:
 *   1. Copy data_fd2_animation_title_attract_flash_trigger_rows to the
 *      frame and load the sound bank FDOTHER_TITLE_SFX_BANK.
 *   2. Title splash: draw FDOTHER_TITLE_SPLASH_IMAGE under a black palette,
 *      fade in, hold 31 BIOS ticks, fade to black.
 *   3. ANI_TITLE_ATTRACT with FDOTHER_ATTRACT_ANI_PALETTE; a key ends it.
 *   4. Stack the ATTRACT_SCROLL_SEGMENT_COUNT images from
 *      FDOTHER_ATTRACT_SCROLL_SEGMENTS on into one panel buffer and give
 *      data_fd2_battle_runtime_char_array_ptr a new two-entry block (freed
 *      first when set; not used here).
 *   5. Scroll the panel one row per 30 ms from ATTRACT_SCROLL_START_ROW up
 *      to row 0 (1 s more at row 0); the first row fades in. At six rows a
 *      cinematic is inserted: ANI.DAT animations at rows 0x19, 0x14A, 0xD2
 *      and 0x6E, after which the current screenful is drawn again and the
 *      scroll palette fades back in, and full-screen images at rows 0x1C2
 *      and 0xA. At each row of the trigger table it plays sound 0 and
 *      swaps in FDOTHER_ATTRACT_FLASH_PALETTE, switching back to
 *      FDOTHER_ATTRACT_SCROLL_PALETTE ATTRACT_FLASH_HOLD_ROWS rows later.
 *      A key ends the scroll.
 *   6. Blend the palette into solid red (0x3F, 0, 0), free the panel and
 *      the image buffer.
 *   7. Menu panel: play ANI_TITLE_MENU_REVEAL, then draw sprite 0 of
 *      FDOTHER_TITLE_MENU_SPRITES under a white palette (sound 3) and blend
 *      the palette from pale blue-white (0x38, 0x3C, 0x3F) back to its own
 *      colours.
 *   8. Option count: 1 (TITLE_MENU_NEW_GAME). When FD2.SAV opens and its
 *      checksum is right, 2 (TITLE_MENU_LOAD_SLOT), and 3
 *      (TITLE_MENU_LOAD_BATTLE_SAVE) when the chapter_id of its battle save
 *      (the state written by the field menu save command) is not
 *      SAVE_SLOT_EMPTY.
 *   9. Menu loop (INT 16h, waits for a key): Up and Down move the
 *      selection with wrap-around (sound 2); Enter, Space, keypad Enter or
 *      Insert confirm it (sound 1).
 *  10. Blink the confirmed option 4 times, fade to black, clear the screen,
 *      stop the sound bank and free the buffers.
 * The buffers of steps 4 and 8 are used without checking malloc's result.
 *
 * The original ends in the epilogue it shares with
 * fd2_cutscene_event_trigger (JMP 0x13994).
 * ---------------------------------------------------------------- */
int /* enum title_menu_choice */ fd2_title_attract_and_main_menu(void)
{
    /* Frame copy of the trigger table. Copied as a structure so that it
     * is one REP MOVSD of 15 dwords as in the original (0x1F8C8-0x1F8D4);
     * memcpy is a call, an element loop a loop. */
    typedef struct {
        int32 rows[sizeof(data_fd2_animation_title_attract_flash_trigger_rows) / sizeof(int32)];
    } flash_row_table;
    FILE *fp;
    uint8 *sfx_bank;
    uint8 *image;           /* title splash image, then each scroll segment */
    uint8 *menu_sprites;
    uint8 *panel;
    uint8 *row_addr;        /* first byte of the scroll row i in the panel */
    uint8 *save_buf;
    save_battle_scalars *battle_save;
    /* Segment index, scroll row, palette blend and blink count in turn:
     * the original keeps all four in ESI (0x1FA1A, 0x1FA85, 0x1FC66,
     * 0x1FD52, 0x1FEF0); separate variables move the scroll row to EBX. */
    int i;
    int option_count;
    int confirmed;
    int selected;
    int last_option;
    int scan_code;
    int flash_rows_elapsed;
    uint8 next_flash;
    flash_row_table flash;

    option_count = 1;
    confirmed = 0;
    selected = 0;
    menu_sprites = 0;
    flash_rows_elapsed = ATTRACT_FLASH_HOLD_ROWS + 1;   /* no flash in progress */
    next_flash = 0;
    flash = *(const flash_row_table *)data_fd2_animation_title_attract_flash_trigger_rows;

    sfx_bank = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_TITLE_SFX_BANK);

    /* Title splash. */
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_TITLE_SPLASH_PALETTE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    image = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_TITLE_SPLASH_IMAGE);
    fd2_rle_blit_sprite((uint32)image, 0, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    fd2_wait_n_bios_ticks(1);
    fd2_wait_n_bios_ticks(0x1E);
    fd2_play_palette_fade_to_black();

    /* Attract animation. */
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_ANI_PALETTE);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_play_ani_file_animation_sequence(ANI_TITLE_ATTRACT, 0x5A, 1);
    fd2_play_palette_fade_to_black();

    /* Scroll panel. */
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    panel = (uint8 *)malloc(ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);
    memset(panel, 0, ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH);
    for (i = 0; i < (int)ATTRACT_SCROLL_SEGMENT_COUNT; i++) {
        image = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)image, i + FDOTHER_ATTRACT_SCROLL_SEGMENTS);
        fd2_rle_blit_sprite((uint32)image, 0, i * ATTRACT_SCROLL_SEGMENT_ROWS,
                            (uint32)panel, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    }
    fd2_clear_keyboard_buffer();
    if (data_fd2_battle_runtime_char_array_ptr != (runtime_char *)0) {
        free(data_fd2_battle_runtime_char_array_ptr);
    }
    data_fd2_battle_runtime_char_array_ptr = (runtime_char *)malloc(2 * RUNTIME_CHAR_SIZE);

    /* Scroll. */
    for (i = ATTRACT_SCROLL_START_ROW; i >= 0; i--) {
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)(panel + i * SCREEN_PITCH),
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        if (i == ATTRACT_SCROLL_START_ROW) {
            fd2_play_palette_fade_in();
        }
        row_addr = panel + i * SCREEN_PITCH;
        if (i == 0x19) {
            fd2_load_and_fade_in_cinematic_image(ANI_HIDDEN_STAGE_UNLOCK, 0xF, FDOTHER_BASE_PALETTE);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)row_addr,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_play_palette_fade_in();
        } else if (i == 0x14A) {
            fd2_play_palette_fade_to_black();
            fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_1_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);
            fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_1_PART_2, 0x32, FDOTHER_BASE_PALETTE);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)row_addr,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_play_palette_fade_in();
        } else if (i == 0xD2) {
            fd2_play_palette_fade_to_black();
            fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_2_PART_1, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);
            fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_2_PART_2, 0x32, FDOTHER_BASE_PALETTE);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)row_addr,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_play_palette_fade_in();
        } else if (i == 0x6E) {
            fd2_play_palette_fade_to_black();
            fd2_load_and_fade_in_cinematic_image(ANI_ATTRACT_INSERT_3, 0x5A, FDOTHER_ATTRACT_ANI_PALETTE);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)row_addr,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_play_palette_fade_in();
        } else if (i == 0x1C2) {
            fd2_display_cinematic_image_with_fade(FDOTHER_ATTRACT_OPENING_IMAGE,
                FDOTHER_ATTRACT_ANI_PALETTE, (uint32)panel, i);
        } else if (i == 0xA) {
            fd2_display_cinematic_image_with_fade(FDOTHER_ATTRACT_CLOSING_IMAGE,
                FDOTHER_TITLE_SPLASH_PALETTE, (uint32)panel, i);
        }

        if (i == flash.rows[next_flash]) {
            flash_rows_elapsed = 0;
            fd2_play_sfx_with_handle((uint32)sfx_bank, 0, 1);
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_FLASH_PALETTE);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
            next_flash++;
        }
        if (flash_rows_elapsed == ATTRACT_FLASH_HOLD_ROWS) {
            data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
        }
        flash_rows_elapsed++;
        delay(0x1E);
        if (i == 0) {
            delay(1000);
        }
        if (fd2_check_keyboard_buffer_nonempty() != 0) {
            break;
        }
    }

    /* Blend into solid red. */
    for (i = PALETTE_BLEND_FULL; i >= 0; i--) {
        fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX, (uint32)i, 0x3F, 0, 0);
        delay(8);
    }
    delay(100);
    fd2_clear_keyboard_buffer();
    free(panel);
    free(image);

    /* Menu panel. */
    menu_sprites = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, (uint32)menu_sprites,
        FDOTHER_TITLE_MENU_SPRITES);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_TITLE_MENU_PALETTE);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_play_ani_file_animation_sequence(ANI_TITLE_MENU_REVEAL, 0xF, 1);
    fd2_play_sfx_sample_from_bank((uint32)sfx_bank, 3, 1);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    fd2_blit_indexed_sprite_rle(SCREEN_BASE, SCREEN_PITCH, (uint32)menu_sprites, 0);
    for (i = 0; i <= (int)PALETTE_BLEND_FULL; i++) {
        fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX, (uint32)i, 0x38, 0x3C, 0x3F);
        delay(8);
    }
    fd2_clear_keyboard_buffer();

    /* Option count from FD2.SAV. */
    fp = fopen("FD2.SAV", "rb");
    if (fp != (FILE *)0) {
        save_buf = (uint8 *)malloc(SAVE_FILE_SIZE);
        fread(save_buf, 1, SAVE_FILE_SIZE, fp);
        fclose(fp);
        fd2_save_crypt_buffer((uint32)save_buf, SAVE_FILE_SIZE);
        battle_save = &((save_battle_state *)save_buf)->scalars;
        if (fd2_save_compute_checksum((uint32)save_buf, SAVE_FILE_SIZE)
            == *(uint32 *)(save_buf + SAVE_FILE_CHECKSUM_OFFSET)) {
            option_count = 2;
            if (battle_save->chapter_id != SAVE_SLOT_EMPTY) {
                option_count = 3;
            }
        }
        free(save_buf);
    }

    /* Menu loop. */
    fd2_render_title_menu_options((uint32)menu_sprites, selected, option_count);
    while (confirmed == 0) {
        fd2_render_title_menu_options((uint32)menu_sprites, selected, option_count);
#ifdef FD2_REPLAY
        fd2_replay_pump();   /* non-polling read: ensure a scripted key is ready */
#endif
        data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
        int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
               (union REGS *)&data_fd2_input_last_key_pressed);
        /* INT 16h returns the scan code in AH (data_fd2_input_key_input_mode)
         * and the ASCII code in AL (data_fd2_input_last_key_pressed). */
        scan_code = data_fd2_input_key_input_mode;
        last_option = option_count - 1;
        if (scan_code == SCANCODE_UP) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 2, 1);
            if (selected == 0) {
                selected = last_option;
            } else {
                selected--;
            }
        } else if (scan_code == SCANCODE_DOWN) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 2, 1);
            if (selected == last_option) {
                selected ^= last_option;   /* 0: XOR EBP,EBX at 0x1FEA8 */
            } else {
                selected++;
            }
        } else if (data_fd2_input_last_key_pressed == '\r'
                   || data_fd2_input_last_key_pressed == ' '
                   || scan_code == SCANCODE_KEYPAD_ENTER
                   || scan_code == SCANCODE_INSERT) {
            fd2_play_sfx_with_handle((uint32)sfx_bank, 1, 1);
            confirmed = 1;
        }
    }

    /* Blink the confirmed option. */
    for (i = 0; i < 4; i++) {
        fd2_render_title_menu_options((uint32)menu_sprites, TITLE_MENU_NO_HIGHLIGHT, option_count);
        delay(0x50);
        fd2_render_title_menu_options((uint32)menu_sprites, selected, option_count);
        delay(0x50);
    }

    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    free(menu_sprites);
    fd2_play_sfx_with_handle((uint32)sfx_bank, SFX_STOP, 1);
    free(sfx_bank);
    return selected;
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
 * Cinematic of the chapter-21 hidden stage unlock. Its only caller,
 * fd2_chapter_21_end, plays it after giving the party ITEM_SKY_KEY and
 * showing dialog pages 7..9.
 *
 *   - pan the view window to tile (0xE, 8);
 *   - malloc a SCREEN_SIZE backdrop and copy the visible screen into it;
 *     load the sprite sheet FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM and draw its
 *     sprite 0 onto the backdrop;
 *   - first phase, sprites 1..0x44: each frame copies the backdrop into
 *     data_fd2_graphics_work_area_ptr, draws the sprite there, copies the
 *     result to the screen, advances the palette cycle, waits 3 BIOS ticks
 *     and drains the keyboard buffer;
 *   - plays ANI_HIDDEN_STAGE_UNLOCK, flashes the whole palette white
 *     (VGA_DAC_COMPONENT_MAX added) for 100 ms, restores it and waits 500 ms;
 *   - second phase, sprites 0x45..0x64: the same frames without the palette
 *     cycle;
 *   - frees the backdrop and the sheet and recomposes the battle frame.
 *
 * The original ends with a JMP to 0x22BB7, the end of
 * fd2_cast_status_cure_spell (the shared fd2_composite_battle_frame(0) and
 * register restore); here the function has its own end.
 * ---------------------------------------------------------------- */
void fd2_play_chapter_21_hidden_stage_unlock_cinematic(void)
{
    void *backdrop;
    uint32 sheet;
    int sprite_idx;

    fd2_pan_cursor_and_window(0xE, 8);
    backdrop = malloc(SCREEN_SIZE);
    memmove(backdrop, (void *)SCREEN_BASE, SCREEN_SIZE);
    sheet = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM);
    fd2_blit_indexed_sprite(sheet, 0, (uint32)backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);

    for (sprite_idx = 1; sprite_idx < 0x45; sprite_idx++) {
        memmove(data_fd2_graphics_work_area_ptr, backdrop, SCREEN_SIZE);
        fd2_blit_indexed_sprite(sheet, sprite_idx, (uint32)data_fd2_graphics_work_area_ptr,
                                SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        memmove((void *)SCREEN_BASE, data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_update_palette_cycle_anim();
        fd2_wait_n_bios_ticks(3);
        fd2_clear_keyboard_buffer();
    }

    fd2_play_ani_file_animation_sequence(ANI_HIDDEN_STAGE_UNLOCK, 0xF, 0);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, VGA_DAC_COMPONENT_MAX);
    delay(100);
    fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0);
    delay(500);

    /* sprite_idx continues from 0x45 (0x24445 JMPs to the test without
     * reloading ESI). */
    for (; sprite_idx < 0x65; sprite_idx++) {
        memmove(data_fd2_graphics_work_area_ptr, backdrop, SCREEN_SIZE);
        fd2_blit_indexed_sprite(sheet, sprite_idx, (uint32)data_fd2_graphics_work_area_ptr,
                                SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        memmove((void *)SCREEN_BASE, data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_wait_n_bios_ticks(3);
        fd2_clear_keyboard_buffer();
    }

    free(backdrop);
    free((void *)sheet);
    fd2_composite_battle_frame(0);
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
 *     blit offset to i 10, column 8.
 *   - Draws text page ENDING_TEXT_FAREWELL_NARRATION into a 700-i
 *     workspace and scrolls it up one i per tick for 500 ticks. The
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

/*
 * chtrans.c — per-chapter cutscene walk-animation script interpreter
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_cutscene_event_trigger @ 0x1366A  (51 callers)
 *
 * Plays the cutscene script event_id (fd2_get_cutscene_event_script): a
 * sequence of groups that walk, turn or lift runtime chars of the battle.
 * No return value; ends by compositing one frame with the palette cycle
 * animation skipped.
 *
 * Script bytes (enum cutscene_script_layout):
 *   group count;
 *   per group: a mode byte (enum cutscene_group_mode), a pair count, then
 *   that many pairs of a runtime_char index and a facing (enum facing).
 * The pairs are copied to two 32-entry frame arrays without checking the
 * count, so a count above 32 would overwrite other locals; the scripts have
 * at most 29 pairs in a group.
 *
 * Mode byte, bit 7 set (no walking), low 7 bits:
 *   0: one lifted redraw. Wait 1 BIOS tick, draw the tile map into the work
 *      area, paint every living runtime char, the chars named by the pairs
 *      turned to their facing and CUTSCENE_LIFT_ROWS rows higher, redraw
 *      the terrain over them, copy the battle view to the screen, wait 2
 *      ticks and composite a normal frame.
 *   n: turn the named chars, then hold n frames (composite, 1 tick each).
 * Mode byte, bit 7 clear: the named chars walk mode tiles together. Each
 * tile takes WALK_STEP_FRAME_COUNT walk phases of 1 tick; every phase
 * plays the footstep of the first pair's char (read even when the count is
 * 0) and sets the facing and walk phase of every named char. A facing of
 * FACING_DOWN, FACING_LEFT or FACING_RIGHT moves the char one tile that
 * way after the last phase; any other value moves it up.
 *
 * While data_fd2_chapter_cutscene_event_state is neither 0 nor
 * VGA_DAC_LEVEL_COUNT, each walk phase raises it by 1 and applies it as
 * the brightness subtracted from the whole palette, so the screen darkens
 * by one level per phase and stays black from VGA_DAC_LEVEL_COUNT on.
 * The keyboard buffer is drained after every frame.
 *
 * The original ends in the epilogue it shares with
 * fd2_title_attract_and_main_menu (0x13994).
 * ---------------------------------------------------------------- */
void fd2_cutscene_event_trigger(uint32 event_id)
{
    uint8 *script;
    uint8 *cursor;
    uint8 *saved_work_area;
    runtime_char *unit;
    int member;
    int facing;
    uint8 group_count;
    uint8 group;
    uint8 mode;
    uint8 pair_count;
    uint8 pair;
    uint8 tile;
    uint8 phase;
    uint8 pair_facings[32];
    uint8 pair_chars[32];

    script = fd2_get_cutscene_event_script((int)event_id);
    group_count = script[0];
    for (group = 0, cursor = script + CUTSCENE_SCRIPT_HEADER_SIZE;
         group < group_count; group++) {
        mode = cursor[0];
        pair_count = cursor[1];
        cursor += CUTSCENE_GROUP_HEADER_SIZE;
        for (pair = 0; pair < pair_count; pair++) {
            pair_chars[pair] = cursor[0];
            pair_facings[pair] = cursor[1];
            cursor += CUTSCENE_PAIR_SIZE;
        }

        if (mode & (int)CUTSCENE_GROUP_NO_WALK) {
            mode &= CUTSCENE_GROUP_FRAMES_MASK;
            if (mode == 0) {
                /* Lifted redraw. */
                fd2_wait_n_bios_ticks(1);
                fd2_composite_battle_tile_map(
                    (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                    WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                    data_fd2_battle_view_window_origin_x,
                    data_fd2_battle_view_window_origin_y);
                saved_work_area = data_fd2_graphics_work_area_ptr;
                for (member = 0; member < data_fd2_battle_runtime_char_count; member++) {
                    /* Two statements: &array[member] changes the register
                     * use of this and the later pair loops (0x13762-0x13774,
                     * 0x137CE-0x137FA). */
                    unit = data_fd2_battle_runtime_char_array_ptr;
                    unit += member;
                    for (pair = 0; pair < pair_count; pair++) {
                        if (member == pair_chars[pair]) {
                            /* The painter draws relative to the work area
                             * pointer: moving it up lifts the char. */
                            data_fd2_graphics_work_area_ptr =
                                saved_work_area - CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH;
                            unit->facing = pair_facings[pair];
                        }
                    }
                    if (!(unit->flags & (int)CHARFLAG_DEAD)) {
                        fd2_paint_char_sprite_at_world_pos((uint32)member);
                    }
                    data_fd2_graphics_work_area_ptr = saved_work_area;
                }
                fd2_redraw_terrain_tiles_under_chars();
                fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                    (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                    WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
                fd2_wait_n_bios_ticks(2);
                fd2_composite_battle_frame(0);
                fd2_clear_keyboard_buffer();
            } else {
                /* Turn, then hold mode frames. */
                for (pair = 0; pair < pair_count; pair++) {
                    data_fd2_battle_runtime_char_array_ptr[pair_chars[pair]].facing =
                        pair_facings[pair];
                }
                for (pair = 0; pair < mode; pair++) {
                    fd2_composite_battle_frame(0);
                    fd2_wait_n_bios_ticks(1);
                    fd2_clear_keyboard_buffer();
                }
            }
        } else {
            /* Walk mode tiles. */
            for (tile = 0; tile < mode; tile++) {
                for (phase = 1; phase < (int)(WALK_STEP_FRAME_COUNT + 1); phase++) {
                    fd2_tick_walk_step_footstep_sfx((uint32)pair_chars[0]);
                    for (pair = 0; pair < pair_count; pair++) {
                        unit = &data_fd2_battle_runtime_char_array_ptr[pair_chars[pair]];
                        unit->facing = pair_facings[pair];
                        unit->walk_phase = phase;
                    }
                    /* Darkening block first, as in the original (0x138B8-0x138EF). */
                    if (data_fd2_chapter_cutscene_event_state != 0
                        && data_fd2_chapter_cutscene_event_state != VGA_DAC_LEVEL_COUNT) {
                        data_fd2_chapter_cutscene_event_state++;
                        fd2_composite_battle_frame(1);
                        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX,
                                                  data_fd2_chapter_cutscene_event_state);
                    } else {
                        fd2_composite_battle_frame(0);
                    }
                    fd2_wait_n_bios_ticks(1);
                    fd2_clear_keyboard_buffer();
                }
                for (pair = 0; pair < pair_count; pair++) {
                    unit = &data_fd2_battle_runtime_char_array_ptr[pair_chars[pair]];
                    facing = pair_facings[pair];
                    if (facing == FACING_DOWN) {
                        unit->pos_y++;
                    } else if (facing == FACING_LEFT) {
                        unit->pos_x--;
                    } else if (facing == FACING_RIGHT) {
                        unit->pos_x++;
                    } else {
                        unit->pos_y--;
                    }
                    unit->walk_phase = 0;
                }
            }
        }
    }

    fd2_composite_battle_frame(1);
}

/* ----------------------------------------------------------------
 * fd2_setup_chars_and_camera_for_intro @ 0x233C6  (15 callers)
 *
 * Stages a chapter-end scene: hidden behind a fade to black, it moves a
 * range of runtime chars (and optionally one extra char) to scripted map
 * positions and facings, points the battle camera and cursor at a new
 * origin, composites one frame of the new arrangement, fades back in and
 * holds for 200 ms.
 *
 * Steps, in the original's order:
 *   1. Fade the palette to black and clear every char's acted flag.
 *   2. For each runtime char index first_char..last_char (inclusive, signed
 *      loop; none when first_char > last_char), copy that index's byte from
 *      pos_x_table and pos_y_table into pos_x / pos_y and set its facing.
 *      facing_or_table below FACING_COUNT (unsigned compare) is one
 *      enum facing value shared by every char; any other value is the
 *      address of a per-char facing byte table indexed the same way.
 *   3. If extra_char is not INTRO_NO_EXTRA_CHAR, give that runtime char
 *      the low bytes of extra_x / extra_y / extra_facing (an enum facing
 *      value). Char index 0 therefore cannot be placed this way.
 *   4. Turn the cursor overlay off, set the view window origin and the
 *      cursor world position both to (origin_x, origin_y) and the cursor
 *      screen offset to (0, 0).
 *   5. Composite one frame with the palette cycle animation skipped
 *      (flag 1), fade the palette in and wait 200 ms (delay).
 *
 * pos_x_table, pos_y_table and a table-form facing_or_table are byte
 * tables indexed directly by runtime char index; the callers (the end
 * handlers of chapters 3, 5, 7, 8, 12, 14, 16, 17, 18, 21, 22, 23, 26, 27
 * and 30) pass on-stack copies of their scene tables. No return value.
 *
 * The original ends with a JMP into the shared epilogue of
 * fd2_composite_battle_frame_zero (0x22BBE: ADD ESP,4 popping the delay
 * argument, then the register restore and RET); here it is a plain return.
 * ---------------------------------------------------------------- */
void fd2_setup_chars_and_camera_for_intro(uint32 pos_x_table,
                                          uint32 pos_y_table,
                                          uint32 facing_or_table,
                                          int first_char, int last_char,
                                          uint32 extra_char,
                                          int extra_x, int extra_y,
                                          int extra_facing,
                                          int origin_x, int origin_y)
{
    runtime_char *unit;
    uint8 facing;
    int char_idx;

    fd2_play_palette_fade_to_black();
    fd2_clear_all_chars_acted_flag();

    for (char_idx = first_char; char_idx <= last_char; char_idx++) {
        unit = data_fd2_battle_runtime_char_array_ptr + char_idx;
        unit->pos_x = ((uint8 *)pos_x_table)[char_idx];
        unit->pos_y = ((uint8 *)pos_y_table)[char_idx];
        /* (int) keeps the compare unsigned: 0x23412 CMP / 0x23417 JNC */
        if (facing_or_table < (int)FACING_COUNT) {
            facing = (uint8)facing_or_table;
        } else {
            facing = ((uint8 *)facing_or_table)[char_idx];
        }
        unit->facing = facing;
    }

    if (extra_char != INTRO_NO_EXTRA_CHAR) {
        unit = data_fd2_battle_runtime_char_array_ptr + extra_char;
        unit->pos_x = (uint8)extra_x;
        unit->pos_y = (uint8)extra_y;
        unit->facing = (uint8)extra_facing;
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_battle_view_window_origin_x = (uint32)origin_x;
    data_fd2_battle_view_window_origin_y = (uint32)origin_y;
    data_fd2_battle_cursor_world_x = (uint32)origin_x;
    data_fd2_battle_cursor_world_y = (uint32)origin_y;
    data_fd2_battle_cursor_screen_x = 0;
    data_fd2_battle_cursor_screen_y = 0;

    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
    delay(200);
}

/* ----------------------------------------------------------------
 * fd2_chapter_transition_menu @ 0x2CAD7  (2 callers)
 *
 * Runs what comes between two battles: the town menu of the current
 * chapter, or, for a chapter that has no town, the save prompt and the
 * sortie screen. Called by main after the chapter end handler of a won
 * battle (0x25E2A) and by fd2_main_menu_dispatcher after a save slot was
 * loaded from the title menu (0x260E5). No parameters.
 *
 * Returns 0 when the player is to enter the battle of the current
 * chapter: both callers then run its chapter init handler. Returns 1 when
 * the town menu ended on an option other than TOWN_MENU_EXIT, i.e. a town
 * screen run by fd2_chapter_transition_with_intro returned nonzero; main
 * and fd2_main_menu_dispatcher then skip the init handler and the program
 * ends (MAIN_MENU_QUIT).
 *
 * Steps, in the original's order:
 *   1. Free the battle buffers: runtime char array, battle setup block,
 *      tile sheet, tile map and portrait sprite cache. The first four
 *      pointers are cleared; data_fd2_portrait_sprite_cache is left
 *      dangling (0x2CB88-0x2CB9C) and fd2_load_portrait_to_cache assigns
 *      it again in step 2 when the party has at least one member.
 *   2. Rebuild the portrait sprite cache from FDICON.B24 with the form of
 *      every roster member.
 *   3. data_fd2_chapter_per_chapter_category_table[chapter] nonzero (no
 *      town): clear the screen, ask "save?" (GAME_TEXT_BATTLE_SAVE_PROMPT)
 *      and on Yes run the save screen, then repeat the sortie screen
 *      (fd2_run_recruitment_or_branch_screen) until it returns nonzero,
 *      black out the palette and return 0.
 *   4. Otherwise (town): allocate a work area, draw the town picture of
 *      the chapter's appearance variant into it, load the menu overlay
 *      sprites and run the town menu until
 *      fd2_chapter_transition_with_intro reports that the menu is over.
 *
 * Town menu keys (INT 16h AH=10h, scan code in AH):
 *   keypad Enter (AH 0xE0) and Insert are turned into Enter;
 *   G plays the next FDMUS.DAT track 0..9 (no on-screen hint: a debug
 *     leftover);
 *   Right moves the cursor one option down, wrapping from 0 to
 *     TOWN_MENU_CYCLE_LAST; Left one option up, wrapping back to 0;
 *   the chapter's hidden hotkey, pressed while the cursor is on the
 *     option the metadata entry names, moves the cursor to
 *     TOWN_MENU_MYSTERY_SHOP;
 *   Enter or Space confirms the option under the cursor.
 * While no key is waiting the overlay animation advances one frame every
 * 4 BIOS ticks.
 * ---------------------------------------------------------------- */
int fd2_chapter_transition_menu(void)
{
    FILE *fp;
    int i;
    runtime_char *roster;
    uint8 town_variant;
    void *town_picture;
    uint16 saved_tick;
    uint16 now_tick;
    int elapsed;
    const chapter_intro_metadata_entry *entry;
    int dialog_result;
    int sortie_result;
    /* The four initialised locals below live in the frame in the
     * original and are set in this order (0x2CAE7-0x2CAFF). */
    uint8 menu_done = 0;
    /* Old-buffer argument of the town picture load, always 0: the
     * original keeps it in a frame slot (0x2CAEC) and pushes the slot
     * at 0x2CD4F. */
    uint32 town_picture_old_buf = 0;
    /* FDOTHER.DAT resource of the town picture for each
     * chapter_intro_metadata_entry.category (0..2). The original copies
     * these 3 bytes from 0x526D7 into the frame (0x2CAF3-0x2CAFE). */
    uint8 town_picture_resource[3] = {
        FDOTHER_TOWN_PICTURE_VARIANT_0, FDOTHER_TOWN_PICTURE_VARIANT_1,
        FDOTHER_TOWN_PICTURE_VARIANT_2
    };
    uint8 debug_bgm_idx = 0;

    if (data_fd2_battle_runtime_char_array_ptr != (runtime_char *)0) {
        free(data_fd2_battle_runtime_char_array_ptr);
    }
    data_fd2_battle_runtime_char_array_ptr = (runtime_char *)0;
    if (data_fd2_tile_event_data_table_ptr != 0) {
        free((void *)data_fd2_tile_event_data_table_ptr);
    }
    data_fd2_tile_event_data_table_ptr = 0;
    if (data_fd2_battle_scene_tile_gfx_ptr != 0) {
        free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    }
    data_fd2_battle_scene_tile_gfx_ptr = 0;
    if (data_fd2_battle_tile_map_ptr != 0) {
        free((void *)data_fd2_battle_tile_map_ptr);
    }
    data_fd2_battle_tile_map_ptr = 0;
    /* Freed but not cleared (0x2CB88-0x2CB9C). */
    if (data_fd2_portrait_sprite_cache != 0) {
        free((void *)data_fd2_portrait_sprite_cache);
    }

    fp = fopen("FDICON.B24", "rb");
    data_fd2_resource_portrait_cache_count = 0;
    for (i = 0; i < (int)data_fd2_shared_menu_party_member_count; i++) {
        /* The roster pointer is loaded inside the argument, after fp is
         * pushed, and kept in its own register while the index is
         * scaled (0x2CBC1-0x2CBD2). */
        fd2_load_portrait_to_cache(
            (uint32)(roster = (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr,
                     roster[i].form_id),
            (uint32)fp);
    }
    fclose(fp);

    /* The original tests the byte in memory and puts the no-town branch
     * first (0x2CBF7-0x2CBFE). */
    if (data_fd2_chapter_per_chapter_category_table[
            data_fd2_chapter_current_chapter_id]) {
        /* No town before this battle: save prompt, then the sortie screen. */
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_BATTLE_SAVE_PROMPT,
                                 PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 100, 119),
                                 SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR,
                                 DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        fd2_paint_portrait_to_dialog_area(0);
        data_fd2_battle_tile_map_ptr = (battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;
        dialog_result = (int)fd2_dialog_yes_no_prompt_loop();
        data_fd2_battle_tile_map_ptr = 0;
        fd2_animate_dialog_page_advance_collapse();
        fd2_close_intro_dialog_with_slide_out();
        if (dialog_result != DIALOG_PROMPT_CANCELLED
            && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {
            data_fd2_ui_menu_screen_sprite_atlas_buf_ptr = (uint8 *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdother_dat,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, FDOTHER_CAMP_MENU_ATLAS);
            fd2_save_current_state_to_slot(0);
            free((void *)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr);
        }
        do {
            /* The sortie screen reads the roster through the runtime
             * char array pointer. */
            data_fd2_battle_runtime_char_array_ptr =
                (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
            sortie_result = fd2_run_recruitment_or_branch_screen();
            data_fd2_battle_runtime_char_array_ptr = (runtime_char *)0;
        } while (sortie_result == 0);
        /* A decrement of 0xff clamps every DAC component to 0: black. */
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0xff);
        return 0;
    } else {
        /* Town menu. */
        data_fd2_battle_scene_tile_gfx_ptr = malloc(WORK_AREA_SIZE);
        data_fd2_chapter_intro_active_metadata_entry_ptr =
            (const chapter_intro_metadata_entry *)fd2_get_chapter_intro_metadata_entry(
                (int)data_fd2_chapter_current_chapter_id);
        town_variant = data_fd2_chapter_intro_active_metadata_entry_ptr->category;
        fd2_play_palette_fade_to_black();
        fd2_set_bgm_track_with_fade(BGM_TRACK_CHAPTER_INTRO, BGM_LOOP_FOREVER);
        data_fd2_ui_town_menu_cursor = TOWN_MENU_TAVERN;

        town_picture = (void *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, town_picture_old_buf,
            (uint32)town_picture_resource[town_variant]);
        fd2_rle_blit_sprite((uint32)town_picture, 0, 0,
                            (uint32)data_fd2_battle_scene_tile_gfx_ptr + WORK_AREA_VIEW_OFFSET,
                            WORK_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        free(town_picture);

        /* Cleared, then overwritten without being read (0x2CD8A, 0x2CDA5). */
        data_fd2_chapter_intro_menu_overlay_buf_ptr = 0;
        data_fd2_chapter_intro_menu_overlay_buf_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
            FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES);
        fd2_render_chapter_intro_overlay();
        fd2_play_palette_fade_in();
        fd2_clear_keyboard_buffer();

        do {
            fd2_render_chapter_intro_overlay();
            saved_tick = BIOS_TICK_WORD;
            while (fd2_check_keyboard_buffer_nonempty() == 0) {
                /* One tick read per poll; both ticks are taken as signed
                 * 16-bit values, so the difference turns negative when
                 * the tick word passes 0x7FFF (0x2CDCF-0x2CDE8). Written
                 * in two statements for the original's operand
                 * registers. */
                now_tick = BIOS_TICK_WORD;
                elapsed = (int16)saved_tick;
                elapsed = (int16)now_tick - elapsed;
                if (elapsed >= 4 || elapsed < 0) {
                    data_fd2_chapter_intro_dialog_anim_frame_idx++;
                    if (data_fd2_chapter_intro_dialog_anim_frame_idx == 4) {
                        data_fd2_chapter_intro_dialog_anim_frame_idx = 0;
                    }
                    fd2_render_chapter_intro_overlay();
                    /* Read again: the redraw may have taken ticks. */
                    saved_tick = BIOS_TICK_WORD;
                }
            }
            data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
            int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                   (union REGS *)&data_fd2_input_last_key_pressed);
            if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
                || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
                data_fd2_input_key_input_mode = SCANCODE_ENTER;
            } else if (data_fd2_input_key_input_mode == SCANCODE_G) {
                debug_bgm_idx++;
                if (debug_bgm_idx == TOWN_DEBUG_BGM_TRACK_COUNT) {
                    debug_bgm_idx = 0;
                }
                fd2_set_bgm_track_with_fade((uint32)debug_bgm_idx, BGM_LOOP_FOREVER);
            } else if (data_fd2_input_key_input_mode == SCANCODE_RIGHT) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_town_menu_cursor--;
                if (data_fd2_ui_town_menu_cursor < 0) {
                    data_fd2_ui_town_menu_cursor = TOWN_MENU_CYCLE_LAST;
                }
            } else if (data_fd2_input_key_input_mode == SCANCODE_LEFT) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
                data_fd2_ui_town_menu_cursor++;
                if (data_fd2_ui_town_menu_cursor > (int)TOWN_MENU_CYCLE_LAST) {
                    data_fd2_ui_town_menu_cursor = TOWN_MENU_TAVERN;
                }
            } else {
                /* Hidden hotkey of the chapter: it only moves the cursor;
                 * the mystery shop opens on the next Enter or Space. */
                entry = data_fd2_chapter_intro_active_metadata_entry_ptr;
                if (data_fd2_input_key_input_mode == entry->hotkey_scancode
                    && entry->hotkey_cursor == data_fd2_ui_town_menu_cursor) {
                    data_fd2_ui_town_menu_cursor = TOWN_MENU_MYSTERY_SHOP;
                }
            }
            /* The scan code is read back from the register block, so the
             * Enter stored above confirms as well (0x2CF01). */
            if (data_fd2_input_key_input_mode == SCANCODE_ENTER
                || data_fd2_input_last_key_pressed == ' ') {
                /* The exit option gets no confirm sound here:
                 * fd2_chapter_transition_with_intro asks first. */
                if (data_fd2_ui_town_menu_cursor != TOWN_MENU_EXIT) {
                    fd2_play_sfx_with_handle(
                        (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CONFIRM, 3);
                }
                menu_done = (uint8)fd2_chapter_transition_with_intro();
            }
        } while (menu_done == 0);

        free((void *)data_fd2_chapter_intro_menu_overlay_buf_ptr);
        if (data_fd2_ui_town_menu_cursor == TOWN_MENU_EXIT) {
            return 0;
        }
        return 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_chapter_transition_with_intro @ 0x2D093  (1 caller)
 *
 * Inter-chapter dispatch with chapter-intro pose zoom-in. Sole caller:
 * fd2_chapter_transition_menu @ 0x2CAD7 (the story-chapter radio menu).
 * Returns 1 if the user committed the advance, 0 if cancelled.
 *
 * Setup: reads the chapter-intro metadata entry for the current chapter,
 * keeps its category byte, and stops the current BGM (track -1).
 *
 * If transition_state == 2 (story-dialog branch): shows the portrait +
 * dialog scene, runs the typewriter loop, and tears the dialog down. A
 * typewriter result of -1 or a non-zero menu cursor cancels (return 0).
 * Otherwise, past a late-chapter/game-clear party-size threshold it splices
 * the menu roster into the runtime char ptr and runs the recruitment/branch
 * screen (cancel there also returns 0). On success result_code = 1.
 *
 * Common pose zoom-in (10 frames): splices the menu roster into the runtime
 * char ptr (so the intro menus can read char data), backs up the VGA frame
 * to a malloc'd 64000-byte buffer, then for i in 1..10 blits the scaled pose
 * toward its per-chapter target position (table index = transition_state +
 * category*6) with a shrinking scale, commits the per-frame composite to
 * VGA, and ramps palette brightness. Then it settles the palette at full
 * intensity and clears VGA.
 *
 * Post-anim menu dispatch on transition_state selects a BGM and an intro
 * menu (typeB / typeC / main); state 2 skips this (result already set by the
 * dialog branch). After the menu, the post-intro ambient BGM (track 10) is
 * started. Cleanup frees the pose backup, nulls the runtime char ptr splice,
 * and returns result_code.
 *
 * The "_pose_x_column_table" feeds the blit's X arg and "_pose_y_row_table"
 * feeds the Y arg (the per-frame coordinate math: (table[off]-bias)*i/10 is a
 * signed 32-bit divide, *0x80, +screen_base).
 * ---------------------------------------------------------------- */
int fd2_chapter_transition_with_intro(void)
{
    uint8 *chapter_meta;
    uint8 chapter_meta_byte;
    int typewriter_result;
    int recruit_result;
    uint32 pose_bitmap;
    int iVar2;
    uint32 table_off;
    int result_code;

    result_code = 0;
    chapter_meta = fd2_get_chapter_intro_metadata_entry(
        (int)data_fd2_chapter_current_chapter_id);
    chapter_meta_byte = chapter_meta[0];
    fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 0);

    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_EXIT) {
        fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B);
        fd2_display_dialog_scene((uint32)data_fd2_all_game_text_ptr, GAME_TEXT_ENTER_BATTLEFIELD_PROMPT,
                                 PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),
                                 SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1);
        data_fd2_battle_tile_map_ptr = (battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;
        fd2_paint_portrait_to_dialog_area(0);
        typewriter_result = (int)fd2_dialog_yes_no_prompt_loop();
        fd2_animate_dialog_page_advance_collapse();
        data_fd2_battle_tile_map_ptr = 0;
        fd2_close_intro_dialog_with_slide_out();

        if (typewriter_result == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES) {
            return 0;
        }

        if (((int)data_fd2_chapter_current_chapter_id < (int)CH28
             && (int)data_fd2_shared_menu_party_member_count > (int)RECRUIT_PARTY_THRESHOLD)
            || ((int)data_fd2_chapter_current_chapter_id >= (int)CH28
                && (int)data_fd2_shared_menu_party_member_count > (int)RECRUIT_PARTY_THRESHOLD_CH28)) {
            data_fd2_battle_runtime_char_array_ptr =
                (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
            recruit_result = fd2_run_recruitment_or_branch_screen();
            if (recruit_result == 0) {
                data_fd2_battle_runtime_char_array_ptr = (runtime_char *)0;
                return 0;
            }
        }
        result_code = 1;
    }

    data_fd2_battle_runtime_char_array_ptr =
        (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
    pose_bitmap = (uint32)malloc(SCREEN_SIZE);
    memmove((void *)pose_bitmap, (void *)SCREEN_BASE, SCREEN_SIZE);

    for (iVar2 = 1; iVar2 < 0xb; iVar2++) {
        table_off = data_fd2_ui_town_menu_cursor
                  + (uint32)chapter_meta_byte * 6;
        fd2_blit_scaled_chapter_pose(
            (uint32)(((int)(data_fd2_chapter_intro_portrait_pose_x_column_table[
                                table_off] - 0x96) * iVar2 / 10) * SCALED_BLIT_FP_PIXEL
                     + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),
            (uint32)(((int)(data_fd2_chapter_intro_portrait_pose_y_row_table[
                                table_off] - SCREEN_HEIGHT / 2) * iVar2 / 10) * SCALED_BLIT_FP_PIXEL
                     + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),
            pose_bitmap,
            (uint32)(SCALED_BLIT_FP_PIXEL - iVar2 * 9));
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)(iVar2 * 4));
    }
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);

    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_TAVERN) {
        fd2_set_bgm_track_with_fade(BGM_TRACK_BATTLE_PREP, BGM_LOOP_FOREVER);
        result_code = fd2_run_chapter_intro_menu_typeB(pose_bitmap);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_CHURCH) {
        fd2_set_bgm_track_with_fade(BGM_TRACK_TOWN, BGM_LOOP_FOREVER);
        result_code = fd2_run_chapter_intro_menu_typeC(pose_bitmap);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_EXIT) {
        goto cleanup;
    } else {
        if (data_fd2_ui_town_menu_cursor == TOWN_MENU_ITEM_SHOP) {
            fd2_set_bgm_track_with_fade(BGM_TRACK_ITEM_SHOP, BGM_LOOP_FOREVER);
        } else {
            fd2_set_bgm_track_with_fade(BGM_TRACK_SHOP, BGM_LOOP_FOREVER);
        }
        result_code = fd2_run_chapter_intro_menu_main(pose_bitmap);
    }
    fd2_set_bgm_track_with_fade(BGM_TRACK_CHAPTER_INTRO, BGM_LOOP_FOREVER);

cleanup:
    free((void *)pose_bitmap);
    data_fd2_battle_runtime_char_array_ptr = (runtime_char *)0;
    return result_code;
}

/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x53A45)
 *
 * data_fd2_battle_runtime_char_array_ptr -- pointer to the active
 * runtime_char[] array (each entry 0x50 bytes). Zero (NULL) at program
 * start; assigned a malloc(0x1E00) buffer on chapter load / save restore,
 * freed and reset to NULL on chapter transition. Indexed throughout the
 * battle/field engine as data_fd2_battle_runtime_char_array_ptr[idx].field.
 * ---------------------------------------------------------------- */
runtime_char *data_fd2_battle_runtime_char_array_ptr;

/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x53A51)
 *
 * data_fd2_battle_tile_map_ptr -- tile map of the current battle
 * (battle_tile_map): FDFIELD.DAT resource chapter * 3, loaded on chapter
 * load or save restore; freed and cleared on chapter transition. The
 * dialog code also uses it as a state flag: it is set to
 * BATTLE_TILE_MAP_DIALOG_ONLY around a dialog shown outside a battle, so
 * the dialog takes the in-battle layout (any value but 0) while a value
 * of at most BATTLE_TILE_MAP_DIALOG_ONLY tells it there is no battle
 * scene to redraw.
 * ---------------------------------------------------------------- */
battle_tile_map *data_fd2_battle_tile_map_ptr;

/* ----------------------------------------------------------------
 * data_fd2_ui_town_menu_cursor @ 0x5412B  (.object2, int32)
 *
 * Facility selected on the town menu between chapters, a value of
 * enum town_menu_option. fd2_chapter_transition_menu clears it when the
 * town opens and moves it with left/right through TOWN_MENU_TAVERN ..
 * TOWN_MENU_CYCLE_LAST (signed wrap); the chapter's hidden hotkey sets
 * TOWN_MENU_MYSTERY_SHOP. The value picks the sign page
 * (GAME_TEXT_TOWN_SIGN_BASE + option), the menu that opens on Enter, its
 * music, the shop item list of the chapter and the per-option portrait,
 * pose and dialog tables. Zero-initialized (.bss).
 * ---------------------------------------------------------------- */
int32 data_fd2_ui_town_menu_cursor; /* enum town_menu_option */

/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x54133)
 *
 * data_fd2_chapter_intro_dialog_anim_frame_idx -- chapter-intro dialog
 * blink/idle animation frame index, wrapped 0..3. Zero at program start
 * (BSS). Advanced once every few BIOS ticks while the intro panel waits
 * for input (and re-seeded to 2 at the top of the dialog-blink wait
 * loop), wrapping back to 0 after frame 3; read by the intro-overlay /
 * dialog-panel renderers to pick the current blink frame. Held in a
 * 32-bit integer slot to match the dword INC/CMP/MOV accesses at the
 * use sites.
 * ---------------------------------------------------------------- */
int32 data_fd2_chapter_intro_dialog_anim_frame_idx;

/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x54137)
 *
 * data_fd2_chapter_intro_active_metadata_entry_ptr -- cached pointer to
 * the active chapter's intro metadata entry (the byte array returned by
 * fd2_get_chapter_intro_metadata_entry). Zero (NULL) at program start
 * (BSS); assigned at runtime when a chapter intro opens
 * (fd2_chapter_transition_menu) or a save slot is restored
 * (fd2_load_state_from_selected_slot). Read through the chapter_intro_metadata_entry fields: hotkey_cursor /
 * hotkey_scancode by the town menu loop, and the weapon, item and mystery
 * shop item lists by fd2_load_chapter_shop_item_ids.
 * ---------------------------------------------------------------- */
const chapter_intro_metadata_entry *data_fd2_chapter_intro_active_metadata_entry_ptr;

/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x5413B)
 *
 * data_fd2_chapter_intro_menu_overlay_buf_ptr -- heap pointer to the
 * chapter-intro menu overlay sprite buffer (FDOTHER.DAT entry 10). Zero
 * (NULL) at program start (BSS); set to 0 then assigned the malloc'd
 * resource buffer at the top of the story-chapter intro branch in
 * fd2_chapter_transition_menu (= fd2_load_dat_resource("FDOTHER.DAT", 10)),
 * read by fd2_render_chapter_intro_overlay as the panel sprite source for
 * fd2_dialog_sprite_blit_normal, and free'd when the intro loop ends.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_chapter_intro_menu_overlay_buf_ptr;

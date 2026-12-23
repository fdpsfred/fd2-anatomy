/*
 * anispell.c — full-screen ANI.DAT cinematic / slideshow playback and
 * combat-cinematic background scroll transitions.
 *
 * fd2_play_ani_file_animation_sequence    @ 0x20421 (4 callers)
 * fd2_animate_bg_scroll_right_transition  @ 0x29C90 (2 callers)
 * fd2_animate_bg_scroll_left_transition   @ 0x29DED (1 caller)
 * fd2_play_class_promotion_cinematic           @ 0x2A2E8 (1 caller)
 * fd2_cycle_sprite_anim_with_bg_frames    @ 0x2A5D0 (1 caller, 2 call sites)
 */

#include "fd2.h"
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

/* ----------------------------------------------------------------
 * fd2_play_ani_file_animation_sequence @ 0x20421
 *
 * Play animation anim_idx of ANI.DAT straight onto the screen.
 *
 * ANI.DAT is laid out like the DAT files: a table of 32-bit file
 * offsets at DAT_OFFSET_TABLE_POS, entry anim_idx being where the
 * animation starts. An animation is an ani_stream_header (frame_count
 * frames) followed by the frames, each an ANI_FRAME_HEADER_SIZE-byte
 * header (+0 uint16 size of the frame's data, +2 uint16 number of
 * chunks to decode) and its data. The decoder
 * (fd2_ani_decoder_set_target_buffer, called once before the first
 * frame, and fd2_ani_decoder_decode_frame_bytes per frame) draws at
 * SCREEN_BASE and keeps its palette in a buffer allocated here.
 *
 * After each frame the function waits per_frame_delay milliseconds
 * (delay). With skip_on_key not 0 a pending key then ends the
 * animation; the key is not read. Otherwise the keyboard buffer is
 * cleared before the next frame, as it is once at the start.
 *
 * ANI_TITLE_MENU_REVEAL has a sound: FDOTHER_ANI_1_SFX_BANK is loaded,
 * its sample 0 is started with the first frame, and at the end the
 * sound is stopped (SFX_STOP) and the bank freed.
 *
 * The file is not checked for having opened, nor the buffers for
 * having been allocated.
 * ---------------------------------------------------------------- */
void fd2_play_ani_file_animation_sequence(uint32 /* enum ani_animation */ anim_idx,
                                          uint32 per_frame_delay,
                                          uint32 skip_on_key)
{
    uint32  sfx_bank;
    void   *palette;
    void   *frame_data;
    FILE *fp;
    int16   frame_count;
    int     frame;
    uint8   frame_header[ANI_FRAME_HEADER_SIZE];

    sfx_bank = 0;
    fd2_clear_keyboard_buffer();
    if (anim_idx == ANI_TITLE_MENU_REVEAL) {
        sfx_bank = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_ANI_1_SFX_BANK);
    }

    palette = malloc(VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color));
    frame_data = malloc(SCREEN_SIZE);
    fd2_ani_decoder_set_target_buffer(SCREEN_SIZE, SCREEN_BASE, (uint32)palette);

    /* frame_data first holds the two table entries, then the stream
     * header, then each frame's data. */
    fp = fopen("ANI.DAT", "rb");
    fseek(fp, (long)(anim_idx * 4 + DAT_OFFSET_TABLE_POS), SEEK_SET);
    fread(frame_data, 1, 2 * sizeof(uint32), fp);
    fseek(fp, (long)*(uint32 *)frame_data, SEEK_SET);
    fread(frame_data, 1, ANI_STREAM_HEADER_SIZE, fp);
    frame_count = ((ani_stream_header *)frame_data)->frame_count;

    for (frame = 0; frame < (int)frame_count; frame++) {
        /* The two header words are read where they are used, as the
         * original does (0x2051B, 0x2052D). */
        fread(frame_header, 1, ANI_FRAME_HEADER_SIZE, fp);
        fread(frame_data, 1, *(uint16 *)frame_header, fp);
        fd2_ani_decoder_decode_frame_bytes(*(uint16 *)(frame_header + 2), (uint32)frame_data);
        if (anim_idx == ANI_TITLE_MENU_REVEAL && frame == 0) {
            fd2_play_sfx_with_handle(sfx_bank, 0, 1);
        }
        delay(per_frame_delay);
        if (skip_on_key != 0) {
            if (fd2_check_keyboard_buffer_nonempty()) break;
        }
        fd2_clear_keyboard_buffer();
    }

    free(palette);
    free(frame_data);
    if (sfx_bank != 0) {
        fd2_play_sfx_with_handle(sfx_bank, SFX_STOP, 1);
        free((void *)sfx_bank);
    }
    fclose(fp);
}

/* ----------------------------------------------------------------
 * fd2_animate_bg_scroll_right_transition @ 0x29C90
 *
 * Scrolls the screen horizontally to the scene of one unit: a 320x200
 * window moves left over the composite area and is copied to the screen,
 * so the picture moves right. The old picture leaves to the right, the
 * background layers pass by and the unit's scene comes in from the left.
 *
 * The caller leaves the picture shown so far in the right half of the
 * workspace and has loaded the three layers into
 * data_fd2_battle_special_cinematic_bg_layers.
 *   1. 10 frames: the next layer is drawn in the left half at row 0x32,
 *      and the window moves left from column 288 to column 0, 32 columns a
 *      frame. The old picture leaves to the right, the layers follow it.
 *   2. The scene of the unit: workspace and backdrop buffer are cleared,
 *      background is drawn in the backdrop buffer at row 0x32, then the
 *      mini status panel of the unit (fd2_flash_char_hit_sprite); the
 *      buffer is copied to the left half of the workspace and the first
 *      pose of the unit is drawn over it, in its own colours.
 *   3. 10 frames: the same window movement with the layers drawn in the
 *      right half, so the layers leave to the right and the scene of the
 *      unit follows them. The last frame shows the whole scene.
 *
 * There is no wait between the frames: the length of the transition is
 * the time the drawing takes.
 *
 * Callers: fd2_execute_combat_hit_cinematic after the lead-in scene of an
 * attacker that is not TEAM_ENEMY (shows the defender, 0x2961A) and before
 * the next strike of a TEAM_ENEMY attacker (shows the attacker again,
 * 0x29C74); fd2_execute_special_attack_skill for each target (0x27BC1).
 * fd2_animate_bg_scroll_left_transition moves the window the other way.
 *
 * Args (cdecl, on the stack):
 *   char_idx   - index of the unit in
 *                data_fd2_battle_runtime_char_array_ptr
 *   char_sheet - FIGANI.DAT pose sheet of the unit (anim_sheet)
 *   backdrop   - buffer of SCREEN_SIZE bytes in which the background and
 *                the panel are composed; it still holds them, without the
 *                unit, afterwards
 *   workspace  - composite area of COMPOSITE_AREA_SIZE bytes
 *   background - BG.DAT image (RLE) of the unit's scene, only read
 * ---------------------------------------------------------------- */
void fd2_animate_bg_scroll_right_transition(uint32 char_idx,
                                            uint32 char_sheet,
                                            uint32 backdrop,
                                            uint32 workspace,
                                            uint32 background)
{
    int frame_iter;     /* frames left in the pass: 9 down to 0 */

    /* 1. The picture shown so far leaves to the right. */
    for (frame_iter = 9; frame_iter >= 0; frame_iter--) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_special_cinematic_bg_layers[frame_iter % CINEMATIC_BG_LAYER_COUNT],
            0, 0x32, workspace, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, frame_iter * 32 + workspace,
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }

    /* 2. The scene of the unit, in the left half. */
    memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
    memset((void *)backdrop, 0, SCREEN_SIZE);
    fd2_rle_blit_sprite(background, 0, 0x32, backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_flash_char_hit_sprite(backdrop, char_idx);
    fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_blit_indexed_sprite(char_sheet, 0, workspace, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);

    /* 3. The layers leave to the right. The first pass ended on layer 0;
     * + 2 makes this one go on with layer 2. */
    for (frame_iter = 9; frame_iter >= 0; frame_iter--) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_special_cinematic_bg_layers[(frame_iter + 2) % CINEMATIC_BG_LAYER_COUNT],
            0, 0x32, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, frame_iter * 32 + workspace,
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_bg_scroll_left_transition @ 0x29DED
 *
 * Horizontal scroll from the picture on the screen to the scene of one
 * unit, with the moving background layers of the special cinematics in
 * between: the old picture leaves to the left and the scene comes in from
 * the right. A 320x200 window moves to the right over the composite area
 * and is copied to the screen, so the picture itself moves to the left.
 *
 * The caller leaves the picture shown so far in the left half of the
 * workspace; the three layers are already loaded in
 * data_fd2_battle_special_cinematic_bg_layers.
 *   1. 9 frames: the next layer is drawn in the right half at row 0x32,
 *      and the window moves right from column 32 to column 288, 32 columns
 *      a frame. The old picture leaves to the left, the layers follow it.
 *   2. The scene of the unit: workspace and backdrop are cleared,
 *      background is drawn in backdrop at row 0x32, then the terrain
 *      platform at (0xA4, 0x9D) and the mini status panel of the unit
 *      (fd2_flash_char_hit_sprite); backdrop is copied to the right half
 *      of the workspace and the first pose of the unit is drawn over it,
 *      in its own colours.
 *   3. 10 frames: the window moves from column 32 to column 320 with the
 *      layers drawn in the left half, so the layers leave to the left and
 *      the scene of the unit follows them. The last frame shows the whole
 *      scene.
 *
 * There is no wait between the frames: the length of the transition is
 * the time the drawing takes.
 *
 * Caller: fd2_execute_combat_hit_cinematic, after the lead-in scene of a
 * TEAM_ENEMY attacker (shows the defender, 0x296FD) and before the next
 * strike of an attacker of another team (shows the attacker again,
 * 0x29C01). fd2_animate_bg_scroll_right_transition scrolls the other way;
 * it takes no platform.
 *
 * Args (cdecl, on the stack):
 *   char_idx   - index of the unit in
 *                data_fd2_battle_runtime_char_array_ptr
 *   char_sheet - FIGANI.DAT pose sheet of the unit (anim_sheet)
 *   platform   - TAI.DAT image (RLE) of the terrain platform under the unit
 *   backdrop   - buffer of SCREEN_SIZE bytes the scene is composed in;
 *                afterwards it holds the background, the platform and the
 *                panel without the unit
 *   workspace  - composite area of COMPOSITE_AREA_SIZE bytes
 *   background - BG.DAT background image (RLE) of the unit's scene, only
 *                read
 * ---------------------------------------------------------------- */
void fd2_animate_bg_scroll_left_transition(uint32 char_idx,
                                           uint32 char_sheet,
                                           uint32 platform,
                                           uint32 backdrop,
                                           uint32 workspace,
                                           uint32 background)
{
    int frame_iter;

    /* 1. The picture shown so far leaves to the left. The window position is
     * added as a byte offset to a pointer, in both passes: the original works
     * it out in EAX and keeps the counter (0x29F4C-0x29F53); the sum of two
     * integers shifts the counter itself and reads the layer table with two
     * more instructions (0x29E20). */
    for (frame_iter = 1; frame_iter < 10; frame_iter++) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_special_cinematic_bg_layers[frame_iter % CINEMATIC_BG_LAYER_COUNT],
            0, 0x32, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH,
                           (uint32)((uint8 *)workspace + frame_iter * 32),
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }

    /* 2. The scene of the unit, in the right half. */
    memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
    memset((void *)backdrop, 0, SCREEN_SIZE);
    fd2_rle_blit_sprite(background, 0, 0x32, backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_rle_blit_sprite(platform, 0xA4, 0x9D, backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_flash_char_hit_sprite(backdrop, char_idx);
    fd2_blit_rectangle(workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_blit_indexed_sprite(char_sheet, 0, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);

    /* 3. The layers leave to the left. The first pass ended on layer 0;
     * + 1 makes this one start on layer 2. */
    for (frame_iter = 1; frame_iter <= 10; frame_iter++) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_special_cinematic_bg_layers[(frame_iter + 1) % CINEMATIC_BG_LAYER_COUNT],
            0, 0x32, workspace, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH,
                           (uint32)((uint8 *)workspace + frame_iter * 32),
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }
}

/* ----------------------------------------------------------------
 * fd2_play_class_promotion_cinematic @ 0x2A2E8
 *
 * Plays the class promotion show at the church: the character's idle
 * poses in the old form, a white flash, then the idle poses in the new
 * form, over the three cycling background layers. The only caller is
 * fd2_run_class_promotion_menu_main (0x31551), which writes target_form
 * to the character's form_id only after this function has returned, so
 * the old form is still read from the character here.
 *
 * Loads BG.DAT entries BG_SPECIAL_CINEMATIC_LAYER_0..2 into
 * data_fd2_battle_special_cinematic_bg_layers and the FIGANI.DAT idle
 * pose sheet (form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE) of each
 * form, allocates the composite area, saves the screen, fades to black
 * and waits one BIOS tick. Then:
 *   1. Slide-in, 9 frames with no wait between them: the first pose of
 *      the old form moves left from x 80 to x 0, 10 pixels a frame,
 *      while the amount subtracted from the palette drops from 48 to 0,
 *      6 a frame, so the picture comes up from dark. The layer index is
 *      advanced before each frame, so the first frame shows layer 1.
 *   2. 16 frames of the old form's poses
 *      (fd2_cycle_sprite_anim_with_bg_frames).
 *   3. Flash, 20 steps of 10 ms: the amount added to the palette rises
 *      from 0 to 57, 3 a step.
 *   4. The first pose of the new form over layer 0, at x 200, shown when
 *      the palette goes back to normal; then 24 frames of its poses,
 *      which are drawn at x 0.
 *   5. Fade to black, restore the saved screen, fade in and free every
 *      buffer. The freed layer pointers stay in the global array.
 *
 * Args (cdecl, on the stack):
 *   promoting_char_idx - index of the character in
 *                        data_fd2_battle_runtime_char_array_ptr
 *   target_form        - form the character is promoted to (the form_id
 *                        it is about to get)
 * ---------------------------------------------------------------- */
void fd2_play_class_promotion_cinematic(uint32 promoting_char_idx, uint32 target_form)
{
    int         bg_layer_idx = 0;
    int         last_tick;          /* never assigned; see the slide-in loop */
    uint8      *composite;
    anim_sheet *old_form_sheet;
    anim_sheet *new_form_sheet;
    void       *saved_screen;
    int         step;

    /* The layers are cleared first, so passing layers 1 and 2 as the old
     * buffers to free (0x2A323, 0x2A33D) frees nothing. */
    data_fd2_battle_special_cinematic_bg_layers[0] = 0;
    data_fd2_battle_special_cinematic_bg_layers[1] = 0;
    data_fd2_battle_special_cinematic_bg_layers[2] = 0;
    data_fd2_battle_special_cinematic_bg_layers[0] = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_bg_dat, 0, BG_SPECIAL_CINEMATIC_LAYER_0);
    data_fd2_battle_special_cinematic_bg_layers[1] = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_bg_dat,
        (uint32)data_fd2_battle_special_cinematic_bg_layers[1], BG_SPECIAL_CINEMATIC_LAYER_1);
    data_fd2_battle_special_cinematic_bg_layers[2] = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_bg_dat,
        (uint32)data_fd2_battle_special_cinematic_bg_layers[2], BG_SPECIAL_CINEMATIC_LAYER_2);

    composite = (uint8 *)malloc(COMPOSITE_AREA_SIZE);
    old_form_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        (uint32)data_fd2_battle_runtime_char_array_ptr[promoting_char_idx].form_id
            * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);
    new_form_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        target_form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);
    saved_screen = malloc(SCREEN_SIZE);
    memmove(saved_screen, (void *)SCREEN_BASE, SCREEN_SIZE);

    fd2_play_palette_fade_to_black();
    fd2_wait_n_bios_ticks(1);

    /* 1. The old form slides in from the right and comes up from dark. */
    for (step = 8; step >= 0; step--) {
        memset(composite, 0, COMPOSITE_AREA_SIZE);
        /* The background advances on every frame. The original reads the
         * tick (0x2A46D-0x2A472) and then branches with JZ (0x2A475) with
         * no compare in between: that is what WPP386 makes of a compare
         * with a variable that is never assigned. The JZ sees the flags of
         * the ADD ESP,0xC after memset (0x2A46A), which is never zero, so
         * it is never taken. Assigning last_tick would change that. */
        if ((int)(int16)BIOS_TICK_WORD != last_tick) {
            bg_layer_idx = (bg_layer_idx + 1) % CINEMATIC_BG_LAYER_COUNT;
        }
        fd2_rle_blit_sprite((uint32)data_fd2_battle_special_cinematic_bg_layers[bg_layer_idx],
                            0, 50, (uint32)composite, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)old_form_sheet, 0, (uint32)composite + step * 10,
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)composite, COMPOSITE_AREA_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, step * 6);
    }

    /* 2. The old form's idle poses. */
    fd2_cycle_sprite_anim_with_bg_frames(old_form_sheet, composite, 16);

    /* 3. Flash to white. */
    for (step = 0; step < 20; step++) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, step * 3);
        delay(10);
    }

    /* 4. The new form. step is still 20 here, which puts the first picture
     * at x 200 (0x2A4FC). */
    memset(composite, 0, COMPOSITE_AREA_SIZE);
    fd2_rle_blit_sprite((uint32)data_fd2_battle_special_cinematic_bg_layers[0], 0, 50,
                        (uint32)composite, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_indexed_sprite((uint32)new_form_sheet, 0, (uint32)composite + step * 10,
                            COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)composite, COMPOSITE_AREA_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_cycle_sprite_anim_with_bg_frames(new_form_sheet, composite, 24);

    /* 5. Back to the screen that was showing before. */
    fd2_play_palette_fade_to_black();
    memmove((void *)SCREEN_BASE, saved_screen, SCREEN_SIZE);
    fd2_play_palette_fade_in();

    free(saved_screen);
    free(data_fd2_battle_special_cinematic_bg_layers[0]);
    free(data_fd2_battle_special_cinematic_bg_layers[1]);
    free(data_fd2_battle_special_cinematic_bg_layers[2]);
    free(old_form_sheet);
    free(new_form_sheet);
    free(composite);
}

/* ----------------------------------------------------------------
 * fd2_cycle_sprite_anim_with_bg_frames @ 0x2A5D0
 *
 * Plays frame_total one-tick frames of a looping pose animation over the
 * three cycling background layers of the class promotion cinematic. The
 * only caller is fd2_play_class_promotion_cinematic, with two call sites:
 * the FIGANI.DAT idle pose sheet (FIGANI_SHEET_IDLE) of the promoting
 * character for 16 frames (0x2A498) and the one of the new form for 24
 * frames (0x2A54A).
 *
 * Each frame:
 *   - clears the whole composite area (COMPOSITE_AREA_SIZE bytes);
 *   - advances the layer index to (index + 1) % CINEMATIC_BG_LAYER_COUNT
 *     and draws data_fd2_battle_special_cinematic_bg_layers[index] at
 *     x 0, row 50 of the composite area. The index starts at 0, so the
 *     first frame shows layer 1;
 *   - draws the current pose over it with fd2_blit_indexed_sprite;
 *   - copies the left SCREEN_WIDTH x SCREEN_HEIGHT part of the composite
 *     area to the screen at SCREEN_BASE;
 *   - counts one redraw of the pose. When the count equals the pose's
 *     anim_frame.hold_count it restarts at 0 and the next pose is
 *     selected; after the last pose (anim_sheet.frame_count) the
 *     animation starts over from pose 0;
 *   - waits one BIOS tick with fd2_wait_n_bios_ticks(1).
 *
 * The hold test is an equality test made after the increment: a pose
 * whose hold_count is 0 stays until the 32-bit count wraps around. A
 * sheet whose frame_count is 0 likewise never wraps the pose index.
 *
 * The tick wait starts when the drawing of the frame is done, so a frame
 * lasts the drawing time plus the rest of the current tick.
 *
 * Args (cdecl, all on the stack):
 *   pose_sheet  - the animated sprite sheet to play
 *   composite   - composite area of COMPOSITE_AREA_SIZE bytes with rows
 *                 COMPOSITE_AREA_PITCH bytes apart, used as scratch
 *   frame_total - number of frames to show; compared signed against the
 *                 frame counter, so a value <= 0 shows nothing
 * ---------------------------------------------------------------- */
void fd2_cycle_sprite_anim_with_bg_frames(anim_sheet *pose_sheet, uint8 *composite,
                                          int32 frame_total)
{
    uint32      pose_idx;
    int32       bg_layer_idx;
    uint32      redraw_count;
    int32       frame;
    anim_frame *pose;

    pose_idx = 0;
    bg_layer_idx = 0;
    redraw_count = 0;
    for (frame = 0; frame < frame_total; frame++) {
        memset(composite, 0, COMPOSITE_AREA_SIZE);
        bg_layer_idx = (bg_layer_idx + 1) % CINEMATIC_BG_LAYER_COUNT;
        fd2_rle_blit_sprite((uint32)data_fd2_battle_special_cinematic_bg_layers[bg_layer_idx],
                            0, 50, (uint32)composite, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)pose_sheet, pose_idx, (uint32)composite,
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)composite,
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);

        pose = (anim_frame *)((uint8 *)pose_sheet + pose_sheet->frame_offsets[pose_idx]);
        redraw_count++;
        if (redraw_count == pose->hold_count) {
            redraw_count = 0;
            pose_idx++;
            if (pose_idx == pose_sheet->frame_count) {
                pose_idx = 0;
            }
        }
        fd2_wait_n_bios_ticks(1);
    }
}

/* ----------------------------------------------------------------
 * fd2_play_spell_cast_sequence @ 0x2A6BD  (2 callers)
 *
 * The master "big spell cast" animation + damage-application orchestrator.
 * Callers: fd2_execute_ai_offensive_spell @ 0x15311 (enemy AI offensive
 * spell) and fd2_spell_selection_menu_main @ 0x1CFF0 (player menu cast).
 *
 * Top-level dispatch on spell_id:
 *   spell_id >= 0x20                  -> fd2_execute_summon_spell_cast
 *   spell_id == 0x18 or in 0x1C..0x1F -> fd2_execute_special_attack_skill
 *   otherwise (0x00..0x17,0x19..0x1B) -> inline main sequence below.
 *
 * The inline sequence frees the scratch caches, loads the battle backdrop
 * (BG.DAT / TAI.DAT), the caster + per-target FIGANI streams and the
 * spell-specific FDOTHER sprite, allocates a 64000-byte backbuffer and a
 * 0x2A300 frame-scratch, then runs the cast animation in phases driven by a
 * per-spell function-pointer "cinematic phase handler" table @ 0x523B9. Each
 * handler call returns the frame count for that phase and is invoked with
 * (caster_idx, team_caster_sprite, work_buffer, stride, phase_code). The
 * HP bar of each target is lerped from its pre-cast value down to the value
 * computed by fd2_calc_magic_damage (which itself applies the damage); the
 * original HP is restored before the lerp and the final HP is written by
 * calc_magic_damage. Finally all resources are freed and the battle scene
 * caches are reloaded.
 *
 * Notes on the emit:
 *  - The dispatch table @ 0x523B9 is called via an FF /4 indirect jump
 *    pushing 5 args + ADD ESP,0x14 with the result in EAX (a frame count);
 *    Ghidra's decompiler masks the args (shows "()") because it lacks the
 *    fn-ptr signature. The 5 args are reconstructed from the disassembly:
 *    phase_code is the per-call-site immediate (0..8), the work-buffer
 *    pointer matches the buffer used by the adjacent blit, and stride is
 *    0x140 for the full-frame phases / 0x280 for the wide composite phases.
 *  - The 6 small const tables (shake X/Y offsets, HP-lerp hit counts, the
 *    player/enemy caster sprite-id tables and the intro SFX-bank table) are
 *    function-local const arrays in the original (the disassembly copies
 *    each from .rodata onto the stack with REP MOVSD before use). They are
 *    indexed by spell_id; for spell_id >= the table length this is a latent
 *    out-of-bounds read in the original that reads adjacent stack locals
 *    (it only feeds the cosmetic HP-bar lerp speed / sprite selection — the
 *    applied damage is unaffected). Reproduced verbatim. See emit_issues.json.
 *  - target FIGANI streams are held in a 30-dword stack buffer; index [0] is
 *    the decompiler's "pTarget_first_figani", indices [0..target_count-1] are
 *    the per-target streams (the original's off-by-one pointer arithmetic
 *    target_figani_arr + i*4 - 4 resolves to figani_buf[i]).
 *  - calc_magic_damage returns the damage amount; 0 means a miss (no HP
 *    change, "miss" frame shown). EAX after that CALL is the damage value
 *    (verified against the disassembly SETZ -> is_miss byte).
 *
 * cdecl, void return.
 * ---------------------------------------------------------------- */
void fd2_play_spell_cast_sequence(uint32 caster_idx, uint32 spell_id,
                                  uint32 target_count, uint32 target_ids_arg)
{
    /* function-local const tables (the original copies each from .rodata onto
     * the stack with REP MOVSD before use; emitted as initialized const locals
     * so Watcom reproduces the same rodata->stack copy). */
    const int32 shake_x_offsets[4]      = { 6, 4, 2, 0 };
    const int32 shake_y_row_offsets[4]  = { -3, -2, -1, 0 };
    const uint8 hp_lerp_hits[10]        = { 7, 8, 6, 13, 6, 6, 5, 5, 16, 20 };
    /* FDOTHER.DAT spell-effect sprite sheets by spell_id, for a caster whose
     * team is not TEAM_ENEMY (no entry for SPELL_DEATH_CURSE). */
    const uint8 player_team_sprite_id[9]  = {
        FDOTHER_SPELL_FIRE_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_BLAZE_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_FLAME_DRAGON_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_SKYFIRE_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_SHOCK_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_THUNDERBOLT_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_THUNDERCLAP_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_DIVINE_THUNDER_PLAYER_SIDE_SPRITES,
        FDOTHER_SPELL_HOLY_BOLT_PLAYER_SIDE_SPRITES
    };
    /* the same for a TEAM_ENEMY caster */
    const uint8 enemy_team_sprite_id[10]  = {
        FDOTHER_SPELL_FIRE_ENEMY_SPRITES,
        FDOTHER_SPELL_BLAZE_ENEMY_SPRITES,
        FDOTHER_SPELL_FLAME_DRAGON_ENEMY_SPRITES,
        FDOTHER_SPELL_SKYFIRE_ENEMY_SPRITES,
        FDOTHER_SPELL_SHOCK_ENEMY_SPRITES,
        FDOTHER_SPELL_THUNDERBOLT_ENEMY_SPRITES,
        FDOTHER_SPELL_THUNDERCLAP_ENEMY_SPRITES,
        FDOTHER_SPELL_DIVINE_THUNDER_ENEMY_SPRITES,
        FDOTHER_SPELL_HOLY_BOLT_ENEMY_SPRITES,
        FDOTHER_SPELL_DEATH_CURSE_ENEMY_SPRITES
    };
    /* FDOTHER.DAT SFX bank of the cast, by spell_id */
    const uint8 intro_sfx_bank[10]      = {
        FDOTHER_SPELL_FIRE_SFX_BANK,
        FDOTHER_SPELL_FIRE_SFX_BANK,
        FDOTHER_SPELL_FLAME_DRAGON_SFX_BANK,
        FDOTHER_SPELL_SKYFIRE_SFX_BANK,
        FDOTHER_SPELL_SHOCK_SFX_BANK,
        FDOTHER_SPELL_THUNDERBOLT_SFX_BANK,
        FDOTHER_SPELL_THUNDERCLAP_SFX_BANK,
        FDOTHER_EARTHQUAKE_SFX_BANK,
        FDOTHER_SPELL_HOLY_BOLT_SFX_BANK,
        FDOTHER_SPELL_DEATH_CURSE_SFX_BANK
    };

    uint8  *target_ids = (uint8 *)target_ids_arg;
    uint32  figani_buf[SPELL_CAST_FIGANI_SLOT_COUNT];
    uint8   tile_attr_buf[8];

    runtime_char *caster;
    runtime_char *tgt;
    uint32  bg_idx;
    uint32  tai_idx;
    uint32  cinematic_mode;
    uint32  team_caster_sprite;
    uint32  bg_resource;
    uint32  tai_resource;
    uint32  caster_figani_a;
    uint32  caster_figani_b;
    void   *backbuf;
    void   *work;
    uint32  caster_anim_base;
    uint32  caster_last_frame;

    uint32  palette_op_base;   /* enum spell_hit_tint_ramp */
    uint32  shine_table_offset;     /* portrait_load_idx_offset, init 0x0B */
    uint32  shake_step_counter;     /* palette_y_loop_counter, init 8 */
    uint32  shake_idx;              /* palette_idx, init 3 */
    int32   shake_y_dir;            /* palette_y_dir_sign, init -1 */
    uint32  swap_toggle;            /* init 0 */

    int     i;
    int     n_frames;
    uint32  target_iter;
    int     anim_iter;
    uint32  hit_count;
    int     damage;
    int16   starting_hp;
    int16   final_hp;
    uint8   is_miss;
    uint32  swap_buf;
    uint32  ret_phase;
    uint32  flash_unit;

    shake_step_counter = 8;
    shake_idx = 3;
    shake_y_dir = -1;
    palette_op_base = SPELL_HIT_TINT_RAMP_EARLY_SPELLS;
    shine_table_offset = PALETTE_REMAP_RED_RAMP;
    swap_toggle = 0;

    if ((int)spell_id >= (int)SPELL_SERAPH) {
        fd2_execute_summon_spell_cast(caster_idx, spell_id, target_count,
                                      (int)target_ids_arg);
        return;
    }

    if ((spell_id == SPELL_DRAGON_BREAKER) || ((int)SPELL_PARALYZE < (int)spell_id)) {
        fd2_execute_special_attack_skill(caster_idx, spell_id, (int)target_count,
                                         target_ids);
        return;
    }

    if (spell_id == SPELL_HOLY_BOLT) {
        palette_op_base = SPELL_HIT_TINT_RAMP_LATER_SPELLS;
        shine_table_offset = PALETTE_REMAP_WHITE_RAMP;
    } else if ((int)SPELL_SKYFIRE < (int)spell_id) {
        palette_op_base = SPELL_HIT_TINT_RAMP_LATER_SPELLS;
        shine_table_offset = PALETTE_REMAP_BLUE_RAMP;
    }

    free((void *)data_fd2_portrait_sprite_cache);
    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;

    for (i = 0; i < (int)SPELL_CAST_FIGANI_SLOT_COUNT; i++) {
        figani_buf[i] = 0;
    }

    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    fd2_read_tile_attribute_at_pos(caster->pos_x, caster->pos_y,
                                   (tile_info *)tile_attr_buf);

    cinematic_mode = (uint32)data_fd2_chapter_combat_cinematic_mode_per_chapter
                         [data_fd2_chapter_current_chapter_id];
    if ((fd2_check_char_is_flying(caster_idx) == 0) || (cinematic_mode == 0)) {
        cinematic_mode = (uint32)tile_attr_buf[6];
    }

    {
        uint32 resolved_terrain;
        resolved_terrain =
            (uint32)fd2_resolve_terrain_for_aoe_targets((int)target_count,
                                                        (uint8 *)target_ids_arg);
        tai_idx = cinematic_mode;
        bg_idx = resolved_terrain;
        if (caster->team == 0) {
            tai_idx = resolved_terrain;
            bg_idx = cinematic_mode;
        }
    }

    bg_resource = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_bg_dat, 0, bg_idx);
    tai_resource = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_tai_dat, 0, tai_idx);

    backbuf = malloc(SCREEN_SIZE);
    work = malloc(COMPOSITE_AREA_PITCH * 270);
    memset(backbuf, 0, SCREEN_SIZE);
    fd2_flash_char_hit_sprite((uint32)backbuf, caster_idx);
    fd2_flash_char_hit_sprite((uint32)backbuf, (uint32)target_ids[0]);
    fd2_rle_blit_sprite(bg_resource, 0, 0x32, (uint32)backbuf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);

    caster = data_fd2_battle_runtime_char_array_ptr;
    caster_anim_base =
        (uint32)data_fd2_battle_runtime_char_array_ptr[caster_idx].form_id * FIGANI_SHEETS_PER_FORM;
    caster_figani_a = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0, caster_anim_base);
    caster_figani_b = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0, caster_anim_base + FIGANI_SHEET_CAST);

    data_fd2_audio_summon_spell_sfx_bank_buf_ptr = 0;
    data_fd2_audio_summon_spell_sfx_bank_buf_ptr = (uint8 *)(fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
        (uint32)intro_sfx_bank[spell_id]));

    if (*(int16 *)caster_figani_b == 0) {
        caster_figani_b = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat,
            caster_figani_b, caster_anim_base + FIGANI_SHEET_ATTACK);
    }

    fd2_play_palette_fade_to_black();

    for (i = 0; i < (int)target_count; i++) {
        figani_buf[i] = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat, figani_buf[i],
            (uint32)data_fd2_battle_runtime_char_array_ptr[target_ids[i]].form_id * FIGANI_SHEETS_PER_FORM);
    }

    if (caster[caster_idx].team == 0) {
        team_caster_sprite = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
            (uint32)enemy_team_sprite_id[spell_id]);
    } else {
        team_caster_sprite = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
            (uint32)player_team_sprite_id[spell_id]);
    }

    fd2_play_char_intro_slide_in_anim(caster_idx, 0, caster_figani_a, figani_buf[0],
                                      (uint32)work, (uint32)backbuf, tai_resource);
    fd2_play_figani_animation_loop(caster_idx, spell_id, (anim_sheet *)caster_figani_b,
                                   (anim_sheet *)figani_buf[0], (uint32)work, (uint32)backbuf,
                                   bg_resource, tai_resource);

    /* pre-cast slide-in (spell_id == 9 only) */
    if (spell_id == SPELL_DEATH_CURSE) {
        for (i = 0; i < 0xb; i++) {
            fd2_blit_rectangle((uint32)work + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, (uint32)backbuf,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            if (i != 10) {
                fd2_blit_indexed_sprite(caster_figani_a, 0,
                                        (int)((uint32)work + SCREEN_WIDTH) + i * -10, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            }
            fd2_blit_indexed_sprite(figani_buf[0], 0, (int)((uint32)work + SCREEN_WIDTH), COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
        delay(500);
    }

    caster_last_frame = *(uint8 *)caster_figani_b - 1;

    /* pre-cast animation loop (phase 0 returns the frame count) */
    n_frames = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                   caster_idx, team_caster_sprite, (uint32)work, SCREEN_PITCH, CAST_PHASE_OPEN_BEGIN);
    fd2_step_figani_pose_animation((anim_sheet *)figani_buf[0], FIGANI_POSE_ANIM_REWIND, (uint32)work, COMPOSITE_AREA_PITCH);
    for (i = 0; i < n_frames; i++) {
        fd2_blit_rectangle((uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, (uint32)backbuf,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_OPEN_BACK);
        if (spell_id != SPELL_DEATH_CURSE) {
            fd2_blit_indexed_sprite(caster_figani_b, caster_last_frame,
                                    (int)((uint32)work + SPELL_CAST_VIEW_OFFSET), COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_step_figani_pose_animation((anim_sheet *)figani_buf[0], RLE_PALETTE_OP_PASSTHROUGH,
                                       (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_OPEN_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* main cast loop, per target */
    for (target_iter = 0; (int)target_iter < (int)target_count; target_iter++) {
        n_frames = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                       caster_idx, team_caster_sprite, (uint32)work, SCREEN_PITCH, CAST_PHASE_HIT_BEGIN);
        fd2_step_figani_pose_animation((anim_sheet *)figani_buf[0], FIGANI_POSE_ANIM_REWIND, (uint32)work, COMPOSITE_AREA_PITCH);

        tgt = &data_fd2_battle_runtime_char_array_ptr[target_ids[target_iter]];
        starting_hp = (int16)tgt->hp_current;
        damage = fd2_calc_magic_damage((uint32)target_ids[target_iter], spell_id);
        final_hp = (int16)tgt->hp_current;
        tgt->hp_current = (uint16)starting_hp;
        is_miss = (uint8)(damage == 0);
        hit_count = 1;

        for (anim_iter = 0; anim_iter < n_frames; anim_iter++) {
            if ((spell_id == SPELL_DIVINE_THUNDER) || (spell_id == SPELL_SKYFIRE) || (spell_id == SPELL_DEATH_CURSE)) {
                swap_toggle = swap_toggle ^ 1;
                swap_buf = (uint32)work + SPELL_CAST_VIEW_OFFSET - swap_toggle * COMPOSITE_AREA_PITCH;
            } else {
                swap_buf = (uint32)work + SPELL_CAST_VIEW_OFFSET;
            }
            fd2_blit_rectangle(swap_buf, COMPOSITE_AREA_PITCH, (uint32)backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_BACK);
            if (spell_id != SPELL_DEATH_CURSE) {
                fd2_blit_indexed_sprite(caster_figani_b, caster_last_frame,
                                        (int)((uint32)work + SPELL_CAST_VIEW_OFFSET), COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            }
            if (is_miss) {
                fd2_step_figani_pose_animation((anim_sheet *)figani_buf[target_iter], RLE_PALETTE_OP_PASSTHROUGH,
                                               (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH);
                data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                    caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_FRONT);
            } else {
                fd2_step_figani_pose_animation(
                    (anim_sheet *)figani_buf[target_iter],
                    shake_step_counter * 0x100 + palette_op_base,
                    shake_y_row_offsets[shake_idx] * COMPOSITE_AREA_PITCH +
                        shake_x_offsets[shake_idx] * shake_y_dir +
                        (uint32)work + SPELL_CAST_VIEW_OFFSET,
                    COMPOSITE_AREA_PITCH);
                shake_step_counter = shake_step_counter - 1;
                if (shake_step_counter == 1) {
                    shake_step_counter = 8;
                }
                if (shake_idx != 3) {
                    shake_idx = shake_idx + 1;
                }
                ret_phase = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                                caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_FRONT);
                if (ret_phase == 1) {
                    flash_unit = 1;
                    if ((int)hit_count <= (int)(uint32)hp_lerp_hits[spell_id]) {
                        tgt->hp_current = (uint16)
                            (starting_hp -
                             (int16)(((int)(starting_hp - final_hp) * (int)hit_count) /
                                     (int)(uint32)hp_lerp_hits[spell_id]));
                        flash_unit = (uint32)target_ids[target_iter];
                        fd2_flash_char_hit_sprite((uint32)backbuf, flash_unit);
                        hit_count = hit_count + 1;
                    }
                    shake_idx = 0;
                    /* shake_y_dir is computed from the freshly-advanced RNG
                     * seed left in EAX by fd2_advance_rng_state (range
                     * [0,0xFFFF]), NOT from flash_unit. The decompiler
                     * mis-attributes the IDIV operand to flash_unit because
                     * fd2_advance_rng_state is prototyped void; the
                     * disassembly (0x2af40-0x2af58) divides the CALL's EAX
                     * return by 3. Ghidra EAX-tracking bug, corrected here. */
                    shake_y_dir = 1 - (int)fd2_advance_rng_state() % 3;
                }
            }
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(1);
        }

        if (target_count - 1 != target_iter) {
            fd2_animate_spell_hit_cinematic(caster_idx, team_caster_sprite,
                                            (anim_sheet *)caster_figani_b,
                                            (anim_sheet *)figani_buf[target_iter], (uint32)work,
                                            (uint32)backbuf,
                                            (anim_sheet *)figani_buf[target_iter + 1],
                                            spell_id);
            fd2_flash_char_hit_sprite((uint32)backbuf,
                                      (uint32)target_ids[target_iter + 1]);
        }
    }

    /* post-cast animation loop (phase 6 returns the frame count) */
    n_frames = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                   caster_idx, team_caster_sprite, (uint32)work, SCREEN_PITCH, CAST_PHASE_CLOSE_BEGIN);
    for (i = 0; i < n_frames; i++) {
        fd2_blit_rectangle((uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, (uint32)backbuf,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_CLOSE_BACK);
        if (spell_id != SPELL_DEATH_CURSE) {
            fd2_blit_indexed_sprite(caster_figani_b, caster_last_frame,
                                    (int)((uint32)work + SPELL_CAST_VIEW_OFFSET), COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_step_figani_pose_animation((anim_sheet *)figani_buf[target_count - 1], RLE_PALETTE_OP_PASSTHROUGH,
                                       (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, team_caster_sprite, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, CAST_PHASE_CLOSE_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work + SPELL_CAST_VIEW_OFFSET, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* post-cast slide-out (spell_id == 9 only) */
    if (spell_id == SPELL_DEATH_CURSE) {
        for (i = 7; -1 < i; i--) {
            uint32 slide_buf = (uint32)work + SCREEN_WIDTH;
            fd2_blit_rectangle(slide_buf, COMPOSITE_AREA_PITCH, (uint32)backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_blit_indexed_sprite(caster_figani_a, 0, (int)slide_buf + i * -10, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_indexed_sprite(figani_buf[0], 0, (int)slide_buf, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, slide_buf, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
    }

    /* final shake / shine lerp (4 frames) */
    for (i = 1; i < 4; i++) {
        int32 shine_remap;
        fd2_blit_rectangle((uint32)work, SCREEN_PITCH, (uint32)backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        shine_remap = *(int32 *)(data_fd2_tile_anim_table_base + 6 +
                                 (shine_table_offset + i) * 4) +
                      (int32)data_fd2_tile_anim_table_base;
        fd2_rle_blit_with_palette_remap((uint16 *)bg_resource, 0, 0x32, (uint32)backbuf, SCREEN_PITCH, shine_remap);
        fd2_rle_blit_with_palette_remap((uint16 *)tai_resource, 0xa4, 0x9d, (uint32)backbuf, SCREEN_PITCH, shine_remap);
        fd2_blit_indexed_sprite(caster_figani_b, 0, (int)(uint32)work, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_step_figani_pose_animation((anim_sheet *)figani_buf[target_count - 1], RLE_PALETTE_OP_PASSTHROUGH,
                                       (uint32)work, SCREEN_PITCH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    fd2_blit_rectangle((uint32)work, SCREEN_PITCH, (uint32)backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_rle_blit_sprite(bg_resource, 0, 0x32, (uint32)backbuf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_rle_blit_sprite(tai_resource, 0xa4, 0x9d, (uint32)backbuf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_indexed_sprite(caster_figani_b, 0, (int)(uint32)work, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_step_figani_pose_animation((anim_sheet *)figani_buf[target_count - 1], RLE_PALETTE_OP_PASSTHROUGH,
                                   (uint32)work, SCREEN_PITCH);
    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)work, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, SFX_STOP, 1);
    free((void *)(uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr);
    free((void *)team_caster_sprite);
    for (i = 0; i < (int)target_count; i++) {
        free((void *)figani_buf[i]);
    }
    free(backbuf);
    free(work);
    free((void *)caster_figani_a);
    free((void *)caster_figani_b);
    free((void *)bg_resource);
    free((void *)tai_resource);

    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat, (uint32)data_fd2_battle_scene_tile_gfx_ptr,
        (uint32)data_fd2_tile_event_data_table_ptr->tile_set_id * 2);
    fd2_restore_portrait_cache_from_tmp();
    fd2_wait_n_bios_ticks(8);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
}

/* --------------------------------------------------------------------------
 * Module data
 * ------------------------------------------------------------------------ */

/*
 * Spell-cast SFX bank buffer pointer @ 0x5411F (FDOTHER.DAT bank, malloc-backed).
 * Mutable runtime handle: zeroed then assigned the loaded FDOTHER.DAT bank in
 * fd2_play_spell_cast_sequence (intro_sfx_bank[spell_id], the inline-spell path)
 * and fd2_execute_summon_spell_cast (sfx_bank_index_table[spell_id-0x20], the
 * summon path 0x20..0x23). Read back by those two casters and by the summon
 * animation tick handlers / fd2_play_figani_animation_loop to play sample slots
 * during the cinematic; played out and freed at teardown. Zero-initialized
 * (.bss). The "summon" in the name reflects the heaviest user, but the general
 * spell-cast path uses it too.
 */
uint8 *data_fd2_audio_summon_spell_sfx_bank_buf_ptr;

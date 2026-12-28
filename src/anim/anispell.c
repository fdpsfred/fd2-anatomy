/*
 * anispell.c — full-screen ANI.DAT cinematic / slideshow playback and
 * combat-cinematic background scroll transitions.
 *
 * fd2_play_ani_file_animation_sequence    @ 0x20421 (4 callers)
 * fd2_animate_bg_scroll_right_transition  @ 0x29C90 (2 callers)
 * fd2_animate_bg_scroll_left_transition   @ 0x29DED (1 caller)
 * fd2_play_class_promotion_cinematic           @ 0x2A2E8 (1 caller)
 * fd2_cycle_sprite_anim_with_bg_frames    @ 0x2A5D0 (1 caller, 2 call sites)
 * fd2_play_spell_cast_sequence            @ 0x2A6BD (2 callers)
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
 *      mini status panel of the unit
 *      (fd2_render_mini_char_status_panel_by_team); the buffer is copied to
 *      the left half of the workspace and the first pose of the unit is
 *      drawn over it, in its own colours.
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
    fd2_render_mini_char_status_panel_by_team(backdrop, char_idx);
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
 *      (fd2_render_mini_char_status_panel_by_team); backdrop is copied to
 *      the right half of the workspace and the first pose of the unit is
 *      drawn over it, in its own colours.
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
    fd2_render_mini_char_status_panel_by_team(backdrop, char_idx);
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
 *   4. The first pose of the new form over layer 0, at x 200, which is
 *      entirely off the screen, shown when the palette goes back to normal;
 *      then 24 frames of its poses, which are drawn at x 0. The sheet is not
 *      checked: that of form 0x30 (promoted 凱拉斯) is empty, and the game hangs
 *      drawing garbage as its first pose (0x2A508).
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
     * at x 200, off the screen (0x2A4FC). */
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
 * Cinematic and damage of an attack spell cast on one or more targets.
 * Called by fd2_execute_ai_offensive_spell (0x15311) and by
 * fd2_spell_selection_menu_main (0x1CFF0).
 *
 *   caster_idx    runtime_char index of the caster.
 *   spell_id      an enum spell_id value, compared as signed.
 *   target_count  number of targets (signed bound of the target loops).
 *   target_ids    address of the byte array of target runtime_char
 *                 indices.
 *
 * Spells from SPELL_SERAPH up are handed to fd2_execute_summon_spell_cast,
 * SPELL_DRAGON_BREAKER and those above SPELL_PARALYZE to
 * fd2_execute_special_attack_skill. The rest are played here. The local
 * tables and
 * data_fd2_battle_spell_cast_cinematic_phase_handler_table have entries for
 * SPELL_FIRE to SPELL_DEATH_CURSE only and spell_id is not checked against
 * them; the two callers send no other spell below SPELL_DRAGON_BREAKER.
 * player_side_sprites has no entry for SPELL_DEATH_CURSE either: for a
 * caster that is not on TEAM_ENEMY the original reads the frame byte after
 * the table (0x2AACB).
 *
 * Phase handlers. The handler of the spell draws its effect sprites. It is
 * called with (caster_idx, effect_sheet, destination, pitch, phase), phase
 * being an enum spell_cast_phase value. The three BEGIN phases return the
 * number of frames of their segment. In each frame a BACK phase draws
 * behind the units and a FRONT phase over them; CAST_PHASE_HIT_FRONT
 * returns 1 on a damage frame.
 *
 * Damage. fd2_calc_magic_damage applies the damage to a target; the HP
 * before and after are noted and the old HP is put back (0x2B107-0x2B13A).
 * On the n-th damage frame, n up to hp_drop_steps[spell_id], the HP becomes
 * hp_before - (hp_before - hp_after) * n / steps (signed division, low 16
 * bits stored) and the target's status panel is redrawn into backdrop. The
 * full loss is reached only if the handler returns 1 that many times; with
 * fewer the HP stays at the last intermediate value. A target the
 * calculation returns 0 for keeps its idle animation.
 *
 * Buffers:
 *   bg_image, platform_image  BG.DAT and TAI.DAT resources: for a
 *                             TEAM_ENEMY caster the backdrop of the
 *                             caster's terrain and the platform of the
 *                             targets' terrain, otherwise the reverse;
 *   idle_sheet, cast_sheet    FIGANI.DAT sheets of the caster's form
 *                             (FIGANI_SHEET_ATTACK when the cast sheet is
 *                             empty);
 *   target_sheets             FIGANI.DAT idle sheet of every target;
 *   effect_sheet              FDOTHER.DAT effect sprites of the spell;
 *   backdrop                  SCREEN_SIZE buffer: the status panels, with
 *                             bg_image drawn at row 0x32;
 *   composite                 270 rows of COMPOSITE_AREA_PITCH bytes. The
 *                             segments draw at SPELL_CAST_VIEW_OFFSET, the
 *                             slides of SPELL_DEATH_CURSE in the right half.
 *
 * Sequence:
 *   1. Frees the map sprite cache, the work area and the battle tile sheet,
 *      loads and prepares the buffers above and the SFX bank of the spell,
 *      fades to black.
 *   2. fd2_play_char_intro_slide_in_anim, then
 *      fd2_play_figani_animation_loop with the first target.
 *   3. SPELL_DEATH_CURSE only: the caster slides out in 11 frames, then
 *      500 ms of delay.
 *   4. Opening segment, one BIOS tick per frame like all segments: backdrop,
 *      effect, the last pose of cast_sheet (not for SPELL_DEATH_CURSE), the
 *      first target, effect.
 *   5. Hit segment for every target. A struck target is drawn tinted, the
 *      tint shade counting from 8 down to 2; each damage frame starts a
 *      shake of up to 3 rows and 6 columns that fades over the next frames,
 *      its horizontal direction (-1, 0 or 1) drawn from the RNG. Before the
 *      next target fd2_animate_spell_hit_cinematic changes from one target
 *      to the other and the next target's status panel is drawn.
 *   6. Closing segment with the last target.
 *   7. SPELL_DEATH_CURSE only: the caster slides back in, 8 frames.
 *   8. Three frames with the backdrop and the platform tinted through
 *      weakening tables of the spell's ramp (enum palette_remap_ramp), then
 *      one in their own colours.
 *   9. Stops the sound, frees the buffers, reallocates the work area,
 *      reloads the battle tile sheet and the map sprite cache, waits 8 ticks,
 *      fades to black, clears the screen, composes the battle frame and
 *      fades in.
 *
 * No return value.
 * ---------------------------------------------------------------- */
void fd2_play_spell_cast_sequence(uint32 caster_idx, uint32 spell_id,
                                  uint32 target_count, uint32 target_ids)
{
    uint32 target_sheets[SPELL_CAST_FIGANI_SLOT_COUNT];
    tile_info caster_tile;
    /* The five pointers handed to fd2_load_dat_resource as the previous
     * buffer start at 0 (0x2A6D8-0x2A704). */
    uint32 platform_image = 0;
    uint32 bg_image = 0;
    uint32 cast_sheet = 0;
    uint32 idle_sheet = 0;
    uint32 effect_sheet = 0;
    int32 tint_step = 8;
    /* Displacement of the struck target, indexed by shake_step. */
    const int32 shake_x[4] = { 6, 4, 2, 0 };
    const int32 shake_rows[4] = { -3, -2, -1, 0 };
    int32 shake_step = 3;
    int32 shake_dir = -1;
    uint32 tint_base = SPELL_HIT_TINT_RAMP_EARLY_SPELLS;
    int32 remap_ramp = PALETTE_REMAP_RED_RAMP;
    int32 bg_row_toggle = 0;
    /* Number of damage frames the HP loss is spread over, by spell_id. */
    const uint8 hp_drop_steps[10] = { 7, 8, 6, 13, 6, 6, 5, 5, 16, 20 };
    /* FDOTHER.DAT effect sprite sheet by spell_id, for a caster that is not
     * on TEAM_ENEMY (no entry for SPELL_DEATH_CURSE). */
    const uint8 player_side_sprites[9] = {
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
    /* The same for a TEAM_ENEMY caster. */
    const uint8 enemy_sprites[10] = {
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
    /* FDOTHER.DAT SFX bank by spell_id. */
    const uint8 sfx_banks[10] = {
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
    runtime_char *unit;     /* the caster, then the target of the hit segment */
    runtime_char *caster;
    uint32 backdrop;
    uint32 composite;
    uint32 view_offset;
    uint32 last_cast_pose;
    uint32 remap_table;
    uint32 caster_terrain;
    uint32 target_terrain;
    int frame_total;
    int target;
    /* Loop counter, and also the id of the resource to load next: the
     * original keeps both in one register (EDI, 0x2A86E-0x2A90F,
     * 0x2A9DA-0x2AADC, 0x2B57B-0x2B586). */
    int i;
    uint32 target_idx;
    int hits;
    int steps;
    int32 shake_offset;
    int hp_before;
    int hp_after;
    uint8 missed;

    if ((int)spell_id >= SPELL_SERAPH) {
        fd2_execute_summon_spell_cast(caster_idx, spell_id, target_count,
                                      (int)target_ids);
        return;
    }
    if (spell_id == SPELL_DRAGON_BREAKER || (int)spell_id > SPELL_PARALYZE) {
        fd2_execute_special_attack_skill(caster_idx, spell_id, (int)target_count,
                                         (uint8 *)target_ids);
        return;
    }

    if (spell_id == SPELL_HOLY_BOLT) {
        tint_base = SPELL_HIT_TINT_RAMP_LATER_SPELLS;
        remap_ramp = PALETTE_REMAP_WHITE_RAMP;
    } else if ((int)spell_id > SPELL_SKYFIRE) {
        tint_base = SPELL_HIT_TINT_RAMP_LATER_SPELLS;
        remap_ramp = PALETTE_REMAP_BLUE_RAMP;
    }

    free((void *)data_fd2_map_sprite_cache);
    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;

    for (i = 0; i < (int)SPELL_CAST_FIGANI_SLOT_COUNT; i++) {
        target_sheets[i] = 0;
    }

    /* Backdrop and terrain platform. The caster's terrain is that of its
     * tile, or the chapter's own when the caster flies and the chapter has
     * one. */
    unit = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    fd2_read_tile_attribute_at_pos((uint32)unit->pos_x, (uint32)unit->pos_y,
                                   &caster_tile);
    caster_terrain = data_fd2_chapter_combat_cinematic_default_terrain_table
                         [data_fd2_chapter_current_chapter_id];
    if (fd2_check_char_is_flying(caster_idx) == 0 || caster_terrain == 0) {
        caster_terrain = caster_tile.attr.cinematic_terrain;
    }
    target_terrain = fd2_resolve_terrain_for_aoe_targets((int)target_count,
                                                         (uint8 *)target_ids);
    i = target_terrain;
    if (unit->team == TEAM_ENEMY) {
        i = caster_terrain;
        caster_terrain = target_terrain;
    }
    bg_image = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_bg_dat,
                                     bg_image, i);
    platform_image = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_tai_dat,
                                           platform_image, caster_terrain);

    backdrop = (uint32)malloc(SCREEN_SIZE);
    composite = (uint32)malloc(COMPOSITE_AREA_PITCH * 270);
    memset((void *)backdrop, 0, SCREEN_SIZE);
    fd2_render_mini_char_status_panel_by_team(backdrop, caster_idx);
    fd2_render_mini_char_status_panel_by_team(backdrop, (uint32)((uint8 *)target_ids)[0]);
    fd2_rle_blit_sprite(bg_image, 0, 0x32, backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);

    /* Pose sheets, SFX bank and effect sprites. The form id is read through
     * the array and caster is set after it: written the other way round the
     * compiler uses other registers than 0x2A9B7-0x2A9DF. */
    i = (uint32)data_fd2_battle_runtime_char_array_ptr[caster_idx].form_id * FIGANI_SHEETS_PER_FORM;
    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    idle_sheet = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_figani_dat,
                                       idle_sheet, i);
    cast_sheet = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_figani_dat,
                                       cast_sheet, i + FIGANI_SHEET_CAST);
    data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr = 0;
    data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
        (uint32)sfx_banks[spell_id]);
    /* A form without a cast sheet has an empty resource there. */
    if (*(int16 *)cast_sheet == 0) {
        cast_sheet = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_figani_dat,
                                           cast_sheet, i + FIGANI_SHEET_ATTACK);
    }
    fd2_play_palette_fade_to_black();
    for (i = 0; i < (int)target_count; i++) {
        target_sheets[i] = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat, target_sheets[i],
            (uint32)data_fd2_battle_runtime_char_array_ptr[(uint32)((uint8 *)target_ids)[i]].form_id
                * FIGANI_SHEETS_PER_FORM);
    }
    if (caster->team == TEAM_ENEMY) {
        i = enemy_sprites[spell_id];
    } else {
        i = player_side_sprites[spell_id];
    }
    effect_sheet = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_fdother_dat,
                                         effect_sheet, i);

    fd2_play_char_intro_slide_in_anim(caster_idx, 0, idle_sheet, target_sheets[0],
                                      composite, backdrop, platform_image);
    fd2_play_figani_animation_loop(caster_idx, spell_id, (anim_sheet *)cast_sheet,
                                   (anim_sheet *)target_sheets[0], composite, backdrop,
                                   bg_image, platform_image);

    /* SPELL_DEATH_CURSE: the caster slides out to the left, 10 pixels per
     * frame, and is gone on the last frame. The frames are not timed. */
    if (spell_id == SPELL_DEATH_CURSE) {
        for (i = 0; i <= 10; i++) {
            fd2_blit_rectangle(composite + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            if (i != 10) {
                fd2_blit_indexed_sprite(idle_sheet, 0, composite + SCREEN_WIDTH - i * 10,
                                        COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            }
            fd2_blit_indexed_sprite(target_sheets[0], 0, composite + SCREEN_WIDTH,
                                    COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + SCREEN_WIDTH,
                               COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
        delay(500);
    }

    last_cast_pose = ((anim_sheet *)cast_sheet)->frame_count - 1;

    /* Opening segment. */
    frame_total = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
        caster_idx, effect_sheet, composite, SCREEN_PITCH, CAST_PHASE_OPEN_BEGIN);
    fd2_step_figani_pose_animation((anim_sheet *)target_sheets[0], FIGANI_POSE_ANIM_REWIND,
                                   composite, COMPOSITE_AREA_PITCH);
    /* Kept in a variable like the original, which stores it once and reads it
     * back for every use (0x2AC4A, 0x2AC5E). */
    view_offset = SPELL_CAST_VIEW_OFFSET;
    for (i = 0; i < frame_total; i++) {
        fd2_blit_rectangle(composite + view_offset, COMPOSITE_AREA_PITCH, backdrop,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
            CAST_PHASE_OPEN_BACK);
        if (spell_id != SPELL_DEATH_CURSE) {
            fd2_blit_indexed_sprite(cast_sheet, last_cast_pose, composite + view_offset,
                                    COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_step_figani_pose_animation((anim_sheet *)target_sheets[0],
                                       RLE_PALETTE_OP_PASSTHROUGH,
                                       composite + view_offset, COMPOSITE_AREA_PITCH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
            CAST_PHASE_OPEN_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + view_offset,
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* Hit segment, once per target. */
    for (target = 0; target < (int)target_count; target++) {
        frame_total = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, effect_sheet, composite, SCREEN_PITCH, CAST_PHASE_HIT_BEGIN);
        fd2_step_figani_pose_animation((anim_sheet *)target_sheets[0], FIGANI_POSE_ANIM_REWIND,
                                       composite, COMPOSITE_AREA_PITCH);

        /* Resolve the damage, then put the HP back: it drops during the
         * animation. */
        target_idx = ((uint8 *)target_ids)[target];
        unit = &data_fd2_battle_runtime_char_array_ptr[target_idx];
        hp_before = (int16)unit->hp_current;
        missed = (uint8)(fd2_calc_magic_damage(target_idx, spell_id) == 0);
        hp_after = (int16)unit->hp_current;
        unit->hp_current = (uint16)hp_before;
        hits = 1;

        for (i = 0; i < frame_total; i++) {
            if (spell_id != SPELL_DIVINE_THUNDER && spell_id != SPELL_SKYFIRE &&
                spell_id != SPELL_DEATH_CURSE) {
                fd2_blit_rectangle(composite + view_offset, COMPOSITE_AREA_PITCH, backdrop,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            } else {
                /* The backdrop jumps up one row on every other frame. */
                bg_row_toggle ^= 1;
                fd2_blit_rectangle(composite + view_offset - bg_row_toggle * COMPOSITE_AREA_PITCH,
                                   COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH,
                                   SCREEN_WIDTH, SCREEN_HEIGHT);
            }
            data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
                CAST_PHASE_HIT_BACK);
            if (spell_id != SPELL_DEATH_CURSE) {
                fd2_blit_indexed_sprite(cast_sheet, last_cast_pose, composite + view_offset,
                                        COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            }
            if (missed == 0) {
                shake_offset = shake_x[shake_step] * shake_dir +
                    shake_rows[shake_step] * COMPOSITE_AREA_PITCH;
                fd2_step_figani_pose_animation(
                    (anim_sheet *)target_sheets[target],
                    (uint32)tint_step * 0x100 + tint_base,
                    composite + view_offset + shake_offset,
                    COMPOSITE_AREA_PITCH);
                tint_step--;
                if (tint_step == 1) {
                    tint_step = 8;
                }
                if (shake_step != 3) {
                    shake_step++;
                }
                if (data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                        caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
                        CAST_PHASE_HIT_FRONT) == 1) {
                    steps = hp_drop_steps[spell_id];
                    if (steps >= hits) {
                        unit->hp_current = (uint16)(hp_before -
                            (hp_before - hp_after) * hits / steps);
                        fd2_render_mini_char_status_panel_by_team(backdrop, (uint32)((uint8 *)target_ids)[target]);
                        hits++;
                    }
                    shake_step = 0;
                    shake_dir = 1 - (int)fd2_advance_rng_state() % 3;
                }
            } else {
                fd2_step_figani_pose_animation((anim_sheet *)target_sheets[target],
                                               RLE_PALETTE_OP_PASSTHROUGH,
                                               composite + view_offset, COMPOSITE_AREA_PITCH);
                data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
                    caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
                    CAST_PHASE_HIT_FRONT);
            }
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + view_offset,
                               COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(1);
        }

        if ((int)target_count - 1 != target) {
            fd2_animate_spell_hit_cinematic(caster_idx, effect_sheet, (anim_sheet *)cast_sheet,
                                            (anim_sheet *)target_sheets[target], composite,
                                            backdrop, (anim_sheet *)target_sheets[target + 1],
                                            spell_id);
            fd2_render_mini_char_status_panel_by_team(backdrop, (uint32)((uint8 *)target_ids)[target + 1]);
        }
    }

    /* Closing segment. */
    frame_total = data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
        caster_idx, effect_sheet, composite, SCREEN_PITCH, CAST_PHASE_CLOSE_BEGIN);
    for (i = 0; i < frame_total; i++) {
        fd2_blit_rectangle(composite + view_offset, COMPOSITE_AREA_PITCH, backdrop,
                           SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
            CAST_PHASE_CLOSE_BACK);
        if (spell_id != SPELL_DEATH_CURSE) {
            fd2_blit_indexed_sprite(cast_sheet, last_cast_pose, composite + view_offset,
                                    COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_step_figani_pose_animation((anim_sheet *)target_sheets[target_count - 1],
                                       RLE_PALETTE_OP_PASSTHROUGH,
                                       composite + view_offset, COMPOSITE_AREA_PITCH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, effect_sheet, composite + view_offset, COMPOSITE_AREA_PITCH,
            CAST_PHASE_CLOSE_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + view_offset,
                           COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* SPELL_DEATH_CURSE: the caster slides back in, again without timing. */
    if (spell_id == SPELL_DEATH_CURSE) {
        for (i = 7; i >= 0; i--) {
            fd2_blit_rectangle(composite + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop,
                               SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_blit_indexed_sprite(idle_sheet, 0, composite + SCREEN_WIDTH - i * 10,
                                    COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_indexed_sprite(target_sheets[0], 0, composite + SCREEN_WIDTH,
                                    COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + SCREEN_WIDTH,
                               COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
    }

    /* The backdrop and the platform return from the tint of the spell in
     * three weakening steps, then to their own colours. composite is used as
     * a SCREEN_PITCH-wide buffer from here on; what is drawn into backdrop
     * shows on the next frame. */
    for (i = 1; i < 4; i++) {
        fd2_blit_rectangle(composite, SCREEN_PITCH, backdrop, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        remap_table = *(uint32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + (remap_ramp + i) * 4)
                      + data_fd2_graphics_palette_remap_tables_base;
        fd2_rle_blit_with_palette_remap((uint16 *)bg_image, 0, 0x32, (int32)backdrop,
                                        SCREEN_PITCH, (int32)remap_table);
        fd2_rle_blit_with_palette_remap((uint16 *)platform_image, 0xA4, 0x9D, (int32)backdrop,
                                        SCREEN_PITCH, (int32)remap_table);
        fd2_blit_indexed_sprite(cast_sheet, 0, composite, SCREEN_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
        fd2_step_figani_pose_animation((anim_sheet *)target_sheets[target_count - 1],
                                       RLE_PALETTE_OP_PASSTHROUGH, composite, SCREEN_PITCH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }
    fd2_blit_rectangle(composite, SCREEN_PITCH, backdrop, SCREEN_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_rle_blit_sprite(bg_image, 0, 0x32, backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_rle_blit_sprite(platform_image, 0xA4, 0x9D, backdrop, SCREEN_PITCH,
                        RLE_PALETTE_OP_PASSTHROUGH);
    fd2_blit_indexed_sprite(cast_sheet, 0, composite, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    fd2_step_figani_pose_animation((anim_sheet *)target_sheets[target_count - 1],
                                   RLE_PALETTE_OP_PASSTHROUGH, composite, SCREEN_PITCH);
    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite, SCREEN_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);

    /* Free everything and return to the battle map. */
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, SFX_STOP, 1);
    free(data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr);
    free((void *)effect_sheet);
    for (i = 0; i < (int)target_count; i++) {
        free((void *)target_sheets[i]);
    }
    free((void *)backdrop);
    free((void *)composite);
    free((void *)idle_sheet);
    free((void *)cast_sheet);
    free((void *)bg_image);
    free((void *)platform_image);

    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    i = (uint32)data_fd2_chapter_battle_setup_ptr->tile_set_id;
    i *= 2;
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr, i);
    fd2_restore_map_sprite_cache_from_tmp();
    fd2_wait_n_bios_ticks(8);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
}

/* --------------------------------------------------------------------------
 * Module data
 * ------------------------------------------------------------------------ */

/* data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr @ 0x5411F
 *
 * SFX bank (FDOTHER.DAT entry, heap) of the spell being cast.
 * fd2_play_spell_cast_sequence loads the bank of spells 0x00-0x09 (0x2AA40),
 * fd2_execute_summon_spell_cast the one of the summons 0x20-0x23 (0x28156). Both free it
 * at the end without clearing the pointer.
 * Sample 0 is the sound of the cast itself (0x2B7CB); the animation handlers of the
 * spells and fd2_execute_summon_spell_cast play the others. */
uint8 *data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr;

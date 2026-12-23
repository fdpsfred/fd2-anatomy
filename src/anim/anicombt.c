/*
 * anicombt.c — battle combat-hit / spell-effect overlay animations.
 *
 * Visual feedback played when an attack lands, a spell resolves, or a
 * status effect is inflicted/cured. These routines snapshot the battle
 * back-buffer, draw an overlay, then flicker between the snapshot and the
 * modified frame before restoring the snapshot.
 */

#include "fd2.h"
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

/* ----------------------------------------------------------------
 * fd2_animate_status_effect_overlay_flicker @ 0x1C2DA (11 callers)
 *
 * Flicker the targets of a spell or item effect in one solid colour.
 * caster_idx is not read. spell_id takes enum spell_id values.
 * target_idx_array holds target_count bytes, each an index into the
 * battle character array; target_count <= 0 draws nothing.
 *
 * Plays sample 1 of the status effect sound bank once and saves the
 * whole work area into a malloc'ed snapshot (the result is not checked).
 * Every target whose tile is in the battle view, in the column left or
 * right of it, in the row above it or in the two rows below it, gets its
 * battle sprite (facing 0, the current animation phase, phase 3 holding
 * frame 2) drawn as a solid silhouette into the work area, six pixel rows
 * above its tile. The view is then copied to the screen ten times,
 * alternating snapshot and work area with a one-tick wait after each,
 * and the snapshot is copied once more and freed. The screen ends without
 * the silhouettes, but they stay in the work area.
 *
 * The silhouette colour is always 0xC8: fd2_tile_blit_24x24_solid_color
 * fills with the low byte of its pitch argument WORK_AREA_PITCH (0x1C8).
 * color_template holds one byte per spell id; the byte picked by spell_id
 * is passed as its fourth argument, which it never reads, so the table
 * has no effect on the screen. The values look like palette indices
 * (0xC0 for most spells; 0x92, 0x48, 0xD8 for spells 0x11-0x13, 0x23
 * for spell 0x16), but nothing in the program uses them as such.
 * ---------------------------------------------------------------- */
void fd2_animate_status_effect_overlay_flicker(uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
                                               uint32 target_count,
                                               uint32 target_idx_array)
{
    uint8 *snapshot;
    runtime_char *target;
    int i;
    uint32 tile_x;
    uint32 tile_y;
    uint32 frame;
    uint32 sprite_src;
    uint32 dst_addr;
    /* The original copies the initial value from the data object (0x51F15,
     * 30 bytes) into the frame (0x1C2EF-0x1C2FD). */
    uint8 color_template[30] = {
        0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0,
        0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0x92, 0x48, 0xD8,
        0xC0, 0xC0, 0x23, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0, 0xC0
    };

    (void)caster_idx;

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 1, 1);

    snapshot = (uint8 *)malloc(WORK_AREA_SIZE);
    memmove(snapshot, (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);

    for (i = 0; i < (int)target_count; i++) {
        target = (runtime_char *)((uint32)data_fd2_battle_runtime_char_array_ptr +
                                  ((uint8 *)target_idx_array)[i] * RUNTIME_CHAR_SIZE);
        tile_x = target->pos_x;
        tile_y = target->pos_y;
        /* The sprite slot is read before the view check and turned into
         * the frame index in place, as in the original (0x1C38B, 0x1C409). */
        frame = target->sprite_slot;

        if (((int)tile_x < (int)(data_fd2_battle_view_window_origin_x - 1)) ||
            ((int)tile_x > (int)(data_fd2_battle_view_window_origin_x +
                                 data_fd2_battle_view_window_width_tiles)) ||
            ((int)tile_y < (int)(data_fd2_battle_view_window_origin_y - 1)) ||
            ((int)tile_y > (int)(data_fd2_battle_view_window_origin_y +
                                 data_fd2_battle_view_window_height_tiles + 1))) {
            continue;
        }

        /* Six pixel rows above the target's tile in the view. Pointer
         * arithmetic with the column part added first, as in the original
         * (0x1C3C2-0x1C403): it keeps the partial sum in the frame
         * (0x1C3DB) and the snapshot out of a register (0x1C31E). */
        dst_addr = (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
                            (tile_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE +
                            (tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) -
                            6 * WORK_AREA_PITCH);

        /* 12 offset table entries per sprite: 4 facings of
         * CHAR_SPRITE_FRAMES_PER_FACING frames; facing 0 is used. */
        frame *= 0xc;
        if (data_fd2_graphics_chapter_ambient_palette_anim_idx == CHAR_SPRITE_FRAMES_PER_FACING) {
            frame += 2;
        } else {
            frame += data_fd2_graphics_chapter_ambient_palette_anim_idx;
        }

        /* Written as a byte offset from the cache so the base is loaded
         * once (0x1C342-0x1C348). */
        sprite_src = (uint32)data_fd2_portrait_sprite_cache +
                     *(int32 *)((uint8 *)data_fd2_portrait_sprite_cache + frame * 4);

        fd2_tile_blit_24x24_solid_color(sprite_src, dst_addr, WORK_AREA_PITCH,
                                        color_template[spell_id]);
    }

    for (i = 0; i < 5; i++) {
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)snapshot + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)snapshot + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    free(snapshot);
}

/* ----------------------------------------------------------------
 * fd2_animate_spell_impact_per_target @ 0x1C4CC
 *
 * Play the impact animation of a spell on every target at once.
 * caster_idx is not read. target_idx_array holds target_count bytes,
 * each an index into the battle character array.
 *
 * The battle frame is composed and the work area saved; running out of
 * memory for the copy ends the program. Each of frame_count[spell_id]
 * frames restores the work area, draws sprite first_sprite[spell_id] +
 * frame of the effect sheet (data_fd2_resource_portrait_sheet_ptr) on
 * every target in or one tile outside the battle view, six rows above
 * the target's tile, copies the view to the screen and waits one BIOS
 * tick. Frame 0 plays sample frame0_sfx[spell_id] of the status effect
 * sound bank when it is not 0; six spells play a sample on later
 * frames as well. The saved copy is freed and the battle frame
 * composed again at the end.
 * ---------------------------------------------------------------- */
void fd2_animate_spell_impact_per_target(uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
                                         uint32 target_count,
                                         uint32 target_idx_array)
{
    /* Per spell id. The original copies each table from the data object
     * into the frame: 0x51F33 (0x1C4E4-0x1C4F4), 0x51F54 (0x1C4F5-0x1C503)
     * and 0x51F75 (0x1C504-0x1C514). */
    uint8 first_sprite[33] = {
        0x31, 0x31, 0x31, 0x31, 0x40, 0x40, 0x40, 0x40, 0x4C, 0x57, 0x31,
        0x31, 0x31, 0x39, 0x39, 0x39, 0x39, 0xB7, 0x7E, 0x93, 0xCC, 0xD9,
        0xAA, 0x31, 0x31, 0xBF, 0x8A, 0x9E, 0x31, 0x31, 0x00, 0x00, 0x40
    };
    uint8 frame_count[33] = {
        8, 8, 8, 8, 10, 10, 10, 10, 11, 27, 8, 8, 8, 7, 7, 7, 7, 8, 12, 11, 13,
        13, 13, 8, 8, 13, 9, 12, 8, 8, 0, 0, 10
    };
    uint8 frame0_sfx[33] = {
        6, 6, 6, 6, 9, 9, 9, 9, 10, 14, 0, 0, 0, 12, 12, 12, 12, 6, 7, 8, 4, 4,
        3, 0, 0, 5, 3, 2, 0, 0, 0, 0, 9
    };
    uint8 *saved;
    uint32 sprite;
    int frame;
    int i;
    runtime_char *target;
    int x;
    int y;
    uint32 dst;

    fd2_composite_battle_frame(0);

    saved = (uint8 *)malloc(WORK_AREA_SIZE);
    if (saved == 0) {
        printf("Out of memory at Get_EasyMagic \n");
        exit(1);
    }
    memmove(saved, (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);

    for (frame = 0; frame < frame_count[spell_id]; frame++) {
        /* The sheet pointer is the right operand of the sum (0x1C67B-0x1C68C). */
        sprite = *(int32 *)(data_fd2_resource_portrait_sheet_ptr + sizeof(tile_sheet_header)
                            + (first_sprite[spell_id] + frame) * 4)
                 + data_fd2_resource_portrait_sheet_ptr;
        memmove((void *)data_fd2_graphics_work_area_ptr, saved, WORK_AREA_SIZE);

        for (i = 0; i < (int)target_count; i++) {
            x = ((uint8 *)target_idx_array)[i];
            target = &data_fd2_battle_runtime_char_array_ptr[x];
            x = target->pos_x;
            y = target->pos_y;
            if (x < (int)(data_fd2_battle_view_window_origin_x - 1))
                continue;
            if (x > (int)(data_fd2_battle_view_window_origin_x + data_fd2_battle_view_window_width_tiles))
                continue;
            if (y < (int)(data_fd2_battle_view_window_origin_y - 1))
                continue;
            if (y > (int)(data_fd2_battle_view_window_origin_y + data_fd2_battle_view_window_height_tiles + 1))
                continue;
            dst = (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET)
                  + (x - data_fd2_battle_view_window_origin_x) * TILE_SIZE;
            fd2_blit_sprite_with_decoded_pixels(
                (y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) + dst
                    - 6 * WORK_AREA_PITCH,
                sprite, WORK_AREA_PITCH);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);

        if (frame == 0 && frame0_sfx[spell_id]) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr,
                                     frame0_sfx[spell_id], 1);
        } else if (spell_id == SPELL_SILENCE && frame == 7) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 3, 1);
        } else if (spell_id == SPELL_REACTIVATE) {
            if (frame == 3 || frame == 6)
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 5, 1);
        } else if (spell_id == SPELL_MAGIC_ARMOR && frame == 4) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 7, 1);
        } else if (spell_id == SPELL_HASTE) {
            if (frame == 3 || frame == 6)
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 8, 1);
        } else if (spell_id == SPELL_HOLY_BOLT) {
            if (frame == 3 || frame == 6)
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 10, 1);
        } else if (spell_id == SPELL_DEATH_CURSE) {
            if (frame == 0xF || frame == 0x13)
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_status_effect_sfx_handle_ptr, 0xF, 1);
        }

        fd2_wait_n_bios_ticks(1);
    }

    free(saved);
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_animate_spell_full_screen_flash @ 0x1CAC7 (2 callers)
 *
 * Flash animation of the spell targets over the whole battle view. Both
 * callers (fd2_apply_attack_spell_damage and
 * fd2_execute_offensive_full_screen_flash_spell) play it right after
 * fd2_animate_spell_impact_per_target and before the damage is applied.
 *
 * Two images of the battle view are composited first: the tile map and
 * every char in the view, with each listed target drawn as spell-effect
 * sprite PORTRAIT_SHEET_SPELL_FLASH_A in the first image and
 * PORTRAIT_SHEET_SPELL_FLASH_B in the second. The first image goes into
 * the render work area, the second into a work-area-sized buffer taken
 * from malloc. The two are then copied to the battle view on the VGA
 * screen in turn, 4 rounds of A then B, each shown for 90 ms. Finally
 * the battle frame is composited and shown again (which also replaces
 * image A in the work area) and the second buffer is freed.
 *
 * Parameters (__cdecl, 4 stack args; the body never reads the first two,
 * the callers still push them):
 *   caster_idx         runtime_char index of the caster; not read
 *   spell_id           spell id; not read (both images are fixed)
 *   target_count       number of entries in target_idx_array
 *   target_idx_array   address of the target list, one runtime_char
 *                      index per byte
 *
 * No return value. The original ends with PUSH ESI, CALL free and a JMP
 * to the epilogue it shares with fd2_collect_unmarked_tile_positions
 * (0x14B72), whose ADD ESP,4 drops free's argument; here it is a plain
 * free() at the end of the function.
 * ---------------------------------------------------------------- */
void fd2_animate_spell_full_screen_flash(uint32 caster_idx, uint32 spell_id,
                                         uint32 target_count,
                                         uint32 target_idx_array)
{
    uint8 *image_b;
    int cycle;

    (void)caster_idx;
    (void)spell_id;

    /* Image A into the render work area. */
    fd2_composite_chars_with_spell_effect_overlay(
        (uint32)data_fd2_graphics_work_area_ptr, target_count,
        target_idx_array, PORTRAIT_SHEET_SPELL_FLASH_A);

    /* Image B into a second buffer with the same layout. */
    image_b = (uint8 *)malloc(WORK_AREA_SIZE);
    fd2_composite_chars_with_spell_effect_overlay(
        (uint32)image_b, target_count, target_idx_array,
        PORTRAIT_SHEET_SPELL_FLASH_B);

    /* 4 rounds: show A for 90 ms, then B for 90 ms. */
    for (cycle = 0; cycle < 4; cycle++) {
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(90);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)image_b + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(90);
    }

    /* Redraw the battle view (palette cycle advanced) over image A. */
    fd2_composite_battle_frame(0);
    free(image_b);
}

/* ----------------------------------------------------------------
 * fd2_animate_spell_overlay_blink @ 0x1CD17 (3 callers)
 *
 * Blink the targets of a damage spell in the colours of the spell.
 * caster_idx is not read. spell_id takes enum spell_id values.
 * target_idx_array holds target_count bytes, each an index into the
 * battle character array; target_count <= 0 draws no target.
 *
 * Saves the whole work area into a malloc'ed snapshot (the result is not
 * checked) and shows ten frames. Each frame restores the work area, draws
 * the battle sprite (facing 0, the current animation phase, phase 3
 * holding frame 2) of every target whose tile is in the battle view, in
 * the column left or right of it, in the row above it or in the two rows
 * below it, six pixel rows above its tile, copies the view to the screen
 * and waits one BIOS tick. At the end the snapshot is copied to the
 * screen and freed; the work area keeps the sprites of the last frame.
 *
 * The sprites are recoloured into a ramp of TINT_RAMP_COLOR_COUNT palette
 * colours that starts at color_base[spell_id]. The rotation of the ramp
 * is 7 - (frame % 8): 7, 6, 5, 4, 3, 2, 1, 0, 7, 6 over the ten frames.
 *
 * color_base covers spell ids 0x00..0x1D only; spell_id is not checked.
 * ---------------------------------------------------------------- */
void fd2_animate_spell_overlay_blink(uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
                                     uint32 target_count,
                                     uint32 target_idx_array)
{
    uint8 *snapshot;
    runtime_char *target;
    int frame;
    int i;
    uint32 tile_x;
    uint32 tile_y;
    uint32 sprite;
    uint8 *cache;
    uint8 *dst;
    uint32 dst_addr;
    /* First palette index of the ramp, per spell id. The original copies
     * the initial value from the data object (0x52006, 30 bytes) into the
     * frame (0x1CD2C-0x1CD3A). */
    uint8 color_base[SPELL_OVERLAY_BLINK_SPELL_COUNT] = {
        0x20, 0x20, 0x20, 0x20, 0x08, 0x08, 0x08, 0x08, 0xC8, 0x08,
        0x08, 0x08, 0x08, 0x08, 0x10, 0x10, 0x10, 0x10, 0x08, 0x08,
        0x10, 0x10, 0x10, 0x08, 0x08, 0x10, 0x10, 0x10, 0x08, 0x08
    };

    (void)caster_idx;

    snapshot = (uint8 *)malloc(WORK_AREA_SIZE);
    memmove(snapshot, (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);

    for (frame = 0; frame < 10; frame++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, snapshot, WORK_AREA_SIZE);

        for (i = 0; i < (int)target_count; i++) {
            target = &data_fd2_battle_runtime_char_array_ptr[((uint8 *)target_idx_array)[i]];
            tile_x = target->pos_x;
            tile_y = target->pos_y;
            /* The sprite slot is read before the view check and turned into
             * the offset table index in place, as in the original
             * (0x1CE2D, 0x1CEA1). */
            sprite = target->sprite_slot;

            if (((int)tile_x < (int)(data_fd2_battle_view_window_origin_x - 1)) ||
                ((int)tile_x > (int)(data_fd2_battle_view_window_origin_x +
                                     data_fd2_battle_view_window_width_tiles)) ||
                ((int)tile_y < (int)(data_fd2_battle_view_window_origin_y - 1)) ||
                ((int)tile_y > (int)(data_fd2_battle_view_window_origin_y +
                                     data_fd2_battle_view_window_height_tiles + 1))) {
                continue;
            }

            /* Six pixel rows above the target's tile in the view. The column
             * part is a statement of its own, as in the original: the sum
             * is built up in one register (0x1CE64-0x1CE9D). */
            dst = data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
                  (tile_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE;
            dst = dst + (tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) -
                  6 * WORK_AREA_PITCH;
            dst_addr = (uint32)dst;

            /* FACING_COUNT facings of CHAR_SPRITE_FRAMES_PER_FACING frames
             * per sprite; facing 0 is used. */
            sprite *= FACING_COUNT * CHAR_SPRITE_FRAMES_PER_FACING;
            if (data_fd2_graphics_chapter_ambient_palette_anim_idx == CHAR_SPRITE_FRAMES_PER_FACING) {
                sprite += 2;
            } else {
                sprite += data_fd2_graphics_chapter_ambient_palette_anim_idx;
            }

            /* The sprite's address replaces the index in the same variable;
             * the cache pointer is loaded once (0x1CDC8-0x1CDD1). */
            cache = data_fd2_portrait_sprite_cache;
            sprite = *(int32 *)(cache + sprite * 4) + (uint32)cache;

            fd2_tile_blit_24x24_with_tint_offset(sprite, dst_addr, WORK_AREA_PITCH,
                                                 color_base[spell_id],
                                                 (TINT_RAMP_COLOR_COUNT - 1) - frame % TINT_RAMP_COLOR_COUNT);
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)snapshot + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    free(snapshot);
}

/* ----------------------------------------------------------------
 * fd2_play_death_animation_and_mark_dead @ 0x1DB65 (8 callers)
 *
 * Scan all party slots for dying chars (hp_current == 0, flags bit0 not yet
 * set), play their death flicker + decay animation, then mark them
 * permanently dead.
 *
 * No parameters (__cdecl, void); the 0xA8 pushed before the stack-check is
 * this routine's own frame size.
 *
 * Phase 1 — collect on-screen dying chars:
 *   For each char 0..party_member_count-1: if flags bit0 == 0 AND
 *   hp_current == 0 AND (pos_x, pos_y) inside the battle view window, cache
 *   its screen-pixel pointer into the stack array dying_screen_pos[]. The
 *   per-char pointer is
 *     lgs + ((pos_y-1)-origin_y)*0x2AC0 + ((pos_x-1)-origin_x)*0x18 + 0x75D8
 *   (note the -1 on both axes, unlike the per-spell overlays).
 *
 *   If nothing was collected: set flags |= 1 on every hp_current==0 char and
 *   return (silent off-screen death, no animation).
 *
 * Phase 2 — flicker animation (13 frames):
 *   Per frame f in 0..12: composite the battle tile map into ws+0x8088, paint
 *   every non-dead char (an hp_current==0 char gets facing = f % FACING_COUNT
 *   first, so it turns one direction per frame), put the terrain that covers
 *   the characters back in front of them (fd2_redraw_terrain_tiles_under_chars),
 *   flush to the mode13h primary, wait one BIOS tick. After the loop: set
 *   flags |= 1 on every hp_current==0 char (PERMANENTLY DEAD).
 *
 * Phase 3 — decay/explosion (12 frames split 0..5 + 6..11):
 *   malloc a 0x25680 scratch buffer, composite a clean tile map into it, then
 *   composite_all_chars_overlay against it as the working buffer (swapping the
 *   global back-buffer pointer and restoring it). Fire the death SFX. Frames
 *   0..5 blit the per-frame death sprite (sheet[6 + (f+0x44)*4]) at each cached
 *   screen pos with no per-frame restore; frames 6..11 first memmove the clean
 *   scratch back into the live buffer so only the death sprite remains, then
 *   blit. free(scratch); fd2_composite_battle_frame(0) for the final cleanup.
 * ---------------------------------------------------------------- */
void fd2_play_death_animation_and_mark_dead(void)
{
    void *scratch_buf;
    void *saved_lgs;
    runtime_char *rt_char;
    int char_iter;
    int frame_iter;
    int tgt_iter;
    uint32 n_dying;
    uint32 frame_sprite_addr;
    uint32 pos_x;
    uint32 pos_y;
    uint32 dying_screen_pos[30];

    /* Phase 1 — collect on-screen dying chars */
    n_dying = 0;
    for (char_iter = 0; char_iter < (int)data_fd2_battle_runtime_char_count;
         char_iter++) {
        rt_char = &data_fd2_battle_runtime_char_array_ptr[char_iter];
        pos_x = rt_char->pos_x;
        pos_y = rt_char->pos_y;

        if (((rt_char->flags & CHARFLAG_DEAD) == 0) && (rt_char->hp_current == 0) &&
            ((int)(data_fd2_battle_view_window_origin_x - 1) <= (int)pos_x) &&
            ((int)pos_x <= (int)(data_fd2_battle_view_window_origin_x +
                                 data_fd2_battle_view_window_width_tiles)) &&
            ((int)(data_fd2_battle_view_window_origin_y - 1) <= (int)pos_y) &&
            ((int)pos_y <= (int)(data_fd2_battle_view_window_origin_y +
                                 data_fd2_battle_view_window_height_tiles + 1))) {
            dying_screen_pos[n_dying] =
                (uint32)data_fd2_graphics_work_area_ptr +
                ((pos_y - 1) - data_fd2_battle_view_window_origin_y) * 0x2ac0 +
                ((pos_x - 1) - data_fd2_battle_view_window_origin_x) * TILE_SIZE +
                (WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH);
            n_dying++;
        }
    }

    if (n_dying == 0) {
        /* silent off-screen death: permanently mark every dying char */
        for (char_iter = 0; char_iter < (int)data_fd2_battle_runtime_char_count;
             char_iter++) {
            if (data_fd2_battle_runtime_char_array_ptr[char_iter].hp_current == 0) {
                data_fd2_battle_runtime_char_array_ptr[char_iter].flags = CHARFLAG_DEAD;
            }
        }
        return;
    }

    /* Phase 2 — 13-frame flicker */
    for (frame_iter = 0; frame_iter < 0xd; frame_iter++) {
        fd2_composite_battle_tile_map(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
            data_fd2_battle_view_window_origin_x,
            data_fd2_battle_view_window_origin_y);

        for (char_iter = 0; char_iter < (int)data_fd2_battle_runtime_char_count;
             char_iter++) {
            if ((data_fd2_battle_runtime_char_array_ptr[char_iter].flags & CHARFLAG_DEAD) == 0) {
                if (data_fd2_battle_runtime_char_array_ptr[char_iter].hp_current == 0) {
                    data_fd2_battle_runtime_char_array_ptr[char_iter].facing =
                        (uint8)(frame_iter % (int)FACING_COUNT);
                }
                fd2_paint_char_sprite_at_world_pos((uint32)char_iter);
            }
        }

        fd2_redraw_terrain_tiles_under_chars();
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* permanently mark every dying char dead after the flicker */
    for (char_iter = 0; char_iter < (int)data_fd2_battle_runtime_char_count;
         char_iter++) {
        if (data_fd2_battle_runtime_char_array_ptr[char_iter].hp_current == 0) {
            data_fd2_battle_runtime_char_array_ptr[char_iter].flags = CHARFLAG_DEAD;
        }
    }

    /* Phase 3 — decay/explosion. Build a clean scratch composite, overlay all
     * chars onto it (via a temporary back-buffer swap), then strobe the death
     * sprite over the cached positions. */
    scratch_buf = malloc(WORK_AREA_SIZE);
    fd2_composite_battle_tile_map(
        (uint32)scratch_buf + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);
    saved_lgs = (void *)data_fd2_graphics_work_area_ptr;
    data_fd2_graphics_work_area_ptr = (uint8 *)scratch_buf;
    fd2_composite_all_chars_overlay();
    data_fd2_graphics_work_area_ptr = (uint8 *)saved_lgs;

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_DEATH, 1);

    /* frames 0..5: no per-frame restore */
    for (frame_iter = 0; frame_iter < 6; frame_iter++) {
        for (tgt_iter = 0; tgt_iter < (int)n_dying; tgt_iter++) {
            frame_sprite_addr =
                data_fd2_ui_anim_sprite_sheet_ptr +
                *(int *)(data_fd2_ui_anim_sprite_sheet_ptr +
                         (frame_iter + UI_SPRITE_DEATH_ANIM_FIRST) * 4 + 6);
            fd2_blit_sprite_with_decoded_pixels(dying_screen_pos[tgt_iter],
                                                frame_sprite_addr, WORK_AREA_PITCH);
        }
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* frames 6..11: restore the clean scratch each frame, then blit */
    for (frame_iter = 6; frame_iter < 0xc; frame_iter++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, scratch_buf, WORK_AREA_SIZE);
        for (tgt_iter = 0; tgt_iter < (int)n_dying; tgt_iter++) {
            fd2_blit_sprite_with_decoded_pixels(
                dying_screen_pos[tgt_iter],
                data_fd2_ui_anim_sprite_sheet_ptr +
                    *(int *)(data_fd2_ui_anim_sprite_sheet_ptr +
                             (frame_iter + UI_SPRITE_DEATH_ANIM_FIRST) * 4 + 6),
                WORK_AREA_PITCH);
        }
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    free(scratch_buf);
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_animate_spell_projectile_paths @ 0x1DF58
 *
 * Play the queued floating sprites: the damage digits and marks that
 * fd2_show_damage_number and fd2_show_miss_indicator queued, each
 * hopping once in the tile of its target. Does nothing when the queue
 * (data_fd2_battle_spell_aoe_count_and_fx_queue_idx entries) is empty.
 *
 * The work area is saved once. Each of the 22 frames restores it,
 * draws every queued sprite whose id is not 0 and copies the battle
 * view to the screen, then waits 2 ms. Entry i is sprite
 * data_fd2_battle_floating_damage_sprite_id_queue[i] of the UI sheet,
 * drawn in the tile of battle character
 * data_fd2_battle_floating_damage_target_char_idx_queue[i], x offset
 * data_fd2_battle_floating_damage_x_offset_queue[i] pixels in and
 * hop_rows[i % 4 + frame] - 3 rows down, so the entries start their
 * hop one frame apart in groups of four. After the last frame the saved
 * copy is freed, not restored, and the picture is held 500 ms.
 * ---------------------------------------------------------------- */
void fd2_animate_spell_projectile_paths(void)
{
    /* Row offset + 3 per frame: from the resting row (0xF) the sprite
     * jumps to the top (0), falls back and bounces once, up to 8. The
     * original copies these 25 bytes from 0x5202C into the frame
     * (0x1DF69-0x1DF77). */
    uint8 hop_rows[25] = {
        0x0F, 0x0F, 0x0F, 0x0F, 0x07, 0x03, 0x01, 0x00,
        0x00, 0x01, 0x03, 0x07, 0x0F, 0x0F, 0x0B, 0x09,
        0x08, 0x08, 0x09, 0x0B, 0x0F, 0x0F, 0x0F, 0x0F,
        0x0F
    };
    void *saved;
    int frame;
    int i;
    int sprite_id;
    uint32 sprite;
    runtime_char *target;
    uint32 x;
    uint32 y;

    if (data_fd2_battle_spell_aoe_count_and_fx_queue_idx == 0)
        return;

    saved = malloc(WORK_AREA_SIZE);
    memmove(saved, (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);

    for (frame = 0; frame < 22; frame++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, saved, WORK_AREA_SIZE);
        for (i = 0; i < (int)data_fd2_battle_spell_aoe_count_and_fx_queue_idx; i++) {
            sprite_id = data_fd2_battle_floating_damage_sprite_id_queue[i];
            if (sprite_id == 0)
                continue;
            x = data_fd2_battle_floating_damage_target_char_idx_queue[i];
            target = &data_fd2_battle_runtime_char_array_ptr[x];
            x = target->pos_x;
            y = target->pos_y;
            sprite = *(int32 *)(data_fd2_ui_anim_sprite_sheet_ptr + sizeof(tile_sheet_header) + sprite_id * 4)
                     + data_fd2_ui_anim_sprite_sheet_ptr;
            x = (x - data_fd2_battle_view_window_origin_x) * TILE_SIZE
                + (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET);
            x += data_fd2_battle_floating_damage_x_offset_queue[i];
            x += (y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH);
            fd2_blit_sprite_with_decoded_pixels((hop_rows[i % 4 + frame] - 3) * WORK_AREA_PITCH + x,
                                                sprite, WORK_AREA_PITCH);
        }
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(2);
    }

    free(saved);
    delay(500);
}

/* ----------------------------------------------------------------
 * fd2_show_damage_number @ 0x1E0DB
 *
 * Queue a number to float over a battle character: the damage dealt, the
 * HP restored or the amount of a stat bonus. The number takes four
 * entries of the floating sprite queue, one per slot from left to right,
 * and is right-aligned in them: a slot the number has no digit for holds
 * FLOATING_DAMAGE_SPRITE_NONE. fd2_animate_spell_projectile_paths plays
 * the queue.
 *
 *   amount             the number, printed with "%d"
 *   digit_zero_sprite  UI sheet sprite of the digit 0 in the colour to
 *                      use, UI_SPRITE_FLOAT_DIGITS_WHITE or
 *                      UI_SPRITE_FLOAT_DIGITS_GREEN; the sprites of 1-9
 *                      follow it. Only the low byte is used.
 *   target_idx         index of the battle character in
 *                      data_fd2_battle_runtime_char_array_ptr
 *
 * Nothing is queued when the character is outside the view window. The
 * test is not the same in the two directions: x must be from origin_x to
 * origin_x + width - 1, y from origin_y - 1 to origin_y + height.
 *
 * Slot i gets x offset i * FLOATING_DAMAGE_SPRITE_STEP_X + 2 and the
 * low byte of target_idx. It shows a digit when the printed number is
 * longer than 3 - i characters, and the digits are taken from the string
 * in order, so a number of more than four characters shows its first
 * four and a negative one would start with the sprite 3 below the digit
 * 0. The queue length
 * data_fd2_battle_spell_aoe_count_and_fx_queue_idx then grows by
 * FLOATING_DAMAGE_SPRITES_PER_ENTRY; it is not checked against
 * FLOATING_DAMAGE_QUEUE_CAPACITY.
 *
 * The number is printed into digits and measured again for every slot.
 * The frame holds 8 bytes for digits (5 rounded up to 4-byte alignment),
 * so a number of more than 7 characters would write past it.
 * ---------------------------------------------------------------- */
void fd2_show_damage_number(uint32 amount, uint32 digit_zero_sprite, uint32 target_idx)
{
    /* The original copies this initial value from 0x52045 into the frame
     * (0x1E0F0-0x1E0F8); sprintf overwrites it before any byte is read. */
    char digits[5] = "    ";
    uint32 slots_after = 3;     /* slots to the right of the current one */
    uint32 next_digit = 0;
    runtime_char *target;
    int target_x;
    int target_y;
    int slot;
    uint32 len;

    target = &data_fd2_battle_runtime_char_array_ptr[target_idx];
    target_x = target->pos_x;
    target_y = target->pos_y;

    if (target_x <= (int)data_fd2_battle_view_window_origin_x - 1 ||
        target_x >= (int)(data_fd2_battle_view_window_origin_x +
                          data_fd2_battle_view_window_width_tiles) ||
        target_y < (int)data_fd2_battle_view_window_origin_y - 1 ||
        target_y > (int)(data_fd2_battle_view_window_origin_y +
                         data_fd2_battle_view_window_height_tiles))
        return;

    for (slot = 0; slot < (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY; slot++) {
        sprintf(digits, "%d", amount);

        data_fd2_battle_floating_damage_x_offset_queue
            [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                (uint8)(slot * FLOATING_DAMAGE_SPRITE_STEP_X + 2);
        data_fd2_battle_floating_damage_target_char_idx_queue
            [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] = (uint8)target_idx;

        len = strlen(digits);
        /* Unsigned, with the length on the left (0x1E1B9 CMP EDX,EDI / JBE). */
        if (len > slots_after) {
            data_fd2_battle_floating_damage_sprite_id_queue
                [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                    (uint8)(digit_zero_sprite + digits[next_digit] - '0');
            next_digit++;
        } else {
            data_fd2_battle_floating_damage_sprite_id_queue
                [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                    FLOATING_DAMAGE_SPRITE_NONE;
        }
        slots_after--;
    }

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx += FLOATING_DAMAGE_SPRITES_PER_ENTRY;
}

/* ----------------------------------------------------------------
 * fd2_show_miss_indicator @ 0x1E1DC (13 callers)
 *
 * Queue the floating "MISS" mark over one unit. The spell and item effect
 * functions call it for a target the effect failed on; the mark is drawn
 * later by fd2_animate_spell_projectile_paths, together with the damage
 * numbers queued by fd2_show_damage_number.
 *
 * Parameters (cdecl, 1 stack argument):
 *   target_idx   runtime_char index of the unit the mark floats over. The
 *                whole dword indexes the runtime_char array; only its low
 *                byte is stored in the queue.
 *
 * Nothing is queued when the unit is outside the battle view window. The
 * test is the one of fd2_show_damage_number and is not symmetric: column
 * origin_x - 1 is rejected and column origin_x + width is rejected, but row
 * origin_y - 1 and row origin_y + height are both accepted.
 *
 * Otherwise FLOATING_DAMAGE_SPRITES_PER_ENTRY slots are appended to the three
 * floating damage queues, slot i (0..3) holding:
 *   - sprite id   the i-th glyph of "MISS": UI_SPRITE_FLOAT_MISS_M,
 *                 UI_SPRITE_FLOAT_MISS_I, UI_SPRITE_FLOAT_MISS_S,
 *                 UI_SPRITE_FLOAT_MISS_S
 *   - x offset    i * FLOATING_DAMAGE_SPRITE_STEP_X + 2 pixels from the left
 *                 edge of the unit's tile, one pixel more for slot 1: 2, 8,
 *                 12, 17 (the 'I' is one pixel narrower than the others)
 *   - target      target_idx
 * and the queue length (data_fd2_battle_spell_aoe_count_and_fx_queue_idx)
 * grows by FLOATING_DAMAGE_SPRITES_PER_ENTRY. The length is not checked
 * against FLOATING_DAMAGE_QUEUE_CAPACITY.
 * ---------------------------------------------------------------- */
void fd2_show_miss_indicator(uint32 target_idx)
{
    /* The original copies these 4 bytes from 0x5204A into the frame as one
     * dword (0x1E1EE-0x1E1F3). */
    uint8 sprite_ids[FLOATING_DAMAGE_SPRITES_PER_ENTRY] = {
        UI_SPRITE_FLOAT_MISS_M, UI_SPRITE_FLOAT_MISS_I,
        UI_SPRITE_FLOAT_MISS_S, UI_SPRITE_FLOAT_MISS_S
    };
    int target_x;
    int target_y;
    int slot;

    target_x = data_fd2_battle_runtime_char_array_ptr[target_idx].pos_x;
    target_y = data_fd2_battle_runtime_char_array_ptr[target_idx].pos_y;

    /* Only a unit inside the battle view window gets a mark. */
    if ((target_x <= (int)data_fd2_battle_view_window_origin_x - 1) ||
        (target_x >= (int)(data_fd2_battle_view_window_origin_x +
                           data_fd2_battle_view_window_width_tiles)) ||
        (target_y < (int)data_fd2_battle_view_window_origin_y - 1) ||
        (target_y > (int)(data_fd2_battle_view_window_origin_y +
                          data_fd2_battle_view_window_height_tiles))) {
        return;
    }

    for (slot = 0; slot < FLOATING_DAMAGE_SPRITES_PER_ENTRY; slot++) {
        /* The product is written out in both branches: the original
         * multiplies once, as bytes, before it tests the slot, then adds 3
         * or 2 (0x1E26D-0x1E282). */
        if (slot == 1) {
            data_fd2_battle_floating_damage_x_offset_queue
                [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                    (uint8)(slot * FLOATING_DAMAGE_SPRITE_STEP_X + 3);
        } else {
            data_fd2_battle_floating_damage_x_offset_queue
                [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                    (uint8)(slot * FLOATING_DAMAGE_SPRITE_STEP_X + 2);
        }

        data_fd2_battle_floating_damage_target_char_idx_queue
            [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                (uint8)target_idx;
        data_fd2_battle_floating_damage_sprite_id_queue
            [data_fd2_battle_spell_aoe_count_and_fx_queue_idx + slot] =
                sprite_ids[slot];
    }

    data_fd2_battle_spell_aoe_count_and_fx_queue_idx += FLOATING_DAMAGE_SPRITES_PER_ENTRY;
}

/* ----------------------------------------------------------------
 * fd2_animate_combat_hit_with_hp_drain @ 0x1E856 (2 callers)
 *
 * Resolve and play one melee hit, then smoothly drain the defender's HP
 * bar from its pre-hit length down to the post-hit length. The outer loop
 * repeats while the defender is still alive and a hit budget remains, so a
 * double-strike weapon (or the random extra-hit proc) lands twice.
 *
 * Hit budget (hits_remaining):
 *   - the attacker's equipped weapon (slot 0) is looked up and its effect
 *     entry fetched; weapon_entry->special_type is the special-type byte.
 *   - special-type == 3 (the "double" weapon class) -> budget 2.
 *   - one RNG draw is then taken UNCONDITIONALLY (it always advances the
 *     shared seed); if (draw % 100 < 3) the budget is raised to 2 as a flat
 *     3% extra-hit proc.
 *
 * EAX-bug note: Ghidra's decompiler re-uses weapon_entry->special_type as the value
 * fed into `% 100 < 3`, because it loses track that the CALL to
 * fd2_advance_rng_state clobbers EAX. The assembly (0x1E8C3 MOV EDX,EAX
 * right after the CALL at 0x1E8BE) divides the RNG RETURN value, not the
 * weapon class. The faithful condition is therefore
 *   fd2_advance_rng_state() % 100 < 3
 * and the threshold is the literal 3 (0x1E8CF CMP EDX,0x3), not the weapon
 * byte.
 *
 * Per hit:
 *   - bar_numerator = defender.hp_current(pre-hit) * 0x46  (0x46 = 70, the
 *     full bar width 0x45 plus one so integer truncation still yields a full
 *     bar at full HP).
 *   - fd2_execute_attack_damage_calculation applies the damage and returns
 *     the surviving HP.
 *   - fd2_animate_attack_hit_sequence plays the weapon sprite/SFX.
 *   - the bar shrinks one pixel at a time from the pre-hit length
 *     (bar_numerator / hp_max) down to the post-hit floor
 *     ((surviving_HP * 0x45) / hp_max + 1), ~8 BIOS ticks per frame.
 *
 * Destination = (panel_xy[1] + 6) * 320 + panel_xy[0] + 0xA0007, i.e. inside
 * the 0xA0000 combat overlay surface. panel_xy is a 2-int (x, y) from the
 * caller.
 *
 * Returns 0 when the defender dies, otherwise the surviving HP.
 *
 * 2 callers: fd2_execute_ai_physical_attack (hit + counter-attack).
 * ---------------------------------------------------------------- */
int fd2_animate_combat_hit_with_hp_drain(uint32 attacker_idx, uint32 defender_idx,
                                         uint32 panel_xy_ptr)
{
    runtime_char *defender;
    const item_effect *weapon_entry;
    uint32 weapon_slot;
    uint8 weapon_id;
    uint32 weapon_class;
    uint32 hp_max;
    uint32 bar_numerator;
    uint32 bar_pixels;
    int hits_remaining;
    int surviving_HP;

    defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    hits_remaining = 1;

    weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);
    weapon_id = fd2_get_inventory_slot_item_id(attacker_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry(weapon_id);
    weapon_class = weapon_entry->special_type;
    if (weapon_class == ITEM_SPECIAL_DOUBLE_ATTACK) {
        hits_remaining = 2;
    }
    /* unconditional RNG advance; the proc threshold is EXTRA_HIT_CHANCE_PERCENT, fed by
     * the RNG return value (see EAX-bug note above) */
    if ((int)fd2_advance_rng_state() % 100 < (int)EXTRA_HIT_CHANCE_PERCENT) {
        hits_remaining = 2;
    }

    surviving_HP = 0;
    do {
        if (hits_remaining == 0) {
            return surviving_HP;
        }
        hp_max = defender->hp_max;
        bar_numerator = (uint32)defender->hp_current * HP_BAR_FULL_SEGMENTS;
        surviving_HP = fd2_execute_attack_damage_calculation((int)attacker_idx,
                                                             (int)defender_idx);
        fd2_animate_attack_hit_sequence(attacker_idx, defender_idx);
        for (bar_pixels = (uint32)((int)bar_numerator / (int)hp_max);
             (int)(surviving_HP * (HP_BAR_FULL_SEGMENTS - 1)) / (int)hp_max + 1 <= (int)bar_pixels;
             bar_pixels--) {
            fd2_render_combat_hp_bar_segments(
                (((combat_bubble_pos *)panel_xy_ptr)->y + 6) * 0x140 +
                    ((combat_bubble_pos *)panel_xy_ptr)->x + (SCREEN_BASE + 7),
                SCREEN_PITCH, bar_pixels);
            delay(8);
        }
        hits_remaining--;
    } while (surviving_HP != 0);
    return 0;
}

/* ----------------------------------------------------------------
 * fd2_animate_attack_hit_sequence @ 0x1E98C (1 caller)
 *
 * Weapon-attack hit animation: per-step sprite + SFX sequence played at
 * the defender's on-screen position.
 *
 *   weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, 0)
 *   weapon_id   = fd2_get_inventory_slot_item_id(attacker_idx, weapon_slot)
 *   pWeapon     = fd2_get_item_effect_entry(weapon_id)
 *   pattern     = fd2_get_attack_anim_pattern_for_weapon(pWeapon->type)
 *   step_count  = pattern[0]
 *
 * Each weapon has its own attack pattern (sword swing / bow shot / spell
 * book cast, ...); the pattern table is supplied by
 * fd2_get_attack_anim_pattern_for_weapon. For each step:
 *   sprite_id = pattern[step*2 + 1]
 *   sfx_id    = pattern[step*2 + 2]   (0xFF = silent)
 *   if sfx_id != 0xFF:
 *       if last-hit/miss flag != 0 (a miss): sfx_id := 4 (forced whoosh)
 *       fd2_play_sfx_with_handle(walk_overlay_ptr, sfx_id, 1)
 *   pose switch (only on a hit; a miss leaves the attacker still):
 *       step 0 && !miss: paint(0xA0504, 0x140, defender_idx, mode=2, 0xFD) (attack pose)
 *       step 1 && !miss: paint(0xA0504, 0x140, defender_idx, mode=0, 0)    (back to idle)
 *   draw the hit sprite at the defender's tile:
 *       saved = fd2_alloc_and_blit_indexed_sprite_chunk(
 *                   portrait_sheet, 0xA0000, 0x140,
 *                   (pos_x - origin_x)*0x18 + 4, (pos_y - origin_y)*0x18, sprite_id)
 *       delay(0x50)   (~80 ms)
 *       fd2_cleanup_dialog_sprite_buffer(saved, 0xA0000, 0x140)
 *
 * The paint target index is the defender: arg2 is loaded into EBP at 0x1E99D
 * and pushed as the paint target at 0x1EA4E (both pose paths converge there),
 * per both the disassembly and the decompiler.
 *
 * EAX-bug note: the cleanup call receives the SAVE-BLOCK HANDLE returned by
 * fd2_alloc_and_blit_indexed_sprite_chunk (asm 0x1EA86 MOV ESI,EAX captures
 * the return value, passed to cleanup at 0x1EA9F PUSH ESI), NOT the sprite
 * id. Ghidra's decompiler lost the EAX value across the CALL and incorrectly
 * reused the sprite id (sprite_buf_arg) as the cleanup argument; the faithful
 * argument is the malloc'd save buffer that cleanup restores then frees.
 *
 * 1 caller: fd2_animate_combat_hit_with_hp_drain.
 * ---------------------------------------------------------------- */
void fd2_animate_attack_hit_sequence(uint32 attacker_idx, uint32 defender_idx)
{
    runtime_char *defender;
    const item_effect *weapon_entry;
    const attack_anim_script *pattern;
    uint32 weapon_slot;
    uint8 weapon_id;
    uint8 step_count;
    uint32 step_iter;
    uint32 sfx_byte;
    uint32 sprite_id;
    uint32 dst_x;
    uint32 dst_y;
    uint32 saved_block;

    weapon_slot = fd2_find_equipped_item_by_kind(attacker_idx, EQUIP_CLASS_WEAPON);
    weapon_id = fd2_get_inventory_slot_item_id(attacker_idx, weapon_slot);
    weapon_entry = fd2_get_item_effect_entry(weapon_id);
    pattern = fd2_get_attack_anim_pattern_for_weapon(weapon_entry->type);
    step_count = pattern->step_count;

    defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    dst_x = ((uint32)defender->pos_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE + 4;
    dst_y = ((uint32)defender->pos_y - data_fd2_battle_view_window_origin_y) * TILE_SIZE;

    for (step_iter = 0; (int)step_iter < (int)(uint32)step_count; step_iter++) {
        sfx_byte = pattern->steps[step_iter].sfx_id;
        if (sfx_byte != ATTACK_ANIM_NO_SFX) {
            if (data_fd2_battle_last_hit_or_miss_flag != 0) {
                sfx_byte = 4;
            }
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr,
                                     (int)sfx_byte, 1);
        }

        if (step_iter == 0 && data_fd2_battle_last_hit_or_miss_flag == 0) {
            fd2_paint_char_sprite_at_world_with_mode(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                                                     defender_idx, CHAR_SPRITE_PAINT_SILHOUETTE, 0xfd);
        } else if (step_iter == 1 && data_fd2_battle_last_hit_or_miss_flag == 0) {
            fd2_paint_char_sprite_at_world_with_mode(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                                                     defender_idx, CHAR_SPRITE_PAINT_NORMAL, 0);
        }

        sprite_id = pattern->steps[step_iter].sprite_id;
        saved_block = fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_resource_portrait_sheet_ptr, SCREEN_BASE, SCREEN_PITCH,
            dst_x, dst_y, sprite_id);
        delay(0x50);
        fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)saved_block, SCREEN_BASE, SCREEN_PITCH);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_combat_speech_bubbles @ 0x1EB05
 *
 * Opens the combat panels at the start of a quick (no cinematic) physical
 * attack: a 10-frame animation in which the panel frame grows from a small
 * box to its full size next to each combatant. The only caller,
 * fd2_execute_ai_physical_attack (0x1554C), then draws the HP bars into
 * the open panels.
 *
 * 1. The two entries of data_fd2_battle_combat_speech_bubble_pos_pairs
 *    are filled with the screen position of the panels:
 *      [0] = the defender's panel, always shown;
 *      [1] = the attacker's panel, shown only when the defender can
 *            counter-attack (fd2_check_can_counter_attack returns 1);
 *            otherwise its x is COMBAT_BUBBLE_POS_NONE and the panel is
 *            left out of every step below.
 * 2. Frame 0..9 draws sprite PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST +
 *    frame at both positions directly on the screen, the defender's
 *    first, and waits 25 ms. fd2_alloc_and_blit_indexed_sprite_chunk
 *    returns a heap copy of the screen under the sprite;
 *    fd2_cleanup_dialog_sprite_buffer puts it back and frees it before
 *    the next frame, in the same order.
 * 3. The last frame (PORTRAIT_SHEET_COMBAT_PANEL, the open panel) stays on
 *    the screen: its saved blocks are freed without being restored.
 *
 * Args: attacker_idx, defender_idx = runtime_char indices.
 * Returns: the address of data_fd2_battle_combat_speech_bubble_pos_pairs;
 * the attacker's entry is at + sizeof(combat_bubble_pos).
 * ---------------------------------------------------------------- */
uint32 fd2_animate_combat_speech_bubbles(uint32 attacker_idx, uint32 defender_idx)
{
    saved_screen_block_header *defender_block;
    saved_screen_block_header *attacker_block; /* set only when the attacker's panel is shown */
    int frame;
    uint32 sprite_id;

    fd2_compute_combat_bubble_screen_pos(
        &data_fd2_battle_combat_speech_bubble_pos_pairs[0], defender_idx);
    if (fd2_check_can_counter_attack(attacker_idx, defender_idx) == 1) {
        fd2_compute_combat_bubble_screen_pos(
            &data_fd2_battle_combat_speech_bubble_pos_pairs[1], attacker_idx);
    } else {
        data_fd2_battle_combat_speech_bubble_pos_pairs[1].x = COMBAT_BUBBLE_POS_NONE;
    }

    for (frame = 0; frame < 10; frame++) {
        sprite_id = frame + PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST;

        defender_block = (saved_screen_block_header *)fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_resource_portrait_sheet_ptr, SCREEN_BASE, SCREEN_PITCH,
            data_fd2_battle_combat_speech_bubble_pos_pairs[0].x,
            data_fd2_battle_combat_speech_bubble_pos_pairs[0].y, sprite_id);
        if (data_fd2_battle_combat_speech_bubble_pos_pairs[1].x != COMBAT_BUBBLE_POS_NONE) {
            attacker_block = (saved_screen_block_header *)fd2_alloc_and_blit_indexed_sprite_chunk(
                data_fd2_resource_portrait_sheet_ptr, SCREEN_BASE, SCREEN_PITCH,
                data_fd2_battle_combat_speech_bubble_pos_pairs[1].x,
                data_fd2_battle_combat_speech_bubble_pos_pairs[1].y, sprite_id);
        }

        delay(25);

        /* the last frame stays on the screen */
        if (frame < 9) {
            fd2_cleanup_dialog_sprite_buffer(defender_block, SCREEN_BASE, SCREEN_PITCH);
            if (data_fd2_battle_combat_speech_bubble_pos_pairs[1].x != COMBAT_BUBBLE_POS_NONE)
                fd2_cleanup_dialog_sprite_buffer(attacker_block, SCREEN_BASE, SCREEN_PITCH);
        }
    }

    free(defender_block);
    if (data_fd2_battle_combat_speech_bubble_pos_pairs[1].x != COMBAT_BUBBLE_POS_NONE)
        free(attacker_block);

    return (uint32)data_fd2_battle_combat_speech_bubble_pos_pairs;
}

/* ----------------------------------------------------------------
 * fd2_animate_phase_banner_slide_in @ 0x1F1CC
 *
 * Shows the turn-phase banner at the start of the enemy phase and of
 * the player phase. Its one caller, fd2_run_full_turn_cycle, calls it
 * from two sites: 0x1A527 with UI_SPRITE_PHASE_BANNER_ENEMY and 0x1A5D1
 * with UI_SPRITE_PHASE_BANNER_PLAYER. banner_sprite_id is the
 * phase-specific left part of the banner; the right part is always
 * UI_SPRITE_PHASE_BANNER_RIGHT. fd2_animate_phase_banner_slide_out takes
 * the banner down again.
 *
 * 1. The screen is copied into a SCREEN_SIZE heap buffer (screen_buf).
 * 2. Slide-in, 7 frames: fd2_render_phase_banner_frame draws the two
 *    parts in the battle view of the work area and holds each frame for
 *    one BIOS tick. They start 0x19 * 4 = 100 bytes apart and close in
 *    by 0x19 per frame (100, 75, 50, 25, 0), followed by one frame at 1
 *    and one at 0.
 * 3. The screen copy is written to the start of the work area
 *    (data_fd2_graphics_work_area_ptr) as a SCREEN_PITCH-wide image, and
 *    screen_buf is cleared to palette index 0 to be reused as the frame
 *    being composed.
 * 4. Mosaic and fade, 16 frames (frame 0..15, block_size 1..16):
 *    - fd2_blit_battle_view_mosaic writes the battle view of the
 *      work-area image into screen_buf as a mosaic: every block_size x
 *      block_size square repeats its top left pixel, so the first frame
 *      is an exact copy and each following one is coarser. The border
 *      around the view stays 0.
 *    - The joined banner is drawn on top at the screen position of
 *      fd2_render_phase_banner_frame's offset-0 frame: its view row 0x52
 *      and columns 0x55 and 0xA5 plus the view's screen origin
 *      (BATTLE_VIEW_SCREEN_X, BATTLE_VIEW_SCREEN_Y) give row 0x56 and
 *      columns 0x59 and 0xA9. The save buffers the blit returns are
 *      freed unused, since the next frame rewrites the whole view.
 *    - Palette entries PHASE_BANNER_FADE_FIRST_INDEX..VGA_DAC_LAST_INDEX
 *      are set to the base palette darkened by frame, so everything but
 *      the first 16 colours dims step by step.
 *    - The frame is copied to the screen and held for one BIOS tick.
 * 5. screen_buf is freed and pending keystrokes are discarded.
 *
 * The screen ends dark and pixelated; fd2_animate_phase_banner_slide_out
 * runs the mosaic and fade in reverse.
 * ---------------------------------------------------------------- */
void fd2_animate_phase_banner_slide_in(uint32 banner_sprite_id)
{
    uint8 *screen_buf;
    int32 slide_step;
    uint32 block_size;
    int32 frame;

    block_size = 1;
    screen_buf = (uint8 *)malloc(SCREEN_SIZE);
    memmove(screen_buf, (void *)SCREEN_BASE, SCREEN_SIZE);

    for (slide_step = 4; slide_step >= 0; slide_step--) {
        fd2_render_phase_banner_frame(slide_step * 0x19, banner_sprite_id);
    }
    fd2_render_phase_banner_frame(1, banner_sprite_id);
    fd2_render_phase_banner_frame(0, banner_sprite_id);

    memmove((void *)data_fd2_graphics_work_area_ptr, screen_buf, SCREEN_SIZE);
    memset(screen_buf, 0, SCREEN_SIZE);

    for (frame = 0; frame < 0x10; frame++) {
        fd2_blit_battle_view_mosaic(block_size, screen_buf,
                                          (void *)data_fd2_graphics_work_area_ptr);
        free((void *)fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)screen_buf, SCREEN_PITCH,
            0x59, 0x56, banner_sprite_id));
        free((void *)fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)screen_buf, SCREEN_PITCH,
            0xa9, 0x56, UI_SPRITE_PHASE_BANNER_RIGHT));
        fd2_set_vga_palette_range(PHASE_BANNER_FADE_FIRST_INDEX, VGA_DAC_LAST_INDEX, frame);
        memmove((void *)SCREEN_BASE, screen_buf, SCREEN_SIZE);
        fd2_wait_n_bios_ticks(1);
        block_size++;
    }

    free(screen_buf);
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_animate_phase_banner_slide_out @ 0x1F30A (1 caller)
 *
 * Second half of the phase banner shown at the start of the enemy phase
 * and of a new player turn: fd2_run_full_turn_cycle calls it after
 * fd2_animate_phase_banner_slide_in and a short delay, with the same
 * banner_sprite_id (UI_SPRITE_PHASE_BANNER_ENEMY or
 * UI_SPRITE_PHASE_BANNER_PLAYER).
 *
 * 1. Reveal (17 frames). A heap frame of SCREEN_SIZE bytes is cleared to
 *    palette index 0. Each frame fd2_blit_battle_view_mosaic draws
 *    the work area into it as a mosaic of mosaic_size x mosaic_size blocks
 *    (the work area still holds the screen fd2_animate_phase_banner_slide_in
 *    copied there, at SCREEN_PITCH), the left banner part and
 *    UI_SPRITE_PHASE_BANNER_RIGHT are drawn on top at the screen position
 *    the joined banner has, palette entries
 *    PHASE_BANNER_FADE_FIRST_INDEX..VGA_DAC_LAST_INDEX are set to the base
 *    palette darkened by dim_amount, the frame is copied to the screen and
 *    held for one BIOS tick. mosaic_size goes 17..1 and dim_amount 16..0,
 *    so the scene comes back from coarse and dark to sharp at full
 *    brightness, the reverse of the slide-in. The save buffer each sprite
 *    blit returns is freed at once; the frame is freed after the loop.
 *
 * 2. The battle view in the work area is composed again (tile map, then
 *    every character), replacing the screen copy.
 *
 * 3. Split (5 frames): fd2_render_phase_banner_frame draws the banner over
 *    the battle view with the two parts moved 0, 25, 50, 75 and 100 bytes
 *    apart.
 *
 * The reveal loop ends on dim_amount >= 0 (TEST EDI,EDI; JGE at 0x1F3D0).
 * ---------------------------------------------------------------- */
void fd2_animate_phase_banner_slide_out(uint32 banner_sprite_id)
{
    uint8 *frame_buf;
    uint32 save_buf;
    int32 split_frame;
    uint32 mosaic_size;
    int32 dim_amount;

    mosaic_size = 0x11;
    frame_buf = (uint8 *)malloc(SCREEN_SIZE);
    memset(frame_buf, 0, SCREEN_SIZE);

    for (dim_amount = 0x10; dim_amount >= 0; dim_amount--) {
        fd2_blit_battle_view_mosaic(mosaic_size, frame_buf,
                                          (void *)data_fd2_graphics_work_area_ptr);
        save_buf = fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)frame_buf, SCREEN_PITCH,
            0x59, 0x56, banner_sprite_id);
        free((void *)save_buf);
        save_buf = fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_ui_anim_sprite_sheet_ptr, (uint32)frame_buf, SCREEN_PITCH,
            0xa9, 0x56, UI_SPRITE_PHASE_BANNER_RIGHT);
        free((void *)save_buf);
        fd2_set_vga_palette_range(PHASE_BANNER_FADE_FIRST_INDEX, VGA_DAC_LAST_INDEX, dim_amount);
        memmove((void *)SCREEN_BASE, frame_buf, SCREEN_SIZE);
        fd2_wait_n_bios_ticks(1);
        mosaic_size--;
    }

    free(frame_buf);

    fd2_composite_battle_tile_map(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);
    fd2_composite_all_chars_overlay();

    /* Written as <= 4: the original compares with the last index
     * (CMP ESI,4; JLE at 0x1F423), which < 5 does not produce. */
    for (split_frame = 0; split_frame <= 4; split_frame++) {
        fd2_render_phase_banner_frame(split_frame * 0x19, banner_sprite_id);
    }
}

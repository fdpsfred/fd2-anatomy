/*
 * spellcin.c — Spell cinematic worker functions (full-screen FX casts)
 *
 * Functions:
 *   fd2_cast_earthquake_spell_with_screen_shake @ 0x21548 (1 caller)
 *   fd2_play_rising_pre_cast_effect @ 0x2189a (6 callers)
 *   fd2_execute_variant_b_heal_cast @ 0x21b18 (1 caller)
 *   fd2_scatter_sprite_around_origin_with_random_offset @ 0x21db2 (1 caller)
 *   fd2_animate_radial_scatter_rising_sprites @ 0x21bd0 (0 callers)
 *   fd2_play_variant_b_slide_pre_effect @ 0x21eb1 (4 callers)
 *   fd2_animate_warp_teleport_char @ 0x22253 (4 callers)
 *   fd2_animate_warp_portal_open_at @ 0x22470 (1 caller)
 *   fd2_animate_warp_light_rise @ 0x22547 (1 caller)
 *   fd2_animate_warp_light_fade_out @ 0x22656 (1 caller)
 *   fd2_cast_screen_wide_spell_with_fade @ 0x24618 (6 callers)
 *   fd2_execute_special_attack_skill @ 0x276ec (1 caller)
 *   fd2_execute_summon_spell_cast @ 0x27fc9 (1 caller)
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
/* The original calls the library functions sin (0x3C898) and cos (0x3C885).
   The C++ compiler that builds this file does the same; the C compiler
   WCC386 would call IF@DSIN and IF@DCOS directly, unless __NO_MATH_OPS is
   defined here. */
#include <math.h>

/* ----------------------------------------------------------------
 * fd2_cast_earthquake_spell_with_screen_shake @ 0x21548
 *
 * Shared worker of 碎岩術, 地震術 and 裂地術 (spell ids 0xA-0xC; the
 * handler of 0xA calls it, those of 0xB and 0xC play a pre-cast effect
 * first and join that call): deducts the caster's MP, shakes the battle
 * view, then applies the spell to every target.
 *
 * While the shake runs, the battle scene tile sheet is replaced by an
 * unpacked 24px copy (fd2_convert_battle_tiles_to_24px), and a tile
 * pointer table (SCALED_TILE_TABLE_SIZE bytes) is filled with the image
 * of every map tile. work_areas holds four frame buffers: the original
 * work area, two newly allocated work-area sized buffers and the first
 * of those again. Each of the EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT slow
 * frames draws the map scaled into a screen-sized buffer
 * (fd2_blit_scaled_tile_map_view centred on the middle of the battle
 * view, moved by src_x_offsets / src_y_offsets, with source step
 * src_steps; SCALED_BLIT_FP_PIXEL is 1:1), copies the battle view of it
 * into work_areas[frame] and draws the living characters there. The
 * fast tremor then copies the battle view of
 * work_areas[frame % EARTHQUAKE_TREMOR_CYCLE] to the screen for 0x3C
 * frames, 10 ms apart, and plays sample 0xD of the status effect SFX
 * bank on every 6th frame before frame 0x2B.
 *
 * The screen-sized buffer, the two extra buffers and the unpacked tile
 * sheet are freed, the original work area and tile sheet are put back
 * and the battle frame is composed again. Each target then gets
 * fd2_calc_magic_damage: a result of 0 shows the miss indicator, any
 * other the damage number. The queued effects are played by
 * fd2_animate_floating_damage_queue after the frame is composed once
 * more.
 *
 * If one of the three buffers cannot be allocated, the game prints
 * "Out of memory at Earth Quack !!" and exits. The tile pointer table
 * is neither checked nor freed.
 *
 * The initial values of the local arrays src_x_offsets, src_y_offsets
 * and src_steps are at 0x52096, 0x520A2 and 0x520AE.
 * ---------------------------------------------------------------- */
void fd2_cast_earthquake_spell_with_screen_shake(
    uint32 caster_idx, uint32 spell_id,
    uint32 target_count, uint8 *target_idx_array)
{
    int32 src_x_offsets[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x80, 0, -0x80 };
    int32 src_y_offsets[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x80, 0, 0x80 };
    int32 src_steps[EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT] = { 0x83, 0x80, 0x7D };
    void *saved_tile_gfx;
    uint8 *screen;
    uint32 work_areas[EARTHQUAKE_TREMOR_CYCLE];
    uint32 *tile_table;
    tile_info tile;
    /* The original keeps two counters for all six loops (0x2161A-0x21806):
       i for the map rows, the characters, the tremor frames and the targets,
       j for the map columns and the slow frames. */
    int i;
    int j;
    int damage;

    saved_tile_gfx = data_fd2_battle_scene_tile_gfx_ptr;
    data_fd2_battle_scene_tile_gfx_ptr = fd2_convert_battle_tiles_to_24px();
    data_fd2_battle_floating_damage_queue_count = 0;
    fd2_deduct_caster_mp(caster_idx, spell_id);

    if ((screen = (uint8 *)malloc(SCREEN_SIZE)) == NULL
        || (work_areas[1] = (uint32)malloc(WORK_AREA_SIZE)) == 0
        || (work_areas[2] = (uint32)malloc(WORK_AREA_SIZE)) == 0) {
        printf("Out of memory at Earth Quack !!\n");
        exit(0);
    }
    work_areas[0] = (uint32)data_fd2_graphics_work_area_ptr;
    work_areas[3] = work_areas[1];

    tile_table = (uint32 *)malloc(SCALED_TILE_TABLE_SIZE);
    for (i = 0; i < data_fd2_battle_map_height_tiles; i++) {
        for (j = 0; j < data_fd2_battle_map_width_tiles; j++) {
            fd2_read_tile_attribute_at_pos(j, i, &tile);
            tile_table[i * SCALED_TILE_TABLE_COLS + j] = (uint32)data_fd2_battle_scene_tile_gfx_ptr
                + sizeof(tile_sheet_header) + tile.tile_id * (TILE_SIZE * TILE_SIZE);
        }
    }

    for (j = 0; j < (int)EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT; j++) {
        data_fd2_graphics_work_area_ptr = screen;
        /* The view origin is written before the half view size: the original
           computes it first (0x21682-0x216A2, 0x216A9-0x216C9). */
        fd2_blit_scaled_tile_map_view(
            data_fd2_battle_view_window_origin_x * SCALED_BLIT_FP_TILE
                + data_fd2_battle_view_window_width_tiles * (SCALED_BLIT_FP_TILE / 2) + src_x_offsets[j],
            data_fd2_battle_view_window_origin_y * SCALED_BLIT_FP_TILE
                + data_fd2_battle_view_window_height_tiles * (SCALED_BLIT_FP_TILE / 2) + src_y_offsets[j],
            src_steps[j], (uint32)tile_table);
        fd2_blit_rectangle(work_areas[j] + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        data_fd2_graphics_work_area_ptr = (uint8 *)work_areas[j];
        for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
            if (!(data_fd2_battle_runtime_char_array_ptr[i].flags & (int)CHARFLAG_DEAD)) {
                fd2_paint_char_sprite_at_world_pos(i);
            }
        }
    }

    for (i = 0; i < 0x3c; i++) {
        if (i < 0x2b && i % 6 == 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_spell_sfx_bank_buf_ptr, 0xd, 1);
        }
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            work_areas[i % (int)EARTHQUAKE_TREMOR_CYCLE] + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
            BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(10);
    }

    free(screen);
    free((void *)work_areas[1]);
    free((void *)work_areas[2]);
    data_fd2_graphics_work_area_ptr = (uint8 *)work_areas[0];
    free(data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = saved_tile_gfx;
    fd2_composite_battle_frame(0);

    for (i = 0; i < (int)target_count; i++) {
        damage = fd2_calc_magic_damage(target_idx_array[i], spell_id);
        if (damage == 0) {
            fd2_show_miss_indicator(target_idx_array[i]);
        } else {
            fd2_show_damage_number(damage, UI_SPRITE_FLOAT_DIGITS_WHITE, target_idx_array[i]);
        }
    }

    fd2_composite_battle_frame(0);
    fd2_animate_floating_damage_queue();
}

/* ----------------------------------------------------------------
 * fd2_play_rising_pre_cast_effect @ 0x2189A
 *
 * Ten frames of a light that widens around a battle character: the
 * circle of fd2_render_circle_anim_row, centred 0xC pixels right and
 * 0x12 pixels below the top left corner of the character's tile in the
 * work area, drawn with palette-remap tables 0 to 9 (strongest to
 * weakest brightening) while its radius grows from radius by
 * radius_step per frame.
 *
 * The battle tile map without characters is composed once into a
 * snapshot; every frame copies it to the work area, draws the circle,
 * draws the characters over it and copies the battle view to the
 * screen. There is no wait between frames. The battle frame is
 * composed again at the end.
 * ---------------------------------------------------------------- */
void fd2_play_rising_pre_cast_effect(int caster_idx, int radius, int radius_step)
{
    int center_x;
    int center_y;
    uint32 snapshot;
    uint32 remap;
    int frame;

    center_x = (data_fd2_battle_runtime_char_array_ptr[caster_idx].pos_x
                - data_fd2_battle_view_window_origin_x) * TILE_SIZE + 0xC;
    center_y = (data_fd2_battle_runtime_char_array_ptr[caster_idx].pos_y
                - data_fd2_battle_view_window_origin_y) * TILE_SIZE + 0x12;

    snapshot = (uint32)malloc(WORK_AREA_SIZE);
    fd2_composite_battle_tile_map(snapshot + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                                  BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);

    for (frame = 0; frame < 10; frame++) {
        /* Remap table `frame`; the table base is the right operand (0x21922-0x2192C). */
        remap = *(int32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame * 4) + data_fd2_graphics_palette_remap_tables_base;
        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);
        fd2_render_circle_anim_row(center_x, center_y, radius, 0xC, 0, BATTLE_VIEW_HEIGHT, (uint8 *)remap);
        fd2_composite_all_chars_overlay();
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        radius += radius_step;
    }

    free((void *)snapshot);
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_execute_variant_b_heal_cast @ 0x21B18  (1 caller)
 *
 * Casting of an HP recovery spell (治療術, 回復術, 再生術, 神恩術).
 *
 *   caster_idx         runtime_char index of the caster.
 *   spell_id           the spell cast.
 *   target_count       number of entries in the target array; the loop
 *                      compares it signed (0x21B92 JL).
 *   target_idx_array   address of the byte array of target runtime_char
 *                      indices.
 *
 * Clears data_fd2_battle_floating_damage_queue_count (the queue of
 * effects fd2_animate_floating_damage_queue plays at the end), plays the
 * impact animation and the status overlay flicker of the spell, deducts
 * the spell's MP from the caster, then for every target lets
 * fd2_apply_heal_spell_to_target heal it by the spell's recovery power and
 * shows the amount it returns (the heal before the hp_max cap) as a number
 * in the green digits. Ends by composing the battle frame and running the
 * queued floating numbers.
 *
 * The original ends with a JMP (0x21B94) into the tail at 0x21190 that the
 * spell workers of src/spell/spelleff.c share; written here as this
 * function's own two calls.
 *
 * Caller: fd2_cast_spell_0d_variant_b (0x21B0F), the handler of SPELL_HEAL,
 * whose code the handlers of SPELL_RECOVER, SPELL_REGENERATE and
 * SPELL_DIVINE_GRACE jump into after pushing their own spell id.
 * ---------------------------------------------------------------- */
void fd2_execute_variant_b_heal_cast(uint32 caster_idx, uint32 /* enum spell_id */ spell_id,
                                     int32 target_count, uint32 target_idx_array)
{
    int32 i;
    int healed;

    data_fd2_battle_floating_damage_queue_count = 0;

    fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array);
    fd2_animate_status_effect_overlay_flicker(caster_idx, spell_id, target_count,
                                              target_idx_array);
    fd2_deduct_caster_mp(caster_idx, spell_id);

    /* Both uses read the target index from the array (0x21B72, 0x21B7F). */
    for (i = 0; i < target_count; i++) {
        healed = fd2_apply_heal_spell_to_target(((const uint8 *)target_idx_array)[i], spell_id);
        fd2_show_damage_number(healed, UI_SPRITE_FLOAT_DIGITS_GREEN,
                               ((const uint8 *)target_idx_array)[i]);
    }

    fd2_composite_battle_frame(0);
    fd2_animate_floating_damage_queue();
}

/* ----------------------------------------------------------------
 * fd2_scatter_sprite_around_origin_with_random_offset @ 0x21db2  (1 caller)
 *
 * Place one sprite of the radial sprite scatter at a random point around
 * the scatter centre and give it a random rise speed. Only the three
 * caller-supplied arrays and the shared RNG seed are written; nothing is
 * drawn here.
 *
 *   scatter_range_max   upper bound of the scatter radius, in pixels.
 *   sprite_idx          slot to fill in the three arrays; only the low
 *                       byte is used.
 *   sprite_x, sprite_y  int16 pixel coordinates of every sprite slot.
 *   sprite_rise_speed   pixels each sprite slot rises per frame (the
 *                       caller subtracts it from the slot's y).
 *   origin_x, origin_y  scatter centre, in pixels.
 *
 * Three RNG draws, in the original's order:
 *   1. radius = (rng % 64) * scatter_range_max / 64 - 1 (signed divide):
 *      a 64-step fraction of the range, so it lies in
 *      -1 .. scatter_range_max - 2 for a positive range.
 *   2. angle  = rng % 360, in whole degrees.
 *   3. sprite_rise_speed[slot] = rng % AOE_SCATTER_RISE_SPEED_COUNT + 1.
 * Between draws 2 and 3 the slot's position is stored:
 *   sprite_x[slot] = origin_x + cos(angle) * radius
 *   sprite_y[slot] = origin_y + sin(angle) * radius - 8.0
 *
 * The angle is turned into radians with the stored literal
 * RADIAN_PER_DEGREE (0.0174532, a 7-digit
 * approximation of pi/180) and passed to the Watcom math library's cos
 * and sin as a double. Both sums are converted to int by the compiler
 * helper __CHP (0x377A4), which rounds toward zero, exactly as a C
 * (int) cast of a double does; the low 16 bits are stored.
 *
 * Each RNG result is divided as a signed int, as the original does
 * (IDIV at 0x21DD0, 0x21DDC, 0x21DF2 and 0x21E9F).
 * fd2_advance_rng_state returns the 16-bit seed zero-extended, so the
 * dividend is never negative. The slot is the low byte of sprite_idx,
 * read where each array is indexed.
 *
 * Its only caller is
 * fd2_animate_radial_scatter_rising_sprites (when a new
 * slot opens, and again when a sprite has risen above
 * AOE_SCATTER_RESCATTER_Y), which itself has no caller, so the original
 * never executes this function. The original returns with the stored
 * rise speed still in AL; the caller never reads it.
 * ---------------------------------------------------------------- */
void fd2_scatter_sprite_around_origin_with_random_offset(
    int scatter_range_max, int sprite_idx,
    int16 *sprite_x, int16 *sprite_y, uint8 *sprite_rise_speed,
    int origin_x, int origin_y)
{
    int    radius_roll;
    int    angle_roll;
    int    rise_speed_roll;
    int    radius;
    int    angle_deg;
    double angle_rad;

    /* Radius: a random 64th of the range, less one pixel. */
    radius_roll = fd2_advance_rng_state();
    radius = ((radius_roll % 0x40) * scatter_range_max) / 0x40 - 1;

    angle_roll = fd2_advance_rng_state();
    angle_deg = angle_roll % 360;
    angle_rad = (double)angle_deg * RADIAN_PER_DEGREE;

    /* Polar to pixel coordinates, truncated toward zero. */
    sprite_x[(uint8)sprite_idx] =
        (int16)(int)((double)origin_x + cos(angle_rad) * (double)radius);

    sprite_y[(uint8)sprite_idx] =
        (int16)(int)((double)origin_y + sin(angle_rad) * (double)radius +
                     SCATTER_Y_OFFSET);

    rise_speed_roll = fd2_advance_rng_state();
    sprite_rise_speed[(uint8)sprite_idx] =
        (uint8)((rise_speed_roll % AOE_SCATTER_RISE_SPEED_COUNT) + 1);
}

/* ----------------------------------------------------------------
 * fd2_animate_radial_scatter_rising_sprites @ 0x21bd0
 *   (0 callers)
 *
 * Effect of sprites that appear around a centre point and rise: each
 * sprite recolors the battle view under it instead of being drawn in
 * its own colors. Nothing in the original reaches the entry (no CALL
 * or JMP goes to 0x21BD0 and no table or fixup holds its address), so
 * the game never runs this function.
 *
 *   origin_x, origin_y  scatter centre, in battle view pixels.
 *   sprite_idx          sprite of the sheet at
 *                       data_fd2_resource_effect_sheet_ptr that
 *                       serves as the recolor mask of every slot.
 *   scatter_range_max   upper bound of the scatter radius, in pixels.
 *   frame_count         number of frames to play; the frame counter is
 *                       a byte, so a count above 255 never ends.
 *   max_sprites         largest number of sprites shown at once. It is
 *                       not checked against the 50 slots of the local
 *                       arrays.
 *   backdrop            WORK_AREA_SIZE bytes: the work area without the
 *                       effect.
 *
 * Every frame:
 *   1. While fewer than max_sprites slots are in use, one more slot is
 *      opened and scattered around the centre.
 *   2. The backdrop is copied over the work area.
 *   3. Every slot with 0 < x < AOE_SCATTER_SPRITE_X_END and
 *      0 < y < AOE_SCATTER_SPRITE_Y_END recolors the work area at its
 *      position through palette-remap table 3 (one of the brightening
 *      tables, see enum palette_remap_ramp) where the mask is not 0.
 *   4. The battle view is copied to the screen.
 *   5. Every slot rises by its own speed; one that is now above
 *      AOE_SCATTER_RESCATTER_Y is scattered around the centre again.
 *   6. Wait 10 ms.
 *
 * The four POPs and the RET at the end (0x21DAD-0x21DB1) are also the end of
 * fd2_render_filled_circle_band_anim, which jumps to them from 0x220FF:
 * the compiler merged the identical function ends.
 * ---------------------------------------------------------------- */
void fd2_animate_radial_scatter_rising_sprites(
    int origin_x, int origin_y, int sprite_idx, int scatter_range_max,
    int frame_count, int max_sprites, uint32 *backdrop)
{
    int16   sprite_y[50];
    int16   sprite_x[50];
    uint8   sprite_rise_speed[50];
    uint16 *sprite_mask;
    uint8   sprite_count;
    uint8   i;
    uint8   frame;
    int     x;

    sprite_count = 0;

    /* Entry sprite_idx of the sheet's offset table at +6, added back to
     * the sheet start. Indexing an int32 pointer gives the original's
     * MOV EDX,[sheet] / MOV EAX,[EDX+EAX*4+6] / ADD EAX,EDX (0x21C01). */
    sprite_mask = (uint16 *)(((int32 *)(data_fd2_resource_effect_sheet_ptr + 6))[sprite_idx] +
                             data_fd2_resource_effect_sheet_ptr);

    for (frame = 0; frame < frame_count; frame++) {
        if (sprite_count < max_sprites) {
            fd2_scatter_sprite_around_origin_with_random_offset(
                scatter_range_max, sprite_count, sprite_x, sprite_y,
                sprite_rise_speed, origin_x, origin_y);
            sprite_count++;
        }

        memmove(data_fd2_graphics_work_area_ptr, backdrop, WORK_AREA_SIZE);

        for (i = 0; i < sprite_count; i++) {
            /* Only x is held in a variable (register use of 0x21CC2-0x21D0A). */
            x = sprite_x[i];
            if (x > 0 && x < AOE_SCATTER_SPRITE_X_END &&
                sprite_y[i] > 0 && sprite_y[i] < AOE_SCATTER_SPRITE_Y_END) {
                fd2_blit_palette_remap_with_sprite_mask(
                    PIXEL_ADDR(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                               WORK_AREA_PITCH, x, sprite_y[i]),
                    sprite_mask, WORK_AREA_PITCH,
                    data_fd2_graphics_palette_remap_tables_base +
                        *(int32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + 3 * 4));
            }
        }

        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                           WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);

        for (i = 0; i < sprite_count; i++) {
            /* Not "-=", which subtracts in memory (0x21D75-0x21D7B). */
            sprite_y[i] = (int16)(sprite_y[i] - sprite_rise_speed[i]);
            if (sprite_y[i] < AOE_SCATTER_RESCATTER_Y) {
                fd2_scatter_sprite_around_origin_with_random_offset(
                    scatter_range_max, i, sprite_x, sprite_y,
                    sprite_rise_speed, origin_x, origin_y);
            }
        }

        delay(10);
    }
}

/* ----------------------------------------------------------------
 * fd2_play_variant_b_slide_pre_effect @ 0x21EB1
 *
 * The light that closes in on the cursor tile before a spell of the
 * heal family (spells 0x0D to 0x10; each passes its own radius and
 * radius_step): the band of fd2_render_filled_circle_band_anim,
 * centred 0xC pixels right and 0x10 pixels below the top left corner
 * of the cursor tile in the work area.
 *
 * The battle tile map without characters is composed once into a
 * snapshot; every frame copies it to the work area, draws the band and
 * copies the battle view to the screen, then waits 5 ms.
 *
 * First nine frames with palette-remap tables 9 down to 1 (weakest to
 * strongest brightening) while the radius grows by radius_step per
 * frame, then a 200 ms hold. radius_step is taken off once, back to
 * the radius of the ninth frame, and seven frames with tables 3 up to
 * 9 fade the band at that radius. The battle frame is composed again
 * and held 200 ms.
 * ---------------------------------------------------------------- */
void fd2_play_variant_b_slide_pre_effect(int radius, int radius_step)
{
    uint32 center_x;
    uint32 center_y;
    uint32 snapshot;
    uint32 remap;
    int frame;

    center_x = data_fd2_battle_cursor_screen_x * TILE_SIZE + 0xC;
    center_y = data_fd2_battle_cursor_screen_y * TILE_SIZE + 0x10;

    snapshot = (uint32)malloc(WORK_AREA_SIZE);
    fd2_composite_battle_tile_map(snapshot + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                                  BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);

    for (frame = 9; frame > 0; frame--) {
        /* Remap table `frame`; the table base is the right operand (0x21F19-0x21F23). */
        remap = *(int32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame * 4) + data_fd2_graphics_palette_remap_tables_base;
        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);
        fd2_render_filled_circle_band_anim(center_x, center_y, radius, 0, BATTLE_VIEW_HEIGHT, (uint8 *)remap);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        radius += radius_step;
        delay(5);
    }
    delay(200);

    radius -= radius_step;
    for (frame = 3; frame < 10; frame++) {
        remap = *(int32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame * 4) + data_fd2_graphics_palette_remap_tables_base;
        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);
        fd2_render_filled_circle_band_anim(center_x, center_y, radius, 0, BATTLE_VIEW_HEIGHT, (uint8 *)remap);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(5);
    }

    free((void *)snapshot);
    fd2_composite_battle_frame(0);
    delay(200);
}

/* ----------------------------------------------------------------
 * fd2_animate_warp_teleport_char @ 0x22253  (4 callers)
 *
 * Warp animation of one battle unit at one tile, with the position change in
 * the middle: the portal opens at the tile, a column of light rises there,
 * the unit's runtime_char position is overwritten under the light, the tile
 * is copied to the screen row by row, and the light fades out. Callers:
 * fd2_cast_spell_17_teleport (傳送術, twice: once at the target's tile with
 * BATTLE_POS_OFF_MAP as the new position, once at the destination tile with
 * the destination as the new position), fd2_cinematic_warp_char_to_tile,
 * fd2_chapter_27_end and fd2_chapter_29_end.
 *
 * Params (cdecl, 5 stack args; void return):
 *   char_slot    index into data_fd2_battle_runtime_char_array_ptr of the
 *                unit whose pos_x/pos_y are overwritten.
 *   new_pos_x    new pos_x (low byte stored).
 *   new_pos_y    new pos_y (low byte stored).
 *   anim_tile_x  battle map tile where the animation plays; passed to the
 *   anim_tile_y  three warp steps and used for the row copy.
 *
 * The SFX bank FDOTHER.DAT[FDOTHER_WARP_SFX_BANK] holds two samples: sample
 * 1 is played when the new position equals the animation tile (the unit
 * arrives here), sample 0 otherwise (the unit leaves).
 *
 * The circle centre is the battle cursor's screen tile, not the animation
 * tile: (cursor_screen_x * TILE_SIZE + 0xC, cursor_screen_y * TILE_SIZE + 0xF)
 * in battle view pixels. The sprite fd2_animate_warp_light_rise draws at
 * the tile before the light rises is the last frame of the portal animation
 * (sprite WARP_PORTAL_FIRST_SPRITE + WARP_PORTAL_FRAME_COUNT - 1 of the
 * effect sheet, offset table at +6). fd2_animate_warp_light_rise returns
 * the address of the 256-byte palette remap table of its last frame; it is
 * used for the redraw after the move. fd2_animate_warp_light_fade_out does not
 * read its arguments 1, 2, 6 and 7.
 *
 * Row copy: TILE_SIZE rows of TILE_SIZE bytes go from the work area to the
 * screen, one row per delay(10), starting 6 pixel rows above the tile top;
 * when the tile is on the top row of the view the 6 rows above it are not
 * shown, so the copy starts at the tile top with TILE_SIZE - 6 rows.
 *
 * The original has no RET: it jumps to the shared epilogue at 0x18888
 * (ADD ESP,0x1C / POP EBP,EDI,ESI,EBX / RET, inside
 * fd2_render_decimal_number_to_buffer); a compiler tail merge, written here
 * as a plain return.
 * ---------------------------------------------------------------- */
void fd2_animate_warp_teleport_char(uint32 char_slot, uint32 new_pos_x,
                                    uint32 new_pos_y, uint32 anim_tile_x,
                                    uint32 anim_tile_y)
{
    uint32 sfx_bank;
    uint32 snapshot;
    uint32 circle_x;
    uint32 circle_y;
    uint8 sfx_sample;
    uint32 portal_sprite;
    int palette_remap;
    runtime_char *rt_char;
    uint32 col_off;
    uint32 screen_row;
    uint32 work_row;
    uint8 row_count;
    int i;

    /* sfx_sample and row_count are uint8 because the original keeps them in
     * byte stack slots read with MOVZX (0x22321, 0x2242D); sfx_sample is
     * cleared before anything else (0x22264). */
    sfx_sample = 0;
    sfx_bank = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_WARP_SFX_BANK);
    snapshot = (uint32)malloc(WORK_AREA_SIZE);
    fd2_composite_battle_tile_map(snapshot + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
        BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);

    rt_char = &data_fd2_battle_runtime_char_array_ptr[char_slot];
    fd2_animate_warp_portal_open_at(anim_tile_x, anim_tile_y, snapshot);

    portal_sprite =
        *(uint32 *)(data_fd2_resource_effect_sheet_ptr + 6 +
                    (WARP_PORTAL_FIRST_SPRITE + WARP_PORTAL_FRAME_COUNT - 1) * 4) +
        data_fd2_resource_effect_sheet_ptr;
    circle_x = data_fd2_battle_cursor_screen_x * TILE_SIZE + 0xc;
    circle_y = data_fd2_battle_cursor_screen_y * TILE_SIZE + 0xf;

    if (new_pos_x == anim_tile_x && new_pos_y == anim_tile_y) {
        sfx_sample = 1;
    }
    fd2_play_sfx_with_handle(sfx_bank, sfx_sample, 1);

    palette_remap = fd2_animate_warp_light_rise((int)anim_tile_x, (int)anim_tile_y,
        (void *)snapshot, circle_x, circle_y, (int)portal_sprite);

    rt_char->pos_x = (uint8)new_pos_x;
    rt_char->pos_y = (uint8)new_pos_y;

    memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);
    fd2_render_filled_circle_band_anim(circle_x, circle_y, WARP_CIRCLE_RADIUS, 0,
        BATTLE_VIEW_HEIGHT, (uint8 *)palette_remap);

    /* Both copies start 6 pixel rows above the tile top (0x223CC, 0x223DC).
     * The work area start is written as (pointer + offset) + column so that
     * it is summed before the tile-row product, as at 0x2239D-0x223CA. */
    col_off = (anim_tile_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE;
    work_row = (anim_tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) +
        ((uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET) + col_off) -
        6 * WORK_AREA_PITCH;
    screen_row = col_off + (SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH) +
        (anim_tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * SCREEN_PITCH);
    row_count = TILE_SIZE;
    if (anim_tile_y == data_fd2_battle_view_window_origin_y) {
        row_count = TILE_SIZE - 6;
        work_row += 6 * WORK_AREA_PITCH;
        screen_row += 6 * SCREEN_PITCH;
    }

    for (i = 0; i < row_count; i++) {
        memmove((void *)screen_row, (void *)work_row, TILE_SIZE);
        screen_row += SCREEN_PITCH;
        work_row += WORK_AREA_PITCH;
        delay(10);
    }

    fd2_animate_warp_light_fade_out(anim_tile_x, anim_tile_y, snapshot,
        circle_x, circle_y, (uint32 *)portal_sprite, palette_remap);
    free((void *)snapshot);
    free((void *)sfx_bank);
}

/* ----------------------------------------------------------------
 * fd2_animate_warp_portal_open_at @ 0x22470  (1 caller)
 *
 * Opening animation of the warp portal at one battle map tile: the first step
 * of fd2_animate_warp_teleport_char, before the light rises (0x22348) and the
 * unit's position is changed (0x22359).
 *
 * Params (cdecl, 3 stack args; void return):
 *   tile_x    battle map tile the portal opens at; not checked against the
 *   tile_y    battle view window.
 *   snapshot  WORK_AREA_SIZE byte buffer laid out like the work area, holding
 *             the battle tile map without units; the caller allocates it.
 *
 * WARP_PORTAL_FRAME_COUNT frames, one BIOS tick wait each. Frame n restores
 * the work area from the snapshot, draws sprite WARP_PORTAL_FIRST_SPRITE + n
 * of the effect sheet at the tile, draws the living units over it and copies the
 * battle view to the screen. The sheet's sprite offset table starts at +6
 * with 4 bytes per sprite, so the 11 entries read are at +0x1CE..+0x1F6.
 * The caller reads the last one (+0x1F6, 0x222DE) again as the sprite that
 * fd2_animate_warp_light_rise draws at the tile.
 *
 * The sprite's top left pixel is one pixel row below the top of the tile
 * (0x224E9).
 * ---------------------------------------------------------------- */
void fd2_animate_warp_portal_open_at(uint32 tile_x, uint32 tile_y,
                                     uint32 snapshot)
{
    int frame;
    int sprite_idx;
    uint32 portal_sprite;
    uint32 sprite_dst;

    for (frame = 0; frame < WARP_PORTAL_FRAME_COUNT; frame++) {
        /* The index is a statement of its own: written inside the subscript,
         * the 0x72 is folded into the displacement (0x22489-0x22492). */
        sprite_idx = frame + WARP_PORTAL_FIRST_SPRITE;
        portal_sprite =
            *(uint32 *)(data_fd2_resource_effect_sheet_ptr + 6 + sprite_idx * 4) +
            data_fd2_resource_effect_sheet_ptr;

        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);

        /* Column, view origin, row, then the one-row shift: the order of the
         * sums at 0x224AF-0x224E9. */
        sprite_dst = (tile_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE +
            ((uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET) +
            (tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) +
            WORK_AREA_PITCH;
        fd2_blit_sprite_with_decoded_pixels(sprite_dst, portal_sprite, WORK_AREA_PITCH);
        fd2_composite_all_chars_overlay();
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_warp_light_rise @ 0x22547  (1 caller)
 *
 * Light column of the warp, the second step of fd2_animate_warp_teleport_char:
 * right after the portal has opened, a column of recoloured pixels grows from
 * the circle up to the top of the battle view and brightens toward white. The
 * caller changes the unit's position after it returns.
 *
 * Params (cdecl, 6 stack args):
 *   tile_x         battle map tile of the portal; not checked against the
 *   tile_y         battle view window.
 *   snapshot       WORK_AREA_SIZE byte buffer laid out like the work area,
 *                  holding the battle tile map without units; the caller
 *                  allocates it. This function draws portal_sprite into it.
 *   circle_x       centre of the circle in battle view pixels.
 *   circle_y
 *   portal_sprite  address of the sprite drawn at the tile: the last frame of
 *                  the portal opening animation.
 * Returns the address of the palette remap table of the last frame (table 0);
 * the caller redraws the circle with it.
 *
 * portal_sprite is drawn into the snapshot itself, one pixel row below the
 * top of the tile (0x22594), so the open portal stays in every frame, and in
 * what the caller draws from the snapshot afterwards.
 *
 * WARP_LIGHT_RISE_LAST_FRAME + 1 (6) frames, frame_iter from 5 down to 0,
 * 10 ms wait each. Each frame restores the work area from the snapshot, lets
 * fd2_render_filled_circle_band_anim recolour the circle and the band above it
 * (it also draws the living units), and copies the battle view to the screen.
 * frame_iter selects two things:
 *   - the palette remap table: 5 down to 0, each brighter than the one before
 *     (enum palette_remap_ramp describes the table resource);
 *   - the first row recoloured, (circle_y / 5) * frame_iter with a signed
 *     division (0x225DD-0x225EB): at or up to 4 rows above circle_y in the
 *     first frame, row 0 in the last. The radius does not change.
 * Two waits of one BIOS tick follow the last frame.
 *
 * The original has no RET: 0x22651 jumps to the end of
 * fd2_roll_stat_gain_and_show_message (0x1E5B9: MOV EAX,EDI / POP
 * EBP,EDI,ESI,EBX / RET); a compiler tail merge, written here as a plain
 * return.
 * ---------------------------------------------------------------- */
int fd2_animate_warp_light_rise(int tile_x, int tile_y, void *snapshot,
                                uint32 circle_x, uint32 circle_y,
                                int portal_sprite)
{
    uint32 sprite_dst;
    int frame_iter;
    uint32 palette_remap;

    /* Column, view origin, row, then the one-row shift: the order of the
     * sums at 0x2255D-0x22594. */
    sprite_dst = (tile_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE +
        ((uint32)snapshot + WORK_AREA_VIEW_OFFSET) +
        (tile_y - data_fd2_battle_view_window_origin_y) * (TILE_SIZE * WORK_AREA_PITCH) +
        WORK_AREA_PITCH;
    fd2_blit_sprite_with_decoded_pixels(sprite_dst, portal_sprite, WORK_AREA_PITCH);

    for (frame_iter = WARP_LIGHT_RISE_LAST_FRAME; frame_iter >= 0; frame_iter--) {
        palette_remap =
            *(uint32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame_iter * 4) +
            data_fd2_graphics_palette_remap_tables_base;

        memmove((void *)data_fd2_graphics_work_area_ptr, snapshot, WORK_AREA_SIZE);

        /* The start row is computed inside the argument list, after the last
         * two arguments are pushed (0x225D7-0x225EE). */
        fd2_render_filled_circle_band_anim(circle_x, circle_y, WARP_CIRCLE_RADIUS,
            ((int)circle_y / WARP_LIGHT_RISE_LAST_FRAME) * frame_iter,
            BATTLE_VIEW_HEIGHT, (uint8 *)palette_remap);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(10);
    }

    fd2_wait_n_bios_ticks(1);
    fd2_wait_n_bios_ticks(1);
    return (int)palette_remap;
}

/* ----------------------------------------------------------------
 * fd2_animate_warp_light_fade_out @ 0x22656  (1 caller)
 *
 * Last step of fd2_animate_warp_teleport_char: the light over the warp tile
 * fades out. It is played after the unit's position has been changed, both
 * where the unit leaves and where it arrives.
 *
 * Params (cdecl, 7 stack args; void return):
 *   anim_tile_x    battle map tile of the animation; not read.
 *   anim_tile_y
 *   snapshot       WORK_AREA_SIZE byte buffer laid out like the work area,
 *                  holding the background to restore; the caller allocates it.
 *   circle_x       centre of the light circle, in battle view pixels.
 *   circle_y
 *   portal_sprite  last sprite of the portal animation; not read.
 *   palette_remap  remap table of the previous step; not read.
 *
 * 10 frames, one BIOS tick wait each. Frame n restores the work area from
 * the snapshot, lets fd2_render_filled_circle_band_anim draw the living units
 * and recolour the light with palette remap table n (enum
 * palette_remap_ramp), and copies the battle view to the screen. The lit area
 * is the same in every frame: a circle of radius WARP_CIRCLE_RADIUS and the
 * band above it up to row 0 of the view. Only the table changes; tables 0..9
 * brighten less and less, so the light fades.
 * ---------------------------------------------------------------- */
void fd2_animate_warp_light_fade_out(uint32 anim_tile_x, uint32 anim_tile_y,
                                     uint32 snapshot, uint32 circle_x, uint32 circle_y,
                                     uint32 *portal_sprite, int palette_remap)
{
    /* Copies of two parameters, in this order: the original loads snapshot
     * into EDI and circle_y into EBP at the entry (0x22664, 0x22668) and
     * reads circle_x from the stack in every frame (0x2269D). */
    uint32 background = snapshot;
    uint32 center_y = circle_y;
    int frame;
    uint32 frame_remap;

    for (frame = 0; frame < 10; frame++) {
        /* Remap table `frame`; the table base is the right operand (0x22670-0x2267C). */
        frame_remap = *(uint32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame * 4) +
            data_fd2_graphics_palette_remap_tables_base;
        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)background, WORK_AREA_SIZE);
        fd2_render_filled_circle_band_anim(circle_x, center_y, WARP_CIRCLE_RADIUS, 0,
                                           BATTLE_VIEW_HEIGHT, (uint8 *)frame_remap);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }
}

/* ----------------------------------------------------------------
 * fd2_cast_screen_wide_spell_with_fade @ 0x24618  (6 callers, 8 call sites)
 *
 * Column of light that widens over the battle view, followed by a fade to
 * white. A chapter cutscene effect: despite the name no spell handler plays
 * it. Callers: fd2_chapter_22_end, fd2_chapter_27_end, fd2_chapter_30_end,
 * fd2_chapter_23_init, fd2_chapter_27_init (three times) and
 * fd2_chapter_28_init.
 *
 * Params (cdecl, 4 stack args; void return):
 *   epicenter_tile_x  cell of the battle view the light stands on, in tiles
 *   epicenter_tile_y  from the top left of the view, not a map tile: the
 *                     callers pass the cursor's view cell, some plus an
 *                     offset. Not checked.
 *   radius            radius of the circle in the first frame, in pixel rows
 *                     (starting_radius in the prototype). The parameter
 *                     itself grows from frame to frame: a local copy swaps
 *                     the stack slots of circle_x and circle_y (0x2463A,
 *                     0x24646).
 *   radius_increment  added to radius after every frame.
 * The callers pass 10 and 8, 10 and 10, or 2 and 2.
 *
 * Flow:
 *   - load the spell SFX bank, compose the battle tile map without units
 *     into a new snapshot buffer laid out like the work area, and play
 *     sample 0xB of the bank once;
 *   - 9 frames, 5 ms wait each: restore the work area from the snapshot, let
 *     fd2_render_filled_circle_band_anim recolour the circle and the band
 *     above it up to row 0 of the view (it also draws the living units), and
 *     copy the battle view to the screen. The palette remap table goes from
 *     9 down to 1, each brighter than the one before (enum
 *     palette_remap_ramp);
 *   - free the snapshot and wait 500 ms;
 *   - 32 steps, 4 ms wait each: write the whole palette with 0, 2, ... 0x3E
 *     added to every colour component;
 *   - load the SFX bank again.
 *
 * On return the VGA palette is still nearly white; the caller restores it or
 * goes on from white. Neither load frees the bank loaded before it (see
 * fd2_load_spell_sfx_bank), so the first bank is lost here and
 * the second at the next load. The result
 * of malloc is not checked.
 *
 * The original has no RET: 0x2474F jumps to 0x10B46 (ADD ESP,8 / POP
 * EBP,EDI,ESI,EBX / RET), an ending shared with other functions; a compiler
 * tail merge, written here as a plain return.
 * ---------------------------------------------------------------- */
void fd2_cast_screen_wide_spell_with_fade(uint32 epicenter_tile_x,
                                          uint32 epicenter_tile_y,
                                          uint32 radius, int radius_increment)
{
    int circle_x;
    int circle_y;
    uint32 snapshot;
    uint32 palette_remap;
    int frame_iter;
    int brightness_add;

    fd2_load_spell_sfx_bank();

    /* Circle centre in battle view pixels: the middle column of the cell, 4
     * rows below its middle. */
    circle_x = epicenter_tile_x * TILE_SIZE + 0xC;
    circle_y = epicenter_tile_y * TILE_SIZE + 0x10;

    snapshot = (uint32)malloc(WORK_AREA_SIZE);
    fd2_composite_battle_tile_map(snapshot + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                                  BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_spell_sfx_bank_buf_ptr, 0xb, 1);

    for (frame_iter = 9; frame_iter > 0; frame_iter--) {
        /* Remap table `frame_iter`; the table base is the right operand
         * (0x24694-0x246A0). */
        palette_remap =
            *(uint32 *)(data_fd2_graphics_palette_remap_tables_base + 6 + frame_iter * 4) +
            data_fd2_graphics_palette_remap_tables_base;

        memmove((void *)data_fd2_graphics_work_area_ptr, (void *)snapshot, WORK_AREA_SIZE);
        fd2_render_filled_circle_band_anim(circle_x, circle_y, radius, 0,
                                           BATTLE_VIEW_HEIGHT, (uint8 *)palette_remap);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                           (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                           BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        radius += radius_increment;
        delay(5);
    }

    free((void *)snapshot);
    delay(500);

    for (brightness_add = 0; brightness_add < VGA_DAC_LEVEL_COUNT; brightness_add += 2) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, brightness_add);
        delay(4);
    }

    fd2_load_spell_sfx_bank();
}

/* ----------------------------------------------------------------
 * fd2_execute_special_attack_skill @ 0x276ec  (1 caller)
 *
 * Special attack cinematic and damage of the weapon techniques: spell id
 * 0x18 (破龍擊), 0x1C (淒煌斬), 0x1D (熾炎刀) and any other id, which uses
 * the default multiplier (the sole caller, fd2_play_spell_cast_sequence,
 * also sends 0x1E 音速刃 and 0x1F here).
 *
 * caster_idx and the n_targets entries of target_idx_buf are
 * data_fd2_battle_runtime_char_array_ptr indices. Cdecl, caller cleans the
 * four stack arguments; no return value.
 *
 * Damage. base_damage = (int16)caster.ap * multiplier / 10 (signed),
 * multiplier in tenths: SPECIAL_ATTACK_MULTIPLIER_* of spell_id. For each
 * target fd2_apply_damage_and_award_xp gets base_damage - (int16)target.dp;
 * its result, clamped to the target's HP before the call (signed compare),
 * is applied_damage. HP is then put back to its value before the call and
 * dropped again during the hit animation: at the n-th impact pose of the
 * caster's cast sheet HP becomes hp_before - n * applied_damage / steps
 * (signed division, low 16 bits stored), steps being 8 for 0x1C and 1
 * otherwise. The final HP equals hp_before - applied_damage only when the
 * sheet holds exactly that many impact poses; with none the HP stays at
 * hp_before.
 *
 * Flow:
 *   - frees the map sprite cache, the work area and the battle tile sheet;
 *   - reads the caster's tile: its cinematic_terrain selects the caster
 *     background (BG.DAT) and the terrain platform (TAI.DAT) that is drawn
 *     under the unit on the right side of the screen;
 *     fd2_resolve_terrain_for_aoe_targets selects the target background
 *     (BG.DAT); the three special cinematic layers BG.DAT 0..2 are loaded
 *     into data_fd2_battle_special_cinematic_bg_layers;
 *   - allocates a screen-sized buffer (screen_buf) and a composite area
 *     (COMPOSITE_AREA_SIZE, pitch COMPOSITE_AREA_PITCH); paints the
 *     caster's mini status panel
 *     (fd2_render_mini_char_status_panel_by_team) into screen_buf and the
 *     caster background at (0, 0x32); for 0x1C the target background
 *     instead, followed by the first target's panel;
 *   - loads the caster's idle and cast pose sheets (FIGANI.DAT form_id * 3
 *     + FIGANI_SHEET_IDLE / FIGANI_SHEET_CAST), the SFX bank of the cast
 *     sheet, and each target's idle sheet; fades to black;
 *   - plays fd2_play_char_intro_slide_in_anim: the caster slides in, with
 *     the first target on the other side for 0x1C only (skip_other_unit is
 *     1 for the other spells); then fd2_play_figani_animation_loop with the
 *     first target;
 *   - per target: copies the screen into the right half of the composite
 *     area, scrolls to the target in front of its background
 *     (fd2_animate_bg_scroll_right_transition, not for 0x1C), rewinds the
 *     target pose sheet and resolves the damage; then plays the caster's
 *     cast poses from first_part_frame_count to frame_count - 1. A pose
 *     starts its SFX; an impact pose starts a 6-step horizontal shake, has
 *     the next target pose drawn once as a HIT_FLASH_SILHOUETTE_COLOR
 *     silhouette, lowers the HP and repaints the target's status panel in
 *     screen_buf. Each pose is held for hold_count BIOS ticks; each tick
 *     copies screen_buf into the composite area, steps the target's pose
 *     animation (shifted left by shake_x[shake_step], local array whose
 *     initial value is the 6 bytes at 0x52549), draws the caster
 *     pose over it and copies the result to the screen;
 *   - frees everything, stops the sample of the SFX bank and frees it,
 *     reallocates the work area, reloads the battle tile sheet and the
 *     map sprite cache, waits 6 ticks, fades to black, clears the screen,
 *     composes the battle frame and fades in.
 *
 * Original quirks kept:
 *   - target_sheets has SPECIAL_ATTACK_FIGANI_SLOT_COUNT entries; n_targets
 *     is not checked against it.
 *   - The caster background buffer is freed twice (0x27E80 and 0x27EAD).
 *   - fd2_play_sfx_with_handle(bank, SFX_STOP, 1) is called before the
 *     bank pointer is tested for 0 (0x27F22-0x27F3B).
 *   - base_damage minus the target's DP is not checked for a negative value
 *     (0x27C31-0x27C35): the technique then heals the target and gives negative EXP.
 * ---------------------------------------------------------------- */
void fd2_execute_special_attack_skill(uint32 caster_idx, uint32 spell_id,
                                      int n_targets, uint8 *target_idx_buf)
{
    uint8 shake_step;
    uint8 hits;
    uint8 damage_steps;
    uint32 target_sheets[SPECIAL_ATTACK_FIGANI_SLOT_COUNT];
    tile_info caster_tile;
    /* The four pointers that are handed to fd2_load_dat_resource as the
     * previous buffer start at 0 (0x27707-0x27728). */
    uint32 platform = 0;
    uint32 target_bg = 0;
    anim_sheet *cast_sheet = 0;
    uint32 caster_idle_sheet = 0;
    /* Horizontal shake offset of the target, indexed by shake_step (5 down
     * to 0). The original copies the 6-byte initial value from 0x52549 into
     * the frame at function entry (0x27733-0x27740 MOVSD/MOVSW; the copy
     * takes 8 bytes of the frame) and reads only the copy (0x27DCC). The
     * values are the same as the horizontal hit shake offsets of
     * fd2_execute_combat_hit_cinematic (int32 there, initial value at
     * 0x5255F). */
    uint8 shake_x[6] = { 0, 4, 9, 14, 18, 14 };
    uint32 palette_op;
    uint32 caster_bg;
    int32 base_damage;
    int32 applied_damage;
    int32 hp_before;
    runtime_char *unit;
    uint32 composite;
    uint32 screen_buf;
    int i;
    int frame_idx;
    uint32 terrain;
    uint32 bg_id;
    uint32 sheet_id;
    int target_idx;
    anim_frame *frame;
    int tick;

    shake_step = 0;
    palette_op = RLE_PALETTE_OP_PASSTHROUGH;

    free((void *)data_fd2_map_sprite_cache);
    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;

    for (i = 0; i < (int)SPECIAL_ATTACK_FIGANI_SLOT_COUNT; i++) {
        target_sheets[i] = 0;
    }

    /* The multiplier lives in the loop counter i: the original stores it in
     * the counter's frame slot and multiplies from there (0x277BF-0x277FA,
     * 0x27822). */
    if (spell_id == SPELL_DRAGON_BREAKER) {
        i = SPECIAL_ATTACK_MULTIPLIER_DRAGON_BREAKER;
    } else if (spell_id == SPELL_BLEAK_RADIANCE_SLASH) {
        i = SPECIAL_ATTACK_MULTIPLIER_BLEAK_RADIANCE_SLASH;
    } else if (spell_id == SPELL_BLAZING_BLADE) {
        i = SPECIAL_ATTACK_MULTIPLIER_BLAZING_BLADE;
    } else {
        i = SPECIAL_ATTACK_MULTIPLIER_DEFAULT;
    }

    unit = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    base_damage = (int32)(int16)unit->ap * i / 10;

    fd2_read_tile_attribute_at_pos((uint32)unit->pos_x, (uint32)unit->pos_y, &caster_tile);
    bg_id = caster_tile.attr.cinematic_terrain;
    terrain = fd2_resolve_terrain_for_aoe_targets(n_targets, target_idx_buf);

    /* The original passes target_bg (still 0) as the previous buffer of the
     * caster background (0x2787F). */
    caster_bg = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_bg_dat,
                                      target_bg, bg_id);
    platform = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_tai_dat,
                                     platform, bg_id);
    target_bg = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_bg_dat,
                                      target_bg, terrain);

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

    screen_buf = (uint32)malloc(SCREEN_SIZE);
    composite = (uint32)malloc(COMPOSITE_AREA_SIZE);
    memset((void *)screen_buf, 0, SCREEN_SIZE);
    fd2_render_mini_char_status_panel_by_team(screen_buf, caster_idx);
    if (spell_id != SPELL_BLEAK_RADIANCE_SLASH) {
        fd2_rle_blit_sprite(caster_bg, 0, 0x32, screen_buf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    } else {
        fd2_rle_blit_sprite(target_bg, 0, 0x32, screen_buf, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_render_mini_char_status_panel_by_team(screen_buf, (uint32)target_idx_buf[0]);
    }

    sheet_id = (uint32)data_fd2_battle_runtime_char_array_ptr[caster_idx].form_id
               * FIGANI_SHEETS_PER_FORM;
    caster_idle_sheet = fd2_load_dat_resource((uint32)data_fd2_string_resource_filename_figani_dat,
                                              caster_idle_sheet, sheet_id);
    cast_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, (uint32)cast_sheet,
        sheet_id + FIGANI_SHEET_CAST);
    data_fd2_audio_figani_sfx_bank_buf_ptr = fd2_load_figani_sfx_bank(cast_sheet);

    fd2_play_palette_fade_to_black();

    for (i = 0; i < n_targets; i++) {
        target_sheets[i] = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat, target_sheets[i],
            (uint32)data_fd2_battle_runtime_char_array_ptr[target_idx_buf[i]].form_id
                * FIGANI_SHEETS_PER_FORM);
    }

    /* The skip_other_unit flag is stored in i as well (0x27AB1). */
    i = spell_id != SPELL_BLEAK_RADIANCE_SLASH;
    fd2_play_char_intro_slide_in_anim(caster_idx, i, caster_idle_sheet, target_sheets[0],
                                      composite, screen_buf, platform);
    fd2_play_figani_animation_loop(caster_idx, spell_id, cast_sheet, (anim_sheet *)target_sheets[0],
                                   composite, screen_buf, caster_bg, platform);

    for (i = 0; i < n_targets; i++) {
        memset((void *)composite, 0, COMPOSITE_AREA_SIZE);
        fd2_blit_rectangle(composite + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, SCREEN_BASE, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        if (spell_id != SPELL_BLEAK_RADIANCE_SLASH) {
            fd2_animate_bg_scroll_right_transition((uint32)target_idx_buf[i], target_sheets[i],
                                                   screen_buf, composite, target_bg);
        }
        fd2_step_figani_pose_animation((anim_sheet *)target_sheets[i], FIGANI_POSE_ANIM_REWIND,
                                       composite, SCREEN_PITCH);

        /* target_idx is kept in a register and pushed again (0x27BF8,
         * 0x27C34). */
        target_idx = target_idx_buf[i];
        unit = &data_fd2_battle_runtime_char_array_ptr[target_idx];
        hp_before = (int16)unit->hp_current;
        applied_damage = fd2_apply_damage_and_award_xp((uint32)target_idx,
                                                       base_damage - (int16)unit->dp);
        if (applied_damage > hp_before) {
            applied_damage = hp_before;
        }
        unit->hp_current = (uint16)hp_before;

        if (spell_id != SPELL_BLEAK_RADIANCE_SLASH) {
            damage_steps = SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT;
        } else {
            damage_steps = SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH;
        }
        hits = 0;

        for (frame_idx = cast_sheet->first_part_frame_count; frame_idx < cast_sheet->frame_count;
             frame_idx++) {
            frame = (anim_frame *)((uint8 *)cast_sheet + cast_sheet->frame_offsets[frame_idx]);
            if (frame->sfx_index) {
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr,
                                         frame->sfx_index, 1);
            }
            if (frame->kind == ANIM_FRAME_KIND_IMPACT) {
                shake_step = 5;                 /* last index of shake_x */
                palette_op = HIT_FLASH_SILHOUETTE_COLOR;
                hits++;
                unit->hp_current = (uint16)(hp_before - hits * applied_damage / damage_steps);
                fd2_render_mini_char_status_panel_by_team(screen_buf, (uint32)target_idx_buf[i]);
            }
            /* The destination composite + SCREEN_WIDTH (right half of the
             * composite area) is written out in each call: the original
             * computes it after pushing the arguments to its right and
             * reuses the register (0x27DA9-0x27DB6, 0x27DFA, 0x27E20). */
            for (tick = 0; tick < frame->hold_count; tick++) {
                fd2_blit_rectangle(composite + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, screen_buf,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                fd2_step_figani_pose_animation((anim_sheet *)target_sheets[i], palette_op,
                                               composite + SCREEN_WIDTH - shake_x[shake_step],
                                               COMPOSITE_AREA_PITCH);
                fd2_blit_indexed_sprite((uint32)cast_sheet, frame_idx, composite + SCREEN_WIDTH,
                                        COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite + SCREEN_WIDTH,
                                   COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                fd2_wait_n_bios_ticks(1);
                if (shake_step != 0) {
                    shake_step--;
                }
                palette_op = RLE_PALETTE_OP_PASSTHROUGH;
            }
        }
    }

    for (i = 0; i < n_targets; i++) {
        free((void *)target_sheets[i]);
    }
    free((void *)caster_bg);
    free((void *)target_bg);
    free((void *)platform);
    free((void *)caster_bg);            /* again: the original frees it twice */
    free((void *)screen_buf);
    free((void *)composite);
    free(data_fd2_battle_special_cinematic_bg_layers[0]);
    free(data_fd2_battle_special_cinematic_bg_layers[1]);
    free(data_fd2_battle_special_cinematic_bg_layers[2]);
    free((void *)caster_idle_sheet);
    free(cast_sheet);

    fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr, SFX_STOP, 1);
    if (data_fd2_audio_figani_sfx_bank_buf_ptr != 0) {
        free(data_fd2_audio_figani_sfx_bank_buf_ptr);
    }

    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    /* The tile set id is stored in i as well (0x27F65). */
    i = data_fd2_chapter_battle_setup_ptr->tile_set_id;
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr, i * 2);
    fd2_restore_map_sprite_cache_from_tmp();
    fd2_wait_n_bios_ticks(6);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_composite_battle_frame(1);
    fd2_play_palette_fade_in();
}

/* ----------------------------------------------------------------
 * fd2_execute_summon_spell_cast @ 0x27fc9  (1 caller)
 *
 * Cinematic and effect of the four summon spells: SPELL_SERAPH (熾天使),
 * SPELL_SYLPH (風妖精), SPELL_DESTROYER (破壞神) and SPELL_DARK_WRAITH
 * (暗邪鬼). The caller (fd2_play_spell_cast_sequence, 0x2A7B3-0x2A7D3)
 * calls it for every spell_id from 0x20 up.
 *
 *   caster_idx       runtime_char index of the caster.
 *   spell_id         the summon spell, 0x20..0x23; spell_id - SPELL_SERAPH
 *                    indexes the four per-summon tables below.
 *   n_targets        number of targets (signed bound of the 風妖精 loop).
 *   target_id_array  address of the byte array of target runtime_char
 *                    indices.
 *
 * Per-summon tables, local 4-byte arrays initialised from read-only data
 * (one dword move each, 0x27FDA-0x27FFA):
 *   palette_r, palette_g, palette_b  target colour of the palette blends;
 *   sfx_bank_index                   FDOTHER.DAT resource of the summon's
 *                                    SFX bank (0x5B..0x5E).
 *
 * Buffers:
 *   platform, bg_image   TAI.DAT terrain platform under the unit on the
 *                        right, and BG.DAT picture; both picked by the
 *                        cinematic_terrain byte of the caster's tile;
 *   idle_sheet,          FIGANI.DAT sheets FIGANI_SHEET_IDLE and
 *   attack_sheet         FIGANI_SHEET_ATTACK of the caster's form;
 *   summon_sheet         FDOTHER.DAT resource
 *                        spell_id + FDOTHER_SUMMON_SPRITE_SPELL_BIAS;
 *   background           SCREEN_SIZE buffer: bg_image drawn at row 0x32
 *                        and the caster's mini status panel; the callees
 *                        of step 2 add the platform to it;
 *   composite            COMPOSITE_AREA_SIZE buffer; the slide phases use
 *                        it as the 640-wide composite area, the summon
 *                        phases only its first SCREEN_SIZE bytes as a
 *                        320-wide screen copy.
 * platform, bg_image and idle_sheet each sit in two frame slots in the
 * original (0x28062/0x28069, 0x2807D/0x28084, 0x280F8/0x280FF): one for
 * the drawing calls, one for free. The compiler makes both copies from
 * the one variable.
 *
 * Sequence:
 *   1. Frees the battle work area and tile sheet, draws the background
 *      with the caster's status panel, fades to black, loads the sheets
 *      and the SFX bank.
 *   2. The caster slides in alone while the picture brightens
 *      (fd2_play_char_intro_slide_in_anim, 0x2816D), then the attack-sheet
 *      pose loop, then 6 ticks.
 *   3. Idle sheet frame 0 slides out to the right: 8 frames of 1 tick,
 *      frame * 0x14 pixels from its place (0x281C4, 0x28204).
 *   4. Summon sheet frame 0 slides in from the right: 9 frames of 1 tick,
 *      frame * 0x1E pixels from its place, frame 8 down to 0 (0x28236,
 *      0x28273).
 *   5. 風妖精 and 破壞神 draw summon frame 0 into the background.
 *   6. Summon frames 1 .. frame_count-1 over the background, 2 ticks each;
 *      SFX hooks: 破壞神 frame 2 and 風妖精 frame 6 play sample 1,
 *      暗邪鬼 and 熾天使 frame 1 play sample 2 of the summon's SFX bank.
 *   7. 熾天使 and 暗邪鬼 only: 11 strobe frames alternating the last two
 *      summon frames, sample 1 on even frames, the palette blended toward
 *      the summon colour by PALETTE_BLEND_FULL - 4 * frame after each.
 *   8. Frees the cinematic buffers, reallocates the work area, reloads the
 *      battle tile sheet, sets the whole palette to the summon colour,
 *      clears the screen, redraws the battle view and blends the palette
 *      back over PALETTE_BLEND_FULL + 1 steps (delay 6 each); stops and
 *      frees the SFX bank.
 *   9. Effect, after emptying the effect queue and loading the status SFX:
 *      熾天使 - fd2_apply_attack_spell_damage with SPELL_SERAPH;
 *      風妖精 - clears the poison, paralysis and silence counters of every
 *               target, then a group HP recovery with base
 *               SUMMON_SYLPH_HEAL_BASE;
 *      破壞神 - AP, DP and speed boost, emptying the queue between them;
 *      暗邪鬼 - inflicts poison (SPELL_POISON_STRIKE), silence
 *               (SPELL_SILENCE) and paralysis (SPELL_PARALYZE); the 5th
 *               argument is the byte offset of the status counter in
 *               runtime_char, emptying the queue between them.
 *
 * data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr is cleared before the bank
 * is loaded (0x28133) and keeps pointing at the freed bank afterwards
 * (0x28568).
 * ---------------------------------------------------------------- */
void fd2_execute_summon_spell_cast(uint32 caster_idx, uint32 spell_id,
                                   uint32 n_targets, int target_id_array)
{
    uint8 palette_r[4]      = { 0x3F, 0x33, 0x35, 0x35 };
    uint8 palette_g[4]      = { 0x3F, 0x39, 0x00, 0x3A };
    uint8 palette_b[4]      = { 0x3F, 0x3F, 0x00, 0x09 };
    uint8 sfx_bank_index[4] = { 0x5B, 0x5C, 0x5D, 0x5E };
    runtime_char *caster;
    tile_info tile;
    uint8 terrain;
    uint32 platform;
    uint32 bg_image;
    uint32 background;
    uint32 composite;
    anim_sheet *idle_sheet;
    anim_sheet *attack_sheet;
    anim_sheet *summon_sheet;
    uint32 sheet_idx;
    uint8 summon_idx;
    int frame;
    int target;
    runtime_char *target_char;

    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;

    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];
    fd2_read_tile_attribute_at_pos((uint32)caster->pos_x,
        (uint32)caster->pos_y, &tile);
    terrain = tile.attr.cinematic_terrain;

    platform = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_tai_dat, 0,
        (uint32)terrain);
    bg_image = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_bg_dat, 0,
        (uint32)terrain);

    background = (uint32)malloc(SCREEN_SIZE);
    composite = (uint32)malloc(COMPOSITE_AREA_SIZE);
    memset((void *)background, 0, SCREEN_SIZE);
    fd2_rle_blit_sprite(bg_image, 0, 0x32, background, SCREEN_PITCH,
        RLE_PALETTE_OP_PASSTHROUGH);
    fd2_render_mini_char_status_panel_by_team(background, caster_idx);
    fd2_play_palette_fade_to_black();

    sheet_idx = (uint32)caster->form_id * FIGANI_SHEETS_PER_FORM;
    idle_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        sheet_idx);
    attack_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        sheet_idx + FIGANI_SHEET_ATTACK);
    summon_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
        spell_id + FDOTHER_SUMMON_SPRITE_SPELL_BIAS);
    data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr = 0;
    data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
        (uint32)sfx_bank_index[spell_id - SPELL_SERAPH]);

    fd2_play_char_intro_slide_in_anim(caster_idx, 1, (uint32)idle_sheet, 0,
        composite, background, platform);
    fd2_play_figani_animation_loop(caster_idx, spell_id, attack_sheet,
        attack_sheet, composite, background, bg_image, platform);
    fd2_wait_n_bios_ticks(6);

    /* Idle sheet slides out to the right. */
    for (frame = 0; frame < 8; frame++) {
        fd2_blit_rectangle(composite, COMPOSITE_AREA_PITCH, background,
            SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite((uint32)idle_sheet, 0,
            frame * 0x14 + composite, COMPOSITE_AREA_PITCH,
            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite,
            COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* Summon frame 0 slides in from the right. */
    for (frame = 8; frame >= 0; frame--) {
        fd2_blit_rectangle(composite, COMPOSITE_AREA_PITCH, background,
            SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite((uint32)summon_sheet, 0,
            frame * 0x1e + composite, COMPOSITE_AREA_PITCH,
            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite,
            COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    if (spell_id == SPELL_SYLPH || spell_id == SPELL_DESTROYER) {
        fd2_blit_indexed_sprite((uint32)summon_sheet, 0, background,
            SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    }

    /* Summon animation; composite is used as a 320-wide screen copy. */
    for (frame = 1; frame < summon_sheet->frame_count; frame++) {
        memmove((void *)composite, (void *)background, SCREEN_SIZE);
        fd2_blit_indexed_sprite((uint32)summon_sheet, frame, composite,
            SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite,
            SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        if (spell_id == SPELL_DESTROYER && frame == 2) {
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, 1, 1);
        } else if (spell_id == SPELL_DARK_WRAITH && frame == 1) {
            fd2_play_sfx_sample_from_bank(
                (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, 2,
                frame);
        } else if (spell_id == SPELL_SYLPH && frame == 6) {
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, 1, 1);
        } else if (spell_id == SPELL_SERAPH && frame == 1) {
            fd2_play_sfx_sample_from_bank(
                (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, 2,
                frame);
        }
        fd2_wait_n_bios_ticks(2);
    }

    summon_idx = (uint8)(spell_id - SPELL_SERAPH);

    /* Strobe between the last two summon frames. The bound is written
       <= 10 and the blend PALETTE_BLEND_FULL - frame * 4 as in the
       original (0x2841C, 0x28404). */
    if (spell_id == SPELL_SERAPH || spell_id == SPELL_DARK_WRAITH) {
        for (frame = 0; frame <= 10; frame++) {
            if (frame % 2 == 0) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr,
                    1, 1);
            }
            memmove((void *)composite, (void *)background, SCREEN_SIZE);
            fd2_blit_indexed_sprite((uint32)summon_sheet,
                (frame & 1) + (summon_sheet->frame_count - 2),
                composite, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, composite,
                SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_wait_n_bios_ticks(2);
            fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX,
                PALETTE_BLEND_FULL - frame * 4,
                (uint32)palette_r[summon_idx],
                (uint32)palette_g[summon_idx],
                (uint32)palette_b[summon_idx]);
        }
    }

    free((void *)summon_sheet);
    free((void *)bg_image);
    free((void *)platform);
    free((void *)background);
    free((void *)composite);
    free((void *)idle_sheet);
    free((void *)attack_sheet);

    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr,
        (uint32)data_fd2_chapter_battle_setup_ptr->tile_set_id * 2);

    fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX, 0,
        (uint32)palette_r[summon_idx],
        (uint32)palette_g[summon_idx],
        (uint32)palette_b[summon_idx]);
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_composite_battle_frame(1);

    /* Blend back to the base palette; the bound is written <= as in the
       original (0x2854B). */
    for (frame = 0; frame <= PALETTE_BLEND_FULL; frame++) {
        fd2_interpolate_palette_range_toward_color(0, VGA_DAC_LAST_INDEX,
            frame,
            (uint32)palette_r[summon_idx],
            (uint32)palette_g[summon_idx],
            (uint32)palette_b[summon_idx]);
        delay(6);
    }

    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr, SFX_STOP, 1);
    free((void *)data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr);

    data_fd2_battle_floating_damage_queue_count = 0;
    fd2_load_spell_sfx_bank();

    if (spell_id == SPELL_SERAPH) {
        fd2_apply_attack_spell_damage(caster_idx, n_targets,
            (uint32)target_id_array, SPELL_SERAPH);
    } else if (spell_id == SPELL_SYLPH) {
        for (target = 0; target < (int)n_targets; target++) {
            /* Clears status_turns[STATUS_POISON .. STATUS_SLOT_COUNT - 1].
               The record address goes through target_char so that it is
               computed before the memset arguments are pushed, as in the
               original (0x285AC-0x285C9). */
            target_char = &data_fd2_battle_runtime_char_array_ptr[
                ((uint8 *)target_id_array)[target]];
            memset(&target_char->status_turns[STATUS_POISON], 0,
                STATUS_SLOT_COUNT - STATUS_POISON);
        }
        fd2_cast_group_hp_heal_spell(caster_idx, n_targets,
            (uint32)target_id_array, SUMMON_SYLPH_HEAL_BASE);
    } else if (spell_id == SPELL_DESTROYER) {
        fd2_cast_ap_boost_spell((int)caster_idx, (int)n_targets,
            (uint8 *)target_id_array);
        data_fd2_battle_floating_damage_queue_count = 0;
        fd2_cast_dp_boost_spell((int)caster_idx, (int)n_targets,
            (uint8 *)target_id_array);
        data_fd2_battle_floating_damage_queue_count = 0;
        fd2_cast_speed_boost_spell(caster_idx, n_targets,
            (uint32)target_id_array);
    } else if (spell_id == SPELL_DARK_WRAITH) {
        fd2_cast_status_inflict_spell(caster_idx, SPELL_POISON_STRIKE,
            n_targets, (uint32)target_id_array,
            offsetof(runtime_char, status_turns) + STATUS_POISON);
        data_fd2_battle_floating_damage_queue_count = 0;
        fd2_cast_status_inflict_spell(caster_idx, SPELL_SILENCE,
            n_targets, (uint32)target_id_array,
            offsetof(runtime_char, status_turns) + STATUS_SILENCE);
        data_fd2_battle_floating_damage_queue_count = 0;
        fd2_cast_status_inflict_spell(caster_idx, SPELL_PARALYZE,
            n_targets, (uint32)target_id_array,
            offsetof(runtime_char, status_turns) + STATUS_PARALYSIS);
    }

    fd2_stop_and_free_spell_sfx_bank();
}

/* data_fd2_graphics_work_area_ptr @ 0x53A49
 *
 * Work area the battle scene is composed in: WORK_AREA_SIZE bytes of pixels,
 * rows WORK_AREA_PITCH bytes apart. The battle view starts WORK_AREA_VIEW_OFFSET
 * bytes into it and is copied from there to the screen; the pixel shown at
 * screen (0,0) corresponds to WORK_AREA_SCREEN_OFFSET. The town menu composes its
 * screen here too (fd2_render_town_screen, 0x2CF98).
 *
 * Allocated by main at startup. The full-screen combat and spell cinematics free
 * it and allocate a new one when they end, so its address changes. Some routines
 * point it at another buffer while they draw (fd2_play_death_animation_and_mark_dead,
 * 碎岩術, 地震術 and 裂地術) or move it up by whole rows to draw a unit higher
 * (fd2_cutscene_event_trigger, fd2_animate_party_addition_with_appear_effect), and
 * put it back afterwards. */
uint8 *data_fd2_graphics_work_area_ptr;

/* data_fd2_battle_scene_tile_gfx_ptr @ 0x53A5D
 *
 * Points, at different times, at one of three buffers:
 *   - the tile sheet of the battle map, FDSHAP.DAT resource
 *     tile_set_id * FDSHAP_RESOURCES_PER_TILE_SET: a tile_sheet_header, then one
 *     int32 per tile, the offset from the start of the sheet to its 24x24 RLE
 *     stream;
 *   - the unpacked sheet returned by fd2_convert_battle_tiles_to_24px: the same
 *     header, then TILE_SIZE * TILE_SIZE bytes per tile. 碎岩術, 地震術, 裂地術
 *     and the tactical overview use it for a while, then free it and put the tile
 *     sheet back;
 *   - in the town menu, a WORK_AREA_SIZE buffer with the layout of the work area
 *     that holds the town picture (fd2_chapter_transition_menu, 0x2CD04-0x2CD79).
 *
 * The full-screen combat and spell cinematics free the tile sheet, set this to 0
 * and load the sheet again when they end. void * because the layout varies. */
void *data_fd2_battle_scene_tile_gfx_ptr;

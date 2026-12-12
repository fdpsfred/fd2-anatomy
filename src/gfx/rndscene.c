/*
 * rndscene.c — battle scene frame compositor / finalizer
 */

#include "fd2.h"
#include <stdlib.h>
#include <string.h>
/* __NO_MATH_OPS: math.h must not mark sqrt/sin/cos as compiler intrinsics.
   The original binary always calls the CRT functions (its linked-in IF@*
   intrinsic stubs have zero xrefs); the IF@D* helpers do their sign check
   via FTST/FSTSW/SAHF with ST(0) live across the call -- an x87 path the
   original never executes, and one that 86Box's dynarec mis-executes
   (sqrt returns 0.0 -> zero-count palette-remap runaway). */
#define __NO_MATH_OPS
#include <math.h>

/* ----------------------------------------------------------------
 * File-scope render state (zero-initialized at startup)
 * ---------------------------------------------------------------- */

/* @ 0x53A04 -- character-sprite paralysis shake-jitter toggle (value 0 or
 * 1). Read/written by fd2_paint_char_sprite_at_world_pos: when the BIOS tick
 * changes the value is flipped (^= 1, 0x12801), and when the painted char has
 * status_turns[STATUS_PARALYSIS] != 0 it is added onto blit_offset (a +0 or
 * +1 pixel shake, 0x128E7-0x128EF). The original reads it as a dword at
 * 0x128EF (ADD EBX,dword ptr [0x53A04]): it is a 4-byte integer there, and
 * the three bytes after this uint8 are its always-zero high bytes.
 * Zero-initialized at startup. Sibling of the tick latch below at 0x53A08. */
uint8 data_fd2_graphics_char_sprite_shake_jitter_bit;

/* @ 0x53A08 -- last BIOS tick (signed, sign-extended from the 16-bit
 * counter at 0x46C) that toggled the paralysis shake jitter bit. Read/
 * written by fd2_paint_char_sprite_at_world_pos to flip the jitter bit
 * at most once per tick. Accessed as a 32-bit dword: the writer does
 * MOVSX EAX,word[0x46C] then CMP EAX,[0x53A08] / MOV [0x53A08],EAX, so
 * it holds a sign-extended tick. Zero-initialized at startup. */
int32 data_fd2_graphics_char_sprite_paint_jitter_tick_latch;

/* @ 0x53C1F -- battle tile-map animation sub-counter (the "compose
 * state_b" frame index). Free-running 0..19 cycle that advances once
 * every 3 BIOS ticks; wraps at 0x14 (20). Used as a byte index into
 * data_fd2_graphics_tile_anim_palette_phase_lookup[20] to pick the
 * per-frame tile palette-remap phase. Accessed as a 32-bit dword:
 * fd2_composite_battle_tile_map does INC/CMP/MOV dword[0x53C1F] for the
 * free-running advance (or loads it from the forced-frame override),
 * and fd2_execute_ai_item_use resets it to 0 then drives it 1..8 for
 * the long-range item-cast burst animation. Zero-initialized at
 * startup (memory image is all zero; first free-running use is a
 * read-modify-write increment). Multi-writer (also written from
 * battle AI item-use path). */
uint32 data_fd2_battle_tile_map_anim_frame_counter;

/* @ 0x539FC -- background shimmer animation frame index (u32). Passed by
 * fd2_composite_battle_tile_map to fd2_blit_buffer_with_per_row_offset as the
 * starting per-row offset into the 16-entry shimmer table; incremented once
 * per tick and wrapped at 0x10 on the animated-background chapters (9, 0x18,
 * 0x19, 0x1C, 0x1D). Zero-initialized at startup. */
uint32 data_fd2_graphics_bg_animation_frame_idx;

/* @ 0x51A93 -- forced tile-animation frame override (u32). The default
 * sentinel 0xFFFFFFFF lets the tile-map palette-phase counter free-run; any
 * other value would be copied into data_fd2_battle_tile_map_anim_frame_counter
 * by fd2_composite_battle_tile_map to pin the tile palette phase. The shipped
 * binary only reads this (no writer), so it stays at the sentinel;
 * initialized to 0xFFFFFFFF. Not const although nothing writes it: the
 * original keeps it in the data object, where its compiler puts a scalar only
 * when it is not const. */
uint32 data_fd2_graphics_forced_tile_anim_frame = (uint32)TILE_ANIM_FRAME_NOT_FORCED;

/* ----------------------------------------------------------------
 * fd2_composite_battle_frame @ 0x11CAC (61 callers)
 *
 * Compose one frame of the battle view and show it. The view window
 * (BATTLE_VIEW_COLS x BATTLE_VIEW_ROWS tiles, BATTLE_VIEW_WIDTH x
 * BATTLE_VIEW_HEIGHT pixels) is drawn into the work area at
 * WORK_AREA_VIEW_OFFSET (pitch WORK_AREA_PITCH) in this order:
 *
 *   1. advance the chapter palette animation; when skip_palette_cycle
 *      is 0 also advance the palette cycle animation (non-zero lets the
 *      caller hold the cycle still for this frame);
 *   2. the tile map, scrolled to the view window origin;
 *   3. the cursor and range overlay;
 *   4. the characters;
 *   5. the terrain info panel;
 *
 * then the window is copied to the VGA screen at
 * SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET (row 4, column 4).
 *
 * The original shares the instructions of the final copy (0x11D2C-
 * 0x11D3F: push SCREEN_PITCH and the screen address, call
 * fd2_blit_rectangle, POP EBX, RET) with
 * fd2_render_combat_combatant_panels, which jumps there (0x1E734).
 * ---------------------------------------------------------------- */
void fd2_composite_battle_frame(int skip_palette_cycle)
{
    fd2_tick_chapter_palette_animation();
    if (skip_palette_cycle == 0) {
        fd2_update_palette_cycle_anim();
    }

    /* The view window address is written out at each call: the original
       reloads data_fd2_graphics_work_area_ptr for every call (0x11CDD,
       0x11CFF, 0x11D21); a local copy would be computed once and kept in
       EBX. */
    fd2_composite_battle_tile_map((uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                                  WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);
    fd2_paint_cursor_overlay_pattern();
    fd2_composite_all_chars_overlay();
    fd2_render_terrain_info_hud_panel((uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                                      WORK_AREA_PITCH);
    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                       BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
}

/* ----------------------------------------------------------------
 * fd2_paint_cursor_overlay_pattern @ 0x122DC (2 callers)
 *
 * Paint the cursor highlight + range-indicator pattern around
 * (data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y).
 * Pattern shape is selected by data_fd2_battle_anim_phase:
 *
 *   phase 1: blit sprite 0 at cursor          — simple cursor box
 *   phase 2: blit sprite 1 at cursor          — alternate cursor
 *   phase 3: 5-sprite manhattan-range-1 cross
 *   phase 4: 13-sprite manhattan-range-2 area
 *   phase 5: 21-sprite manhattan-range-3 area
 *   phase 6: set the range mark of the cursor tile to 0 — write 0 to
 *            battle_tile.range_mark of tile (x, y) (0x126F1)
 *
 * fd2_blit_24x24_at_window_relative_pos(world_x, world_y, sprite_idx)
 * is bounds-clipped: off-window coords are silent no-ops, so the
 * x±k / y±k arithmetic below can produce out-of-window values safely.
 * Sprite indices map to fdother's cursor sprite atlas.
 * ---------------------------------------------------------------- */
void fd2_paint_cursor_overlay_pattern(void)
{
    uint32 x;
    uint32 y;

    x = data_fd2_battle_cursor_world_x;
    y = data_fd2_battle_cursor_world_y;

    switch (data_fd2_battle_cursor_overlay_mode) {
    case CURSOR_OVERLAY_CURSOR_ONLY:
        fd2_blit_24x24_at_window_relative_pos(x, y, CURSOR_SPRITE_BRACKETS);
        return;
    case CURSOR_OVERLAY_AREA_0:
        fd2_blit_24x24_at_window_relative_pos(x, y, CURSOR_SPRITE_BOX);
        return;
    case CURSOR_OVERLAY_AREA_1:
        fd2_blit_24x24_at_window_relative_pos(x,     y,     CURSOR_SPRITE_CORNERS_ALL);
        fd2_blit_24x24_at_window_relative_pos(x,     y - 1, CURSOR_SPRITE_OPEN_BOTTOM);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y,     CURSOR_SPRITE_OPEN_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y,     CURSOR_SPRITE_OPEN_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x,     y + 1, CURSOR_SPRITE_OPEN_TOP);
        return;
    case CURSOR_OVERLAY_AREA_2:
        fd2_blit_24x24_at_window_relative_pos(x,     y,     CURSOR_SPRITE_BOX);
        fd2_blit_24x24_at_window_relative_pos(x,     y - 2, CURSOR_SPRITE_OPEN_BOTTOM);
        fd2_blit_24x24_at_window_relative_pos(x - 2, y,     CURSOR_SPRITE_OPEN_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x + 2, y,     CURSOR_SPRITE_OPEN_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x,     y + 2, CURSOR_SPRITE_OPEN_TOP);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y - 1, CURSOR_SPRITE_EDGES_TOP_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y - 1, CURSOR_SPRITE_EDGES_TOP_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y + 1, CURSOR_SPRITE_EDGES_BOTTOM_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y + 1, CURSOR_SPRITE_EDGES_BOTTOM_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x,     y - 1, CURSOR_SPRITE_CORNERS_TOP);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y,     CURSOR_SPRITE_CORNERS_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y,     CURSOR_SPRITE_CORNERS_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x,     y + 1, CURSOR_SPRITE_CORNERS_BOTTOM);
        return;
    case CURSOR_OVERLAY_AREA_3:
        fd2_blit_24x24_at_window_relative_pos(x,     y,     CURSOR_SPRITE_BOX);
        fd2_blit_24x24_at_window_relative_pos(x,     y - 3, CURSOR_SPRITE_OPEN_BOTTOM);
        fd2_blit_24x24_at_window_relative_pos(x - 3, y,     CURSOR_SPRITE_OPEN_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x + 3, y,     CURSOR_SPRITE_OPEN_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x,     y + 3, CURSOR_SPRITE_OPEN_TOP);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y - 2, CURSOR_SPRITE_EDGES_TOP_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x - 2, y - 1, CURSOR_SPRITE_EDGES_TOP_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y - 2, CURSOR_SPRITE_EDGES_TOP_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x + 2, y - 1, CURSOR_SPRITE_EDGES_TOP_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y + 2, CURSOR_SPRITE_EDGES_BOTTOM_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x - 2, y + 1, CURSOR_SPRITE_EDGES_BOTTOM_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y + 2, CURSOR_SPRITE_EDGES_BOTTOM_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x + 2, y + 1, CURSOR_SPRITE_EDGES_BOTTOM_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x,     y - 2, CURSOR_SPRITE_CORNERS_TOP);
        fd2_blit_24x24_at_window_relative_pos(x - 2, y,     CURSOR_SPRITE_CORNERS_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 2, y,     CURSOR_SPRITE_CORNERS_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x,     y + 2, CURSOR_SPRITE_CORNERS_BOTTOM);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y - 1, CURSOR_SPRITE_CORNER_TOP_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y - 1, CURSOR_SPRITE_CORNER_TOP_RIGHT);
        fd2_blit_24x24_at_window_relative_pos(x - 1, y + 1, CURSOR_SPRITE_CORNER_BOTTOM_LEFT);
        fd2_blit_24x24_at_window_relative_pos(x + 1, y + 1, CURSOR_SPRITE_CORNER_BOTTOM_RIGHT);
        return;
    case CURSOR_OVERLAY_CLEAR_MARK:
        *(uint8 *)((uint8 *)data_fd2_battle_tile_map_ptr + 7 +
                   (y * data_fd2_battle_map_width_tiles + x) * 4) = 0;
        return;
    default:
        return;
    }
}

/* ----------------------------------------------------------------
 * fd2_composite_all_chars_overlay @ 0x127A9 (18 callers)
 *
 * Paint all alive party-member sprites onto the battle render
 * workspace. For each party slot, skip dead members; otherwise blit
 * the character sprite (with facing + status icons). A final pass
 * draws the drop-shadow under each char.
 *
 * Called by fd2_composite_battle_frame as the per-char layer (after
 * the tile map, before the UI text).
 * ---------------------------------------------------------------- */
void fd2_composite_all_chars_overlay(void)
{
    int32 i;

    for (i = 0; i < (int32)data_fd2_battle_runtime_char_count; i++) {
        if (!fd2_check_char_is_dead((uint32)i)) {
            fd2_paint_char_sprite_at_world_pos((uint32)i);
        }
    }
    fd2_redraw_terrain_tiles_under_chars();
}

/* ----------------------------------------------------------------
 * fd2_paint_char_sprite_at_world_pos @ 0x127E0 (8 callers)
 *
 * Paint one runtime_char's facing sprite onto the battle render
 * workspace, applying the chapter palette, sleep-status shake jitter,
 * and a greyed-out look once the unit has already acted this turn.
 *
 * Steps (asm order):
 *   - If the BIOS tick (signed word @ 0x46C) changed since the last
 *     paint, flip the 1-bit shake jitter and latch the new tick.
 *   - Read the char's world (x,y) and facing (sprite_state[1]).
 *   - Reject (return) if outside the visible window (±1 tile margin).
 *   - Pick a per-facing pitch delta:
 *       facing 0 (down):  +0x720
 *       facing 1 (left):  -4
 *       facing 2 (up):    -0x720
 *       facing 3 (right): +4
 *   - blit_offset = walk_phase * pitch_delta
 *                 + (pos_y - origin_y) * 0x2AC0
 *                 + (pos_x - origin_x) * 0x18
 *     plus the shake jitter byte when sleeping.
 *   - Palette: walk_phase==0 -> ambient palette idx, else alt palette
 *     idx; palette 3 falls back to 1; sleeping forces palette 0.
 *   - Sprite lookup through data_fd2_portrait_sprite_cache:
 *       idx  = facing*3 + sprite_state[0]*0xC + palette_idx
 *       base = data_fd2_portrait_sprite_cache
 *       sprite_ptr = base + *(int32 *)(base + idx*4)
 *   - blit_offset += 0x75D8 (char layer base in the workspace);
 *     if non-negative, blit the 24x24 tile into
 *     (large_game_state_buffer + blit_offset) with stride 0x1C8,
 *     using the dimmed/grayscale blitter when flags bit7 (acted) is
 *     set, otherwise the passthrough blitter.
 *
 * 0x2AC0 = 10944 (one tile row in the workspace), 0x18 = 24 (one tile
 * column), 0x1C8 = 456 (workspace pitch).
 * ---------------------------------------------------------------- */
void fd2_paint_char_sprite_at_world_pos(uint32 char_idx)
{
    runtime_char *pchar;
    int32 cur_tick;
    int32 pos_x;
    int32 pos_y;
    uint32 facing;
    int32 pitch_delta;
    int32 blit_offset;
    uint32 palette_idx;
    uint32 sprite_idx;
    uint32 cache_base;
    uint32 sprite_ptr;
    uint32 dst;

    cur_tick = (int32)(int16)BIOS_TICK_WORD;
    if (cur_tick != data_fd2_graphics_char_sprite_paint_jitter_tick_latch) {
        data_fd2_graphics_char_sprite_shake_jitter_bit ^= 1;
        data_fd2_graphics_char_sprite_paint_jitter_tick_latch = cur_tick;
    }

    pchar = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    pos_x = pchar->pos_x;
    pos_y = pchar->pos_y;
    facing = pchar->facing;

    if (!((int32)(data_fd2_battle_view_window_origin_x - 1) <= pos_x &&
          pos_x <= (int32)(data_fd2_battle_view_window_origin_x +
                           data_fd2_battle_view_window_width_tiles) &&
          (int32)(data_fd2_battle_view_window_origin_y - 1) <= pos_y &&
          pos_y <= (int32)(data_fd2_battle_view_window_origin_y +
                           data_fd2_battle_view_window_height_tiles + 1))) {
        return;
    }

    if (facing == FACING_DOWN) {
        pitch_delta = WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH;
    } else if (facing == FACING_LEFT) {
        pitch_delta = -WALK_STEP_PIXELS_PER_FRAME;
    } else if (facing == FACING_UP) {
        pitch_delta = -(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH);
    } else {
        pitch_delta = WALK_STEP_PIXELS_PER_FRAME;
    }

    blit_offset = (int32)pchar->walk_phase * pitch_delta +
                  (pos_y - (int32)data_fd2_battle_view_window_origin_y) * 0x2ac0 +
                  (pos_x - (int32)data_fd2_battle_view_window_origin_x) * TILE_SIZE;

    if (pchar->status_turns[STATUS_PARALYSIS] != 0) {
        blit_offset += data_fd2_graphics_char_sprite_shake_jitter_bit;
    }

    if (pchar->walk_phase == 0) {
        palette_idx = data_fd2_graphics_chapter_ambient_palette_anim_idx;
    } else {
        palette_idx = data_fd2_graphics_chapter_walk_anim_alt_palette_idx;
    }
    if (palette_idx == CHAR_SPRITE_FRAMES_PER_FACING) {
        palette_idx = 1;
    }
    if (pchar->status_turns[STATUS_PARALYSIS] != 0) {
        palette_idx = 0;
    }

    sprite_idx = facing * 3 + (uint32)pchar->sprite_slot * 0xc + palette_idx;
    cache_base = (uint32)data_fd2_portrait_sprite_cache;
    sprite_ptr = cache_base + (uint32)*(int32 *)(cache_base + sprite_idx * 4);

    blit_offset += (int32)(WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH);
    if (blit_offset >= 0) {
        dst = (uint32)data_fd2_graphics_work_area_ptr + (uint32)blit_offset;
        if ((pchar->flags & CHARFLAG_ACTED) == 0) {
            fd2_tile_blit_24x24_passthrough(sprite_ptr, dst, WORK_AREA_PITCH);
        } else {
            fd2_tile_blit_24x24_dimmed_grayscale(sprite_ptr, dst, WORK_AREA_PITCH);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_redraw_terrain_tiles_under_chars @ 0x129EC (4 callers)
 *
 * Redraw the animated terrain tiles around each char position to
 * clean up the walk-animation tile-trail left under moving chars
 * (the 24x24 char sprite over the 24x24 tile grid leaves smears).
 *
 * For each party slot, skip immune and dead chars. Otherwise read the
 * char's tile position and facing, then:
 *   - Base footprint (char sprite is 1x2 tiles): redraw the animated
 *     tile at (pos_x, pos_y) and (pos_x, pos_y-1).
 *   - Walk-anim trail: when sprite_state[2] (walk phase) != 0, redraw
 *     one extra trailing tile in the facing direction
 *     (sprite_state[1]):
 *       facing 0 (down):  (pos_x,   pos_y+1)
 *       facing 1 (left):  (pos_x-1, pos_y) + (pos_x-1, pos_y-1)
 *       facing 2 (up):    (pos_x,   pos_y-2)
 *       facing 3 (right): (pos_x+1, pos_y) + (pos_x+1, pos_y-1)
 *
 * Called by fd2_composite_all_chars_overlay after the per-char sprite
 * paint pass.
 * ---------------------------------------------------------------- */
void fd2_redraw_terrain_tiles_under_chars(void)
{
    uint32 i;
    runtime_char *pchar;
    int32 pos_x;
    int32 pos_y;
    uint8 facing;
    uint8 walk_phase;
    int32 blit_y;

    for (i = 0; (int32)i < (int32)data_fd2_battle_runtime_char_count; i++) {
        if (fd2_check_char_is_flying(i) != 0) {
            continue;
        }
        if (fd2_check_char_is_dead(i) != 0) {
            continue;
        }

        pchar = &data_fd2_battle_runtime_char_array_ptr[i];
        pos_x = (int32)pchar->pos_x;
        pos_y = (int32)pchar->pos_y;
        facing = pchar->facing;
        walk_phase = pchar->walk_phase;

        fd2_blit_animated_tile_at_pos((uint32)data_fd2_graphics_work_area_ptr,
                                      pos_x, pos_y);
        blit_y = pos_y - 1;
        fd2_blit_animated_tile_at_pos((uint32)data_fd2_graphics_work_area_ptr,
                                      pos_x, blit_y);

        if (walk_phase != 0) {
            if (facing == FACING_DOWN) {
                blit_y = pos_y + 1;
            } else {
                if (facing == FACING_LEFT) {
                    pos_x = pos_x - 1;
                } else if (facing == FACING_UP) {
                    blit_y = pos_y - 2;
                    fd2_blit_animated_tile_at_pos(
                        (uint32)data_fd2_graphics_work_area_ptr, pos_x, blit_y);
                    continue;
                } else {
                    pos_x = pos_x + 1;
                }
                fd2_blit_animated_tile_at_pos(
                    (uint32)data_fd2_graphics_work_area_ptr, pos_x, pos_y);
            }
            fd2_blit_animated_tile_at_pos(
                (uint32)data_fd2_graphics_work_area_ptr, pos_x, blit_y);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_mark_opposing_unit_tiles @ 0x145CD (5 callers)
 *
 * Mark the battle tiles of every living unit that opposes acting_team,
 * so that the path search treats them as obstacles: for each such unit
 * fd2_mark_unit_and_adjacent_tiles sets BATTLE_TILE_FLAG_UNIT on the
 * tile it stands on and BATTLE_TILE_FLAG_UNIT_ADJACENT on the in-map
 * tiles next to it (battle_tile.flags). Nothing is cleared here; the
 * marks are cleared by fd2_battle_reset_tile_transient_state.
 *
 * acting_team takes enum team values but only its zero test matters:
 *   TEAM_ENEMY (0) -> mark the units whose team is not TEAM_ENEMY
 *   anything else  -> mark the TEAM_ENEMY units
 * The AI passes the team whose turn it is (the player's move order
 * passes 1); battle setup calls it once with 0 and once with 1 so that
 * every unit's tile is marked before the spawn tiles are chosen.
 *
 * Units are visited in array order and dead units (CHARFLAG_DEAD) are
 * skipped.
 * ---------------------------------------------------------------- */
void fd2_mark_opposing_unit_tiles(uint32 acting_team)
{
    int32 i;
    runtime_char *unit;
    uint32 x;
    uint32 y;

    /* The original walks a unit pointer alongside the index (0x145DE,
     * 0x145E8 ADD EBX,0x50, then INC ESI) and reads the position before
     * the dead test (0x145F4, 0x145F7); written the same way to keep its
     * instructions. The dead test is TEST byte ptr [EBX+5],1 (0x145FB),
     * which needs the (int) cast on the enum mask. */
    unit = data_fd2_battle_runtime_char_array_ptr;
    for (i = 0; i < data_fd2_battle_runtime_char_count; unit++, i++) {
        x = unit->pos_x;
        y = unit->pos_y;
        if ((unit->flags & (int)CHARFLAG_DEAD) != 0) {
            continue;
        }
        if ((acting_team == TEAM_ENEMY && unit->team != TEAM_ENEMY) ||
            (acting_team != TEAM_ENEMY && unit->team == TEAM_ENEMY)) {
            fd2_mark_unit_and_adjacent_tiles(x, y);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_composite_chars_with_spell_effect_overlay @ 0x1CB94 (1 caller)
 *
 * Compose one image of the spell flash into dst_buf, a buffer laid out
 * like the render work area (pitch WORK_AREA_PITCH): the battle tile map
 * of the current view, then every alive char inside the view. A char
 * whose runtime_char index is listed in target_array (n_targets bytes,
 * one index each) is drawn as the spell-effect sprite fx_sprite_idx of
 * the portrait sheet; every other char is drawn with its normal sprite.
 * The only caller, fd2_animate_spell_full_screen_flash, composes the
 * two images PORTRAIT_SHEET_SPELL_FLASH_A and _B into two buffers and
 * then alternates them on screen.
 *
 * The view cull is the one of the normal char paint: one tile of margin
 * left and above, none to the right, two rows below (origin_y + height
 * + 1 is still drawn). Sprites are drawn 6 pixel rows above the top of
 * the char's tile, as in fd2_paint_char_sprite_at_world_pos.
 *
 * The normal sprite is always facing 0 (no facing term in the index)
 * and frame data_fd2_graphics_chapter_ambient_palette_anim_idx, with
 * phase 3 holding frame 2. The target scan always runs to the end of
 * the list; a listed index only sets the hit flag.
 *
 * No return value. The original ends by jumping into a shared epilogue
 * (JGE 0x1317D); here the loop just runs to completion.
 * ---------------------------------------------------------------- */
void fd2_composite_chars_with_spell_effect_overlay(uint32 dst_buf, uint32 n_targets,
                                                   uint32 target_array, int fx_sprite_idx)
{
    uint32 fx_sprite_addr;
    uint32 char_screen_addr;
    uint32 col_addr;         /* dst_buf + view offset + column offset */
    int32 char_idx;
    runtime_char *pchar;
    int32 pos_x;
    int32 pos_y;
    int32 sprite_idx;
    uint8 hit;
    int32 scan_idx;
    uint32 src_ptr;

    fd2_composite_battle_tile_map(dst_buf + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH,
                                  BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);

    /* Entry fx_sprite_idx of the sheet's offset table at +6, added back
     * to the sheet start. Indexing an int32 pointer gives the original's
     * MOV EDX,[sheet] / MOV EAX,[EDX+EAX*4+6] / ADD EAX,EDX (0x1CBD4). */
    fx_sprite_addr = ((int32 *)(data_fd2_resource_portrait_sheet_ptr + 6))[fx_sprite_idx] +
                     data_fd2_resource_portrait_sheet_ptr;

    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        pchar = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        /* TEST byte ptr [EAX+5],1 (0x1CC3B) needs the (int) cast. */
        if ((pchar->flags & (int)CHARFLAG_DEAD) != 0) {
            continue;
        }

        pos_x = pchar->pos_x;
        pos_y = pchar->pos_y;
        sprite_idx = pchar->sprite_slot;

        if (pos_x < (int32)(data_fd2_battle_view_window_origin_x - 1) ||
            pos_x > (int32)(data_fd2_battle_view_window_origin_x +
                            data_fd2_battle_view_window_width_tiles) ||
            pos_y < (int32)(data_fd2_battle_view_window_origin_y - 1) ||
            pos_y > (int32)(data_fd2_battle_view_window_origin_y +
                            data_fd2_battle_view_window_height_tiles + 1)) {
            continue;
        }

        /* Two statements, as the original keeps the column part in a
         * stack slot before adding the row part (0x1CCA9, 0x1CCCB). */
        col_addr = dst_buf + WORK_AREA_VIEW_OFFSET +
                   (pos_x - data_fd2_battle_view_window_origin_x) * TILE_SIZE;
        char_screen_addr = (pos_y - data_fd2_battle_view_window_origin_y) *
                               (TILE_SIZE * WORK_AREA_PITCH) +
                           col_addr - 6 * WORK_AREA_PITCH;

        hit = 0;
        for (scan_idx = 0; scan_idx < (int32)n_targets; scan_idx++) {
            if (*(uint8 *)(target_array + scan_idx) == char_idx) {
                hit = 1;
            }
        }

        if (hit != 0) {
            fd2_blit_sprite_with_decoded_pixels(char_screen_addr, fx_sprite_addr, WORK_AREA_PITCH);
        } else {
            /* FACING_COUNT facings of CHAR_SPRITE_FRAMES_PER_FACING
             * frames per sprite; facing 0. */
            sprite_idx *= FACING_COUNT * CHAR_SPRITE_FRAMES_PER_FACING;
            if (data_fd2_graphics_chapter_ambient_palette_anim_idx == CHAR_SPRITE_FRAMES_PER_FACING) {
                sprite_idx += 2;
            } else {
                sprite_idx += data_fd2_graphics_chapter_ambient_palette_anim_idx;
            }
            src_ptr = (uint32)data_fd2_portrait_sprite_cache +
                      *(int32 *)(data_fd2_portrait_sprite_cache + sprite_idx * 4);
            fd2_tile_blit_24x24_passthrough(src_ptr, char_screen_addr, WORK_AREA_PITCH);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_paint_char_sprite_at_world_with_mode @ 0x1DA16 (3 callers)
 *
 * Paint one runtime_char's facing sprite onto an arbitrary surface at
 * its battle-world position, with a selectable render mode. This is the
 * mode-aware sibling of fd2_paint_char_sprite_at_world_pos @ 0x127E0
 * (which always blits passthrough into the fixed render workspace);
 * here the caller supplies the destination buffer, the destination
 * stride, and a mode that picks between a normal blit and a solid-color
 * silhouette overlay (used for the heal / status-effect highlight).
 *
 * Unlike the workspace version, this routine has NO BIOS-tick shake
 * jitter and NO sleep-status handling — it is the plain world->surface
 * compositor.
 *
 * Window cull (battle view window, inclusive +/-1 margins; off-window
 * is a silent no-op):
 *   pos_x <  origin_x - 1            -> return
 *   pos_x >  origin_x + max_x        -> return
 *   pos_y <  origin_y - 1            -> return
 *   pos_y >  origin_y + max_y + 1    -> return
 *
 * Per-facing sub-pixel x_offset (facing = sprite_state[1]), multiplied
 * by the walk_phase (sprite_state[2]) for the moving-frame jitter:
 *   facing 0 (down):  x_offset =  dst_stride << 2   (= stride*4)
 *   facing 1 (left):  x_offset = -4
 *   facing 2 (up):    x_offset = (-dst_stride) << 2 (= -(stride*4))
 *   facing 3 (right): x_offset =  4
 *
 * Animation frame:
 *   walk_phase == 0 -> frame = chapter_ambient_palette_anim_idx
 *   walk_phase != 0 -> frame = chapter_walk_anim_alt_palette_idx
 *   frame == 3      -> frame = 1   (fold)
 *   sprite_idx = facing*3 + sprite_state[0]*0xC + frame
 *   rle_stream = data_fd2_portrait_sprite_cache
 *              + *(int32 *)(data_fd2_portrait_sprite_cache + sprite_idx*4)
 *
 * Destination address (note: uses dst_stride, not the workspace pitch):
 *   dst = dst_buf - dst_stride*6
 *       + (pos_y - origin_y) * dst_stride * 0x18
 *       + (pos_x - origin_x) * 0x18
 *       + walk_phase * x_offset
 *
 * Mode dispatch:
 *   mode 0 -> fd2_tile_blit_24x24_passthrough(rle_stream, dst, dst_stride)
 *   mode 2 -> fd2_tile_blit_24x24_solid_color(rle_stream, dst, dst_stride, color)
 *   other  -> draw nothing (not expected to be passed)
 *
 * The mode-2 blitter derives the silhouette color from its stride arg
 * (color = stride & 0xFF) and ignores the 4th arg; the original still
 * pushes `color` as that 4th slot, so it is passed here verbatim.
 *
 * 0x18 = 24 (tile column / one sprite row pitch in tiles).
 *
 * 3 callers: fd2_ai_pass_turn_with_heal, fd2_run_full_turn_cycle,
 * fd2_animate_attack_hit_sequence.
 * ---------------------------------------------------------------- */
void fd2_paint_char_sprite_at_world_with_mode(uint32 dst_buf, uint32 dst_stride,
                                              uint32 char_idx, uint32 /* enum char_sprite_paint_mode */ mode,
                                              uint32 color)
{
    runtime_char *pchar;
    int32 pos_x;
    int32 pos_y;
    uint32 facing;
    uint32 walk_phase;
    uint32 x_offset;
    uint32 frame;
    uint32 sprite_idx;
    uint32 rle_stream;
    uint32 dst;

    pchar = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    pos_x = (int32)pchar->pos_x;
    pos_y = (int32)pchar->pos_y;
    facing = (uint32)pchar->facing;

    if (pos_x < (int32)(data_fd2_battle_view_window_origin_x - 1)) {
        return;
    }
    if ((int32)(data_fd2_battle_view_window_origin_x +
                data_fd2_battle_view_window_width_tiles) < pos_x) {
        return;
    }
    if (pos_y < (int32)(data_fd2_battle_view_window_origin_y - 1)) {
        return;
    }
    if ((int32)(data_fd2_battle_view_window_origin_y +
                data_fd2_battle_view_window_height_tiles + 1) < pos_y) {
        return;
    }

    if (facing == FACING_DOWN) {
        x_offset = dst_stride << 2;  /* WALK_STEP_PIXELS_PER_FRAME rows per walk phase */
    } else if (facing == FACING_LEFT) {
        x_offset = -WALK_STEP_PIXELS_PER_FRAME;
    } else if (facing == FACING_UP) {
        x_offset = (0 - dst_stride) << 2;
    } else {
        x_offset = WALK_STEP_PIXELS_PER_FRAME;
    }

    walk_phase = (uint32)pchar->walk_phase;
    if (walk_phase == 0) {
        frame = data_fd2_graphics_chapter_ambient_palette_anim_idx;
    } else {
        frame = data_fd2_graphics_chapter_walk_anim_alt_palette_idx;
    }
    if (frame == CHAR_SPRITE_FRAMES_PER_FACING) {
        frame = 1;
    }

    sprite_idx = facing * 3 + (uint32)pchar->sprite_slot * 0xc + frame;
    rle_stream = (uint32)data_fd2_portrait_sprite_cache +
                 (uint32)*(int32 *)((uint32)data_fd2_portrait_sprite_cache + sprite_idx * 4);

    dst = dst_buf - dst_stride * 6 +
          (uint32)(pos_y - (int32)data_fd2_battle_view_window_origin_y) *
              dst_stride * TILE_SIZE +
          (uint32)(pos_x - (int32)data_fd2_battle_view_window_origin_x) * TILE_SIZE +
          walk_phase * x_offset;

    if (mode == CHAR_SPRITE_PAINT_NORMAL) {
        fd2_tile_blit_24x24_passthrough(rle_stream, dst, dst_stride);
    } else if (mode == CHAR_SPRITE_PAINT_SILHOUETTE) {
        fd2_tile_blit_24x24_solid_color(rle_stream, dst, dst_stride, color);
    }
}

/* ----------------------------------------------------------------
 * fd2_render_combat_combatant_panels @ 0x1E611 (1 caller)
 *
 * Redraw the battle view with the combat panels of both combatants of a
 * quick (no cinematic) physical attack, then show it. The only caller,
 * fd2_execute_ai_physical_attack, calls it before the defender's
 * counter-attack (0x155FB).
 *
 * xy_array_ptr points to the two combat_bubble_pos entries filled by
 * fd2_animate_combat_speech_bubbles: entry 0 is the defender's, entry 1
 * the attacker's (its x is COMBAT_BUBBLE_POS_NONE when the defender
 * cannot counter-attack). defender_idx and attacker_idx are the
 * runtime_char indices shown in entry 0 and entry 1 (the caller passes
 * data_fd2_battle_ai_best_physical_target_idx as defender_idx and the
 * acting character as attacker_idx, 0x155F3-0x155FA).
 *
 *   1. compose the tile map and the characters into the view window in
 *      the work area (no palette animation, cursor overlay or terrain
 *      panel, unlike fd2_composite_battle_frame);
 *   2. the defender's panel: the panel frame sprite
 *      PORTRAIT_SHEET_COMBAT_PANEL with its top left corner at the entry
 *      0 anchor, an HP bar with 0x37 filled segments, then the HP bar
 *      drawn from the defender's actual HP over it;
 *   3. when entry 1 is used, the attacker's panel frame and HP bar from
 *      its actual HP (no pre-drawn 0x37 bar);
 *   4. copy the view window to the screen.
 *
 * The anchors are screen coordinates: the panel frame is drawn through
 * the view window origin (WORK_AREA_VIEW_OFFSET) at anchor minus
 * BATTLE_VIEW_SCREEN_X/Y, and fd2_render_combatant_hp_bar_proportional
 * gets the screen origin in the work area (WORK_AREA_SCREEN_OFFSET).
 *
 * The 0x37-segment bar lands on the same pixels as the defender's actual
 * HP bar (COMBAT_PANEL_HP_BAR_X/Y from the anchor), which redraws every
 * column of it; it stays visible only when the defender's hp_current is 0,
 * where fd2_render_combatant_hp_bar_proportional draws nothing
 * (0x1E67A, 0x1E6BC, 0x1E81B-0x1E825).
 *
 * The original ends by pushing the copy's source arguments and jumping
 * into the final copy of fd2_composite_battle_frame (0x1E734 -> 0x11D2C),
 * which pushes the screen address and pitch and calls fd2_blit_rectangle.
 * ---------------------------------------------------------------- */
void fd2_render_combat_combatant_panels(uint32 xy_array_ptr, uint32 attacker_idx,
                                        uint32 defender_idx)
{
    const combat_bubble_pos *pos;

    pos = (const combat_bubble_pos *)xy_array_ptr;

    fd2_composite_battle_tile_map((uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                                  WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                                  data_fd2_battle_view_window_origin_x,
                                  data_fd2_battle_view_window_origin_y);
    fd2_composite_all_chars_overlay();

    /* Defender's panel (entry 0). */
    fd2_alloc_and_blit_indexed_sprite_chunk(
        data_fd2_resource_portrait_sheet_ptr,
        (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET), WORK_AREA_PITCH,
        (uint32)(pos[0].x - BATTLE_VIEW_SCREEN_X), (uint32)(pos[0].y - BATTLE_VIEW_SCREEN_Y), PORTRAIT_SHEET_COMBAT_PANEL);

    /* Pre-drawn bar with 0x37 filled segments, redrawn by the actual HP bar
       below unless hp_current is 0 (0x1E67A). The work area addresses of
       this function are byte pointer arithmetic, as the original computes
       them: this one adds the row offset to the view origin and then the
       column (IMUL EDX / MOV EAX / ADD EAX,EDX, 0x1E687-0x1E69B), and the
       last one is computed in EBX after its constant arguments are pushed
       (0x1E727), which keeps it out of the copy shared with
       fd2_composite_battle_frame (integer arithmetic gives other
       registers, and the last one would share the copy from its first
       push). */
    fd2_render_combat_hp_bar_segments(
        (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
                 (pos[0].y + (COMBAT_PANEL_HP_BAR_Y - BATTLE_VIEW_SCREEN_Y)) * WORK_AREA_PITCH +
                 pos[0].x + (COMBAT_PANEL_HP_BAR_X - BATTLE_VIEW_SCREEN_X)),
        WORK_AREA_PITCH, 0x37);

    fd2_render_combatant_hp_bar_proportional(
        (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_SCREEN_OFFSET), WORK_AREA_PITCH,
        defender_idx, xy_array_ptr);

    /* Attacker's panel (entry 1), when the defender can counter-attack. */
    if (pos[1].x != COMBAT_BUBBLE_POS_NONE) {
        fd2_alloc_and_blit_indexed_sprite_chunk(
            data_fd2_resource_portrait_sheet_ptr,
            (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET), WORK_AREA_PITCH,
            (uint32)(pos[1].x - BATTLE_VIEW_SCREEN_X), (uint32)(pos[1].y - BATTLE_VIEW_SCREEN_Y), PORTRAIT_SHEET_COMBAT_PANEL);
        fd2_render_combatant_hp_bar_proportional(
            (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_SCREEN_OFFSET), WORK_AREA_PITCH,
            attacker_idx, xy_array_ptr + sizeof(combat_bubble_pos));
    }

    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET), WORK_AREA_PITCH,
                       BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
}

/* ----------------------------------------------------------------
 * fd2_render_combat_hp_bar_segments @ 0x1E739 (3 callers)
 *
 * Draw the HP bar of a combat panel column by column: every column is
 * one 1-pixel-wide sprite of the UI/anim sprite sheet, blitted at
 * dst_addr + column with fd2_blit_sheet_sprite_at_offset. stride is the
 * destination pitch and is passed through unchanged. filled_count is the
 * number of filled segments n; the callers scale HP so that full HP
 * gives n = HP_BAR_FULL_SEGMENTS.
 *
 *   n > 0:  column 0          UI_SPRITE_HP_BAR_START
 *           columns 1..n-1    UI_SPRITE_HP_BAR_MIDDLE
 *           column n          UI_SPRITE_HP_BAR_END
 *           if n >= HP_BAR_FULL_SEGMENTS, stop here (the bar is full);
 *           columns n+1..0x45 UI_SPRITE_BAR_EMPTY
 *           column 0x46       UI_SPRITE_BAR_EMPTY_END
 *
 *   n <= 0: columns 0..0x44   UI_SPRITE_BAR_EMPTY
 *           column 0x45       UI_SPRITE_BAR_EMPTY_END
 *
 * So a bar with n > 0 spans columns 0..HP_BAR_FULL_SEGMENTS, while the
 * empty bar has no left end and ends one column earlier. n is compared
 * signed, and the filled-middle loop has no upper bound: n above
 * HP_BAR_FULL_SEGMENTS draws the fill past column 0x46.
 *
 * Both empty-segment loops end in the same right-end blit, at the
 * column address the loop computed last (the original keeps it in EAX
 * across the merge at 0x1E7DF).
 *
 * No return value. Callers: fd2_render_combat_combatant_panels,
 * fd2_render_combatant_hp_bar_proportional,
 * fd2_animate_combat_hit_with_hp_drain.
 * ---------------------------------------------------------------- */
void fd2_render_combat_hp_bar_segments(uint32 dst_addr, uint32 stride,
                                       uint32 filled_count)
{
    uint32 col_addr;         /* address of the column drawn next */
    int32 filled;
    int32 col;
    int32 prev_col;

    filled = (int32)filled_count;
    col = 0;
    if (filled > 0) {
        fd2_blit_sheet_sprite_at_offset(dst_addr, stride,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        UI_SPRITE_HP_BAR_START);
        for (col = 1; col < filled; col++) {
            fd2_blit_sheet_sprite_at_offset(dst_addr + col, stride,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_HP_BAR_MIDDLE);
        }
        fd2_blit_sheet_sprite_at_offset(dst_addr + col, stride,
                                        data_fd2_ui_anim_sprite_sheet_ptr,
                                        UI_SPRITE_HP_BAR_END);
        if (filled >= (int)HP_BAR_FULL_SEGMENTS) {
            return;
        }
        /* col starts at the column of the fill's right end; the empty
         * segments follow it up to column HP_BAR_FULL_SEGMENTS - 1. The
         * test on the column before the step keeps the original's
         * MOV EDX,EBX / INC EBX / CMP EDX,0x45 (0x1E7A3). */
        for (;;) {
            prev_col = col;
            col++;
            col_addr = dst_addr + col;
            if (prev_col >= (int)HP_BAR_FULL_SEGMENTS - 1) {
                break;
            }
            fd2_blit_sheet_sprite_at_offset(col_addr, stride,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_BAR_EMPTY);
        }
    } else {
        for (;;) {
            col_addr = dst_addr + col;
            if (col >= (int)HP_BAR_FULL_SEGMENTS - 1) {
                break;
            }
            fd2_blit_sheet_sprite_at_offset(col_addr, stride,
                                            data_fd2_ui_anim_sprite_sheet_ptr,
                                            UI_SPRITE_BAR_EMPTY);
            col++;
        }
    }
    fd2_blit_sheet_sprite_at_offset(col_addr, stride,
                                    data_fd2_ui_anim_sprite_sheet_ptr,
                                    UI_SPRITE_BAR_EMPTY_END);
}

/* ----------------------------------------------------------------
 * fd2_render_combatant_hp_bar_proportional @ 0x1E7F6 (4 callers)
 *
 * Draw the HP bar of one combatant's combat panel, filled in proportion
 * to the combatant's current HP. dst_origin is the address of screen
 * (0, 0) in the destination and stride its pitch: the callers pass the
 * VGA screen (SCREEN_BASE, SCREEN_PITCH) or the work area
 * (data_fd2_graphics_work_area_ptr + WORK_AREA_SCREEN_OFFSET,
 * WORK_AREA_PITCH). char_idx indexes the runtime character array and
 * panel_pos_ptr points at the combatant's combat_bubble_pos, the
 * screen position of the panel's top left corner.
 *
 * A combatant whose hp_current is 0 gets no bar: the function returns
 * without drawing. Otherwise the filled segment count is
 *
 *   hp_current * (HP_BAR_FULL_SEGMENTS - 1) / hp_max + 1
 *
 * which maps 1..hp_max to 1..HP_BAR_FULL_SEGMENTS: the + 1 keeps at
 * least one filled segment while the combatant is alive, and full HP
 * gives a full bar. The product and quotient are signed 32-bit (IMUL,
 * SAR EDX,0x1F, IDIV at 0x1E827-0x1E82F); both HP fields are
 * zero-extended words, so the original's signed "<= 0" test of
 * hp_current (0x1E823) is the "== 0" written here. The bar starts
 * COMBAT_PANEL_HP_BAR_X columns right of and COMBAT_PANEL_HP_BAR_Y rows
 * below the panel corner and is drawn by
 * fd2_render_combat_hp_bar_segments, which gets the same stride.
 *
 * No return value. Callers: fd2_execute_ai_physical_attack (target and,
 * when it can counter, attacker, on the screen) and
 * fd2_render_combat_combatant_panels (attacker and, when shown,
 * defender, in the work area).
 * ---------------------------------------------------------------- */
void fd2_render_combatant_hp_bar_proportional(uint32 dst_origin, uint32 stride,
                                              uint32 char_idx, uint32 panel_pos_ptr)
{
    runtime_char *pchar;
    const combat_bubble_pos *panel_pos;
    int32 hp_scaled;
    int32 filled_segments;
    uint32 bar_addr;

    pchar = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    if (pchar->hp_current == 0) {
        return;
    }

    panel_pos = (const combat_bubble_pos *)panel_pos_ptr;
    hp_scaled = (int32)pchar->hp_current * (HP_BAR_FULL_SEGMENTS - 1);
    filled_segments = hp_scaled / (int32)pchar->hp_max + 1;

    bar_addr = (uint32)((panel_pos->y + (int)COMBAT_PANEL_HP_BAR_Y) * (int32)stride) + dst_origin +
               (uint32)panel_pos->x + COMBAT_PANEL_HP_BAR_X;

    fd2_render_combat_hp_bar_segments(bar_addr, stride, (uint32)filled_segments);
}

/* ----------------------------------------------------------------
 * fd2_render_phase_banner_frame @ 0x1F42D (2 callers)
 *
 * Draw one frame of the phase banner shown at the start of a player or
 * enemy phase. The banner is two sprites from the UI animation sprite
 * sheet: the phase-specific left part (banner_sprite_id, either
 * UI_SPRITE_PHASE_BANNER_PLAYER or UI_SPRITE_PHASE_BANNER_ENEMY) and the
 * shared right part UI_SPRITE_PHASE_BANNER_RIGHT. Both are drawn on row
 * 0x52 of the battle view in the work area, the view is copied to the
 * screen, the frame is held for one BIOS tick, and the work area pixels
 * the two sprites covered are restored from their save buffers.
 *
 * x_offset spreads the two parts apart: the left part starts at column
 * 0x55 - x_offset and the right part at column 0xA5 + x_offset, so 0
 * shows the joined banner and larger values move each part x_offset
 * bytes outwards. fd2_animate_phase_banner_slide_in passes 100, 75, 50,
 * 25, 0, then 1 and 0; fd2_animate_phase_banner_slide_out passes 0, 25,
 * 50, 75, 100.
 *
 * The original reloads data_fd2_graphics_work_area_ptr before every call
 * (0x1F44E, 0x1F47E, 0x1F4A8, 0x1F4D4, 0x1F4ED) instead of keeping the
 * view address in a register, so each argument is written as its own
 * expression. The view address is written as pointer arithmetic,
 * (uint32)(ptr + WORK_AREA_VIEW_OFFSET): the integer form
 * (uint32)ptr + WORK_AREA_VIEW_OFFSET computes the second sprite's column
 * and view address in EBX, where the original uses EAX (0x1F46F-0x1F488).
 * After the last restore it jumps to 0x184BA, the epilogue of
 * fd2_render_status_screen_slide_frame (ADD ESP,0xC; POP ESI; POP EBX;
 * RET), which matches this function's frame: a cross-function epilogue
 * merge by the compiler, equivalent to returning here.
 * ---------------------------------------------------------------- */
void fd2_render_phase_banner_frame(uint32 x_offset, uint32 banner_sprite_id)
{
    uint32 left_save_buf;
    uint32 right_save_buf;

    left_save_buf = fd2_alloc_and_blit_indexed_sprite_chunk(
        data_fd2_ui_anim_sprite_sheet_ptr,
        (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET), WORK_AREA_PITCH,
        0x55 - x_offset, 0x52, banner_sprite_id);
    right_save_buf = fd2_alloc_and_blit_indexed_sprite_chunk(
        data_fd2_ui_anim_sprite_sheet_ptr,
        (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET), WORK_AREA_PITCH,
        x_offset + 0xa5, 0x52, UI_SPRITE_PHASE_BANNER_RIGHT);

    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    fd2_wait_n_bios_ticks(1);

    fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)left_save_buf,
                                     (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                                     WORK_AREA_PITCH);
    fd2_cleanup_dialog_sprite_buffer((saved_screen_block_header *)right_save_buf,
                                     (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                                     WORK_AREA_PITCH);
}

/* ----------------------------------------------------------------
 * fd2_composite_then_animate_projectiles @ 0x21190 (6 tail-JMP entry sites)
 *
 * Spell-finale helper: recomposite the battle frame, then run the
 * queued spell projectile-path animation. This is the common tail of
 * every offensive/heal spell handler.
 *
 * Body (asm 0x21190..0x2119f):
 *   fd2_composite_battle_frame(0);
 *   fd2_animate_spell_projectile_paths();
 *
 * In the binary this body is immediately followed by a shared epilogue
 * (0x211A0..0x211A3: POP EBP / POP EDI / POP ESI / POP EBX / RET) that
 * restores the *parent's* saved registers and returns to the parent's
 * caller. Every reaching edge is a tail-JMP (4 conditional JGE
 * early-exits plus 2 unconditional terminal JMPs), never a CALL, so
 * the body and the parent register-restore are physically shared. The
 * six reaching parents are fd2_apply_attack_spell_damage,
 * fd2_cast_group_hp_heal_spell, fd2_execute_offensive_targeted_spell,
 * fd2_execute_offensive_targeted_spell_variant_b,
 * fd2_execute_offensive_full_screen_flash_spell and
 * fd2_execute_variant_b_heal_cast.
 *
 * Layer-2 equivalent: emit only the body as a plain no-arg helper. Each
 * parent calls it at its tail; the compiler regenerates that parent's
 * own register-restore epilogue, which is exactly what the shared POP
 * sequence performed. Takes no arguments (__cdecl, param_count=0).
 * ---------------------------------------------------------------- */
void fd2_composite_then_animate_projectiles(void)
{
    fd2_composite_battle_frame(0);
    fd2_animate_spell_projectile_paths();
}

/* ----------------------------------------------------------------
 * fd2_render_circle_anim_row @ 0x219AD (2 callers, 3 sites)
 *
 * Render the horizontal slices of a filled-circle (band) animation
 * across a row range, palette-remapping a sprite-sourced run into the
 * battle render workspace one scanline at a time. For each row in
 * [start_row, end_row) that lies strictly inside the circle's vertical
 * extent (cy-r, cy+r), it computes the scanline's half-width from the
 * circle equation, clamps the run to the visible 0..0x138 span, and
 * forwards the clamped run to fd2_apply_palette_remap_run.
 *
 * Geometry per row:
 *   dy         = abs(cy - row)
 *   half_width = trunc( sqrt(r*r - dy*dy) * scale_num / 10.0 )
 *     // x87: FILD/FMULP/FDIV[10.0] then __CHP forces RC=round-toward-
 *     // zero before FRNDINT, so this is a TRUNCATION toward zero, not a
 *     // round-to-nearest (the Ghidra ROUND() macro is misleading here).
 *   left_clip  = cx - half_width, right_off = half_width;
 *   if (left_clip < 0)  { left_clip = 0; right_off = cx; }      // clamp left to 0
 *   if (cx + half_width > 0x137) half_width = 0x138 - cx;       // clamp right to 0x138
 *   run_width = right_off + half_width;
 *   dst = large_game_state_buffer + 0x8088 + row*0x1C8 + left_clip;
 *   fd2_apply_palette_remap_run(palette_remap_src, run_width, dst);
 *
 * scale_num shapes the band thickness/curvature (callers pass 0xC for
 * the rising-sparkle effect, 0x10 for the filled-circle band). The
 * 7th arg is the per-frame sprite/palette-remap source row passed
 * straight through as the remap's 1st arg.
 *
 * 0x8088 = char-layer base in the render workspace, 0x1C8 = 456
 * (workspace pitch), 0x138 = 312 (visible clipped width).
 *
 * The original has no explicit RET: it tail-jumps (JGE 0x1951B) to a
 * shared Watcom epilogue (ADD ESP,0x14 + POP EBP/EDI/ESI/EBX + RET) that
 * another same-frame-shape function ends with; the C equivalent is the
 * loop simply running to completion.
 *
 * 2 callers (3 sites): fd2_play_rising_pre_cast_effect,
 * fd2_render_filled_circle_band_anim (x2).
 * ---------------------------------------------------------------- */
void fd2_render_circle_anim_row(int cx, int cy, int r, int scale_num,
                                int start_row, int end_row,
                                uint8 *palette_remap_src)
{
    int32 dy;
    int32 rsq_minus_dy2;
    uint32 half_width;
    uint32 left_clip;
    uint32 right_off;

    for (; start_row < end_row; start_row++) {
        if ((cy - r < start_row) && (start_row < cy + r)) {
            dy = abs(cy - start_row);
            rsq_minus_dy2 = r * r - dy * dy;
            half_width = (uint32)(int32)
                (sqrt((double)rsq_minus_dy2) * scale_num /
                 CIRCLE_ANIM_DIVISOR);

            left_clip = (uint32)cx - half_width;
            right_off = half_width;
            if ((int32)left_clip < 0) {
                left_clip = 0;
                right_off = (uint32)cx;
            }
            if ((int)BATTLE_VIEW_WIDTH - 1 < (int32)(half_width + (uint32)cx)) {
                half_width = BATTLE_VIEW_WIDTH - (uint32)cx;
            }

            fd2_apply_palette_remap_run(
                (uint32)palette_remap_src, right_off + half_width,
                (uint8 *)(left_clip + (uint32)data_fd2_graphics_work_area_ptr +
                          WORK_AREA_VIEW_OFFSET + (uint32)start_row * WORK_AREA_PITCH));
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_render_filled_circle_band_anim @ 0x22046 (5 callers, 6 sites)
 *
 * Render one frame of a filled circular band animation: a top arc, a
 * bottom arc, and a solid middle band, with the live party characters
 * composited on top (the AoE-with-chars overlay look). Built from two
 * fd2_render_circle_anim_row passes plus a straight rectangular fill.
 *
 * Param note (names reflect the overloaded roles, not size/coords):
 *   col_center        = column center cx (workspace pixels)
 *   bottom_row        = bottom row index (band-fill end, and the bottom
 *                       arc's vertical center / row start)
 *   radius_factor     = radius factor for the band half-width
 *   top_row           = top band-fill start row (also top arc's row start)
 *   row_loop_end      = arc row-loop exclusive end (5th arg)
 *   palette_remap_src = the palette-remap SOURCE pointer forwarded
 *                       straight through to every
 *                       fd2_apply_palette_remap_run / row call (a uint8*
 *                       color-remap table, not a length)
 *
 * Sequence (asm order):
 *   fd2_render_circle_anim_row(col_center, bottom_row, radius_factor, 0x10, top_row, row_loop_end, palette_remap_src);
 *     // top arc rows
 *   fd2_composite_all_chars_overlay();        // paint party chars on top
 *   fd2_render_circle_anim_row(col_center, bottom_row, radius_factor, 0x10, bottom_row, row_loop_end, palette_remap_src);
 *     // bottom arc rows (5th arg = bottom_row = bottom_y, not top_row)
 *
 *   // solid middle band:
 *   half_width = trunc( (double)radius_factor * 1.6 );
 *     // x87: FILD radius_factor / FMUL m64[0x50208]=1.6 then __CHP forces
 *     // RC=round-toward-zero before FRNDINT, so this is a TRUNCATION
 *     // toward zero, not a round-to-nearest (Ghidra ROUND() misleads).
 *   left_clip = col_center - half_width, right_off = half_width;
 *   if (left_clip < 0)  { left_clip = 0; right_off = col_center; }   // clamp left to 0
 *   if (col_center + half_width > 0x137) half_width = 0x138 - col_center; // clamp right to 0x138
 *   run_width = half_width + right_off;
 *   row_ptr = large_game_state_buffer + 0x8088 + top_row*0x1C8 + left_clip;
 *   for (; top_row < bottom_row; top_row++) {
 *       fd2_apply_palette_remap_run(palette_remap_src, run_width, row_ptr);
 *       row_ptr += 0x1C8;
 *   }
 *
 * 0x8088 = char-layer base in the render workspace, 0x1C8 = 456
 * (workspace pitch), 0x138 = 312 (visible clipped width).
 * 1.6 = CIRCLE_BAND_RADIUS_SCALE (the literal at 0x50208).
 *
 * The original has no explicit RET: on loop exit (JGE 0x21DAD) it tail-
 * jumps into the shared POP EBP/EDI/ESI/EBX + RET that the orphan fn
 * @ 0x21BD0 ends with (same PUSH EBX/ESI/EDI/EBP frame shape, so Watcom
 * merges the register-restore epilogue); the C equivalent is the loop
 * simply running to completion.
 *
 * 5 callers (6 sites): fd2_play_variant_b_slide_pre_effect (x2),
 * fd2_animate_warp_teleport_char, fd2_animate_warp_out_collapse,
 * fd2_animate_warp_in_expand, fd2_cast_screen_wide_spell_with_fade.
 * ---------------------------------------------------------------- */
void fd2_render_filled_circle_band_anim(uint32 col_center, uint32 bottom_row,
                                        uint32 radius_factor, int top_row,
                                        int row_loop_end, int palette_remap_src)
{
    uint32 half_width;
    uint32 left_clip;
    uint32 right_off;
    uint32 row_ptr;

    fd2_render_circle_anim_row(col_center, bottom_row, radius_factor, 0x10,
                               top_row, row_loop_end, (uint8 *)palette_remap_src);
    fd2_composite_all_chars_overlay();
    fd2_render_circle_anim_row(col_center, bottom_row, radius_factor, 0x10,
                               bottom_row, row_loop_end, (uint8 *)palette_remap_src);

    half_width = (uint32)(int32)((double)(int32)radius_factor *
                                 CIRCLE_BAND_RADIUS_SCALE);

    left_clip = col_center - half_width;
    right_off = half_width;
    if ((int32)left_clip < 0) {
        left_clip = 0;
        right_off = col_center;
    }
    if ((int)BATTLE_VIEW_WIDTH - 1 < (int32)(half_width + col_center)) {
        half_width = BATTLE_VIEW_WIDTH - col_center;
    }

    row_ptr = left_clip + (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
              (uint32)top_row * WORK_AREA_PITCH;
    for (; top_row < (int32)bottom_row; top_row++) {
        fd2_apply_palette_remap_run(palette_remap_src, half_width + right_off,
                                    (uint8 *)row_ptr);
        row_ptr += WORK_AREA_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_composite_battle_frame_zero @ 0x22BB7 (2 reaching entry sites)
 *
 * Zero-arg dispatch helper: recomposite the battle frame with the
 * palette-cycle-advancing variant (skip_palette_cycle == 0). The whole
 * body is just `PUSH 0x0; CALL fd2_composite_battle_frame`.
 *
 * In the binary the body is immediately followed by a shared epilogue
 * (0x22BBE..0x22BC5: ADD ESP,4 / POP EBP / POP EDI / POP ESI / POP EBX /
 * RET) that restores the *parent's* saved registers — entry 0x22BB7 pops
 * those registers without ever pushing them at entry, relying on the
 * reaching frame to have saved them. The two reaching sites are
 * fd2_cast_status_cure_spell (conditional tail-JMP @ 0x22B49) and
 * fd2_play_chapter_21_hidden_stage_unlock_cinematic (unconditional CALL @ 0x244B1);
 * the +0x22BBE label is additionally reused as a folded epilogue by many
 * other functions (pure Watcom epilogue-fold, no source-level meaning).
 *
 * Layer-2 equivalent: emit only the body as a plain no-arg helper; the
 * compiler regenerates each reaching parent's own register-restore
 * epilogue, which is exactly what the shared POP sequence performed.
 * Takes no arguments (__cdecl, param_count=0).
 * ---------------------------------------------------------------- */
void fd2_composite_battle_frame_zero(void)
{
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_render_summon_aura_sprite_ring @ 0x262EF
 *
 * Hit-segment handler of entry 1 of
 * data_fd2_battle_spell_cast_cinematic_phase_handler_table (no direct
 * caller; fd2_play_spell_cast_sequence and fd2_animate_spell_hit_cinematic
 * call it through the table). A ring of SUMMON_AURA_RING_SLOT_COUNT
 * sprites, one per slot, plays SUMMON_AURA_RING_FRAME_COUNT frames with
 * staggered starts; the frame counter of ring slot i is
 * data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i + 7]
 * (the array's slots 0..6 belong to
 * fd2_tick_summon_spell_setup_pre_animation_8slot). A slot draws while
 * 0 <= frame counter < SUMMON_AURA_RING_FRAME_COUNT.
 *
 * Ring position k is drawn at
 *   dst_buf_base + 0x50 + x_off[k] + row_mul[k] * row_stride
 * (0x50: the ring centre is 80 pixels right of dst_buf_base); when the
 * caster is on TEAM_ENEMY every x offset moves 0x94 pixels to the right.
 * Slots 0..3 draw their own frame at their own position; slots 4..7 draw
 * the second sprite group (frame + SUMMON_AURA_RING_FRAME_COUNT) at the
 * opposite position (i + 4) % SUMMON_AURA_RING_SLOT_COUNT.
 *
 * phase takes the values of enum spell_cast_phase; only the low byte of
 * the pushed dword is read (0x26358). The other phases do nothing and
 * return 0:
 *   CAST_PHASE_HIT_BEGIN : frame counter of slot i = -2 * i; returns 0x1F,
 *                          the frame count of the hit segment.
 *   CAST_PHASE_HIT_BACK  : draws slots 0..3, then slots 4..7. Returns 0.
 *   CAST_PHASE_HIT_FRONT : the same with the two halves swapped (slots
 *                          0..3 draw the second group at the opposite
 *                          position, slots 4..7 their own frame at their
 *                          own position), then advances every counter and
 *                          plays the chime of a slot whose counter reaches
 *                          5; returns 1 when a counter reaches 9 (the
 *                          damage frame), otherwise 0.
 *
 * The arrays are initialised and the team shift applied before the phase
 * is tested, so every phase pays for them although only BACK and FRONT
 * read them.
 * ---------------------------------------------------------------- */
int fd2_render_summon_aura_sprite_ring(int caster_unit_id, int sprite_sheet,
                                       int dst_buf_base, int row_stride,
                                       uint8 phase)
{
    /* done_flag is declared and cleared first: the original clears it
     * (0x26304) before copying the ring tables. The two arrays' initial
     * values are at 0x52420 and 0x52440 (copied 0x2630C-0x26328). */
    int done_flag = 0;
    int x_off[SUMMON_AURA_RING_SLOT_COUNT] = { -59, -39, 0, 39, 55, 39, 0, -39 };
    int row_mul[SUMMON_AURA_RING_SLOT_COUNT] = { -10, -24, -30, -24, -10, 4, 10, 4 };
    int i;
    int j;
    int pos;    /* offset of the drawn slot from dst_buf_base */

    if (data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team
        == TEAM_ENEMY) {
        for (i = 0; i < (int)SUMMON_AURA_RING_SLOT_COUNT; i++) {
            x_off[i] += 0x94;   /* enemy caster: shift the ring right */
        }
    }

    if (phase == CAST_PHASE_HIT_BEGIN) {
        for (i = 0; i < (int)SUMMON_AURA_RING_SLOT_COUNT; i++) {
            data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i + 7]
                = -i * 2;   /* negate, then double: 0x26366-0x2636A */
        }
        return 0x1f;
    }

    if (phase == CAST_PHASE_HIT_BACK) {
        /* slots 0..3: own frame, own position */
        for (i = 0; i < 4; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] < (int)SUMMON_AURA_RING_FRAME_COUNT) {
                /* the offset is summed before the arguments are pushed,
                 * dst_buf_base after them: 0x263AD-0x263C1 */
                pos = row_mul[i] * row_stride + x_off[i] + 0x50;
                fd2_blit_indexed_sprite(
                    (uint32)sprite_sheet,
                    (uint32)data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                        i + 7],
                    pos + dst_buf_base,
                    row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }
        /* slots 4..7: second group, opposite position */
        for (; i < (int)SUMMON_AURA_RING_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] < (int)SUMMON_AURA_RING_FRAME_COUNT) {
                j = (i + 4) % (int)SUMMON_AURA_RING_SLOT_COUNT;
                pos = row_mul[j] * row_stride + x_off[j] + 0x50;
                fd2_blit_indexed_sprite(
                    (uint32)sprite_sheet,
                    (uint32)(data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                        i + 7] + SUMMON_AURA_RING_FRAME_COUNT),
                    pos + dst_buf_base,
                    row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }
        return 0;
    }

    if (phase == CAST_PHASE_HIT_FRONT) {
        /* slots 0..3: second group, opposite position */
        for (i = 0; i < 4; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] < (int)SUMMON_AURA_RING_FRAME_COUNT) {
                j = (i + 4) % (int)SUMMON_AURA_RING_SLOT_COUNT;
                pos = row_mul[j] * row_stride + x_off[j] + 0x50;
                fd2_blit_indexed_sprite(
                    (uint32)sprite_sheet,
                    (uint32)(data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                        i + 7] + SUMMON_AURA_RING_FRAME_COUNT),
                    pos + dst_buf_base,
                    row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }
        /* slots 4..7: own frame, own position */
        for (; i < (int)SUMMON_AURA_RING_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] < (int)SUMMON_AURA_RING_FRAME_COUNT) {
                pos = row_mul[i] * row_stride + x_off[i] + 0x50;
                fd2_blit_indexed_sprite(
                    (uint32)sprite_sheet,
                    (uint32)data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                        i + 7],
                    pos + dst_buf_base,
                    row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }
        for (i = 0; i < (int)SUMMON_AURA_RING_SLOT_COUNT; i++) {
            data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i + 7]
                += 1;
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] == 9) {
                done_flag = 1;
            }
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[
                    i + 7] == 5) {
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
            }
        }
        return done_flag;
    }

    return 0;
}

/* Background-animation flip flag (0x53A40). Every-other-frame toggle used by
   the battle tile-map compositor to swap animated tile sprites. Owned and
   driven by fd2_composite_battle_tile_map, which toggles it (flag ^= 1) once
   per BIOS-tick change; readers add it (or it*2) onto the tile id. Storage is
   a 32-bit slot read as a dword; the writer touches only the low byte (the
   value never leaves 0/1), so the upper bytes stay zero. Established at
   runtime, zero-initialized. */
uint32 data_fd2_graphics_bg_anim_flip_flag;

/* Per-frame BIOS-tick latches owned by fd2_composite_battle_tile_map (it reads
 * then writes each on a tick change). All three are game-written scratch state
 * (verified WRITE xrefs) -> mutable, zero-initialised; each holds a BIOS tick sign-extended to a dword. */
int32 data_fd2_battle_tile_anim_last_advance_tick;       /* 0x539F4 */
int32 data_fd2_battle_bg_anim_last_advance_tick;         /* 0x539F8 */
int32 data_fd2_graphics_battle_compose_flip_tick_latch;  /* 0x53A00 */

/* ----------------------------------------------------------------
 * fd2_composite_battle_tile_map @ 0x11EEE (22 callers)
 *
 * Composite the battle map's tile layer onto the destination buffer
 * with chapter-aware background animation. First rendering pass of
 * fd2_composite_battle_frame.
 *
 * Signature (true 6-param order, confirmed by all 22 callers which pass
 * (ws, 456, 13, 8, origin_x, origin_y)):
 *   dst_buf       -- render workspace base
 *   dst_stride    -- destination/workspace pitch (456 = 0x1C8)
 *   n_cols        -- per-row tile count (inner loop bound, 13)
 *   n_rows        -- tile-row count (outer loop bound, 8)
 *   win_origin_x  -- battle view window origin tile X
 *   win_origin_y  -- battle view window origin tile Y
 * (Ghidra's decompiler scrambled these into param_1..3 + dst_buf/
 *  dst_stride/n_cols; the ESP-relative arg offsets and the caller call
 *  sites give the true order above.)
 *
 * Setup (animation tick management):
 *   if BIOS tick (signed word @ 0x46C) changed since last call:
 *     bg_anim_flip_flag ^= 1   (every-other-frame flip for tile swaps)
 *     compose_flip_tick_latch = current tick
 *
 * Chapter-specific background source (current_chapter_id dispatch):
 *   Chapters 9, 0x18, 0x19, 0x1C, 0x1D (animated):
 *     if tick changed: blit animated bg into static work buffer via the
 *       per-row offset table indexed by bg_animation_frame_idx (0..15);
 *       advance + wrap that index at 0x10.
 *     src = animated_bg_buffer; src_stride = 0x140.
 *   Chapters 0x11, 0x15, 0x16, 0x1B (extra-wide parallax):
 *     src = static_bg_buffer + (walk_anim_y_scroll/3)*stride
 *           + walk_anim_x_scroll/2 + win_origin_y*stride*2 + win_origin_x*3
 *     src_stride = 0x1CE (0x11/0x1B) or 0x198 (others).
 *   Chapter 0x17 (text-screen background):
 *     if tick changed: fd2_scroll_text_screen_up_by_lines(0).
 *     src = static_bg_buffer; src_stride = 0x138.
 *   Default: skip the background blit entirely (goto the tile pass).
 *
 * If a source resolved: fd2_blit_rectangle(dst + clip/scroll offset,
 *   dst_stride, src, src_stride, 0x138, 0xC0) -- 312x192 visible area.
 *
 * Tile-animation sub-counter (data_fd2_battle_tile_map_anim_frame_counter):
 *   forced_tile_anim_frame == -1 (free-running): advance once every 3
 *     BIOS ticks, wrapping at 0x14 (20 frames). Else: lock to the forced
 *     value.
 *   palette_remap = tile_anim_table_base
 *                 + *(tile_anim_table_base + 6
 *                     + tile_anim_palette_phase_lookup[counter]*4)
 *
 * Per-tile loop (n_rows x n_cols):
 *   pTile_meta = tile_map_ptr + ((row + win_origin_y)*map_width
 *                                 + win_origin_x)*4 + 4
 *   tile_id = meta.word[2] & 0x3FF; flags = attr_buffer[tile_id*4]
 *     flags & 0x08 : tile_id += bg_anim_flip_flag * 2
 *     flags & 0x10 : tile_id += chapter_ambient_palette_anim_idx / 2
 *     flags & 0x04 : tile_id += bg_anim_flip_flag
 *   sprite = scene_snapshot + *(scene_snapshot + 6 + tile_id*4)
 *   meta.byte[7] == -1 : passthrough blit; else remap blit (palette_remap)
 *
 * One of the hottest functions in the battle render path. __cdecl
 * (caller cleans 6 stack args; all callees __cdecl). No callee return
 * value is consumed (no EAX-after-CALL reads).
 * ---------------------------------------------------------------- */
void fd2_composite_battle_tile_map(uint32 dst_buf, uint32 dst_stride,
                                   uint32 n_cols, uint32 n_rows,
                                   uint32 win_origin_x, uint32 win_origin_y)
{
    int32 cur_tick;
    uint32 src_stride;
    uint32 bg_src;
    uint32 dst_off;
    uint32 base_off;
    int32 palette_remap;
    uint32 row_iter;
    int32 col_iter;
    uint32 pTile_meta;
    uint32 pDst_row;
    uint32 tile_id;
    uint8 tile_attr_flags;
    int32 tile_id_adjust;
    uint32 pTile_sprite;

    cur_tick = (int32)(int16)BIOS_TICK_WORD;
    if (cur_tick != data_fd2_graphics_battle_compose_flip_tick_latch) {
        data_fd2_graphics_bg_anim_flip_flag ^= 1;
        data_fd2_graphics_battle_compose_flip_tick_latch = cur_tick;
    }

    if (data_fd2_chapter_current_chapter_id == CH10 ||
        data_fd2_chapter_current_chapter_id == CH25 ||
        data_fd2_chapter_current_chapter_id == CH26 ||
        data_fd2_chapter_current_chapter_id == CH29 ||
        data_fd2_chapter_current_chapter_id == CH30) {
        cur_tick = (int32)(int16)BIOS_TICK_WORD;
        if (cur_tick != data_fd2_battle_bg_anim_last_advance_tick) {
            fd2_blit_buffer_with_per_row_offset(
                (uint32)data_fd2_graphics_static_bg_buffer_ptr,
                (uint32 *)data_fd2_graphics_animated_bg_buffer_ptr,
                data_fd2_graphics_bg_animation_frame_idx);
            data_fd2_battle_bg_anim_last_advance_tick = cur_tick;
            data_fd2_graphics_bg_animation_frame_idx += 1;
            if (data_fd2_graphics_bg_animation_frame_idx == sizeof(data_fd2_graphics_shimmer_offset_table_16b)) {
                data_fd2_graphics_bg_animation_frame_idx = 0;
            }
        }
        src_stride = SCREEN_PITCH;
        dst_off = data_fd2_battle_compose_walk_step_sub_pixel_offset +
                  dst_buf + data_fd2_battle_compose_left_edge_clip_offset;
        base_off = data_fd2_battle_compose_parallax_scroll_y_rows * WORK_AREA_PITCH;
        bg_src = (uint32)data_fd2_graphics_animated_bg_buffer_ptr;
    } else if (data_fd2_chapter_current_chapter_id == CH18 ||
               data_fd2_chapter_current_chapter_id == CH22 ||
               data_fd2_chapter_current_chapter_id == CH23 ||
               data_fd2_chapter_current_chapter_id == CH28) {
        if (data_fd2_chapter_current_chapter_id == CH18 ||
            data_fd2_chapter_current_chapter_id == CH28) {
            src_stride = PARALLAX_BG_WIDTH_CH18_CH28;
        } else {
            src_stride = PARALLAX_BG_WIDTH_CH22_CH23;
        }
        bg_src = (uint32)data_fd2_graphics_static_bg_buffer_ptr +
                 (uint32)(data_fd2_battle_walk_anim_y_scroll_rows / 3) * src_stride +
                 (uint32)(data_fd2_battle_walk_anim_x_scroll_offset / 2) +
                 win_origin_y * src_stride * 2 + win_origin_x * 3;
        dst_off = dst_buf + data_fd2_battle_compose_left_edge_clip_offset +
                  data_fd2_battle_compose_walk_step_sub_pixel_offset;
        base_off = data_fd2_battle_compose_parallax_scroll_y_rows * WORK_AREA_PITCH;
    } else if (data_fd2_chapter_current_chapter_id == CH24) {
        cur_tick = (int32)(int16)BIOS_TICK_WORD;
        if (cur_tick != data_fd2_battle_bg_anim_last_advance_tick) {
            fd2_scroll_text_screen_up_by_lines(TEXT_SCROLL_RUN_PENDING);
            data_fd2_battle_bg_anim_last_advance_tick = cur_tick;
        }
        src_stride = BATTLE_VIEW_PITCH;
        dst_off = data_fd2_battle_compose_walk_step_sub_pixel_offset +
                  dst_buf + data_fd2_battle_compose_left_edge_clip_offset;
        base_off = data_fd2_battle_compose_parallax_scroll_y_rows * WORK_AREA_PITCH;
        bg_src = (uint32)data_fd2_graphics_static_bg_buffer_ptr;
    } else {
        goto tile_pass;
    }

    fd2_blit_rectangle(base_off + dst_off, dst_stride, bg_src, src_stride,
                       BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);

tile_pass:
    if (data_fd2_graphics_forced_tile_anim_frame == (uint32)TILE_ANIM_FRAME_NOT_FORCED) {
        cur_tick = (int32)(int16)BIOS_TICK_WORD;
        if (cur_tick - data_fd2_battle_tile_anim_last_advance_tick > (int)TILE_ANIM_ADVANCE_TICK_GAP ||
            cur_tick < data_fd2_battle_tile_anim_last_advance_tick) {
            data_fd2_battle_tile_map_anim_frame_counter += 1;
            if (data_fd2_battle_tile_map_anim_frame_counter == sizeof(data_fd2_graphics_tile_anim_palette_phase_lookup)) {
                data_fd2_battle_tile_map_anim_frame_counter = 0;
            }
            data_fd2_battle_tile_anim_last_advance_tick = cur_tick;
        }
    } else {
        data_fd2_battle_tile_map_anim_frame_counter =
            data_fd2_graphics_forced_tile_anim_frame;
    }

    palette_remap =
        *(int32 *)(data_fd2_tile_anim_table_base + 6 +
                   (uint32)data_fd2_graphics_tile_anim_palette_phase_lookup
                       [data_fd2_battle_tile_map_anim_frame_counter] * 4) +
        data_fd2_tile_anim_table_base;

    for (row_iter = 0; (int32)row_iter < (int32)n_rows; row_iter++) {
        pDst_row = dst_buf + row_iter * dst_stride * TILE_SIZE;
        pTile_meta = ((row_iter + win_origin_y) * data_fd2_battle_map_width_tiles +
                      win_origin_x) * sizeof(battle_tile) + (uint32)data_fd2_battle_tile_map_ptr + offsetof(battle_tile_map, tiles);

        for (col_iter = 0; col_iter < (int32)n_cols; col_iter++) {
            tile_id = (uint32)(*(uint16 *)pTile_meta & BATTLE_TILE_ID_MASK);
            tile_attr_flags =
                *(uint8 *)(tile_id * 4 + (uint32)data_fd2_tile_attribute_flags_buffer_ptr);

            if ((tile_attr_flags & TILE_ATTR_ANIM_STEP_2) != 0) {
                tile_id_adjust = (int32)data_fd2_graphics_bg_anim_flip_flag * 2;
                tile_id += (uint32)tile_id_adjust;
            } else if ((tile_attr_flags & TILE_ATTR_ANIM_AMBIENT) != 0) {
                tile_id_adjust =
                    data_fd2_graphics_chapter_ambient_palette_anim_idx / 2;
                tile_id += (uint32)tile_id_adjust;
            } else if ((tile_attr_flags & TILE_ATTR_ANIM_STEP_1) != 0) {
                tile_id += data_fd2_graphics_bg_anim_flip_flag;
            }

            pTile_sprite =
                (uint32)*(int32 *)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr + 6 +
                                   tile_id * 4) +
                (uint32)data_fd2_battle_scene_tile_gfx_ptr;

            if (*(int8 *)(pTile_meta + 3) == (int)(int8)BATTLE_TILE_NOT_IN_RANGE) {
                fd2_tile_blit_24x24_passthrough(pTile_sprite, pDst_row,
                                                dst_stride);
            } else {
                fd2_tile_blit_24x24_remap(pTile_sprite, pDst_row, dst_stride,
                                          (uint32)palette_remap);
            }

            pDst_row += TILE_SIZE;
            pTile_meta += sizeof(battle_tile);
        }
    }
}

/*
 * aniwalk.c — field walk-step + status/menu panel slide-step animations
 */

#include "fd2.h"
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_tick_tile_event_animations @ 0x12263
 *
 * Redraw every taken chest open: for each tile of the battle map whose
 * tile attribute is a chest (pickup class TILE_ATTR_PICKUP_CHEST) and
 * whose tile event is marked taken in
 * data_fd2_field_map_tile_event_consumed_flags_ptr, advance the tile id
 * to the next tile (the open chest) and clear the tile's flags byte, so
 * the tile no longer carries a tile event number. Tiles of the other
 * pickup class (TILE_ATTR_PICKUP_BURIED) are left unchanged.
 *
 * Called once after a tile event is marked taken, not every frame:
 * field pickups, the enemy event-tile action, scripted chapter pickups
 * and the engine init after loading a save.
 *
 * The tile id is advanced as the whole tile word (INC word at 0x122CD):
 * a tile id of BATTLE_TILE_ID_MASK would carry into the path weight
 * bits. The flags byte is cleared whole, battle marks included.
 * ---------------------------------------------------------------- */
void fd2_tick_tile_event_animations(void)
{
    int row;
    int col;
    tile_info info;
    int tile_event;     /* int: loaded into EDX right after the call (0x12299) */
    uint8 attr_flags;
    battle_tile *tile;

    for (row = 0; row < data_fd2_battle_map_height_tiles; row++) {
        for (col = 0; col < data_fd2_battle_map_width_tiles; col++) {
            fd2_read_tile_attribute_at_pos(col, row, &info);
            tile_event = info.tile_event;
            attr_flags = info.attr.flags;
            /* (int) masks: MOV AL / AND AL,0x60 / CMP AL,0x20 at 0x1229E-0x122A4 */
            if ((attr_flags & (int)TILE_ATTR_PICKUP_MASK) == (int)TILE_ATTR_PICKUP_CHEST &&
                data_fd2_field_map_tile_event_consumed_flags_ptr[tile_event] != 0) {
                /* pointer + index * size + member offset, as at 0x122B5-0x122CA */
                tile = (battle_tile *)((uint8 *)data_fd2_battle_tile_map_ptr +
                    (data_fd2_battle_map_width_tiles * row + col) * (int)sizeof(battle_tile) +
                    offsetof(battle_tile_map, tiles));
                tile->tile_word++;
                tile->flags = 0;
            }
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_walk_step_down @ 0x12EAA
 *
 * Walk the unit data_fd2_battle_runtime_char_array_ptr[char_idx] one tile
 * down (pos_y + 1), animated over WALK_STEP_FRAME_COUNT frames of one BIOS
 * tick each. Sets facing to FACING_DOWN first.
 *
 * The view follows the unit: when the unit already stands more than
 * BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1 rows below the view
 * origin and the view has not reached the bottom of the map, the view
 * scrolls down one tile with the step; otherwise the battle cursor moves
 * down one row on screen instead. While scrolling, each frame composes one
 * extra row of tiles below the view and copies the view to the screen from
 * WALK_STEP_PIXELS_PER_FRAME pixel rows further down the work area.
 *
 * Each frame: footstep sound, palette cycling, unit walk_phase = frame
 * number (1 to 6), chapter palette animation, compose tiles and units,
 * copy to the screen, wait one tick. Afterwards the unit's pos_y, the view
 * origin (when scrolling) and data_fd2_battle_cursor_world_y advance,
 * walk_phase and the scroll globals return to 0, and the event of the tile
 * under the cursor is checked with TILE_EVENT_TRIGGER_STEP_ON.
 *
 * char_idx is not range checked. No return value.
 * ---------------------------------------------------------------- */
void fd2_walk_step_down(uint32 char_idx)
{
    runtime_char *unit;
    int frame;
    uint32 pos_y;
    uint32 scroll_step;      /* work-area bytes the copied view moves per frame */
    uint32 view_shift;       /* tiles the view origin moves with this step */
    uint32 view_src_offset;  /* work-area offset the screen copy starts at */

    scroll_step = 0;
    view_shift = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + char_idx;
    pos_y = (uint32)unit->pos_y;
    unit->facing = FACING_DOWN;
    view_src_offset = WORK_AREA_VIEW_OFFSET;
    data_fd2_battle_walk_anim_y_scroll_rows = 0;

    if ((int)(pos_y - data_fd2_battle_view_window_origin_y) >
            (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1) &&
        data_fd2_battle_map_height_tiles -
            data_fd2_battle_view_window_height_tiles !=
            data_fd2_battle_view_window_origin_y) {
        scroll_step = WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH;
        view_shift = 1;
    } else {
        data_fd2_battle_cursor_screen_y++;
    }

    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {
        fd2_tick_walk_step_footstep_sfx(char_idx);
        fd2_update_palette_cycle_anim();
        unit->walk_phase = (uint8)frame;
        fd2_tick_chapter_palette_animation();
        data_fd2_battle_compose_walk_step_sub_pixel_offset += scroll_step;
        data_fd2_battle_walk_anim_y_scroll_rows += view_shift;
        /* One call per branch, as the original has (0x12F98-0x12FC0 and
         * 0x12FC5-0x12FD3); only the row count differs. */
        if (scroll_step == 0) {
            fd2_composite_battle_tile_map(
                (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
        } else {
            /* Scrolling uncovers the row of tiles below the view. */
            fd2_composite_battle_tile_map(
                (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
        }
        fd2_composite_all_chars_overlay();
        view_src_offset += scroll_step;
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + view_src_offset,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_one_bios_tick();
    }

    pos_y++;
    unit->pos_y = (uint8)pos_y;
    data_fd2_battle_view_window_origin_y += view_shift;
    data_fd2_battle_cursor_world_y++;
    unit->walk_phase = 0;
    data_fd2_battle_compose_walk_step_sub_pixel_offset = 0;
    data_fd2_battle_walk_anim_y_scroll_rows = 0;

    fd2_check_tile_event_post_action(
        data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, TILE_EVENT_TRIGGER_STEP_ON);
}

/* ----------------------------------------------------------------
 * fd2_walk_step_left @ 0x1300D
 *
 * Walk the unit data_fd2_battle_runtime_char_array_ptr[char_idx] one tile
 * left (pos_x - 1), animated over WALK_STEP_FRAME_COUNT frames of one BIOS
 * tick each. Sets facing to FACING_LEFT first. The per-frame sequence and
 * the end-of-step updates are those of fd2_walk_step_down, on the x axis.
 *
 * When the unit stands fewer than BATTLE_CURSOR_SCROLL_MARGIN columns from
 * the view origin and the view is not at the left edge of the map, the
 * view scrolls left one tile with the step: the screen copy starts
 * WALK_STEP_PIXELS_PER_FRAME pixels further left each frame. Otherwise the
 * battle cursor moves left one column on screen.
 *
 * Whether scrolling or not, every frame composes one extra column of tiles
 * to the left of the view, starting at view origin x - 1, with
 * data_fd2_battle_compose_left_edge_clip_offset set to TILE_SIZE for the
 * duration of the compose call so the background lands at the view itself.
 * data_fd2_battle_walk_anim_x_scroll_offset starts at
 * WALK_STEP_FRAME_COUNT and counts down to 0 while scrolling.
 *
 * char_idx is not range checked. No return value.
 * ---------------------------------------------------------------- */
void fd2_walk_step_left(uint32 char_idx)
{
    runtime_char *unit;
    uint32 pos_x;
    int frame;
    uint32 scroll_step;      /* work-area bytes the copied view moves per frame */
    uint32 view_shift;       /* tiles the view origin moves with this step */
    uint32 view_src_offset;  /* work-area offset the screen copy starts at */

    scroll_step = 0;
    view_shift = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + char_idx;
    pos_x = (uint32)unit->pos_x;
    unit->facing = FACING_LEFT;
    view_src_offset = WORK_AREA_VIEW_OFFSET;
    data_fd2_battle_walk_anim_x_scroll_offset = WALK_STEP_FRAME_COUNT;

    if ((int)(pos_x - data_fd2_battle_view_window_origin_x) <
            (int)BATTLE_CURSOR_SCROLL_MARGIN &&
        data_fd2_battle_view_window_origin_x != 0) {
        scroll_step = -WALK_STEP_PIXELS_PER_FRAME;
        view_shift = (uint32)-1;
    } else {
        data_fd2_battle_cursor_screen_x--;
    }

    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {
        fd2_tick_walk_step_footstep_sfx(char_idx);
        fd2_update_palette_cycle_anim();
        unit->walk_phase = (uint8)frame;
        fd2_tick_chapter_palette_animation();
        data_fd2_battle_compose_left_edge_clip_offset = TILE_SIZE;
        data_fd2_battle_compose_walk_step_sub_pixel_offset += scroll_step;
        data_fd2_battle_walk_anim_x_scroll_offset += view_shift;
        /* One column further left than the view, 14 columns wide. */
        fd2_composite_battle_tile_map(
            (uint32)data_fd2_graphics_work_area_ptr + (WORK_AREA_VIEW_OFFSET - TILE_SIZE),
            WORK_AREA_PITCH, BATTLE_VIEW_COLS + 1, BATTLE_VIEW_ROWS,
            data_fd2_battle_view_window_origin_x - 1,
            data_fd2_battle_view_window_origin_y);
        data_fd2_battle_compose_left_edge_clip_offset = 0;
        fd2_composite_all_chars_overlay();
        view_src_offset += scroll_step;
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + view_src_offset,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_one_bios_tick();
    }

    pos_x--;
    unit->pos_x = (uint8)pos_x;
    data_fd2_battle_view_window_origin_x += view_shift;
    data_fd2_battle_cursor_world_x--;
    unit->walk_phase = 0;
    data_fd2_battle_compose_walk_step_sub_pixel_offset = 0;
    data_fd2_battle_walk_anim_x_scroll_offset = 0;

    fd2_check_tile_event_post_action(
        data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, TILE_EVENT_TRIGGER_STEP_ON);
}

/* ----------------------------------------------------------------
 * fd2_walk_step_up @ 0x13185
 *
 * Walk the unit data_fd2_battle_runtime_char_array_ptr[char_idx] one tile
 * up (pos_y - 1), animated over WALK_STEP_FRAME_COUNT frames of one BIOS
 * tick each. Sets facing to FACING_UP first. The per-frame sequence and
 * the end-of-step updates are those of fd2_walk_step_down.
 *
 * When the unit stands fewer than BATTLE_CURSOR_SCROLL_MARGIN rows from the
 * view origin and the view is not at the top of the map, the view scrolls
 * up one tile with the step: the screen copy starts
 * WALK_STEP_PIXELS_PER_FRAME pixel rows further up each frame. Otherwise
 * the battle cursor moves up one row on screen.
 *
 * Every frame composes BATTLE_VIEW_ROWS + 1 rows of tiles. With the view
 * at the top of the map they start at the view origin (the extra row is
 * below the view). Otherwise they start one row above it, at view origin
 * y - 1, with data_fd2_battle_compose_parallax_scroll_y_rows set to
 * TILE_SIZE for the duration of the compose call so the background lands
 * at the view itself. data_fd2_battle_walk_anim_y_scroll_rows starts at
 * WALK_STEP_FRAME_COUNT unless the view is at the top of the map, and
 * counts down to 0 while scrolling.
 *
 * Called by fd2_walk_path_animation_loop and, twice, by
 * fd2_chapter_01_init. char_idx is not range checked. No return value.
 * ---------------------------------------------------------------- */
void fd2_walk_step_up(uint32 char_idx)
{
    runtime_char *unit;
    int frame;
    uint32 pos_y;
    uint32 scroll_step;      /* work-area bytes the copied view moves per frame */
    uint32 view_shift;       /* tiles the view origin moves with this step */
    uint32 view_src_offset;  /* work-area offset the screen copy starts at */

    scroll_step = 0;
    view_shift = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + char_idx;
    pos_y = (uint32)unit->pos_y;
    unit->facing = FACING_UP;
    view_src_offset = WORK_AREA_VIEW_OFFSET;

    if (data_fd2_battle_view_window_origin_y != 0) {
        data_fd2_battle_walk_anim_y_scroll_rows = WALK_STEP_FRAME_COUNT;
    } else {
        data_fd2_battle_walk_anim_y_scroll_rows = 0;
    }

    if ((int)(pos_y - data_fd2_battle_view_window_origin_y) <
            (int)BATTLE_CURSOR_SCROLL_MARGIN &&
        data_fd2_battle_view_window_origin_y != 0) {
        scroll_step = -(WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH);
        view_shift = (uint32)-1;
    } else {
        data_fd2_battle_cursor_screen_y--;
    }

    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {
        fd2_tick_walk_step_footstep_sfx(char_idx);
        fd2_update_palette_cycle_anim();
        unit->walk_phase = (uint8)frame;
        fd2_tick_chapter_palette_animation();
        data_fd2_battle_compose_walk_step_sub_pixel_offset += scroll_step;
        data_fd2_battle_walk_anim_y_scroll_rows += view_shift;

        if (data_fd2_battle_view_window_origin_y != 0) {
            /* One row further up than the view. */
            data_fd2_battle_compose_parallax_scroll_y_rows = TILE_SIZE;
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr +
                    (WORK_AREA_VIEW_OFFSET - TILE_SIZE * WORK_AREA_PITCH),
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y - 1);
            data_fd2_battle_compose_parallax_scroll_y_rows = 0;
        } else {
            /* No row above the view: the extra row is the one below it.
             * The origin y passed is the global, which is 0 here (0x13214). */
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
        }

        fd2_composite_all_chars_overlay();
        view_src_offset += scroll_step;
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + view_src_offset,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_one_bios_tick();
    }

    pos_y--;
    unit->pos_y = (uint8)pos_y;
    data_fd2_battle_view_window_origin_y += view_shift;
    data_fd2_battle_cursor_world_y--;
    unit->walk_phase = 0;
    data_fd2_battle_compose_walk_step_sub_pixel_offset = 0;
    data_fd2_battle_walk_anim_y_scroll_rows = 0;

    fd2_check_tile_event_post_action(
        data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, TILE_EVENT_TRIGGER_STEP_ON);
}

/* ----------------------------------------------------------------
 * fd2_walk_step_right @ 0x13315
 *
 * Walk the unit data_fd2_battle_runtime_char_array_ptr[char_idx] one tile
 * right (pos_x + 1), animated over WALK_STEP_FRAME_COUNT frames of one BIOS
 * tick each. Sets facing to FACING_RIGHT first. The per-frame sequence and
 * the end-of-step updates are those of fd2_walk_step_down, on the x axis.
 *
 * When the unit already stands more than
 * BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1 columns right of the
 * view origin and the view has not reached the right edge of the map, the
 * view scrolls right one tile with the step; otherwise the battle cursor
 * moves right one column on screen. While scrolling, each frame composes
 * one extra column of tiles right of the view and copies the view to the
 * screen from WALK_STEP_PIXELS_PER_FRAME pixels further right in the work
 * area; data_fd2_battle_walk_anim_x_scroll_offset counts up from 0.
 *
 * char_idx is not range checked. No return value.
 * ---------------------------------------------------------------- */
void fd2_walk_step_right(uint32 char_idx)
{
    runtime_char *unit;
    int frame;
    uint32 pos_x;
    uint32 scroll_step;      /* work-area bytes the copied view moves per frame */
    uint32 view_shift;       /* tiles the view origin moves with this step */
    uint32 view_src_offset;  /* work-area offset the screen copy starts at */

    scroll_step = 0;
    view_shift = 0;
    unit = data_fd2_battle_runtime_char_array_ptr + char_idx;
    pos_x = (uint32)unit->pos_x;
    unit->facing = FACING_RIGHT;
    view_src_offset = WORK_AREA_VIEW_OFFSET;
    data_fd2_battle_walk_anim_x_scroll_offset = 0;

    if ((int)(pos_x - data_fd2_battle_view_window_origin_x) >
            (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1) &&
        data_fd2_battle_map_width_tiles -
            data_fd2_battle_view_window_width_tiles !=
            data_fd2_battle_view_window_origin_x) {
        scroll_step = WALK_STEP_PIXELS_PER_FRAME;
        view_shift = 1;
    } else {
        data_fd2_battle_cursor_screen_x++;
    }

    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {
        fd2_tick_walk_step_footstep_sfx(char_idx);
        fd2_update_palette_cycle_anim();
        unit->walk_phase = (uint8)frame;
        fd2_tick_chapter_palette_animation();
        data_fd2_battle_compose_walk_step_sub_pixel_offset += scroll_step;
        data_fd2_battle_walk_anim_x_scroll_offset += view_shift;
        /* One call per branch, as the original has (0x13402-0x1342A and
         * 0x1342F-0x1343F); only the column count differs. */
        if (scroll_step == 0) {
            fd2_composite_battle_tile_map(
                (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
        } else {
            /* Scrolling uncovers the column of tiles right of the view. */
            fd2_composite_battle_tile_map(
                (uint32)(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET),
                WORK_AREA_PITCH, BATTLE_VIEW_COLS + 1, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
        }
        fd2_composite_all_chars_overlay();
        view_src_offset += scroll_step;
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + view_src_offset,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        fd2_wait_one_bios_tick();
    }

    pos_x++;
    unit->pos_x = (uint8)pos_x;
    data_fd2_battle_view_window_origin_x += view_shift;
    data_fd2_battle_cursor_world_x++;
    unit->walk_phase = 0;
    data_fd2_battle_compose_walk_step_sub_pixel_offset = 0;
    data_fd2_battle_walk_anim_x_scroll_offset = 0;

    fd2_check_tile_event_post_action(
        data_fd2_battle_cursor_world_x,
        data_fd2_battle_cursor_world_y, TILE_EVENT_TRIGGER_STEP_ON);
}

/* ----------------------------------------------------------------
 * fd2_walk_path_animation_loop @ 0x13488
 *
 * Walks unit char_idx along a path of step_count direction bytes at
 * path_buf, one fd2_walk_step_* call (one tile, fully animated) per
 * byte. The bytes are enum facing codes written by the path search:
 * FACING_DOWN steps down, FACING_LEFT left, FACING_UP up, and any other
 * value (FACING_RIGHT, or anything above it) steps right.
 *
 * step_count is compared signed, so 0 or a negative count walks no
 * steps. char_idx is passed unchanged to every step and is not range
 * checked. Callers: fd2_ai_walk_to_target_tile and
 * fd2_player_action_menu_loop. No return value.
 * ---------------------------------------------------------------- */
void fd2_walk_path_animation_loop(uint32 char_idx, uint32 path_buf,
                                   uint32 step_count)
{
    int step_iter;
    uint32 step_dir;

    for (step_iter = 0; step_iter < (int)step_count; step_iter++) {
        /* Address arithmetic on the uint32 parameter, as the original reads
         * MOVZX EAX,[EBX+EBP] (0x134AF); a separate const uint8 * local
         * compiles to different instructions. */
        step_dir = (uint32)*(uint8 *)(path_buf + step_iter);
        if (step_dir == FACING_DOWN) {
            fd2_walk_step_down(char_idx);
        } else if (step_dir == FACING_LEFT) {
            fd2_walk_step_left(char_idx);
        } else if (step_dir == FACING_UP) {
            fd2_walk_step_up(char_idx);
        } else {
            fd2_walk_step_right(char_idx);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_step_left_main @ 0x1AF1E
 *
 * One frame of the main panel of the party status overview screen
 * sliding out past the left edge of the screen. Counterpart of
 * fd2_slide_panel_step_right_main, which slides the same panel in from
 * the right.
 *
 * src_buffer is the address of a screen-sized buffer (SCREEN_PITCH
 * bytes per row) that holds the panel where it stands when in place:
 * column 0x4B, row 0x25, PARTY_OVERVIEW_WIDE_PANEL_WIDTH bytes by
 * PARTY_OVERVIEW_MAIN_PANEL_HEIGHT rows. The panel is copied to the
 * same rows of the start of the work area, which is laid out like the
 * screen here.
 *
 * frame_idx is signed. From frame 5 up the panel is in place; below
 * that it is (4 - frame_idx) * 0x32 columns further left, so frame 4
 * is still in place and frames 3 to 0 put its left edge at column 25,
 * -25, -75 and -125. The part left of column 0 is not copied. The only
 * caller, the slide out of fd2_open_party_status_overview_screen,
 * counts frame_idx down from PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 to 0.
 * ---------------------------------------------------------------- */
void fd2_slide_panel_step_left_main(uint32 src_buffer, uint32 frame_idx)
{
    int row_bytes;
    int src_x;
    int dst_x;
    int row;

    row_bytes = PARTY_OVERVIEW_WIDE_PANEL_WIDTH;
    src_x = 0x4B;
    dst_x = 0x4B;

    if ((int)frame_idx < 5) {
        dst_x = 0x4B - (4 - (int)frame_idx) * 0x32;
        if (dst_x < 0) {
            /* skip the columns left of the screen edge */
            row_bytes += dst_x;
            src_x -= dst_x;
            dst_x = 0;
        }
    }

    /* Both positions turn into cursors in place, as in the original:
     * src_buffer is loaded into EDI on entry (0x1AF2C) and advanced
     * there (0x1AF64, 0x1AF82), and dst_x stays in EBX (0x1AF68,
     * 0x1AF88) as a byte offset into the work area. */
    src_buffer += src_x + 0x25 * SCREEN_PITCH;
    dst_x += 0x25 * SCREEN_PITCH;

    for (row = 0; row < (int)PARTY_OVERVIEW_MAIN_PANEL_HEIGHT; row++) {
        memmove(data_fd2_graphics_work_area_ptr + dst_x,
                (void *)src_buffer, (uint32)row_bytes);
        src_buffer += SCREEN_PITCH;
        dst_x += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_step_right_main @ 0x1AF99
 *
 * One frame of the main panel of the party status overview sliding in
 * from the right edge of the screen. It is the first of the four slide
 * steps that fd2_open_party_status_overview_screen calls per frame
 * while the overview opens (frames 0 to
 * PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1); fd2_slide_panel_step_left_main
 * is its counterpart for closing.
 *
 * Copies the panel, PARTY_OVERVIEW_WIDE_PANEL_WIDTH bytes by
 * PARTY_OVERVIEW_MAIN_PANEL_HEIGHT rows, from its place in src_buffer
 * (column 0x4B, row 0x25) to the same rows of the screen image at the
 * start of data_fd2_graphics_work_area_ptr. Both images have a pitch of
 * SCREEN_PITCH.
 *
 * The left edge of the panel is at column 0x113 on frame 0 and moves
 * left 0x32 columns per frame; from frame 4 on the panel is in place at
 * column 0x4B. While the right edge is past the screen width (frames 0
 * to 2) only the columns left of it are copied: each row gets shorter,
 * and the source still starts at the left edge of the panel. frame_idx
 * is compared as signed and not checked: for -1 the left edge would be
 * past the screen width and the row length -5, which memmove takes as an
 * unsigned size.
 *
 * Args:
 *   src_buffer  screen-sized image with the overview content
 *   frame_idx   frame of the slide, from 0
 * ---------------------------------------------------------------- */
void fd2_slide_panel_step_right_main(uint32 src_buffer, uint32 frame_idx)
{
    int row_bytes;
    int x_shift;
    int dst_off;
    int row;

    row_bytes = PARTY_OVERVIEW_WIDE_PANEL_WIDTH;
    if ((int)frame_idx > 4) {
        dst_off = 0x4B;
    } else {
        x_shift = (4 - (int)frame_idx) * 0x32;
        dst_off = x_shift + 0x4B;
        if (x_shift + (int)(0x4B + PARTY_OVERVIEW_WIDE_PANEL_WIDTH) > (int)SCREEN_WIDTH) {
            row_bytes = SCREEN_WIDTH - dst_off;
        }
    }

    /* Both cursors move on in the variable they start in, as in the
     * original: the parameter becomes the source row (EDI, 0x1AFA7, 0x1AFE2,
     * 0x1B002), and the column computed above becomes the offset of the
     * destination row (EBX, 0x1AFE8, 0x1B008). */
    src_buffer += PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x25);
    dst_off += 0x25 * SCREEN_PITCH;

    for (row = 0; row < (int)PARTY_OVERVIEW_MAIN_PANEL_HEIGHT; row++) {
        memmove(data_fd2_graphics_work_area_ptr + dst_off,
                (void *)src_buffer, row_bytes);
        src_buffer += SCREEN_PITCH;
        dst_off += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_step_top_small @ 0x1B019
 *
 * Party status overview screen: draw the narrow top panel for one frame
 * of its slide through the top edge of the screen. The panel is
 * PARTY_OVERVIEW_TOP_PANEL_WIDTH x PARTY_OVERVIEW_TOP_PANEL_HEIGHT pixels
 * and rests at column 0x6D, rows 0x13 to 0x23.
 *
 * src_buffer: screen-sized buffer (rows SCREEN_PITCH bytes apart) that
 *             holds the finished panel at its resting position.
 * frame_idx:  signed frame number. Below 3 nothing is drawn; from 3 to 7
 *             the top row is -5, 1, 7, 13 and 19 (0x13); above 7 the panel
 *             stays at rest. The rows above the screen are left out.
 *
 * The panel is copied into data_fd2_graphics_work_area_ptr, used here as
 * another buffer with rows SCREEN_PITCH bytes apart; the caller copies
 * that buffer to the screen. fd2_open_party_status_overview_screen counts
 * frame_idx up to slide the panel in and down to slide it out.
 * ---------------------------------------------------------------- */
void fd2_slide_panel_step_top_small(uint32 src_buffer, uint32 frame_idx)
{
    int row_count;
    int src_y;
    int dst_y;
    uint32 dst_offset;
    int row;

    row_count = PARTY_OVERVIEW_TOP_PANEL_HEIGHT;
    src_y = 0x13;

    if ((int)frame_idx < 3) return;

    if ((int)frame_idx > 7) {
        dst_y = 0x13;
    } else {
        /* The parameter itself is reused (one register, 0x1B047-0x1B056):
         * frames since the panel appeared, then the rows the panel is
         * still above its resting row, 6 for each frame left. */
        frame_idx -= 3;
        frame_idx = (4 - (int)frame_idx) * 6;
        dst_y = 0x13 - (int)frame_idx;
        if (dst_y < 0) {
            /* leave out the rows above the top edge of the screen */
            src_y -= dst_y;
            row_count += dst_y;
            dst_y = 0;
        }
    }

    /* src_buffer itself steps through the panel rows (0x1B071, 0x1B097) */
    src_buffer += PIXEL_ADDR(0, SCREEN_PITCH, 0x6D, src_y);
    dst_offset = PIXEL_ADDR(0, SCREEN_PITCH, 0x6D, dst_y);

    for (row = 0; row < row_count; row++) {
        memmove((void *)((uint32)data_fd2_graphics_work_area_ptr + dst_offset),
                (void *)src_buffer, PARTY_OVERVIEW_TOP_PANEL_WIDTH);
        src_buffer += SCREEN_PITCH;
        dst_offset += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_step_bottom_main @ 0x1B0AD
 *
 * One frame of the bottom wide strip of the party status overview
 * screen, which slides up into place from the bottom of the screen and
 * back down again.
 *
 * src_buffer is the address of a screen-sized buffer (SCREEN_PITCH
 * bytes per row) that holds the strip where it stands when in place:
 * column 0x4B, row 0x9B, PARTY_OVERVIEW_WIDE_PANEL_WIDTH bytes by
 * PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT rows. The strip is copied to
 * the same column of the start of the work area, which is laid out like
 * the screen here.
 *
 * frame_idx is signed. Below frame 5 nothing is drawn; frames 5 to 9
 * put the top row at 191, 182, 173, 164 and 155 (0x9B), 9 rows apart,
 * and from frame 9 up the strip is in place. At frame 5 the strip
 * reaches past the bottom of the screen, and the row count for that
 * case is the top row minus SCREEN_HEIGHT, a negative number, so
 * nothing is drawn at frame 5 either. The only caller,
 * fd2_open_party_status_overview_screen, counts frame_idx up from 0 to
 * PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 to slide in and back down to 0
 * to slide out.
 * ---------------------------------------------------------------- */
void fd2_slide_panel_step_bottom_main(uint32 src_buffer, uint32 frame_idx)
{
    int row_count;
    int dst_y;
    int dst_offset;
    int row;

    row_count = PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT;

    if ((int)frame_idx < 5) return;

    if ((int)frame_idx > 9) {
        dst_y = 0x9B;
    } else {
        /* The parameter itself becomes the number of frames since the
         * strip appeared, as in the original (0x1B0DD). */
        frame_idx -= 5;
        dst_y = (4 - (int)frame_idx) * 9 + 0x9B;
        if (dst_y + (int)PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT > (int)SCREEN_HEIGHT) {
            /* As in the original (0x1B102): not SCREEN_HEIGHT - dst_y.
             * The result is negative and no row is copied. */
            row_count = dst_y - SCREEN_HEIGHT;
        }
    }

    /* src_buffer turns into the source cursor in place, as in the
     * original: it is loaded into EDI on entry (0x1B0BB) and advanced
     * there (0x1B112, 0x1B135). */
    src_buffer += PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, 0x9B);
    dst_offset = PIXEL_ADDR(0, SCREEN_PITCH, 0x4B, dst_y);

    for (row = 0; row < row_count; row++) {
        memmove(data_fd2_graphics_work_area_ptr + dst_offset,
                (void *)src_buffer, PARTY_OVERVIEW_WIDE_PANEL_WIDTH);
        src_buffer += SCREEN_PITCH;
        dst_offset += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_step_bottom_small @ 0x1B14B (2 callers)
 *
 * Draws the narrow bottom strip of the party status overview into the
 * work area (data_fd2_graphics_work_area_ptr, used here as a 320x200
 * screen) for one frame of the slide. The strip is
 * PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT rows of
 * PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH bytes; its image is read from the
 * place it occupies on the finished screen (row 0xAC, column 0x81), and
 * it always lands in that same column.
 *
 *   frame_idx below 8    nothing is drawn
 *   frame_idx 8 to 0xC   top row 0xBC, 0xB8, 0xB4, 0xB0, 0xAC
 *   frame_idx above 0xC  top row 0xAC
 *
 * At frame 8 the strip would reach past the bottom of the screen. The
 * row count is then set to the top row minus SCREEN_HEIGHT, which is
 * negative, instead of to the rows that still fit, so nothing is drawn
 * and the strip first shows at frame 9.
 *
 * Both callers are loops in fd2_open_party_status_overview_screen, which
 * counts the frames up to slide the panels in and down to slide them
 * out. It passes 0 to PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 (0xB) only,
 * so the slide itself stops at row 0xB0 and the cases from 0xC on are
 * never reached. Nothing waits between two frames, so the run time of
 * this function is part of the speed of the slide.
 *
 * Args:
 *   src_buffer - 320x200 image that holds the finished panels
 *   frame_idx  - frame of the slide, compared as a signed value
 * ---------------------------------------------------------------- */
void fd2_slide_panel_step_bottom_small(uint32 src_buffer, uint32 frame_idx)
{
    int row_count;
    int dst_y;
    uint32 dst_off;
    int row;

    row_count = PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT;

    if ((int)frame_idx < 8) return;

    if ((int)frame_idx > 0xC) {
        dst_y = 0xAC;
    } else {
        /* From here on frame_idx holds the rows left to travel. The
         * original reuses the parameter (EBX, 0x1B17B-0x1B187). */
        frame_idx = (4 - (frame_idx - 8)) * 4;
        dst_y = (int)frame_idx + 0xAC;
        if (dst_y + (int)PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT > (int)SCREEN_HEIGHT) {
            row_count = dst_y - SCREEN_HEIGHT;  /* negative, 0x1B19E */
        }
    }

    /* The parameter itself walks down the source rows (EDI, 0x1B1AE). */
    src_buffer += PIXEL_ADDR(0, SCREEN_PITCH, 0x81, 0xAC);
    dst_off = dst_y * SCREEN_PITCH + 0x81;

    for (row = 0; row < row_count; row++) {
        memmove((void *)((uint32)data_fd2_graphics_work_area_ptr + dst_off),
                (void *)src_buffer, PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH);
        src_buffer += SCREEN_PITCH;
        dst_off += SCREEN_PITCH;
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_up_partial_step @ 0x1839B
 *
 * Draws the lower panel of the character status screen into a frame under
 * composition, with its top row at screen row y_offset. The panel is
 * STATUS_PANEL_LOWER_HEIGHT rows of WIDE_PANEL_WIDTH bytes; its image is
 * read from the place it occupies on the finished screen (row 0x5E, column
 * WIDE_PANEL_MARGIN), and it always lands in that same column. Rows past the
 * bottom of the screen are dropped; from y_offset SCREEN_HEIGHT on, nothing
 * is copied.
 *
 * Only the panel rows are written: the callers restore the background and
 * copy the finished frame to the screen. They call this once per animation
 * frame with y_offset = frame * 0x10 + 0x5E, so the direction of the slide
 * is the order in which they step the frame number. Nothing waits between
 * those frames: the slide runs as fast as the copying does.
 *
 * Args:
 *   y_offset       screen row of the panel's top edge, compared as signed;
 *                  the callers pass 0x5E..0xBE. A negative row is not
 *                  clipped.
 *   dst_workspace  address of the 320x200 frame being composed
 *   src_buffer     address of the 320x200 image of the finished status
 *                  screen
 * ---------------------------------------------------------------- */
void fd2_slide_panel_up_partial_step(uint32 y_offset,
                                      uint32 dst_workspace,
                                      uint32 src_buffer)
{
    int row_count;
    int row;

    row_count = STATUS_PANEL_LOWER_HEIGHT;
    if ((int)(y_offset + STATUS_PANEL_LOWER_HEIGHT) >= (int)SCREEN_HEIGHT) {
        row_count = SCREEN_HEIGHT - (int)y_offset;
    }

    /* Written as the original compiled: row * SCREEN_PITCH appears in both
     * addresses (computed after the byte count is pushed, 0x183C6-0x183D3)
     * and the column is added to dst_workspace first (0x183EC-0x183F3). */
    for (row = 0; row < row_count; row++) {
        memmove((void *)(dst_workspace + WIDE_PANEL_MARGIN + y_offset * SCREEN_PITCH
                         + row * SCREEN_PITCH),
                (void *)(src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)
                         + row * SCREEN_PITCH),
                WIDE_PANEL_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_slide_panel_down_step @ 0x1974C (9 callers)
 *
 * Draw one frame of the slide of the bottom dialog band, with the top
 * row of the band at screen row y_offset.
 *
 *   1. Copy the background snapshot
 *      (data_fd2_ui_slide_bg_snapshot_buf_ptr) over dst_workspace, one
 *      whole screen.
 *   2. Copy the band, DIALOG_BAND_HEIGHT rows of WIDE_PANEL_WIDTH
 *      bytes, from its resting place in src_buffer (row 0x70, column
 *      WIDE_PANEL_MARGIN) to row y_offset, same column, of
 *      dst_workspace. Rows below the bottom of the screen are left out;
 *      with y_offset at SCREEN_HEIGHT or more no row is copied. A
 *      negative y_offset is not checked for.
 *   3. Copy dst_workspace to VGA memory, one whole screen.
 *
 * The direction of the slide is up to the caller, which counts its
 * frames down to slide the band in and up to slide it out:
 * y_offset = DIALOG_FRAME_BOTTOM_ROW + frame * DIALOG_SLIDE_ROWS_PER_FRAME.
 * Nothing waits between two frames, neither here nor in the callers'
 * loops, so the run time of this function sets the speed of the slide.
 *
 * Args:
 *   y_offset      - screen row of the top of the band
 *   dst_workspace - 320x200 work buffer the frame is put together in
 *   src_buffer    - 320x200 image that holds the finished band
 * ---------------------------------------------------------------- */
void fd2_slide_panel_down_step(uint32 y_offset,
                                uint32 dst_workspace,
                                uint32 src_buffer)
{
    int row_count = DIALOG_BAND_HEIGHT;
    int row;

    memmove((void *)dst_workspace, data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    /* signed compare, 0x1977C */
    if ((int)(y_offset + row_count) >= (int)SCREEN_HEIGHT) {
        row_count = SCREEN_HEIGHT - (int)y_offset;
    }

    /* row * SCREEN_PITCH is written out in both addresses: the original
     * computes it after pushing the length (0x1978E, 0x19793). */
    for (row = 0; row < row_count; row++) {
        memmove((void *)(dst_workspace + WIDE_PANEL_MARGIN + y_offset * SCREEN_PITCH + row * SCREEN_PITCH),
                (void *)(src_buffer + PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70) + row * SCREEN_PITCH),
                WIDE_PANEL_WIDTH);
    }

    memmove((void *)SCREEN_BASE, (void *)dst_workspace, SCREEN_SIZE);
}

/* ----------------------------------------------------------------
 * fd2_render_status_screen_slide_frame @ 0x18409
 *
 * Draw one frame of the slide of the three panels of the character
 * status screen and show it. The spell list and the recruitment screen
 * use the same three panel areas and the same slide.
 *
 *   1. Copy the background (snapshot_b) over workspace, one whole
 *      screen.
 *   2. Copy the panels from src_buffer into workspace, each at the
 *      place it has in this frame:
 *        upper left   at column 5 up to frame 6, then 0x10 columns
 *                     further left per frame; drawn in every frame
 *        upper right  at row 7 up to frame 3, then 0x10 rows higher per
 *                     frame; not drawn from frame 9 on
 *        lower        at row 0x5E in frame 0, then 0x10 rows lower per
 *                     frame; not drawn from frame 6 on
 *      The panel functions cut off what lies outside the screen.
 *   3. Copy workspace to VGA memory, one whole screen.
 *
 * Frame 0 shows the finished screen, frame STATUS_SLIDE_FRAME_COUNT - 1
 * is the one farthest out. Callers count the frames down to slide the
 * panels in and up to slide them out. Nothing waits between two frames,
 * neither here nor in the callers' loops, so the run time of this
 * function sets the speed of the slide.
 *
 * Args:
 *   frame_idx  - frame of the slide, compared as a signed number
 *   workspace  - 320x200 work buffer the frame is put together in
 *   src_buffer - 320x200 image of the finished screen, panels at rest
 *   snapshot_b - address of the 320x200 snapshot of the screen as it was
 *                before the panels were drawn
 * ---------------------------------------------------------------- */
void fd2_render_status_screen_slide_frame(uint32 frame_idx,
                                        uint32 workspace,
                                        uint32 src_buffer,
                                        int snapshot_b)
{
    memmove((void *)workspace, (void *)snapshot_b, SCREEN_SIZE);

    /* The sliding case comes first and each offset is worked out in the
     * argument, after src_buffer and workspace are pushed, as in the
     * original (0x1842F-0x18450, 0x18464-0x18478). */
    if ((int)frame_idx >= 6) {
        fd2_paint_status_panel_layer_left(5 - (frame_idx * 0x10 - 0x60),
                                          workspace, src_buffer);
    } else {
        fd2_paint_status_panel_layer_left(5, workspace, src_buffer);
    }

    if ((int)frame_idx < 9 && (int)frame_idx > 2) {
        fd2_paint_status_panel_layer_right(7 - (frame_idx * 0x10 - 0x30),
                                           workspace, src_buffer);
    } else if ((int)frame_idx <= 2) {
        fd2_paint_status_panel_layer_right(7, workspace, src_buffer);
    }

    if ((int)frame_idx < 6) {
        fd2_slide_panel_up_partial_step(frame_idx * 0x10 + 0x5E,
                                        workspace, src_buffer);
    }

    memmove((void *)SCREEN_BASE, (void *)workspace, SCREEN_SIZE);
}

/* ----------------------------------------------------------------
 * Walk-step composite left-edge clip offset @ 0x53AED  (.object2, zero-init)
 *
 * Per-frame X clip offset added into the battle tile-map composite source
 * byte offset. fd2_walk_step_left sets it to 0x18 (24px = one tile column)
 * just before each of the 6 composite passes (clips the leftmost column while
 * the +1-column-wide map slides in) and clears it to 0 right after, so the
 * static image is zero. Only the left-walk path touches it.
 * Read by fd2_composite_battle_tile_map at all three background branches as a
 * dword added directly into the source byte offset (next to the sub-pixel
 * offset @0x53AF5; the parallax row offset @0x53AF1 is scaled separately).
 * Mutable BSS (game has WRITE xrefs); all accesses are dword.
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_compose_left_edge_clip_offset;

/* ----------------------------------------------------------------
 * Walk-step composite parallax scroll Y-row count @ 0x53AF1  (.object2, zero-init)
 *
 * Top-margin row count for the scroll-up battle tile-map composite.
 * fd2_walk_step_up sets it to 0x18 just before each composite pass
 * (scroll-up render uses a +1 top-margin row from the lower workspace
 * position) and clears it to 0 right after, so the static image is zero.
 * Read by fd2_composite_battle_tile_map as a dword multiplied by 0x1C8
 * (dst stride) and added into the source/dst offset for parallax chapters.
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_compose_parallax_scroll_y_rows;

/* ----------------------------------------------------------------
 * Walk-step composite sub-pixel scroll offset @ 0x53AF5  (.object2, zero-init)
 *
 * Shared smooth-scroll byte-offset accumulator for the walk-step slide; one
 * global serves whichever axis is currently stepping (only one walk-step runs
 * at a time). Each of the four direction steps adds its per-frame scroll delta
 * once per slide frame (6 frames) and resets it to 0 at step end:
 *   fd2_walk_step_down  : += +0x720 (vertical)   / 0 when not scrolling
 *   fd2_walk_step_up    : += -0x720 (vertical)   / 0
 *   fd2_walk_step_right : += +4     (horizontal) / 0
 *   fd2_walk_step_left  : += -4     (horizontal) / 0
 * Read by fd2_composite_battle_tile_map as a dword added unscaled into the
 * background-blit source byte offset, alongside the left-edge clip offset
 * (@0x53AED). Mutable BSS (game has WRITE xrefs); all accesses are dword.
 *
 * NOTE: the name omits an axis on purpose -- this single accumulator is
 * axis-agnostic, carrying the X byte-offset during left/right steps and the
 * Y offset during up/down, so no per-axis name would be accurate.
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_compose_walk_step_sub_pixel_offset;

/* ----------------------------------------------------------------
 * Walk-step horizontal (X) parallax scroll offset @ 0x53B07  (.object2, zero-init)
 *
 * Cumulative window/sub-pixel X scroll accumulator for the smooth walk-step
 * slide; horizontal counterpart of data_fd2_battle_walk_anim_y_scroll_rows.
 * fd2_walk_step_left seeds it to 6, fd2_walk_step_right seeds it to 0; both
 * then add the per-frame window-scroll flag into it on each of the 6 slide
 * frames (left: -1 when scrolling, else 0; right: +1 when scrolling, else 0)
 * and clear it to 0 after the step completes, so the static image is zero.
 * In practice the value stays in [0, 6].
 * Read by fd2_composite_battle_tile_map for the extra-wide parallax chapters
 * (0x11/0x15/0x16/0x1B): declared signed int (dword accesses); the reader
 * does a signed divide by 2 (SAR/SUB/SAR idiom @ 0x12055) and adds the result
 * into the static-background source offset.
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_walk_anim_x_scroll_offset;

/* ----------------------------------------------------------------
 * Walk-step vertical (Y) parallax scroll row counter @ 0x53B0B  (.object2, zero-init)
 *
 * Cumulative row-scroll counter for the smooth 6-frame walk-step slide, the
 * Y/row counterpart of data_fd2_battle_walk_anim_x_scroll_offset.
 * fd2_walk_step_down clears it to 0 before the slide loop and adds the
 * per-frame window-scroll flag (0 / +1) into it each of the 6 slide frames;
 * fd2_walk_step_up seeds it to 6 (or 0 when view_window_origin_y == 0) and
 * adds the per-frame delta (-1 / 0) each frame. Both reset it to 0 after the
 * step completes, so the static image is zero.
 * Read by fd2_composite_battle_tile_map for the extra-wide parallax chapters
 * (0x11/0x15/0x16/0x1B) only: the value is signed-divided by 3 (asm uses the
 * MOV/SAR EDX,0x1f + IDIV signed-divide idiom), multiplied by the row stride,
 * and added into the background source offset. Typed signed int because of the
 * IDIV read idiom, not the range: the writers keep it in [0,6], never negative
 * at the read site. All accesses are dword (32-bit).
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_walk_anim_y_scroll_rows;

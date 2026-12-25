/*
 * cursor.c — Cursor movement + camera pan functions
 *
 * 4 directional cursor moves + 3 pan functions.
 * All operate on battle viewport globals (cursor world/screen pos,
 * window origin, map dimensions).
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_cursor_move_up @ 0x11B48
 *
 * Moves the battle cursor one tile up. fd2_game_main_loop and
 * fd2_wait_for_action_target_input call it for the Up arrow key, and
 * fd2_pan_cursor_to_tile_animated calls it once per tile of a pan.
 *
 * On map row 0 the cursor stays where it is and the frame is only
 * composited again. Otherwise the cursor's map row goes up by one, in
 * one of two ways:
 *   - the cursor is within BATTLE_CURSOR_SCROLL_MARGIN rows of the top
 *     of the view and the view is not yet at the top of the map: the
 *     view scrolls up one row, the cursor keeps its row in the view,
 *     and the frame is composited;
 *   - otherwise the cursor moves up one row in the view. The frame is
 *     composited at once only while a cursor overlay is shown
 *     (data_fd2_battle_cursor_overlay_mode is not CURSOR_OVERLAY_NONE);
 *     without an overlay the function returns without drawing.
 *
 * The cursor's row in the view is compared signed and has no lower
 * bound here: with the view at the top of the map it is decremented
 * together with the map row.
 *
 * No arguments, no return value.
 * ---------------------------------------------------------------- */
void fd2_cursor_move_up(void)
{
    if (data_fd2_battle_cursor_world_y != 0) {
        if ((data_fd2_battle_cursor_screen_y < (int)BATTLE_CURSOR_SCROLL_MARGIN)
            && (data_fd2_battle_view_window_origin_y != 0)) {
            /* Near the top edge with room to scroll: move the view. */
            data_fd2_battle_cursor_world_y--;
            data_fd2_battle_view_window_origin_y--;
        }
        else {
            data_fd2_battle_cursor_world_y--;
            data_fd2_battle_cursor_screen_y--;
            if (data_fd2_battle_cursor_overlay_mode == CURSOR_OVERLAY_NONE) {
                return;
            }
        }
    }
    /* 0: the palette cycle animation advances with this frame. */
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_cursor_move_down @ 0x11B9B
 *
 * Moves the battle cursor one tile down. fd2_game_main_loop and
 * fd2_wait_for_action_target_input call it for the Down arrow key, and
 * fd2_pan_cursor_to_tile_animated calls it once per tile of a pan.
 *
 * On the last map row the cursor stays where it is and the frame is
 * only composited again. Otherwise the cursor's map row goes down by
 * one, in one of two ways:
 *   - the cursor is within BATTLE_CURSOR_SCROLL_MARGIN rows of the
 *     bottom of the view and the view is not yet at the bottom of the
 *     map: the view scrolls down one row, the cursor keeps its row in
 *     the view, and the frame is composited;
 *   - otherwise the cursor moves down one row in the view. The frame is
 *     composited at once only while a cursor overlay is shown
 *     (data_fd2_battle_cursor_overlay_mode is not CURSOR_OVERLAY_NONE);
 *     without an overlay the function returns without drawing.
 *
 * The cursor's row in the view is compared signed, so a negative row
 * moves down in the view. It has no upper bound here: with the view at
 * the bottom of the map it is incremented together with the map row.
 *
 * No arguments, no return value.
 * ---------------------------------------------------------------- */
void fd2_cursor_move_down(void)
{
    uint32 last_row;

    last_row = data_fd2_battle_map_height_tiles - 1;
    if (last_row != data_fd2_battle_cursor_world_y) {
        /* The test and the order of the two branches follow the
         * original (0x11BB3-0x11BED): "> ... - 1" is CMP 5 / JLE,
         * and the scrolling branch comes first. */
        if ((data_fd2_battle_cursor_screen_y
                > (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1))
            && (data_fd2_battle_map_height_tiles - BATTLE_VIEW_ROWS
                != data_fd2_battle_view_window_origin_y)) {
            /* Near the bottom edge with room to scroll: move the view. */
            data_fd2_battle_cursor_world_y++;
            data_fd2_battle_view_window_origin_y++;
        }
        else {
            data_fd2_battle_cursor_world_y++;
            data_fd2_battle_cursor_screen_y++;
            if (data_fd2_battle_cursor_overlay_mode == CURSOR_OVERLAY_NONE) {
                return;
            }
        }
    }
    /* 0: the palette cycle animation advances with this frame. */
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_cursor_move_right @ 0x11BFA
 *
 * Moves the battle cursor one tile right. fd2_game_main_loop and
 * fd2_wait_for_action_target_input call it for the Right arrow key, and
 * fd2_pan_cursor_to_tile_animated calls it once per tile of a pan.
 *
 * On the last map column the cursor stays where it is and the frame is
 * only composited again. Otherwise the cursor's map column goes right by
 * one, in one of two ways:
 *   - the cursor is within BATTLE_CURSOR_SCROLL_MARGIN columns of the
 *     right edge of the view and the view is not yet at the right edge
 *     of the map: the view scrolls right one column, the cursor keeps
 *     its column in the view, and the frame is composited;
 *   - otherwise the cursor moves right one column in the view. The frame
 *     is composited at once only while a cursor overlay is shown
 *     (data_fd2_battle_cursor_overlay_mode is not CURSOR_OVERLAY_NONE);
 *     without an overlay the function returns without drawing.
 *
 * The cursor's column in the view is compared signed, so a negative
 * column moves right in the view. It has no upper bound here: with the
 * view at the right edge of the map it is incremented together with the
 * map column.
 *
 * No arguments, no return value.
 * ---------------------------------------------------------------- */
void fd2_cursor_move_right(void)
{
    uint32 last_col;

    last_col = data_fd2_battle_map_width_tiles - 1;
    if (last_col != data_fd2_battle_cursor_world_x) {
        /* The test and the order of the two branches follow the
         * original (0x11C12-0x11C4C): "> ... - 1" is CMP 0xA / JLE,
         * and the scrolling branch comes first. */
        if ((data_fd2_battle_cursor_screen_x
                > (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1))
            && (data_fd2_battle_map_width_tiles - BATTLE_VIEW_COLS
                != data_fd2_battle_view_window_origin_x)) {
            /* Near the right edge with room to scroll: move the view. */
            data_fd2_battle_cursor_world_x++;
            data_fd2_battle_view_window_origin_x++;
        }
        else {
            data_fd2_battle_cursor_world_x++;
            data_fd2_battle_cursor_screen_x++;
            if (data_fd2_battle_cursor_overlay_mode == CURSOR_OVERLAY_NONE) {
                return;
            }
        }
    }
    /* 0: the palette cycle animation advances with this frame. */
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_cursor_move_left @ 0x11C59
 *
 * Moves the battle cursor one tile left. fd2_game_main_loop and
 * fd2_wait_for_action_target_input call it for the Left arrow key, and
 * fd2_pan_cursor_to_tile_animated calls it once per tile of a pan.
 *
 * On map column 0 the cursor stays where it is and the frame is only
 * composited again. Otherwise the cursor's map column goes left by
 * one, in one of two ways:
 *   - the cursor is within BATTLE_CURSOR_SCROLL_MARGIN columns of the
 *     left edge of the view and the view is not yet at the left edge
 *     of the map: the view scrolls left one column, the cursor keeps
 *     its column in the view, and the frame is composited;
 *   - otherwise the cursor moves left one column in the view. The
 *     frame is composited at once only while a cursor overlay is shown
 *     (data_fd2_battle_cursor_overlay_mode is not CURSOR_OVERLAY_NONE);
 *     without an overlay the function returns without drawing.
 *
 * The cursor's column in the view is compared signed and has no lower
 * bound here: with the view at the left edge of the map it is
 * decremented together with the map column.
 *
 * No arguments, no return value.
 * ---------------------------------------------------------------- */
void fd2_cursor_move_left(void)
{
    if (data_fd2_battle_cursor_world_x != 0) {
        if ((data_fd2_battle_cursor_screen_x < (int)BATTLE_CURSOR_SCROLL_MARGIN)
            && (data_fd2_battle_view_window_origin_x != 0)) {
            /* Near the left edge with room to scroll: move the view. */
            data_fd2_battle_cursor_world_x--;
            data_fd2_battle_view_window_origin_x--;
        }
        else {
            data_fd2_battle_cursor_world_x--;
            data_fd2_battle_cursor_screen_x--;
            if (data_fd2_battle_cursor_overlay_mode == CURSOR_OVERLAY_NONE) {
                return;
            }
        }
    }
    /* 0: the palette cycle animation advances with this frame. */
    fd2_composite_battle_frame(0);
}

/* ----------------------------------------------------------------
 * fd2_pan_cursor_to_tile_animated @ 0x12CEA  (15 callers)
 *
 * Moves the battle cursor tile by tile to map tile (target_x, target_y)
 * so the player sees it travel there. fd2_pan_cursor_to_char, the
 * player's action and command menus, the AI item and spell actions,
 * the teleport spell, dialog openings and chapter cutscenes call it.
 *
 * The frame is composited once first. Then the cursor steps along the
 * X axis until its map column is target_x, and after that along the Y
 * axis until its map row is target_y; each step is one call of
 * fd2_cursor_move_left / _right / _up / _down, which scroll the view
 * when the cursor nears its edge. After each step the function waits
 * one BIOS tick unless the cursor overlay mode is CURSOR_OVERLAY_NONE
 * or CURSOR_OVERLAY_CLEAR_MARK, and clears the keyboard buffer, so
 * keys pressed during the pan are dropped. The overlay mode is read
 * again after every step.
 *
 * The targets are compared signed with the cursor's map position and
 * are not clamped to the map. The cursor moves stop at the map edge,
 * so with a target outside the map the loop would not end.
 *
 * No return value.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_to_tile_animated(int target_x, int target_y)
{
    /* 0: the palette cycle animation advances with this frame. */
    fd2_composite_battle_frame(0);
    while (target_x != (int)data_fd2_battle_cursor_world_x) {
        if (target_x < (int)data_fd2_battle_cursor_world_x) {
            fd2_cursor_move_left();
        }
        else {
            fd2_cursor_move_right();
        }
        if ((data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_NONE)
            && (data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_CLEAR_MARK)) {
            fd2_wait_n_bios_ticks(1);
        }
        fd2_clear_keyboard_buffer();
    }
    while (target_y != (int)data_fd2_battle_cursor_world_y) {
        if (target_y < (int)data_fd2_battle_cursor_world_y) {
            fd2_cursor_move_up();
        }
        else {
            fd2_cursor_move_down();
        }
        if ((data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_NONE)
            && (data_fd2_battle_cursor_overlay_mode != CURSOR_OVERLAY_CLEAR_MARK)) {
            fd2_wait_n_bios_ticks(1);
        }
        fd2_clear_keyboard_buffer();
    }
}

/* ----------------------------------------------------------------
 * fd2_pan_cursor_to_char @ 0x12D7B  (28 callers)
 *
 * Moves the battle cursor tile by tile to the map tile of the
 * battlefield character in slot char_idx of the runtime_char array,
 * through fd2_pan_cursor_to_tile_animated. Turn start, the AI
 * actions, spell selection and effects, the status and command menus
 * and the chapter openings call it to show a character to the player.
 *
 * char_idx is not checked against the character count.
 *
 * No return value.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_to_char(uint32 char_idx)
{
    runtime_char *ch = &data_fd2_battle_runtime_char_array_ptr[char_idx];

    fd2_pan_cursor_to_tile_animated((int)ch->pos_x, (int)ch->pos_y);
}

/* ----------------------------------------------------------------
 * fd2_pan_cursor_and_window @ 0x135DD  (98 callers)
 *
 * Scrolls the battle view one tile per frame until the view window
 * origin is (target_origin_x, target_origin_y). Chapter scripts and
 * cutscenes call it to show a fixed part of the map.
 *
 * The cursor overlay is turned off first (CURSOR_OVERLAY_NONE), so the
 * frames of the pan draw no overlay on the cursor tile. The X axis is
 * panned first, then the Y axis. Each step moves the view origin and
 * the cursor's map position by the same tile, so the cursor keeps its
 * place in the view while the map scrolls under it; then the frame is
 * composited and the keyboard buffer is cleared, so keys pressed
 * during the pan are dropped.
 *
 * The targets are compared signed with the view origin and are not
 * clamped to the map: the callers pass origins inside the map.
 *
 * No return value.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_and_window(int target_origin_x, int target_origin_y)
{
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    while (target_origin_x != (int)data_fd2_battle_view_window_origin_x) {
        if (target_origin_x < (int)data_fd2_battle_view_window_origin_x) {
            data_fd2_battle_cursor_world_x--;
            data_fd2_battle_view_window_origin_x--;
        }
        else {
            data_fd2_battle_cursor_world_x++;
            data_fd2_battle_view_window_origin_x++;
        }
        /* 0: the palette cycle animation advances with this frame. */
        fd2_composite_battle_frame(0);
        fd2_clear_keyboard_buffer();
    }
    while (target_origin_y != (int)data_fd2_battle_view_window_origin_y) {
        if (target_origin_y < (int)data_fd2_battle_view_window_origin_y) {
            data_fd2_battle_cursor_world_y--;
            data_fd2_battle_view_window_origin_y--;
        }
        else {
            data_fd2_battle_cursor_world_y++;
            data_fd2_battle_view_window_origin_y++;
        }
        fd2_composite_battle_frame(0);
        fd2_clear_keyboard_buffer();
    }
}

/* data_fd2_battle_view_window_origin_x @ 0x53AA9
 *
 * Map column shown at the left edge of the battle view, in tiles. A map column
 * minus this value is the column in the view.
 *
 * The cursor moves and the walk steps scroll it one tile at a time and stop at 0
 * and at data_fd2_battle_map_width_tiles - BATTLE_VIEW_COLS.
 * fd2_pan_cursor_and_window moves it to any target without checking the map
 * edge. Loading a battle save, the start of a battle and some chapter scenes set
 * it directly.
 *
 * The original compares it signed (0x12709). It is declared uint32 because
 * fd2_cast_earthquake_spell_with_screen_shake needs unsigned operands to
 * compile to the original's order of evaluation (0x21682-0x216CB); code that
 * depends on the sign casts to int. */
uint32 data_fd2_battle_view_window_origin_x;

/* data_fd2_battle_view_window_origin_y @ 0x53AAD
 *
 * Map row shown at the top edge of the battle view, in tiles; the vertical
 * counterpart of data_fd2_battle_view_window_origin_x. The scrolling stops at 0
 * and at data_fd2_battle_map_height_tiles - BATTLE_VIEW_ROWS. */
uint32 data_fd2_battle_view_window_origin_y;

/* data_fd2_battle_cursor_world_x @ 0x53AB1
 *
 * Map column of the battle cursor, in tiles. It equals
 * data_fd2_battle_view_window_origin_x + data_fd2_battle_cursor_screen_x; the
 * cursor moves, the walk steps and fd2_pan_cursor_and_window change it together
 * with one of the two.
 *
 * The arrow keys keep it within 0..data_fd2_battle_map_width_tiles - 1. A walk
 * step moves it with the unit even when the cursor is on another tile.
 * fd2_scan_chars_along_line_with_team_filter borrows it to step along a line of
 * tiles and restores it (0x14A5A-0x14B0A).
 *
 * The original compares it signed (0x12D09). It is declared uint32 because
 * fd2_execute_ai_item_use needs unsigned operands to compile to the original's
 * order of evaluation (0x151EC-0x15242). */
uint32 data_fd2_battle_cursor_world_x;

/* data_fd2_battle_cursor_world_y @ 0x53AB5
 *
 * Map row of the battle cursor, in tiles; the vertical counterpart of
 * data_fd2_battle_cursor_world_x. The arrow keys keep it within
 * 0..data_fd2_battle_map_height_tiles - 1. */
uint32 data_fd2_battle_cursor_world_y;

/* data_fd2_battle_cursor_screen_x @ 0x53AB9
 *
 * Column of the battle cursor in the battle view, in tiles: 0 is the left edge,
 * BATTLE_VIEW_COLS - 1 the right edge. It keeps its value while the view
 * scrolls under the cursor.
 *
 * Signed: the cursor moves compare it with JLE and JGE (0x11C19, 0x11C73), and it
 * can be negative. fd2_walk_step_left chooses between scrolling and
 * decrementing this value by the column of the walking unit, not by this value,
 * so a chapter scene that walks a unit the cursor is not on could take it below 0;
 * no shipped scene does. */
int32 data_fd2_battle_cursor_screen_x;

/* data_fd2_battle_cursor_screen_y @ 0x53ABD
 *
 * Row of the battle cursor in the battle view, in tiles: 0 is the top edge,
 * BATTLE_VIEW_ROWS - 1 the bottom edge. The vertical counterpart of
 * data_fd2_battle_cursor_screen_x.
 *
 * Signed for the same reasons: the compares are JGE and JLE (0x11B62, 0x11BBA),
 * and fd2_walk_step_up decrements it without a lower bound (0x13205). Only the walks of
 * the chapter 1 prologue take it below 0 (0x32351, 0x3239A), and the next map load
 * clears it (0x2064B). Read as unsigned, a negative row would make fd2_cursor_move_down
 * scroll the view instead of moving the cursor. */
int32 data_fd2_battle_cursor_screen_y;

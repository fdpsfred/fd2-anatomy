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
 * Animated pan: step cursor one tile per frame, X first then Y.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_to_tile_animated(int target_x, int target_y)
{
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
 * Convenience: pan to runtime_char[char_idx]'s tile position.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_to_char(uint32 char_idx)
{
    fd2_pan_cursor_to_tile_animated(
        (int)(uint32)
            data_fd2_battle_runtime_char_array_ptr[char_idx].pos_x,
        (int)(uint32)
            data_fd2_battle_runtime_char_array_ptr[char_idx].pos_y);
}

/* ----------------------------------------------------------------
 * fd2_pan_cursor_and_window @ 0x135DD  (98 callers)
 *
 * Animated camera pan: scroll the viewport window AND the cursor together,
 * one tile per frame, until window_origin reaches (target_ox, target_oy).
 * Resets anim_phase to 0, then pans the X axis to target_ox first and the
 * Y axis to target_oy second; each step composites a fresh frame and drains
 * the keyboard buffer. The cursor's WORLD position is moved in lockstep with
 * the window origin (same delta each step), so the cursor stays at the same
 * SCREEN position while the world scrolls beneath it. Used for cutscene /
 * chapter-intro camera focus that scrolls to a fixed viewport origin.
 * ---------------------------------------------------------------- */
void fd2_pan_cursor_and_window(uint32 target_ox, uint32 target_oy)
{
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    while (target_ox != data_fd2_battle_view_window_origin_x) {
        if ((int)target_ox
            < (int)data_fd2_battle_view_window_origin_x) {
            data_fd2_battle_cursor_world_x =
                data_fd2_battle_cursor_world_x - 1;
            data_fd2_battle_view_window_origin_x =
                data_fd2_battle_view_window_origin_x - 1;
        }
        else {
            data_fd2_battle_cursor_world_x =
                data_fd2_battle_cursor_world_x + 1;
            data_fd2_battle_view_window_origin_x =
                data_fd2_battle_view_window_origin_x + 1;
        }
        fd2_composite_battle_frame(0);
        fd2_clear_keyboard_buffer();
    }
    while (target_oy != data_fd2_battle_view_window_origin_y) {
        if ((int)target_oy
            < (int)data_fd2_battle_view_window_origin_y) {
            data_fd2_battle_cursor_world_y =
                data_fd2_battle_cursor_world_y - 1;
            data_fd2_battle_view_window_origin_y =
                data_fd2_battle_view_window_origin_y - 1;
        }
        else {
            data_fd2_battle_cursor_world_y =
                data_fd2_battle_cursor_world_y + 1;
            data_fd2_battle_view_window_origin_y =
                data_fd2_battle_view_window_origin_y + 1;
        }
        fd2_composite_battle_frame(0);
        fd2_clear_keyboard_buffer();
    }
}

/* ----------------------------------------------------------------
 * Battle viewport window origin X (tile column of left edge) @ 0x53AA9
 *
 * Runtime camera-scroll state, not a constant. Zero at load (BSS);
 * first set by battle/chapter init + save-load, then incremented/
 * decremented by the cursor-move and pan functions above as the
 * viewport scrolls horizontally. uint32 matches the DWORD access
 * width seen in the writers (INC/CMP dword ptr [0x53AA9]); range is a
 * small non-negative tile column (0 .. map_width_tiles - 13).
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_view_window_origin_x;

/* ----------------------------------------------------------------
 * Battle viewport window origin Y (tile row of top edge) @ 0x53AAD
 *
 * Runtime camera-scroll state, not a constant. Zero at load (BSS);
 * first set by battle/chapter init + save-load, then incremented/
 * decremented by the cursor-move and pan functions above as the
 * viewport scrolls vertically. uint32 matches the DWORD access width
 * seen in the writers (DEC/INC/CMP/MOV dword ptr [0x53AAD]); range is
 * a small non-negative tile row (0 .. map_height_tiles - 8).
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_view_window_origin_y;

/* ----------------------------------------------------------------
 * Battle cursor world X (tile column the cursor points at) @ 0x53AB1
 *
 * Runtime cursor state, not a constant. Zero at load (BSS); first set
 * by battle/chapter init + save-load (engine init loads it from the
 * map header via MOVZX byte->dword), then incremented/decremented by
 * the cursor-move, walk-step and pan functions as the cursor traverses
 * the map. uint32 matches the DWORD access width seen in every
 * reader/writer (INC/CMP/MOV dword ptr [0x53AB1]); range is a small
 * non-negative tile column (0 .. map_width_tiles - 1).
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_cursor_world_x;

/* ----------------------------------------------------------------
 * Battle cursor world Y (tile row the cursor points at) @ 0x53AB5
 *
 * Runtime cursor state, not a constant. Zero at load (BSS); first set
 * by battle/chapter init + save-load (engine init / chapter-end
 * handlers store it, init zeroes the whole cursor/window block at
 * 0x53AA9..0x53ABD), then incremented/decremented by the cursor-move,
 * walk-step and pan functions as the cursor traverses the map. uint32
 * matches the DWORD access width seen in every reader/writer
 * (DEC/INC/CMP/MOV dword ptr [0x53AB5]); range is a small
 * non-negative tile row (0 .. map_height_tiles - 1).
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_cursor_world_y;

/* ----------------------------------------------------------------
 * Battle cursor screen X (cursor column within the 13-tile viewport) @ 0x53AB9
 *
 * Runtime cursor state, not a constant. SIGNED int: the move handlers
 * fd2_cursor_move_left/right compare it against the viewport edges with
 * SIGNED branches (JGE/JLE), and it DOES go negative when the cursor or a
 * walking char reaches the map's left edge -- once view_window_origin_x
 * hits 0 the walk-step inner branch keeps decrementing cursor_screen_x
 * past 0. Declaring it unsigned makes those edge comparisons unsigned
 * (JAE/JB), which mis-classifies a negative column as a huge value and
 * takes the wrong scroll-vs-inner-step branch.
 *
 * Zero at load (BSS); first set by engine init / save-load (MOVZX
 * byte->dword from the map header at 0x1040C), then INC/DEC by the
 * cursor-move and walk-step functions. Width is dword (every access is
 * dword ptr [0x53AB9]).
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_cursor_screen_x;

/* ----------------------------------------------------------------
 * Battle cursor screen Y (cursor row within the on-screen viewport) @ 0x53ABD
 *
 * Runtime cursor state, not a constant. SIGNED int: the move handlers
 * fd2_cursor_move_up/down compare it against the top/bottom viewport edges
 * with SIGNED branches (JGE/JLE; e.g. < 2 to scroll up, <= 5 to step down),
 * and it DOES go negative in a cinematic walk that reaches the map top --
 * once view_window_origin_y hits 0 the walk-step scroll branch is disabled
 * (its origin_y != 0 guard fails) so the inner branch keeps decrementing
 * cursor_screen_y past 0. The chapter-1 prologue walk-up does exactly this;
 * with an unsigned declaration the subsequent dialog camera pan reads the
 * negative row as a huge value, mis-takes the scroll branch in
 * fd2_cursor_move_down and scrolls the view to the map bottom (the prologue
 * "scene jumps back to the bottom" bug). Signed is required for a faithful
 * match to the original's JGE/JLE.
 *
 * Zero at load (BSS); cleared to 0 by fd2_init_battle_state_for_chapter
 * (0x2064B) and set from the save header via MOVZX byte->dword in save-load
 * (pBuf[0x30CB] at 0x10415), then INC/DEC by the cursor-move and walk-step
 * functions. Width is dword (every access is dword ptr [0x53ABD]).
 * ---------------------------------------------------------------- */
int32 data_fd2_battle_cursor_screen_y;

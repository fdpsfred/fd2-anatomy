/*
 * btl_aitg.c — Battle AI: target & tile scanning, AoE tile marking, movement planning
 */

#include "fd2.h"
#include <stdlib.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_tally_chars_with_zero_at_field @ 0x15DA2
 *
 * Add weight once for every listed unit whose runtime_char byte at
 * field_offset is zero, and return the sum.
 *
 * char_idx_arr is the address of len one-byte indices into the battle
 * runtime_char array; field_offset is a byte offset inside
 * runtime_char, chosen by the caller. With len zero or negative
 * nothing is read and the result is 0. Nothing is written.
 *
 * fd2_score_spell_candidate is the only caller. It passes its target
 * list and the offset of one runtime_char.status_turns entry, so that
 * a target the status is not yet on is worth weight: the three buff
 * spells 魔刃術, 魔鎧術 and 風行術 score AI_SCORE_SPELL_BUFF_TARGET
 * for each such target, 毒擊術 and 麻庳術 score
 * AI_SCORE_SPELL_AILMENT_TARGET.
 * ---------------------------------------------------------------- */
int fd2_tally_chars_with_zero_at_field(int len, uint32 char_idx_arr,
                                        int field_offset, int weight)
{
    int total;
    int i;
    int char_idx;
    const uint8 *record;

    total = 0;
    for (i = 0; i < len; i++) {
        /* An int index: the byte is zero-extended as it is read
         * (0x15DCB). */
        char_idx = ((const uint8 *)char_idx_arr)[i];
        record = (const uint8 *)&data_fd2_battle_runtime_char_array_ptr[char_idx];
        if (record[field_offset] == 0) {
            total += weight;
        }
    }
    return total;
}

/* ----------------------------------------------------------------
 * fd2_find_tile_with_attribute_match @ 0x15DF3
 *
 * Find the chest tile of the battle map whose tile event number is
 * target_tag, store its position in *out_pos and return 0; return -1
 * when no tile matches, leaving *out_pos untouched.
 *
 * The map is scanned row by row (y outer, x inner) and the first match
 * wins. For every position fd2_read_tile_attribute_at_pos fills a
 * tile_info; a tile matches when its tile_attribute.flags pickup class
 * is TILE_ATTR_PICKUP_CHEST and its tile_info.tile_event equals
 * target_tag. out_pos is the address of a tile_pos; x and y are stored
 * as bytes.
 *
 * fd2_enemy_turn_action_dispatcher is the only caller. For
 * AI_CLASS_ATTACK_LOOT_TILE it passes the unit's AI target id, which is
 * also its index into data_fd2_chapter_event_state_ptr
 * (checked just before) and data_fd2_chapter_battle_setup_ptr, then
 * walks the unit to the found chest to take its contents.
 * ---------------------------------------------------------------- */
int fd2_find_tile_with_attribute_match(uint32 target_tag, uint32 out_pos)
{
    int y;
    int x;
    tile_info info;
    uint16 tile_event;
    uint8 attr_flags;

    for (y = 0; y < (int)data_fd2_battle_map_height_tiles; y++) {
        for (x = 0; x < (int)data_fd2_battle_map_width_tiles; x++) {
            fd2_read_tile_attribute_at_pos(x, y, &info);
            tile_event = info.tile_event;
            attr_flags = info.attr.flags;
            if ((attr_flags & TILE_ATTR_PICKUP_MASK) == TILE_ATTR_PICKUP_CHEST &&
                (uint32)tile_event == target_tag) {
                ((tile_pos *)out_pos)->x = (uint8)x;
                ((tile_pos *)out_pos)->y = (uint8)y;
                return 0;
            }
        }
    }
    return -1;
}

/* ----------------------------------------------------------------
 * fd2_collect_unmarked_tile_positions @ 0x14B16
 *
 * Store the position of every tile of the battle tile map whose
 * battle_tile.range_mark is not BATTLE_TILE_NOT_IN_RANGE, and return
 * how many were stored.
 *
 * out_buf is the address of a tile_pos array. The map is scanned row
 * by row, each row from x = 0, and one entry is stored per tile in
 * that order. The size of the buffer is not checked: up to
 * width * height entries are written.
 *
 * The callers run it after a range fill
 * (fd2_init_movement_range_floodfill or fd2_compute_aoe_targets), and
 * the movement scans also after
 * fd2_mark_char_occupant_tiles_for_team, which takes the occupied
 * tiles out of the range; what is collected is then the list of tiles
 * a unit can stop on or aim at.
 * ---------------------------------------------------------------- */
int fd2_collect_unmarked_tile_positions(uint32 out_buf)
{
    const uint8 *range_mark;
    int count;
    int x;
    int y;

    count = 0;
    /* One cursor walks the range marks of the whole map; it is not
     * recomputed at the start of a row (0x14B2B-0x14B31, 0x14B4B). */
    range_mark = (const uint8 *)data_fd2_battle_tile_map_ptr
                 + (offsetof(battle_tile_map, tiles)
                    + offsetof(battle_tile, range_mark));
    for (y = 0; y < data_fd2_battle_map_height_tiles; y++) {
        for (x = 0; x < data_fd2_battle_map_width_tiles; x++) {
            if (*range_mark != BATTLE_TILE_NOT_IN_RANGE) {
                ((tile_pos *)out_buf)->x = (uint8)x;
                ((tile_pos *)out_buf)->y = (uint8)y;
                out_buf += sizeof(tile_pos);
                count++;
            }
            range_mark += sizeof(battle_tile);
        }
    }
    return count;
}

/* ----------------------------------------------------------------
 * fd2_mark_char_occupant_tiles_for_team @ 0x146D1
 *
 * Take the tiles occupied by the living units of one side out of the
 * marked range: battle_tile.range_mark of each such unit's tile is set
 * to BATTLE_TILE_NOT_IN_RANGE. The callers run it after
 * fd2_init_movement_range_floodfill, so that a tile where a unit of
 * the mover's own side stands is not offered as a tile to stop on.
 *
 * exclude_idx is the index of a unit that is left alone (the mover,
 * whose own tile stays in the range). team_selector picks the side:
 * 0 marks the tiles of TEAM_ENEMY units, any other value those of the
 * units of every other team.
 *
 * The unit's position is not checked against the map size.
 * ---------------------------------------------------------------- */
void fd2_mark_char_occupant_tiles_for_team(uint32 exclude_idx,
                                            uint32 team_selector)
{
    int char_idx;
    runtime_char *unit;
    uint8 *range_mark;

    unit = data_fd2_battle_runtime_char_array_ptr;
    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; unit++, char_idx++) {
        if ((uint32)char_idx == exclude_idx) continue;
        /* &tiles[pos_y * width + pos_x].range_mark, taken before the
         * unit is tested and with signed arithmetic (the (int) casts)
         * as at 0x14703-0x1471E: with the unsigned sizeof and offsetof
         * the sum is built in the other register. */
        range_mark = (uint8 *)data_fd2_battle_tile_map_ptr +
            (unit->pos_x + unit->pos_y * data_fd2_battle_map_width_tiles) * (int)sizeof(battle_tile) +
            (int)(offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark));
        if (unit->flags & (int)CHARFLAG_DEAD) continue;
        if (team_selector == 0) {
            if (unit->team == TEAM_ENEMY) *range_mark = BATTLE_TILE_NOT_IN_RANGE;
        } else {
            if (unit->team != TEAM_ENEMY) *range_mark = BATTLE_TILE_NOT_IN_RANGE;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_scan_chars_within_manhattan_range @ 0x14742
 *
 * Count the living units whose Manhattan distance from the tile
 * (center_x, center_y) is less than max_range and whose team passes
 * team_filter. A team_filter outside enum team_filter matches no unit.
 * When out_buf is not 0 it is the address of a byte array that
 * receives the index of each matching unit, in array order. Returns
 * the number of matching units.
 * ---------------------------------------------------------------- */
int fd2_scan_chars_within_manhattan_range(uint32 center_x, uint32 center_y,
                                          uint32 max_range,
                                          uint32 out_buf, int /* enum team_filter */ team_filter)
{
    int match_count;
    int char_idx;
    int unit_offset;
    runtime_char *unit;
    int pos_x;
    int pos_y;
    int distance;

    match_count = 0;
    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        /* unit = &data_fd2_battle_runtime_char_array_ptr[char_idx], in the
         * order of the original: the byte offset first, then the array
         * address (0x14773-0x14783). */
        unit_offset = char_idx * sizeof(runtime_char);
        unit = data_fd2_battle_runtime_char_array_ptr;
        unit = (runtime_char *)((uint8 *)unit + unit_offset);
        /* Both coordinates are read before the first abs() call
         * (0x14785-0x1478C), and the distance is worked out before the
         * dead flag is tested (0x147B0). */
        pos_x = unit->pos_x;
        pos_y = unit->pos_y;
        distance = abs(pos_x - (int)center_x);
        distance = abs(pos_y - (int)center_y) + distance; /* 0x147AE */
        if (unit->flags & (int)CHARFLAG_DEAD) {
            continue;
        }
        if (distance >= (int)max_range) {
            continue;
        }
        if ((team_filter == TEAM_FILTER_ENEMY && unit->team == TEAM_ENEMY)
            || (team_filter == TEAM_FILTER_NOT_ENEMY && unit->team != TEAM_ENEMY)
            || (team_filter == TEAM_FILTER_NPC && unit->team == TEAM_NPC)
            || (team_filter == TEAM_FILTER_PLAYER && unit->team == TEAM_PLAYER)) {
            if (out_buf != 0) {
                ((uint8 *)out_buf)[match_count] = (uint8)char_idx;
            }
            match_count++;
        }
    }
    return match_count;
}

/* ----------------------------------------------------------------
 * fd2_scan_chars_along_line_with_team_filter @ 0x149F8
 *
 * Walk step_count tiles in a straight line from (start_x, start_y)
 * toward (target_x, target_y), the start tile itself not included,
 * and write the runtime_char index of every unit found on a walked
 * tile that passes the team filter into the byte array at out_buf.
 * Returns how many indices were written.
 *
 * The line is vertical when start_x == target_x (down when start_y <=
 * target_y, up otherwise) and horizontal otherwise (right when
 * start_x <= target_x, left otherwise); it never goes diagonally. The
 * walk always takes step_count steps; steps that land outside the map
 * are skipped, and a step_count of zero or less walks nothing. All
 * coordinate comparisons are signed.
 *
 * team_filter is two-valued, not an enum team_filter value: 0 collects
 * the units whose team is not TEAM_ENEMY, any other value collects the
 * TEAM_ENEMY units.
 *
 * The walk moves the battle cursor (fd2_find_char_at_cursor_pos looks
 * at the cursor tile); the cursor is put back before returning.
 *
 * Callers: the AI's item use and item scoring, for items whose
 * cast_range is RANGE_CODE_STRAIGHT_BASE or more, pass team_filter 0
 * and step_count cast_range - RANGE_CODE_STRAIGHT_BASE;
 * fd2_spell_selection_menu_main, for SPELL_SONIC_BLADE, passes 1.
 * ---------------------------------------------------------------- */
int fd2_scan_chars_along_line_with_team_filter(
    uint32 target_x, uint32 target_y, uint32 out_buf,
    uint32 start_x, uint32 start_y, uint32 step_count,
    uint32 team_filter)
{
    int step_x;
    int step_y;
    int hit_count;
    uint32 saved_cursor_x;
    uint32 saved_cursor_y;
    int step;
    int char_idx;
    runtime_char *unit;

    step_x = 0;
    step_y = 0;
    hit_count = 0;

    /* Each branch tests "start > target" and steps back on it, as the
     * original does (0x14A30, 0x14A46 JLE to the +1 store). */
    if (start_x == target_x) {
        if ((int)start_y > (int)target_y) {
            step_y = -1;
        } else {
            step_y = 1;
        }
    } else if ((int)start_x > (int)target_x) {
        step_x = -1;
    } else {
        step_x = 1;
    }

    saved_cursor_x = data_fd2_battle_cursor_world_x;
    saved_cursor_y = data_fd2_battle_cursor_world_y;
    data_fd2_battle_cursor_world_x = start_x;
    data_fd2_battle_cursor_world_y = start_y;

    for (step = 0; step < (int)step_count; step++) {
        data_fd2_battle_cursor_world_x += step_x;
        data_fd2_battle_cursor_world_y += step_y;
        /* Upper bound first, then the sign (0x14AA5-0x14AC0). */
        if ((int)data_fd2_battle_cursor_world_x <
                data_fd2_battle_map_width_tiles &&
            (int)data_fd2_battle_cursor_world_x >= 0 &&
            (int)data_fd2_battle_cursor_world_y <
                data_fd2_battle_map_height_tiles &&
            (int)data_fd2_battle_cursor_world_y >= 0) {
            char_idx = fd2_find_char_at_cursor_pos();
            if (char_idx != CHAR_IDX_NONE) {
                unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
                /* TEAM_ENEMY is 0: the team byte is tested for truth, which
                 * compiles to CMP byte [EAX+6],0 as the original does
                 * (0x14AE4, 0x14AEE); "!= TEAM_ENEMY" would load it with
                 * MOVZX and TEST. */
                if ((team_filter == 0 && unit->team) ||
                    (team_filter != 0 && !unit->team)) {
                    ((uint8 *)out_buf)[hit_count] = (uint8)char_idx;
                    hit_count++;
                }
            }
        }
    }

    data_fd2_battle_cursor_world_x = saved_cursor_x;
    data_fd2_battle_cursor_world_y = saved_cursor_y;
    return hit_count;
}

/* ----------------------------------------------------------------
 * fd2_mark_tile_unit_adjacent @ 0x146A7
 *
 * Sets BATTLE_TILE_FLAG_UNIT_ADJACENT in battle_tile.flags of the tile
 * at (x, y): the tile is next to a marked unit, so a path that enters it
 * cannot go on. The other bits of the byte are kept.
 *
 * fd2_mark_unit_and_adjacent_tiles, the only caller, calls this for the
 * left, upper, right and lower neighbours of a unit's tile.
 *
 * x and y are not range-checked: the caller keeps them inside the map.
 * ---------------------------------------------------------------- */
void fd2_mark_tile_unit_adjacent(uint32 x, uint32 y)
{
    uint8 *flags;

    /* The address of the flags byte goes through a local, so that it is
     * complete before the byte is updated (0x146C3-0x146CD). */
    flags = (uint8 *)data_fd2_battle_tile_map_ptr +
        (y * data_fd2_battle_map_width_tiles + x) * sizeof(battle_tile) +
        (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags));
    *flags |= BATTLE_TILE_FLAG_UNIT_ADJACENT;
}

/* ----------------------------------------------------------------
 * fd2_mark_unit_and_adjacent_tiles @ 0x14625
 *
 * Marks a unit standing at (x, y) in battle_tile.flags: the unit's own
 * tile gets BATTLE_TILE_FLAG_UNIT (a path cannot enter it), and each of
 * the left, upper, right and lower neighbours that lies inside the map
 * gets BATTLE_TILE_FLAG_UNIT_ADJACENT through
 * fd2_mark_tile_unit_adjacent (a path that enters it cannot go on).
 * The other bits of each flags byte are kept.
 *
 * fd2_mark_opposing_unit_tiles, the only caller, passes the
 * runtime_char pos_x and pos_y of each unit it marks, so the unit's own
 * tile is not range-checked.
 * ---------------------------------------------------------------- */
void fd2_mark_unit_and_adjacent_tiles(uint32 x, uint32 y)
{
    if (x != 0)
        fd2_mark_tile_unit_adjacent(x - 1, y);
    if (y != 0)
        fd2_mark_tile_unit_adjacent(x, y - 1);
    /* The right and lower edges are signed compares (JGE at 0x14663 and
     * 0x1467A). */
    if ((int32)x < data_fd2_battle_map_width_tiles - 1)
        fd2_mark_tile_unit_adjacent(x + 1, y);
    if ((int32)y < data_fd2_battle_map_height_tiles - 1)
        fd2_mark_tile_unit_adjacent(x, y + 1);

    /* The address is summed as an integer so that the tile offset is
     * complete before the map pointer is added (0x14690-0x1469E); pointer
     * arithmetic folds it into one OR [EAX+EBX*4+6]. */
    *(uint8 *)((uint32)data_fd2_battle_tile_map_ptr +
        (y * data_fd2_battle_map_width_tiles + x) * sizeof(battle_tile) +
        (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags))) |=
        BATTLE_TILE_FLAG_UNIT;
}

/* ----------------------------------------------------------------
 * fd2_ai_pass_turn_with_heal @ 0x13FD4
 *
 * Rest: the unit char_idx ends its turn without acting. Used by the
 * AI turn dispatcher when a unit has nothing better to do and by the
 * player's Wait command.
 *
 * A unit that is hurt (hp_current != hp_max) and neither poisoned nor
 * paralysed (status_turns[STATUS_POISON] and
 * status_turns[STATUS_PARALYSIS] both 0) recovers hp_max / 5 HP,
 * capped at hp_max. The recovery is shown by panning the view to the
 * unit, playing COMMON_SFX_HEAL and flashing its sprite as a
 * silhouette for one BIOS tick. The cursor overlay is turned off
 * (CURSOR_OVERLAY_NONE) for the animation and set to
 * CURSOR_OVERLAY_CURSOR_ONLY afterwards.
 *
 * Returns 1 when HP was recovered, 0 when nothing happened. None of the
 * callers in the original reads the result (0x13BCA, 0x13C14, 0x13C89,
 * 0x13D5D, 0x13E57, 0x19087).
 * ---------------------------------------------------------------- */
int fd2_ai_pass_turn_with_heal(uint32 char_idx)
{
    runtime_char *unit;
    int hp_current;
    int hp_max;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    hp_current = unit->hp_current;
    hp_max = unit->hp_max;

    if (hp_current == hp_max ||
        unit->status_turns[STATUS_POISON] != 0 ||
        unit->status_turns[STATUS_PARALYSIS] != 0) {
        return 0;
    }

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_to_char(char_idx);
    fd2_wait_n_bios_ticks(1);
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_HEAL, 1);

    /* The view address is written out at every call: the original
     * reloads data_fd2_graphics_work_area_ptr each time (0x14055,
     * 0x14077, 0x140AB, 0x140CD). The colour 0xFD is not used by the
     * silhouette blit. */
    fd2_paint_char_sprite_at_world_with_mode(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH, char_idx, CHAR_SPRITE_PAINT_SILHOUETTE, 0xFD);
    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    fd2_wait_n_bios_ticks(1);

    fd2_paint_char_sprite_at_world_with_mode(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH, char_idx, CHAR_SPRITE_PAINT_NORMAL, 0);
    fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                       (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                       WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    fd2_wait_n_bios_ticks(1);

    /* Signed arithmetic, as in the original (IDIV at 0x14100, JLE at
     * 0x14106); both values are zero-extended words. */
    hp_current += hp_max / 5;
    if (hp_current > hp_max) {
        hp_current = hp_max;
    }
    unit->hp_current = (uint16)hp_current;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_ai_walk_to_target_tile @ 0x14B78
 *
 * Walk the unit char_idx as near to the tile (target_x, target_y) as
 * its move range allows, playing the walk animation. Used by the AI
 * and for the player's own move order.
 *
 * team_selector is the walker's side as the marking helpers take it:
 * 0 for a TEAM_ENEMY unit, non-zero otherwise (the AI passes the team
 * whose turn it is, TEAM_ENEMY or TEAM_NPC; the player's move order
 * passes 1). It is only passed on, to
 * fd2_mark_opposing_unit_tiles (the other side's units block the
 * path) and to fd2_mark_char_occupant_tiles_for_team (the tiles of the
 * walker's own side cannot be the stopping tile).
 *
 * The movement cost row is that of the unit's job, of 龍騎士 for a
 * flying unit, and of 劍士 for 達克塞 whatever the first two say.
 *
 * 1. A path to the target is searched with the unit's own move range.
 *    When there is none, a second search runs with
 *    AI_PATHFIND_EXTENDED_STEPS steps; if that one finds a path, the
 *    path is followed from the unit's tile and its last tile inside
 *    the unit's own movement range replaces the target (the target
 *    stays when no tile of the path is in range).
 * 2. Of the tiles in the movement range that hold no unit of the
 *    walker's side, the one with the smallest Manhattan distance to
 *    the target is chosen; of equally near tiles the one with the
 *    smallest ||dx| - |dy|| wins, and of those the first collected.
 *    A tile further than 0xFF is never chosen; with no candidate the
 *    target itself stays the destination.
 * 3. The path to the chosen tile is searched and walked with
 *    fd2_walk_path_animation_loop.
 *
 * Returns 1 when the last search returned a step count other than 0
 * and the walk ran, else 0. PATHFIND_UNREACHABLE is not told apart
 * there: it is walked as a path of that many steps, past the end of the
 * path buffer. It comes up when step 2 has no candidate, with a target
 * far off the map (see fd2_ai_seek_optimal_position).
 *
 * Original bug: the path buffer is 32 bytes (0x14BE9) whatever the move
 * range; a unit with a move_range above 32 can write past it.
 * ---------------------------------------------------------------- */
int fd2_ai_walk_to_target_tile(uint32 target_x, uint32 target_y,
                               uint32 char_idx, uint32 team_selector)
{
    const runtime_char *unit;
    const battle_tile_map *tile_map;
    uint32 move_range;
    uint32 start_x;
    uint32 start_y;
    uint32 cost_job;
    uint8 *cost_table;
    uint8 *path;
    tile_pos *candidates;
    int count;
    uint32 x;
    uint32 y;
    uint32 best_x;
    uint32 best_y;
    int best_distance;
    int best_skew;
    int direction;
    int dx;
    int dy;
    int distance;
    int skew;
    int i;
    int walked;

    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    move_range = unit->move_range;
    start_x = unit->pos_x;
    start_y = unit->pos_y;
    cost_job = unit->job_id;
    if (fd2_check_char_is_flying(char_idx) != 0) {
        cost_job = JOB_DRAGON_KNIGHT;
    }
    if (unit->char_id == CHAR_DAKSE) {
        cost_job = JOB_SWORDSMAN;
    }

    cost_table = fd2_get_movement_cost_table_for_job((int)cost_job);
    path = (uint8 *)malloc(AI_PATH_BUFFER_SIZE);
    candidates = (tile_pos *)malloc(AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE);
    fd2_mark_opposing_unit_tiles(team_selector);

    if (fd2_pathfind_to_destination(
            (uint32)cost_table, start_x, start_y, move_range,
            (uint32)path, target_x, target_y, PATHFIND_MODE_PATH,
            (uint32)data_fd2_battle_tile_map_ptr,
            (uint32)data_fd2_tile_attribute_table_ptr)
        == PATHFIND_UNREACHABLE) {
        fd2_battle_reset_tile_transient_state(
            (uint32)data_fd2_battle_tile_map_ptr);
        count = fd2_pathfind_to_destination(
            (uint32)cost_table, start_x, start_y, AI_PATHFIND_EXTENDED_STEPS,
            (uint32)path, target_x, target_y, PATHFIND_MODE_PATH_TIEBREAK,
            (uint32)data_fd2_battle_tile_map_ptr,
            (uint32)data_fd2_tile_attribute_table_ptr);
        if (count != PATHFIND_UNREACHABLE) {
            fd2_battle_reset_tile_transient_state(
                (uint32)data_fd2_battle_tile_map_ptr);
            fd2_mark_opposing_unit_tiles(team_selector);
            fd2_init_movement_range_floodfill(
                (uint32)cost_table, start_x, start_y, move_range,
                (uint32)data_fd2_battle_tile_map_ptr,
                (uint32)data_fd2_tile_attribute_table_ptr);

            /* Follow the long path and keep its last tile in range. */
            x = start_x;
            y = start_y;
            best_x = target_x;
            best_y = target_y;
            /* The tile map pointer is fetched once, after the index is
             * cleared (0x14CE7-0x14CE9). */
            for (i = 0, tile_map = data_fd2_battle_tile_map_ptr; i < count; i++) {
                direction = path[i];
                if (direction == FACING_DOWN) {
                    y++;
                } else if (direction == FACING_LEFT) {
                    x--;
                } else if (direction == FACING_UP) {
                    y--;
                } else {
                    x++;
                }
                if (tile_map->tiles[data_fd2_battle_map_width_tiles * y + x]
                        .range_mark != BATTLE_TILE_NOT_IN_RANGE) {
                    best_x = x;
                    best_y = y;
                }
            }
            target_x = best_x;
            target_y = best_y;
        }
    }

    fd2_battle_reset_tile_transient_state(
        (uint32)data_fd2_battle_tile_map_ptr);
    fd2_mark_opposing_unit_tiles(team_selector);
    fd2_init_movement_range_floodfill(
        (uint32)cost_table, start_x, start_y, move_range,
        (uint32)data_fd2_battle_tile_map_ptr,
        (uint32)data_fd2_tile_attribute_table_ptr);
    fd2_mark_char_occupant_tiles_for_team(char_idx, team_selector);
    count = fd2_collect_unmarked_tile_positions((uint32)candidates);

    best_x = target_x;
    best_y = target_y;
    best_distance = 0xFF;
    best_skew = 0xFF;
    for (i = 0; i < count; i++) {
        x = candidates[i].x;
        y = candidates[i].y;
        /* The original takes |dx| before it forms dy, and keeps the
         * second |dx| in dx (0x14DE3-0x14E36). */
        dx = (int)(x - target_x);
        distance = abs(dx);
        dy = (int)(y - target_y);
        distance += abs(dy);
        skew = abs((dx = abs(dx)) - abs(dy));
        if (distance < best_distance
            || (distance == best_distance && skew < best_skew)) {
            best_x = x;
            best_y = y;
            best_distance = distance;
            best_skew = skew;
        }
    }

    fd2_battle_reset_tile_transient_state(
        (uint32)data_fd2_battle_tile_map_ptr);
    fd2_mark_opposing_unit_tiles(team_selector);
    walked = fd2_pathfind_to_destination(
        (uint32)cost_table, start_x, start_y, move_range,
        (uint32)path, best_x, best_y, PATHFIND_MODE_PATH,
        (uint32)data_fd2_battle_tile_map_ptr,
        (uint32)data_fd2_tile_attribute_table_ptr);
    fd2_battle_reset_tile_transient_state(
        (uint32)data_fd2_battle_tile_map_ptr);

    if (walked != 0) {
        fd2_walk_path_animation_loop(char_idx, (uint32)path, (uint32)walked);
        walked = 1;
    }

    free(path);
    free(candidates);
    return walked;
}

/* ----------------------------------------------------------------
 * fd2_compute_aoe_targets @ 0x14818
 *
 * Mark the tiles reached from (center_x, center_y) by a range code in
 * battle_tile.range_mark, then collect the living units that stand on a
 * marked tile and whose team passes team_filter. When out_buf is not 0
 * it is the address of a byte array that receives the runtime_char
 * index of each such unit, in array order; its size is not checked, so
 * it must hold as many entries as there are units. Returns the number
 * of such units.
 *
 * range_code (enum range_code) selects the shape:
 *   below RANGE_CODE_STRAIGHT_BASE -- a flood fill of range_code steps
 *     over the movement costs of JOB_DRAGON
 *     (fd2_init_movement_range_floodfill). When exclude_radius is not 0,
 *     every tile whose Manhattan distance from the centre is less than
 *     exclude_radius is then set back to BATTLE_TILE_NOT_IN_RANGE.
 *   RANGE_CODE_STRAIGHT_BASE or above -- a cross: the tiles of the
 *     centre row and of the centre column within
 *     range_code - RANGE_CODE_STRAIGHT_BASE of the centre get
 *     range_mark 0. No other tile is written, so the rest of the map
 *     keeps the marks it had; the callers reset the map with
 *     fd2_battle_reset_tile_transient_state after every use.
 *     exclude_radius is not read.
 * A unit counts when its tile's range_mark is not
 * BATTLE_TILE_NOT_IN_RANGE. Neither the cross nor the unit positions
 * are checked against the map size.
 * ---------------------------------------------------------------- */
int fd2_compute_aoe_targets(uint32 center_x, uint32 center_y,
                            uint32 out_buf, uint32 range_code,
                            uint32 exclude_radius, uint32 /* enum team_filter */ team_filter)
{
    int match_count;
    uint8 *range_mark;
    int row;
    int col;
    int dx;
    int char_idx;
    runtime_char *unit;
    int pos_x;
    int pos_y;

    match_count = 0;
    if ((int)range_code < (int)RANGE_CODE_STRAIGHT_BASE) {
        fd2_init_movement_range_floodfill(
            (uint32)fd2_get_movement_cost_table_for_job(JOB_DRAGON),
            center_x, center_y, range_code,
            (uint32)data_fd2_battle_tile_map_ptr,
            (uint32)data_fd2_tile_attribute_table_ptr);
        if (exclude_radius != 0) {
            /* Walk the range marks of all tiles in map order. */
            range_mark = (uint8 *)data_fd2_battle_tile_map_ptr
                + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark));
            for (row = 0; row < data_fd2_battle_map_height_tiles; row++) {
                for (col = 0; col < data_fd2_battle_map_width_tiles;
                     range_mark += sizeof(battle_tile), col++) {
                    dx = abs(col - (int)center_x);
                    if (abs(row - (int)center_y) + dx < (int)exclude_radius) {
                        *range_mark = BATTLE_TILE_NOT_IN_RANGE;
                    }
                }
            }
        }
    } else {
        /* range_code becomes the half-length of the cross. */
        range_code -= RANGE_CODE_STRAIGHT_BASE;
        for (col = 0; col < data_fd2_battle_map_width_tiles; col++) {
            if (abs(col - (int)center_x) <= (int)range_code) {
                data_fd2_battle_tile_map_ptr
                    ->tiles[center_y * data_fd2_battle_map_width_tiles + col].range_mark = 0;
            }
        }
        for (row = 0; row < data_fd2_battle_map_height_tiles; row++) {
            if (abs(row - (int)center_y) <= (int)range_code) {
                data_fd2_battle_tile_map_ptr
                    ->tiles[data_fd2_battle_map_width_tiles * row + center_x].range_mark = 0;
            }
        }
    }

    for (char_idx = 0; char_idx < data_fd2_battle_runtime_char_count; char_idx++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
        /* &tiles[pos_y * width + pos_x].range_mark, taken before the dead
         * flag is tested (0x14963-0x1497F). */
        pos_x = unit->pos_x;
        pos_y = unit->pos_y;
        range_mark = (uint8 *)data_fd2_battle_tile_map_ptr
            + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark))
            + (pos_x + pos_y * data_fd2_battle_map_width_tiles) * sizeof(battle_tile);
        if (unit->flags & (int)CHARFLAG_DEAD) {
            continue;
        }
        if (*range_mark == BATTLE_TILE_NOT_IN_RANGE) {
            continue;
        }
        if ((team_filter == TEAM_FILTER_ENEMY && unit->team == TEAM_ENEMY)
            || (team_filter == TEAM_FILTER_NOT_ENEMY && unit->team != TEAM_ENEMY)
            || (team_filter == TEAM_FILTER_NPC && unit->team == TEAM_NPC)
            || (team_filter == TEAM_FILTER_PLAYER && unit->team == TEAM_PLAYER)) {
            if (out_buf != 0) {
                ((uint8 *)out_buf)[match_count] = (uint8)char_idx;
            }
            match_count++;
        }
    }
    return match_count;
}

/* ----------------------------------------------------------------
 * fd2_ai_seek_optimal_position @ 0x14121
 *
 * Walk the unit char_idx toward a unit of the other side that a search
 * of AI_PATHFIND_EXTENDED_STEPS steps over its movement costs reaches.
 * The AI uses it when the unit found nothing to attack
 * (fd2_enemy_turn_action_dispatcher).
 *
 * team_selector is the walker's side as fd2_ai_walk_to_target_tile
 * takes it: 0 for a TEAM_ENEMY unit, non-zero otherwise. It is only
 * passed on, to fd2_mark_opposing_unit_tiles and the walk.
 *
 * The movement cost row is chosen as in fd2_ai_walk_to_target_tile:
 * that of the unit's job, of 龍騎士 for a flying unit, and of 劍士 for
 * 達克塞 whatever the first two say.
 *
 * fd2_mark_opposing_unit_tiles sets BATTLE_TILE_FLAG_UNIT on the tile
 * of every living unit of the other side. fd2_pathfind_to_destination
 * then runs in PATHFIND_MODE_LOCATE: the steps do not check the tile
 * flags, and every step onto a tile with BATTLE_TILE_FLAG_UNIT writes
 * that tile's x, y to dst_xy and makes the result 1. The tile kept
 * is the last one so reached in search order, which in general is not
 * the nearest; nothing is scored. The destination (0, 0) passed to the
 * search is only compared with the start tile.
 *
 * Returns 0 when the search returns PATHFIND_UNREACHABLE (no such tile
 * within reach) or the tile found is the unit's own. Otherwise the
 * cursor overlay is switched off, the cursor pans to the unit,
 * fd2_ai_walk_to_target_tile walks it toward the tile found, and the
 * overlay is set back to CURSOR_OVERLAY_CURSOR_ONLY; the result is 1
 * when the walk returned non-zero, else 0.
 *
 * A unit standing on (0, 0) matches the destination at the start, so
 * the search returns 0 even when no tile is found; dst_xy is then
 * read without having been written (0x141E2-0x141E7). After
 * fd2_attack_action_dispatch its stack slot still holds that function's AP - DP
 * difference (0x14F5F): a negative one gives a target far off the map, and the
 * unit walks 255 steps, off the map.
 * ---------------------------------------------------------------- */
int fd2_ai_seek_optimal_position(uint32 char_idx, uint32 team_selector)
{
    const runtime_char *unit;
    uint32 start_x;
    uint32 start_y;
    uint32 cost_job;
    uint8 *cost_table;
    uint8 dst_xy[2];
    uint32 dst_x;
    uint32 dst_y;
    int moved;

    moved = 0;
    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    start_x = unit->pos_x;
    start_y = unit->pos_y;
    cost_job = unit->job_id;
    if (fd2_check_char_is_flying(char_idx) != 0) {
        cost_job = JOB_DRAGON_KNIGHT;
    }
    if (unit->char_id == CHAR_DAKSE) {
        cost_job = JOB_SWORDSMAN;
    }

    cost_table = fd2_get_movement_cost_table_for_job((int)cost_job);
    fd2_mark_opposing_unit_tiles(team_selector);
    if (fd2_pathfind_to_destination(
            (uint32)cost_table, start_x, start_y, AI_PATHFIND_EXTENDED_STEPS,
            (uint32)dst_xy, 0, 0, PATHFIND_MODE_LOCATE,
            (uint32)data_fd2_battle_tile_map_ptr,
            (uint32)data_fd2_tile_attribute_table_ptr)
        == PATHFIND_UNREACHABLE) {
        fd2_battle_reset_tile_transient_state(
            (uint32)data_fd2_battle_tile_map_ptr);
        return 0;
    }
    fd2_battle_reset_tile_transient_state(
        (uint32)data_fd2_battle_tile_map_ptr);

    dst_x = dst_xy[0];
    dst_y = dst_xy[1];
    if (dst_x == start_x && dst_y == start_y) return moved;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_to_char(char_idx);
    if (fd2_ai_walk_to_target_tile(dst_x, dst_y, char_idx, team_selector) != 0)
        moved = 1;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    return moved;
}

/* ----------------------------------------------------------------
 * fd2_ai_advance_to_nearest_team_target @ 0x13E9C
 *
 * Walk the unit char_idx toward the nearest unit of the other side:
 * the AI's last resort when it has nothing to attack and no better
 * tile to seek (fd2_enemy_turn_action_dispatcher).
 *
 * team_selector is the walker's side as fd2_ai_walk_to_target_tile
 * takes it: 0 looks for units whose team is not TEAM_ENEMY, any other
 * value for TEAM_ENEMY units. It is passed on to the walk unchanged.
 *
 * Every entry of the runtime char array is scanned, without a check
 * of CHARFLAG_DEAD, and the one with the smallest Manhattan distance
 * to the walker is the target; of equally near units the first
 * scanned wins.
 *
 * Returns 0 when no unit matches or the target stands on the walker's
 * own tile. Otherwise the cursor overlay is switched off, the cursor
 * pans to the walker, fd2_ai_walk_to_target_tile walks it toward the
 * target's tile, and the overlay is set back to
 * CURSOR_OVERLAY_CURSOR_ONLY; the result is 1 when the walk returned
 * non-zero, else 0.
 * ---------------------------------------------------------------- */
int fd2_ai_advance_to_nearest_team_target(uint32 char_idx,
                                           uint32 team_selector)
{
    const runtime_char *unit;
    uint32 self_x;
    uint32 self_y;
    int best_dist;
    uint32 best_x;
    uint32 best_y;
    int moved;
    int i;
    uint32 x;
    uint32 y;
    int dist;

    best_dist = 0xFFFF;
    best_x = 0xFFFFFFFF;
    moved = 0;
    /* best_y is not set here: it is only read after best_x has been
     * set, and the original leaves its slot unset (0x13EAD-0x13EBD). */
    unit = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    self_x = unit->pos_x;
    self_y = unit->pos_y;

    for (i = 0; i < data_fd2_battle_runtime_char_count; i++) {
        unit = &data_fd2_battle_runtime_char_array_ptr[i];
        if (!((team_selector == 0 && unit->team != TEAM_ENEMY) ||
              (team_selector != 0 && unit->team == TEAM_ENEMY))) continue;
        x = unit->pos_x;
        y = unit->pos_y;
        dist = abs((int)self_x - (int)x) + abs((int)self_y - (int)y);
        if (dist >= best_dist) continue;
        best_x = x;
        best_y = y;
        best_dist = dist;
    }

    if (best_x == 0xFFFFFFFF) return 0;
    if (best_x == self_x && best_y == self_y) return moved;

    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    fd2_pan_cursor_to_char(char_idx);
    if (fd2_ai_walk_to_target_tile(best_x, best_y, char_idx, team_selector) != 0)
        moved = 1;
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    return moved;
}

/* ----------------------------------------------------------------
 * fd2_resolve_terrain_for_aoe_targets @ 0x2B5E1  (2 callers)
 *
 * Pick the cinematic backdrop (BG.DAT / TAI.DAT resource index) for the
 * target side of a spell-cast or special-attack cinematic, given
 * target_count runtime_char indices in target_idx_array.
 *
 * The result starts as the chapter's backdrop byte
 * (data_fd2_chapter_combat_cinematic_default_terrain_table[current chapter])
 * and the targets are visited from the last to the first. A target that
 * is not flying (fd2_check_char_is_flying) always replaces the result
 * with the cinematic_terrain byte of the tile it stands on. A flying
 * target replaces it only while the result is 0; otherwise the result
 * is kept as it is, which is either the chapter byte or the tile byte
 * of a target visited earlier. With target_count <= 0 the chapter byte
 * is returned unchanged.
 * ---------------------------------------------------------------- */
uint32 fd2_resolve_terrain_for_aoe_targets(int target_count,
                                           uint8 *target_idx_array)
{
    uint32 backdrop;
    runtime_char *target;
    int i;
    tile_info tile;

    backdrop = (uint32)data_fd2_chapter_combat_cinematic_default_terrain_table[
                   data_fd2_chapter_current_chapter_id];
    for (i = target_count - 1; i >= 0; i--) {
        target = &data_fd2_battle_runtime_char_array_ptr[target_idx_array[i]];
        fd2_read_tile_attribute_at_pos((uint32)target->pos_x,
                                       (uint32)target->pos_y, &tile);
        if (fd2_check_char_is_flying((uint32)target_idx_array[i]) == 0
            || backdrop == 0) {
            backdrop = (uint32)tile.attr.cinematic_terrain;
        }
    }
    return backdrop;
}
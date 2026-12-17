/*
 * pathfnd.c — Movement range flood fill + pathfinding.
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * Pathfind state globals (.object3, 0x60060+)
 *
 * Runtime-populated pathfinding state shared between the movement-range
 * flood-fill and the destination pathfinder. Each field is written by
 * fd2_init_movement_range_floodfill / fd2_pathfind_to_destination before
 * any reader runs, so the load-time value is zero (BSS).
 *
 * They are defined ahead of the functions because WPP386 only accepts a
 * global of this file in a #pragma aux code string after its definition
 * (E042 otherwise).
 * ---------------------------------------------------------------- */

/*
 * tile attribute table pointer @ 0x60060.
 * The orchestrators' last argument, stored 32-bit (MOV [0x60060],EAX at
 * 0x4E081 / 0x4E207); every caller passes
 * data_fd2_tile_attribute_flags_buffer_ptr. The two neighbour-step routines
 * (fd2_flood_fill_neighbor_step, fd2_pathfind_neighbor_step_with_tiebreak)
 * index it by the tile id (low 10 bits of the tile word) and read the record's
 * terrain_class (AND AH,3; SHL AX,2; ADD EAX,[0x60060]; INC EAX; MOV CH,[EAX]),
 * which then indexes the movement cost row in
 * data_fd2_battle_pathfind_move_cost_table_ptr. Zero at load (BSS); set by
 * both pathfind orchestrators before any reader runs.
 */
tile_attribute *data_fd2_battle_pathfind_tile_attribute_table_ptr;

/*
 * battle tile map pointer @ 0x60064.
 * The orchestrators' tile map argument, stored 32-bit (MOV [0x60064],EAX at
 * 0x4E068 / 0x4E1EE); every caller passes data_fd2_battle_tile_map_ptr. The
 * low bytes of the map's width and height are copied into
 * data_fd2_battle_pathfind_map_width / _height, and the origin tile's
 * range_mark address is computed from it (ADD EBX,[0x60064] at 0x4E0B4 /
 * 0x4E23A). Zero at load (BSS); set by both pathfind orchestrators.
 */
battle_tile_map *data_fd2_battle_pathfind_battle_tile_map_ptr;

/*
 * battle map width (tiles per row) @ 0x60068.
 * Single unsigned byte read from the tile-map header [pTile_map + 0] by
 * both orchestrators (MOV BL,byte ptr [EAX]; MOV byte ptr [0x60068],BL),
 * with map_height stored in the adjacent byte at 0x60069. Readers load it
 * 8-bit and zero-extend (MOV AL,[0x60068]; XOR AH,AH) before using it as
 * the unsigned row stride in tile-index math (map_width * src_y + src_x).
 * Zero at load; set at runtime by both pathfind orchestrators.
 */
uint8 data_fd2_battle_pathfind_map_width;

/*
 * battle map height (number of tile rows) @ 0x60069.
 * Single unsigned byte read from the tile-map header [pTile_map + 2] by both
 * orchestrators (MOV [0x60069] from the map header), stored in the byte
 * adjacent to map_width at 0x60068. Readers load it 8-bit and use it
 * unsigned as the down-direction bound in the flood-fill / pathfinder:
 * (uint8)(y + 1) < map_height. Zero at load; set at runtime by both
 * pathfind orchestrators.
 */
uint8 data_fd2_battle_pathfind_map_height;

/*
 * per-job movement-cost table pointer (secondary cost table) @ 0x6006A.
 * Holds the orchestrators' FIRST argument: the 20-byte per-tile-type movement
 * cost row for the acting unit's job class, i.e. the return value of
 * fd2_get_movement_cost_table_for_job(class) =
 * data_fd2_battle_movement_cost_table + class * 0x14 -- purely a table base
 * pointer. Both orchestrators write the full 32-bit
 * value at entry as the FIRST store of the pathfind setup (MOV ESI,[EBP+8];
 * MOV dword ptr [0x6006A],ESI at 0x4E047 and 0x4E1AD). In the original binary
 * the recursion leaves inherit that value through the live ESI register, so
 * Ghidra records only the two writes and no direct memory reads; the leaf
 * helper fd2_pathfind_neighbor_step_with_tiebreak
 * reads it back here as the secondary cost-table base, indexing it with the
 * tile-type index fetched from the primary attribute table
 * (data_fd2_battle_pathfind_tile_attribute_table_ptr):
 * tile_cost = *(uint8 *)(this_ptr + cost_idx). Stored 32-bit (used as an
 * address); zero at load, set at runtime by both pathfind orchestrators.
 */
const uint8 *data_fd2_battle_pathfind_move_cost_table_ptr;

/*
 * flood-fill / pathfind origin tile X (source column) @ 0x6006E.
 * Single unsigned byte. Both orchestrators write it at entry from the src_x
 * argument truncated to its low byte (MOV EAX,[EBP+0xC]; MOV [0x6006E],AL at
 * 0x4E050 and 0x4E1B6), in the contiguous seed block seed_x(0x6006E) /
 * seed_y(0x6006F) / max_steps(0x60070). Readers load it 8-bit and zero-extend
 * (XOR AH,AH; MOV AL,[0x6006E] at 0x4E0A7/0x4E22D; MOV DL,byte ptr [0x6006E]
 * at 0x4E0BA/0x4E240) before using it unsigned as the column term in the
 * origin tile-index math ((map_width * seed_y + seed_x) * 4 + 7). Scalar, not
 * an array (0x6006F is the separate seed_y field). Zero at load; set at
 * runtime by both pathfind orchestrators.
 */
uint8 data_fd2_battle_pathfind_floodfill_seed_x;

/*
 * flood-fill / pathfind origin tile Y (source row) @ 0x6006F.
 * Single unsigned byte. Both orchestrators write it at entry from the src_y
 * argument truncated to its low byte (MOV EAX,[EBP+0x10]; MOV [0x6006F],AL at
 * 0x4E058 and 0x4E1BE), in the contiguous seed block seed_x(0x6006E) /
 * seed_y(0x6006F) / max_steps(0x60070). Readers load it 8-bit and use it
 * unsigned as the row term in the origin tile-index math: it is the multiplier
 * in map_width * seed_y (MOV AH,byte ptr [0x6006F]; MUL AH at 0x4E09B/0x4E221)
 * and is also reloaded into DH (MOV DH,byte ptr [0x6006F] at 0x4E0C0/0x4E246)
 * as the starting y coordinate handed to the recursion. Scalar, not an array
 * (0x6006E is the separate seed_x field, 0x60070 the separate max_steps).
 * Zero at load; set at runtime by both pathfind orchestrators.
 */
uint8 data_fd2_battle_pathfind_floodfill_seed_y;

/*
 * flood-fill / pathfind step budget (max_steps / range_remaining) @ 0x60070.
 * Single unsigned byte, last field of the contiguous seed block seed_x(0x6006E)
 * / seed_y(0x6006F) / max_steps(0x60070). Both orchestrators write it at entry
 * from the step-budget argument truncated to its low byte (MOV EAX,[EBP+0x14];
 * MOV [0x60070],AL at 0x4E060 and 0x4E1C6). It is then read 8-bit (MOV CL,byte
 * ptr [0x60070] at 0x4E0C6 / 0x4E24C) and stored as the origin tile's initial
 * movement cost (tile_map[(map_width*seed_y+seed_x)*4+7] = max_steps), giving
 * the flood-fill / recursion a full budget to decrement during expansion.
 * Scalar, not an array (0x6006F is the separate seed_y field). Zero at load;
 * set at runtime by both pathfind orchestrators.
 */
uint8 data_fd2_battle_pathfind_floodfill_max_steps;

/*
 * pathfind destination tile X (target column) @ 0x60071.
 * Single unsigned byte, first field of the destination-coord pair dst_x(0x60071)
 * / dst_y(0x60072). Written only by the path-aware orchestrator
 * fd2_pathfind_to_destination at entry from the dst_x argument truncated to its
 * low byte (MOV EAX,[EBP+0x1C]; MOV [0x60071],AL at 0x4E1D6); the plain
 * flood-fill orchestrator never sets it. Read 8-bit by
 * fd2_pathfind_check_destination_save_path as the destination column compared
 * against the current search position (in_DL == data_fd2_battle_pathfind_dst_x;
 * CMP DL,[0x60071] at 0x4E401) to decide arrival. Scalar, not an array (0x60072 is the separate
 * dst_y field). Zero at load; set at runtime by the path-aware orchestrator.
 */
uint8 data_fd2_battle_pathfind_dst_x;

/*
 * pathfind destination tile Y (target row) @ 0x60072.
 * Single unsigned byte, second field of the destination-coord pair dst_x(0x60071)
 * / dst_y(0x60072). Written only by the path-aware orchestrator
 * fd2_pathfind_to_destination at entry from the dst_y argument truncated to its
 * low byte (MOV EAX,[EBP+0x20]; MOV [0x60072],AL at 0x4E1DE); the plain
 * flood-fill orchestrator never sets it. Read 8-bit by
 * fd2_pathfind_check_destination_save_path as the destination row compared
 * against the current search position (in_DH == data_fd2_battle_pathfind_dst_y
 * at 0x4E409) to decide arrival. Scalar, not an array (0x60071 is the separate
 * dst_x field). Zero at load; set at runtime by the path-aware orchestrator.
 */
uint8 data_fd2_battle_pathfind_dst_y;

/*
 * pathfind path output buffer base pointer @ 0x60073.
 * Holds the caller-supplied output-buffer base where the search records the
 * resulting path (passed as the output-buffer argument). Written only by the
 * path-aware orchestrator fd2_pathfind_to_destination at entry, storing the
 * full 32-bit pointer (MOV EAX,[EBP+0x18]; MOV [0x60073],EAX at 0x4E1CE); the
 * plain flood-fill orchestrator never sets it. Read back by the path-recording
 * helpers as a (uint8 *) and written through byte-by-byte:
 * fd2_pathfind_record_destination_xy stores the landed (x, y) at [0]/[1], and
 * fd2_pathfind_check_destination_save_path copies the direction stack into it
 * (out_iter[0] = dir; out_iter += 1) for best_path_length steps. Single scalar
 * pointer, not a table. Zero at load; set at runtime by the path-aware
 * orchestrator.
 */
uint8 *data_fd2_battle_pathfind_path_output_buffer_ptr;

/*
 * pathfind best-known path length so far @ 0x60078.
 * Single unsigned byte holding the shortest step depth at which the directional
 * DFS has reached the destination during the current search; it is the running
 * minimum that later arrivals must beat. Initialised to 0xFF (the "no path yet"
 * sentinel, so any first arrival wins) by the path-aware orchestrator
 * fd2_pathfind_to_destination right after zeroing current_depth (MOV byte ptr
 * [0x60078],0xFF at 0x4E261), and read back by that same orchestrator as the
 * return value (XOR EAX,EAX; MOV AL,[0x60078] at 0x4E275). Updated and read
 * 8-bit unsigned by fd2_pathfind_check_destination_save_path: the depth-vs-best
 * guard is an unsigned compare (CMP AH,byte ptr [0x60078]; JA at 0x4E417), and
 * on pass the current depth is stored as the new best (MOV byte ptr
 * [0x60078],AH at 0x4E41F). Also set to 1 by
 * fd2_pathfind_record_destination_xy when a mode-2 step reaches a
 * BATTLE_TILE_FLAG_UNIT tile (MOV byte ptr [0x60078],1 at 0x4E3C6); that 1 is
 * not a depth, it only marks the search result as found. Scalar, not an array. Write-before-read:
 * the orchestrator overwrites it with 0xFF before any reader runs, so the load
 * value is never observed.
 */
uint8 data_fd2_battle_pathfind_best_path_length;

/*
 * pathfind neighbor-step mode flags @ 0x6017A.
 * Single unsigned byte selecting the neighbor-step commit policy for the
 * path-aware search. Written 8-bit by the path-aware orchestrator
 * fd2_pathfind_to_destination at entry, storing its mode_flags argument
 * (MOV [0x6017A],AL at 0x4E1E6); the plain flood-fill orchestrator never sets
 * it. Read back 8-bit unsigned by fd2_pathfind_neighbor_step_with_tiebreak as
 * two equality probes against small constants: on a cost tie, the tiebreak is
 * attempted only when the value is 1 (CMP byte ptr [0x6017A],0x1 at 0x4E35B),
 * and the ignore-obstacles + destination-record path is taken only when the
 * value is 2 (CMP byte ptr [0x6017A],0x2 at 0x4E385). Modes: 0 = standard
 * (strictly-better commits, ties never win); 1 = standard + direction-diversity
 * tiebreak; 2 = ignore-obstacles + dst-record. Scalar, not an array (the
 * adjacent nonzero bytes belong to separate globals). Zero at load;
 * write-before-read (the orchestrator sets it before any reader runs).
 */
uint8 data_fd2_battle_pathfind_mode_flags; /* enum pathfind_mode */

/*
 * pathfind current recursion depth @ 0x60077.
 * Single unsigned byte tracking how many tiles deep the directional DFS
 * currently is; it doubles as the candidate step count compared against
 * best_path_length when the destination is reached. Zeroed 8-bit by the
 * path-aware orchestrator fd2_pathfind_to_destination at entry (MOV byte ptr
 * [0x60077],0 right after storing the search params, paired with the 0xFF
 * init of best_path_length). The recursive expander
 * fd2_pathfind_recursive_with_direction increments it on entry and decrements
 * it on exit, both 8-bit (INC byte ptr [0x60077] at 0x4E28B, DEC byte ptr
 * [0x60077] at 0x4E329), so it holds the live depth of the current DFS branch.
 * Read 8-bit unsigned by fd2_pathfind_check_destination_save_path as the
 * arrival depth (compared to best, then stored as the new best on a win) and
 * by fd2_pathfind_count_unique_directions when walking the path-direction grid.
 * Scalar, not an array. Zero at load; write-before-read (the orchestrator
 * zeroes it before any reader runs, so the load value is never observed).
 */
uint8 data_fd2_battle_pathfind_current_depth;

/* ----------------------------------------------------------------
 * fd2_pathfind_count_unique_directions @ 0x4E3CF (1 caller: the cost-tie
 * branches of fd2_pathfind_neighbor_step_with_tiebreak @ 0x4E330)
 *
 * Count direction-change transitions along the current pathfind step stack and
 * return transition_count * 4 as a tiebreak weight. Walks the step stack
 * (data_fd2_battle_pathfind_step_stack) for data_fd2_battle_pathfind_current_depth
 * frames, 8 bytes per frame, reading each frame's direction byte at [+3]; every
 * time that byte differs from the previous frame's it counts one transition (the
 * PATHFIND_DIRECTION_NONE prev-dir sentinel makes the first frame always count). No params (state via
 * the pathfind globals); returns the count shifted left 2 (== count * 4) so paths
 * with more turns get a higher weight, biasing the search toward more natural
 * zigzag paths over straight-line diagonal shortcuts.
 * ---------------------------------------------------------------- */
uint8 fd2_pathfind_count_unique_directions(void)
{
    uint8 remain;
    uint8 unique_count;
    uint8 prev_dir;
    pathfind_step_frame *stack_ptr;

    stack_ptr = (pathfind_step_frame *)data_fd2_battle_pathfind_step_stack;
    unique_count = 0;
    prev_dir = PATHFIND_DIRECTION_NONE;
    remain = data_fd2_battle_pathfind_current_depth;
    do {
        if (stack_ptr->direction != prev_dir) {
            unique_count++;
            prev_dir = stack_ptr->direction;
        }
        stack_ptr += 1;
        remain--;
    } while (remain != 0);
    return unique_count << 2;
}

/* ----------------------------------------------------------------
 * fd2_init_movement_range_floodfill @ 0x4E040
 *
 * Marks the range a unit can reach from tile (x, y) with max_steps
 * movement steps: every reachable tile gets the number of steps left on
 * arrival in its battle_tile.range_mark, the start tile gets max_steps.
 * Tiles outside the range keep the mark they had (the callers clear the
 * map to BATTLE_TILE_NOT_IN_RANGE with
 * fd2_battle_reset_tile_transient_state first).
 *
 * The six arguments are first stored in the path search globals: the
 * cost row in data_fd2_battle_pathfind_move_cost_table_ptr (0x4E047),
 * the low bytes of x, y and max_steps in
 * data_fd2_battle_pathfind_floodfill_seed_x / _seed_y / _max_steps
 * (0x4E050-0x4E060), the map in
 * data_fd2_battle_pathfind_battle_tile_map_ptr with the low bytes of its
 * width and height in data_fd2_battle_pathfind_map_width / _map_height
 * (0x4E068-0x4E078), and the attribute table in
 * data_fd2_battle_pathfind_tile_attribute_table_ptr (0x4E081). The fill
 * itself reads only the width, the height and the attribute table from
 * these globals; the stored cost row pointer is never read back.
 *
 * The start tile's mark is at tile index (uint16)(width * y) + x (an
 * 8-bit MUL AH at 0x4E0A1): map + index * sizeof(battle_tile) +
 * offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark).
 * x and y are not checked against the map size. The mark is written
 * (0x4E0D2) and fd2_flood_fill_movement_range_recursive spreads the
 * range from there.
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD /
 * POPAD around the whole body, EBP reused as a plain register after the
 * arguments are read, an 8-bit MUL AH, and the recursion called with
 * everything in registers and nothing on the stack: ESI = cost row,
 * EBP = bytes from one map row to the next (width *
 * sizeof(battle_tile), 0x4E094), EBX = address of the start tile's
 * mark, DL / DH = x / y, CL = max_steps, EDI = start of
 * data_fd2_battle_pathfind_step_stack. The three functions of the fill
 * share these registers, so they are converted to assembly as one group:
 * the default build keeps each whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one, with no stack
 * probe; the portable C versions, compiled only with FD2_PORTABLE_C, are
 * the readable form and pass the register values as arguments. POPAD
 * restores every register, EAX included, so there is no return value.
 *
 * Args (cdecl):
 *   move_cost_row   -- address of one job's row of
 *                      data_fd2_battle_movement_cost_table
 *                      (fd2_get_movement_cost_table_for_job): the steps
 *                      one tile of each terrain class costs
 *   x, y            -- start tile; only the low byte of each is used
 *   max_steps       -- movement steps available; only the low byte is
 *                      used
 *   tile_map        -- address of the battle_tile_map
 *   tile_attributes -- address of the tile_attribute table, one record
 *                      per tile id
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_init_movement_range_floodfill(uint32 move_cost_row, uint32 x, uint32 y,
    uint32 max_steps, uint32 tile_map, uint32 tile_attributes)
{
    uint32 row_pitch;
    uint32 tile_index;
    uint8 *tile_mark;

    data_fd2_battle_pathfind_move_cost_table_ptr = (const uint8 *)move_cost_row;
    data_fd2_battle_pathfind_floodfill_seed_x = (uint8)x;
    data_fd2_battle_pathfind_floodfill_seed_y = (uint8)y;
    data_fd2_battle_pathfind_floodfill_max_steps = (uint8)max_steps;
    data_fd2_battle_pathfind_battle_tile_map_ptr = (battle_tile_map *)tile_map;
    data_fd2_battle_pathfind_map_width = (uint8)((battle_tile_map *)tile_map)->width;
    data_fd2_battle_pathfind_map_height = (uint8)((battle_tile_map *)tile_map)->height;
    data_fd2_battle_pathfind_tile_attribute_table_ptr = (tile_attribute *)tile_attributes;

    row_pitch = (uint32)data_fd2_battle_pathfind_map_width * sizeof(battle_tile);

    tile_index = (uint32)(uint16)((uint16)data_fd2_battle_pathfind_map_width
            * (uint16)data_fd2_battle_pathfind_floodfill_seed_y)
        + (uint32)data_fd2_battle_pathfind_floodfill_seed_x;
    tile_mark = (uint8 *)data_fd2_battle_pathfind_battle_tile_map_ptr
        + tile_index * sizeof(battle_tile)
        + offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark);

    *tile_mark = data_fd2_battle_pathfind_floodfill_max_steps;
    fd2_flood_fill_movement_range_recursive(
        (floodfill_step_frame *)data_fd2_battle_pathfind_step_stack,
        data_fd2_battle_pathfind_floodfill_seed_x,
        data_fd2_battle_pathfind_floodfill_seed_y,
        data_fd2_battle_pathfind_floodfill_max_steps,
        tile_mark, row_pitch, (const uint8 *)move_cost_row);
}
#else
/* The body is longer than one #pragma aux section may be, so it is three
 * sections run back to back: store the arguments, compute the row pitch
 * and the start tile's mark address, load the registers and call the
 * recursion. Together they preserve every register (PUSHAD ... POPAD).
 * The sections are given after the functions they call (below
 * fd2_flood_fill_neighbor_step). */
extern void fd2_init_movement_range_floodfill_store_args(void);
extern void fd2_init_movement_range_floodfill_locate_start(void);
extern void fd2_init_movement_range_floodfill_fill(void);

#pragma off (check_stack)
void fd2_init_movement_range_floodfill(uint32 move_cost_row, uint32 x, uint32 y,
    uint32 max_steps, uint32 tile_map, uint32 tile_attributes)
{
    fd2_init_movement_range_floodfill_store_args();
    fd2_init_movement_range_floodfill_locate_start();
    fd2_init_movement_range_floodfill_fill();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_flood_fill_movement_range_recursive @ 0x4E0DC
 *
 * One level of the movement range fill: from the tile at (x, y), reached
 * with remaining_steps steps left, tries the four neighbours in the
 * order right, left, down, up. A neighbour off the map is skipped
 * (right and down compare the incremented coordinate, unsigned, with
 * data_fd2_battle_pathfind_map_width / _map_height at 0x4E0EA and
 * 0x4E12C; left and up require a coordinate other than 0). For the
 * others fd2_flood_fill_neighbor_step decides whether entering improves
 * the neighbour's mark; when it does, the function calls itself for the
 * neighbour with the steps left there. Every direction starts again
 * from this tile's own coordinates, steps and mark address.
 *
 * The original keeps those four values in a floodfill_step_frame it
 * pushes on data_fd2_battle_pathfind_step_stack on entry
 * (0x4E0DC-0x4E0E5: x, y, remaining steps, mark address; ADD EDI,7,
 * the size of one frame), reloads them from the
 * frame before each of the last three directions, and pops the frame
 * on exit with a 16-bit SUB DI,7 (0x4E160), which equals EDI - 7 as
 * long as no frame of the buffer straddles a 64 KB address boundary.
 * It then reloads DX, CL and EBX from the frame once more
 * (0x4E164-0x4E16A); no caller uses them.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: EDI = next free frame,
 * DL / DH = x / y, CL = remaining steps, EBX = address of this tile's
 * battle_tile.range_mark, EBP = bytes from one map row to the next,
 * ESI = cost row, handed on untouched to fd2_flood_fill_neighbor_step;
 * the result of that function comes back in the carry flag and CL. On
 * return EDI, DX, CL and EBX hold their entry values. In the default
 * build (#pragma aux inline assembly, see
 * fd2_init_movement_range_floodfill) the function reads these registers
 * and ignores its stack arguments, and only the assembly versions call
 * it. In the portable C version, compiled only with FD2_PORTABLE_C, the
 * registers are the arguments.
 *
 * Args (portable C version):
 *   frame           -- next free frame of the step stack
 *   x, y            -- this tile
 *   remaining_steps -- steps left on this tile
 *   tile_mark       -- address of this tile's battle_tile.range_mark
 *   row_pitch       -- bytes from one map row to the next
 *   move_cost_row   -- the job's movement cost per terrain class
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_flood_fill_movement_range_recursive(floodfill_step_frame *frame,
    uint8 x, uint8 y, uint8 remaining_steps, uint8 *tile_mark,
    uint32 row_pitch, const uint8 *move_cost_row)
{
    uint8 steps_after;

    frame->x = x;
    frame->y = y;
    frame->remaining_steps = remaining_steps;
    frame->tile_mark_ptr = tile_mark;
    frame += 1;

    if ((uint8)(x + 1) < data_fd2_battle_pathfind_map_width) {
        if (fd2_flood_fill_neighbor_step(remaining_steps,
                tile_mark + sizeof(battle_tile), move_cost_row, &steps_after)) {
            fd2_flood_fill_movement_range_recursive(frame, (uint8)(x + 1), y,
                steps_after, tile_mark + sizeof(battle_tile), row_pitch,
                move_cost_row);
        }
    }

    if (x != 0) {
        if (fd2_flood_fill_neighbor_step(remaining_steps,
                tile_mark - sizeof(battle_tile), move_cost_row, &steps_after)) {
            fd2_flood_fill_movement_range_recursive(frame, (uint8)(x - 1), y,
                steps_after, tile_mark - sizeof(battle_tile), row_pitch,
                move_cost_row);
        }
    }

    if ((uint8)(y + 1) < data_fd2_battle_pathfind_map_height) {
        if (fd2_flood_fill_neighbor_step(remaining_steps,
                tile_mark + row_pitch, move_cost_row, &steps_after)) {
            fd2_flood_fill_movement_range_recursive(frame, x, (uint8)(y + 1),
                steps_after, tile_mark + row_pitch, row_pitch, move_cost_row);
        }
    }

    if (y != 0) {
        if (fd2_flood_fill_neighbor_step(remaining_steps,
                tile_mark - row_pitch, move_cost_row, &steps_after)) {
            fd2_flood_fill_movement_range_recursive(frame, x, (uint8)(y - 1),
                steps_after, tile_mark - row_pitch, row_pitch, move_cost_row);
        }
    }
}
#else
/* Two sections run back to back: push the frame and try right and left,
 * then try down and up and pop the frame. As a whole they change only
 * EAX and ECX. The sections are given after the functions they call
 * (below fd2_flood_fill_neighbor_step). */
extern void fd2_flood_fill_movement_range_recursive_x_axis(void);
extern void fd2_flood_fill_movement_range_recursive_y_axis(void);

#pragma off (check_stack)
void fd2_flood_fill_movement_range_recursive(floodfill_step_frame *frame,
    uint8 x, uint8 y, uint8 remaining_steps, uint8 *tile_mark,
    uint32 row_pitch, const uint8 *move_cost_row)
{
    fd2_flood_fill_movement_range_recursive_x_axis();
    fd2_flood_fill_movement_range_recursive_y_axis();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_flood_fill_neighbor_step @ 0x4E16E
 *
 * Decides whether the movement range fill enters one neighbour tile, and
 * marks it when it does. The tile id (battle_tile.tile_word &
 * BATTLE_TILE_ID_MASK) selects the tile_attribute record in
 * data_fd2_battle_pathfind_tile_attribute_table_ptr; its terrain_class
 * indexes the cost row. The tile is entered only when
 *   - the cost is not larger than the steps left (unsigned; SUB / JC at
 *     0x4E188-0x4E18B),
 *   - the steps left after paying it are larger than the tile's present
 *     range_mark, compared as signed bytes (CMP / JLE at
 *     0x4E18F-0x4E191), so BATTLE_TILE_NOT_IN_RANGE (-1) loses to any
 *     count from 0 to 0x7F and a tile already reached with as many or
 *     more steps left is not entered again, and
 *   - no marked unit stands on it (BATTLE_TILE_FLAG_UNIT clear).
 * On a tile next to a marked unit (BATTLE_TILE_FLAG_UNIT_ADJACENT) the
 * steps left become 0: the tile is in range but the move ends there. The
 * steps left are then written to the tile's range_mark.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: CL = steps left on the
 * tile the fill comes from, EBX = address of the neighbour's
 * battle_tile.range_mark (the tile word is at EBX - 3 and the flags at
 * EBX - 1), ESI = cost row. It returns with the carry flag clear and
 * CL = the steps left on the neighbour when the tile was entered, and
 * with the carry flag set when it was not (CL then holds no result). EAX
 * and CH are changed, EBX is not. The last two instructions (STC / RET
 * at 0x4E1A4) are also the refusal exit of
 * fd2_pathfind_neighbor_step_with_tiebreak, which jumps there from
 * 0x4E34D and 0x4E39C. In the default build (#pragma aux inline
 * assembly, see fd2_init_movement_range_floodfill) the function reads
 * these registers and ignores its stack arguments, and only
 * fd2_flood_fill_movement_range_recursive calls it. In the portable C
 * version, compiled only with FD2_PORTABLE_C, the registers are the
 * arguments, the carry flag is the return value and CL comes back
 * through steps_after.
 *
 * Args (portable C version):
 *   remaining_steps -- steps left on the tile the fill comes from
 *   tile_mark       -- address of the neighbour's battle_tile.range_mark
 *   move_cost_row   -- the job's movement cost per terrain class
 *   steps_after     -- set to the steps left on the neighbour when the
 *                      tile is entered
 * Returns (portable C version): non-zero when the tile was entered and
 * marked, 0 when it was not.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
int fd2_flood_fill_neighbor_step(uint8 remaining_steps, uint8 *tile_mark,
    const uint8 *move_cost_row, uint8 *steps_after)
{
    battle_tile *tile;
    tile_attribute *attr;
    uint8 cost;
    uint8 steps;

    tile = (battle_tile *)(tile_mark - offsetof(battle_tile, range_mark));
    /* 0x4E177: the record offset is formed in 16 bits (SHL AX,2). */
    attr = (tile_attribute *)((uint8 *)data_fd2_battle_pathfind_tile_attribute_table_ptr
        + (uint16)((tile->tile_word & BATTLE_TILE_ID_MASK) * sizeof(tile_attribute)));
    cost = move_cost_row[attr->terrain_class];

    if (cost > remaining_steps) {
        return 0;
    }
    steps = (uint8)(remaining_steps - cost);
    if ((int8)steps <= (int8)tile->range_mark) {
        return 0;
    }
    if (tile->flags & BATTLE_TILE_FLAG_UNIT) {
        return 0;
    }
    if (tile->flags & BATTLE_TILE_FLAG_UNIT_ADJACENT) {
        steps = 0;
    }
    tile->range_mark = steps;
    *steps_after = steps;
    return 1;
}
#else
extern int fd2_flood_fill_neighbor_step_body(void);
#pragma aux fd2_flood_fill_neighbor_step_body = \
    "xor eax,eax" \
    "mov ax,[ebx-3]" \
    "and ah,3" \
    "shl ax,2" \
    "add eax,data_fd2_battle_pathfind_tile_attribute_table_ptr" \
    "inc eax" \
    "mov ch,[eax]" \
    "xor eax,eax" \
    "mov al,ch" \
    "sub cl,[esi+eax]" \
    "jc S2" \
    "mov ch,[ebx]" \
    "cmp cl,ch" \
    "jle S2" \
    "mov al,[ebx-1]" \
    "test al,40h" \
    "jnz S2" \
    "test al,80h" \
    "jz S1" \
    "xor cl,cl" \
    "S1: mov [ebx],cl" \
    "clc" \
    "ret" \
    "S2: stc" \
    value [eax] \
    modify [eax ecx];

#pragma off (check_stack)
int fd2_flood_fill_neighbor_step(uint8 remaining_steps, uint8 *tile_mark,
    const uint8 *move_cost_row, uint8 *steps_after)
{
    return fd2_flood_fill_neighbor_step_body();
}
#pragma on (check_stack)

#pragma aux fd2_init_movement_range_floodfill_store_args = \
    "push ebp" \
    "mov ebp,esp" \
    "pushad" \
    "mov esi,[ebp+8]" \
    "mov data_fd2_battle_pathfind_move_cost_table_ptr,esi" \
    "mov eax,[ebp+0ch]" \
    "mov data_fd2_battle_pathfind_floodfill_seed_x,al" \
    "mov eax,[ebp+10h]" \
    "mov data_fd2_battle_pathfind_floodfill_seed_y,al" \
    "mov eax,[ebp+14h]" \
    "mov data_fd2_battle_pathfind_floodfill_max_steps,al" \
    "mov eax,[ebp+18h]" \
    "mov data_fd2_battle_pathfind_battle_tile_map_ptr,eax" \
    "mov bl,[eax]" \
    "mov data_fd2_battle_pathfind_map_width,bl" \
    "mov bl,[eax+2]" \
    "mov data_fd2_battle_pathfind_map_height,bl" \
    "mov eax,[ebp+1ch]" \
    "mov data_fd2_battle_pathfind_tile_attribute_table_ptr,eax" \
    modify [];

#pragma aux fd2_init_movement_range_floodfill_locate_start = \
    "xor eax,eax" \
    "xor ebp,ebp" \
    "mov al,data_fd2_battle_pathfind_map_width" \
    "xor ah,ah" \
    "shl eax,2" \
    "mov ebp,eax" \
    "mov al,data_fd2_battle_pathfind_map_width" \
    "mov ah,data_fd2_battle_pathfind_floodfill_seed_y" \
    "mul ah" \
    "mov ebx,eax" \
    "xor ah,ah" \
    "mov al,data_fd2_battle_pathfind_floodfill_seed_x" \
    "add ebx,eax" \
    "shl ebx,2" \
    "add ebx,7" \
    "add ebx,data_fd2_battle_pathfind_battle_tile_map_ptr" \
    modify [];

#pragma aux fd2_init_movement_range_floodfill_fill = \
    "mov dl,data_fd2_battle_pathfind_floodfill_seed_x" \
    "mov dh,data_fd2_battle_pathfind_floodfill_seed_y" \
    "mov cl,data_fd2_battle_pathfind_floodfill_max_steps" \
    "lea edi,dword ptr data_fd2_battle_pathfind_step_stack" \
    "mov [ebx],cl" \
    "call fd2_flood_fill_movement_range_recursive" \
    "popad" \
    "pop ebp" \
    modify [];

#pragma aux fd2_flood_fill_movement_range_recursive_x_axis = \
    "mov [edi],dx" \
    "mov [edi+2],cl" \
    "mov [edi+3],ebx" \
    "add edi,7" \
    "inc dl" \
    "cmp dl,data_fd2_battle_pathfind_map_width" \
    "jnc X1" \
    "add ebx,4" \
    "call fd2_flood_fill_neighbor_step" \
    "jc X1" \
    "call fd2_flood_fill_movement_range_recursive" \
    "X1: mov ebx,[edi-4]" \
    "mov cl,[edi-5]" \
    "mov dx,[edi-7]" \
    "or dl,dl" \
    "db 74h,11h" /* JZ Y0 */ \
    "dec dl" \
    "sub ebx,4" \
    "call fd2_flood_fill_neighbor_step" \
    "db 72h,05h" /* JC Y0 */ \
    "call fd2_flood_fill_movement_range_recursive" \
    modify [eax ecx];

#pragma aux fd2_flood_fill_movement_range_recursive_y_axis = \
    "Y0: mov ebx,[edi-4]" \
    "mov cl,[edi-5]" \
    "mov dx,[edi-7]" \
    "inc dh" \
    "cmp dh,data_fd2_battle_pathfind_map_height" \
    "jnc Y1" \
    "add ebx,ebp" \
    "call fd2_flood_fill_neighbor_step" \
    "jc Y1" \
    "call fd2_flood_fill_movement_range_recursive" \
    "Y1: mov ebx,[edi-4]" \
    "mov cl,[edi-5]" \
    "mov dx,[edi-7]" \
    "or dh,dh" \
    "jz Y2" \
    "dec dh" \
    "sub ebx,ebp" \
    "call fd2_flood_fill_neighbor_step" \
    "jc Y2" \
    "call fd2_flood_fill_movement_range_recursive" \
    "Y2: sub di,7" \
    "mov dx,[edi]" \
    "mov cl,[edi+2]" \
    "mov ebx,[edi+3]" \
    modify [eax ecx];
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_recursive_with_direction @ 0x4E27C (2 callers: the orchestrator
 * fd2_pathfind_to_destination @ 0x4E1A6 and itself)
 *
 * Direction-tracked recursive pathfind expansion: the path-aware twin of
 * fd2_flood_fill_movement_range_recursive @ 0x4E0DC. It visits the four
 * neighbours of the current tile in the binary's order right/left/down/up,
 * tags each visit with a direction code, and recurses into any neighbour whose
 * cost step improved -- exactly like the flood fill -- but additionally records
 * the per-level direction so the orchestrator can reconstruct the chosen path.
 *
 * In FD2.LE this is a register-passing routine (DL/DH = x/y, CL = residual
 * cost, EBX = the tile's marker pointer, EBP = the map_width*4 row stride live
 * for the whole search, EDI = the recursion stack cursor). Unlike the flood
 * fill -- whose 7-byte frames on the same buffer are read back only by the
 * level that pushed them -- here the recursion stack is real,
 * consumed data: each 8-byte frame {x, y, cost, dir} written into
 * data_fd2_battle_pathfind_step_stack at the current depth carries the
 * direction byte that fd2_pathfind_neighbor_step_with_tiebreak reads back
 * (via fd2_pathfind_count_unique_directions for its tiebreak weight, and via
 * fd2_pathfind_check_destination_save_path to copy the direction sequence into
 * the output buffer when the destination is reached). So this emit keeps native
 * C recursion + parameters for the control flow, but still maintains the step
 * stack frame {x, y, cost, dir} at data_fd2_battle_pathfind_step_stack[depth*8]
 * for every level, since the direction bytes there are load-bearing. The depth
 * marker data_fd2_battle_pathfind_current_depth is incremented on entry and
 * decremented on exit, matching the binary's INC/DEC of 0x60077.
 *
 *   x, y     : current tile coordinates (DL/DH).
 *   cost     : residual movement budget left at this tile (CL).
 *   btm_ptr  : pointer to this tile's marker byte in the battle tile map (EBX);
 *              the neighbour step reads the attribute word at [-3..-2] and the
 *              flags byte at [-1] relative to it.
 *
 * Direction codes written per branch (pState[3] / frame[+3], the binary's CH):
 *   3 = right, 1 = left, 0 = down (y+1), 2 = up (y-1).
 *
 * For each direction the neighbour coordinates are handed to
 * fd2_pathfind_neighbor_step_with_tiebreak (which the helpers see as DL/DH);
 * it returns non-zero (binary: carry clear) iff the neighbour improved and the
 * search should descend, with new_cost = the reduced residual to recurse with
 * (CL after the step, forced to 0 for an 0x80 movement-sink tile). The
 * original x/y/cost/btm_ptr persist across directions and the recursive call
 * (the binary reloads them from its saved frame; here the locals simply
 * persist), so every direction starts from the same residual.
 * ---------------------------------------------------------------- */
void fd2_pathfind_recursive_with_direction(uint8 x, uint8 y, uint8 cost,
    uint8 *btm_ptr)
{
    uint32 stride;
    uint8 new_cost;
    pathfind_step_frame *frame;

    /* Row stride in bytes = map_width tiles * 4 bytes/tile (EBP in the binary,
     * set once by the orchestrator). */
    stride = (uint32)data_fd2_battle_pathfind_map_width * 4;

    /* Push this level's frame {x, y, cost, dir} onto the recursion stack at the
     * current depth, then advance the depth marker (binary: write 8 bytes at
     * EDI then INC [0x60077]). The direction byte starts at 3 (right) and is
     * rewritten before each subsequent branch; the helpers read it back. */
    frame = (pathfind_step_frame *)&data_fd2_battle_pathfind_step_stack[
        (uint32)data_fd2_battle_pathfind_current_depth * sizeof(pathfind_step_frame)];
    frame->x = x;
    frame->y = y;
    frame->remaining_steps = cost;
    frame->direction = FACING_RIGHT;
    frame->tile_mark_ptr = btm_ptr;
    data_fd2_battle_pathfind_current_depth++;

    /* right: dir=3 (already set), (x+1) < map_width (unsigned) */
    if ((uint8)(x + 1) < data_fd2_battle_pathfind_map_width) {
        new_cost = 0;
        if (fd2_pathfind_neighbor_step_with_tiebreak((uint8)(x + 1), y, cost,
                btm_ptr + sizeof(battle_tile), &new_cost)) {
            fd2_pathfind_recursive_with_direction((uint8)(x + 1), y,
                new_cost, btm_ptr + sizeof(battle_tile));
        }
    }

    /* left: dir=1, x != 0 */
    frame->direction = FACING_LEFT;
    if (x != 0) {
        new_cost = 0;
        if (fd2_pathfind_neighbor_step_with_tiebreak((uint8)(x - 1), y, cost,
                btm_ptr - sizeof(battle_tile), &new_cost)) {
            fd2_pathfind_recursive_with_direction((uint8)(x - 1), y,
                new_cost, btm_ptr - sizeof(battle_tile));
        }
    }

    /* down: dir=0, (y+1) < map_height (unsigned) */
    frame->direction = FACING_DOWN;
    if ((uint8)(y + 1) < data_fd2_battle_pathfind_map_height) {
        new_cost = 0;
        if (fd2_pathfind_neighbor_step_with_tiebreak(x, (uint8)(y + 1), cost,
                btm_ptr + stride, &new_cost)) {
            fd2_pathfind_recursive_with_direction(x, (uint8)(y + 1),
                new_cost, btm_ptr + stride);
        }
    }

    /* up: dir=2, y != 0 */
    frame->direction = FACING_UP;
    if (y != 0) {
        new_cost = 0;
        if (fd2_pathfind_neighbor_step_with_tiebreak(x, (uint8)(y - 1), cost,
                btm_ptr - stride, &new_cost)) {
            fd2_pathfind_recursive_with_direction(x, (uint8)(y - 1),
                new_cost, btm_ptr - stride);
        }
    }

    /* Pop this level's frame (binary: SUB DI,8 reload + DEC [0x60077]). */
    data_fd2_battle_pathfind_current_depth--;
}

/* ----------------------------------------------------------------
 * fd2_pathfind_neighbor_step_with_tiebreak @ 0x4E330 (1 caller: all four
 * directions of fd2_pathfind_recursive_with_direction @ 0x4E27C)
 *
 * Path-aware inner step: the direction-recording twin of
 * fd2_flood_fill_neighbor_step @ 0x4E16E. It visits one neighbour, looks up its
 * movement cost via the same two-level cost tables, and -- when the new residual
 * cost beats (or, in mode 1, ties-then-wins against) the existing marker --
 * records the branch direction into the tile's direction nibble and conditionally
 * commits the marker, signalling the caller to recurse.
 *
 * In FD2.LE this is a register-passing leaf with no stack frame: residual cost in
 * CL, the tile's marker pointer in EBX, the secondary cost-table base live in ESI
 * (inherited from the orchestrator through the whole recursion), and it signals
 * "improved, keep expanding" back to the caller via the carry flag (CLC = recurse,
 * STC = skip). The neighbour x/y ride in DL/DH and are not touched by this routine
 * itself -- they exist only so its two destination helpers
 * (fd2_pathfind_record_destination_xy / fd2_pathfind_check_destination_save_path)
 * can read them. This emit is Layer-2 equivalent: the carry result becomes the int
 * return (non-zero == binary CLC), the residual handed to the recursion (CL) is
 * returned through new_cost_out, the ESI base is read from
 * data_fd2_battle_pathfind_move_cost_table_ptr (the global the orchestrator writes ESI
 * into at entry), and x/y are passed explicitly so the helpers receive them.
 *
 *   x, y           : neighbour tile coordinates (DL/DH; pass-through to helpers).
 *   remaining_cost : residual movement budget at the source tile (CL).
 *   btm_attr_ptr   : pointer to the neighbour tile's marker byte (EBX); the 16-bit
 *                    attribute word lives at [-3..-2], the packed direction nibble
 *                    at [-2], and the flags byte at [-1] relative to it.
 *   new_cost_out   : on a non-zero return, receives the residual passed to the
 *                    neighbour (remaining_cost - tile_cost, forced to 0 for an 0x80
 *                    sink in modes 0/1).
 *
 * Mode (data_fd2_battle_pathfind_mode_flags @ 0x6017A, set by the orchestrator):
 *   0: standard           -- strictly-better commits; ties never win.
 *   1: standard + tiebreak -- on a tie, commit iff the new path's direction-change
 *                            weight (fd2_pathfind_count_unique_directions, a count
 *                            of direction transitions in the step stack, *4) beats
 *                            the weight already packed in the marker's [-2] byte.
 *   2: ignore-obstacles + dst-record -- skips the passability gate and records the
 *                            destination on every commit.
 *
 * On any commit the chosen direction code (count*4) is OR'd into the marker's [-2]
 * byte, preserving that byte's low 2 bits (the attribute's high 2 bits, which the
 * cost lookup still needs). In modes 0/1 the marker itself (and the recurse
 * signal) is then withheld for an 0x40 impassable tile -- but the direction byte
 * has already been written -- while an 0x80 sink tile is marked reachable with
 * residual 0 so the search stops expanding past it.
 *
 * NOTE: in every commit the value stored into the marker byte ([0]) is the residual
 * cost CL (== remaining_cost - tile_cost, or 0 for a sink), exactly like the flood
 * fill; the direction code is stored separately in [-2]. (The original plate
 * comment mislabelled the marker write as "direction"; corrected here.)
 * ---------------------------------------------------------------- */
int fd2_pathfind_neighbor_step_with_tiebreak(uint8 x, uint8 y, uint8 remaining_cost,
    uint8 *btm_attr_ptr, uint8 *new_cost_out)
{
    uint16 attr_word;       /* AX  : raw 16-bit attribute word at [btm_attr_ptr-3] */
    uint8  cost_idx;        /* CH  : terrain class of the tile's attribute record */
    uint8  tile_cost;       /* cost_table[cost_idx] (ESI base) */
    uint8  new_cost;        /* CL  : remaining_cost - tile_cost */
    uint8  dir_code;        /* AL  : direction weight from count_unique_directions */
    uint8  flags;           /* AL  : flags byte at [btm_attr_ptr-1] */

    /* the low 10 bits of the tile word are the tile id; its attribute record
     * gives the terrain class, which indexes the movement cost row (ESI base). */
    attr_word = *(uint16 *)(btm_attr_ptr - 3);
    cost_idx = ((tile_attribute *)((uint32)data_fd2_battle_pathfind_tile_attribute_table_ptr
        + (uint16)((attr_word & BATTLE_TILE_ID_MASK) << 2)))->terrain_class;
    tile_cost = *(uint8 *)((uint32)data_fd2_battle_pathfind_move_cost_table_ptr
        + (uint32)cost_idx);

    /* tile too costly (binary SUB CL,cost -> carry / JC): skip, do not recurse. */
    if (tile_cost > remaining_cost) {
        return 0;
    }
    new_cost = (uint8)(remaining_cost - tile_cost);

    /* improvement gate is SIGNED (CMP CL,[btm]; JL/JG). */
    if ((int8)new_cost < (int8)*btm_attr_ptr) {
        return 0;                                  /* existing strictly better */
    }
    if ((int8)new_cost > (int8)*btm_attr_ptr) {
        dir_code = fd2_pathfind_count_unique_directions();
    } else {
        /* tie: only mode 1 attempts the direction-weight tiebreak. */
        if (data_fd2_battle_pathfind_mode_flags != PATHFIND_MODE_PATH_TIEBREAK) {
            return 0;
        }
        dir_code = fd2_pathfind_count_unique_directions();
        /* commit only if the new weight strictly beats the one already packed
         * into [-2] (its low 2 attr bits masked off): JBE -> skip. */
        if (dir_code <= (uint8)(*(btm_attr_ptr - 2) & (BATTLE_TILE_PATH_WEIGHT_MASK >> 8))) {
            return 0;
        }
    }

    /* commit: pack the direction code into [-2], preserving its low 2 bits (the
     * attribute's high 2 bits). */
    *(btm_attr_ptr - 2) = (uint8)(dir_code | (*(btm_attr_ptr - 2) & (BATTLE_TILE_ID_MASK >> 8)));

    if (data_fd2_battle_pathfind_mode_flags == PATHFIND_MODE_LOCATE) {
        /* mode 2: write the residual marker, record the destination, recurse. */
        *btm_attr_ptr = new_cost;
        *new_cost_out = new_cost;
        fd2_pathfind_record_destination_xy(x, y, btm_attr_ptr);
        return 1;
    }

    /* modes 0/1: gate the marker write on passability. */
    flags = *(btm_attr_ptr - 1);
    if ((flags & BATTLE_TILE_FLAG_UNIT) != 0) {
        return 0;                                  /* impassable: no marker, no recurse */
    }
    if ((flags & BATTLE_TILE_FLAG_UNIT_ADJACENT) != 0) {
        new_cost = 0;                              /* sink: reachable but no expand */
    }
    *btm_attr_ptr = new_cost;
    *new_cost_out = new_cost;
    fd2_pathfind_check_destination_save_path(x, y);
    return 1;
}

/* ----------------------------------------------------------------
 * fd2_pathfind_record_destination_xy @ 0x4E3B3 (1 caller: the mode-2 commit
 * branch of fd2_pathfind_neighbor_step_with_tiebreak @ 0x4E330)
 *
 * Mode-2 tile report: when an in-flight step commits on a tile whose flags byte
 * at [-1] has BATTLE_TILE_FLAG_UNIT (set before the search by
 * fd2_mark_opposing_unit_tiles on the tile of every unit of the other side, in
 * fd2_ai_seek_optimal_position), records the neighbour's (x, y) into the path
 * output buffer and sets best_path_length to 1. The 1 is not a step count: it
 * only makes the search result differ from PATHFIND_UNREACHABLE, which the
 * caller tests. A later report overwrites an earlier one. Reached only in mode 2
 * (PATHFIND_MODE_LOCATE), where the neighbour step skips the passability gate,
 * so a BATTLE_TILE_FLAG_UNIT tile is committed here rather than rejected.
 *
 * In FD2.LE this is a register-passing leaf with no stack frame: the neighbour
 * coordinates ride in DL/DH and the tile's marker pointer in EBX (it reads the
 * flags byte at [EBX-1]). This emit is Layer-2 equivalent: x/y are passed
 * explicitly (the caller already holds them) and btm_attr_ptr carries the EBX
 * marker pointer, so [btm_attr_ptr-1] is the same flags byte the binary tests.
 * The output buffer base is read from data_fd2_battle_pathfind_path_output_buffer_ptr
 * (the pointer the binary loads from 0x60073), and best_path_length is the byte
 * at 0x60078; both are the same globals the orchestrator set up for the search.
 *
 *   x, y         : neighbour tile coordinates (DL/DH in the binary) -> output.
 *   btm_attr_ptr : pointer to the neighbour tile's marker byte (EBX); the flags
 *                  byte tested here lives at [btm_attr_ptr-1].
 *
 * The binary loads the output-buffer pointer only inside the taken branch (after
 * the 0x40 test); this emit mirrors that by dereferencing the global inside the
 * if. void return.
 * ---------------------------------------------------------------- */
void fd2_pathfind_record_destination_xy(uint8 x, uint8 y, uint8 *btm_attr_ptr)
{
    uint8 *out_buf;

    if ((*(btm_attr_ptr - 1) & BATTLE_TILE_FLAG_UNIT) != 0) {
        out_buf = (uint8 *)data_fd2_battle_pathfind_path_output_buffer_ptr;
        out_buf[0] = x;
        out_buf[1] = y;
        data_fd2_battle_pathfind_best_path_length = 1;
    }
}

/* ----------------------------------------------------------------
 * fd2_pathfind_check_destination_save_path @ 0x4E401 (2 callers: the
 * orchestrator fd2_pathfind_to_destination @ 0x4E1A6 for the initial
 * origin-equals-destination check, and the mode-0/1 commit branch of
 * fd2_pathfind_neighbor_step_with_tiebreak @ 0x4E330 on every step)
 *
 * Path-completion check: when the current tile (x, y) is the destination and the
 * search reached it at a depth that is no worse than the best path found so far,
 * record this depth as the new best and snapshot the current direction sequence
 * (one direction byte per recursion level, taken from the step stack) into the
 * path output buffer.
 *
 * In FD2.LE this is a register-passing leaf with no stack frame: the current
 * tile coordinates ride in DL/DH and everything else is read from the pathfind
 * globals; it has no CALL instructions and returns void. This emit passes x/y
 * explicitly (DL/DH; the caller already holds them) and is otherwise a direct
 * Layer-2 transcription -- same global reads/writes, same guard order, same loop.
 *
 *   x, y : current tile coordinates (DL/DH in the binary).
 *
 * The depth-vs-best test is unsigned (binary CMP AH,[best]; JA), and
 * best_path_length is overwritten with the current depth as soon as that test
 * passes -- before the depth-nonzero guard -- so a zero-depth arrival still
 * lowers the best to 0 (binary stores AH into [0x60078], then OR AH,AH / JZ).
 * The copy loop walks the step stack with an 8-byte stride, taking each frame's
 * direction byte at [+3] (the binary's MOV AL,[ESI+3] / STOSB / ADD ESI,8), and
 * runs current_depth times into successive output-buffer bytes. void return.
 * ---------------------------------------------------------------- */
void fd2_pathfind_check_destination_save_path(uint8 x, uint8 y)
{
    uint8 *out_iter;
    pathfind_step_frame *stack_iter;
    uint8  remain;

    if (x == data_fd2_battle_pathfind_dst_x
        && y == data_fd2_battle_pathfind_dst_y
        && data_fd2_battle_pathfind_current_depth
               <= data_fd2_battle_pathfind_best_path_length) {
        data_fd2_battle_pathfind_best_path_length =
            data_fd2_battle_pathfind_current_depth;
        if (data_fd2_battle_pathfind_current_depth != 0) {
            stack_iter = (pathfind_step_frame *)data_fd2_battle_pathfind_step_stack;
            out_iter = (uint8 *)data_fd2_battle_pathfind_path_output_buffer_ptr;
            remain = data_fd2_battle_pathfind_current_depth;
            do {
                *out_iter = stack_iter->direction;
                stack_iter += 1;
                out_iter += 1;
                remain--;
            } while (remain != 0);
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_pathfind_to_destination @ 0x4E1A6 (3 callers: the AI position seeker
 * fd2_ai_seek_optimal_position @ 0x14121, the AI tile-walker
 * fd2_ai_walk_to_target_tile @ 0x14B78 (three call sites), and the player
 * action menu fd2_player_action_menu_loop @ 0x18890)
 *
 * Top-level destination pathfinding driver: the path-aware sibling of
 * fd2_init_movement_range_floodfill @ 0x4E040. It seeds the same pathfind
 * state globals (0x60060..0x6017A) from the caller's arguments, additionally
 * recording the destination coords, the path output buffer, the neighbor-step
 * mode, a zeroed recursion depth, and a 0xFF best-path-length sentinel; marks
 * the origin tile with the full step budget; then runs the destination check
 * once for the origin-equals-destination short-circuit and kicks off the
 * direction-tracked recursive search. It returns the best (shortest) step
 * count found: 0xFF = unreachable, 0 = origin already is the destination,
 * else N steps.
 *
 * In FD2.LE this is a register-passing setup routine (PUSH EBP / PUSHAD frame,
 * no __CHK). It spills all ten __cdecl stack arguments into the pathfind state
 * globals, reads map_width / map_height out of the tile-map header, computes
 * the origin tile's marker pointer and stores the step budget there, then --
 * with DL=seed_x, DH=seed_y, CL=max_steps, EBX=origin marker pointer, EDI=step
 * stack base live in registers -- issues two no-argument CALLs:
 * fd2_pathfind_check_destination_save_path (initial origin==dst check; it reads
 * the position from DL/DH) and fd2_pathfind_recursive_with_direction (the
 * directional DFS, which reloads seed_x/seed_y/max_steps/origin_ptr from those
 * same registers). The secondary cost-table base is captured into
 * data_fd2_battle_pathfind_move_cost_table_ptr (the binary's ESI spill, the FIRST
 * store) so the recursion leaves read it back from there. This emit is Layer-2
 * equivalent: the global spills are the same writes (same order / widths), the
 * origin pointer / marker write are identical, and the two no-argument binary
 * CALLs become native C calls passing the register values explicitly --
 * check_destination_save_path(seed_x, seed_y) and
 * recursive_with_direction(seed_x, seed_y, max_steps, origin_ptr). The return
 * value is data_fd2_battle_pathfind_best_path_length zero-extended to 32 bits
 * (the binary's XOR EAX,EAX; MOV AL,[0x60078] at 0x4E273; every caller uses
 * the whole EAX, hence the uint32 return type); neither CALL's EAX result is used, so the
 * Ghidra EAX-tracking artifact does not apply here.
 *
 *   ct  : caller context / secondary cost-table base (the binary's ESI spill,
 *         stored 32-bit into data_fd2_battle_pathfind_move_cost_table_ptr, where the
 *         leaf step reads it back as the cost table indexed by the primary
 *         table's secondary index).
 *   sx  : origin tile X (source column); truncated to its low byte into seed_x.
 *   sy  : origin tile Y (source row); truncated to its low byte into seed_y.
 *   ms  : movement step budget; truncated to its low byte into max_steps and
 *         written into the origin tile's marker as the starting residual.
 *   db  : path output buffer base; stored 32-bit into
 *         data_fd2_battle_pathfind_path_output_buffer_ptr, where the path
 *         recorders write the landed (x, y) / direction sequence.
 *   f1  : destination tile X; truncated to its low byte into dst_x.
 *   f2  : destination tile Y; truncated to its low byte into dst_y.
 *   md  : neighbor-step mode flags (0 = standard, 1 = standard + diversity
 *         tiebreak, 2 = ignore-obstacles + dst-record); low byte into
 *         data_fd2_battle_pathfind_mode_flags.
 *   tm  : battle tile map base (4-byte-per-tile map); stored 32-bit and used as
 *         the base for origin-tile address math; map_width = tm[0],
 *         map_height = tm[2].
 *   af  : primary tile-attribute -> cost lookup table base; stored 32-bit into
 *         data_fd2_battle_pathfind_tile_attribute_table_ptr.
 *
 * Origin marker pointer = tm + ((uint16)(map_width * seed_y) + seed_x) * 4 + 7.
 * The map_width * seed_y product is formed 8-bit-by-8-bit into a 16-bit value
 * (binary MUL AH), matching the (uint16) cast here (both operands <= 255 so it
 * never actually wraps).
 * ---------------------------------------------------------------- */
uint32 fd2_pathfind_to_destination(uint32 ct, uint32 sx, uint32 sy, uint32 ms,
    uint32 db, uint32 f1, uint32 f2, uint32 md, uint32 tm, uint32 af)
{
    uint8 *origin_ptr;
    uint32 tile_index;

    /* Spill the ten arguments into the pathfind state globals. caller_context
     * (the binary's ESI) is written first, then the seed block, output buffer,
     * destination coords, mode, tile map, and primary cost table -- same order /
     * widths as the binary's MOV stores at 0x4E1AD..0x4E207. */
    data_fd2_battle_pathfind_move_cost_table_ptr = (const uint8 *)ct;
    data_fd2_battle_pathfind_floodfill_seed_x = (uint8)sx;
    data_fd2_battle_pathfind_floodfill_seed_y = (uint8)sy;
    data_fd2_battle_pathfind_floodfill_max_steps = (uint8)ms;
    data_fd2_battle_pathfind_path_output_buffer_ptr = (uint8 *)db;
    data_fd2_battle_pathfind_dst_x = (uint8)f1;
    data_fd2_battle_pathfind_dst_y = (uint8)f2;
    data_fd2_battle_pathfind_mode_flags = (uint8)md;
    data_fd2_battle_pathfind_battle_tile_map_ptr = (battle_tile_map *)tm;
    data_fd2_battle_pathfind_map_width = (uint8)((battle_tile_map *)tm)->width;
    data_fd2_battle_pathfind_map_height = (uint8)((battle_tile_map *)tm)->height;
    data_fd2_battle_pathfind_tile_attribute_table_ptr = (tile_attribute *)af;

    /* Origin tile marker address inside the battle tile map (EBX in the
     * binary): ((map_width * seed_y) + seed_x) * 4 + 7, added to the map base. */
    tile_index = (uint32)(uint16)((uint16)data_fd2_battle_pathfind_map_width
            * (uint16)data_fd2_battle_pathfind_floodfill_seed_y)
        + (uint32)data_fd2_battle_pathfind_floodfill_seed_x;
    origin_ptr = (uint8 *)data_fd2_battle_pathfind_battle_tile_map_ptr
        + tile_index * sizeof(battle_tile)
        + offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark);

    /* Seed the origin with the full step budget so the search can decrement. */
    *origin_ptr = data_fd2_battle_pathfind_floodfill_max_steps;

    /* Reset the search bookkeeping: depth 0, best-path-length sentinel 0xFF
     * (so any first arrival wins). Binary: MOV [0x60077],0 / MOV [0x60078],0xFF. */
    data_fd2_battle_pathfind_current_depth = 0;
    data_fd2_battle_pathfind_best_path_length = PATHFIND_UNREACHABLE;

    /* Short-circuit: if the origin already is the destination, record path
     * length 0 (binary CALL 0x4E401 with DL=seed_x, DH=seed_y live). */
    fd2_pathfind_check_destination_save_path(
        data_fd2_battle_pathfind_floodfill_seed_x,
        data_fd2_battle_pathfind_floodfill_seed_y);

    /* Run the directional DFS (binary CALL 0x4E27C with DL=seed_x, DH=seed_y,
     * CL=max_steps, EBX=origin_ptr, EDI=step stack base live). */
    fd2_pathfind_recursive_with_direction(
        data_fd2_battle_pathfind_floodfill_seed_x,
        data_fd2_battle_pathfind_floodfill_seed_y,
        data_fd2_battle_pathfind_floodfill_max_steps,
        origin_ptr);

    return data_fd2_battle_pathfind_best_path_length;
}

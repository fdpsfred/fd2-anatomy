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
 * which then indexes the movement cost row in ESI. Zero at load (BSS); set by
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
 * movement cost row pointer @ 0x6006A.
 * The orchestrators' first argument: one job's 20-byte row of
 * data_fd2_battle_movement_cost_table (the steps one tile of each terrain
 * class costs), as returned by fd2_get_movement_cost_table_for_job. Both
 * orchestrators store it 32-bit as the first store of the setup
 * (MOV ESI,[EBP+8]; MOV [0x6006A],ESI at 0x4E047 and 0x4E1AD). Nothing reads
 * it back: the two neighbour-step routines read the cost row through ESI,
 * which the orchestrators load from the same argument and keep for the whole
 * search. Zero at load (BSS).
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
 * fd2_pathfind_to_destination at entry, storing the low byte of its mode argument
 * (MOV [0x6017A],AL at 0x4E1E6); the plain flood-fill orchestrator never sets
 * it. Read back 8-bit unsigned by fd2_pathfind_neighbor_step_with_tiebreak as
 * two equality tests: on an equal number of steps left, the direction-run
 * weight is compared only in PATHFIND_MODE_PATH_TIEBREAK (CMP byte ptr
 * [0x6017A],0x1 at 0x4E35B), and the tile flags are skipped and a
 * BATTLE_TILE_FLAG_UNIT tile reported instead of the destination compared
 * only in PATHFIND_MODE_LOCATE (CMP byte ptr [0x6017A],0x2 at 0x4E385); the
 * modes are described at fd2_pathfind_to_destination. Zero at load;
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
 * fd2_pathfind_to_destination @ 0x4E1A6
 *
 * Searches the battle tile map for a shortest path from tile (x, y) to
 * tile (dest_x, dest_y) with at most max_steps movement steps, and writes
 * the path to path_out as one direction code (enum facing) per step.
 * Returns the number of steps of the path, or PATHFIND_UNREACHABLE when
 * no path was found. Like the movement range fill
 * (fd2_init_movement_range_floodfill) the search writes the steps left on
 * arrival into battle_tile.range_mark of every tile it enters, the start
 * tile gets max_steps; the callers clear the map to
 * BATTLE_TILE_NOT_IN_RANGE with fd2_battle_reset_tile_transient_state
 * first.
 *
 * mode takes the values of enum pathfind_mode (only its low byte is used)
 * and selects how fd2_pathfind_neighbor_step_with_tiebreak treats a
 * neighbour:
 *   PATHFIND_MODE_PATH          -- a tile is entered only when it is
 *       reached with more steps left than its mark; a tile a marked unit
 *       stands on (BATTLE_TILE_FLAG_UNIT) is not entered, on a tile next
 *       to a marked unit (BATTLE_TILE_FLAG_UNIT_ADJACENT) the move ends;
 *       every entered tile is compared with the destination
 *       (fd2_pathfind_check_destination_save_path).
 *   PATHFIND_MODE_PATH_TIEBREAK -- the same, and a tile reached with as
 *       many steps left as its mark is entered again when the current
 *       path has more direction runs than the path that marked it.
 *   PATHFIND_MODE_LOCATE        -- the tile flags do not stop the search
 *       and entered tiles are not compared with the destination; every
 *       entered tile flagged BATTLE_TILE_FLAG_UNIT has its x, y written to
 *       path_out[0], path_out[1] and the result set to 1
 *       (fd2_pathfind_record_destination_xy).
 * In every mode the start tile itself is compared with the destination
 * before the search (0x4E268), so a start on the destination gives a path
 * of 0 steps.
 *
 * The ten arguments are first stored in the path search globals
 * (0x4E1AD-0x4E207): the cost row in
 * data_fd2_battle_pathfind_move_cost_table_ptr, the low bytes of x, y and
 * max_steps in data_fd2_battle_pathfind_floodfill_seed_x / _seed_y /
 * _max_steps, path_out in data_fd2_battle_pathfind_path_output_buffer_ptr,
 * the low bytes of dest_x, dest_y and mode in
 * data_fd2_battle_pathfind_dst_x / _dst_y / _mode_flags, the map in
 * data_fd2_battle_pathfind_battle_tile_map_ptr with the low bytes of its
 * width and height in data_fd2_battle_pathfind_map_width / _map_height,
 * and the attribute table in
 * data_fd2_battle_pathfind_tile_attribute_table_ptr. The stored cost row
 * pointer is never read back: the search reads the cost row from ESI.
 *
 * The start tile's mark is at tile index (uint16)(width * y) + x (an
 * 8-bit MUL AH at 0x4E227); x and y are not checked against the map size.
 * The mark is set to max_steps (0x4E258),
 * data_fd2_battle_pathfind_current_depth to 0 and
 * data_fd2_battle_pathfind_best_path_length to PATHFIND_UNREACHABLE; the
 * start tile is compared with the destination and
 * fd2_pathfind_recursive_with_direction searches from it. The result is
 * best_path_length zero-extended to 32 bits (0x4E273-0x4E275).
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSHAD /
 * POPAD around the body, EBP reused as a plain register after the
 * arguments are read, an 8-bit MUL AH, and the two callees called with
 * everything in registers and nothing on the stack: ESI = cost row,
 * EBP = bytes from one map row to the next (width *
 * sizeof(battle_tile), 0x4E21A), EBX = address of the start tile's mark,
 * DL / DH = x / y, CL = max_steps, EDI = start of
 * data_fd2_battle_pathfind_step_stack. The six functions of the search
 * share these registers, so they are converted to assembly as one group:
 * the default build keeps each whole body as #pragma aux inline assembly
 * that executes the original's instructions one for one, with no stack
 * probe; the portable C versions, compiled only with FD2_PORTABLE_C, are
 * the readable form and pass the register values as arguments. POPAD
 * restores every register; EAX is set after it, so the result is returned
 * in EAX.
 *
 * Args (cdecl):
 *   move_cost_row   -- address of one job's row of
 *                      data_fd2_battle_movement_cost_table
 *                      (fd2_get_movement_cost_table_for_job): the steps
 *                      one tile of each terrain class costs
 *   x, y            -- start tile; only the low byte of each is used
 *   max_steps       -- movement steps available; only the low byte is
 *                      used
 *   path_out        -- address of the buffer that receives the path (one
 *                      direction code per step) or, in
 *                      PATHFIND_MODE_LOCATE, the x, y of the tile found
 *   dest_x, dest_y  -- destination tile; only the low byte of each is used
 *   mode            -- enum pathfind_mode; only the low byte is used
 *   tile_map        -- address of the battle_tile_map
 *   tile_attributes -- address of the tile_attribute table, one record
 *                      per tile id
 * Returns: the number of steps of the path written to path_out (0 when
 * the start is the destination), 1 when PATHFIND_MODE_LOCATE found a
 * tile, PATHFIND_UNREACHABLE otherwise.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint32 fd2_pathfind_to_destination(uint32 move_cost_row, uint32 x, uint32 y,
    uint32 max_steps, uint32 path_out, uint32 dest_x, uint32 dest_y,
    uint32 mode, uint32 tile_map, uint32 tile_attributes)
{
    uint32 row_pitch;
    uint32 tile_index;
    uint8 *tile_mark;

    data_fd2_battle_pathfind_move_cost_table_ptr = (const uint8 *)move_cost_row;
    data_fd2_battle_pathfind_floodfill_seed_x = (uint8)x;
    data_fd2_battle_pathfind_floodfill_seed_y = (uint8)y;
    data_fd2_battle_pathfind_floodfill_max_steps = (uint8)max_steps;
    data_fd2_battle_pathfind_path_output_buffer_ptr = (uint8 *)path_out;
    data_fd2_battle_pathfind_dst_x = (uint8)dest_x;
    data_fd2_battle_pathfind_dst_y = (uint8)dest_y;
    data_fd2_battle_pathfind_mode_flags = (uint8)mode;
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
    data_fd2_battle_pathfind_current_depth = 0;
    data_fd2_battle_pathfind_best_path_length = PATHFIND_UNREACHABLE;

    fd2_pathfind_check_destination_save_path(
        data_fd2_battle_pathfind_floodfill_seed_x,
        data_fd2_battle_pathfind_floodfill_seed_y);
    fd2_pathfind_recursive_with_direction(
        (pathfind_step_frame *)data_fd2_battle_pathfind_step_stack,
        data_fd2_battle_pathfind_floodfill_seed_x,
        data_fd2_battle_pathfind_floodfill_seed_y,
        data_fd2_battle_pathfind_floodfill_max_steps,
        tile_mark, row_pitch, (const uint8 *)move_cost_row);

    return data_fd2_battle_pathfind_best_path_length;
}
#else
/* The body is longer than one #pragma aux section may be, so it is six
 * sections run back to back: store the start, the goal and the map
 * arguments, compute the row pitch and the start tile's mark address,
 * load the registers and run the search, and return the result. The
 * sections are given after the functions they call (below
 * fd2_pathfind_check_destination_save_path). */
extern void fd2_pathfind_to_destination_store_start(void);
extern void fd2_pathfind_to_destination_store_goal(void);
extern void fd2_pathfind_to_destination_store_map(void);
extern void fd2_pathfind_to_destination_locate_start(void);
extern void fd2_pathfind_to_destination_search(void);
extern uint32 fd2_pathfind_to_destination_return_best(void);

#pragma off (check_stack)
uint32 fd2_pathfind_to_destination(uint32 move_cost_row, uint32 x, uint32 y,
    uint32 max_steps, uint32 path_out, uint32 dest_x, uint32 dest_y,
    uint32 mode, uint32 tile_map, uint32 tile_attributes)
{
    fd2_pathfind_to_destination_store_start();
    fd2_pathfind_to_destination_store_goal();
    fd2_pathfind_to_destination_store_map();
    fd2_pathfind_to_destination_locate_start();
    fd2_pathfind_to_destination_search();
    return fd2_pathfind_to_destination_return_best();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_recursive_with_direction @ 0x4E27C
 *
 * One level of the path search (see fd2_pathfind_to_destination): from
 * the tile at (x, y), reached with remaining_steps steps left, tries the
 * four neighbours in the order right, left, down, up. A neighbour off the
 * map is skipped (right and down compare the incremented coordinate,
 * unsigned, with data_fd2_battle_pathfind_map_width / _map_height at
 * 0x4E293 and 0x4E2E1; left and up require a coordinate other than 0).
 * For the others fd2_pathfind_neighbor_step_with_tiebreak decides whether
 * the search enters the neighbour; when it does, the function calls
 * itself for the neighbour with the steps left there. Every direction
 * starts again from this tile's own coordinates, steps and mark address.
 *
 * The original keeps those values in a pathfind_step_frame it pushes on
 * data_fd2_battle_pathfind_step_stack on entry (0x4E27C-0x4E288: x, y,
 * remaining steps, the direction code FACING_RIGHT, mark address; ADD
 * EDI,8, the size of one frame) and adds 1 to
 * data_fd2_battle_pathfind_current_depth, so the frames of the current
 * path are the first current_depth frames of the buffer. Before each of
 * the other directions it reloads the values from the frame and writes
 * that direction's code (FACING_LEFT, FACING_DOWN, FACING_UP) into the
 * frame, before the map edge check (0x4E2B7, 0x4E2DC, 0x4E304): the
 * direction codes of the frames are the path that
 * fd2_pathfind_count_unique_directions and
 * fd2_pathfind_check_destination_save_path read. On exit it pops the
 * frame with a 16-bit SUB DI,8 (0x4E31B), which equals EDI - 8 as long as
 * no frame of the buffer straddles a 64 KB address boundary, reloads DX,
 * CX and EBX from it (0x4E31F-0x4E326; no caller uses them) and subtracts
 * 1 from current_depth. The frame keeps FACING_UP. Both the depth and the
 * frame cursor wrap without a check: 32 levels fill the 256-byte buffer.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: EDI = next free frame,
 * DL / DH = x / y, CL = remaining steps (CH is overwritten on entry),
 * EBX = address of this tile's battle_tile.range_mark, EBP = bytes from
 * one map row to the next, ESI = cost row, handed on untouched to
 * fd2_pathfind_neighbor_step_with_tiebreak; the result of that function
 * comes back in the carry flag and CL. On return EDI, DX, CL and EBX hold
 * their entry values, CH holds FACING_UP. In the default build (#pragma
 * aux inline assembly, see fd2_pathfind_to_destination) the function reads
 * these registers and ignores its stack arguments, and only the assembly
 * versions call it. In the portable C version, compiled only with
 * FD2_PORTABLE_C, the registers are the arguments.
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
void fd2_pathfind_recursive_with_direction(pathfind_step_frame *frame,
    uint8 x, uint8 y, uint8 remaining_steps, uint8 *tile_mark,
    uint32 row_pitch, const uint8 *move_cost_row)
{
    uint8 steps_after;

    frame->x = x;
    frame->y = y;
    frame->remaining_steps = remaining_steps;
    frame->direction = FACING_RIGHT;
    frame->tile_mark_ptr = tile_mark;
    data_fd2_battle_pathfind_current_depth++;

    if ((uint8)(x + 1) < data_fd2_battle_pathfind_map_width) {
        if (fd2_pathfind_neighbor_step_with_tiebreak((uint8)(x + 1), y,
                remaining_steps, tile_mark + sizeof(battle_tile),
                move_cost_row, &steps_after)) {
            fd2_pathfind_recursive_with_direction(frame + 1, (uint8)(x + 1),
                y, steps_after, tile_mark + sizeof(battle_tile), row_pitch,
                move_cost_row);
        }
    }

    frame->direction = FACING_LEFT;
    if (x != 0) {
        if (fd2_pathfind_neighbor_step_with_tiebreak((uint8)(x - 1), y,
                remaining_steps, tile_mark - sizeof(battle_tile),
                move_cost_row, &steps_after)) {
            fd2_pathfind_recursive_with_direction(frame + 1, (uint8)(x - 1),
                y, steps_after, tile_mark - sizeof(battle_tile), row_pitch,
                move_cost_row);
        }
    }

    frame->direction = FACING_DOWN;
    if ((uint8)(y + 1) < data_fd2_battle_pathfind_map_height) {
        if (fd2_pathfind_neighbor_step_with_tiebreak(x, (uint8)(y + 1),
                remaining_steps, tile_mark + row_pitch, move_cost_row,
                &steps_after)) {
            fd2_pathfind_recursive_with_direction(frame + 1, x,
                (uint8)(y + 1), steps_after, tile_mark + row_pitch, row_pitch,
                move_cost_row);
        }
    }

    frame->direction = FACING_UP;
    if (y != 0) {
        if (fd2_pathfind_neighbor_step_with_tiebreak(x, (uint8)(y - 1),
                remaining_steps, tile_mark - row_pitch, move_cost_row,
                &steps_after)) {
            fd2_pathfind_recursive_with_direction(frame + 1, x,
                (uint8)(y - 1), steps_after, tile_mark - row_pitch, row_pitch,
                move_cost_row);
        }
    }

    data_fd2_battle_pathfind_current_depth--;
}
#else
/* Four sections run back to back, one per direction: push the frame and
 * try right, then left, down, and up with the pop of the frame. As a
 * whole they change only EAX and ECX. The sections are given after the
 * functions they call (below fd2_pathfind_check_destination_save_path). */
extern void fd2_pathfind_recursive_with_direction_right(void);
extern void fd2_pathfind_recursive_with_direction_left(void);
extern void fd2_pathfind_recursive_with_direction_down(void);
extern void fd2_pathfind_recursive_with_direction_up(void);

#pragma off (check_stack)
void fd2_pathfind_recursive_with_direction(pathfind_step_frame *frame,
    uint8 x, uint8 y, uint8 remaining_steps, uint8 *tile_mark,
    uint32 row_pitch, const uint8 *move_cost_row)
{
    fd2_pathfind_recursive_with_direction_right();
    fd2_pathfind_recursive_with_direction_left();
    fd2_pathfind_recursive_with_direction_down();
    fd2_pathfind_recursive_with_direction_up();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_neighbor_step_with_tiebreak @ 0x4E330
 *
 * Decides whether the path search enters one neighbour tile, and marks it
 * when it does. The tile id (battle_tile.tile_word & BATTLE_TILE_ID_MASK)
 * selects the tile_attribute record in
 * data_fd2_battle_pathfind_tile_attribute_table_ptr; its terrain_class
 * indexes the cost row. The tile is refused when the cost is larger than
 * the steps left (unsigned; SUB / JC at 0x4E34A-0x4E34D) or when the
 * steps left after paying it are smaller than the tile's present
 * range_mark, compared as signed bytes (CMP / JL at 0x4E355-0x4E357), so
 * BATTLE_TILE_NOT_IN_RANGE (-1) loses to any count from 0 to 0x7F. With
 * more steps left the tile is taken; with as many, only in
 * PATHFIND_MODE_PATH_TIEBREAK and only when the direction-run weight of
 * the current path (fd2_pathfind_count_unique_directions) is larger,
 * unsigned, than the weight kept in the tile word
 * (BATTLE_TILE_PATH_WEIGHT_MASK; JBE at 0x4E371).
 *
 * A taken tile gets the new weight in its tile word, the tile id bits
 * kept (0x4E37A-0x4E382). In PATHFIND_MODE_LOCATE the steps left are then
 * written to range_mark and fd2_pathfind_record_destination_xy reports a
 * tile flagged BATTLE_TILE_FLAG_UNIT. In the other modes a tile flagged
 * BATTLE_TILE_FLAG_UNIT (a marked unit stands on it) is refused after all,
 * keeping the weight just written; on a tile flagged
 * BATTLE_TILE_FLAG_UNIT_ADJACENT (next to a marked unit) the steps left
 * become 0, so the move ends there; the steps left are written to
 * range_mark and fd2_pathfind_check_destination_save_path compares the
 * tile with the destination.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: CL = steps left on the
 * tile the search comes from, EBX = address of the neighbour's
 * battle_tile.range_mark (the tile word is at EBX - 3, its high byte at
 * EBX - 2 and the flags at EBX - 1), ESI = cost row, DL / DH = the
 * neighbour's x / y, which it only leaves for the two reporting callees.
 * It returns with the carry flag clear and CL = the steps left on the
 * neighbour when the tile was entered, and with the carry flag set when
 * it was not (CL then holds no result). EAX and CH are changed, EBX and
 * DX are not. Two of the refusals (0x4E34D, 0x4E39C) jump to the STC / RET
 * at the end of fd2_flood_fill_neighbor_step (0x4E1A4) instead of its own
 * STC / RET at 0x4E3B1. In the default build (#pragma aux inline
 * assembly, see fd2_pathfind_to_destination) the function reads these
 * registers and ignores its stack arguments, and only
 * fd2_pathfind_recursive_with_direction calls it. In the portable C
 * version, compiled only with FD2_PORTABLE_C, the registers are the
 * arguments, the carry flag is the return value and CL comes back through
 * steps_after.
 *
 * Args (portable C version):
 *   x, y            -- the neighbour tile
 *   remaining_steps -- steps left on the tile the search comes from
 *   tile_mark       -- address of the neighbour's battle_tile.range_mark
 *   move_cost_row   -- the job's movement cost per terrain class
 *   steps_after     -- set to the steps left on the neighbour when the
 *                      tile is entered
 * Returns (portable C version): non-zero when the tile was entered and
 * marked, 0 when it was not.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
int fd2_pathfind_neighbor_step_with_tiebreak(uint8 x, uint8 y,
    uint8 remaining_steps, uint8 *tile_mark, const uint8 *move_cost_row,
    uint8 *steps_after)
{
    battle_tile *tile;
    tile_attribute *attr;
    uint8 cost;
    uint8 steps;
    uint8 weight;
    uint8 *weight_byte;

    tile = (battle_tile *)(tile_mark - offsetof(battle_tile, range_mark));
    /* The weight is kept in the high byte of tile_word (0x4E369-0x4E382). */
    weight_byte = (uint8 *)tile + offsetof(battle_tile, tile_word) + 1;
    /* 0x4E339: the record offset is formed in 16 bits (SHL AX,2). */
    attr = (tile_attribute *)((uint8 *)data_fd2_battle_pathfind_tile_attribute_table_ptr
        + (uint16)((tile->tile_word & BATTLE_TILE_ID_MASK) * sizeof(tile_attribute)));
    cost = move_cost_row[attr->terrain_class];

    if (cost > remaining_steps) {
        return 0;
    }
    steps = (uint8)(remaining_steps - cost);
    if ((int8)steps < (int8)tile->range_mark) {
        return 0;
    }
    if ((int8)steps > (int8)tile->range_mark) {
        weight = fd2_pathfind_count_unique_directions();
    } else {
        if (data_fd2_battle_pathfind_mode_flags != PATHFIND_MODE_PATH_TIEBREAK) {
            return 0;
        }
        weight = fd2_pathfind_count_unique_directions();
        if (weight <= (uint8)(*weight_byte & (BATTLE_TILE_PATH_WEIGHT_MASK >> 8))) {
            return 0;
        }
    }
    *weight_byte = (uint8)(weight | (*weight_byte & (BATTLE_TILE_ID_MASK >> 8)));

    if (data_fd2_battle_pathfind_mode_flags == PATHFIND_MODE_LOCATE) {
        tile->range_mark = steps;
        fd2_pathfind_record_destination_xy(x, y, tile_mark);
        *steps_after = steps;
        return 1;
    }
    if (tile->flags & BATTLE_TILE_FLAG_UNIT) {
        return 0;
    }
    if (tile->flags & BATTLE_TILE_FLAG_UNIT_ADJACENT) {
        steps = 0;
    }
    tile->range_mark = steps;
    fd2_pathfind_check_destination_save_path(x, y);
    *steps_after = steps;
    return 1;
}
#else
/* Three sections run back to back: look up the cost and pay it, compare
 * with the mark and the weight and write the weight, then the
 * mode-dependent commit. As a whole they change only EAX and ECX. The
 * sections are given after the functions they call (below
 * fd2_pathfind_check_destination_save_path). */
extern void fd2_pathfind_neighbor_step_with_tiebreak_cost(void);
extern void fd2_pathfind_neighbor_step_with_tiebreak_weight(void);
extern int fd2_pathfind_neighbor_step_with_tiebreak_commit(void);

#pragma off (check_stack)
int fd2_pathfind_neighbor_step_with_tiebreak(uint8 x, uint8 y,
    uint8 remaining_steps, uint8 *tile_mark, const uint8 *move_cost_row,
    uint8 *steps_after)
{
    fd2_pathfind_neighbor_step_with_tiebreak_cost();
    fd2_pathfind_neighbor_step_with_tiebreak_weight();
    return fd2_pathfind_neighbor_step_with_tiebreak_commit();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_record_destination_xy @ 0x4E3B3
 *
 * The PATHFIND_MODE_LOCATE report of the path search (see
 * fd2_pathfind_to_destination): when the tile the search just entered is
 * flagged BATTLE_TILE_FLAG_UNIT (a marked unit stands on it), writes its
 * x, y to data_fd2_battle_pathfind_path_output_buffer_ptr[0], [1] and
 * sets data_fd2_battle_pathfind_best_path_length to 1. The 1 is not a
 * step count: it only makes the search result differ from
 * PATHFIND_UNREACHABLE. A later report overwrites an earlier one.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame). Its interface is registers only: DL / DH = x / y,
 * EBX = address of the tile's battle_tile.range_mark (the flags are at
 * EBX - 1). It changes AL and keeps EDI (PUSH / POP around the writes).
 * In the default build (#pragma aux inline assembly, see
 * fd2_pathfind_to_destination) the function reads these registers and
 * ignores its stack arguments, and only
 * fd2_pathfind_neighbor_step_with_tiebreak calls it. In the portable C
 * version, compiled only with FD2_PORTABLE_C, the registers are the
 * arguments.
 *
 * Args (portable C version):
 *   x, y      -- the tile the search just entered
 *   tile_mark -- address of its battle_tile.range_mark
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_pathfind_record_destination_xy(uint8 x, uint8 y, uint8 *tile_mark)
{
    battle_tile *tile;

    tile = (battle_tile *)(tile_mark - offsetof(battle_tile, range_mark));
    if (tile->flags & BATTLE_TILE_FLAG_UNIT) {
        data_fd2_battle_pathfind_path_output_buffer_ptr[0] = x;
        data_fd2_battle_pathfind_path_output_buffer_ptr[1] = y;
        data_fd2_battle_pathfind_best_path_length = 1;
    }
}
#else
extern void fd2_pathfind_record_destination_xy_body(void);
#pragma aux fd2_pathfind_record_destination_xy_body = \
    "mov al,[ebx-1]" \
    "test al,40h" \
    "jz P1" \
    "push edi" \
    "mov edi,data_fd2_battle_pathfind_path_output_buffer_ptr" \
    "mov [edi],dl" \
    "mov [edi+1],dh" \
    "mov byte ptr data_fd2_battle_pathfind_best_path_length,1" \
    "pop edi" \
    "P1:" \
    modify [eax];

#pragma off (check_stack)
void fd2_pathfind_record_destination_xy(uint8 x, uint8 y, uint8 *tile_mark)
{
    fd2_pathfind_record_destination_xy_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_count_unique_directions @ 0x4E3CF
 *
 * Returns the direction-run weight of the current path: the number of
 * runs of equal direction codes among the first
 * data_fd2_battle_pathfind_current_depth frames of
 * data_fd2_battle_pathfind_step_stack (a frame whose direction differs
 * from the one before starts a run; PATHFIND_DIRECTION_NONE before the
 * first frame makes it start one), shifted left by 2 in 8 bits so it fits
 * the BATTLE_TILE_PATH_WEIGHT_MASK bits of the tile word's high byte.
 * fd2_pathfind_neighbor_step_with_tiebreak compares it with a tile's kept
 * weight and stores it.
 *
 * The loop tests at its end with an 8-bit counter (DEC AH / JNZ at
 * 0x4E3F2): a depth of 0 counts 256 frames. The only caller runs after
 * fd2_pathfind_recursive_with_direction has raised the depth to at least
 * 1. The count is 8 bits and the shift drops its top two bits.
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame): 16-bit PUSH BX / PUSH AX save BX and AX, ESI is saved,
 * and AL is set after POP AX, so on return only AL has changed (the
 * caller keeps CL, EBX and DX across the call). In the default build
 * (#pragma aux inline assembly, see fd2_pathfind_to_destination) only
 * fd2_pathfind_neighbor_step_with_tiebreak calls it.
 *
 * Returns: the run count << 2, in 8 bits.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint8 fd2_pathfind_count_unique_directions(void)
{
    pathfind_step_frame *frame;
    uint8 frames_left;
    uint8 run_count;
    uint8 prev_direction;

    frame = (pathfind_step_frame *)data_fd2_battle_pathfind_step_stack;
    run_count = 0;
    prev_direction = PATHFIND_DIRECTION_NONE;
    frames_left = data_fd2_battle_pathfind_current_depth;
    do {
        if (frame->direction != prev_direction) {
            run_count++;
            prev_direction = frame->direction;
        }
        frame += 1;
        frames_left--;
    } while (frames_left != 0);
    return (uint8)(run_count << 2);
}
#else
extern uint8 fd2_pathfind_count_unique_directions_body(void);
#pragma aux fd2_pathfind_count_unique_directions_body = \
    "push bx" \
    "push esi" \
    "push ax" \
    "mov ah,data_fd2_battle_pathfind_current_depth" \
    "lea esi,dword ptr data_fd2_battle_pathfind_step_stack" \
    "xor bl,bl" \
    "mov bh,0ffh" \
    "K1: mov al,[esi+3]" \
    "cmp al,bh" \
    "jz K2" \
    "inc bl" \
    "mov bh,al" \
    "K2: add esi,8" \
    "dec ah" \
    "jnz K1" \
    "pop ax" \
    "pop esi" \
    "mov al,bl" \
    "shl al,2" \
    "pop bx" \
    value [al] \
    modify [eax];

#pragma off (check_stack)
uint8 fd2_pathfind_count_unique_directions(void)
{
    return fd2_pathfind_count_unique_directions_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_pathfind_check_destination_save_path @ 0x4E401
 *
 * Compares the tile (x, y) the path search just entered with the
 * destination (data_fd2_battle_pathfind_dst_x / _dst_y). On the
 * destination, when data_fd2_battle_pathfind_current_depth is not larger
 * (unsigned; JA at 0x4E41D) than data_fd2_battle_pathfind_best_path_length,
 * the depth becomes the new best and the direction codes of the first
 * depth frames of data_fd2_battle_pathfind_step_stack are copied to
 * data_fd2_battle_pathfind_path_output_buffer_ptr, one byte per step. A
 * later path of the same length replaces an earlier one.
 *
 * The best is stored before the depth is tested for 0 (0x4E41F-0x4E427),
 * and only a depth other than 0 copies: the call of
 * fd2_pathfind_to_destination for the start tile (depth 0) can only set
 * the best to 0. The copy loop tests at its end with an 8-bit counter
 * (DEC AH / JNZ at 0x4E43E).
 *
 * Hand-written assembly in the original (no __CHK stack probe and no
 * stack frame): DL / DH = x / y, ESI and EDI saved around a STOSB copy
 * loop counted down in AH. It changes EAX. In the default build (#pragma
 * aux inline assembly, see fd2_pathfind_to_destination) the function
 * reads DL / DH and ignores its stack arguments, and only
 * fd2_pathfind_to_destination and fd2_pathfind_neighbor_step_with_tiebreak
 * call it. In the portable C version, compiled only with FD2_PORTABLE_C,
 * the registers are the arguments.
 *
 * Args (portable C version):
 *   x, y -- the tile the search just entered
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_pathfind_check_destination_save_path(uint8 x, uint8 y)
{
    pathfind_step_frame *frame;
    uint8 *path_out;
    uint8 steps_left;

    if (x != data_fd2_battle_pathfind_dst_x
        || y != data_fd2_battle_pathfind_dst_y
        || data_fd2_battle_pathfind_current_depth
               > data_fd2_battle_pathfind_best_path_length) {
        return;
    }
    data_fd2_battle_pathfind_best_path_length =
        data_fd2_battle_pathfind_current_depth;
    if (data_fd2_battle_pathfind_current_depth == 0) {
        return;
    }
    frame = (pathfind_step_frame *)data_fd2_battle_pathfind_step_stack;
    path_out = data_fd2_battle_pathfind_path_output_buffer_ptr;
    steps_left = data_fd2_battle_pathfind_current_depth;
    do {
        *path_out = frame->direction;
        path_out += 1;
        frame += 1;
        steps_left--;
    } while (steps_left != 0);
}
#else
extern void fd2_pathfind_check_destination_save_path_body(void);
#pragma aux fd2_pathfind_check_destination_save_path_body = \
    "cmp dl,data_fd2_battle_pathfind_dst_x" \
    "jnz H2" \
    "cmp dh,data_fd2_battle_pathfind_dst_y" \
    "jnz H2" \
    "mov ah,data_fd2_battle_pathfind_current_depth" \
    "cmp ah,data_fd2_battle_pathfind_best_path_length" \
    "ja H2" \
    "mov data_fd2_battle_pathfind_best_path_length,ah" \
    "or ah,ah" \
    "jz H2" \
    "push esi" \
    "push edi" \
    "lea esi,dword ptr data_fd2_battle_pathfind_step_stack" \
    "mov edi,data_fd2_battle_pathfind_path_output_buffer_ptr" \
    "H1: mov al,[esi+3]" \
    "stosb" \
    "add esi,8" \
    "dec ah" \
    "jnz H1" \
    "pop edi" \
    "pop esi" \
    "H2:" \
    modify [eax];

#pragma off (check_stack)
void fd2_pathfind_check_destination_save_path(uint8 x, uint8 y)
{
    fd2_pathfind_check_destination_save_path_body();
}
#pragma on (check_stack)

#pragma aux fd2_pathfind_to_destination_store_start = \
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
    modify [eax];

#pragma aux fd2_pathfind_to_destination_store_goal = \
    "mov eax,[ebp+18h]" \
    "mov data_fd2_battle_pathfind_path_output_buffer_ptr,eax" \
    "mov eax,[ebp+1ch]" \
    "mov data_fd2_battle_pathfind_dst_x,al" \
    "mov eax,[ebp+20h]" \
    "mov data_fd2_battle_pathfind_dst_y,al" \
    "mov eax,[ebp+24h]" \
    "mov data_fd2_battle_pathfind_mode_flags,al" \
    modify [eax];

#pragma aux fd2_pathfind_to_destination_store_map = \
    "mov eax,[ebp+28h]" \
    "mov data_fd2_battle_pathfind_battle_tile_map_ptr,eax" \
    "mov bl,[eax]" \
    "mov data_fd2_battle_pathfind_map_width,bl" \
    "mov bl,[eax+2]" \
    "mov data_fd2_battle_pathfind_map_height,bl" \
    "mov eax,[ebp+2ch]" \
    "mov data_fd2_battle_pathfind_tile_attribute_table_ptr,eax" \
    modify [eax];

#pragma aux fd2_pathfind_to_destination_locate_start = \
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
    modify [eax];

#pragma aux fd2_pathfind_to_destination_search = \
    "mov dl,data_fd2_battle_pathfind_floodfill_seed_x" \
    "mov dh,data_fd2_battle_pathfind_floodfill_seed_y" \
    "mov cl,data_fd2_battle_pathfind_floodfill_max_steps" \
    "lea edi,dword ptr data_fd2_battle_pathfind_step_stack" \
    "mov [ebx],cl" \
    "mov byte ptr data_fd2_battle_pathfind_current_depth,0" \
    "mov byte ptr data_fd2_battle_pathfind_best_path_length,0ffh" \
    "call fd2_pathfind_check_destination_save_path" \
    "call fd2_pathfind_recursive_with_direction" \
    modify [eax];

#pragma aux fd2_pathfind_to_destination_return_best = \
    "popad" \
    "xor eax,eax" \
    "mov al,data_fd2_battle_pathfind_best_path_length" \
    "pop ebp" \
    value [eax] \
    modify [eax];

#pragma aux fd2_pathfind_recursive_with_direction_right = \
    "mov ch,3" \
    "mov [edi],dx" \
    "mov [edi+2],cx" \
    "mov [edi+4],ebx" \
    "add edi,8" \
    "inc byte ptr data_fd2_battle_pathfind_current_depth" \
    "inc dl" \
    "cmp dl,data_fd2_battle_pathfind_map_width" \
    "db 73h,0fh" /* JNC L0 */ \
    "add ebx,4" \
    "call fd2_pathfind_neighbor_step_with_tiebreak" \
    "db 72h,05h" /* JC L0 */ \
    "call fd2_pathfind_recursive_with_direction" \
    modify [eax ecx];

#pragma aux fd2_pathfind_recursive_with_direction_left = \
    "L0: mov ebx,[edi-4]" \
    "mov cx,[edi-6]" \
    "mov dx,[edi-8]" \
    "mov ch,1" \
    "mov [edi-5],ch" \
    "or dl,dl" \
    "db 74h,11h" /* JZ D0 */ \
    "dec dl" \
    "sub ebx,4" \
    "call fd2_pathfind_neighbor_step_with_tiebreak" \
    "db 72h,05h" /* JC D0 */ \
    "call fd2_pathfind_recursive_with_direction" \
    modify [eax ecx];

#pragma aux fd2_pathfind_recursive_with_direction_down = \
    "D0: mov ebx,[edi-4]" \
    "mov cx,[edi-6]" \
    "mov dx,[edi-8]" \
    "xor ch,ch" \
    "mov [edi-5],ch" \
    "inc dh" \
    "cmp dh,data_fd2_battle_pathfind_map_height" \
    "db 73h,0eh" /* JNC U0 */ \
    "add ebx,ebp" \
    "call fd2_pathfind_neighbor_step_with_tiebreak" \
    "db 72h,05h" /* JC U0 */ \
    "call fd2_pathfind_recursive_with_direction" \
    modify [eax ecx];

#pragma aux fd2_pathfind_recursive_with_direction_up = \
    "U0: mov ebx,[edi-4]" \
    "mov cx,[edi-6]" \
    "mov dx,[edi-8]" \
    "mov ch,2" \
    "mov [edi-5],ch" \
    "or dh,dh" \
    "jz U1" \
    "dec dh" \
    "sub ebx,ebp" \
    "call fd2_pathfind_neighbor_step_with_tiebreak" \
    "jc U1" \
    "call fd2_pathfind_recursive_with_direction" \
    "U1: sub di,8" \
    "mov dx,[edi]" \
    "mov cx,[edi+2]" \
    "mov ebx,[edi+4]" \
    "dec byte ptr data_fd2_battle_pathfind_current_depth" \
    modify [eax ecx];

#pragma aux fd2_pathfind_neighbor_step_with_tiebreak_cost = \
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
    "db 0fh,82h,51h,0feh,0ffh,0ffh" /* JC fd2_flood_fill_neighbor_step+36h */ \
    modify [eax ecx];

#pragma aux fd2_pathfind_neighbor_step_with_tiebreak_weight = \
    "mov al,[ebx]" \
    "cmp cl,al" \
    "db 7ch,58h" /* JL M3 */ \
    "jg W1" \
    "cmp byte ptr data_fd2_battle_pathfind_mode_flags,1" \
    "db 75h,4dh" /* JNZ M3 */ \
    "call fd2_pathfind_count_unique_directions" \
    "mov ah,[ebx-2]" \
    "and ah,0fch" \
    "cmp al,ah" \
    "db 76h,3eh" /* JBE M3 */ \
    "db 0ebh,05h" /* JMP W2 */ \
    "W1: call fd2_pathfind_count_unique_directions" \
    "W2: mov ah,[ebx-2]" \
    "and ah,3" \
    "or al,ah" \
    "mov [ebx-2],al" \
    modify [eax ecx];

#pragma aux fd2_pathfind_neighbor_step_with_tiebreak_commit = \
    "cmp byte ptr data_fd2_battle_pathfind_mode_flags,2" \
    "jnz M1" \
    "mov [ebx],cl" \
    "call fd2_pathfind_record_destination_xy" \
    "clc" \
    "ret" \
    "M1: mov al,[ebx-1]" \
    "test al,40h" \
    "db 0fh,85h,02h,0feh,0ffh,0ffh" /* JNZ fd2_flood_fill_neighbor_step+36h */ \
    "test al,80h" \
    "jz M2" \
    "xor cl,cl" \
    "M2: mov [ebx],cl" \
    "call fd2_pathfind_check_destination_save_path" \
    "clc" \
    "ret" \
    "M3: stc" \
    value [eax] \
    modify [eax ecx];
#endif

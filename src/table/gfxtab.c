/*
 * gfxtab.c -- graphics read-only data constants (.object2)
 *
 * Fixed numeric constants used by the graphics rendering primitives.
 */

#include "fd2.h"

/* data_fd2_graphics_range_mark_remap_table_idx_lookup @ 0x51A97
 *
 * Number of the palette-remap table (enum palette_remap_ramp, in the buffer at
 * data_fd2_graphics_palette_remap_tables_base) through which map tiles marked as in range
 * are drawn, indexed by data_fd2_battle_tile_map_anim_frame_counter. Remap tables 0 to 10 brighten
 * the picture less and less, so the marked tiles fade from bright to nearly normal and
 * back in one cycle of the counter. The length is also the limit at which
 * fd2_composite_battle_tile_map sets the counter back to 0 (0x12138). */
const uint8 data_fd2_graphics_range_mark_remap_table_idx_lookup[20] = {
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1
};

/*
 * gfxtab.c -- graphics read-only data constants (.object2)
 *
 * Fixed numeric constants used by the graphics rendering primitives.
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * data_fd2_graphics_tile_anim_palette_phase_lookup @ 0x51A97  (20 bytes, uint8[20])
 *
 * Triangle-wave phase lookup that maps the 20-frame tile-animation frame
 * counter (data_fd2_battle_tile_map_anim_frame_counter, wraps 0..0x13) to a
 * ping-pong palette-remap slot in the per-chapter tile-anim table:
 *   slot   = data_fd2_graphics_tile_anim_palette_phase_lookup[frame_counter];
 *   remap  = *(int*)(_data_fd2_tile_anim_table_base + slot*4 + 6)
 *            + _data_fd2_tile_anim_table_base;
 * Values rise 0..10 then fall 9..1, so the palette cycles forward then back
 * for a smooth shimmer instead of a hard wrap.
 *
 * Type/width proof (two readers, no writers -> read-only const):
 *   fd2_composite_battle_tile_map @0x12169 / fd2_blit_animated_tile_at_pos:
 *     MOV   EAX,[battle_tile_map_anim_frame_counter]
 *     MOVZX EAX,byte ptr [EAX + 0x51A97]      ; unsigned 8-bit load, stride 1
 *     MOV   EAX,dword ptr [EDX + EAX*0x4 + 6] ; slot used as *4 table index
 *   MOVZX of a single byte => uint8; counter wrap at 0x14 matches len 20.
 */
const uint8 data_fd2_graphics_tile_anim_palette_phase_lookup[20] = {
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1
};

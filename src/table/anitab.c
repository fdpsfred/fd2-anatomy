/*
 * anitab.c -- animation read-only constants and tables (.object2)
 */

#include "fd2.h"

/* data_fd2_animation_spell_palette_flash_r_table @ 0x51AAD
 *
 * Red component of the colour that VGA palette entry 0 flashes in while a spell is
 * cast, indexed by spell id (enum spell_id). The green and blue components are in
 * data_fd2_animation_spell_palette_flash_g_table and
 * data_fd2_animation_spell_palette_flash_b_table, with the same index. Values are
 * 6-bit DAC levels (0-0x3F).
 *
 * fd2_play_spell_palette_flash_with_sfx and fd2_play_figani_animation_loop write
 * the three bytes to the DAC and set the entry back to black after each flash. */
const uint8 data_fd2_animation_spell_palette_flash_r_table[SPELL_COUNT] = {
    0x3f,0x3f,0x3f,0x3f,0x2b,0x2b,0x2b,0x2b,0x3f,0x23,0x2e,0x2e,
    0x2e,0x3f,0x3f,0x3f,0x3f,0x32,0x32,0x32,0x3f,0x3f,0x23,0x1e,
    0x00,0x3f,0x0a,0x23,0x3f,0x3f,0x3f,0x3f,0x2b,0x3f,0x3f,0x2b
};

/* data_fd2_animation_spell_palette_flash_g_table @ 0x51AD1
 *
 * Green component of the spell flash colour; see
 * data_fd2_animation_spell_palette_flash_r_table. */
const uint8 data_fd2_animation_spell_palette_flash_g_table[SPELL_COUNT] = {
    0x00,0x00,0x00,0x00,0x32,0x32,0x32,0x32,0x3f,0x10,0x28,0x28,
    0x28,0x3d,0x3d,0x28,0x28,0x32,0x32,0x32,0x28,0x28,0x00,0x2a,
    0x00,0x3d,0x1f,0x19,0x3f,0x3f,0x3f,0x3f,0x32,0x3f,0x00,0x32
};

/* data_fd2_animation_spell_palette_flash_b_table @ 0x51AF5
 *
 * Blue component of the spell flash colour; see
 * data_fd2_animation_spell_palette_flash_r_table. */
const uint8 data_fd2_animation_spell_palette_flash_b_table[SPELL_COUNT] = {
    0x00,0x00,0x00,0x00,0x3c,0x3c,0x3c,0x3c,0x3f,0x08,0x1e,0x1e,
    0x1e,0x2e,0x2e,0x1e,0x1e,0x32,0x32,0x32,0x1e,0x1e,0x00,0x23,
    0x00,0x2e,0x00,0x00,0x3f,0x3f,0x3f,0x3f,0x3c,0x3f,0x00,0x3c
};

/* 0x51F15-0x51F32 (30 bytes) is the initial value of
 * fd2_animate_status_effect_overlay_flicker's local array color_template. */

/* 0x52006-0x52023 (30 bytes) is the initial value of
 * fd2_animate_spell_overlay_blink's local array color_base. */

/* 0x52096-0x520B9 (36 bytes) are the initial values of the three local
 * arrays src_x_offsets, src_y_offsets and src_steps of
 * fd2_cast_earthquake_spell_with_screen_shake. */

/* 0x524F8-0x52510 (20 + 5 bytes) are the initial values of
 * fd2_tick_summon_anim_variant_c_5slot_radial's local arrays x_offsets and
 * row_offsets. */

/* 0x52511-0x52538 (40 bytes) is the initial value of
 * fd2_tick_summon_anim_variant_d_3slot's local array x_offsets. */

/* 0x52539-0x52548 (16 bytes) is the initial value of
 * fd2_tick_summon_anim_variant_e_16slot's local array sprite_base. */

FD2_EXTERN_C_BEGIN
/* data_fd2_animation_ani_decoder_frame_dispatch_table @ 0x5276A
 *
 * Handlers of the chunk types of an ANI.DAT frame, indexed by the type byte at the
 * start of each chunk (fd2_ani_decoder_decode_frame_bytes, 0x36CB2-0x36CBC). The
 * index is not checked: a type above 9 calls through whatever follows the table.
 *
 * Types 0-3 change the palette, 4-6 fill or decode the whole picture, 7-9 change
 * separate parts of it.
 *
 * The element type has no parameters because the handlers take none on the stack:
 * the original passes the stream position in ESI, and each handler leaves it at
 * the next chunk. */
void (*const data_fd2_animation_ani_decoder_frame_dispatch_table[10])(void) = {
    fd2_ani_decoder_chunk_palette_fill_byte,
    fd2_ani_decoder_chunk_palette_load_literal,
    fd2_ani_decoder_chunk_palette_load_rle,
    fd2_ani_decoder_chunk_palette_load_run_pairs,
    fd2_ani_decoder_chunk_pixels_fill_byte,
    fd2_ani_decoder_chunk_pixels_copy_literal,
    fd2_ani_decoder_chunk_pixels_decode_rle,
    fd2_ani_decoder_chunk_sparse_set_byte,
    fd2_ani_decoder_chunk_sparse_set_run_byte,
    fd2_ani_decoder_chunk_sparse_copy_literal
};
FD2_EXTERN_C_END

/* data_fd2_animation_palette_cycle_rgb_table @ 0x60003
 *
 * Colours that fd2_update_palette_cycle_anim cycles through VGA palette entries
 * 0xE0-0xEF: 31 R, G, B triples of 6-bit DAC levels.
 *
 * Frame f (0-15) loads the 16 consecutive triples that start at triple f, so the
 * colours move by one entry per frame, and frame 15 ends at the last triple. */
const uint8 data_fd2_animation_palette_cycle_rgb_table[93] = {
    14, 21, 38,   13, 20, 37,   13, 20, 37,   13, 20, 37,
    12, 19, 36,   12, 19, 36,   11, 18, 35,   11, 18, 35,
    11, 18, 35,   11, 18, 35,   12, 19, 36,   12, 19, 36,
    13, 20, 37,   14, 21, 38,   14, 21, 38,   14, 21, 38,
    14, 21, 38,   13, 20, 37,   13, 20, 37,   13, 20, 37,
    12, 19, 36,   12, 19, 36,   11, 18, 35,   11, 18, 35,
    11, 18, 35,   11, 18, 35,   12, 19, 36,   12, 19, 36,
    13, 20, 37,   14, 21, 38,   14, 21, 38
};

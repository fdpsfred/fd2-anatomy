/*
 * anitab.c -- animation read-only constants and tables (.object2)
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * data_fd2_animation_spell_palette_flash_r_table @ 0x51AAD  (36 bytes, uint8[36])
 * data_fd2_animation_spell_palette_flash_g_table @ 0x51AD1  (36 bytes, uint8[36])
 * data_fd2_animation_spell_palette_flash_b_table @ 0x51AF5  (36 bytes, uint8[36])
 *
 * Per-spell VGA DAC index-0 flash colour: three adjacent 36-byte tables, one
 * per colour component, each indexed by spell_id (0x00..0x23 == 0..35). Both
 * readers index every table with the same spell_id:
 *   fd2_play_spell_palette_flash_with_sfx @ 0x1D700
 *     outp(0x3C9, r_table[spell_id]);   // 0x1D700 [EBX+0x51AAD]
 *     outp(0x3C9, g_table[spell_id]);   // 0x1D715 [EBX+0x51AD1]
 *     outp(0x3C9, b_table[spell_id]);   // 0x1D72A [EBX+0x51AF5]
 *   fd2_play_figani_animation_loop @ 0x2B855
 *     outp(0x3C9, r_table[spell_id]);   // then g / b (0x2B855, 0x2B86A, 0x2B87F)
 * Each byte is fed to the 8-bit VGA palette DAC data port (0x3C9); values are
 * 6-bit (max 0x3F), confirming an unsigned byte per component.
 *
 * Read-only (both xrefs are DATA reads; no writers); compiler rodata table.
 */
const uint8 data_fd2_animation_spell_palette_flash_r_table[SPELL_COUNT] = {
    0x3f,0x3f,0x3f,0x3f,0x2b,0x2b,0x2b,0x2b,0x3f,0x23,0x2e,0x2e,
    0x2e,0x3f,0x3f,0x3f,0x3f,0x32,0x32,0x32,0x3f,0x3f,0x23,0x1e,
    0x00,0x3f,0x0a,0x23,0x3f,0x3f,0x3f,0x3f,0x2b,0x3f,0x3f,0x2b
};
const uint8 data_fd2_animation_spell_palette_flash_g_table[SPELL_COUNT] = {
    0x00,0x00,0x00,0x00,0x32,0x32,0x32,0x32,0x3f,0x10,0x28,0x28,
    0x28,0x3d,0x3d,0x28,0x28,0x32,0x32,0x32,0x28,0x28,0x00,0x2a,
    0x00,0x3d,0x1f,0x19,0x3f,0x3f,0x3f,0x3f,0x32,0x3f,0x00,0x32
};
const uint8 data_fd2_animation_spell_palette_flash_b_table[SPELL_COUNT] = {
    0x00,0x00,0x00,0x00,0x3c,0x3c,0x3c,0x3c,0x3f,0x08,0x1e,0x1e,
    0x1e,0x2e,0x2e,0x1e,0x1e,0x32,0x32,0x32,0x1e,0x1e,0x00,0x23,
    0x00,0x2e,0x00,0x00,0x3f,0x3f,0x3f,0x3f,0x3c,0x3f,0x00,0x3c
};

/* ----------------------------------------------------------------
 * data_fd2_animation_status_overlay_flicker_color_template @ 0x51F15  (30 bytes, uint8[30])
 *
 * One byte per spell id 0x00..0x1D for the "status effect applied" flicker
 * animation. Sole reader fd2_animate_status_effect_overlay_flicker
 * (@ 0x1C2DA) copies the table into a stack array (MOV ECX,7 / REP MOVSD /
 * MOVSW @ 0x1C2EF..0x1C2FD = 30 bytes), reads the byte of its 2nd parameter,
 * the spell id (MOVZX @ 0x1C34B), and passes it as the 4th argument of
 * fd2_tile_blit_24x24_solid_color (PUSH @ 0x1C34F).
 *
 * The value has no effect: fd2_tile_blit_24x24_solid_color reads only its
 * first three arguments and fills with the low byte of the 3rd one, the row
 * pitch 0x1C8, so every spell is drawn in colour 0xC8. The values look like
 * palette indices (0xC0 for most spells; 0x92 / 0x48 / 0xD8 for spells
 * 0x11..0x13, 0x23 for spell 0x16), but nothing in the program uses them
 * as such.
 *
 * Read-only.
 */
const uint8 data_fd2_animation_status_overlay_flicker_color_template[30] = {
    0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,
    0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0x92,0x48,0xd8,
    0xc0,0xc0,0x23,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0,0xc0
};

/* ----------------------------------------------------------------
 * data_fd2_animation_spell_overlay_blink_color_base_table @ 0x52006  (30 bytes, uint8[30])
 *
 * First palette index of the 8-colour ramp each spell's hit overlay blinks
 * in, one byte per spell id 0x00..0x1D. Sole reader
 * fd2_animate_spell_overlay_blink (@ 0x1CD17) copies the table into a stack
 * array (MOV ECX,7 / REP MOVSD / MOVSW @ 0x1CD2C..0x1CD3A = 30 bytes) and
 * passes the byte of its spell id (MOVZX @ 0x1CDE9) as the 4th argument
 * (color_base) of fd2_tile_blit_24x24_with_tint_offset, which draws every
 * opaque pixel as color_base + ((pixel + tint_offset) & 7)
 * (ADD AL,AH / AND AL,DH / ADD AL,DL @ 0x4DC6B..0x4DC6F, DH = 7).
 *
 * Read-only; the table ends where the initial value of
 * fd2_grant_spell_to_char's local array bit_mask begins (0x52024).
 */
const uint8 data_fd2_animation_spell_overlay_blink_color_base_table[30] = {
    0x20,0x20,0x20,0x20,0x08,0x08,0x08,0x08,
    0xc8,0x08,0x08,0x08,0x08,0x08,0x10,0x10,
    0x10,0x10,0x08,0x08,0x10,0x10,0x10,0x08,
    0x08,0x10,0x10,0x10,0x08,0x08
};

/* ----------------------------------------------------------------
 * data_fd2_animation_earthquake_screen_shake_params_table @ 0x52096  (36 bytes, int32[9])
 *
 * Earthquake (地震術) spell full-screen-shake parameter table. 9 signed 32-bit
 * values laid out column-major as three parallel 3-entry sets, one entry per
 * slow-shake frame (3 frames):
 *   X-offset[0..2] -> entries [0],[1],[2]  = { 128,   0, -128 }
 *   Y-offset[0..2] -> entries [3],[4],[5]  = { 128,   0,  128 }
 *   scale  [0..2]  -> entries [6],[7],[8]  = { 131, 128,  125 }
 *
 * Sole reader fd2_cast_earthquake_spell_with_screen_shake (@ 0x21548) copies
 * the three sets onto the stack as three separate 3-dword arrays (each copy
 * reloads ESI with the address of its own set), then consumes them per
 * slow-shake frame i (0..2):
 *   0002155d  MOV ESI,0x52096 ; MOVSD x3   ; entries [0..2] -> X-offset slots
 *   00021569  MOV ESI,0x520a2 ; MOVSD x3   ; entries [3..5] -> Y-offset slots
 *   00021575  MOV ESI,0x520ae ; MOVSD x3   ; entries [6..8] -> scale slots
 *   ...
 *   0002167e  PUSH dword ptr [ESP+ESI*4+0x14]   ; scale[i]   -> blit arg3
 *   000216a4  ADD EAX,dword ptr [ESP+ESI*4+0x30] ; +Y-offset[i] -> blit arg2
 *   000216cb  ADD EAX,dword ptr [ESP+ESI*4+0x28] ; +X-offset[i] -> blit arg1
 * Every access is a 4-byte (dword) load/move; the values are passed as the
 * x/y screen-shake displacements and the magnification arg of
 * fd2_blit_scaled_tile_map_view. The presence of -128 (entry[2]) proves the
 * element type is SIGNED 32-bit int. The next labeled symbol begins at
 * 0x520ba, confirming the 36-byte (9 x 4) extent.
 *
 * (Layer-2 consumer src/spell/spellcin.c indexes the global directly as
 * shake_params[i] / [i+3] / [i+6] rather than copying to stack -- equivalent.)
 *
 * Read-only (single READ xref + the base-address DATA xref, no writers);
 * compiler rodata table.
 */
const int32 data_fd2_animation_earthquake_screen_shake_params_table[9] = {
    128,   0, -128,   /* X-offset per slow-shake frame */
    128,   0,  128,   /* Y-offset per slow-shake frame */
    131, 128,  125    /* scale    per slow-shake frame */
};

/* ----------------------------------------------------------------
 * data_fd2_animation_summon_variant_c_radial_5slot_offsets @ 0x524F8
 *   (20 bytes, int32[5])
 *
 * Summon-spell variant-C 5-slot radial animation x-offset table, indexed by the sprite index 0..4 of the frame being drawn.
 * Sole reader fd2_tick_summon_anim_variant_c_5slot_radial (@ 0x26E39) copies
 * the whole table into a local stack buffer at 0x26E5D-0x26E62:
 *   MOV ECX,0x5 ; MOV ESI,0x524F8 ; REP MOVSD  -> 5 dwords (20 bytes)
 * The REP MOVSD with ECX=5 proves element type int32 and count 5 (4-byte
 * stride). The values are signed offsets: for the enemy team (bTeam==0) the
 * first three are negated in place
 *   (0x26EA1 MOV EDX,[ESP+EBX*4] ; 0x26EA4 NEG EDX ; 0x26EA6 store back),
 * then later consumed as a signed x-coordinate addend in the blit call
 * (0x27187 ADD EDX,[ESP+ESI*4+8]). The NEG and signed use confirm int32.
 * Indexed by a per-slot frame value (scratch sprite-id) in state 4/5.
 *
 * Bytes 0A 00 00 00 08 00 00 00 03 00 00 00 00 00 00 00 00 00 00 00 (LE)
 *   = {10, 8, 3, 0, 0}. The sibling byte-width copy of the same values lives
 * at 0x5250C (data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets,
 * uint8[5]) and is the start of the next labeled symbol, so this table is
 * exactly 20 bytes.
 * Read-only (single READ xref + the base-address DATA xref, no writers);
 * compiler rodata table.
 */
const int32 data_fd2_animation_summon_variant_c_radial_5slot_offsets[5] = {
    10, 8, 3, 0, 0
};

/* ----------------------------------------------------------------
 * data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets @ 0x5250C
 *   (5 bytes, uint8[5])
 *
 * Summon-spell variant-C 5-slot radial animation row-offset table (rows, multiplied by the pitch), indexed by the same sprite index;
 * the byte-width companion to the int32 x-offset table at 0x524F8 above.
 * Sole reader fd2_tick_summon_anim_variant_c_5slot_radial (@ 0x26E39) copies
 * all 5 bytes into a local stack buffer at 0x26E68-0x26E6E:
 *   MOV ESI,0x5250C ; MOVSD ; MOVSB  -> 4+1 = 5 bytes
 * The trailing MOVSB (not a second MOVSD) proves the table is exactly 5 bytes
 * and byte-granular. Each element is later read unsigned, 1-byte stride, at
 * 0x2716D in the state-4/5 blit path:
 *   MOVZX ESI,byte ptr [0x54095]            ; acc = angle_accumulator (index)
 *   MOVZX EDX,byte ptr [ESP + ESI*1 + 0x2c] ; byte_offs[acc], *1 stride, zero-ext
 * and added as a y-offset into the blit coordinate. MOVZX + *1 stride proves
 * element type uint8. (For the enemy team the first three entries are zeroed in
 * place at 0x26EA9 MOV byte ptr [ESP+EBX*1+0x24],0x0.)
 *
 * Bytes 0A 08 03 00 00 = {10, 8, 3, 0, 0} (same logical values as the int32
 * sibling, stored byte-wide here).
 * Read-only (single READ xref + the base-address DATA xref, both the MOVSD/MOVSB
 * copy source; no writers); compiler rodata table.
 */
const uint8 data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets[5] = {
    10, 8, 3, 0, 0
};

/* ----------------------------------------------------------------
 * data_fd2_animation_summon_variant_d_x_offsets @ 0x52511
 *   (40 bytes, int32[10])
 *
 * Horizontal pixel offset of a sprite of fd2_tick_summon_anim_variant_d_3slot
 * (@ 0x272B8), indexed by the slot's x-offset index (0x540A7: the slot number
 * at first, then a counter that rotates mod 10 each time the slot restarts,
 * 0x273F8-0x27415). The function copies the table to the stack
 * (0x272CB-0x272D7), adds 0x82 to every entry for the enemy team (0x272FA)
 * and draws at dst + x_offset[idx] (0x2744C-0x2745A),
 * where dst is its 3rd argument; the value is added to the address without
 * scaling. Signed (entry 1 is -10). No writers.
 * Values = {30, -10, 70, 20, 100, 130, 40, 80, 110, 60}.
 */
const int32 data_fd2_animation_summon_variant_d_x_offsets[SUMMON_VARIANT_D_X_OFFSET_COUNT] = {
    30, -10, 70, 20, 100, 130, 40, 80, 110, 60
};

/* ----------------------------------------------------------------
 * data_fd2_animation_summon_variant_e_16slot_sprite_base_table @ 0x52539
 *   (16 bytes, uint8[16])
 *
 * Summon-spell variant-E 16-slot animation per-slot sprite-id base table.
 * Sole reader fd2_tick_summon_anim_variant_e_16slot (@ 0x274B0, dispatch
 * entry #8 of the 10-entry summon-tick table) copies all 16 bytes into a
 * local stack buffer at the function prologue (0x274D1):
 *   MOV ECX,0x4 ; MOV ESI,0x52539 ; MOVSD.REP  -> 4 * 4 = 16 bytes
 * REP-MOVSD with ECX=4 proves the table is exactly 16 bytes. Each entry is
 * read back from the local copy with a 1-byte, zero-extended stride:
 *   MOVZX EDX,byte ptr [ESP + EBX*0x1 + 0xc]   ; base = table[slot]
 * and added to the slot's frame counter to form a sprite id:
 *   sprite_id = frame_counter[slot] + table[slot]
 * passed to fd2_blit_indexed_sprite. The MOVZX byte load with EBX*1 stride
 * confirms element type uint8 (unsigned, 1-byte). The table itself is never
 * written (single READ xref at 0x274D1 plus its base-address DATA xref at
 * 0x274CC; no writers); compiler rodata table.
 *
 * Bytes (LE): 00 08 18 10 08 00 18 10 00 08 18 10 08 00 18 10
 *   = {0, 8, 24, 16, 8, 0, 24, 16, 0, 8, 24, 16, 8, 0, 24, 16}.
 */
const uint8 data_fd2_animation_summon_variant_e_16slot_sprite_base_table[SUMMON_VARIANT_E_SLOT_COUNT] = {
    0x00, 0x08, 0x18, 0x10, 0x08, 0x00, 0x18, 0x10,
    0x00, 0x08, 0x18, 0x10, 0x08, 0x00, 0x18, 0x10
};

/* ----------------------------------------------------------------
 * data_fd2_animation_ani_decoder_frame_dispatch_table @ 0x5276A
 *   (40 bytes, 10 x 4-byte function pointers)
 *
 * ANI.DAT frame-byte-stream opcode dispatch table. The decoder loop
 * fd2_ani_decoder_decode_frame_bytes (@ 0x36C9E) reads one opcode byte per
 * iteration and calls the handler at table[opcode]:
 *   00036cb2  LODSB ESI                       ; AL = opcode byte
 *   00036cb3  SUB AH,AH
 *   00036cb5  SHL AX,0x2                       ; *4  (4-byte pointer stride)
 *   00036cb9  MOVZX EBX,AX
 *   00036cbc  CALL dword ptr [EBX + 0x5276a]   ; dispatch -> handler
 * The "index * 4 then CALL [base+index*4]" addressing proves a flat array of
 * 4-byte function pointers, indexed by the opcode byte. Every handler is a
 * zero-argument void routine that operates on shared globals (the ANI cursor
 * and the target-size/dst/palette triple set by fd2_ani_decoder_set_target_buffer
 * @ 0x36C7D); none takes a parameter, so the element type is void (*)(void).
 * The Layer-2 consumer src/anim/anidec.c indexes this table by the chunk-type
 * byte and casts each slot to (void (*)(void)) -- equivalent.
 *
 * Extent: Ghidra types the symbol pointer[10] (len 40). The 10th pointer ends
 * at 0x52792, immediately followed by 4 zero bytes and the "Stack Overflow!"
 * literal -- not an 11th entry -- so the table is exactly 10 entries. (The
 * caller-function plate's "256-entry" wording refers to the conceptual
 * opcode-byte index space, not the allocated symbol size.)
 *
 * Entries, in address order (resolved from the 4-byte LE pointers):
 *   [0] 0x36AE7 fd2_ani_decoder_chunk_palette_fill_byte
 *   [1] 0x36B01 fd2_ani_decoder_chunk_palette_load_literal
 *   [2] 0x36B0F fd2_ani_decoder_chunk_palette_load_rle
 *   [3] 0x36B51 fd2_ani_decoder_chunk_palette_load_run_pairs
 *   [4] 0x36B8A fd2_ani_decoder_chunk_row_fill_byte
 *   [5] 0x36BB2 fd2_ani_decoder_chunk_row_copy_literal
 *   [6] 0x36BCE fd2_ani_decoder_chunk_row_decode_rle
 *   [7] 0x36C13 fd2_ani_decoder_chunk_sparse_set_byte
 *   [8] 0x36C2C fd2_ani_decoder_chunk_sparse_set_run_byte
 *   [9] 0x36C56 fd2_ani_decoder_chunk_sparse_copy_literal
 *
 * Read-only (single base-address DATA xref from the decoder loop; no writers);
 * compiler rodata function-pointer table.
 */
FD2_EXTERN_C_BEGIN
void (*const data_fd2_animation_ani_decoder_frame_dispatch_table[10])(void) = {
    fd2_ani_decoder_chunk_palette_fill_byte,
    fd2_ani_decoder_chunk_palette_load_literal,
    fd2_ani_decoder_chunk_palette_load_rle,
    fd2_ani_decoder_chunk_palette_load_run_pairs,
    fd2_ani_decoder_chunk_row_fill_byte,
    fd2_ani_decoder_chunk_row_copy_literal,
    fd2_ani_decoder_chunk_row_decode_rle,
    fd2_ani_decoder_chunk_sparse_set_byte,
    fd2_ani_decoder_chunk_sparse_set_run_byte,
    fd2_ani_decoder_chunk_sparse_copy_literal
};
FD2_EXTERN_C_END

/* ----------------------------------------------------------------
 * data_fd2_animation_palette_cycle_rgb_table @ 0x60003  (.object3, 93 bytes)
 *
 * VGA palette-cycle RGB animation source for environment effects (water/lava/
 * fire). Read-only. Sole accessor fd2_update_palette_cycle_anim (@ 0x4DFCC):
 *   0004e001: LEA ESI,[0x60003]          ; base = this table
 *   0004dffd/dfff: MOV AH,3 / MUL AH      ; frame_idx (0..15) * 3
 *   0004e007: ADD ESI,EAX                 ; ESI = base + frame_idx*3
 *   0004e009: MOV ECX,0x10                ; 16 colors
 *   0004e019..e01e: LODSB / OUT 0x3C9     ; emit 3 consecutive bytes R,G,B per color
 * So the table is a flat uint8 stream consumed by LODSB (8-bit, unsigned VGA
 * 6-bit components). It is a sliding 48-byte window: frame f reads bytes
 * [f*3 .. f*3+47]. Max start offset 15*3=45, +48-1 => last byte 92 => exactly
 * 93 bytes (matches the symbol extent; the prior "768 bytes" plate note was a
 * mis-derivation of a non-overlapping 16x16x3 layout and is wrong).
 * Laid out below as the 31 RGB triples (byte-exact to memory @ 0x60003).
 */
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

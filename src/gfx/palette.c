/*
 * palette.c — VGA DAC palette manipulation primitives
 */

#include "fd2.h"
#include <conio.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * Palette-cycle "last update" BIOS tick @ 0x60000.
 * Throttle timestamp for fd2_update_palette_cycle_anim: stores the
 * BIOS midnight tick at which the 16-frame water/lava palette cycle
 * was last advanced. The animator only steps a frame when
 * (current_tick - last_tick) >= 2 ticks (about 110ms).
 *
 * uint16 (not uint8/uint32): the sole accessor reads it as
 * SUB AX,word ptr [0x60000] and writes it as MOV [0x60000],AX --
 * both 16-bit, matching the ushort return of
 * fd2_read_bios_midnight_tick. Zero-initialized: it lives in the
 * uninitialized .object3 region and is first touched at runtime
 * (the first frame's tick delta vs. 0 trips the threshold, then the
 * real tick is stored). No static non-zero seed.
 * ---------------------------------------------------------------- */
uint16 data_fd2_animation_palette_cycle_last_tick;

/* ----------------------------------------------------------------
 * Palette-cycle frame counter @ 0x60002.
 * Current frame index (0..15) of the 16-frame water/lava palette
 * cycle driven by fd2_update_palette_cycle_anim. Each advance does
 * frame_idx++ then wraps to 0 at 16; the value scales by 3 to pick
 * the RGB window into data_fd2_animation_palette_cycle_rgb_table.
 *
 * uint8 (not uint16/uint32): every access in the sole accessor is
 * 8-bit -- INC byte ptr [0x60002], CMP byte ptr [0x60002],0x10,
 * MOV byte ptr [0x60002],0x0, MOV AL,[0x60002]. Zero-initialized:
 * it lives in the uninitialized .object3 region and is first
 * touched at runtime by the increment (the first step relies on it
 * starting at 0). No static non-zero seed.
 * ---------------------------------------------------------------- */
uint8 data_fd2_animation_palette_cycle_frame_idx;

/* ----------------------------------------------------------------
 * Chapter walk-anim alternate palette index @ 0x53C07.
 * Fast palette-animation phase (0..3) advanced once per call of
 * fd2_tick_chapter_palette_animation. Selects which alternate
 * palette/tile-frame the walk-cycle compositor paints; read by the
 * char/tile painters (fd2_paint_char_sprite_at_world_pos and
 * _with_mode) as the animated-tile frame selector.
 *
 * uint32: every accessor reads it with a plain 32-bit MOV (no sign
 * idiom); the writer does INC / CMP ==4 / reset-to-0, so the value
 * never leaves 0..3. Zero-initialized .object2 scalar -- first
 * advance relies on it starting at 0; no static non-zero seed.
 * ---------------------------------------------------------------- */
uint32 data_fd2_graphics_chapter_walk_anim_alt_palette_idx;

/* ----------------------------------------------------------------
 * Chapter ambient palette-animation index @ 0x53C0B.
 * Slow palette-animation phase (0..3) advanced by
 * fd2_tick_chapter_palette_animation when more than 4 BIOS ticks have
 * passed since the last step (at most once every 5 ticks), or when the
 * tick difference is negative. Drives the
 * ambient (idle) palette/tile-frame for chapter visuals; read by the
 * scene compositors as the animated-tile frame selector.
 *
 * int32 (signed): the compositor reader @ 0x121CF loads it and applies
 * the signed divide-by-two idiom (MOV EDX,EAX; SAR EDX,0x1f; SUB EAX,
 * EDX; SAR EAX,1) -- a uint32 would use SHR -- so the canonical type
 * is signed. The writer only does INC / CMP ==4 / reset-to-0, so the
 * live value stays 0..3 and the sign is benign. Zero-initialized
 * .object2 scalar; no static non-zero seed.
 * ---------------------------------------------------------------- */
int32 data_fd2_graphics_chapter_ambient_palette_anim_idx;

/* ----------------------------------------------------------------
 * fd2_set_vga_palette_range @ 0x11D40
 *
 * Writes a darkened copy of palette entries start_idx..end_idx
 * (inclusive) of the base palette data_fd2_vga_palette_data_ptr to the
 * VGA DAC. brightness_subtract is taken from the R, G and B component
 * of every entry, and a result below 0 is written as 0. The base
 * palette itself is not modified.
 *
 * brightness_subtract = 0 writes the base palette unchanged;
 * VGA_DAC_LEVEL_COUNT or more writes black. Callers that step the
 * amount up from 0 darken the screen (fd2_play_palette_fade_to_black),
 * callers that step it down to 0 bring the screen back to the base
 * palette (fd2_play_palette_fade_in). The brightening counterpart is
 * fd2_set_vga_palette_range_with_add.
 *
 * Args (cdecl, all on the stack):
 *   start_idx           - first palette index written
 *   end_idx             - last palette index written; compared signed
 *                         against the running index, so nothing is
 *                         written when it is below start_idx
 *   brightness_subtract - amount subtracted from each component
 * ---------------------------------------------------------------- */
void fd2_set_vga_palette_range(uint32 start_idx, uint32 end_idx,
                                uint32 brightness_subtract)
{
    int32 idx;
    int32 level;

    for (idx = (int32)start_idx; idx <= (int32)end_idx; idx++) {
        outp(VGA_DAC_WRITE_INDEX_PORT, idx);

        level = data_fd2_vga_palette_data_ptr[idx].r - (int32)brightness_subtract;
        if (level < 0) level = 0;
        outp(VGA_DAC_DATA_PORT, level);

        level = data_fd2_vga_palette_data_ptr[idx].g - (int32)brightness_subtract;
        if (level < 0) level = 0;
        outp(VGA_DAC_DATA_PORT, level);

        level = data_fd2_vga_palette_data_ptr[idx].b - (int32)brightness_subtract;
        if (level < 0) level = 0;
        outp(VGA_DAC_DATA_PORT, level);
    }
}

/* ----------------------------------------------------------------
 * fd2_set_full_vga_palette_to_color @ 0x203BD
 *
 * Writes the same (r, g, b) color to every VGA DAC palette entry,
 * indices 0 through VGA_DAC_ENTRY_COUNT - 1, so the whole screen
 * shows that one color. The base palette data_fd2_vga_palette_data_ptr
 * is not touched, so a later palette write restores the picture.
 *
 * Used for the poison-weapon flash: when a poison weapon poisons the
 * defender, the sole caller, fd2_execute_attack_damage_calculation,
 * sets the screen to dark green (1, 0x20, 0) twice; each time it
 * waits and then restores the base palette with
 * fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, 0).
 *
 * Args (cdecl, all on the stack):
 *   r - red component, written to the DAC data port as is
 *   g - green component, written as is
 *   b - blue component, written as is
 * ---------------------------------------------------------------- */
void fd2_set_full_vga_palette_to_color(uint32 r, uint32 g, uint32 b)
{
    int32 idx;

    for (idx = 0; idx < VGA_DAC_ENTRY_COUNT; idx++) {
        outp(VGA_DAC_WRITE_INDEX_PORT, idx);
        outp(VGA_DAC_DATA_PORT, r);
        outp(VGA_DAC_DATA_PORT, g);
        outp(VGA_DAC_DATA_PORT, b);
    }
}

/* ----------------------------------------------------------------
 * fd2_set_vga_palette_range_with_add @ 0x11DF2
 *
 * Writes palette entries start_idx..end_idx (inclusive) to the VGA
 * DAC, brightened: each R, G and B component is the base palette's
 * (data_fd2_vga_palette_data_ptr) plus brightness_add, clamped to
 * VGA_DAC_COMPONENT_MAX. There is no lower clamp. The indices are
 * compared as signed values; nothing is written when start_idx is
 * greater than end_idx.
 *
 * brightness_add 0 writes the base palette unchanged, and
 * VGA_DAC_COMPONENT_MAX or more turns every entry white. Callers
 * step brightness_add up for a flash to white and down to settle
 * back to the base palette. fd2_set_vga_palette_range is the
 * darkening counterpart.
 * ---------------------------------------------------------------- */
void fd2_set_vga_palette_range_with_add(uint32 start_idx, uint32 end_idx,
                                         uint32 brightness_add)
{
    uint32 idx;
    int component;

    for (idx = start_idx; (int)idx <= (int)end_idx; idx++) {
        outp(VGA_DAC_WRITE_INDEX_PORT, idx);

        component = data_fd2_vga_palette_data_ptr[idx].r + brightness_add;
        if (component > VGA_DAC_COMPONENT_MAX) {
            component = VGA_DAC_COMPONENT_MAX;
        }
        outp(VGA_DAC_DATA_PORT, component);

        component = data_fd2_vga_palette_data_ptr[idx].g + brightness_add;
        if (component > VGA_DAC_COMPONENT_MAX) {
            component = VGA_DAC_COMPONENT_MAX;
        }
        outp(VGA_DAC_DATA_PORT, component);

        component = data_fd2_vga_palette_data_ptr[idx].b + brightness_add;
        if (component > VGA_DAC_COMPONENT_MAX) {
            component = VGA_DAC_COMPONENT_MAX;
        }
        outp(VGA_DAC_DATA_PORT, component);
    }
}

/* ----------------------------------------------------------------
 * fd2_update_palette_cycle_anim @ 0x4DFCC
 *
 * Advances the palette-cycle animation (the shimmering colours of water,
 * lava and fire) by one frame when at least 2 BIOS ticks (about 110 ms)
 * have passed since the last advance; the game's wait, input and
 * animation loops call it on every pass. The tick difference is the
 * 16-bit unsigned difference between the current tick and
 * data_fd2_animation_palette_cycle_last_tick (0x4DFD3-0x4DFDE), so it
 * stays correct when the tick word wraps. An
 * advance steps data_fd2_animation_palette_cycle_frame_idx, wrapping it
 * to 0 at PALETTE_CYCLE_FRAME_COUNT, and rewrites the
 * PALETTE_CYCLE_ENTRY_COUNT VGA DAC entries from PALETTE_CYCLE_FIRST_INDEX
 * (0xE0..0xEF) with the R, G, B triples that start at byte frame * 3 of
 * data_fd2_animation_palette_cycle_rgb_table: each frame reads 48
 * consecutive bytes, one triple further than the frame before, so the
 * colours slide by one entry per frame. It then stores a fresh tick read
 * (0x4E023-0x4E028), not the one it compared.
 *
 * The frame index is a byte that is only compared for equality with 16
 * (0x4DFE6): a value of 16 or more left in it would count up to 255 and
 * wrap through 0 before reaching 16, reading past the 93-byte table on
 * the way; only this function writes it, so it stays in 0..15. The loop
 * runs exactly 16 times (ECX = 16, LOOP at 0x4E021).
 *
 * Hand-written assembly in the original (no __CHK stack probe): PUSH EBP
 * and PUSHAD save every register and POPAD / POP EBP restore them, the
 * frame offset is the 8-bit MUL AH (0x4DFFF), the table is read with
 * LODSB and the loop is a LOOP that keeps the palette index in AH and
 * writes the ports with OUT DX,AL. The default build keeps the whole body
 * as #pragma aux inline assembly that executes the original's
 * instructions one for one, with no stack probe, split into two sections
 * at 0x4E009 to stay within the inline assembler's section size; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the readable
 * form of the same body. No register is changed; the declaration in gfx.h
 * is the #pragma aux ... modify [eax ebx ecx edx] line every C-called
 * hand-written function carries. No value is returned.
 *
 * LODSB steps ESI by the direction flag, which the original never sets;
 * both versions read the table upward when the flag is clear, as it is
 * in every caller.
 *
 * Args:    none
 * Returns: nothing
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_update_palette_cycle_anim(void)
{
    const uint8 *rgb;
    uint32 entries_left;
    uint8 palette_idx;

    if ((uint16)(fd2_read_bios_midnight_tick() - data_fd2_animation_palette_cycle_last_tick) < 2) {
        return;
    }

    data_fd2_animation_palette_cycle_frame_idx++;
    if (data_fd2_animation_palette_cycle_frame_idx == PALETTE_CYCLE_FRAME_COUNT) {
        data_fd2_animation_palette_cycle_frame_idx = 0;
    }

    rgb = data_fd2_animation_palette_cycle_rgb_table + data_fd2_animation_palette_cycle_frame_idx * 3;
    palette_idx = PALETTE_CYCLE_FIRST_INDEX;
    entries_left = PALETTE_CYCLE_ENTRY_COUNT;
    do {
        outp(VGA_DAC_WRITE_INDEX_PORT, palette_idx);
        outp(VGA_DAC_DATA_PORT, rgb[0]);
        outp(VGA_DAC_DATA_PORT, rgb[1]);
        outp(VGA_DAC_DATA_PORT, rgb[2]);
        rgb = rgb + 3;
        palette_idx++;
        entries_left = entries_left - 1;
    } while (entries_left != 0);

    data_fd2_animation_palette_cycle_last_tick = fd2_read_bios_midnight_tick();
}
#else
extern void fd2_update_palette_cycle_anim_advance_frame(void);
extern void fd2_update_palette_cycle_anim_write_dac(void);
#pragma aux fd2_update_palette_cycle_anim_advance_frame = \
    "push ebp" \
    "pushad" \
    "call fd2_read_bios_midnight_tick" \
    "sub ax,data_fd2_animation_palette_cycle_last_tick" \
    "cmp ax,2" \
    "db 72h,4eh" /* JC W2 */ \
    "inc byte ptr data_fd2_animation_palette_cycle_frame_idx" \
    "cmp byte ptr data_fd2_animation_palette_cycle_frame_idx,10h" \
    "jne A1" \
    "mov byte ptr data_fd2_animation_palette_cycle_frame_idx,0" \
    "A1: xor eax,eax" \
    "mov al,data_fd2_animation_palette_cycle_frame_idx" \
    "mov ah,3" \
    "mul ah" \
    "lea esi,dword ptr data_fd2_animation_palette_cycle_rgb_table" \
    "add esi,eax" \
    modify [];

#pragma aux fd2_update_palette_cycle_anim_write_dac = \
    "mov ecx,10h" \
    "mov ah,0e0h" \
    "W1: mov dx,3c8h" \
    "mov al,ah" \
    "out dx,al" \
    "inc dx" \
    "lodsb" \
    "out dx,al" \
    "lodsb" \
    "out dx,al" \
    "lodsb" \
    "out dx,al" \
    "inc ah" \
    "loop W1" \
    "call fd2_read_bios_midnight_tick" \
    "mov data_fd2_animation_palette_cycle_last_tick,ax" \
    "W2: popad" \
    "pop ebp" \
    modify [];

#pragma off (check_stack)
void fd2_update_palette_cycle_anim(void)
{
    fd2_update_palette_cycle_anim_advance_frame();
    fd2_update_palette_cycle_anim_write_dac();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_tick_chapter_palette_animation @ 0x1297D
 *
 * Steps the two chapter animation phases.
 *
 * Slow phase (data_fd2_graphics_chapter_ambient_palette_anim_idx): steps
 * when the signed BIOS tick word is more than 4 ticks past
 * data_fd2_graphics_chapter_ambient_palette_anim_tick_latch, i.e. at most
 * once every 5 ticks, or when the difference is negative (the tick word
 * wrapped or was reset at midnight). A step latches the current tick.
 * Fast phase (data_fd2_graphics_chapter_walk_anim_alt_palette_idx): steps
 * on every call.
 * Both phases count 0..CHAPTER_PALETTE_ANIM_PHASE_COUNT-1 and wrap.
 * ---------------------------------------------------------------- */
void fd2_tick_chapter_palette_animation(void)
{
    /* Each BIOS_TICK_WORD is a separate read of the tick: the negative
     * test reads it again (0x1299A-0x1299F) and so does the latch
     * (0x129C5-0x129CA). */
    if ((int)(int16)BIOS_TICK_WORD -
            (int)data_fd2_graphics_chapter_ambient_palette_anim_tick_latch > 4 ||
        (int)(int16)BIOS_TICK_WORD -
            (int)data_fd2_graphics_chapter_ambient_palette_anim_tick_latch < 0) {
        data_fd2_graphics_chapter_ambient_palette_anim_idx++;
        if (data_fd2_graphics_chapter_ambient_palette_anim_idx == CHAPTER_PALETTE_ANIM_PHASE_COUNT) {
            data_fd2_graphics_chapter_ambient_palette_anim_idx = 0;
        }
        data_fd2_graphics_chapter_ambient_palette_anim_tick_latch =
            (uint32)(int)(int16)BIOS_TICK_WORD;
    }
    data_fd2_graphics_chapter_walk_anim_alt_palette_idx++;
    if (data_fd2_graphics_chapter_walk_anim_alt_palette_idx == CHAPTER_PALETTE_ANIM_PHASE_COUNT) {
        data_fd2_graphics_chapter_walk_anim_alt_palette_idx = 0;
    }
}

/* ----------------------------------------------------------------
 * fd2_apply_palette_remap_run @ 0x4DB9C
 *
 * Recolors a run of pixels in place through a palette remap table:
 * each of the byte_count bytes of buf is replaced by the byte of the
 * 256-byte table at remap_table that its old colour index selects
 * (buf[i] = table[buf[i]]). The only callers are the circle-band
 * spell animators fd2_render_circle_anim_row (0x21A10) and
 * fd2_render_filled_circle_band_anim (0x2210B): buf is one clamped
 * horizontal run of a scanline in the battle work area
 * (data_fd2_graphics_work_area_ptr + 0x8088 + row*0x1C8 + left_clip),
 * so this recolors the pixels under a circular spell effect.
 *
 * The count is the 32-bit ECX of a LOOP tested at the bottom
 * (0x4DBB3): the body runs once before the first test, so a
 * byte_count of 0 remaps 2^32 bytes. There is no check on the count
 * or the buffer. The index is always 0..0xFF: EAX is cleared once
 * (0x4DBAC) and only AL changes inside the loop (0x4DBAE, 0x4DBAF).
 * The source and destination cursors start at the same address
 * (0x4DBAA) and both advance by one, so every byte is read before it
 * is overwritten. LODSB/STOSB step forward only with the direction
 * flag clear, the state the Watcom calling convention keeps between
 * calls; the portable C version steps forward unconditionally, so the
 * two versions agree whenever DF is clear on entry.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the
 * body is a LODSB / table lookup / STOSB / LOOP string-instruction
 * loop (0x4DBAE-0x4DBB3) inside a PUSH EBP / MOV EBP,ESP frame, which
 * WPP386 9.5a does not produce from C, and the instruction count per
 * pixel is part of the spell effect's timing. The default build keeps
 * the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. ESI and EDI are saved and restored;
 * the body changes EAX, ECX and EDX, which the declaration in gfx.h
 * (#pragma aux ... modify [eax ebx ecx edx], the one every
 * hand-written function called from C carries) covers. There is no
 * return value: EAX is left holding the last new colour, which no
 * caller reads.
 *
 * Args:
 *   remap_table - address of the 256-byte palette remap table.
 *   byte_count  - number of pixels to remap; 0 means 2^32.
 *   buf         - first pixel of the run, rewritten in place.
 * Returns: nothing.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_apply_palette_remap_run(uint32 remap_table,
                                  uint32 byte_count, uint8 *buf)
{
    const uint8 *table = (const uint8 *)remap_table;

    do {
        *buf = table[*buf];
        buf++;
        byte_count--;
    } while (byte_count != 0);
}
#else
extern void fd2_apply_palette_remap_run_body(void);
#pragma aux fd2_apply_palette_remap_run_body = \
    "push ebp" \
    "mov ebp,esp" \
    "push esi" \
    "push edi" \
    "mov edx,[ebp+8]" \
    "mov ecx,[ebp+0ch]" \
    "mov esi,[ebp+10h]" \
    "mov edi,esi" \
    "xor eax,eax" \
    "K0: lodsb" \
    "mov al,[eax+edx]" \
    "stosb" \
    "loop K0" \
    "pop edi" \
    "pop esi" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_apply_palette_remap_run(uint32 remap_table,
                                  uint32 byte_count, uint8 *buf)
{
    fd2_apply_palette_remap_run_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_interpolate_palette_range_toward_color @ 0x286BD
 *
 * Writes palette entries start_idx up to, but not including, end_idx
 * of the base palette (data_fd2_vga_palette_data_ptr) to the VGA DAC,
 * each component blended toward the target colour (target_r,
 * target_g, target_b):
 *
 *   out = (base - target) * blend / PALETTE_BLEND_FULL + target
 *
 * blend = PALETTE_BLEND_FULL writes the base palette unchanged,
 * blend = 0 writes the flat target colour. Callers step blend down to
 * 0 to wash the screen into the colour (the red wash of
 * fd2_title_attract_and_main_menu, the summon strobe of the spell
 * cinematic) or up from 0 to bring the base palette back. The base
 * palette itself is not modified.
 *
 * Args (cdecl, all on the stack):
 *   start_idx - first palette index written
 *   end_idx   - end of the range, not written; compared signed
 *               against the running index, so nothing is written
 *               when it is not above start_idx. Every caller passes
 *               VGA_DAC_LAST_INDEX, so entry 0xFF is never blended.
 *   blend     - blend amount, 0 .. PALETTE_BLEND_FULL; multiplied
 *               and divided signed
 *   target_r, target_g, target_b - target colour; only the low byte
 *               of each is read
 * ---------------------------------------------------------------- */
void fd2_interpolate_palette_range_toward_color(
    uint32 start_idx, uint32 end_idx, uint32 blend,
    uint32 target_r, uint32 target_g, uint32 target_b)
{
    int32 idx;
    int32 base;
    int32 target;

    for (idx = (int32)start_idx; idx < (int32)end_idx; idx++) {
        outp(VGA_DAC_WRITE_INDEX_PORT, idx);

        base = data_fd2_vga_palette_data_ptr[idx].r;
        target = (uint8)target_r;
        outp(VGA_DAC_DATA_PORT,
             (base - target) * (int32)blend / (int32)PALETTE_BLEND_FULL + target);

        base = data_fd2_vga_palette_data_ptr[idx].g;
        target = (uint8)target_g;
        outp(VGA_DAC_DATA_PORT,
             (base - target) * (int32)blend / (int32)PALETTE_BLEND_FULL + target);

        base = data_fd2_vga_palette_data_ptr[idx].b;
        target = (uint8)target_b;
        outp(VGA_DAC_DATA_PORT,
             (base - target) * (int32)blend / (int32)PALETTE_BLEND_FULL + target);
    }
}

/* ----------------------------------------------------------------
 * fd2_palette_overbright_settle_step_loop @ 0x25052
 *   (6 call sites, all in fd2_chapter_27_end)
 *
 * White flash that settles back to the scene palette. Walks the
 * brightness amount from start_intensity down to 0 (inclusive); each
 * step writes the whole palette (0 .. VGA_DAC_LAST_INDEX) with
 * fd2_set_vga_palette_range_with_add, which adds the amount to every
 * component of the base palette and clamps the sum to
 * VGA_DAC_COMPONENT_MAX, and then waits step_delay_ms milliseconds
 * (delay).
 *
 * The amount is added, never subtracted: an amount of at least
 * VGA_DAC_COMPONENT_MAX turns the whole screen white, and the last
 * step (amount 0) writes the base palette unchanged, so the screen
 * ends on the normal scene colours, not on black.
 *
 * Args (cdecl, both on the stack):
 *   start_intensity - first brightness amount; compared signed, so a
 *                     value of 0x80000000 or more runs no step
 *   step_delay_ms   - delay after every step, including the last
 * ---------------------------------------------------------------- */
void fd2_palette_overbright_settle_step_loop(uint32 start_intensity,
                                              uint32 step_delay_ms)
{
    int intensity;

    for (intensity = (int)start_intensity; intensity >= 0;
         intensity--) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX,
                                            (uint32)intensity);
        delay(step_delay_ms);
    }
}

/* ----------------------------------------------------------------
 * fd2_play_palette_fade_in @ 0x1F525
 *
 * Fade the screen in from black: VGA_DAC_LEVEL_COUNT + 1 steps, each
 * applying the whole palette with fd2_set_vga_palette_range dimmed by
 * one level less (VGA_DAC_LEVEL_COUNT down to 0) and then waiting 2
 * milliseconds (delay). Dimmed by VGA_DAC_LEVEL_COUNT every component
 * is 0; dimmed by 0 the palette is as stored.
 * ---------------------------------------------------------------- */
void fd2_play_palette_fade_in(void)
{
    int subtract;

    for (subtract = VGA_DAC_LEVEL_COUNT; subtract >= 0; subtract--) {
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)subtract);
        delay(2);
    }
}

/* ----------------------------------------------------------------
 * fd2_play_palette_fade_to_black @ 0x1F882
 *
 * Fade the screen out to black: VGA_DAC_LEVEL_COUNT steps, each
 * applying the whole palette with fd2_set_vga_palette_range dimmed by
 * one level more (0 up to VGA_DAC_LEVEL_COUNT - 1) and then waiting 2
 * milliseconds (delay). Dimmed by VGA_DAC_LEVEL_COUNT - 1, the last
 * step, every component is 0.
 *
 * In the original the loop itself stands apart from the entry, at
 * 0x1F503-0x1F524: the entry clears the counter and jumps to its test
 * (0x1F88D, 0x1F88F -> 0x1F51E). fd2_load_and_fade_in_cinematic_image
 * runs on into the entry instead of calling it.
 * ---------------------------------------------------------------- */
void fd2_play_palette_fade_to_black(void)
{
    int subtract;

    for (subtract = 0; subtract < (int)VGA_DAC_LEVEL_COUNT; subtract++) {
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)subtract);
        delay(2);
    }
}

/* ----------------------------------------------------------------
 * fd2_fill_palette_blink_pattern_6byte @ 0x33FC1
 *
 * Write six consecutive palette indices to output_buffer_addr. The
 * sequence starts at the first index of input_index's group of 8
 * (input_index & 0xF8), moved on by 2 when input_index falls in the
 * second half of its group (input_index % 8 is 4..7):
 *   out[i] = (input_index & 0xF8) + (0 or 2) + i,  i = 0..5
 * Only the low byte of input_index enters the first index, so the
 * largest value written is 0xF8 + 2 + 5 = 0xFF.
 *
 * The remainder is a signed int % 8 (0x33FE5-0x33FEA: SAR EDX,0x1F,
 * IDIV); a negative input_index leaves a remainder of at most 0, so it
 * never takes the +2.
 *
 * The original has no caller: nothing in the program refers to the
 * entry 0x33FC1, and its address is not stored anywhere as data.
 *
 * base, bump and i are uint8 because the original keeps them in CH,
 * CL and DL (0x33FD7-0x33FDB, 0x33FF2, 0x33FF4) and adds them in DH
 * (0x33FF8-0x33FFC); i < 6 widens i once (MOVZX at 0x34003), and the
 * store reuses that register as the index (0x33FFE).
 * ---------------------------------------------------------------- */
void fd2_fill_palette_blink_pattern_6byte(int input_index,
                                          uint32 output_buffer_addr)
{
    uint8 bump;
    uint8 base;
    uint8 i;

    bump = 0;
    base = (uint8)input_index & 0xF8;
    if (input_index % 8 > 3) {
        bump = 2;
    }
    for (i = 0; i < 6; i++) {
        ((uint8 *)output_buffer_addr)[i] = (uint8)(base + bump + i);
    }
}

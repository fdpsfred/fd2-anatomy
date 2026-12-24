/*
 * anisummn.c — summon-spell animation tick state machines
 */

#include "fd2.h"
#include <string.h>
/* __NO_MATH_OPS: force sin/cos to compile as real CRT calls, matching the
   original codegen; the IF@D* intrinsic helpers are never executed by the
   original binary (see rndscene.c for the full rationale). */
#define __NO_MATH_OPS
#include <math.h>

/* ----------------------------------------------------------------
 * fd2_tick_sprite_animation_step @ 0x2673F
 *
 * One tick of a frame-paced sprite animation: draws the current frame
 * of the sheet, counts the call, and once the frame has been shown for
 * its anim_frame.hold_count calls clears the count and moves on to the
 * next frame. The frame index is not range-checked; ending or looping
 * the animation is up to the caller.
 *
 * p_frame_idx  : current frame index (a byte), drawn and advanced here.
 * p_hold_ticks : number of calls the current frame has been shown so
 *                far (a byte, wraps at 8 bits).
 * dst_buf, dst_stride : destination buffer base address and its row
 *                pitch in bytes, passed straight to
 *                fd2_blit_indexed_sprite.
 * sheet        : the anim_sheet to draw from (an FDOTHER.DAT spell
 *                effect sheet); also the source of the frame's
 *                hold_count.
 *
 * Only caller: fd2_tick_summon_spell_animation_state (@ 0x26528),
 * which passes data_fd2_battle_summon_spell_anim_frame_idx and
 * data_fd2_battle_summon_spell_sprite_anim_tick_counter.
 * ---------------------------------------------------------------- */
void fd2_tick_sprite_animation_step(uint8 *p_frame_idx, uint8 *p_hold_ticks,
                                    uint32 dst_buf, int32 dst_stride, const anim_sheet *sheet)
{
    const anim_frame *frame;

    fd2_blit_indexed_sprite((uint32)sheet, *p_frame_idx, dst_buf, dst_stride,
                            RLE_PALETTE_OP_PASSTHROUGH);
    /* frame = sheet + sheet->frame_offsets[*p_frame_idx]. Written as byte
       arithmetic: indexing frame_offsets gives the same instructions with
       the two pointer parameters in swapped registers, while the original
       keeps p_frame_idx in ESI and p_hold_ticks in EBX (0x2674B, 0x2674F). */
    frame = (const anim_frame *)((const uint8 *)sheet
          + *(const int32 *)((const uint8 *)sheet + *p_frame_idx * (int)sizeof(int32)
                             + offsetof(anim_sheet, frame_offsets)));
    /* Increment inside the test, as the original orders it: frame moved to
       EAX, then the count incremented and reread before hold_count
       (0x2677E-0x26785). A separate (*p_hold_ticks)++ statement reads
       hold_count first and keeps frame in EDX. */
    if (++*p_hold_ticks == frame->hold_count) {
        *p_hold_ticks = 0;
        (*p_frame_idx)++;
    }
}

/* ----------------------------------------------------------------
 * fd2_tick_summon_spell_minor_animation_state @ 0x275D6
 *
 * Handler 9 (SPELL_DEATH_CURSE) of
 * data_fd2_battle_spell_cast_cinematic_phase_handler_table, called by
 * fd2_play_spell_cast_sequence once per phase call. It draws at most one
 * sprite per call, always relative to dst_origin, a linear address in a
 * buffer of dst_stride bytes per row. Sprite 0 of sprite_sheet is the
 * image behind the target (for this spell the caller does not draw its
 * own caster sprite); the sprites selected by the frame counter are the
 * effect in front. caster_unit_id is not read.
 *
 *   CAST_PHASE_OPEN_BEGIN : clear the blink toggle, set the frame counter
 *     to 1; returns 0x14 (frames of the opening segment).
 *   CAST_PHASE_HIT_BEGIN  : returns 0x3C (frames of the hit segment).
 *   CAST_PHASE_CLOSE_BEGIN: returns 0x14 (frames of the closing segment).
 *   CAST_PHASE_OPEN_BACK, CAST_PHASE_CLOSE_BACK: draw sprite 0 on every
 *     other call, so the image blinks; returns 0.
 *   CAST_PHASE_HIT_BACK   : draw sprite 0; returns 0.
 *   CAST_PHASE_HIT_FRONT  : draw sprite frame counter / 2, play sound 1
 *     when the counter is 6 and sound 2 when it is 0x24, then advance the
 *     counter. Returns 1 (the caller lands the damage) while the advanced
 *     counter is 0x11..0x2B, otherwise 0.
 *   any other phase       : returns 0.
 *
 * The frame counter has no upper limit and CAST_PHASE_HIT_BEGIN does not
 * reset it, so it keeps counting over the hit segments of all targets.
 * One segment of 0x3C frames uses the counts 1..0x3C, sprites 0..30, which
 * is every sprite of FDOTHER_SPELL_DEATH_CURSE_ENEMY_SPRITES.
 *
 * phase takes enum spell_cast_phase values (callers pass 0..8 as a dword);
 * it is declared uint8 because the original reads only its low byte
 * (0x275E0 MOVZX byte).
 * ---------------------------------------------------------------- */
int fd2_tick_summon_spell_minor_animation_state(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_stride, uint8 phase)
{
    (void)caster_unit_id;

    if (phase == CAST_PHASE_OPEN_BEGIN) {
        data_fd2_battle_summon_minor_anim_alternating_blit_toggle = 0;
        data_fd2_battle_summon_minor_anim_state5_frame_counter = 1;
        return 0x14;
    }
    if (phase == CAST_PHASE_HIT_BEGIN) return 0x3C;
    if (phase == CAST_PHASE_CLOSE_BEGIN) return 0x14;

    if (phase == CAST_PHASE_OPEN_BACK || phase == CAST_PHASE_CLOSE_BACK) {
        /* The original tests the toggle in memory and then reads it again as
           the frame index (0x27617, 0x2762A); it is 0 here, so this is
           sprite 0. */
        if (!data_fd2_battle_summon_minor_anim_alternating_blit_toggle) {
            fd2_blit_indexed_sprite(
                sprite_sheet, data_fd2_battle_summon_minor_anim_alternating_blit_toggle,
                dst_origin, dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
        }
        data_fd2_battle_summon_minor_anim_alternating_blit_toggle ^= 1;
        return 0;
    }

    if (phase == CAST_PHASE_HIT_BACK) {
        fd2_blit_indexed_sprite(
            sprite_sheet, 0, dst_origin, dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
        return 0;
    }

    if (phase == CAST_PHASE_HIT_FRONT) {
        fd2_blit_indexed_sprite(
            sprite_sheet, data_fd2_battle_summon_minor_anim_state5_frame_counter / 2,
            dst_origin, dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
        if (data_fd2_battle_summon_minor_anim_state5_frame_counter == 6) {
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
        } else if (data_fd2_battle_summon_minor_anim_state5_frame_counter == 0x24) {
            fd2_play_sfx_sample_from_bank(
                (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 2, 1);
        }
        data_fd2_battle_summon_minor_anim_state5_frame_counter++;
        if (data_fd2_battle_summon_minor_anim_state5_frame_counter < 0x2C
            && data_fd2_battle_summon_minor_anim_state5_frame_counter > 0x10) {
            return 1;
        }
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array @ 0x54097
 *
 * Frame counter of each sprite slot of fd2_tick_summon_anim_variant_d_3slot; also the
 * sprite index. Negative = the slot has not started yet, which is why the elements are
 * signed. CAST_PHASE_OPEN_BEGIN seeds slot i with -3 * i. The slot draws while the
 * counter is 0..SUMMON_VARIANT_D_FRAME_COUNT - 1; at 7 it restarts at 0 unless
 * data_fd2_battle_summon_anim_variant_d_terminate_flag is set. Slot 3 is seeded
 * (0x2732E) but never read: the FRONT phases walk slots 0..2 (0x27426). */
int32 data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[SUMMON_VARIANT_D_SLOT_COUNT];

/* data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array @ 0x540A7
 *
 * Which of the ten x offsets (the local array x_offsets, index 0..9) each slot of
 * fd2_tick_summon_anim_variant_d_3slot is drawn at. CAST_PHASE_OPEN_BEGIN seeds slot i
 * with i; a slot that restarts takes the next value of
 * data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter. Slot 3 is written
 * but never read. */
int32 data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array[SUMMON_VARIANT_D_SLOT_COUNT];

/* data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter @ 0x540B7
 *
 * The x offset index given out last in fd2_tick_summon_anim_variant_d_3slot.
 * CAST_PHASE_OPEN_BEGIN sets it to SUMMON_VARIANT_D_SLOT_COUNT; each slot restart adds
 * 1 modulo SUMMON_VARIANT_D_X_OFFSET_COUNT and copies the result into the slot's entry
 * of data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array (0x273F8-0x27415),
 * so the first restart takes index 5. */
uint8 data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter;

/* data_fd2_battle_summon_anim_variant_d_terminate_flag @ 0x540B8
 *
 * 1 = the slots of fd2_tick_summon_anim_variant_d_3slot no longer restart when their
 * frame counter reaches 7 (0x273ED), so each runs out. Cleared by
 * CAST_PHASE_OPEN_BEGIN, set by CAST_PHASE_CLOSE_BEGIN. */
uint8 data_fd2_battle_summon_anim_variant_d_terminate_flag;

/* data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle @ 0x540B9
 *
 * Halves the animation speed of fd2_tick_summon_anim_variant_d_3slot. Each FRONT phase
 * call changes it between 0 and 1 (0x27389-0x273A2); the slots are drawn on every
 * call, but their frame counters advance and their sounds start only when it is now 0.
 * Cleared by CAST_PHASE_OPEN_BEGIN, so the first call does not advance them. */
uint8 data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle;

/* ----------------------------------------------------------------
 * fd2_tick_summon_anim_variant_d_3slot @ 0x272B8
 *
 * Handler 7 of data_fd2_battle_spell_cast_cinematic_phase_handler_table,
 * called by fd2_play_spell_cast_sequence once per phase call. Three sprite
 * slots each play the SUMMON_VARIANT_D_FRAME_COUNT-frame animation of
 * sprite_sheet (the frame counter is the sprite index) at
 * dst_origin + x_offsets[slot's x offset index], dst_origin being a linear
 * address in a buffer of dst_stride bytes per row; the x offset is added to
 * the address unscaled, so it moves the sprite right by that many bytes.
 * For a TEAM_ENEMY caster every x offset is 0x82 bytes further right.
 *
 *   CAST_PHASE_OPEN_BEGIN : seed SUMMON_VARIANT_D_SLOT_COUNT slots (only the
 *     first 3 are ever advanced): frame counter -3 * slot, so each slot
 *     starts 3 frames after the previous one, and x offset index = slot. The
 *     rotation counter starts at the slot count, the terminate flag and the
 *     odd/even toggle at 0. Returns 2 (frames of the opening segment).
 *   CAST_PHASE_HIT_BEGIN  : returns 0x20 (frames of the hit segment).
 *   CAST_PHASE_CLOSE_BEGIN: sets the terminate flag, so slots stop
 *     restarting; returns 0x10 (frames of the closing segment).
 *   the three FRONT phases: flip the odd/even toggle, then for slots 0..2
 *     draw the slot while 0 <= frame counter < SUMMON_VARIANT_D_FRAME_COUNT.
 *     On every second call (toggle 0) the frame counter advances: at frame
 *     1 slot 0 plays sound 1 through fd2_play_sfx_with_handle and slot 1
 *     sound 1 through fd2_play_sfx_sample_from_bank (slot 2 is silent);
 *     reaching frame 2 makes the call return 1 (on CAST_PHASE_HIT_FRONT the
 *     caller lands the damage then); reaching frame 7 (frames 5 and 6 draw
 *     nothing) restarts the slot at frame 0 with the next x offset index
 *     (rotation counter + 1, mod SUMMON_VARIANT_D_X_OFFSET_COUNT), unless
 *     the terminate flag is set. Returns 1 if some slot reached frame 2 in
 *     this call, otherwise 0.
 *   any other phase       : returns 0 without touching any state.
 *
 * x_offsets is a local array with initial values, copied onto the frame at
 * entry (0x272CB-0x272D7 REP MOVSD from 0x52511). The phase is compared as
 * its low byte only (0x27307 MOVZX byte); callers pass 0..8.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_anim_variant_d_3slot(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_stride, uint32 /* enum spell_cast_phase */ phase)
{
    int done_flag = 0;
    int32 x_offsets[SUMMON_VARIANT_D_X_OFFSET_COUNT] = {
        30, -10, 70, 20, 100, 130, 40, 80, 110, 60
    };
    int slot;

    if (data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team == TEAM_ENEMY) {
        for (slot = 0; slot < (int)SUMMON_VARIANT_D_X_OFFSET_COUNT; slot++)
            x_offsets[slot] += 0x82;
    }

    if ((uint8)phase == CAST_PHASE_OPEN_BEGIN) {
        for (slot = 0; slot < (int)SUMMON_VARIANT_D_SLOT_COUNT; slot++) {
            /* negated first, then times 3 (0x27314-0x2731D NEG, SHL 2, SUB) */
            data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] = -slot * 3;
            data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array[slot] = slot;
        }
        /* the loop variable, now the slot count (0x27333 MOV byte,BL) */
        data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter = (uint8)slot;
        data_fd2_battle_summon_anim_variant_d_terminate_flag = 0;
        data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle = 0;
        return 2;
    }
    if ((uint8)phase == CAST_PHASE_HIT_BEGIN) return 0x20;
    if ((uint8)phase == CAST_PHASE_CLOSE_BEGIN) {
        data_fd2_battle_summon_anim_variant_d_terminate_flag = 1;
        return 0x10;
    }
    if ((uint8)phase == CAST_PHASE_OPEN_FRONT || (uint8)phase == CAST_PHASE_HIT_FRONT
        || (uint8)phase == CAST_PHASE_CLOSE_FRONT) {
        /* incremented in memory, then reduced (0x27389 INC byte); the
           rotation counter below likewise (0x273F8) */
        data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle++;
        data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle =
            data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle % 2;

        for (slot = 0; slot < 3; slot++) {
            if (data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] >= 0
                && data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot]
                   < (int)SUMMON_VARIANT_D_FRAME_COUNT) {
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot],
                    dst_origin + x_offsets[data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array[slot]],
                    dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
            if (data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle != 0)
                continue;

            if (data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] == 1) {
                if (slot == 0)
                    fd2_play_sfx_with_handle(
                        (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
                else if (slot == 1)
                    fd2_play_sfx_sample_from_bank(
                        (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
            }
            data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot]++;
            if (data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] == 2)
                done_flag = 1;
            if (data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] == 7
                && data_fd2_battle_summon_anim_variant_d_terminate_flag == 0) {
                data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter++;
                data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter =
                    data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter
                    % (int)SUMMON_VARIANT_D_X_OFFSET_COUNT;
                data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array[slot] =
                    data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter;
                data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[slot] = 0;
            }
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array @ 0x540BA
 *
 * Frame counter of each sprite slot of fd2_tick_summon_anim_variant_e_16slot, added to
 * the slot's first sprite. Negative = the slot has not started yet, which is why the
 * elements are signed. CAST_PHASE_OPEN_BEGIN seeds slot i with -2 * i; every
 * CAST_PHASE_OPEN_FRONT and CAST_PHASE_HIT_FRONT call adds 1. The slot draws while the
 * counter is 0..SUMMON_VARIANT_E_FRAME_COUNT - 1 and never restarts. */
int32 data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[SUMMON_VARIANT_E_SLOT_COUNT];

/* ----------------------------------------------------------------
 * fd2_tick_summon_anim_variant_e_16slot @ 0x274B0
 *
 * Handler 8 of data_fd2_battle_spell_cast_cinematic_phase_handler_table,
 * called by fd2_play_spell_cast_sequence once per phase call. Sixteen
 * sprite slots each play one SUMMON_VARIANT_E_FRAME_COUNT-frame group of
 * sprite_sheet: sprite index = sprite_base[slot] + the slot's frame
 * counter, the base picking group 0, 1, 2 or 3 (sprites 0, 8, 16, 24 on).
 * Every slot draws at the same place, dst_origin being a linear address in
 * a buffer of dst_stride bytes per row. caster_unit_id is not read.
 *
 *   CAST_PHASE_OPEN_BEGIN : seed each slot's frame counter at -2 * slot, so
 *     each slot starts 2 frames after the previous one; returns 3 (frames
 *     of the opening segment).
 *   CAST_PHASE_HIT_BEGIN  : returns 0x22 (frames of the hit segment).
 *   CAST_PHASE_CLOSE_BEGIN: returns 2 (frames of the closing segment).
 *   CAST_PHASE_OPEN_FRONT, CAST_PHASE_HIT_FRONT: for every slot, draw it
 *     while 0 <= frame counter < SUMMON_VARIANT_E_FRAME_COUNT; at frame 0
 *     play sound 1 through fd2_play_sfx_with_handle, at frame 4 sound 2
 *     through fd2_play_sfx_sample_from_bank; then advance the frame counter.
 *     Returns 1 if some slot reached frame 4 in this call (on
 *     CAST_PHASE_HIT_FRONT the caller lands the damage then), otherwise 0.
 *     Counters never restart: a slot past its last frame stays silent.
 *   any other phase       : returns 0 (CAST_PHASE_CLOSE_FRONT draws
 *     nothing although CAST_PHASE_CLOSE_BEGIN asked for 2 frames).
 *
 * sprite_base is a local array with initial values, copied onto the frame
 * at entry in every phase (0x274C5-0x274D1 REP MOVSD from 0x52539).
 * phase takes enum spell_cast_phase values (callers pass 0..8 as a dword);
 * it is declared uint8 because the original reads only its low byte
 * (0x274D5 MOVZX byte) and keeps dst_stride, not dst_origin, in EBP
 * (0x274C1), which a uint32 phase compared through a (uint8) cast does not
 * reproduce.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_anim_variant_e_16slot(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_stride, uint8 phase)
{
    uint8 sprite_base[SUMMON_VARIANT_E_SLOT_COUNT] = {
        0, 8, 24, 16, 8, 0, 24, 16, 0, 8, 24, 16, 8, 0, 24, 16
    };
    int done_flag;
    int slot;

    (void)caster_unit_id;
    done_flag = 0;

    if (phase == CAST_PHASE_OPEN_BEGIN) {
        for (slot = 0; slot < (int)SUMMON_VARIANT_E_SLOT_COUNT; slot++) {
            /* negated first, then doubled (0x274E2-0x274E6 NEG, ADD) */
            data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot] = -slot * 2;
        }
        return 3;
    }
    if (phase == CAST_PHASE_HIT_BEGIN) return 0x22;
    if (phase == CAST_PHASE_CLOSE_BEGIN) return 2;
    if (phase == CAST_PHASE_OPEN_FRONT || phase == CAST_PHASE_HIT_FRONT) {
        for (slot = 0; slot < (int)SUMMON_VARIANT_E_SLOT_COUNT; slot++) {
            if (data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot] >= 0
                && data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot]
                   < (int)SUMMON_VARIANT_E_FRAME_COUNT) {
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    sprite_base[slot]
                        + data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot],
                    dst_origin, dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
            if (data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot] == 0)
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
            if (data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot] == 4)
                fd2_play_sfx_sample_from_bank(
                    (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 2, 1);
            data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot]++;
            if (data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[slot] == 4)
                done_flag = 1;
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter @ 0x5401A
 *
 * The x offset index given out last in fd2_tick_summon_anim_variant_a_6slot.
 * CAST_PHASE_OPEN_BEGIN sets it to SUMMON_VARIANT_A_SLOT_COUNT; each slot restart adds
 * 1 modulo SUMMON_VARIANT_A_X_OFFSET_COUNT and copies the result into the slot's entry
 * of data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array (0x26B96-0x26BB8),
 * so the first restart takes index 7. */
uint8 data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter;

/* data_fd2_battle_summon_anim_variant_a_terminate_flag @ 0x5401B
 *
 * 1 = the slots of fd2_tick_summon_anim_variant_a_6slot no longer restart when their
 * frame counter reaches 8 (0x26B87), so each runs out. Cleared by
 * CAST_PHASE_OPEN_BEGIN, set by CAST_PHASE_CLOSE_BEGIN. */
uint8 data_fd2_battle_summon_anim_variant_a_terminate_flag;

/* ----------------------------------------------------------------
 * fd2_tick_summon_anim_variant_a_6slot @ 0x269D3
 *
 * Handler of entry 4 of data_fd2_battle_spell_cast_cinematic_phase_handler_table
 * (no direct caller; fd2_play_spell_cast_sequence calls it through the table).
 * Six slots (SUMMON_VARIANT_A_SLOT_COUNT) play a sprite of
 * SUMMON_VARIANT_A_FRAME_COUNT frames over and over with staggered starts:
 *
 *   - frame_counter[i] (data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array)
 *     is the slot's frame; negative means the slot has not started yet. The
 *     slot draws while 0 <= frame < SUMMON_VARIANT_A_FRAME_COUNT and starts
 *     again at frame 8.
 *   - sprite_base[i] (..._sprite_base_array) is 0 or 7, drawn at random each
 *     time the slot starts: the slot shows sprites 0..6 or 7..13 of the
 *     sheet.
 *   - x_offset_idx[i] (..._x_offset_idx_array) selects one of the ten x
 *     offsets below. Slot i starts with offset i; on each restart the slot
 *     takes the next value of the rotation counter
 *     data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter
 *     (mod SUMMON_VARIANT_A_X_OFFSET_COUNT).
 *
 * Slot i is drawn at dst_buf_base + x_offset[x_offset_idx[i]]: the offset is
 * added to the destination address unscaled, so it moves the sprite along
 * the row. When the caster is on TEAM_ENEMY every offset moves 0x8F pixels
 * to the right.
 *
 * phase takes the values of enum spell_cast_phase; only the low byte of the
 * pushed dword is read (0x26A2C). Return value:
 *   CAST_PHASE_OPEN_BEGIN  : seeds the slots (frame -2*i, offset i, random
 *                            sprite group), the rotation counter (to 6) and
 *                            clears the terminate flag; returns 2, the frame
 *                            count of the opening segment.
 *   CAST_PHASE_HIT_BEGIN   : returns 0xC, the frame count of the hit segment.
 *   CAST_PHASE_CLOSE_BEGIN : sets the terminate flag (slots no longer
 *                            restart, so each runs out after its current
 *                            pass); returns 8, the frame count of the
 *                            closing segment.
 *   CAST_PHASE_OPEN_FRONT, CAST_PHASE_HIT_FRONT, CAST_PHASE_CLOSE_FRONT :
 *                            draws and advances every slot, plays sample 1
 *                            of the summon-spell bank for a slot on frame 0,
 *                            and restarts a slot that reaches frame 8; returns
 *                            1 when some slot reaches frame 3 (for
 *                            CAST_PHASE_HIT_FRONT that is the frame on which
 *                            the damage lands), otherwise 0.
 *   any other phase        : returns 0.
 *
 * The offsets are copied and the team shift applied before the phase is
 * tested, so every phase pays for them although only the FRONT phases read
 * them. fd2_tick_summon_anim_variant_b_6slot leaves through this function's
 * epilogue in the original (JMP 0x26BF5 at 0x26E34).
 * ---------------------------------------------------------------- */
int fd2_tick_summon_anim_variant_a_6slot(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_buf_base, uint32 row_stride, uint8 phase)
{
    /* done_flag is declared and cleared first: the original clears it
     * (0x269E4) before copying the offsets. */
    int done_flag = 0;
    /* x offsets of the slots; the initial values are the ten dwords at
     * 0x524A8 (copied 0x269E6-0x269F2) */
    int32 x_offset[SUMMON_VARIANT_A_X_OFFSET_COUNT] =
        { 30, 50, 70, 40, 80, 100, 70, 30, 60, 90 };
    int i;

    if (data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team
        == TEAM_ENEMY) {
        for (i = 0; i < (int)SUMMON_VARIANT_A_X_OFFSET_COUNT; i++)
            x_offset[i] += 0x8F;   /* enemy caster: shift the slots right */
    }

    if (phase == CAST_PHASE_OPEN_BEGIN) {
        for (i = 0; i < (int)SUMMON_VARIANT_A_SLOT_COUNT; i++) {
            data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i]
                = -i * 2;   /* negate, then double: 0x26A3F-0x26A41 */
            data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array[i]
                = i;
            data_fd2_battle_summon_anim_variant_a_6slot_sprite_base_array[i]
                = (int)fd2_advance_rng_state() % 2 * SUMMON_VARIANT_A_FRAME_COUNT;
        }
        /* the loop's end value (SUMMON_VARIANT_A_SLOT_COUNT), stored from the
         * loop counter (0x26A82-0x26A86): the first restart takes offset 7 */
        data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter
            = (uint8)i;
        data_fd2_battle_summon_anim_variant_a_terminate_flag = 0;
        return 2;
    }
    if (phase == CAST_PHASE_HIT_BEGIN)
        return 0xC;
    if (phase == CAST_PHASE_CLOSE_BEGIN) {
        data_fd2_battle_summon_anim_variant_a_terminate_flag = 1;
        return 8;
    }
    if (phase == CAST_PHASE_OPEN_FRONT || phase == CAST_PHASE_HIT_FRONT
        || phase == CAST_PHASE_CLOSE_FRONT) {
        for (i = 0; i < (int)SUMMON_VARIANT_A_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i] >= 0
                && data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i]
                    < (int)SUMMON_VARIANT_A_FRAME_COUNT)
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    data_fd2_battle_summon_anim_variant_a_6slot_sprite_base_array[i]
                        + data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i],
                    dst_buf_base
                        + x_offset[data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array[i]],
                    row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            if (data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i] == 0)
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);

            data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i]++;
            if (data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i] == 3)
                done_flag = 1;

            /* restart the slot with the next x offset and a new sprite group */
            if (data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i] == 8
                && data_fd2_battle_summon_anim_variant_a_terminate_flag == 0) {
                data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter++;
                data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter =
                    data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter
                    % SUMMON_VARIANT_A_X_OFFSET_COUNT;
                data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array[i] =
                    data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter;
                data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[i] = 0;
                data_fd2_battle_summon_anim_variant_a_6slot_sprite_base_array[i]
                    = (int)fd2_advance_rng_state() % 2 * SUMMON_VARIANT_A_FRAME_COUNT;
            }
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter @ 0x54052
 *
 * The x offset index given out last in fd2_tick_summon_anim_variant_b_6slot.
 * CAST_PHASE_OPEN_BEGIN sets it to SUMMON_VARIANT_B_SLOT_COUNT; each slot restart adds
 * 1 modulo SUMMON_VARIANT_B_X_OFFSET_COUNT and copies the result into the slot's entry
 * of data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array (0x26D53-0x26D75),
 * so the first restart takes index 7. */
uint8 data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter;

/* data_fd2_battle_summon_anim_variant_b_terminate_flag @ 0x54053
 *
 * 1 = the slots of fd2_tick_summon_anim_variant_b_6slot no longer restart when their
 * frame counter reaches 7 (0x26D48), so each runs out. Cleared by
 * CAST_PHASE_OPEN_BEGIN, set by CAST_PHASE_CLOSE_BEGIN. */
uint8 data_fd2_battle_summon_anim_variant_b_terminate_flag;

/* ----------------------------------------------------------------
 * fd2_tick_summon_anim_variant_b_6slot @ 0x26BFD
 *
 * Phase handler 5 of data_fd2_battle_spell_cast_cinematic_phase_handler_table:
 * six slots, each playing one of two 6-frame sprite groups of sprite_sheet
 * at a horizontal offset taken from
 * data_fd2_battle_summon_anim_variant_b_x_offset_table.
 *
 * caster_idx  runtime_char index of the caster; for a TEAM_ENEMY caster
 *             every x offset is moved 0x8F bytes to the right.
 * sprite_sheet  sprite sheet of the spell effect.
 * dst_origin  linear address of the drawing origin in the destination
 *             buffer; a slot draws at dst_origin + x offset (the offset is
 *             added without a row pitch, so it is a byte offset in a row).
 * dst_pitch   row pitch of the destination buffer.
 * phase       enum spell_cast_phase value; only its low byte is read.
 *
 * CAST_PHASE_OPEN_BEGIN seeds slot i with frame counter -2 * i, x offset
 * index i and a random sprite group (sprite 0 or 6), sets the x offset
 * rotation counter to 6 and clears the terminate flag; returns 1, the
 * frame count of the opening segment. CAST_PHASE_HIT_BEGIN returns 0xC.
 * CAST_PHASE_CLOSE_BEGIN sets the terminate flag and returns 8.
 *
 * On each FRONT phase every slot whose frame counter is 0..5 draws sprite
 * (group start + frame counter); a slot at frame 0 starts a sound effect
 * (slot 0 through fd2_play_sfx_with_handle, slot 3 through
 * fd2_play_sfx_sample_from_bank, both sample 1 of the summon spell sound
 * bank). Then the frame counter advances. A slot that reaches frame 7
 * restarts at frame 0 with a new random sprite group and, unless the
 * terminate flag is set, the next x offset index (rotation counter + 1,
 * mod SUMMON_VARIANT_B_X_OFFSET_COUNT). Returns 1 when some slot reached
 * frame 2 on this call, else 0. The BACK phases and other values return 0
 * without touching any state.
 *
 * The original ends by jumping into the epilogue of
 * fd2_tick_summon_anim_variant_a_6slot (0x26E34 JMP 0x26BF5), a tail the
 * compiler merged.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_anim_variant_b_6slot(
    uint32 caster_idx, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_pitch, uint32 /* enum spell_cast_phase */ phase)
{
    /* a struct so that the table is copied to the frame as a block
     * (REP MOVSD at 0x26C1C) */
    struct x_offset_copy { int32 offset[SUMMON_VARIANT_B_X_OFFSET_COUNT]; } x_offsets;
    int i;
    int done;

    done = 0;
    x_offsets = *(const struct x_offset_copy *)data_fd2_battle_summon_anim_variant_b_x_offset_table;

    if (data_fd2_battle_runtime_char_array_ptr[caster_idx].team == TEAM_ENEMY) {
        for (i = 0; i < (int)SUMMON_VARIANT_B_X_OFFSET_COUNT; i++)
            x_offsets.offset[i] += 0x8F;
    }

    /* phase is compared as a byte: the original reads only the low byte of
     * the argument (MOVZX at 0x26C56) */
    if ((uint8)phase == CAST_PHASE_OPEN_BEGIN) {
        for (i = 0; i < (int)SUMMON_VARIANT_B_SLOT_COUNT; i++) {
            data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] = -i * 2;  /* NEG, ADD at 0x26C69 */
            data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array[i] = i;
            /* signed remainder (IDIV at 0x26C8E) */
            data_fd2_battle_summon_anim_variant_b_6slot_sprite_base_array[i] =
                (uint8)((int)fd2_advance_rng_state() % 2 * SUMMON_VARIANT_B_FRAME_COUNT);
        }
        /* i is SUMMON_VARIANT_B_SLOT_COUNT here: the rotation goes on after
         * the slot numbers just given out (the original stores the loop
         * counter, 0x26CA8) */
        data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter = (uint8)i;
        data_fd2_battle_summon_anim_variant_b_terminate_flag = 0;
        return 1;
    }
    if ((uint8)phase == CAST_PHASE_HIT_BEGIN)
        return 0xC;
    if ((uint8)phase == CAST_PHASE_CLOSE_BEGIN) {
        data_fd2_battle_summon_anim_variant_b_terminate_flag = 1;
        return 8;
    }
    if ((uint8)phase == CAST_PHASE_OPEN_FRONT || (uint8)phase == CAST_PHASE_HIT_FRONT
        || (uint8)phase == CAST_PHASE_CLOSE_FRONT) {
        for (i = 0; i < (int)SUMMON_VARIANT_B_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] >= 0
                && data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i]
                   < (int)SUMMON_VARIANT_B_FRAME_COUNT) {
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    data_fd2_battle_summon_anim_variant_b_6slot_sprite_base_array[i]
                        + data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i],
                    dst_origin
                        + x_offsets.offset[data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array[i]],
                    dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
            }
            if (data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] == 0) {
                if (i == 0)
                    fd2_play_sfx_with_handle(
                        (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
                else if (i == 3)
                    fd2_play_sfx_sample_from_bank(
                        (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
            }
            data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i]++;
            if (data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] == 2)
                done = 1;
            if (data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] == 7
                && data_fd2_battle_summon_anim_variant_b_terminate_flag == 0) {
                data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter++;
                data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter =
                    data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter
                    % SUMMON_VARIANT_B_X_OFFSET_COUNT;
                data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array[i] =
                    data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter;
                data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[i] = 0;
                data_fd2_battle_summon_anim_variant_b_6slot_sprite_base_array[i] =
                    (uint8)((int)fd2_advance_rng_state() % 2 * SUMMON_VARIANT_B_FRAME_COUNT);
            }
        }
        return done;
    }
    return 0;
}

/* data_fd2_battle_summon_spell_anim_frame_idx @ 0x53F7E
 *
 * Index of the current sprite in the sheet of fd2_tick_summon_spell_animation_state.
 * CAST_PHASE_OPEN_BEGIN sets it to 0, CAST_PHASE_HIT_BEGIN to 0x10,
 * CAST_PHASE_CLOSE_BEGIN to 0xA. In the opening and closing segments
 * fd2_tick_sprite_animation_step advances it through a pointer, and the opening
 * segment skips from 0xA to 0xF (0x265FA, 0x26667). In the hit segment every
 * CAST_PHASE_HIT_FRONT call alternates it between 0x10 and 0x11. */
uint8 data_fd2_battle_summon_spell_anim_frame_idx;

/* data_fd2_battle_summon_spell_anim_aux_state_byte_unread @ 0x53F7F
 *
 * Cleared by CAST_PHASE_OPEN_BEGIN of fd2_tick_summon_spell_animation_state (0x2657C)
 * and never read. Its purpose is unknown. */
uint8 data_fd2_battle_summon_spell_anim_aux_state_byte_unread;

/* data_fd2_battle_summon_spell_sprite_anim_tick_counter @ 0x53F80
 *
 * Number of calls the sprite data_fd2_battle_summon_spell_anim_frame_idx has been
 * shown so far, counted in the opening and closing segments only. Cleared by
 * CAST_PHASE_OPEN_BEGIN of fd2_tick_summon_spell_animation_state, which passes its
 * address to fd2_tick_sprite_animation_step: that function adds 1 per call and, when
 * the count reaches the sprite's anim_frame.hold_count, clears it and moves on to the
 * next sprite. CAST_PHASE_CLOSE_BEGIN does not clear it (0x265AF-0x265CD), so the
 * closing segment goes on from the count the opening segment left. */
uint8 data_fd2_battle_summon_spell_sprite_anim_tick_counter;

/* ----------------------------------------------------------------
 * fd2_tick_summon_spell_animation_state @ 0x26528
 *
 * Handler 2 of data_fd2_battle_spell_cast_cinematic_phase_handler_table,
 * called by fd2_play_spell_cast_sequence once per phase call. One sprite
 * animation of sprite_sheet, drawn at dst_origin, a linear address in a
 * buffer of dst_stride bytes per row. The current sprite index is
 * data_fd2_battle_summon_spell_anim_frame_idx; in the BACK and FRONT
 * phases of the opening and closing segments it is advanced by
 * fd2_tick_sprite_animation_step, which draws it and moves to the next
 * sprite once the sprite's hold count is reached. Which of the two layers
 * runs that step depends on the caster: the BACK phases for a caster not
 * on TEAM_ENEMY, the FRONT phases for a TEAM_ENEMY caster.
 *
 *   CAST_PHASE_OPEN_BEGIN : clear the sprite index, the unread state byte
 *     and the hold counter; returns 0x1D (frames of the opening segment).
 *   CAST_PHASE_HIT_BEGIN  : sprite index 0x10; returns 0xC (frames of the
 *     hit segment).
 *   CAST_PHASE_CLOSE_BEGIN: play sound 3 through fd2_play_sfx_with_handle,
 *     sprite index 0xA; returns 0xA (frames of the closing segment).
 *   CAST_PHASE_OPEN_BACK, CAST_PHASE_CLOSE_BACK, caster not on TEAM_ENEMY:
 *     advance the animation one step; on CAST_PHASE_OPEN_BACK sprite 0xA
 *     is skipped to 0xF first.
 *   CAST_PHASE_OPEN_FRONT, CAST_PHASE_CLOSE_FRONT: play sound 1 while the
 *     sprite index is 7; for a TEAM_ENEMY caster advance the animation one
 *     step (on CAST_PHASE_OPEN_FRONT skipping sprite 0xA to 0xF first);
 *     then draw sprite 0x10 at dst_origin while the index is 0x10.
 *   CAST_PHASE_HIT_BACK, caster not on TEAM_ENEMY: draw sprite 0xF one
 *     byte right of and one row above dst_origin.
 *   CAST_PHASE_HIT_FRONT  : for a TEAM_ENEMY caster draw sprite 0xF one
 *     byte left of and one row above dst_origin; then draw the current
 *     sprite one byte right of and one row above dst_origin and move to the
 *     next sprite. Reaching 0x11 plays sound 2 and returns 1 (the caller
 *     lands the damage then); reaching 0x12 goes back to 0x10, so the hit
 *     segment alternates sprites 0x10 and 0x11. Otherwise returns 0.
 *   any other phase       : returns 0 (the BACK phases of a TEAM_ENEMY
 *     caster included).
 *
 * phase takes enum spell_cast_phase values (callers pass 0..8 as a dword);
 * it is declared uint8 because the original reads only its low byte, at
 * every comparison from the argument slot (0x2656C, 0x265F0, 0x26618,
 * 0x2665D, 0x266C3 MOVZX byte).
 * ---------------------------------------------------------------- */
int fd2_tick_summon_spell_animation_state(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_stride, uint8 phase)
{
    /* tested as == 0 / != 0, read with MOVZX and TEST as the original does
       (0x265DC, 0x26649, 0x266B0, 0x266CD); !caster_is_enemy compares the
       byte in memory instead */
    uint8 caster_is_enemy;
    int done_flag;

    done_flag = 0;
    caster_is_enemy = 0;
    if (data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team == TEAM_ENEMY)
        caster_is_enemy = 1;

    if (phase == CAST_PHASE_OPEN_BEGIN) {
        data_fd2_battle_summon_spell_anim_frame_idx = 0;
        data_fd2_battle_summon_spell_anim_aux_state_byte_unread = 0;
        data_fd2_battle_summon_spell_sprite_anim_tick_counter = 0;
        return 0x1D;
    }
    if (phase == CAST_PHASE_HIT_BEGIN) {
        data_fd2_battle_summon_spell_anim_frame_idx = 0x10;
        return 0xC;
    }
    if (phase == CAST_PHASE_CLOSE_BEGIN) {
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 3, 1);
        data_fd2_battle_summon_spell_anim_frame_idx = 0xA;
        return 0xA;
    }

    if ((phase == CAST_PHASE_OPEN_BACK || phase == CAST_PHASE_CLOSE_BACK)
        && caster_is_enemy == 0) {
        if (data_fd2_battle_summon_spell_anim_frame_idx == 0xA
            && phase == CAST_PHASE_OPEN_BACK)
            data_fd2_battle_summon_spell_anim_frame_idx = 0xF;
        fd2_tick_sprite_animation_step(&data_fd2_battle_summon_spell_anim_frame_idx,
                                       &data_fd2_battle_summon_spell_sprite_anim_tick_counter,
                                       dst_origin, (int32)dst_stride,
                                       (const anim_sheet *)sprite_sheet);
        return 0;
    }

    if (phase == CAST_PHASE_OPEN_FRONT || phase == CAST_PHASE_CLOSE_FRONT) {
        if (data_fd2_battle_summon_spell_anim_frame_idx == 7)
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
        if (caster_is_enemy != 0) {
            if (data_fd2_battle_summon_spell_anim_frame_idx == 0xA
                && phase == CAST_PHASE_OPEN_FRONT)
                data_fd2_battle_summon_spell_anim_frame_idx = 0xF;
            fd2_tick_sprite_animation_step(&data_fd2_battle_summon_spell_anim_frame_idx,
                                           &data_fd2_battle_summon_spell_sprite_anim_tick_counter,
                                           dst_origin, (int32)dst_stride,
                                           (const anim_sheet *)sprite_sheet);
        }
        if (data_fd2_battle_summon_spell_anim_frame_idx == 0x10)
            fd2_blit_indexed_sprite(sprite_sheet, 0x10, dst_origin, (int32)dst_stride,
                                    RLE_PALETTE_OP_PASSTHROUGH);
        return 0;
    }

    if (phase == CAST_PHASE_HIT_BACK && caster_is_enemy == 0) {
        fd2_blit_indexed_sprite(sprite_sheet, 0xF, dst_origin + 1 - dst_stride,
                                (int32)dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
        return 0;
    }

    if (phase == CAST_PHASE_HIT_FRONT) {
        if (caster_is_enemy != 0)
            fd2_blit_indexed_sprite(sprite_sheet, 0xF, dst_origin - 1 - dst_stride,
                                    (int32)dst_stride, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite(sprite_sheet, data_fd2_battle_summon_spell_anim_frame_idx,
                                dst_origin + 1 - dst_stride, (int32)dst_stride,
                                RLE_PALETTE_OP_PASSTHROUGH);
        data_fd2_battle_summon_spell_anim_frame_idx++;
        if (data_fd2_battle_summon_spell_anim_frame_idx == 0x11) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 2, 1);
            done_flag = 1;
        } else if (data_fd2_battle_summon_spell_anim_frame_idx == 0x12) {
            data_fd2_battle_summon_spell_anim_frame_idx = 0x10;
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_main_anim_12slot_frame_counter_array @ 0x53F81
 *
 * Frame counter of each sprite slot of fd2_tick_summon_spell_main_animation_state,
 * added to the first sprite of the slot's color. Negative = the slot has not started
 * yet, which is why the elements are signed. CAST_PHASE_OPEN_BEGIN seeds slot i with
 * -2 * i. The slot draws while the counter is 0..SUMMON_MAIN_ANIM_FRAME_COUNT - 1; at
 * SUMMON_MAIN_ANIM_FRAME_COUNT it restarts at 0 with the next color, unless
 * data_fd2_battle_summon_main_anim_terminate_flag is set. */
int32 data_fd2_battle_summon_main_anim_12slot_frame_counter_array[SUMMON_MAIN_ANIM_SLOT_COUNT];

/* data_fd2_battle_summon_main_anim_12slot_color_idx_array @ 0x53FB1
 *
 * Color of each slot of fd2_tick_summon_spell_main_animation_state, 0..11: the index
 * into the function's local arrays x_offset, rows_up and first_sprite
 * (0x268C5-0x268E0), so it selects position and sprite group. CAST_PHASE_OPEN_BEGIN
 * seeds slot i with i; a slot that restarts takes the next value of
 * data_fd2_battle_summon_main_anim_color_rotation_counter. */
int32 data_fd2_battle_summon_main_anim_12slot_color_idx_array[SUMMON_MAIN_ANIM_SLOT_COUNT];

/* data_fd2_battle_summon_main_anim_color_rotation_counter @ 0x53FE1
 *
 * The color index given out last in fd2_tick_summon_spell_main_animation_state.
 * CAST_PHASE_OPEN_BEGIN sets it to SUMMON_MAIN_ANIM_SLOT_COUNT (12); each slot restart
 * adds 1 modulo SUMMON_MAIN_ANIM_COLOR_COUNT and copies the result into the slot's
 * entry of data_fd2_battle_summon_main_anim_12slot_color_idx_array (0x2698C-0x269AE),
 * so the first restart takes color 1. */
uint8 data_fd2_battle_summon_main_anim_color_rotation_counter;

/* data_fd2_battle_summon_main_anim_terminate_flag @ 0x53FE2
 *
 * 1 = the slots of fd2_tick_summon_spell_main_animation_state no longer restart after
 * their last sprite (0x2697D), so each runs out. Cleared by CAST_PHASE_OPEN_BEGIN, set
 * by CAST_PHASE_CLOSE_BEGIN. */
uint8 data_fd2_battle_summon_main_anim_terminate_flag;

/* data_fd2_battle_summon_main_anim_odd_even_frame_toggle @ 0x53FE3
 *
 * Halves the animation speed of fd2_tick_summon_spell_main_animation_state. Each FRONT
 * phase call changes it between 0 and 1 (0x2687E-0x26897); the slots are drawn on
 * every call, but their frame counters advance and their sounds start only when it is
 * now 0. Cleared by CAST_PHASE_OPEN_BEGIN, so the first call does not advance them. */
uint8 data_fd2_battle_summon_main_anim_odd_even_frame_toggle;

/* ----------------------------------------------------------------
 * fd2_tick_summon_spell_main_animation_state @ 0x26795
 *
 * Handler of entry 3 of data_fd2_battle_spell_cast_cinematic_phase_handler_table,
 * the cast cinematic of spell 3 (天火術); no direct caller,
 * fd2_play_spell_cast_sequence and fd2_animate_spell_hit_cinematic call it
 * through the table. Twelve slots (SUMMON_MAIN_ANIM_SLOT_COUNT) play a
 * sprite group of SUMMON_MAIN_ANIM_FRAME_COUNT sprites over and over with
 * staggered starts:
 *
 *   - frame_counter[i] (data_fd2_battle_summon_main_anim_12slot_frame_counter_array)
 *     is the slot's frame; negative means the slot has not started yet.
 *   - color_idx[i] (..._color_idx_array) selects the color, an entry of the
 *     three local arrays: x offset, rows up and first sprite of the group.
 *
 * caster_unit_id : runtime_char index of the caster; for a TEAM_ENEMY
 *                  caster every x offset moves 0x14 to the right.
 * sprite_sheet   : sprite sheet of the spell effect.
 * dst_origin     : linear address of the drawing origin in the destination
 *                  buffer. Slot i draws at
 *                  dst_origin + x_offset[color] - rows_up[color] * dst_stride;
 *                  the x offset is added to the address unscaled.
 * dst_stride     : row pitch of the destination buffer in bytes.
 * phase          : enum spell_cast_phase value; only the low byte of the
 *                  pushed dword is read (0x26801).
 *
 * Return value and effect by phase:
 *   CAST_PHASE_OPEN_BEGIN  : seeds the slots (frame -2*i, color i), sets the
 *                            color rotation counter to 12, clears the
 *                            terminate flag and the call toggle; returns 2,
 *                            the frame count of the opening segment.
 *   CAST_PHASE_HIT_BEGIN   : returns 0x28, the frame count of the hit
 *                            segment.
 *   CAST_PHASE_CLOSE_BEGIN : sets the terminate flag (slots no longer
 *                            restart); returns 0x14, the frame count of the
 *                            closing segment.
 *   CAST_PHASE_OPEN_FRONT, CAST_PHASE_HIT_FRONT, CAST_PHASE_CLOSE_FRONT :
 *                            draws every slot whose frame is in range. On
 *                            every second call it also advances the slots: a
 *                            slot leaving frame 0 plays sample 2 of the
 *                            summon-spell bank if its group does not start
 *                            at sprite 0, a slot reaching frame 3 plays
 *                            sample 1 if it does, and a slot reaching
 *                            SUMMON_MAIN_ANIM_FRAME_COUNT restarts at frame 0
 *                            with the next color of the rotation counter.
 *                            Returns 1 when some slot reaches frame 3 (for
 *                            CAST_PHASE_HIT_FRONT the frame on which the
 *                            damage lands), otherwise 0.
 *   any other phase        : returns 0.
 *
 * The arrays are initialized and the team shift applied before the phase is
 * tested, so every phase pays for them although only the FRONT phases read
 * them.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_spell_main_animation_state(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_stride, uint8 phase)
{
    /* cleared before the arrays are filled, as in the original (0x267AA) */
    int done_flag = 0;
    /* initial values at 0x52460, 0x52490 and 0x5249C, copied to the frame at
     * 0x267B2-0x267D7 */
    int32 x_offset[SUMMON_MAIN_ANIM_COLOR_COUNT] =
        { 30, 0, 70, 40, 130, 70, -30, 30, 110, 80, -10, 30 };
    uint8 rows_up[SUMMON_MAIN_ANIM_COLOR_COUNT] =
        { 0, 10, 0, 20, 5, 20, 0, 10, 0, 18, 0, 10 };
    uint8 first_sprite[SUMMON_MAIN_ANIM_COLOR_COUNT] =
        { 22, 0, 0, 0, 0, 0, 11, 0, 22, 0, 0, 0 };
    int i;

    /* team is TEAM_ENEMY (0); written without the comparison because the
     * original compares the byte in memory (0x267EC) */
    if (!data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team) {
        for (i = 0; i < (int)SUMMON_MAIN_ANIM_COLOR_COUNT; i++)
            x_offset[i] += 0x14;   /* enemy caster: shift the slots right */
    }

    if (phase == CAST_PHASE_OPEN_BEGIN) {
        for (i = 0; i < (int)SUMMON_MAIN_ANIM_SLOT_COUNT; i++) {
            data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i]
                = -i * 2;   /* negate, then double: 0x26810-0x26812 */
            data_fd2_battle_summon_main_anim_12slot_color_idx_array[i] = i;
        }
        /* the loop's end value (SUMMON_MAIN_ANIM_SLOT_COUNT), stored from the
         * loop counter (0x26828) */
        data_fd2_battle_summon_main_anim_color_rotation_counter = (uint8)i;
        data_fd2_battle_summon_main_anim_terminate_flag = 0;
        data_fd2_battle_summon_main_anim_odd_even_frame_toggle = 0;
        return 2;
    }
    if (phase == CAST_PHASE_HIT_BEGIN)
        return 0x28;
    if (phase == CAST_PHASE_CLOSE_BEGIN) {
        data_fd2_battle_summon_main_anim_terminate_flag = 1;
        return 0x14;
    }
    if (phase == CAST_PHASE_OPEN_FRONT || phase == CAST_PHASE_HIT_FRONT
        || phase == CAST_PHASE_CLOSE_FRONT) {
        data_fd2_battle_summon_main_anim_odd_even_frame_toggle++;
        data_fd2_battle_summon_main_anim_odd_even_frame_toggle =
            data_fd2_battle_summon_main_anim_odd_even_frame_toggle % 2;

        for (i = 0; i < (int)SUMMON_MAIN_ANIM_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i] >= 0
                && data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i]
                    < (int)SUMMON_MAIN_ANIM_FRAME_COUNT)
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    first_sprite[data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]]
                        + data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i],
                    dst_origin
                        + x_offset[data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]]
                        - rows_up[data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]]
                            * dst_stride,
                    dst_stride, RLE_PALETTE_OP_PASSTHROUGH);

            /* the slots advance on every second call only */
            if (data_fd2_battle_summon_main_anim_odd_even_frame_toggle == 0) {
                /* first_sprite is tested without a comparison with 0 here and
                 * below: the original compares the byte in memory (0x26917,
                 * 0x2694A) */
                if (data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i] == 0
                    && first_sprite[data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]])
                    fd2_play_sfx_with_handle(
                        (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 2, 1);

                data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i]++;
                if (data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i] == 3) {
                    if (!first_sprite[data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]])
                        fd2_play_sfx_sample_from_bank(
                            (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
                    done_flag = 1;
                }

                /* restart the slot with the next color */
                if (data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i]
                        == (int)SUMMON_MAIN_ANIM_FRAME_COUNT
                    && data_fd2_battle_summon_main_anim_terminate_flag == 0) {
                    data_fd2_battle_summon_main_anim_color_rotation_counter++;
                    data_fd2_battle_summon_main_anim_color_rotation_counter =
                        data_fd2_battle_summon_main_anim_color_rotation_counter
                        % SUMMON_MAIN_ANIM_COLOR_COUNT;
                    data_fd2_battle_summon_main_anim_12slot_color_idx_array[i] =
                        data_fd2_battle_summon_main_anim_color_rotation_counter;
                    data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i] = 0;
                }
            }
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_spell_shared_15slot_frame_counter_array @ 0x53F42
 *
 * Frame counters of the sprite slots of two spell cast handlers; only one of them runs
 * in a cast. Negative = the slot has not started yet, which is why the elements are
 * signed.
 *   [0..6]  fd2_tick_summon_spell_setup_pre_animation_8slot, slots 0..6
 *   [7..14] fd2_render_summon_aura_sprite_ring, slots 0..7
 * CAST_PHASE_HIT_BEGIN seeds slot i with -2 * i and every CAST_PHASE_HIT_FRONT call
 * adds 1; the counter selects the sprite, and reaching 9 marks a damage frame. The
 * first handler also seeds [7] (loop bound 8 at 0x261E5) but never reads it. */
int32 data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[15];

/* ----------------------------------------------------------------
 * fd2_tick_summon_spell_setup_pre_animation_8slot @ 0x26152
 *
 * Hit-segment handler of entry 0 of
 * data_fd2_battle_spell_cast_cinematic_phase_handler_table (no direct
 * caller; fd2_play_spell_cast_sequence and fd2_animate_spell_hit_cinematic
 * call it through the table). Seven sprites, one per slot
 * (SUMMON_PRE_ANIM_SLOT_COUNT), play the same SUMMON_PRE_ANIM_FRAME_COUNT
 * frames with staggered starts; a slot draws sprite frame_counter[i] while
 * 0 <= frame_counter[i] < SUMMON_PRE_ANIM_FRAME_COUNT. The frame counters
 * are data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[0..6].
 *
 * Slot i is drawn at
 *   dst_buf_base + x_off[i] + row_mul[i] * row_stride
 * (x_off: pixels along the row; row_mul: rows, negative is up); when the
 * caster is on TEAM_ENEMY every x offset moves 0x94 pixels to the right.
 * back_layer[i] selects the layer of slot i: 1 draws it in
 * CAST_PHASE_HIT_BACK (behind the sprites), 0 in CAST_PHASE_HIT_FRONT (in
 * front of them). Slots 2 and 4 are the back-layer slots.
 *
 * phase takes the values of enum spell_cast_phase; only the low byte of
 * the pushed dword is read (0x261C9). The other phases do nothing and
 * return 0:
 *   CAST_PHASE_HIT_BEGIN : frame_counter[i] = -2 * i for i in 0..7 (slot 7
 *                          is not one of this handler's slots: it is the
 *                          first ring slot of
 *                          fd2_render_summon_aura_sprite_ring, which
 *                          re-seeds it when it runs); returns 0x1C, the
 *                          frame count of the hit segment.
 *   CAST_PHASE_HIT_BACK  : draws the back-layer slots; plays the chime
 *                          of a slot whose counter is 3. Returns 0.
 *   CAST_PHASE_HIT_FRONT : draws the front-layer slots and advances every
 *                          counter; returns 1 when a counter reaches 9
 *                          (the damage frame), otherwise 0.
 *
 * The arrays are initialised and the team shift applied before the phase
 * is tested, so every phase pays for them although only BACK and FRONT
 * read them.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_spell_setup_pre_animation_8slot(
    uint32 caster_unit_id, uint32 sprite_sheet,
    uint32 dst_buf_base, uint32 row_stride, uint8 phase)
{
    /* done_flag is declared and cleared first: the original clears it
     * (0x26167) before copying the slot tables. The three arrays' initial
     * values are at 0x523E1, 0x523E8 and 0x52404 (copied 0x2616F-0x26198). */
    int done_flag = 0;
    uint8 back_layer[SUMMON_PRE_ANIM_SLOT_COUNT] = { 0, 0, 1, 0, 1, 0, 0 };
    uint32 x_off[SUMMON_PRE_ANIM_SLOT_COUNT] = { 40, 70, 120, 80, 50, 100, 70 };
    int32 row_mul[SUMMON_PRE_ANIM_SLOT_COUNT] = { 0, -10, -20, 0, -15, -5, 0 };
    int i;

    if (data_fd2_battle_runtime_char_array_ptr[caster_unit_id].team
        == TEAM_ENEMY) {
        for (i = 0; i < (int)SUMMON_PRE_ANIM_SLOT_COUNT; i++)
            x_off[i] += 0x94;   /* enemy caster: shift the slots right */
    }

    if (phase == CAST_PHASE_HIT_BEGIN) {
        /* staggered starts; also seeds slot 7, see the header */
        for (i = 0; i < 8; i++)
            data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                = -i * 2;   /* negate, then double: 0x261D7-0x261DB */
        return 0x1C;
    }

    if (phase == CAST_PHASE_HIT_BACK) {
        for (i = 0; i < (int)SUMMON_PRE_ANIM_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                == 3)
                fd2_play_sfx_with_handle(
                    (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr,
                    1, 1);
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                    >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                    < (int)SUMMON_PRE_ANIM_FRAME_COUNT &&
                back_layer[i] == 1) {
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i],
                    (int)dst_buf_base + (int)x_off[i] + row_mul[i] * (int)row_stride,
                    /* base + x first, then the row: 0x2624B-0x2625A */
                    (int)row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }
        return 0;
    }

    if (phase == CAST_PHASE_HIT_FRONT) {
        for (i = 0; i < (int)SUMMON_PRE_ANIM_SLOT_COUNT; i++) {
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                    >= 0 &&
                data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                    < (int)SUMMON_PRE_ANIM_FRAME_COUNT &&
                back_layer[i] == 0) {
                fd2_blit_indexed_sprite(
                    sprite_sheet,
                    data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i],
                    (int)dst_buf_base + (int)x_off[i] + row_mul[i] * (int)row_stride,
                    (int)row_stride, RLE_PALETTE_OP_PASSTHROUGH);
            }
            data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]++;
            if (data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[i]
                == 9)
                done_flag = 1;
        }
        return done_flag;
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array @ 0x54054
 *
 * X of each slot of fd2_tick_summon_anim_variant_c_5slot_radial, in pixels right of
 * the drawing origin. The OPEN and CLOSE layers recompute it on every call as center_x
 * + radius * cos(i * 72 degrees), truncated toward zero, the radius being
 * data_fd2_battle_summon_anim_variant_c_angle_accumulator. The HIT layers draw
 * relative to the values left by the opening segment, with the entries 2 and 4
 * exchanged once by CAST_PHASE_HIT_BEGIN (0x26F13-0x26F23). */
int32 data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[SUMMON_VARIANT_C_SLOT_COUNT];

/* data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array @ 0x54068
 *
 * Y of each slot, in rows below the drawing origin; see
 * data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array. Computed as radius *
 * sin(i * 72 degrees) * SUMMON_RADIAL_Y_AMPLITUDE_SCALE + SUMMON_RADIAL_Y_OFFSET,
 * truncated toward zero; the result can be negative. CAST_PHASE_HIT_BEGIN does not
 * exchange the entries 2 and 4 here: entry 2 takes entry 4, and entry 4 takes the
 * radius instead of the old entry 2 (0x26F29-0x26F3A). */
int32 data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[SUMMON_VARIANT_C_SLOT_COUNT];

/* data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array @ 0x5407C
 *
 * Frame counter of each slot of fd2_tick_summon_anim_variant_c_5slot_radial in the hit
 * segment; also the sprite index. Negative = the slot has not started yet and shows
 * sprite 4, which is why the elements are signed. CAST_PHASE_HIT_BEGIN seeds slot i
 * with -i once per cast; every CAST_PHASE_HIT_FRONT call adds 1, going back to 0 at
 * SUMMON_VARIANT_C_FRAME_COUNT. */
int32 data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[SUMMON_VARIANT_C_SLOT_COUNT];

/* ----------------------------------------------------------------
 * fd2_tick_summon_anim_variant_c_5slot_radial @ 0x26E39
 *
 * Phase handler 6 of data_fd2_battle_spell_cast_cinematic_phase_handler_table
 * (no direct caller; fd2_play_spell_cast_sequence and
 * fd2_animate_spell_hit_cinematic call it through the table). Five sprites,
 * one per slot (SUMMON_VARIANT_C_SLOT_COUNT), spread out from a common
 * centre onto a ring, each run a looping animation of
 * SUMMON_VARIANT_C_FRAME_COUNT frames during the hit segment, and close in
 * again.
 *
 * caster_idx    runtime_char index of the caster.
 * sprite_sheet  sprite sheet of the spell effect: the first
 *               SUMMON_VARIANT_C_FRAME_COUNT sprites are the frames of a
 *               slot (the last, 4, is also its resting sprite), sprites
 *               SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE up to
 *               SUMMON_VARIANT_C_EXTRA_END_SPRITE - 1 an extra effect.
 * dst_origin    linear address of the drawing origin in the destination
 *               buffer; a sprite at (x, y) is drawn at
 *               dst_origin + y * dst_pitch + x.
 * dst_pitch     row pitch of the destination buffer.
 * phase         enum spell_cast_phase value; only its low byte is read
 *               (0x26EB4 MOVZX byte).
 *
 * Ring position of slot i, 72 degrees apart, with the radius in
 * data_fd2_battle_summon_anim_variant_c_angle_accumulator (both truncated
 * toward zero):
 *   x = center_x + radius * cos(i * 72 degrees)
 *   y = radius * sin(i * 72 degrees) * SUMMON_RADIAL_Y_AMPLITUDE_SCALE
 *       + SUMMON_RADIAL_Y_OFFSET
 * center_x is 0x1E, or 0x5A when the caster is on TEAM_ENEMY.
 *
 * Layers: in a BACK phase slots 0 and 1 are drawn, in a FRONT phase slots
 * 2..4. For a TEAM_ENEMY caster the BACK phases draw nothing and the FRONT
 * phases draw all the slots.
 *
 *   CAST_PHASE_OPEN_BEGIN : plays sound 2, radius 0, clears the swap latch;
 *     returns 7 (frames of the opening segment).
 *   CAST_PHASE_HIT_BEGIN  : on the first call of a cast only (swap latch),
 *     sets frame counter i to -i (staggered starts), stops the extra
 *     effects and exchanges the x of slots 2 and 4. The y is not exchanged:
 *     slot 2 takes the y of slot 4, but slot 4 gets the radius instead of
 *     the old y of slot 2 (0x26F33-0x26F3A), as in the original. Returns
 *     0xC (frames of the hit segment).
 *   CAST_PHASE_CLOSE_BEGIN: plays sound 3, radius 0x2A; returns 7 (frames
 *     of the closing segment).
 *   the OPEN and CLOSE layers: recompute every ring position and draw
 *     sprite 4 there; afterwards OPEN_FRONT adds 6 to the radius and
 *     CLOSE_FRONT subtracts 6. Return 0.
 *   the HIT layers: draw sprite (frame counter), or sprite 4 while the
 *     counter is negative, displaced by x_offsets and row_offsets
 *     (for a TEAM_ENEMY caster the first three x offsets are negated and
 *     the first three row offsets are 0). The radius variable holds the
 *     sprite index meanwhile. Sprite 1 starts the extra effect of the slot.
 *     HIT_FRONT then draws the running extra effects, plays sound 1 for a
 *     slot whose counter is 0 (slots 0 and 2 through
 *     fd2_play_sfx_with_handle, the others through
 *     fd2_play_sfx_sample_from_bank) and advances every counter, wrapping
 *     at SUMMON_VARIANT_C_FRAME_COUNT. Return 1 when some counter reached 2
 *     in this call (the damage frame, HIT_FRONT only), otherwise 0.
 *   any other value       : returns 0 without touching any state.
 * ---------------------------------------------------------------- */
int fd2_tick_summon_anim_variant_c_5slot_radial(
    uint32 caster_idx, uint32 sprite_sheet,
    uint32 dst_origin, uint32 dst_pitch, uint32 /* enum spell_cast_phase */ phase)
{
    /* 3.14159, not a closer value of pi: the original's single-precision
     * constant is 0x3C8EFA2D (0x26E4E) */
    float radians_per_degree = (float)(3.14159 / 180);
    /* displacement of the sprite in the HIT layers, by sprite index: bytes to
     * the right and rows down (initial values at 0x524F8 and 0x5250C, copied
     * to the frame at 0x26E56-0x26E6E) */
    int32 x_offsets[SUMMON_VARIANT_C_FRAME_COUNT] = { 10, 8, 3, 0, 0 };
    uint8 row_offsets[SUMMON_VARIANT_C_FRAME_COUNT] = { 10, 8, 3, 0, 0 };
    uint8 done = 0;
    uint8 center_x = 0x1E;
    uint8 team;
    int i;

    team = data_fd2_battle_runtime_char_array_ptr[caster_idx].team;
    /* TEAM_ENEMY is 0: here and below the team byte is tested for truth, which
     * gives the original's instructions (0x26E94 TEST AL,AL; 0x27053 and
     * 0x2713A CMP byte,0) */
    if (!team) {
        center_x = 0x5A;
        for (i = 0; i < 3; i++) {
            x_offsets[i] = -x_offsets[i];
            row_offsets[i] = 0;
        }
    }

    if ((uint8)phase == CAST_PHASE_OPEN_BEGIN) {
        fd2_play_sfx_with_handle(
            (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 2, 1);
        data_fd2_battle_summon_anim_variant_c_angle_accumulator = 0;
        data_fd2_battle_summon_anim_variant_c_swap_done_latch = 0;
        return 7;
    }

    if ((uint8)phase == CAST_PHASE_HIT_BEGIN) {
        if (data_fd2_battle_summon_anim_variant_c_swap_done_latch == 0) {
            for (i = 0; i < (int)SUMMON_VARIANT_C_SLOT_COUNT; i++) {
                data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i] = -i;
                data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i] = 0;
            }
            /* i, free after the loop, holds the old x of slot 2 (0x26F13 EBX) */
            i = data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[2];
            data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[2] =
                data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[4];
            data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[4] = i;
            /* slot 4 gets the radius, not the old y of slot 2 (0x26F33) */
            data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[2] =
                data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[4];
            data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[4] =
                data_fd2_battle_summon_anim_variant_c_angle_accumulator;
            data_fd2_battle_summon_anim_variant_c_swap_done_latch = 1;
        }
        return 0xC;
    }

    if ((uint8)phase == CAST_PHASE_CLOSE_BEGIN) {
        fd2_play_sfx_with_handle(
            (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 3, 1);
        data_fd2_battle_summon_anim_variant_c_angle_accumulator = 0x2A;
        return 7;
    }

    if ((uint8)phase == CAST_PHASE_OPEN_BACK || (uint8)phase == CAST_PHASE_OPEN_FRONT
        || (uint8)phase == CAST_PHASE_CLOSE_BACK || (uint8)phase == CAST_PHASE_CLOSE_FRONT) {
        for (i = 0; i < (int)SUMMON_VARIANT_C_SLOT_COUNT; i++) {
            double angle = (float)(i * 72) * radians_per_degree;
            data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i] =
                /* (float), not (double): the latter gives an aligned stack frame,
                 * which the original does not have */
                (int)(cos(angle) * (float)data_fd2_battle_summon_anim_variant_c_angle_accumulator
                      + (float)center_x);
            data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i] =
                (int)(sin(angle) * (float)data_fd2_battle_summon_anim_variant_c_angle_accumulator
                          * SUMMON_RADIAL_Y_AMPLITUDE_SCALE
                      + SUMMON_RADIAL_Y_OFFSET);

            if (team) {     /* not TEAM_ENEMY */
                if ((((uint8)phase == CAST_PHASE_OPEN_BACK
                      || (uint8)phase == CAST_PHASE_CLOSE_BACK) && i < 2)
                    || (((uint8)phase == CAST_PHASE_OPEN_FRONT
                         || (uint8)phase == CAST_PHASE_CLOSE_FRONT) && i > 1)) {
                    fd2_blit_indexed_sprite(
                        sprite_sheet, 4,
                        dst_origin + data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i] * dst_pitch
                            + data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i],
                        dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
                }
            } else if ((uint8)phase == CAST_PHASE_OPEN_FRONT
                       || (uint8)phase == CAST_PHASE_CLOSE_FRONT) {
                fd2_blit_indexed_sprite(
                    sprite_sheet, 4,
                    /* x on the left: the original's additions (0x270CE-0x270DC) */
                    data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i]
                        + (dst_origin + data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i] * dst_pitch),
                    dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }

        if ((uint8)phase == CAST_PHASE_OPEN_FRONT)
            data_fd2_battle_summon_anim_variant_c_angle_accumulator += 6;
        else if ((uint8)phase == CAST_PHASE_CLOSE_FRONT)
            data_fd2_battle_summon_anim_variant_c_angle_accumulator -= 6;
    } else if ((uint8)phase == CAST_PHASE_HIT_BACK || (uint8)phase == CAST_PHASE_HIT_FRONT) {
        for (i = 0; i < (int)SUMMON_VARIANT_C_SLOT_COUNT; i++) {
            /* the radius is no longer needed; it holds the sprite index */
            if (data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i] >= 0)
                data_fd2_battle_summon_anim_variant_c_angle_accumulator =
                    (uint8)data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i];
            else
                data_fd2_battle_summon_anim_variant_c_angle_accumulator = 4;
            if (data_fd2_battle_summon_anim_variant_c_angle_accumulator == 1)
                data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i] =
                    SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE;

            /* The two identical calls are merged by the compiler, as in the
             * original (0x271CB JMP 0x27163). The (int) of the sprite index and
             * the x offset written on the left give the original's instructions
             * (one MOVZX for index and argument, 0x27166; additions
             * 0x2716D-0x27187); the extra effect's index likewise (0x2722D). */
            if (team) {     /* not TEAM_ENEMY */
                if (((uint8)phase == CAST_PHASE_HIT_BACK && i < 2)
                    || ((uint8)phase == CAST_PHASE_HIT_FRONT && i > 1)) {
                    fd2_blit_indexed_sprite(
                        sprite_sheet, (int)data_fd2_battle_summon_anim_variant_c_angle_accumulator,
                        x_offsets[data_fd2_battle_summon_anim_variant_c_angle_accumulator]
                            + (dst_origin
                               + (row_offsets[data_fd2_battle_summon_anim_variant_c_angle_accumulator]
                                  + data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i]) * dst_pitch
                               + data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i]),
                        dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
                }
            } else if ((uint8)phase == CAST_PHASE_HIT_FRONT) {
                fd2_blit_indexed_sprite(
                    sprite_sheet, (int)data_fd2_battle_summon_anim_variant_c_angle_accumulator,
                    x_offsets[data_fd2_battle_summon_anim_variant_c_angle_accumulator]
                        + (dst_origin
                           + (row_offsets[data_fd2_battle_summon_anim_variant_c_angle_accumulator]
                              + data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i]) * dst_pitch
                           + data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i]),
                    dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
            }
        }

        if ((uint8)phase == CAST_PHASE_HIT_FRONT) {
            for (i = 0; i < (int)SUMMON_VARIANT_C_SLOT_COUNT; i++) {
                if (data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i] != 0) {
                    fd2_blit_indexed_sprite(
                        sprite_sheet, (int)data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i],
                        data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[i]
                            + (dst_origin
                               + (data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array[i] - 0x14) * dst_pitch)
                            - 0x3C,
                        dst_pitch, RLE_PALETTE_OP_PASSTHROUGH);
                    data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i]++;
                    if (data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i]
                        == (int)SUMMON_VARIANT_C_EXTRA_END_SPRITE)
                        data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[i] = 0;
                }

                if (data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i] == 0) {
                    if (i == 0 || i == 2)
                        fd2_play_sfx_with_handle(
                            (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
                    else if (i != 5)    /* always true; tested by the original (0x271DF) */
                        fd2_play_sfx_sample_from_bank(
                            (uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr, 1, 1);
                }

                data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i]++;
                if (data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i]
                    == (int)SUMMON_VARIANT_C_FRAME_COUNT)
                    data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i] = 0;
                if (data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array[i] == 2)
                    done = 1;
            }
        }
        return done;
    }

    return 0;
}

/* data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array @ 0x54090
 *
 * Sprite index of the extra effect running on each slot of
 * fd2_tick_summon_anim_variant_c_5slot_radial; 0 = none. Cleared by
 * CAST_PHASE_HIT_BEGIN once per cast. A HIT layer that finds the slot at sprite 1 sets
 * it to SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE (0x27133); every CAST_PHASE_HIT_FRONT call
 * then draws it and adds 1, back to 0 at SUMMON_VARIANT_C_EXTRA_END_SPRITE. */
uint8 data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[SUMMON_VARIANT_C_SLOT_COUNT];

/* data_fd2_battle_summon_anim_variant_c_angle_accumulator @ 0x54095
 *
 * Not an angle: the radius of the ring of fd2_tick_summon_anim_variant_c_5slot_radial,
 * in pixels. CAST_PHASE_OPEN_BEGIN sets it to 0 and every CAST_PHASE_OPEN_FRONT call
 * adds 6; CAST_PHASE_CLOSE_BEGIN sets it to 0x2A and every CAST_PHASE_CLOSE_FRONT call
 * subtracts 6. In the HIT layers it holds the sprite index (0..4) of the slot being
 * drawn instead (0x27120, 0x271B7). */
uint8 data_fd2_battle_summon_anim_variant_c_angle_accumulator;

/* data_fd2_battle_summon_anim_variant_c_swap_done_latch @ 0x54096
 *
 * 1 = CAST_PHASE_HIT_BEGIN of fd2_tick_summon_anim_variant_c_5slot_radial has done its
 * setup in this cast (seeding the counters, rearranging the slots 2 and 4). That phase
 * is called once per target, so without the latch every further target would repeat
 * the setup (0x26EEC). Cleared by CAST_PHASE_OPEN_BEGIN. */
uint8 data_fd2_battle_summon_anim_variant_c_swap_done_latch;

/* data_fd2_battle_summon_minor_anim_state5_frame_counter @ 0x540FA
 *
 * Frame counter of the hit segment of fd2_tick_summon_spell_minor_animation_state.
 * CAST_PHASE_OPEN_BEGIN sets it to 1 and every CAST_PHASE_HIT_FRONT call adds 1; it is
 * not reset between targets. The sprite drawn in front is counter / 2, the counts 6
 * and 0x24 start a sound, and the call reports a damage frame while the advanced
 * counter is 0x11..0x2B (0x276D2-0x276E3). */
uint8 data_fd2_battle_summon_minor_anim_state5_frame_counter;

/* data_fd2_battle_summon_minor_anim_alternating_blit_toggle @ 0x540FB
 *
 * Makes sprite 0 blink in the opening and closing segments of
 * fd2_tick_summon_spell_minor_animation_state: 0 = this call draws it, 1 = it does
 * not. Cleared by CAST_PHASE_OPEN_BEGIN, flipped by every CAST_PHASE_OPEN_BACK and
 * CAST_PHASE_CLOSE_BACK call (0x2763E). */
uint8 data_fd2_battle_summon_minor_anim_alternating_blit_toggle;

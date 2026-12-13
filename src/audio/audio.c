/*
 * audio.c — BGM / SFX management.
 */

#include <stdlib.h>
#include <string.h>

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_set_bgm_track_with_fade @ 0x25977
 *
 * Change the background music to FDMUS.DAT resource track_id, played
 * loop_count times (passed to AIL_set_sequence_loop_count as it is).
 *
 * Nothing happens when track_id equals the track set last,
 * data_fd2_audio_bgm_last_set_track_id. That variable is a byte, so
 * BGM_TRACK_STOP is remembered as 0xFF and never equals the 32-bit
 * argument again: every call with BGM_TRACK_STOP runs.
 *
 * BGM_TRACK_STOP fades the current sequence out over 4000 ms and
 * returns. Any other track does nothing more when no music driver is
 * present (data_fd2_audio_bgm_driver_available_flag is 0); otherwise
 * the current sequence is stopped if one was loaded, the track is
 * loaded in its place, locked in memory (VMM_lock), and started. Its
 * volume depends on data_fd2_audio_bgm_enabled_flag:
 *
 *   music off                           volume 0 at once
 *   BGM_TRACK_PROMOTION, BGM_TRACK_REVIVE
 *                                       BGM_VOLUME_FULL at once
 *   any other track                     volume 0 at once, then a fade
 *                                       to BGM_VOLUME_FULL over 2000 ms
 * ---------------------------------------------------------------- */
void fd2_set_bgm_track_with_fade(uint32 /* enum bgm_track */ track_id,
                                  uint32 loop_count)
{
    if (data_fd2_audio_bgm_last_set_track_id == track_id)
        return;

    data_fd2_audio_bgm_last_set_track_id = (uint8)track_id;

    if (track_id == (uint32)BGM_TRACK_STOP) {
        AIL_set_sequence_volume(
            data_fd2_audio_bgm_sequence_handle, 0, 4000);
        return;
    }

    if (data_fd2_audio_bgm_driver_available_flag == 0) return;

    if (data_fd2_audio_bgm_sequence_data_buf_ptr != 0) {
        AIL_stop_sequence(
            data_fd2_audio_bgm_sequence_handle);
    }

    /* The original tests for BGM_TRACK_STOP a second time here
     * (0x259E0); it cannot be true any more. */
    if (track_id != (uint32)BGM_TRACK_STOP) {
        data_fd2_audio_bgm_sequence_data_buf_ptr =
            (uint8 *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdmus_dat,
                (uint32)data_fd2_audio_bgm_sequence_data_buf_ptr,
                track_id);
        VMM_lock(
            data_fd2_audio_bgm_sequence_data_buf_ptr,
            data_fd2_resource_last_loaded_resource_size);
        AIL_init_sequence(
            data_fd2_audio_bgm_sequence_handle,
            (uint32)data_fd2_audio_bgm_sequence_data_buf_ptr, 0);
        AIL_start_sequence(
            data_fd2_audio_bgm_sequence_handle);

        if (data_fd2_audio_bgm_enabled_flag) {
            if (track_id != BGM_TRACK_PROMOTION && track_id != BGM_TRACK_REVIVE) {
                AIL_set_sequence_volume(
                    data_fd2_audio_bgm_sequence_handle, 0, 0);
                AIL_set_sequence_volume(
                    data_fd2_audio_bgm_sequence_handle,
                    BGM_VOLUME_FULL, 2000);
            } else {
                AIL_set_sequence_volume(
                    data_fd2_audio_bgm_sequence_handle, BGM_VOLUME_FULL, 0);
            }
        } else {
            AIL_set_sequence_volume(
                data_fd2_audio_bgm_sequence_handle, 0, 0);
        }

        AIL_set_sequence_loop_count(
            data_fd2_audio_bgm_sequence_handle, loop_count);
    }
}

/* ----------------------------------------------------------------
 * fd2_load_status_effect_sfx @ 0x1D4CB (5 callers, 6 call sites)
 *
 * Loads the spell-effect SFX bank (FDOTHER.DAT resource
 * FDOTHER_SPELL_SFX_BANK) and keeps it in
 * data_fd2_audio_status_effect_sfx_handle_ptr, the bank the spell
 * animations pass to fd2_play_sfx_with_handle;
 * fd2_stop_and_free_status_effect_sfx frees it again.
 *
 * Callers: fd2_spell_selection_menu_main, fd2_apply_use_effect_dispatch,
 * fd2_execute_ai_offensive_spell, fd2_cast_screen_wide_spell_with_fade
 * (twice) and fd2_execute_summon_spell_cast.
 *
 * The pointer is cleared to 0 before the call and then overwritten with
 * the loader's result; nothing reads the 0 in between (0x1D4D5,
 * 0x1D4F0), but the store is kept because the original has it. The old
 * buffer argument is a literal 0, not the pointer's current value, so a
 * bank still loaded is not freed by this call: callers that load twice
 * without freeing leave the first buffer allocated (0x1D4E1). A failed
 * load ends the program inside fd2_load_dat_resource.
 *
 * No parameters. The original leaves the loaded pointer in EAX, but no
 * caller reads it, so the rebuild returns void.
 * ---------------------------------------------------------------- */
void fd2_load_status_effect_sfx(void)
{
    data_fd2_audio_status_effect_sfx_handle_ptr = 0;
    data_fd2_audio_status_effect_sfx_handle_ptr =
        (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            0, FDOTHER_SPELL_SFX_BANK);
}

/* ----------------------------------------------------------------
 * fd2_stop_and_free_status_effect_sfx @ 0x1d4f6 (5 callers)
 *
 * Teardown counterpart to fd2_load_status_effect_sfx: stop SFX
 * sample slot 0 and free the bank held in
 * data_fd2_audio_status_effect_sfx_handle_ptr. Callers: the spell
 * selection menu, the use-effect dispatcher, the AI offensive spell,
 * the summon cast, and fd2_chapter_25_init (which loaded its
 * earthquake bank into the same pointer).
 *
 * Nothing is played: sfx_id SFX_STOP makes fd2_play_sfx_with_handle
 * stop slot 0 and return (0x25AD5), so the loop count 1 is never
 * read. The pointer is left holding the freed address; the next load
 * clears and overwrites it.
 *
 * No parameters, no return value. In the original the free() tail is
 * a JMP from 0x1D518 into fd2_maybe_free_speed_mode_sfx_bank's
 * `CALL free; ADD ESP,4; RET` at 0x1A80A (shared epilogue merged by
 * the compiler; that function lives in another file here, so the
 * rebuild keeps its own epilogue).
 * ---------------------------------------------------------------- */
void fd2_stop_and_free_status_effect_sfx(void)
{
    fd2_play_sfx_with_handle(
        (uint32)data_fd2_audio_status_effect_sfx_handle_ptr, SFX_STOP, 1);
    free((void *)data_fd2_audio_status_effect_sfx_handle_ptr);
}

/* ----------------------------------------------------------------
 * fd2_play_sfx_with_handle @ 0x25a96
 *
 * One-shot SFX player on sample slot 0
 * (data_fd2_audio_sfx_sample_handle_0). Plays sample sfx_id of the SFX
 * bank at sfx_table_base loop_count times, cutting off whatever slot 0
 * was playing. Used for menu cursor moves, confirmations, footsteps,
 * spell impacts and the other one-shot sounds; the common bank's
 * indices are enum common_sfx, other banks' indices stay numeric.
 *
 * Plays nothing when the SFX driver is unavailable, when SFX are
 * switched off, or while
 * data_fd2_battle_scripted_cinematic_mode_or_terrain_idx is nonzero.
 * Otherwise it always stops slot 0 first; sfx_id == SFX_STOP returns
 * right after the stop.
 *
 * From byte 6 on, an SFX bank holds a table of dword byte offsets from
 * the bank start: sample i runs from offset[i] up to offset[i + 1].
 * The index is not range-checked.
 *
 * Written to match the binary's instructions: the two byte flags are
 * tested with `if (!flag)` (CMP byte [mem],0 at 0x25AA4, 0x25AB1);
 * the sample address and length are computed before AIL_init_sample
 * (0x25AE7-0x25AFA keeps both in frame slots and pushes them after
 * the call); and offset[i] is read once for the address and once more
 * into sample_offset for the length (0x25AEB, 0x25AF2-0x25AF8).
 * ---------------------------------------------------------------- */
void fd2_play_sfx_with_handle(uint32 sfx_table_base, int sfx_id,
                              int loop_count)
{
    uint32 entry;
    uint32 sample_offset;
    uint32 sample_address;
    uint32 sample_length;

    if (!data_fd2_audio_sfx_driver_available_flag) return;
    if (!data_fd2_audio_sfx_enabled_flag) return;
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) return;

    AIL_stop_sample(data_fd2_audio_sfx_sample_handle_0);
    if (sfx_id == SFX_STOP) return;

    entry = sfx_table_base + (uint32)sfx_id * 4;
    sample_address = sfx_table_base + *(uint32 *)(entry + 6);
    sample_offset = *(uint32 *)(entry + 6);
    sample_length = *(uint32 *)(entry + 10) - sample_offset;

    AIL_init_sample(data_fd2_audio_sfx_sample_handle_0);
    AIL_set_sample_address(data_fd2_audio_sfx_sample_handle_0,
                           sample_address, sample_length);
    AIL_set_sample_loop_count(data_fd2_audio_sfx_sample_handle_0,
                              loop_count);
    AIL_start_sample(data_fd2_audio_sfx_sample_handle_0);
}

/* ----------------------------------------------------------------
 * fd2_play_sfx_sample_from_bank @ 0x25b45 (11 callers)
 *
 * Play one sample of an SFX bank on the second AIL (Miles Sound System)
 * sample slot, data_fd2_audio_sfx_sample_handle_1. It is the twin of
 * fd2_play_sfx_with_handle, which drives slot 0; having two slots lets a
 * sound on this slot play without cutting off one on the other. Callers:
 * the summon-spell animations (fd2_tick_summon_spell_main_animation_state,
 * fd2_tick_summon_spell_minor_animation_state, the four
 * fd2_tick_summon_anim_variant_* functions, fd2_execute_summon_spell_cast),
 * fd2_enemy_turn_action_dispatcher and fd2_handle_tile_event_interaction
 * (both play COMMON_SFX_TREASURE when a unit takes a tile-event treasure),
 * fd2_run_recruitment_or_branch_screen and the title
 * screen (fd2_title_attract_and_main_menu).
 *
 * bank_ptr   -- address of an SFX bank loaded in memory. From bank + 6 it
 *               holds a table of 4-byte offsets from the bank start:
 *               sample i spans [bank + offset[i], bank + offset[i + 1]).
 * sfx_id     -- sample index into that table, or SFX_STOP to only stop
 *               the slot. Its meaning depends on the bank (enum common_sfx
 *               for the common bank).
 * loop_count -- passed unchanged to AIL_set_sample_loop_count.
 *
 * Nothing happens unless the SFX driver is available, SFX are enabled in
 * the settings and data_fd2_battle_scripted_cinematic_mode_or_terrain_idx
 * is 0. Otherwise the slot is always stopped first; for a real index the
 * slot is then re-initialised with the sample's address and length, the
 * loop count is set and playback starts.
 * ---------------------------------------------------------------- */
void fd2_play_sfx_sample_from_bank(uint32 bank_ptr, uint32 sfx_id,
                                   uint32 loop_count)
{
    uint32 entry;
    uint32 sample_addr;
    uint32 sample_offset;
    uint32 sample_len;

    /* `if (!flag)` keeps the byte compare CMP byte [mem],0 of 0x25B53 and
     * 0x25B60; `flag == 0` would load the byte with MOVZX first. */
    if (!data_fd2_audio_sfx_driver_available_flag) return;
    if (!data_fd2_audio_sfx_enabled_flag) return;
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) return;

    AIL_stop_sample(data_fd2_audio_sfx_sample_handle_1);
    if (sfx_id == (uint32)SFX_STOP) return;

    /* Address and length are both computed before AIL_init_sample, and the
     * start offset is read twice: once into the address (0x25B9A) and once
     * into sample_offset for the length (0x25BA1-0x25BA7). */
    entry = bank_ptr + sfx_id * 4;
    sample_addr = bank_ptr + *(uint32 *)(entry + 6);
    sample_offset = *(uint32 *)(entry + 6);
    sample_len = *(uint32 *)(entry + 10) - sample_offset;

    AIL_init_sample(data_fd2_audio_sfx_sample_handle_1);
    AIL_set_sample_address(data_fd2_audio_sfx_sample_handle_1,
                           sample_addr, sample_len);
    AIL_set_sample_loop_count(data_fd2_audio_sfx_sample_handle_1,
                              loop_count);
    AIL_start_sample(data_fd2_audio_sfx_sample_handle_1);
}

/* ----------------------------------------------------------------
 * fd2_load_figani_sfx_bank @ 0x2BC9A
 *
 * Load the SFX bank of a FIGANI.DAT pose sheet. The sheet's
 * sfx_bank_id (1-based, 0 = no bank) is translated through the local
 * array fdother_index into an FDOTHER.DAT resource index
 * (FDOTHER_FIGANI_SFX_BANK_1..6), and that resource is loaded into a
 * fresh heap buffer.
 * Returns the buffer, or 0 when pose_sheet is NULL or its sfx_bank_id
 * is 0. The caller stores the result in
 * data_fd2_audio_figani_sfx_bank_buf_ptr (or the defender-side
 * data_fd2_audio_figani_sfx_bank_defender_buf_ptr), plays the per-frame
 * sounds from it and frees it after the cinematic.
 *
 * The initial value of fdother_index is the 6 bytes at 0x525D6, copied
 * into the frame on entry (MOVSD + MOVSW at 0x2BCB6-0x2BCB7; the array
 * occupies 8 bytes of the frame). The index has no bound check:
 * sfx_bank_id 7 or 8 reads the two unwritten frame bytes after the array,
 * larger ids read the stack beyond it.
 *
 * Args (cdecl, 1x on stack; the caller pops it):
 *   pose_sheet -- FIGANI.DAT pose sheet, or NULL
 *
 * Callers: fd2_execute_special_attack_skill (0x27A24),
 *   fd2_play_figani_char_intro_animation (0x288CF),
 *   fd2_play_full_combat_cinematic (0x28E42 attacker, 0x28E53 defender).
 * ---------------------------------------------------------------- */
uint8 *fd2_load_figani_sfx_bank(anim_sheet *pose_sheet)
{
    /* Declared first with its initial value: the original clears EDX
     * before the array copy (0x2BCAD). */
    uint8 *sfx_bank = 0;
    uint8  fdother_index[6] = {
        FDOTHER_FIGANI_SFX_BANK_1, FDOTHER_FIGANI_SFX_BANK_2,
        FDOTHER_FIGANI_SFX_BANK_3, FDOTHER_FIGANI_SFX_BANK_4,
        FDOTHER_FIGANI_SFX_BANK_5, FDOTHER_FIGANI_SFX_BANK_6
    };

    /* sfx_bank_id tested without "!= 0": CMP byte ptr [EAX+0x4],0
     * (0x2BCBD). */
    if (pose_sheet != 0 && pose_sheet->sfx_bank_id) {
        sfx_bank = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat, 0,
            fdother_index[pose_sheet->sfx_bank_id - 1]);
    }
    return sfx_bank;
}

/* ----------------------------------------------------------------
 * Audio module data
 * ---------------------------------------------------------------- */

/* data_fd2_audio_bgm_last_set_track_id @ 0x51A11
 *
 * Cache of the most recently requested BGM track id, used by
 * fd2_set_bgm_track_with_fade to skip reloading a track that is
 * already playing. Read via MOVZX byte and written via MOV AL
 * (unsigned 8-bit). Static initial value 0xFF marks "no track set
 * yet": it zero-extends to 0x000000FF, so it never matches the
 * 0xFFFFFFFF fade-out/stop request. */
uint8 data_fd2_audio_bgm_last_set_track_id = 0xFF;

/* data_fd2_audio_status_effect_sfx_handle_ptr @ 0x53B13
 *
 * Runtime-loaded pointer to the status-effect / spell SFX sample bank
 * (an FDOTHER.DAT entry buffer). Zero in the image; first use is a
 * write. fd2_load_status_effect_sfx and fd2_chapter_25_init clear it to
 * 0 then store the fd2_load_dat_resource() return pointer; many spell /
 * battle SFX readers pass it as the sample-bank base to
 * fd2_play_sfx_with_handle, and fd2_stop_and_free_status_effect_sfx
 * free()s it. Accessed as a single 32-bit value (MOV dword ptr). */
uint8 *data_fd2_audio_status_effect_sfx_handle_ptr;

/* data_fd2_audio_bgm_sequence_data_buf_ptr @ 0x53EE0
 *
 * Runtime-loaded pointer to the current BGM sequence (an FDMUS.DAT
 * entry buffer) used by fd2_set_bgm_track_with_fade. Zero in the image;
 * the first access is a NULL test (skip AIL_stop_sequence on the very
 * first track), then it is overwritten by the fd2_load_dat_resource()
 * return pointer and passed to VMM_lock / AIL_init_sequence.
 * Accessed as a single 32-bit value (CMP/PUSH/MOV dword ptr [0x53EE0]). */
uint8 *data_fd2_audio_bgm_sequence_data_buf_ptr;

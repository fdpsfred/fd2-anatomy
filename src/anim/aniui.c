/*
 * aniui.c — UI animations: money / tutorial / shop-scroll / party-add / misc
 */

#include "fd2.h"
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

/* ----------------------------------------------------------------
 * fd2_tick_walk_step_footstep_sfx @ 0x2C9EC
 *
 * Plays the footstep sound of a walking unit on every <period>-th call
 * and advances the footstep cadence counter. Called once per frame of a
 * walk step by the four walk-step handlers (fd2_walk_step_down / _left /
 * _up / _right) and by fd2_cutscene_event_trigger for the first unit of
 * a scripted walk group.
 *
 * walking_char_idx is the unit's index in the runtime_char array. The
 * period and the sound effect (an index into the common sound bank
 * data_fd2_audio_fdother_sfx_bank_buf_ptr) are chosen as follows:
 *   - flying unit (fd2_check_char_is_flying != 0): period
 *     FOOTSTEP_SFX_PERIOD_FLYING (6), COMMON_SFX_FOOTSTEP_FLYING;
 *   - otherwise by the cadence class (enum footstep_cadence_class) of
 *     the unit's job, cadence_class_by_job[job_id - 1]:
 *       class 0     -> FOOTSTEP_SFX_PERIOD_CLASS_0 (6), COMMON_SFX_FOOTSTEP;
 *       class 1     -> FOOTSTEP_SFX_PERIOD_CLASS_1 (4), COMMON_SFX_FOOTSTEP;
 *       other (2/3) -> FOOTSTEP_SFX_PERIOD_OTHER (9), COMMON_SFX_FOOTSTEP_SLOW.
 * The sound plays once when data_fd2_audio_walk_step_sfx_cadence_counter
 * (a uint8 that wraps at 256 and is touched only here) is a multiple of
 * the period; the counter is then incremented whether or not it played.
 *
 * cadence_class_by_job holds one class per job id 1..0x1D; its 29-byte
 * initializer sits at 0x52618 and is copied onto the stack on entry
 * (0x2C9FB-0x2CA09). A job_id of 0 would read the byte just below the
 * array; no unit holds that job.
 * ---------------------------------------------------------------- */
void fd2_tick_walk_step_footstep_sfx(uint32 walking_char_idx)
{
    uint8 cadence_class_by_job[29] = {
        1, 1, 2, 1, 0, 0, 1, 1, 1, 1, 2, 1, 0, 0, 3, 1,
        1, 1, 3, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1
    };
    int cadence_class;
    int period;

    /* Each branch tests the counter against its own period: the original
     * divides in every branch with a signed IDIV by the period kept in a
     * stack local (0x2CA21-0x2CA2E, 0x2CA6C-0x2CA79, 0x2CAA4-0x2CAB1);
     * the compiler merges the identical play calls (0x2CABD). */
    if (fd2_check_char_is_flying(walking_char_idx) != 0) {
        period = FOOTSTEP_SFX_PERIOD_FLYING;
        if (data_fd2_audio_walk_step_sfx_cadence_counter % period == 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                     COMMON_SFX_FOOTSTEP_FLYING, 1);
        }
    } else {
        cadence_class = cadence_class_by_job[
            data_fd2_battle_runtime_char_array_ptr[walking_char_idx].job_id - 1];
        if (cadence_class == FOOTSTEP_CADENCE_CLASS_0) {
            period = FOOTSTEP_SFX_PERIOD_CLASS_0;
            if (data_fd2_audio_walk_step_sfx_cadence_counter % period == 0) {
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                         COMMON_SFX_FOOTSTEP, 1);
            }
        } else if (cadence_class == FOOTSTEP_CADENCE_CLASS_1) {
            period = FOOTSTEP_SFX_PERIOD_CLASS_1;
            if (data_fd2_audio_walk_step_sfx_cadence_counter % period == 0) {
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                         COMMON_SFX_FOOTSTEP, 1);
            }
        } else {
            period = FOOTSTEP_SFX_PERIOD_OTHER;
            if (data_fd2_audio_walk_step_sfx_cadence_counter % period == 0) {
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr,
                                         COMMON_SFX_FOOTSTEP_SLOW, 1);
            }
        }
    }
    data_fd2_audio_walk_step_sfx_cadence_counter++;
}

/* ----------------------------------------------------------------
 * fd2_animate_screen_shake @ 0x24B4D (3 callers)
 *
 * Animates a screen-shake effect for num_frames frames by alternating
 * the blit source row (a 1-row vertical jitter).
 *
 * Snapshots the current battle scene once into the render workspace
 * (large_game_state_buffer + 0x8088) via a mode-9 tile-map composite,
 * then runs the finalizer composite, then loops num_frames times:
 * each frame blits the visible 312x192 region to the mode13h primary
 * at 0xA0504 from either the workspace base (even iterations) or one
 * row (0x1C8 bytes) further down (odd iterations), giving a perceived
 * up/down jitter, with a ~20ms delay() per frame.
 *
 * Used after big spells (earthquake / boss attacks) and chapter event
 * cinematics (earthquake intros).
 *
 * Callers:
 *   fd2_chapter_23_end  — chapter 23 ending shake
 *   fd2_chapter_25_init — chapter 25 init earthquake sfx + shake chain
 *   fd2_chapter_29_end  — chapter 29 climax shake
 *
 * Args (cdecl):
 *   num_frames — number of jitter frames to play
 * ---------------------------------------------------------------- */
void fd2_animate_screen_shake(uint32 num_frames)
{
    uint32 i;

    fd2_composite_battle_tile_map(
        (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
        WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS + 1,
        data_fd2_battle_view_window_origin_x,
        data_fd2_battle_view_window_origin_y);
    fd2_composite_battle_frame(0);

    for (i = 0; (int32)i < (int32)num_frames; i++) {
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET +
                (i & 1) * WORK_AREA_PITCH,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
        delay(0x14);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_money_increment @ 0x2D3FF (1 caller)
 *
 * Animated INCREMENT of the party gold counter
 * (data_fd2_shared_party_total_gold @ 0x53BF3) by delta with a
 * rolling-digit slot-machine visual. Mirror of
 * fd2_animate_money_decrement @ 0x2D516.
 *
 * Snapshots the 8 current decimal digits, applies delta to the gold
 * total immediately, snapshots the 8 target digits, then per outer
 * iteration diffs the two: each mismatching digit position is flagged
 * (anim_state=1) and animated through a 9-frame roll. On each frame
 * the per-digit blit primitive draws sprite (cur_digit*9 + anim_state)
 * at slot offset 0xA7A90 + pos*6, advancing anim_state; when a digit's
 * roll completes (anim_state hits 10) its cur_digit advances by one
 * (wrapping 10->0). Carries to higher positions are resolved on the
 * next outer re-diff. Loops until current digits equal target digits.
 *
 * Cadence: 9 rolling frames per advance step, 10ms delay()
 * per frame.
 *
 * Caller:
 *   fd2_run_sell_item_menu — credit gold from item sale.
 *
 * Args (cdecl):
 *   delta — amount of gold to add.
 * ---------------------------------------------------------------- */
void fd2_animate_money_increment(uint32 delta)
{
    uint8 new_digits[20];
    uint8 cur_digits[20];
    uint8 anim_state[20];
    uint8 all_match;
    uint32 screen_pos;
    uint32 anim_phase;
    uint32 digit_iter;
    int32 iter;
    int32 i;

    sprintf((char *)cur_digits, "%0.8d", data_fd2_shared_party_total_gold);
    for (iter = 0; iter < (int)GOLD_DISPLAY_DIGITS; iter++) {
        cur_digits[iter] = cur_digits[iter] - '0';
    }

    data_fd2_shared_party_total_gold = data_fd2_shared_party_total_gold + delta;

    sprintf((char *)new_digits, "%0.8d", data_fd2_shared_party_total_gold);
    for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {
        new_digits[i] = new_digits[i] - '0';
    }

    do {
        all_match = 1;
        for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {
            if (cur_digits[i] == new_digits[i]) {
                anim_state[i] = 0;
            } else {
                anim_state[i] = 1;
                all_match = 0;
            }
        }

        if (!all_match) {
            for (i = 0; i < (int)MONEY_DIGIT_HEIGHT; i++) {
                for (digit_iter = 0; (int32)digit_iter < (int)GOLD_DISPLAY_DIGITS; digit_iter++) {
                    anim_phase = (uint32)anim_state[digit_iter];
                    if (anim_phase != 0) {
                        screen_pos = digit_iter * 6 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98);
                        fd2_blit_money_digit_sprite(screen_pos, SCREEN_PITCH,
                            (uint32)cur_digits[digit_iter] * 9 + anim_phase);
                        anim_state[digit_iter] = anim_state[digit_iter] + 1;
                        if (anim_state[digit_iter] == MONEY_DIGIT_HEIGHT + 1) {
                            cur_digits[digit_iter] = cur_digits[digit_iter] + 1;
                            if (cur_digits[digit_iter] == 10) {
                                cur_digits[digit_iter] = 0;
                            }
                        }
                    }
                }
                delay(10);
            }
        }
    } while (!all_match);
}

/* ----------------------------------------------------------------
 * fd2_animate_money_decrement @ 0x2D516 (2 callers)
 *
 * Animated DECREMENT of the party gold counter
 * (data_fd2_shared_party_total_gold @ 0x53BF3) by delta with a
 * rolling-digit visual. Inverse of fd2_animate_money_increment @
 * 0x2D3FF — counts each mismatching digit DOWN with borrow from
 * 0 -> 9.
 *
 * Snapshots the 8 current decimal digits, subtracts delta from the
 * gold total immediately, snapshots the 8 target digits, then per
 * outer iteration diffs the two. Each mismatching digit position is
 * flagged (anim_state=9) and pre-decremented in the diff loop itself
 * (with a 0xFF -> 9 borrow), so the inner 9-frame roll renders the
 * descending sprite index (anim_state + cur_digit*9 - 1) while
 * anim_state counts 9..1 down to 0. Borrows to higher positions are
 * resolved on the next outer re-diff. Loops until current digits
 * equal target digits.
 *
 * Cadence: 9 rolling frames per advance step, 10ms delay()
 * per frame.
 *
 * Callers:
 *   fd2_run_buy_item_menu     — debit gold on shop purchase.
 *   fd2_run_revive_menu_main  — debit gold on revive payment.
 *
 * Args (cdecl):
 *   delta — amount of gold to subtract.
 * ---------------------------------------------------------------- */
void fd2_animate_money_decrement(uint32 delta)
{
    uint8 new_digits[20];
    uint8 anim_state[20];
    uint8 cur_digits[20];
    uint8 all_match;
    uint32 screen_pos;
    uint32 sprite_idx;
    uint32 digit_iter;
    int32 iter;
    int32 i;

    sprintf((char *)cur_digits, "%0.8d", data_fd2_shared_party_total_gold);
    for (iter = 0; iter < (int)GOLD_DISPLAY_DIGITS; iter++) {
        cur_digits[iter] = cur_digits[iter] - '0';
    }

    data_fd2_shared_party_total_gold = data_fd2_shared_party_total_gold - delta;

    sprintf((char *)new_digits, "%0.8d", data_fd2_shared_party_total_gold);
    for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {
        new_digits[i] = new_digits[i] - '0';
    }

    do {
        all_match = 1;
        for (i = 0; i < (int)GOLD_DISPLAY_DIGITS; i++) {
            if (cur_digits[i] == new_digits[i]) {
                anim_state[i] = 0;
            } else {
                anim_state[i] = MONEY_DIGIT_HEIGHT;
                all_match = 0;
                cur_digits[i] = cur_digits[i] - 1;
                if (cur_digits[i] == 0xFF) {
                    cur_digits[i] = 9;
                }
            }
        }

        if (!all_match) {
            for (i = 0; i < (int)MONEY_DIGIT_HEIGHT; i++) {
                for (digit_iter = 0; (int32)digit_iter < (int)GOLD_DISPLAY_DIGITS; digit_iter++) {
                    if (anim_state[digit_iter] != 0) {
                        sprite_idx = ((uint32)anim_state[digit_iter] +
                            (uint32)cur_digits[digit_iter] * 9) - 1;
                        screen_pos = digit_iter * 6 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98);
                        fd2_blit_money_digit_sprite(screen_pos, SCREEN_PITCH, sprite_idx);
                        anim_state[digit_iter] = anim_state[digit_iter] - 1;
                    }
                }
                delay(10);
            }
        }
    } while (!all_match);
}

/* ----------------------------------------------------------------
 * fd2_animate_chapter_intro_dialog_wings @ 0x2D669 (3 callers)
 *
 * 4-frame "speech-bubble wing" deploy/retract animation for the
 * chapter-intro dialog panel. Used by all three chapter-intro menu
 * types (main / typeB / typeC) when opening or closing the panel.
 * NOTE: the "tutorial" framing in the name is a misnomer -- this drives
 * the chapter-intro shop/menu dialog panel, not any tutorial.
 * Rename candidate: fd2_animate_chapter_intro_dialog_wings.
 *
 * Setup: backs up the current mode13h framebuffer (0xA0000, 64000 B)
 * into a malloc'd scratch, paints a 20-row dark band (palette 0x4A,
 * 104 px wide at x=0xC9, rows y=0xA9..0xBC) into that backup, then
 * seeds the working composite buffer with the banded backup.
 *
 * Per-frame loop (frame = 0..3): restores the banded backdrop into the
 * working buffer, then for each of the 4 corners blits the corner
 * sprite into the buffer at base + corner_offs[corner]/divisor + 0xD430.
 * The divisor scales each corner's signed offset, so a larger divisor
 * pulls the wings closer to the center (0xD430). open_or_close picks the
 * ramp direction:
 *   open_or_close == 0  -> OPEN/deploy:  divisor 4,3,2,1 over the frames,
 *                          so the offsets grow 1/4 -> full and the wings
 *                          spread OUT from center. Matches the menu-open
 *                          call site, which passes 0.
 *   open_or_close != 0  -> CLOSE/retract: divisor 1,2,3,4 over the frames,
 *                          so the offsets shrink full -> 1/4 and the wings
 *                          converge IN toward center. Matches the menu-
 *                          close call site, which passes 1.
 * Each frame is then committed to 0xA0000. corner_offs is the 4-entry
 * signed offset table @ 0x526DA (-39,-13,13,39); the per-corner divide is
 * signed (truncates toward 0).
 *
 * Cleanup: OPEN (param 0) leaves the band+wings on screen; CLOSE (param
 * non-zero) repaints the band-only backdrop to 0xA0000 (erasing the
 * wings). The scratch is freed.
 *
 * The sprite source is atlas-indexed exactly like the sibling
 * fd2_wait_input_with_chapter_dialog_blink corner blit: atlas base +
 * *(int *)(atlas + 6 + (corner*2+3)*4).
 *
 * Callers: fd2_run_chapter_intro_menu_main, _typeB, _typeC.
 *
 * Cdecl, 1 stack param (open_or_close); void return. The binary's
 * __CHK(0x34) stack-probe prologue is compiler-generated and omitted
 * here. The memmove traffic to/from 0xA0000 hits the VGA aperture
 * (real VGA RAM under DOS/4GW).
 * ---------------------------------------------------------------- */
void fd2_animate_chapter_intro_dialog_wings(uint32 open_or_close)
{
    int32 corner_offs[4];
    void *dst;
    int32 row;
    int32 divisor;
    uint32 corner_iter;
    uint32 frame;

    corner_offs[0] = data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[0];
    corner_offs[1] = data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[1];
    corner_offs[2] = data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[2];
    corner_offs[3] = data_fd2_ui_chapter_intro_dialog_corner_offset_table_a[3];

    dst = malloc(SCREEN_SIZE);
    memmove(dst, (void *)SCREEN_BASE, SCREEN_SIZE);
    for (row = 0; row < (int)CHAPTER_INTRO_WING_BAND_HEIGHT; row++) {
        memset((void *)((int32)dst + (row + CHAPTER_INTRO_WING_BAND_TOP) * 0x140 + CHAPTER_INTRO_WING_BAND_LEFT),
               CHAPTER_INTRO_WING_BAND_COLOR, CHAPTER_INTRO_WING_BAND_WIDTH);
    }
    memmove((void *)data_fd2_graphics_work_area_ptr, dst, SCREEN_SIZE);

    for (frame = 0; (int32)frame < 4; frame++) {
        memmove((void *)data_fd2_graphics_work_area_ptr, dst, SCREEN_SIZE);
        for (corner_iter = 0; (int32)corner_iter < 4; corner_iter++) {
            divisor = (open_or_close != 0) ? (int32)(frame + 1)
                                           : (int32)(4 - frame);
            fd2_blit_sprite_with_stride_setup(
                (uint32)data_fd2_graphics_work_area_ptr
                    + corner_offs[corner_iter] / divisor + PIXEL_ADDR(0, SCREEN_PITCH, 240, 169),
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                    + *(int32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                                 + 6 + (corner_iter * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST) * 4),
                SCREEN_PITCH);
        }
        memmove((void *)SCREEN_BASE,
                (void *)data_fd2_graphics_work_area_ptr, SCREEN_SIZE);
    }

    if (open_or_close != 0) {
        memmove((void *)SCREEN_BASE, dst, SCREEN_SIZE);
    }
    free(dst);
}

/* ----------------------------------------------------------------
 * fd2_animate_scroll_up_in_shop_dialog @ 0x2E19B (5 callers)
 *
 * Scroll the contents of the town menu list scroll area (see
 * enum menu_list_scroll_geometry) up by 26 screen rows, drawing straight
 * into the VGA screen. The callers call it after moving the list's scroll
 * offset forward, when the cursor goes past the last visible cell.
 *
 * Three staged shifts move the area up by MENU_LIST_SCROLL_STEP_ROWS rows
 * each: every row below the top MENU_LIST_SCROLL_STEP_ROWS is copied up
 * one step, top row first, the bottom rows uncovered by the shift are
 * filled with MENU_LIST_SCROLL_BG_COLOR, and delay(10) paces the steps.
 * A final shift of MENU_LIST_SCROLL_LAST_STEP_ROWS rows does the same
 * without the delay, for a total of 3 * 6 + 8 = 26 rows.
 *
 * Callers (call sites):
 *   fd2_shop_menu_input_loop @ 0x2DFCF
 *   fd2_party_roster_single_select_loop @ 0x2E7E5
 *   fd2_party_roster_class_select_loop @ 0x2EA08
 *   fd2_revive_member_select_loop @ 0x30D94
 *   fd2_promote_member_select_loop @ 0x31356
 *
 * Counterpart: fd2_animate_scroll_down_in_shop_dialog.
 * ---------------------------------------------------------------- */
void fd2_animate_scroll_up_in_shop_dialog(void)
{
    int row;
    int step;

    for (step = 0; step < 3; step++) {
        for (row = 0; row < (int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS); row++) {
            memmove((void *)(row * SCREEN_PITCH +
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                   MENU_LIST_SCROLL_TOP)),
                    (void *)(row * SCREEN_PITCH +
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                   MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS)),
                    MENU_LIST_SCROLL_WIDTH);
        }
        for (row = 0; row < (int)MENU_LIST_SCROLL_STEP_ROWS; row++) {
            memset((void *)(row * SCREEN_PITCH +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT
                                      - MENU_LIST_SCROLL_STEP_ROWS)),
                   MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
        }
        delay(10);
    }

    for (row = 0; row < (int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS); row++) {
        memmove((void *)(row * SCREEN_PITCH +
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                               MENU_LIST_SCROLL_TOP)),
                (void *)(row * SCREEN_PITCH +
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                               MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS)),
                MENU_LIST_SCROLL_WIDTH);
    }
    for (row = 0; row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS; row++) {
        memset((void *)(row * SCREEN_PITCH +
                   PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                              MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT
                                  - MENU_LIST_SCROLL_LAST_STEP_ROWS)),
               MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_scroll_down_in_shop_dialog @ 0x2E26C
 *
 * Scroll the contents of the town menu list area (screen columns
 * 10..293, rows 115..194) down by 26 rows, the height of one list row,
 * drawing straight into the VGA screen. Three staged shifts of
 * MENU_LIST_SCROLL_STEP_ROWS (6) rows, each followed by delay(10), then
 * a final shift of MENU_LIST_SCROLL_LAST_STEP_ROWS (8) rows with no
 * delay after it. Each shift copies the area's upper rows down one row
 * at a time, starting from the bottom row so that the overlapping copy
 * never reads a row it has already overwritten, and then fills the rows
 * uncovered at the top with MENU_LIST_SCROLL_BG_COLOR. The caller draws
 * the newly exposed list row afterwards.
 *
 * Counterpart of fd2_animate_scroll_up_in_shop_dialog. Called (5 call
 * sites) when the menu cursor moves above the first visible list row:
 *   fd2_shop_menu_input_loop @ 0x2E032
 *   fd2_party_roster_single_select_loop @ 0x2E840
 *   fd2_party_roster_class_select_loop @ 0x2EA61
 *   fd2_revive_member_select_loop @ 0x30D4C
 *   fd2_promote_member_select_loop @ 0x3130A
 * ---------------------------------------------------------------- */
void fd2_animate_scroll_down_in_shop_dialog(void)
{
    int row;
    int step;

    for (step = 0; step < 3; step++) {
        /* Rows 0..73 move to rows 6..79, bottom row first. */
        for (row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS - 1; row >= 0; row--) {
            memmove((void *)(row * SCREEN_PITCH +
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                   MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS)),
                    (void *)(row * SCREEN_PITCH +
                        PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                   MENU_LIST_SCROLL_TOP)),
                    MENU_LIST_SCROLL_WIDTH);
        }
        for (row = 0; row < (int)MENU_LIST_SCROLL_STEP_ROWS; row++) {
            memset((void *)(row * SCREEN_PITCH +
                       PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                                  MENU_LIST_SCROLL_TOP)),
                   MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
        }
        delay(10);
    }

    /* Final shift: rows 0..71 move to rows 8..79, bottom row first. */
    for (row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS - 1; row >= 0; row--) {
        memmove((void *)(row * SCREEN_PITCH +
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                               MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS)),
                (void *)(row * SCREEN_PITCH +
                    PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                               MENU_LIST_SCROLL_TOP)),
                MENU_LIST_SCROLL_WIDTH);
    }
    for (row = 0; row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS; row++) {
        memset((void *)(row * SCREEN_PITCH +
                   PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT,
                              MENU_LIST_SCROLL_TOP)),
               MENU_LIST_SCROLL_BG_COLOR, MENU_LIST_SCROLL_WIDTH);
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_shop_transaction_feedback @ 0x2F4C6 (3 callers)
 *
 * Animation feedback for a successful gold transaction in one of the
 * shop-style menus (buy / sell / revive). Plays a per-chapter-type
 * sprite cycle and (for state 4 only) a cyan additive palette flash.
 * Dispatches on the per-chapter byte
 * data_fd2_chapter_intro_menu_cursor_state @ 0x5412B:
 *
 *   state 1: 5-frame sprite cycle (atlas frames 0x17..0x1B at framebuffer
 *            0xA38E9), 2 BIOS ticks per frame.
 *   state 3: single-sprite splash (frame 0x17 at 0xA3154), held 8 ticks
 *            after a 1-tick pre-roll.
 *   state 4: paint mouth-CLOSED portrait (frame 3), wait 2 ticks, 9-frame
 *            sprite cycle (0x17..0x1F at 0xA2893, 2 ticks each), then a cyan
 *            additive palette flash — ramp brightness UP 0..0x3E by step 2
 *            (each step + a 4ms delay), wait 10 ticks, ramp DOWN 0x3E..0 by
 *            step 2 (mirror), then wait 5 ticks.
 *   state 5: 7-frame sprite cycle (0x17..0x1D at 0xA2383), 2 ticks per frame.
 *   state 2 / other: no animation.
 *
 * After playing, states 1/3/4 restore via fd2_paint_portrait_to_dialog_area(0);
 * states 5 and 2/other skip that restore. Every path ends with
 * fd2_clear_keyboard_buffer().
 *
 * The frame blits go through fd2_blit_indexed_sprite_rle(dst, 0x140,
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr @ 0x54147, frame_idx); the
 * destinations are fixed mode13h aperture addresses (real VGA RAM under
 * DOS/4GW). The palette flash drives the DAC via the real
 * fd2_set_vga_palette_range_with_add (port 0x3C8/0x3C9 writes). Invoked by
 * the buy / sell / revive menus after a successful gold transaction.
 *
 * Cdecl, no params, void return. The binary's __CHK(0x18) stack-probe
 * prologue is compiler-generated and omitted here.
 *
 * Callers:
 *   fd2_run_buy_item_menu     @ 0x2F0B0
 *   fd2_run_sell_item_menu    @ 0x2F642
 *   fd2_run_revive_menu_main  @ 0x30DC3
 * ---------------------------------------------------------------- */
void fd2_animate_shop_transaction_feedback(void)
{
    int frame;
    uint32 brightness;
    uint32 wait_ticks;

    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_WEAPON_SHOP) {
        for (frame = 0; frame < 5; frame++) {
            fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45), SCREEN_PITCH,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr,
                (uint32)(frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST));
            fd2_wait_n_bios_ticks(2);
        }
        fd2_paint_portrait_to_dialog_area(0);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_ITEM_SHOP) {
        fd2_wait_n_bios_ticks(1);
        fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 148, 39), SCREEN_PITCH,
            (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST);
        wait_ticks = 8;
        fd2_wait_n_bios_ticks(wait_ticks);
        fd2_paint_portrait_to_dialog_area(0);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_CHURCH) {
        fd2_paint_portrait_to_dialog_area(3);
        fd2_wait_n_bios_ticks(2);
        for (frame = 0; frame < 9; frame++) {
            fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 147, 32), SCREEN_PITCH,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr,
                (uint32)(frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST));
            fd2_wait_n_bios_ticks(2);
        }
        for (brightness = 0; (int32)brightness < (int)VGA_DAC_LEVEL_COUNT; brightness += 2) {
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, brightness);
            delay(4);
        }
        fd2_wait_n_bios_ticks(10);
        for (brightness = VGA_DAC_LEVEL_COUNT - 2; -1 < (int32)brightness; brightness -= 2) {
            fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, brightness);
            delay(4);
        }
        wait_ticks = 5;
        fd2_wait_n_bios_ticks(wait_ticks);
        fd2_paint_portrait_to_dialog_area(0);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_MYSTERY_SHOP) {
        for (frame = 0; frame < 7; frame++) {
            fd2_blit_indexed_sprite_rle(PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 131, 28), SCREEN_PITCH,
                (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr,
                (uint32)(frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST));
            fd2_wait_n_bios_ticks(2);
        }
    }
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_animate_party_addition_with_appear_effect @ 0x32999 (4 callers)
 *
 * Plays the "new char appearance" 12-frame animation with explosion
 * sprites + SFX for newly added party members. target_race_id is the
 * joining recruit / party-slot id used as the target race-id filter; it is
 * forwarded to fd2_load_chapter_portraits_and_dump_tmp, which spawns
 * only the field chars whose race byte matches it. The actual chapter
 * index is read separately from data_fd2_chapter_current_chapter_id
 * (inside that loader), NOT from this parameter.
 *
 * Setup:
 *   - fd2_load_dat_resource(0x51A4D = FDOTHER.DAT base, 0, 0x5F)
 *       -> sfx_buf (appearance chime).
 *   - fd2_load_dat_resource(0x51A4D, 0, 9) -> explosion_sprite
 *       (sparkle/explosion sprite-sheet; explosion_sprite[snapshot*4 + 6]
 *       = per-frame source offset into the sheet).
 *   - malloc(0x25680) -> backup buf; memmove(backup,
 *       large_game_state_buffer, 0x25680) (snapshot working surface).
 *   - old_char_count = party_member_count (record pre-join count).
 *   - fd2_load_chapter_portraits_and_dump_tmp(target_race_id) (spawns
 *       the field chars whose race byte matches target_race_id, so may
 *       grow party_member_count by adding the new chars).
 *
 * 12-frame loop (snapshot = 0..0xB):
 *   - if snapshot == 1: fd2_play_sfx_with_handle(sfx_buf, 0, 1).
 *   - memmove(large_game_state_buffer, backup, 0x25680): restore the
 *       working surface (each frame redraws from scratch).
 *   - src_off = explosion_sprite[snapshot*4 + 6].
 *   - For each newly added char (char_iter in [old_char_count,
 *       party_member_count)): if its (pos_x, pos_y) is inside the
 *       battle view window, blit the explosion sprite into the buffer at
 *       (pos_y - origin_y)*0x2AC0 + (pos_x - origin_x - 1)*0x18 + 0x75D8.
 *   - fd2_blit_rectangle(0xA0504, 0x140, buffer + 0x8088, 0x1C8, 0x138,
 *       0xC0): paint the frame to the mode13h primary.
 *   - Frame 6 special path: restore backup, paint old chars
 *       (iter < old_char_count, skip flags&1 = dead), shift buffer base
 *       by -0xE40, paint new chars (skip dead), shift base back +0xE40,
 *       fd2_redraw_terrain_tiles_under_chars, save back to backup.
 *   - Frame 7 special path: fd2_composite_battle_tile_map(buffer+0x8088,
 *       0x1C8, 0xD, 8, origin_x, origin_y), paint old chars, shift base
 *       by -0x8E8, paint new chars, shift base back +0x8E8,
 *       fd2_redraw_terrain_tiles_under_chars, save back to backup.
 *   - Frame 8 special path: fd2_composite_battle_tile_map(...),
 *       fd2_composite_all_chars_overlay (handles its own shadow), save
 *       back to backup.
 *   - All frames: fd2_clear_keyboard_buffer; fd2_wait_n_bios_ticks(1).
 *
 * Exit (snapshot > 0xB): free(explosion_sprite); free(backup);
 * free(sfx_buf); return.
 *
 * The large_game_state_buffer pointer-shift trick (base -= 0xE40 / -=
 * 0x8E8 then restored) is a temporary offset adjustment so the existing
 * paint helper fd2_paint_char_sprite_at_world_pos writes to a shifted
 * base, achieving a layered composite without separate buffer args.
 *
 * Callers (4): fd2_chapter_01_init @ 0x3289B + 0x328BB,
 *   fd2_chapter_event_handler_01__ch1_dialog_with_state @ 0x342CE,
 *   fd2_chapter_event_handler_02__ch1_dialog_with_state @ 0x34336.
 *
 * Cdecl, 1 stack param (target_race_id); void return. The binary's
 * __CHK(0x3C) stack-probe prologue is compiler-generated and omitted
 * here.
 *
 * Args (cdecl):
 *   target_race_id — joining recruit / party-slot id, forwarded to
 *     fd2_load_chapter_portraits_and_dump_tmp as the race-match filter
 *     that selects which field chars spawn into the party. (The 4 call
 *     sites pass small slot ids 1, 2, 4, 5.) The chapter index itself
 *     comes from data_fd2_chapter_current_chapter_id, not this arg.
 * ---------------------------------------------------------------- */
void fd2_animate_party_addition_with_appear_effect(uint32 target_race_id)
{
    uint32 sfx_buf;
    uint32 explosion_sprite;
    uint32 backup;
    int32 src_off;
    uint32 src_ptr;
    uint32 pos_x;
    uint32 pos_y;
    uint32 char_iter;
    uint32 old_char_count;
    uint32 snapshot;

    sfx_buf = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_PARTY_JOIN_SFX_BANK);
    explosion_sprite = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_PARTY_JOIN_FLASH_SPRITES);
    backup = (uint32)malloc(WORK_AREA_SIZE);
    memmove((void *)backup,
            (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);
    old_char_count = data_fd2_battle_runtime_char_count;
    fd2_load_chapter_portraits_and_dump_tmp(target_race_id);

    snapshot = 0;
    do {
        if ((int32)snapshot > 0xB) {
            free((void *)explosion_sprite);
            free((void *)backup);
            free((void *)sfx_buf);
            return;
        }
        if (snapshot == 1) {
            fd2_play_sfx_with_handle(sfx_buf, 0, 1);
        }
        memmove((void *)data_fd2_graphics_work_area_ptr,
                (void *)backup, WORK_AREA_SIZE);
        src_off = *(int32 *)(snapshot * 4 + explosion_sprite + 6);
        src_ptr = explosion_sprite + src_off;
        for (char_iter = old_char_count;
             (int32)char_iter < (int32)data_fd2_battle_runtime_char_count;
             char_iter++) {
            pos_x = data_fd2_battle_runtime_char_array_ptr[char_iter].pos_x;
            pos_y = data_fd2_battle_runtime_char_array_ptr[char_iter].pos_y;
            if ((int32)data_fd2_battle_view_window_origin_x - 1 <= (int32)pos_x &&
                (int32)pos_x <= (int32)(data_fd2_battle_view_window_origin_x +
                                        data_fd2_battle_view_window_width_tiles) &&
                (int32)data_fd2_battle_view_window_origin_y <= (int32)pos_y &&
                (int32)pos_y <= (int32)(data_fd2_battle_view_window_origin_y +
                                        data_fd2_battle_view_window_height_tiles + 1)) {
                fd2_blit_sprite_with_decoded_pixels(
                    (uint32)data_fd2_graphics_work_area_ptr +
                        (pos_y - data_fd2_battle_view_window_origin_y) * 0x2AC0 +
                        ((pos_x - data_fd2_battle_view_window_origin_x) - 1) * TILE_SIZE +
                        (WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH),
                    src_ptr, WORK_AREA_PITCH);
            }
        }
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);

        if (snapshot == 6) {
            memmove((void *)data_fd2_graphics_work_area_ptr,
                    (void *)backup, WORK_AREA_SIZE);
            for (char_iter = 0; (int32)char_iter < (int32)old_char_count;
                 char_iter++) {
                if ((data_fd2_battle_runtime_char_array_ptr[char_iter].flags & CHARFLAG_DEAD)
                        == 0) {
                    fd2_paint_char_sprite_at_world_pos(char_iter);
                }
            }
            data_fd2_graphics_work_area_ptr -= 0xE40;
            for (; (int32)char_iter < (int32)data_fd2_battle_runtime_char_count;
                 char_iter++) {
                if ((data_fd2_battle_runtime_char_array_ptr[char_iter].flags & CHARFLAG_DEAD)
                        == 0) {
                    fd2_paint_char_sprite_at_world_pos(char_iter);
                }
            }
            data_fd2_graphics_work_area_ptr += 0xE40;
            fd2_redraw_terrain_tiles_under_chars();
            memmove((void *)backup,
                    (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);
        } else if (snapshot == 7) {
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
            for (char_iter = 0; (int32)char_iter < (int32)old_char_count;
                 char_iter++) {
                if ((data_fd2_battle_runtime_char_array_ptr[char_iter].flags & CHARFLAG_DEAD)
                        == 0) {
                    fd2_paint_char_sprite_at_world_pos(char_iter);
                }
            }
            data_fd2_graphics_work_area_ptr -= 0x8E8;
            for (; (int32)char_iter < (int32)data_fd2_battle_runtime_char_count;
                 char_iter++) {
                if ((data_fd2_battle_runtime_char_array_ptr[char_iter].flags & CHARFLAG_DEAD)
                        == 0) {
                    fd2_paint_char_sprite_at_world_pos(char_iter);
                }
            }
            data_fd2_graphics_work_area_ptr += 0x8E8;
            fd2_redraw_terrain_tiles_under_chars();
            memmove((void *)backup,
                    (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);
        } else if (snapshot == 8) {
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
            fd2_composite_all_chars_overlay();
            memmove((void *)backup,
                    (void *)data_fd2_graphics_work_area_ptr, WORK_AREA_SIZE);
        }

        fd2_clear_keyboard_buffer();
        fd2_wait_n_bios_ticks(1);
        snapshot++;
    } while (1);
}

/* ----------------------------------------------------------------
 * fd2_cinematic_warp_char_to_tile @ 0x33F78 (2 callers)
 *
 * Cinematic warp: pans the camera/cursor to a tile, then plays the
 * warp-teleport char animation onto that tile.
 *
 * fd2_animate_warp_teleport_char takes both source and destination
 * tile coords; here both are set to the same target tile, giving
 * "appear at target tile" semantics (no separate source pan).
 *
 * Cdecl, three params, void return. The binary's __CHK(0x18)
 * stack-probe prologue is compiler-generated and omitted here.
 *
 * Params: char_id = runtime_char_array index of the unit being warped,
 *         tile_x / tile_y = target tile coordinates.
 *
 * Callers:
 *   fd2_chapter_30_init                              @ 0x33E3C
 *   fd2_chapter_event_handler_52__ch30_major_cinematic @ 0x35F92
 * ---------------------------------------------------------------- */
void fd2_cinematic_warp_char_to_tile(uint32 char_id, uint32 tile_x, uint32 tile_y)
{
    fd2_pan_cursor_to_tile_animated((int)tile_x, (int)tile_y);
    fd2_animate_warp_teleport_char(char_id, tile_x, tile_y, tile_x, tile_y);
}

/* ----------------------------------------------------------------
 * fd2_animate_palette_flash_pulse_white @ 0x35E5A (7 callers)
 *
 * Pulse-white palette flash. Rewrites the whole DAC (indices
 * 0..VGA_DAC_LAST_INDEX) from the base palette with a growing brightness
 * amount until every component clamps at VGA_DAC_COMPONENT_MAX (white),
 * holds there, then steps the amount back down to the base palette:
 *
 *   Fade up:   amount 0..VGA_DAC_COMPONENT_MAX     (64 steps, delay(8) each)
 *   Hold:      delay(400)
 *   Fade down: amount VGA_DAC_COMPONENT_MAX - 1..0 (63 steps, delay(8) each;
 *              the peak was already written by the last fade-up step)
 *
 * About 1.4 s in total. All callers are ch29/ch30 endgame cinematics.
 *
 * Cdecl, no params, void return. Both loop counters live in EBX
 * (signed compares: JL at 0x35E87, TEST/JGE at 0x35EB8). The binary's
 * __CHK(0x14) stack-probe prologue is compiler-generated and omitted here.
 *
 * Callers:
 *   fd2_chapter_29_end                                 @ 0x25682, 0x25694, 0x256A6
 *   fd2_chapter_30_init                                @ 0x33EFD
 *   fd2_chapter_event_handler_4c__ch29_major_cinematic @ 0x35DF4, 0x35E06, 0x35E1E
 * ---------------------------------------------------------------- */
void fd2_animate_palette_flash_pulse_white(void)
{
    int brightness;

    for (brightness = 0; brightness < VGA_DAC_LEVEL_COUNT; brightness++) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, (uint32)brightness);
        delay(8);
    }
    delay(400);
    for (brightness = VGA_DAC_COMPONENT_MAX - 1; brightness >= 0; brightness--) {
        fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, (uint32)brightness);
        delay(8);
    }
}

/* ----------------------------------------------------------------
 * data_fd2_audio_walk_step_sfx_cadence_counter @ 0x540FE  (.object2)
 *
 * Free-running footstep cadence counter; the sole state of
 * fd2_tick_walk_step_footstep_sfx. Each call plays the footstep sound
 * when counter % period == 0 (period 4, 6 or 9, chosen by the walker),
 * then increments it.
 *
 * uint8 scalar, accessed only as a byte (MOVZX = unsigned).
 * Zero-init (BSS); not const -- written by the increment on each call.
 * fd2_tick_walk_step_footstep_sfx is its only reader and writer
 * (0x2CA1A, 0x2CA65, 0x2CA8C, 0x2CA9D, 0x2CACB).
 * ---------------------------------------------------------------- */
uint8 data_fd2_audio_walk_step_sfx_cadence_counter;

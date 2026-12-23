/*
 * input.c — Keyboard polling, BIOS tick timing, keyboard buffer ops
 *
 * Accesses BIOS Data Area (BDA) directly via DOS/4G flat memory model.
 * 0x41A = keyboard buffer head, 0x41C = tail, 0x46C = tick counter.
 */

#include "fd2.h"
#include <dos.h>
#include <string.h>

/* ----------------------------------------------------------------
 * fd2_check_keyboard_buffer_nonempty @ 0x10620
 *
 * Tells whether the BIOS keyboard buffer holds a keystroke that has not
 * been read yet. The buffer is a ring in the BIOS data area: the keyboard
 * interrupt stores a key at the tail pointer (BIOS_KBD_TAIL) and INT 16h
 * takes one from the head pointer (BIOS_KBD_HEAD), so the buffer is empty
 * exactly when the two pointers are equal. Nothing is consumed; the wait
 * loops poll this function while they animate, then read the key with
 * INT 16h.
 *
 * Returns 1 when a key is waiting, 0 when the buffer is empty.
 * ---------------------------------------------------------------- */
int fd2_check_keyboard_buffer_nonempty(void)
{
    int key_waiting = 0;

#ifdef FD2_REPLAY
    fd2_replay_pump();   /* feed next scripted key so idle loops never spin */
#endif
    /* The original reads both pointers as signed words and the head first
       (0x10634 MOVSX, 0x1063F MOVSX, 0x10642 CMP). */
    if ((int16)BIOS_KBD_HEAD != (int16)BIOS_KBD_TAIL) {
        key_waiting = 1;
    }
    return key_waiting;
}

/* ----------------------------------------------------------------
 * fd2_clear_keyboard_buffer @ 0x4E031  (62 callers)
 *
 * Discards every keystroke waiting in the BIOS keyboard buffer. The
 * buffer is empty when its tail pointer (BIOS_KBD_TAIL, 0x41C) equals
 * its head pointer (BIOS_KBD_HEAD, 0x41A), so copying the head word into
 * the tail word drops the queued keys without reading them. Callers use
 * it before an animation or a wait for a key, so that a key pressed
 * earlier does not end the wait at once.
 *
 * The head word is copied as it is, whatever its value (0x4E037 reads
 * it, 0x4E03A writes it); nothing checks that it points inside the
 * buffer.
 *
 * Hand-written assembly in the original (no __CHK stack probe): ESI is
 * loaded with the head's address 0x41A (0x4E032) and both words are
 * reached through it ([ESI] and [ESI+2]), where code compiled from C
 * addresses the two words directly. The default build keeps the whole
 * body as #pragma aux inline assembly that executes the original's
 * instructions one for one, with no stack probe; the portable C version,
 * compiled only with FD2_PORTABLE_C, is the readable form of the same
 * body. ESI is saved and restored around the body; only AX is changed,
 * so the upper 16 bits of EAX keep their value on entry. There is no
 * return value (the AX left behind is not used by any caller), and the
 * two versions differ only in what they leave in EAX. The declaration
 * in input.h (#pragma aux ... modify [eax ebx ecx edx]) is the one every
 * hand-written function called from C carries.
 *
 * Args: none.
 * Returns: nothing.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_clear_keyboard_buffer(void)
{
    BIOS_KBD_TAIL = BIOS_KBD_HEAD;
}
#else
extern void fd2_clear_keyboard_buffer_body(void);
#pragma aux fd2_clear_keyboard_buffer_body = \
    "push esi" \
    "mov esi,41ah" \
    "mov ax,[esi]" \
    "mov [esi+2],ax" \
    "pop esi" \
    modify [eax];

#pragma off (check_stack)
void fd2_clear_keyboard_buffer(void)
{
    fd2_clear_keyboard_buffer_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_read_bios_midnight_tick @ 0x4DFC0  (2 callers)
 *
 * Reads the BIOS timer tick count: the low word of the dword at linear
 * 0x46C (BIOS data area 0040:006C, BIOS_TICK_WORD), which the timer
 * interrupt increments about 18.2 times per second and resets at
 * midnight. Only the low 16 bits are read (LODSW at 0x4DFC8); the high
 * word is never touched. Its only caller is the palette cycle,
 * fd2_update_palette_cycle_anim, which reads it before and after one
 * step (0x4DFCE, 0x4E023) and uses only AX both times.
 *
 * Hand-written assembly in the original (no __CHK stack probe): EAX is
 * cleared with XOR EAX,EAX (0x4DFC1) and the word is loaded with the
 * string instruction LODSW from ESI = 0x46C (0x4DFC3, 0x4DFC8), with
 * ESI saved and restored around it (0x4DFC0, 0x4DFCA); WPP386 9.5a
 * reads a fixed word with MOV or MOVZX instead. The default build keeps
 * the whole body as #pragma aux inline assembly that executes the
 * original's instructions one for one, with no stack probe; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the
 * readable form of the same body. The body changes only EAX. Its only
 * caller in the original is hand-written assembly, so input.h declares
 * no modify list: EAX is within the default set.
 *
 * LODSW steps ESI by the direction flag, but ESI is restored, so the
 * flag does not change the result; both versions read the same word.
 *
 * Args: none.
 * Returns: the tick count's low word, zero-extended to 32 bits in EAX
 *          by the assembly version.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
uint16 fd2_read_bios_midnight_tick(void)
{
    return BIOS_TICK_WORD;
}
#else
extern uint16 fd2_read_bios_midnight_tick_body(void);
#pragma aux fd2_read_bios_midnight_tick_body = \
    "push esi" \
    "xor eax,eax" \
    "mov esi,46ch" \
    "lodsw" \
    "pop esi" \
    value [ax] \
    modify [eax];

#pragma off (check_stack)
uint16 fd2_read_bios_midnight_tick(void)
{
    return fd2_read_bios_midnight_tick_body();
}
#pragma on (check_stack)
#endif

/* ----------------------------------------------------------------
 * fd2_wait_one_bios_tick @ 0x13460
 *
 * Paces a loop at the BIOS timer rate (18.2 Hz, about 55 ms a tick):
 * busy-waits until the BIOS tick word differs from the value this
 * function saw on its previous call, then remembers the current tick
 * in data_fd2_engine_wait_one_bios_tick_last_seen. A call made after
 * the tick has already moved on returns at once, so a caller that
 * takes longer than one tick per pass is not slowed down further.
 * The four walk-step animations call it once per scroll frame.
 *
 * The tick is read as a 16-bit word and sign-extended to 32 bits
 * for both the compare and the store (MOVSX at 0x1346F and 0x1347F),
 * so a tick word of 0x8000 or above is remembered as a negative
 * int32. The stored value comes from a second read after the loop
 * (0x1347A), not from the read that ended the loop.
 *
 * No arguments and no return value.
 * ---------------------------------------------------------------- */
void fd2_wait_one_bios_tick(void)
{
    while ((int32)(int16)BIOS_TICK_WORD
           == data_fd2_engine_wait_one_bios_tick_last_seen) {
    }
    data_fd2_engine_wait_one_bios_tick_last_seen =
        (int32)(int16)BIOS_TICK_WORD;
}

/* ----------------------------------------------------------------
 * fd2_wait_n_bios_ticks @ 0x17AA9  (96 callers)
 *
 * Busy-waits until the BIOS timer (18.2 Hz, about 55 ms a tick) has
 * advanced by at least n_ticks since the call began. The animation
 * and cinematic code calls it to hold a frame for a fixed time.
 *
 * The tick on entry is remembered in
 * data_fd2_engine_wait_n_bios_ticks_last_seen, and every pass of the
 * loop reads the tick again and subtracts that start value. The tick
 * is a 16-bit word, sign-extended to 32 bits at each of the three
 * reads (MOVSX at 0x17ABC, 0x17AC9 and 0x17AE4), so the difference
 * goes negative when the word wraps past 0x7FFF or 0xFFFF; a negative
 * difference gets 0x10000 added, which leaves the elapsed tick count
 * in 0..0xFFFF.
 *
 * n_ticks is compared as a signed value (JL at 0x17ADD): 0, or a
 * value of 0x80000000 and above, returns after a single pass.
 *
 * On the way out the global is set from a third read of the tick
 * (0x17ADF), not from the read that ended the loop.
 *
 * No return value.
 * ---------------------------------------------------------------- */
void fd2_wait_n_bios_ticks(uint32 n_ticks)
{
    int elapsed;

    data_fd2_engine_wait_n_bios_ticks_last_seen =
        (int32)(int16)BIOS_TICK_WORD;
    do {
        elapsed = (int)(int16)BIOS_TICK_WORD
                  - data_fd2_engine_wait_n_bios_ticks_last_seen;
        if (elapsed < 0) {
            elapsed += 0x10000;
        }
    } while (elapsed < (int)n_ticks);
    data_fd2_engine_wait_n_bios_ticks_last_seen =
        (int32)(int16)BIOS_TICK_WORD;
}

/* ----------------------------------------------------------------
 * fd2_wait_input_with_recruitment_repaint @ 0x32004  (1 caller:
 *   fd2_run_recruitment_or_branch_screen)
 *
 * Waits for a key on the recruitment screen, where the player picks the
 * party members, keeping the portraits animated.
 *
 * Until the BIOS keyboard buffer holds a key, every pass of the polling
 * loop compares the BIOS tick word with
 * data_fd2_ui_recruitment_screen_repaint_tick_latch. When they differ it
 * latches the tick, redraws the screen with
 * fd2_render_recruitment_select_screen into
 * data_fd2_ui_slide_composed_target_buf_ptr and copies that frame to the
 * screen, so the screen is redrawn at most once per tick. The tick word
 * is sign-extended for both the compare and the latch, and the latch is
 * taken from a second read of the tick (0x32040), not from the read the
 * compare was made with.
 *
 * The key is then read with INT 16h AH=10h into data_fd2_input_int16_regs
 * (scancode in data_fd2_input_key_input_mode, ASCII code in
 * data_fd2_input_last_key_pressed). Keypad Enter, Insert and the space bar
 * (tested by its ASCII code ' ', 0x320A3) become Enter; Delete becomes Esc.
 *
 * The four arguments are not used here; they are passed through unchanged
 * to fd2_render_recruitment_select_screen:
 *   panel_buf      - 64000-byte buffer holding the prepared panel.
 *   required_count - number of members to pick.
 *   sel_state      - one byte per grid cell, nonzero when picked.
 *   cursor_idx     - grid cell under the cursor.
 *
 * Returns the resulting scancode (enum bios_scancode).
 * ---------------------------------------------------------------- */
int fd2_wait_input_with_recruitment_repaint(uint32 panel_buf,
                                            int32 required_count,
                                            uint32 sel_state,
                                            int32 cursor_idx)
{
    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        if ((int32)(int16)BIOS_TICK_WORD
            != data_fd2_ui_recruitment_screen_repaint_tick_latch) {
            data_fd2_ui_recruitment_screen_repaint_tick_latch =
                (int32)(int16)BIOS_TICK_WORD;
            fd2_render_recruitment_select_screen(
                panel_buf, required_count, sel_state, cursor_idx);
            memmove((void *)SCREEN_BASE,
                    data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_SIZE);
        }
    }
    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, &data_fd2_input_int16_regs,
           &data_fd2_input_int16_regs);
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT
        || data_fd2_input_last_key_pressed == ' ') {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_input_with_chapter_dialog_blink @ 0x2D85F
 *
 * Waits for a key in the town menus (chapter-intro menu, shop, party
 * roster, revive and promote lists), keeping the menu panel animated and
 * the speaker portrait blinking.
 *
 * mode (enum menu_panel_mode) is passed unchanged to
 * fd2_render_chapter_intro_dialog_panels, which draws the animated part of
 * the panel; only MENU_PANEL_CORNER_CURSOR is also tested here. The
 * callers pass MENU_PANEL_CORNER_CURSOR (fd2_chapter_intro_menu_input_loop),
 * MENU_PANEL_SCROLL_ARROWS (fd2_shop_menu_input_loop),
 * MENU_PANEL_ROSTER_GRID (fd2_party_roster_single_select_loop) or
 * MENU_PANEL_PORTRAIT_ROW (fd2_party_roster_class_select_loop,
 * fd2_revive_member_select_loop, fd2_promote_member_select_loop).
 *
 * Before the loop:
 *  - the four option offsets of data_fd2_ui_chapter_intro_dialog_corner_offset_table_b
 *    (-39, -13, 13, 39: byte offsets from column 240, row 169 of the
 *    screen) are copied onto the stack; the panel renderer gets the
 *    address of the copy;
 *  - the first eye countdown is fd2_advance_rng_state() %
 *    CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS + CHAPTER_EYE_FIRST_OPEN_BASE_STEPS
 *    (8..57);
 *  - the panel animation frame data_fd2_chapter_intro_dialog_anim_frame_idx
 *    is set to 2 and the panel is drawn once;
 *  - with MENU_PANEL_CORNER_CURSOR the four option sprites are drawn:
 *    option i at its offset with sprite MENU_SCREEN_SPRITE_CORNER_FIRST +
 *    2i of the menu-screen atlas, the option under
 *    data_fd2_ui_menu_cursor_idx with the next (lit) sprite.
 *
 * The loop polls the BIOS keyboard buffer. It takes one animation step
 * when the signed 16-bit difference between the current tick and the
 * tick saved at the previous step is at least 2, or when the current tick
 * is below the saved one (the word wrapped, 0x2D913-0x2D91A):
 *  - the panel frame advances through 0..3 and the panel is redrawn;
 *  - eye blink: each step takes the old countdown and decrements it; when
 *    the old value was 0 the eyes-closed frame (portrait frame 3) is
 *    painted. The next step paints frame 0 again and draws a new
 *    countdown, fd2_advance_rng_state() % PORTRAIT_EYE_OPEN_RANDOM_STEPS +
 *    PORTRAIT_EYE_OPEN_BASE_STEPS (2..31);
 *  - the current tick is saved.
 *
 * The key is then read with INT 16h AH=10h into data_fd2_input_int16_regs
 * (scancode in data_fd2_input_key_input_mode); keypad Enter and Insert
 * become Enter and Delete becomes Esc.
 *
 * Returns the resulting scancode (enum bios_scancode).
 * ---------------------------------------------------------------- */
int fd2_wait_input_with_chapter_dialog_blink(uint32 /* enum menu_panel_mode */ mode)
{
    /* The table is copied as one 16-byte block (MOV ECX,4 / REP MOVSD at
     * 0x2D875-0x2D881), so the copy is a struct assignment. */
    struct option_offsets { int32 offset[4]; };
    int32 option_offset[4];
    int16 last_step_tick;
    uint8 eyes_closed;
    int eye_open_countdown;
    uint32 option_row_base;
    int i;
    uint32 sprite_idx;
    uint32 sprite;
    int current_tick;
    int ticks_since_step;
    int old_countdown;

    eyes_closed = 0;
    *(struct option_offsets *)option_offset =
        *(const struct option_offsets *)data_fd2_ui_chapter_intro_dialog_corner_offset_table_b;

    last_step_tick = (int16)BIOS_TICK_WORD;
    /* Signed remainder, as the original (0x2D89B SAR EDX,0x1F, 0x2D89E
       IDIV); the generator returns 0..0xFFFF, so the result is the same. */
    eye_open_countdown = (int)fd2_advance_rng_state() % (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS
        + CHAPTER_EYE_FIRST_OPEN_BASE_STEPS;
    /* Kept in a local: the original loads it into EBP once (0x2D8A3). */
    option_row_base = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169);

    data_fd2_chapter_intro_dialog_anim_frame_idx = 2;
    fd2_render_chapter_intro_dialog_panels((uint32)option_offset, mode);

    if (mode == MENU_PANEL_CORNER_CURSOR) {
        for (i = 0; i < 4; i++) {
            sprite_idx = i * 2 + MENU_SCREEN_SPRITE_CORNER_FIRST;
            if (i == data_fd2_ui_menu_cursor_idx) {
                sprite_idx++;
            }
            /* Computed before the call: the original adds the atlas entry
               before it pushes SCREEN_PITCH (0x2D8CE-0x2D8D7). */
            sprite = (uint32)data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                + *(uint32 *)(data_fd2_ui_menu_screen_sprite_atlas_buf_ptr
                              + 6 + sprite_idx * 4);
            fd2_blit_sprite_with_stride_setup(
                option_offset[i] + option_row_base, sprite, SCREEN_PITCH);
        }
    }

    do {
        /* The original reads the word with MOV AX / CWDE (0x2D906-0x2D909);
           this form reads it with one MOVSX and keeps the original's
           registers. Reading it into a uint16 or int16 local first gives
           MOV AX but then the current tick goes to EDX and the saved one
           to EAX, the other way round from the original. */
        current_tick = (int16)BIOS_TICK_WORD;
        ticks_since_step = current_tick - last_step_tick;
        if (ticks_since_step >= 2 || current_tick < last_step_tick) {
            data_fd2_chapter_intro_dialog_anim_frame_idx++;
            if (data_fd2_chapter_intro_dialog_anim_frame_idx == 4) {
                data_fd2_chapter_intro_dialog_anim_frame_idx = 0;
            }
            fd2_render_chapter_intro_dialog_panels((uint32)option_offset, mode);

            if (eyes_closed != 0) {
                fd2_paint_portrait_to_dialog_area(0);
                eye_open_countdown = (int)fd2_advance_rng_state() % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS
                    + PORTRAIT_EYE_OPEN_BASE_STEPS;
                eyes_closed = 0;
            } else {
                old_countdown = eye_open_countdown;
                eye_open_countdown--;
                if (old_countdown == 0) {
                    fd2_paint_portrait_to_dialog_area(3);
                    eyes_closed = 1;
                }
            }
            last_step_tick = (int16)BIOS_TICK_WORD;
        }
    } while (fd2_check_keyboard_buffer_nonempty() == 0);

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, &data_fd2_input_int16_regs,
           &data_fd2_input_int16_regs);
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_input_with_status_panel_repaint @ 0x18B84  (1 caller:
 *   fd2_player_action_menu_loop)
 *
 * Waits for a key while the movement range of the selected unit is shown,
 * keeping the battlefield animated with the mini status panel of that unit
 * (char_idx, runtime character index) on top. The key is not read: it stays
 * in the BIOS keyboard buffer for the caller's next input function.
 *
 * The panel is placed once, at entry, in the half of the battle view the
 * cursor is not in: with the cursor in view columns 0..6 it starts at pixel
 * column 0x9C (the right half), from column 7 on at pixel column 5, both in
 * pixel row 5 of the view.
 *
 * Every pass of the polling loop, until the BIOS keyboard buffer holds a
 * key, advances the palette cycle (fd2_update_palette_cycle_anim). When the
 * BIOS timer tick differs from the tick of the last redraw, the pass also
 *  - calls fd2_update_palette_cycle_anim once more and advances the
 *    chapter's palette animation;
 *  - redraws the battle view in the work area: tile map, cursor overlay,
 *    units, mini status panel, terrain info panel;
 *  - copies the view to the screen and reads the tick again.
 *
 * last_tick is not assigned before the first comparison: the original
 * pushes ESI and compares it with the tick (0x18B8F, 0x18BC1) before it
 * first writes it (0x18C65), so the first pass compares with whatever the
 * caller left in ESI. The caller keeps the unit's runtime_char pointer
 * there (0x188D7), which never equals a sign-extended 16-bit tick, so the
 * first pass without a key always redraws; the rebuild compiles to the same
 * register use on both sides.
 *
 * Cdecl, 1 stack param; void return (EAX holds the nonzero result of
 * fd2_check_keyboard_buffer_nonempty, which the caller does not read). The
 * original returns through the register-restore epilogue it shares with
 * fd2_player_action_menu_loop (0x18BB2 jumps to 0x18B7F).
 * ---------------------------------------------------------------- */
void fd2_wait_input_with_status_panel_repaint(uint32 char_idx)
{
    uint32 panel_offset;    /* of the panel's top left pixel in the view */
    int last_tick;          /* not assigned before the loop, see the header (0x18BC1) */

    if (data_fd2_battle_cursor_screen_x < 7) {
        panel_offset = PIXEL_ADDR(0, WORK_AREA_PITCH, 0x9C, 5);
    }
    else {
        panel_offset = PIXEL_ADDR(0, WORK_AREA_PITCH, 5, 5);
    }

    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        fd2_update_palette_cycle_anim();
        if (last_tick != (int)(int16)BIOS_TICK_WORD) {
            fd2_update_palette_cycle_anim();
            fd2_tick_chapter_palette_animation();
            fd2_composite_battle_tile_map(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
                data_fd2_battle_view_window_origin_x,
                data_fd2_battle_view_window_origin_y);
            fd2_paint_cursor_overlay_pattern();
            fd2_composite_all_chars_overlay();
            fd2_render_mini_char_status_panel(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET
                    + panel_offset,
                WORK_AREA_PITCH, char_idx);
            fd2_render_terrain_info_hud_panel(
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                WORK_AREA_PITCH);
            fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
                (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
                WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
            /* Read again: a tick that passed during the redraw is not
             * redrawn for (0x18C60-0x18C65). */
            last_tick = (int)(int16)BIOS_TICK_WORD;
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_wait_input_with_dialog_repaint @ 0x17898  (1 caller:
 *   fd2_settings_menu_input_step)
 *
 * Waits for a key while a cross menu (four option sprites around the
 * cursor tile) is open over the battlefield, keeping the battlefield
 * animated and the option under the menu cursor blinking.
 *
 * Every pass of the polling loop, until the BIOS keyboard buffer holds a
 * key, does the following:
 *  - advances the palette cycle (fd2_update_palette_cycle_anim);
 *  - advances the blink phase data_fd2_dialog_blink_phase_oscillator,
 *    which alternates between 0 and 1, when the current tick minus the
 *    tick latched at the previous step is above 3, or negative after the
 *    tick word wrapped (signed compare, 0x178CE-0x178D5). The tick word is
 *    sign-extended; the latch is taken from a second read of the tick
 *    (0x178F5), not from the read the difference was made with;
 *  - advances the chapter palette animation, then redraws the whole
 *    battlefield view in the work area (tile map, units, terrain info
 *    panel, and the menu sprites with fd2_repaint_settings_dialog_borders)
 *    and copies the view to the screen.
 * There is no frame pacing: the view is redrawn on every pass.
 *
 * The key is then read with INT 16h AH=10h into data_fd2_input_int16_regs
 * (scancode in data_fd2_input_key_input_mode); keypad Enter and Insert
 * become Enter and Delete becomes Esc.
 *
 * sprite_groups and disabled_flags are not used here: both are the
 * int32[MENU_SLOT_COUNT] arrays of the cross menu (option sprite group and
 * disabled flag of each enum menu_slot) and are passed through to
 * fd2_repaint_settings_dialog_borders, which draws the menu.
 *
 * Returns the resulting scancode (enum bios_scancode).
 * ---------------------------------------------------------------- */
int fd2_wait_input_with_dialog_repaint(uint32 sprite_groups,
                                        uint32 disabled_flags)
{
    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        int ticks_since_step;

        fd2_update_palette_cycle_anim();
        ticks_since_step = (int)(int16)BIOS_TICK_WORD
            - (int)data_fd2_dialog_blink_phase_oscillator_tick_latch;
        if (ticks_since_step > 3 || ticks_since_step < 0) {
            data_fd2_dialog_blink_phase_oscillator++;
            if (data_fd2_dialog_blink_phase_oscillator == 2) {
                data_fd2_dialog_blink_phase_oscillator = 0;
            }
            data_fd2_dialog_blink_phase_oscillator_tick_latch =
                (uint32)(int16)BIOS_TICK_WORD;
        }
        fd2_tick_chapter_palette_animation();
        fd2_composite_battle_tile_map(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH, BATTLE_VIEW_COLS, BATTLE_VIEW_ROWS,
            data_fd2_battle_view_window_origin_x,
            data_fd2_battle_view_window_origin_y);
        fd2_composite_all_chars_overlay();
        fd2_render_terrain_info_hud_panel(
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH);
        fd2_repaint_settings_dialog_borders(
            (const int32 *)sprite_groups, (const int32 *)disabled_flags);
        fd2_blit_rectangle(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET, SCREEN_PITCH,
            (uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET,
            WORK_AREA_PITCH, BATTLE_VIEW_WIDTH, BATTLE_VIEW_HEIGHT);
    }
    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, &data_fd2_input_int16_regs,
           &data_fd2_input_int16_regs);
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_for_input_dialog_with_blink @ 0x16C57
 *
 * Waits for a key under a portrait dialog box, keeping the speaker
 * portrait blinking and, when animated_cursor_mode is 1, animating the
 * prompt arrow below the dialog text. The callers pass 0 or 1; any value
 * other than 1 draws no arrow, the portrait blinks either way.
 *
 * The loop polls the BIOS keyboard buffer and calls
 * fd2_update_palette_cycle_anim on every pass. It takes one animation
 * step when the signed 16-bit difference between the current tick and
 * the tick saved at the previous step is at least 2 (0x16D15):
 *
 *  - Prompt arrow (mode 1 only): before the loop UI_SPRITE_PROMPT_ARROW
 *    is drawn; every third step switches to the other of its
 *    UI_PROMPT_ARROW_FRAME_COUNT frames (0x16D22). When a key arrives,
 *    UI_SPRITE_FRAME_FILL is drawn 5 rows higher and covers the arrow.
 *  - Eye blink: the countdown is fd2_advance_rng_state() %
 *    PORTRAIT_EYE_OPEN_RANDOM_STEPS + PORTRAIT_EYE_OPEN_BASE_STEPS (2..31).
 *    Each step takes the old value and decrements it; when the old value
 *    was 0 the eyes-closed frame (portrait frame 3) is painted, so the
 *    eyes stay open for countdown + 1 steps. The next step paints frame 0
 *    again and draws a new countdown.
 *
 * Where the arrow goes: the text area starts at column 15, row 9 of the
 * screen when the portrait is at DIALOG_PORTRAIT_POS_TOP, else at column
 * 95, row 119; inside it the arrow cell is at row 57, column 96 when
 * data_fd2_battle_tile_map_ptr is non-zero (in-battle layout), else at
 * column 48.
 *
 * The key is then read with INT 16h AH=10h into data_fd2_input_int16_regs
 * (ASCII in data_fd2_input_last_key_pressed, scancode in
 * data_fd2_input_key_input_mode); keypad Enter and Insert become Enter
 * and Delete becomes Esc.
 *
 * Returns the resulting scancode.
 * ---------------------------------------------------------------- */
int fd2_wait_for_input_dialog_with_blink(uint32 animated_cursor_mode)
{
    uint8 eyes_closed;
    uint32 arrow_sprite_idx;
    uint32 arrow_step_count;
    uint32 arrow_cell_offset;
    uint32 text_area_base;
    int16 last_step_tick;
    uint16 current_tick;
    int eye_open_countdown;
    uint32 rng_val;
    int old_countdown;

    eyes_closed = 0;
    arrow_sprite_idx = UI_SPRITE_PROMPT_ARROW;
    arrow_step_count = 0;

    arrow_cell_offset = 57 * SCREEN_PITCH + 96;
    if (data_fd2_battle_tile_map_ptr == 0) {
        arrow_cell_offset = 57 * SCREEN_PITCH + 48;
    }

    last_step_tick = (int16)BIOS_TICK_WORD;
    rng_val = fd2_advance_rng_state();
    /* Signed remainder, as the original (0x16CA5 SAR EDX,0x1F, 0x16CA8
       IDIV); the generator returns 0..0xFFFF, so the result is the same. */
    eye_open_countdown = (int)rng_val % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS + PORTRAIT_EYE_OPEN_BASE_STEPS;

    if (data_fd2_dialog_active_portrait_blit_offset == DIALOG_PORTRAIT_POS_TOP) {
        text_area_base = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);
    } else {
        text_area_base = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);
    }

    if (animated_cursor_mode == 1) {
        fd2_blit_sheet_sprite_at_offset(
            text_area_base + arrow_cell_offset + 5 * SCREEN_PITCH, SCREEN_PITCH,
            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_PROMPT_ARROW);
    }

    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        fd2_update_palette_cycle_anim();
        /* Read into a local first: the original loads the word into AX
           and sign-extends it with CWDE (0x16D0A-0x16D0D). */
        current_tick = BIOS_TICK_WORD;
        if ((int16)current_tick - last_step_tick >= 2) {

            if (animated_cursor_mode == 1) {
                arrow_step_count++;
                if (arrow_step_count == 3) {
                    arrow_step_count = 0;
                    arrow_sprite_idx++;
                    if (arrow_sprite_idx == UI_SPRITE_PROMPT_ARROW + UI_PROMPT_ARROW_FRAME_COUNT) {
                        arrow_sprite_idx = UI_SPRITE_PROMPT_ARROW;
                    }
                    fd2_blit_sheet_sprite_at_offset(
                        text_area_base + arrow_cell_offset + 5 * SCREEN_PITCH,
                        SCREEN_PITCH,
                        data_fd2_ui_anim_sprite_sheet_ptr,
                        arrow_sprite_idx);
                }
            }

            if (eyes_closed != 0) {
                fd2_paint_portrait_to_dialog_area(0);
                rng_val = fd2_advance_rng_state();
                eye_open_countdown = (int)rng_val % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS + PORTRAIT_EYE_OPEN_BASE_STEPS;
                eyes_closed = 0;
            } else {
                old_countdown = eye_open_countdown;
                eye_open_countdown--;
                if (old_countdown == 0) {
                    fd2_paint_portrait_to_dialog_area(3);
                    eyes_closed = 1;
                }
            }
            last_step_tick = (int16)BIOS_TICK_WORD;
        }
    }

    if (animated_cursor_mode == 1) {
        fd2_blit_sheet_sprite_at_offset(
            text_area_base + arrow_cell_offset, SCREEN_PITCH,
            data_fd2_ui_anim_sprite_sheet_ptr, UI_SPRITE_FRAME_FILL);
    }

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, (union REGS *)&data_fd2_input_last_key_pressed,
                 (union REGS *)&data_fd2_input_last_key_pressed);
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)(uint32)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_ticks_or_keypress_with_palette @ 0x1E5C0  (3 callers)
 *
 * Wait until a key is pressed, max_ticks BIOS ticks have passed since
 * entry, or the tick word drops below its value at entry (the 16-bit
 * word wrapped or the count reset at midnight). The palette cycle
 * animation keeps running each pass, and the keyboard buffer is cleared
 * on exit. Ticks are compared as signed 16-bit values widened to int,
 * as the binary does (MOVSX, JGE).
 * ---------------------------------------------------------------- */
void fd2_wait_ticks_or_keypress_with_palette(uint32 max_ticks)
{
    int start_tick;
    uint8 done;

    start_tick = (int)(int16)BIOS_TICK_WORD;
    do {
        fd2_update_palette_cycle_anim();
        done = (uint8)fd2_check_keyboard_buffer_nonempty();
        /* The tick word is read again for each test (0x1E5EA, 0x1E5F8). */
        if ((int)(int16)BIOS_TICK_WORD - start_tick >= (int)max_ticks
            || (int)(int16)BIOS_TICK_WORD < start_tick) {
            done = 1;
        }
    } while (done == 0);
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_wait_for_input_v2 @ 0x12DAC
 *
 * Waits for a key on the battle map and returns its scan code (enum
 * bios_scancode, zero-extended to int).
 *
 * While the BIOS keyboard buffer is empty, every pass of the polling loop
 * advances the palette-cycle animation and, when the BIOS timer tick differs
 * from the tick of the last redraw, redraws the battle frame with
 * fd2_composite_battle_frame. Unlike fd2_wait_for_input_with_idle, the tick
 * of the last redraw is a local (ESI in the original), so it does not
 * survive the call.
 *
 * last_tick is not assigned before the first comparison: the original
 * pushes ESI and compares the tick with it (0x12DB7, 0x12DCE) before it
 * first writes it (0x12DE1), so the first pass compares with whatever the
 * caller left in ESI. The only caller, fd2_wait_for_action_target_input,
 * keeps its option index there; the rebuild compiles to the same register
 * use on both sides. When that index equals the tick, the first redraw
 * waits for the next tick.
 *
 * Once a key is waiting it is read with INT 16h AH=10h through the shared
 * REGS block data_fd2_input_int16_regs, and the scan code the BIOS leaves in
 * AH is folded: keypad Enter and Insert become Enter, Delete becomes Esc.
 * The folded code also stays in the AH byte of the REGS block.
 * ---------------------------------------------------------------- */
int fd2_wait_for_input_v2(void)
{
    int last_tick;    /* not assigned before the loop, see the header (0x12DCE) */

    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        fd2_update_palette_cycle_anim();
        if (last_tick != (int)(int16)BIOS_TICK_WORD) {
            fd2_composite_battle_frame(0);
            /* Read again: a tick that passed during the redraw is not
             * redrawn for (0x12DDC-0x12DE1). */
            last_tick = (int)(int16)BIOS_TICK_WORD;
        }
    }

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, &data_fd2_input_int16_regs,
           &data_fd2_input_int16_regs);

    /* The scan code is now in the AH byte of the REGS block. */
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)(uint32)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_for_input_with_idle @ 0x11AA8
 *
 * Waits for a key on the battle map and returns its scan code (enum
 * bios_scancode, zero-extended to int).
 *
 * While the BIOS keyboard buffer is empty, every pass of the polling loop
 * advances the palette-cycle animation and, when the BIOS timer tick differs
 * from the tick of the last redraw, redraws the battle frame with
 * fd2_composite_battle_frame (at most one redraw per 18.2 Hz tick, which
 * keeps the battle map animating while the game waits). The tick of the last
 * redraw is kept in data_fd2_input_idle_last_rendered_tick_word across calls.
 *
 * Once a key is waiting it is read with INT 16h AH=10h through the shared
 * REGS block data_fd2_input_int16_regs, and the scan code the BIOS leaves in
 * AH is folded: keypad Enter and Insert become Enter, Delete becomes Esc.
 * The folded code also stays in the AH byte of the REGS block.
 * ---------------------------------------------------------------- */
int fd2_wait_for_input_with_idle(void)
{
    while (fd2_check_keyboard_buffer_nonempty() == 0) {
        fd2_update_palette_cycle_anim();
        /* One read of the tick serves both the store and the comparison
         * (0x11AC6-0x11AD9: the AX that is stored is the AX that is
         * sign-extended and compared), hence the assignment inside the
         * condition. Nothing reads the stored copy. */
        if ((data_fd2_input_idle_current_bios_tick_word = (int16)BIOS_TICK_WORD)
            != data_fd2_input_idle_last_rendered_tick_word) {
            fd2_composite_battle_frame(0);
            /* Read again: a tick that passed during the redraw is not
             * redrawn for (0x11AE7-0x11AEF). */
            data_fd2_input_idle_last_rendered_tick_word = (int16)BIOS_TICK_WORD;
        }
    }

    data_fd2_input_key_input_mode = BIOS_KBD_READ_EXTENDED_KEY;
    int386(INT_BIOS_KEYBOARD, &data_fd2_input_int16_regs,
           &data_fd2_input_int16_regs);

    /* The scan code is now in the AH byte of the REGS block. */
    if (data_fd2_input_key_input_mode == SCANCODE_KEYPAD_ENTER
        || data_fd2_input_key_input_mode == SCANCODE_INSERT) {
        data_fd2_input_key_input_mode = SCANCODE_ENTER;
    }
    if (data_fd2_input_key_input_mode == SCANCODE_DELETE) {
        data_fd2_input_key_input_mode = SCANCODE_ESC;
    }
    return (int)(uint32)data_fd2_input_key_input_mode;
}

/* ----------------------------------------------------------------
 * fd2_wait_for_action_target_input @ 0x115B6
 *
 * Lets the player move the battle cursor to pick the target tile of an
 * action, and returns TARGET_RESULT_CONFIRMED when the confirm key (Enter
 * or Space) accepts the cursor tile, TARGET_RESULT_CANCELLED on Esc. The
 * cursor tile itself is the result: the caller reads
 * data_fd2_battle_cursor_world_x and data_fd2_battle_cursor_world_y.
 *
 * candidates holds n_candidates indices into the runtime char array (one
 * byte each). When n_candidates is not 0 the cursor first pans to
 * candidates[0], and Z or keypad 5 pans to the next candidate, wrapping
 * around after the last. A unit whose form_id is UNIT_SWAMP_MONSTER is
 * made current without moving the cursor. The arrow keys move the cursor
 * one tile and play COMMON_SFX_CURSOR_MOVE.
 *
 * mode decides when the confirm key accepts the cursor tile; otherwise the
 * key is ignored:
 * - TEAM_FILTER_ENEMY .. TEAM_FILTER_PLAYER (0-3): the tile is inside the
 *   marked range (its battle_tile.range_mark is not
 *   BATTLE_TILE_NOT_IN_RANGE) and fd2_scan_chars_within_manhattan_range,
 *   given mode as its team filter, counts at least one unit around it.
 *   The scan reaches the effect area shown by
 *   data_fd2_battle_cursor_overlay_mode: a mode above
 *   CURSOR_OVERLAY_CURSOR_ONLY is CURSOR_OVERLAY_AREA_0 + area, so the
 *   mode minus 1 is the area + 1, and the scan counts units closer than
 *   that.
 * - TARGET_SELECT_MARKED_TILE: the tile is inside the marked range.
 * - TARGET_SELECT_CANCEL_ONLY: never; the player can only cancel.
 * - TARGET_SELECT_TELEPORT_DEST: n_candidates is not a count but the index
 *   of the unit being teleported, and there are no candidates. The tile
 *   must hold no living unit other than that one (units of every team
 *   count), and the unit must be able to enter its terrain: the movement
 *   cost row of its job_id, of JOB_SWORDSMAN for CHAR_DAKSE, or of
 *   JOB_DRAGON_KNIGHT for a flying unit (fd2_check_char_is_flying, checked
 *   last), is not MOVEMENT_COST_IMPASSABLE for the tile's terrain class.
 *   The marked range is not consulted.
 * ---------------------------------------------------------------- */
int /* enum target_select_result */ fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_candidates,
                                      uint8 *candidates)
{
    uint32 candidate_idx;   /* ESI: fd2_wait_for_input_v2 compares its first tick with it (see that header) */
    uint32 teleport_char_idx;
    uint32 scan_range;
    uint8 occupied;
    tile_info tile;
    uint32 char_idx;
    int scancode;
    uint8 job;
    uint8 *move_cost;
    uint32 i;
    runtime_char *unit;

    candidate_idx = 0;
    if (mode == TARGET_SELECT_TELEPORT_DEST) {
        teleport_char_idx = n_candidates;
        n_candidates = 0;
    }

    scan_range = data_fd2_battle_cursor_overlay_mode;
    if ((int)scan_range > (int)CURSOR_OVERLAY_CURSOR_ONLY) {
        scan_range = scan_range - 1;
    }

    /* The pan sits before the key loop and the loop is entered at its test
     * (0x115F0, 0x11624 JMP 0x117A9); Z and keypad 5 come back to it
     * (0x11788 JMP 0x115FD). */
    if (n_candidates == 0) goto wait_key;
    char_idx = candidates[0];

pan_to_candidate:
    if (data_fd2_battle_runtime_char_array_ptr[char_idx].form_id != UNIT_SWAMP_MONSTER) {
        fd2_pan_cursor_to_char(char_idx);
    }

wait_key:
    while ((scancode = fd2_wait_for_input_v2()) != SCANCODE_ESC) {
        if (scancode == SCANCODE_SPACE || scancode == SCANCODE_ENTER) {
            if (mode == TARGET_SELECT_TELEPORT_DEST) {
                occupied = 0;
                /* Every unit is checked, with no early exit; the unit's
                 * address is taken before it is compared with the teleported
                 * unit (0x11652-0x11668). */
                for (i = 0; (int)i < (int)data_fd2_battle_runtime_char_count; i++) {
                    unit = &data_fd2_battle_runtime_char_array_ptr[i];
                    if (i == teleport_char_idx) continue;
                    if ((uint32)unit->pos_x == data_fd2_battle_cursor_world_x
                        && (uint32)unit->pos_y == data_fd2_battle_cursor_world_y
                        && fd2_check_char_is_dead(i) == 0) {
                        occupied = 1;
                    }
                }
                if (occupied == 0) {
                    job = data_fd2_battle_runtime_char_array_ptr[teleport_char_idx].job_id;
                    if (data_fd2_battle_runtime_char_array_ptr[teleport_char_idx].form_id == CHAR_DAKSE) {
                        job = JOB_SWORDSMAN;
                    }
                    if (fd2_check_char_is_flying(teleport_char_idx) != 0) {
                        job = JOB_DRAGON_KNIGHT;
                    }
                    move_cost = fd2_get_movement_cost_table_for_job((uint32)job);
                    fd2_read_tile_attribute_at_pos(
                        data_fd2_battle_cursor_world_x,
                        data_fd2_battle_cursor_world_y, &tile);
                    if (move_cost[tile.attr.terrain_class] != MOVEMENT_COST_IMPASSABLE) {
                        return TARGET_RESULT_CONFIRMED;
                    }
                }
            } else if (mode != TARGET_SELECT_CANCEL_ONLY
                       && data_fd2_battle_tile_map_ptr->tiles[
                              data_fd2_battle_cursor_world_y * data_fd2_battle_map_width_tiles
                              + data_fd2_battle_cursor_world_x].range_mark != BATTLE_TILE_NOT_IN_RANGE) {
                if (mode == TARGET_SELECT_MARKED_TILE
                    || fd2_scan_chars_within_manhattan_range(
                           data_fd2_battle_cursor_world_x,
                           data_fd2_battle_cursor_world_y,
                           scan_range, 0, mode) != 0) {
                    return TARGET_RESULT_CONFIRMED;
                }
            }
        } else if ((scancode == SCANCODE_Z || scancode == SCANCODE_KEYPAD_5)
                   && n_candidates != 0) {
            candidate_idx++;
            if (candidate_idx == n_candidates) {
                /* Wraps to 0 with an XOR (0x1177E XOR ESI,EBP). */
                candidate_idx ^= n_candidates;
            }
            char_idx = candidates[candidate_idx];
            goto pan_to_candidate;
        } else if (scancode == SCANCODE_UP) {
            /* Each arrow branch plays the sound itself: the original has
             * one copy of the call that the other three jump to (0x11797),
             * and the loop has no continue, so its test is at the bottom
             * (0x117A9). */
            fd2_cursor_move_up();
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        } else if (scancode == SCANCODE_DOWN) {
            fd2_cursor_move_down();
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        } else if (scancode == SCANCODE_LEFT) {
            fd2_cursor_move_left();
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        } else if (scancode == SCANCODE_RIGHT) {
            fd2_cursor_move_right();
            fd2_play_sfx_with_handle(
                (uint32)data_fd2_audio_fdother_sfx_bank_buf_ptr, COMMON_SFX_CURSOR_MOVE, 1);
        }
    }
    return TARGET_RESULT_CANCELLED;
}

/* ----------------------------------------------------------------
 * Data definitions
 * ---------------------------------------------------------------- */

/* data_fd2_input_idle_current_bios_tick_word @ 0x539F0  (zero-bss)
 *
 * BIOS timer tick (BIOS_TICK_WORD) read by the latest pass of the polling
 * loop of fd2_wait_for_input_with_idle. Write-only: the pass stores the tick
 * here (MOV [0x539F0],AX @ 0x11AC9) and compares the same register value,
 * sign-extended (MOVSX EDX,AX @ 0x11ACF), with
 * data_fd2_input_idle_last_rendered_tick_word; no instruction of the game
 * reads this word back.
 * Zero-initialized in BSS; first touched by a runtime write. */
int16 data_fd2_input_idle_current_bios_tick_word;

/* data_fd2_input_idle_last_rendered_tick_word @ 0x539F2  (zero-bss)
 *
 * BIOS timer tick (BIOS_TICK_WORD) read right after the last battle-frame
 * redraw of fd2_wait_for_input_with_idle. Every pass of its polling loop
 * compares the current tick with this word (MOVSX EAX,word ptr [0x539F2]
 * @ 0x11AD2); when they differ it redraws the frame and stores the tick read
 * after the redraw here (0x11AEC-0x11AEF), which paces the redraws at the
 * 18.2 Hz tick rate. The value persists across calls.
 * Zero-initialized in BSS; first touched by a runtime write. */
int16 data_fd2_input_idle_last_rendered_tick_word;

/* data_fd2_engine_wait_one_bios_tick_last_seen @ 0x53A0C  (zero-bss)
 *
 * Private 1-tick frame-pacer state for fd2_wait_one_bios_tick: caches the
 * last-observed BIOS midnight-tick (0:046C, 18.2 Hz). The function spins
 * while the live tick equals this cached value, then stores the new tick
 * here so the next call waits for the following tick (~55 ms step). The
 * tick is read sign-extended to 32 bits (asm: MOVSX EAX,word ptr [0x46C])
 * and the full 32-bit EAX is compared/stored as a dword (CMP EAX,dword
 * ptr [0x53A0C] / MOV [0x53A0C],EAX), so a low word of 0xFFFF caches as
 * 0xFFFFFFFF. Only read/written by fd2_wait_one_bios_tick.
 * Zero-initialized in BSS; first touched by a runtime write. */
int32 data_fd2_engine_wait_one_bios_tick_last_seen;

/* data_fd2_engine_wait_n_bios_ticks_last_seen @ 0x53A2C  (zero-bss)
 *
 * Start-of-wait BIOS tick (0:046C, 18.2 Hz, about 55 ms a tick) of
 * fd2_wait_n_bios_ticks. On entry the function stores the current tick
 * here and spins until the live tick has advanced by at least n_ticks
 * from it; on the way out it stores the tick once more. That last value
 * is never read: the next call overwrites it on entry (0x17ABF) before
 * the first read (0x17ACC). The tick is read sign-extended to 32 bits
 * (MOVSX at 0x17ABC and 0x17AE4) and the whole EAX is stored and read
 * back as a dword, so a tick word of 0xFFFF is held as 0xFFFFFFFF.
 * Only read/written by fd2_wait_n_bios_ticks.
 * Zero-initialized in BSS; first touched by a runtime write. */
int32 data_fd2_engine_wait_n_bios_ticks_last_seen;

/* data_fd2_input_key_input_mode (orig 0x53A8E) is byte 1 (AH / scancode) of the
 * shared union REGS data_fd2_input_int16_regs (home life/main.c); it is a macro
 * over that union in input.h, NOT a standalone global -- see the input.h
 * comment for why the two byte aliases must share one REGS scratch (the linker
 * is free to separate two independent uint8 globals, which breaks the vendor
 * union-REGS overlap and silently kills both SFX and keyboard input).
 * Every input-wait routine writes 0x10 here (INT 16h AH=10h "read enhanced
 * keyboard" preset), calls int386(0x16, (union REGS *)&data_fd2_input_last_key_pressed,
 * ...), then reads the AH scancode back from this same byte and remaps special
 * scancodes (SCANCODE_KEYPAD_ENTER / SCANCODE_INSERT -> SCANCODE_ENTER;
 * SCANCODE_DELETE -> SCANCODE_ESC). */

/* data_fd2_dialog_blink_phase_oscillator @ 0x53C13  (zero-bss)
 *
 * Dialog cursor/border blink-phase counter. A small free-running phase index
 * advanced off the BIOS midnight tick (0:046C) and read by the dialog repaint
 * code to alternate the selected corner/box sprite frame, producing the
 * highlight-blink animation. Accessed only as a 32-bit dword at every site
 * (asm: INC dword ptr [0x53C13] / CMP dword ptr [0x53C13],imm /
 * MOV dword ptr [0x53C13],0).
 *
 * Two writers with different wrap moduli share this one counter:
 *   - fd2_wait_input_with_dialog_repaint (settings/options dialog): increments
 *     once per >3-tick step and wraps 0<->1 (CMP ...,2), so the selected
 *     border corner toggles between sprite frame A and A+1.
 *   - fd2_dialog_yes_no_prompt_loop (text / Yes-No prompt): increments once
 *     per >=2-tick step and wraps 0..3 (CMP ...,4); the Yes/No highlight uses
 *     value/2 as its 0/1 frame offset, and the value is reset to 0 on both
 *     exit paths (Esc -> return -1, confirm -> return 1).
 * Read-only consumer fd2_repaint_settings_dialog_borders adds this value to a
 * sprite index for the currently-selected corner.
 * Zero-initialized in BSS; first touched by a runtime read-modify-write. */
int32 data_fd2_dialog_blink_phase_oscillator;

/* data_fd2_dialog_blink_phase_oscillator_tick_latch @ 0x53C17  (zero-bss)
 *
 * Tick reference for the dialog-blink oscillator's step divider. Latches the
 * BIOS midnight tick counter (0:046C) at the moment the oscillator above last
 * advanced; the repaint loops gate the next advance on
 * (signed) (BIOS_tick - this_latch) crossing their step threshold.
 * Accessed only as a 32-bit dword at every site (asm:
 * SUB EAX,dword ptr [0x53C17] / MOV [0x53C17],EAX with the tick sign-extended
 * via CWDE/MOVSX), and the difference is compared with signed jumps (JG/JGE),
 * so the divider re-arms correctly across the day rollover.
 *
 * Both writers of the partner counter (0x53C13) share this latch:
 *   - fd2_wait_input_with_dialog_repaint: re-latches once the diff exceeds 3.
 *   - fd2_dialog_yes_no_prompt_loop:    re-latches once the diff reaches 2.
 * Zero-initialized in BSS; the first loop entry reads 0, which forces an
 * immediate advance + latch of the current tick. */
uint32 data_fd2_dialog_blink_phase_oscillator_tick_latch;

/* data_fd2_ui_recruitment_screen_repaint_tick_latch @ 0x54127  (zero-bss)
 *
 * Tick reference for the recruitment screen's throttled repaint. Latches the
 * BIOS midnight tick counter (0:046C) at the moment the recruitment select
 * screen was last redrawn; the wait-for-input loop repaints (and blits the
 * composed frame to 0xA0000) only when the current tick differs from this
 * latch, so the screen refreshes at most once per BIOS tick.
 * Accessed only as a 32-bit dword at both sites (asm:
 * CMP EAX,dword ptr [0x54127] / MOV [0x54127],EAX with the tick sign-extended
 * via MOVSX from word [0x46C]); the C code compares and stores the
 * sign-extended tick word.
 *
 * Single writer/reader fd2_wait_input_with_recruitment_repaint:
 *   - reads the latch each iteration to decide whether to repaint;
 *   - re-latches the current tick right before it repaints.
 * Zero-initialized in BSS; the first loop entry reads 0, which (unless the
 * BIOS tick is also 0) forces an immediate repaint + latch of the current
 * tick. */
int32 data_fd2_ui_recruitment_screen_repaint_tick_latch;

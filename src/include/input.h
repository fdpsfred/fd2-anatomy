#ifndef INPUT_H
#define INPUT_H

#include "common.h"
#include <i86.h>   /* union REGS for the shared int386 INT-call scratch below */

/* Types, constants, globals and prototypes of the src/input/ subsystem. */

/* Values written into data_fd2_input_int16_regs before int386. INT 10h takes
 * AX: AH = 0 (set video mode) and AL = the mode, so the AX value is the mode
 * number. INT 16h takes the function number in AH. */
enum bios_service_value {
    VIDEO_MODE_TEXT_80X25      = 0x03,
    VIDEO_MODE_VGA_320X200     = 0x13,
    BIOS_KBD_READ_EXTENDED_KEY = 0x10
};

/* Keyboard scan codes as INT 16h AH=10h (BIOS_KBD_READ_EXTENDED_KEY) leaves
 * them in AH, i.e. in data_fd2_input_key_input_mode. The key-reading wait
 * routines of src/input/input.c fold SCANCODE_KEYPAD_ENTER and
 * SCANCODE_INSERT into SCANCODE_ENTER and SCANCODE_DELETE into SCANCODE_ESC
 * before they return this byte. */
enum bios_scancode {
    SCANCODE_ESC          = 0x01,
    SCANCODE_ENTER        = 0x1C,
    SCANCODE_G            = 0x22,
    SCANCODE_Z            = 0x2C,
    SCANCODE_SPACE        = 0x39,
    SCANCODE_F1           = 0x3B,
    SCANCODE_F2           = 0x3C,
    SCANCODE_HOME         = 0x47, /* also keypad 7 */
    SCANCODE_UP           = 0x48, /* also keypad 8 */
    SCANCODE_PAGE_UP      = 0x49, /* also keypad 9 */
    SCANCODE_LEFT         = 0x4B, /* also keypad 4 */
    SCANCODE_KEYPAD_5     = 0x4C,
    SCANCODE_RIGHT        = 0x4D, /* also keypad 6 */
    SCANCODE_DOWN         = 0x50, /* also keypad 2 */
    SCANCODE_INSERT       = 0x52, /* also keypad 0 */
    SCANCODE_DELETE       = 0x53, /* also keypad . */
    SCANCODE_KEYPAD_ENTER = 0xE0  /* AH of keypad Enter (and keypad /) */
};

/* Mode argument of fd2_wait_for_action_target_input: when the confirm key
 * accepts the cursor tile. A value below TARGET_SELECT_MARKED_TILE is an
 * enum team_filter value: the tile must lie in the marked range and
 * fd2_scan_chars_within_manhattan_range, given that filter, must find a unit
 * around it. */
enum target_select_mode {
    TARGET_SELECT_MARKED_TILE   = 4, /* any tile inside the marked range */
    TARGET_SELECT_CANCEL_ONLY   = 5, /* never accepted: the player can only cancel */
    TARGET_SELECT_TELEPORT_DEST = 6  /* teleport destination of the unit in the 2nd argument: no other living unit on it, terrain the unit can enter */
};

/* Return value of fd2_wait_for_action_target_input. */
enum target_select_result {
    TARGET_RESULT_CANCELLED = -1, /* Esc (or Delete) */
    TARGET_RESULT_CONFIRMED = 1   /* the confirm key accepted the cursor tile */
};

/* ---- globals ---- */
extern int32  data_fd2_ui_recruitment_screen_repaint_tick_latch;         /* 0x54127 */

extern int16  data_fd2_input_idle_current_bios_tick_word;               /* 0x539F0 */
extern int16  data_fd2_input_idle_last_rendered_tick_word;               /* 0x539F2 */
/* Shared INT 10h/16h REGS scratch (orig 0x53A8D), one 28-byte union REGS. The
 * game casts &data_fd2_input_last_key_pressed to union REGS* and hands it to
 * int386(); last_key aliases byte 0 (AL / ASCII), input_key_mode aliases byte 1
 * (AH / scancode). They MUST be two adjacent bytes of ONE scratch: int386 reads/
 * writes the whole REGS and the AH result must land at last_key+1. Emitting them
 * as two separate uint8 globals lets the linker (a) drop input_key_mode far from
 * byte 1 and (b) place data_fd2_audio_sfx_driver_available_flag exactly at byte 1,
 * where `*(uint16*)&last_key = AX` clobbers it (= dead SFX) while the scancode
 * lands in the wrong byte (= dead keyboard). Macros over one union REGS preserve
 * the vendor union-REGS overlap and keep all call sites unchanged. */
extern union REGS data_fd2_input_int16_regs;                           /* 0x53A8D */
#define data_fd2_input_last_key_pressed (data_fd2_input_int16_regs.h.al)
#define data_fd2_input_key_input_mode   (data_fd2_input_int16_regs.h.ah)

extern int32  data_fd2_engine_wait_one_bios_tick_last_seen;             /* 0x53A0C */
extern int32  data_fd2_engine_wait_n_bios_ticks_last_seen;              /* 0x53A2C */

/* ---- src/input/input.c ---- */
int fd2_check_keyboard_buffer_nonempty(void);
void fd2_clear_keyboard_buffer(void);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_clear_keyboard_buffer modify [eax ebx ecx edx];
uint16 fd2_read_bios_midnight_tick(void);
void fd2_wait_one_bios_tick(void);
void fd2_wait_n_bios_ticks(uint32 n_ticks);
int fd2_wait_for_input_with_idle(void);
int fd2_wait_for_input_dialog_with_blink(uint32 animated_cursor_mode);
void fd2_wait_ticks_or_keypress_with_palette(uint32 max_ticks);
int fd2_wait_for_input_v2(void);
int /* enum target_select_result */ fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_candidates, uint8 *candidates);
int fd2_wait_input_with_dialog_repaint(uint32 sprite_groups, uint32 disabled_flags);
void fd2_wait_input_with_status_panel_repaint(uint32 char_idx);
int fd2_wait_input_with_chapter_dialog_blink(uint32 /* enum menu_panel_mode */ mode);
int fd2_wait_input_with_recruitment_repaint(uint32 panel_buf, int32 required_count, uint32 sel_state, int32 cursor_idx);

#endif /* INPUT_H */

/*
 * replay.c -- deterministic input driver for the FD2 replay harness.
 *
 * Replay build only (-DFD2_REPLAY). Reads a text command script (SCRIPT.TXT,
 * staged into the EXE cwd by tools/fd2_play/run_play.py) and drives the
 * unmodified game input path by injecting scancodes into the BIOS keyboard
 * ring. Because a key is made available before each wait, the game's
 * "while (buffer empty) { idle animation }" loops run zero iterations -- so
 * the BIOS-tick-paced idle animation and its blink RNG draws are skipped,
 * making each run deterministic.
 *
 * Script commands (one per line; '#' = comment):
 *   SEED <hex16>          set data_fd2_shared_rng_seed
 *   KEY  <hexSc> [hexAsc] inject one keystroke (scancode, optional ascii)
 *   CAP                   dump a checkpoint (auto-numbered FBnn/STnn)
 *   INITCH <hexCh>        run a chapter init handler, capture, exit
 *   UNTILMAIN             inject Enter until the battlefield input wait
 *   TOEMPTY               move the battlefield cursor onto an empty tile
 *   WAITTURN              inject 'G' whenever polled until the turn counter
 *                         changes and the battlefield input wait is reached
 *   DUMPMEM               write the loaded battle-state heap blocks to MEM.BIN
 *   END                   write DONE.TXT and exit
 * EOF behaves like END.
 *
 * Hooked from src/ at three gated call sites (all #ifdef FD2_REPLAY):
 *   life/main.c          fd2_replay_init() before the main loop + pinned warm-up
 *   input/input.c        fd2_replay_pump() in fd2_check_keyboard_buffer_nonempty
 *   anim/aniend.c,
 *   save/save.c          fd2_replay_pump() before the two non-polling reads
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "fd2.h"
#include "playharn.h"

#define SCRIPT_NAME  "SCRIPT.TXT"
#define MAX_LINE     64
#define MAX_CAP      99

static FILE         *g_script = (FILE *)0;
static int           g_active = 0;
static int           g_cap_idx = 0;
static unsigned long g_hb_seq = 0;
static uint32        g_vtick = 0;
static int           g_init_guard = 0;

/* Multi-pump commands: a command that keeps injecting keys across several
 * game polls until its goal state holds, then hands over to the next line. */
#define MODE_LINE       0
#define MODE_UNTILMAIN  1
#define MODE_TOEMPTY    2
#define MODE_WAITTURN   3
#define MODE_KEY_LIMIT  400            /* keys per multi-pump command */
static int           g_mode = MODE_LINE;
static int           g_mode_keys = 0;
static int           g_dir = 0;        /* TOEMPTY: index into g_dir_sc */
static int           g_last_x = -1;
static int           g_last_y = -1;
static const uint8   g_dir_sc[4] = { 0x4D, 0x50, 0x4B, 0x48 }; /* R D L U */
static uint32        g_last_param = 0;
static uint32        g_wait_turn = 0;  /* WAITTURN: turn counter at start */

/*
 * Log every change of data_fd2_dialog_last_action_text_id_param (the number
 * substituted into the next dialog text) to PARAM.TXT. The deployment screen's
 * required-member gate (fd2_require_char_id_in_active_party) sets it to the
 * missing member's char_id + 1 before showing its refusal dialog, so the host
 * learns which member a chapter requires from the game itself.
 */
static void log_param_change(void)
{
    FILE *f;
    if (data_fd2_dialog_last_action_text_id_param == g_last_param) {
        return;
    }
    g_last_param = data_fd2_dialog_last_action_text_id_param;
    f = fopen("PARAM.TXT", "a");
    if (f != (FILE *)0) {
        fprintf(f, "PARAM %lX\n", (unsigned long)g_last_param);
        fclose(f);
    }
}

/*
 * Deterministic virtual clock (see common.h BIOS_TICK_* under FD2_REPLAY).
 * Monotonic, advances one step per read. Replaces the wall-clock BDA tick so
 * animation phases and frame-pacing are reproducible run to run.
 */
uint32 fd2_replay_tick(void)
{
    return ++g_vtick;
}

/*
 * Inject one keystroke into the BIOS keyboard ring. The ring is 16 two-byte
 * slots at 0x40:0x1E..0x3D (flat 0x41E..0x43D), each (scancode<<8)|ascii;
 * head/tail (flat 0x41A/0x41C) are byte offsets from segment 0x40 (flat
 * 0x400). int386(0x16) reflects to the real-mode BIOS, which reads this same
 * ring -- the game's own fd2_clear_keyboard_buffer touches it via the flat
 * BDA the same way. Only called when the ring is empty, so no full check.
 */
static void kbd_inject(uint8 scancode, uint8 ascii)
{
    uint16 tail = BIOS_KBD_TAIL;
    FILE *log = fopen("KEYLOG.TXT", "a");
    if (log != (FILE *)0) {
        fprintf(log, "KEY %02X %02X\n", (unsigned)scancode, (unsigned)ascii);
        fclose(log);
    }
    *(volatile uint16 *)(0x400uL + tail) =
        (uint16)(((uint16)scancode << 8) | (uint16)ascii);
    tail = (uint16)(tail + 2);
    if (tail >= 0x3E) {
        tail = 0x1E;
    }
    BIOS_KBD_TAIL = tail;
}

void fd2_play_heartbeat(const char *tag)
{
    FILE *f = fopen("HB.TXT", "w");
    if (f != (FILE *)0) {
        fprintf(f, "%lu %s\n", ++g_hb_seq, tag);
        fclose(f);
    }
}

#ifdef FD2_COV
/* Coverage build (build_replay.py --cov): WPP386 -ep calls __PRO on every
 * function entry, which sets a bit per (return address >> 2) in this bitmap
 * (tools/fd2_diff/make_pro_obj.py). COV.BIN = runtime address of a reference
 * function (to undo the DOS4GW relocation against the link map) + bitmap.
 * The bitmap is defined by that generated object under its C name. */
FD2_EXTERN_C_BEGIN
extern unsigned char fd2cov_bitmap[0x10000];
FD2_EXTERN_C_END
static void dump_cov(void)
{
    uint32 ref = (uint32)fd2_advance_rng_state;
    FILE *f = fopen("COV.BIN", "wb");
    if (f != (FILE *)0) {
        fwrite(&ref, 1, 4, f);
        fwrite(fd2cov_bitmap, 1, sizeof fd2cov_bitmap, f);
        fclose(f);
    }
}
#endif

static void replay_finish(void)
{
    FILE *f;
    if (g_script != (FILE *)0) {
        fclose(g_script);
        g_script = (FILE *)0;
    }
#ifdef FD2_COV
    dump_cov();
#endif
    f = fopen("DONE.TXT", "w");
    if (f != (FILE *)0) {
        fprintf(f, "done\n");
        fclose(f);
    }
    exit(0);
}

/*
 * Abort the run with a reason (DONE.TXT is still written so the host sees a
 * clean finish; the reason lands in FAIL.TXT).
 */
static void replay_fail(const char *why)
{
    FILE *f = fopen("FAIL.TXT", "w");
    if (f != (FILE *)0) {
        fprintf(f, "%s\n", why);
        fclose(f);
    }
    replay_finish();
}

/*
 * True while the game waits for a command on the battlefield. The chapter
 * dispatchers clear data_fd2_ui_play_active_flag around the town menus and
 * the chapter init handler and set it again before main's inner loop calls
 * fd2_game_main_loop, so after a title menu choice this holds first at the
 * battlefield input wait. It also holds on the title screen: the flag starts
 * as 1 and fd2_title_attract_and_main_menu allocates a two-record
 * runtime_char array. A script must confirm the title menu choice before it
 * uses UNTILMAIN.
 */
static int at_battlefield(void)
{
    return data_fd2_ui_play_active_flag == 1
        && data_fd2_battle_runtime_char_array_ptr != (runtime_char *)0;
}

/*
 * One step of a multi-pump command. Returns 1 when it injected a key (the
 * pump must return to let the game read it), 0 when the goal holds and the
 * script may advance.
 */
static int mode_step(void)
{
    if (g_mode == MODE_UNTILMAIN) {
        if (at_battlefield()) {
            g_mode = MODE_LINE;
            return 0;
        }
        if (++g_mode_keys > MODE_KEY_LIMIT) {
            replay_fail("UNTILMAIN key limit");
        }
        fd2_play_heartbeat("UNTILMAIN");
        kbd_inject(0x1C, 0x0D);
        return 1;
    }
    if (g_mode == MODE_WAITTURN) {
        /* The NPC/enemy phases run with the play-active flag cleared and the
         * new turn bumps the counter, so both hold first at the next player
         * turn's input wait. */
        if (at_battlefield() && data_fd2_battle_turn_counter != g_wait_turn) {
            g_mode = MODE_LINE;
            return 0;
        }
        /* 'G' (0x22) is a no-op at the battlefield input wait and advances
         * any dialog page (not a yes/no prompt), so mid-turn story dialogs
         * and level-up messages move on; the original side gets the same key typed repeatedly. */
        if (++g_mode_keys > MODE_KEY_LIMIT) {
            fd2_play_capture(g_cap_idx);   /* show where it is stuck */
            replay_fail("WAITTURN key limit");
        }
        fd2_play_heartbeat("WAITTURN");
        kbd_inject(0x22, 0x67);
        return 1;
    }
    if (g_mode == MODE_TOEMPTY) {
        int x = (int)data_fd2_battle_cursor_world_x;
        int y = (int)data_fd2_battle_cursor_world_y;
        if (!at_battlefield()) {
            replay_fail("TOEMPTY outside the battlefield");
        }
        if (fd2_find_char_at_cursor_pos() == -1) {
            g_mode = MODE_LINE;
            return 0;
        }
        if (x == g_last_x && y == g_last_y) {
            g_dir = (g_dir + 1) & 3;   /* blocked at a map edge: turn */
        }
        g_last_x = x;
        g_last_y = y;
        if (++g_mode_keys > MODE_KEY_LIMIT) {
            replay_fail("TOEMPTY key limit");
        }
        fd2_play_heartbeat("TOEMPTY");
        kbd_inject(g_dir_sc[g_dir], 0);
        return 1;
    }
    return 0;
}

/*
 * MEM.BIN: the heap blocks a battle load restores, for the original-vs-
 * rebuild state differential (tools/fd2_diff). Each block is an 8-byte
 * space-padded name, a u32 length, then the bytes. Lengths follow the
 * game's own sizing: tile-event table 0x8A3 and roster 0xA00 (their mallocs
 * in fd2_load_save_and_init_engine), runtime_char x party count, 0x20
 * consumed-event flags, and the tile map's 4-byte header + w*h 4-byte cells
 * (fd2_battle_reset_tile_transient_state walks the same extent).
 */
static void dump_block(FILE *f, const char *name, uint32 addr, uint32 len)
{
    char tag[8];
    int k;
    for (k = 0; k < 8; k++) {
        tag[k] = ' ';
    }
    for (k = 0; k < 8 && name[k] != '\0'; k++) {
        tag[k] = name[k];
    }
    fwrite(tag, 1, 8, f);
    fwrite(&len, 1, 4, f);
    if (addr != 0 && len != 0) {
        fwrite((void *)addr, 1, len, f);
    }
}

static void dump_mem(void)
{
    FILE *f = fopen("MEM.BIN", "wb");
    uint8 *map;
    uint32 map_len = 0;
    if (f == (FILE *)0) {
        return;
    }
    map = (uint8 *)data_fd2_battle_tile_map_ptr;
    if ((uint32)map > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY) {
        map_len = 4 + (uint32)map[0] * (uint32)map[2] * 4;
    }
    dump_block(f, "TILEEVT", (uint32)data_fd2_chapter_battle_setup_ptr, 0x8A3);
    dump_block(f, "ROSTER", data_fd2_shared_menu_party_roster_buffer_ptr, 0xA00);
    dump_block(f, "RUNCHAR", (uint32)data_fd2_battle_runtime_char_array_ptr,
               data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);
    dump_block(f, "CONSUMED", (uint32)data_fd2_chapter_event_state_ptr, 0x20);
    dump_block(f, "TILEMAP", (uint32)map, map_len);
    fclose(f);
}

void fd2_replay_init(void)
{
    g_vtick = 0;
    g_script = fopen(SCRIPT_NAME, "r");
    g_active = (g_script != (FILE *)0);
    fd2_play_heartbeat("init");
}

void fd2_replay_pump(void)
{
    char line[MAX_LINE];
    char cmd[16];
    unsigned sc, asc;

    if (g_active == 0) {
        return;
    }
    log_param_change();
    /* A key is still pending: let the game consume it before injecting more. */
    if (BIOS_KBD_TAIL != BIOS_KBD_HEAD) {
        return;
    }
    if (g_mode != MODE_LINE && mode_step() != 0) {
        return;
    }

    for (;;) {
        if (fgets(line, MAX_LINE, g_script) == (char *)0) {
            replay_finish();           /* EOF == END */
            return;                    /* not reached */
        }
        cmd[0] = '\0';
        if (sscanf(line, "%15s", cmd) != 1) {
            continue;                  /* blank line */
        }
        if (cmd[0] == '#') {
            continue;                  /* comment */
        }
        if (strcmp(cmd, "END") == 0) {
            replay_finish();
            return;                    /* not reached */
        }
        if (strcmp(cmd, "SEED") == 0) {
            sc = 0;
            sscanf(line, "%15s %x", cmd, &sc);
            data_fd2_shared_rng_seed = (uint16)sc;
            continue;
        }
        if (strcmp(cmd, "CAP") == 0) {
            if (g_cap_idx <= MAX_CAP) {
                fd2_play_capture(g_cap_idx);
            }
            g_cap_idx++;
            continue;
        }
        /* INITCH <hex-chapter-id>: invoke a chapter INIT handler through the
         * exact dispatch expression the game's main loop uses
         * (data_fd2_chapter_init_handler_table[current_chapter_id]()), so a
         * chapter's init cinematic can be exercised deterministically without
         * navigating the fragile CONTINUE/recruitment menu chain. The engine
         * is fully set up before the first pump (video/AIL/large+roster
         * buffers malloc'd in main() ahead of fd2_replay_init), and
         * fd2_load_chapter_battle_data rebuilds the runtime_char array from the
         * chapter's own FDFIELD data. The party roster is not loaded, so from
         * chapter 2 on the player slots are empty and a handler may never
         * return (chapter 2 pans the cursor to an empty slot that its
         * cutscene moved off the map). The
         * init handler's own dialog loops call fd2_replay_pump re-entrantly and
         * consume the KEY lines that follow this command; a one-shot guard
         * blocks re-entry. On return we capture and finish -- the interrupted
         * outer menu context is abandoned (we exit before unwinding to it). */
        if (strcmp(cmd, "INITCH") == 0) {
            unsigned ch = 0;
            sscanf(line, "%15s %x", cmd, &ch);
            fd2_play_heartbeat("INITCH");
            if (g_init_guard == 0 && ch < 30) {
                g_init_guard = 1;
                data_fd2_chapter_current_chapter_id = ch;
                data_fd2_chapter_init_handler_table[ch]();
                if (g_cap_idx <= MAX_CAP) {
                    fd2_play_capture(g_cap_idx);
                }
                g_cap_idx++;
                replay_finish();
            }
            return;                    /* not reached (replay_finish exits) */
        }
        if (strcmp(cmd, "DUMPMEM") == 0) {
            dump_mem();
            continue;
        }
        if (strcmp(cmd, "UNTILMAIN") == 0 || strcmp(cmd, "TOEMPTY") == 0) {
            fd2_play_heartbeat(cmd);
            g_mode = (cmd[0] == 'U') ? MODE_UNTILMAIN : MODE_TOEMPTY;
            g_mode_keys = 0;
            g_dir = 0;
            g_last_x = -1;
            g_last_y = -1;
            if (mode_step() != 0) {
                return;                /* let the game read this key */
            }
            continue;                  /* goal already holds */
        }
        if (strcmp(cmd, "KEY") == 0) {
            sc = 0;
            asc = 0;
            sscanf(line, "%15s %x %x", cmd, &sc, &asc);
            fd2_play_heartbeat(cmd);
            kbd_inject((uint8)sc, (uint8)asc);
            return;                    /* let the game read this key */
        }
        if (strcmp(cmd, "WAITTURN") == 0) {
            fd2_play_heartbeat(cmd);
            g_mode = MODE_WAITTURN;
            g_mode_keys = 0;
            g_wait_turn = data_fd2_battle_turn_counter;
            if (mode_step() != 0) {
                return;                /* let the game read this key */
            }
            continue;
        }
        /* unknown command -> ignore */
    }
}

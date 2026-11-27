#ifndef LIFE_H
#define LIFE_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/life/ subsystem. */

/* Result of fd2_main_menu_dispatcher, kept by main in menu_result. Any other
 * nonzero value also quits: fd2_main_menu_dispatcher passes on the nonzero
 * result of fd2_chapter_transition_menu. */
enum main_menu_result {
    MAIN_MENU_BACK = -1, /* show the title menu again: the save slot pick was cancelled (MENU_SELECT_CANCELLED) */
    MAIN_MENU_PLAY = 0,  /* run the play loop; main shows the title menu again while menu_result stays MAIN_MENU_PLAY */
    MAIN_MENU_QUIT = 1   /* leave the program; also set by main when the play loop ends the game */
};

/* Result of one pass of main's play loop: fd2_game_main_loop, or main itself
 * after the game-over sequence, or fd2_chapter_transition_menu after a won
 * battle (nonzero there also sets MAIN_MENU_QUIT). */
enum play_loop_result {
    PLAY_LOOP_QUIT     = -1, /* fd2_game_main_loop: leaving the battlefield was confirmed in the field menu */
    PLAY_LOOP_CONTINUE = 0,  /* stay in the play loop */
    PLAY_LOOP_TO_TITLE = 1   /* main after fd2_play_game_over_sequence: back to the title menu */
};

/* ---- globals ---- */
extern uint8  data_fd2_ui_play_active_flag;                             /* 0x51AAC */

/* save/load OOM message strings: three separate copies of the same text, one per allocation-failure path of fd2_load_save_and_init_engine */
extern const char data_fd2_string_save_load_oom_msg_load_pbuf[20];   /* 0x50004  " Out of Memory !!!\n" */
extern const char data_fd2_string_save_load_oom_msg_tile_event[20];  /* 0x50023  " Out of Memory !!!\n" */
extern const char data_fd2_string_save_load_oom_msg_runtime_char[20]; /* 0x50037  " Out of Memory !!!\n" */

/* ---- src/life/main.c ---- */
/* main() (the game C entry point, src/life/main.c @ 0x25BF4) is called by the
 * Watcom CRT startup; it is intentionally NOT prototyped here (declaring `main`
 * in a shared header is non-standard). SPECIAL CASE: it is the one game function
 * exempt from the project's `fd2_` prefix convention -- the C entry must be
 * literally `main` (CRT contract). Ghidra/src had named it fd2_main per that
 * convention; restored to `main` so the src-only FD2.EXE links. The TEST build
 * compiles src/life/main.c with -Dmain=fd2_main (tests/genbuild.py) to avoid a
 * duplicate-main with tests/testmain.c's runner main(). */
int /* enum main_menu_result */ fd2_main_menu_dispatcher(void);
void fd2_load_save_and_init_engine(void);

/* ---- tests/play ---- */
/* replay/capture harness (TEST build only, -DFD2_REPLAY).
 * Defined in tests/play/{replay,capture}.c; compiled into FD2RP.EXE only.
 * In a production build (no -DFD2_REPLAY) these decls and every call site
 * vanish, so FD2.EXE is byte-identical. */
#ifdef FD2_REPLAY
void fd2_replay_init(void);   /* load input script + pin rng warm-up */
void fd2_replay_pump(void);   /* inject next scripted key / run captures */
#endif

#endif /* LIFE_H */

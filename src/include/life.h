#ifndef LIFE_H
#define LIFE_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/life/ subsystem. */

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
int fd2_main_menu_dispatcher(void);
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

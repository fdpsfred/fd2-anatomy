#ifndef PLAYHARN_H
#define PLAYHARN_H

/*
 * playharn.h -- shared decls for the FD2 replay/capture harness.
 *
 * Guest-side code compiled ONLY into the replay build (FD2RP.EXE) via
 * tools/fd2_play/build_replay.py with -DFD2_REPLAY. NEVER linked into the
 * production FD2.EXE. ASCII-only; all emitted host files use DOS 8.3 names.
 *
 * The src/ hooks (fd2_replay_init / fd2_replay_pump) are declared in
 * src/include/life.h under #ifdef FD2_REPLAY; this header carries the
 * harness-internal decls shared between replay.c and capture.c.
 *
 * Include fd2.h first: it defines FD2_EXTERN_C_BEGIN / FD2_EXTERN_C_END, which
 * keep the harness's public functions under their C names when the C++
 * compiler builds them (the replay build fails on a public symbol with a C++
 * name, like the production build).
 */

FD2_EXTERN_C_BEGIN

/* Dump one checkpoint to the current dir (the run dir, the EXE cwd):
 *   FBnn.BIN  raw VGA mode-13h framebuffer (0xA0000, 64000 bytes)
 *   PALnn.BIN the 256-entry DAC palette (768 bytes)
 *   STnn.BIN  16 x int32 key-global header + the runtime_char records, 0x50
 *             bytes each, at most 64
 * idx is the capture sequence number (00..99). */
void fd2_play_capture(int idx);

/* Rewrite HB.TXT (fopen/fprintf/fclose) so the host poller can detect a hang
 * and name the last scripted step, mirroring the unit harness heartbeat. */
void fd2_play_heartbeat(const char *tag);

FD2_EXTERN_C_END

#endif /* PLAYHARN_H */

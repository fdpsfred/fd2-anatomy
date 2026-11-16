#ifndef CRT_H
#define CRT_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/crt/ subsystem. */

/* ---- src/crt/crt.c ---- */
int crt_equivalent_lx_chunk_read(int file_handle, int offset,
                                       uint8 mode, void *dest, uint32 length);
int crt_equivalent_lx_header_reader(char *path_or_base, uint8 mode_byte);
void *crt_equivalent_lx_module_loader(char *path, int flags,
                                            void *caller_buf);
void crt_equivalent_atexit_default_stub(void);
/* crt_equivalent_get_eflags @ 0x3ed58 — the 4-byte Watcom `_disable`
 * primitive the thunk @ 0x37f86 JMPs into (PUSHFD; POP EAX; CLI; RET).
 * Returns the prior EFLAGS in EAX and disables interrupts (CLI). Real
 * out-of-line function owning its own PUBDEF; the raw asm body is spliced
 * in from the same in-line #pragma aux helper as the thunk in
 * src/crt/crt.c. */
unsigned long crt_equivalent_get_eflags(void);
/* crt_equivalent_get_eflags_thunk @ 0x37f86 — Watcom `_disable` primitive
 * reached by the two AIL ISRs via near CALL. Returns the prior EFLAGS in
 * EAX and disables interrupts (CLI). Real out-of-line function; the raw
 * asm body is spliced in from an in-line #pragma aux helper in
 * src/crt/crt.c. */
unsigned long crt_equivalent_get_eflags_thunk(void);
/* crt_equivalent_fpe_default_handler @ 0x3d26e — SIGFPE / FPU-exception
 * default no-op handler (1-byte RET). Seeds the FPE dispatch slot @ 0x5283c;
 * invoked indirectly by __FPE_exception_ / __int7 when signal(SIGFPE, ...) was
 * never set. Address-taken (referenced as DATA from the slot), so it is a real
 * callable function. __cdecl void(int fpe_code); ignores the code and returns. */
void crt_equivalent_fpe_default_handler(int fpe_code);
/* crt_equivalent_matherr_default_thunk @ 0x4d340 — default value of the
 * user-matherr-handler slot @ 0x539A8. Read+CALLed by _matherr (PUSH exc;
 * CALL [0x539A8]; ADD ESP,4) before any diagnostic output; returns 0 ("not
 * handled") so _matherr runs its default path. Address-taken (the slot's
 * default contents, written by _set_matherr), so it is a real callable
 * function. Real out-of-line body tail-JMPs to the separate emit target
 * crt_equivalent_matherr_default_return_zero @ 0x4d8ea via an in-line
 * #pragma aux helper in src/crt/crt.c. __cdecl int(void *exc); ignores exc
 * and returns 0. */
int crt_equivalent_matherr_default_thunk(void *exc);

#endif /* CRT_H */

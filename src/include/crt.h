#ifndef CRT_H
#define CRT_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/crt/ subsystem. */

/* ---- src/crt/crt.c ---- */
/* Copies of the Watcom C runtime's default handlers; see src/crt/crt.c. */
void crt_equivalent_atexit_default_stub(void);                  /* 0x36DE3 */
void crt_equivalent_fpe_default_handler(int fpe_code);          /* 0x3D26E */
int crt_equivalent_matherr_default_thunk(void *exc);            /* 0x4D340 */
int crt_equivalent_matherr_default_return_zero(void *exc);      /* 0x4D8EA */

#endif /* CRT_H */

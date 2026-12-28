/*
 * crt.c -- four default handlers of the Watcom C runtime.
 *
 * In the original each of them is part of a library module:
 *   crt_equivalent_atexit_default_stub @ 0x36DE3
 *       CLIB3S exit.obj, __null_int23_exit
 *   crt_equivalent_fpe_default_handler @ 0x3D26E
 *       CLIB3S crwdata.obj, no public name
 *   crt_equivalent_matherr_default_thunk @ 0x4D340
 *       MATH387S __mtherr.obj, __matherr
 *   crt_equivalent_matherr_default_return_zero @ 0x4D8EA
 *       MATH387S matherr.obj, matherr
 * The same modules are linked into this build, and the runtime's function
 * pointers hold their addresses. The definitions here are copies that nothing
 * refers to, except that the third jumps to the fourth.
 */

#include "fd2.h"

/* The originals have no stack probe (PUSH n / CALL __CHK). */
#pragma off (check_stack)

/* ----------------------------------------------------------------
 * crt_equivalent_atexit_default_stub @ 0x36DE3
 *
 * Does nothing; the original is a single RET. It is the initial value of
 * the three function pointers that exit and _exit call when the program
 * ends: exit calls those at 0x527D8 and 0x527DC (0x36DE7, 0x36DED), _exit
 * those at 0x527DC and 0x527E0 (0x36DF9, 0x36DFF). No instruction stores
 * another address in them. The function has nothing to do with atexit.
 * ---------------------------------------------------------------- */
void crt_equivalent_atexit_default_stub(void)
{
    return;
}

/* ----------------------------------------------------------------
 * crt_equivalent_fpe_default_handler @ 0x3D26E
 *
 * Default handler of a floating-point exception: does nothing. The
 * original is a single RET. It is the initial value of the function
 * pointer at 0x5283C, which __FPE_exception_ (0x4D3D7, code pushed) and
 * __int7 (0x49FEB, code in EAX) call with the exception code. No
 * instruction stores another address in the pointer.
 * ---------------------------------------------------------------- */
void crt_equivalent_fpe_default_handler(int fpe_code)
{
    (void)fpe_code;
    return;
}

/* ----------------------------------------------------------------
 * crt_equivalent_matherr_default_return_zero @ 0x4D8EA
 *
 * Returns 0, which tells _matherr that the error was not handled. The only
 * reference to it is the jump of crt_equivalent_matherr_default_thunk.
 *
 * Original body (7 bytes): PUSH EBP; MOV EBP,ESP; XOR EAX,EAX; POP EBP; RET.
 * The C source below compiles to XOR EAX,EAX; RET, the same result without
 * the frame.
 *
 * Args (cdecl): exc -- the exception record; not read.
 *
 * Defined above the thunk: WPP386 requires a function named in a #pragma aux
 * code string to be defined before that #pragma.
 * ---------------------------------------------------------------- */
int crt_equivalent_matherr_default_return_zero(void *exc)
{
    (void)exc;
    return 0;
}

/* ----------------------------------------------------------------
 * crt_equivalent_matherr_default_thunk @ 0x4D340
 *
 * Default matherr handler: returns 0, "not handled". It is the initial value
 * of the function pointer at 0x539A8, which _matherr calls with the
 * exception record before anything else (0x4CCF9). On 0 _matherr writes its
 * message and sets errno; on any other value it skips both (0x4CD02-0x4CD04).
 * _set_matherr stores another handler, but nothing refers to that function.
 *
 * The original is the single instruction JMP 0x4D8EA, with no frame, so the
 * RET of the target goes straight back to _matherr. A C call would return
 * here first, so the jump is written as a #pragma aux code string.
 *
 * Args (cdecl): exc -- the exception record; not read.
 * ---------------------------------------------------------------- */
extern void crt_matherr_jmp_to_return_zero(void);
#pragma aux crt_matherr_jmp_to_return_zero = \
    "jmp crt_equivalent_matherr_default_return_zero" aborts;

/* The helper's `jmp` is the entire body and matches the original 5-byte
 * `JMP 0x4d8ea`. Both `aborts` attributes are there for the code generator
 * only: with `aborts` on the helper and on the thunk, and no `return`
 * statement, WPP386 9.5a emits nothing behind the jmp and gives no warning;
 * each of the three is needed, or an epilogue no path reaches follows the
 * jmp. The thunk does return to its caller, through the jmp target's RET;
 * nothing in src/ calls it, so no call site is compiled under the
 * attribute. */
#pragma aux crt_equivalent_matherr_default_thunk aborts;
int crt_equivalent_matherr_default_thunk(void *exc)
{
    (void)exc;
    crt_matherr_jmp_to_return_zero();
}

/*
 * crt.c — FD2-specific CRT-equivalent routines.
 *
 * These functions behave like Watcom CRT helpers but do not byte-match
 * any CLIB3S / MATH .obj, so they are re-emitted as FD2 rebuild source
 * rather than linked from the vendor library.
 *
 * Functions in this file:
 *   crt_equivalent_atexit_default_stub @ 0x36de3 (2 callers)
 *   crt_equivalent_fpe_default_handler @ 0x3d26e (2 callers)
 *   crt_equivalent_matherr_default_thunk @ 0x4d340 (1 caller)
 *   crt_equivalent_matherr_default_return_zero @ 0x4d8ea (0 callers)
 */

#include "fd2.h"

/* Every function in this file is probe-free in the original binary (no
 * PUSH n / CALL __CHK prologue -- verified 0x36de3/0x3d26e/0x4d340/
 * 0x4d8ea), i.e. the vendor compiled these CRT-equivalent units with
 * stack checking off. */
#pragma off (check_stack)

/* ----------------------------------------------------------------
 * crt_equivalent_atexit_default_stub @ 0x36de3  (2 callers)
 *
 * atexit default no-op handler. 1-byte RET stub. The Watcom CRT
 * initializes the three atexit chain slots @ 0x527d8 / 0x527dc / 0x527e0
 * with a pointer to this RET. When exit / _exit walk the chain via
 * CALL [0x527d8] (etc.), an empty slot lands on this stub and returns
 * immediately, so an unregistered atexit slot is a harmless no-op. When
 * the program calls atexit(fn), the slot is overwritten with fn instead.
 *
 * Its address is taken (referenced as DATA from the three atexit slots),
 * so it must remain a real, callable function — not folded away.
 *
 * __cdecl, no parameters, no return value: the original body is the
 * single instruction RET (no callee stack cleanup; callers do not adjust
 * ESP because nothing was pushed). No CALL inside, so there is no
 * EAX-tracking concern.
 * ---------------------------------------------------------------- */
void crt_equivalent_atexit_default_stub(void)
{
    return;
}

/* ----------------------------------------------------------------
 * crt_equivalent_fpe_default_handler @ 0x3d26e  (2 callers)
 *
 * SIGFPE / FPU-exception default no-op handler. 1-byte RET stub. The
 * Watcom CRT seeds the FPE-handler dispatch slot @ 0x5283c with a pointer
 * to this RET. The exception deliverers invoke the slot indirectly:
 *   __FPE_exception_ @ 0x4d3d6 : PUSH EAX; CALL [0x5283c]; ADD ESP,4
 *   __int7           @ 0x49feb : MOVZX EAX,AH; CALL [0x5283c]
 * If the program never called signal(SIGFPE, fn), the slot still points
 * here and the indirect CALL lands on this stub, which returns at once,
 * making an unhandled FPU exception a harmless no-op. When the program
 * calls signal(SIGFPE, fn), the slot is overwritten with fn instead.
 *
 * Its address is taken (referenced as DATA from the dispatch slot
 * @ 0x5283c), so it must remain a real, callable function — not folded
 * away.
 *
 * __cdecl void(int fpe_code): the FPE code is the argument the deliverer
 * supplies (pushed by __FPE_exception_ as a cdecl stack arg; placed in
 * EAX by __int7). The original body is the single instruction RET — it
 * neither reads the argument nor cleans the stack (plain RET, not RET 4),
 * so the cdecl caller is responsible for reclaiming the pushed arg, which
 * __FPE_exception_ does via ADD ESP,4. No CALL inside, so there is no
 * EAX-tracking concern.
 * ---------------------------------------------------------------- */
void crt_equivalent_fpe_default_handler(int fpe_code)
{
    (void)fpe_code;
    return;
}

/* ----------------------------------------------------------------
 * crt_equivalent_matherr_default_return_zero @ 0x4d8ea  (0 callers)
 *
 * The "return 0" primitive the default _matherr handler forwards to. It is
 * the JMP target of crt_equivalent_matherr_default_thunk @ 0x4d340
 * (slot [0x539A8]'s default contents); no direct callers -- control only
 * arrives via that thunk's tail JMP, then RETs straight back to _matherr.
 * Returning 0 signals "I did not handle this error", so _matherr proceeds
 * with its default behaviour.
 *
 * Original body (7 bytes): PUSH EBP; MOV EBP,ESP; XOR EAX,EAX; POP EBP; RET
 * -- a frame around `return 0`. The build compiles the C source below to
 * XOR EAX,EAX; RET (3 bytes, no frame): the same result in EAX and the same
 * plain RET, without the frame the original sets up and drops unused.
 *
 * __cdecl int(void *exc): the matherr ABI passes the exception-struct pointer
 * as a single cdecl stack arg. The body never reads it (it just returns 0);
 * the parameter exists so the symbol _matherr binds to (via the thunk/slot)
 * carries the correct cdecl signature. RET has no operand (caller -- _matherr,
 * via its ADD ESP,4 -- cleans the arg), confirming __cdecl. The only EAX write
 * is `XOR EAX,EAX`; no CALL precedes it, so there is no EAX-tracking concern.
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
 * crt_equivalent_matherr_default_thunk @ 0x4d340  (1 caller)
 *
 * Default value of the user-matherr-handler slot @ 0x539A8. _matherr
 * (vendor CLIB3S obj) reads the slot and CALLs it before any diagnostic
 * output: PUSH exc; CALL [0x539A8]; ADD ESP,4 (__cdecl, 1 stack arg, the
 * exception-struct pointer; caller cleans up). A handler returning 0 means
 * "I did not handle this error", so _matherr proceeds with its default
 * behaviour (fputs diagnostic + __set_EDOM/__set_ERANGE + the struct's
 * pre-populated retval). _set_matherr overwrites the slot to install a
 * custom handler, bypassing this thunk.
 *
 * Original body is a single 5-byte JMP:
 *     0x4d340: JMP 0x4d8ea
 * forwarding to the separate emit target
 * crt_equivalent_matherr_default_return_zero @ 0x4d8ea, whose body is the "return 0" primitive
 * (PUSH EBP; MOV EBP,ESP; XOR EAX,EAX; POP EBP; RET). Net effect at the
 * call boundary: EAX = 0, stack balanced.
 *
 * Its address is taken — it is the default contents of slot [0x539A8]
 * (written by _set_matherr, read+CALLed by _matherr) — so it must remain a
 * real, callable function with a genuine PUBDEF symbol, not folded away.
 *
 * Emit form: the control transfer MUST be a JMP to a distinct symbol, not
 * a C `return ...return_zero();` CALL. The original thunk has no frame at
 * all — it JMPs straight through, and 0x4d8ea RETs directly back to
 * _matherr. A C return-call would push a 4-byte return address and route
 * the RET back here instead of to _matherr; the tail-JMP semantics (and
 * byte-level fidelity) are preserved only by an actual JMP.
 * crt_equivalent_matherr_default_return_zero is a SEPARATE emit target (its
 * own routing.json entry, same target file); it must NOT be re-emitted here.
 *
 * A tail-JMP to a distinct symbol carries a symbolic relative displacement
 * that raw #pragma aux opcode bytes cannot encode, so the JMP is expressed
 * via a #pragma aux in-line helper whose body is the single instruction
 * `jmp <target>` (Watcom resolves the symbol with a relocation). The helper
 * (crt_matherr_jmp_to_return_zero) is only ever called, never address-taken,
 * so Watcom 9.5a expands it in place with no symbol of its own.
 * crt_equivalent_matherr_default_thunk is a REAL out-of-line function
 * so it owns the PUBDEF that slot [0x539A8] resolves to. It has no locals and
 * no stack frame, so Watcom emits no __CHK probe / prologue before the JMP —
 * ESP reaches the target exactly as _matherr left it (exc still pushed,
 * cleaned by _matherr's ADD ESP,4 after control returns). The emitted body is
 * `E9 <disp32> jmp crt_equivalent_matherr_default_return_zero` and nothing
 * else, the original's 5 bytes. See the per-function note at the definition.
 *
 * __cdecl int(void *exc): the matherr ABI passes the exception-struct
 * pointer as a single cdecl stack arg (PUSH exc by _matherr). The thunk
 * never reads it (it JMPs straight through); it is declared only so the
 * thunk's PUBDEF carries the correct cdecl signature for the slot. The
 * return value is 0, produced by the JMP target in EAX. No CALL precedes any
 * EAX use here, so there is no EAX-tracking concern.
 * ---------------------------------------------------------------- */
extern void crt_matherr_jmp_to_return_zero(void);
#pragma aux crt_matherr_jmp_to_return_zero = \
    "jmp crt_equivalent_matherr_default_return_zero" aborts;

/* The helper's `jmp` is the entire body and matches the original 5-byte
 * `JMP 0x4d8ea`. Both `aborts` attributes are there for the code generator
 * only: with `aborts` on the helper and on the thunk, and no `return`
 * statement, WPP386 9.5a emits nothing behind the jmp and gives no warning;
 * each of the three is needed, or an epilogue no path reaches follows the
 * jmp. The thunk does return to its caller -- through the jmp
 * target's RET -- and nothing in src/ calls it (it is entered through the
 * matherr slot), so no call site is compiled under the attribute. */
#pragma aux crt_equivalent_matherr_default_thunk aborts;
int crt_equivalent_matherr_default_thunk(void *exc)
{
    (void)exc;
    crt_matherr_jmp_to_return_zero();
}

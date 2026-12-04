/*
 * crt.c — FD2-specific CRT-equivalent routines.
 *
 * These functions behave like Watcom CRT helpers but do not byte-match
 * any CLIB3S / MATH .obj, so they are re-emitted as FD2 rebuild source
 * rather than linked from the vendor library.
 *
 * Functions in this file:
 *   crt_equivalent_atexit_default_stub @ 0x36de3 (2 callers)
 *   crt_equivalent_get_eflags_thunk     @ 0x37f86 (2 callers)
 *   crt_equivalent_get_eflags           @ 0x3ed58 (0 callers; thunk JMP target)
 *   crt_equivalent_fpe_default_handler @ 0x3d26e (2 callers)
 *   crt_equivalent_matherr_default_thunk @ 0x4d340 (1 caller)
 *   crt_equivalent_matherr_default_return_zero @ 0x4d8ea (0 callers)
 */

#include "fd2.h"

/* Every function in this file is probe-free in the original binary (no
 * PUSH n / CALL __CHK prologue -- verified 0x36de3/0x37f86/0x3ed58/
 * 0x3d26e/0x4d340/0x4d8ea), i.e. the vendor compiled these
 * CRT-equivalent units with stack checking off. This is load-bearing:
 * crt_equivalent_get_eflags_thunk/_get_eflags run inside the AIL timer /
 * audio-mix ISRs on the AIL private DGROUP stack (below _STACKLOW with the
 * same flat SS), where a compiler-injected __CHK falsely aborts with
 * "Stack Overflow!". */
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
 * crt_equivalent_get_eflags_thunk @ 0x37f86  (2 callers)
 *
 * Watcom `_disable`-style critical-section entry primitive. The two AIL
 * ISRs reach it by near CALL:
 *   AIL_internal_driver_timer_isr @ 0x3f22a: CALL 0x37f86; MOV [..],EAX
 *   AIL_internal_audio_mix_isr    @ 0x4019a: CALL 0x37f86; MOV EDI,EAX
 *                                            ; MOV [..],EAX
 * Both immediately save the returned EAX, so the function RETURNS the prior
 * EFLAGS image (consumed by the caller, later restored via PUSH+POPFD on
 * critical-section exit). It is __cdecl with no parameters: the body ends
 * in a plain near RET and the callers push nothing / do not adjust ESP.
 *
 * The original 0x37f86 is a 5-byte JMP into the 4-byte primitive
 * crt_equivalent_get_eflags @ 0x3ed58:
 *     0x3ed58: PUSHFD ; 0x3ed59: POP EAX ; 0x3ed5a: CLI ; 0x3ed5b: RET
 * i.e. it atomically (a) captures the current EFLAGS into EAX and (b)
 * disables interrupts (clears IF) so the ISR can run its body in a critical
 * section. crt_equivalent_get_eflags is a SEPARATE emit target; this thunk
 * must not re-emit it.
 *
 * Emit form: a tail-JMP into a distinct symbol carries a symbolic relative
 * displacement that #pragma aux opcode bytes cannot encode, and re-emitting
 * the target (crt_equivalent_get_eflags) here would duplicate a function
 * owned by another unit. The thunk is therefore expressed as the equivalent
 * in-line primitive itself (PUSHFD; POP EAX; CLI), which is functionally
 * identical at the call boundary — same EAX return (prior EFLAGS) and the
 * same IF=0 side effect. The JMP-vs-inline difference is a Layer 3
 * (byte-exact) detail the project does not pursue; the Layer 2
 * (functionally-exact) contract is met.
 *
 * It is emitted as a REAL out-of-line function (not a header-only #pragma
 * aux) so it has a genuine PUBDEF symbol: both the AIL vendor .obj EXTDEF
 * (the ISR near-CALL at link integration) and any address-taken use resolve
 * to it. Watcom 9.5a never emits a standalone symbol for a pragma-aux
 * in-line function (an address-take becomes an undefined external), so the
 * raw opcodes live in an in-line helper (crt_capture_eflags_cli) that is
 * only ever called (never address-taken) and therefore expands in place
 * with no symbol of its own; this externally-linked wrapper splices it into
 * a real callable body (the optimiser inlines the helper ->
 * PUSHFD; POP EAX; CLI; RET). A pragma-aux in-line function must have
 * external linkage in 9.5a -- a `static` one yields E1035 "not defined" --
 * hence the bare-extern helper.
 * ---------------------------------------------------------------- */
extern unsigned long crt_capture_eflags_cli(void);
#pragma aux crt_capture_eflags_cli = \
    0x9c    /* pushfd  : push EFLAGS                       */ \
    0x58    /* pop eax : EAX = prior EFLAGS (return value) */ \
    0xfa    /* cli     : disable interrupts (IF -> 0)      */ \
    value [eax] modify exact [eax];

unsigned long crt_equivalent_get_eflags_thunk(void)
{
    return crt_capture_eflags_cli();
}

/* ----------------------------------------------------------------
 * crt_equivalent_get_eflags @ 0x3ed58  (0 callers)
 *
 * The 4-byte Watcom `_disable` primitive that the thunk @ 0x37f86 above
 * JMPs into. It captures the current EFLAGS into EAX and disables
 * interrupts (clears IF), so the AIL ISRs run their body in a critical
 * section, later restoring the prior interrupt state via PUSH+POPFD on
 * exit. No direct callers: it is reached only through the thunk's JMP
 * (and is address-taken nowhere else), but it owns its own PUBDEF so the
 * thunk's JMP target resolves to a real symbol.
 *
 * Original body (4 bytes):
 *     0x3ed58: PUSHFD ; 0x3ed59: POP EAX ; 0x3ed5a: CLI ; 0x3ed5b: RET
 * i.e. EAX = prior EFLAGS image (the return value), with IF cleared as a
 * side effect. The decompiler renders this as an EFLAGS bit-reassembly
 * expression (its way of showing PUSHFD;POP EAX) and cannot represent the
 * CLI; the disassembly is authoritative.
 *
 * Emit form: identical to the thunk above -- the raw opcodes
 * PUSHFD; POP EAX; CLI are spliced in from the shared #pragma aux in-line
 * helper crt_capture_eflags_cli (declared once above; reused here, NOT
 * re-declared). The optimiser inlines it, so this externally-linked
 * wrapper expands to PUSHFD; POP EAX; CLI; RET -- exactly the original
 * 4-byte body. As anticipated when the thunk was emitted, the program now
 * holds two byte copies of these opcodes (the thunk's inline copy and this
 * one); that is Layer 2 (functionally exact) -- byte-exact deduplication of
 * the JMP-to-shared-target structure is a Layer 3 detail not pursued.
 *
 * __cdecl unsigned long(void): no parameters, returns EFLAGS in EAX. The
 * original body ends in a plain near RET (no callee stack cleanup); no CALL
 * precedes the EAX result (the helper's PUSHFD produces it directly), so
 * there is no EAX-tracking concern.
 * ---------------------------------------------------------------- */
unsigned long crt_equivalent_get_eflags(void)
{
    return crt_capture_eflags_cli();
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
 * -- the standard Watcom prologue/epilogue around `return 0`. This is exactly
 * what Watcom 9.5a emits for an `int f(args){ return 0; }` with a referenced
 * (kept) frame, so the C source below reproduces it.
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
 * forwarding to the separate emit target crt_equivalent_matherr_default_
 * return_zero_4d8ea @ 0x4d8ea, whose body is the "return 0" primitive
 * (PUSH EBP; MOV EBP,ESP; XOR EAX,EAX; POP EBP; RET). Net effect at the
 * call boundary: EAX = 0, stack balanced.
 *
 * Its address is taken — it is the default contents of slot [0x539A8]
 * (written by _set_matherr, read+CALLed by _matherr) — so it must remain a
 * real, callable function with a genuine PUBDEF symbol, not folded away.
 *
 * Emit form (mirrors crt_equivalent_get_eflags_thunk @ 0x37f86): the control transfer MUST be
 * a JMP to a distinct symbol, not a C `return ...4d8ea();` CALL. The
 * original thunk has no frame at all — it JMPs straight through, and 0x4d8ea
 * RETs directly back to _matherr. A C return-call would push a 4-byte
 * return address and route the RET back here instead of to _matherr; the
 * tail-JMP semantics (and byte-level fidelity) are preserved only by an
 * actual JMP. crt_equivalent_matherr_default_return_zero is a SEPARATE
 * emit target (its own routing.json entry, same target file); it must NOT be
 * re-emitted here.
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
 * cleaned by _matherr's ADD ESP,4 after control returns). Verified emitted
 * body (WDISASM): `E9 <disp32> jmp crt_equivalent_matherr_default_return_zero
 * _4d8ea` — a single relative JMP, matching the original 5-byte `JMP 0x4d8ea`.
 * Watcom also appends an unreachable `xor eax,eax; ret` (the int wrapper's
 * `return 0;` epilogue) after the JMP; it is never executed because the JMP
 * always transfers control away. See the per-function note at the definition.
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
    "jmp crt_equivalent_matherr_default_return_zero";

/* The helper's `jmp` is the entire executed body and matches the original
 * 5-byte `JMP 0x4d8ea`. The trailing `return 0;` is required only to silence
 * Watcom's W107 (this is an int-typed function); the optimiser keeps it as an
 * unreachable `xor eax,eax; ret` epilogue AFTER the jmp, which is never
 * executed (the jmp always transfers control away). Those few unreachable
 * trailing bytes are the only divergence from the original — a Layer 3
 * (byte-exact) thunk-tail detail the project does not pursue; the Layer 2
 * (functionally-exact) contract is met (return 0 in EAX, stack balanced, the
 * jmp tail-transfers so 0x4d8ea's RET returns straight to _matherr). */
int crt_equivalent_matherr_default_thunk(void *exc)
{
    (void)exc;
    crt_matherr_jmp_to_return_zero();
    return 0;
}

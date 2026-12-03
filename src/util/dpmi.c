/*
 * dpmi.c — DPMI (INT 31h) memory management wrappers
 *
 * Unit-test coverage deferred to Phase 9 integration (documented per the
 * risk-based coverage policy). The numeric/branch paths here
 * (fd2_dpmi_alloc_dos_memory's CF success/failure branch, its three output
 * bit computations, and the page-lock range arithmetic) would normally be
 * mandatory-test, but they are reachable only through int386() and have no
 * deterministic unit-test seam in the DOS/4GW test harness:
 *   - A test-local override of the CRT int386 (to inject the DPMI host result)
 *     was implemented and proven to deterministically crash/hang the DOS/4GW
 *     runtime: replacing int386 breaks the extender's protected-mode interrupt
 *     reflection that the CRT itself relies on, so the test run faults before
 *     reaching this suite (verified by bisection: the same change with the
 *     override disabled completes cleanly). int386 is also used by
 *     src/input/input.c, whose suite depends on the real INT 16h.
 *   - Letting the real int386 service INT 31h fn 0x100 allocates real DOS
 *     conventional memory (non-deterministic segment/selector) and locks real
 *     pages, with no paired free here -- non-deterministic and leak-prone, so
 *     exact-value assertions are impossible.
 * These functions are therefore exercised at Phase 9 integration in the real
 * game flow (AIL driver setup), where the live DPMI host is present.
 */

#include "fd2.h"
#include <dos.h>

/* Every function in this file is probe-free in the original binary (no
 * PUSH n / CALL __CHK prologue -- verified 0x361CC/0x36284: bare
 * PUSH/SUB ESP prologues), matching the vendor's stack-checking-off build
 * of these DPMI support units. Keep it that way: they serve the AIL driver
 * setup path and must stay safe outside normal-stack context.
 *
 * This file is also compiled with -4s instead of the build's -3s
 * (tools/fd2_build/build_fd2.py, FILE_CF), and its functions are declared
 * so that they do not save EBX (include/util.h): with both, the C compiler's
 * output for the six functions is the original's, instruction for
 * instruction. The order of the local declarations matters to that too. */
#pragma off (check_stack)

/* ----------------------------------------------------------------
 * fd2_dpmi_alloc_dos_memory @ 0x361CC
 *
 * DPMI fn 0x100: allocate DOS conventional memory block.
 * Outputs linear address, real-mode far pointer (segment << 16, offset 0),
 * selector handle.
 * Locks allocated region via fd2_dpmi_lock_region.
 * Only eax and ebx of the input register block are written; the other
 * fields keep whatever the stack held, which function 0x100 does not read.
 * Returns 1 on success, 0 when the host reports failure (carry set).
 * ---------------------------------------------------------------- */
int fd2_dpmi_alloc_dos_memory(uint32 paragraphs,
    uint32 *out_linear, uint32 *out_segment, uint32 *out_selector)
{
    int ok;
    union REGS in_r, out_r;

    in_r.x.eax = DPMI_ALLOC_DOS_MEMORY;
    in_r.x.ebx = paragraphs;
    int386(INT_DPMI, &in_r, &out_r);
    if (out_r.x.cflag != 0) {
        ok = 0;
    } else {
        *out_segment = out_r.x.eax << 16;
        *out_linear = (out_r.x.eax & 0xFFFF) << 4;
        *out_selector = out_r.x.edx & 0xFFFF;
        ok = 1;
    }
    if (ok) {
        fd2_dpmi_lock_region(
            *out_segment >> 12,
            (paragraphs * 16 + (*out_segment >> 12)) - 1);
    }
    return ok;
}

/* ----------------------------------------------------------------
 * fd2_dpmi_free_dos_memory @ 0x36255
 *
 * DPMI fn 0x101: free DOS conventional memory by selector.
 * __cdecl with 3 params for symmetry with fd2_dpmi_alloc_dos_memory's
 * 3-output API surface; linear_unused and segment_unused are placeholder
 * remnants and are not read. Only selector (the 3rd arg) is used; the
 * disassembly reads [ESP+0x44] (arg3) into the DX register slot.
 * Only eax and edx of the input register block are written.
 * ---------------------------------------------------------------- */
void fd2_dpmi_free_dos_memory(uint32 linear_unused, uint32 segment_unused,
    uint32 selector)
{
    union REGS in_r, out_r;

    in_r.x.eax = DPMI_FREE_DOS_MEMORY;
    in_r.x.edx = selector & 0xFFFF;
    int386(INT_DPMI, &in_r, &out_r);
}

/* ----------------------------------------------------------------
 * fd2_dpmi_lock_region @ 0x36284
 *
 * Locks a linear memory region with DPMI function 0x0600 so that the host
 * never pages it out.
 *
 * region_start, region_end: linear byte addresses of the two ends of the
 *     region, both inclusive, in either order (compared unsigned). They are
 *     byte addresses, not page numbers.
 *
 * The lower end is the base and the length is (higher end - lower end) + 1
 * bytes, so a caller that passes (base, base + size) locks size + 1 bytes.
 * The call takes the base in BX:CX and the length in SI:DI. Only eax, ebx,
 * ecx, esi and edi of the input register block are written; edx and cflag
 * keep whatever the stack held, which function 0x0600 does not read.
 *
 * Returns 1 when the host reports success (carry clear), 0 on failure.
 *
 * In the original, fd2_dpmi_unlock_region jumps into this function at
 * 0x362A7 and shares everything after the function number.
 * ---------------------------------------------------------------- */
int fd2_dpmi_lock_region(uint32 region_start, uint32 region_end)
{
    union REGS in_r, out_r;
    uint32 base;
    uint32 size;

    base = (region_start < region_end) ? region_start : region_end;
    size = ((region_start >= region_end) ? region_start : region_end)
         - base + 1;
    in_r.x.eax = DPMI_LOCK_LINEAR_REGION;
    in_r.x.ebx = base >> 16;
    in_r.x.ecx = base & 0xFFFF;
    in_r.x.esi = size >> 16;
    in_r.x.edi = size & 0xFFFF;
    int386(INT_DPMI, &in_r, &out_r);
    return out_r.x.cflag == 0;
}

/* ----------------------------------------------------------------
 * fd2_dpmi_unlock_region @ 0x362F1
 *
 * Unlocks a linear memory region with DPMI function 0x0601; the counterpart
 * of fd2_dpmi_lock_region, with the same parameters, the same base and
 * length arithmetic (both ends inclusive, either order) and the same input
 * register block, of which edx and cflag are left unwritten.
 *
 * Returns 1 when the host reports success (carry clear), 0 on failure.
 *
 * The original computes the base and length, stores the function number at
 * 0x3630D and then jumps to 0x362A7 inside fd2_dpmi_lock_region for the
 * rest.
 * ---------------------------------------------------------------- */
int fd2_dpmi_unlock_region(uint32 region_start, uint32 region_end)
{
    union REGS in_r, out_r;
    uint32 base;
    uint32 size;

    base = (region_start < region_end) ? region_start : region_end;
    size = ((region_start >= region_end) ? region_start : region_end)
         - base + 1;
    in_r.x.eax = DPMI_UNLOCK_LINEAR_REGION;
    in_r.x.ebx = base >> 16;
    in_r.x.ecx = base & 0xFFFF;
    in_r.x.esi = size >> 16;
    in_r.x.edi = size & 0xFFFF;
    int386(INT_DPMI, &in_r, &out_r);
    return out_r.x.cflag == 0;
}

/* ----------------------------------------------------------------
 * fd2_dpmi_lock_size @ 0x36316
 *
 * Lock a region starting at `base` of `size` bytes.
 * Wrapper: calls fd2_dpmi_lock_region(base, base + size).
 * ---------------------------------------------------------------- */
int fd2_dpmi_lock_size(uint32 base, uint32 size)
{
    return fd2_dpmi_lock_region(base, base + size);
}

/* ----------------------------------------------------------------
 * fd2_dpmi_unlock_size @ 0x3632D
 *
 * Unlock a region starting at `base` of `size` bytes.
 * Wrapper: calls fd2_dpmi_unlock_region(base, base + size).
 * Tail-wrapper: the callee's int result (1 on success / 0 on failure)
 * is returned straight through. Sibling of fd2_dpmi_lock_size.
 * ---------------------------------------------------------------- */
int fd2_dpmi_unlock_size(uint32 base, uint32 size)
{
    return fd2_dpmi_unlock_region(base, base + size);
}

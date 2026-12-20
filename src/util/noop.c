/*
 * noop.c — the lone RET between two hand-written dialog-portrait routines
 */

#include "fd2.h"

/* ----------------------------------------------------------------
 * fd2_noop_ret_pad @ 0x4E915  (0 callers)
 *
 * Does nothing: the whole body is a single RET (0x4E915). Nothing in
 * the original reaches it: no CALL, jump or fixup refers to 0x4E915.
 *
 * Hand-written assembly in the original (no __CHK stack probe): the RET
 * sits between two hand-written routines, right after the POPAD / POP
 * EBP / RET that ends fd2_dialog_sprite_blit_mirrored (0x4E912-0x4E914)
 * and right before the OR AH,AH that starts fd2_decode_dialog_pixel_byte
 * (0x4E916), and no function from 0x4DB84 to the end of the code has a
 * stack probe, so it belongs to the same assembly module rather than to
 * compiled C. The default build compiles an empty body with the stack
 * probe turned off, which the compiler emits as the same single RET; the
 * portable C version, compiled only with FD2_PORTABLE_C, is the same
 * empty function with the usual probe. No register is changed and there
 * is no return value. With no caller, the prototype in util.h carries no
 * #pragma aux declaration.
 *
 * Args: none.
 * Returns: nothing.
 * ---------------------------------------------------------------- */
#ifdef FD2_PORTABLE_C
void fd2_noop_ret_pad(void)
{
}
#else
#pragma off (check_stack)
void fd2_noop_ret_pad(void)
{
}
#pragma on (check_stack)
#endif

# proto_kbd_heartbeat.S -- PROTOTYPE (src-ghidra-refine 13): a DOS .COM that stands in for
# the game while autotype hammers the keyboard, so a stall can be pinned on the emulator
# instead of FD2.EXE.
#
# Forever: drain every pending key with INT 16h (AH=01 / AH=00, as the game does through
# int386), count loop iterations, and every 0x4000 iterations rewrite HB.BIN (open, write,
# close so the host file is flushed) with three little-endian dwords:
#   +0 iterations   -- the guest CPU is still executing
#   +4 BIOS tick    -- 0040:006C, advanced by IRQ0 (the PIT event in the PIC queue)
#   +8 keys read    -- keystrokes that made it through the 8042 / IRQ1 / BIOS buffer
#
# Build: tools/src_ghidra_refine/proto_autotype_race.py (clang + ld.lld, flat binary @0x100).
        .code16
        .intel_syntax noprefix
        .text
        .globl _start
_start:
        mov     ah, 0x3C                # create HB.BIN (truncate)
        xor     cx, cx
        mov     dx, offset fname
        int     0x21
        mov     bx, ax
        mov     ah, 0x3E
        int     0x21

main_loop:
        mov     ah, 0x01                # key pending?
        int     0x16
        jz      no_key
        mov     ah, 0x00                # read (and discard) it
        int     0x16
        add     dword ptr [rec_keys], 1
no_key:
        add     dword ptr [rec_iter], 1
        test    word ptr [rec_iter], 0x3FFF
        jnz     main_loop

        push    es                      # snapshot the BIOS tick
        mov     ax, 0x40
        mov     es, ax
        mov     eax, dword ptr es:[0x6C]
        pop     es
        mov     dword ptr [rec_tick], eax

        mov     ax, 0x3D01              # open HB.BIN write-only
        mov     dx, offset fname
        int     0x21
        jc      main_loop
        mov     bx, ax
        mov     ah, 0x40                # write the 12-byte record
        mov     cx, 12
        mov     dx, offset rec_iter
        int     0x21
        mov     ah, 0x3E                # close = flush to the host file
        int     0x21
        jmp     main_loop

fname:  .asciz  "HB.BIN"
rec_iter: .long 0
rec_tick: .long 0
rec_keys: .long 0

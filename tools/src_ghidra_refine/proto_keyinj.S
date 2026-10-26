# proto_keyinj.S -- PROTOTYPE (src-ghidra-refine 13): a DOS TSR that types a fixed key
# schedule into the BIOS keyboard buffer on BIOS timer ticks, i.e. in emulated time and on
# the emulation thread. Replaces DOSBox-X autotype (host thread + host clock, races the PIC
# event list) for driving the unmodified original FD2.EXE.
#
# The game reads keys only through the BIOS: it polls 0040:001A/001C and reads with
# INT 16h AH=10h (via int386), so a word stored at the buffer tail is a keystroke to it.
#
# Schedule (appended by tools/src_ghidra_refine/proto_keyinj_run.py right after `sched`):
#   u16 count, then count x { u16 delay_ticks, u16 bios_word (low = ASCII, high = scan) }
# delay_ticks counts INT 1Ch calls after the previous key went into the buffer (after the
# install for the first key). A full buffer delays the key to the next tick.
#
# Install: zero the BIOS tick (0040:006C) so every run sees the same tick values, hook
# INT 1Ch, stay resident. Progress: keys delivered so far in 0040:00F0 (BDA inter-
# application area), readable from any save-state.
        .code16
        .intel_syntax noprefix
        .text
        .globl _start
_start:
        jmp     install

old1c:  .long   0
cur:    .word   0               # offset of the next schedule entry
left:   .word   0               # entries not yet delivered
wait:   .word   0               # ticks still to wait before the next entry

isr:
        push    ax
        push    bx
        push    si
        push    ds
        push    es
        cli
        mov     ax, cs
        mov     ds, ax
        cmp     word ptr [left], 0
        je      isr_done
        cmp     word ptr [wait], 0
        je      isr_try
        dec     word ptr [wait]
        jnz     isr_done
isr_try:
        mov     ax, 0x40
        mov     es, ax
        mov     bx, es:[0x1C]           # tail
        mov     si, bx
        add     si, 2
        cmp     si, es:[0x82]           # buffer end
        jb      1f
        mov     si, es:[0x80]           # wrap to buffer start
1:
        cmp     si, es:[0x1A]           # next tail == head: full, retry next tick
        je      isr_done
        push    si
        mov     si, [cur]
        mov     ax, [si + 2]            # BIOS word
        mov     es:[bx], ax
        pop     si
        mov     es:[0x1C], si
        inc     word ptr es:[0xF0]
        add     word ptr [cur], 4
        dec     word ptr [left]
        jz      isr_done
        mov     si, [cur]
        mov     ax, [si]
        mov     [wait], ax
isr_done:
        pop     es
        pop     ds
        pop     si
        pop     bx
        pop     ax
        # jmp far cs:[old1c] (m16:16). Spelled out: the assembler adds a 0x66 prefix to
        # `jmp dword ptr`, which would make it an m16:32 jump.
        .byte   0x2E, 0xFF, 0x2E
        .word   old1c

install:
        mov     si, offset sched
        mov     ax, [si]
        mov     [left], ax
        add     si, 2
        mov     [cur], si
        mov     ax, [si]
        mov     [wait], ax

        mov     ax, 0x40
        mov     es, ax
        cli
        mov     dword ptr es:[0x6C], 0
        mov     byte ptr es:[0x70], 0
        mov     word ptr es:[0xF0], 0
        sti

        mov     ax, 0x351C              # save old INT 1Ch
        int     0x21
        mov     word ptr [old1c], bx
        mov     word ptr [old1c + 2], es
        mov     ax, 0x251C              # install ours
        mov     dx, offset isr
        int     0x21

        mov     ax, [sched]             # resident size = code + whole schedule
        shl     ax, 2
        add     ax, offset sched + 2 + 15
        shr     ax, 4
        mov     dx, ax
        mov     ax, 0x3100              # TSR, exit code 0
        int     0x21

        .p2align 1
sched:

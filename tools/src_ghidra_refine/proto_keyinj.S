# proto_keyinj.S -- PROTOTYPE (src-ghidra-refine 13): a DOS TSR that types a fixed key
# schedule into the BIOS keyboard buffer on BIOS timer ticks, i.e. in emulated time and on
# the emulation thread. Replaces DOSBox-X autotype (host thread + host clock, races the PIC
# event list) for driving the unmodified original FD2.EXE.
#
# The game reads keys only through the BIOS: it polls 0040:001A/001C and reads with
# INT 16h AH=10h (via int386), so a word stored at the buffer tail is a keystroke to it.
#
# Schedule (appended by tools/src_ghidra_refine/proto_keyinj_run.py right after `sched`):
#   u16 count, u16 mode, then count x { u16 delay_ticks, u16 bios_word (low = ASCII,
#   high = scan) }
# mode 0 (timed): delay_ticks counts INT 1Ch calls after the previous key went into the
#   buffer (after the install for the first key). A full buffer delays the key to the next
#   tick. 0040:00F0 counts keys delivered.
# mode 1 (logical stream): one key at a time. It goes in only when the buffer is empty,
#   delay_ticks after the previous key was READ (after the install for the first key). If
#   the game discards it (fd2_clear_keyboard_buffer: tail pulled back onto it) it is typed
#   again on the next tick, until it is read. So every key is read by the first input wait
#   that follows its turn, within a tick of that wait starting, whatever the code speed.
#   0040:00F0 counts keys read.
#
# Install: zero the BIOS tick (0040:006C) so every run sees the same tick values, hook
# INT 1Ch, stay resident. Progress: keys delivered so far in 0040:00F0 (BDA inter-
# application area), readable from any save-state.
#
# Buffer log: on every tick whose BIOS buffer head/tail differ from the last tick (sampled
# before this tick's key goes in), one entry {u16 tick low word, u8 head, u8 tail} is
# appended to a log after the schedule (LOGMAX entries); every delivered key appends one
# more entry with the new tail and bit 7 of the tail byte set. So the changes between two
# entries come from the game alone: head moving on = keys read, tail pulled back to head =
# keys discarded (fd2_clear_keyboard_buffer). 0040:00F2 = log segment,
# 0040:00F4 = entries written, so a save-state shows when each key left the buffer.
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
lasthd: .word   0xFFFF          # head/tail seen on the previous tick
lasttl: .word   0xFFFF
logp:   .word   0               # offset of the next log entry
logn:   .word   0
mode:   .word   0
outst:  .word   0               # mode 1: a key is in the buffer, not yet read
slot:   .word   0               # mode 1: its buffer slot
        .set    LOGMAX, 6000

isr:
        push    ax
        push    bx
        push    si
        push    ds
        push    es
        cli
        mov     ax, cs
        mov     ds, ax
        mov     ax, 0x40
        mov     es, ax
        mov     ax, es:[0x1A]
        mov     bx, es:[0x1C]
        cmp     ax, [lasthd]
        jne     2f
        cmp     bx, [lasttl]
        je      3f
2:
        call    logent
3:
        cmp     word ptr [left], 0
        je      isr_done
        cmp     word ptr [mode], 1
        je      m1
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
        mov     ax, es:[0x1A]
        mov     bx, si
        or      bl, 0x80
        call    logent
        and     bl, 0x7F
        mov     [lasttl], bx
        add     word ptr [cur], 4
        dec     word ptr [left]
        jz      isr_done
        mov     si, [cur]
        mov     ax, [si]
        mov     [wait], ax
        jmp     isr_done

m1:
        cmp     word ptr [outst], 0
        je      m1_wait
        mov     ax, es:[0x1A]
        cmp     ax, es:[0x1C]
        jne     isr_done                # still in the buffer
        mov     word ptr [outst], 0
        cmp     ax, [slot]
        je      m1_deliver              # head back on its slot: discarded, type it again
        inc     word ptr es:[0xF0]      # read: next entry
        add     word ptr [cur], 4
        dec     word ptr [left]
        jz      isr_done
        mov     si, [cur]
        mov     ax, [si]
        mov     [wait], ax
m1_wait:
        cmp     word ptr [wait], 0
        je      m1_deliver
        dec     word ptr [wait]
        jnz     isr_done
m1_deliver:
        mov     bx, es:[0x1C]
        cmp     bx, es:[0x1A]
        jne     isr_done                # not empty (cannot happen while we own it)
        mov     [slot], bx
        mov     si, [cur]
        mov     ax, [si + 2]
        mov     es:[bx], ax
        add     bx, 2
        cmp     bx, es:[0x82]
        jb      5f
        mov     bx, es:[0x80]
5:
        mov     es:[0x1C], bx
        mov     word ptr [outst], 1
        mov     ax, es:[0x1A]
        or      bl, 0x80
        call    logent
        and     bl, 0x7F
        mov     [lasttl], bx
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

# append {tick, al = head, bl = tail}; remember head/tail (es = 0x40, ds = cs)
logent:
        mov     [lasthd], ax
        mov     [lasttl], bx
        cmp     word ptr [logn], LOGMAX
        jae     4f
        push    si
        mov     si, [logp]
        mov     [si + 2], al
        mov     [si + 3], bl
        mov     ax, es:[0x6C]
        mov     [si], ax
        pop     si
        add     word ptr [logp], 4
        inc     word ptr [logn]
        mov     ax, [logn]
        mov     es:[0xF4], ax
4:
        ret

install:
        mov     si, offset sched
        mov     ax, [si]
        mov     [left], ax
        mov     ax, [si + 2]
        mov     [mode], ax
        add     si, 4
        mov     [cur], si
        mov     ax, [si]
        mov     [wait], ax

        mov     ax, 0x40
        mov     es, ax
        cli
        mov     dword ptr es:[0x6C], 0
        mov     byte ptr es:[0x70], 0
        mov     word ptr es:[0xF0], 0
        mov     es:[0xF2], cs
        mov     word ptr es:[0xF4], 0
        sti
        mov     ax, [sched]             # log starts right after the schedule
        shl     ax, 2
        add     ax, offset sched + 4
        mov     [logp], ax

        mov     ax, 0x351C              # save old INT 1Ch
        int     0x21
        mov     word ptr [old1c], bx
        mov     word ptr [old1c + 2], es
        mov     ax, 0x251C              # install ours
        mov     dx, offset isr
        int     0x21

        mov     ax, [sched]             # resident size = code + schedule + log
        shl     ax, 2
        add     ax, offset sched + 4 + LOGMAX * 4 + 15
        shr     ax, 4
        mov     dx, ax
        mov     ax, 0x3100              # TSR, exit code 0
        int     0x21

        .p2align 1
sched:

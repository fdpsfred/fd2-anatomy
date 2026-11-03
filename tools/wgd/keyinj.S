# keyinj.S -- DOS TSR that feeds a key schedule to the game as a logical key stream, typing
# into the BIOS keyboard buffer on BIOS timer ticks (emulated time, emulation thread).
#
# The game reads keys only through the BIOS: it polls 0040:001A/001C and reads with INT 16h
# AH=10h, so a word stored at the buffer tail is a keystroke to it.
#
# Schedule, appended by keyinj.py right after the `sched` label:
#   u16 count, then count x { u16 delay, u16 bios_word (low = ASCII, high = scan code) }
#
# Logical key stream: one key at a time. A key goes into the buffer only when the buffer is
# empty. When the game reads it (head moves past it) the next key becomes current; when the
# game discards it (fd2_clear_keyboard_buffer pulls the tail back onto it) it is typed again
# on the next tick, until it is read. `delay` counts timer ticks from the tick that saw the
# previous key read (from the install for the first key); the key goes in on the delay-th
# such tick, counting that tick as the first (0 behaves like 1). So every key is read by the
# first input wait that follows its turn, within a tick of that wait starting, whatever the
# speed of the code that runs in between.
#
# Install: zero the BIOS tick (0040:006C), hook INT 1Ch, stay resident.
# BDA inter-application area, readable from any save-state:
#   0040:00F0  keys read so far
#   0040:00F2  segment of this TSR (the buffer log sits at the end of the .COM image)
#   0040:00F4  buffer-log entries written
#   0040:00F6  BIOS tick (dword) of the tick that saw the last key read
#
# Buffer log: on every tick whose buffer head/tail differ from the previous tick (sampled
# before this tick's key goes in), one entry {u16 BIOS tick low word, u8 head, u8 tail} is
# appended right after the schedule (at most LOGMAX entries); every key typed appends one more
# entry with the new tail and bit 7 of the tail byte set. Between two entries only the game
# touched the buffer: head moving on = keys read, tail pulled back onto head = keys discarded.
        .code16
        .intel_syntax noprefix
        .text
        .globl _start
_start:
        jmp     install

old1c:  .long   0
cur:    .word   0               # offset of the current schedule entry
left:   .word   0               # entries not yet read
wait:   .word   0               # ticks still to wait before typing the current entry
lasthd: .word   0xFFFF          # head/tail seen on the previous tick
lasttl: .word   0xFFFF
logp:   .word   0               # offset of the next log entry
logn:   .word   0
outst:  .word   0               # the current key is in the buffer, not yet read
slot:   .word   0               # its buffer slot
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
        mov     ax, es:[0x1A]           # head
        mov     bx, es:[0x1C]           # tail
        cmp     ax, [lasthd]
        jne     1f
        cmp     bx, [lasttl]
        je      2f
1:
        call    logent
2:
        cmp     word ptr [left], 0
        je      isr_done
        cmp     word ptr [outst], 0
        je      wait_tick
        mov     ax, es:[0x1A]
        cmp     ax, es:[0x1C]
        jne     isr_done                # still in the buffer
        mov     word ptr [outst], 0
        cmp     ax, [slot]
        je      deliver                 # head still on its slot: discarded, type it again
        inc     word ptr es:[0xF0]      # read: the next entry becomes current
        mov     ax, es:[0x6C]           # and the tick that saw it
        mov     es:[0xF6], ax
        mov     ax, es:[0x6E]
        mov     es:[0xF8], ax
        add     word ptr [cur], 4
        dec     word ptr [left]
        jz      isr_done
        mov     si, [cur]
        mov     ax, [si]
        mov     [wait], ax
wait_tick:
        cmp     word ptr [wait], 0
        je      deliver
        dec     word ptr [wait]
        jnz     isr_done
deliver:
        mov     bx, es:[0x1C]
        cmp     bx, es:[0x1A]
        jne     isr_done                # buffer not empty: wait for it to drain
        mov     [slot], bx
        mov     si, [cur]
        mov     ax, [si + 2]
        mov     es:[bx], ax
        add     bx, 2
        cmp     bx, es:[0x82]           # buffer end
        jb      3f
        mov     bx, es:[0x80]           # wrap to buffer start
3:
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
        mov     es:[0xF2], cs
        mov     word ptr es:[0xF4], 0
        mov     dword ptr es:[0xF6], 0
        sti
        mov     ax, [sched]             # the log starts right after the schedule
        shl     ax, 2
        add     ax, offset sched + 2
        mov     [logp], ax

        mov     ax, 0x351C              # save the old INT 1Ch vector
        int     0x21
        mov     word ptr [old1c], bx
        mov     word ptr [old1c + 2], es
        mov     ax, 0x251C              # install ours
        mov     dx, offset isr
        int     0x21

        mov     ax, [sched]             # resident paragraphs = code + schedule + log
        shl     ax, 2
        add     ax, offset sched + 2 + LOGMAX * 4 + 15
        shr     ax, 4
        mov     dx, ax
        mov     ax, 0x3100              # terminate and stay resident, exit code 0
        int     0x21

        .p2align 1
sched:

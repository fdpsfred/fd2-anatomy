# readlog.S -- DOS TSR that reports, on the BIOS tick that sees it, every key the game has read.
# It adds nothing to the keyboard: tools/wgd/keyinj.S types the keys and keeps their count.
#
# Load it before KEYINJ.COM. The injector's INT 1Ch handler runs first and chains to this one, so
# on every tick this handler finds the injector's words already up to date:
#   0040:00F0  keys read so far
#   0040:00F6  BIOS tick (dword) of the tick that saw the last key read
# When the count has changed, it writes one line "FD2KEY cccc tttttttt" (count and tick, hex) to
# port E9h. DOSBox-X ([dosbox] bochs debug port e9=true) copies that port to its log file, so no
# save-state has to be taken while the game is being timed.
        .code16
        .intel_syntax noprefix
        .text
        .globl _start
_start:
        jmp     install

old1c:  .long   0
seen:   .word   0
tag:    .asciz  "FD2KEY "

isr:
        push    ax
        push    ds
        mov     ax, 0x40
        mov     ds, ax
        mov     ax, ds:[0xF0]
        cmp     ax, cs:[seen]
        je      isr_done
        mov     cs:[seen], ax
        push    cx
        push    dx
        push    si
        mov     dx, 0xE9
        mov     si, offset tag
1:
        mov     al, cs:[si]
        cmp     al, 0
        je      4f
        out     dx, al
        inc     si
        jmp     1b
4:
        mov     cx, ds:[0xF0]
        call    hex4
        mov     al, 0x20
        out     dx, al
        mov     cx, ds:[0xF8]
        call    hex4
        mov     cx, ds:[0xF6]
        call    hex4
        mov     al, 0x0A
        out     dx, al
        pop     si
        pop     dx
        pop     cx
isr_done:
        pop     ds
        pop     ax
        .byte   0x2E, 0xFF, 0x2E        # jmp far cs:[old1c] (m16:16, as in keyinj.S)
        .word   old1c

# write cx to port dx as four hex digits, high digit first
hex4:
        push    si
        mov     si, 4
2:
        rol     cx, 4
        mov     al, cl
        and     al, 0x0F
        add     al, 0x30
        cmp     al, 0x3A
        jb      3f
        add     al, 0x27                # 'a' - '9' - 1
3:
        out     dx, al
        dec     si
        jnz     2b
        pop     si
        ret

install:
        # the injector clears its count when it installs itself, which is after this; until then
        # the word must not look like keys
        xor     ax, ax
        mov     es, ax
        mov     word ptr es:[0x4F0], ax
        mov     ax, 0x351C
        int     0x21
        mov     word ptr [old1c], bx
        mov     word ptr [old1c + 2], es
        mov     ax, 0x251C
        mov     dx, offset isr
        int     0x21
        mov     dx, offset install + 15 # resident: everything before install
        shr     dx, 4
        mov     ax, 0x3100
        int     0x21

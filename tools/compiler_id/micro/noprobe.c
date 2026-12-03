/* Phrasings of what the original's functions without a stack probe do, to see whether a compiler
 * emits their instruction forms (string instructions, LOOP, PUSHAD, a PUSH EBP / MOV EBP,ESP
 * frame, 16-bit rotates) or their encodings from C under any option. noprobe.py compiles this
 * file under micro.MATRIX plus the option sets of noprobe.EXTRA_SETS.
 * fd2_m_inline_asm is the exception: its body is the inline assembler's output, there to show
 * which encoding of a reg,reg instruction the inline assembler picks. */
#include <string.h>
#include <conio.h>

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

struct fd2_m_big { u32 w[40]; };

extern u8 fd2_m_table[];
extern u8 *fd2_m_ptrs[];
extern u16 fd2_m_seed;
extern u32 fd2_m_hook;
extern u16 fd2_m_width, fd2_m_rows;

u8 *fd2_m_entry_mul(u32 i)
{
    return fd2_m_table + i * 23;
}

u8 *fd2_m_entry_index(u32 i)
{
    return &fd2_m_table[(i - 1) * 31];
}

u8 *fd2_m_entry_shift(u32 i)
{
    return fd2_m_table + ((i - 0x20) << 1);
}

u8 *fd2_m_entry_ptr(u32 i)
{
    return fd2_m_ptrs[i];
}

u32 fd2_m_swap_hook(u32 n)
{
    u32 old = fd2_m_hook;
    fd2_m_hook = n;
    return old;
}

u32 cdecl fd2_m_cdecl_four(u32 a, u32 b, u32 c, u32 d)
{
    u32 lo = a < b ? a : b;
    u32 hi = a < b ? b : a;
    fd2_m_hook = (lo >> 16) + (hi & 0xFFFF) + c;
    fd2_m_seed = (u16)(d + lo);
    return hi - lo + 1;
}

u32 fd2_m_plain_four(u32 a, u32 b, u32 c, u32 d)
{
    u32 lo = a < b ? a : b;
    u32 hi = a < b ? b : a;
    fd2_m_hook = (lo >> 16) + (hi & 0xFFFF) + c;
    fd2_m_seed = (u16)(d + lo);
    return hi - lo + 1;
}

u32 fd2_m_checksum(u8 *p, u32 n)
{
    u32 s = 0;
    n -= 4;
    do {
        s += *p++;
    } while (--n);
    return s;
}

void fd2_m_crypt(u8 *p, u32 n)
{
    u16 k = 0xA5;
    do {
        k += 0x9014;
        k = (u16)((k << 3) | (k >> 13));
        *p++ ^= (u8)k;
    } while (--n);
}

void fd2_m_fill(u8 *d, u8 v, u32 n)
{
    while (n--)
        *d++ = v;
}

void fd2_m_copy(u8 *d, const u8 *s, u32 n)
{
    while (n--)
        *d++ = *s++;
}

void fd2_m_fill_memset(u8 *d, u8 v, u32 n)
{
    memset(d, v, n);
}

void fd2_m_copy_memcpy(u8 *d, const u8 *s, u32 n)
{
    memcpy(d, s, n);
}

void fd2_m_remap(const u8 *t, u32 n, u8 *p)
{
    do {
        *p = t[*p];
        p++;
    } while (--n);
}

u32 fd2_m_rng(void)
{
    u16 s = fd2_m_seed;
    s += 0x9014;
    s = (u16)((s << 1) | (s >> 15));
    s = (u16)((s << 1) | (s >> 15));
    s = (u16)((s << 1) | (s >> 15));
    fd2_m_seed = s;
    return s;
}

u32 fd2_m_bios_tick(void)
{
    return *(u16 *)0x46C;
}

void fd2_m_kbd_clear(void)
{
    *(u16 *)0x41C = *(u16 *)0x41A;
}

void fd2_m_struct_copy(struct fd2_m_big *a, const struct fd2_m_big *b)
{
    *a = *b;
}

void fd2_m_palette(const u8 *rgb)
{
    u32 n;
    u8 idx = 0xE0;
    for (n = 16; n; n--) {
        outp(0x3C8, idx);
        outp(0x3C9, *rgb++);
        outp(0x3C9, *rgb++);
        outp(0x3C9, *rgb++);
        idx++;
    }
}

u32 fd2_m_mul8(u8 a, u8 b)
{
    return (u16)((u8)a * (u8)b);
}

void fd2_m_rows_copy(u8 *d, const u8 *s, u32 pitch)
{
    u16 rows = fd2_m_rows;
    do {
        u16 w = fd2_m_width;
        u8 *row = d;
        do {
            u8 px = *s++;
            if (px)
                *row = px;
            row++;
        } while (--w);
        d += pitch;
    } while (--rows);
}

u32 fd2_m_wrap(u32 ms)
{
    return fd2_m_swap_hook(ms);
}

u32 fd2_m_inline_helper(u32 a, u32 b);
#pragma aux fd2_m_inline_helper = \
    "mov ebx, eax" \
    "add eax, edx" \
    "xor ecx, ecx" \
    "sub ebx, ecx" \
    "or  eax, ebx" \
    "cmp eax, edx" \
    parm [eax] [edx] value [eax] modify [ebx ecx];

u32 fd2_m_inline_asm(u32 a, u32 b)
{
    return fd2_m_inline_helper(a, b);
}

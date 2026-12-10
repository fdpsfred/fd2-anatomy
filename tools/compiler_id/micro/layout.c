/* Type layout and constants: the size and signedness of enums, an enum-typed field against a
   uint8 field, bitfields against masks, odd-offset fields of a packed struct, offsetof as a
   constant expression. Every function is fd2_m_<family>_<phrasing>; the phrasings of a family do
   the same thing. Evidence of rebuild_info/equivalence/watcom_abi.md, "type layout and
   constants". */
#include <stddef.h>

typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned long uint32;

/* ---- the size of an enum follows its range ---- */
enum e_u7 { U7_A = 0, U7_B = 127 };
enum e_u8 { U8_A = 0, U8_B = 255 };
enum e_s8 { S8_A = -128, S8_B = 127 };
enum e_s8x { S8X_A = -1, S8X_B = 200 };
enum e_u15 { U15_A = 0, U15_B = 0x7FFF };
enum e_u16 { U16_A = 0, U16_B = 0xFFFF };
enum e_s16 { S16_A = -1, S16_B = 0x7FFF };
enum e_neg { NEG_A = -1, NEG_B = 5 };
enum e_big { BIG_A = 0, BIG_B = 0x10000 };
enum e_one { ONE_A };

int fd2_m_size_u7(void) { return sizeof(enum e_u7); }
int fd2_m_size_u8(void) { return sizeof(enum e_u8); }
int fd2_m_size_s8(void) { return sizeof(enum e_s8); }
int fd2_m_size_s8x(void) { return sizeof(enum e_s8x); }
int fd2_m_size_u15(void) { return sizeof(enum e_u15); }
int fd2_m_size_u16(void) { return sizeof(enum e_u16); }
int fd2_m_size_s16(void) { return sizeof(enum e_s16); }
int fd2_m_size_neg(void) { return sizeof(enum e_neg); }
int fd2_m_size_big(void) { return sizeof(enum e_big); }
int fd2_m_size_one(void) { return sizeof(enum e_one); }

/* ---- signedness: an enum global loaded into an int ---- */
enum e_u7 fd2_m_g_u7;
enum e_u8 fd2_m_g_u8;
enum e_s8 fd2_m_g_s8;
enum e_neg fd2_m_g_neg;
enum e_u15 fd2_m_g_u15;
enum e_u16 fd2_m_g_u16;
enum e_big fd2_m_g_big;
enum e_s16 fd2_m_g_s16;
int fd2_m_load_u7(void) { return fd2_m_g_u7; }
int fd2_m_load_u8(void) { return fd2_m_g_u8; }
int fd2_m_load_s8(void) { return fd2_m_g_s8; }
int fd2_m_load_neg(void) { return fd2_m_g_neg; }
int fd2_m_load_u15(void) { return fd2_m_g_u15; }
int fd2_m_load_u16(void) { return fd2_m_g_u16; }
int fd2_m_load_s16(void) { return fd2_m_g_s16; }

/* ---- a field of an enum whose range is a byte, against a uint8 field ----
   enumfld: enum field, enum constants; u8enum: uint8 field, enum constants;
   u8def: uint8 field, #define constants */
enum e_kind { K_NONE = 0, K_A = 1, K_B = 5, K_MAX = 200 };
#define D_NONE 0
#define D_A 1
#define D_B 5
#define D_MAX 200
#pragma pack(1)
typedef struct { uint8 x; enum e_kind kind; uint8 y; } rec_enum;
typedef struct { uint8 x; uint8 kind; uint8 y; } rec_u8;
#pragma pack()
rec_enum fd2_m_g_rec_enum[4];
rec_u8 fd2_m_g_rec_u8[4];

int fd2_m_size_recenum(void) { return sizeof(rec_enum); }
int fd2_m_size_recu8(void) { return sizeof(rec_u8); }

#define FIELD_FAMILY(how, T, FT, NONE, A, B, MAX, G) \
    int fd2_m_rd_##how(T *p) { return p->kind; } \
    void fd2_m_wr_##how(T *p) { p->kind = B; } \
    void fd2_m_wrv_##how(T *p, int v) { p->kind = (FT)v; } \
    void fd2_m_cp_##how(T *d, T *s) { d->kind = s->kind; } \
    int fd2_m_eq_##how(T *p) { if (p->kind == A) return 1; return 0; } \
    int fd2_m_ne0_##how(T *p) { return p->kind != NONE; } \
    int fd2_m_lt_##how(T *p) { if (p->kind < B) return 3; return 4; } \
    int fd2_m_ge_##how(T *p) { if (p->kind >= MAX) return 7; return 8; } \
    int fd2_m_sw_##how(T *p) { \
        switch (p->kind) { case A: return 10; case B: return 20; case MAX: return 30; } \
        return 0; \
    } \
    int fd2_m_idx_##how(int i) { return G[i].kind == B; }

FIELD_FAMILY(u8def, rec_u8, uint8, D_NONE, D_A, D_B, D_MAX, fd2_m_g_rec_u8)
FIELD_FAMILY(u8enum, rec_u8, uint8, K_NONE, K_A, K_B, K_MAX, fd2_m_g_rec_u8)
FIELD_FAMILY(enumfld, rec_enum, enum e_kind, K_NONE, K_A, K_B, K_MAX, fd2_m_g_rec_enum)

/* ---- bitfields against masks ---- */
#pragma pack(1)
typedef struct {
    unsigned char b0:1; unsigned char b1:1; unsigned char b2:1; unsigned char b3:1;
    unsigned char b4:1; unsigned char b5:1; unsigned char b6:1; unsigned char b7:1;
} bf8;
typedef struct { uint8 pre; bf8 f; uint8 post; } rec_bf;
typedef struct { uint8 pre; uint8 f; uint8 post; } rec_mask;
typedef struct { unsigned int a:1; unsigned int b:3; } bf_int;
typedef struct { uint8 pre; unsigned int a:1; unsigned int b:3; uint8 post; } bf_int_mix;
typedef struct { unsigned char lo:4; unsigned char hi:4; } nib;
#pragma pack()

int fd2_m_size_bf8(void) { return sizeof(bf8); }
int fd2_m_size_recbf(void) { return sizeof(rec_bf); }
int fd2_m_size_bfint(void) { return sizeof(bf_int); }
int fd2_m_size_bfintmix(void) { return sizeof(bf_int_mix); }
int fd2_m_size_nib(void) { return sizeof(nib); }

/* which bit of the byte each bitfield is */
bf8 fd2_m_g_bf;
nib fd2_m_g_nib;
void fd2_m_bit_b0(void) { fd2_m_g_bf.b0 = 1; }
void fd2_m_bit_b7(void) { fd2_m_g_bf.b7 = 1; }
void fd2_m_bit_hi(void) { fd2_m_g_nib.hi = 3; }

int fd2_m_if7_bf(rec_bf *p) { if (p->f.b7) return 1; return 2; }
int fd2_m_if7_mask(rec_mask *p) { if (p->f & 0x80) return 1; return 2; }
void fd2_m_set7_bf(rec_bf *p) { p->f.b7 = 1; }
void fd2_m_set7_mask(rec_mask *p) { p->f |= 0x80; }
void fd2_m_clr7_bf(rec_bf *p) { p->f.b7 = 0; }
void fd2_m_clr7_mask(rec_mask *p) { p->f &= ~0x80; }
int fd2_m_get0_bf(rec_bf *p) { return p->f.b0; }
int fd2_m_get0_mask(rec_mask *p) { return p->f & 1; }
void fd2_m_set0_bf(rec_bf *p) { p->f.b0 = 1; }
void fd2_m_set0_mask(rec_mask *p) { p->f |= 1; }
void fd2_m_clr0_bf(rec_bf *p) { p->f.b0 = 0; }
void fd2_m_clr0_mask(rec_mask *p) { p->f &= ~1; }
void fd2_m_set3_bf(rec_bf *p) { p->f.b3 = 1; }
void fd2_m_set3_mask(rec_mask *p) { p->f |= 0x08; }
void fd2_m_clr3_bf(rec_bf *p) { p->f.b3 = 0; }
void fd2_m_clr3_mask(rec_mask *p) { p->f &= ~0x08; }
/* a bit other than bit 0 read as 0 or 1 */
int fd2_m_get7_bf(rec_bf *p) { return p->f.b7; }
int fd2_m_get7_mask(rec_mask *p) { return (p->f & 0x80) != 0; }
int fd2_m_get7_shift(rec_mask *p) { return p->f >> 7; }
int fd2_m_get3_bf(rec_bf *p) { return p->f.b3; }
int fd2_m_get3_mask(rec_mask *p) { return (p->f >> 3) & 1; }
/* a variable written into one bit */
void fd2_m_put7_bf(rec_bf *p, int v) { p->f.b7 = v; }
void fd2_m_put7_mask(rec_mask *p, int v) { p->f = (p->f & ~0x80) | ((v & 1) << 7); }

/* ---- odd-offset fields of a packed struct ---- */
#pragma pack(1)
typedef struct { uint8 a; uint16 w; uint8 b; uint32 d; uint16 w2; } odd;
#pragma pack()
odd fd2_m_g_odd;
int fd2_m_size_odd(void) { return sizeof(odd); }
int fd2_m_odd_rdw(odd *p) { return p->w; }
void fd2_m_odd_wrw(odd *p, int v) { p->w = v; }
void fd2_m_odd_wrwconst(odd *p) { p->w = 0x1234; }
int fd2_m_odd_rdb(odd *p) { return p->b; }
uint32 fd2_m_odd_rdd(odd *p) { return p->d; }
void fd2_m_odd_wrd(odd *p) { p->d = 0x11223344; }
int fd2_m_odd_rdw2(odd *p) { return p->w2; }
int fd2_m_odd_rdglobal(void) { return fd2_m_g_odd.w; }

/* ---- offsetof on a packed struct as a constant expression ---- */
#pragma pack(1)
typedef struct { uint8 a; uint16 w; uint8 b[3]; uint16 z; } offs;
#pragma pack()
extern void fd2_m_take(int off);
int fd2_m_off_w(void) { return offsetof(offs, w); }
int fd2_m_off_b(void) { return offsetof(offs, b); }
int fd2_m_off_z(void) { return offsetof(offs, z); }
void fd2_m_off_arg(void) { fd2_m_take(offsetof(offs, z)); }
int fd2_m_off_case(int off)
{
    switch (off) {
    case offsetof(offs, a): return 1;
    case offsetof(offs, w): return 2;
    case offsetof(offs, b): return 3;
    case offsetof(offs, z): return 4;
    }
    return 0;
}
/* not const: WCC386 puts a const table into the code segment under the flat model */
static uint8 fd2_m_off_table[] = { offsetof(offs, w), offsetof(offs, z) };
int fd2_m_off_init(int i) { return fd2_m_off_table[i]; }
/* the form of ASSERT_OFFSET: a typedef of an array whose size is 1 when the condition holds */
typedef char fd2_m_assert_typedef[offsetof(offs, z) == 6 ? 1 : -1];
/* the same condition as a file-scope array: this one is an object */
char fd2_m_assert_object[offsetof(offs, z) == 6 ? 1 : -1];

/* ---- enum constants as case labels ---- */
enum e_state { ST_IDLE, ST_WALK = 3, ST_DEAD = 9 };
int fd2_m_case_enum(enum e_state s)
{
    switch (s) { case ST_IDLE: return 0; case ST_WALK: return 1; case ST_DEAD: return 2; }
    return -1;
}
int fd2_m_case_u8(uint8 s)
{
    switch (s) { case ST_IDLE: return 0; case ST_WALK: return 1; case ST_DEAD: return 2; }
    return -1;
}

/* Phrasings of comparing or masking a byte or word. Every function is fd2_m_<name>.
 * Valid C and C++. */
typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef struct { u8 a[5]; u8 flags; u16 w; s8 sc; char pc; u8 b[0x40]; } rec;
enum small { E_FIVE = 5, E_MASK = 1, E_ZERO = 0 };
#define D_FIVE 5
#define D_MASK 1
extern rec *arr;
extern rec one;
extern u8 *bp;
extern u8 gb;
extern u16 gw;
extern void g(int);

void fd2_m_eq_lit_ptr(void) { if (bp[0x10] == 5) g(1); }
void fd2_m_eq_lit_global(void) { if (gb == 5) g(1); }
void fd2_m_eq_lit_member(void) { if (one.flags == 5) g(1); }
void fd2_m_eq_lit_arr_member(unsigned long i) { if (arr[i].flags == 5) g(1); }
void fd2_m_eq_define(void) { if (bp[0x10] == D_FIVE) g(1); }
void fd2_m_eq_enum(void) { if (bp[0x10] == E_FIVE) g(1); }
void fd2_m_eq_char_lit(void) { if (bp[0x10] == 'a') g(1); }
void fd2_m_eq_unsigned_lit(void) { if (bp[0x10] == 5u) g(1); }
void fd2_m_eq_long_lit(void) { if (bp[0x10] == 5L) g(1); }
void fd2_m_eq_cast_u8_lit(void) { if (bp[0x10] == (u8)5) g(1); }
void fd2_m_eq_cast_int_lhs(void) { if ((int)bp[0x10] == 5) g(1); }
void fd2_m_eq_local(void) { u8 v = bp[0x10]; if (v == 5) g(1); }
void fd2_m_eq_int_local(void) { int v = bp[0x10]; if (v == 5) g(1); }
void fd2_m_eq_param(u8 v) { if (v == 5) g(1); }
void fd2_m_ne_lit(void) { if (bp[0x10] != 5) g(1); }
void fd2_m_gt_lit(void) { if (bp[0x10] > 5) g(1); }
void fd2_m_lt_lit(void) { if (bp[0x10] < 5) g(1); }
void fd2_m_eq_ff(void) { if (bp[0x10] == 0xFF) g(1); }
void fd2_m_eq_lit_while(void) { while (bp[0x10] == 5) g(1); }
void fd2_m_eq_lit_and(void) { if (bp[0x10] == 5 && bp[0x11] == 6) g(1); }
void fd2_m_eq_lit_ternary(void) { g(bp[0x10] == 5 ? 3 : 4); }
void fd2_m_switch_two(void) { switch (bp[0x10]) { case 5: g(1); break; case 9: g(2); break; } }
void fd2_m_schar_eq_lit(void) { if (one.sc == 5) g(1); }
void fd2_m_plain_char_eq_lit(void) { if (one.pc == 5) g(1); }

void fd2_m_zero_truth(void) { if (bp[0x10]) g(1); }
void fd2_m_zero_not(void) { if (!bp[0x10]) g(1); }
void fd2_m_zero_ne(void) { if (bp[0x10] != 0) g(1); }
void fd2_m_zero_eq(void) { if (bp[0x10] == 0) g(1); }
void fd2_m_zero_eq_enum(void) { if (bp[0x10] == E_ZERO) g(1); }
void fd2_m_zero_gt(void) { if (bp[0x10] > 0) g(1); }
void fd2_m_zero_local_truth(void) { u8 v = bp[0x10]; g(0); if (v) g(1); }
void fd2_m_zero_local_ne(void) { u8 v = bp[0x10]; g(0); if (v != 0) g(1); }
void fd2_m_zero_schar_truth(void) { if (one.sc) g(1); }
void fd2_m_zero_schar_ne(void) { if (one.sc != 0) g(1); }
void fd2_m_zero_call_truth(u8 (*f)(void)) { if (f()) g(1); }
void fd2_m_zero_call_ne(u8 (*f)(void)) { if (f() != 0) g(1); }

void fd2_m_word_eq_lit(void) { if (gw == 5) g(1); }
void fd2_m_word_truth(void) { if (gw) g(1); }
void fd2_m_word_ne_zero(void) { if (gw != 0) g(1); }
void fd2_m_word_member_eq(void) { if (one.w == 0x1234) g(1); }

void fd2_m_mask_lit(void) { if (bp[0x10] & 1) g(1); }
void fd2_m_mask_define(void) { if (bp[0x10] & D_MASK) g(1); }
void fd2_m_mask_enum(void) { if (bp[0x10] & E_MASK) g(1); }
void fd2_m_mask_lit_ne_zero(void) { if ((bp[0x10] & 1) != 0) g(1); }
void fd2_m_mask_lit_eq_zero(void) { if ((bp[0x10] & 1) == 0) g(1); }
void fd2_m_mask_lit_not(void) { if (!(bp[0x10] & 1)) g(1); }
void fd2_m_mask_lit_eq_mask(void) { if ((bp[0x10] & 1) == 1) g(1); }
void fd2_m_mask_cast_u8(void) { if ((u8)(bp[0x10] & 1)) g(1); }
void fd2_m_mask_member(unsigned long i) { if (arr[i].flags & 1) g(1); }
void fd2_m_mask_member_ne(unsigned long i) { if ((arr[i].flags & 1) != 0) g(1); }
void fd2_m_mask_80(void) { if (bp[0x10] & 0x80) g(1); }
int fd2_m_mask_return(unsigned long i) { return arr[i].flags & 1; }
int fd2_m_mask_return_ne(unsigned long i) { return (arr[i].flags & 1) != 0; }
u8 fd2_m_mask_return_u8(unsigned long i) { return arr[i].flags & 1; }

void fd2_m_zero_cast_int_ne(void) { if ((int)bp[0x10] != 0) g(1); }
void fd2_m_zero_cast_int_eq(void) { if ((int)bp[0x10] == 0) g(1); }
void fd2_m_zero_cast_int_truth(void) { if ((int)bp[0x10]) g(1); }
void fd2_m_zero_cast_uint_ne(void) { if ((unsigned)bp[0x10] != 0) g(1); }
void fd2_m_zero_int_local_ne(void) { int v = bp[0x10]; if (v != 0) g(1); }
void fd2_m_zero_int_local_truth(void) { int v = bp[0x10]; if (v) g(1); }
void fd2_m_zero_plus0_ne(void) { if (bp[0x10] + 0 != 0) g(1); }
void fd2_m_zero_ne_long(void) { if (bp[0x10] != 0L) g(1); }
void fd2_m_word_cast_int_eq(void) { if ((int)gw == 5) g(1); }
void fd2_m_word_cast_int_ne_zero(void) { if ((int)gw != 0) g(1); }
void fd2_m_eq_cast_uint_lhs(void) { if ((unsigned)bp[0x10] == 5) g(1); }
void fd2_m_eq_plus0(void) { if (bp[0x10] + 0 == 5) g(1); }

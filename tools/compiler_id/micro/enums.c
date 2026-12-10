/* Enum constants against the literal and the #define of the same value, one function per use and
 * phrasing: masking a byte and testing it, choosing a value, comparing, setting and clearing bits,
 * assigning, a signed compare, an unsigned 32-bit compare, multiplying, passing as an argument, a signed division and remainder. In each family the literal's
 * function comes first. Every function is fd2_m_<name>. Valid C and C++.
 *   enum flags: every value fits a byte.   enum word: a member is 0x140.   enum wide: a member is
 *   0x7fffffff.   The fourth enum has no name. */
typedef unsigned char uint8;
enum flags { FLAG_A = 0x01, FLAG_B = 0x40, FLAG_C = 0x41 };
enum wide { WFLAG_A = 0x01, WFLAG_B = 0x40, WFLAG_C = 0x41, WFLAG_FORCE = 0x7fffffff };
enum word { MFLAG_A = 0x01, MFLAG_B = 0x40, MFLAG_C = 0x41, MFLAG_BIG = 0x140 };
enum { AFLAG_B = 0x40 };
#define DFLAG_B 0x40
extern uint8 g;
extern unsigned gu;
struct s { uint8 a; uint8 f; };
extern struct s gs;
extern void sink(void);
void fd2_m_mask_lit(void)      { if (g & 0x40) sink(); }
void fd2_m_mask_def(void)      { if (g & DFLAG_B) sink(); }
void fd2_m_mask_enum(void)     { if (g & FLAG_B) sink(); }
void fd2_m_mask_word(void)     { if (g & MFLAG_B) sink(); }
void fd2_m_mask_anon(void)     { if (g & AFLAG_B) sink(); }
void fd2_m_mask_wide(void)     { if (g & WFLAG_B) sink(); }
void fd2_m_mask_cint(void)     { if (g & (int)FLAG_B) sink(); }
void fd2_m_mask_cu8(void)      { if (g & (uint8)FLAG_B) sink(); }
void fd2_m_mask_cuns(void)     { if (g & (unsigned)FLAG_B) sink(); }
void fd2_m_mask_plus(void)     { if (g & +FLAG_B) sink(); }
void fd2_m_fld_lit(void)       { if (gs.f & 0x40) sink(); }
void fd2_m_fld_enum(void)      { if (gs.f & FLAG_B) sink(); }
void fd2_m_fld_wide(void)      { if (gs.f & WFLAG_B) sink(); }
void fd2_m_fld_cint(void)      { if (gs.f & (int)FLAG_B) sink(); }
int  fd2_m_val_lit(int c)      { return c ? 1 : 0x40; }
int  fd2_m_val_enum(int c)     { return c ? FLAG_A : FLAG_B; }
int  fd2_m_val_word(int c)     { return c ? MFLAG_A : MFLAG_B; }
int  fd2_m_val_wide(int c)     { return c ? WFLAG_A : WFLAG_B; }
int  fd2_m_val_cint(int c)     { return c ? (int)FLAG_A : (int)FLAG_B; }
void fd2_m_cmp_lit(void)       { if (g == 0x40) sink(); }
void fd2_m_cmp_enum(void)      { if (g == FLAG_B) sink(); }
void fd2_m_cmp_wide(void)      { if (g == WFLAG_B) sink(); }
void fd2_m_or_lit(void)        { g |= 0x40; }
void fd2_m_or_enum(void)       { g |= FLAG_B; }
void fd2_m_or_wide(void)       { g |= WFLAG_B; }
void fd2_m_clr_lit(void)       { g &= ~0x40; }
void fd2_m_clr_enum(void)      { g &= ~FLAG_B; }
void fd2_m_clr_wide(void)      { g &= ~WFLAG_B; }
void fd2_m_clr_cint(void)      { g &= ~(int)FLAG_B; }
void fd2_m_set_lit(void)       { g = 0x40; }
void fd2_m_set_enum(void)      { g = FLAG_B; }
void fd2_m_scmp_lit(int x)     { if (x < 0x40) sink(); }
void fd2_m_scmp_enum(int x)    { if (x < FLAG_B) sink(); }
void fd2_m_scmp_word(int x)    { if (x < MFLAG_B) sink(); }
void fd2_m_scmp_wide(int x)    { if (x < WFLAG_B) sink(); }
void fd2_m_scmp_cint(int x)    { if (x < (int)FLAG_B) sink(); }
void fd2_m_sgt_lit(int x)      { if (x > 3) sink(); }
void fd2_m_sgt_ge(int x)       { if (x >= 4) sink(); }
void fd2_m_ucmp_lit(void)      { if (gu > 0x40) sink(); }
void fd2_m_ucmp_enum(void)     { if (gu > FLAG_B) sink(); }
void fd2_m_ucmp_word(void)     { if (gu > MFLAG_B) sink(); }
void fd2_m_ucmp_wide(void)     { if (gu > WFLAG_B) sink(); }
void fd2_m_ucmp_cint(void)     { if (gu > (int)FLAG_B) sink(); }
void fd2_m_ucmp_cuns(void)     { if (gu > (unsigned)FLAG_B) sink(); }
void fd2_m_ucmp_swap(void)     { if (FLAG_B < gu) sink(); }
void fd2_m_ucmp_anon(void)     { if (gu > AFLAG_B) sink(); }
void fd2_m_ueq_lit(void)       { if (gu == 0x40) sink(); }
void fd2_m_ueq_enum(void)      { if (gu == FLAG_B) sink(); }
void fd2_m_ueq_wide(void)      { if (gu == WFLAG_B) sink(); }
int  fd2_m_mul_lit(int x)      { return x * 0x40 + 1; }
int  fd2_m_mul_enum(int x)     { return x * FLAG_B + FLAG_A; }
int  fd2_m_mul_wide(int x)     { return x * WFLAG_B + WFLAG_A; }
void fd2_m_arg_lit(void (*f)(int)) { f(0x40); }
void fd2_m_arg_enum(void (*f)(int)) { f(FLAG_B); }
void fd2_m_arg_wide(void (*f)(int)) { f(WFLAG_B); }
int  fd2_m_div_lit(int x)      { return x / 0x41; }
int  fd2_m_div_enum(int x)     { return x / FLAG_C; }
int  fd2_m_div_word(int x)     { return x / MFLAG_C; }
int  fd2_m_div_wide(int x)     { return x / WFLAG_C; }
int  fd2_m_div_cint(int x)     { return x / (int)FLAG_C; }
int  fd2_m_mod_lit(int x)      { return x % 0x41; }
int  fd2_m_mod_enum(int x)     { return x % FLAG_C; }
int  fd2_m_mod_word(int x)     { return x % MFLAG_C; }
int  fd2_m_mod_wide(int x)     { return x % WFLAG_C; }
int  fd2_m_mod_cint(int x)     { return x % (int)FLAG_C; }

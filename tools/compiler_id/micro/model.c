/* What the memory model changes: every construct here is compiled by both compilers with no -m
 * option, with -ms and with -mf (memmodel.py micro). Functions are named m_*; every other public
 * symbol is data. The file is valid C and C++. */
#include <string.h>

extern void sink(void *p);
extern int ext(int v);

struct s4 { int a; };
struct s8 { int a, b; };
struct s12 { int a, b, c; };
struct s16 { int a, b, c, d; };
struct s40 { int a[10]; };
struct s7 { char c[7]; };
struct s23 { char c[23]; };
struct mixed { int x; short y; char z[9]; };

extern int take12(struct s12 v);

const int g_const[4] = { 11, 12, 13, 14 };
static const int s_const[3] = { 7, 8, 9 };
/* const objects that are not arrays; declared first so that they are public in C++ too */
extern const int k_int;
extern const struct s8 k_s8;
extern const double k_dbl;
const int k_int = 21;
const struct s8 k_s8 = { 1, 2 };
const double k_dbl = 1.5;
int g_init = 5;
int g_bss;
struct s12 g_s12;

/* local aggregates with initial values */
int m_init_cword(void) { char cword[] = "  \0"; sink(cword); return cword[0]; }
int m_init_int4(void) { int a[4] = { 1, 2, 3, 4 }; sink(a); return a[0]; }
int m_init_int16(void) { int a[16] = { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 }; sink(a); return a[0]; }
int m_init_char32(void) { char s[] = "hello world, this is a long one"; sink(s); return s[0]; }
int m_init_char7(void) { char s[7] = "abcdef"; sink(s); return s[0]; }
int m_init_struct(void) { struct mixed s = { 1, 2, "abc" }; sink(&s); return s.x; }
int m_init_zero(void) { int a[16] = { 0 }; sink(a); return a[0]; }
/* small byte arrays: one dword move, MOVSW + MOVSB, one byte move */
int m_init_byte4(int i) { unsigned char a[4] = { 0x3F, 0x33, 0x35, 0x35 }; return a[i]; }
int m_init_byte3(void) { unsigned char a[3] = { 0, 0xD3, 0 }; sink(a); return a[0]; }
int m_init_byte1(void) { unsigned char a[1] = { 1 }; sink(a); return a[0]; }

/* structure copies */
void m_copy_s4(struct s4 *d, struct s4 *s) { *d = *s; }
void m_copy_s8(struct s8 *d, struct s8 *s) { *d = *s; }
void m_copy_s12(struct s12 *d, struct s12 *s) { *d = *s; }
void m_copy_s16(struct s16 *d, struct s16 *s) { *d = *s; }
void m_copy_s40(struct s40 *d, struct s40 *s) { *d = *s; }
void m_copy_s7(struct s7 *d, struct s7 *s) { *d = *s; }
void m_copy_s23(struct s23 *d, struct s23 *s) { *d = *s; }
void m_copy_global(struct s12 *s) { g_s12 = *s; }
void m_copy_local(struct s12 *s) { struct s12 t; t = *s; sink(&t); }
struct s12 m_ret_s12(struct s12 *s) { return *s; }
int m_pass_s12(struct s12 *s) { return take12(*s); }

/* library string functions */
void m_memcpy(char *d, char *s, unsigned n) { memcpy(d, s, n); }
void m_memcpy_k(char *d, char *s) { memcpy(d, s, 20); }
void m_memset(char *d) { memset(d, 0, 32); }
unsigned m_strlen(char *s) { return strlen(s); }
void m_strcpy(char *d) { strcpy(d, "abcdefg"); }
int m_memcmp(char *a, char *b) { return memcmp(a, b, 8); }

/* constants and tables */
const char *m_str(void) { return "string literal"; }
void m_str2(void) { sink((void *)"rb"); sink((void *)"rb"); }
double m_dbl(double x) { return x * 3.25 + 1.5; }
float m_flt(float x) { return x * 2.5f; }
int m_switch(int x) {
    switch (x) {
    case 0: return ext(1);
    case 1: return ext(5);
    case 2: return ext(9);
    case 3: return ext(2);
    case 4: return ext(77);
    case 5: return ext(31);
    case 6: return ext(8);
    case 7: return ext(4);
    }
    return 0;
}
int m_globals(int i) { return g_const[i] + s_const[i] + g_init + g_bss; }
int m_kconst(int i) { return k_int + k_s8.b + (int)k_dbl + i; }
/* a const scalar compared in the module that defines it, and a variable that is not const */
int m_kfold(int i) { if (k_int == 21) return ext(i); return i; }
int m_gfold(int i) { if (g_init == 5) return ext(i); return i; }
int m_static(int i) { static const int t[4] = { 21, 22, 23, 24 }; static int u[2] = { 1, 2 }; return t[i] + u[i & 1]; }
int m_fptr(int i) { static int (*const tab[2])(int) = { ext, m_globals }; return tab[i](i); }

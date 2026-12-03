/* Constants written as literals, as #define and as enum constants in arithmetic. Every function
 * is fd2_m_<name>. Valid C and C++. */
typedef unsigned char u8;
enum small { E_HUNDRED = 100, E_A = 0x1F, E_B = 0x2A, E_COUNT = 7 };
enum wide { W_HUNDRED = 100, W_BIG = 0x12345 };
#define D_HUNDRED 100
extern void g(int);
extern int n;

int fd2_m_div_lit(int x) { return x / 100; }
int fd2_m_div_define(int x) { return x / D_HUNDRED; }
int fd2_m_div_enum(int x) { return x / E_HUNDRED; }
int fd2_m_div_wide_enum(int x) { return x / W_HUNDRED; }
int fd2_m_mod_enum(int x) { return x % E_HUNDRED; }
unsigned fd2_m_choice_lit(int a, int b) { unsigned v; v = (a == b) ? 0x1F : 0x2A; return v; }
unsigned fd2_m_choice_enum(int a, int b) { unsigned v; v = (a == b) ? E_A : E_B; return v; }
int fd2_m_less_lit(int i) { if (i < 7) g(1); return 0; }
int fd2_m_less_enum(int i) { if (i < E_COUNT) g(1); return 0; }
void fd2_m_loop_enum_bound(void) { int i; for (i = 0; i < E_COUNT; i++) g(i); }

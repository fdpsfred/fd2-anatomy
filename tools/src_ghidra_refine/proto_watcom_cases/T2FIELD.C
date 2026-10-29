/* Q2: enum-typed field in pack(1) struct vs uint8 field.
   -DV_ENUM : field type is enum, constants are enum constants
   -DV_DEF  : field type is uint8, constants are #define
   (none)   : field type is uint8, constants are enum constants */
typedef unsigned char uint8;
enum e_kind { K_NONE = 0, K_A = 1, K_B = 5, K_MAX = 200 };
#ifdef V_DEF
#define C_NONE 0
#define C_A 1
#define C_B 5
#define C_MAX 200
#else
#define C_NONE K_NONE
#define C_A K_A
#define C_B K_B
#define C_MAX K_MAX
#endif
#ifdef V_ENUM
typedef enum e_kind FT;
#else
typedef uint8 FT;
#endif
#pragma pack(1)
typedef struct { uint8 x; FT kind; uint8 y; } rec;
#pragma pack()
rec g_rec[4];
int  rd(rec *p)              { return p->kind; }
void wr(rec *p)              { p->kind = C_B; }
void wr_v(rec *p, int v)     { p->kind = v; }
void cp(rec *d, rec *s)      { d->kind = s->kind; }
int  eq(rec *p)              { if (p->kind == C_A) return 1; return 0; }
int  ne0(rec *p)             { return p->kind != C_NONE; }
int  lt(rec *p)              { if (p->kind < C_B) return 3; return 4; }
int  ge_max(rec *p)          { if (p->kind >= C_MAX) return 7; return 8; }
int  sw(rec *p) {
    switch (p->kind) { case C_A: return 10; case C_B: return 20; case C_MAX: return 30; }
    return 0;
}
int  idx(int i)              { return g_rec[i].kind == C_B; }
void inc(rec *p)             { p->kind++; }
int  size_rec(void)          { return sizeof(rec); }

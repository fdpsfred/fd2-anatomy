/* Q3: bitfields in pack(1). -DV_BF uses bitfields, otherwise mask ops on uint8 */
typedef unsigned char uint8;
#pragma pack(1)
typedef struct {
    unsigned char b0:1; unsigned char b1:1; unsigned char b2:1; unsigned char b3:1;
    unsigned char b4:1; unsigned char b5:1; unsigned char b6:1; unsigned char b7:1;
} bf8;
typedef struct { uint8 pre; bf8 f; uint8 post; } recbf;
typedef struct { uint8 pre; uint8 f; uint8 post; } recm;
typedef struct { unsigned int a:1; unsigned int b:3; } bfint4;
typedef struct { uint8 pre; unsigned int a:1; unsigned int b:3; uint8 post; } bfint_mix;
typedef struct { unsigned char lo:4; unsigned char hi:4; } nib;
#pragma pack()
int sz_bf8(void)     { return sizeof(bf8); }
int sz_recbf(void)   { return sizeof(recbf); }
int sz_bfint4(void)  { return sizeof(bfint4); }
int sz_bfmix(void)   { return sizeof(bfint_mix); }
int sz_nib(void)     { return sizeof(nib); }
/* bit allocation order */
bf8 g_bf;
void set_b0_g(void) { g_bf.b0 = 1; }
void set_b7_g(void) { g_bf.b7 = 1; }
nib g_nib;
void set_hi(void) { g_nib.hi = 3; }
#ifdef V_BF
int  test7(recbf *p)  { return p->f.b7; }
int  ifb7(recbf *p)   { if (p->f.b7) return 1; return 2; }
void set7(recbf *p)   { p->f.b7 = 1; }
void clr7(recbf *p)   { p->f.b7 = 0; }
int  test0(recbf *p)  { return p->f.b0; }
void set0(recbf *p)   { p->f.b0 = 1; }
void clr0(recbf *p)   { p->f.b0 = 0; }
int  test7n(recbf *p) { return p->f.b7 != 0; }
int  test7s(recbf *p) { return p->f.b7; }
int  test3(recbf *p)  { return p->f.b3; }
void set3(recbf *p)   { p->f.b3 = 1; }
void clr3(recbf *p)   { p->f.b3 = 0; }
void put7(recbf *p, int v) { p->f.b7 = v; }
int  test3x(recbf *p) { return p->f.b3; }
#else
int  test7(recm *p)   { return (p->f & 0x80) != 0; }
int  ifb7(recm *p)    { if (p->f & 0x80) return 1; return 2; }
void set7(recm *p)    { p->f |= 0x80; }
void clr7(recm *p)    { p->f &= ~0x80; }
int  test0(recm *p)   { return p->f & 1; }
void set0(recm *p)    { p->f |= 1; }
void clr0(recm *p)    { p->f &= ~1; }
int  test7n(recm *p)  { return (p->f & 0x80) != 0; }
int  test7s(recm *p)  { return p->f >> 7; }
int  test3(recm *p)   { return (p->f >> 3) & 1; }
void set3(recm *p)    { p->f |= 0x08; }
void clr3(recm *p)    { p->f &= ~0x08; }
void put7(recm *p, int v) { p->f = (p->f & ~0x80) | ((v & 1) << 7); }
int  test3x(recm *p)  { return (uint8)(p->f << 4) >> 7; }
#endif

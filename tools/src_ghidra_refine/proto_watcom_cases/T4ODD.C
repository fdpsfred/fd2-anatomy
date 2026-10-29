/* Q4: odd-offset uint16 in pack(1) */
typedef unsigned char uint8; typedef unsigned short uint16; typedef unsigned long uint32;
#pragma pack(1)
typedef struct { uint8 a; uint16 w; uint8 b; uint32 d; uint16 w2; } odd;
#pragma pack()
int  sz(void)              { return sizeof(odd); }
int  rd_w(odd *p)          { return p->w; }
void wr_w(odd *p, int v)   { p->w = v; }
void wr_wc(odd *p)         { p->w = 0x1234; }
int  rd_b(odd *p)          { return p->b; }
uint32 rd_d(odd *p)        { return p->d; }
void wr_d(odd *p)          { p->d = 0x11223344; }
int  rd_w2(odd *p)         { return p->w2; }
odd g_odd;
int  rd_gw(void)           { return g_odd.w; }

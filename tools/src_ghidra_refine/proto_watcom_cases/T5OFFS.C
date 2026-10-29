/* Q5: offsetof on pack(1) struct as constant expression */
#include <stddef.h>
typedef unsigned char uint8; typedef unsigned short uint16;
#pragma pack(1)
typedef struct { uint8 a; uint16 w; uint8 b[3]; uint16 z; } rec;
#pragma pack()
extern void take(int off);
int o_w(void)  { return offsetof(rec, w); }
int o_b(void)  { return offsetof(rec, b); }
int o_z(void)  { return offsetof(rec, z); }
void call_take(void) { take(offsetof(rec, z)); }
int which(int off) {
    switch (off) {
    case offsetof(rec, a): return 1;
    case offsetof(rec, w): return 2;
    case offsetof(rec, b): return 3;
    case offsetof(rec, z): return 4;
    }
    return 0;
}
static const uint8 offs_tab[] = { offsetof(rec, w), offsetof(rec, z) };
int tab(int i) { return offs_tab[i]; }
char arr_check[offsetof(rec, z) == 6 ? 1 : -1];
uint8 rd_via(rec *p) { return *((uint8 *)p + offsetof(rec, b)); }

/* Q6b: anonymous union only (no anonymous struct) */
typedef unsigned char uint8; typedef unsigned short uint16;
#pragma pack(1)
typedef struct {
    uint8 x;
    union { uint16 w; uint8 b[2]; };
    uint8 y;
} rec;
#pragma pack()
int  sz(void)        { return sizeof(rec); }
int  rd_w(rec *p)    { return p->w; }
int  rd_b1(rec *p)   { return p->b[1]; }

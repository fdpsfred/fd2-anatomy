/* Q6c: anonymous struct only; the union is named */
typedef unsigned char uint8;
#pragma pack(1)
typedef struct {
    uint8 x;
    union { uint8 raw; struct { uint8 lo:4; uint8 hi:4; } nb; } u;
    struct { uint8 p; uint8 q; };
} rec;
#pragma pack()
int  sz(void)        { return sizeof(rec); }
int  rd_q(rec *p)    { return p->q; }
int  rd_hi(rec *p)   { return p->u.nb.hi; }

/* Q6: anonymous union containing an anonymous struct, in C mode */
typedef unsigned char uint8;
#pragma pack(1)
typedef struct {
    uint8 x;
    union { uint8 raw; struct { uint8 lo:4; uint8 hi:4; }; };
    uint8 y;
} rec;
#pragma pack()
int  sz(void)        { return sizeof(rec); }
int  rd_raw(rec *p)  { return p->raw; }
int  rd_hi(rec *p)   { return p->hi; }

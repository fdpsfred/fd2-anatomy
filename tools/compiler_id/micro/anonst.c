/* An anonymous struct inside a packed struct, directly and inside an anonymous union: the C
   compiler takes both, the C++ compiler neither. Evidence of
   rebuild_info/equivalence/watcom_abi.md, "type layout and constants". */
typedef unsigned char uint8;

#pragma pack(1)
typedef struct {
    uint8 x;
    struct { uint8 p; uint8 q; };
} rec_struct;
typedef struct {
    uint8 x;
    union { uint8 raw; struct { uint8 lo:4; uint8 hi:4; }; };
    uint8 y;
} rec_both;
#pragma pack()

int fd2_m_size_struct(void) { return sizeof(rec_struct); }
int fd2_m_struct_rdq(rec_struct *p) { return p->q; }
int fd2_m_size_both(void) { return sizeof(rec_both); }
int fd2_m_both_rdraw(rec_both *p) { return p->raw; }
int fd2_m_both_rdhi(rec_both *p) { return p->hi; }
int fd2_m_both_rdy(rec_both *p) { return p->y; }

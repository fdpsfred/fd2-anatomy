/* An anonymous union inside a packed struct. Evidence of
   rebuild_info/equivalence/watcom_abi.md, "type layout and constants". */
typedef unsigned char uint8;
typedef unsigned short uint16;

#pragma pack(1)
typedef struct {
    uint8 x;
    union { uint16 w; uint8 b[2]; };
    uint8 y;
} rec_union;
#pragma pack()

int fd2_m_size_union(void) { return sizeof(rec_union); }
int fd2_m_union_rdw(rec_union *p) { return p->w; }
int fd2_m_union_rdb1(rec_union *p) { return p->b[1]; }
int fd2_m_union_rdy(rec_union *p) { return p->y; }

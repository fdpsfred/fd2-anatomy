/* Fixups of the two widths the compilers write: 4 bytes (a near address, the distance of a near
 * call) and 6 bytes (a far address: offset and selector). In fd2_m_table a known value stands
 * behind each address, so the object shows where the address ends. */
char fd2_m_near[4] = { 1 };
char __far fd2_m_far[4] = { 2 };

#pragma pack(1)
struct fd2_m_entry {
    char __far *far_ptr;
    unsigned long mark1;
    char *near_ptr;
    unsigned long mark2;
};

struct fd2_m_entry fd2_m_table = { fd2_m_far, 0x11223344, fd2_m_near, 0x55667788 };

extern void __far fd2_m_far_function(void);

void fd2_m_call_far(void) { fd2_m_far_function(); }

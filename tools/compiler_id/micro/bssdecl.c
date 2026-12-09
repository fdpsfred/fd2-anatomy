/* bss.c with the five globals declared extern in the reverse order before their definitions,
 * as a header that lists them in another order than the module defines them. */
extern int fd2_m_k5;
extern unsigned char fd2_m_a4;
extern int fd2_m_x3;
extern int fd2_m_c2;
extern int fd2_m_q1;

int fd2_m_q1;
int fd2_m_c2;
int fd2_m_x3;
unsigned char fd2_m_a4;
int fd2_m_k5;

int fd2_m_use(void)
{
    return fd2_m_q1 + fd2_m_c2 + fd2_m_x3 + fd2_m_a4 + fd2_m_k5;
}

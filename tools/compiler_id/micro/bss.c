/* Uninitialised globals, defined in an order that is not the alphabetical one (q1 c2 x3 a4
 * k5), with nothing else declared: which segment each compiler puts them in and in which
 * order. bssdecl.c is the same file with the five declared extern in the reverse order
 * first. */
int fd2_m_q1;
int fd2_m_c2;
int fd2_m_x3;
unsigned char fd2_m_a4;
int fd2_m_k5;

int fd2_m_use(void)
{
    return fd2_m_q1 + fd2_m_c2 + fd2_m_x3 + fd2_m_a4 + fd2_m_k5;
}

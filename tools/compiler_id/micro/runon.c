/* A function laid out in two stretches. fd2_m_wrapper does nothing but call fd2_m_target, so
   the compilers emit it as its stack probe alone and let it run on into fd2_m_target's entry,
   which they put right behind it; the loop of fd2_m_target is then laid out in front of both,
   behind the RET of fd2_m_before. Cutting the object at its public symbols would count that
   loop to fd2_m_before. Each function reads and writes its own globals, so the globals a
   function's code refers to tell whose code it is. */
extern unsigned char *fd2_m_units;
extern unsigned char *fd2_m_slots;
extern int fd2_m_count;
extern int fd2_m_code;

void fd2_m_before(int first, int last, unsigned int v)
{
    int i;
    unsigned char *s;

    for (i = first; i <= last; i++) {
        s = fd2_m_slots + i * 80;
        s[0x34] = (s[0x34] & 0xF0) | (unsigned char)v;
    }
}

void fd2_m_target(void)
{
    int i;
    unsigned char *u;

    fd2_m_code = 2;
    for (i = 0; i < fd2_m_count; i++) {
        u = fd2_m_units + i * 80;
        if (u[6] == 0 && (u[5] & 1) == 0) {
            fd2_m_code = 0;
        }
    }
    if ((fd2_m_units[5] & 1) != 0) {
        fd2_m_code = 1;
    }
}

void fd2_m_wrapper(unsigned int arg)
{
    fd2_m_target();
}

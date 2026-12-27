/* runon.c with the functions defined in another order: the wrapper first, then another
   function, then the function the wrapper calls. The compilers put the entry of
   fd2_m_target behind the wrapper, which runs on into it, and leave its loop at the place
   where fd2_m_target is defined, behind the RET of fd2_m_between. */
extern unsigned char *fd2_m_units;
extern unsigned char *fd2_m_slots;
extern int fd2_m_count;
extern int fd2_m_code;

void fd2_m_target(void);

void fd2_m_wrapper(unsigned int arg)
{
    fd2_m_target();
}

void fd2_m_between(int first, int last, unsigned int v)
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

/* A function with floating-point code, for fpmodel.py: which symbols and libraries the object
 * asks for under each floating-point option. fpnone.c is the same without floating point. */
int fd2_m_scale(int x)
{
    return (int)((float)x * 1.5);
}

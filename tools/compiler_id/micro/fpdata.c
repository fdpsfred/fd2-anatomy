/* A floating-point variable and no floating-point instruction, for fpmodel.py. */
double fd2_m_ratio = 1.5;

int fd2_m_scale(int x)
{
    return x * (int)sizeof(fd2_m_ratio);
}

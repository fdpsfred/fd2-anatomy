/* mathi.c with __NO_MATH_OPS defined before <math.h>. */
#define __NO_MATH_OPS
#include <math.h>

double fd2_m_sqrt(double x)
{
    return sqrt(x);
}

double fd2_m_sin(double x)
{
    return sin(x);
}

double fd2_m_cos(double x)
{
    return cos(x);
}

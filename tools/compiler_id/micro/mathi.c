/* Math library functions with <math.h> as it comes: the header marks sqrt, sin and others
 * intrinsic (#pragma intrinsic) unless __NO_MATH_OPS is defined. mathn.c is the same file with
 * the macro defined. Which function each compiler calls is read from the object's externals. */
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

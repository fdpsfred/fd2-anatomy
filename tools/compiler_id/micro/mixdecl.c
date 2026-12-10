/* A declaration after a statement in a block, and one in a for statement: C++ allows both, C89
   neither. */
int fd2_m_decl_after_statement(int a)
{
    int x = a;
    x++;
    int y = x * 2;
    return y;
}

int fd2_m_decl_in_for(int n)
{
    int sum = 0;
    for (int i = 0; i < n; i++)
        sum += i;
    return sum;
}

/* The same assertion as dimok.c with a condition that does not hold: the array size is -1 and
   the compile must stop. */
typedef struct { char a; short w; } fd2_m_pair;
typedef char fd2_m_assert_fails[sizeof(fd2_m_pair) == 5 ? 1 : -1];

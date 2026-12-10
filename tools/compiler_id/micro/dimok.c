/* The form of ASSERT_OFFSET / ASSERT_SIZE with a condition that holds: a typedef of an array of
   size 1. The object must hold nothing. Evidence of rebuild_info/equivalence/watcom_abi.md,
   "type layout and constants". */
typedef struct { char a; short w; } fd2_m_pair;
typedef char fd2_m_assert_holds[sizeof(fd2_m_pair) == 4 ? 1 : -1];

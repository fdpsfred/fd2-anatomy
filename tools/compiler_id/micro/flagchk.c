/* Compiles only when the first and the last flag of quirks.py's list both reached the
   compiler whole. */
#if !defined(FD2_M_FLAG_A0) || FD2_M_FLAG_B3 != 3
#error not every flag arrived
#endif
int fd2_m_flags_arrived = FD2_M_FLAG_A0 + FD2_M_FLAG_B3;

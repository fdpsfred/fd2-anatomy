/* One public symbol with C linkage; quirks.py links two objects of this file with hello.c to
   see what the linker says about a symbol defined twice. */
#ifdef __cplusplus
extern "C" {
#endif
extern int fd2_m_defined_twice;
int fd2_m_defined_twice = 1;
#ifdef __cplusplus
}
#endif

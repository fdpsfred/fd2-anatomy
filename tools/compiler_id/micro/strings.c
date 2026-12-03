/* A literal used several times in one module, in one function and across functions. */
extern void h(const char *, const char *);
void fd2_m_same_function(void) { h("DUP.TXT", "rb"); h("DUP.TXT", "rb"); }
void fd2_m_other_function(void) { h("DUP.TXT", "rb"); h("ONCE.TXT", "wb"); }

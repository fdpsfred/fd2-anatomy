/* Loop phrasings. Every function is fd2_m_<name>; g() keeps the body alive. Valid C and C++. */
extern void g(int);
extern int n;
extern int gi;
extern unsigned char tab[];

void fd2_m_for_lt_const(void) { int i; for (i = 0; i < 10; i++) g(i); }
void fd2_m_for_lt_global(void) { int i; for (i = 0; i < n; i++) g(i); }
void fd2_m_for_le_global(void) { int i; for (i = 0; i <= n; i++) g(i); }
void fd2_m_for_ne_global(void) { int i; for (i = 0; i != n; i++) g(i); }
void fd2_m_for_preinc(void) { int i; for (i = 0; i < n; ++i) g(i); }
void fd2_m_for_step2(void) { int i; for (i = 0; i < n; i += 2) g(i); }
void fd2_m_for_down_gt(void) { int i; for (i = n; i > 0; i--) g(i); }
void fd2_m_for_down_ge(void) { int i; for (i = n - 1; i >= 0; i--) g(i); }
void fd2_m_for_unsigned(void) { unsigned i; for (i = 0; i < (unsigned)n; i++) g((int)i); }
void fd2_m_for_uchar(void) { unsigned char i; for (i = 0; i < 10; i++) g(i); }
void fd2_m_for_ushort(void) { unsigned short i; for (i = 0; i < 10; i++) g(i); }
void fd2_m_for_global_counter(void) { for (gi = 0; gi < n; gi++) g(gi); }
void fd2_m_for_ptr(void) { unsigned char *p; for (p = tab; p < tab + 10; p++) g(*p); }
void fd2_m_for_no_init(int i) { for (; i < n; i++) g(i); }
void fd2_m_for_no_step(void) { int i; for (i = 0; i < n;) { g(i); i++; } }
void fd2_m_for_no_cond(void) { int i; for (i = 0;; i++) { if (i >= n) break; g(i); } }
void fd2_m_for_comma(void) { int i, j; for (i = 0, j = 5; i < n; i++, j++) g(i + j); }
void fd2_m_for_continue(void) { int i; for (i = 0; i < n; i++) { if (i == 3) continue; g(i); } }
void fd2_m_for_break(void) { int i; for (i = 0; i < n; i++) { if (i == 3) break; g(i); } }
void fd2_m_for_nested(void) { int i, j; for (i = 0; i < n; i++) for (j = 0; j < 4; j++) g(i + j); }
void fd2_m_for_big_body(void) { int i; for (i = 0; i < n; i++) { g(i); g(i + 1); if (tab[i]) g(tab[i]); else g(0); g(i * 3); } }
void fd2_m_for_and_cond(void) { int i; for (i = 0; i < n && tab[i]; i++) g(i); }
void fd2_m_while_lt(void) { int i = 0; while (i < n) { g(i); i++; } }
void fd2_m_while_lt_const(void) { int i = 0; while (i < 10) { g(i); i++; } }
void fd2_m_while_postinc(void) { int i = 0; while (i++ < n) g(i); }
void fd2_m_while_dec(int k) { while (k--) g(k); }
void fd2_m_while_nonzero(int k) { while (k) { g(k); k--; } }
void fd2_m_while_1_break(void) { int i = 0; while (1) { if (i >= n) break; g(i); i++; } }
void fd2_m_while_1_break_mid(void) { int i = 0; while (1) { g(i); if (i >= n) break; i++; } }
void fd2_m_do_while(void) { int i = 0; do { g(i); i++; } while (i < n); }
void fd2_m_do_while_guarded(void) { int i = 0; if (i < n) do { g(i); i++; } while (i < n); }
void fd2_m_goto_step_first(void) { int i = 0; goto test; step: i++; test: if (i >= n) return; g(i); goto step; }
void fd2_m_goto_bottom_test(void) { int i = 0; goto test; body: g(i); i++; test: if (i < n) goto body; }
void fd2_m_goto_top_test(void) { int i = 0; top: if (i >= n) return; g(i); i++; goto top; }

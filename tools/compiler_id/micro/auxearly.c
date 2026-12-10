/* The same two functions as auxlate.c, with the burst that calls fd2_m_callee given before
   that function is defined: the C compiler takes it, the C++ compiler stops at the definition
   (E229). */
void fd2_m_callee(void);
extern void fd2_m_caller_body(void);
extern void fd2_m_callee_body(void);
#pragma aux fd2_m_callee_body = \
    "mov al,[esi]" \
    "stosb" \
    modify [eax esi edi];
#pragma aux fd2_m_caller_body = \
    "push ebp" \
    "call fd2_m_callee" \
    "pop ebp" \
    modify [eax ecx edx];

#pragma off (check_stack)
void fd2_m_caller(void)
{
    fd2_m_caller_body();
}

void fd2_m_callee(void)
{
    fd2_m_callee_body();
}
#pragma on (check_stack)

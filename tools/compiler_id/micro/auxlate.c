/* A #pragma aux code burst that calls a function defined further down in the file. The burst
   is given after that function's definition; the function that uses the burst is defined in
   front, with only the burst's prototype before it. Both compilers take this, and the
   functions keep their order in the object. Evidence of rebuild_info/src_conventions.md,
   "what the C++ compiler accepts". */
void fd2_m_callee(void);
extern void fd2_m_caller_body(void);
extern void fd2_m_callee_body(void);
#pragma aux fd2_m_callee_body = \
    "mov al,[esi]" \
    "stosb" \
    modify [eax esi edi];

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

#pragma aux fd2_m_caller_body = \
    "push ebp" \
    "call fd2_m_callee" \
    "pop ebp" \
    modify [eax ecx edx];

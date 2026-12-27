/*
 * check.c - does this machine's x87 give the wrong answer that the white-pillar crash needs?
 *
 * Prints to the screen and appends to CHECK.TXT, closing the file after every line so that
 * the lines before a crash are kept. Each test runs with two "scratch" values, 1.0 and then
 * infinity: the value the last double load and store left behind. A correct FPU does not
 * care. 86Box's recompiler for ARM64, before its commit c2d835ede6, computed the zero FTST
 * compares with from such a left-over value.
 */
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <stdlib.h>
#include <dos.h>
#include "types.h"
#include "globals.h"

extern double t_intrinsic(int v);       /* check_i.c: calls IF@DSQRT */
extern double t_named(int v);           /* check_n.c: calls sqrt */
extern void _set_matherr(int (*h)(void *));
extern unsigned char __8087, __real87;
void fd2_render_circle_anim_row(int cx, int cy, int r, int scale_num,
                                int start_row, int end_row, uint8 *remap);

static double finite_v = 1.0;
static double tmp_v;
static uint32 inf_bits[2] = { 0, 0x7ff00000 };
static int g_domain;

/* scratch value, integer operand and FTST inside one recompiled block */
unsigned short raw_ftst(double *scratch, double *tmp, int *v);
#pragma aux raw_ftst = \
    "fld qword ptr [eax]" "fstp qword ptr [edx]" "fild dword ptr [ecx]" \
    "ftst" "db 0dfh,0e0h" "fstp st(0)" \
    parm [eax] [edx] [ecx] value [ax] modify [eax];
void scratch_set(double *scratch, double *tmp);
#pragma aux scratch_set = "fld qword ptr [eax]" "fstp qword ptr [edx]" parm [eax] [edx];
unsigned short get_cw(unsigned short *p);
#pragma aux get_cw = "fnstcw [edx]" "mov ax,[edx]" parm [edx] value [ax];
unsigned short get_sw(void);
#pragma aux get_sw = "db 0dfh,0e0h" value [ax];
void get_env(void *p);
#pragma aux get_env = "fnstenv [edx]" "fldenv [edx]" parm [edx];
unsigned long get_msw(void);
#pragma aux get_msw = "xor eax,eax" "smsw ax" value [eax];

static int on_domain(void *e) { e = e; g_domain++; return 1; }

static void say(char *fmt, ...)
{
    va_list a;
    char b[200];
    FILE *f;
    va_start(a, fmt);
    vsprintf(b, fmt, a);
    va_end(a);
    printf("%s\n", b);
    f = fopen("CHECK.TXT", "a");
    if (f) { fprintf(f, "%s\n", b); fclose(f); }
}

static int bad_result(double got, int v)
{
    double d = got * got - (double)v;
    return d > 0.0001 || d < -0.0001;
}

static void test_ftst(char *name, double *scratch)
{
    int i, v, bad = 0;
    unsigned short sw, last = 0;
    for (i = 0; i < 20000; i++) {
        v = 1 + i % 121;
        sw = (unsigned short)(raw_ftst(scratch, &tmp_v, &v) & 0x4500);
        if (sw) { bad++; last = sw; }
    }
    say("  FTST        scratch=%-8s wrong %5d of 20000, last status %04X", name, bad, last);
}

static void test_sqrt(char *form, double (*fn)(int), char *name, double *scratch)
{
    int i, v, bad = 0;
    double r, last = -1.0;
    g_domain = 0;
    for (i = 0; i < 20000; i++) {
        v = 1 + i % 121;
        scratch_set(scratch, &tmp_v);
        r = fn(v);
        if (bad_result(r, v)) { bad++; last = r; }
    }
    say("  sqrt %-6s scratch=%-8s wrong %5d of 20000, last wrong %g, DOMAIN errors %d",
        form, name, bad, last, g_domain);
}

static uint8 table[256];

#define WORK_AREA_SIZE   0x25680
#define WORK_AREA_ORIGIN 0x8088
#define WORK_AREA_PITCH  0x1c8
#define VIEW_WIDTH       312
#define CENTER_X         156
#define CENTER_Y         111
#define RADIUS           11

/* Length of the run of one row, in integers only: twice the whole part of
   sqrt(RADIUS^2 - dy^2) * 16 / 10. */
static int expected_len(int row)
{
    int dy = row - CENTER_Y, h = 0;
    while (100 * (h + 1) * (h + 1) <= 256 * (RADIUS * RADIUS - dy * dy)) h++;
    return 2 * h;
}

/* pixels the function changed in one row of the work area = the run length */
static void test_circle(char *name, double *scratch)
{
    uint8 *buf = (uint8 *)malloc(WORK_AREA_SIZE);
    int n, row, x, len, bad = 0, lo = 9999, hi = 0;
    uint8 *p;
    if (buf == NULL) { say("  circle row  not run: no memory"); return; }
    memset(table, 1, 256);
    table[1] = 2;
    data_fd2_large_game_state_buffer_ptr = (uint32)buf;
    for (n = 0; n < 200; n++) {
        for (row = CENTER_Y - RADIUS + 1; row < CENTER_Y + RADIUS; row++) {
            memset(buf, 0, WORK_AREA_SIZE);
            scratch_set(scratch, &tmp_v);
            fd2_render_circle_anim_row(CENTER_X, CENTER_Y, RADIUS, 0x10, row, row + 1, table);
            p = buf + WORK_AREA_ORIGIN + row * WORK_AREA_PITCH;
            for (x = 0, len = 0; x < VIEW_WIDTH; x++) len += p[x] == 1;
            if (len < lo) lo = len;
            if (len > hi) hi = len;
            if (len != expected_len(row)) bad++;
        }
    }
    say("  circle row  scratch=%-8s run length %d..%d, wrong %d of 4200", name, lo, hi, bad);
    free(buf);
}

int main(void)
{
    unsigned short cw, sw = get_sw();
    uint32 env[8];
    union REGS r;
    double d;
    get_cw(&cw);
    get_env(env);
    memset(&r, 0, sizeof r);
    r.x.eax = 0x0204; r.h.bl = 7;
    int386(0x31, &r, &r);
    say("%s", CHECK_NAME);
    say("  FPU at main: CW=%04X SW=%04X TAG=%04X MSW=%04X __8087=%d __real87=%d INT7=%04X:%08X",
        cw, sw, (unsigned)env[2] & 0xffff, (unsigned)get_msw() & 0xffff, __8087, __real87,
        r.w.cx, (unsigned)r.x.edx);
    _set_matherr(on_domain);
    g_domain = 0;
    d = t_intrinsic(-4);
    say("  self-check: IF@DSQRT(-4)=%g, DOMAIN errors %d (expected 0 and 1)", d, g_domain);
    test_ftst("1.0", &finite_v);
    test_ftst("infinity", (double *)inf_bits);
    test_sqrt("IF@D", t_intrinsic, "1.0", &finite_v);
    test_sqrt("IF@D", t_intrinsic, "infinity", (double *)inf_bits);
    test_sqrt("named", t_named, "1.0", &finite_v);
    test_sqrt("named", t_named, "infinity", (double *)inf_bits);
    test_circle("1.0", &finite_v);
    say("  next: the game's circle with scratch=infinity (a crash here is the game's crash)");
    test_circle("infinity", (double *)inf_bits);
    say("  END");
    return 0;
}

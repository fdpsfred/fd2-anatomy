/* Q7: static const arrays, const globals, enum constants in switch case */
typedef unsigned char uint8;
enum e_state { ST_IDLE, ST_WALK = 3, ST_DEAD = 9 };
static const uint8 tbl[4] = { 1, 2, 3, 4 };
const int g_limit = 42;
const uint8 g_bytes[3] = { 7, 8, 9 };
int lut(int i)   { return tbl[i & 3] + g_bytes[i % 3]; }
int lim(void)    { return g_limit; }
int st(enum e_state s) {
    switch (s) { case ST_IDLE: return 0; case ST_WALK: return 1; case ST_DEAD: return 2; }
    return -1;
}
int st_u8(uint8 s) {
    switch (s) { case ST_IDLE: return 0; case ST_WALK: return 1; case ST_DEAD: return 2; }
    return -1;
}

/* Q1: sizeof(enum) for various value ranges, and signedness of the underlying type */
enum e_u7   { U7_A = 0, U7_B = 127 };
enum e_u8   { U8_A = 0, U8_B = 255 };
enum e_s8   { S8_A = -128, S8_B = 127 };
enum e_s8x  { S8X_A = -1, S8X_B = 200 };
enum e_u16  { U16_A = 0, U16_B = 0xFFFF };
enum e_s16  { S16_A = -1, S16_B = 0x7FFF };
enum e_neg  { NEG_A = -1, NEG_B = 5 };
enum e_big  { BIG_A = 0, BIG_B = 0x10000 };
enum e_one  { ONE_A };

int sz_u7(void)  { return sizeof(enum e_u7); }
int sz_u8(void)  { return sizeof(enum e_u8); }
int sz_s8(void)  { return sizeof(enum e_s8); }
int sz_s8x(void) { return sizeof(enum e_s8x); }
int sz_u16(void) { return sizeof(enum e_u16); }
int sz_s16(void) { return sizeof(enum e_s16); }
int sz_neg(void) { return sizeof(enum e_neg); }
int sz_big(void) { return sizeof(enum e_big); }
int sz_one(void) { return sizeof(enum e_one); }

/* array-size form */
char arr_u8[sizeof(enum e_u8)];
char arr_u16[sizeof(enum e_u16)];
char arr_big[sizeof(enum e_big)];

/* signedness: load each enum global into int (movzx vs movsx) */
enum e_u7  g_u7;
enum e_u8  g_u8;
enum e_s8  g_s8;
enum e_neg g_neg;
enum e_u16 g_u16;
enum e_s16 g_s16;
int ld_u7(void)  { return g_u7; }
int ld_u8(void)  { return g_u8; }
int ld_s8(void)  { return g_s8; }
int ld_neg(void) { return g_neg; }
int ld_u16(void) { return g_u16; }
int ld_s16(void) { return g_s16; }

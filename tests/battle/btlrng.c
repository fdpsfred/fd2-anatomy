/*
 * Frozen logic-net unit tests: src/battle/battle.c RNG primitive.
 *
 * fd2_advance_rng_state is the determinism foundation the deterministic
 * replay/capture system (tools/fd2_play) depends on: a pure add-and-rotate step over the
 * data_fd2_shared_rng_seed global, no callees, no spy doubles -> immune to the
 * coordinated-landing breakage that retired the broader per-function battle
 * spy tests (moved to legacy/tests_unit_spy/). Kept as a frozen regression net
 * per the test migration plan: if the RNG sequence ever drifts, every replay
 * golden and the host damage oracle (tools/fd2_play/expect.py) would silently
 * diverge, so this pins it directly.
 */
#include "testharn.h"
#include "fd2.h"

/* The expected values are the original's instructions carried out by hand
 * (fd2_advance_rng_state @ 0x4E893): 0x4E89B ADD AX,0x9014, then three
 * ROL AX,1 (0x4E89F, 0x4E8A2, 0x4E8A5), the result stored back at 0x4E8A8 and
 * returned in EAX (cleared by 0x4E893 XOR EAX,EAX).
 *   seed 0x0000: 0x0000 + 0x9014 = 0x9014, ROL 3 = 0x80A4
 *   seed 0x80A4: 0x80A4 + 0x9014 = 0x10B8 (16-bit), ROL 3 = 0x85C0 */

/* ---- Test: the first two values from seed 0 ---- */
static void test_rng_advance(void)
{
    uint32 r1;
    uint32 r2;
    data_fd2_shared_rng_seed = 0;
    r1 = fd2_advance_rng_state();
    ASSERT_EQ(r1, 0x80A4);
    ASSERT_EQ(data_fd2_shared_rng_seed, 0x80A4);
    r2 = fd2_advance_rng_state();
    ASSERT_EQ(r2, 0x85C0);
    ASSERT_EQ(data_fd2_shared_rng_seed, 0x85C0);
}

/* ---- Test: the value depends on the stored seed only ---- */
static void test_rng_deterministic(void)
{
    uint32 r1;
    uint32 r2;
    data_fd2_shared_rng_seed = 0x80A4;
    r1 = fd2_advance_rng_state();
    data_fd2_shared_rng_seed = 0x80A4;
    r2 = fd2_advance_rng_state();
    ASSERT_EQ(r1, 0x85C0);
    ASSERT_EQ(r2, 0x85C0);
}

void run_battle_btlrng_tests(void)
{
    SUITE_BEGIN(battle_btlrng);
    RUN_TEST(test_rng_advance);
    RUN_TEST(test_rng_deterministic);
    SUITE_END();
}

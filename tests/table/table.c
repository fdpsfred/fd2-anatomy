/*
 * unit tests for src/table/table.c
 */

#include <string.h>
#include "testharn.h"
#include "fd2.h"
#include <stdio.h>

#define USE_ITEM_ID 10

extern runtime_char g_test_rc_array[8];
extern int g_ail_vol_calls;
extern int g_ail_last_vol;
extern int g_ail_last_ramp;
extern uint8 data_fd2_audio_bgm_last_set_track_id;
extern uint8 data_fd2_battle_cast_anim_death_curse_hit_frame_counter;
extern uint8 data_fd2_battle_cast_anim_death_curse_alternating_blit_toggle;
extern int g_ending_menu_return;
extern int g_chapter_transition_return;
extern int g_play_sfx_with_handle_calls;
extern int g_play_sfx_sample_from_bank_calls;
extern int g_blit_indexed_sprite_calls;
extern uint32 g_blit_indexed_sprite_last_frame;
extern int g_blit_indexed_sprite_last_x;
extern int g_blit_indexed_sprite_last_y;
extern int g_composite_call_count;
extern int g_attack_dispatch_return;
extern int g_attack_dispatch_calls;
extern int g_seek_optimal_return;
extern int g_advance_nearest_return;
extern int g_walk_return;
extern int g_score_physical_return;
extern int g_pass_turn_calls;
extern int g_execute_spell_calls;
extern int g_execute_physical_calls;
extern int g_pathfind_return;
extern int g_pathfind_walk_return;
extern int g_pathfind_write_dst;
extern int g_pathfind_dst_x;
extern int g_pathfind_dst_y;
extern int g_pathfind_seq_enable;
extern int g_pathfind_seq[4];
extern int g_pathfind_seq_idx;
extern int g_pathfind_seq_steps;
extern uint8 g_pathfind_step_bytes[8];
extern int g_pathfind_md0_dst_x;
extern int g_pathfind_md0_dst_y;
extern int g_cast_status_cure_calls;
extern int g_cast_status_via_d1b_calls;
extern int g_repaint_settings_calls;
extern int g_repaint_flip_buffer_after;


/* globals + stubs in testglob.c */

/* ---- Tests ---- */

/* The accessors below are checked against the address arithmetic of the original:
 * each expected value is the original's multiplier and table base, written out
 * as numbers, with the address of the instructions it is read from. A stride or
 * a base that drifts in src/ (a struct that changes size, an entry that starts
 * at another field) fails here instead of following the test. */

/* fd2_get_item_effect_entry: 0x4E572 MOV EDX,0x17 / 0x4E577 MUL EDX /
 * 0x4E579 LEA EDX,[0x602AD] / 0x4E57F ADD EAX,EDX. The table is at 0x602AD.
 * The values of item 0 are the original's bytes at 0x602AD (01 0A 00 5F 00)
 * and its price at 0x602C0 (32 00). */
static void test_item_effect_entry_0(void)
{
    const item_effect *result = fd2_get_item_effect_entry(0);
    ASSERT_EQ((long)result, (long)data_fd2_battle_item_effect_table);
    ASSERT_EQ(result->type, 0x01);
    ASSERT_EQ(result->ap, 0x0A);
    ASSERT_EQ(result->ht, 0x5F);
    ASSERT_EQ(result->price, 0x32);
}


static void test_item_effect_entry_100(void)
{
    const uint8 *result = (const uint8 *)fd2_get_item_effect_entry(100);
    const uint8 *expected = (const uint8 *)data_fd2_battle_item_effect_table + 100 * 0x17;
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_spell_effect_entry: 0x4E51C MOV EDX,0x7 / 0x4E521 MUL EDX /
 * 0x4E523 LEA EDX,[0x619FD] (the table's own address). */
static void test_spell_effect_entry_0(void)
{
    const uint8 *result = (const uint8 *)fd2_get_spell_effect_entry(0);
    uint8 *expected = (uint8 *)data_fd2_battle_spell_effect_table;
    ASSERT_EQ((long)result, (long)expected);
}


static void test_spell_effect_entry_35(void)
{
    const uint8 *result = (const uint8 *)fd2_get_spell_effect_entry(35);
    uint8 *expected = (uint8 *)data_fd2_battle_spell_effect_table + 35 * 0x7;
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_enemy_data_entry: 0x4E505 MOV EDX,0xA / 0x4E50A MUL EDX /
 * 0x4E50C LEA EDX,[0x61AF9]. */
static void test_enemy_data_entry(void)
{
    const uint8 *result = (const uint8 *)fd2_get_enemy_data_entry(5);
    const uint8 *expected = (const uint8 *)data_fd2_battle_enemy_data_table + 5 * 0xA;
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_char_base_entry: 0x4E4EE MOV EDX,0x18 / 0x4E4F3 MUL EDX /
 * 0x4E4F5 LEA EDX,[0x61DA1]. */
static void test_char_base_entry(void)
{
    const uint8 *result = (const uint8 *)fd2_get_char_base_entry(3);
    const uint8 *expected = (const uint8 *)data_fd2_battle_character_base_table + 3 * 0x18;
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_char_growth_entry: 0x4E4D7 MOV EDX,0xB / 0x4E4DC MUL EDX /
 * 0x4E4DE LEA EDX,[0x620A1]. */
static void test_char_growth_entry(void)
{
    const uint8 *result = (const uint8 *)fd2_get_char_growth_entry(10);
    uint8 *expected = (uint8 *)data_fd2_battle_character_growth_table + 10 * 0xB;
    ASSERT_EQ((long)result, (long)expected);
}


static void test_chapter_intro_ch02(void)
{
    const chapter_town_metadata_entry *result = fd2_get_chapter_town_metadata_entry(CH02);
    const chapter_town_metadata_entry *expected =
        (const chapter_town_metadata_entry *)
        ((const uint8 *)data_fd2_chapter_town_metadata_table);
    ASSERT_EQ((long)result, (long)expected);
}


static void test_chapter_intro_ch06(void)
{
    const chapter_town_metadata_entry *result = fd2_get_chapter_town_metadata_entry(CH06);
    const chapter_town_metadata_entry *expected =
        (const chapter_town_metadata_entry *)
        ((const uint8 *)data_fd2_chapter_town_metadata_table + 4 * 0x1F);
    ASSERT_EQ((long)result, (long)expected);
}


static void test_spell_learning(void)
{
    uint8 *result = fd2_get_spell_learning_entry(3);
    uint8 *expected = (uint8 *)data_fd2_battle_spell_learning_table + 3 * 0xC;
    ASSERT_EQ((long)result, (long)expected);
}


static void test_class_promotion(void)
{
    const class_promotion_data_entry *result = fd2_get_class_promotion_data_entry(0x20);
    const class_promotion_data_entry *expected = &data_fd2_battle_class_promotion_data_table[0];
    ASSERT_EQ((long)result, (long)expected);
}


static void test_class_promotion_offset(void)
{
    const class_promotion_data_entry *result = fd2_get_class_promotion_data_entry(0x25);
    const class_promotion_data_entry *expected = (const class_promotion_data_entry *)
        ((const uint8 *)data_fd2_battle_class_promotion_data_table + 5 * 2);
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_attack_anim_pattern_for_weapon: 0x4E533 SHL EBX,0x2 /
 * 0x4E536 MOV EAX,[EBX + 0x61955]. The original's entry 3 (the dword at 0x61961)
 * is 0x619B6, 13 bytes into the script pool at 0x619A9, where the record
 * 06 06 03 07 begins. Read only: the original never writes this table. */
static void test_weapon_anim_deref(void)
{
    const attack_anim_script *result = fd2_get_attack_anim_pattern_for_weapon(3);
    const attack_anim_script *expected = (const attack_anim_script *)
        &data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0x619B6 - 0x619A9];
    ASSERT_EQ((long)result, (long)expected);
    ASSERT_EQ(result->step_count, 0x06);
    ASSERT_EQ(result->steps[0].sprite_id, 0x06);
    ASSERT_EQ(result->steps[0].sfx_id, 0x03);
    ASSERT_EQ(result->steps[1].sprite_id, 0x07);
}


static void test_job_allowed_items(void)
{
    uint8 *result = fd2_get_job_allowed_items_table_entry(2);
    uint8 *expected = (uint8 *)data_fd2_battle_job_allowed_items_table + 2 * 7;
    ASSERT_EQ((long)result, (long)expected);
}


static void test_movement_cost(void)
{
    uint8 *result = fd2_get_movement_cost_table_for_job(5);
    uint8 *expected = (uint8 *)data_fd2_battle_movement_cost_table + 5 * 0x14;
    ASSERT_EQ((long)result, (long)expected);
}


/* fd2_get_cutscene_event_script: 0x4E7FE SHL EAX,0x2 /
 * 0x4E801 MOV EAX,[EAX + 0x627D8]. The original's entry 0 (the dword at 0x627D8)
 * is 0x62980 and its entry 10 (at 0x62800) is 0x62A6E, where the script
 * 06 01 01 00 begins. Read only: the original never writes this table. */
static void test_cutscene_script_deref(void)
{
    const uint8 *first = fd2_get_cutscene_event_script(0);
    const uint8 *result = fd2_get_cutscene_event_script(10);
    ASSERT_EQ((long)(result - first), (long)(0x62A6E - 0x62980));
    ASSERT_EQ(result[0], 0x06);
    ASSERT_EQ(result[1], 0x01);
    ASSERT_EQ(result[2], 0x01);
    ASSERT_EQ(result[3], 0x00);
}


static void test_password_answer_entry_0(void)
{
    uint8 *result = fd2_get_password_answer_entry(0);
    uint8 *expected = (uint8 *)data_fd2_ui_password_answer_table;
    ASSERT_EQ((long)result, (long)expected);
}


static void test_password_answer_entry_offset(void)
{
    uint8 *result = fd2_get_password_answer_entry(7);
    uint8 *expected = (uint8 *)(data_fd2_ui_password_answer_table + 7 * 3);
    ASSERT_EQ((long)result, (long)expected);
}


/* The table holds 100 records: the last one is the original's bytes at
 * 0x602AA (35 19 0B), and the item table starts right after it (0x602AD). */
static void test_password_answer_entry_last(void)
{
    uint8 *result = fd2_get_password_answer_entry(99);
    ASSERT_EQ(result[0], 0x35);
    ASSERT_EQ(result[1], 0x19);
    ASSERT_EQ(result[2], 0x0B);
    ASSERT_EQ((long)sizeof(data_fd2_ui_password_answer_table), (long)(0x602AD - 0x60181));
}


void run_table_table_tests(void)
{
    int _prev_fails = g_test_fail_count;
    printf("Suite: table/table\n");
    RUN_TEST(test_item_effect_entry_0);
    RUN_TEST(test_item_effect_entry_100);
    RUN_TEST(test_spell_effect_entry_0);
    RUN_TEST(test_spell_effect_entry_35);
    RUN_TEST(test_enemy_data_entry);
    RUN_TEST(test_char_base_entry);
    RUN_TEST(test_char_growth_entry);
    RUN_TEST(test_chapter_intro_ch02);
    RUN_TEST(test_chapter_intro_ch06);
    RUN_TEST(test_spell_learning);
    RUN_TEST(test_class_promotion);
    RUN_TEST(test_class_promotion_offset);
    RUN_TEST(test_weapon_anim_deref);
    RUN_TEST(test_job_allowed_items);
    RUN_TEST(test_movement_cost);
    RUN_TEST(test_cutscene_script_deref);
    RUN_TEST(test_password_answer_entry_0);
    RUN_TEST(test_password_answer_entry_offset);
    RUN_TEST(test_password_answer_entry_last);
    printf("\n");
}

/*
 * testglob.c -- what TEST.EXE links besides src/ and the test suites: the heartbeat of
 * build_test.py, stand-ins for the sound library (the AIL_* functions; TEST.EXE is linked
 * without ailv3.lib), the probe sprites and the compositor fixture of blitprob.h, and
 * stand-ins for game functions with the globals that record their calls or set their results.
 *
 * tests/test.lnk lists testglob.obj behind the objects of src/. For a name that src/ defines
 * too, wlink therefore keeps the definition of src/ and prints "redefinition of X ignored":
 * such a stand-in never runs, and the globals only it writes keep their initial values. Some
 * of the g_* globals are written by no code at all; tests/table/table.c declares a part of them.
 */
#include "fd2.h"
#include "blitprob.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

/* Per-test heartbeat for build_test.py's hang detector. Each test writes its
 * name (with a monotonically increasing seq so the content always changes) to
 * E:\OUT\HB.TXT via fopen/fprintf/FCLOSE — the close is what forces DOSBox to
 * commit the write to the host file, so the host-side poller sees it live
 * (an in-program fflush alone does NOT propagate under DOSBox local-drive
 * caching). If a test hangs, HB.TXT freezes on its name -> the poller can both
 * detect the stall and report exactly which test hung. */
void test_heartbeat(const char *name)
{
    static unsigned long hb_seq = 0;
    FILE *f = fopen("E:\\OUT\\HB.TXT", "w");
    if (f) {
        fprintf(f, "%lu %s\n", ++hb_seq, name);
        fclose(f);
    }
}

runtime_char  g_test_rc_array[8];
void fd2_execute_offensive_targeted_spell(int a, int b, int c, int d) { }
void fd2_execute_offensive_full_screen_flash_spell(int a, int b, int c, int d) { }
void fd2_cast_ap_boost_spell(int a, int b, uint8 *c) { }
void fd2_cast_dp_boost_spell(int a, int b, uint32 c) { }
void fd2_cast_speed_boost_spell(uint32 a, uint32 b, uint32 c) { }
void fd2_cast_earthquake_spell_with_screen_shake(uint32 a, uint32 b, uint32 c, uint8 *d) { }
void fd2_cast_screen_wide_spell_with_fade(uint32 a, uint32 b, uint32 c, int d) { }
void fd2_cinematic_place_spawn_group_with_white_flash(uint32 a, uint32 b, uint32 c) { }
void fd2_execute_variant_b_heal_cast(int a, int b, int c, int d) { }
int g_play_sfx_with_handle_calls = 0;
int g_dlg_blink_calls = 0;
/* Calls of AIL_stop_sample with sample handle 1 (see AIL_stop_sample below). */
int g_play_sfx_sample_from_bank_calls = 0;
/* Samples given to the sound library: the id of the last, their count, the first 64 ids. */
int    g_sfx_last_id = 0;
int    g_sfx_id_count = 0;
int    g_sfx_id_log[64];
/* The last sample address and the last loop count given to the sound library. */
uint32 g_sfx_last_arg_a = 0;
int    g_sfx_last_arg_c = 0;
/* The sample handle the last address was given to. */
uint32 g_sfx_last_handle = 0;
/* fd2_play_sfx_with_handle and fd2_play_sfx_sample_from_bank (src/audio/audio.c) reach the
 * AIL_* sample stand-ins below when the sound driver and sound effects are on and no scripted
 * cinematic runs. Each call then makes one AIL_stop_sample call, which counts it. Unless it
 * only stops the sound, it passes AIL_set_sample_address the bank address plus the sample's
 * offset, and the difference of the next offset and the sample's: with a bank in which every
 * sample is as long as its id, the length recorded here is the id. */
int g_ail_stop_sample_calls = 0;
int g_ail_init_sample_calls = 0;
int g_ail_set_sample_addr_calls = 0;
int g_ail_start_sample_calls = 0;
void AIL_stop_sample(HSAMPLE sample)
{
    g_ail_stop_sample_calls++;
    /* handle 1 is fd2_play_sfx_sample_from_bank's, any other fd2_play_sfx_with_handle's */
    if (sample == data_fd2_audio_sfx_sample_handle_1) {
        g_play_sfx_sample_from_bank_calls++;
    } else {
        g_play_sfx_with_handle_calls++;
        g_dlg_blink_calls++;
    }
}
void AIL_init_sample(HSAMPLE sample) { (void)sample; g_ail_init_sample_calls++; }
void AIL_set_sample_address(HSAMPLE sample, unsigned int start, unsigned int len)
{
    g_ail_set_sample_addr_calls++;
    g_sfx_last_handle = (uint32)sample;   /* slot/handle programmed     */
    g_sfx_last_arg_a = start;     /* bank base + offset */
    g_sfx_last_id = (int)len;     /* the id (length == id) */
    if (g_sfx_id_count < 64) {
        g_sfx_id_log[g_sfx_id_count] = (int)len;
    }
    g_sfx_id_count++;
}
void AIL_set_sample_loop_count(HSAMPLE sample, unsigned int count)
{
    (void)sample;
    g_sfx_last_arg_c = (int)count;
}
void AIL_start_sample(HSAMPLE sample) { (void)sample; g_ail_start_sample_calls++; }
void fd2_render_circle_anim_row(int cx, int cy, int r, int scale_num,
                                int start_row, int end_row,
                                uint8 *palette_remap_src) {
    (void)cx; (void)cy; (void)r; (void)scale_num;
    (void)start_row; (void)end_row; (void)palette_remap_src;
}
void fd2_render_filled_circle_band_anim(int cx, int cy, int r, int start_row,
                                        int end_row, uint8 *palette_remap_src) {
    (void)cx; (void)cy; (void)r;
    (void)start_row; (void)end_row; (void)palette_remap_src;
}
void fd2_play_rising_pre_cast_effect(int a, int b, int c) { }
void fd2_play_variant_b_slide_pre_effect(int a, int b) { }
void fd2_restore_map_sprite_cache_from_tmp(void) { }
/* Records the number of calls and the five arguments of the last one. */
int    g_warp_teleport_calls = 0;
uint32 g_warp_teleport_arg[5] = {0,0,0,0,0};
void fd2_animate_warp_teleport_char(uint32 a, uint32 b, uint32 c, uint32 d, uint32 e)
{
    g_warp_teleport_calls++;
    g_warp_teleport_arg[0] = a;
    g_warp_teleport_arg[1] = b;
    g_warp_teleport_arg[2] = c;
    g_warp_teleport_arg[3] = d;
    g_warp_teleport_arg[4] = e;
}
/* Returns g_check_char_is_dead_return, unless one of these is set:
 *  - g_check_char_is_dead_use_by_idx: the entry of g_check_char_is_dead_by_idx;
 *  - g_check_char_is_dead_use_array: bit 0 of the unit's flags in the runtime_char array.
 * Records the number of calls and the last unit index. */
int    g_check_char_is_dead_return = 0;
int    g_check_char_is_dead_use_array = 0;
int    g_check_char_is_dead_calls = 0;
uint32 g_check_char_is_dead_last_arg = 0xFFFFFFFFuL;
int    g_check_char_is_dead_use_by_idx = 0;
uint8  g_check_char_is_dead_by_idx[256] = {0};
int fd2_check_char_is_dead(uint32 c)
{
    g_check_char_is_dead_calls++;
    g_check_char_is_dead_last_arg = c;
    if (g_check_char_is_dead_use_by_idx) {
        return (int)g_check_char_is_dead_by_idx[c & 0xFF];
    }
    if (g_check_char_is_dead_use_array) {
        return data_fd2_battle_runtime_char_array_ptr[c].flags & 1;
    }
    return g_check_char_is_dead_return;
}
int    g_tile_map_calls = 0;
uint32 g_tile_map_last_dst = 0;
uint32 g_tile_map_last_stride = 0;
uint32 g_tile_map_last_w = 0;
uint32 g_tile_map_last_h = 0;
uint32 g_tile_map_last_ox = 0;
uint32 g_tile_map_last_oy = 0;
int    g_composite_call_count = 0;
int    g_tile_map_log_on = 0;
int    g_tile_map_log_count = 0;
uint32 g_tile_map_log_dst[16];
int g_repaint_settings_calls = 0;
int g_repaint_flip_buffer_after = 0;

/* ---- passthrough-blit probe support -------------------------------------
 * Each "probe" sprite is a 24x24 RLE stream that paints exactly one identifying
 * byte at tile-local (row 0, col 0) and is transparent everywhere else, so when
 * a caller forwards it to the real fd2_tile_blit_24x24_passthrough the painted
 * destination byte directly reveals (a) WHERE the blit landed (the byte offset)
 * and (b) WHICH source the caller resolved (the byte value, since each atlas
 * slot's probe paints a slot-specific value). bp_probe2 additionally paints a
 * second copy at (row 1, col 0); because the passthrough row reset advances by
 * stride-0x18, that second byte lands exactly `stride` past the first, so a test
 * can confirm the forwarded row stride end-to-end. Probe values are 1-based
 * (slot k -> k+1) so the painted byte is always distinct from the 0 background. */

/* Write a one-pixel probe (paints `value` at row0/col0, transparent elsewhere)
 * into a 24x24 RLE sprite slot. */
void bp_probe1(uint8 *slot, uint8 value)
{
    int i;
    slot[0] = (uint8)0x80u;          /* LITERAL run length 1 */
    slot[1] = value;                 /* the one painted byte  */
    slot[2] = (uint8)(0xC0u | 22u);  /* SKIP 23 -> finish row 0 (1 + 23 == 24) */
    for (i = 1; i < 24; i++) {
        slot[2 + i] = (uint8)(0xC0u | 23u);  /* rows 1..23: SKIP 24 */
    }
}

/* Write a two-pixel probe: `value` at row0/col0 AND row1/col0, transparent
 * elsewhere. The second byte lands exactly `stride` past the first. */
void bp_probe2(uint8 *slot, uint8 value)
{
    int i;
    slot[0] = (uint8)0x80u;          /* row 0: LITERAL 1 */
    slot[1] = value;
    slot[2] = (uint8)(0xC0u | 22u);  /* row 0: SKIP 23 */
    slot[3] = (uint8)0x80u;          /* row 1: LITERAL 1 */
    slot[4] = value;
    slot[5] = (uint8)(0xC0u | 22u);  /* row 1: SKIP 23 */
    for (i = 2; i < 24; i++) {
        slot[4 + i] = (uint8)(0xC0u | 23u);  /* rows 2..23: SKIP 24 */
    }
}
int    g_blitpass_calls = 0;
uint32 g_blitpass_src[64];
uint32 g_blitpass_dst[64];
uint32 g_blitpass_stride[64];
int    g_blitsolid_calls = 0;
uint32 g_blitsolid_color[64];
int    g_has_char_calls = 0;
uint32 g_has_char_fake = 0;
uint32 g_has_char_last_arg = 0;
int    g_scaledmap_calls = 0;
uint32 g_scaledmap_cx[16];
uint32 g_scaledmap_cy[16];
uint32 g_scaledmap_scale[16];
uint32 g_scaledmap_table0, g_scaledmap_table1, g_scaledmap_table2;
uint32 g_scaledmap_table40, g_scaledmap_table41;
int    g_blitdim_calls = 0;

/* Absolute byte offset (from atlas base) of slot i's sprite data, for an atlas
 * laid out by bp_build_atlas1. The sprite data region begins right AFTER the
 * n-entry offset table so no slot (in particular slot 0) overlaps the table. A
 * caller that overwrites a specific slot's probe must use this same formula. */
uint32 bp_atlas_slot_off(uint32 table_off, int n, uint32 entry_span, int i)
{
    return table_off + (uint32)n * 4u + (uint32)i * entry_span;
}

/* Build an atlas whose offset table (entry i at base+table_off+i*4) points slot
 * i at bp_atlas_slot_off(...), and plant a one-pixel probe (value i+1) at each
 * slot. After this, a caller that resolves src = base + table[idx] reads slot
 * idx's probe, so the painted byte value identifies idx (value-1). The sprite
 * data starts after the offset table (NOT at base+0), so slot 0 does not clobber
 * the table; requires entry_span >= 26 so adjacent probe programs do not overlap.
 * The backing buffer must span bp_atlas_slot_off(table_off, n, entry_span, n-1)
 * + 26 bytes. */
void bp_build_atlas1(uint8 *base, uint32 table_off, uint32 entry_span, int n)
{
    int i;
    uint32 slot_off;
    for (i = 0; i < n; i++) {
        slot_off = bp_atlas_slot_off(table_off, n, entry_span, i);
        *(uint32 *)(base + table_off + (uint32)i * 4u) = slot_off;
        bp_probe1(base + slot_off, (uint8)(i + 1));
    }
}

/* Count bytes equal to `value` in buf[0..size) and report the first offset
 * (0xFFFFFFFF if none). Used to confirm a probe painted exactly where expected. */
int bp_count_value(const uint8 *buf, uint32 size, uint8 value, uint32 *first_off)
{
    uint32 i;
    int n = 0;
    *first_off = 0xFFFFFFFFu;
    for (i = 0; i < size; i++) {
        if (buf[i] == value) {
            if (n == 0) {
                *first_off = i;
            }
            n++;
        }
    }
    return n;
}
/* The three colours of fd2_pick_stat_compare_color: equal 0x1F, current below preview 0x2A,
 * current above preview 0x77. Logs the (current, preview) pair of the first 16 calls. */
int    g_pick_color_calls = 0;
int32  g_pick_color_last_current = 0;
int32  g_pick_color_last_preview = 0;
int32  g_pick_color_cur_log[16];
int32  g_pick_color_prev_log[16];
uint32 fd2_pick_stat_compare_color(int current_stat, int preview_stat) {
    if (g_pick_color_calls < 16) {
        g_pick_color_cur_log[g_pick_color_calls] = current_stat;
        g_pick_color_prev_log[g_pick_color_calls] = preview_stat;
    }
    g_pick_color_calls++;
    g_pick_color_last_current = current_stat;
    g_pick_color_last_preview = preview_stat;
    if (current_stat == preview_stat) {
        return 0x1f;
    }
    if (current_stat < preview_stat) {
        return 0x2a;
    }
    return 0x77;
}

/* Count all nonzero (painted) bytes in buf[0..size). With one-pixel probes this
 * equals the number of passthrough blits that actually painted. */
int bp_count_painted(const uint8 *buf, uint32 size)
{
    uint32 i;
    int n = 0;
    for (i = 0; i < size; i++) {
        if (buf[i] != 0) {
            n++;
        }
    }
    return n;
}

/* ---- compositor fixture (see blitprob.h) -----------------------------------
 * fd2_composite_battle_frame gives sprites to the RLE blitters
 * (fd2_tile_blit_24x24_passthrough and its siblings) for the units, the shadows, the cursor
 * and the terrain HUD. A sprite source that is not a 24x24 RLE sprite makes the row decoder
 * loop forever: a row only ends when its remaining columns reach exactly 0. With this fixture
 * every such blit draws nothing. */
#define TG_PCACHE_SPAN  0x32a00u           /* size the loader's FD2.TMP fwrite reads */
static uint8  tg_pcache[TG_PCACHE_SPAN];   /* +0 offset table -> all-SKIP sprite     */
static uint8  tg_cursor_atlas[0x200];      /* +6 offset table -> all-SKIP sprite     */
static uint8  tg_safe_tile_map[0x400];     /* zeroed: tiles resolve non-renderable   */
static uint8  tg_safe_tile_attr[0x400];    /* zeroed: renderable bit 0x80 clear      */
static uint32 tg_saved_pcache;
static uint32 tg_saved_rbs;
static uint32 tg_saved_tile_map;
static uint32 tg_saved_tile_attr;
static uint8  tg_saved_hud_enabled;
static uint32 tg_saved_play_active;

static void tg_fill_skip_sprite(uint8 *p)
{
    int i;
    for (i = 0; i < 24; i++) {
        p[i] = (uint8)(0xC0u | 23u);       /* one "SKIP 24" command per row */
    }
}

void tg_install_compositor_safe_atlases(void)
{
    uint32 i;

    tg_saved_pcache      = (uint32)data_fd2_map_sprite_cache;
    tg_saved_rbs         = data_fd2_cursor_highlight_sprite_sheet_ptr;
    tg_saved_tile_map    = (uint32)data_fd2_battle_tile_map_ptr;
    tg_saved_tile_attr   = (uint32)data_fd2_tile_attribute_table_ptr;
    tg_saved_hud_enabled = data_fd2_ui_terrain_hud_user_enabled;
    tg_saved_play_active = data_fd2_ui_play_active_flag;

    /* per-char painter: a static portrait cache. Every entry of the +0 offset table points at
     * one transparent "SKIP 24 x 24" sprite at +0x780. The cache's id list holds id 0 and its
     * count is 1, so fd2_load_map_sprites_to_cache finds unit id 0 in the cache and returns
     * without loading FDICON.B24 over it. tg_restore_compositor_safe_atlases puts the saved
     * pointer back; the static buffer must not be passed to free(). */
    for (i = 0; i < TG_PCACHE_SPAN; i++) {
        tg_pcache[i] = 0;
    }
    for (i = 0; i < 0x80u; i++) {           /* covers facing*3 + cache_idx*0xC + pal */
        *(int32 *)(tg_pcache + i * 4u) = (int32)0x780;
    }
    tg_fill_skip_sprite(tg_pcache + 0x780);
    data_fd2_map_sprite_cache = tg_pcache;
    data_fd2_resource_map_sprite_cache_form_id_list[0] = 0;  /* char_id 0    */
    data_fd2_resource_map_sprite_cache_count = 1;                    /* -> cache hit */
    data_fd2_resource_map_sprite_cache_buffer_used = 0x780;

    /* cursor overlay: 4-byte offset table at +6 -> the all-SKIP sprite. */
    for (i = 0; i < sizeof(tg_cursor_atlas); i++) {
        tg_cursor_atlas[i] = 0;
    }
    for (i = 0; i < 0x40u; i++) {
        *(int32 *)(tg_cursor_atlas + 6 + i * 4u) = (int32)0x100;
    }
    tg_fill_skip_sprite(tg_cursor_atlas + 0x100);
    data_fd2_cursor_highlight_sprite_sheet_ptr = (uint32)tg_cursor_atlas;

    /* shadow / animated-tile overlay: non-renderable tiles. */
    for (i = 0; i < sizeof(tg_safe_tile_map); i++) {
        tg_safe_tile_map[i] = 0;
    }
    for (i = 0; i < sizeof(tg_safe_tile_attr); i++) {
        tg_safe_tile_attr[i] = 0;
    }
    data_fd2_battle_tile_map_ptr = (battle_tile_map *)tg_safe_tile_map;
    data_fd2_tile_attribute_table_ptr = (tile_attribute *)tg_safe_tile_attr;

    /* terrain HUD panel: stays off so it early-returns before any blit. */
    data_fd2_ui_terrain_hud_user_enabled = 0;
    data_fd2_ui_play_active_flag = 0;
}

void tg_restore_compositor_safe_atlases(void)
{
    data_fd2_map_sprite_cache                    = (uint8 *)tg_saved_pcache;
    data_fd2_cursor_highlight_sprite_sheet_ptr        = tg_saved_rbs;
    data_fd2_battle_tile_map_ptr             = (battle_tile_map *)tg_saved_tile_map;
    data_fd2_tile_attribute_table_ptr = (tile_attribute *)tg_saved_tile_attr;
    data_fd2_ui_terrain_hud_user_enabled     = tg_saved_hud_enabled;
    data_fd2_ui_play_active_flag             = tg_saved_play_active;
}
int    g_blittint_calls = 0;
uint32 g_blittint_color_base[64];
uint32 g_blittint_team_offset[64];
int  fd2_party_roster_class_select_loop(uint32 candidate_count,
                                        uint32 candidate_array_ptr,
                                        uint32 item_id)
{
    (void)candidate_count; (void)candidate_array_ptr; (void)item_id;
    return -1;
}
/* Each call returns the next entry of g_single_select_ret (-1 = cancel) and writes the entry of
 * g_single_select_cursor of the same number to data_fd2_ui_menu_cursor_idx, where the function
 * in src/ leaves the chosen index. After the eighth entry it repeats the last. */
int  g_single_select_ret[8]    = { -1, -1, -1, -1, -1, -1, -1, -1 };
int  g_single_select_cursor[8] = {  0,  0,  0,  0,  0,  0,  0,  0 };
int  g_single_select_idx       = 0;
int  g_single_select_calls     = 0;
int  fd2_party_roster_single_select_loop(void)
{
    int i;
    int r;
    i = g_single_select_idx;
    if (i > 7) {
        i = 7;
    }
    r = g_single_select_ret[i];
    data_fd2_ui_menu_cursor_idx = (uint32)g_single_select_cursor[i];
    g_single_select_idx++;
    g_single_select_calls++;
    return r;
}
/* Records the number of calls and the arguments of the last one. */
int    g_shop_grid_render_calls = 0;
uint32 g_shop_grid_last_count = 0;
uint32 g_shop_grid_last_array = 0;
uint32 g_shop_grid_last_cursor = 0;
uint32 g_shop_grid_last_dst = 0;
uint32 g_shop_grid_last_sell = 0;
/* With g_shop_grid_capture_list set, the item ids are copied too; item_id_array must then be a
 * readable address. */
int    g_shop_grid_capture_list = 0;
uint8  g_shop_grid_list[32];
void fd2_render_shop_item_grid(uint32 item_count, uint8 *item_id_array,
                               uint32 cursor, int32 dst_buf,
                               int32 sell_mode_flag)
{
    uint32 i;
    uint32 n;
    g_shop_grid_render_calls++;
    g_shop_grid_last_count = item_count;
    g_shop_grid_last_array = (uint32)item_id_array;
    g_shop_grid_last_cursor = cursor;
    g_shop_grid_last_dst = dst_buf;
    g_shop_grid_last_sell = sell_mode_flag;
    if (g_shop_grid_capture_list && item_id_array != 0) {
        n = item_count;
        if (n > sizeof(g_shop_grid_list)) {
            n = sizeof(g_shop_grid_list);
        }
        for (i = 0; i < n; i++) {
            g_shop_grid_list[i] = item_id_array[i];
        }
    }
}
void fd2_animate_town_menu_options_spread(uint32 closing) { (void)closing; }
int  fd2_load_chapter_shop_item_ids(uint8 *out_buf) { (void)out_buf; return 0; }
void fd2_run_buy_item_menu(uint32 n, uint8 *a) { (void)n; (void)a; }
void fd2_run_sell_item_menu(void) { }
void fd2_run_equip_member_menu(void) { }
void fd2_run_give_item_menu(void) { }
void fd2_run_status_screen_member_menu(void) { }
void fd2_run_revive_menu_main(void) { }
void fd2_run_class_promotion_menu_main(void) { }
void fd2_blit_scaled_town_picture(uint32 cx, uint32 cy, uint32 bmp, int32 s)
{ (void)cx; (void)cy; (void)bmp; (void)s; }
uint32 g_blitsetup_dst, g_blitsetup_sprite, g_blitsetup_stride;
int    g_blitsetup_calls = 0;
uint32 g_blitsetup_dst_log[32];
uint32 g_blitsetup_sprite_log[32];
uint32 g_saveblk_out, g_saveblk_w, g_saveblk_h, g_saveblk_dst,
       g_saveblk_src, g_saveblk_stride;
int    g_saveblk_calls = 0;
uint32 g_blitdec_dst, g_blitdec_sprite, g_blitdec_stride;
int    g_blitdec_calls = 0;
int    g_blitdec_log_on = 0;
int    g_blitdec_log_count = 0;
uint32 g_blitdec_log_dst[16];
uint32 g_blitdec_log_sprite[16];
uint32 g_blitraw_dst, g_blitraw_sprite, g_blitraw_stride;
int    g_blitraw_log_on = 0;
int    g_blitraw_count = 0;
uint32 g_blitraw_log_dst[512];
uint32 g_blitraw_log_sprite[512];
void fd2_animate_floating_damage_queue(void) { }
int g_ending_menu_return = 0;
int fd2_title_attract_and_main_menu(void) { return g_ending_menu_return; }
int g_chapter_transition_return = 0;
int fd2_chapter_transition_menu(void) { return g_chapter_transition_return; }
int g_scroll_up_in_shop_calls = 0;
int g_scroll_down_in_shop_calls = 0;

/* Records the number of calls and the arguments, and returns g_roll_stat_next_row; it does not
 * change *stat_ptr. With g_roll_stat_arm_kbd_on_call set, every call also puts an Enter key
 * into the BIOS keyboard buffer, for a caller that empties the buffer before the rolls and
 * waits for a key after them. */
int    g_roll_stat_calls = 0;
short *g_roll_stat_last_stat_ptr = 0;
uint8 *g_roll_stat_last_growth_ptr = 0;
uint32 g_roll_stat_last_text_id = 0;
int    g_roll_stat_last_row = 0;
int    g_roll_stat_next_row = 0;
int    g_roll_stat_arm_kbd_on_call = 0;
int fd2_roll_stat_gain_and_show_message(short *stat_ptr, const stat_growth_range *growth_pair_ptr,
                                        uint32 dialog_text_id, int row_idx)
{
    g_roll_stat_calls++;
    g_roll_stat_last_stat_ptr = stat_ptr;
    g_roll_stat_last_growth_ptr = (uint8 *)growth_pair_ptr;
    g_roll_stat_last_text_id = dialog_text_id;
    g_roll_stat_last_row = row_idx;
    if (g_roll_stat_arm_kbd_on_call) {
        *(volatile uint16 *)0x41AuL = 0x1E;          /* head                 */
        *(volatile uint16 *)0x41CuL = 0x20;          /* tail = head+2 -> nonempty */
        *(volatile uint16 *)0x41EuL = 0x1C00;        /* Enter scancode in AH */
    }
    return g_roll_stat_next_row;
}
int g_fade_to_black_calls = 0;
int g_slot_selector_return = -1;
int fd2_save_slot_selector_ui(uint32 b, uint32 m) { (void)b; (void)m; return g_slot_selector_return; }
void fd2_close_intro_dialog_with_slide_out(void) { }

int g_chapter_intro_menu_return = 1;
uint32 fd2_run_town_tavern_menu(uint32 town_picture_bitmap)
{
    (void)town_picture_bitmap;
    return g_chapter_intro_menu_return;
}
uint32 fd2_run_town_church_menu(uint32 town_picture_bitmap)
{
    (void)town_picture_bitmap;
    return g_chapter_intro_menu_return;
}
uint32 fd2_run_town_shop_menu(uint32 town_picture_bitmap)
{
    (void)town_picture_bitmap;
    return g_chapter_intro_menu_return;
}
void fd2_render_town_screen(void) { }
int g_run_recruitment_return = 1;
int fd2_run_recruitment_or_branch_screen(void)
{
    return g_run_recruitment_return;
}

int    g_delay375b2_calls = 0;
uint32 g_delay375b2_last_ticks = 0;
int    g_delay375b2_log_on = 0;
int    g_delay375b2_log_count = 0;
uint32 g_delay375b2_log[16];

int g_palette_flash_pulse_white_calls = 0;
void fd2_animate_palette_flash_pulse_white(void)
{
    g_palette_flash_pulse_white_calls++;
}

int    g_kill_from_calls = 0;
uint32 g_kill_from_index[4];

int    g_warp_char_calls = 0;
uint32 g_warp_char_id[4];
uint32 g_warp_tile_x[4];
uint32 g_warp_tile_y[4];
void fd2_cinematic_warp_char_to_tile(uint32 char_id, uint32 tile_x, uint32 tile_y)
{
    if (g_warp_char_calls < 4) {
        g_warp_char_id[g_warp_char_calls] = char_id;
        g_warp_tile_x[g_warp_char_calls] = tile_x;
        g_warp_tile_y[g_warp_char_calls] = tile_y;
    }
    g_warp_char_calls++;
}

int    g_animate_party_addition_calls = 0;
uint32 g_animate_party_addition_last_chapter = 0;
void fd2_animate_party_addition_with_appear_effect(uint32 chapter_id) {
    g_animate_party_addition_calls++;
    g_animate_party_addition_last_chapter = chapter_id;
}

int    g_money_blit_calls = 0;
uint32 g_money_blit_last_dst = 0;
uint32 g_money_blit_last_stride = 0;
uint32 g_money_blit_last_sprite = 0;
void fd2_blit_money_digit_sprite(uint32 dst_buf, uint32 dst_stride, uint32 sprite_idx)
{
    g_money_blit_calls++;
    g_money_blit_last_dst = dst_buf;
    g_money_blit_last_stride = dst_stride;
    g_money_blit_last_sprite = sprite_idx;
}

/* Records the number of calls, the scalar arguments and the X, Y and facing of the units
 * char_start..char_end (at most 16). */
int    g_setup_intro_calls = 0;
uint8  g_setup_intro_px[16];
uint8  g_setup_intro_py[16];
uint8  g_setup_intro_facing[16];
uint32 g_setup_intro_facing_arg = 0xFFFFFFFFuL;
int32  g_setup_intro_char_start = -1;
int32  g_setup_intro_char_end = -1;
uint32 g_setup_intro_extra_char_idx = 0xFFFFFFFFuL;
int32  g_setup_intro_extra_pos_x = -1;
int32  g_setup_intro_extra_pos_y = -1;
int32  g_setup_intro_extra_facing = -1;
uint32 g_setup_intro_camera_x = 0xFFFFFFFFuL;
uint32 g_setup_intro_camera_y = 0xFFFFFFFFuL;
void fd2_setup_chars_and_camera_for_intro(uint32 px_table, uint32 py_table,
                                          uint32 facing_table_or_fixed,
                                          int char_start, int char_end,
                                          uint32 extra_char_idx, int extra_pos_x,
                                          int extra_pos_y, int extra_facing,
                                          int camera_origin_x,
                                          int camera_origin_y)
{
    int i;
    int count;
    g_setup_intro_calls++;
    g_setup_intro_facing_arg = facing_table_or_fixed;
    count = char_end - char_start + 1;
    if (count < 0) {
        count = 0;
    }
    if (count > 16) {
        count = 16;
    }
    for (i = 0; i < count; i++) {
        g_setup_intro_px[i]     = ((uint8 *)px_table)[char_start + i];
        g_setup_intro_py[i]     = ((uint8 *)py_table)[char_start + i];
        /* A facing argument below 4 is one facing for every unit; otherwise it is the address
         * of a table with one byte per unit. */
        if (facing_table_or_fixed < 4) {
            g_setup_intro_facing[i] = (uint8)facing_table_or_fixed;
        } else {
            g_setup_intro_facing[i] = ((uint8 *)facing_table_or_fixed)[char_start + i];
        }
    }
    g_setup_intro_char_start = char_start;
    g_setup_intro_char_end = char_end;
    g_setup_intro_extra_char_idx = extra_char_idx;
    g_setup_intro_extra_pos_x = extra_pos_x;
    g_setup_intro_extra_pos_y = extra_pos_y;
    g_setup_intro_extra_facing = extra_facing;
    g_setup_intro_camera_x = camera_origin_x;
    g_setup_intro_camera_y = camera_origin_y;
    /* Point the view window and the cursor at the camera origin, as the function in src/ does:
     * a pan (fd2_pan_cursor_and_window) that starts from another suite's origin would take
     * about 2^31 steps. */
    data_fd2_battle_view_window_origin_x = camera_origin_x;
    data_fd2_battle_view_window_origin_y = camera_origin_y;
    data_fd2_battle_cursor_world_x = camera_origin_x;
    data_fd2_battle_cursor_world_y = camera_origin_y;
}

int g_ail_vol_calls = 0;
int g_ail_last_vol = 0;
int g_ail_last_ramp = 0;
void AIL_set_sequence_volume(HSEQUENCE s, int t, int r) { g_ail_vol_calls++; g_ail_last_vol = t; g_ail_last_ramp = r; (void)s; }
void AIL_stop_sequence(HSEQUENCE s) { (void)s; }
int  AIL_init_sequence(HSEQUENCE s, unsigned int d, int i) { (void)s; (void)d; (void)i; return 0; }
void AIL_start_sequence(HSEQUENCE s) { (void)s; }
void AIL_set_sequence_loop_count(HSEQUENCE s, unsigned int c) { (void)s; (void)c; }
/* Sound-library start-up: the install functions return no driver (0). */
void  AIL_startup(void) {}
void  AIL_shutdown(void) {}
HMDIDRIVER AIL_install_MDI_INI(void) { return (HMDIDRIVER)0; }
HDIGDRIVER AIL_install_DIG_INI(void) { return (HDIGDRIVER)0; }
HSEQUENCE AIL_allocate_sequence_handle(HMDIDRIVER mdi_driver) { (void)mdi_driver; return (HSEQUENCE)0; }
HSAMPLE AIL_allocate_sample_handle(HDIGDRIVER dig_driver) { (void)dig_driver; return (HSAMPLE)0; }
void fd2_play_game_over_sequence(void) {}
int    g_rle_blit_calls = 0;
uint32 g_rle_blit_last_sprite = 0;
int32  g_rle_blit_last_x = 0;
int32  g_rle_blit_last_y = 0;
uint32 g_rle_blit_last_buf = 0;
int32  g_rle_blit_last_stride = 0;
uint32 g_rle_blit_last_palette = 0;
int32  g_rle_blit_y_log[4];
uint8  g_rle_blit_sprite_first_byte_log[4];
int    g_rle_blit_log_on = 0;
uint32 g_rle_blit_log_sprite[64];
uint32 g_rle_blit_log_dst[64];
int32  g_rle_blit_log_stride[64];
uint32 g_rle_blit_log_palette[64];
int32  g_rle_blit_log_y[64];
int32  g_rle_blit_log_x[64];
uint8  g_rle_blit_log_first_byte[64];
void fd2_play_palette_fade_in(void) { }
void fd2_play_death_animation_and_mark_dead(void) { }

int g_cast_status_cure_calls = 0;
int g_cast_status_via_d1b_calls = 0;
int    g_spell_phase_handler_calls = 0;
int    g_spell_phase_handler_log_count = 0;
int    g_spell_phase_handler_phase_log[64] = {0};
uint32 g_spell_phase_handler_arg2_log[64] = {0};
uint32 g_spell_phase_handler_dst_log[64] = {0};
int g_blit_indexed_sprite_calls = 0;
uint32 g_blit_indexed_sprite_last_frame = 0;
int g_blit_indexed_sprite_last_x = 0;
int g_blit_indexed_sprite_last_y = 0;
int g_blit_indexed_log_on = 0;
uint32 g_blit_indexed_log_frame[64];
int    g_blit_indexed_log_count = 0;
uint32 g_blit_indexed_atlas_log[64] = {0};
uint32 g_blit_indexed_frame_log[64] = {0};
int    g_blit_indexed_x_log[64] = {0};
int    g_blit_indexed_y_log[64] = {0};
uint32 g_blit_indexed_sprite_frame_log[128];
int    g_blit_indexed_sprite_frame_log_n = 0;
int    g_rle_remap_calls = 0;
int    g_rle_remap_log_count = 0;
int32  g_rle_remap_log_palette[16] = {0};
int32  g_rle_remap_log_dstx[16] = {0};
int32  g_rle_remap_log_dsty[16] = {0};
uint32 g_rle_remap_log_stream[16] = {0};
FD2_EXTERN_C_BEGIN
void (*const data_fd2_animation_ani_decoder_frame_dispatch_table[10])(void) = {0};
FD2_EXTERN_C_END

int g_attack_dispatch_return = 0;
int g_attack_dispatch_calls = 0;
int g_seek_optimal_return = 0;
int g_advance_nearest_return = 0;
int g_walk_return = 0;
int g_score_physical_return = 0;
int g_pass_turn_calls = 0;
int g_execute_spell_calls = 0;
int g_execute_physical_calls = 0;
uint32 fd2_animate_combat_panels_open(uint32 ci, uint32 ti) { return 0; }
void fd2_render_combatant_hp_bar_proportional(uint32 d, uint32 s, uint32 ci, uint32 st) { }
int fd2_animate_combat_hit_with_hp_drain(uint32 a, uint32 d, uint32 st) { return 0; }
void fd2_render_combat_combatant_panels(uint32 st, uint32 a, uint32 d) { }

/* Record the unit index of the first 8 calls; the left one also the first byte of the platform
 * data (-1 without platform data). */
int    g_scroll_right_calls = 0;
int    g_scroll_left_calls = 0;
uint32 g_scroll_right_char[8] = {0};
uint32 g_scroll_left_char[8] = {0};
int    g_scroll_left_platform_first[8] = {0};
void fd2_animate_bg_scroll_right_transition(uint32 char_idx, uint32 figani,
    uint32 framebuffer, uint32 workspace, uint32 bg_buf)
{
    if (g_scroll_right_calls < 8) {
        g_scroll_right_char[g_scroll_right_calls] = char_idx;
    }
    g_scroll_right_calls++;
    (void)figani; (void)framebuffer; (void)workspace; (void)bg_buf;
}
void fd2_animate_bg_scroll_left_transition(uint32 char_idx, uint32 figani,
    uint32 platform, uint32 framebuffer, uint32 workspace, uint32 bg_buf)
{
    if (g_scroll_left_calls < 8) {
        g_scroll_left_char[g_scroll_left_calls] = char_idx;
        g_scroll_left_platform_first[g_scroll_left_calls] =
            platform ? (int)*(uint8 *)platform : -1;
    }
    g_scroll_left_calls++;
    (void)figani; (void)framebuffer; (void)workspace; (void)bg_buf;
}
void fd2_process_xp_and_level_up_for_char(uint32 ci) { }
/* Returns 0 (no sound bank), or with g_figani_sfx_bank_nonnull set a block from malloc, which
 * the caller frees. */
int    g_figani_sfx_bank_nonnull = 0;
int    g_load_figani_sfx_bank_calls = 0;
uint32 g_load_figani_sfx_bank_last_arg = 0;
uint32 g_load_figani_sfx_bank_last_ret = 0;
uint32 fd2_load_figani_sfx_bank(uint32 figani_data)
{
    uint32 h;

    g_load_figani_sfx_bank_calls++;
    g_load_figani_sfx_bank_last_arg = figani_data;
    h = g_figani_sfx_bank_nonnull ? (uint32)malloc(16) : 0u;
    g_load_figani_sfx_bank_last_ret = h;
    return h;
}
void fd2_paint_char_sprite_at_world_with_mode(uint32 w, uint32 s, uint32 c, uint32 m, uint32 co) { }
int g_pathfind_return = 0;
int g_pathfind_walk_return = 0;
int g_pathfind_write_dst = 0;
int g_pathfind_dst_x = 0;
int g_pathfind_dst_y = 0;
int g_pathfind_seq_enable = 0;
int g_pathfind_seq[4] = { 0, 0, 0, 0 };
int g_pathfind_seq_idx = 0;
int g_pathfind_seq_steps = 0;
uint8 g_pathfind_step_bytes[8] = { 0, 0, 0, 0, 0, 0, 0, 0 };
int g_pathfind_md0_dst_x = -1;
int g_pathfind_md0_dst_y = -1;

/* ---- copy of the battle tile map ----
 * bf_capture_tilemap() copies the start of the map and notes how many bytes it copied and from
 * where; both are 0 without a map. */
uint8  g_bf_tilemap_snapshot[4 + 20 * 15 * 4];
uint32 g_bf_tilemap_snapshot_bytes = 0;
uint32 g_bf_tilemap_snapshot_ptr = 0;   /* map the snapshot was taken from */

void bf_capture_tilemap(void)
{
    uint32 n;

    n = sizeof(g_bf_tilemap_snapshot);
    if (data_fd2_battle_tile_map_ptr != 0) {
        memcpy(g_bf_tilemap_snapshot, (void *)data_fd2_battle_tile_map_ptr, n);
        g_bf_tilemap_snapshot_bytes = n;
        g_bf_tilemap_snapshot_ptr = (uint32)data_fd2_battle_tile_map_ptr;
    } else {
        g_bf_tilemap_snapshot_bytes = 0;
        g_bf_tilemap_snapshot_ptr = 0;
    }
}

int    g_restore_block_calls = 0;
uint32 g_restore_block_last_buf = 0;
uint32 g_restore_block_last_dst = 0;
uint32 g_restore_block_last_stride = 0;

int    g_dlg_glyph_calls = 0;
uint32 g_dlg_glyph_last_idx = 0;
uint32 g_dlg_glyph_last_pos = 0;
uint32 g_dlg_glyph_last_p5 = 0;   /* glyph colour/border param (p5) */

int    g_dlg_blit_normal_calls = 0;
int    g_dlg_blit_mirrored_calls = 0;
uint32 g_dlg_blit_last_dst = 0;
uint32 g_dlg_blit_last_sprite = 0;
uint32 g_dlg_blit_last_stride = 0;
uint32 g_dlg_blit_dst_log[16];
uint32 g_dlg_blit_sprite_log[16];
int    g_dlg_blit_mirror_inject_after = 0;
int    g_dlg_blit_mirror_inject_scancode = 0;
/* Record the number of calls and the arguments of the last one. */
int    g_promote_grid_calls = 0;
uint32 g_promote_grid_last_count = 0;
uint32 g_promote_grid_last_dst = 0;
uint32 g_promote_grid_last_cursor = 0;
int    g_promote_grid_last_list = 0;
int    g_promote_scroll_down_calls = 0;
int    g_promote_scroll_up_calls = 0;
void fd2_render_revive_members_grid(uint32 candidate_count, uint32 dst_buffer,
                                     uint32 cursor_idx, uint8 *candidate_idx_list) {
    g_promote_grid_calls++;
    g_promote_grid_last_count = candidate_count;
    g_promote_grid_last_dst = dst_buffer;
    g_promote_grid_last_cursor = cursor_idx;
    g_promote_grid_last_list = (int)candidate_idx_list;
}
int    g_promote_cand_grid_calls = 0;
uint32 g_promote_cand_grid_last_count = 0;
uint32 g_promote_cand_grid_last_dst = 0;
uint32 g_promote_cand_grid_last_cursor = 0;
int    g_promote_cand_grid_last_list = 0;
int    g_promote_cand_grid_last_aux = 0;
void fd2_render_promote_candidates_grid(uint32 char_count, uint32 dst_surface,
                                        uint32 cursor_idx, uint8 *char_list_ptr,
                                        uint8 *price_aux_list_ptr) {
    g_promote_cand_grid_calls++;
    g_promote_cand_grid_last_count = char_count;
    g_promote_cand_grid_last_dst = dst_surface;
    g_promote_cand_grid_last_cursor = cursor_idx;
    g_promote_cand_grid_last_list = (int)char_list_ptr;
    g_promote_cand_grid_last_aux = (int)price_aux_list_ptr;
}
void fd2_animate_scroll_down_in_shop_dialog(void) { g_promote_scroll_down_calls++; g_scroll_down_in_shop_calls++; }
void fd2_animate_scroll_up_in_shop_dialog(void)   { g_promote_scroll_up_calls++; g_scroll_up_in_shop_calls++; }
int    g_money_decrement_calls = 0;
uint32 g_money_decrement_last_amount = 0;
int    g_shop_txn_feedback_calls = 0;
void fd2_animate_money_decrement(uint32 amount) {
    g_money_decrement_calls++;
    g_money_decrement_last_amount = amount;
}
void fd2_animate_shop_transaction_feedback(void) { g_shop_txn_feedback_calls++; }

/* Which unit holds an item: unit i holds item 0xD1 + i (i = 0..5; unit 5 only with
 * g_ce_find_have_d6 set), and unit 0 holds item 100 with g_ce_find_have_item100 set. Returns
 * inventory slot 0 for a holder, otherwise -1. */
int g_ce_find_have_d6 = 0;
int g_ce_find_have_item100 = 0;
int g_ce_find_calls = 0;
int fd2_find_inventory_slot_with_item(uint32 char_idx, uint32 item_id) {
    g_ce_find_calls++;
    if (item_id >= 0xD1 && item_id <= 0xD6 && char_idx == (item_id - 0xD1)) {
        if (item_id == 0xD6 && !g_ce_find_have_d6) {
            return -1;
        }
        return 0;
    }
    if (item_id == 100 && char_idx == 0 && g_ce_find_have_item100) {
        return 0;
    }
    return -1;
}

void fd2_play_chapter_21_hidden_stage_unlock_cinematic(void) { }

void fd2_animate_screen_shake(uint32 frame_count) {
    (void)frame_count;
}

void fd2_play_game_ending_cinematic(void) {
}

/* Records the start index: the last one, and the first 4. */
int    g_ce_kill_from_calls = 0;
uint32 g_ce_kill_from_last_idx = 0;
void fd2_kill_runtime_chars_from_index_to_end(int32 start_char_idx) {
    g_ce_kill_from_calls++;
    g_ce_kill_from_last_idx = start_char_idx;
    if (g_kill_from_calls < 4) {
        g_kill_from_index[g_kill_from_calls] = start_char_idx;
    }
    g_kill_from_calls++;
}

uint32 fd2_resolve_terrain_for_aoe_targets(int n_chars, uint8 *target_byte_array)
    { return 0; }
void fd2_step_figani_pose_animation(anim_sheet *pose_sheet, uint32 palette_op,
    uint32 dst_buf, int32 dst_stride) { }
void fd2_play_char_intro_slide_in_anim(uint32 char_idx, uint32 skip_other_unit,
    uint32 char_sheet, uint32 other_sheet, uint32 workspace,
    uint32 backdrop, uint32 platform) { }
void fd2_play_figani_animation_loop(uint32 caster_idx, uint32 spell_id,
    uint8 *caster_figani_b, uint8 *target_figani0, uint32 workbuf2,
    uint32 workbuf1, uint32 bg_layer_saved, uint32 tai_resource) { }
void fd2_animate_spell_hit_cinematic(uint32 caster_idx, uint32 spell_effect_sheet,
    anim_sheet *cast_pose_sheet, anim_sheet *target_idle_sheet, uint32 view,
    uint32 backbuf, anim_sheet *next_target_idle_sheet, uint32 spell_id) { }
/* Records the number of calls and the item id, and returns g_any_has_item_fake. */
int    g_any_has_item_fake = -1;
uint32 g_any_has_item_last_arg = 0;
int    g_any_has_item_calls = 0;
int fd2_any_char_has_item(int item_id) {
    g_any_has_item_calls++;
    g_any_has_item_last_arg = item_id;
    return g_any_has_item_fake;
}

/* Records the number of calls and the arguments of the last one. */
int    g_grant_spell_calls = 0;
uint32 g_grant_spell_last_char = 0;
uint32 g_grant_spell_last_spell = 0;
void fd2_grant_spell_to_char(uint32 char_idx, uint32 spell_id)
{
    g_grant_spell_calls++;
    g_grant_spell_last_char = char_idx;
    g_grant_spell_last_spell = spell_id;
}

int    g_display_cinematic_calls = 0;
void fd2_display_cinematic_image_with_fade(uint32 stage1_img_idx, uint32 stage1_palette_idx,
                                           uint32 stage2_src_x, int32 stage2_src_row)
{
    g_display_cinematic_calls++;
    (void)stage1_img_idx; (void)stage1_palette_idx;
    (void)stage2_src_x; (void)stage2_src_row;
}
int    g_render_status_panel_calls = 0;
void fd2_render_title_menu_options(uint32 panel_sheet, uint32 active_idx,
                                              uint32 menu_options)
{
    g_render_status_panel_calls++;
    (void)panel_sheet; (void)active_idx; (void)menu_options;
}

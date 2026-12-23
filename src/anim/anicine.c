/*
 * anicine.c — FD2 cinematic full-screen image display (chapter-ending flow).
 */

#include "fd2.h"
#include <string.h>
#include <stdlib.h>
#include <conio.h>

/* ----------------------------------------------------------------
 * Owned global data (definition; extern in anim.h).
 *
 * data_fd2_battle_scripted_cinematic_mode_or_terrain_idx @ 0x540FF
 *   Dual-purpose scripted-cinematic mode flag / forced terrain-index
 *   latch for the full combat cinematic. Zero in the normal battle path.
 *   The writers store a non-zero value before the cinematic reads it,
 *   then it is latched to 1: fd2_play_full_combat_cinematic here,
 *   fd2_play_game_ending_cinematic in aniend.c (stores the per-duel
 *   scripted-outcome table value before each credit-roll cinematic), and
 *   the ch25 scripted event. When non-zero, scripted mode is ON and the
 *   same value is reused as the forced spotlight / split-bg terrain
 *   index here. Readers also use non-zero as a mute / scripted-outcome
 *   gate: fd2_play_sfx_with_handle and fd2_play_sfx_sample_from_bank in
 *   audio.c silence SFX (their comments name it tutorial_mode_flag), and
 *   fd2_execute_combat_hit_cinematic forces the hit-outcome rolls to 0.
 *   Accessed as a full 32-bit word at every site; zero-initialized
 *   (.bss).
 * ---------------------------------------------------------------- */
uint32 data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;

/* ----------------------------------------------------------------
 * data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr @ 0x54103
 *   Heap pointer to the "B" split-screen background RLE buffer used
 *   by the full combat cinematic when the defender is counter-capable
 *   (separate idle FIGANI present). Owner/writer:
 *   fd2_play_full_combat_cinematic here -- zeroed first, then assigned
 *   the malloc-backed result of fd2_load_dat_resource(BG.DAT), swapped
 *   with the spotlight background when the attacker is enemy-team, blit
 *   to the framebuffer, and finally freed. Also read by
 *   fd2_execute_combat_hit_cinematic (passed to the bg scroll
 *   transitions). Accessed as a full 32-bit pointer at every site;
 *   zero-initialized at rest (.bss), populated only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr @ 0x54107
 *   Heap pointer to the terrain-backdrop ("spotlight" background) RLE
 *   buffer for the combat/character cinematics. Writers/readers here:
 *   fd2_play_figani_char_intro_animation and fd2_play_full_combat_cinematic
 *   each zero it first, then store the malloc-backed result of
 *   fd2_load_dat_resource(BG.DAT) into it, RLE-blit it as the spotlight
 *   background, and free it on cleanup; fd2_play_full_combat_cinematic also
 *   swaps it with the "B" split background (0x54103) when the attacker is
 *   enemy-team. Also read by fd2_execute_combat_hit_cinematic (passed to the
 *   bg scroll transitions). Accessed as a full 32-bit pointer at every site;
 *   zero-initialized at rest (.bss), populated only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_battle_special_cinematic_bg_layers[3] @ 0x5410B/0F/13
 *   Three heap pointers to the parallax background sub-layers (layer 0 @
 *   0x5410B, 1 @ 0x5410F, 2 @ 0x54113) of the special-attack / class-promotion
 *   full-screen cinematics. The BG scroll readers index them as a
 *   uint32[3] (e.g. bg_layers[frame % 3]); a real array is used so C
 *   guarantees the ascending adjacency the indexing relies on. Separate
 *   scalars do NOT guarantee it -- their order in _BSS is the compiler's
 *   choice (WCC386 does not keep the definition order), and another order
 *   feeds garbage pointers to the RLE blitter (the special-attack cinematic
 *   crash).
 *   Writers/readers: fd2_play_full_combat_cinematic here and
 *   fd2_execute_special_attack_skill (spellcin.c), plus
 *   fd2_play_class_promotion_cinematic and the two BG scroll transitions (anispell.c)
 *   -- each zeroes a slot, stores the malloc-backed result of
 *   fd2_load_dat_resource(BG.DAT, ..., n) into it, RLE-blits it as a parallax
 *   backdrop, and frees it on cleanup. Zero-initialized at rest (.bss),
 *   populated only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_battle_special_cinematic_bg_layers[CINEMATIC_BG_LAYER_COUNT];

/* ----------------------------------------------------------------
 * data_fd2_audio_figani_sfx_bank_buf_ptr @ 0x54117
 *   Heap pointer to the SFX handle bank extracted from a FIGANI
 *   animation byte stream. The three cinematic players that drive
 *   FIGANI overlays each store this the same way:
 *   fd2_play_figani_char_intro_animation and
 *   fd2_play_full_combat_cinematic here, and
 *   fd2_execute_special_attack_skill (special-attack cinematic). Each
 *   writer assigns it the return of fd2_load_figani_sfx_bank(figani_buf),
 *   passes it by value to fd2_play_sfx_with_handle(bank, sfx_id, 1) on
 *   per-pose SFX hooks, then on cleanup calls
 *   fd2_play_sfx_with_handle(bank, -1, 1) to stop all SFX and frees it
 *   when non-NULL. The pointer is not cleared after the free. In scripted
 *   mode fd2_play_full_combat_cinematic skips the assignment (0x28E35-0x28E3C)
 *   but still passes it to fd2_execute_combat_hit_cinematic (0x28E7E): the
 *   value left by the last writer, already freed, or 0 when there was none.
 *   fd2_play_sfx_with_handle returns before using the bank in scripted mode.
 *   Accessed as a full 32-bit pointer (MOV dword) at every site, never
 *   indexed locally; zero-initialized at rest (.bss), populated only at
 *   runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_audio_figani_sfx_bank_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_audio_figani_sfx_bank_defender_buf_ptr @ 0x5411B
 *   Defender-side counterpart of data_fd2_audio_figani_sfx_bank_buf_ptr
 *   (0x54117): the SFX handle bank loaded for the DEFENDER's FIGANI
 *   animation stream so the counter-attack pose can play its own sound
 *   effects. Sole owner/writer: fd2_play_full_combat_cinematic here. The
 *   assignment (return of fd2_load_figani_sfx_bank on the defender's attack sheet) runs
 *   only on the non-scripted path; the value is then passed by value to
 *   fd2_execute_combat_hit_cinematic for the swapped-role counter
 *   cinematic on BOTH the normal-counter and the scripted forced-counter
 *   paths (0x28EC4, 0x28EFB). On cleanup it is freed when non-NULL
 *   (0x290F3-0x29102) and not cleared, so in scripted mode the value passed
 *   is the one a previous non-scripted cinematic left, already freed, or 0
 *   when there was none; fd2_play_sfx_with_handle returns before using the
 *   bank in scripted mode. Accessed as a full 32-bit pointer (MOV dword) at
 *   every site, never indexed; zero-initialized at rest (.bss), populated
 *   only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_audio_figani_sfx_bank_defender_buf_ptr;

/* ----------------------------------------------------------------
 * fd2_display_cinematic_image_with_fade @ 0x1F73F  (1 caller)
 *
 * Two-stage full-screen image display with palette fades, used by the title
 * attract scroll sequence.
 *
 * Stage 1 -- a full-screen FDOTHER.DAT image:
 *   fade the current screen to black, clear the whole VGA screen to color
 *   0, load palette FDOTHER.DAT[palette_idx] into
 *   data_fd2_vga_palette_data_ptr (the old palette buffer is freed by the
 *   loader), load the RLE image FDOTHER.DAT[image1_idx] into a new buffer,
 *   draw it without color remapping at the top-left of the screen, fade in, hold for
 *   1 + 6 BIOS ticks (about 385 ms), then fade to black again.
 *
 * Stage 2 -- one screenful of the caller's scroll panel:
 *   load the scroll-panel palette FDOTHER_ATTRACT_SCROLL_PALETTE, copy a
 *   SCREEN_WIDTH x SCREEN_HEIGHT window starting at row row_idx of the
 *   panel buffer (both pitches SCREEN_PITCH) to the screen, and fade in.
 *
 * Params:
 *   image1_idx  - stage-1 RLE image entry of FDOTHER.DAT.
 *   palette_idx - stage-1 palette entry of FDOTHER.DAT.
 *   src_buf     - base address of the caller's 320-pitch scroll-panel
 *                 buffer.
 *   row_idx     - first panel row shown in stage 2 (the panel scroll
 *                 position).
 *
 * The stage-1 image buffer is never freed and its pointer is not kept
 * (0x1F78A-0x1F7A3).
 *
 * Sole caller: fd2_title_attract_and_main_menu (two scroll-row sites:
 *   row 0x1C2 with FDOTHER_ATTRACT_OPENING_IMAGE, and row 0x0A with
 *   FDOTHER_ATTRACT_CLOSING_IMAGE).
 * ---------------------------------------------------------------- */
void fd2_display_cinematic_image_with_fade(uint32 image1_idx, uint32 palette_idx,
                                           uint32 src_buf, int32 row_idx)
{
    uint32 image_buf;

    /* Stage 1: full-screen image. */
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, palette_idx);
    image_buf = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat, 0, image1_idx);
    fd2_rle_blit_sprite(image_buf, 0, 0, SCREEN_BASE, SCREEN_PITCH,
                        RLE_PALETTE_OP_PASSTHROUGH);
    fd2_play_palette_fade_in();
    fd2_wait_n_bios_ticks(1);
    fd2_wait_n_bios_ticks(6);
    fd2_play_palette_fade_to_black();

    /* Stage 2: one screenful of the scroll panel, starting at row_idx. */
    data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_vga_palette_data_ptr, FDOTHER_ATTRACT_SCROLL_PALETTE);
    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH,
                       (uint32)row_idx * SCREEN_PITCH + src_buf, SCREEN_PITCH,
                       SCREEN_WIDTH, SCREEN_HEIGHT);
    fd2_play_palette_fade_in();
}

/* ----------------------------------------------------------------
 * fd2_play_figani_char_intro_animation @ 0x28784  (1 caller)
 *
 * Full-screen show of one unit alone: it slides in over the backdrop of the
 * terrain it stands on and then plays its attack poses once. The only
 * caller is the straight-line path of fd2_execute_ai_item_use, which shows
 * the unit using the item this way before the effect starts.
 *
 * Params:
 *   char_idx - runtime_char index of the unit.
 *
 * Setup: free the graphics work area and the battle tile graphics (the last
 * pointer is cleared) to make room, allocate a SCREEN_SIZE backdrop buffer
 * (cleared to 0) and a COMPOSITE_AREA_SIZE work buffer, then load
 *   TAI.DAT[TAI_EMPTY]  - the terrain platform argument of the slide-in;
 *                         this entry draws nothing, so the unit is shown
 *                         without a platform
 *   FIGANI.DAT[form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE]
 *   FIGANI.DAT[form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK]
 *   BG.DAT[cinematic_terrain of the tile under the unit], loaded after the
 *                         fade to black
 * and the SFX bank of the attack sheet (0 when the sheet has none).
 *
 * Play: draw the unit's mini status panel and the BG.DAT picture (at row
 * 0x32) into the backdrop buffer and slide the unit in with frame 0 of its
 * idle sheet. Then for each frame of the attack sheet: play the frame's SFX
 * when sfx_index is not 0, copy the backdrop to the work buffer, draw the
 * frame over it, copy the result to the screen and wait hold_count BIOS
 * ticks. The slide-in uses the work buffer with COMPOSITE_AREA_PITCH; this
 * loop uses only its first SCREEN_SIZE bytes, with SCREEN_PITCH.
 *
 * The frame index is never initialised in the original: the loop is entered
 * at its test (0x288FB, 0x28960) with whatever EDI holds, and that is the
 * target count of fd2_execute_ai_item_use (0x1511C). So the poses start at
 * frame n_targets, and none is shown when n_targets >= frame_count.
 *
 * Cleanup: free the buffers and the loaded resources, reallocate the
 * graphics work area, reload the chapter's battle tile graphics from
 * FDSHAP.DAT, wait 6 BIOS ticks, fade to black, clear the screen,
 * recomposite the battle frame without the palette cycle, stop the FIGANI
 * SFX, free the SFX bank and fade in.
 * ---------------------------------------------------------------- */
void fd2_play_figani_char_intro_animation(uint32 char_idx)
{
    void *backdrop;
    void *workbuf;
    uint32 platform;
    anim_sheet *idle_sheet;
    anim_sheet *attack_sheet;
    const anim_frame *frame;
    const runtime_char *rt_char;
    uint32 form_id;
    uint32 terrain;
    tile_info tile;
    int frame_idx;

    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr = 0;
    rt_char = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    form_id = rt_char->form_id;
    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;
    backdrop = malloc(SCREEN_SIZE);
    workbuf = malloc(COMPOSITE_AREA_SIZE);
    memset(backdrop, 0, SCREEN_SIZE);

    fd2_read_tile_attribute_at_pos(rt_char->pos_x, rt_char->pos_y, &tile);
    terrain = tile.attr.cinematic_terrain;
    platform = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_tai_dat, 0, TAI_EMPTY);
    idle_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);
    attack_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        form_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    fd2_play_palette_fade_to_black();
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
        (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_bg_dat,
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            terrain);

    fd2_flash_char_hit_sprite((uint32)backdrop, char_idx);
    fd2_rle_blit_sprite((uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
                        0, 0x32, (uint32)backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    data_fd2_audio_figani_sfx_bank_buf_ptr = fd2_load_figani_sfx_bank(attack_sheet);
    fd2_play_char_intro_slide_in_anim(char_idx, 1, (uint32)idle_sheet, (uint32)idle_sheet,
                                      (uint32)workbuf, (uint32)backdrop, platform);

    /* frame_idx is intentionally left uninitialised, see the header */
    for (; frame_idx < attack_sheet->frame_count; frame_idx++) {
        frame = (const anim_frame *)((uint8 *)attack_sheet +
                                     attack_sheet->frame_offsets[frame_idx]);
        if (frame->sfx_index) { /* CMP byte ptr [EBX+0x5],0x0: 0x2896F */
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr,
                                     frame->sfx_index, 1);
        }
        fd2_blit_rectangle((uint32)workbuf, SCREEN_PITCH, (uint32)backdrop, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite((uint32)attack_sheet, frame_idx, (uint32)workbuf, SCREEN_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workbuf, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(frame->hold_count);
    }

    free(backdrop);
    free(workbuf);
    free(idle_sheet);
    free(attack_sheet);
    free((void *)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
    free((void *)platform);

    data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
    data_fd2_battle_scene_tile_gfx_ptr =
        (void *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdshap_dat,
            (uint32)data_fd2_battle_scene_tile_gfx_ptr,
            (uint32)data_fd2_tile_event_data_table_ptr->tile_set_id * 2);
    fd2_wait_n_bios_ticks(6);
    fd2_play_palette_fade_to_black();
    memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
    fd2_composite_battle_frame(1);
    fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr, SFX_STOP, 1);
    if (data_fd2_audio_figani_sfx_bank_buf_ptr != 0) {
        free((void *)data_fd2_audio_figani_sfx_bank_buf_ptr);
    }
    fd2_play_palette_fade_in();
}

/* ----------------------------------------------------------------
 * fd2_play_full_combat_cinematic @ 0x28A6C  (4 callers)
 *
 * Full-screen combat close-up of one attack: the attacker's strike and, when
 * it lands, the defender's counter-attack. Called for the AI and the player
 * physical attacks, by the chapter 25 first-time event and by the ending
 * epilogue; the last two run it in scripted mode
 * (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx non-zero).
 *
 * Params:
 *   attacker_idx - runtime_char index of the attacking unit.
 *   defender_idx - runtime_char index of the defending unit.
 *
 * Setup: outside scripted mode free the portrait cache, the graphics work
 * area and the battle tile graphics (the last pointer is cleared) to make
 * room. Allocate a SCREEN_SIZE backdrop buffer (cleared to 0) and a
 * COMPOSITE_AREA_SIZE composite work area.
 *
 * Terrain: the spotlight unit is the attacker when it is on team 0 (enemy),
 * otherwise the defender; the other unit is the remaining one. Each side's
 * cinematic terrain is the cinematic_terrain of the tile under it, except
 * for a unit that is JOB_DRAGON_KNIGHT, RACE_DRAGONKIN or RACE_DEMON and not
 * CHAR_DAKSE (a unit that may stand over terrain it does not touch): it takes
 * the chapter default data_fd2_chapter_combat_cinematic_mode_per_chapter
 * when that byte is non-zero. The other unit's terrain is kept twice: the
 * BG.DAT index of the lead-in backdrop and the TAI.DAT index of the terrain
 * platform under it. When such a unit falls back to the tile because the
 * chapter default is 0, only the BG.DAT index takes the tile value; the
 * TAI.DAT index stays 0 (0x28BFA-0x28C06). In scripted mode the spotlight
 * terrain and the TAI.DAT index are the scripted-mode value instead, and the
 * TAI.DAT index is TAI_EMPTY (draws nothing) when the attacker is
 * CHAR_SAINT_KOLAS or CHAR_ARES_DRAGON_KNIGHT or the defender is
 * CHAR_LORNA_DRAGON_KNIGHT.
 *
 * Resources: the TAI.DAT terrain platform, the FIGANI.DAT idle sheets of
 * both units and the attacker's attack sheet, whose lead_in_scene selects
 * the layout; the BG.DAT spotlight backdrop. After fading to black and,
 * outside scripted mode, flashing the attacker on the backdrop buffer, the
 * defender's attack sheet is loaded when it can counter-attack or in
 * scripted mode.
 *
 * Layout: with lead_in_scene == 0 the spotlight backdrop is drawn to the
 * backdrop buffer at row 0x32 and, outside scripted mode, the defender is
 * flashed too. Otherwise the other unit's BG.DAT backdrop and the three
 * parallax layers BG_SPECIAL_CINEMATIC_LAYER_0..2 are loaded, the two
 * backdrops are swapped when the attacker is on team 0, and the split
 * backdrop is drawn at row 0x32.
 *
 * Play: outside scripted mode load the SFX banks of the two attack sheets;
 * slide the attacker in, then run its hit cinematic. When that returns
 * non-zero and the defender can counter-attack, outside scripted mode, run
 * the counter cinematic with the roles swapped. In scripted mode latch the
 * mode value to 1 and always run the counter cinematic. The SFX bank pointers
 * are only written outside scripted mode and never cleared, so in scripted
 * mode the hit cinematics get the values a previous call left (already
 * freed), or 0; fd2_play_sfx_with_handle does not use them in scripted mode.
 *
 * Without lead-in and outside scripted mode, the last frame is redrawn: the
 * backdrop, the terrain platform at (0xA4, 0x9D) and frame 0 of both idle
 * sheets are composed in the work area and its left SCREEN_WIDTH columns
 * copied to the screen.
 *
 * Cleanup: free the buffers and the loaded resources. With lead_in_scene
 * non-zero the split backdrop and the three layers are freed but the
 * defender's attack sheet is not: the original leaks it (0x29011-0x2904E).
 * Outside scripted mode reallocate the work area, reload the chapter's
 * battle tile graphics from FDSHAP.DAT, restore the portrait cache, wait 6
 * BIOS ticks, fade to black, clear the screen, recomposite the battle frame
 * without the palette cycle, stop the FIGANI SFX, free both SFX banks and
 * fade in.
 * ---------------------------------------------------------------- */
void fd2_play_full_combat_cinematic(uint32 attacker_idx, uint32 defender_idx)
{
    void *backdrop;
    void *workbuf;
    runtime_char *p_attacker;
    runtime_char *p_defender;
    runtime_char *p_spotlight;
    runtime_char *p_other;
    uint32 attacker_form;
    uint32 defender_form;
    uint32 spotlight_terrain;
    uint32 other_terrain;
    uint32 platform_idx;
    uint32 lead_in_scene;
    uint32 platform;
    anim_sheet *defender_idle_sheet;
    anim_sheet *attacker_idle_sheet;
    anim_sheet *attacker_attack_sheet;
    anim_sheet *defender_attack_sheet;
    tile_info tile;

    /* Every loaded resource starts as 0 and is passed as the buffer to
     * replace (0x28A7D-0x28A9D). */
    attacker_attack_sheet = 0;
    defender_attack_sheet = 0;
    attacker_idle_sheet = 0;
    defender_idle_sheet = 0;
    platform = 0;
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr = 0;
    p_attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    p_defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    defender_form = p_defender->form_id;
    attacker_form = p_attacker->form_id;
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        free((void *)data_fd2_portrait_sprite_cache);
        free((void *)data_fd2_graphics_work_area_ptr);
        free((void *)data_fd2_battle_scene_tile_gfx_ptr);
        data_fd2_battle_scene_tile_gfx_ptr = 0;
    }
    backdrop = malloc(SCREEN_SIZE);
    workbuf = malloc(COMPOSITE_AREA_SIZE);
    memset(backdrop, 0, SCREEN_SIZE);

    if (p_attacker->team == 0) {
        p_spotlight = p_attacker;
        p_other = p_defender;
    } else {
        p_spotlight = p_defender;
        p_other = p_attacker;
    }

    spotlight_terrain =
        data_fd2_chapter_combat_cinematic_mode_per_chapter
            [data_fd2_chapter_current_chapter_id];
    if ((((p_spotlight->job_id != JOB_DRAGON_KNIGHT) && (p_spotlight->race_id != RACE_DRAGONKIN)) &&
         (p_spotlight->race_id != RACE_DEMON)) ||
        ((spotlight_terrain == 0) || (p_spotlight->form_id == CHAR_DAKSE))) {
        fd2_read_tile_attribute_at_pos(p_spotlight->pos_x, p_spotlight->pos_y, &tile);
        spotlight_terrain = tile.attr.cinematic_terrain;
    }

    fd2_read_tile_attribute_at_pos(p_other->pos_x, p_other->pos_y, &tile);
    platform_idx =
        data_fd2_chapter_combat_cinematic_mode_per_chapter
            [data_fd2_chapter_current_chapter_id];
    other_terrain = platform_idx;
    if ((((p_other->job_id == JOB_DRAGON_KNIGHT) || (p_other->race_id == RACE_DRAGONKIN)) ||
         (p_other->race_id == RACE_DEMON)) &&
        (p_other->form_id != CHAR_DAKSE)) {
        if (other_terrain == 0) {
            /* platform_idx keeps the chapter default 0 (0x28C01-0x28C06) */
            other_terrain = tile.attr.cinematic_terrain;
        }
    } else {
        platform_idx = tile.attr.cinematic_terrain;
        other_terrain = tile.attr.cinematic_terrain;
    }

    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
        spotlight_terrain = data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;
        platform_idx = data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;
        if (((attacker_form == CHAR_SAINT_KOLAS) || (attacker_form == CHAR_ARES_DRAGON_KNIGHT)) ||
            (defender_form == CHAR_LORNA_DRAGON_KNIGHT)) {
            platform_idx = TAI_EMPTY;
        }
    }

    platform = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_tai_dat, platform, platform_idx);
    defender_idle_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, (uint32)defender_idle_sheet,
        defender_form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);
    attacker_idle_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, (uint32)attacker_idle_sheet,
        attacker_form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_IDLE);
    attacker_attack_sheet = (anim_sheet *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, (uint32)attacker_attack_sheet,
        attacker_form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    lead_in_scene = attacker_attack_sheet->lead_in_scene;
    fd2_play_palette_fade_to_black();
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
        (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_bg_dat,
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            spotlight_terrain));
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        fd2_flash_char_hit_sprite((uint32)backdrop, attacker_idx);
    }
    if ((fd2_check_can_counter_attack(attacker_idx, defender_idx) == 1) ||
        (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0)) {
        defender_attack_sheet = (anim_sheet *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat, (uint32)defender_attack_sheet,
            defender_form * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    }

    if (lead_in_scene == 0) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            0, 0x32, (uint32)backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
            fd2_flash_char_hit_sprite((uint32)backdrop, defender_idx);
        }
    } else {
        data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr = 0;
        data_fd2_battle_special_cinematic_bg_layers[0] = 0;
        data_fd2_battle_special_cinematic_bg_layers[1] = 0;
        data_fd2_battle_special_cinematic_bg_layers[2] = 0;
        data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_bg_dat, 0,
                other_terrain));
        data_fd2_battle_special_cinematic_bg_layers[0] =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_bg_dat,
                (uint32)data_fd2_battle_special_cinematic_bg_layers[0], BG_SPECIAL_CINEMATIC_LAYER_0));
        data_fd2_battle_special_cinematic_bg_layers[1] =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_bg_dat,
                (uint32)data_fd2_battle_special_cinematic_bg_layers[1], BG_SPECIAL_CINEMATIC_LAYER_1));
        data_fd2_battle_special_cinematic_bg_layers[2] =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_bg_dat,
                (uint32)data_fd2_battle_special_cinematic_bg_layers[2], BG_SPECIAL_CINEMATIC_LAYER_2));
        if (p_attacker->team == 0) {
            uint8 *swap_tmp = data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;

            data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
                data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr;
            data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr = swap_tmp;
        }
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr,
            0, 0x32, (uint32)backdrop, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    }

    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        data_fd2_audio_figani_sfx_bank_buf_ptr =
            fd2_load_figani_sfx_bank(attacker_attack_sheet);
        data_fd2_audio_figani_sfx_bank_defender_buf_ptr =
            fd2_load_figani_sfx_bank(defender_attack_sheet);
    }
    fd2_play_char_intro_slide_in_anim(attacker_idx, lead_in_scene, (uint32)attacker_idle_sheet,
                                      (uint32)defender_idle_sheet, (uint32)workbuf, (uint32)backdrop,
                                      platform);
    if (fd2_execute_combat_hit_cinematic(
            attacker_idx, defender_idx, attacker_attack_sheet,
            defender_idle_sheet, (uint32)workbuf, (uint32)backdrop, platform,
            (uint32)data_fd2_audio_figani_sfx_bank_buf_ptr) != 0) {
        if ((fd2_check_can_counter_attack(attacker_idx, defender_idx) == 1) &&
            (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0)) {
            fd2_execute_combat_hit_cinematic(
                defender_idx, attacker_idx, defender_attack_sheet,
                attacker_idle_sheet, (uint32)workbuf, (uint32)backdrop, platform,
                (uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr);
        }
    }
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
        data_fd2_battle_scripted_cinematic_mode_or_terrain_idx = 1;
        fd2_execute_combat_hit_cinematic(
            defender_idx, attacker_idx, defender_attack_sheet,
            attacker_idle_sheet, (uint32)workbuf, (uint32)backdrop, platform,
            (uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr);
    }

    if ((lead_in_scene == 0) &&
        (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0)) {
        fd2_blit_rectangle((uint32)workbuf, COMPOSITE_AREA_PITCH, (uint32)backdrop, SCREEN_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_rle_blit_sprite(platform, 0xA4, 0x9D, (uint32)workbuf, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)defender_idle_sheet, 0, (uint32)workbuf, COMPOSITE_AREA_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)attacker_idle_sheet, 0, (uint32)workbuf, COMPOSITE_AREA_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workbuf, COMPOSITE_AREA_PITCH,
                           SCREEN_WIDTH, SCREEN_HEIGHT);
    }

    free(backdrop);
    free(workbuf);
    free(defender_idle_sheet);
    free(attacker_idle_sheet);
    free(attacker_attack_sheet);
    free((void *)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
    free((void *)platform);
    if (lead_in_scene == 0) {
        free(defender_attack_sheet);
    } else {
        /* defender_attack_sheet is leaked on this path (0x2901E-0x2904E) */
        free((void *)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
        free((void *)data_fd2_battle_special_cinematic_bg_layers[0]);
        free((void *)data_fd2_battle_special_cinematic_bg_layers[1]);
        free((void *)data_fd2_battle_special_cinematic_bg_layers[2]);
    }

    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        data_fd2_graphics_work_area_ptr = (uint8 *)malloc(WORK_AREA_SIZE);
        data_fd2_battle_scene_tile_gfx_ptr =
            (void *)fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_fdshap_dat,
                (uint32)data_fd2_battle_scene_tile_gfx_ptr,
                (uint32)data_fd2_tile_event_data_table_ptr->tile_set_id * 2);
        fd2_restore_portrait_cache_from_tmp();
        fd2_wait_n_bios_ticks(6);
        fd2_play_palette_fade_to_black();
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
        fd2_composite_battle_frame(1);
        fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr, SFX_STOP, 1);
        if ((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr != 0) {
            free((void *)(uint32)data_fd2_audio_figani_sfx_bank_buf_ptr);
        }
        if ((uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr != 0) {
            free((void *)(uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr);
        }
        fd2_play_palette_fade_in();
    }
}

/* ----------------------------------------------------------------
 * fd2_play_char_intro_slide_in_anim @ 0x29164  (6 callers)
 *
 * Opening of a full-screen cinematic: one unit slides in from its side of
 * the screen while the picture goes from dark to full brightness. 9 frames
 * (frame 8 down to 0); in each one the unit is frame * 10 pixels away from
 * its final position and the palette is darkened by frame * 6 (0x30 down
 * to 0). There is no wait between frames, so the speed depends on the CPU.
 *
 * The team of char_idx selects the side:
 *
 *   not TEAM_ENEMY: the unit stands on the right and slides in leftwards.
 *     Uses the left half of the workspace. Each frame draws, in this order,
 *     the backdrop, the other unit (skip_other_unit == 0 only), the
 *     platform and the unit; the platform moves together with the unit.
 *     After the last frame the platform is drawn into the backdrop,
 *     whatever skip_other_unit is.
 *
 *   TEAM_ENEMY: the unit stands on the left and slides in rightwards.
 *     Uses the right half of the workspace (SCREEN_WIDTH further). The
 *     platform belongs to the other unit, so with skip_other_unit == 0 it is
 *     drawn into the backdrop once before the first frame and does not
 *     move; otherwise it is not used at all. Each frame draws the backdrop,
 *     the unit and then the other unit (skip_other_unit == 0 only).
 *
 * Parameters:
 *   char_idx        -- runtime character index of the unit that slides in;
 *                      only its team is read
 *   skip_other_unit -- 0: also draw the unit on the other side; the callers
 *                      pass non-zero when the unit is shown alone
 *   char_sheet      -- anim_sheet of the unit; frame 0 is drawn
 *   other_sheet     -- anim_sheet of the other unit; frame 0 is drawn, and
 *                      it is not read when skip_other_unit is non-zero
 *   workspace       -- composite work area, COMPOSITE_AREA_PITCH bytes per
 *                      row: two SCREEN_WIDTH halves side by side
 *   backdrop        -- background picture, SCREEN_PITCH bytes per row; on
 *                      return it includes the platform (except for
 *                      TEAM_ENEMY with skip_other_unit non-zero)
 *   platform        -- TAI.DAT RLE image, the terrain platform under the unit
 *                      on the right, drawn at (0xA4, 0x9D)
 * ---------------------------------------------------------------- */
void fd2_play_char_intro_slide_in_anim(uint32 char_idx, uint32 skip_other_unit,
                                       uint32 char_sheet, uint32 other_sheet,
                                       uint32 workspace, uint32 backdrop,
                                       uint32 platform)
{
    int frame;

    if (data_fd2_battle_runtime_char_array_ptr[char_idx].team != TEAM_ENEMY) {
        for (frame = 8; frame >= 0; frame--) {
            fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            if (skip_other_unit == 0) {
                fd2_blit_indexed_sprite(other_sheet, 0, workspace, COMPOSITE_AREA_PITCH,
                                        RLE_PALETTE_OP_PASSTHROUGH);
            }
            fd2_rle_blit_sprite(platform, 0xA4, 0x9D, workspace + frame * 10, COMPOSITE_AREA_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_indexed_sprite(char_sheet, 0, workspace + frame * 10, COMPOSITE_AREA_PITCH,
                                    RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, frame * 6);
        }
        fd2_rle_blit_sprite(platform, 0xA4, 0x9D, backdrop, SCREEN_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        return;
    }

    if (skip_other_unit == 0) {
        fd2_rle_blit_sprite(platform, 0xA4, 0x9D, backdrop, SCREEN_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
    }
    for (frame = 8; frame >= 0; frame--) {
        fd2_blit_rectangle(workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH, SCREEN_WIDTH,
                           SCREEN_HEIGHT);
        fd2_blit_indexed_sprite(char_sheet, 0, workspace + SCREEN_WIDTH - frame * 10,
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        if (skip_other_unit == 0) {
            fd2_blit_indexed_sprite(other_sheet, 0, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH,
                                    RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, SCREEN_WIDTH,
                           SCREEN_HEIGHT);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, frame * 6);
    }
}

/* ----------------------------------------------------------------
 * fd2_blit_indexed_sprite @ 0x2935B
 *
 * Draws frame frame_idx of an anim_sheet (a FIGANI.DAT pose sheet or an
 * FDOTHER.DAT summon / spell-effect sheet) into a destination buffer. The
 * frame block lies at sheet_ptr + frame_offsets[frame_idx] (the index is
 * not range-checked); its anim_frame header gives the draw position and
 * the RLE image (fd2_rle_blit_sprite format: width word, row-count word,
 * command stream) follows the header. The image is drawn draw_x bytes
 * right of and draw_y rows below dst_buf; dst_buf, dst_stride and
 * palette_op are passed on unchanged. The header bytes +4..+8 are not
 * read here.
 *
 * Args (cdecl, 5x on stack; void return, the caller pops them):
 *   sheet_ptr  -- address of the anim_sheet
 *   frame_idx  -- frame number inside the sheet
 *   dst_buf    -- linear address the frame position is relative to
 *                 (screen or work buffer origin, possibly already offset
 *                 by the caller)
 *   dst_stride -- destination row pitch in bytes
 *   palette_op -- RLE_PALETTE_OP_PASSTHROUGH or an encoded tint /
 *                 silhouette operation (enum rle_palette_op)
 * ---------------------------------------------------------------- */
void fd2_blit_indexed_sprite(uint32 sheet_ptr, uint32 frame_idx, uint32 dst_buf,
                             int32 dst_stride, uint32 palette_op)
{
    const anim_frame *frame;

    frame = (const anim_frame *)(sheet_ptr
                                 + ((const anim_sheet *)sheet_ptr)->frame_offsets[frame_idx]);
    fd2_rle_blit_sprite((uint32)frame + sizeof(anim_frame), frame->draw_x, frame->draw_y,
                        dst_buf, dst_stride, palette_op);
}

/* ----------------------------------------------------------------
 * fd2_execute_combat_hit_cinematic @ 0x2939D  (1 caller, 3 call sites)
 *
 * One side's strikes in the full combat cinematic: plays the attacker's
 * attack pose sheet beside the defender's looping pose sheet, drains the
 * defender's hp_current across the hit poses, shakes the defender and
 * flashes palette entry 0. fd2_play_full_combat_cinematic calls it for the
 * attack (0x28E9A), for the defender's counter attack (0x28EE0) and, in
 * scripted mode, for the forced counter attack (0x28F17).
 *
 * Setup: counts the hit poses of attacker_sheet (anim_frame.kind non-zero;
 * at least 1, so that the HP drain never divides by 0) and plans one strike,
 * or two when fd2_advance_rng_state() % 100 < EXTRA_HIT_CHANCE_PERCENT.
 *
 * Each strike:
 *   1. Outside scripted mode (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx
 *      == 0) takes the defender's hp_current as the HP before the strike and
 *      fills a combat_hit_outcome with fd2_calculate_combat_hit_outcome; the
 *      first outcome with double_hit_flag set adds one strike (once per
 *      call). In scripted mode the outcome is all zero.
 *   2. When attacker_sheet->lead_in_scene is non-zero: clears the workspace
 *      and plays the first part (frames 0 .. first_part_frame_count - 1) as
 *      a lead-in scene. Each frame starts its SFX, is drawn over the backdrop
 *      in the right half of the workspace (left half for a TEAM_ENEMY
 *      attacker), copied to the screen and held hold_count BIOS ticks. Then
 *      the picture scrolls over to the defender's scene on the spotlight
 *      background: fd2_animate_bg_scroll_right_transition, or _left_ for a
 *      TEAM_ENEMY attacker. Neither scales anything.
 *   3. Plays the remaining frames. On a hit pose: hits = hit poses shown so
 *      far in this strike; the defender's hp_current becomes
 *      hp_before - hits * damage_value / hit poses (signed, at least 0);
 *      outside scripted mode the defender's mini status panel is redrawn in
 *      the backdrop (fd2_flash_char_hit_sprite); on a hit (miss_flag 0) the
 *      shake restarts and the defender is drawn as a
 *      HIT_FLASH_SILHOUETTE_COLOR silhouette for one sub-frame.
 *      A frame's SFX is started when sfx_index is non-zero; a hit pose that
 *      missed starts SFX 0 of the bank instead.
 *      Every frame lasts hold_count sub-frames of one BIOS tick: the backdrop
 *      is copied into the workspace with rows HIT_SHAKE_AREA_PITCH apart,
 *      the attacker frame and the defender's current pose are drawn in the
 *      order ANIM_FRAME_FLAG_LAYER_ORDER selects, the defender displaced by
 *      shake_x / shake_y of the shake step (right and down for a TEAM_ENEMY
 *      attacker, left and up otherwise; never vertically when the sheet has
 *      a lead-in scene), and the window is copied to the screen. The shake
 *      step starts at 5 and drops by one per sub-frame to 0. The defender's
 *      pose advances after its own hold_count sub-frames and wraps after
 *      the last frame. During the last hit pose, when it is an
 *      ANIM_FRAME_KIND_IMPACT pose, each sub-frame sets palette entry 0 to
 *      green (1, 0x20, 0) for 20 ms when the defender was poisoned, and to
 *      white for 20 ms followed by 40 ms of black on a critical hit.
 *   4. In scripted mode with the flag equal to 1 (the forced counter
 *      attack) returns 1 as soon as the last hit pose has been played.
 *   5. No further strike when the defender's HP is 0. Otherwise, before
 *      the next strike of a sheet whose lead_in_scene is 1, clears the
 *      workspace, draws the defender's frame 0 over the backdrop in the
 *      other half and scrolls back to the attacker's scene on the "B" split
 *      background with the same two functions.
 *
 * Returns the defender's HP after the last hit pose (0 = defeated); the
 * caller only tests it for non-zero (0x28EA2). Two values are left as the
 * original leaves them: in scripted mode the HP before the strike is never
 * taken (0x294A0-0x294B1), so the drain starts from an unwritten frame slot
 * (0x2973C) and writes the result to the defender; with no hit pose the
 * returned HP is the unwritten slot (0x29C81).
 *
 * shake_x / shake_y: the initial values are the 6 int32 each at 0x5255F
 * ({0,4,9,14,18,14}) and 0x52577 ({0,2,4,6,8,10}); the original copies both
 * whole into the frame on entry (MOV ECX,6 + REP MOVSD, 0x293C8-0x293E4) and
 * only reads the copies, indexed by the shake step 0..5 (0x2980F, 0x29AE3,
 * 0x29A4A). Both are signed pixel displacements: shake_x is added to or
 * subtracted from the sprite address, shake_y is scaled by
 * HIT_SHAKE_AREA_PITCH first.
 *
 * Args (cdecl, 8x on stack):
 *   attacker_idx       -- runtime_char index of the attacker; its team picks
 *                         the halves, the draw order and the shake direction
 *   defender_idx       -- runtime_char index of the defender
 *   attacker_sheet     -- the attacker's FIGANI.DAT attack pose sheet
 *   defender_sheet     -- the defender's FIGANI.DAT idle pose sheet
 *   workspace          -- linear address of the COMPOSITE_AREA_SIZE composite
 *                         buffer
 *   backdrop           -- linear address of the 320x200 background buffer
 *                         (SCREEN_PITCH)
 *   platform           -- TAI.DAT terrain platform (RLE image) under the
 *                         feet of the unit on the right, the one that is
 *                         not TEAM_ENEMY; only passed on to
 *                         fd2_animate_bg_scroll_left_transition, which draws
 *                         it below that unit (0x29EBB)
 *   sfx_bank           -- SFX bank of the attacker's sheet
 *                         (fd2_play_sfx_with_handle)
 * ---------------------------------------------------------------- */
int fd2_execute_combat_hit_cinematic(uint32 attacker_idx, uint32 defender_idx,
    anim_sheet *attacker_sheet, anim_sheet *defender_sheet, uint32 workspace,
    uint32 backdrop, uint32 platform, uint32 sfx_bank)
{
    /* the two pose counters are cleared before the shake tables are copied
     * (0x293B8-0x293C0, 0x293C8-0x293E4) */
    uint8  defender_pose = 0;
    uint8  defender_pose_ticks = 0;
    int32  shake_x[6] = { 0, 4, 9, 14, 18, 14 };   /* initial values at 0x5255F */
    int32  shake_y[6] = { 0, 2, 4, 6, 8, 10 };     /* initial values at 0x52577 */
    int    shake_step;
    uint32 defender_palette_op;
    int32  strikes_left;
    int32  hit_pose_count;
    uint8  extra_strike_used;
    int    pose;
    anim_frame *frame;
    runtime_char *attacker;
    runtime_char *defender;
    int32  hp_before;
    int32  defender_hp;
    int32  hits_shown;
    combat_hit_outcome outcome;
    int32  subframe;
    int32  defender_dy;

    shake_step = 0;
    defender_palette_op = RLE_PALETTE_OP_PASSTHROUGH;
    strikes_left = 1;
    hit_pose_count = 0;
    extra_strike_used = 0;
    for (pose = 0; pose < attacker_sheet->frame_count; pose++) {
        frame = (anim_frame *)((uint8 *)attacker_sheet + attacker_sheet->frame_offsets[pose]);
        if (frame->kind != 0) {
            hit_pose_count++;
        }
    }
    if (hit_pose_count == 0) {
        hit_pose_count = 1;
    }
    attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    /* signed remainder and compare, as in the original (0x2946F-0x2947E) */
    if ((int)fd2_advance_rng_state() % 100 < (int)EXTRA_HIT_CHANCE_PERCENT) {
        strikes_left = 2;
    }

    while (strikes_left-- != 0) {
        hits_shown = 0;
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
            hp_before = defender->hp_current;
            fd2_calculate_combat_hit_outcome(attacker_idx, defender_idx, &outcome);
            if (!extra_strike_used && outcome.double_hit_flag != 0) {
                extra_strike_used = 1;
                strikes_left++;
            }
        }
        pose = 0;
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
            outcome.miss_flag = 0;
            outcome.crit_flag = 0;
            outcome.poison_applied = 0;
            outcome.reserved_0c = 0;
            outcome.double_hit_flag = 0;
            outcome.damage_value = 0;
        }

        if (attacker_sheet->lead_in_scene != 0) {
            memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
            /* "!= TEAM_ENEMY" first: the TEAM_ENEMY block comes second in
             * the original (0x2953C-0x29542) */
            if (attacker->team != TEAM_ENEMY) {
                for (; pose < attacker_sheet->first_part_frame_count; pose++) {
                    frame = (anim_frame *)((uint8 *)attacker_sheet
                                           + attacker_sheet->frame_offsets[pose]);
                    if (frame->sfx_index) { /* CMP byte ptr [EBX+0x5],0x0: 0x295D3 */
                        fd2_play_sfx_with_handle(sfx_bank, frame->sfx_index, 1);
                    }
                    fd2_blit_rectangle(workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop,
                                       SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_blit_indexed_sprite((uint32)attacker_sheet, pose, workspace + SCREEN_WIDTH,
                                            COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + SCREEN_WIDTH,
                                       COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_wait_n_bios_ticks(frame->hold_count);
                }
                fd2_animate_bg_scroll_right_transition(
                    defender_idx, (uint32)defender_sheet, backdrop, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
            } else {
                for (; pose < attacker_sheet->first_part_frame_count; pose++) {
                    frame = (anim_frame *)((uint8 *)attacker_sheet
                                           + attacker_sheet->frame_offsets[pose]);
                    if (frame->sfx_index) {
                        fd2_play_sfx_with_handle(sfx_bank, frame->sfx_index, 1);
                    }
                    fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH,
                                       SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_blit_indexed_sprite((uint32)attacker_sheet, pose, workspace,
                                            COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace, COMPOSITE_AREA_PITCH,
                                       SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_wait_n_bios_ticks(frame->hold_count);
                }
                fd2_animate_bg_scroll_left_transition(
                    defender_idx, (uint32)defender_sheet, platform, backdrop, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
            }
        }

        for (; pose < attacker_sheet->frame_count; pose++) {
            frame = (anim_frame *)((uint8 *)attacker_sheet + attacker_sheet->frame_offsets[pose]);
            if (frame->kind) { /* CMP byte ptr [EBX+0x4],0x0: 0x2971C */
                hits_shown++;
                defender_hp = hp_before - hits_shown * (int32)outcome.damage_value / hit_pose_count;
                if (defender_hp < 0) {
                    defender_hp = 0;
                }
                defender->hp_current = (uint16)defender_hp;
                if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
                    fd2_flash_char_hit_sprite(backdrop, defender_idx);
                }
                if (outcome.miss_flag == 0) {
                    shake_step = 5;
                    defender_palette_op = HIT_FLASH_SILHOUETTE_COLOR;
                    if (frame->sfx_index) {
                        fd2_play_sfx_with_handle(sfx_bank, frame->sfx_index, 1);
                    }
                } else if (frame->sfx_index) {
                    fd2_play_sfx_with_handle(sfx_bank, 0, 1);
                }
            } else if (frame->sfx_index) {
                fd2_play_sfx_with_handle(sfx_bank, frame->sfx_index, 1);
            }

            for (subframe = 0; subframe < frame->hold_count; subframe++) {
                defender_dy = shake_y[shake_step];
                if (attacker_sheet->lead_in_scene != 0) {
                    defender_dy = 0;
                }
                fd2_blit_rectangle(workspace + HIT_SHAKE_AREA_SCREEN_OFFSET, HIT_SHAKE_AREA_PITCH,
                                   backdrop, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                /* "!= TEAM_ENEMY" first: the original jumps to the TEAM_ENEMY
                 * block (0x29A9D-0x29AA3) */
                if (attacker->team != TEAM_ENEMY) {
                    if (frame->flags & (int)ANIM_FRAME_FLAG_LAYER_ORDER) {
                        fd2_blit_indexed_sprite((uint32)attacker_sheet, pose,
                                                workspace + HIT_SHAKE_AREA_SCREEN_OFFSET,
                                                HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                    fd2_blit_indexed_sprite((uint32)defender_sheet, defender_pose,
                                            workspace + HIT_SHAKE_AREA_SCREEN_OFFSET
                                                - shake_x[shake_step]
                                                - defender_dy * HIT_SHAKE_AREA_PITCH,
                                            HIT_SHAKE_AREA_PITCH, defender_palette_op);
                    if (!(frame->flags & (int)ANIM_FRAME_FLAG_LAYER_ORDER)) {
                        fd2_blit_indexed_sprite((uint32)attacker_sheet, pose,
                                                workspace + HIT_SHAKE_AREA_SCREEN_OFFSET,
                                                HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                } else {
                    if (!(frame->flags & (int)ANIM_FRAME_FLAG_LAYER_ORDER)) {
                        fd2_blit_indexed_sprite((uint32)attacker_sheet, pose,
                                                workspace + HIT_SHAKE_AREA_SCREEN_OFFSET,
                                                HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                    /* the vertical term first: written last it takes one
                     * instruction less than the original (0x297FC-0x2981E) */
                    fd2_blit_indexed_sprite((uint32)defender_sheet, defender_pose,
                                            defender_dy * HIT_SHAKE_AREA_PITCH
                                                + (workspace + HIT_SHAKE_AREA_SCREEN_OFFSET
                                                   + shake_x[shake_step]),
                                            HIT_SHAKE_AREA_PITCH, defender_palette_op);
                    if (frame->flags & (int)ANIM_FRAME_FLAG_LAYER_ORDER) {
                        fd2_blit_indexed_sprite((uint32)attacker_sheet, pose,
                                                workspace + HIT_SHAKE_AREA_SCREEN_OFFSET,
                                                HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                }
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + HIT_SHAKE_AREA_SCREEN_OFFSET,
                                   HIT_SHAKE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                if (frame->kind == ANIM_FRAME_KIND_IMPACT && hits_shown == hit_pose_count) {
                    if (outcome.poison_applied != 0) {
                        /* palette entry 0 green, then black */
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 1);
                        outp(VGA_DAC_DATA_PORT, 0x20);
                        outp(VGA_DAC_DATA_PORT, 0);
                        delay(20);
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                    }
                    if (outcome.crit_flag != 0) {
                        /* palette entry 0 white, then black */
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        delay(20);
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        delay(40);
                    }
                }
                if (++defender_pose_ticks
                    == ((anim_frame *)((uint8 *)defender_sheet
                                       + defender_sheet->frame_offsets[defender_pose]))->hold_count) {
                    defender_pose_ticks = 0;
                    if (++defender_pose == defender_sheet->frame_count) {
                        defender_pose = 0;
                    }
                }
                if (shake_step != 0) {
                    shake_step--;
                }
                defender_palette_op = RLE_PALETTE_OP_PASSTHROUGH;
                fd2_wait_n_bios_ticks(1);
            }

            if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 1
                && hits_shown == hit_pose_count) {
                return 1;
            }
        }

        if (defender_hp == 0) {
            strikes_left = 0;
        }
        if (strikes_left != 0 && attacker_sheet->lead_in_scene == 1) {
            memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
            /* "!= TEAM_ENEMY" first: the original jumps to the TEAM_ENEMY
             * block (0x29B8D-0x29B93) */
            if (attacker->team != TEAM_ENEMY) {
                fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, backdrop, SCREEN_PITCH,
                                   SCREEN_WIDTH, SCREEN_HEIGHT);
                fd2_blit_indexed_sprite((uint32)defender_sheet, 0, workspace, COMPOSITE_AREA_PITCH,
                                        RLE_PALETTE_OP_PASSTHROUGH);
                fd2_animate_bg_scroll_left_transition(
                    attacker_idx, (uint32)attacker_sheet, platform, backdrop, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
            } else {
                fd2_blit_rectangle(workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, backdrop,
                                   SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                fd2_blit_indexed_sprite((uint32)defender_sheet, 0, workspace + SCREEN_WIDTH,
                                        COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                fd2_animate_bg_scroll_right_transition(
                    attacker_idx, (uint32)attacker_sheet, backdrop, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
            }
        }
    }
    return defender_hp;
}

/* ----------------------------------------------------------------
 * fd2_play_figani_animation_loop @ 0x2B659
 *
 * Plays the caster's pose sheet once, pose by pose, over a background
 * buffer, with a second sheet (the "target" sheet) looping beside it: the
 * cast or special-attack part of a spell cinematic. Each pose stays on
 * screen for anim_frame.hold_count sub-frames of one BIOS tick each.
 *
 * Args (cdecl, 8x on stack; void return, the caller pops them):
 *   caster_idx    -- runtime_char index of the caster: its team picks the
 *                    draw order, and it is passed to fd2_deduct_caster_mp
 *                    and fd2_flash_char_hit_sprite
 *   spell_id      -- spell id (enum spell_id); selects the tint ramp, the
 *                    pose SFX, the tinted backdrop and platform, and
 *                    whether the target sheet is drawn, and indexes the
 *                    palette flash tables
 *   caster_figani -- FIGANI.DAT pose sheet of the caster. The pose loop runs
 *                    over frames 0 .. first_part_frame_count - 1 (+2), not
 *                    frame_count (+0).
 *   target_figani -- second FIGANI.DAT pose sheet, cycled over all its
 *                    frame_count (+0) frames independently of the caster
 *                    loop. fd2_execute_special_attack_skill (0x27AFE) and
 *                    fd2_play_spell_cast_sequence (0x2AB30) pass the idle
 *                    pose sheet of the first target; fd2_execute_summon_spell_cast
 *                    passes the caster's attack pose sheet, the same sheet as
 *                    caster_figani (0x2817F-0x28180).
 *   workspace     -- linear address of the 320-wide composite buffer
 *   dst_buf       -- linear address of the 320-wide background buffer
 *   bg_layer_a    -- BG.DAT backdrop RLE image, drawn at (0, 0x32)
 *   platform      -- TAI.DAT RLE image of the terrain platform under the unit on
 *                    the right side of the screen, drawn at (0xA4, 0x9D) after
 *                    the backdrop
 *
 * Tint ramp of the backdrop and the platform: PALETTE_REMAP_WHITE_RAMP for
 * SPELL_HOLY_BOLT, SPELL_SERAPH and SPELL_SYLPH; PALETTE_REMAP_BLUE_RAMP for
 * any other spell id above SPELL_SKYFIRE (signed); PALETTE_REMAP_RED_RAMP
 * for spell ids 0 .. SPELL_SKYFIRE. The original also tests spell_id ==
 * SPELL_DARK_WRAITH for the blue ramp (0x2B6AE), but only after the signed
 * test spell_id > SPELL_SKYFIRE has failed, so that test never succeeds.
 *
 * For each caster pose:
 *   1. For SPELL_DRAGON_BREAKER and the sword skills SPELL_BLEAK_RADIANCE_SLASH
 *      .. SPELL_SONIC_BLADE, a non-zero anim_frame.sfx_index starts that SFX
 *      of the FIGANI SFX bank (data_fd2_audio_figani_sfx_bank_buf_ptr).
 *   2. On an ANIM_FRAME_KIND_IMPACT pose: deduct the caster's MP, flash the
 *      caster's hit sprite into dst_buf, and for attack spells (below
 *      SPELL_STONE_BREAK) and summons (SPELL_SERAPH and up) start a 6
 *      sub-frame palette flash, RLE-blit the backdrop and the platform into
 *      dst_buf through the first table of the tint ramp, and start SFX 0 of
 *      the summon SFX bank (data_fd2_audio_summon_spell_sfx_bank_buf_ptr).
 *   3. For each of the pose's hold_count sub-frames (none when it is 0):
 *      copy dst_buf into workspace; draw the target sheet's current pose
 *      (only for attack spells and SPELL_BLEAK_RADIANCE_SLASH) and the
 *      caster pose, the target first when the caster is TEAM_ENEMY and
 *      the caster first otherwise; copy workspace to the screen; while the
 *      palette flash lasts, set palette entry 0 to the spell's flash colour
 *      for 30 ms and back to black; advance the target sheet's pose after
 *      its hold_count sub-frames, wrapping after the last frame; wait one
 *      BIOS tick.
 *
 * Callers: fd2_execute_special_attack_skill (0x276EC),
 *   fd2_execute_summon_spell_cast (0x27FC9),
 *   fd2_play_spell_cast_sequence (0x2A6BD).
 * ---------------------------------------------------------------- */
void fd2_play_figani_animation_loop(uint32 caster_idx, uint32 spell_id,
                                    anim_sheet *caster_figani, anim_sheet *target_figani,
                                    uint32 workspace, uint32 dst_buf,
                                    uint32 bg_layer_a, uint32 platform)
{
    uint32 remap_table;
    uint32 remap_idx;
    runtime_char *caster;
    anim_frame *pose_entry;
    uint32 pose_iter;
    uint32 palette_write_countdown;
    uint8  target_pose_idx;
    uint8  subframe_in_target;
    uint32 subframe_iter;

    subframe_in_target = 0;
    target_pose_idx = 0;
    palette_write_countdown = 0;
    remap_idx = PALETTE_REMAP_RED_RAMP;
    if ((spell_id == SPELL_HOLY_BOLT) || (spell_id == SPELL_SERAPH) || (spell_id == SPELL_SYLPH)) {
        remap_idx = PALETTE_REMAP_WHITE_RAMP;
    } else if (((int32)spell_id > (int)SPELL_SKYFIRE)
               || (spell_id == SPELL_DARK_WRAITH)) { /* never true here: 0x2B6AE */
        remap_idx = PALETTE_REMAP_BLUE_RAMP;
    }
    /* integer sum: with &array[caster_idx] the compiler swaps EAX and EDX in the
     * frame_count test of the target pose (0x2B902-0x2B90A) */
    caster = (runtime_char *)((uint32)data_fd2_battle_runtime_char_array_ptr
                              + caster_idx * sizeof(runtime_char));

    for (pose_iter = 0; (int32)pose_iter < (int32)caster_figani->first_part_frame_count;
         pose_iter++) {
        pose_entry = (anim_frame *)((uint8 *)caster_figani
                                    + caster_figani->frame_offsets[pose_iter]);

        if (((spell_id == SPELL_DRAGON_BREAKER)
             || (((int32)spell_id > (int)SPELL_PARALYZE)
                 && ((int32)spell_id < (int)SPELL_UNUSED_1F)))
            && pose_entry->sfx_index) { /* CMP byte ptr [EAX+0x5],0x0: 0x2B71D */
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr,
                                     pose_entry->sfx_index, 1);
        }

        if (pose_entry->kind == ANIM_FRAME_KIND_IMPACT) {
            fd2_deduct_caster_mp(caster_idx, spell_id);
            fd2_flash_char_hit_sprite(dst_buf, caster_idx);
            if (((int32)spell_id < (int)SPELL_STONE_BREAK)
                || ((int32)spell_id >= (int)SPELL_SERAPH)) {
                palette_write_countdown = 6;
                /* entry remap_idx of the offset table at +6, relative to the
                 * buffer start; the start is added last (0x2B778-0x2B786) */
                remap_table = *(int32 *)(data_fd2_tile_anim_table_base + 6 + remap_idx * 4)
                              + data_fd2_tile_anim_table_base;
                fd2_rle_blit_with_palette_remap((uint16 *)bg_layer_a, 0, 0x32,
                                                (int32)dst_buf, SCREEN_PITCH, (int32)remap_table);
                fd2_rle_blit_with_palette_remap((uint16 *)platform, 0xA4, 0x9D,
                                                (int32)dst_buf, SCREEN_PITCH, (int32)remap_table);
                fd2_play_sfx_with_handle((uint32)data_fd2_audio_summon_spell_sfx_bank_buf_ptr,
                                         0, 1);
            }
        }

        for (subframe_iter = 0; (int32)subframe_iter < (int32)pose_entry->hold_count;
             subframe_iter++) {
            fd2_blit_rectangle(workspace, SCREEN_PITCH, dst_buf, SCREEN_PITCH, SCREEN_WIDTH,
                               SCREEN_HEIGHT);
            /* written as "!= TEAM_ENEMY" first so that the blocks are laid out
             * as in the original: the TEAM_ENEMY block is the one jumped to
             * (0x2B957-0x2B959) */
            if (caster->team != TEAM_ENEMY) {
                fd2_blit_indexed_sprite((uint32)caster_figani, pose_iter, workspace,
                                        SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                if (((int32)spell_id < (int)SPELL_STONE_BREAK)
                    || (spell_id == SPELL_BLEAK_RADIANCE_SLASH)) {
                    fd2_blit_indexed_sprite((uint32)target_figani, target_pose_idx, workspace,
                                            SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                }
            } else {
                if (((int32)spell_id < (int)SPELL_STONE_BREAK)
                    || (spell_id == SPELL_BLEAK_RADIANCE_SLASH)) {
                    fd2_blit_indexed_sprite((uint32)target_figani, target_pose_idx, workspace,
                                            SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                }
                fd2_blit_indexed_sprite((uint32)caster_figani, pose_iter, workspace,
                                        SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            }
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace, SCREEN_PITCH, SCREEN_WIDTH,
                               SCREEN_HEIGHT);

            if (palette_write_countdown != 0) {
                /* palette entry 0 */
                outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                outp(VGA_DAC_DATA_PORT, data_fd2_animation_spell_palette_flash_r_table[spell_id]);
                outp(VGA_DAC_DATA_PORT, data_fd2_animation_spell_palette_flash_g_table[spell_id]);
                outp(VGA_DAC_DATA_PORT, data_fd2_animation_spell_palette_flash_b_table[spell_id]);
                delay(30);
                outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                outp(VGA_DAC_DATA_PORT, 0);
                outp(VGA_DAC_DATA_PORT, 0);
                outp(VGA_DAC_DATA_PORT, 0);
                palette_write_countdown--;
            }

            /* the increment inside the test: the original reads hold_count
             * before it increments the counter (0x2B8DE-0x2B8F5) */
            if (++subframe_in_target
                == ((anim_frame *)((uint8 *)target_figani
                                   + target_figani->frame_offsets[target_pose_idx]))->hold_count) {
                subframe_in_target = 0;
                if (++target_pose_idx == target_figani->frame_count) {
                    target_pose_idx = 0;
                }
            }
            fd2_wait_n_bios_ticks(1);
        }
    }
}

/* FIGANI pose-loop hold counter @ 0x540FC: number of
 * fd2_step_figani_pose_animation calls the current pose has been drawn.
 * Accessed only as a byte, read zero-extended. */
uint8 data_fd2_graphics_figani_pose_anim_subframe_idx;

/* FIGANI pose-loop pose counter @ 0x540FD: frame index of the current pose
 * in the sheet passed to fd2_step_figani_pose_animation (0 ..
 * anim_sheet.frame_count - 1). Accessed only as a byte, read zero-extended. */
uint8 data_fd2_graphics_figani_pose_anim_pose_idx;

/* ----------------------------------------------------------------
 * fd2_step_figani_pose_animation @ 0x2B9A1  (3 callers, 13 call sites
 * 0x27BE2 .. 0x2C82F)
 *
 * One step of a looping FIGANI pose animation. Each call draws the current
 * pose of pose_sheet into dst_buf and counts the call against the pose's
 * anim_frame.hold_count; once the pose has been drawn hold_count times the
 * next pose is selected, and after the last pose (anim_sheet.frame_count)
 * the loop starts again at pose 0. The pose and hold counters are the two
 * module globals above, so they are shared by every sheet the callers pass.
 *
 * palette_op == FIGANI_POSE_ANIM_REWIND (0) draws nothing and only resets
 * both counters to the start of the loop; the callers do this before each
 * cinematic phase. Any other value is passed unchanged to
 * fd2_blit_indexed_sprite (enum rle_palette_op: RLE_PALETTE_OP_PASSTHROUGH,
 * or an encoded tint / silhouette operation), so a silhouette in colour 0
 * cannot be drawn through this function.
 *
 * Both counters are incremented before their compare, zero-extended to int
 * (0x2B9ED, 0x2BA05): a hold_count of 0 or 1 shows the pose for one call.
 *
 * Args (cdecl, 4x on stack; void return, the caller pops them):
 *   pose_sheet -- FIGANI.DAT pose sheet
 *   palette_op -- FIGANI_POSE_ANIM_REWIND or the blit's palette operation
 *   dst_buf    -- linear address the pose position is relative to
 *   dst_stride -- destination row pitch in bytes
 *
 * Callers: fd2_execute_special_attack_skill (0x27BE2, 0x27DEB),
 *   fd2_play_spell_cast_sequence (0x2AC42, 0x2AC6E, 0x2AE60, 0x2AF6D,
 *   0x2B0D5, 0x2B196, 0x2B3CA, 0x2B4A3),
 *   fd2_play_final_chapter_30_ending (0x2C686, 0x2C6BF, 0x2C82F).
 * ---------------------------------------------------------------- */
void fd2_step_figani_pose_animation(anim_sheet *pose_sheet, uint32 palette_op,
                                    uint32 dst_buf, int32 dst_stride)
{
    if (palette_op == FIGANI_POSE_ANIM_REWIND) {
        data_fd2_graphics_figani_pose_anim_subframe_idx = 0;
        data_fd2_graphics_figani_pose_anim_pose_idx = 0;
    } else {
        fd2_blit_indexed_sprite((uint32)pose_sheet,
                                data_fd2_graphics_figani_pose_anim_pose_idx,
                                dst_buf, dst_stride, palette_op);
        /* The pose is pose_sheet + pose_sheet->frame_offsets[pose_idx]. Written
           as byte arithmetic: indexing frame_offsets gives the same instructions
           with other registers in the frame_count test below, where the original
           reads pose_idx into EDX and frame_count into EAX (0x2BA0B-0x2BA15). */
        if (++data_fd2_graphics_figani_pose_anim_subframe_idx >=
            ((anim_frame *)((uint8 *)pose_sheet
                + *(int32 *)((uint8 *)pose_sheet
                             + data_fd2_graphics_figani_pose_anim_pose_idx * (int)sizeof(int32)
                             + offsetof(anim_sheet, frame_offsets))))->hold_count) {
            data_fd2_graphics_figani_pose_anim_subframe_idx = 0;
            if (++data_fd2_graphics_figani_pose_anim_pose_idx >= pose_sheet->frame_count) {
                data_fd2_graphics_figani_pose_anim_pose_idx = 0;
            }
        }
    }
}

/* ----------------------------------------------------------------
 * fd2_animate_spell_hit_cinematic @ 0x2BA22  (1 caller)
 *
 * Hand-over between two targets of a basic spell: a 9-frame close-up in
 * which the current target's idle pose slides away by 0x23 bytes per frame
 * (frames 1..4) and the next target's idle pose slides back to the start
 * (frames 4..0), with the caster's last cast pose and the spell's effect
 * layers drawn on every frame. fd2_play_spell_cast_sequence calls it after
 * the hit frames of every target except the last one.
 *
 * Each frame:
 *   1. copies the 320x200 background (backbuf, pitch SCREEN_PITCH) into the
 *      composite area at the view origin (row 29, column SCREEN_WIDTH of
 *      the area). For SPELL_DIVINE_THUNDER and SPELL_SKYFIRE the copy
 *      alternates between view and one row higher (a vertical jitter); the
 *      toggle is not reset between the two loops;
 *   2. lets the spell's handler in
 *      data_fd2_battle_spell_cast_cinematic_phase_handler_table draw its
 *      CAST_PHASE_HIT_BACK layer (its return value is not read);
 *   3. draws the last frame of cast_pose_sheet at the view origin;
 *   4. draws frame 0 of the sliding idle sheet at view origin + frame * 0x23 * dir
 *      bytes, where dir is +1 for a TEAM_ENEMY caster and -1 otherwise;
 *   5. lets the handler draw its CAST_PHASE_HIT_FRONT layer (return value
 *      not read either);
 *   6. copies the 320x200 view to the VGA screen and waits one BIOS tick.
 *
 * Args (cdecl, 8x on stack; void return, the caller pops them):
 *   caster_idx             -- index of the caster in the runtime_char array;
 *                             also the handler's 1st argument
 *   spell_effect_sheet     -- FDOTHER.DAT effect sprite sheet of the spell,
 *                             only passed to the handler
 *   cast_pose_sheet        -- the caster's FIGANI.DAT cast pose sheet
 *   target_idle_sheet      -- FIGANI.DAT idle pose sheet of the current
 *                             target, slid in the first loop
 *   view                   -- base of the COMPOSITE_AREA_PITCH composite area;
 *                             moved to the view origin on entry
 *   backbuf                -- 320x200 background buffer
 *   next_target_idle_sheet -- FIGANI.DAT idle pose sheet of the next
 *                             target, slid in the second loop
 *   spell_id               -- the cast spell (0x00..0x09), index of the
 *                             handler table
 *
 * The two loops leave through the epilogue of
 * fd2_play_class_promotion_cinematic (0x2BC31 -> 0x2A5C8), which matches
 * this function's prologue.
 *
 * Caller: fd2_play_spell_cast_sequence (0x2B059).
 * ---------------------------------------------------------------- */
void fd2_animate_spell_hit_cinematic(uint32 caster_idx, uint32 spell_effect_sheet,
                                     anim_sheet *cast_pose_sheet,
                                     anim_sheet *target_idle_sheet,
                                     uint32 view, uint32 backbuf,
                                     anim_sheet *next_target_idle_sheet,
                                     uint32 /* enum spell_id */ spell_id)
{
    int    last_pose_idx;
    int    slide_dir;
    uint8  jitter_row;
    int    frame;

    slide_dir = -1;
    jitter_row = 0;
    /* The original moves the argument itself to the view origin
     * (0x2BA33, 0x2BA4F). */
    view += PIXEL_ADDR(0, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, 29);
    last_pose_idx = cast_pose_sheet->frame_count - 1;
    if (data_fd2_battle_runtime_char_array_ptr[caster_idx].team == TEAM_ENEMY) {
        slide_dir = 1;
    }

    /* The current target slides away: frames 1..4. */
    for (frame = 1; frame < 5; frame++) {
        /* Plain copy first, jitter second, as in the original
         * (0x2BB27-0x2BB57, 0x2BC37-0x2BC67). */
        if (spell_id != SPELL_DIVINE_THUNDER && spell_id != SPELL_SKYFIRE) {
            fd2_blit_rectangle(view, COMPOSITE_AREA_PITCH, backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        } else {
            jitter_row = (uint8)(jitter_row ^ 1);
            fd2_blit_rectangle(view - (uint32)jitter_row * COMPOSITE_AREA_PITCH, COMPOSITE_AREA_PITCH,
                               backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, spell_effect_sheet, view, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_BACK);
        fd2_blit_indexed_sprite((uint32)cast_pose_sheet, (uint32)last_pose_idx,
                                view, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)target_idle_sheet, 0,
                                frame * 0x23 * slide_dir + (int)view,
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, spell_effect_sheet, view, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, view, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }

    /* The next target slides back: frames 4..0. */
    for (frame = 4; frame >= 0; frame--) {
        if (spell_id != SPELL_DIVINE_THUNDER && spell_id != SPELL_SKYFIRE) {
            fd2_blit_rectangle(view, COMPOSITE_AREA_PITCH, backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        } else {
            jitter_row = (uint8)(jitter_row ^ 1);
            fd2_blit_rectangle(view - (uint32)jitter_row * COMPOSITE_AREA_PITCH, COMPOSITE_AREA_PITCH,
                               backbuf, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        }
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, spell_effect_sheet, view, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_BACK);
        fd2_blit_indexed_sprite((uint32)cast_pose_sheet, (uint32)last_pose_idx,
                                view, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite((uint32)next_target_idle_sheet, 0,
                                frame * 0x23 * slide_dir + (int)view,
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        data_fd2_battle_spell_cast_cinematic_phase_handler_table[spell_id](
            caster_idx, spell_effect_sheet, view, COMPOSITE_AREA_PITCH, CAST_PHASE_HIT_FRONT);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, view, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(1);
    }
}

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
 *   fd2_execute_combat_hit_cinematic (passed to the bg zoom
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
 *   bg zoom transitions). Accessed as a full 32-bit pointer at every site;
 *   zero-initialized at rest (.bss), populated only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_battle_special_cinematic_bg_layers[3] @ 0x5410B/0F/13
 *   Three heap pointers to the parallax background sub-layers (layer 0 @
 *   0x5410B, 1 @ 0x5410F, 2 @ 0x54113) of the special-attack / class-promotion
 *   full-screen cinematics. The BG zoom/scroll readers index them as a
 *   uint32[3] (e.g. bg_layers[frame % 3]); a real array is used so C
 *   guarantees the ascending adjacency the indexing relies on. Separate
 *   scalars do NOT guarantee it -- their order in _BSS is the compiler's
 *   choice (WCC386 does not keep the definition order), and another order
 *   feeds garbage pointers to the RLE blitter (the special-attack cinematic
 *   crash).
 *   Writers/readers: fd2_play_full_combat_cinematic here and
 *   fd2_execute_special_attack_skill (spellcin.c), plus
 *   fd2_play_class_promotion_cinematic and the two BG zoom transitions (anispell.c)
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
 *   fd2_execute_special_attack_skill (special-attack cinematic). Every
 *   writer assigns it the return of fd2_load_figani_sfx_bank(figani_buf)
 *   before any read, passes it by value to fd2_play_sfx_with_handle(bank,
 *   sfx_id, 1) on per-pose SFX hooks, then on cleanup calls
 *   fd2_play_sfx_with_handle(bank, -1, 1) to stop all SFX and frees it
 *   when non-NULL. Accessed as a full 32-bit pointer (MOV dword) at every
 *   site, never indexed locally; zero-initialized at rest (.bss),
 *   populated only at runtime.
 * ---------------------------------------------------------------- */
uint8 *data_fd2_audio_figani_sfx_bank_buf_ptr;

/* ----------------------------------------------------------------
 * data_fd2_audio_figani_sfx_bank_defender_buf_ptr @ 0x5411B
 *   Defender-side counterpart of data_fd2_audio_figani_sfx_bank_buf_ptr
 *   (0x54117): the SFX handle bank loaded for the DEFENDER's FIGANI
 *   animation stream so the counter-attack pose can play its own sound
 *   effects. Sole owner/writer: fd2_play_full_combat_cinematic here. The
 *   assignment (return of fd2_load_figani_sfx_bank(def_anim_figani)) runs
 *   only on the non-scripted path; the value is then passed by value to
 *   fd2_execute_combat_hit_cinematic for the swapped-role counter
 *   cinematic on BOTH the normal-counter and the scripted forced-counter
 *   paths (in scripted mode it was never assigned, so it passes NULL,
 *   which the muted scripted-mode audio path ignores). On cleanup it is
 *   freed when non-NULL. Accessed as a full 32-bit pointer (MOV dword) at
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
 * Plays the FIGANI character intro animation (full-screen pose with
 * name banner) for the runtime char given by char_idx. The sole live
 * trigger is the long-range branch of fd2_execute_ai_item_use: it is
 * the caster's spotlight pose shown just before a long-range item/spell
 * strike (char_idx is the caster).
 *
 * Setup: free large_game_state_buffer + data_fd2_battle_scene_tile_gfx_ptr, allocate
 * a 64000-byte mode-13h framebuffer scratch (dst) and a 0x1F400 work
 * buffer (ptr), memset dst, read the tile attribute under the char's
 * grid position, then load four resources via fd2_load_dat_resource:
 *   TAI.DAT[3]                       -> ptr_00   (name-banner sprite)
 *   FIGANI.DAT[portrait_id*3]        -> ptr_01   (silhouette sprite)
 *   FIGANI.DAT[portrait_id*3 + 1]    -> figani_buf (animation stream)
 *   BG.DAT[tile_attr_byte]           -> spotlight bg buf (terrain backdrop)
 * and the FIGANI SFX bank.
 *
 * Reveal: fade to black, flash the silhouette on the backdrop, RLE-blit
 * the terrain, then zoom the pose in via fd2_play_char_intro_zoom_anim.
 *
 * Per-frame loop (figani_buf[0] frames): for each frame, read the
 * per-frame metadata entry at figani_buf + *(int*)(figani_buf+8+i*4);
 * if metadata[+5] != 0 trigger its SFX, restore the backdrop into the
 * work buffer, composite the frame, push the work buffer to VGA, then
 * hold for metadata[+6] BIOS ticks.
 *
 * Cleanup: free all scratch buffers + the loaded resources, reallocate
 * large_game_state_buffer (0x25680) and reload data_fd2_battle_scene_tile_gfx_ptr
 * from FDSHAP.DAT, settle 6 ticks, fade to black, clear VGA, recomposite
 * the battle frame, stop all FIGANI SFX, free the SFX bank, fade in.
 *
 * Sole caller: fd2_execute_ai_item_use @ 0x15055.
 * ---------------------------------------------------------------- */
void fd2_play_figani_char_intro_animation(uint32 char_idx)
{
    void *dst;
    void *ptr;
    uint32 ptr_00;
    uint32 ptr_01;
    uint32 figani_buf;
    runtime_char *rt_char;
    uint8 portrait_id;
    uint8 tile_attr[8];     /* fd2_read_tile_attribute_at_pos fills +0..+7;
                             * +6 (attr-flags byte 2) is the BG.DAT index */
    uint32 frame_iter;
    uint32 frame_entry;

    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr = 0;
    rt_char = &data_fd2_battle_runtime_char_array_ptr[char_idx];
    portrait_id = rt_char->form_id;
    free((void *)data_fd2_graphics_work_area_ptr);
    free((void *)data_fd2_battle_scene_tile_gfx_ptr);
    data_fd2_battle_scene_tile_gfx_ptr = 0;
    dst = malloc(SCREEN_SIZE);
    ptr = malloc(COMPOSITE_AREA_SIZE);
    memset(dst, 0, SCREEN_SIZE);
    fd2_read_tile_attribute_at_pos(rt_char->pos_x, rt_char->pos_y,
                                   (tile_info *)tile_attr);
    ptr_00 = fd2_load_dat_resource(
                 (uint32)data_fd2_string_resource_filename_tai_dat, 0, TAI_EMPTY);
    ptr_01 = fd2_load_dat_resource(
                 (uint32)data_fd2_string_resource_filename_figani_dat, 0,
                 (uint32)portrait_id * FIGANI_SHEETS_PER_FORM);
    figani_buf = fd2_load_dat_resource(
                 (uint32)data_fd2_string_resource_filename_figani_dat, 0,
                 (uint32)portrait_id * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    fd2_play_palette_fade_to_black();
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
        (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_bg_dat,
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            tile_attr[6]));
    fd2_flash_char_hit_sprite((uint32)dst, char_idx);
    fd2_rle_blit_sprite((uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
                        0, 0x32, (uint32)dst, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    data_fd2_audio_figani_sfx_bank_buf_ptr = fd2_load_figani_sfx_bank((anim_sheet *)figani_buf);
    fd2_play_char_intro_zoom_anim(char_idx, 1, ptr_01, ptr_01, (uint32)ptr,
                                  (uint32)dst, ptr_00);
    for (frame_iter = 0;
         (int32)frame_iter < (int32)(uint32) * (uint8 *)figani_buf;
         frame_iter = frame_iter + 1) {
        frame_entry =
            *(uint32 *)(figani_buf + 8 + frame_iter * 4) + figani_buf;
        if (*(uint8 *)(frame_entry + 5) != 0) {
            fd2_play_sfx_with_handle((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr,
                                     *(uint8 *)(frame_entry + 5), 1);
        }
        fd2_blit_rectangle((uint32)ptr, SCREEN_PITCH, (uint32)dst, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite(figani_buf, frame_iter, (uint32)ptr, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)ptr, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_wait_n_bios_ticks(*(uint8 *)(frame_entry + 6));
    }
    free(dst);
    free(ptr);
    free((void *)ptr_01);
    free((void *)figani_buf);
    free((void *)(uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
    free((void *)ptr_00);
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
    if ((uint32)data_fd2_audio_figani_sfx_bank_buf_ptr != 0) {
        free((void *)(uint32)data_fd2_audio_figani_sfx_bank_buf_ptr);
    }
    fd2_play_palette_fade_in();
}

/* ----------------------------------------------------------------
 * fd2_play_full_combat_cinematic @ 0x28A6C  (4 callers)
 *
 * FULL COMBAT CINEMATIC — the dramatic 1-on-1 attack/counter close-up
 * shown for major hits (boss attacks / climactic moments / scripted
 * event set pieces).
 *
 * Callers:
 *   fd2_execute_ai_physical_attack          @ 0x1548E  (AI physical hit, gate open)
 *   fd2_player_inline_action_menu_dispatch  @ 0x18D8C  (player attack)
 *   fd2_chapter_event_handler ch25 1st-time @ 0x353DA  (scripted event)
 *   fd2_play_game_ending_cinematic          @ 0x2BCE5  (ending epilogue)
 *
 * Setup: when not in scripted mode (data_..._scripted_cinematic_mode == 0)
 * free the three big in-game caches, then allocate a 64000-byte mode-13h
 * framebuffer scratch (dst) and a 0x1F400 composite work buffer.
 *
 * Pick the "spotlight" char (the enemy-side combatant) and the "terrain"
 * char (the other one): if the attacker is enemy-team (team==0) the
 * attacker is spotlight, else the defender is -- so the spotlight always
 * resolves to the enemy unit. For each, derive a terrain
 * background byte: normally the tile attribute under the char's grid pos,
 * but for chars that are JOB_DRAGON_KNIGHT, RACE_DRAGONKIN or RACE_DEMON
 * and whose form_id is not CHAR_DAKSE, whose under-foot tile is wrong,
 * use the per-chapter override
 * byte data_fd2_chapter_combat_cinematic_mode_per_chapter[chapter] when
 * that byte is non-zero.
 *
 * In scripted mode the spotlight terrain is forced to the scripted-mode
 * value, and the name-banner index is forced to 3 for the climactic
 * portraits (attacker CHAR_SAINT_KOLAS / CHAR_ARES_DRAGON_KNIGHT or defender CHAR_LORNA_DRAGON_KNIGHT).
 *
 * Resource loads: name-banner from TAI.DAT, attacker/defender FIGANI
 * silhouettes + animation streams from FIGANI.DAT, terrain backdrop(s)
 * from BG.DAT. The defender's animation FIGANI (att_anim_figani) carries
 * a split-screen flag in byte +1: when non-zero a 3-layer split
 * background (BG.DAT[0/1/2]) is built and the spotlight/split buffers
 * swapped for an enemy-team attacker.
 *
 * Sequence: fade to black, flash the attacker silhouette, check counter
 * eligibility (loads the defender's counter-blow FIGANI if eligible),
 * zoom the pose in, run the attacker hit cinematic; if it landed and the
 * defender can counter (and not scripted) run the swapped counter
 * cinematic; in scripted mode latch the flag to 1 and run the counter
 * cinematic for the guided sequence.
 *
 * Cleanup: free all scratch + loaded resources; when not scripted,
 * reallocate the large game-state buffer, reload the battle-scene
 * snapshot from FDSHAP.DAT, restore the portrait cache, settle 6 ticks,
 * fade to black, clear VGA, recomposite the battle frame, stop the FIGANI
 * SFX, free the SFX banks, fade in.
 *
 * void __cdecl (2 stack params). EBX/ESI/EDI/EBP are callee-saved; the
 * __CHK(0x64) stack-probe prologue is compiler-injected.
 * ---------------------------------------------------------------- */
void fd2_play_full_combat_cinematic(uint32 attacker_idx, uint32 defender_idx)
{
    void *dst;
    void *workbuf;
    runtime_char *p_attacker;
    runtime_char *p_defender;
    runtime_char *p_spotlight;
    runtime_char *p_terrain;
    uint32 attacker_portrait;
    uint32 defender_portrait;
    uint32 spotlight_terrain;
    uint32 defender_terrain;
    uint32 banner_term;
    uint32 banner_idx;
    uint32 split_screen_flag;
    uint32 banner_rle;
    uint32 def_silhouette;
    uint32 att_silhouette;
    uint32 att_anim_figani;
    uint32 def_anim_figani;
    uint8  tile_attr[8];

    def_anim_figani = 0;
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr = 0;
    p_attacker = &data_fd2_battle_runtime_char_array_ptr[attacker_idx];
    p_defender = &data_fd2_battle_runtime_char_array_ptr[defender_idx];
    defender_portrait = p_defender->form_id;
    attacker_portrait = p_attacker->form_id;
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        free((void *)data_fd2_portrait_sprite_cache);
        free((void *)data_fd2_graphics_work_area_ptr);
        free((void *)data_fd2_battle_scene_tile_gfx_ptr);
        data_fd2_battle_scene_tile_gfx_ptr = 0;
    }
    dst = malloc(SCREEN_SIZE);
    workbuf = malloc(COMPOSITE_AREA_SIZE);
    memset(dst, 0, SCREEN_SIZE);

    p_spotlight = p_defender;
    p_terrain = p_attacker;
    if (p_attacker->team == 0) {
        p_spotlight = p_attacker;
        p_terrain = p_defender;
    }

    /* spotlight terrain: keep per-chapter override only for immune classes
     * with a non-zero override byte and portrait != 0x1C, else read tile */
    spotlight_terrain =
        data_fd2_chapter_combat_cinematic_mode_per_chapter
            [data_fd2_chapter_current_chapter_id];
    if ((((p_spotlight->job_id != JOB_DRAGON_KNIGHT) && (p_spotlight->race_id != RACE_DRAGONKIN)) &&
         (p_spotlight->race_id != RACE_DEMON)) ||
        ((spotlight_terrain == 0) || (p_spotlight->form_id == CHAR_DAKSE))) {
        fd2_read_tile_attribute_at_pos(p_spotlight->pos_x, p_spotlight->pos_y,
                                       (tile_info *)tile_attr);
        spotlight_terrain = tile_attr[6];
    }

    /* terrain char's backdrop byte: always read the tile first, then apply
     * the same immune-class override rule.
     *
     * The binary keeps TWO distinct values here (EAX vs the [ESP+8] slot):
     *   banner_term     (EAX)     -> non-scripted TAI.DAT name-banner index
     *   defender_terrain ([ESP+8]) -> BG.DAT split-bg index (split path below)
     * Both start equal to the per-chapter override byte and stay in lockstep
     * EXCEPT the immune + override==0 sub-case: there EAX (banner_term) is left
     * holding override(0) while [ESP+8] (defender_terrain) is reloaded to the
     * under-foot tile attribute. Tracking them separately preserves that split. */
    fd2_read_tile_attribute_at_pos(p_terrain->pos_x, p_terrain->pos_y,
                                   (tile_info *)tile_attr);
    banner_term =
        data_fd2_chapter_combat_cinematic_mode_per_chapter
            [data_fd2_chapter_current_chapter_id];
    defender_terrain = banner_term;
    if ((((p_terrain->job_id == JOB_DRAGON_KNIGHT) || (p_terrain->race_id == RACE_DRAGONKIN)) ||
         (p_terrain->race_id == RACE_DEMON)) &&
        (p_terrain->form_id != CHAR_DAKSE)) {
        if (defender_terrain == 0) {
            defender_terrain = tile_attr[6];
            /* banner_term stays = override(0) here (EAX not reloaded) */
        }
    } else {
        banner_term = tile_attr[6];
        defender_terrain = tile_attr[6];
    }

    /* scripted mode forces the spotlight terrain and (for the climactic
     * portraits) the banner index */
    banner_idx = banner_term;
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
        spotlight_terrain = data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;
        banner_idx = data_fd2_battle_scripted_cinematic_mode_or_terrain_idx;
        if (((attacker_portrait == CHAR_SAINT_KOLAS) || (attacker_portrait == CHAR_ARES_DRAGON_KNIGHT)) ||
            (defender_portrait == CHAR_LORNA_DRAGON_KNIGHT)) {
            banner_idx = TAI_EMPTY;
        }
    }

    banner_rle = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_tai_dat, 0, banner_idx);
    def_silhouette = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        defender_portrait * FIGANI_SHEETS_PER_FORM);
    att_silhouette = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        attacker_portrait * FIGANI_SHEETS_PER_FORM);
    att_anim_figani = fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_figani_dat, 0,
        attacker_portrait * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    split_screen_flag = *(uint8 *)(att_anim_figani + 1);
    fd2_play_palette_fade_to_black();
    data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
        (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_bg_dat,
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            spotlight_terrain));
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        fd2_flash_char_hit_sprite((uint32)dst, attacker_idx);
    }
    if ((fd2_check_can_counter_attack(attacker_idx, defender_idx) == 1) ||
        (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0)) {
        def_anim_figani = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_figani_dat, 0,
            defender_portrait * FIGANI_SHEETS_PER_FORM + FIGANI_SHEET_ATTACK);
    }

    if (split_screen_flag == 0) {
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr,
            0, 0x32, (uint32)dst, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
            fd2_flash_char_hit_sprite((uint32)dst, defender_idx);
        }
    } else {
        uint32 swap_tmp;

        data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr = 0;
        data_fd2_battle_special_cinematic_bg_layers[0] = 0;
        data_fd2_battle_special_cinematic_bg_layers[1] = 0;
        data_fd2_battle_special_cinematic_bg_layers[2] = 0;
        data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr =
            (uint8 *)(fd2_load_dat_resource(
                (uint32)data_fd2_string_resource_filename_bg_dat, 0,
                defender_terrain));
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
        swap_tmp = (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr;
        if (p_attacker->team == 0) {
            data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr =
                (uint8 *)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr;
            data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr = (uint8 *)(swap_tmp);
        }
        fd2_rle_blit_sprite(
            (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr,
            0, 0x32, (uint32)dst, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
    }

    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
        data_fd2_audio_figani_sfx_bank_buf_ptr =
            fd2_load_figani_sfx_bank((anim_sheet *)att_anim_figani);
        data_fd2_audio_figani_sfx_bank_defender_buf_ptr =
            fd2_load_figani_sfx_bank((anim_sheet *)def_anim_figani);
    }
    fd2_play_char_intro_zoom_anim(attacker_idx, split_screen_flag, att_silhouette,
                                  def_silhouette, (uint32)workbuf, (uint32)dst,
                                  banner_rle);
    if (fd2_execute_combat_hit_cinematic(
            attacker_idx, defender_idx, att_anim_figani, def_silhouette,
            (uint32)workbuf, (uint32)dst, banner_rle,
            (uint32)data_fd2_audio_figani_sfx_bank_buf_ptr) != 0) {
        if ((fd2_check_can_counter_attack(attacker_idx, defender_idx) == 1) &&
            (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0)) {
            fd2_execute_combat_hit_cinematic(
                defender_idx, attacker_idx, def_anim_figani, att_silhouette,
                (uint32)workbuf, (uint32)dst, banner_rle,
                (uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr);
        }
    }
    if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
        data_fd2_battle_scripted_cinematic_mode_or_terrain_idx = 1;
        fd2_execute_combat_hit_cinematic(
            defender_idx, attacker_idx, def_anim_figani, att_silhouette,
            (uint32)workbuf, (uint32)dst, banner_rle,
            (uint32)data_fd2_audio_figani_sfx_bank_defender_buf_ptr);
    }

    if ((split_screen_flag == 0) &&
        (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0)) {
        fd2_blit_rectangle((uint32)workbuf, COMPOSITE_AREA_PITCH, (uint32)dst, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_rle_blit_sprite(banner_rle, 0xA4, 0x9D, (uint32)workbuf, COMPOSITE_AREA_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite(def_silhouette, 0, (uint32)workbuf, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_indexed_sprite(att_silhouette, 0, (uint32)workbuf, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, (uint32)workbuf, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
    }

    free(dst);
    free(workbuf);
    free((void *)def_silhouette);
    free((void *)att_silhouette);
    free((void *)att_anim_figani);
    free((void *)(uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
    free((void *)banner_rle);
    if (split_screen_flag != 0) {
        free((void *)(uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
        free((void *)(uint32)data_fd2_battle_special_cinematic_bg_layers[0]);
        free((void *)(uint32)data_fd2_battle_special_cinematic_bg_layers[1]);
        def_anim_figani = (uint32)data_fd2_battle_special_cinematic_bg_layers[2];
    }
    free((void *)def_anim_figani);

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
 * fd2_play_char_intro_zoom_anim @ 0x29164  (6 callers)
 *
 * 9-frame zoom-in / fade-in introduction animation for a character
 * displayed in a special-attack cinematic backdrop. Each frame combines a
 * 10-px-per-frame slide with a palette-darkening fade (intensity steps of 6
 * from 0x30 down to 0; the loop counter runs 8..0, so max = 8*6 = 0x30).
 * Drives the "character sweeps onto the screen" intro before the per-hit
 * FIGANI frames play.
 *
 * Branch on data_fd2_battle_runtime_char_array_ptr[char_unit_id].team
 * (0 = enemy, 1 = NPC ally, 2 = player):
 *
 *   team != 0 (ally / player) -> TOP-HALF display, slide-in from the right:
 *     for frame in 8..0 descending:
 *       clear workspace from bg_sprite, (mode_flag==0) lay the static char
 *       sprite (char_sprite2), RLE-blit the background (name_banner_sprite) and the
 *       overlay (char_sprite) at workspace + frame*10, push to VGA, ramp the
 *       palette by frame*6.
 *     final settle: RLE-blit the background into bg_sprite at stride 0x140.
 *
 *   team == 0 (enemy) -> BOTTOM-HALF display (workspace + 0x140 origin),
 *   slide direction reversed:
 *     (mode_flag==0) settle the background into bg_sprite first.
 *     for iter in 8..0 descending:
 *       clear the bottom-half region from bg_sprite, RLE-blit the overlay
 *       (char_sprite) at base - iter*10, (mode_flag==0) lay the static char
 *       sprite (char_sprite2) at base, push to VGA, ramp the palette by iter*6.
 *
 * mode_flag == 0 enables the static character-sprite layer; nonzero skips it
 * (used when the caller pre-composited the character into the backdrop, e.g.
 * for split-screen 1-on-1 cinematics).
 *
 * Positional args (consistent across all 6 callers):
 *   char_unit_id  unit index -> runtime_char.team selects top/bottom half
 *   mode_flag     0 = draw static char layer, nonzero = skip it
 *   char_sprite   sliding overlay sprite (blitted every frame at the offset)
 *   char_sprite2  static character sprite (blitted at the fixed origin)
 *   workspace     composite work buffer (0x280-stride slide base)
 *   bg_sprite     clear source + final-settle RLE destination (0x140 stride)
 *   name_banner_sprite RLE backdrop sprite blitted at (0xA4, 0x9D) -- despite the
 *                 name this is NEVER a weapon; every caller passes a
 *                 TAI.DAT / FDSHAP.DAT name-banner / character-base sprite.
 *
 * Globals touched: data_fd2_battle_runtime_char_array_ptr [0x53A45] (read team).
 *
 * Callers: fd2_execute_special_attack_skill, fd2_execute_summon_spell_cast,
 *   fd2_play_figani_char_intro_animation, fd2_play_final_chapter_30_ending,
 *   fd2_play_full_combat_cinematic, fd2_play_spell_cast_sequence.
 * System = battle (cinematic-intro zoom + palette-fade reveal).
 * ---------------------------------------------------------------- */
void fd2_play_char_intro_zoom_anim(uint32 char_unit_id, uint32 mode_flag,
                                   uint32 char_sprite, uint32 char_sprite2,
                                   uint32 workspace, uint32 bg_sprite,
                                   uint32 name_banner_sprite)
{
    int    frame;
    uint32 blit_dst;
    uint32 base;

    if (data_fd2_battle_runtime_char_array_ptr[char_unit_id].team != 0) {
        for (frame = 8; frame >= 0; frame--) {
            fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, bg_sprite, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            if (mode_flag == 0) {
                fd2_blit_indexed_sprite(char_sprite2, 0, (int)workspace, COMPOSITE_AREA_PITCH,
                                        RLE_PALETTE_OP_PASSTHROUGH);
            }
            blit_dst = workspace + (uint32)frame * 10;
            fd2_rle_blit_sprite(name_banner_sprite, 0xA4, 0x9D, blit_dst, COMPOSITE_AREA_PITCH,
                                RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_indexed_sprite(char_sprite, 0, (int)blit_dst, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
            fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
            fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)frame * 6);
        }
        fd2_rle_blit_sprite(name_banner_sprite, 0xA4, 0x9D, bg_sprite, SCREEN_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
        return;
    }

    if (mode_flag == 0) {
        fd2_rle_blit_sprite(name_banner_sprite, 0xA4, 0x9D, bg_sprite, SCREEN_PITCH,
                            RLE_PALETTE_OP_PASSTHROUGH);
    }
    for (frame = 8; frame >= 0; frame--) {
        base = workspace + SCREEN_WIDTH;
        fd2_blit_rectangle(base, COMPOSITE_AREA_PITCH, bg_sprite, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
        fd2_blit_indexed_sprite(char_sprite, 0, (int)(base - (uint32)frame * 10),
                                COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        if (mode_flag == 0) {
            fd2_blit_indexed_sprite(char_sprite2, 0, (int)base, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
        }
        fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, SCREEN_WIDTH,
                           SCREEN_HEIGHT);
        fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, (uint32)frame * 6);
    }
}

/* ----------------------------------------------------------------
 * fd2_execute_combat_hit_cinematic @ 0x2939D  (1 caller)
 *
 * COMBAT HIT EXECUTION inside the FIGANI cinematic. Drives the per-frame
 * composite of the attacker's strike, the target reaction, progressive
 * damage application, SFX, and the crit/poison palette flash. Called twice
 * per encounter by fd2_play_full_combat_cinematic @ 0x28A6C (attacker phase,
 * then counter-attack phase).
 *
 * Per-encounter hit-count gate:
 *   hit_count defaults to 1. fd2_calculate_combat_hit_outcome fills the local
 *   outcome block (miss/crit/poison/reserved/double-hit/damage). In scripted
 *   mode (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) the
 *   outcome is forced to all-zero. A 3% RNG roll, or the double-hit flag on
 *   the first pass, raises hit_count to 2.
 *
 * Charge-in sub-animation (figani[+1] != 0): plays the attacker's approach
 * frames, then the background zoom transition. Branch on attacker.team:
 *   team != 0 (player/ally attacker) -> fd2_animate_bg_zoom_transition_in
 *                                       (top-half composite, workspace+0x140)
 *   team == 0 (enemy attacker)       -> fd2_animate_bg_zoom_transition_out
 *                                       (bottom-half composite, workspace)
 *
 * Per-frame inner loop: restore from framebuffer, composite attacker frame
 * and defender pose (the defender pose is shaken by the x/y shake tables,
 * indexed by a shake counter that resets to 5 on each landed hit and decays),
 * push to VGA. frame[+4]==1 marks a hit: HP is reduced progressively as
 * defender_HP_initial - hit_index*damage/total_hits (clamped >= 0). frame[+5]
 * is an SFX hook; frame[+7]&1 selects the slash-layer draw order. On the final
 * hit frame, poison flashes the DAC magenta and crit flashes it white.
 *
 * After all subframes for a strike, hit_count is decremented; while it stays
 * positive the attacker recoil + opposite-direction zoom replays for the
 * second strike. Returns the defender's final hp_current, used by the caller
 * to decide whether the defender died this cinematic. In scripted mode, once
 * the latched flag is 1 and the last hit landed, returns 1 early.
 *
 * Globals: data_fd2_battle_runtime_char_array_ptr [0x53A45] (reads
 * attacker.team, writes defender.hp_current); data_fd2_battle_scripted_
 * cinematic_mode_or_terrain_idx [0x540FF]; the combat-cinematic background
 * buffers; data_fd2_battle_combat_hit_shake_x/y_offset_table [0x5255F/0x52577].
 * DAC ports 0x3C8/0x3C9 drive the crit/poison palette flash.
 *
 * int __cdecl, 8 stack params. EBX/ESI/EDI/EBP callee-saved; __CHK(0xB8)
 * stack-probe prologue is compiler-injected.
 *
 * NOTE: the 3% bonus-hit roll uses fd2_advance_rng_state()'s return value
 * (Ghidra's decompiler mis-attributes it to defender_idx*0x50 via its EAX
 * tracking bug; the disassembly does MOV EDX,EAX right after the CALL).
 * ---------------------------------------------------------------- */
int fd2_execute_combat_hit_cinematic(uint32 attacker_idx, uint32 defender_idx,
    uint32 attacker_figani, uint32 defender_figani, uint32 workspace,
    uint32 framebuffer, uint32 name_banner_sprite, uint32 sfx_bank)
{
    runtime_char *rt_chars;
    int32  i;
    int32  shake_x_table[6];
    int32  shake_y_table[6];
    combat_hit_outcome oc;
    uint32 hit_count;
    uint32 hits_consumed;
    uint32 defender_HP_initial;
    uint32 defender_HP_after;
    uint32 total_hit_frames;
    uint32 hit_count_so_far;
    uint32 frame_iter;
    uint32 subframe_iter;
    int32  shake_idx;
    uint32 sprite_palette_color;
    uint32 defender_y_offset;
    uint32 dst;
    uint32 frame_entry;
    uint8  defender_figani_iter;
    uint8  subframe_step;
    int    double_hit_consumed;

    rt_chars = data_fd2_battle_runtime_char_array_ptr;
    subframe_step = 0;
    defender_figani_iter = 0;
    /* The binary leaves these two stack slots ([ESP+0x50] / [ESP+0x58])
     * uninitialized on its degenerate paths (a zero-hit-frame attacker_figani,
     * or scripted mode where the HP-initial load is skipped). Real FIGANI data
     * always has hit frames, so on every reachable real-data path both are
     * assigned in the frame loop before being read; the 0 init only removes the
     * compiler's may-be-uninitialized warning and is behavior-identical there.
     * In the scripted edge it yields a benign 0 (the scripted cinematic's
     * defender HP is cosmetic; real combat resolution lives elsewhere) instead
     * of UB stack garbage. */
    defender_HP_initial = 0;
    defender_HP_after = 0;
    for (i = 0; i < 6; i++) {
        shake_x_table[i] = data_fd2_battle_combat_hit_shake_x_offset_table[i];
    }
    for (i = 0; i < 6; i++) {
        shake_y_table[i] = data_fd2_battle_combat_hit_shake_y_offset_table[i];
    }
    shake_idx = 0;
    sprite_palette_color = RLE_PALETTE_OP_PASSTHROUGH;
    hit_count = 1;
    total_hit_frames = 0;
    double_hit_consumed = 0;

    for (i = 0; i < (int32)(uint32) * (uint8 *)attacker_figani; i++) {
        if (*(int8 *)(*(int32 *)(attacker_figani + 8 + i * 4)
                      + 4 + attacker_figani) != 0) {
            total_hit_frames = total_hit_frames + 1;
        }
    }
    if (total_hit_frames == 0) {
        total_hit_frames = 1;
    }

    /* EXTRA_HIT_CHANCE_PERCENT bonus-hit roll keys off the RNG return value (see header note). */
    if (fd2_advance_rng_state() % 100 < (int)EXTRA_HIT_CHANCE_PERCENT) {
        hit_count = 2;
    }

    do {
        hits_consumed = hit_count - 1;
        if (hit_count == 0) {
            return (int)defender_HP_after;
        }
        hit_count_so_far = 0;
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 0) {
            defender_HP_initial = (uint32)rt_chars[defender_idx].hp_current;
            fd2_calculate_combat_hit_outcome(attacker_idx, defender_idx,
                                             &oc);
            if ((!double_hit_consumed) && (oc.double_hit_flag != 0)) {
                double_hit_consumed = 1;
                hits_consumed = hit_count;
            }
        }
        hit_count = hits_consumed;
        frame_iter = 0;
        if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) {
            oc.miss_flag = 0;
            oc.crit_flag = 0;
            oc.poison_applied = 0;
            oc.reserved_0c = 0;
            oc.double_hit_flag = 0;
            oc.damage_value = 0;
        }

        if (*(int8 *)(attacker_figani + 1) != 0) {
            memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
            if (rt_chars[attacker_idx].team == 0) {
                for (; (int32)frame_iter
                       < (int32)(uint32) * (uint8 *)(attacker_figani + 2);
                     frame_iter = frame_iter + 1) {
                    frame_entry =
                        *(int32 *)(attacker_figani + 8 + frame_iter * 4)
                        + attacker_figani;
                    if (*(int8 *)(frame_entry + 5) != 0) {
                        fd2_play_sfx_with_handle(
                            sfx_bank, *(uint8 *)(frame_entry + 5), 1);
                    }
                    fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, framebuffer, SCREEN_PITCH,
                                       SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                            (int)workspace, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace, COMPOSITE_AREA_PITCH, SCREEN_WIDTH,
                                       SCREEN_HEIGHT);
                    fd2_wait_n_bios_ticks(*(uint8 *)(frame_entry + 6));
                }
                fd2_animate_bg_zoom_transition_out(
                    defender_idx, defender_figani, name_banner_sprite,
                    framebuffer, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
            } else {
                for (; (int32)frame_iter
                       < (int32)(uint32) * (uint8 *)(attacker_figani + 2);
                     frame_iter = frame_iter + 1) {
                    frame_entry =
                        *(int32 *)(attacker_figani + 8 + frame_iter * 4)
                        + attacker_figani;
                    if (*(int8 *)(frame_entry + 5) != 0) {
                        fd2_play_sfx_with_handle(
                            sfx_bank, *(uint8 *)(frame_entry + 5), 1);
                    }
                    dst = workspace + SCREEN_WIDTH;
                    fd2_blit_rectangle(dst, COMPOSITE_AREA_PITCH, framebuffer, SCREEN_PITCH, SCREEN_WIDTH,
                                       SCREEN_HEIGHT);
                    fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                            (int)dst, COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, dst, COMPOSITE_AREA_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                    fd2_wait_n_bios_ticks(*(uint8 *)(frame_entry + 6));
                }
                fd2_animate_bg_zoom_transition_in(
                    defender_idx, defender_figani, framebuffer, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr);
            }
        }

        for (; (int32)frame_iter < (int32)(uint32) * (uint8 *)attacker_figani;
             frame_iter = frame_iter + 1) {
            frame_entry = *(int32 *)(attacker_figani + 8 + frame_iter * 4)
                          + attacker_figani;
            if (*(int8 *)(frame_entry + 4) == 0) {
                if (*(int8 *)(frame_entry + 5) != 0) {
                    fd2_play_sfx_with_handle(
                        sfx_bank, *(uint8 *)(frame_entry + 5), 1);
                }
            } else {
                hit_count_so_far = hit_count_so_far + 1;
                defender_HP_after =
                    defender_HP_initial
                    - (int32)(hit_count_so_far * oc.damage_value)
                          / (int32)total_hit_frames;
                if ((int32)defender_HP_after < 0) {
                    defender_HP_after = 0;
                }
                rt_chars[defender_idx].hp_current = (uint16)defender_HP_after;
                if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx
                    == 0) {
                    fd2_flash_char_hit_sprite(framebuffer, defender_idx);
                }
                if (oc.miss_flag == 0) {
                    shake_idx = 5;
                    sprite_palette_color = HIT_FLASH_SILHOUETTE_COLOR;
                    if (*(int8 *)(frame_entry + 5) != 0) {
                        fd2_play_sfx_with_handle(
                            sfx_bank, *(uint8 *)(frame_entry + 5), 1);
                    }
                } else if (*(int8 *)(frame_entry + 5) != 0) {
                    fd2_play_sfx_with_handle(sfx_bank, 0, 1);
                }
            }

            for (subframe_iter = 0;
                 (int32)subframe_iter
                     < (int32)(uint32) * (uint8 *)(frame_entry + 6);
                 subframe_iter = subframe_iter + 1) {
                defender_y_offset = (uint32)shake_y_table[shake_idx];
                if (*(int8 *)(attacker_figani + 1) != 0) {
                    defender_y_offset = 0;
                }
                dst = workspace + HIT_SHAKE_AREA_SCREEN_OFFSET;
                fd2_blit_rectangle(dst, HIT_SHAKE_AREA_PITCH, framebuffer, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);
                if (rt_chars[attacker_idx].team == 0) {
                    if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) == 0) {
                        fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                                (int)dst, HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                    fd2_blit_indexed_sprite(
                        defender_figani, defender_figani_iter,
                        (int)(workspace + HIT_SHAKE_AREA_SCREEN_OFFSET + (uint32)shake_x_table[shake_idx]
                              + defender_y_offset * HIT_SHAKE_AREA_PITCH),
                        HIT_SHAKE_AREA_PITCH, sprite_palette_color);
                    if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) != 0) {
                        fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                                (int)(workspace + HIT_SHAKE_AREA_SCREEN_OFFSET), HIT_SHAKE_AREA_PITCH,
                                                RLE_PALETTE_OP_PASSTHROUGH);
                    }
                } else {
                    if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) != 0) {
                        fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                                (int)dst, HIT_SHAKE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                    }
                    fd2_blit_indexed_sprite(
                        defender_figani, defender_figani_iter,
                        (int)((workspace + HIT_SHAKE_AREA_SCREEN_OFFSET
                               - (uint32)shake_x_table[shake_idx])
                              - defender_y_offset * HIT_SHAKE_AREA_PITCH),
                        HIT_SHAKE_AREA_PITCH, sprite_palette_color);
                    if ((*(uint8 *)(frame_entry + 7) & ANIM_FRAME_FLAG_LAYER_ORDER) == 0) {
                        fd2_blit_indexed_sprite(attacker_figani, frame_iter,
                                                (int)(workspace + HIT_SHAKE_AREA_SCREEN_OFFSET), HIT_SHAKE_AREA_PITCH,
                                                RLE_PALETTE_OP_PASSTHROUGH);
                    }
                }
                fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + HIT_SHAKE_AREA_SCREEN_OFFSET, HIT_SHAKE_AREA_PITCH,
                                   SCREEN_WIDTH, SCREEN_HEIGHT);
                if ((*(int8 *)(frame_entry + 4) == ANIM_FRAME_KIND_IMPACT)
                    && (hit_count_so_far == total_hit_frames)) {
                    if (oc.poison_applied != 0) {
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 1);
                        outp(VGA_DAC_DATA_PORT, 0x20);
                        outp(VGA_DAC_DATA_PORT, 0);
                        delay(0x14);
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                    }
                    if (oc.crit_flag != 0) {
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);
                        delay(0x14);
                        outp(VGA_DAC_WRITE_INDEX_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        outp(VGA_DAC_DATA_PORT, 0);
                        delay(0x28);
                    }
                }
                subframe_step = subframe_step + 1;
                if (subframe_step
                    == *(uint8 *)(defender_figani
                                  + *(int32 *)((uint32)defender_figani_iter * 4
                                               + defender_figani + 8)
                                  + 6)) {
                    subframe_step = 0;
                    defender_figani_iter = defender_figani_iter + 1;
                    if (defender_figani_iter == *(uint8 *)defender_figani) {
                        defender_figani_iter = 0;
                    }
                }
                if (shake_idx != 0) {
                    shake_idx = shake_idx - 1;
                }
                sprite_palette_color = RLE_PALETTE_OP_PASSTHROUGH;
                fd2_wait_n_bios_ticks(1);
            }

            if ((data_fd2_battle_scripted_cinematic_mode_or_terrain_idx == 1)
                && (hit_count_so_far == total_hit_frames)) {
                return 1;
            }
        }

        if (defender_HP_after == 0) {
            hit_count = 0;
        }
        if ((hit_count != 0) && (*(int8 *)(attacker_figani + 1) == 1)) {
            memset((void *)workspace, 0, COMPOSITE_AREA_SIZE);
            if (rt_chars[attacker_idx].team == 0) {
                fd2_blit_rectangle(workspace + SCREEN_WIDTH, COMPOSITE_AREA_PITCH, framebuffer, SCREEN_PITCH,
                                   SCREEN_WIDTH, SCREEN_HEIGHT);
                fd2_blit_indexed_sprite(defender_figani, 0,
                                        (int)(workspace + SCREEN_WIDTH), COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                fd2_animate_bg_zoom_transition_in(
                    attacker_idx, attacker_figani, framebuffer, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
            } else {
                fd2_blit_rectangle(workspace, COMPOSITE_AREA_PITCH, framebuffer, SCREEN_PITCH, SCREEN_WIDTH,
                                   SCREEN_HEIGHT);
                fd2_blit_indexed_sprite(defender_figani, 0, (int)workspace,
                                        COMPOSITE_AREA_PITCH, RLE_PALETTE_OP_PASSTHROUGH);
                fd2_animate_bg_zoom_transition_out(
                    attacker_idx, attacker_figani, name_banner_sprite,
                    framebuffer, workspace,
                    (uint32)data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr);
            }
        }
    } while (1);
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
 *                    pose SFX, the cast background and whether the target
 *                    sheet is drawn, and indexes the palette flash tables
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
 *   bg_layer_a    -- first cast background RLE image, drawn at (0, 0x32)
 *   bg_layer_b    -- second cast background RLE image, drawn at (0xA4, 0x9D)
 *
 * Tint ramp of the cast background: PALETTE_REMAP_WHITE_RAMP for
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
 *      sub-frame palette flash, RLE-blit both cast background images into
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
                                    uint32 bg_layer_a, uint32 bg_layer_b)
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
    caster = &data_fd2_battle_runtime_char_array_ptr[caster_idx];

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
                fd2_rle_blit_with_palette_remap((uint16 *)bg_layer_b, 0xA4, 0x9D,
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
 * The hold counter is incremented before the compare with hold_count, both
 * zero-extended to int: a hold_count of 0 or 1 shows the pose for one call.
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
    if (palette_op != FIGANI_POSE_ANIM_REWIND) {
        fd2_blit_indexed_sprite((uint32)pose_sheet,
                                data_fd2_graphics_figani_pose_anim_pose_idx,
                                dst_buf, dst_stride, palette_op);
        data_fd2_graphics_figani_pose_anim_subframe_idx++;
        if (data_fd2_graphics_figani_pose_anim_subframe_idx <
            ((anim_frame *)((uint8 *)pose_sheet
                            + pose_sheet->frame_offsets[data_fd2_graphics_figani_pose_anim_pose_idx]))
                ->hold_count) {
            return;
        }
        data_fd2_graphics_figani_pose_anim_pose_idx++;
        if (data_fd2_graphics_figani_pose_anim_pose_idx < pose_sheet->frame_count) {
            data_fd2_graphics_figani_pose_anim_subframe_idx = 0;
            return;
        }
    }
    data_fd2_graphics_figani_pose_anim_pose_idx = 0;
    data_fd2_graphics_figani_pose_anim_subframe_idx = 0;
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

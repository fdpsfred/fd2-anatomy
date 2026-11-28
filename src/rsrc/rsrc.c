/*
 * rsrc.c — chapter resource loading (background layers, battle data)
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_load_dat_resource @ 0x111ba  (~38 callers)
 *
 * Core resource loader for FD2's packed DAT files (FDTXT / FDOTHER /
 * FDFIELD / FDSHAP / DATO / FDMUS). Each DAT is a simple archive:
 *   [0..5]      6-byte header prefix
 *   [6..]       array of 32-bit absolute offsets (one per resource +1)
 *   [...]       packed resource payloads
 *
 * Algorithm:
 *   1. If old_buf != 0: free(old_buf).
 *   2. fp = fopen(fname, "rb"); if NULL ->
 *      printf("\n\n File not found %s!!! \n\n", fname) + exit(1).
 *   3. Read 8 bytes at file offset (index*4 + 6): [u32 start, u32 end].
 *   4. last_loaded_resource_size @ 0x53BFF = end - start.
 *   5. buf = malloc(size); if NULL ->
 *      printf("Out of Memory at Load %s Number:%d!!\n", fname, index) +
 *      exit(1).
 *   6. fseek(fp, start, SEEK_SET); fread(buf, 1, size, fp); fclose(fp).
 *   7. Return buf.
 *
 * The two error paths tail-JMP into _main's shared printf("%s")+exit(1)
 * stub at 0x1005e; emitted inline here to match the rsrc.c idiom.
 * ---------------------------------------------------------------- */
uint32 fd2_load_dat_resource(uint32 fname, uint32 old_buf, uint32 index)
{
    void  *fp;
    uint32 *header;
    int32  start;
    void  *buf;

    if (old_buf != 0) {
        free((void *)old_buf);
    }

    fp = fopen((char *)fname, "rb");
    if (fp == NULL) {
        printf("\n\n File not found %s!!! \n\n", (char *)fname);
        exit(1);
    }

    header = (uint32 *)malloc(2 * sizeof(uint32));
    fseek(fp, (long)(index * 4 + DAT_OFFSET_TABLE_POS), SEEK_SET);
    fread(header, 1, 2 * sizeof(uint32), fp);
    start = (int32)header[0];
    data_fd2_resource_last_loaded_resource_size =
        (uint32)((int32)header[1] - start);
    free(header);

    buf = malloc(data_fd2_resource_last_loaded_resource_size);
    if (buf == NULL) {
        printf("Out of Memory at Load %s Number:%d!!\n", (char *)fname, index);
        exit(1);
    }

    fseek(fp, (long)start, SEEK_SET);
    fread(buf, 1, data_fd2_resource_last_loaded_resource_size, fp);
    fclose(fp);
    return (uint32)buf;
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_background_layers @ 0x10652  (3 callers)
 *
 * Chapter-specific background layer load from FDOTHER.DAT.
 * Callers: fd2_load_chapter_battle_data, fd2_load_save_and_init_engine,
 * fd2_chapter_23_end.
 *
 * Frees + nulls both static_bg_buffer and animated_bg_buffer, then
 * selects one of three load shapes by current chapter id:
 *   - Single-sprite default (chapters 9/0x18/0x19 -> idx 0xF,
 *     0x1C/0x1D -> idx 0x37, all others -> idx 0x10): load sprite
 *     into static_bg_buffer, allocate a 320x200 work buffer.
 *   - 2-sprite widescreen (chapters 0x11/0x15/0x16/0x1B): allocate
 *     static_bg_buffer sized bg_width*bg_height, blit a top half and
 *     a bottom half (top at y=0, bottom at y=bg_height/2).
 *   - Text-scroll cinematic (chapter 0x17): allocate a 312x200
 *     buffer, blit sheet idx 0x2A, arm the text-scroll cinematic.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_background_layers(void)
{
    uint32 bg_width;
    uint32 bg_height;
    uint32 fdother_idx;
    uint32 idx_base;
    uint32 top_sprite;
    uint32 bot_sprite;

    bg_width = PARALLAX_BG_WIDTH_CH18_CH28;
    bg_height = PARALLAX_BG_HEIGHT_CH18;
    fdother_idx = FDOTHER_CH18_BG_TOP;

    if (data_fd2_graphics_static_bg_buffer_ptr != 0) {
        free((void *)data_fd2_graphics_static_bg_buffer_ptr);
    }
    data_fd2_graphics_static_bg_buffer_ptr = 0;

    if (data_fd2_graphics_animated_bg_buffer_ptr != 0) {
        free((void *)data_fd2_graphics_animated_bg_buffer_ptr);
    }
    data_fd2_graphics_animated_bg_buffer_ptr = 0;

    if (data_fd2_chapter_current_chapter_id == CH10 ||
        data_fd2_chapter_current_chapter_id == CH25 ||
        data_fd2_chapter_current_chapter_id == CH26) {
        fdother_idx = FDOTHER_CH10_BG;
    } else if (data_fd2_chapter_current_chapter_id == CH18 ||
               data_fd2_chapter_current_chapter_id == CH22 ||
               data_fd2_chapter_current_chapter_id == CH23 ||
               data_fd2_chapter_current_chapter_id == CH28) {
        idx_base = FDOTHER_CH18_BG_TOP;
        if (data_fd2_chapter_current_chapter_id == CH22) {
            bg_width = PARALLAX_BG_WIDTH_CH22_CH23;
            bg_height = PARALLAX_BG_HEIGHT_CH22;
            idx_base = FDOTHER_CH22_BG_TOP;
        } else if (data_fd2_chapter_current_chapter_id == CH23) {
            bg_width = PARALLAX_BG_WIDTH_CH22_CH23;
            bg_height = PARALLAX_BG_HEIGHT_CH23;
            idx_base = FDOTHER_CH23_BG_TOP;
        } else if (data_fd2_chapter_current_chapter_id == CH28) {
            bg_height = PARALLAX_BG_HEIGHT_CH28;
            idx_base = FDOTHER_CH28_BG_TOP;
        }

        data_fd2_graphics_static_bg_buffer_ptr =
            (uint8 *)malloc(bg_width * bg_height);

        top_sprite = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_animated_bg_buffer_ptr, idx_base);
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)top_sprite;
        fd2_rle_blit_sprite(top_sprite, 0, 0,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, bg_width, RLE_PALETTE_OP_PASSTHROUGH);

        bot_sprite = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_animated_bg_buffer_ptr, idx_base + 1);
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)bot_sprite;
        fd2_rle_blit_sprite(bot_sprite, 0, (int32)bg_height / 2,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, bg_width, RLE_PALETTE_OP_PASSTHROUGH);

        free((void *)data_fd2_graphics_animated_bg_buffer_ptr);
        data_fd2_graphics_animated_bg_buffer_ptr = 0;
        return;
    } else if (data_fd2_chapter_current_chapter_id == CH24) {
        data_fd2_graphics_static_bg_buffer_ptr = (uint8 *)malloc(BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT);

        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)(fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_animated_bg_buffer_ptr, FDOTHER_CH24_BG));
        fd2_rle_blit_sprite((uint32)data_fd2_graphics_animated_bg_buffer_ptr, 0, 0,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, BATTLE_VIEW_PITCH, RLE_PALETTE_OP_PASSTHROUGH);

        free((void *)data_fd2_graphics_animated_bg_buffer_ptr);
        data_fd2_graphics_animated_bg_buffer_ptr = 0;
        fd2_scroll_text_screen_up_by_lines(TEXT_SCROLL_RUN_PENDING);
        return;
    } else if (data_fd2_chapter_current_chapter_id != CH29 &&
               data_fd2_chapter_current_chapter_id != CH30) {
        data_fd2_graphics_animated_bg_buffer_ptr = 0;
        return;
    } else {
        fdother_idx = FDOTHER_CH29_BG;
    }

    data_fd2_graphics_static_bg_buffer_ptr = (uint8 *)(fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdother_dat,
        (uint32)data_fd2_graphics_static_bg_buffer_ptr, fdother_idx));
    data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)malloc(SCREEN_SIZE);
}

/* ----------------------------------------------------------------
 * fd2_load_portrait_to_cache @ 0x11019  (8 callers)
 *
 * Load a portrait's 12-sprite frames from FDICON.B24 into the global
 * 200KB cache. Idempotent on repeat calls (returns existing idx).
 *
 * Cache structure (200KB buffer at data_fd2_portrait_sprite_cache):
 *   [0 .. 0x77F]  sprite-offset lookup table: 40-portrait capacity
 *                 (40 x 12 sprites x 4-byte abs-offset)
 *   [0x780 ..]    packed sprite data, sequential per portrait
 *   portrait_cache_buffer_used (@0x539EC) = current data end-of-buffer
 *   portrait_cache_count       (@0x53BDF) = number of cached portraits
 *   portrait_cache_id_list[N]  (@0x53B17) = portrait_id of N-th cached
 *                                           entry (parallel to slots)
 *
 * Reads the 6720-byte FDICON.B24 sprite-header table (skipping the
 * 6-byte magic), extracts the 13 ints for this portrait (12 frame
 * offsets + 1 trailing end-mark), then either first-time-inits the
 * cache or appends at the tail. A cache hit (portrait_id already
 * present) short-circuits with no I/O.
 * ---------------------------------------------------------------- */
int fd2_load_portrait_to_cache(uint32 portrait_id, uint32 fp)
{
    int32  sprite_offsets[PORTRAIT_CACHE_SLOT_FRAME_COUNT + 1];
    uint32 data_size;
    void  *hdr_buf;
    int    i;
    int    cache_idx;

    fseek((void *)fp, PORTRAIT_FILE_HEADER_SIZE, SEEK_SET);
    hdr_buf = malloc(PORTRAIT_FILE_OFFSET_TABLE_SIZE);
    fread(hdr_buf, 1, PORTRAIT_FILE_OFFSET_TABLE_SIZE, (void *)fp);
    for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT + 1; i++) {
        sprite_offsets[i] =
            *(int32 *)((uint8 *)hdr_buf + (portrait_id * 0xc + i) * 4);
    }
    data_size = (uint32)(sprite_offsets[PORTRAIT_CACHE_SLOT_FRAME_COUNT] - sprite_offsets[0]);
    free(hdr_buf);

    if (data_fd2_resource_portrait_cache_count == 0) {
        data_fd2_resource_portrait_cache_id_list_base[0] = portrait_id;
        data_fd2_portrait_sprite_cache = (uint8 *)malloc(PORTRAIT_CACHE_SIZE);
        fseek((void *)fp, sprite_offsets[0], SEEK_SET);
        fread((void *)((uint32)data_fd2_portrait_sprite_cache + PORTRAIT_CACHE_OFFSET_TABLE_SIZE), 1, data_size,
              (void *)fp);
        for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT; i++) {
            *(int32 *)((uint32)data_fd2_portrait_sprite_cache + i * 4) =
                (sprite_offsets[i] - sprite_offsets[0]) + PORTRAIT_CACHE_OFFSET_TABLE_SIZE;
        }
        data_fd2_resource_portrait_cache_buffer_used = data_size + PORTRAIT_CACHE_OFFSET_TABLE_SIZE;
        cache_idx = 0;
    } else {
        for (i = 0; i < (int)data_fd2_resource_portrait_cache_count; i++) {
            if (portrait_id ==
                data_fd2_resource_portrait_cache_id_list_base[i]) {
                return i;
            }
        }
        data_fd2_resource_portrait_cache_id_list_base[i] =
            portrait_id;
        fseek((void *)fp, sprite_offsets[0], SEEK_SET);
        fread((void *)((uint32)data_fd2_portrait_sprite_cache
                       + data_fd2_resource_portrait_cache_buffer_used),
              1, data_size, (void *)fp);
        for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT; i++) {
            *(int32 *)((uint32)data_fd2_portrait_sprite_cache
                       + (data_fd2_resource_portrait_cache_count * 0xc + i) * 4)
                = (int32)(data_fd2_resource_portrait_cache_buffer_used
                          + (sprite_offsets[i] - sprite_offsets[0]));
        }
        data_fd2_resource_portrait_cache_buffer_used += data_size;
        cache_idx = (int)data_fd2_resource_portrait_cache_count;
    }

    data_fd2_resource_portrait_cache_count++;
    return cache_idx;
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_battle_data @ 0x1088d  (3 callers)
 *
 * CRITICAL chapter init: loads all per-chapter battle data and builds
 * runtime_char_array for the upcoming battle. Callers:
 * fd2_init_battle_state_for_chapter, fd2_chapter_30_end,
 * fd2_play_final_chapter_30_ending.
 *
 * Pipeline:
 *   1. fd2_load_chapter_background_layers()
 *   2. FDTXT.DAT[chapter+1] -> data_fd2_current_chapter_text_ptr
 *   3. FDFIELD.DAT[chapter*3 + 2/1/0] -> data_fd2_chapter_char_spawn_pos_table /
 *      tile_event_data_table / battle_tile_map
 *   4. map width/height = tile_map[0]/[2] (16-bit)
 *   5. FDSHAP.DAT[tile_event[0]*2 (+1)] -> data_fd2_battle_scene_tile_gfx_ptr /
 *      tile_attribute_flags_buffer
 *   6. fd2_battle_reset_tile_transient_state(battle_tile_map)
 *   7. cache_total_size=tile_event[1], cache_alloc_offset=tile_event[2],
 *      party_member_count=cache_total_size
 *   8. free data_fd2_portrait_sprite_cache + old runtime_char_array
 *   9. runtime_char_array = malloc(0x1E00)  (96 chars x 0x50)
 *  10. fopen("FDICON.B24","rb")
 *  11. per slot (0..cache_total_size): build active player units from the
 *      shared menu party roster template, or zero+mark dead for empty slots
 *  12. fclose; free data_fd2_chapter_char_spawn_pos_table
 *  13. fd2_load_chapter_portraits_and_dump_tmp(0)
 *
 * malloc/fopen failure -> INT 10h text-mode reset + printf + exit.
 *
 * The normal-path tail falls through into the shared epilogue fragment
 * fd2_noop_stub_b43 @ 0x10b43 (ADD ESP / POP regs / RET); emitted here as
 * a plain `return` and regenerated by the compiler. See emit_issues.json.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_battle_data(uint32 /* enum chapter_id */ chapter_id)
{
    uint32 active_count;
    uint32 fdfield_x3;
    uint8  scene_id;
    runtime_char *dst;
    void  *fp;
    uint8 *field_pos;
    uint8 *template_ptr;
    uint32 char_iter;

    active_count = 0;
    fd2_load_chapter_background_layers();

    data_fd2_current_chapter_text_ptr = (int16 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdtxt_dat,
        (uint32)data_fd2_current_chapter_text_ptr, chapter_id + 1);

    fdfield_x3 = chapter_id * FDFIELD_RESOURCES_PER_CHAPTER;
    data_fd2_chapter_char_spawn_pos_table = (char_spawn_pos_table *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_chapter_char_spawn_pos_table, fdfield_x3 + FDFIELD_SPAWN_POS_TABLE);
    data_fd2_tile_event_data_table_ptr = (chapter_battle_setup *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_tile_event_data_table_ptr, fdfield_x3 + FDFIELD_BATTLE_SETUP);
    data_fd2_battle_tile_map_ptr = (battle_tile_map *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_battle_tile_map_ptr, fdfield_x3);

    data_fd2_battle_map_width_tiles =
        (int)data_fd2_battle_tile_map_ptr->width;
    data_fd2_battle_map_height_tiles =
        (int)data_fd2_battle_tile_map_ptr->height;

    scene_id = data_fd2_tile_event_data_table_ptr->tile_set_id;
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr, (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET);
    data_fd2_tile_attribute_flags_buffer_ptr = (tile_attribute *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_tile_attribute_flags_buffer_ptr, (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES);

    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    data_fd2_battle_party_slot_count =
        (uint32)data_fd2_tile_event_data_table_ptr->party_slot_count;
    data_fd2_resource_field_char_record_count =
        (uint32)data_fd2_tile_event_data_table_ptr->spawn_record_count;
    data_fd2_battle_runtime_char_count =
        data_fd2_battle_party_slot_count;

    if (data_fd2_portrait_sprite_cache != 0)
        free((void *)data_fd2_portrait_sprite_cache);
    if (data_fd2_battle_runtime_char_array_ptr != NULL)
        free(data_fd2_battle_runtime_char_array_ptr);

    dst = (runtime_char *)malloc(BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    data_fd2_battle_runtime_char_array_ptr = dst;
    if (dst == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, (union REGS *)&data_fd2_input_last_key_pressed,
                     (union REGS *)&data_fd2_input_last_key_pressed);
        printf(data_fd2_string_chapter_battle_oom_msg_runtime_char);
        exit(1);
    }

    data_fd2_resource_portrait_cache_count = 0;
    fp = fopen("FDICON.B24", "rb");
    if (fp == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, (union REGS *)&data_fd2_input_last_key_pressed,
                     (union REGS *)&data_fd2_input_last_key_pressed);
        printf(data_fd2_string_field_map_fdicon_not_found_err);
        exit(1);
    }

    field_pos = (uint8 *)((uint32)data_fd2_chapter_char_spawn_pos_table
        + data_fd2_resource_field_char_record_count * 6 + offsetof(char_spawn_pos_table, positions));
    template_ptr = (uint8 *)data_fd2_shared_menu_party_roster_buffer_ptr;

    for (char_iter = 0;
         (int)char_iter < (int)data_fd2_battle_party_slot_count;
         char_iter++) {
        if (((int)chapter_id < (int)CH14 && char_iter == BATTLE_SLOT_RESERVED_FOR_TINO
             && template_ptr[8] != CHAR_TINO)
            || (int)data_fd2_shared_menu_party_member_count
                   <= (int)active_count) {
            memset(dst, 0, RUNTIME_CHAR_SIZE);
            dst->flags = CHARFLAG_DEAD;
        } else {
            int slot;

            memmove(dst, template_ptr, RUNTIME_CHAR_SIZE);
            dst->pos_x = field_pos[0];
            dst->pos_y = field_pos[2];
            field_pos += sizeof(char_spawn_pos);
            slot = fd2_load_portrait_to_cache((uint32)dst->form_id,
                                              (uint32)fp);
            dst->sprite_slot = (uint8)slot;
            dst->facing = 0;
            dst->walk_phase = 0;
            dst->team = TEAM_PLAYER;
            dst->drop.kind = DROP_NONE;
            memset(dst->status_turns, 0, 6);
            fd2_recalculate_combat_stats(char_iter);
            template_ptr += RUNTIME_CHAR_SIZE;
            active_count++;
        }
        dst++;
    }

    fclose(fp);
    free((void *)data_fd2_chapter_char_spawn_pos_table);
    data_fd2_chapter_char_spawn_pos_table = 0;
    fd2_load_chapter_portraits_and_dump_tmp(0);
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_portraits_and_dump_tmp @ 0x10b4e  (~52 callers)
 *
 * Portrait loader + FD2.TMP swap-file writer. Used by chapter init/end
 * paths and many chapter event handlers.
 *
 * Flow:
 *   1. fopen("FDICON.B24", "rb"); if NULL -> INT 10h text-mode reset +
 *      printf("File 'FDICON.B24' error !!\n") + exit.
 *   2. Re-read FDFIELD.DAT[current_chapter_id*3 + 2] into
 *      data_fd2_chapter_char_spawn_pos_table (the buffer was freed by
 *      fd2_load_chapter_battle_data after its own load).
 *   3. For each entry in the tile-event table (count =
 *      portrait_cache_alloc_offset, stride 0x1A, race byte at +0x98):
 *      if race == target_race_id, call fd2_init_runtime_char_for_battle
 *      to populate a runtime_char + load its portrait from FDICON.B24.
 *   4. fclose(FDICON); free + null data_fd2_chapter_char_spawn_pos_table.
 *   5. fopen("FD2.TMP", "wb"); fwrite(data_fd2_portrait_sprite_cache, 1, 0x32A00);
 *      fclose. FD2.TMP is the cross-chapter sprite swap file, refreshed
 *      (truncated + rewritten) after each portrait load.
 *
 * The disassembled error path tail-jumps into _main's shared
 * printf("%s") + exit(1) stub at 0x10056; emitted inline here to match
 * the fd2_load_chapter_battle_data idiom.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_portraits_and_dump_tmp(uint32 target_race_id)
{
    void  *fp;
    uint32 iter;
    uint32 char_race;

    fp = fopen("FDICON.B24", "rb");
    if (fp == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, (union REGS *)&data_fd2_input_last_key_pressed,
                     (union REGS *)&data_fd2_input_last_key_pressed);
        printf("File 'FDICON.B24' error !!\n");
        exit(1);
    }

    data_fd2_chapter_char_spawn_pos_table = (char_spawn_pos_table *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_chapter_char_spawn_pos_table,
        data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE);

    for (iter = 0;
         (int)iter < (int)data_fd2_resource_field_char_record_count;
         iter++) {
        char_race = (uint32)*(uint8 *)((uint32)data_fd2_tile_event_data_table_ptr
                                       + iter * 0x1a + (offsetof(chapter_battle_setup, spawn_records) + offsetof(char_spawn_record, spawn_group)));
        if (char_race == target_race_id) {
            fd2_init_runtime_char_for_battle(iter, (uint32)fp);
        }
    }

    fclose(fp);
    free((void *)data_fd2_chapter_char_spawn_pos_table);
    data_fd2_chapter_char_spawn_pos_table = 0;

    fp = fopen("FD2.TMP", "wb");
    fwrite((void *)data_fd2_portrait_sprite_cache, 1, PORTRAIT_CACHE_SIZE, fp);
    fclose(fp);
}

/* ----------------------------------------------------------------
 * fd2_dialog_open_speaker_portrait @ 0x1956b  (~52 callers)
 *
 * Open a "speaker portrait + dialog box" and play its slide-down entry.
 *
 * Pipeline:
 *   1. Allocate three 64000-byte (320x200) render workspaces:
 *        slide_anim_accumulator  (0x53C5B) — slide scratch buffer
 *        slide_bg_snapshot       (0x53C5F) — primary VGA snapshot
 *        slide_composed_target   (0x53C63) — composite overlay
 *   2. memmove 0xA0000 -> snapshot (capture the current screen).
 *   3. memmove snapshot -> composed_target (overlay starts as the snapshot).
 *   4. fd2_assemble_dialog_frame_layered(composed_target, 320, 5, 0x70,
 *      0x13, 5) — draw a 0x13-wide x 5-tall dialog box at (5, 0x70).
 *   5. portrait_id -> dialog_active_portrait_blit_offset (0x53C67,
 *      mode-13h pixel offset):
 *        0x80 -> 0x10BB   0x81 -> 0x06AB   0x82 -> 0x0F63
 *        0x83 -> 0x0576   0x84 -> 0x0E3C   other -> 0x9017 (default)
 *   6. portrait_sprite_buffer (0x53A85) =
 *        fd2_load_dat_resource("DATO.DAT" @ 0x51A70, prev_buf, portrait_id)
 *   7. fd2_dialog_sprite_blit_mirrored(composed_target + blit_offset,
 *      portrait_sprite_buffer + *portrait_sprite_buffer, 320)
 *      — the buffer's first byte is the header size; skip past the header.
 *   8. 6-frame slide-down loop (frame_iter 5->0):
 *        fd2_slide_panel_down_step(frame_iter*0xD + 0x70,
 *                                  slide_anim_accumulator, composed_target)
 *
 * On return the screen carries the dialog box + portrait; the caller then
 * runs the text typewriter.
 *
 * portrait_id:
 *   0x80..0x84 = the 5 special story-character placements (fixed coords)
 *   other      = standard character portrait id; falls to the 0x9017 slot
 * ---------------------------------------------------------------- */
void fd2_dialog_open_speaker_portrait(uint32 portrait_id)
{
    uint32 frame_iter;
    uint32 y_offset;

    data_fd2_ui_slide_anim_accumulator_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_bg_snapshot_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);
    data_fd2_ui_slide_composed_target_buf_ptr = (uint8 *)malloc(SCREEN_SIZE);

    memmove((void *)data_fd2_ui_slide_bg_snapshot_buf_ptr,
            (void *)SCREEN_BASE, SCREEN_SIZE);
    memmove((void *)data_fd2_ui_slide_composed_target_buf_ptr,
            (void *)data_fd2_ui_slide_bg_snapshot_buf_ptr, SCREEN_SIZE);

    fd2_assemble_dialog_frame_layered(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_PITCH, 5, DIALOG_FRAME_BOTTOM_ROW, DIALOG_FRAME_COLS, DIALOG_FRAME_ROWS);

    if (portrait_id == UNIT_UNUSED_80) {
        data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 123, 13);
    } else if (portrait_id == UNIT_UNUSED_81) {
        data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 107, 5);
    } else if (portrait_id == UNIT_UNUSED_82) {
        data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 99, 12);
    } else if (portrait_id == UNIT_UNUSED_83) {
        data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 118, 4);
    } else if (portrait_id == UNIT_UNUSED_84) {
        data_fd2_dialog_active_portrait_blit_offset = PIXEL_ADDR(0, SCREEN_PITCH, 124, 11);
    } else {
        data_fd2_dialog_active_portrait_blit_offset = DIALOG_PORTRAIT_POS_BOTTOM;
    }

    data_fd2_portrait_sprite_buf_ptr = (uint8 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_dato_dat,
        (uint32)data_fd2_portrait_sprite_buf_ptr, portrait_id);

    fd2_dialog_sprite_blit_mirrored(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr
            + data_fd2_dialog_active_portrait_blit_offset,
        (uint32)(data_fd2_portrait_sprite_buf_ptr
                 + *data_fd2_portrait_sprite_buf_ptr),
        SCREEN_PITCH);

    for (frame_iter = 5; -1 < (int)frame_iter; frame_iter--) {
        y_offset = frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW;
        fd2_slide_panel_down_step(y_offset,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }
}

/* ----------------------------------------------------------------
 * fd2_load_and_fade_in_cinematic_image @ 0x1f81e  (1 caller)
 *
 * Loads a cinematic image palette, plays its ANI.DAT animation
 * sequence, then fades the screen to black. Used by the title attract
 * scroll to insert ANI animations (fd2_title_attract_and_main_menu, 3 sites).
 *
 * Steps:
 *   1. If palette_idx != -1: clear the mode-13h framebuffer
 *      (memset 0xA0000 = 0, 64000 bytes), then load FDOTHER.DAT
 *      entry palette_idx into data_fd2_vga_palette_data_ptr.
 *      (palette_idx == -1 keeps the current palette.)
 *   2. fd2_set_vga_palette_range(0, 0xff, 0) -- apply the palette at
 *      FULL brightness (3rd arg = darken-amount, 0 = no darkening).
 *   3. fd2_play_ani_file_animation_sequence(anim_idx, per_frame_delay, 0)
 *      -- render the cinematic (its ANI frames carry their own fade-in).
 *   4. Fall through into fd2_play_palette_fade_to_black @ 0x1f882,
 *      which ramps darken 0..0x3F (fade-OUT to black) and RETs. The
 *      fall-through's RET also returns from this function, so this is
 *      emitted as a direct tail-call to that function (fall-through tail
 *      pattern, shared fade-loop body; fade_to_black is a real,
 *      separately-emitted function with 22 callers).
 *
 * Params: anim_idx, per_frame_delay = passed through to
 * fd2_play_ani_file_animation_sequence; palette_idx = FDOTHER.DAT
 * palette resource index, or -1 to keep the current palette.
 * ---------------------------------------------------------------- */
void fd2_load_and_fade_in_cinematic_image(uint32 /* enum ani_animation */ anim_idx, uint32 per_frame_delay,
                                          uint32 palette_idx)
{
    if (palette_idx != (uint32)CINEMATIC_PALETTE_KEEP) {
        memset((void *)SCREEN_BASE, 0, SCREEN_SIZE);
        data_fd2_vga_palette_data_ptr = (vga_dac_color *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_vga_palette_data_ptr, palette_idx);
    }

    fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);
    fd2_play_ani_file_animation_sequence(anim_idx, per_frame_delay, 0);
    fd2_play_palette_fade_to_black();
}

/* ----------------------------------------------------------------
 * fd2_restore_portrait_cache_from_tmp @ 0x29117  (3 callers)
 *
 * Restores the portrait sprite cache (data_fd2_portrait_sprite_cache @ 0x53A61)
 * by reading the full 0x32A00-byte (~207KB) image back from FD2.TMP.
 * Symmetric read-back of the swap file written by
 * fd2_load_chapter_portraits_and_dump_tmp's fopen("FD2.TMP","wb")+
 * fwrite tail. Called after FIGANI combat cinematics that freed and
 * replaced the in-game portrait/tile caches; this re-loads the working
 * portrait set from the precomputed file written during chapter init.
 * Callers: fd2_execute_special_attack_skill, fd2_play_full_combat_cinematic,
 * fd2_play_spell_cast_sequence.
 *
 * void __cdecl, no params. fp is held in EBX (callee-saved) across the
 * malloc/fread; the __CHK(0x18) stack-probe prologue is compiler-injected.
 * Note the freshly malloc'd buffer is stored into data_fd2_portrait_sprite_cache
 * and reused as the fread destination (same pointer), so the cache global
 * is the read target.
 * ---------------------------------------------------------------- */
void fd2_restore_portrait_cache_from_tmp(void)
{
    void *fp;

    fp = fopen("FD2.TMP", "rb");
    data_fd2_portrait_sprite_cache = (uint8 *)malloc(PORTRAIT_CACHE_SIZE);
    fread((void *)data_fd2_portrait_sprite_cache, 1, PORTRAIT_CACHE_SIZE, fp);
    fclose(fp);
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_shop_item_ids @ 0x2d392  (1 caller)
 * (name is a misnomer: this loads the chapter-intro SHOP inventory
 *  item-id list, not a party roster -- rename pending.)
 *
 * Extract the active shop tier's item-id list for the chapter-intro shop
 * menu from the cached chapter-intro metadata entry
 * (data_fd2_chapter_intro_active_metadata_entry_ptr @ 0x54137) into the
 * caller's out_buf, stopping at the first 0xFF empty-slot sentinel or a
 * tier-specific cap. Returns the number of item ids written.
 *
 * Sole caller: fd2_run_chapter_intro_menu_main @ 0x2E341, which passes a
 * 12-byte stack buffer, stores the count in menu_visible_item_count, and
 * forwards the buffer to fd2_run_buy_item_menu as the shop item-id array.
 *
 * Shop tier (and thus which metadata sub-array to read) is selected by
 * data_fd2_chapter_intro_menu_cursor_state @ 0x5412B; the offsets index
 * the three shop arrays inside the chapter_intro_metadata_entry struct
 * (see fd2_get_chapter_intro_metadata_entry: +3 bWeapons[12], +0xF
 * bItems[8], +0x17 bMystery[8]):
 *   state == 1: cap = 0xC, source offset within metadata = 0x03 (weapons)
 *   state == 3: cap = 8,   source offset = 0x0F                  (items)
 *   else:       cap = 8,   source offset = 0x17                  (mystery)
 *
 * Bytes are item IDs with 0xFF as the empty-slot sentinel. The store index
 * (out_count) and the loop counter (iter) are tracked separately to mirror
 * the disassembly, but since 0xFF only breaks (never skips), out_count ==
 * iter at every step.
 * ---------------------------------------------------------------- */
int fd2_load_chapter_shop_item_ids(uint8 *out_buf)
{
    uint32 table_off;
    uint32 max_count;
    uint32 out_count;
    uint32 iter;
    uint32 src_byte;

    max_count = CHAPTER_SHOP_ITEM_SLOTS;
    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_WEAPON_SHOP) {
        max_count = CHAPTER_SHOP_WEAPON_SLOTS;
        table_off = offsetof(chapter_intro_metadata_entry, weapon_shop_items);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_ITEM_SHOP) {
        table_off = offsetof(chapter_intro_metadata_entry, item_shop_items);
    } else {
        table_off = offsetof(chapter_intro_metadata_entry, mystery_shop_items);
    }

    out_count = 0;
    for (iter = 0; (int)iter < (int)max_count; iter++) {
        src_byte = (uint32)data_fd2_chapter_intro_active_metadata_entry_ptr
                   + table_off + iter;
        if (*(uint8 *)src_byte == ITEM_ID_EMPTY) {
            break;
        }
        *(uint8 *)(out_buf + out_count) = *(uint8 *)src_byte;
        out_count++;
    }

    return (int)out_count;
}

/* ----------------------------------------------------------------
 * data_fd2_chapter_char_spawn_pos_table @ 0x53A59 (zero-init BSS)
 *
 * Spawn positions of the current chapter (char_spawn_pos_table):
 * FDFIELD.DAT resource chapter * 3 + 2. Loaded while the chapter places
 * its units -- fd2_init_runtime_char_for_battle reads positions[i] for
 * spawn record i, fd2_load_chapter_battle_data reads
 * positions[spawn_record_count + k] for the k-th player unit -- then
 * freed and cleared to 0.
 * ---------------------------------------------------------------- */
char_spawn_pos_table *data_fd2_chapter_char_spawn_pos_table;

/* ----------------------------------------------------------------
 * data_fd2_portrait_sprite_cache @ 0x53A61 (zero-init BSS)
 *
 * Sprite cache of the units' 24x24 FDICON.B24 sprites: malloc(0x32A00) by
 * fd2_load_portrait_to_cache, or reloaded whole from FD2.TMP by
 * fd2_restore_portrait_cache_from_tmp; freed on teardown. The first
 * PORTRAIT_CACHE_OFFSET_TABLE_SIZE bytes are 4-byte offsets, one per sprite,
 * PORTRAIT_CACHE_SLOT_FRAME_COUNT per cache slot, each counted from the start
 * of the buffer; the sprite data of the slots follows:
 *   sprite = base + *(int32 *)(base + (slot * 12 + frame) * 4)
 * ---------------------------------------------------------------- */
uint8 *data_fd2_portrait_sprite_cache;

/* ----------------------------------------------------------------
 * data_fd2_graphics_static_bg_buffer_ptr @ 0x53AFF (zero-init BSS)
 *
 * Base pointer to the heap-allocated static (non-animated) battle/chapter
 * background work buffer. NULL at program startup -- cleared by the CRT
 * BSS-zero loop -- then owned by fd2_load_chapter_background_layers, which on
 * each chapter load does free(old)/NULL then either malloc(bg_w*bg_h) (wide
 * parallax / text-scroll chapters) or assigns the result of
 * fd2_load_dat_resource("FDOTHER.DAT", idx) (single-sprite default path).
 * Read as a base address by:
 *   - fd2_composite_battle_tile_map: blit source for the background pass
 *     (src = ptr [+ scroll offset], strides 0x140 / 0x1CE / 0x198 / 0x138).
 *   - fd2_scroll_text_screen_up_by_lines: cylinder-scrolls the 0xC0-line x
 *     0x138-byte buffer in place via memmove from this base.
 * Stored/loaded as a full 32-bit dword everywhere (callers cast to void* / int
 * for the pointer arithmetic and free()); declared as a byte pointer, matching the
 * sibling data_fd2_graphics_animated_bg_buffer_ptr @ 0x53B03.
 * (sublabel @ .object2, 4 bytes.)
 * ---------------------------------------------------------------- */
uint8 *data_fd2_graphics_static_bg_buffer_ptr;

/* ----------------------------------------------------------------
 * data_fd2_graphics_animated_bg_buffer_ptr @ 0x53B03 (zero-init BSS)
 *
 * Base pointer to the heap-allocated animated background source buffer (the
 * 16-frame per-row-offset scroll source for the looping-water/lava chapters).
 * NULL at program startup -- cleared by the CRT BSS-zero loop -- then owned by
 * fd2_load_chapter_background_layers, which on each chapter load does
 * free(old)/NULL then, for animated chapters (9/0x18/0x19/0x1C/0x1D), assigns
 * malloc(64000) (a 320x200 work buffer). For the wide-parallax, text-scroll,
 * and 2-sprite widescreen paths it is left at NULL (the static buffer carries
 * the image), and the 2-sprite path also borrows this slot transiently to hold
 * each loaded FDOTHER sprite before free()/NULL.
 * Read as a base address by fd2_composite_battle_tile_map: on animated chapters
 * it is the destination of fd2_blit_buffer_with_per_row_offset, whose source is
 * data_fd2_graphics_static_bg_buffer_ptr, and the blit source (stride 0x140) for the background pass.
 * Stored/loaded as a full 32-bit dword everywhere (callers cast to
 * void* / ushort* for the pointer arithmetic and free()); declared as a byte pointer,
 * matching the sibling data_fd2_graphics_static_bg_buffer_ptr @ 0x53AFF.
 * (sublabel @ .object2, 4 bytes.)
 * ---------------------------------------------------------------- */
uint8 *data_fd2_graphics_animated_bg_buffer_ptr;

/* ----------------------------------------------------------------
 * data_fd2_resource_portrait_cache_id_list_base @ 0x53B17 (zero-init BSS)
 *
 * Parallel array of cached portrait IDs: id_list[k] == portrait_id of the
 * k-th slot in the portrait sprite cache. NULL/zero at program startup --
 * cleared by the CRT BSS-zero loop -- then filled at runtime by
 * fd2_load_portrait_to_cache, which writes id_list[portrait_cache_count]
 * on each first-time/append load and scans id_list[0 .. count-1] for a
 * cache hit. The writer/reader index this region with a 4-byte stride and
 * full dword (uint32) access: store is `*(uint32*)(base + k*4) = portrait_id`,
 * read is `CMP portrait_id, dword ptr [base + k*4]` (see fd2_load_portrait_to_cache
 * @ 0x1109d WRITE, @ 0x11129 READ, @ 0x11138 append). It is therefore a
 * uint32 array: one dword per cache slot.
 *
 * Capacity: the cache's frame-offset lookup table (0x780 bytes at the head of
 * the 200KB sprite buffer) holds 40 portraits x 12 sprites x 4 bytes, so the
 * engine's structural ceiling is 40 cached portraits; this parallel ID list
 * needs 40 uint32 entries = 160 bytes. (Ghidra typed it byte[40] = only the
 * first 10 entries; the reserved gap up to portrait_cache_count @ 0x53BDF is
 * 200 bytes, which absorbs the full 160-byte list in the original binary.)
 * (sublabel @ .object2.)
 * ---------------------------------------------------------------- */
uint32 data_fd2_resource_portrait_cache_id_list_base[40];

/* ----------------------------------------------------------------
 * data_fd2_resource_portrait_cache_count @ 0x53BDF (zero-init BSS)
 *
 * Runtime counter: number of portraits currently resident in the sprite
 * cache (data_fd2_portrait_sprite_cache @ 0x53A61). Range 0..40, where 40 is
 * the cache's structural capacity (frame-offset lookup table holds 40 x 12
 * sprites). Zero at program startup via the CRT BSS-zero loop; this zero is
 * the live signal for "cache empty / needs first-time alloc" inside
 * fd2_load_portrait_to_cache.
 *
 * Accessed as a single 32-bit scalar (full dword) by every caller:
 *   - fd2_load_portrait_to_cache @ 0x11090: `CMP dword ptr [0x53BDF],0` gate,
 *     append index `IMUL ..,dword ptr [0x53BDF],0xc`, post-increment
 *     `INC dword ptr [0x53BDF]` / `MOV EDX,[0x53BDF]; LEA EAX,[EDX+1]; MOV [0x53BDF],EAX`,
 *     and signed loop bound `for (i=0; i < (int)count; i++)`.
 *   - reset to 0 on cache rebuild: fd2_chapter_transition_menu @ 0x2CBB3,
 *     fd2_load_state_from_selected_slot @ 0x30377, and the other re-init
 *     writers (engine init, class-promotion / recruitment screens) all do
 *     `MOV dword ptr [0x53BDF],0`.
 * Declared uint32 (matches the dword access width); signed comparisons are
 * expressed with explicit (int) casts at the use sites (see above in this file).
 * (sublabel @ .object2.)
 * ---------------------------------------------------------------- */
int32 data_fd2_resource_portrait_cache_count;

/* ----------------------------------------------------------------
 * data_fd2_resource_portrait_cache_buffer_used @ 0x539EC (zero-init BSS)
 *
 * Running write cursor into the portrait sprite cache buffer
 * (data_fd2_portrait_sprite_cache @ 0x53A61): the byte offset of the
 * end of the packed sprite payload, i.e. where the next appended
 * portrait's sprite bytes start. Zero at program startup via the CRT
 * BSS-zero loop; never relies on the initializer at runtime because
 * fd2_load_portrait_to_cache seeds it on the first-time fill before any
 * append read.
 *
 * Accessed as a single 32-bit scalar (full dword), only by
 * fd2_load_portrait_to_cache:
 *   - first-time init @ 0x1110b: `MOV [0x539EC],EAX` (= data_size + 0x780,
 *     where 0x780 is the head frame-offset lookup table size).
 *   - append fread dest @ 0x1115f: `ADD EAX,dword ptr [0x539EC]`
 *     (cache_base + used = where the new portrait's sprites are read).
 *   - append per-frame offset @ 0x11178: `MOV EBX,dword ptr [0x539EC]`.
 *   - append advance @ 0x1119c: `ADD dword ptr [0x539EC],EAX`
 *     (used += data_size).
 * Holds a non-negative buffer byte-offset; declared uint32 to match the
 * dword access width. (sublabel @ .object2, 4 bytes.)
 * ---------------------------------------------------------------- */
uint32 data_fd2_resource_portrait_cache_buffer_used;

/* ----------------------------------------------------------------
 * data_fd2_resource_last_loaded_resource_size @ 0x53BFF (zero-init BSS)
 *
 * Byte size of the most recently loaded DAT resource, computed and cached
 * by fd2_load_dat_resource on every load. Zero at program startup via the
 * CRT BSS-zero loop; never relies on the initializer at runtime because the
 * loader always writes it before any read (it is set = end - start from the
 * archive's 8-byte [start,end] offset pair, then immediately consumed as the
 * malloc / fread size in the same call).
 *
 * Accessed as a single 32-bit scalar (full dword) everywhere:
 *   - fd2_load_dat_resource @ 0x1123c: `SUB EAX,EDI; MOV [0x53BFF],EAX`
 *     (store size = header[1] - header[0]); then `PUSH dword ptr [0x53BFF]`
 *     @ 0x1124a (malloc arg) and @ 0x11285 (fread byte-count arg).
 *   - fd2_set_bgm_track_with_fade @ 0x25a07: `PUSH dword ptr [0x53BFF]`
 *     passed as the size arg to fd2_dpmi_lock_size(buf, size) to DPMI-lock
 *     the just-loaded FDMUS sequence.
 * Holds a non-negative resource byte-count; declared uint32 to match the
 * dword access width and its use as a malloc/fread/lock size.
 * (sublabel @ .object2, 4 bytes.)
 * ---------------------------------------------------------------- */
uint32 data_fd2_resource_last_loaded_resource_size;

/*
 * rsrc.c — chapter resource loading (background layers, battle data)
 */

#include "fd2.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dos.h>

/* ----------------------------------------------------------------
 * fd2_load_dat_resource @ 0x111BA
 *
 * Load one resource of a packed DAT file (FDTXT, FDOTHER, FDFIELD,
 * FDSHAP, DATO, FDMUS...) into a newly allocated buffer and return the
 * buffer.
 *
 * A DAT file is a 6-byte header, a table of 32-bit file offsets that
 * starts at DAT_OFFSET_TABLE_POS, and the resources themselves. Entry
 * index of the table is where the resource starts and entry index + 1
 * is where it ends; index is not checked against the table.
 *
 * fname is the file name. buf, when not 0, is a buffer to free first:
 * callers pass the pointer they are about to overwrite with the result. The
 * size of the resource is left in
 * data_fd2_resource_last_loaded_resource_size.
 *
 * A file that cannot be opened, or a resource that cannot be allocated,
 * prints a message and ends the program with exit(1). The original
 * jumps to the exit(1) of fd2_load_save_and_init_engine for this
 * (0x11200, 0x11273 -> 0x1005E); the call is written out here.
 * ---------------------------------------------------------------- */
uint32 fd2_load_dat_resource(uint32 fname, uint32 buf, uint32 index)
{
    FILE *fp;
    int32  start;

    if (buf != 0) {
        free((void *)buf);
    }

    fp = fopen((char *)fname, "rb");
    if (fp == NULL) {
        printf("\n\n File not found %s!!! \n\n", (char *)fname);
        exit(1);
    }

    /* The two table entries that bound the resource; buf is used for
     * them and for the result as well, as in the original (EBX: 0x111C7,
     * 0x1120C, 0x11258). */
    buf = (uint32)malloc(2 * sizeof(uint32));
    fseek(fp, (long)(index * 4 + DAT_OFFSET_TABLE_POS), SEEK_SET);
    fread((void *)buf, 1, 2 * sizeof(uint32), fp);
    start = ((int32 *)buf)[0];
    data_fd2_resource_last_loaded_resource_size =
        (uint32)(((int32 *)buf)[1] - start);
    free((void *)buf);

    buf = (uint32)malloc(data_fd2_resource_last_loaded_resource_size);
    if (buf == 0) {
        printf("Out of Memory at Load %s Number:%d!!\n", (char *)fname, index);
        exit(1);
    }

    fseek(fp, (long)start, SEEK_SET);
    fread((void *)buf, 1, data_fd2_resource_last_loaded_resource_size, fp);
    fclose(fp);
    return buf;
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_background_layers @ 0x10652
 *
 * Load the backdrop that the battle map of the current chapter is
 * drawn over, from FDOTHER.DAT. Both backdrop buffers
 * (data_fd2_graphics_static_bg_buffer_ptr and
 * data_fd2_graphics_animated_bg_buffer_ptr) are freed and cleared
 * first; what is loaded depends on data_fd2_chapter_current_chapter_id:
 *
 *   CH10, CH25, CH26  The picture FDOTHER_CH10_BG is loaded as it is
 *                     stored into the static buffer, and the animated
 *                     buffer becomes a SCREEN_SIZE work buffer.
 *   CH29, CH30        The same with FDOTHER_CH29_BG.
 *   CH18, CH22, CH23, CH28
 *                     A scrolling backdrop wider and taller than the
 *                     view. The static buffer is allocated at its
 *                     decoded size (PARALLAX_BG_WIDTH_* by
 *                     PARALLAX_BG_HEIGHT_*) and the picture is decoded
 *                     into it in two halves: the resource
 *                     FDOTHER_CHxx_BG_TOP at row 0 and the next
 *                     resource at row height / 2. The animated buffer
 *                     only holds each half while it is decoded and is
 *                     left 0.
 *   CH24              The forest picture FDOTHER_CH24_BG, decoded into a
 *                     static buffer of BATTLE_VIEW_PITCH by
 *                     BATTLE_VIEW_HEIGHT bytes; the animated buffer is left
 *                     0. The picture is then scrolled down once, by the row
 *                     count in effect (fd2_scroll_static_bg_down_by_rows
 *                     with STATIC_BG_SCROLL_RUN).
 *   any other chapter Nothing is loaded; both buffers stay 0.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_background_layers(void)
{
    int    bg_width;
    int    bg_height;
    uint8  /* enum fdother_resource */ top_idx;
    uint32 half_idx;
    uint32 bottom;

    bg_width = PARALLAX_BG_WIDTH_CH18_CH28;
    bg_height = PARALLAX_BG_HEIGHT_CH18;
    top_idx = FDOTHER_CH18_BG_TOP;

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
        data_fd2_graphics_static_bg_buffer_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, FDOTHER_CH10_BG);
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)malloc(SCREEN_SIZE);
    } else if (data_fd2_chapter_current_chapter_id == CH18 ||
               data_fd2_chapter_current_chapter_id == CH22 ||
               data_fd2_chapter_current_chapter_id == CH23 ||
               data_fd2_chapter_current_chapter_id == CH28) {
        /* CH18 keeps the size and resource set at the top. */
        if (data_fd2_chapter_current_chapter_id == CH22) {
            bg_width = PARALLAX_BG_WIDTH_CH22_CH23;
            bg_height = PARALLAX_BG_HEIGHT_CH22;
            top_idx = FDOTHER_CH22_BG_TOP;
        } else if (data_fd2_chapter_current_chapter_id == CH23) {
            bg_width = PARALLAX_BG_WIDTH_CH22_CH23;
            bg_height = PARALLAX_BG_HEIGHT_CH23;
            top_idx = FDOTHER_CH23_BG_TOP;
        } else if (data_fd2_chapter_current_chapter_id == CH28) {
            bg_height = PARALLAX_BG_HEIGHT_CH28;
            top_idx = FDOTHER_CH28_BG_TOP;
        }

        data_fd2_graphics_static_bg_buffer_ptr =
            (uint8 *)malloc(bg_width * bg_height);

        half_idx = top_idx;
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_animated_bg_buffer_ptr, half_idx);
        fd2_rle_blit_sprite((uint32)data_fd2_graphics_animated_bg_buffer_ptr, 0, 0,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, bg_width, RLE_PALETTE_OP_PASSTHROUGH);

        bottom = fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_animated_bg_buffer_ptr, half_idx + 1);
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)bottom;
        fd2_rle_blit_sprite(bottom, 0, bg_height / 2,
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
        fd2_scroll_static_bg_down_by_rows(STATIC_BG_SCROLL_RUN);
        return;
    } else if (data_fd2_chapter_current_chapter_id == CH29 ||
               data_fd2_chapter_current_chapter_id == CH30) {
        data_fd2_graphics_static_bg_buffer_ptr = (uint8 *)fd2_load_dat_resource(
            (uint32)data_fd2_string_resource_filename_fdother_dat,
            (uint32)data_fd2_graphics_static_bg_buffer_ptr, FDOTHER_CH29_BG);
        data_fd2_graphics_animated_bg_buffer_ptr = (uint8 *)malloc(SCREEN_SIZE);
    }
}

/* ----------------------------------------------------------------
 * fd2_load_portrait_to_cache @ 0x11019
 *
 * Make sure the sprites of one portrait of FDICON.B24 are in the sprite
 * cache (data_fd2_portrait_sprite_cache) and return the cache slot that
 * holds them. portrait_id selects the PORTRAIT_CACHE_SLOT_FRAME_COUNT
 * consecutive sprites of the file that start at sprite
 * portrait_id * PORTRAIT_CACHE_SLOT_FRAME_COUNT. fp is the open file, a
 * FILE *.
 *
 * Every call first reads the offset table of the file into a temporary
 * buffer and takes the file offsets of the portrait's sprites and the
 * entry after them, which is where their data ends. Then:
 *
 *   - No slot is in use (data_fd2_resource_portrait_cache_count is 0):
 *     the cache buffer is allocated, the sprite data is read to
 *     PORTRAIT_CACHE_OFFSET_TABLE_SIZE in it, right after the cache's
 *     own offset table, and the result is slot 0.
 *   - portrait_id is in data_fd2_resource_portrait_cache_id_list_base:
 *     the result is its slot and nothing changes.
 *   - Otherwise the sprite data is read to the end of the data already
 *     in the cache (data_fd2_resource_portrait_cache_buffer_used) and
 *     the result is the next slot.
 *
 * A new slot gets portrait_id in the id list and its
 * PORTRAIT_CACHE_SLOT_FRAME_COUNT entries of the cache's offset table:
 * where each sprite starts, counted from the start of the cache buffer.
 *
 * Nothing is checked: not the results of malloc, fseek and fread, not
 * the slot count against PORTRAIT_CACHE_SLOT_CAPACITY, and not the data
 * against PORTRAIT_CACHE_SIZE. The buffer read from the file holds
 * PORTRAIT_FILE_SPRITE_COUNT entries, so for the last portrait of the
 * file (139) the entry after its sprites is read from past the end of
 * the buffer; the file itself has that entry (the file size).
 * ---------------------------------------------------------------- */
int fd2_load_portrait_to_cache(uint32 portrait_id, uint32 fp)
{
    int32  sprite_file_offsets[PORTRAIT_CACHE_SLOT_FRAME_COUNT + 1];
    int32  sprite_data_size;
    int32 *file_offset_table;
    /* A variable, not the constant at each use: the original loads 0x780
     * into EDI once (0x1102E) and adds the register (0x110D6, 0x110EB,
     * 0x11109). */
    int    first_slot_data_start = PORTRAIT_CACHE_OFFSET_TABLE_SIZE;
    int    i;
    int    slot;

    fseek((FILE *)fp, PORTRAIT_FILE_HEADER_SIZE, SEEK_SET);
    file_offset_table = (int32 *)malloc(PORTRAIT_FILE_OFFSET_TABLE_SIZE);
    fread(file_offset_table, 1, PORTRAIT_FILE_OFFSET_TABLE_SIZE, (FILE *)fp);
    for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT + 1; i++) {
        sprite_file_offsets[i] =
            file_offset_table[portrait_id * PORTRAIT_CACHE_SLOT_FRAME_COUNT + i];
    }
    sprite_data_size = sprite_file_offsets[PORTRAIT_CACHE_SLOT_FRAME_COUNT] - sprite_file_offsets[0];
    free(file_offset_table);

    if (data_fd2_resource_portrait_cache_count == 0) {
        data_fd2_resource_portrait_cache_id_list_base[0] = portrait_id;
        data_fd2_portrait_sprite_cache = (uint8 *)malloc(PORTRAIT_CACHE_SIZE);
        fseek((FILE *)fp, sprite_file_offsets[0], SEEK_SET);
        /* The destination of this fread and of the one below is integer
         * arithmetic on the cache pointer: written as pointer arithmetic,
         * the registers of the loops come out different from the original
         * (0x110D1-0x110D8, 0x1115A-0x11165). */
        fread((void *)((uint32)data_fd2_portrait_sprite_cache + first_slot_data_start), 1,
              sprite_data_size, (FILE *)fp);
        for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT; i++) {
            ((int32 *)data_fd2_portrait_sprite_cache)[i] =
                sprite_file_offsets[i] - sprite_file_offsets[0] + first_slot_data_start;
        }
        data_fd2_resource_portrait_cache_count++;
        data_fd2_resource_portrait_cache_buffer_used = sprite_data_size + first_slot_data_start;
        return 0;
    }

    for (i = 0; i < data_fd2_resource_portrait_cache_count; i++) {
        if (portrait_id == data_fd2_resource_portrait_cache_id_list_base[i]) {
            return i;
        }
    }
    data_fd2_resource_portrait_cache_id_list_base[i] = portrait_id;
    fseek((FILE *)fp, sprite_file_offsets[0], SEEK_SET);
    fread((void *)((uint32)data_fd2_portrait_sprite_cache
                   + data_fd2_resource_portrait_cache_buffer_used),
          1, sprite_data_size, (FILE *)fp);
    for (i = 0; i < (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT; i++) {
        /* The slot's row of the cache's offset table, written as byte
         * arithmetic on the cache pointer where the first slot's loop
         * above indexes it as an int32 array, and with the stride as the
         * literal 4: with both loops in one form, or with sizeof(int32)
         * here, the compiler allocates the registers of the whole function
         * differently from the original (0x1106A-0x11073,
         * 0x11172-0x1118F, 0x111A2-0x111B0). */
        *(int32 *)(data_fd2_portrait_sprite_cache
                   + (data_fd2_resource_portrait_cache_count * PORTRAIT_CACHE_SLOT_FRAME_COUNT + i) * 4) =
            data_fd2_resource_portrait_cache_buffer_used
            + (sprite_file_offsets[i] - sprite_file_offsets[0]);
    }
    data_fd2_resource_portrait_cache_buffer_used += sprite_data_size;
    /* Not slot = count++: the original loads the count, stores it plus 1
     * with LEA and returns the loaded value (0x111A2-0x111B0). */
    slot = data_fd2_resource_portrait_cache_count;
    data_fd2_resource_portrait_cache_count = slot + 1;
    return slot;
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_battle_data @ 0x1088D
 *
 * Load everything the battle of one chapter needs and build the battle
 * unit array. chapter_id is the chapter index (CH01 = 0).
 *
 *   1. fd2_load_chapter_background_layers.
 *   2. FDTXT.DAT resource chapter_id + 1: the text of the chapter.
 *   3. The three FDFIELD.DAT resources of the chapter: spawn position
 *      table, battle setup and tile map; the map size is copied from
 *      the tile map header.
 *   4. The two FDSHAP.DAT resources of the tile set named by the battle
 *      setup: tile images and tile attributes.
 *   5. fd2_battle_reset_tile_transient_state on the new map.
 *   6. The party slot count and spawn record count are copied from the
 *      battle setup; the unit count starts as the party slot count.
 *   7. The sprite cache and the old unit array are freed, and a unit
 *      array of BATTLE_CHAR_CAPACITY records is allocated.
 *   8. The first party_slot_count records are filled from the party
 *      roster in order, one roster member per slot, each placed at the
 *      next spawn position after the positions of the spawn records
 *      and given its sprites, TEAM_PLAYER, no drop and no status. A
 *      slot becomes an empty record marked CHARFLAG_DEAD when the
 *      roster has run out, and also slot
 *      BATTLE_SLOT_RESERVED_FOR_TINO before CH14 when the roster
 *      member that would go there is not 鐵諾: that slot is kept for
 *      him, and the member goes to the next slot.
 *   9. The spawn position table is freed, and
 *      fd2_load_chapter_portraits_and_dump_tmp(0) places the units of
 *      spawn group 0.
 *
 * When the unit array cannot be allocated or FDICON.B24 cannot be
 * opened, the screen is put back in text mode, a message is printed
 * and the program ends with exit(1). The original jumps to the printf
 * and exit(1) at the end of fd2_load_save_and_init_engine for this
 * (0x10A06, 0x10A56 -> 0x10056); the two calls are written out here.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_battle_data(uint32 /* enum chapter_id */ chapter_id)
{
    int    roster_used;
    FILE  *fdicon_fp;
    uint32 fdfield_first;
    uint32 fdshap_first;
    runtime_char *unit;
    const uint8 *spawn_pos;
    const runtime_char *member;
    int    slot;
    uint32 x;
    uint32 y;

    roster_used = 0;
    fd2_load_chapter_background_layers();

    data_fd2_current_chapter_text_ptr = (int16 *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdtxt_dat,
        (uint32)data_fd2_current_chapter_text_ptr, chapter_id + 1);

    fdfield_first = chapter_id * FDFIELD_RESOURCES_PER_CHAPTER;
    data_fd2_chapter_char_spawn_pos_table = (char_spawn_pos_table *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_chapter_char_spawn_pos_table, fdfield_first + FDFIELD_SPAWN_POS_TABLE);
    data_fd2_tile_event_data_table_ptr = (chapter_battle_setup *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_tile_event_data_table_ptr, fdfield_first + FDFIELD_BATTLE_SETUP);
    data_fd2_battle_tile_map_ptr = (battle_tile_map *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_battle_tile_map_ptr, fdfield_first);

    data_fd2_battle_map_width_tiles =
        (int)data_fd2_battle_tile_map_ptr->width;
    data_fd2_battle_map_height_tiles =
        (int)data_fd2_battle_tile_map_ptr->height;

    fdshap_first = data_fd2_tile_event_data_table_ptr->tile_set_id * FDSHAP_RESOURCES_PER_TILE_SET;
    data_fd2_battle_scene_tile_gfx_ptr = (void *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_battle_scene_tile_gfx_ptr, fdshap_first);
    data_fd2_tile_attribute_flags_buffer_ptr = (tile_attribute *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdshap_dat,
        (uint32)data_fd2_tile_attribute_flags_buffer_ptr, fdshap_first + FDSHAP_TILE_ATTRIBUTES);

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

    data_fd2_battle_runtime_char_array_ptr =
        (runtime_char *)malloc(BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);
    if (data_fd2_battle_runtime_char_array_ptr == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs,
               &data_fd2_input_int16_regs);
        printf(data_fd2_string_chapter_battle_oom_msg_runtime_char);
        exit(1);
    }
    unit = data_fd2_battle_runtime_char_array_ptr;

    data_fd2_resource_portrait_cache_count = 0;
    fdicon_fp = fopen("FDICON.B24", "rb");
    if (fdicon_fp == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs,
               &data_fd2_input_int16_regs);
        printf(data_fd2_string_field_map_fdicon_not_found_err);
        exit(1);
    }

    /* positions[spawn_record_count]: the party's positions follow the
     * one position of each spawn record. Read a byte at a time, the low
     * byte of x and of y (0x10A83, 0x10A86). */
    spawn_pos = data_fd2_resource_field_char_record_count * sizeof(char_spawn_pos)
        + (const uint8 *)data_fd2_chapter_char_spawn_pos_table
        + offsetof(char_spawn_pos_table, positions);
    member = (const runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;

    for (slot = 0; slot < data_fd2_battle_party_slot_count; slot++) {
        if (((int)chapter_id < (int)CH14 && slot == BATTLE_SLOT_RESERVED_FOR_TINO
             && member->char_id != CHAR_TINO)
            || roster_used >= data_fd2_shared_menu_party_member_count) {
            memset(unit, 0, RUNTIME_CHAR_SIZE);
            unit->flags = CHARFLAG_DEAD;
        } else {
            memmove(unit, member, RUNTIME_CHAR_SIZE);
            x = spawn_pos[offsetof(char_spawn_pos, x)];
            y = spawn_pos[offsetof(char_spawn_pos, y)];
            unit->pos_x = (uint8)x;
            unit->pos_y = (uint8)y;
            spawn_pos += sizeof(char_spawn_pos);
            unit->sprite_slot = (uint8)fd2_load_portrait_to_cache(
                (uint32)unit->form_id, (uint32)fdicon_fp);
            unit->facing = 0;
            unit->walk_phase = 0;
            unit->team = TEAM_PLAYER;
            unit->drop.kind = DROP_NONE;
            memset(unit->status_turns, 0, sizeof(unit->status_turns));
            fd2_recalculate_combat_stats(slot);
            member++;
            roster_used++;
        }
        unit++;
    }

    fclose(fdicon_fp);
    free((void *)data_fd2_chapter_char_spawn_pos_table);
    data_fd2_chapter_char_spawn_pos_table = 0;
    fd2_load_chapter_portraits_and_dump_tmp(0);
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_portraits_and_dump_tmp @ 0x10B4E
 *
 * Place the units of one spawn group on the battle map, then write the
 * sprite cache to FD2.TMP.
 *
 * spawn_group is compared with the spawn_group byte of every spawn
 * record of the chapter's battle setup; each record that has this
 * value is placed by fd2_init_runtime_char_for_battle. Group 0 is the
 * units present when the battle starts
 * (fd2_load_chapter_battle_data); chapter events and chapter-end
 * scripts pass other values to add units during the battle.
 *
 * The spawn position table that fd2_init_runtime_char_for_battle reads
 * is loaded again from FDFIELD.DAT for the current chapter and freed
 * afterwards. FDICON.B24 is opened for the sprites of the new units.
 * After the units are placed, the whole sprite cache
 * (PORTRAIT_CACHE_SIZE bytes) is written to FD2.TMP, from which
 * fd2_restore_portrait_cache_from_tmp reads it back. The result of
 * opening FD2.TMP is not checked.
 *
 * When FDICON.B24 cannot be opened, the screen is put back in text
 * mode, a message is printed and the program ends with exit(1). The
 * original jumps to the printf and exit(1) at the end of
 * fd2_load_save_and_init_engine for this (0x10B99 -> 0x10056); the two
 * calls are written out here.
 * ---------------------------------------------------------------- */
void fd2_load_chapter_portraits_and_dump_tmp(uint32 spawn_group)
{
    FILE *fp;
    int spawn_idx;
    const char_spawn_record *record;

    fp = fopen("FDICON.B24", "rb");
    if (fp == NULL) {
        data_fd2_input_int16_regs.w.ax = VIDEO_MODE_TEXT_80X25;
        int386(INT_BIOS_VIDEO, &data_fd2_input_int16_regs,
               &data_fd2_input_int16_regs);
        printf("File 'FDICON.B24' error !!\n");
        exit(1);
    }

    data_fd2_chapter_char_spawn_pos_table = (char_spawn_pos_table *)fd2_load_dat_resource(
        (uint32)data_fd2_string_resource_filename_fdfield_dat,
        (uint32)data_fd2_chapter_char_spawn_pos_table,
        data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE);

    for (spawn_idx = 0; spawn_idx < data_fd2_resource_field_char_record_count; spawn_idx++) {
        /* spawn_records[spawn_idx], formed as the original does: the
         * index times the record size plus the setup pointer, then the
         * offset of spawn_records (0x10BD4-0x10BE4). */
        record = (const char_spawn_record *)(
            spawn_idx * sizeof(char_spawn_record)
            + (const uint8 *)data_fd2_tile_event_data_table_ptr);
        record = (const char_spawn_record *)(
            (const uint8 *)record + offsetof(chapter_battle_setup, spawn_records));
        if (record->spawn_group == spawn_group) {
            fd2_init_runtime_char_for_battle(spawn_idx, (uint32)fp);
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
 * fd2_dialog_open_speaker_portrait @ 0x1956B
 *
 * Open the dialog box with the speaker's portrait at the bottom of the
 * screen, sliding it in from below.
 *
 * Three SCREEN_SIZE buffers are allocated and left for the function
 * that slides the box out again and frees them
 * (fd2_close_battle_dialog_with_slide_out,
 * fd2_close_intro_dialog_with_slide_out):
 * data_fd2_ui_slide_anim_accumulator_buf_ptr is the work buffer of the
 * slide, data_fd2_ui_slide_bg_snapshot_buf_ptr keeps the screen as it
 * was, and data_fd2_ui_slide_composed_target_buf_ptr holds that screen
 * with the box and the portrait drawn on it.
 *
 * The box is the DIALOG_FRAME_COLS by DIALOG_FRAME_ROWS frame at
 * column 5 of row DIALOG_FRAME_BOTTOM_ROW. portrait_id is the DATO.DAT
 * resource of the portrait; it is loaded into
 * data_fd2_portrait_sprite_buf_ptr and its first frame (the buffer's
 * first byte is the offset of the frame) is drawn mirrored at
 * data_fd2_dialog_active_portrait_blit_offset. The offset is
 * DIALOG_PORTRAIT_POS_BOTTOM, except for the five ids UNIT_UNUSED_80
 * to UNIT_UNUSED_84, the speakers of the chapter-intro menus, which
 * are drawn at fixed positions in the upper part of the screen.
 *
 * The slide is six frames: fd2_slide_panel_down_step with the box
 * DIALOG_SLIDE_ROWS_PER_FRAME rows lower for each frame still to come,
 * the last one at DIALOG_FRAME_BOTTOM_ROW.
 * ---------------------------------------------------------------- */
void fd2_dialog_open_speaker_portrait(uint32 portrait_id)
{
    int frame;
    uint8 *sprite;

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

    sprite = data_fd2_portrait_sprite_buf_ptr + *data_fd2_portrait_sprite_buf_ptr;
    fd2_dialog_sprite_blit_mirrored(
        (uint32)data_fd2_ui_slide_composed_target_buf_ptr
            + data_fd2_dialog_active_portrait_blit_offset,
        (uint32)sprite, SCREEN_PITCH);

    for (frame = 5; frame >= 0; frame--) {
        fd2_slide_panel_down_step(
            frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW,
            (uint32)data_fd2_ui_slide_anim_accumulator_buf_ptr,
            (uint32)data_fd2_ui_slide_composed_target_buf_ptr);
    }
}

/* ----------------------------------------------------------------
 * fd2_load_and_fade_in_cinematic_image @ 0x1F81E
 *
 * Play one ANI.DAT animation at full brightness and then fade the
 * screen to black. The title attract scroll uses it for the animations
 * it inserts.
 *
 * palette_idx is the FDOTHER.DAT resource of the palette to play it
 * with: the screen is cleared and the palette loaded into
 * data_fd2_vga_palette_data_ptr first. CINEMATIC_PALETTE_KEEP skips
 * both and keeps the screen and the palette as they are. The palette is
 * then applied undimmed (fd2_set_vga_palette_range with amount 0).
 * anim_idx and per_frame_delay (milliseconds per frame) are passed to
 * fd2_play_ani_file_animation_sequence, with 0 as its third argument.
 *
 * The original has no call for the fade: the function ends without a
 * RET and runs on into fd2_play_palette_fade_to_black, which follows it
 * (0x1F87F -> 0x1F882). The call below does the same thing.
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
 * fd2_restore_portrait_cache_from_tmp @ 0x29117
 *
 * Allocate a new portrait sprite cache (data_fd2_portrait_sprite_cache,
 * PORTRAIT_CACHE_SIZE bytes) and fill it from FD2.TMP, the copy of the
 * whole cache that fd2_load_save_and_init_engine and
 * fd2_load_chapter_portraits_and_dump_tmp write.
 *
 * The combat and spell cinematics free the cache before they load their
 * own graphics; fd2_play_full_combat_cinematic,
 * fd2_execute_special_attack_skill and fd2_play_spell_cast_sequence call
 * this at the end to bring it back. Neither the fopen nor the malloc
 * result is checked.
 * ---------------------------------------------------------------- */
void fd2_restore_portrait_cache_from_tmp(void)
{
    FILE *fp;

    fp = fopen("FD2.TMP", "rb");
    data_fd2_portrait_sprite_cache = (uint8 *)malloc(PORTRAIT_CACHE_SIZE);
    fread((void *)data_fd2_portrait_sprite_cache, 1, PORTRAIT_CACHE_SIZE, fp);
    fclose(fp);
}

/* ----------------------------------------------------------------
 * fd2_load_chapter_shop_item_ids @ 0x2D392  (1 caller)
 *
 * Copies the goods list of the shop chosen on the town menu out of the
 * current town's chapter-intro metadata entry
 * (data_fd2_chapter_intro_active_metadata_entry_ptr) into out_buf and
 * returns how many item ids it copied. The shop is picked by
 * data_fd2_ui_town_menu_cursor:
 *   TOWN_MENU_WEAPON_SHOP: weapon_shop_items, at most
 *                          CHAPTER_SHOP_WEAPON_SLOTS (12) ids
 *   TOWN_MENU_ITEM_SHOP:   item_shop_items, at most
 *                          CHAPTER_SHOP_ITEM_SLOTS (8) ids
 *   any other option:      mystery_shop_items, at most
 *                          CHAPTER_SHOP_ITEM_SLOTS (8) ids
 * The copy stops early at the first ITEM_ID_EMPTY (0xFF) slot, which is
 * not copied.
 *
 * out_buf: buffer of at least CHAPTER_SHOP_WEAPON_SLOTS bytes. The sole
 * caller, fd2_run_chapter_intro_menu_main (call at 0x2E4E9), passes a
 * 12-byte stack buffer and hands it to fd2_run_buy_item_menu as the
 * shop's item-id list.
 *
 * The original reloads the metadata entry pointer and reads the source
 * byte twice on every iteration (0x2D3E4-0x2D3ED compare, 0x2D3D9 copy);
 * the two dereferences of src below reproduce that. In the original the
 * epilogue at 0x2D3F8 is shared through JMPs by four menu loops
 * (fd2_party_roster_class_select_loop, fd2_save_slot_selector_ui,
 * fd2_revive_member_select_loop, fd2_promote_member_select_loop), a
 * compiler tail merge; each keeps its own epilogue in src/.
 * ---------------------------------------------------------------- */
int fd2_load_chapter_shop_item_ids(uint8 *out_buf)
{
    uint32 list_offset;
    int list_len;
    int count;
    int i;
    const uint8 *src;

    list_len = CHAPTER_SHOP_ITEM_SLOTS;
    if (data_fd2_ui_town_menu_cursor == TOWN_MENU_WEAPON_SHOP) {
        list_len = CHAPTER_SHOP_WEAPON_SLOTS;
        list_offset = offsetof(chapter_intro_metadata_entry, weapon_shop_items);
    } else if (data_fd2_ui_town_menu_cursor == TOWN_MENU_ITEM_SHOP) {
        list_offset = offsetof(chapter_intro_metadata_entry, item_shop_items);
    } else {
        list_offset = offsetof(chapter_intro_metadata_entry, mystery_shop_items);
    }

    count = 0;
    for (i = 0; i < list_len; i++) {
        src = (const uint8 *)data_fd2_chapter_intro_active_metadata_entry_ptr
              + list_offset + i;
        if (*src == ITEM_ID_EMPTY) {
            break;
        }
        out_buf[count] = *src;
        count++;
    }

    return count;
}

/* data_fd2_chapter_char_spawn_pos_table @ 0x53A59
 *
 * Spawn positions of the current chapter: FDFIELD.DAT resource
 * chapter * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE.
 * positions[i] belongs to spawn record i (fd2_init_runtime_char_for_battle);
 * the positions of the player units follow those of the spawn records
 * (fd2_load_chapter_battle_data, 0x10A5B-0x10A6A). Only the low byte of x and
 * of y is read.
 *
 * Held only for a short time: each function that loads it frees it and sets it
 * back to 0 before it returns. */
char_spawn_pos_table *data_fd2_chapter_char_spawn_pos_table;

/* data_fd2_portrait_sprite_cache @ 0x53A61
 *
 * Cache of the 24x24 map sprites (FDICON.B24) of the units in use, not of the
 * dialog portraits: PORTRAIT_CACHE_SIZE bytes, allocated and filled by
 * fd2_load_portrait_to_cache.
 *
 * The buffer starts with a table of int32 offsets, PORTRAIT_CACHE_SLOT_FRAME_COUNT
 * per cache slot, each counted from the start of the buffer to one RLE sprite.
 * The sprite data starts at PORTRAIT_CACHE_OFFSET_TABLE_SIZE:
 *   sprite = base + ((int32 *)base)[slot * PORTRAIT_CACHE_SLOT_FRAME_COUNT + frame]
 *
 * fd2_play_full_combat_cinematic, fd2_play_spell_cast_sequence and
 * fd2_execute_special_attack_skill free the buffer without clearing this pointer;
 * at their end fd2_restore_portrait_cache_from_tmp allocates it again and reads the
 * whole content back from FD2.TMP. */
uint8 *data_fd2_portrait_sprite_cache;

/* data_fd2_graphics_static_bg_buffer_ptr @ 0x53AFF
 *
 * Backdrop picture that the battle map of the current chapter is drawn over;
 * 0 in chapters without one. fd2_load_chapter_background_layers replaces it for
 * each chapter. What it points at depends on the chapter:
 *   - CH10, CH25, CH26, CH29, CH30: the FDOTHER.DAT resource as stored, a 4-byte
 *     header and rows of SCREEN_PITCH bytes; it is only the source of the wave
 *     effect in data_fd2_graphics_animated_bg_buffer_ptr (0x4EB96-0x4EBBC).
 *   - CH18, CH22, CH23, CH28: decoded pixels, PARALLAX_BG_WIDTH_* by
 *     PARALLAX_BG_HEIGHT_*, larger than the battle view.
 *   - CH24: decoded pixels, BATTLE_VIEW_PITCH by BATTLE_VIEW_HEIGHT, scrolled down
 *     in place by fd2_scroll_static_bg_down_by_rows. */
uint8 *data_fd2_graphics_static_bg_buffer_ptr;

/* data_fd2_graphics_animated_bg_buffer_ptr @ 0x53B03
 *
 * Work buffer of the waving backdrop of CH10, CH25, CH26, CH29 and CH30:
 * SCREEN_SIZE bytes, rows SCREEN_PITCH bytes apart, 0 in every other chapter.
 * When the BIOS tick has changed, fd2_composite_battle_tile_map fills it from
 * data_fd2_graphics_static_bg_buffer_ptr with each row shifted by its own offset
 * (fd2_blit_buffer_with_per_row_offset, 0x11F6A-0x11F76), then draws the backdrop
 * from it.
 *
 * While fd2_load_chapter_background_layers decodes the backdrop of CH18, CH22,
 * CH23, CH24 or CH28, it holds the packed picture; it is freed and set to 0 after
 * that. */
uint8 *data_fd2_graphics_animated_bg_buffer_ptr;

/* data_fd2_resource_portrait_cache_id_list_base @ 0x53B17
 *
 * Portrait id (runtime_char.form_id) of the sprites in each slot of
 * data_fd2_portrait_sprite_cache, indexed by cache slot. Only the first
 * data_fd2_resource_portrait_cache_count entries are valid.
 * fd2_load_portrait_to_cache searches it and adds to it without checking the
 * size.
 *
 * Inferred: 40 entries (PORTRAIT_CACHE_SLOT_CAPACITY), the number of slots the
 * offset table of the cache has room for. */
uint32 data_fd2_resource_portrait_cache_id_list_base[40];

/* data_fd2_resource_portrait_cache_count @ 0x53BDF
 *
 * Number of slots in use in data_fd2_portrait_sprite_cache. 0 makes the next
 * fd2_load_portrait_to_cache allocate a new cache buffer (0x11090), so the code
 * that rebuilds the cache frees the old buffer and sets this to 0 first. It is
 * not checked against PORTRAIT_CACHE_SLOT_CAPACITY.
 *
 * Signed: the search loop ends with JGE (0x11127). */
int32 data_fd2_resource_portrait_cache_count;

/* data_fd2_resource_portrait_cache_buffer_used @ 0x539EC
 *
 * Bytes used in data_fd2_portrait_sprite_cache, counted from the start of the
 * buffer and including the offset table: where fd2_load_portrait_to_cache puts
 * the sprites of the next new slot. Set when the first slot is filled (0x1110B),
 * so it is not valid while data_fd2_resource_portrait_cache_count is 0. Not
 * checked against PORTRAIT_CACHE_SIZE. */
uint32 data_fd2_resource_portrait_cache_buffer_used;

/* data_fd2_resource_last_loaded_resource_size @ 0x53BFF
 *
 * Size in bytes of the resource that fd2_load_dat_resource loaded last, set on
 * every load. fd2_set_bgm_track_with_fade reads it right after loading a track,
 * as the size of the memory to lock (0x25A07). */
uint32 data_fd2_resource_last_loaded_resource_size;

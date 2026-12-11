/*
 * btl_init.c — Battle setup: runtime-char init, battle-state init, clear / restore / convert
 */

#include "fd2.h"
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

/* ----------------------------------------------------------------
 * fd2_init_battle_state_for_chapter @ 0x205DA
 *
 * Start the battle of the current chapter
 * (data_fd2_chapter_current_chapter_id) from its beginning.
 *
 * The battle end code is reset to BATTLE_END_CONTINUE, the chapter's
 * battle data is loaded (fd2_load_chapter_battle_data), the tile event
 * consumed flags are cleared, and the view window and the cursor are
 * put at the top left corner of the map. The first frame is composed
 * with the cursor overlay off (CURSOR_OVERLAY_NONE) while the palette
 * is still black; the overlay is then set to
 * CURSOR_OVERLAY_CURSOR_ONLY and the screen fades in. The turn counter
 * starts at 1, and the keyboard buffer is cleared last.
 * ---------------------------------------------------------------- */
void fd2_init_battle_state_for_chapter(void)
{
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE;
    data_fd2_battle_end_code = BATTLE_END_CONTINUE;
    fd2_load_chapter_battle_data(data_fd2_chapter_current_chapter_id);
    memset((void *)data_fd2_field_map_tile_event_consumed_flags_ptr,
           0, TILE_EVENT_FLAGS_SIZE);
    data_fd2_battle_view_window_origin_x = 0;
    data_fd2_battle_view_window_origin_y = 0;
    data_fd2_battle_cursor_world_x = 0;
    data_fd2_battle_cursor_world_y = 0;
    data_fd2_battle_cursor_screen_x = 0;
    data_fd2_battle_cursor_screen_y = 0;
    fd2_composite_battle_frame(1);
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
    fd2_play_palette_fade_in();
    data_fd2_battle_turn_counter = 1;
    fd2_clear_keyboard_buffer();
}

/* ----------------------------------------------------------------
 * fd2_init_runtime_char_for_battle @ 0x10C50
 *
 * Place the unit of one spawn record on the battle map: fill the next
 * free record of the battle unit array from the record, load its
 * sprites and count the unit.
 *
 * spawn_idx selects chapter_battle_setup.spawn_records[spawn_idx] and
 * the matching char_spawn_pos_table.positions[spawn_idx]; fdicon_fp is
 * the open FDICON.B24 FILE *, only passed on to
 * fd2_load_portrait_to_cache.
 *
 * Position. Every living unit already placed is marked on the tile map
 * first (fd2_paint_threat_overlay_for_team, once with each selector
 * value; the marks are cleared again once the position is chosen).
 * While data_fd2_chapter_init_phase_flag is 0 the unit goes to the tile
 * without BATTLE_TILE_FLAG_UNIT that is nearest to the wanted position
 * by Manhattan distance; of equally near tiles the last one in row
 * order wins, and tiles further than 0xFF are not taken. When no tile
 * qualifies the position variables are never written and the unit gets
 * whatever the stack held. With the flag set the unit goes to the
 * wanted position whether or not a unit stands there.
 *
 * Stats. A char_id below UNIT_ID_BASE takes race, job, move range and
 * the level-0 AP, DP, DX from its character_base entry and adds the
 * minimum growth of its character_growth entry: growth * level for AP,
 * DP and DX, growth * (level - 1) for HP and MP. A unit id takes its
 * enemy_data entry: race, job and move range copied, HP, MP, AP, DP
 * and DX each the per-level value times the level. The level comes
 * from the spawn record in both cases; every result is truncated to
 * 16 bits.
 *
 * Inventory. item_ids[0] and item_ids[1] go to slots 0 and 1 as
 * SLOT_EQUIPPED. When item_ids[0] is ITEM_ID_EMPTY, item_ids[1] goes
 * to slot 0 instead and slot 1 becomes SLOT_EMPTY; the item_id byte of
 * slot 1 is not written and keeps what the unit array held there.
 * item_ids[2..7] go to slots 2..7, SLOT_EMPTY where the id is
 * ITEM_ID_EMPTY.
 *
 * The record also supplies the team, the first four spell bitmap
 * bytes (the fifth is cleared), the drop, the AI class with its two
 * parameters and the AI tile event. Facing, walk phase, flags and the
 * status turns start at 0; exp is 0 for TEAM_PLAYER and
 * EXP_NON_PLAYER_UNIT for the others. form_id and char_id both get the
 * record's char_id. fd2_recalculate_combat_stats then derives the
 * equipment-dependent stats, and data_fd2_battle_runtime_char_count
 * goes up by one.
 * ---------------------------------------------------------------- */
void fd2_init_runtime_char_for_battle(uint32 spawn_idx, uint32 fdicon_fp)
{
    runtime_char *unit;
    const char_spawn_pos *wanted_pos;
    const char_spawn_record *record;
    const character_base *base;
    const character_growth *growth;
    const enemy_data *enemy;
    int wanted_x;
    int wanted_y;
    int spawn_x;
    int spawn_y;
    int nearest;
    int x;
    int y;
    int char_id;
    int level;
    int team;
    int hp;
    int mp;
    int ap;
    int dp;
    int dx;
    int i;

    nearest = 0xff;
    unit = &data_fd2_battle_runtime_char_array_ptr[data_fd2_battle_runtime_char_count];

    /* positions[spawn_idx], formed in two steps as the original does:
     * the table pointer plus the index times the entry size, then the
     * offset of positions (0x10C85-0x10C91). */
    wanted_pos = (const char_spawn_pos *)(
        (const uint8 *)data_fd2_chapter_char_spawn_pos_table
        + spawn_idx * sizeof(char_spawn_pos));
    wanted_pos = (const char_spawn_pos *)(
        (const uint8 *)wanted_pos + offsetof(char_spawn_pos_table, positions));
    wanted_x = (uint8)wanted_pos->x;
    wanted_y = (uint8)wanted_pos->y;

    /* Selector 0 marks the units off TEAM_ENEMY, selector 1 those on it. */
    fd2_paint_threat_overlay_for_team(0);
    fd2_paint_threat_overlay_for_team(1);

    if (data_fd2_chapter_init_phase_flag == 0) {
        for (y = 0; y < data_fd2_battle_map_height_tiles; y++) {
            for (x = 0; x < data_fd2_battle_map_width_tiles; x++) {
                if (data_fd2_battle_tile_map_ptr
                        ->tiles[data_fd2_battle_map_width_tiles * y + x].flags
                    & (int)BATTLE_TILE_FLAG_UNIT) {
                    continue;
                }
                /* The distance is computed once for the test and once
                 * more for the assignment (0x10CFE-0x10D20, 0x10D2A-0x10D3E). */
                if (abs(x - wanted_x) + abs(y - wanted_y) > nearest) {
                    continue;
                }
                nearest = abs(x - wanted_x) + abs(y - wanted_y);
                spawn_x = x;
                spawn_y = y;
            }
        }
    } else {
        spawn_x = wanted_x;
        spawn_y = wanted_y;
    }

    fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);

    /* spawn_records[spawn_idx], the member offset added last; char_id is
     * read through the address expression itself, not through record
     * (0x10D6C-0x10D7F). */
    record = (const char_spawn_record *)(
        (const uint8 *)data_fd2_tile_event_data_table_ptr
        + spawn_idx * sizeof(char_spawn_record)
        + offsetof(chapter_battle_setup, spawn_records));
    char_id = ((const char_spawn_record *)(
        (const uint8 *)data_fd2_tile_event_data_table_ptr
        + spawn_idx * sizeof(char_spawn_record)
        + offsetof(chapter_battle_setup, spawn_records)))->char_id;
    level = record->level;
    team = record->team;

    if (char_id >= UNIT_ID_BASE) {
        /* The id is read from the record again (0x10DA4). */
        enemy = fd2_get_enemy_data_entry(record->char_id - UNIT_ID_BASE);
        hp = level * enemy->hp_per_level;
        mp = level * enemy->mp_per_level;
        unit->race_id = enemy->race_id;
        unit->job_id = enemy->job_id;
        unit->base_ap = (int16)(level * enemy->ap_per_level);
        unit->base_dp = (int16)(level * enemy->dp_per_level);
        unit->base_dx = (int16)(level * enemy->dx_per_level);
        unit->move_range = enemy->move_range;
    } else {
        base = fd2_get_char_base_entry((uint32)char_id);
        growth = fd2_get_char_growth_entry(char_id);
        hp = base->hp + growth->hp.min * (level - 1);
        mp = base->mp + (level - 1) * growth->mp.min;
        ap = base->ap;
        dp = base->dp;
        dx = base->dx;
        unit->race_id = base->race_id;
        unit->job_id = base->job_id;
        unit->base_ap = (int16)(growth->ap.min * level + ap);
        unit->base_dp = (int16)(growth->dp.min * level + dp);
        unit->move_range = base->move_range;
        unit->base_dx = (int16)(growth->dx.min * level + dx);
    }

    unit->pos_x = (uint8)spawn_x;
    unit->pos_y = (uint8)spawn_y;
    unit->sprite_slot = (uint8)fd2_load_portrait_to_cache((uint32)char_id, fdicon_fp);
    unit->facing = FACING_DOWN;
    unit->walk_phase = 0;
    unit->flags = 0;
    unit->team = (uint8)team;
    unit->form_id = (uint8)char_id;
    unit->char_id = (uint8)char_id;
    unit->reserved_09 = 0;

    if (record->item_ids[0] != ITEM_ID_EMPTY) {
        unit->inventory[0].flags = SLOT_EQUIPPED;
        unit->inventory[0].item_id = record->item_ids[0];
        unit->inventory[1].flags = SLOT_EQUIPPED;
        unit->inventory[1].item_id = record->item_ids[1];
    } else {
        /* inventory[1].item_id is left as it was (0x10F27-0x10F31). */
        unit->inventory[0].flags = SLOT_EQUIPPED;
        unit->inventory[0].item_id = record->item_ids[1];
        unit->inventory[1].flags = SLOT_EMPTY;
    }

    for (i = 0; i < (int)INVENTORY_SLOT_COUNT - 2; i++) {
        if (record->item_ids[i + 2] != ITEM_ID_EMPTY) {
            unit->inventory[i + 2].flags = 0;
        } else {
            unit->inventory[i + 2].flags = SLOT_EMPTY;
        }
        unit->inventory[i + 2].item_id = record->item_ids[i + 2];
    }

    memset(unit->status_turns, 0, sizeof(unit->status_turns));
    memmove(unit->spells_known_bitmap, record->spells_known_bitmap,
            SPELLS_KNOWN_BITMAP_SIZE - 1);
    unit->spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1] = 0;
    unit->level = (uint8)level;
    unit->drop.kind = record->drop.kind;
    unit->drop.param = record->drop.param;
    unit->ai_class = record->ai_class;
    unit->ai_param1 = record->ai_param1;
    unit->ai_param2 = record->ai_param2;
    unit->ai_tile_event = record->ai_tile_event;
    if (unit->team == TEAM_PLAYER) {
        unit->exp = 0;
    } else {
        unit->exp = EXP_NON_PLAYER_UNIT;
    }

    unit->hp_current = (uint16)hp;
    unit->hp_max = (uint16)hp;
    unit->mp_current = (uint16)mp;
    unit->mp_max = (uint16)mp;

    fd2_recalculate_combat_stats((uint32)data_fd2_battle_runtime_char_count);
    data_fd2_battle_runtime_char_count++;
}

/* ----------------------------------------------------------------
 * fd2_init_runtime_char_from_base_growth @ 0x112A5
 *
 * Add a character to the party roster: fill the record after the last
 * member of data_fd2_shared_menu_party_roster_buffer_ptr from the
 * character_base and character_growth entries of char_id, and count
 * the member. The roster is not the battle unit array; neither the
 * roster capacity nor char_id is checked.
 *
 * Stats. The level is the one of the character_base entry. HP and MP
 * are the base value plus the minimum growth times (level - 1); AP, DP
 * and DX are the base value plus the minimum growth times the level.
 * Every result is truncated to 16 bits.
 *
 * Inventory. equipped_items[0] and [1] go to slots 0 and 1 as
 * SLOT_EQUIPPED whatever the ids are. carried_items[0..3] go to slots
 * 2..5, SLOT_EMPTY where the id is ITEM_ID_EMPTY. Slots 6 and 7 become
 * SLOT_EMPTY; their item_id bytes are not written.
 *
 * The record also gets TEAM_PLAYER, flags 0, form_id and char_id both
 * char_id, the four spell bitmap bytes of the base entry (the fifth is
 * cleared), race, job and move range, no status, DROP_NONE and exp 0.
 * pos_x, pos_y, sprite_slot, facing and walk_phase, the AI fields and
 * the drop parameter keep what the roster buffer held.
 * fd2_recompute_runtime_char_total_stats then derives the
 * equipment-dependent stats of the new member.
 * ---------------------------------------------------------------- */
void fd2_init_runtime_char_from_base_growth(uint32 char_id)
{
    runtime_char *member;
    const character_base *base;
    const character_growth *growth;
    int level;
    int hp;
    int mp;
    int ap;
    int dp;
    int dx;
    int i;

    member = (runtime_char *)(data_fd2_shared_menu_party_roster_buffer_ptr
        + data_fd2_shared_menu_party_member_count * RUNTIME_CHAR_SIZE);

    base = fd2_get_char_base_entry(char_id);
    growth = fd2_get_char_growth_entry((int)char_id);

    level = base->level;
    hp = growth->hp.min * (level - 1) + base->hp;
    mp = (level - 1) * growth->mp.min + base->mp;
    ap = base->ap;
    dp = base->dp;
    dx = base->dx;

    member->flags = 0;
    member->team = TEAM_PLAYER;
    member->form_id = (uint8)char_id;
    member->char_id = (uint8)char_id;
    member->reserved_09 = 0;
    member->inventory[0].flags = SLOT_EQUIPPED;
    member->inventory[0].item_id = base->equipped_items[0];
    member->inventory[1].flags = SLOT_EQUIPPED;
    member->inventory[1].item_id = base->equipped_items[1];

    for (i = 0; i < (int)CHARACTER_BASE_CARRIED_SLOTS; i++) {
        if (base->carried_items[i] != ITEM_ID_EMPTY) {
            member->inventory[i + 2].flags = 0;
        } else {
            member->inventory[i + 2].flags = SLOT_EMPTY;
        }
        member->inventory[i + 2].item_id = base->carried_items[i];
    }

    member->inventory[6].flags = SLOT_EMPTY;
    member->inventory[7].flags = SLOT_EMPTY;
    memmove(member->spells_known_bitmap, base->initial_spell_bitmap,
            CHARACTER_BASE_SPELL_BITMAP_SIZE);
    member->spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1] = 0;
    member->race_id = base->race_id;
    member->job_id = base->job_id;
    member->level = (uint8)level;
    memset(member->status_turns, 0, sizeof(member->status_turns));
    member->drop.kind = DROP_NONE;
    member->base_ap = (int16)(ap + (uint16)growth->ap.min * level);
    member->base_dp = (int16)(dp + (uint16)growth->dp.min * level);
    member->move_range = base->move_range;
    member->exp = 0;
    member->base_dx = (int16)(dx + (uint16)growth->dx.min * level);
    member->hp_current = (uint16)hp;
    member->hp_max = (uint16)hp;
    member->mp_current = (uint16)mp;
    member->mp_max = (uint16)mp;

    fd2_recompute_runtime_char_total_stats(data_fd2_shared_menu_party_member_count);
    data_fd2_shared_menu_party_member_count++;
}

/* ----------------------------------------------------------------
 * fd2_restore_all_chars_full_hp_mp @ 0x25089
 *
 * Brings every character of the party roster back to full strength:
 * for each of the first data_fd2_shared_menu_party_member_count records
 * of the roster buffer (data_fd2_shared_menu_party_roster_buffer_ptr),
 * the whole flags byte is cleared (dead, acted and every other char_flag
 * bit), hp_current is set to hp_max and mp_current to mp_max. Status
 * turns, equipment and everything else are left as they are.
 *
 * The record index is a byte, zero-extended and compared as a signed
 * value against the count, so a count above 0xFF would wrap the index;
 * the roster holds at most ROSTER_CHAR_CAPACITY records.
 *
 * Called only from chapter-end cinematics: fd2_chapter_27_end, at the
 * end of the path with 天空之鑰 (before play continues into chapter 28)
 * and of the path without it (before the game-over cinematic); and
 * fd2_chapter_30_end, twice around advancing the chapter to the
 * epilogue.
 * ---------------------------------------------------------------- */
void fd2_restore_all_chars_full_hp_mp(void)
{
    runtime_char *member;
    int           record_offset;
    uint8         i;

    for (i = 0; i < data_fd2_shared_menu_party_member_count; i++) {
        /* Byte offset first, then the buffer pointer loaded and added
         * (0x25098-0x250A7); one pointer expression folds the load into
         * the ADD instead. */
        record_offset = i * RUNTIME_CHAR_SIZE;
        member = (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
        member = (runtime_char *)((uint8 *)member + record_offset);
        member->flags = 0;
        member->hp_current = member->hp_max;
        member->mp_current = member->mp_max;
    }
}

/* ----------------------------------------------------------------
 * fd2_clear_all_chars_facing @ 0x134E4
 *
 * Turns every unit on the battlefield to face down, then waits 20 ms.
 *
 * Sets runtime_char.facing to FACING_DOWN in the first
 * data_fd2_battle_runtime_char_count records of the battle array
 * data_fd2_battle_runtime_char_array_ptr. The count covers the units
 * of all teams, and no flag is tested, so dead and hidden units are
 * reset as well. Nothing is redrawn here; the new facing shows the
 * next time the caller draws the battlefield.
 *
 * Callers use it to bring the units back to the default facing after
 * a walk sequence, a cutscene or an action left them turned.
 * ---------------------------------------------------------------- */
void fd2_clear_all_chars_facing(void)
{
    runtime_char *unit;
    int32         char_idx;

    unit = data_fd2_battle_runtime_char_array_ptr;
    for (char_idx = 0;
         char_idx < data_fd2_battle_runtime_char_count;
         char_idx++) {
        unit->facing = FACING_DOWN;
        unit++;
    }
    delay(20);
}

/* ----------------------------------------------------------------
 * fd2_clear_all_chars_acted_flag @ 0x13536
 *
 * Clear CHARFLAG_ACTED (acted this turn) in runtime_char.flags of every
 * record of the battle runtime_char array -- all
 * data_fd2_battle_runtime_char_count entries, whatever their team --
 * and leave the other flag bits untouched. With a count of zero or
 * less nothing is written.
 *
 * fd2_run_full_turn_cycle calls it after each phase banner (ENEMY and
 * the new PLAYER turn) so that every unit can act again. The cutscene
 * setups (fd2_setup_chars_and_camera_for_intro, fd2_chapter_10_end and
 * fd2_chapter_20_end) call it right after the fade to black, before
 * they reposition the units.
 * ---------------------------------------------------------------- */
void fd2_clear_all_chars_acted_flag(void)
{
    int char_idx;

    for (char_idx = 0;
         char_idx < data_fd2_battle_runtime_char_count;
         char_idx++) {
        data_fd2_battle_runtime_char_array_ptr[char_idx].flags &=
            ~CHARFLAG_ACTED;
    }
}

/* ----------------------------------------------------------------
 * fd2_set_chapter_init_done_flag @ 0x33FAF
 *
 * Unconditionally set chapter_init_done_flag (byte @ 0x53A44) to 1.
 *
 * Sole caller fd2_game_main_loop runs this in a
 *   while (chapter_init_done_flag == 0) fd2_set_chapter_init_done_flag();
 * spin on the action/confirm (Space/Enter) key path. Because the flag is
 * BSS-cleared at load and this setter always writes 1, the loop body runs
 * exactly once -- on the first confirm press while the click-debounce skip
 * count is zero -- latching the flag 0 -> 1; later confirm presses skip it.
 * The flag has exactly one reader (that loop condition) and one writer
 * (this function).
 * ---------------------------------------------------------------- */
void fd2_set_chapter_init_done_flag(void)
{
    data_fd2_chapter_init_done_flag = 1;
}

/* ----------------------------------------------------------------
 * fd2_set_battle_anim_phase_to_1 @ 0x35C15
 *
 * Shared tail chunk: set battle_anim_phase = 1.
 *
 * In the original this is a tail entered via JMP from several chapter
 * cinematic handlers; it opened with ADD ESP,0xC to drop the 3 args
 * the caller had pushed (for the preceding 3-arg warp helper) before
 * deciding to flip the flag, then MOV [battle_anim_phase],1 and RET.
 * Here it is emitted as a plain void setter -- the arg cleanup is now
 * handled by the normal calling convention, so only the flag write
 * remains. Sole emitted caller: fd2_chapter_event_handler_52
 * (ch30 cinematic), which calls it on both return branches.
 * ---------------------------------------------------------------- */
void fd2_set_battle_anim_phase_to_1(void)
{
    data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY;
}

/* ----------------------------------------------------------------
 * fd2_convert_battle_tiles_to_24px @ 0x1399C
 *
 * Unpack the tile sheet of the battle map
 * (data_fd2_battle_scene_tile_gfx_ptr) into a newly allocated sheet of
 * plain TILE_SIZE x TILE_SIZE bitmaps and return it; the caller frees
 * it.
 *
 * The source sheet is a tile_sheet_header followed by one 32-bit
 * offset per tile, counted from the start of the sheet, to the packed
 * pixels of the tile. The result is a tile_sheet_header (TILE_SIZE,
 * TILE_SIZE, the same tile count) followed by the tiles,
 * TILE_SIZE * TILE_SIZE bytes each, in the same order. The tile area
 * is cleared before fd2_tile_blit_24x24_passthrough draws each tile
 * into it.
 *
 * When the sheet cannot be allocated a message is printed and the
 * program ends with exit(1). The original jumps to the printf and
 * exit(1) at the end of fd2_load_save_and_init_engine for this
 * (0x139D9 -> 0x10056); the two calls are written out here.
 * ---------------------------------------------------------------- */
void *fd2_convert_battle_tiles_to_24px(void)
{
    int     tile_count;
    uint8  *sheet;
    uint32  packed;
    int     i;

    tile_count = ((tile_sheet_header *)data_fd2_battle_scene_tile_gfx_ptr)->tile_count;
    sheet = (uint8 *)malloc(tile_count * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header));
    if (sheet == NULL) {
        printf("Out of memory at rease shape !!!\n");
        exit(1);
    }

    ((tile_sheet_header *)sheet)->tile_width = TILE_SIZE;
    ((tile_sheet_header *)sheet)->tile_height = TILE_SIZE;
    ((tile_sheet_header *)sheet)->tile_count = (uint16)tile_count;
    memset(sheet + sizeof(tile_sheet_header), 0, tile_count * (TILE_SIZE * TILE_SIZE));

    for (i = 0; i < tile_count; i++) {
        /* The offset of tile i plus the start of the sheet, the start
         * on the right as in the original (0x13A10-0x13A1C). */
        packed = *(int32 *)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr
                            + i * 4 + sizeof(tile_sheet_header))
                 + (uint32)data_fd2_battle_scene_tile_gfx_ptr;
        fd2_tile_blit_24x24_passthrough(
            packed,
            (uint32)(sheet + i * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header)),
            TILE_SIZE);
    }

    return sheet;
}
/* ----------------------------------------------------------------
 * data_fd2_chapter_init_done_flag @ 0x53A44  (.object2, zero-bss)
 *
 * Single-byte runtime state flag. Cleared (0) at program load; set to 1
 * by fd2_set_chapter_init_done_flag (this file, MOV byte [0x53A44],1).
 * Read byte-wide by fd2_game_main_loop (compares == 0) to gate the
 * transition from chapter-init into active gameplay. Mutable (game-side
 * writer exists) -> not const; zero initial value -> tentative definition.
 * ---------------------------------------------------------------- */
uint8  data_fd2_chapter_init_done_flag;

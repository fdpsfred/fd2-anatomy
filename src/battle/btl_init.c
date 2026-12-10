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
 * Initialize battle state for the current chapter: clear flags,
 * load battle data, zero viewport/cursor, first paint, fade in.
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
 * fd2_init_runtime_char_from_base_growth @ 0x112A5  (20 callers)
 *
 * Populate a new MENU-party (= template_chars) slot from the static
 * char_base + char_growth tables. Called when a character joins
 * permanently (chapter-end recruit) or is force-revived. Operates on
 * the menu_party_roster_buffer / menu_party_member_count — NOT the
 * battle runtime_char_array.
 *
 * Stat formulas:
 *   HP/MP    = base + growth * (level - 1)   (level 1 char => base value)
 *   AP/DP/DX = base + growth * level
 *
 * Slot bytes +0..+4 (pos/sprite_state) are left untouched here; the
 * caller seeds those. The new slot is at
 *   roster_buffer + menu_party_member_count * RUNTIME_CHAR_SIZE.
 * After populating, equip-adjusted aggregates are recomputed and the
 * member count is incremented.
 * ---------------------------------------------------------------- */
void fd2_init_runtime_char_from_base_growth(uint32 char_id)
{
    uint8  *pSlot;
    const character_base *pBase;
    const character_growth *pGrowth;
    uint8   level;
    uint16  total_HP;
    uint16  total_MP;
    uint16  base_AP;
    uint16  base_DP;
    uint16  base_DX;
    int     i;

    pSlot = (uint8 *)data_fd2_shared_menu_party_roster_buffer_ptr
          + data_fd2_shared_menu_party_member_count * RUNTIME_CHAR_SIZE;

    pBase   = fd2_get_char_base_entry(char_id);
    pGrowth = fd2_get_char_growth_entry((int)char_id);

    level = pBase->level;
    total_HP = (uint16)((uint16)pGrowth->hp.min * (level - 1)
             + pBase->hp);
    total_MP = (uint16)(pBase->mp
             + (level - 1) * (uint16)pGrowth->mp.min);
    base_AP = pBase->ap;
    base_DP = pBase->dp;
    base_DX = pBase->dx;

    pSlot[5] = 0;
    pSlot[6] = TEAM_PLAYER;
    pSlot[7] = (uint8)char_id;
    pSlot[8] = (uint8)char_id;
    pSlot[9] = 0;
    pSlot[0xa] = SLOT_EQUIPPED;
    pSlot[0xb] = pBase->equipped_items[0];
    pSlot[0xc] = SLOT_EQUIPPED;
    pSlot[0xd] = pBase->equipped_items[1];

    for (i = 0; i < (int)CHARACTER_BASE_CARRIED_SLOTS; i = i + 1) {
        if ((int8)pBase->carried_items[i] == (int)(int8)ITEM_ID_EMPTY)
            pSlot[i * 2 + 0xe] = SLOT_EMPTY;
        else
            pSlot[i * 2 + 0xe] = 0;
        pSlot[i * 2 + 0xf] = pBase->carried_items[i];
    }

    pSlot[0x16] = SLOT_EMPTY;
    pSlot[0x18] = SLOT_EMPTY;
    memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pBase->initial_spell_bitmap, CHARACTER_BASE_SPELL_BITMAP_SIZE);
    pSlot[0x1e] = 0;
    pSlot[0x1f] = pBase->race_id;
    pSlot[0x20] = pBase->job_id;
    pSlot[0x21] = level;
    memset(pSlot + offsetof(runtime_char, status_turns), 0, 6);
    pSlot[0x31] = DROP_NONE;
    *(uint16 *)(pSlot + 0x37) =
        (uint16)(base_AP + (uint16)pGrowth->ap.min * (uint16)level);
    *(uint16 *)(pSlot + 0x39) =
        (uint16)(base_DP + (uint16)pGrowth->dp.min * (uint16)level);
    pSlot[0x3b] = pBase->move_range;
    pSlot[0x3c] = 0;
    *(uint16 *)(pSlot + 0x3e) =
        (uint16)(base_DX + (uint16)pGrowth->dx.min * (uint16)level);
    *(uint16 *)(pSlot + 0x40) = total_HP;
    *(uint16 *)(pSlot + 0x42) = total_HP;
    *(uint16 *)(pSlot + 0x44) = total_MP;
    *(uint16 *)(pSlot + 0x46) = total_MP;

    fd2_recompute_runtime_char_total_stats(data_fd2_shared_menu_party_member_count);
    data_fd2_shared_menu_party_member_count =
        data_fd2_shared_menu_party_member_count + 1;
}

/* ----------------------------------------------------------------
 * fd2_restore_all_chars_full_hp_mp @ 0x25089  (2 callers)
 *
 * Walk the menu/template char roster (menu_party_roster_buffer_ptr,
 * stride RUNTIME_CHAR_SIZE; count = menu_party_member_count) and reset
 * every slot to a fully-healed state:
 *   flags (+0x05) := 0          // clear status bits
 *   hp_current (+0x40) := hp_max (+0x42)
 *   mp_current (+0x44) := mp_max (+0x46)
 *
 * The loop counter is a byte (BL in the binary), so it implicitly caps
 * at 0xFF entries — safe given menu_party_member_count is always a small
 * party-roster value.
 *
 * Callers (chapter-end cinematic full-restore points):
 *   fd2_chapter_27_end — BAD-path revive sequence.
 *   fd2_chapter_30_end — final-boss-death "double restore" before the
 *                        epilogue battle-data load.
 *
 * void __cdecl with the __CHK(8) stack-probe prologue (compiler-injected,
 * not written here). EBX is the loop counter; POP EBX + RET is the
 * shared epilogue.
 * ---------------------------------------------------------------- */
void fd2_restore_all_chars_full_hp_mp(void)
{
    runtime_char *roster;
    uint8         char_iter;

    roster = (runtime_char *)data_fd2_shared_menu_party_roster_buffer_ptr;
    for (char_iter = 0;
         (int)(uint32)char_iter < (int)data_fd2_shared_menu_party_member_count;
         char_iter = char_iter + 1) {
        roster[char_iter].flags = 0;
        roster[char_iter].hp_current = roster[char_iter].hp_max;
        roster[char_iter].mp_current = roster[char_iter].mp_max;
    }
}

/* ----------------------------------------------------------------
 * fd2_clear_all_chars_facing @ 0x134E4  (23 callers)
 *
 * Reset facing direction (= 0 / south) for every party member, then
 * pause 20 ms for the visual transition. Called at the end of walk
 * sequences and chapter intros to restore default facing.
 *
 * Walks the battle runtime_char array (stride RUNTIME_CHAR_SIZE) for
 * party_member_count entries, zeroing sprite_state[1] (= facing,
 * byte +3) in each slot.
 * ---------------------------------------------------------------- */
void fd2_clear_all_chars_facing(void)
{
    uint8 *pSlot;
    int    char_idx;

    pSlot = (uint8 *)data_fd2_battle_runtime_char_array_ptr;
    for (char_idx = 0;
         char_idx < (int)data_fd2_battle_runtime_char_count;
         char_idx = char_idx + 1) {
        pSlot[3] = FACING_DOWN;
        pSlot = pSlot + RUNTIME_CHAR_SIZE;
    }
    delay(0x14);
}

/* ----------------------------------------------------------------
 * fd2_clear_all_chars_acted_flag @ 0x13536  (4 callers)
 *
 * Clear the acted-this-turn flag (bit 0x80) on flags (+0x05) for
 * every battle party member, leaving the other flag bits intact.
 * Called at the start of each new turn cycle to give all chars
 * another action.
 *
 * Walks the battle runtime_char array (stride RUNTIME_CHAR_SIZE) for
 * party_member_count entries, masking flags with 0x7F.
 * ---------------------------------------------------------------- */
void fd2_clear_all_chars_acted_flag(void)
{
    int char_iter;

    for (char_iter = 0;
         char_iter < (int)data_fd2_battle_runtime_char_count;
         char_iter = char_iter + 1) {
        data_fd2_battle_runtime_char_array_ptr[char_iter].flags =
            (uint8)(data_fd2_battle_runtime_char_array_ptr[char_iter].flags
                    & ~CHARFLAG_ACTED);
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
 * fd2_convert_battle_tiles_to_24px @ 0x1399C  (2 callers)
 *
 * Convert data_fd2_battle_scene_tile_gfx_ptr's encoded tile data into a packed
 * 24x24 8bpp tile bank, returning the freshly allocated buffer.
 *
 * Layout of data_fd2_battle_scene_tile_gfx_ptr consumed here:
 *   +4  : uint16 tile_count
 *   +6  : int32[tile_count] offset table (each entry is a byte offset
 *         from snapshot base to that tile's RLE stream)
 *
 * Output bank layout (6-byte header + tile_count * 0x240 tile bytes):
 *   +0  : uint16 sprite width  = 24
 *   +2  : uint16 sprite height = 24
 *   +4  : uint16 tile_count
 *   +6  : tile_count packed tiles, 0x240 (= 24*24) bytes each
 *
 * Each tile is decoded by fd2_tile_blit_24x24_passthrough from its
 * RLE source into its 24x24 cell. On malloc failure the original
 * pushes the message string and tail-JMPs into the shared
 * printf(msg)+exit(1) error stub at 0x10056 (emitted inline here as
 * printf(...)+exit(1)). The "rease" in the message is a vendor typo.
 *
 * Callers (need the unpacked tile bank for cinematic effects):
 *   fd2_cast_earthquake_spell_with_screen_shake @ 0x21548
 *   fd2_open_tactical_overview_zoom @ 0x2000A
 * ---------------------------------------------------------------- */
void *fd2_convert_battle_tiles_to_24px(void)
{
    uint16  tile_count;
    uint8  *bank;
    int     i;

    tile_count = ((tile_sheet_header *)data_fd2_battle_scene_tile_gfx_ptr)->tile_count;
    bank = (uint8 *)malloc(tile_count * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header));
    if (bank == (uint8 *)0) {
        printf("Out of memory at rease shape !!!\n");
        exit(1);
    }

    ((tile_sheet_header *)bank)->tile_width = TILE_SIZE;
    ((tile_sheet_header *)bank)->tile_height = TILE_SIZE;
    ((tile_sheet_header *)bank)->tile_count = tile_count;
    memset(bank + sizeof(tile_sheet_header), 0, tile_count * (TILE_SIZE * TILE_SIZE));

    for (i = 0; i < (int)tile_count; i = i + 1) {
        fd2_tile_blit_24x24_passthrough(
            (uint32)(*(int32 *)((uint8 *)data_fd2_battle_scene_tile_gfx_ptr + i * 4 + 6)
                     + (uint32)data_fd2_battle_scene_tile_gfx_ptr),
            (uint32)(bank + i * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header)),
            TILE_SIZE);
    }

    return bank;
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

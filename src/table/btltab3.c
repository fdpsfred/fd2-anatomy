/*
 * btltab3.c -- battle animation state and battle rule tables
 *
 * Runtime state: the sprite slots of the cast animations
 * fd2_tick_cast_anim_shock and fd2_tick_cast_anim_thunderbolt, and
 * the frame stack of the map searches.
 *
 * Read-only tables: items, class promotions, movement costs, equippable item types,
 * attack-hit animation scripts, spells, enemies, character starting data, growth and
 * spell learning.
 */

#include "fd2.h"

/* data_fd2_battle_cast_anim_shock_x_offset_idx_array @ 0x53FFC
 *
 * One index per slot of fd2_tick_cast_anim_shock, 0 ..
 * CAST_ANIM_SHOCK_X_OFFSET_COUNT - 1, into its local array x_offset; the selected
 * offset is added to the address the slot's sprite is drawn at (0x26B0C-0x26B16).
 * CAST_PHASE_OPEN_BEGIN gives slot i the index i (0x26A4E); a slot that restarts at
 * frame 8 takes the next value of
 * data_fd2_battle_cast_anim_shock_x_offset_rotation_counter (0x26BB8). */
int32 data_fd2_battle_cast_anim_shock_x_offset_idx_array[CAST_ANIM_SHOCK_SLOT_COUNT];

/* data_fd2_battle_cast_anim_shock_sprite_base_array @ 0x54014
 *
 * First sprite of the group each slot of fd2_tick_cast_anim_shock shows: 0
 * or CAST_ANIM_SHOCK_FRAME_COUNT (7), drawn at random in CAST_PHASE_OPEN_BEGIN
 * (0x26A71) and each time the slot restarts (0x26BE4). The sprite drawn is this value
 * plus the slot's frame counter (0x26B1F-0x26B26), so a pass shows sprites 0-6 or
 * 7-13. */
uint8 data_fd2_battle_cast_anim_shock_sprite_base_array[CAST_ANIM_SHOCK_SLOT_COUNT];

/* data_fd2_battle_cast_anim_thunderbolt_frame_counter_array @ 0x5401C
 *
 * Frame counter of each slot of fd2_tick_cast_anim_thunderbolt. A negative value
 * means the slot has not started: CAST_PHASE_OPEN_BEGIN sets slot i to -2 * i
 * (0x26C71), so the slots start two frames apart. Every call in a FRONT phase adds 1.
 * The slot is drawn while 0 <= counter < CAST_ANIM_THUNDERBOLT_FRAME_COUNT (signed
 * compares, 0x26DB9-0x26DC9) and goes back to 0 when the counter reaches 7, unless
 * data_fd2_battle_cast_anim_thunderbolt_terminate_flag is set (0x26D3F-0x26D7B); then
 * it counts on and the slot stays undrawn. */
int32 data_fd2_battle_cast_anim_thunderbolt_frame_counter_array[CAST_ANIM_THUNDERBOLT_SLOT_COUNT];

/* data_fd2_battle_cast_anim_thunderbolt_x_offset_idx_array @ 0x54034
 *
 * One index per slot of fd2_tick_cast_anim_thunderbolt, 0 ..
 * CAST_ANIM_THUNDERBOLT_X_OFFSET_COUNT - 1, into
 * data_fd2_battle_cast_anim_thunderbolt_x_offset_table; the selected offset is added
 * to the address the slot's sprite is drawn at (0x26DD1-0x26DDB).
 * CAST_PHASE_OPEN_BEGIN gives slot i the index i (0x26C78); a slot that restarts at
 * frame 7 takes the next value of
 * data_fd2_battle_cast_anim_thunderbolt_x_offset_rotation_counter (0x26D75). */
int32 data_fd2_battle_cast_anim_thunderbolt_x_offset_idx_array[CAST_ANIM_THUNDERBOLT_SLOT_COUNT];

/* data_fd2_battle_cast_anim_thunderbolt_sprite_base_array @ 0x5404C
 *
 * First sprite of the group each slot of fd2_tick_cast_anim_thunderbolt shows: 0
 * or CAST_ANIM_THUNDERBOLT_FRAME_COUNT (6), drawn at random in CAST_PHASE_OPEN_BEGIN
 * (0x26C97) and each time the slot restarts (0x26D9D). The sprite drawn is this value
 * plus the slot's frame counter (0x26DE4-0x26DEB), so a pass shows sprites 0-5 or
 * 6-11. */
uint8 data_fd2_battle_cast_anim_thunderbolt_sprite_base_array[CAST_ANIM_THUNDERBOLT_SLOT_COUNT];

/* data_fd2_battle_pathfind_step_stack @ 0x60079
 *
 * Stack of the two recursive searches over the battle map, one frame per recursion
 * level, growing upward. It is a byte array because the two use different frames:
 *   - fd2_flood_fill_movement_range_recursive pushes floodfill_step_frame, 7 bytes
 *     (0x4E0DC-0x4E0E5);
 *   - fd2_pathfind_recursive_with_direction pushes pathfind_step_frame, 8 bytes
 *     (0x4E27E-0x4E288), and rewrites its direction before trying each further neighbour
 *     (0x4E2B7, 0x4E2DC, 0x4E304).
 * During a path search the first data_fd2_battle_pathfind_current_depth frames are the
 * path from the start to the current tile: fd2_pathfind_count_unique_directions counts
 * its direction runs and fd2_pathfind_check_destination_save_path copies its
 * directions out.
 *
 * Nothing checks for overflow. Every step costs at least 1, so a search with n steps
 * stacks at most n + 1 frames; the buffer holds 32 path frames, and the AI's long
 * searches use AI_PATHFIND_EXTENDED_STEPS (28) steps (0x14C72, 0x141A8). A unit's own
 * searches use its move_range, at most 21 with every item of the game used on one unit. */
uint8 data_fd2_battle_pathfind_step_stack[256];

/* data_fd2_battle_item_effect_table @ 0x602AD
 *
 * Properties of every item, indexed by item id (0x00-0xD6, ITEM_COUNT entries): type,
 * equipment bonuses, weapon range and special effect, use effect and price. The fields
 * are described at item_effect in table.h. Read through fd2_get_item_effect_entry. */
const item_effect data_fd2_battle_item_effect_table[215] = {
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,20,95,0,0,0,0,1,1,0,0,0,5,0,250,5,0 },
    { 1,40,90,0,0,0,0,1,1,0,0,0,5,0,800,5,0 },
    { 1,65,85,0,0,0,0,1,1,0,0,0,5,0,1500,5,0 },
    { 1,90,85,0,0,2,10,1,1,0,0,0,5,0,2400,5,0 },
    { 1,110,90,0,0,0,0,1,1,0,0,0,5,0,4200,5,0 },
    { 1,135,90,0,0,0,0,1,1,0,0,0,5,0,7800,5,0 },
    { 1,150,120,0,0,4,30,1,1,0,0,0,5,0,9600,5,0 },
    { 1,240,100,0,0,0,0,1,1,0,0,0,5,0,12000,5,0 },
    { 1,280,100,0,0,0,0,1,1,0,0,0,5,0,18000,5,0 },
    { 1,320,120,0,0,0,0,1,1,0,0,0,5,0,25000,5,0 },
    { 1,400,120,30,0,4,30,1,1,20,2,3,0,1,2,0,0 },
    { 1,8,100,0,0,0,0,1,1,0,0,0,5,0,30,5,0 },
    { 1,20,90,0,0,0,0,1,1,0,0,0,5,0,200,5,0 },
    { 1,50,95,0,0,2,30,1,1,0,0,0,5,0,1200,5,0 },
    { 1,80,120,0,0,0,0,1,1,0,0,0,5,0,2000,5,0 },
    { 1,120,120,0,0,0,0,1,1,0,0,0,5,0,5000,5,0 },
    { 1,150,100,30,0,0,0,1,1,0,0,0,5,0,8000,5,0 },
    { 1,165,90,0,0,4,5,1,1,0,0,0,5,0,8800,5,0 },
    { 1,200,120,0,0,0,0,1,1,0,0,0,5,0,14800,5,0 },
    { 3,20,90,0,0,0,0,1,2,0,0,0,5,0,80,5,0 },
    { 3,28,90,0,0,0,0,1,2,0,0,0,5,0,400,5,0 },
    { 3,50,85,0,0,0,0,1,2,0,0,0,5,0,1200,5,0 },
    { 3,85,90,0,0,0,0,1,2,0,0,0,5,0,1800,5,0 },
    { 3,120,85,0,0,0,0,1,2,0,0,0,5,0,4400,5,0 },
    { 3,150,100,0,0,0,0,1,2,0,0,0,5,0,6000,5,0 },
    { 3,190,90,0,0,0,0,1,2,0,0,0,5,0,8800,5,0 },
    { 3,240,100,0,0,0,0,1,2,0,0,0,5,0,11200,5,0 },
    { 3,280,110,0,0,0,0,1,2,0,0,0,5,0,16000,5,0 },
    { 3,400,120,20,0,0,0,1,2,21,6,3,0,2,2,0,0 },
    { 3,150,100,0,0,4,20,1,2,0,0,0,5,0,24000,5,0 },
    { 3,320,100,0,0,0,0,1,2,0,0,0,5,0,24000,5,0 },
    { 4,20,95,0,0,0,0,1,1,0,0,0,5,0,300,5,0 },
    { 4,35,90,0,0,0,0,1,2,0,0,0,5,0,800,5,0 },
    { 4,60,90,0,0,0,0,1,1,0,0,0,5,0,800,5,0 },
    { 4,90,85,0,0,0,0,1,1,0,0,0,5,0,2000,5,0 },
    { 4,120,85,0,0,0,0,1,1,0,0,0,5,0,3200,5,0 },
    { 4,145,85,0,0,0,0,1,1,0,0,0,5,0,5600,5,0 },
    { 4,180,100,0,0,0,0,1,1,21,1,2,0,1,12500,0,0 },
    { 4,225,100,0,0,4,10,1,1,0,0,0,5,0,12800,5,0 },
    { 4,300,100,0,0,0,0,1,1,13,100,2,1,1,15500,1,0 },
    { 4,340,100,0,0,0,0,1,1,0,0,0,5,0,22000,5,0 },
    { 4,380,100,0,0,0,0,1,1,0,0,0,5,0,28000,5,0 },
    { 4,400,80,0,0,4,80,1,1,0,0,0,5,0,2,5,0 },
    { 5,20,95,0,0,0,0,2,3,0,0,0,5,0,100,5,0 },
    { 5,40,90,0,0,0,0,2,4,0,0,0,5,0,500,5,0 },
    { 5,75,85,0,0,2,10,2,4,0,0,0,5,0,1800,5,0 },
    { 5,110,80,0,0,0,0,2,5,0,0,0,5,0,4800,5,0 },
    { 5,130,100,0,0,0,0,2,4,0,0,0,5,0,7200,5,0 },
    { 5,155,120,0,0,4,10,2,5,0,0,0,5,0,12000,5,0 },
    { 5,250,100,0,0,0,0,2,5,0,0,0,5,0,20000,5,0 },
    { 5,400,120,40,0,0,0,2,6,21,7,2,0,1,2,0,0 },
    { 6,8,85,0,0,0,0,1,1,0,0,0,5,0,20,5,0 },
    { 6,25,80,0,0,0,0,1,1,0,0,0,5,0,180,5,0 },
    { 6,60,80,0,0,0,0,1,1,0,0,0,5,0,640,5,0 },
    { 6,80,80,0,0,0,0,1,2,0,0,0,5,0,1000,5,0 },
    { 6,120,90,0,0,0,0,1,1,20,0,2,0,0,5600,0,0 },
    { 6,150,90,0,0,0,0,1,1,22,0,3,0,0,8800,0,0 },
    { 6,180,90,0,0,0,0,1,1,13,300,2,1,0,10000,1,0 },
    { 6,220,120,0,0,2,30,1,1,0,0,0,5,0,12800,5,0 },
    { 6,280,120,0,0,0,0,1,1,20,2,2,0,0,22400,0,0 },
    { 6,400,140,50,10,0,0,1,1,13,500,3,1,2,2,1,0 },
    { 7,20,100,0,0,0,0,1,1,0,0,0,5,0,200,5,0 },
    { 7,50,90,0,0,0,0,1,1,0,0,0,5,0,850,5,0 },
    { 7,80,95,0,0,0,0,1,1,0,0,0,5,0,1200,5,0 },
    { 7,100,90,0,0,2,20,1,1,0,0,0,5,0,3600,5,0 },
    { 7,175,95,0,0,2,20,1,1,0,0,0,5,0,6000,5,0 },
    { 7,150,110,0,0,0,0,1,1,0,0,0,5,0,7800,5,0 },
    { 7,200,120,0,0,0,0,1,1,0,0,0,5,0,11200,5,0 },
    { 7,240,100,0,0,4,20,1,1,0,0,0,5,0,13200,5,0 },
    { 7,280,110,0,0,0,0,1,1,0,0,0,5,0,17500,5,0 },
    { 7,400,140,30,0,3,0,1,1,0,0,0,5,0,2,5,0 },
    { 8,15,90,0,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 8,100,85,0,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 8,240,80,0,0,0,0,1,2,0,0,0,5,0,2,5,0 },
    { 8,360,100,0,0,0,0,1,2,0,0,0,5,0,2,5,0 },
    { 9,200,150,0,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 10,200,150,0,0,0,0,2,6,0,0,0,5,0,0,5,0 },
    { 11,200,150,0,0,0,0,1,2,0,0,0,5,0,0,5,0 },
    { 12,450,80,0,0,0,0,0,0,24,3,31,0,4,0,0,0 },
    { 13,115,100,0,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 14,200,110,0,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 15,300,70,0,0,0,0,1,2,0,0,0,5,0,0,5,0 },
    { 16,240,130,0,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 17,200,90,0,0,0,0,1,3,0,0,0,5,0,0,5,0 },
    { 18,200,120,0,0,0,0,1,2,0,0,0,5,0,0,5,0 },
    { 19,250,120,0,0,0,0,1,2,0,0,0,5,0,0,5,0 },
    { 20,360,150,0,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 34,0,0,0,0,0,0,1,1,0,0,0,5,0,5000,5,0 },
    { 32,0,0,0,0,0,0,0,0,17,20,0,1,0,10000,1,0 },
    { 32,0,0,0,0,0,0,0,0,18,20,0,1,0,10000,1,0 },
    { 32,0,0,0,0,0,0,0,0,19,1,0,1,0,20000,1,0 },
    { 5,180,90,0,0,0,0,2,4,0,0,0,5,0,8800,5,0 },
    { 5,210,90,0,0,0,0,2,5,0,0,0,5,0,13500,5,0 },
    { 1,200,95,0,0,0,0,1,2,21,6,3,0,1,50,0,0 },
    { 34,0,0,0,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 6,200,100,0,0,0,0,1,1,23,1,1,1,0,60000,1,0 },
    { 32,0,0,0,0,0,0,0,0,5,500,4,1,2,1000,1,0 },
    { 1,350,170,0,0,0,0,1,3,0,0,0,5,0,2,5,0 },
    { 5,310,120,0,0,0,0,2,5,0,0,0,5,0,32000,5,0 },
    { 7,330,100,0,0,0,0,1,1,0,0,0,5,0,25800,5,0 },
    { 1,350,170,0,0,0,0,1,3,0,0,0,5,0,50,5,0 },
    { 1,400,103,0,0,0,0,1,3,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 21,0,0,300,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 24,0,0,200,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 1,10,95,0,0,0,0,1,1,0,0,0,5,0,70,5,0 },
    { 21,0,0,40,5,0,0,0,0,0,0,0,5,0,50,5,0 },
    { 21,0,0,2,0,0,0,0,0,0,0,0,5,0,50,5,0 },
    { 21,0,0,10,0,0,0,0,0,0,0,0,5,0,500,5,0 },
    { 21,0,0,80,10,0,0,0,0,0,0,0,5,0,10000,5,0 },
    { 21,0,0,250,10,0,0,0,0,0,0,0,5,0,0,5,0 },
    { 22,0,0,8,0,0,0,1,1,0,0,0,5,0,300,5,0 },
    { 22,0,0,15,0,0,0,1,1,0,0,0,5,0,800,5,0 },
    { 22,0,0,36,5,0,0,1,1,0,0,0,5,0,3200,5,0 },
    { 22,0,0,48,5,0,0,1,1,0,0,0,5,0,4000,5,0 },
    { 22,0,0,64,5,0,0,1,1,0,0,0,5,0,7800,5,0 },
    { 22,0,0,80,5,0,0,1,1,0,0,0,5,0,9600,5,0 },
    { 22,0,0,96,5,0,0,1,1,0,0,0,5,0,12000,5,0 },
    { 22,0,0,112,5,0,0,1,1,0,0,0,5,0,14400,5,0 },
    { 22,0,0,140,5,0,0,1,1,0,0,0,5,0,20000,5,0 },
    { 22,0,0,156,5,0,0,1,1,0,0,0,5,0,25600,5,0 },
    { 22,0,0,178,0,0,0,1,1,0,0,0,5,0,30000,5,0 },
    { 22,0,0,200,10,0,0,1,1,0,0,0,5,0,42000,5,0 },
    { 23,0,0,24,0,0,0,1,1,0,0,0,5,0,1000,5,0 },
    { 23,0,0,40,0,0,0,1,1,0,0,0,5,0,3600,5,0 },
    { 23,0,0,56,0,0,0,1,1,0,0,0,5,0,5800,5,0 },
    { 23,0,0,72,0,0,0,1,1,0,0,0,5,0,8400,5,0 },
    { 23,0,0,88,0,0,0,1,1,0,0,0,5,0,10800,5,0 },
    { 23,0,0,100,5,0,0,1,1,0,0,0,5,0,13200,5,0 },
    { 23,0,0,120,0,0,0,1,1,0,0,0,5,0,15600,5,0 },
    { 23,0,0,144,0,0,0,1,1,0,0,0,5,0,22000,5,0 },
    { 23,0,0,172,0,0,0,1,1,0,0,0,5,0,28000,5,0 },
    { 23,0,0,196,0,0,0,1,1,0,0,0,5,0,36000,5,0 },
    { 23,0,0,220,0,0,0,1,1,0,0,0,5,0,45000,5,0 },
    { 23,0,0,240,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 24,0,0,120,0,0,0,1,1,0,0,0,5,0,12000,5,0 },
    { 24,0,0,136,0,0,0,1,1,0,0,0,5,0,15000,5,0 },
    { 24,0,0,160,0,0,0,1,1,0,0,0,5,0,20000,5,0 },
    { 24,0,0,192,0,0,0,1,1,0,0,0,5,0,24000,5,0 },
    { 24,0,0,200,0,0,0,1,1,0,0,0,5,0,30000,5,0 },
    { 24,0,0,230,5,0,0,1,1,0,0,0,5,0,42000,5,0 },
    { 24,0,0,260,0,0,0,1,1,0,0,0,5,0,50000,5,0 },
    { 24,0,0,300,20,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 25,0,0,5,0,0,0,1,1,0,0,0,5,0,200,5,0 },
    { 25,0,0,12,0,0,0,1,1,0,0,0,5,0,750,5,0 },
    { 25,0,0,32,0,0,0,1,1,0,0,0,5,0,1800,5,0 },
    { 25,0,0,60,5,0,0,1,1,0,0,0,5,0,6400,5,0 },
    { 25,0,0,92,10,0,0,1,1,0,0,0,5,0,11200,5,0 },
    { 25,0,0,128,10,0,0,1,1,0,0,0,5,0,16400,5,0 },
    { 25,0,0,150,10,0,0,1,1,0,0,0,5,0,18000,5,0 },
    { 25,0,0,210,15,0,0,1,1,0,0,0,5,0,32000,5,0 },
    { 26,0,0,10,5,0,0,1,1,0,0,0,5,0,400,5,0 },
    { 26,0,0,28,0,0,0,1,1,0,0,0,5,0,1200,5,0 },
    { 26,0,0,55,0,0,0,1,1,0,0,0,5,0,5600,5,0 },
    { 26,0,0,90,0,0,0,1,1,0,0,0,5,0,11000,5,0 },
    { 26,0,0,130,0,0,0,1,1,0,0,0,5,0,18000,5,0 },
    { 26,0,0,200,10,0,0,1,1,0,0,0,5,0,34000,5,0 },
    { 27,0,0,8,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 27,0,0,80,10,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 27,0,0,150,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 27,0,0,180,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 28,0,0,80,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 28,0,0,160,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 29,0,0,260,0,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 30,0,0,200,10,0,0,1,1,0,0,0,5,0,0,5,0 },
    { 31,0,0,300,10,0,0,0,0,0,0,0,5,0,0,5,0 },
    { 21,0,0,60,5,0,0,1,1,0,0,0,5,0,50,5,0 },
    { 26,0,0,170,5,0,0,0,0,0,0,0,5,0,20000,5,0 },
    { 25,0,0,185,5,0,0,0,0,0,0,0,5,0,20000,5,0 },
    { 25,0,0,210,5,0,0,1,1,0,0,0,5,0,24000,5,0 },
    { 27,0,0,280,0,0,0,1,1,0,0,0,5,0,2,5,0 },
    { 32,0,0,0,0,0,0,0,0,5,40,1,1,0,10,1,0 },
    { 32,0,0,0,0,0,0,0,0,5,120,1,1,0,80,1,0 },
    { 32,0,0,0,0,0,0,0,0,5,300,1,1,0,300,1,0 },
    { 32,0,0,0,0,0,0,0,0,5,999,1,1,0,800,1,0 },
    { 32,0,0,0,0,0,0,0,0,6,0,1,1,0,20,1,0 },
    { 32,0,0,0,0,0,0,0,0,7,0,1,1,0,20,1,0 },
    { 32,0,0,0,0,0,0,0,0,8,9,0,1,0,10000,1,0 },
    { 32,0,0,0,0,0,0,0,0,9,9,0,1,0,10000,1,0 },
    { 32,0,0,0,0,0,0,0,0,10,7,0,1,0,10000,1,0 },
    { 33,0,0,0,0,0,0,0,0,0,0,0,5,0,1000,5,0 },
    { 33,0,0,0,0,0,0,0,0,0,0,0,5,0,5000,5,0 },
    { 33,0,0,0,0,0,0,0,0,0,0,0,5,0,20000,5,0 },
    { 33,0,0,0,0,0,0,0,0,0,0,0,5,0,50000,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,100,5,0 },
    { 32,0,0,0,0,0,0,0,0,11,80,1,1,0,1000,1,0 },
    { 32,0,0,0,0,0,0,0,0,11,200,1,1,0,5000,1,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,100,5,0 },
    { 34,0,0,0,0,0,0,0,0,0,0,0,5,0,2,5,0 },
    { 34,0,0,0,0,0,0,0,0,12,0,4,1,1,2,1,0 },
    { 34,0,0,0,0,0,0,0,0,13,200,4,1,1,2,1,0 },
    { 34,0,0,0,0,0,0,0,0,14,0,4,0,1,2,0,0 },
    { 34,0,0,0,0,0,0,0,0,15,0,4,1,1,2,1,0 },
    { 34,0,0,0,0,0,0,0,0,16,0,4,1,1,2,1,0 },
};

/* data_fd2_battle_class_promotion_data_table @ 0x615FE
 *
 * Job and movement bonus of each promoted form, indexed by form_id -
 * PROMOTED_FORM_BASE (forms 0x20-0x43). Read through
 * fd2_get_class_promotion_data_entry, which subtracts the base itself (0x4E493).
 * fd2_run_class_promotion_menu_main stores job_id in the runtime_char (0x31571);
 * fd2_execute_class_promotion_with_dialog adds mv_bonus to move_range and shows its
 * message only when the bonus is not 0 (0x31708-0x3175E).
 *
 * Entries 0-17 are the default promotions of the basic forms 0x00-0x11. Entries 18-35
 * are, in the same order, the promotions of a unit that holds the key item of its form
 * (PROMOTED_FORM_KEY_ITEM_BASE, 0x31825), listed in
 * data_fd2_ui_per_basic_form_class_change_key_item_id_table. Exceptions:
 *   - Form 0x02 has no key item (0xFF). Its place, entry 20, is CHAR_YUNI_SUMMONER,
 *     the second key-item promotion of CHAR_YUNI (0x31829-0x31846).
 *   - Forms 0x10 and 0x11 have no key item either (0xFF). Inferred: their entries 34
 *     and 35 are never used.
 *   - fd2_build_promotion_candidates_with_targets skips CHAR_LANCELOT (0x317F0), so it
 *     offers neither of his entries, 7 and 25.
 *   - Entry 16 is offered to CHAR_KAILAS, but form 0x30 has no FIGANI.DAT pictures: the game
 *     hangs in the promotion cinematic (0x2A508) before the entry is applied. */
const class_promotion_data_entry data_fd2_battle_class_promotion_data_table[36] = {
    /* idx  form  job                       mv */
    0x09, 0x01,  /*  0  0x20  0x09 JOB_SWORD_MASTER     1 */
    0x0A, 0x00,  /*  1  0x21  0x0A JOB_HOLY_WARRIOR     - */
    0x09, 0x01,  /*  2  0x22  0x09 JOB_SWORD_MASTER     1 */
    0x0A, 0x00,  /*  3  0x23  0x0A JOB_HOLY_WARRIOR     - */
    0x0B, 0x01,  /*  4  0x24  0x0B JOB_HOLY_KNIGHT      1 */
    0x0B, 0x01,  /*  5  0x25  0x0B JOB_HOLY_KNIGHT      1 */
    0x0B, 0x01,  /*  6  0x26  0x0B JOB_HOLY_KNIGHT      1 */
    0x0B, 0x01,  /*  7  0x27  0x0B JOB_HOLY_KNIGHT      1 */
    0x0C, 0x01,  /*  8  0x28  0x0C JOB_SNIPER           1 */
    0x0D, 0x01,  /*  9  0x29  0x0D JOB_ARCHMAGE         1 */
    0x0E, 0x01,  /* 10  0x2A  0x0E JOB_PRIEST           1 */
    0x0E, 0x01,  /* 11  0x2B  0x0E JOB_PRIEST           1 */
    0x10, 0x00,  /* 12  0x2C  0x10 JOB_GLADIATOR        - */
    0x0C, 0x01,  /* 13  0x2D  0x0C JOB_SNIPER           1 */
    0x0D, 0x01,  /* 14  0x2E  0x0D JOB_ARCHMAGE         1 */
    0x10, 0x00,  /* 15  0x2F  0x10 JOB_GLADIATOR        - */
    0x0A, 0x00,  /* 16  0x30  0x0A JOB_HOLY_WARRIOR     - */
    0x0F, 0x01,  /* 17  0x31  0x0F JOB_DRAGON_SWORDSMAN 1 */
    0x11, 0x02,  /* 18  0x32  0x11 JOB_HERO             2 */
    0x12, 0x00,  /* 19  0x33  0x12 JOB_MAGIC_WARRIOR    - */
    0x15, 0x02,  /* 20  0x34  0x15 JOB_SUMMONER         2 */
    0x12, 0x00,  /* 21  0x35  0x12 JOB_MAGIC_WARRIOR    - */
    0x13, 0x02,  /* 22  0x36  0x13 JOB_DRAGON_KNIGHT    2 */
    0x13, 0x02,  /* 23  0x37  0x13 JOB_DRAGON_KNIGHT    2 */
    0x13, 0x02,  /* 24  0x38  0x13 JOB_DRAGON_KNIGHT    2 */
    0x13, 0x02,  /* 25  0x39  0x13 JOB_DRAGON_KNIGHT    2 */
    0x14, 0x01,  /* 26  0x3A  0x14 JOB_SHARPSHOOTER     1 */
    0x16, 0x01,  /* 27  0x3B  0x16 JOB_SAINT            1 */
    0x16, 0x01,  /* 28  0x3C  0x16 JOB_SAINT            1 */
    0x16, 0x01,  /* 29  0x3D  0x16 JOB_SAINT            1 */
    0x18, 0x01,  /* 30  0x3E  0x18 JOB_WAR_SAINT        1 */
    0x14, 0x01,  /* 31  0x3F  0x14 JOB_SHARPSHOOTER     1 */
    0x16, 0x01,  /* 32  0x40  0x16 JOB_SAINT            1 */
    0x18, 0x01,  /* 33  0x41  0x18 JOB_WAR_SAINT        1 */
    0x12, 0x00,  /* 34  0x42  0x12 JOB_MAGIC_WARRIOR    - */
    0x17, 0x01   /* 35  0x43  0x17 JOB_NINJA            1 */
};

/* data_fd2_battle_movement_cost_table @ 0x61646
 *
 * Steps a unit spends to enter a tile: JOB_COUNT rows of 20 bytes, one row per job id,
 * each indexed by tile_attribute.terrain_class. fd2_get_movement_cost_table_for_job
 * returns a row. The two map searches subtract the entry from the steps left and
 * refuse the tile when it is larger (0x4E188, 0x4E34A). MOVEMENT_COST_IMPASSABLE (20)
 * marks terrain closed to the job, but only by its size: a search with
 * AI_PATHFIND_EXTENDED_STEPS (28) steps can still cross one such tile.
 *
 * The row is not always the unit's own job: a flying unit uses JOB_DRAGON_KNIGHT, and
 * 達克塞 (CHAR_DAKSE) uses JOB_GLADIATOR when the player moves him (0x18902) and
 * JOB_SWORDSMAN when the AI walks him (0x14BD5, 0x14175) or he is teleported
 * (0x116C4). The JOB_DRAGON row is 1 everywhere; fd2_compute_aoe_targets and
 * fd2_ai_score_offensive_spell use it to measure ranges that terrain does not shorten
 * (0x14852, 0x159A5). */
const uint8 data_fd2_battle_movement_cost_table[580] = {
     1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  0 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  1 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  2 */
     1,20, 2, 3, 3,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  3 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  4 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  5 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  6 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  7 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  8 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job  9 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 10 */
     1,20, 2, 3, 3,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 11 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 12 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 13 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 14 */
     1, 1, 1, 1, 1,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 15 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 16 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 17 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 18 */
     1, 1, 1, 1, 1,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 19 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 20 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 21 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 22 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 23 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 24 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 25 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 26 */
     1,20, 1, 2, 2,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,  /* job 27 */
    20,20,20,20, 1,20, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1  /* job 28 */
};

/* data_fd2_battle_job_allowed_items_table @ 0x6188A
 *
 * Item types each job may equip, one row per job id (JOB_COUNT rows). Read through
 * fd2_get_job_allowed_items_table_entry by fd2_check_job_can_equip_item, which
 * compares the item's item_effect.type with the six item_types of the row
 * (0x1C206-0x1C211); 0xFF fills the unused places and equals no item type. */
const job_allowed_items_entry data_fd2_battle_job_allowed_items_table[29] = {
    0xFF,0xFF,0xFF,0xFF,0xFF,0xFF,0x01,  /* job  0 */
    0x01,0x15,0x16,0xFF,0xFF,0xFF,0x01,  /* job  1 */
    0x04,0x15,0x16,0x17,0x18,0xFF,0x01,  /* job  2 */
    0x03,0x15,0x16,0x17,0xFF,0xFF,0x01,  /* job  3 */
    0x05,0x15,0x16,0xFF,0xFF,0xFF,0x01,  /* job  4 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job  5 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job  6 */
    0x02,0x15,0x16,0xFF,0xFF,0xFF,0x01,  /* job  7 */
    0x07,0x15,0x1A,0x0D,0xFF,0xFF,0x01,  /* job  8 */
    0x01,0x09,0x15,0x16,0xFF,0xFF,0x01,  /* job  9 */
    0x04,0x15,0x16,0x17,0x18,0xFF,0x01,  /* job 10 */
    0x03,0x0A,0x15,0x16,0x17,0x18,0x01,  /* job 11 */
    0x05,0x0C,0x15,0x16,0xFF,0xFF,0x01,  /* job 12 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job 13 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job 14 */
    0x01,0x0B,0x15,0x16,0xFF,0xFF,0x01,  /* job 15 */
    0x07,0x15,0x1A,0xFF,0xFF,0xFF,0x01,  /* job 16 */
    0x01,0x09,0x15,0x16,0x17,0xFF,0x01,  /* job 17 */
    0x04,0x15,0x16,0x17,0x18,0xFF,0x01,  /* job 18 */
    0x03,0x15,0x16,0x17,0xFF,0xFF,0x01,  /* job 19 */
    0x05,0x15,0x16,0x17,0xFF,0xFF,0x01,  /* job 20 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job 21 */
    0x06,0x15,0x19,0xFF,0xFF,0xFF,0x01,  /* job 22 */
    0x01,0x0B,0x15,0x16,0xFF,0xFF,0x01,  /* job 23 */
    0x07,0x15,0x1A,0xFF,0xFF,0xFF,0x01,  /* job 24 */
    0x08,0x1B,0xFF,0xFF,0xFF,0xFF,0x01,  /* job 25 */
    0xFF,0xFF,0xFF,0xFF,0xFF,0xFF,0x01,  /* job 26 */
    0xFF,0xFF,0xFF,0xFF,0xFF,0xFF,0x01,  /* job 27 */
    0x07,0x15,0x1A,0xFF,0xFF,0xFF,0x01   /* job 28 */
};

/* data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b @ 0x619A9
 *
 * The six attack-hit animation scripts, packed one after another. Each is an
 * attack_anim_script: a step count, then a (sprite_id, sfx_id) pair per step, where
 * sfx_id ATTACK_ANIM_NO_SFX plays no sound. The pool is a byte array because the
 * scripts differ in length (1 + 2 * step_count bytes). Reached only through
 * data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21; played by
 * fd2_animate_attack_hit_sequence (0x1E9D3, 0x1EA63, 0x1EAB5). */
const uint8 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[84] = {
    /* +0  record A (step_count 6) */
    0x06, 0x00,0xFF, 0x01,0x00, 0x02,0xFF, 0x03,0xFF, 0x04,0xFF, 0x05,0xFF,
    /* +13 record B (step_count 6) */
    0x06, 0x06,0x03, 0x07,0x03, 0x08,0x03, 0x09,0xFF, 0x0A,0xFF, 0x0B,0xFF,
    /* +26 record C (step_count 6) */
    0x06, 0x0C,0xFF, 0x0D,0x01, 0x0E,0xFF, 0x0F,0xFF, 0x10,0xFF, 0x11,0xFF,
    /* +39 record D (step_count 8) */
    0x08, 0x12,0x02, 0x13,0x02, 0x14,0x02, 0x15,0xFF, 0x16,0xFF, 0x17,0xFF, 0x18,0xFF, 0x19,0xFF,
    /* +56 record E (step_count 8) */
    0x08, 0x1F,0x05, 0x20,0x05, 0x21,0x05, 0x22,0xFF, 0x23,0xFF, 0x24,0xFF, 0x25,0xFF, 0x26,0xFF,
    /* +73 record F (step_count 5) */
    0x05, 0x1A,0xFF, 0x1B,0x03, 0x1C,0xFF, 0x1D,0xFF, 0x1E,0xFF
};

/* data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 @ 0x61955
 *
 * Attack-hit animation script of each weapon type, indexed by the item_effect.type of
 * the attacker's weapon (enum item_type, 0 .. ITEM_TYPE_WEAPON_LAST; no item has type
 * 0 or 2). Several types share a script. Read through
 * fd2_get_attack_anim_pattern_for_weapon, whose only caller is
 * fd2_animate_attack_hit_sequence (0x1E9C5-0x1E9C9). The entries point into
 * data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b. */
const attack_anim_script *const data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21[21] = {
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx  0 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx  1 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx  2 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[13],  /* idx  3 -> 0x619B6 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[26],  /* idx  4 -> 0x619C3 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[39],  /* idx  5 -> 0x619D0 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx  6 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[73],  /* idx  7 -> 0x619F2 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx  8 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx  9 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[13],  /* idx 10 -> 0x619B6 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[39],  /* idx 11 -> 0x619D0 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx 12 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx 13 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[73],  /* idx 14 -> 0x619F2 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx 15 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx 16 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[13],  /* idx 17 -> 0x619B6 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[0],   /* idx 18 -> 0x619A9 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56],  /* idx 19 -> 0x619E1 */
    (const attack_anim_script *)&data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b[56]   /* idx 20 -> 0x619E1 */
};

/* data_fd2_battle_spell_effect_table @ 0x619FD
 *
 * Damage or healing amount, hit chance, ranges, MP cost and target side of every
 * spell, indexed by spell id (0x00-0x23, SPELL_COUNT entries). The fields are
 * described at spell_effect in table.h. Read through fd2_get_spell_effect_entry. */
const spell_effect data_fd2_battle_spell_effect_table[36] = {
    { 50, 90, 5, 0, 2, 0 },  /* 0x00 */
    { 120, 90, 5, 0, 6, 0 },  /* 0x01 */
    { 250, 90, 5, 1, 20, 0 },  /* 0x02 */
    { 500, 85, 5, 1, 42, 0 },  /* 0x03 */
    { 40, 85, 4, 1, 4, 0 },  /* 0x04 */
    { 100, 80, 4, 1, 15, 0 },  /* 0x05 */
    { 220, 80, 4, 2, 30, 0 },  /* 0x06 */
    { 450, 80, 4, 2, 60, 0 },  /* 0x07 */
    { 440, 100, 8, 0, 24, 0 },  /* 0x08 */
    { 999, 50, 3, 0, 30, 0 },  /* 0x09 */
    { 80, 95, 0, 5, 18, 0 },  /* 0x0A */
    { 160, 90, 0, 7, 45, 0 },  /* 0x0B */
    { 340, 90, 0, 9, 80, 0 },  /* 0x0C */
    { 70, 0, 4, 0, 3, 1 },  /* 0x0D */
    { 140, 0, 4, 1, 10, 1 },  /* 0x0E */
    { 260, 0, 5, 2, 20, 1 },  /* 0x0F */
    { 500, 0, 5, 3, 40, 1 },  /* 0x10 */
    { 0, 0, 4, 2, 5, 1 },  /* 0x11 */
    { 0, 0, 4, 2, 5, 1 },  /* 0x12 */
    { 0, 0, 4, 2, 8, 1 },  /* 0x13 */
    { 0, 0, 4, 2, 5, 1 },  /* 0x14 */
    { 0, 0, 4, 2, 5, 1 },  /* 0x15 */
    { 0, 0, 4, 2, 8, 0 },  /* 0x16 */
    { 0, 0, 3, 0, 20, 3 },  /* 0x17 */
    { 0, 0, 5, 1, 22, 0 },  /* 0x18 */
    { 0, 0, 3, 1, 24, 1 },  /* 0x19 */
    { 10, 50, 4, 2, 8, 0 },  /* 0x1A */
    { 10, 50, 4, 2, 10, 0 },  /* 0x1B */
    { 0, 0, 1, 0, 22, 0 },  /* 0x1C */
    { 0, 0, 0, 2, 26, 0 },  /* 0x1D */
    { 0, 0, 20, 0, 24, 0 },  /* 0x1E */
    { 0, 0, 0, 2, 26, 0 },  /* 0x1F */
    { 800, 90, 5, 3, 76, 0 },  /* 0x20 */
    { 0, 0, 5, 3, 52, 1 },  /* 0x21 */
    { 0, 0, 5, 3, 28, 1 },  /* 0x22 */
    { 0, 0, 4, 2, 36, 0 },  /* 0x23 */
};

/* data_fd2_battle_enemy_data_table @ 0x61AF9
 *
 * Race, job and per-level stats of the units from id UNIT_ID_BASE on, indexed by unit
 * id - UNIT_ID_BASE (unit ids 0x44-0x87, ENEMY_DATA_COUNT entries). Read through
 * fd2_get_enemy_data_entry; the callers subtract the base.
 * fd2_init_runtime_char_for_battle multiplies the *_per_level stats by the level of
 * the spawn record (0x10DB4-0x10E19). exp_per_level times the unit's level is the base
 * of the EXP for hitting it; a unit that survives gives only the share of the damage
 * done (0x1C8BC-0x1C8DA, 0x2A243-0x2A275). */
const enemy_data data_fd2_battle_enemy_data_table[68] = {
    { 1, 2, 18, 0, 5, 2, 1, 4, 30 },  /* 0x00 */
    { 1, 3, 20, 0, 8, 2, 1, 7, 30 },  /* 0x01 */
    { 1, 2, 16, 0, 5, 2, 1, 4, 30 },  /* 0x02 */
    { 3, 8, 20, 0, 10, 6, 2, 5, 30 },  /* 0x03 */
    { 2, 12, 46, 0, 12, 7, 4, 5, 30 },  /* 0x04 */
    { 4, 15, 24, 0, 16, 11, 5, 7, 30 },  /* 0x05 */
    { 1, 2, 12, 0, 5, 2, 1, 4, 30 },  /* 0x06 */
    { 1, 2, 12, 0, 5, 2, 1, 4, 30 },  /* 0x07 */
    { 1, 2, 14, 0, 5, 4, 1, 4, 30 },  /* 0x08 */
    { 1, 2, 18, 0, 8, 4, 2, 4, 45 },  /* 0x09 */
    { 1, 2, 23, 0, 10, 5, 2, 3, 70 },  /* 0x0A */
    { 1, 2, 30, 0, 16, 7, 4, 4, 120 },  /* 0x0B */
    { 1, 2, 54, 0, 24, 9, 5, 4, 120 },  /* 0x0C */
    { 1, 2, 60, 0, 25, 15, 6, 4, 120 },  /* 0x0D */
    { 1, 3, 15, 0, 8, 1, 1, 7, 40 },  /* 0x0E */
    { 1, 3, 20, 0, 8, 2, 2, 8, 75 },  /* 0x0F */
    { 1, 11, 44, 4, 26, 12, 4, 8, 180 },  /* 0x10 */
    { 1, 3, 48, 0, 22, 6, 5, 8, 160 },  /* 0x11 */
    { 1, 19, 31, 0, 16, 7, 3, 9, 80 },  /* 0x12 */
    { 1, 4, 12, 0, 4, 2, 2, 4, 40 },  /* 0x13 */
    { 1, 4, 36, 0, 17, 8, 6, 4, 128 },  /* 0x14 */
    { 1, 12, 30, 0, 20, 10, 6, 5, 130 },  /* 0x15 */
    { 1, 5, 10, 5, 2, 1, 2, 3, 50 },  /* 0x16 */
    { 1, 5, 39, 20, 12, 5, 4, 3, 130 },  /* 0x17 */
    { 1, 13, 29, 24, 14, 6, 4, 4, 200 },  /* 0x18 */
    { 1, 6, 12, 4, 5, 2, 1, 3, 50 },  /* 0x19 */
    { 1, 6, 41, 17, 17, 7, 5, 3, 120 },  /* 0x1A */
    { 1, 14, 33, 20, 18, 8, 4, 4, 160 },  /* 0x1B */
    { 1, 7, 14, 0, 7, 1, 1, 4, 21 },  /* 0x1C */
    { 1, 7, 24, 0, 8, 3, 2, 4, 33 },  /* 0x1D */
    { 1, 7, 70, 0, 34, 26, 12, 5, 200 },  /* 0x1E */
    { 1, 1, 36, 0, 20, 12, 4, 6, 110 },  /* 0x1F */
    { 1, 8, 45, 0, 22, 12, 5, 5, 150 },  /* 0x20 */
    { 1, 16, 46, 0, 24, 12, 6, 5, 160 },  /* 0x21 */
    { 8, 2, 16, 0, 8, 2, 1, 5, 40 },  /* 0x22 */
    { 8, 2, 22, 0, 10, 3, 2, 5, 60 },  /* 0x23 */
    { 10, 26, 80, 80, 20, 10, 4, 0, 250 },  /* 0x24 */
    { 10, 26, 80, 80, 20, 10, 4, 0, 250 },  /* 0x25 */
    { 4, 2, 25, 0, 13, 8, 3, 6, 100 },  /* 0x26 */
    { 4, 5, 20, 30, 11, 6, 3, 6, 120 },  /* 0x27 */
    { 5, 26, 38, 4, 28, 16, 6, 5, 170 },  /* 0x28 */
    { 5, 26, 40, 5, 30, 18, 6, 6, 180 },  /* 0x29 */
    { 5, 26, 40, 6, 33, 20, 6, 6, 200 },  /* 0x2A */
    { 6, 25, 40, 0, 20, 16, 3, 4, 80 },  /* 0x2B */
    { 6, 25, 45, 0, 22, 12, 4, 7, 120 },  /* 0x2C */
    { 6, 25, 100, 0, 0, 20, 0, 0, 180 },  /* 0x2D */
    { 6, 25, 36, 0, 18, 14, 5, 4, 150 },  /* 0x2E */
    { 6, 25, 34, 0, 15, 16, 3, 4, 150 },  /* 0x2F */
    { 6, 25, 100, 0, 20, 13, 3, 5, 140 },  /* 0x30 */
    { 1, 7, 30, 0, 5, 3, 2, 4, 99 },  /* 0x31 */
    { 1, 3, 12, 0, 8, 3, 1, 6, 80 },  /* 0x32 */
    { 1, 10, 120, 0, 20, 12, 5, 4, 120 },  /* 0x33 */
    { 1, 10, 90, 0, 20, 10, 4, 5, 255 },  /* 0x34 */
    { 9, 28, 42, 0, 31, 28, 5, 4, 100 },  /* 0x35 */
    { 7, 26, 150, 14, 22, 10, 3, 2, 250 },  /* 0x36 */
    { 7, 26, 160, 20, 20, 16, 4, 3, 250 },  /* 0x37 */
    { 7, 26, 145, 28, 23, 10, 4, 5, 250 },  /* 0x38 */
    { 7, 26, 140, 25, 24, 9, 4, 4, 250 },  /* 0x39 */
    { 9, 26, 300, 200, 15, 8, 3, 5, 255 },  /* 0x3A */
    { 10, 26, 120, 80, 20, 10, 4, 0, 250 },  /* 0x3B */
    { 9, 26, 500, 20, 20, 10, 5, 5, 255 },  /* 0x3C */
    { 9, 26, 500, 20, 20, 10, 5, 5, 255 },  /* 0x3D */
    { 9, 26, 500, 20, 20, 10, 5, 5, 255 },  /* 0x3E */
    { 9, 26, 500, 20, 20, 10, 5, 5, 255 },  /* 0x3F */
    { 1, 22, 12, 0, 1, 3, 0, 4, 1 },  /* 0x40 */
    { 1, 27, 12, 0, 1, 3, 1, 4, 1 },  /* 0x41 */
    { 1, 27, 14, 0, 1, 2, 1, 4, 1 },  /* 0x42 */
    { 1, 27, 33, 0, 1, 2, 2, 4, 1 },  /* 0x43 */
};

/* data_fd2_battle_character_base_table @ 0x61DA1
 *
 * Starting data of the characters, indexed by character id (0x00-0x1F,
 * CHARACTER_BASE_COUNT entries); the fields are described at character_base in
 * table.h. Read through fd2_get_char_base_entry, always together with the character's
 * entry of data_fd2_battle_character_growth_table: HP and MP start at base + growth
 * min * (level - 1), AP, DP and DX at base + growth min * level (0x10E42-0x10EB9,
 * 0x112EE-0x11422). */
const character_base data_fd2_battle_character_base_table[32] = {
    { 1, 1, 1, 42, 0, 4, { 0, 0, 0, 0 }, { 0, 132 }, { 192, 255, 255, 255 }, 0, 0, 0 },  /* 00 */
    { 1, 2, 3, 36, 0, 4, { 0, 0, 0, 0 }, { 0, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 01 */
    { 1, 1, 4, 40, 0, 4, { 0, 0, 0, 0 }, { 0, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 02 */
    { 1, 2, 23, 30, 0, 4, { 0, 0, 0, 0 }, { 36, 147 }, { 255, 255, 255, 255 }, 12, 0, 8 },  /* 03 */
    { 1, 3, 1, 48, 0, 7, { 0, 0, 0, 0 }, { 20, 128 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 04 */
    { 1, 3, 8, 72, 0, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 05 */
    { 1, 3, 18, 70, 0, 6, { 0, 0, 0, 0 }, { 23, 135 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 06 */
    { 1, 11, 4, 281, 0, 8, { 0, 0, 0, 0 }, { 30, 150 }, { 255, 255, 255, 255 }, 185, 110, 48 },  /* 07 */
    { 1, 4, 3, 32, 0, 4, { 0, 0, 0, 0 }, { 44, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 08 */
    { 1, 5, 1, 28, 8, 4, { 1, 0, 0, 0 }, { 52, 164 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 09 */
    { 1, 6, 8, 38, 12, 3, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0A */
    { 1, 6, 16, 30, 24, 3, { 0, 64, 64, 0 }, { 54, 167 }, { 209, 255, 255, 255 }, 0, 0, 0 },  /* 0B */
    { 1, 8, 10, 52, 0, 5, { 0, 0, 0, 0 }, { 62, 172 }, { 255, 255, 255, 255 }, 0, 19, 0 },  /* 0C */
    { 2, 4, 8, 40, 0, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0D */
    { 2, 5, 16, 66, 40, 4, { 50, 0, 0, 0 }, { 55, 168 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 0E */
    { 3, 8, 23, 100, 0, 5, { 0, 0, 0, 0 }, { 63, 174 }, { 255, 255, 255, 255 }, 40, 40, 10 },  /* 0F */
    { 4, 15, 2, 330, 0, 7, { 0, 0, 0, 0 }, { 16, 138 }, { 255, 255, 255, 255 }, 210, 160, 40 },  /* 10 */
    { 4, 1, 21, 65, 0, 6, { 0, 0, 0, 0 }, { 4, 136 }, { 255, 255, 255, 255 }, 0, 0, 14 },  /* 11 */
    { 1, 9, 1, 280, 8, 5, { 0, 0, 0, 0 }, { 7, 138 }, { 255, 255, 255, 255 }, 170, 130, 45 },  /* 12 */
    { 1, 9, 10, 272, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 160, 110, 40 },  /* 13 */
    { 1, 19, 8, 290, 0, 9, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 180, 110, 45 },  /* 14 */
    { 1, 22, 5, 220, 140, 4, { 0, 193, 124, 0 }, { 57, 169 }, { 255, 255, 255, 255 }, 80, 77, 35 },  /* 15 */
    { 1, 24, 12, 316, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 200, 140, 60 },  /* 16 */
    { 2, 20, 5, 235, 0, 5, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 170, 70, 55 },  /* 17 */
    { 2, 14, 8, 190, 150, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 50, 60, 36 },  /* 18 */
    { 3, 23, 5, 380, 20, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 180, 110, 50 },  /* 19 */
    { 4, 15, 15, 294, 0, 7, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 114, 122, 60 },  /* 1A */
    { 4, 15, 5, 300, 0, 7, { 0, 0, 0, 0 }, { 17, 139 }, { 255, 255, 255, 255 }, 210, 130, 45 },  /* 1B */
    { 5, 28, 10, 300, 10, 5, { 0, 64, 2, 4 }, { 65, 176 }, { 255, 255, 255, 255 }, 135, 100, 42 },  /* 1C */
    { 5, 13, 20, 150, 60, 6, { 0, 28, 2, 12 }, { 59, 170 }, { 255, 255, 255, 255 }, 100, 70, 0 },  /* 1D */
    { 6, 25, 1, 50, 0, 4, { 0, 0, 0, 0 }, { 72, 178 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 1E */
    { 6, 25, 25, 12, 0, 4, { 0, 0, 0, 0 }, { 0, 129 }, { 255, 255, 255, 255 }, 0, 0, 0 },  /* 1F */
};

/* data_fd2_battle_character_growth_table @ 0x620A1
 *
 * Stat gains per level and spell list of each form, indexed by runtime_char.form_id
 * (0x00-0x1F characters, 0x20-0x43 promoted forms, CHARACTER_GROWTH_COUNT entries).
 * Read through fd2_get_char_growth_entry. The starting stats of a character use the
 * min of each range (see data_fd2_battle_character_base_table); a level-up
 * (0x1E45B-0x1E4C7) and a promotion (0x31694-0x316F1) roll one gain per stat. A
 * promotion rolls from the entry of the new form. */
const character_growth data_fd2_battle_character_growth_table[68] = {
    { 0x06, 0x08, 0x04, 0x06, 0x02, 0x03, 0x08, 0x0c, 0x00, 0x00, 0xff },  /*   0 */
    { 0x07, 0x0a, 0x04, 0x06, 0x01, 0x03, 0x0a, 0x0f, 0x00, 0x00, 0xff },  /*   1 */
    { 0x06, 0x09, 0x04, 0x06, 0x02, 0x03, 0x07, 0x0c, 0x00, 0x00, 0xff },  /*   2 */
    { 0x06, 0x08, 0x05, 0x07, 0x01, 0x01, 0x0c, 0x10, 0x00, 0x00, 0xff },  /*   3 */
    { 0x06, 0x09, 0x04, 0x05, 0x02, 0x02, 0x08, 0x0b, 0x00, 0x00, 0xff },  /*   4 */
    { 0x06, 0x08, 0x05, 0x07, 0x02, 0x03, 0x06, 0x08, 0x00, 0x00, 0xff },  /*   5 */
    { 0x07, 0x0a, 0x05, 0x08, 0x02, 0x03, 0x0a, 0x0d, 0x00, 0x00, 0xff },  /*   6 */
    { 0x0d, 0x11, 0x09, 0x0c, 0x03, 0x05, 0x0d, 0x12, 0x00, 0x00, 0xff },  /*   7 */
    { 0x05, 0x08, 0x02, 0x04, 0x02, 0x03, 0x06, 0x09, 0x00, 0x00, 0xff },  /*   8 */
    { 0x03, 0x06, 0x02, 0x05, 0x01, 0x03, 0x05, 0x09, 0x04, 0x08, 0x00 },  /*   9 */
    { 0x03, 0x05, 0x02, 0x06, 0x01, 0x02, 0x04, 0x08, 0x04, 0x07, 0x01 },  /*  10 */
    { 0x02, 0x04, 0x03, 0x07, 0x01, 0x02, 0x06, 0x09, 0x03, 0x06, 0x02 },  /*  11 */
    { 0x08, 0x0a, 0x05, 0x06, 0x01, 0x04, 0x0b, 0x0e, 0x00, 0x00, 0xff },  /*  12 */
    { 0x05, 0x07, 0x03, 0x04, 0x02, 0x03, 0x06, 0x09, 0x00, 0x00, 0xff },  /*  13 */
    { 0x03, 0x05, 0x02, 0x03, 0x01, 0x03, 0x06, 0x08, 0x04, 0x08, 0x03 },  /*  14 */
    { 0x08, 0x0c, 0x04, 0x06, 0x01, 0x03, 0x0a, 0x0c, 0x00, 0x00, 0xff },  /*  15 */
    { 0x0a, 0x0f, 0x08, 0x0d, 0x02, 0x04, 0x0d, 0x11, 0x00, 0x00, 0xff },  /*  16 */
    { 0x07, 0x0b, 0x05, 0x08, 0x02, 0x03, 0x09, 0x0d, 0x00, 0x00, 0xff },  /*  17 */
    { 0x09, 0x0f, 0x07, 0x0b, 0x02, 0x04, 0x0c, 0x10, 0x06, 0x08, 0x05 },  /*  18 */
    { 0x0a, 0x0f, 0x07, 0x0a, 0x02, 0x03, 0x0c, 0x10, 0x06, 0x08, 0xff },  /*  19 */
    { 0x09, 0x0f, 0x05, 0x07, 0x02, 0x03, 0x0b, 0x11, 0x00, 0x00, 0xff },  /*  20 */
    { 0x08, 0x0c, 0x07, 0x0b, 0x02, 0x03, 0x0a, 0x0c, 0x0c, 0x0f, 0xff },  /*  21 */
    { 0x0b, 0x0e, 0x06, 0x08, 0x02, 0x04, 0x10, 0x14, 0x00, 0x00, 0xff },  /*  22 */
    { 0x09, 0x0e, 0x04, 0x07, 0x02, 0x05, 0x08, 0x0c, 0x00, 0x00, 0xff },  /*  23 */
    { 0x06, 0x08, 0x04, 0x07, 0x02, 0x05, 0x09, 0x0b, 0x12, 0x18, 0xff },  /*  24 */
    { 0x0a, 0x0d, 0x06, 0x09, 0x03, 0x06, 0x0c, 0x0f, 0x04, 0x07, 0xff },  /*  25 */
    { 0x0c, 0x11, 0x0a, 0x0c, 0x02, 0x04, 0x12, 0x19, 0x00, 0x00, 0xff },  /*  26 */
    { 0x0a, 0x0f, 0x09, 0x0d, 0x02, 0x04, 0x0e, 0x12, 0x00, 0x00, 0xff },  /*  27 */
    { 0x0c, 0x0f, 0x08, 0x0c, 0x02, 0x03, 0x0f, 0x16, 0x04, 0x06, 0x11 },  /*  28 */
    { 0x08, 0x0e, 0x08, 0x0c, 0x03, 0x06, 0x0e, 0x16, 0x0c, 0x10, 0x08 },  /*  29 */
    { 0x07, 0x0e, 0x06, 0x0d, 0x02, 0x04, 0x08, 0x0f, 0x00, 0x00, 0xff },  /*  30 */
    { 0x08, 0x0e, 0x07, 0x0e, 0x02, 0x04, 0x0c, 0x0f, 0x00, 0x00, 0xff },  /*  31 */
    { 0x08, 0x0c, 0x05, 0x08, 0x03, 0x05, 0x0a, 0x0d, 0x07, 0x09, 0x04 },  /*  32 */
    { 0x0d, 0x11, 0x09, 0x0b, 0x02, 0x04, 0x0f, 0x14, 0x00, 0x00, 0xff },  /*  33 */
    { 0x08, 0x0a, 0x06, 0x09, 0x02, 0x04, 0x0a, 0x0f, 0x05, 0x07, 0x06 },  /*  34 */
    { 0x0d, 0x12, 0x0b, 0x0f, 0x02, 0x04, 0x10, 0x16, 0x00, 0x00, 0xff },  /*  35 */
    { 0x09, 0x0d, 0x07, 0x09, 0x02, 0x04, 0x0c, 0x10, 0x00, 0x00, 0xff },  /*  36 */
    { 0x09, 0x0d, 0x08, 0x0a, 0x02, 0x04, 0x0b, 0x0f, 0x00, 0x00, 0xff },  /*  37 */
    { 0x0a, 0x0e, 0x08, 0x0a, 0x02, 0x04, 0x0c, 0x10, 0x00, 0x00, 0xff },  /*  38 */
    { 0x08, 0x0c, 0x03, 0x06, 0x02, 0x04, 0x0a, 0x0f, 0x00, 0x00, 0xff },  /*  39 */
    { 0x09, 0x0b, 0x07, 0x0a, 0x02, 0x04, 0x09, 0x0d, 0x00, 0x00, 0xff },  /*  40 */
    { 0x08, 0x0c, 0x04, 0x07, 0x02, 0x05, 0x09, 0x0d, 0x0f, 0x14, 0x07 },  /*  41 */
    { 0x08, 0x0c, 0x05, 0x09, 0x03, 0x05, 0x0b, 0x0d, 0x0c, 0x10, 0x09 },  /*  42 */
    { 0x07, 0x0b, 0x06, 0x0b, 0x03, 0x05, 0x0c, 0x0e, 0x0a, 0x0e, 0x12 },  /*  43 */
    { 0x0a, 0x0e, 0x06, 0x09, 0x03, 0x05, 0x0d, 0x12, 0x00, 0x00, 0xff },  /*  44 */
    { 0x08, 0x0c, 0x04, 0x07, 0x02, 0x04, 0x08, 0x0c, 0x00, 0x00, 0xff },  /*  45 */
    { 0x08, 0x0e, 0x06, 0x09, 0x03, 0x04, 0x08, 0x0b, 0x12, 0x16, 0x08 },  /*  46 */
    { 0x09, 0x0d, 0x07, 0x0a, 0x02, 0x04, 0x0e, 0x12, 0x00, 0x00, 0xff },  /*  47 */
    { 0x0a, 0x0c, 0x06, 0x08, 0x02, 0x03, 0x0f, 0x14, 0x00, 0x00, 0xff },  /*  48 */
    { 0x0b, 0x0e, 0x08, 0x0b, 0x02, 0x04, 0x0c, 0x12, 0x00, 0x00, 0xff },  /*  49 */
    { 0x0a, 0x0f, 0x07, 0x0a, 0x02, 0x04, 0x0c, 0x0f, 0x08, 0x0c, 0x0a },  /*  50 */
    { 0x0d, 0x10, 0x0a, 0x0c, 0x02, 0x03, 0x0f, 0x14, 0x08, 0x0c, 0x0f },  /*  51 */
    { 0x09, 0x0c, 0x06, 0x09, 0x03, 0x05, 0x0c, 0x12, 0x14, 0x1e, 0x13 },  /*  52 */
    { 0x0d, 0x10, 0x0b, 0x0f, 0x02, 0x03, 0x10, 0x16, 0x08, 0x0c, 0x10 },  /*  53 */
    { 0x09, 0x0d, 0x07, 0x09, 0x02, 0x04, 0x0c, 0x10, 0x00, 0x00, 0xff },  /*  54 */
    { 0x09, 0x0e, 0x08, 0x0a, 0x02, 0x04, 0x0b, 0x0f, 0x00, 0x00, 0xff },  /*  55 */
    { 0x0a, 0x0e, 0x07, 0x09, 0x02, 0x04, 0x0b, 0x0f, 0x00, 0x00, 0xff },  /*  56 */
    { 0x08, 0x0c, 0x03, 0x05, 0x02, 0x04, 0x0a, 0x0c, 0x00, 0x00, 0xff },  /*  57 */
    { 0x0c, 0x0e, 0x07, 0x0a, 0x02, 0x04, 0x0a, 0x0f, 0x00, 0x00, 0xff },  /*  58 */
    { 0x08, 0x0c, 0x05, 0x08, 0x02, 0x05, 0x0c, 0x0f, 0x0b, 0x10, 0x0e },  /*  59 */
    { 0x09, 0x0d, 0x05, 0x08, 0x03, 0x05, 0x0b, 0x0d, 0x0e, 0x12, 0x0b },  /*  60 */
    { 0x08, 0x0d, 0x05, 0x0a, 0x03, 0x05, 0x0d, 0x10, 0x0a, 0x0e, 0x0c },  /*  61 */
    { 0x0c, 0x0f, 0x07, 0x09, 0x03, 0x06, 0x0e, 0x12, 0x00, 0x00, 0xff },  /*  62 */
    { 0x09, 0x0d, 0x04, 0x07, 0x02, 0x04, 0x09, 0x0d, 0x00, 0x00, 0xff },  /*  63 */
    { 0x08, 0x0a, 0x07, 0x09, 0x03, 0x05, 0x08, 0x0b, 0x0e, 0x12, 0x0d },  /*  64 */
    { 0x0a, 0x0f, 0x07, 0x09, 0x02, 0x05, 0x0e, 0x12, 0x00, 0x00, 0xff },  /*  65 */
    { 0x0a, 0x0c, 0x0a, 0x0c, 0x02, 0x02, 0x0c, 0x12, 0x00, 0x00, 0xff },  /*  66 */
    { 0x08, 0x0c, 0x08, 0x0a, 0x03, 0x03, 0x0a, 0x0f, 0x00, 0x00, 0xff },  /*  67 */
};

/* data_fd2_battle_spell_learning_table @ 0x626B3
 *
 * Spells learned on level-up, indexed by character_growth.spell_learning_idx, not by
 * character or job (SPELL_LEARNING_COUNT entries). Each entry holds six (level,
 * spell_id) pairs; level 0xFF marks an unused pair.
 * fd2_process_xp_and_level_up_for_char, the only reader, grants the spell of every
 * pair whose level equals the level just reached (0x1E374-0x1E39A). */
const spell_learning_entry data_fd2_battle_spell_learning_table[20] = {
    /* idx  lv0 sp0   lv1 sp1   lv2 sp2   lv3 sp3   lv4 sp4   lv5 sp5 */
    0x05,0x11, 0x09,0x01, 0x0f,0x1a, 0x15,0x02, 0x1a,0x1b, 0xff,0xff,  /*  0 */
    0x07,0x14, 0x0b,0x0e, 0x10,0x12, 0x18,0x16, 0x1e,0x17, 0xff,0xff,  /*  1 */
    0x12,0x13, 0x18,0x15, 0x1e,0x19, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  2 */
    0x14,0x0a, 0x18,0x06, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  3 */
    0x04,0x18, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  4 */
    0x02,0x1e, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  5 */
    0x04,0x1d, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  6 */
    0x03,0x1b, 0x07,0x03, 0x0d,0x13, 0x16,0x0b, 0xff,0xff, 0xff,0xff,  /*  7 */
    0x04,0x02, 0x08,0x07, 0x0c,0x0b, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /*  8 */
    0x03,0x0f, 0x09,0x15, 0x12,0x13, 0x17,0x10, 0xff,0xff, 0xff,0xff,  /*  9 */
    0x04,0x0f, 0x08,0x03, 0x0e,0x07, 0x14,0x08, 0x18,0x0c, 0x1e,0x17,  /* 10 */
    0x03,0x0f, 0x09,0x08, 0x10,0x13, 0x15,0x15, 0x1a,0x10, 0xff,0xff,  /* 11 */
    0x03,0x0f, 0x08,0x08, 0x0f,0x1b, 0x14,0x15, 0x19,0x10, 0xff,0xff,  /* 12 */
    0x04,0x0f, 0x0a,0x08, 0x0f,0x16, 0x14,0x14, 0x18,0x07, 0xff,0xff,  /* 13 */
    0x03,0x0f, 0x09,0x08, 0x10,0x15, 0x15,0x12, 0x19,0x03, 0xff,0xff,  /* 14 */
    0x04,0x12, 0x0b,0x0f, 0x12,0x14, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /* 15 */
    0x03,0x13, 0x09,0x0f, 0x10,0x14, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /* 16 */
    0x0f,0x0b, 0x14,0x12, 0x17,0x0b, 0xff,0xff, 0xff,0xff, 0xff,0xff,  /* 17 */
    0x04,0x0f, 0x0a,0x16, 0x12,0x10, 0x18,0x12, 0xff,0xff, 0xff,0xff,  /* 18 */
    0x02,0x22, 0x06,0x23, 0x0b,0x17, 0x0f,0x03, 0x13,0x21, 0x17,0x20,  /* 19 */
};

#ifndef UTIL_H
#define UTIL_H

#include "common.h"
#include "battle.h"

/* Types, constants, globals and prototypes of the src/util/ subsystem. */

/* Search mode of fd2_pathfind_to_destination (its 8th argument, kept in
 * data_fd2_battle_pathfind_mode_flags and tested by
 * fd2_pathfind_neighbor_step_with_tiebreak). */
enum pathfind_mode {
    PATHFIND_MODE_PATH          = 0, /* a neighbour is taken only when its residual step count improves */
    PATHFIND_MODE_PATH_TIEBREAK = 1, /* on an equal residual, the path with the larger direction-change weight wins */
    PATHFIND_MODE_LOCATE        = 2  /* tile flags are not checked; the x, y of a reached tile flagged 0x40 are reported instead of a path */
};

/* data_fd2_battle_pathfind_best_path_length before any path is found, and the
 * value fd2_pathfind_to_destination returns when the destination is not reached. */
enum pathfind_result {
    PATHFIND_UNREACHABLE = 0xFF
};

/* Previous direction before the first frame when
 * fd2_pathfind_count_unique_directions counts the direction runs of the step
 * stack: no direction code (enum facing) equals it, so the first frame always
 * starts a run. */
enum pathfind_direction_mark {
    PATHFIND_DIRECTION_NONE = 0xFF
};

/* DPMI (INT 31h) function numbers, written into AX before int386(INT_DPMI, ...)
 * by the wrappers of src/util/dpmi.c. */
enum dpmi_function {
    DPMI_ALLOC_DOS_MEMORY     = 0x0100, /* allocate a DOS memory block: BX = paragraphs; returns AX = real-mode segment, DX = selector */
    DPMI_FREE_DOS_MEMORY      = 0x0101, /* free a DOS memory block: DX = selector */
    DPMI_LOCK_LINEAR_REGION   = 0x0600, /* lock a linear region: BX:CX = linear address, SI:DI = size in bytes */
    DPMI_UNLOCK_LINEAR_REGION = 0x0601  /* unlock a linear region: same registers as DPMI_LOCK_LINEAR_REGION */
};

/* Value fd2_any_char_has_item returns: whether any of the party character
 * slots 0..15 carries the item. Callers compare against PARTY_LACKS_ITEM. */
enum party_item_result {
    PARTY_HAS_ITEM   = 1,  /* some character slot 0..15 holds the item */
    PARTY_LACKS_ITEM = -1  /* none of the character slots 0..15 holds it */
};

#pragma pack(1)

/* One recursion level of fd2_pathfind_recursive_with_direction, pushed on
 * data_fd2_battle_pathfind_step_stack (8 bytes per level). The flood fill of
 * the original pushes 7-byte frames on the same buffer, so the buffer itself
 * stays a byte array. */
typedef struct {
    uint8  x;               /* +0  tile x of this level */
    uint8  y;               /* +1  tile y of this level */
    uint8  remaining_steps; /* +2  residual step count at this tile */
    uint8  direction;       /* +3  direction being tried */ /* enum facing */
    uint8 *tile_mark_ptr;   /* +4  address of this tile's residual-step mark in the battle tile map */
} pathfind_step_frame;

ASSERT_OFFSET(pathfind_step_frame, x,               0);
ASSERT_OFFSET(pathfind_step_frame, y,               1);
ASSERT_OFFSET(pathfind_step_frame, remaining_steps, 2);
ASSERT_OFFSET(pathfind_step_frame, direction,       3);
ASSERT_OFFSET(pathfind_step_frame, tile_mark_ptr,   4);
ASSERT_SIZE(pathfind_step_frame, 8);

#pragma pack()

/* ---- globals ---- */
extern uint32 data_fd2_shared_menu_party_roster_buffer_ptr;             /* 0x53BF7 */
extern int32 data_fd2_shared_menu_party_member_count;                   /* 0x53BFB */

extern void *(*data_ail_alloc_fnptr)(uint32);                           /* 0x52758  AIL allocator hook, defined in ailv3.lib */
extern void (*data_ail_free_fnptr)(void *);                             /* 0x5275C  AIL release hook, defined in ailv3.lib */

extern tile_attribute *data_fd2_battle_pathfind_tile_attribute_table_ptr;   /* 0x60060 */
extern battle_tile_map *data_fd2_battle_pathfind_battle_tile_map_ptr;      /* 0x60064 */
extern uint8  data_fd2_battle_pathfind_map_width;                        /* 0x60068 */
extern uint8  data_fd2_battle_pathfind_map_height;                       /* 0x60069 */
extern const uint8 *data_fd2_battle_pathfind_move_cost_table_ptr;                   /* 0x6006A */
extern uint8  data_fd2_battle_pathfind_floodfill_seed_x;                 /* 0x6006E */
extern uint8  data_fd2_battle_pathfind_floodfill_seed_y;                 /* 0x6006F */
extern uint8  data_fd2_battle_pathfind_floodfill_max_steps;              /* 0x60070 */
extern uint8  data_fd2_battle_pathfind_dst_x;                            /* 0x60071 */
extern uint8  data_fd2_battle_pathfind_dst_y;                            /* 0x60072 */
extern uint8 *data_fd2_battle_pathfind_path_output_buffer_ptr;           /* 0x60073 */
extern uint8  data_fd2_battle_pathfind_current_depth;                    /* 0x60077 */
extern uint8  data_fd2_battle_pathfind_best_path_length;                 /* 0x60078 */
extern uint8  data_fd2_battle_pathfind_step_stack[256];                  /* 0x60079 scratch recursion step-stack, 8B(path)/7B(floodfill) frames */
extern uint8  data_fd2_battle_pathfind_mode_flags; /* enum pathfind_mode */ /* 0x6017A */

/* ---- src/util/dpmi.c ---- */
/* These six are compiled C, not hand assembly: in the original they are the output of the
   compiler for functions declared cdecl with stack checking off, and such a function does not
   save EBX (five of the six overwrite it without saving it). Their prototypes therefore let
   the callee change EAX, EBX, ECX and EDX, which also makes the definitions in dpmi.c compile
   without saving EBX (rebuild_info/original_compiler.md). */
int fd2_dpmi_alloc_dos_memory(uint32 paragraphs, uint32 *out_linear, uint32 *out_segment, uint32 *out_selector);
#pragma aux fd2_dpmi_alloc_dos_memory modify [eax ebx ecx edx];
void fd2_dpmi_free_dos_memory(uint32 linear_unused, uint32 segment_unused, uint32 selector);
#pragma aux fd2_dpmi_free_dos_memory modify [eax ebx ecx edx];
int fd2_dpmi_lock_region(uint32 region_start, uint32 region_end);
#pragma aux fd2_dpmi_lock_region modify [eax ebx ecx edx];
int fd2_dpmi_unlock_region(uint32 region_start, uint32 region_end);
#pragma aux fd2_dpmi_unlock_region modify [eax ebx ecx edx];
int fd2_dpmi_lock_size(uint32 base, uint32 size);
#pragma aux fd2_dpmi_lock_size modify [eax ebx ecx edx];
int fd2_dpmi_unlock_size(uint32 base, uint32 size);
#pragma aux fd2_dpmi_unlock_size modify [eax ebx ecx edx];

/* ---- src/util/misc.c ---- */
uint32 fd2_check_party_has_char_id(uint32 char_id);
int /* enum party_item_result */ fd2_any_char_has_item(int item_id);
int fd2_find_template_char_by_id(uint32 char_id);
char fd2_require_char_id_in_active_party(uint32 max_chars, uint32 req_char_id);
int fd2_count_selected_chars(uint32 sel_state);
void fd2_reorder_party_by_selection(uint32 sel_state);
void fd2_pin_required_char_to_party_slot1(uint32 char_id);
void fd2_debug_print_ans_and_length(int value);
uint32 fd2_ail_set_alloc_fnptr(uint32 new_fnptr);
uint32 fd2_ail_set_free_fnptr(uint32 new_free_fnptr);
void fd2_delay_400ms(void);

/* ---- src/util/noop.c ---- */
void fd2_noop_ret_pad(void);

/* ---- src/util/pathfnd.c ---- */
uint8 fd2_pathfind_count_unique_directions(void);
void fd2_flood_fill_movement_range_recursive(uint8 x, uint8 y, uint8 cost, uint8 *btm_ptr);
/* returns non-zero (binary: carry clear) iff the neighbour improved and the
 * caller should recurse; on non-zero, *new_cost_out = residual cost - tile cost */
int fd2_flood_fill_neighbor_step(uint8 remaining_cost, uint8 *btm_attr_ptr, uint8 *new_cost_out);
void fd2_pathfind_recursive_with_direction(uint8 x, uint8 y, uint8 cost, uint8 *btm_ptr);
/* x/y = neighbour coords (seen by the destination helpers as DL/DH); returns
 * non-zero (binary: carry clear) iff the neighbour improved and the caller should
 * recurse, with *new_cost_out = the reduced residual to recurse with. */
int fd2_pathfind_neighbor_step_with_tiebreak(uint8 x, uint8 y, uint8 remaining_cost,
    uint8 *btm_attr_ptr, uint8 *new_cost_out);
/* fd2_pathfind_record_destination_xy @ 0x4E3B3, fd2_pathfind_check_destination_save_path
 * @ 0x4E401: mode-2 / mode-0&1 destination helpers called by
 * fd2_pathfind_neighbor_step_with_tiebreak (both real-emitted in src/util/pathfnd.c).
 * x/y = neighbour coords (binary DL/DH). */
void fd2_pathfind_record_destination_xy(uint8 x, uint8 y, uint8 *btm_attr_ptr);
void fd2_pathfind_check_destination_save_path(uint8 x, uint8 y);
uint8 fd2_pathfind_to_destination(uint32 ct, uint32 sx, uint32 sy, uint32 ms,
    uint32 db, uint32 f1, uint32 f2, uint32 md, uint32 tm, uint32 af);
/* Hand-assembly functions called from C (this line and the same lines below): the original's
   callers never keep a value in EBX across the call, so the prototype they were compiled
   against let the callee change EAX, EBX, ECX and EDX (rebuild_info/original_compiler.md). */
#pragma aux fd2_pathfind_to_destination modify [eax ebx ecx edx];
void fd2_init_movement_range_floodfill(uint32 ct, uint32 x, uint32 y,
    uint32 rng, uint32 tm, uint32 af);
#pragma aux fd2_init_movement_range_floodfill modify [eax ebx ecx edx];

#endif /* UTIL_H */

#ifndef UI_MENU_H
#define UI_MENU_H

#include "common.h"
#include "gfx.h"

/* Types, constants, globals and prototypes of the src/ui_menu/ subsystem. */

/* Party gold is always shown as GOLD_DISPLAY_DIGITS zero-padded decimal
 * digits: the digit-count argument of fd2_render_decimal_number_to_buffer
 * wherever data_fd2_shared_party_total_gold is drawn, and the digit count
 * of the rolling gold counter animation. */
enum gold_display {
    GOLD_DISPLAY_DIGITS = 8    /* digits of the gold display */
};

/* Options of the town menu shown between chapters, the values of
 * data_fd2_ui_town_menu_cursor. The sign of an option is FDTXT page
 * GAME_TEXT_TOWN_SIGN_BASE + option; the per-option tables of the town
 * screens are indexed by it. Left/right cycle through TOWN_MENU_TAVERN ..
 * TOWN_MENU_CYCLE_LAST; the mystery shop is reached only with the hidden
 * hotkey of the chapter (chapter_intro_metadata_entry.hotkey_scancode). */
enum town_menu_option {
    TOWN_MENU_TAVERN       = 0, /* tavern */
    TOWN_MENU_WEAPON_SHOP  = 1, /* weapon shop */
    TOWN_MENU_EXIT         = 2, /* exit: leave the town for the next chapter */
    TOWN_MENU_ITEM_SHOP    = 3, /* item shop */
    TOWN_MENU_CHURCH       = 4, /* church */
    TOWN_MENU_MYSTERY_SHOP = 5, /* ？？？: hidden shop */
    TOWN_MENU_CYCLE_LAST   = TOWN_MENU_CHURCH /* last option the left/right keys cycle through */
};

/* Geometry of the scrolling menu lists; data_fd2_ui_menu_scroll_offset
 * counts cells. Shop item lists and party roster grids have two cells per
 * row and show six cells; the member portrait row shows three. */
enum menu_list_geometry {
    MENU_GRID_COLUMNS               = 2, /* cells per grid row: one scroll step */
    MENU_GRID_VISIBLE_CELLS         = 6, /* cells a grid shows at once */
    MENU_PORTRAIT_ROW_VISIBLE_CELLS = 3  /* cells the portrait row shows at once */
};

/* Cross menus (fd2_settings_menu_input_step): the arrow keys select one of
 * four slots and the slot number is left in data_fd2_ui_menu_cursor_idx. */
enum menu_slot {
    MENU_SLOT_UP    = 0,
    MENU_SLOT_LEFT  = 1,
    MENU_SLOT_RIGHT = 2,
    MENU_SLOT_DOWN  = 3,
    MENU_SLOT_COUNT = 4
};

/* Cross menu dialogs (fd2_repaint_settings_dialog_borders,
 * fd2_close_settings_dialog_with_slide): byte offset in the work area of the
 * option sprite of each slot, from the top left pixel of the cursor tile,
 * while the dialog is fully open. Indexed by enum menu_slot. The close slide
 * starts from these offsets; the open slide starts all four at
 * 2 * WORK_AREA_PITCH and ends the up and down sprites two rows short of
 * them. */
enum settings_dialog_corner_offset {
    SETTINGS_CORNER_OFFSET_UP    = -(int)(20 * WORK_AREA_PITCH),  /* -0x23A0: 20 rows above the tile */
    SETTINGS_CORNER_OFFSET_LEFT  = 2 * WORK_AREA_PITCH - TILE_SIZE, /* 0x378: 2 rows down, one tile to the left */
    SETTINGS_CORNER_OFFSET_RIGHT = 2 * WORK_AREA_PITCH + TILE_SIZE, /* 0x3A8: 2 rows down, one tile to the right */
    SETTINGS_CORNER_OFFSET_DOWN  = TILE_SIZE * WORK_AREA_PITCH      /* 0x2AC0: one tile below */
};

/* Sprite groups of the four options of the game options menu
 * (fd2_game_options_menu_loop) in the menu dialog sprite sheet
 * (data_fd2_menu_dialog_box_sprite_sheet_ptr; sprite = group * 3 + disabled
 * * 2). Each member is the group shown while the option is on (normal speed
 * for the speed option); the next group shows the other state. */
enum options_menu_sprite_group {
    OPTIONS_SPRITE_GROUP_BGM_ON          = 0x12, /* up slot: BGM on; 0x13 BGM off */
    OPTIONS_SPRITE_GROUP_SFX_ON          = 0x14, /* left slot: sound effects on; 0x15 off */
    OPTIONS_SPRITE_GROUP_SPEED_NORMAL    = 0x16, /* right slot: normal speed; 0x17 fast (data_fd2_ui_game_speed_flag set) */
    OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON  = 0x18  /* down slot: terrain info panel shown; 0x19 hidden */
};

/* Yes/no prompt of fd2_dialog_yes_no_prompt_loop: the chosen box is left in
 * data_fd2_ui_menu_cursor_idx. */
enum dialog_choice {
    DIALOG_CHOICE_YES = 0, /* left box */
    DIALOG_CHOICE_NO  = 1, /* right box */
    DIALOG_CHOICE_COUNT = 2 /* boxes of the prompt, drawn in this order */
};

/* Result of fd2_field_command_menu_loop, the field command menu that
 * fd2_game_main_loop opens on a tile without a unit; its SAVE/LOAD slot
 * passes on the result of fd2_field_menu_status_save_load_quit_dispatch.
 * fd2_game_main_loop opens the menu again on FIELD_COMMAND_REOPEN, turns
 * FIELD_COMMAND_CLOSED into PLAY_LOOP_CONTINUE and returns
 * FIELD_COMMAND_LEAVE_BATTLEFIELD unchanged, which main takes as
 * PLAY_LOOP_QUIT and ends the program. */
enum field_command_result {
    FIELD_COMMAND_LEAVE_BATTLEFIELD = -1, /* leaving the battlefield was confirmed */
    FIELD_COMMAND_REOPEN            = 0,  /* Esc in a sub-menu, or OPTIONS: show the menu again */
    FIELD_COMMAND_CLOSED            = 1   /* Esc, a finished command or a declined prompt: back to the battlefield */
};

/* Result of fd2_player_inline_action_menu_dispatch, the action menu
 * (attack, spell, item, wait) of fd2_player_action_menu_loop, which opens
 * it again on INLINE_ACTION_REOPEN and, on INLINE_ACTION_CANCELLED, undoes
 * the move unless data_fd2_battle_player_action_result_code is set. */
enum inline_action_result {
    INLINE_ACTION_CANCELLED = -1, /* Esc in the action menu */
    INLINE_ACTION_REOPEN    = 0,  /* a target pick, the spell list or the item menu was cancelled */
    INLINE_ACTION_DONE      = 1   /* an attack, spell, item or wait was carried out */
};

/* The battle cursor moves inside the view until it comes within this many
 * tiles of an edge; then the view scrolls. */
enum battle_cursor_scroll {
    BATTLE_CURSOR_SCROLL_MARGIN = 2
};

/* Layout argument of fd2_wait_input_with_chapter_dialog_blink and
 * fd2_render_chapter_intro_dialog_panels: what the panel renderer draws
 * on every animation tick while the menu waits for a key. */
enum menu_panel_mode {
    MENU_PANEL_CORNER_CURSOR = 0, /* cursor sprite at the corner of the selected option */
    MENU_PANEL_SCROLL_ARROWS = 1, /* scroll arrows of a grid of MENU_GRID_VISIBLE_CELLS cells */
    MENU_PANEL_PORTRAIT_ROW  = 2, /* scroll arrows plus up to MENU_PORTRAIT_ROW_VISIBLE_CELLS member portraits */
    MENU_PANEL_ROSTER_GRID   = 3  /* party roster grid plus its scroll arrows */
};

/* Members to pick on the recruitment screen
 * (fd2_run_recruitment_or_branch_screen): the selection is accepted only
 * when exactly this many are picked. The grid lists roster entries 1 ..
 * data_fd2_shared_menu_party_member_count - 1. */
enum recruit_select_count {
    RECRUIT_SELECT_COUNT      = 0x0F, /* 15: up to CH27 */
    RECRUIT_SELECT_COUNT_CH28 = 0x13  /* 19: from CH28 on */
};

/* Grid of the recruitment screen: a cell index is split by
 * RECRUIT_GRID_COLUMNS into a row (quotient) and a column (remainder). */
enum recruit_grid_geometry {
    RECRUIT_GRID_COLUMNS      = 10,   /* cells per row */
    RECRUIT_GRID_COLUMN_WIDTH = 0x1C, /* 28 pixels from one cell to the next in a row */
    RECRUIT_GRID_ROW_HEIGHT   = 0x1E  /* 30 pixels from one row to the next */
};

/* Row pitch of the scrolling menu lists: each row of a two-column grid,
 * of the member portrait row and of the one-column roster lists is drawn
 * MENU_LIST_ROW_HEIGHT pixels below the previous one. A list scroll moves
 * the list area by the same number of rows. */
enum menu_list_row_geometry {
    MENU_LIST_ROW_HEIGHT = 0x1A  /* 26 pixels from one list row to the next */
};

/* Result of the menu selection loops (fd2_chapter_intro_menu_input_loop,
 * fd2_party_roster_single_select_loop, fd2_party_roster_class_select_loop):
 * the loop runs while the result is MENU_SELECT_PENDING and returns the
 * confirm or cancel key that ended it. */
enum menu_select_result {
    MENU_SELECT_CANCELLED = -1, /* Esc (or Delete) */
    MENU_SELECT_PENDING   = 0,  /* no confirm or cancel key yet: keep looping */
    MENU_SELECT_CONFIRMED = 1   /* Enter or Space (or keypad Enter, Insert) */
};

/* Town facility screens (fd2_run_chapter_intro_menu_main,
 * fd2_run_chapter_intro_menu_typeB, fd2_run_chapter_intro_menu_typeC): one
 * option at each corner of the dialog box; fd2_chapter_intro_menu_input_loop
 * moves data_fd2_ui_menu_cursor_idx through them with left/right, wrapping
 * around. */
enum facility_option_count {
    FACILITY_OPTION_COUNT = 4
};

/* Options of the shop screen (fd2_run_chapter_intro_menu_main: weapon shop,
 * item shop and mystery shop). */
enum shop_option {
    SHOP_OPTION_BUY   = 0, /* fd2_run_buy_item_menu */
    SHOP_OPTION_SELL  = 1, /* fd2_run_sell_item_menu */
    SHOP_OPTION_EQUIP = 2, /* fd2_run_equip_member_menu */
    SHOP_OPTION_GIVE  = 3  /* fd2_run_give_item_menu */
};

/* Options of the tavern screen (fd2_run_chapter_intro_menu_typeB). */
enum tavern_option {
    TAVERN_OPTION_STATUS = 0, /* fd2_run_status_screen_member_menu */
    TAVERN_OPTION_SAVE   = 1, /* fd2_save_current_state_to_slot */
    TAVERN_OPTION_LOAD   = 2, /* fd2_load_state_from_selected_slot */
    TAVERN_OPTION_DEPART = 3  /* asks whether to leave; yes starts the battle */
};

/* Options of the church screen (fd2_run_chapter_intro_menu_typeC). */
enum church_option {
    CHURCH_OPTION_STATUS  = 0, /* fd2_run_status_screen_member_menu */
    CHURCH_OPTION_GIVE    = 1, /* fd2_run_give_item_menu */
    CHURCH_OPTION_REVIVE  = 2, /* fd2_run_revive_menu_main */
    CHURCH_OPTION_PROMOTE = 3  /* fd2_run_class_promotion_menu_main */
};

/* Party size above which fd2_chapter_transition_with_intro sends the party
 * through the recruitment screen (fd2_run_recruitment_or_branch_screen)
 * before the battle; a party of at most this many skips it. The extra one
 * over the pick count is roster entry 0, which is not on the grid and
 * always stays in the party (fd2_reorder_party_by_selection). */
enum recruit_party_threshold {
    RECRUIT_PARTY_THRESHOLD      = RECRUIT_SELECT_COUNT + 1,      /* 16: up to CH27 */
    RECRUIT_PARTY_THRESHOLD_CH28 = RECRUIT_SELECT_COUNT_CH28 + 1  /* 20: from CH28 on */
};

/* Sprite indices shared by the FDOTHER.DAT menu-screen atlases loaded into
 * data_fd2_ui_menu_screen_sprite_atlas_buf_ptr: every atlas uses these
 * indices for the same sprites. Sprite 0 is the full-screen background. */
enum menu_screen_sprite {
    MENU_SCREEN_SPRITE_CORNER_FIRST     = 0x03, /* corner i (0..3) of the intro dialog: 3 + 2i, lit 4 + 2i */
    MENU_SCREEN_SPRITE_SCROLL_UP        = 0x0B, /* 2 frames: arrow above a list that scrolls up */
    MENU_SCREEN_SPRITE_SCROLL_DOWN      = 0x0D, /* 2 frames: arrow below a list that scrolls down */
    MENU_SCREEN_SPRITE_GOLD             = 0x0F, /* coin before a price */
    MENU_SCREEN_SPRITE_SCROLL_NONE      = 0x11, /* drawn in place of either arrow when the list cannot scroll that way */
    MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST = 0x17  /* first frame of the facility's transaction animation */
};

/* Result of fd2_inventory_grid_input_step, one key press in the inventory
 * grid; fd2_inventory_selection_modal_dispatch and
 * fd2_equip_unequip_inventory_menu call it again while it returns
 * INVENTORY_SELECT_PENDING. */
enum inventory_select_result {
    INVENTORY_SELECT_CANCELLED = -1, /* Esc */
    INVENTORY_SELECT_PENDING   = 0,  /* cursor moved, other key, or an item without a use effect where only usable items count */
    INVENTORY_SELECT_CONFIRMED = 1   /* Enter or Space on the slot in data_fd2_ui_menu_cursor_idx */
};

/* Return value of fd2_item_command_menu_dispatch; its caller
 * fd2_player_inline_action_menu_dispatch opens the item menu again on
 * ITEM_MENU_RETRY and goes back to the action menu on ITEM_MENU_CANCELLED. */
enum item_menu_result {
    ITEM_MENU_CANCELLED = -1, /* no item to choose, or Esc in the item menu */
    ITEM_MENU_RETRY     = 0,  /* give, equip or drop done, or the item to use not chosen */
    ITEM_MENU_USED      = 1   /* an item was used: the unit's action is over */
};

/* Return value of fd2_add_item_to_inventory. */
enum inventory_add_result {
    INVENTORY_ADD_FULL = -1, /* all INVENTORY_SLOT_COUNT slots hold an item */
    INVENTORY_ADD_DONE = 1   /* the item is in the first empty slot */
};

/* fd2_find_inventory_slot_with_item returns the slot index of the item, or
 * this value when no occupied slot holds it. */
enum inventory_slot_search {
    INVENTORY_SLOT_NOT_FOUND = -1
};

/* Party status overview (fd2_open_party_status_overview_screen): the
 * fd2_slide_panel_step_* panels slide in over frames 0 ..
 * PARTY_OVERVIEW_SLIDE_FRAME_COUNT - 1 and out over the same frames counted
 * down. */
enum party_overview_slide_frame {
    PARTY_OVERVIEW_SLIDE_FRAME_COUNT = 0xC
};

/* Character status screen (fd2_open_char_status_screen): the lower wide
 * panel slides down over frames 0 .. STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1
 * and, with the spell list drawn, back up over the same frames counted down;
 * frame f puts its top row at f * 0x10 + 0x5E. */
enum status_lower_panel_slide {
    STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT = 7
};

/* Stats fd2_compute_equipped_stats_with_item_preview writes: the unit's
 * attack, defense, hit and evasion as if the previewed item replaced the
 * equipped item of its class (weapon or armor). */
#pragma pack(1)
typedef struct {
    int32 ap;     /* +0x0 */
    int32 dp;     /* +0x4 */
    int32 hit;    /* +0x8 */
    int32 evade;  /* +0xC */
} equip_preview_stats;
ASSERT_OFFSET(equip_preview_stats, ap, 0x0);
ASSERT_OFFSET(equip_preview_stats, dp, 0x4);
ASSERT_OFFSET(equip_preview_stats, hit, 0x8);
ASSERT_OFFSET(equip_preview_stats, evade, 0xC);
ASSERT_SIZE(equip_preview_stats, 0x10);
#pragma pack()

/* Tactical overview (fd2_open_tactical_overview_zoom): the map zooms out
 * until every battle tile covers TACTICAL_OVERVIEW_TILE_PIXELS screen pixels
 * (TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS on maps taller than
 * TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS), centred on the screen. Frame k of the
 * zoom (1..7) blits with the scale step k * ZOOM_STEP_RANGE / 7 +
 * SCALED_BLIT_FP_PIXEL, so the last frame steps TILE_SIZE / pixels source
 * pixels per screen pixel. */
enum tactical_overview_layout {
    TACTICAL_OVERVIEW_TILE_PIXELS          = 4,    /* screen pixels per map tile; also the size of the unit and cursor squares */
    TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS = 3,    /* the same on maps taller than TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS */
    TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS   = 0x28, /* 40 rows: the tallest map drawn at TACTICAL_OVERVIEW_TILE_PIXELS (160 of the 200 screen rows) */
    TACTICAL_OVERVIEW_ZOOM_STEP_RANGE      = (TILE_SIZE / TACTICAL_OVERVIEW_TILE_PIXELS - 1) * SCALED_BLIT_FP_PIXEL,         /* 0x280 */
    TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE = (TILE_SIZE / TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS - 1) * SCALED_BLIT_FP_PIXEL /* 0x380 */
};

/* Colours of the tactical overview squares: palette index = base + phase,
 * where the phase bounces between 0 and TACTICAL_OVERVIEW_COLOR_PHASE_MAX,
 * one step per repaint. Unit squares take their base from
 * data_fd2_ui_tactical_overview_team_colors_table. */
enum tactical_overview_color {
    TACTICAL_OVERVIEW_COLOR_PHASE_MAX   = 7,    /* first and highest phase */
    TACTICAL_OVERVIEW_CURSOR_COLOR_BASE = 0x18  /* base of the cursor square */
};

/* The tactical overview repaints its squares once the BIOS tick is at least
 * TACTICAL_OVERVIEW_REPAINT_TICKS past the last repaint, or has gone back. */
enum tactical_overview_timing {
    TACTICAL_OVERVIEW_REPAINT_TICKS = 2
};

/* ---- globals ---- */
extern uint32 data_fd2_battle_current_active_char_idx;                  /* 0x53AE9 */

extern uint32 data_fd2_battle_player_action_result_code;                /* 0x53C53 */
extern uint8 *data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr;               /* 0x53B0F */

extern uint32 data_fd2_battle_view_window_origin_x;                     /* 0x53AA9 */
extern uint32 data_fd2_battle_view_window_origin_y;                     /* 0x53AAD */
extern uint32 data_fd2_battle_cursor_world_x;                           /* 0x53AB1 */
extern uint32 data_fd2_battle_cursor_world_y;                           /* 0x53AB5 */
extern int32  data_fd2_battle_cursor_screen_x;                          /* 0x53AB9 -- signed: move handlers compare JGE/JLE; goes negative scrolling to map left edge */
extern int32  data_fd2_battle_cursor_screen_y;                          /* 0x53ABD -- signed: move handlers compare JGE/JLE; goes negative scrolling to map top edge */

extern uint8  data_fd2_ui_click_debounce_skip_count;                    /* 0x51A42 */
extern uint8  data_fd2_ui_terrain_hud_user_enabled;                     /* 0x51AAB */
extern uint8  data_fd2_ui_game_speed_flag;                              /* 0x53AF9 */
extern int32 data_fd2_ui_menu_cursor_idx;                               /* 0x53C57  cursor of the current menu: a menu_slot in cross menus, a dialog_choice after a yes/no prompt */
extern int32  data_fd2_ui_menu_scroll_offset;                           /* 0x5412F  first visible cell of the list */
extern int32  data_fd2_ui_menu_list_item_count;                         /* 0x5413F  number of entries of the list on screen */
extern uint32 data_fd2_ui_menu_saved_cursor_idx;                        /* 0x5414B */
extern int32  data_fd2_ui_menu_saved_scroll_offset;                     /* 0x5414F */
extern const int32  data_fd2_ui_field_command_menu_options_template[4]; /* 0x51E9F */
extern const int32 data_fd2_ui_field_command_menu_state_template[MENU_SLOT_COUNT];    /* 0x53EF2 (zero game-write -> const) */
extern const int32 data_fd2_ui_player_action_menu_state_template[MENU_SLOT_COUNT];    /* 0x53F12 (zero game-write -> const) */
extern const int32 data_fd2_ui_inline_action_menu_template[4];          /* 0x51ED5 */
extern const int32 data_fd2_ui_game_options_menu_slots_template[4];     /* 0x51EAF */
extern const int32 data_fd2_ui_game_options_menu_state_template[MENU_SLOT_COUNT];     /* 0x53F02 (zero game-write -> const) */
extern const int32 data_fd2_ui_field_status_save_load_quit_menu_template[4];      /* 0x51EF5  {12,13,14,15}: option sprite group numbers */
extern const int32 data_fd2_ui_save_load_menu_state_template[MENU_SLOT_COUNT];        /* 0x53F22 (zero game-write -> const) */
extern const int32 data_fd2_ui_tactical_overview_team_colors_table[3];  /* 0x5208a  3 x 4B per-team color base */
extern const int32 data_fd2_ui_item_command_menu_template[4];          /* 0x51F05  {8,9,10,11}: option sprite group numbers */
extern const int32 data_fd2_ui_item_command_menu_state_template[MENU_SLOT_COUNT];     /* 0x53F32 (zero game-write -> const) */
extern uint8 *data_fd2_ui_slide_anim_accumulator_buf_ptr;               /* 0x53C5B */
extern uint8 *data_fd2_ui_slide_bg_snapshot_buf_ptr;                    /* 0x53C5F */
extern uint8 *data_fd2_ui_slide_composed_target_buf_ptr;                /* 0x53C63 */

extern uint32 data_fd2_battle_view_window_width_tiles;                        /* 0x51A87  never written; not const, see its definition */
extern uint32 data_fd2_battle_view_window_height_tiles;                       /* 0x51A8B  never written; not const, see its definition */

extern const uint8 data_fd2_chapter_intro_menu_speaker_portrait_id_table[6];  /* 0x52659 */

/* Shop "inventory full" FDTXT page table (int16, indexed by
 * data_fd2_ui_town_menu_cursor in the buy and give menus). The
 * revive menu does not read it: its [job_id*2 + 0x52669] is the cost table
 * at 0x5266B with the -1 of (job_id - 1) folded into the base. */
extern const int16 data_fd2_dialog_shop_inventory_full_dialog_text_id_table[6]; /* 0x5265F */

/* Key-item id for the item-based promotion of each basic form, indexed
 * directly by runtime_char.form_id (0..0x11). 18 entries =
 * PROMOTABLE_FORM_COUNT. */
extern const uint8 data_fd2_ui_per_basic_portrait_class_change_key_item_id_table[18]; /* 0x526A7 */

/* chapter-intro pose position tables, indexed by
 * (data_fd2_ui_town_menu_cursor + metadata_category*6). The
 * "x_column" value feeds the first argument of fd2_blit_scaled_chapter_pose
 * (-0x96, *0x80, +0x5000) and is added directly to the destination in
 * fd2_render_chapter_intro_overlay; the "y_row" value feeds the second
 * argument (-0x64, *0x80, +0x3200) and is multiplied by the row pitch
 * there. */
extern const uint8 data_fd2_chapter_intro_portrait_pose_x_column_table[18];     /* 0x52635 */
extern const uint8 data_fd2_chapter_intro_portrait_pose_y_row_table[18];  /* 0x52647 */

extern int32  data_fd2_ui_town_menu_cursor; /* enum town_menu_option */  /* 0x5412B  facility selected on the town menu */
extern uint8 *data_fd2_ui_menu_screen_sprite_atlas_buf_ptr;             /* 0x54147  FDOTHER.DAT sprite set of the current town screen */
extern uint8 *data_fd2_ui_menu_candidate_array_ptr;                     /* 0x54143 */
/* per-job revive/promote price multiplier (signed int16), indexed by
 * job_id-1; promote/revive grid price = char.level * table[job_id-1]. */
extern const int16 data_fd2_ui_per_job_revive_or_promote_cost_table[30]; /* 0x5266B  int16 per job */

/* per-shop-tier dialog text-id tables (short[6], indexed by
 * data_fd2_ui_town_menu_cursor) */
extern const int16 data_fd2_dialog_shop_buy_for_dialog_text_id_table[6];        /* 0x526FA */
extern const int16 data_fd2_dialog_shop_no_money_dialog_text_id_table[6];       /* 0x52706 */
extern const int16 data_fd2_dialog_shop_no_equip_dialog_text_id_table[6];       /* 0x52712 */
extern const int16 data_fd2_dialog_shop_auto_equip_dialog_text_id_table[6];     /* 0x5271E */
extern const int16 data_fd2_dialog_shop_sell_for_dialog_text_id_table[6];       /* 0x5272A */
extern const int16 data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table[6];  /* 0x52736 */

extern int32  data_fd2_shared_party_total_gold;                         /* 0x53BF3 */

/* ---- src/ui_menu/chintro.c ---- */
int /* enum menu_select_result */ fd2_party_roster_class_select_loop(uint32 candidate_count, uint32 candidate_array_ptr, uint32 item_id);
int /* enum menu_select_result */ fd2_party_roster_single_select_loop(void);
int /* enum menu_select_result */ fd2_chapter_intro_menu_input_loop(void);
uint32 fd2_run_chapter_intro_menu_main(uint32 pose_bitmap);
uint32 fd2_run_chapter_intro_menu_typeB(uint32 snapshot_buf);
uint32 fd2_run_chapter_intro_menu_typeC(uint32 pose_bitmap);

/* ---- src/ui_menu/cursor.c ---- */
void fd2_cursor_move_up(void);
void fd2_cursor_move_down(void);
void fd2_cursor_move_right(void);
void fd2_cursor_move_left(void);
void fd2_pan_cursor_to_tile_animated(int target_x, int target_y);
void fd2_pan_cursor_to_char(uint32 char_idx);
void fd2_pan_cursor_and_window(int target_origin_x, int target_origin_y);

/* ---- src/ui_menu/menu.c ---- */
int /* enum play_loop_result */ fd2_game_main_loop(void);
int /* enum field_command_result */ fd2_field_command_menu_loop(void);
int fd2_player_action_menu_loop(uint32 char_idx);
int /* enum inline_action_result */ fd2_player_inline_action_menu_dispatch(int char_idx,
    int32 *pSlot_disable_arr, int have_moved);

/* ---- src/ui_menu/menucfg.c ---- */
void fd2_open_settings_dialog_with_slide(int32 *menu_options, int32 *menu_state);
int /* enum menu_select_result */ fd2_settings_menu_input_step(int32 *sprite_groups, int32 *disabled_flags);
void fd2_close_settings_dialog_with_slide(int32 *menu_options, int32 *menu_state);
void fd2_game_options_menu_loop(void);
void fd2_select_first_enabled_menu_slot(int32 *menu_state);
void fd2_maybe_load_speed_mode_sfx_bank(void);
void fd2_maybe_free_speed_mode_sfx_bank(void);
void fd2_repaint_settings_dialog_borders(const int32 *sprite_groups, const int32 *disabled_flags);

/* ---- src/ui_menu/menufld.c ---- */
int /* enum field_command_result */ fd2_field_menu_status_save_load_quit_dispatch(void);
void fd2_handle_tile_event_interaction(uint32 char_idx);
void fd2_open_tactical_overview_zoom(void);

/* ---- src/ui_menu/promote.c ---- */
void fd2_run_revive_menu_main(void);
void fd2_run_class_promotion_menu_main(void);
int  fd2_run_recruitment_or_branch_screen(void);
int fd2_build_promotion_candidates_with_targets(uint8 *out_chars, uint8 *out_target_forms);
void fd2_execute_class_promotion_with_dialog(uint32 char_idx);
int fd2_build_dead_chars_list_for_revive(uint8 *out_list_buf);
int /* enum menu_select_result */ fd2_revive_member_select_loop(uint32 candidate_count, uint8 *candidate_idx_list);
int /* enum menu_select_result */ fd2_promote_member_select_loop(int char_count, void *char_list_ptr, void *target_class_list_ptr);

/* ---- src/ui_menu/shop.c ---- */
void fd2_open_shop_dialog_panel(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag);
int /* enum menu_select_result */ fd2_shop_menu_input_loop(uint32 item_count, uint8 *item_id_array, uint32 sell_mode_flag);
uint32 fd2_pick_stat_compare_color(int current_stat, int preview_stat);
void fd2_run_buy_item_menu(uint32 shop_item_count, uint8 *shop_item_id_array);
void fd2_run_sell_item_menu(void);
void fd2_run_equip_member_menu(void);
void fd2_run_give_item_menu(void);

/* ---- src/ui_menu/status.c ---- */
int /* enum item_menu_result */ fd2_item_command_menu_dispatch(uint32 char_idx);
void fd2_open_char_status_screen(uint32 char_idx);
int fd2_check_job_can_equip_item(uint32 char_idx, uint32 item_id);
void fd2_equip_item_in_slot(uint32 char_idx, uint32 slot_idx);
void fd2_give_item_to_first_player_char(uint32 item_id);
int fd2_inventory_selection_modal_dispatch(uint32 char_idx, uint32 mode);
int /* enum inventory_select_result */ fd2_inventory_grid_input_step(uint32 char_idx, uint32 usable_only);
void fd2_remove_inventory_slot_at(uint32 char_idx, uint32 slot);
void fd2_equip_unequip_inventory_menu(uint32 char_idx);
void fd2_compute_equipped_stats_with_item_preview(uint32 char_idx, uint32 item_id, equip_preview_stats *stats_out);
void fd2_open_party_status_overview_screen(void);
void fd2_open_status_screen_with_slide_in(uint32 char_idx);
int fd2_count_occupied_inventory_slots(uint32 char_idx);
int /* enum inventory_add_result */ fd2_add_item_to_inventory(uint32 char_idx, uint32 item_id);
void fd2_close_status_screen_with_slide_out(void);
void fd2_run_status_screen_member_menu(void);
int fd2_find_inventory_slot_with_item(uint32 char_idx, uint32 item_id);

#endif /* UI_MENU_H */

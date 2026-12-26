#ifndef DIALOG_H
#define DIALOG_H

#include "common.h"
#include "gfx.h"

/* Types, constants, globals and prototypes of the src/dialog/ subsystem. */

/* Page numbers of FDTXT.DAT entry 0, the game-wide text bank at
 * data_fd2_all_game_text_ptr (page_idx of fd2_display_dialog_scene).
 * A *_BASE constant is the first page of a table: page = id + base.
 * Pages of a chapter's own entry (data_fd2_current_chapter_text_ptr, loaded by
 * fd2_load_chapter_battle_data as entry chapter_id + 1) stay literal at the
 * call: each chapter numbers its dialog scenes 0, 1, 2 ... in its own entry. */
enum game_text_page {
    GAME_TEXT_RACE_NAME_BASE            = 0x8C,   /* race name page = race_id + base (0x8D-0x96) */
    GAME_TEXT_JOB_NAME_BASE             = 0x96,   /* job name page = job_id + base (0x97-0xB2; page 0x96 is the race name of RACE_DRAGON) */
    GAME_TEXT_ITEM_NAME_BASE            = 0xB5,   /* item name page = item_id + base (0xB5-0x18B) */
    GAME_TEXT_BATTLE_SAVE_PROMPT        = 0x19A,  /* "save the battle?" prompt */
    GAME_TEXT_BATTLE_SAVED              = 0x19B,  /* "the battle has been saved" */
    GAME_TEXT_CANCELLED                 = 0x19C,  /* "is that so? then never mind": a declined yes/no prompt */
    GAME_TEXT_BATTLE_LOAD_PROMPT        = 0x19D,  /* "load the battle?" prompt */
    GAME_TEXT_PLEASE_WAIT               = 0x19E,  /* "then please wait" */
    GAME_TEXT_LEAVE_BATTLEFIELD_PROMPT  = 0x19F,  /* "leave the battlefield?" prompt */
    GAME_TEXT_LEAVE_BATTLEFIELD_REPLY   = 0x1A0,  /* "then please rest": reply to leaving the battlefield */
    GAME_TEXT_MARCH_PROMPT              = 0x1A1,  /* "march out?" prompt */
    GAME_TEXT_MARCH_REPLY               = 0x1A2,  /* "then all troops, advance": reply to marching out */
    GAME_TEXT_END_TURN_PROMPT           = 0x1A3,  /* "end this turn?" prompt */
    GAME_TEXT_END_TURN_REPLY            = 0x1A4,  /* "all right, this turn ends": reply to ending the turn */
    GAME_TEXT_CHEST_OPEN_PROMPT         = 0x1A5,  /* "found a chest, open it?" prompt */
    GAME_TEXT_CHEST_ITEM_FOUND          = 0x1A6,  /* "opened the chest and found <embedded page>" */
    GAME_TEXT_BAG_FULL_SWAP_PROMPT      = 0x1A7,  /* "items are full, swap?" prompt */
    GAME_TEXT_ITEM_PUT_BACK             = 0x1A8,  /* "then put <embedded page> back" */
    GAME_TEXT_ITEM_SWAPPED              = 0x1A9,  /* "picked up <page A> and put <page B> back" */
    GAME_TEXT_CHEST_GOLD_FOUND          = 0x1AA,  /* "opened the chest and found <number> gold" */
    GAME_TEXT_CHEST_EMPTY               = 0x1AB,  /* "opened the chest, but it is empty" */
    GAME_TEXT_TREASURE_DIG_PROMPT       = 0x1AC,  /* "found a treasure, dig it up?" prompt */
    GAME_TEXT_TREASURE_ITEM_FOUND       = 0x1AD,  /* "dug up the treasure and got <embedded page>" */
    GAME_TEXT_TREASURE_GOLD_FOUND       = 0x1AE,  /* "dug up the treasure and found <number> gold" */
    GAME_TEXT_TREASURE_EMPTY            = 0x1AF,  /* "dug up the treasure, but it is empty" */
    GAME_TEXT_DROP_ITEM_GOT             = 0x1B0,  /* "got <embedded page> from the enemy" */
    GAME_TEXT_BAG_FULL_DISCARD_PROMPT   = 0x1B1,  /* "items are full, discard?" prompt */
    GAME_TEXT_ITEM_DISCARDED            = 0x1B2,  /* "then give up <embedded page>" */
    GAME_TEXT_DROP_GOLD_GOT             = 0x1B3,  /* "got <number> gold from the enemy" */
    GAME_TEXT_BATTLE_SAVE_CORRUPTED     = 0x1B4,  /* "the battle save is corrupted, loading abandoned" */
    GAME_TEXT_PARTY_NO_ONE_CAN_EQUIP    = 0x1B5,  /* "no one in the party seems able to equip it" (item and mystery shops) */
    GAME_TEXT_NOT_ENOUGH_GOLD_POLITE    = 0x1B6,  /* "you do not have enough money" (item and mystery shops) */
    GAME_TEXT_PRICE_CONFIRM             = 0x1B7,  /* "<embedded page> costs <number> gold, all right?" (item and mystery shops) */
    GAME_TEXT_SHOP_WELCOME              = 0x1B8,  /* "welcome, what do you need?" shop greeting */
    GAME_TEXT_SPELL_NAME_BASE           = 0x1B9,  /* spell name page = spell_id + base (0x1B9-0x1DC) */
    GAME_TEXT_RECORD_LOADED             = 0x1DE,  /* "the record has been loaded" */
    GAME_TEXT_LOAD_NOT_IN_SHOP          = 0x1DF,  /* "this chapter cannot be loaded from the shop" */
    GAME_TEXT_BAG_FULL                  = 0x1E0,  /* "items are full" */
    GAME_TEXT_STATUS_ENDED_BASE         = 0x1E1,  /* status-ended page = status_slot + base (0x1E1-0x1E6) */
    GAME_TEXT_POISON_DAMAGE             = 0x1E7,  /* "poison takes effect, HP down by <number>" */
    GAME_TEXT_EXP_GAINED                = 0x1E8,  /* "gained <number> experience" */
    GAME_TEXT_LEVEL_UP                  = 0x1E9,  /* "level up" */
    GAME_TEXT_AP_INCREASED              = 0x1EA,  /* "strength (AP) increased by <number>" */
    GAME_TEXT_DP_INCREASED              = 0x1EB,  /* "endurance (DP) increased by <number>" */
    GAME_TEXT_DX_INCREASED              = 0x1EC,  /* "speed (DX) increased by <number>" */
    GAME_TEXT_HP_MAX_INCREASED          = 0x1ED,  /* "max HP increased by <number>" */
    GAME_TEXT_MP_MAX_INCREASED          = 0x1EE,  /* "max MP increased by <number>" */
    GAME_TEXT_TOWN_SIGN_BASE            = 0x1EF,  /* town menu sign page = town_menu_option + base (495-500) */
    GAME_TEXT_SHOP_BUY_GREETING         = 0x1F5,  /* "uh, buying something?" shop greeting */
    GAME_TEXT_BUY_PRICE_PROMPT          = 0x1F6,  /* "this <embedded page>, <number> gold, want it?" (weapon shop) */
    GAME_TEXT_SHOP_ANYTHING_ELSE        = 0x1F7,  /* "anything else?" shop prompt */
    GAME_TEXT_NOT_ENOUGH_GOLD           = 0x1F8,  /* "not enough money" */
    GAME_TEXT_NO_ONE_CAN_EQUIP          = 0x1F9,  /* "no one can equip it" (weapon shop) */
    GAME_TEXT_CANNOT_CARRY_MORE         = 0x1FA,  /* "<embedded page> cannot carry any more" */
    GAME_TEXT_EQUIP_NOW_PROMPT          = 0x1FB,  /* "equip it now?" prompt */
    GAME_TEXT_SELL_PRICE_PROMPT         = 0x1FC,  /* "this <embedded page>, <number> gold, sell it?" */
    GAME_TEXT_NOTHING_TO_SELL           = 0x1FD,  /* "<embedded page> has nothing to sell" */
    GAME_TEXT_GIVE_TO_WHOM              = 0x1FE,  /* "give it to whom?" prompt */
    GAME_TEXT_GIVER_HAS_NOTHING         = 0x1FF,  /* "<embedded page> has nothing left" */
    GAME_TEXT_GIVE_WHOSE_ITEM           = 0x200,  /* "whose item?" prompt */
    GAME_TEXT_ENTER_BATTLEFIELD_PROMPT  = 0x201,  /* "enter the battlefield?" prompt */
    GAME_TEXT_NO_SAVE_RECORD            = 0x202,  /* "<no saved record>": label of an empty save slot */
    GAME_TEXT_CHAPTER_TITLE_BASE        = 0x202,  /* chapter title page = chapter_id + base (0x203 "chapter 2" .. 0x21F); page 0x202 itself is GAME_TEXT_NO_SAVE_RECORD */
    GAME_TEXT_SAVE_SLOT_NUMBER          = 0x225,  /* "<number>)": save slot number label */
    GAME_TEXT_CHAPTER_SUBTITLE_BASE     = 0x226,  /* chapter subtitle page = chapter_id + base (0x226-0x243) */
    GAME_TEXT_ASK_BUSINESS              = 0x249,  /* "what can I do for you?" greeting */
    GAME_TEXT_ASK_MORE_BUSINESS         = 0x24A,  /* "anything else?" greeting after a menu action */
    GAME_TEXT_SPELL_LEARNED             = 0x24B,  /* "learned <embedded page>" */
    GAME_TEXT_NO_ONE_TO_REVIVE          = 0x24C,  /* "no one in the party needs reviving" */
    GAME_TEXT_REVIVE_WHOM               = 0x24D,  /* "who is to be revived?" prompt */
    GAME_TEXT_REVIVE_COST_CONFIRM       = 0x24E,  /* "reviving <embedded page> costs <number> gold, all right?" */
    GAME_TEXT_NO_ONE_TO_PROMOTE         = 0x24F,  /* "no one in the party can be promoted" */
    GAME_TEXT_PROMOTE_WHOM              = 0x250,  /* "who is to be promoted?" prompt */
    GAME_TEXT_PROMOTE_INTO              = 0x251,  /* "promotes into" label drawn between the current and the promoted job name */
    GAME_TEXT_PROMOTE_CONFIRM           = 0x252,  /* "promote <embedded page>?" prompt */
    GAME_TEXT_JOB_CHANGED               = 0x253,  /* "the job changed to <embedded page>" */
    GAME_TEXT_MOVE_INCREASED            = 0x254,  /* "movement increased by <number>" */
    GAME_TEXT_VICTORY_CONDITION_BASE    = 0x255,  /* victory condition page = chapter_id * 2 + base; the defeat condition is the next page */
    GAME_TEXT_CHAR_MUST_DEPLOY          = 0x291,  /* "<embedded page> must deploy in this chapter" */
    GAME_TEXT_ENTER_BATTLEFIELD_CONFIRM = 0x292,  /* "really enter the battlefield?" prompt */
    GAME_TEXT_SELL_VALUE_PROMPT         = 0x293,  /* "this <embedded page> is worth <number> gold, sell it?" (item shop) */
    GAME_TEXT_RECORD_SAVED              = 0x294  /* "the record has been saved" */
};

/* Page numbers of FDTXT.DAT entry 31, the ending text that
 * fd2_chapter_30_end and fd2_play_final_chapter_30_ending load into
 * data_fd2_current_chapter_text_ptr. */
enum ending_text_page {
    ENDING_TEXT_NAME_LABEL         = 0x0A,  /* "name:" label of a character card */
    ENDING_TEXT_JOB_LABEL          = 0x0B,  /* "job:" label of a character card */
    ENDING_TEXT_CHAR_EPILOGUE_BASE = 0x0C,  /* a character's epilogue page = char_id + base */
    ENDING_TEXT_FAREWELL_NARRATION = 0x2C,  /* opening narration: the farewell after the victory banquet */
    ENDING_TEXT_FINAL_CODA         = 0x2D   /* replaces the epilogue in the second half of the last card */
};

/* The dialog frame is assembled in layers (fd2_play_dialog_open_animation);
 * the screen under the frame is saved before each layer is drawn. */
enum dialog_frame_layer {
    DIALOG_FRAME_LAYER_COUNT = 5
};

/* Dialog band: the WIDE_PANEL_WIDTH x DIALOG_BAND_HEIGHT screen block from
 * column WIDE_PANEL_MARGIN that holds a dialog box (from row 112 at the
 * bottom of the screen, or from row 2 at the top). */
enum dialog_band_geometry {
    DIALOG_BAND_HEIGHT = 0x56  /* 86 rows */
};

/* Size of each of the DIALOG_FRAME_LAYER_COUNT buffers that
 * fd2_play_dialog_open_animation mallocs and fills with
 * fd2_save_screen_block_to_buffer: a saved_screen_block_header followed by
 * the pixels of the dialog band. */
enum dialog_frame_layer_save {
    DIALOG_FRAME_LAYER_SAVE_SIZE = sizeof(saved_screen_block_header)
                                   + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT  /* 0x682C bytes */
};

/* Talking-portrait mouth animation (fd2_portrait_blink_animation_step). */
enum portrait_blink_timing {
    PORTRAIT_BLINK_CALLS_PER_PHASE = 2,  /* the phase advances once every 2 calls */
    PORTRAIT_BLINK_PHASE_COUNT     = 4   /* phases 0..3 paint mouth frames 0, 1, 2, 1 */
};

/* Dialog box drawn by fd2_assemble_dialog_frame_layered: its size in
 * 16-pixel cells (n_cols, n_rows) and the screen row of its top edge
 * (row_offset; the dst_origin of fd2_play_dialog_open_animation). */
enum dialog_frame_geometry {
    DIALOG_FRAME_COLS       = 0x13,  /* 19 cells wide */
    DIALOG_FRAME_ROWS       = 5,     /* 5 cells tall */
    DIALOG_FRAME_TOP_ROW    = 2,     /* box at the top of the screen, portrait at DIALOG_PORTRAIT_POS_TOP */
    DIALOG_FRAME_BOTTOM_ROW = 0x70   /* row 112: box at the bottom of the screen, portrait at DIALOG_PORTRAIT_POS_BOTTOM */
};

/* Square frame around a portrait (status screen, ending character cards),
 * drawn by fd2_assemble_dialog_frame_layered. */
enum portrait_frame_geometry {
    PORTRAIT_FRAME_CELLS   = 5,  /* 5 x 5 cells (n_cols and n_rows) */
    PORTRAIT_FRAME_TOP_ROW = 7   /* screen row of the top edge */
};

/* Argument of fd2_scroll_map_bg_down_by_rows: a nonzero value only sets
 * the number of rows per scroll; this value scrolls the background down by
 * that number. */
enum map_bg_scroll_command {
    MAP_BG_SCROLL_RUN = 0
};

/* Line advance of fd2_display_dialog_scene (its line_height argument): the
 * pixel rows from one text line to the next. A line or page break moves the
 * output to render_base + render_pitch * line_height * line_count; glyphs are
 * 16 rows tall, so DIALOG_LINE_HEIGHT leaves a 3-row gap between lines. */
enum dialog_line_height {
    DIALOG_LINE_HEIGHT          = 0x13,  /* 19 rows: every dialog box, menu and chapter-scene text */
    ENDING_EPILOGUE_LINE_HEIGHT = 0x14,  /* 20 rows: character epilogue paragraph of fd2_play_final_chapter_30_ending */
    ENDING_SCROLL_LINE_HEIGHT   = 0x19   /* 25 rows: ending text page 0x2C, drawn into the workspace that is then scrolled up */
};

/* Glyph background of fd2_display_dialog_scene (glyph_bg_color): passed
 * through to fd2_blit_glyph_1bpp_with_outline, which fills the 16x16 cell
 * under each glyph with this palette index, or fills nothing for 0. */
enum dialog_text_bg {
    DIALOG_TEXT_BG_NONE  = 0,    /* no fill: the glyphs are drawn over the existing picture */
    DIALOG_TEXT_BG_COLOR = 0x4A  /* palette index of the cell fill under dialog and message text */
};

/* Palette indices of the glyph colours that fd2_display_dialog_scene passes
 * unchanged to fd2_blit_glyph_1bpp_with_outline: the fill of every lit glyph
 * pixel and the drop shadow drawn below and below-left of it. */
enum dialog_text_color {
    DIALOG_TEXT_SHADOW_COLOR        = 0x4C,  /* drop shadow of all game text */
    DIALOG_TEXT_SELECTED_FILL_COLOR = 0xC9,  /* fill of the selected row or cell of a menu list */
    DIALOG_TEXT_FILL_COLOR          = 0xCD   /* fill of all other game text */
};

/* Backup of the work area around the cursor (fd2_backup_cross_menu_area_to_buffer,
 * fd2_restore_cross_menu_area_from_buffer): the 3 x 3 battle tiles centred on the
 * cursor tile. The backup buffer is CROSS_MENU_AREA_BACKUP_SIZE bytes, rows
 * CROSS_MENU_AREA_BACKUP_WIDTH bytes apart. */
enum cross_menu_area_backup_geometry {
    CROSS_MENU_AREA_BACKUP_WIDTH  = 3 * TILE_SIZE,  /* 0x48 = 72 bytes per row */
    CROSS_MENU_AREA_BACKUP_HEIGHT = 3 * TILE_SIZE,  /* 0x48 = 72 rows */
    CROSS_MENU_AREA_BACKUP_SIZE   = CROSS_MENU_AREA_BACKUP_WIDTH * CROSS_MENU_AREA_BACKUP_HEIGHT  /* 0x1440 bytes */
};

/* Text area of the portrait dialog (fd2_scroll_portrait_dialog_text_up_one_line). */
enum portrait_dialog_text_geometry {
    PORTRAIT_DIALOG_TEXT_WIDTH     = 0xD0,  /* 208 bytes per row */
    PORTRAIT_DIALOG_TEXT_LAST_LINE   = 3,     /* index of the bottom one of the four text lines (0-3), DIALOG_LINE_HEIGHT rows apart */
    PORTRAIT_DIALOG_TEXT_SCROLL_ROWS = 0x48   /* rows moved up per scroll pass; the row below them is then refilled with DIALOG_TEXT_BG_COLOR */
};

/* Values of data_fd2_dialog_active_portrait_blit_offset: byte offset of the
 * speaker portrait in a 320-wide buffer. The bottom portrait is drawn mirrored,
 * so its offset is the portrait's rightmost column. */
enum dialog_portrait_pos {
    DIALOG_PORTRAIT_POS_TOP    = 5 * SCREEN_PITCH + 232,  /* 0x728: row 5, column 232 */
    DIALOG_PORTRAIT_POS_BOTTOM = 115 * SCREEN_PITCH + 87   /* 0x9017: row 115, column 87 */
};

/* DATO.DAT portraits the code asks for by number and that do not stand for the
 * unit whose id they share. */
enum fixed_portrait {
    PORTRAIT_HERO_BADGE_GIVER = 0x27,  /* old man who hands over 勇者徽章 in chapter 13; DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID takes it as the portrait, not as a char_id */
    PORTRAIT_BLANK            = 0x69   /* one flat color; shown in the ending while 悠妮 speaks unseen */
};

/* Control codes of the int16 opcode stream (an FDTXT.DAT page) that
 * fd2_display_dialog_scene interprets; every other, non-negative value is a
 * glyph of data_fd2_chinese_font_sheet. A code is one int16; the four
 * speaker codes are followed by one uint16 operand. */
enum dialog_opcode {
    DIALOG_OP_END                       = -1,     /* close the open speaker box and return */
    DIALOG_OP_LINE_ADVANCE              = -2,     /* next line, no key wait */
    DIALOG_OP_PAGE_BREAK                = -3,     /* next line, then wait for a key */
    DIALOG_OP_EMBED_LAST_ACTION_TEXT    = -4,     /* draw page data_fd2_dialog_last_action_text_id_param of data_fd2_all_game_text_ptr here */
    DIALOG_OP_EMBED_DROP_SWAP_TEXT      = -5,     /* draw page data_fd2_dialog_drop_swap_text_id_param of data_fd2_all_game_text_ptr here */
    DIALOG_OP_EMBED_NUMBER              = -6,     /* draw data_fd2_dialog_last_action_value_param in decimal */
    DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID    = -0x11,  /* open the top box; operand: char_id of the speaker (fd2_find_char_by_id_or_template), portrait = its form_id; PORTRAIT_HERO_BADGE_GIVER is the portrait itself */
    DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID = -0x12,  /* open the bottom box, portrait mirrored; operand as above */
    DIALOG_OP_SPEAKER_TOP_BY_SLOT       = -0x13,  /* open the top box; operand: index into data_fd2_battle_runtime_char_array_ptr */
    DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT    = -0x14   /* open the bottom box, portrait mirrored; operand as above */
};

/* Eye blink of the speaker portrait while a dialog waits for a key
 * (fd2_wait_for_input_dialog_with_blink, fd2_wait_input_with_town_menu_blink,
 * fd2_dialog_yes_no_prompt_loop): the eyes stay open for a countdown of
 * base + fd2_advance_rng_state() % PORTRAIT_EYE_OPEN_RANDOM_STEPS steps, then
 * the eyes-closed frame (frame 3) is shown for one step. The one exception is
 * the first countdown of fd2_wait_input_with_town_menu_blink, which is
 * CHAPTER_EYE_FIRST_OPEN_BASE_STEPS +
 * fd2_advance_rng_state() % CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS. */
enum portrait_eye_blink_timing {
    PORTRAIT_EYE_OPEN_RANDOM_STEPS      = 0x1E,  /* random part of the countdown: 0..29 steps */
    PORTRAIT_EYE_OPEN_BASE_STEPS        = 2,     /* base of every countdown of fd2_wait_for_input_dialog_with_blink, of each one after a blink of fd2_wait_input_with_town_menu_blink and of the first one of fd2_dialog_yes_no_prompt_loop */
    PROMPT_EYE_REOPEN_BASE_STEPS        = 10,    /* base of the countdown after each blink of fd2_dialog_yes_no_prompt_loop */
    CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS = 0x32,  /* random part of the first countdown of fd2_wait_input_with_town_menu_blink: 0..49 steps */
    CHAPTER_EYE_FIRST_OPEN_BASE_STEPS   = 8      /* base of the first countdown of fd2_wait_input_with_town_menu_blink */
};

/* Result of fd2_dialog_yes_no_prompt_loop: how the yes/no prompt was left.
 * The chosen box (enum dialog_choice) is in data_fd2_ui_menu_cursor_idx. */
enum dialog_prompt_result {
    DIALOG_PROMPT_CANCELLED = -1,  /* a cancel key */
    DIALOG_PROMPT_CONFIRMED = 1    /* a confirm key */
};

/* Slide of the dialog band down off the screen
 * (fd2_close_intro_dialog_with_slide_out): frame f = 1 ..
 * DIALOG_SLIDE_OUT_FRAME_END - 1 draws the band with its top row at
 * DIALOG_FRAME_BOTTOM_ROW + f * DIALOG_SLIDE_ROWS_PER_FRAME. */
enum dialog_slide_out {
    DIALOG_SLIDE_ROWS_PER_FRAME = 0xD,  /* 13 rows further down each frame */
    DIALOG_SLIDE_OUT_FRAME_END  = 6     /* frames 1..5 */
};

/* ---- globals ---- */
extern const int32 data_fd2_dialog_advance_collapse_template[2];        /* 0x51EE5  sprite groups of the Yes / No boxes, closing */
extern const int32 data_fd2_dialog_prompt_expand_template[2];           /* 0x51EED  sprite groups of the Yes / No boxes, opening and choice */

extern uint8  data_fd2_graphics_map_bg_scroll_row_count;             /* 0x51A10 */

extern int16 *data_fd2_all_game_text_ptr;                               /* 0x53A7D  FDTXT.DAT entry FDTXT_ALL_GAME_TEXT */
extern runtime_char *data_fd2_dialog_current_speaker_char_ptr;          /* 0x53C1B */
extern uint32 data_fd2_dialog_last_action_text_id_param;              /* 0x53AD9 */
extern uint32 data_fd2_dialog_drop_swap_text_id_param;                  /* 0x53ADD */
extern int32 data_fd2_dialog_last_action_value_param;                   /* 0x53AE1 */
extern uint32 data_fd2_dialog_active_portrait_blit_offset;              /* 0x53C67 */

extern saved_screen_block_header *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];   /* 0x53A18 */
extern uint32 data_fd2_dialog_portrait_blink_frame_idx;                 /* 0x53A10 */
extern uint32 data_fd2_dialog_portrait_blink_subtick_counter;           /* 0x53A14 */
extern uint8 *data_fd2_cross_menu_area_backup_buffer;                       /* 0x53A71  0x48 x 0x48 pixel patch */

extern int32 data_fd2_dialog_blink_phase_oscillator;                    /* 0x53C13 */
extern int32  data_fd2_dialog_blink_phase_oscillator_tick_latch;        /* 0x53C17 */

extern uint8 *data_fd2_portrait_sprite_buf_ptr;                          /* 0x53A85 */
extern uint8 *data_fd2_menu_dialog_box_sprite_sheet_ptr;                        /* 0x53A89 */
extern uint8 *data_fd2_chinese_font_sheet;                              /* 0x53A75  1bpp glyphs, 32 bytes each */

/* ---- src/dialog/dialog.c ---- */
int /* enum dialog_prompt_result */ fd2_dialog_yes_no_prompt_loop(void);
void fd2_animate_dialog_page_advance_collapse(void);
void fd2_scroll_map_bg_down_by_rows(uint32 rows);
void fd2_close_intro_dialog_with_slide_out(void);
uint32 fd2_display_dialog_scene(uint32 text_base, uint32 page_idx, uint32 render_pos, uint32 render_pitch, uint32 /* enum dialog_text_color */ glyph_fill_color, uint32 /* enum dialog_text_color */ glyph_outline_color, uint32 /* enum dialog_text_bg */ glyph_bg_color, uint32 /* enum dialog_line_height */ line_height, uint32 blink_flag);
uint32 fd2_play_dialog_open_animation(uint32 pos_x, uint32 pos_y, uint32 dst_origin);
void fd2_assemble_dialog_frame_layered(uint32 dst, uint32 pitch, uint32 col_offset, int row_offset, int n_cols, int n_rows);
void fd2_scroll_portrait_dialog_text_up_one_line(void);
void fd2_close_dialog_panels_then_slide_out_to_cursor(uint32 open_box, uint32 box_row);
void fd2_portrait_blink_animation_step(void);
void fd2_show_portrait_dialog_with_input(uint32 portrait_id, uint32 page_idx);
void fd2_cleanup_dialog_sprite_buffer(saved_screen_block_header *saved_block, uint32 dst,
                                      uint32 stride);
void fd2_backup_cross_menu_area_to_buffer(void);
void fd2_restore_cross_menu_area_from_buffer(void);

#endif /* DIALOG_H */

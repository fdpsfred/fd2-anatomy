#ifndef DIALOG_H
#define DIALOG_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/dialog/ subsystem. */

/* Page numbers of FDTXT.DAT entry 0, the game-wide text bank at
 * data_fd2_all_game_text_ptr (page_idx of fd2_display_dialog_scene).
 * A *_BASE constant is the first page of a name table: page = id + base. */
enum game_text_page {
    GAME_TEXT_RACE_NAME_BASE = 0x8C,  /* race name page = race_id + base (0x8D-0x96) */
    GAME_TEXT_JOB_NAME_BASE  = 0x96,  /* job name page = job_id + base (0x96-0xB2) */
    GAME_TEXT_ITEM_NAME_BASE = 0xB5,  /* item name page = item_id + base (0xB5-0x18B) */
    GAME_TEXT_PROMOTE_INTO   = 0x251  /* "promotes into" label drawn between the current and the promoted job name */
};

/* Page numbers of FDTXT.DAT entry 31, the ending text that
 * fd2_play_final_chapter_30_ending loads into data_fd2_current_chapter_text_ptr. */
enum ending_text_page {
    ENDING_TEXT_CHAR_EPILOGUE_BASE = 0x0C  /* a character's epilogue page = char_id + base */
};

/* The dialog frame is assembled in layers (fd2_play_dialog_open_animation);
 * the screen under the frame is saved before each layer is drawn. */
enum dialog_frame_layer {
    DIALOG_FRAME_LAYER_COUNT = 5
};

/* Talking-portrait mouth animation (fd2_portrait_blink_animation_step). */
enum portrait_blink_timing {
    PORTRAIT_BLINK_CALLS_PER_PHASE = 2,  /* the phase advances once every 2 calls */
    PORTRAIT_BLINK_PHASE_COUNT     = 4   /* phases 0..3 paint mouth frames 0, 1, 2, 1 */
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

/* ---- globals ---- */
extern const int32 data_fd2_dialog_advance_collapse_template[2];        /* 0x51EE5  {0x10,0x11}: sprite group numbers of the two prompt option boxes, for fd2_animate_dialog_page_advance_collapse */
extern const int32 data_fd2_dialog_prompt_expand_template[2];           /* 0x51EED  {0x10,0x11}: the same two sprite group numbers, for fd2_text_dialog_typewriter_loop */

extern uint8  data_fd2_graphics_text_scroll_pending_line_count;         /* 0x51A10 */

extern int16 *data_fd2_all_game_text_ptr;                               /* 0x53A7D  FDTXT.DAT entry 0: int16 page offset table, then int16 dialog opcode streams */
extern uint32 data_fd2_dialog_current_speaker_char_ptr;                 /* 0x53C1B */
extern uint32 data_fd2_dialog_last_action_text_id_param;              /* 0x53AD9 */
extern uint32 data_fd2_dialog_drop_swap_text_id_param;                  /* 0x53ADD */
extern uint32 data_fd2_dialog_last_action_value_param;                  /* 0x53AE1 */
extern uint32 data_fd2_dialog_active_portrait_blit_offset;              /* 0x53C67 */

extern void  *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];   /* 0x53A18 */
extern uint32 data_fd2_dialog_portrait_blink_frame_idx;                 /* 0x53A10 */
extern uint32 data_fd2_dialog_portrait_blink_subtick_counter;           /* 0x53A14 */
extern uint8 *data_fd2_dialog_area_backup_buffer;                       /* 0x53A71  0x48 x 0x48 pixel patch */

extern uint32 data_fd2_dialog_blink_phase_oscillator;                   /* 0x53C13 */
extern uint32 data_fd2_dialog_blink_phase_oscillator_tick_latch;        /* 0x53C17 */

extern uint8 *data_fd2_portrait_sprite_buf_ptr;                          /* 0x53A85 */
extern uint32 data_fd2_menu_dialog_box_sprite_sheet_ptr;                        /* 0x53A89 */
extern uint8 *data_fd2_chinese_font_sheet;                              /* 0x53A75  1bpp glyphs, 32 bytes each */

/* ---- src/dialog/dialog.c ---- */
int fd2_text_dialog_typewriter_loop(void);
void fd2_animate_dialog_page_advance_collapse(void);
void fd2_scroll_text_screen_up_by_lines(uint32 lines);
void fd2_close_intro_dialog_with_slide_out(void);
uint32 fd2_display_dialog_scene(uint32 text_base, uint32 page_idx, uint32 render_pos, uint32 render_pitch, uint32 glyph_fill_color, uint32 glyph_outline_color, uint32 glyph_bg_color, uint32 /* enum dialog_line_height */ line_height, uint32 blink_flag);
uint32 fd2_play_dialog_open_animation(uint32 pos_x, uint32 pos_y, uint32 dst_origin);
void fd2_assemble_dialog_frame_layered(uint32 dst, uint32 pitch, uint32 col_offset, int row_offset, int n_cols, int n_rows);
void fd2_scroll_portrait_dialog_text_up_one_line(void);
void fd2_close_dialog_panels_then_slide_out_to_cursor(uint32 anim_handle, uint32 slot_offset);
void fd2_portrait_blink_animation_step(void);
void fd2_show_portrait_dialog_with_input(uint32 portrait_id, uint32 text_idx);
void fd2_cleanup_dialog_sprite_buffer(uint32 saved_block, uint32 dst, uint32 stride);
void fd2_backup_dialog_area_to_buffer(void);
void fd2_restore_dialog_area_from_buffer(void);

#endif /* DIALOG_H */

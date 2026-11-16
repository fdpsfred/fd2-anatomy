#ifndef DIALOG_H
#define DIALOG_H

#include "common.h"

/* Types, constants, globals and prototypes of the src/dialog/ subsystem. */

/* ---- globals ---- */
extern const int32 data_fd2_dialog_advance_collapse_template[4];        /* 0x51EE5 */

extern uint8  data_fd2_graphics_text_scroll_pending_line_count;         /* 0x51A10 */

extern uint32 data_fd2_all_game_text_ptr;                               /* 0x53A7D */
extern uint32 data_fd2_dialog_current_speaker_char_ptr;                 /* 0x53C1B */
extern uint32 data_fd2_dialog_last_action_text_id_param;              /* 0x53AD9 */
extern uint32 data_fd2_dialog_drop_swap_text_id_param;                  /* 0x53ADD */
extern uint32 data_fd2_dialog_last_action_value_param;                  /* 0x53AE1 */
extern uint32 data_fd2_dialog_active_portrait_blit_offset;              /* 0x53C67 */

extern void  *data_fd2_dialog_frame_layer_save_buffer_ptrs[5];   /* 0x53A18 */
extern uint32 data_fd2_dialog_portrait_blink_frame_idx;                 /* 0x53A10 */
extern uint32 data_fd2_dialog_portrait_blink_subtick_counter;           /* 0x53A14 */
extern void  *data_fd2_dialog_area_backup_buffer;                       /* 0x53A71 */

extern uint32 data_fd2_dialog_blink_phase_oscillator;                   /* 0x53C13 */
extern uint32 data_fd2_dialog_blink_phase_oscillator_tick_latch;        /* 0x53C17 */

extern uint8 *data_fd2_portrait_sprite_buf_ptr;                          /* 0x53A85 */
extern uint32 data_fd2_menu_dialog_box_sprite_sheet_ptr;                        /* 0x53A89 */
extern uint32 data_fd2_chinese_font_sheet;                              /* 0x53A75 */

/* ---- src/dialog/dialog.c ---- */
int fd2_text_dialog_typewriter_loop(void);
void fd2_animate_dialog_page_advance_collapse(void);
void fd2_scroll_text_screen_up_by_lines(uint32 lines);
void fd2_close_intro_dialog_with_slide_out(void);
uint32 fd2_display_dialog_scene(uint32 text_base, uint32 page_idx, uint32 render_pos, uint32 render_pitch, uint32 glyph_fill_color, uint32 glyph_outline_color, uint32 glyph_bg_color, uint32 glyph_height, uint32 blink_flag);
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

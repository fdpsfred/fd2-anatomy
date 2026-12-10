# x

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 1 buf3 0x140 0xCD 0x4C 0 0 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x257 buf3 0x140 0xCD 0x4C 0 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x258 buf3 0x1C8 0xCD 0x4C 0 0x13 0
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 1 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 2 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 3 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 4 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1a9 buf3 0x140 0xCD 0x4C 0x4A 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1aa buf3 0x140 0xCD 0x4C 0x4A 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1b7 buf3 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1ea buf3 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_play_dialog_open_animation 3 3 2
call fd2_play_dialog_open_animation 3 3 0x70
call fd2_play_dialog_open_animation 3 3 0
marker delay
marker fd2_wait_n_bios_ticks
marker fd2_wait_one_bios_tick
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub fd2_wait_for_input_dialog_with_blink
stub fd2_pan_cursor_to_tile_animated
stub fd2_close_dialog_panels_then_slide_out_to_cursor
stub fd2_blit_glyph_1bpp_with_outline
stub fd2_blit_sheet_sprite_at_offset
stub fd2_save_screen_block_to_buffer
stub fd2_blit_indexed_sprite_with_alloc eax=buf0
stub fd2_cleanup_dialog_sprite_buffer
stub fd2_check_keyboard_buffer_nonempty eax=0
stub fd2_clear_keyboard_buffer
stub fd2_paint_portrait_to_dialog_area
stub fd2_play_sfx_with_handle
track fd2_display_dialog_scene drv arg1:v arg3:v arg7:v arg8:v seq
track fd2_play_dialog_open_animation arg2:v mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4 mem:data_fd2_dialog_active_portrait_blit_offset+0:4
epilogue fd2_display_dialog_scene
allocation fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```

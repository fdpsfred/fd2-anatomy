# x

```timing
snapshots idle 2
dat fd2_game_files/FDOTHER.DAT 0x63 buf1
dat fd2_game_files/ANI.DAT 1 buf0
call fd2_play_ani_file_animation_sequence 1 0xF 1
dat fd2_game_files/ANI.DAT 0 buf0
call fd2_play_ani_file_animation_sequence 0 0xF 0
dat fd2_game_files/ANI.DAT 4 buf0
call fd2_load_and_fade_in_cinematic_image 4 0x5A 0x63
call fd2_load_and_fade_in_cinematic_image 4 0x5A 0
call fd2_play_palette_fade_to_black
marker delay
stub malloc eax=buf0
stub free
stub fopen eax=1
stub fseek
stub fread
stub fclose
stub fd2_load_dat_resource eax=buf1
stub fd2_check_keyboard_buffer_nonempty eax=0
stub fd2_clear_keyboard_buffer
stub fd2_play_sfx_with_handle
stub fd2_ani_decoder_decode_frame_bytes
stub fd2_ani_decoder_set_target_buffer
track fd2_play_ani_file_animation_sequence arg0:v arg1:v arg2:v
track fd2_load_and_fade_in_cinematic_image arg0:v arg2:v
track fd2_play_palette_fade_to_black drv
epilogue fd2_play_ani_file_animation_sequence
epilogue fd2_load_and_fade_in_cinematic_image
```

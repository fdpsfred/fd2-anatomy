# ANI 解碼

ANI 播放（`fd2_play_ani_file_animation_sequence`，`src/anim/anispell.c`）每格以 DOS 讀檔，無法在模擬器中執行，所以照它的流程直接驅動解碼：每段動畫是一個案例，先呼叫 `fd2_ani_decoder_set_target_buffer(64000, 畫面, 調色盤)`，再逐格把 `fd2_game_files/ANI.DAT` 的原始資料寫進畫格緩衝區、呼叫 `fd2_ani_decoder_decode_frame_bytes(解碼區塊數, 畫格緩衝區)`。遊戲中畫面是 VGA 記憶體（0xA0000）；這裡換成清零的緩衝區，讓兩邊的起始畫面相同。畫面與調色盤在同一案例中逐格累積（後一格以前一格為底），每次呼叫後都比對三個緩衝區的雜湊，所以差異會落在第一個不同的畫格。

- 畫格緩衝區（buf0）只放每格寫入的原始資料，讀到這些以外的 byte 就失敗；畫面（buf2）與調色盤（buf1）是清零的輸入。
- 解碼器把目標寫進 `data_fd2_animation_ani_decoder_target_size`、`_dst_buf`、`_palette_buf`（遊戲資料的寫入照樣比對），經分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table`（10 個函式指標）呼叫區塊處理函式；兩邊的函式位址不同，所以表項宣告為指標，以函式名稱比對讀到的值。
- C 版以檔案層級的 `g_ani_cursor` 代替原版放在 ESI 的串流游標，這是 C 版自己的暫存狀態，歸為「其他」不比對。
- 9 段動畫共 289 格（0～3 號由結局與片頭流程播放，其餘由 `src/rsrc/rsrc.c` 依編號播放）。10 個區塊處理函式中有 4 個（`palette_fill_byte`、`palette_load_rle`、`palette_load_run_pairs`、`pixels_copy_literal`）這 289 格都沒有用到，遊戲中不會執行（引用鏈見 `tests/timing/ani_decode.md`），沒有真實輸入。

兩個函式都沒有回傳值。

```funcio
snapshot range 2
returns fd2_ani_decoder_set_target_buffer void
returns fd2_ani_decoder_decode_frame_bytes void
pointer data_fd2_animation_ani_decoder_frame_dispatch_table+0 10
case ani0
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 0 buf0 fd2_ani_decoder_decode_frame_bytes
case ani1
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 1 buf0 fd2_ani_decoder_decode_frame_bytes
case ani2
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 2 buf0 fd2_ani_decoder_decode_frame_bytes
case ani3
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 3 buf0 fd2_ani_decoder_decode_frame_bytes
case ani4
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 4 buf0 fd2_ani_decoder_decode_frame_bytes
case ani5
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 5 buf0 fd2_ani_decoder_decode_frame_bytes
case ani6
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 6 buf0 fd2_ani_decoder_decode_frame_bytes
case ani7
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 7 buf0 fd2_ani_decoder_decode_frame_bytes
case ani8
buf 0 empty
buf 1 zero
buf 2 zero
call fd2_ani_decoder_set_target_buffer 64000 buf2 buf1
ani fd2_game_files/ANI.DAT 8 buf0 fd2_ani_decoder_decode_frame_bytes
```

# ANI 解碼

ANI 播放（`fd2_play_ani_file_animation_sequence`，`src/anim/anispell.c`）逐格以 `fread` 讀 `ANI.DAT`，會執行到 DOS 的 `INT 21h`，無法在模擬器中執行，所以照它的流程直接驅動解碼：每段動畫是一個案例，先呼叫 `fd2_ani_decoder_set_target_buffer(64000, 畫面, 調色盤)`，再逐格把 `fd2_game_files/ANI.DAT` 的原始資料寫進畫格緩衝區、呼叫 `fd2_ani_decoder_decode_frame_bytes(解碼區塊數, 畫格緩衝區)`。遊戲中畫面是 VGA 記憶體（0xA0000）；這裡換成清零的緩衝區，讓兩邊的起始畫面相同。畫面與調色盤在同一案例中逐格累積（後一格以前一格為底），每次呼叫後都比對三個緩衝區的雜湊，所以差異欄位中呼叫序號最小的那一格就是第一個出錯的畫格（`call0` 是設定目標，`call1` 起依序是各畫格；報告依字串排序，`call10` 會排在 `call2` 之前）。

- 畫格緩衝區（buf0）是 `empty`，只有每格寫入的原始資料，讀到從來沒有寫入過的 byte 就失敗；前面較長的畫格留在後段的 byte 算已寫入，讀到它不會失敗。調色盤（buf1）與畫面（buf2）是清零的輸入。
- `fd2_ani_decoder_set_target_buffer` 把三個參數寫進 `data_fd2_animation_ani_decoder_target_size`、`data_fd2_animation_ani_decoder_dst_buf`、`data_fd2_animation_ani_decoder_palette_buf`，這些寫入也會比對。
- `fd2_ani_decoder_decode_frame_bytes` 經分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table`（10 個函式指標）呼叫區塊處理函式；兩邊的函式位址不同，所以表項宣告為指標，以函式名稱比對讀到的值。
- C 版以檔案層級的 `g_ani_cursor` 代替原版放在 ESI 的串流游標，這是 C 版自己的暫存狀態，歸為「其他」不比對。

9 段動畫共 289 格，全部解碼。0 號在第 21 章隱藏關開啟的過場與片頭捲動中播放，1、3 號在片頭播放，2 號在結局播放，4～8 號是片頭捲動中的插播；片頭捲動中的各段（0、4～8 號）經 `fd2_load_and_fade_in_cinematic_image`（`src/rsrc/rsrc.c`）播放。

這 289 格涵蓋的路徑：

- 分派函式：區塊數是 0（47 格，什麼都不解）與不是 0 都有。
- 10 個區塊處理函式用到 6 個：`fd2_ani_decoder_chunk_palette_load_literal`、`fd2_ani_decoder_chunk_pixels_fill_byte`、`fd2_ani_decoder_chunk_pixels_decode_rle`、`fd2_ani_decoder_chunk_sparse_set_byte`、`fd2_ani_decoder_chunk_sparse_set_run_byte`、`fd2_ani_decoder_chunk_sparse_copy_literal`。RLE 的單一 byte 與連續段都有；連續段、`fd2_ani_decoder_chunk_sparse_set_run_byte` 與 `fd2_ani_decoder_chunk_sparse_copy_literal` 的長度奇數、偶數都有（原版先寫 word，長度是奇數時再補一個 byte）。
- 其餘 4 個（`fd2_ani_decoder_chunk_palette_fill_byte`、`fd2_ani_decoder_chunk_palette_load_rle`、`fd2_ani_decoder_chunk_palette_load_run_pairs`、`fd2_ani_decoder_chunk_pixels_copy_literal`）沒有任何一格用到，遊戲中不會執行（引用鏈見 [`tests/timing/ani_decode.md`](../timing/ani_decode.md)），沒有真實輸入。
- 真實資料也沒有長度 0 的連續段、筆數或長度是 0 的 sparse 區塊、解出超過 64000 bytes 的 RLE 區塊，以及寫到畫面範圍之外的 sparse 紀錄。

兩個函式都沒有回傳值，`returns` 寫 `void`。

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

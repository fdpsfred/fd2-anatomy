# ANI 解碼的逐次呼叫計數

ANI 播放（`fd2_play_ani_file_animation_sequence`，`src/anim/anispell.c`）每格以 DOS 讀檔，無法在模擬器中執行，所以照它的流程直接驅動解碼：每段動畫先呼叫 `fd2_ani_decoder_set_target_buffer(64000, 0xa0000, 調色盤暫存)`，再逐格把 `fd2_game_files/ANI.DAT` 的原始資料寫進測試緩衝區、呼叫 `fd2_ani_decoder_decode_frame_bytes(解碼區塊數, 緩衝區)`。畫面與調色盤留在模擬器中，下一格以它為底（與 VGA 畫面相同）。

ANI.DAT 的 9 段動畫全部解碼（0～3 號由結局與片頭流程播放，其餘由 `src/rsrc/rsrc.c` 依編號播放）。解碼不讀快照中的遊戲狀態，所以只用一張快照。

指紋：`fd2_ani_decoder_set_target_buffer` 不取指紋：本體 0x36C7D-0x36C9D 是 11 條直線指令，沒有任何條件跳躍與呼叫，三個參數只被存進全域、不決定路徑，每段動畫開頭各呼叫一次（9 次）。分派函式以驅動呼叫的序號（第幾格）與區塊數；區塊處理函式沒有參數，串流游標在 ESI，兩邊依序處理同一格的同一串流，所以以驅動呼叫的序號加上該函式在這格中的第幾次呼叫為指紋。

只追蹤會被執行到的 6 個區塊處理函式。10 個區塊處理函式唯一的引用是分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table`（0x5276A）的表項；這張表唯一的引用是 `fd2_ani_decoder_decode_frame_bytes` 在 0x36CBC 的 `CALL dword ptr [EBX + 0x5276a]`（Ghidra 的引用與 EXE 的 fixup 都只有這些：每個入口只有自己表項的 fixup，表只有 0x36CBE 那個運算元的 fixup）；解碼器唯一的呼叫者是 `fd2_play_ani_file_animation_sequence`（0x20421），它只開固定檔名的 `ANI.DAT`；9 段動畫共 289 格在原版與組語版都沒有用到 `palette_fill_byte`、`palette_load_rle`、`palette_load_run_pairs`、`pixels_copy_literal` 這 4 種區塊（追蹤它們時兩邊呼叫次數都是 0）。遊戲的任何輸入都不會執行這 4 個函式，所以它們不影響可觀察的時序，也沒有真實輸入可比對計數。分派函式逐格的計數包含該格實際執行的全部區塊。

尾段合併：`fd2_ani_decoder_chunk_pixels_decode_rle` 從迴圈頭（原版 0x36BE0 的 `CMP BX,DX`）到結尾的 `RET`（0x36C12）與 `fd2_ani_decoder_chunk_palette_load_rle` 的 0x36B1E～0x36B50 逐 byte 相同，兩個組語版在同一個檔，編譯器把重建版 pixels_decode_rle 這一段換成一條跳到 `fd2_ani_decoder_chunk_palette_load_rle+f`（`P1: cmp bx,dx`）的 `JMP`（`tests/asm_align/flow_exceptions.tsv` 的 `tailmerge` 列）。pixels_decode_rle 每次呼叫都執行這條 `JMP` 一次，所以以 `tailmerge fd2_ani_decoder_chunk_pixels_decode_rle` 排除它；跳過去之後執行的指令與原版逐條相同。

```timing
snapshots idle 1
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 0 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 1 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 2 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 3 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 4 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 5 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 6 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 7 buf0 fd2_ani_decoder_decode_frame_bytes
call fd2_ani_decoder_set_target_buffer 64000 0xa0000 buf1
ani fd2_game_files/ANI.DAT 8 buf0 fd2_ani_decoder_decode_frame_bytes
track fd2_ani_decoder_set_target_buffer
track fd2_ani_decoder_decode_frame_bytes drv arg0:v
track fd2_ani_decoder_chunk_palette_load_literal drv seq
track fd2_ani_decoder_chunk_pixels_fill_byte drv seq
track fd2_ani_decoder_chunk_pixels_decode_rle drv seq
track fd2_ani_decoder_chunk_sparse_set_byte drv seq
track fd2_ani_decoder_chunk_sparse_set_run_byte drv seq
track fd2_ani_decoder_chunk_sparse_copy_literal drv seq
tailmerge fd2_ani_decoder_chunk_pixels_decode_rle
maxsteps 20000000
```

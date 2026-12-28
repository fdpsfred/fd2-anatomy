# ANI 解碼的逐次呼叫計數

ANI 播放（`fd2_play_ani_file_animation_sequence`，`src/anim/anispell.c`）每格以 `fread` 讀 `ANI.DAT`，會執行到 DOS 的 `INT 21h`，無法在模擬器中執行，所以照它的流程直接驅動解碼：每段動畫先呼叫 `fd2_ani_decoder_set_target_buffer(64000, 0xa0000, 調色盤緩衝區)`，再逐格把 `fd2_game_files/ANI.DAT` 的原始資料寫進測試緩衝區、呼叫 `fd2_ani_decoder_decode_frame_bytes(解碼區塊數, 緩衝區)`。畫面與調色盤留在模擬器的記憶體中，下一格畫在上一格的結果上，與遊戲中的 VGA 畫面相同。

ANI.DAT 的 9 段動畫全部解碼，共 289 格；各段在遊戲中的哪裡播放見 [`tests/func_io/ani_decode.md`](../func_io/ani_decode.md)。解碼只讀畫格資料、`fd2_ani_decoder_set_target_buffer` 設定的三個全域與固定的分派表，不讀快照中的遊戲狀態，所以只用一張快照。

指紋：

- `fd2_ani_decoder_set_target_buffer` 不取指紋：本體 0x36C7D-0x36C9D 是 11 條直線指令，沒有條件跳躍與呼叫，三個參數只被存進全域，不決定路徑。每段動畫開頭呼叫一次，共 9 次。
- 分派函式 `fd2_ani_decoder_decode_frame_bytes` 以驅動呼叫的序號（一格是一次驅動呼叫）與區塊數為指紋：兩邊同一序號的呼叫解的是同一格。
- 區塊處理函式沒有參數，串流游標在 ESI；兩邊依序處理同一格的同一串流，所以以驅動呼叫的序號加上該函式在這格中的第幾次呼叫為指紋。

涵蓋的路徑：分派函式的區塊數是 0（47 格）與不是 0 都有。RLE 的單一 byte 與連續段都有；連續段、`fd2_ani_decoder_chunk_sparse_set_run_byte` 與 `fd2_ani_decoder_chunk_sparse_copy_literal` 的長度奇數、偶數都有；三個 `sparse` 函式的筆數是 1 與大於 1 都有。真實資料沒有長度 0 的連續段，也沒有筆數或長度是 0 的 sparse 區塊。

只追蹤會被執行到的 6 個區塊處理函式，另外 4 個（`fd2_ani_decoder_chunk_palette_fill_byte`、`fd2_ani_decoder_chunk_palette_load_rle`、`fd2_ani_decoder_chunk_palette_load_run_pairs`、`fd2_ani_decoder_chunk_pixels_copy_literal`）在遊戲中不會執行：

- 10 個區塊處理函式唯一的引用是分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table`（0x5276A）中各自的表項；這張表唯一的引用是 `fd2_ani_decoder_decode_frame_bytes` 在 0x36CBC 的 `CALL dword ptr [EBX + 0x5276a]`。Ghidra 的引用與原版執行檔的 fixup 都只有這些。
- `fd2_ani_decoder_decode_frame_bytes` 唯一的呼叫者是 `fd2_play_ani_file_animation_sequence`（0x20533），它只開固定檔名的 `ANI.DAT`（0x20492-0x2049C）。
- ANI.DAT 的 289 格沒有任何一格含這 4 種區塊（類型 0、2、3、5）。

所以這 4 個函式不影響可觀察的時序，也沒有真實輸入可以比對計數。分派函式每一格的計數包含該格執行的全部區塊。

尾段合併：原版 `fd2_ani_decoder_chunk_pixels_decode_rle` 從迴圈頭（0x36BE0 的 `CMP BX,DX`）到結尾的 `RET`（0x36C12），與 `fd2_ani_decoder_chunk_palette_load_rle` 的 0x36B1E-0x36B50 逐 byte 相同。兩個函式的組語版在同一個檔（`src/anim/anidec.c`），編譯器把重建版 `fd2_ani_decoder_chunk_pixels_decode_rle` 的這一段換成一條 `JMP`，跳到 `fd2_ani_decoder_chunk_palette_load_rle+f`（迴圈頭的 `cmp bx,dx`；`tests/asm_align/flow_exceptions.tsv` 的 `tailmerge` 列）。重建版每次呼叫 `fd2_ani_decoder_chunk_pixels_decode_rle` 都執行這條 `JMP` 一次，所以規格以 `tailmerge fd2_ani_decoder_chunk_pixels_decode_rle` 排除它；跳過去之後執行的指令與原版逐條相同。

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

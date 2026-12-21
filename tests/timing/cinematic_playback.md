# ANI 動畫播放與淡出的逐次呼叫計數

從 CH02 待命計時快照直接呼叫三個函式：

- `fd2_play_ani_file_animation_sequence`（`src/anim/anispell.c`）：`(1, 0xF, 1)`（標題選單出現，帶音效庫）與 `(0, 0xF, 0)`（隱藏關卡），引數取 `src/anim/aniend.c` 的呼叫。
- `fd2_load_and_fade_in_cinematic_image(4, 0x5A, 0x63)` 與 `(4, 0x5A, 0)`（`src/rsrc/rsrc.c`）：載入調色盤、把調色盤設成全黑、播放第 4 段動畫，再接著淡出。
- `fd2_play_palette_fade_to_black()`（`src/gfx/palette.c`）一次。

時序敏感的是 `fd2_play_ani_file_animation_sequence` 的畫格迴圈（0x204FF-0x20566，每格只等 `delay(per_frame_delay)`）與淡出的迴圈（每階 `delay(2)`，逐色寫 VGA DAC）。動畫檔的讀取要做檔案 I/O，所以以 `dat` 把 ANI.DAT 的那一段動畫放進測試緩衝區 0 當成畫格資料緩衝區：函式從緩衝區 +0xA5 讀畫格數（0x204EA），迴圈因此跑真實的格數（第 1 段 51 格、第 0 段 96 格、第 4 段 12 格）。每格的檔頭讀進堆疊、資料讀進緩衝區都由 `fread` 完成（不執行），解碼也不執行（見下），所以每格計到的是本函式自己的指令；解碼器的計數由 `ani_decode.md` 以同一個 ANI.DAT 逐格比對。`fd2_set_vga_palette_range`、`memset` 與淡出的迴圈照常執行並計入（`out` 不做事）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | 以 INT 21h 讀 DOS 時間忙等 |
| `malloc` | 回傳測試緩衝區 0 | 0x2045B、0x2046E 配置調色盤緩衝區與畫格資料緩衝區；回傳放著動畫資料的緩衝區，`fread` 不執行時它就是「已經讀進來」的內容。兩次配置得到同一塊：調色盤緩衝區只交給不執行的解碼器 |
| `free` | 無 | 與上一列成對 |
| `fopen`（回傳 1）、`fseek`、`fread`、`fclose` | 無 | 檔案 I/O（INT 21h）。函式不檢查 `fopen` 的回傳值（0x204A6），1 只是不為 0 的 FILE 指標；`fread` 的回傳值不被使用 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（FDOTHER.DAT 第 0x63 筆：標題動畫的調色盤） | 0x20452 載入音效庫、`fd2_load_and_fade_in_cinematic_image` 載入調色盤，都是檔案 I/O；回傳載入好的資源位址。音效庫只交給不執行的 `fd2_play_sfx_with_handle` |
| `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` | 無 | ANI 解碼器（手寫組語函式與它的設定函式），屬於別的單位，計數由 `ani_decode.md` 負責。在這份規格中它沒有真實的輸入：`fread` 不執行，每格的檔頭與資料都沒有讀進來，解碼器照常執行時解的是沒有內容的資料，模擬會跑到程式碼之外。只寫畫面與調色盤 |
| `fd2_check_keyboard_buffer_nonempty` | 回傳 0 | 0x20566：沒有按鍵，動畫播到最後一格 |
| `fd2_clear_keyboard_buffer`、`fd2_play_sfx_with_handle` | 無 | 屬於別的單位；不影響路徑 |

套用的共用結尾紀錄：`fd2_play_ani_file_animation_sequence`（0x205AF 的 `JMP 0x19518`）與 `fd2_load_and_fade_in_cinematic_image`（原版在 0x1F882 直接接上 `fd2_play_palette_fade_to_black`，重建版以一條 `JMP` 進入它）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_ani_file_animation_sequence(anim_idx, per_frame_delay, skip_on_key)` | 三個參數的值 | 動畫編號決定是否載入音效庫與第 0 格的音效（0x2043F、0x2053B），第 3 個參數決定是否查鍵盤（0x20561）；畫格數由緩衝區中的動畫決定，每個驅動呼叫前由 `dat` 放入，與動畫編號一致 |
| `fd2_load_and_fade_in_cinematic_image(anim_idx, per_frame_delay, palette_idx)` | 動畫編號、調色盤編號 | 調色盤編號等於 −1 時才略過清畫面與載入，其餘值走同一條路 |
| `fd2_play_palette_fade_to_black()` | 第幾個驅動呼叫 | 沒有參數；讀目前的調色盤，前一個驅動呼叫留下的調色盤不同時以序號區分 |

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

# ANI 動畫播放與淡出的逐次呼叫計數

從 CH02 待命計時快照直接呼叫三個函式：

- `fd2_play_ani_file_animation_sequence`（`src/anim/anispell.c`）：`(1, 0xF, 1)`（標題選單出現的動畫，帶音效庫）與 `(0, 0xF, 0)`（隱藏關卡解鎖的動畫），引數與遊戲在 0x1FD14、0x24404 的呼叫相同。
- `fd2_load_and_fade_in_cinematic_image(4, 0x5A, 0x63)` 與 `(4, 0x5A, 0)`（`src/rsrc/rsrc.c`）：清畫面、載入調色盤並以原本的亮度套用，播放第 4 段動畫，再接著淡出。第一組引數與遊戲在 0x1FB49 的呼叫相同；調色盤 0 在遊戲中配的是第 0、5、7 段動畫（0x1FAE8），第二組不是遊戲中的組合，只換了調色盤編號，走的路徑與第一組相同。
- `fd2_play_palette_fade_to_black()`（`src/gfx/palette.c`）一次。

時序敏感的是 `fd2_play_ani_file_animation_sequence` 的畫格迴圈（0x204F9-0x2056F，每格只等 `delay(per_frame_delay)`）與淡出的迴圈（0x1F503-0x1F521，共 64 階，每階由 `fd2_set_vga_palette_range` 逐色寫 VGA DAC，再等 `delay(2)`）。動畫檔的讀取要做檔案 I/O，所以以 `dat` 把 ANI.DAT 的那一段動畫放進測試緩衝區 0 當成畫格資料緩衝區：函式從緩衝區 +0xA5 讀畫格數（0x204EA），迴圈因此跑真實的格數（第 1 段 51 格、第 0 段 96 格、第 4 段 12 格）。每格的檔頭讀進堆疊、資料讀進緩衝區都由 `fread` 完成（不執行），解碼也不執行（見下），所以每格計到的是本函式自己的指令；解碼器的計數由 [`ani_decode.md`](ani_decode.md) 以同一個 ANI.DAT 逐格比對。`fd2_set_vga_palette_range`、`memset` 與淡出的迴圈照常執行並計入（`out` 不做事）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | 反覆以 INT 21h 讀 DOS 時間來忙等（0x3DCFD） |
| `malloc` | 回傳測試緩衝區 0 | 0x20460、0x20473 配置調色盤緩衝區與畫格資料緩衝區；回傳放著動畫資料的緩衝區，`fread` 不執行時它就是「已經讀進來」的內容。兩次配置得到同一塊沒有影響：調色盤緩衝區只交給不執行的解碼器與 `free` |
| `free` | 無 | 與上一列成對；0x205A1 另外釋放音效庫 |
| `fopen`（回傳 1）、`fseek`、`fread`、`fclose` | 無 | 檔案 I/O（INT 21h）。函式不檢查 `fopen` 的回傳值（0x204A1-0x204A6），1 只是不為 0 的 FILE 指標；`fread` 的回傳值不被使用 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（FDOTHER.DAT 第 0x63 筆：標題動畫的調色盤） | 0x2044F 載入音效庫、0x1F852 載入調色盤，都是檔案 I/O；回傳載入好的資源位址。調色盤編號是 0 時也回傳這一塊。音效庫只交給不執行的 `fd2_play_sfx_with_handle` 與 `free`，本函式只看它是否為 0（0x20586） |
| `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` | 無 | ANI 解碼器（手寫組語函式與它的設定函式），計數由 `ani_decode.md` 負責。在這份規格中它沒有真實的輸入：`fread` 不執行，區塊數是堆疊上的殘值，緩衝區開頭是動畫檔頭的文字，照常執行時分派（0x36CBC）會讀到分派表之外而跳離正常的程式。它只寫畫面與調色盤緩衝區，不影響本函式的路徑 |
| `fd2_check_keyboard_buffer_nonempty` | 回傳 0 | 0x20568 呼叫、0x2056D 判斷：沒有按鍵，動畫播到最後一格 |
| `fd2_clear_keyboard_buffer`、`fd2_play_sfx_with_handle` | 無 | 清空 BIOS 鍵盤緩衝區、把音效交給 AIL 音效程式庫；沒有使用回傳值，不影響路徑 |

套用的共用結尾紀錄：`fd2_play_ani_file_animation_sequence`（0x205AF 的 `JMP 0x19518`）與 `fd2_load_and_fade_in_cinematic_image`（原版在 0x1F882 直接接上 `fd2_play_palette_fade_to_black`，重建版以一條 `JMP` 進入它）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_ani_file_animation_sequence(anim_idx, per_frame_delay, skip_on_key)` | 三個參數的值 | 動畫編號決定是否載入音效庫與第 0 格的音效（0x2043F、0x2053B），第 3 個參數決定是否查鍵盤（0x20561）；第 2 個參數只傳給 `delay`，不影響路徑。畫格數由緩衝區中的動畫決定，每次換動畫之前由 `dat` 放入，與動畫編號一致 |
| `fd2_load_and_fade_in_cinematic_image(anim_idx, per_frame_delay, palette_idx)` | 動畫編號、調色盤編號 | 動畫編號決定畫格數；調色盤編號等於 −1 時才略過清畫面與載入（0x1F828），其餘值走同一條路 |
| `fd2_play_palette_fade_to_black()` | 第幾個驅動呼叫 | 沒有參數；每個顏色分量減到負數時多執行歸零的指令（前兩個分量各一條，0x11D97、0x11DBF；第三個兩條，0x11DEB、0x11DED），所以路徑取決於目前的調色盤，以驅動呼叫的序號區分。這裡的三次淡出（後三個驅動呼叫各一次）用的都是測試緩衝區 1 的調色盤 |

沒有走到的路徑有兩條：按鍵提早結束動畫（0x2056F 不跳躍），以及調色盤編號 −1（0x1F82D 跳躍）。後者在遊戲中也不會發生：這個函式的三個呼叫（0x1FAE8、0x1FB49、0x1FB6C）傳入的調色盤編號只有 0 與 0x63。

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

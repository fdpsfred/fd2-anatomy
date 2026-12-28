# tests/timing/cinematic_playback.md

判斷者：agent
commit：925cbca26

## L3-3 1:3b88e2f4bde2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命計時快照直接呼叫三個函式 | repo tools/timing/spec.md；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：全部執行到返回 | 保留 |  |

## L5-7 3:abdda04d2970

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_play_ani_file_animation_sequence` 的兩組引數與遊戲的呼叫相同 | ghidra 0x1FD0E-0x1FD14 fd2_title_attract_and_main_menu；ghidra 0x243FE-0x24404 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/anispell.c:45-103 fd2_play_ani_file_animation_sequence；src src/anim/aniend.c:241,413 | 修改 | 原寫引數取自 src 的檔案；改成原版的呼叫位址，說法相同 |
| `fd2_load_and_fade_in_cinematic_image` 清畫面、載入調色盤並以原本的亮度套用、播放動畫、淡出 | ghidra 0x1F828-0x1F87F fd2_load_and_fade_in_cinematic_image；ghidra 0x11D8D-0x11D99 fd2_set_vga_palette_range；src src/rsrc/rsrc.c:622-635 fd2_load_and_fade_in_cinematic_image | 修改 | 原寫「把調色盤設成全黑」，是錯的：第 3 個參數是要減去的亮度，這裡傳 0，調色盤以原值套用；清成黑色的是畫面。也補上清畫面 |
| `(4, 0x5A, 0x63)` 與遊戲相同，`(4, 0x5A, 0)` 不是；調色盤 0 配第 0、5、7 段 | ghidra 0x1FB43-0x1FB57, 0x1FB74-0x1FB7A fd2_title_attract_and_main_menu；ghidra 0x1FAE2-0x1FAE8 fd2_title_attract_and_main_menu | 修改 | 新增；原來沒有說明第二組引數不是遊戲的組合 |
| `fd2_play_palette_fade_to_black` 呼叫一次 | ghidra 0x1F882 fd2_play_palette_fade_to_black；src src/gfx/palette.c:550-558 fd2_play_palette_fade_to_black | 保留 |  |

## L9-9 1:1fc029226788

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格迴圈每格只等 `delay(per_frame_delay)` | ghidra 0x204F9-0x2056F fd2_play_ani_file_animation_sequence | 修改 | 原寫迴圈是 0x204FF-0x20566；漏了開頭的清鍵盤緩衝區（0x204F9）與結尾查鍵盤的部分（到 0x2056F） |
| 淡出的迴圈共 64 階，每階逐色寫 VGA DAC 再等 `delay(2)` | ghidra 0x1F503-0x1F521；ghidra 0x11D6A-0x11DED fd2_set_vga_palette_range；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：淡出一次呼叫 `delay` 64 次 | 修改 | 補上位址與階數，並寫明寫 DAC 的是 `fd2_set_vga_palette_range` |
| 以 `dat` 放入動畫，從緩衝區 +0xA5 讀畫格數 | ghidra 0x204EA fd2_play_ani_file_animation_sequence；repo tools/timing/spec.md | 保留 |  |
| 第 1、0、4 段各 51、96、12 格 | data ANI.DAT[1]+0xa5；data ANI.DAT[0]+0xa5；data ANI.DAT[4]+0xa5；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：解碼函式各被呼叫 51、96、12 次 | 保留 |  |
| 檔頭讀進堆疊、資料讀進緩衝區，都由 `fread` 完成 | ghidra 0x20508-0x20524 fd2_play_ani_file_animation_sequence | 保留 |  |
| 解碼器的計數由 `ani_decode.md` 逐格比對 | repo tests/timing/ani_decode.md | 保留 |  |
| `fd2_set_vga_palette_range`、`memset` 與淡出的迴圈照常執行，`out` 不做事 | repo tools/timing/spec.md；repo tests/timing/cinematic_playback.md；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：三者都有執行 | 保留 |  |

## L11-20 10:197926827249

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 反覆以 INT 21h 讀 DOS 時間忙等 | ghidra 0x3DCCD-0x3DD07 | 保留 |  |
| 兩次 `malloc` 配置的內容，調色盤緩衝區只交給解碼器與 `free` | ghidra 0x2045B-0x2048A, 0x20571-0x20575 fd2_play_ani_file_animation_sequence | 修改 | 原寫 0x2045B、0x2046E，那是推入大小的指令；呼叫 `malloc` 的是 0x20460、0x20473。並補上緩衝區也交給 `free` |
| `free` 與配置成對，另外釋放音效庫 | ghidra 0x20571-0x205A6 fd2_play_ani_file_animation_sequence | 修改 | 補上 0x205A1 釋放音效庫 |
| 不檢查 `fopen` 的回傳值，`fread` 的回傳值不被使用 | ghidra 0x2049C-0x204A6, 0x204C4-0x204CE, 0x204E2-0x204EA, 0x20512-0x20533 fd2_play_ani_file_animation_sequence | 保留 |  |
| 兩處載入資源的位址，回傳的內容是 FDOTHER.DAT 第 0x63 筆調色盤 | ghidra 0x20446-0x20457 fd2_play_ani_file_animation_sequence；ghidra 0x1F843-0x1F85A fd2_load_and_fade_in_cinematic_image；data FDOTHER.DAT[0x63]；src src/include/rsrc.h:118 | 修改 | 原寫 0x20452，它落在 `CALL` 指令中間；改成指令的開頭 0x2044F，並補上載入調色盤的 0x1F852 |
| 調色盤編號 0 也得到同一塊；音效庫只看是否為 0 | ghidra 0x20586-0x205A1 fd2_play_ani_file_animation_sequence；repo tools/timing/timing.py:816-884 | 修改 | 新增 |
| 解碼器沒有真實的輸入，照常執行會跳離正常的程式 | ghidra 0x36CA4-0x36CC6 fd2_ani_decoder_decode_frame_bytes；data ANI.DAT[1]；run 自寫模擬腳本讓兩個解碼函式照常執行：第一格的區塊數是殘值 0xFFFF、第一個區塊編號是 0x41（文字 A），原版從 0x36CBC 跳到程式碼之外，重建版跳進不相干的函式後停在無效的記憶體存取 | 修改 | 原寫「沒有內容的資料」與「跑到程式碼之外」；緩衝區其實有檔頭的文字，重建版則是跳進別的函式 |
| 解碼器只寫畫面與調色盤緩衝區，不影響路徑 | ghidra 0x36C7D-0x36C9D fd2_ani_decoder_set_target_buffer；ghidra 0x36B01-0x36B0E fd2_ani_decoder_chunk_palette_load_literal；ghidra 0x36AE7-0x36C7C；ghidra 0x2047F-0x2048A, 0x2052C-0x2053B fd2_play_ani_file_animation_sequence | 修改 | 原寫「調色盤」，寫明是傳進去的調色盤緩衝區 |
| `fd2_check_keyboard_buffer_nonempty` 回傳 0 時動畫播到最後一格 | ghidra 0x20561-0x2056F fd2_play_ani_file_animation_sequence；ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty | 修改 | 原寫 0x20566，那是略過查鍵盤的跳躍；呼叫在 0x20568 |
| 清鍵盤緩衝區（BIOS 資料區）與播音效（進入 AIL 音效程式庫）不影響路徑 | ghidra 0x2043A, 0x204F9, 0x2054D-0x20552, 0x20595-0x2059A fd2_play_ani_file_animation_sequence；ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；ghidra 0x25AA4-0x25B44 fd2_play_sfx_with_handle | 修改 | 理由改寫成函式做什麼、沒有使用回傳值 |

## L22-22 1:d7dac2c49f6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x205AF 的 `JMP 0x19518` | ghidra 0x205AF fd2_play_ani_file_animation_sequence；ghidra 0x19518-0x19522；repo tests/timing/shared_epilogue.tsv | 保留 |  |
| 原版直接接上淡出，重建版以一條 `JMP` 進入 | ghidra 0x1F87A-0x1F87F fd2_load_and_fade_in_cinematic_image；repo tests/timing/shared_epilogue.tsv；run 以 `tools/timing/timing.py` 的 epilogue_marks 核對兩邊的快照：重建版正好有一條這樣的 `JMP` | 保留 |  |

## L24-28 5:da2672de8d14

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 動畫編號與第 3 個參數決定的分支 | ghidra 0x2043F, 0x2053B, 0x20561 fd2_play_ani_file_animation_sequence | 保留 |  |
| 第 2 個參數只傳給 `delay` | ghidra 0x20555-0x20559 fd2_play_ani_file_animation_sequence | 修改 | 新增；原來沒有說明它不影響路徑 |
| 畫格數與動畫編號一致 | repo tests/timing/cinematic_playback.md；ghidra 0x204EA-0x20506 fd2_play_ani_file_animation_sequence | 修改 | 原寫「每個驅動呼叫前由 `dat` 放入」；最後兩個驅動呼叫之前沒有 `dat`，改成「每次換動畫之前」 |
| 動畫編號決定畫格數，調色盤編號 −1 才略過清畫面與載入 | ghidra 0x1F828-0x1F82D, 0x1F876-0x1F87A fd2_load_and_fade_in_cinematic_image | 修改 | 補上動畫編號的理由與位址 |
| 淡出的路徑取決於調色盤，以驅動呼叫的序號區分；三次用的都是測試緩衝區 1 | ghidra 0x11D91-0x11D99, 0x11DB9-0x11DC1, 0x11DE1-0x11DED fd2_set_vga_palette_range；repo tools/timing/CallCount.java:253-278；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：調色盤指標在第一次載入後一直是測試緩衝區 1 | 修改 | 原寫「前一個驅動呼叫留下的調色盤不同時以序號區分」；這份規格中的調色盤都相同，並補上為什麼路徑取決於調色盤 |

## L30-30 1:e6e3c09367c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 按鍵提早結束與調色盤編號 −1 沒有走到 | ghidra 0x2056F fd2_play_ani_file_animation_sequence；ghidra 0x1F82D fd2_load_and_fade_in_cinematic_image；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：每次動畫都播完全部的格數 | 修改 | 新增；規格要寫明沒有走到的路徑 |
| 遊戲傳入的調色盤編號只有 0 與 0x63 | ghidra 0x1FB43-0x1FB49, 0x1FB51-0x1FB57, 0x1FB66-0x1FB6C, 0x1FB74-0x1FB7A, 0x1FB89-0x1FB8F fd2_title_attract_and_main_menu；ghidra 0x1FAE2-0x1FAE8 fd2_title_attract_and_main_menu | 修改 | 新增 |

## L32-61 30:df44d9b8acb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、資源與五個驅動呼叫 | repo tools/timing/spec.md；data FDOTHER.DAT[0x63]；data ANI.DAT[0]；data ANI.DAT[1]；data ANI.DAT[4]；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：全部執行到返回 | 保留 |  |
| `marker`、`stub`、`track`、`epilogue` 各行與正文相符 | repo tools/timing/spec.md；repo tools/timing/timing.py:816-884；run 自寫模擬腳本以 Unicorn 從 CH02 待命快照照規格執行五個驅動呼叫，原版與重建版：每個不執行的函式都有被呼叫 | 保留 |  |

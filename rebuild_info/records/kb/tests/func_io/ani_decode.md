# tests/func_io/ani_decode.md

判斷者：agent
commit：c1b6b0e0b

## L3-3 1:bcf7038bbf56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播放函式逐格讀 `ANI.DAT`，會執行到 DOS 的 `INT 21h`，無法在模擬器中執行 | ghidra 0x20512, 0x20524 fd2_play_ani_file_animation_sequence；ghidra 0x3713A fread；ghidra 0x3D9A0-0x3D9A2 __qread；repo tools/func_io/FuncIo.java:18-21 | 修改 | 原寫「每格以 DOS 讀檔」；`fread` 有緩衝，不是每一格都真的呼叫 DOS，改成說明會執行到 `INT 21h`（工具遇到 `INT` 就停） |
| 流程是先設定目標（64000、畫面、調色盤），再逐格以解碼區塊數與原始資料呼叫解碼 | ghidra 0x2047F-0x2048A, 0x2051A-0x20533 fd2_play_ani_file_animation_sequence；src src/anim/anispell.c:64-82 fd2_play_ani_file_animation_sequence；repo tools/func_io/func_io.py:372-378；repo tools/timing/timing.py:424-443 | 保留 | |
| 遊戲中畫面是 VGA 記憶體 0xA0000，這裡換成清零的緩衝區 | ghidra 0x20480 fd2_play_ani_file_animation_sequence；repo tools/func_io/spec.md:35,45 | 保留 | |
| 同一案例逐格累積，每次呼叫後比對三個緩衝區的雜湊，呼叫序號最小的差異就是第一個出錯的畫格；報告依字串排序 | repo tools/func_io/FuncIo.java:330；repo tools/func_io/func_io.py:624-642,716-717；repo tools/func_io/spec.md:44 | 修改 | 原寫「差異會落在第一個不同的畫格」；因為逐格累積，之後的畫格也可能跟著不同，改成看呼叫序號最小的那一個，並說明序號與畫格的對應 |

## L5-8 4:bbd14cab6b45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| buf0 是 `empty`，讀到從來沒有寫入過的 byte 就失敗；較長的前一格留下的 byte 算已寫入 | repo tools/func_io/FuncIo.java:72-109；repo tools/func_io/func_io.py:374-377 | 修改 | 原寫「讀到這些以外的 byte 就失敗」；工具以整個案例累積已寫入的位址，讀到前面畫格留下的部分不會失敗，補上這個限制 |
| buf1 是調色盤、buf2 是畫面，兩者是清零的輸入 | ghidra 0x36C8A-0x36C95 fd2_ani_decoder_set_target_buffer；repo tests/func_io/ani_decode.md:28-30 | 保留 | |
| 設定目標的函式把三個參數寫進三個遊戲全域，寫入也會比對 | ghidra 0x36C80-0x36C95 fd2_ani_decoder_set_target_buffer；repo tools/func_io/func_io.py:443-479 | 修改 | 原寫「解碼器把目標寫進」並以簡寫列出名稱；寫入的是 `fd2_ani_decoder_set_target_buffer`，名稱改成全名 |
| 分派函式經 10 個函式指標的表呼叫處理函式；表項宣告為指標，以函式名稱比對 | ghidra 0x36CB2-0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x5276A data_fd2_animation_ani_decoder_frame_dispatch_table；repo tools/timing/timing.py:509-520；src src/table/anitab.c:76-87 data_fd2_animation_ani_decoder_frame_dispatch_table | 保留 | |
| C 版以 `g_ani_cursor` 代替 ESI 的串流游標，歸為「其他」不比對 | src src/anim/anidec.c:39-42 g_ani_cursor；ghidra 0x36CAF-0x36CB2 fd2_ani_decoder_decode_frame_bytes；repo tools/func_io/func_io.py:443-470 | 保留 | |

## L10-10 1:869e267bfd65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 段動畫共 289 格 | data ANI.DAT+0x6-0x2D；run 自寫腳本依 0x204A8-0x20533 的讀法解 `ANI.DAT`：各段 96、51、26、28、12、35、12、17、12 格，合計 289，每段都正好結束在下一段的起點 | 保留 | |
| 0 號在第 21 章隱藏關開啟的過場播放 | ghidra 0x243FD-0x24404 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/aniend.c:413 fd2_play_chapter_21_hidden_stage_unlock_cinematic | 修改 | 原寫「0～3 號由結局與片頭流程播放」；0 號不在結局播放，而是在第 21 章的過場與片頭捲動中 |
| 1、3 號在片頭播放，2 號在結局播放 | ghidra 0x1F9AC-0x1F9B2, 0x1FD0E-0x1FD14 fd2_title_attract_and_main_menu；ghidra 0x2BDC8-0x2BDCE fd2_play_game_ending_cinematic | 保留 | |
| 0、4～8 號是片頭捲動中的插播，經 `fd2_load_and_fade_in_cinematic_image` 播放 | ghidra 0x1FAE2-0x1FAE8, 0x1FB43-0x1FB57, 0x1FB66-0x1FB7A, 0x1FB89-0x1FB8F fd2_title_attract_and_main_menu；ghidra 0x1F870-0x1F87A fd2_load_and_fade_in_cinematic_image；src src/rsrc/rsrc.c:622-636 fd2_load_and_fade_in_cinematic_image | 修改 | 原寫「其餘由 `src/rsrc/rsrc.c` 依編號播放」；改成寫出函式名與播放的場合，並補上 0 號也經這裡播放 |

## L12-17 5:d1fffa687a6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 區塊數是 0 的有 47 格，什麼都不解 | ghidra 0x36CA4-0x36CA9 fd2_ani_decoder_decode_frame_bytes；run 自寫腳本統計 289 格的區塊數：47 格是 0 | 修改 | 新增：規格要寫明案例涵蓋的路徑，原來沒有寫 |
| 用到 6 個區塊處理函式；RLE 的單一 byte 與連續段都有，三種長度的奇數與偶數都有；原版先寫 word 再補一個 byte | ghidra 0x36BE0-0x36C10 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36C41-0x36C4E fd2_ani_decoder_chunk_sparse_set_run_byte；ghidra 0x36C6B-0x36C75 fd2_ani_decoder_chunk_sparse_copy_literal；run 自寫腳本逐區塊解碼：型別 1 有 9 個、4 有 1 個、6 有 63 個、7 有 155 個、8 有 162 個、9 有 176 個，長度的奇偶都出現 | 修改 | 新增：原來只寫 4 個沒有用到，沒有寫用到的函式走過哪些路徑 |
| 其餘 4 個沒有任何一格用到，遊戲中不會執行 | ghidra 0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x20533 fd2_play_ani_file_animation_sequence；ghidra 0x5276A, 0x52772, 0x52776, 0x5277E；run 自寫腳本逐區塊解碼：型別 0、2、3、5 都是 0 個 | 保留 | |
| 引用鏈見計數規格 | repo tests/timing/ani_decode.md | 改成連結 | 原來只寫檔案路徑，改成 Markdown 連結；那一段寫明處理函式、分派表與解碼器各自唯一的引用 |
| 沒有長度 0 的連續段、筆數或長度是 0 的 sparse 區塊、超過 64000 bytes 的 RLE、寫到畫面之外的紀錄 | run 自寫腳本逐區塊解碼並檢查長度、筆數、解出的總數與目的位移：四種情形都是 0 次，每格的區塊也正好用完原始資料 | 修改 | 新增：寫明真實資料沒有走到的情形 |

## L19-19 1:51db10825ead

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式都沒有回傳值，`returns` 寫 `void` | src src/include/anim.h:535,540；ghidra 0x2048F-0x204A1, 0x20538-0x2055E fd2_play_ani_file_animation_sequence；repo tools/func_io/spec.md:16 | 保留 | |

## L21-80 60:8811f49423c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章的顯示移動範圍快照、兩個函式不比回傳值、分派表 10 個指標欄位；9 個案例各宣告三個緩衝區、設定一次目標，再逐格解自己編號的動畫 | repo tools/func_io/func_io.py:121-255；run 自寫腳本把規格區塊與依 0～8 號產生的預期內容逐字比對，相同 | 保留 | |

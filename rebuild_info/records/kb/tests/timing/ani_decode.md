# tests/timing/ani_decode.md

判斷者：agent
commit：3a6760625

## L3-3 1:655a0babb5fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播放函式每格以 `fread` 讀檔，模擬器遇到 `INT` 就停，所以直接驅動解碼 | ghidra 0x20508-0x20529 fd2_play_ani_file_animation_sequence；src src/anim/anispell.c:77-91 fd2_play_ani_file_animation_sequence；repo tools/timing/spec.md | 保留 | 「以 DOS 讀檔」寫明是 `fread` 執行到 `INT 21h` |
| 每段先設定目標（64000、0xA0000、調色盤），再逐格以區塊數與資料位址呼叫解碼 | ghidra 0x2047F-0x2048A, 0x2052C-0x20533 fd2_play_ani_file_animation_sequence；repo tools/timing/timing.py:424-443；repo tools/timing/timing.py:875-884 | 保留 | |
| 畫面與調色盤留在記憶體中，下一格畫在上一格的結果上 | repo tools/timing/CallCount.java:221-236；ghidra 0x36C15 fd2_ani_decoder_chunk_sparse_set_byte | 保留 | |

## L5-5 1:2f90bbf092c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 段動畫共 289 格，全部解碼 | data ANI.DAT+0x6-0x2531AA；run 自寫腳本依播放函式的讀法逐格解析：96、51、26、28、12、35、12、17、12 格，共 289 格，每格的區塊都剛好用完該格的資料 | 保留 | 格數從後文移到這裡 |
| 各段在遊戲中的哪裡播放 | repo tests/func_io/ani_decode.md；ghidra 0x1F9AC-0x1F9B2, 0x1FD0E-0x1FD14, 0x1FAE2-0x1FAE8, 0x1FB43-0x1FB8F fd2_title_attract_and_main_menu；ghidra 0x1F87A fd2_load_and_fade_in_cinematic_image；ghidra 0x243FE-0x24404 fd2_play_chapter_21_hidden_stage_unlock_cinematic；ghidra 0x2BDC8-0x2BDCE fd2_play_game_ending_cinematic | 改成連結 | 原寫「0～3 號由結局與片頭流程播放，其餘由 `src/rsrc/rsrc.c` 依編號播放」，不正確：0 號在第 21 章隱藏關開啟的過場與片頭捲動中播放，4～8 號的編號由片頭流程指定，`rsrc.c` 的函式只是轉手。正確的內容 func_io 的規格已經有 |
| 解碼不讀快照中的遊戲狀態，只用一張快照 | ghidra 0x36C9E-0x36CCE fd2_ani_decoder_decode_frame_bytes；ghidra 0x36B01-0x36B0E fd2_ani_decoder_chunk_palette_load_literal；ghidra 0x36B8A-0x36BB1 fd2_ani_decoder_chunk_pixels_fill_byte；ghidra 0x36BCE-0x36C12 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36C13-0x36C2B fd2_ani_decoder_chunk_sparse_set_byte；ghidra 0x36C2C-0x36C55 fd2_ani_decoder_chunk_sparse_set_run_byte；ghidra 0x36C56-0x36C7C fd2_ani_decoder_chunk_sparse_copy_literal | 保留 | 補上實際讀的是哪些資料 |

## L7-11 4:0165c480ea13

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定目標的函式是 11 條直線指令，三個參數只存進全域，共呼叫 9 次 | ghidra 0x36C7D-0x36C9D fd2_ani_decoder_set_target_buffer | 保留 | |
| 分派函式以驅動呼叫的序號與區塊數為指紋 | ghidra 0x36CA4-0x36CC6 fd2_ani_decoder_decode_frame_bytes；repo tools/timing/spec.md | 修改 | 原寫序號是「第幾格」；驅動呼叫的序號也算進 9 次設定目標的呼叫，不等於格數，改成「一格是一次驅動呼叫」 |
| 區塊處理函式沒有參數、游標在 ESI，以驅動呼叫的序號加第幾次呼叫為指紋 | ghidra 0x36CAF-0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x36C13 fd2_ani_decoder_chunk_sparse_set_byte；repo tools/timing/spec.md | 保留 | |

## L13-13 1:1e2d97a6417d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 真實資料走到與沒走到的路徑 | data ANI.DAT+0x6-0x2531AA；ghidra 0x36CA4-0x36CA9 fd2_ani_decoder_decode_frame_bytes；ghidra 0x36BEF-0x36C10 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36C47-0x36C53 fd2_ani_decoder_chunk_sparse_set_run_byte；ghidra 0x36C6E-0x36C7A fd2_ani_decoder_chunk_sparse_copy_literal；run 自寫腳本統計 289 格：區塊數 0 有 47 格，連續段與兩個 sparse 函式的長度奇偶都有，沒有 0，三個 sparse 函式的筆數有 1 與大於 1，沒有 0 | 修改 | 新增：原文沒有寫涵蓋哪些路徑，`tests/timing/_index.md` 要求寫明 |

## L15-15 1:c24273fde596

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 追蹤 6 個區塊處理函式，另外 4 個不會執行 | data ANI.DAT+0x6-0x2531AA；run 自寫腳本統計區塊類型：1 有 9 個、4 有 1 個、6 有 63 個、7 有 155 個、8 有 162 個、9 有 176 個，沒有 0、2、3、5 | 保留 | 4 個函式改寫完整名稱 |

## L17-21 4:971f99957ac8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個區塊處理函式只被自己的表項引用，表只被 0x36CBC 的指令引用；fixup 也只有這些 | ghidra 0x5276A-0x52791 data_fd2_animation_ani_decoder_frame_dispatch_table；ghidra 0x36CBC fd2_ani_decoder_decode_frame_bytes；run 查 10 個入口與這張表的交叉參考，各只有一筆，並以自寫腳本列出 FD2.LE 中指向這 11 個函式與這張表的全部 fixup：10 個表項各一筆，加上 0x36CBE 一筆 | 保留 | |
| 解碼函式唯一的呼叫者是播放函式，只開 `ANI.DAT` | ghidra 0x20492-0x2049C, 0x20533 fd2_play_ani_file_animation_sequence；ghidra 0x501C4-0x501CE | 保留 | 補上呼叫與開檔的位址 |
| 289 格都不含類型 0、2、3、5 的區塊 | data ANI.DAT+0x6-0x2531AA；ghidra 0x5276A-0x52791 data_fd2_animation_ani_decoder_frame_dispatch_table；run 自寫腳本解析全部 289 格，沒有這 4 種類型 | 修改 | 原寫「追蹤它們時兩邊呼叫次數都是 0」，規格並沒有追蹤這 4 個函式，照現在的規格看不到這個結果；改寫成直接從遊戲檔得到的事實 |
| 這 4 個函式不影響可觀察的時序，分派函式的計數包含該格執行的全部區塊 | ghidra 0x36CB2-0x36CC6 fd2_ani_decoder_decode_frame_bytes；repo tools/timing/CallCount.java:251-257 | 保留 | |

## L23-23 1:962e72a161c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版兩段逐 byte 相同 | ghidra 0x36BE0-0x36C12 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36B1E-0x36B50 fd2_ani_decoder_chunk_palette_load_rle；run 自寫腳本比對這兩段 51 bytes，相同 | 保留 | |
| 重建版換成一條 `JMP`，每次呼叫執行一次 | repo tests/asm_align/flow_exceptions.tsv；src src/anim/anidec.c:695-730；run 反組譯目前建置的 FD2.EXE：4 條指令之後是 `jmp fd2_ani_decoder_chunk_palette_load_rle+f`，之後的迴圈與 `RET` 都在目標函式內 | 保留 | |
| 跳過去之後執行的指令與原版逐條相同 | ghidra 0x36B1E-0x36B50 fd2_ani_decoder_chunk_palette_load_rle；run 自寫腳本反組譯兩邊，29 條指令的文字全部相同，5 條暫存器對暫存器的指令只有編碼不同 | 保留 | |

## L25-55 31:d9977c335c5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：一張 CH01 待命快照、9 組設定目標加整段動畫、8 個 `track` 的指紋、`tailmerge` 與步數上限，都與正文和語法相同 | repo tools/timing/spec.md；data ANI.DAT+0x6-0x2531AA；repo tests/asm_align/flow_exceptions.tsv | 保留 | |

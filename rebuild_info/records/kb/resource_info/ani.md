# resource_info/ani.md

判斷者：agent
commit：647bd3fbc

## L1-4 3:ced7e1fe03c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用於片頭、標題、第 21 章隱藏關解鎖與結局的全螢幕動畫 | ghidra 0x1F9B2, 0x1FD14 fd2_title_attract_and_main_menu；ghidra 0x24404 fd2_play_chapter_21_hidden_stage_unlock_cinematic；ghidra 0x2BDC8-0x2BDCE fd2_play_game_ending_cinematic | 修改 | 原來只寫「cinematic 用的多 frame 串流動畫」，沒說在哪裡播放 |
| 檔案大小 2,437,547 bytes，9 段，編號 0–8 | data ANI.DAT+0x6-0x2D；run 讀位移表：10 個位移，最後一個 0x2531AB 等於檔案大小 | 保留 | |

## L8-18 10:6e8d91f43a61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL archive | data ANI.DAT+0x0-0x2D；repo resource_info/overview.md | 保留 | |
| 檔頭 0xAD bytes，後面是 frame_count 個畫格 | ghidra 0x204D9-0x20506 fd2_play_ani_file_animation_sequence；run 依此格式逐格解完 9 段，每段都剛好用完全部 bytes | 保留 | |
| 畫格檔頭 8 bytes：data_size、chunk_count、4 個沒有用到的 0 | ghidra 0x20508-0x20533 fd2_play_ani_file_animation_sequence；run 解全部畫格，+4 的 4 bytes 都是 0，每格的 chunk 都剛好用完 data_size bytes | 保留 | |

## L22-33 11:adbfa9223731

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| struct 是 ani_stream_header，程式只使用 frame_count | src src/include/anim.h:354-369；ghidra 0x204DA-0x204F1 fd2_play_ani_file_animation_sequence | 保留 | |
| 9 段的檔頭只有 frame_count 不同 | run 逐 byte 比對 9 段的檔頭，只有 +0xA5 不同 | 修改 | 原來只逐欄寫「9 entry 皆同」；整個檔頭都比對過，改成一句 |
| 工具名稱文字以 0x1A 結尾；標題 .Empty Title. 前後補空白、以 0 結尾 | data ANI.DAT[0]+0x0-0xA1 | 修改 | 原來沒有寫標題欄的位置；補上 +0x51 |
| +0xA2 是 41 01 00，意義不明 | data ANI.DAT[0]+0xA2-0xA4 | 修改 | 原來寫 u16 0x0141「AFM 格式常數」，沒有依據說是格式常數，也漏了 +0xA4 |
| +0xA5 是 frame_count，有號 16 位元 | ghidra 0x204EA, 0x204FF fd2_play_ani_file_animation_sequence；src src/include/anim.h:362 | 修改 | 原來寫 u16；程式以 MOVSX 讀成有號數 |
| +0xA7、+0xA9 是 320、200 | data ANI.DAT[0]+0xA7-0xAA；infer 數值等於畫面寬高，程式沒有讀取這兩欄 | 修改 | 原來直接當成事實，改標明是推論 |
| +0xAB 是 u16 64000 | data ANI.DAT[0]+0xAB-0xAC；infer 等於 320 × 200，程式沒有讀取這一欄 | 修改 | 原來寫 +0xAC 有一個 u8 0xFA「格式常數」；其實是 +0xAB 起的 u16 0xFA00，也就是 64000 |

## L37-52 15:cee27f282623

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 chunk 以類型 byte 開頭，查表呼叫處理函式，不檢查類型 | ghidra 0x36CB2-0x36CC6 fd2_ani_decoder_decode_frame_bytes；ghidra 0x5276A data_fd2_animation_ani_decoder_frame_dispatch_table；src src/table/anitab.c:76-87 data_fd2_animation_ani_decoder_frame_dispatch_table | 修改 | 原來只說畫格內容是「RLE-delta encoded bitmap」，沒有寫 chunk 格式；補上 |
| 類型 0 | ghidra 0x36AE7-0x36B00 fd2_ani_decoder_chunk_palette_fill_byte | 修改 | 原來沒有寫各類型的格式；補上 |
| 類型 1 | ghidra 0x36B01-0x36B0E fd2_ani_decoder_chunk_palette_load_literal | 修改 | 同上 |
| 類型 2 | ghidra 0x36B0F-0x36B50 fd2_ani_decoder_chunk_palette_load_rle | 修改 | 同上 |
| 類型 3 | ghidra 0x36B51-0x36B89 fd2_ani_decoder_chunk_palette_load_run_pairs | 修改 | 同上 |
| 類型 4 | ghidra 0x36B8A-0x36BB1 fd2_ani_decoder_chunk_pixels_fill_byte；ghidra 0x20485 fd2_play_ani_file_animation_sequence | 修改 | 同上 |
| 類型 5 | ghidra 0x36BB2-0x36BCD fd2_ani_decoder_chunk_pixels_copy_literal | 修改 | 同上 |
| 類型 6 | ghidra 0x36BCE-0x36C12 fd2_ani_decoder_chunk_pixels_decode_rle | 修改 | 同上 |
| 類型 7 | ghidra 0x36C13-0x36C2B fd2_ani_decoder_chunk_sparse_set_byte | 修改 | 同上 |
| 類型 8 | ghidra 0x36C2C-0x36C55 fd2_ani_decoder_chunk_sparse_set_run_byte | 修改 | 同上 |
| 類型 9 | ghidra 0x36C56-0x36C7C fd2_ani_decoder_chunk_sparse_copy_literal | 修改 | 同上 |
| 9 段動畫沒有用到的四種類型見 C008 | repo cut_content/code.md；run 用 python 依各類型的格式走完 9 段共 289 格，區塊數是類型 1 有 9、4 有 1、6 有 63、7 有 155、8 有 162、9 有 176，沒有 0、2、3、5 | 改成連結 | 補充；原文沒有說明哪些類型沒有用到，細節在 C008 |

## L54-61 7:9f0eef874477

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置從畫面左上角算起，類型 7–9 只改列出的像素 | ghidra 0x20480 fd2_play_ani_file_animation_sequence；ghidra 0x36C15-0x36C29 fd2_ani_decoder_chunk_sparse_set_byte；ghidra 0x36C2E-0x36C53 fd2_ani_decoder_chunk_sparse_set_run_byte；ghidra 0x36C58-0x36C7A fd2_ani_decoder_chunk_sparse_copy_literal | 修改 | 原來只說 delta；補上具體做法 |
| RLE 規則：小於 0xC0 是一個輸出 byte，否則下一個 byte 重複 b & 0x3F 次 | ghidra 0x36B27-0x36B4E fd2_ani_decoder_chunk_palette_load_rle；ghidra 0x36BE9-0x36C10 fd2_ani_decoder_chunk_pixels_decode_rle | 修改 | 原來沒有寫；補上 |
| chunk_count 0 不改變畫面，仍等待一格 | ghidra 0x36CA4-0x36CA9 fd2_ani_decoder_decode_frame_bytes；ghidra 0x20555-0x20559 fd2_play_ani_file_animation_sequence | 修改 | 原來沒有寫；檔案中 9 段都有或多或少的這種畫格（編號 8 除外） |
| 檔案只用到類型 1、4、6、7、8、9；第一格是類型 1 加類型 4 或 6 | run 解全部畫格統計：類型 1 有 9 個、4 有 1 個、6 有 63 個、7 有 155 個、8 有 162 個、9 有 176 個，9 段第一格的類型是 1、6，編號 1 是 1、4 | 修改 | 原來沒有寫；補上 |
| 動畫內的調色盤不影響顯示 | ghidra 0x52766 data_fd2_animation_ani_decoder_palette_buf；ghidra 0x2045B-0x2048A, 0x20571-0x20575 fd2_play_ani_file_animation_sequence；run 查 0x52766 的參照：一處寫入，四處都是類型 0–3 的處理函式取來當寫入目的 | 修改 | 原來沒有寫；補上，這決定了解圖時要用哪一個調色盤 |

## L65-76 9:c1ca46f64be9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一讀取 ANI.DAT 的函式，不經過 fd2_load_dat_resource，逐格讀 | ghidra 0x20492-0x2049C, 0x20508-0x20524 fd2_play_ani_file_animation_sequence；run 查檔名字串 0x501C7 的參照，只有 0x20497 | 保留 | |
| 清鍵盤、讀位移表（編號 × 4 + 6）、讀檔頭 | ghidra 0x2043A, 0x204A8-0x204E2 fd2_play_ani_file_animation_sequence；src src/anim/anispell.c:57-75 fd2_play_ani_file_animation_sequence | 修改 | 原來是一段虛擬碼，把 fread 的大小與次數引數寫反，也漏了清鍵盤；改用文字說明 |
| 直接解碼到 0xA0000，等待 per_frame_delay 毫秒 | ghidra 0x20480, 0x2052C-0x2055E fd2_play_ani_file_animation_sequence；src src/anim/anispell.c:77-91 fd2_play_ani_file_animation_sequence | 保留 | |
| skip_on_key 不是 0 時按鍵結束播放，按鍵留在緩衝區；是 0 時按鍵被清掉 | ghidra 0x204F9, 0x20561-0x2056F fd2_play_ani_file_animation_sequence；ghidra 0x1062F-0x1064C fd2_check_keyboard_buffer_nonempty | 修改 | 原來只寫 break，沒有說按鍵的去向；補上 |
| 編號 1 載入 FDOTHER.DAT[0x4E]，第一格後播放第 0 個樣本，結束時停止並釋放 | ghidra 0x2043F-0x20457, 0x2053B-0x2054D, 0x20586-0x205A1 fd2_play_ani_file_animation_sequence；data FDOTHER.DAT[78]；src src/anim/anispell.c:83-98 fd2_play_ani_file_animation_sequence | 保留 | |
| 片頭插播經由 fd2_load_and_fade_in_cinematic_image：清畫面、載入並套用調色盤、播放（不能跳過）、淡出 | ghidra 0x1F828-0x1F87F fd2_load_and_fade_in_cinematic_image；ghidra 0x1F882 fd2_play_palette_fade_to_black；src src/rsrc/rsrc.c:622-635 fd2_load_and_fade_in_cinematic_image | 修改 | 原來寫只有編號 4–8 走這個函式；片頭中的編號 0 也是 |

## L80-99 17:2bd01156a7ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 段的畫格數 | data ANI.DAT[0]+0xA5；data ANI.DAT[1]+0xA5；data ANI.DAT[2]+0xA5；data ANI.DAT[3]+0xA5；data ANI.DAT[4]+0xA5；data ANI.DAT[5]+0xA5；data ANI.DAT[6]+0xA5；data ANI.DAT[7]+0xA5；data ANI.DAT[8]+0xA5 | 保留 | |
| 每一段的內容 | run 解出 9 段的全部畫格，套用表中的調色盤，每段平均取 12 格看圖，編號 2 最後三格與編號 4、6 的中間兩格是全白 | 修改 | 原來沒有寫畫的是什麼；補上 |
| 編號 0 在第 21 章：每格 15 毫秒、不能跳過、沿用當時的調色盤，播完後畫面閃白 | ghidra 0x243FE-0x24435 fd2_play_chapter_21_hidden_stage_unlock_cinematic；ghidra 0x242C9 fd2_chapter_21_end；src src/anim/aniend.c:413-417 fd2_play_chapter_21_hidden_stage_unlock_cinematic | 修改 | 原來把動畫本身稱為「白閃過場」；閃白是播完之後由調色盤做的 |
| 編號 0 在片頭：第 0x19 列、每格 15 毫秒、調色盤 0 | ghidra 0x1FADD-0x1FAE8 fd2_title_attract_and_main_menu | 修改 | 原來沒有寫是哪一列與時間；補上 |
| 編號 1：調色盤 8、每格 15 毫秒、可跳過，在主選單出現之前 | ghidra 0x1FCCF-0x1FD14 fd2_title_attract_and_main_menu；src src/anim/aniend.c:232-248 fd2_title_attract_and_main_menu | 修改 | 原來寫「主選單面板的出現動畫」；實際畫的是標題文字飛入 |
| 編號 2：每格 100 毫秒、不能跳過，結局第一張圖淡入之後 | ghidra 0x2BDC6-0x2BDCE fd2_play_game_ending_cinematic；src src/anim/aniend.c:519-527 fd2_play_game_ending_cinematic | 保留 | |
| 編號 3：調色盤 0x63、每格 90 毫秒、可跳過，在捲動畫面之前 | ghidra 0x1F970-0x1F9B2 fd2_title_attract_and_main_menu | 修改 | 原來寫「Phase 3 中段」，讀者看不出是什麼時候 |
| 編號 4、5：第 0x14A 列；調色盤 0x63、0；每格 90、50 毫秒 | ghidra 0x1FB36-0x1FB57 fd2_title_attract_and_main_menu | 修改 | 列數正確；補上時間與調色盤 |
| 編號 6、7：第 0xD2 列；調色盤 0x63、0；每格 90、50 毫秒 | ghidra 0x1FB59-0x1FB7A fd2_title_attract_and_main_menu | 修改 | 同上 |
| 編號 8：第 0x6E 列、調色盤 0x63、每格 90 毫秒 | ghidra 0x1FB7F-0x1FB8F fd2_title_attract_and_main_menu | 修改 | 同上 |
| 從第 0x217 列往第 0 列捲，插播順序是 4、5、6、7、8、0 | ghidra 0x1FA85-0x1FA8F, 0x1FADD-0x1FB8F fd2_title_attract_and_main_menu；src src/anim/aniend.c:145-188 fd2_title_attract_and_main_menu | 修改 | 原來沒有寫；補上 |
| 結局函式播放編號 2；三個函式都在 aniend.c | src src/anim/aniend.c:60 fd2_title_attract_and_main_menu；src src/anim/aniend.c:390 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/aniend.c:484,527 fd2_play_game_ending_cinematic | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 解出的 bitmap 是 RLE-delta 格式，chunk_count 稱為 byte_count | ghidra 0x36C9E-0x36CCE fd2_ani_decoder_decode_frame_bytes | 刪除 | 原在「Entry format」；byte_count 是舊的參數名稱，內容已由 chunk 表取代 |

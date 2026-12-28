# tests/timing/render_circle_anim_row.md

判斷者：agent
commit：b48ffe808

## L3-3 1:881e60e178b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列算像素段再換色 | ghidra 0x219AD-0x21A99 fd2_render_circle_anim_row；src src/gfx/rndscene.c:1018-1060 fd2_render_circle_anim_row；ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run | 修改 | 補上位址，並說明畫的是實心圓、結束列不含 |
| 水平比例以十分之一為單位 | ghidra 0x21A72-0x21A78 fd2_render_circle_anim_row；run 讀 0x501F0 的 8 byte：double 10.0 | 修改 | 新增；表格用到這個參數，原來沒有說明意思 |

## L5-8 3:6041ae4bffb8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個呼叫者，計時快照不會呼叫到 | ghidra 0x21955 fd2_play_rising_pre_cast_effect；ghidra 0x2206F, 0x22093 fd2_render_filled_circle_band_anim；run 以 Ghidra 列出引用：fd2_render_circle_anim_row 只有這三處，往上的呼叫者都是施法、傳送、敵方使用道具與章節劇情，不在待命與顯示移動範圍的畫格中 | 修改 | 原文只提到第一個呼叫者，表格卻用到第二個 |
| 每格一次、共 10 格、格間沒有等待 | ghidra 0x21920-0x21996 fd2_play_rising_pre_cast_effect；ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；ghidra 0x11EB0-0x11EED fd2_blit_rectangle | 保留 |  |
| 另一個呼叫者每次執行呼叫兩次 | ghidra 0x2206F, 0x22093 fd2_render_filled_circle_band_anim | 修改 | 新增 |

## L10-10 1:d523ce1baa09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被呼叫的函式都執行並計入 | ghidra 0x219B2, 0x21A10, 0x21A3E, 0x21A5E, 0x21A7E fd2_render_circle_anim_row；repo tests/timing/render_circle_anim_row.md；repo tools/timing/output.md | 修改 | 原來漏了入口的 `__CHK` |

## L12-18 7:dc81aab852bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 半徑 0xF、0x69、0xAE 的由來；最小半徑是 0xF | ghidra 0x2187B-0x21883 fd2_cast_spell_0b_with_prefx；ghidra 0x21ABA-0x21AC2 fd2_cast_spell_0c_with_prefx；ghidra 0x24972-0x24978, 0x249BE-0x249C4, 0x24A0A-0x24A10 fd2_chapter_23_end；ghidra 0x1519D-0x151A2 fd2_execute_ai_item_use；ghidra 0x2198E-0x21996 fd2_play_rising_pre_cast_effect | 保留 | 敵方使用道具的一組從 0x50 遞減到 0x2C，也沒有小於 0xF |
| 0xAE 每一列都裁切左端，離圓心列 88 列以內同時裁切右端；另兩個不裁切 | ghidra 0x219D6-0x219E5, 0x21A87-0x21A99 fd2_render_circle_anim_row；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：0xAE 有 15 列只裁左端、177 列兩端都裁 | 修改 | 原寫「左右兩端同時裁切」；最上與最下的幾列其實只裁切左端 |
| 兩個角落的圓心：只裁切左端或右端，上緣或下緣由起始列、結束列截斷 | ghidra 0x218C7-0x218E6 fd2_play_rising_pre_cast_effect；src src/include/gfx.h:43-44；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：前者畫列 0～47、後者畫列 157～191 | 修改 | 原來沒有寫半徑，也沒有說哪一個由哪一列截斷 |
| 半徑 0xB 的兩列對應另一個呼叫者的兩次呼叫，起始列各是什麼 | ghidra 0x22060, 0x2206F, 0x22084, 0x22093 fd2_render_filled_circle_band_anim；ghidra 0x2237E fd2_animate_warp_teleport_char；ghidra 0x225EF fd2_animate_warp_light_rise；ghidra 0x2269A fd2_animate_warp_light_fade_out | 修改 | 補上兩次呼叫的起始列從哪裡來 |
| 半徑 1 只有一列在圓內；治療術第一格的半徑 | ghidra 0x21AF5-0x21AF9 fd2_cast_spell_0d_variant_b；ghidra 0x21F46-0x21F4C fd2_play_variant_b_slide_pre_effect；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：只畫列 90 | 修改 | 原來與半徑 0 寫在同一列，看不出它是遊戲會用的值 |
| 半徑 0 一列都不畫、起始列等於結束列時迴圈不跑 | ghidra 0x219CA, 0x21A19-0x21A35 fd2_render_circle_anim_row；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：都沒有呼叫換色函式，後者共 30 條指令 | 保留 |  |
| 半徑 0 與起始列等於結束列不是呼叫者會傳的值 | ghidra 0x2187D, 0x21ABC；ghidra 0x21AF7, 0x21BB7, 0x2213A, 0x22171；ghidra 0x2237E, 0x225EF, 0x2269A；ghidra 0x245BD, 0x252DF, 0x25838, 0x336D1, 0x33BA8, 0x33BFB, 0x33C55, 0x33CCE；ghidra 0x21ECD-0x21EDB, 0x21F44 fd2_play_variant_b_slide_pre_effect | 修改 | 新增；各呼叫者傳的起始半徑最小是 1，每格的增量除敵方使用道具外都是正數；結束列固定 0xC0，圓心列是 24 的倍數加 15、16 或 18，不會等於它 |

## L20-20 1:888564235b36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走到本函式的每一條路徑 | run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 新增；驅動要涵蓋每一條路徑，原來沒有說明 |
| `sqrt` 的負數分支不會走到 | ghidra 0x3C6FC-0x3C735 sqrt；ghidra 0x21A29-0x21A35, 0x21A46-0x21A5E fd2_render_circle_anim_row；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 10 個驅動呼叫並記錄執行過的位址與每列的像素段：0x3C703-0x3C724 沒有執行 | 修改 | 新增 |

## L22-22 1:2d936c34007e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 換色表是 FDOTHER.DAT 第 3 筆，0x6 與 0x2A 是第 0 與第 9 張 | data FDOTHER.DAT[3]+0x6；data FDOTHER.DAT[3]+0x2a；src src/life/main.c:97-100 main；ghidra 0x21920-0x2192C, 0x21993 fd2_play_rising_pre_cast_effect | 修改 | 新增；規格區塊的參數運算式原來沒有說明 |

## L24-26 3:8ca67872ffcf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列的範圍、半寬、左右裁切只取決於前六個參數 | ghidra 0x219D6, 0x21A19-0x21A35, 0x21A37-0x21A83, 0x21A8D fd2_render_circle_anim_row | 修改 | 半寬的範圍原寫從 0x21A46 開始，漏了算列距離的 0x21A37-0x21A43 |
| 換色表只轉傳，內容不影響指令數，兩邊位址不同 | ghidra 0x21A0C-0x21A10 fd2_render_circle_anim_row；ghidra 0x4DBAC-0x4DBB3 fd2_apply_palette_remap_run | 修改 | 補上內容為什麼不影響計數 |

## L28-28 1:f1a99997db4b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版以 `JGE` 直接進入別的函式的結尾，不需要紀錄 | ghidra 0x21A1D fd2_render_circle_anim_row；ghidra 0x1951B-0x19522 fd2_handle_tile_event_interaction；repo tests/timing/shared_epilogue.tsv | 修改 | 補上那個函式的名稱 |
| 重建版的同一條 `JGE` 跳到自己的結尾 | run 反組譯重建版：`JGE` 的目標是本函式末尾的 `ADD ESP,0x14`、四個 `POP` 與 `RET`；run 以 `tools/code_compare/code_compare.py` 的函式指紋確認與目前建置的 FD2.EXE 相同 | 修改 | 新增；只寫原版看不出兩邊條數為什麼相同 |

## L30-43 14:eeea54dc8abe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、10 個驅動呼叫、追蹤的函式與指紋 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 與 `write_job` 解析：10 個呼叫的參數與正文的表相同，換色表的位址是第 0 張或第 9 張 | 保留 |  |

# tests/timing/animate_warp_light_fade_out.md

判斷者：agent
commit：e5605b880

## L3-3 1:af924ca71d51

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個參數的名稱、檔案、位址 | ghidra 0x22656 fd2_animate_warp_light_fade_out；src src/spell/spellcin.c:806-808 fd2_animate_warp_light_fade_out | 保留 | |
| 10 個畫格，每格等 1 個 tick；格長取整到 tick 邊界 | ghidra 0x226D5-0x226E3 fd2_animate_warp_light_fade_out；ghidra 0x17AA9-0x17AEC fd2_wait_n_bios_ticks | 保留 | |
| 每格依序還原工作區、換色、拷到畫面 | ghidra 0x2267E-0x226D2 fd2_animate_warp_light_fade_out；ghidra 0x22046-0x2211A fd2_render_filled_circle_band_anim | 修改 | 補上 `fd2_render_filled_circle_band_anim` 也重畫單位（0x22077），並寫明先後順序 |
| 除了等待與重畫單位都照常執行並計入 | repo tests/timing/animate_warp_light_fade_out.md；repo tools/timing/spec.md | 修改 | 原寫只有重畫單位不執行；等待 tick 的函式列為 `marker`，同樣不執行 |

## L5-5 1:dccf3131b326

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫 | repo tools/timing/spec.md；run `parse_spec` 解析規格：idle 2、3 個 call | 保留 | |
| 圓心的算式，呼叫者只有一個 | ghidra 0x222EA-0x22302, 0x2244E fd2_animate_warp_teleport_char；src src/spell/spellcin.c:559-642 fd2_animate_warp_teleport_char | 修改 | 原寫「游標格的欄、列」，補明是游標在視窗中的欄與列（0x53AB9、0x53ABD），不是地圖座標 |
| 第 3 個參數是內容全 0 的測試緩衝區，函式只把它整塊複製進工作區 | ghidra 0x22664, 0x2267E-0x2268A fd2_animate_warp_light_fade_out；repo tools/timing/spec.md | 保留 | |
| 第 1、2、6、7 個參數不讀取 | ghidra 0x22656-0x226E9 fd2_animate_warp_light_fade_out | 保留 | |
| `memmove` 走來源較高的路徑；來源較低時多三條，規格沒有走到 | ghidra 0x373D2-0x373FE memmove；ghidra 0x2227E-0x2228D fd2_animate_warp_teleport_char；repo tools/timing/spec.md | 修改 | 新增：`memmove` 依兩塊緩衝區的位址先後選路徑，沒有走到的路徑要寫明 |

## L7-11 5:4e56033a29a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個圓心是欄 6 列 3、左上角、右下角（欄 12、列 7）的格子 | ghidra 0x226A9-0x226AE fd2_animate_warp_light_fade_out；run 以算式反推圓心：（6, 3）、（0, 0）、（12, 7），視窗 312×192 是 13×8 格 | 修改 | 補明欄與列從 0 起算 |
| 帶狀區分別不裁切、左端裁切、右端裁切 | ghidra 0x2209F-0x220E3 fd2_render_filled_circle_band_anim；ghidra 0x50208；run 半寬 11 × 1.6 取整為 17，範圍為 139～173、-5～29、283～317 | 保留 | |
| 右下角的圓下端由結束列截斷 | ghidra 0x21A19-0x21A35 fd2_render_circle_anim_row；run 圓的列為 173～193，結束列是 192 | 修改 | 新增：這個呼叫還走到圓的下端被截斷的情形 |

## L13-16 4:14df2baad8b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等 tick 的函式不執行，模擬器中 tick 不會動 | ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| 每格重畫單位，由 `fd2_render_filled_circle_band_anim` 呼叫 | ghidra 0x22077 fd2_render_filled_circle_band_anim；ghidra 0x127B9-0x127DE fd2_composite_all_chars_overlay | 修改 | 原寫「全部單位」；死亡的單位會跳過（0x127CC） |
| 工作量隨動畫相位改變 | ghidra 0x127F1-0x12810, 0x128E7-0x12935 fd2_paint_char_sprite_at_world_pos | 保留 | |
| 計數由自己的規格負責；沒有回傳值，之後的路徑不看它畫的像素 | repo tests/timing/composite_all_chars_overlay.md；ghidra 0x22077-0x2207C fd2_render_filled_circle_band_anim；ghidra 0x4DBAE-0x4DBB3 fd2_apply_palette_remap_run | 修改 | 加上連結，並補上略過它不影響路徑的理由 |

## L18-20 3:fc1356dfa7f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取圓心；本體唯一的條件跳躍是固定 10 次的迴圈 | ghidra 0x2266C-0x2266E, 0x226E0-0x226E3 fd2_animate_warp_light_fade_out | 保留 | |
| 半徑、起始列、結束列與拷貝大小是常數，列範圍與裁切只取決於圓心 | ghidra 0x2267E, 0x22693-0x2269A, 0x226A9-0x226C8 fd2_animate_warp_light_fade_out；ghidra 0x2209B-0x220FF fd2_render_filled_circle_band_anim；ghidra 0x219CA-0x21A99 fd2_render_circle_anim_row | 修改 | 補上其他決定列範圍的輸入都是常數的位址 |
| 換色表與快照的內容只當資料讀；快照兩邊都是緩衝區 0 | ghidra 0x4DBA1-0x4DBB3 fd2_apply_palette_remap_run；ghidra 0x373C4-0x37415 memmove；repo tools/timing/spec.md | 修改 | 補上位址；快照的位址會影響 `memmove` 的路徑，因此寫明兩邊位址相同、不必列入 |

## L22-30 9:9d67e174c069

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命、三個圓心各一次呼叫、marker、stub、指紋，與正文相同 | repo tools/timing/spec.md；run `parse_spec` 解析成功，1 張快照、3 個驅動呼叫、1 個 marker、1 個 stub、7 個參數項 | 保留 | |

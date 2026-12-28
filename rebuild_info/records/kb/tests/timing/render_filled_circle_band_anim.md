# tests/timing/render_filled_circle_band_anim.md

判斷者：agent
commit：7b61ddaed

## L3-3 1:5eabb9b60a97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址 | ghidra 0x22046 fd2_render_filled_circle_band_anim；src src/gfx/rndscene.c:1098-1142 fd2_render_filled_circle_band_anim | 修改 | 補上原版位址 |
| 畫整個圓、重畫單位、從圓心列往下再畫一次圓、逐列畫帶狀區 | ghidra 0x22058-0x22093, 0x220FB-0x2211A fd2_render_filled_circle_band_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：兩次畫圓的起始列依序是規格的起始列與圓心列，帶狀區的列數是圓心列減起始列 | 修改 | 原寫「兩次畫圓、中間一次重畫單位」，沒有說第二次只從圓心列往下畫 |
| 半寬是半徑的 1.6 倍，捨去小數 | ghidra 0x2209F-0x220AE fd2_render_filled_circle_band_anim；ghidra 0x50208；ghidra 0x377A4-0x377C2 | 修改 | 新增：下面的裁切要用它判斷 |

## L5-5 1:8c274823701a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個呼叫處在四個函式的畫格迴圈中，每格一次；傳送函式單獨呼叫一次 | ghidra 0x21F4C, 0x21FE0 fd2_play_variant_b_slide_pre_effect；ghidra 0x225F6 fd2_animate_warp_light_rise；ghidra 0x226A1 fd2_animate_warp_light_fade_out；ghidra 0x246C7 fd2_cast_screen_wide_spell_with_fade；ghidra 0x22388 fd2_animate_warp_teleport_char；run Ghidra 的參照查詢（0x22046）：恰好這六處 | 保留 | |
| 計時快照呼叫不到，從 CH02 待命快照直接呼叫；另外兩個函式照常執行 | repo tools/timing/snapshots.md；repo tests/timing/render_filled_circle_band_anim.md；run Ghidra 的參照查詢：呼叫者都是法術、傳送與章節演出的函式 | 保留 | |

## L7-7 1:d0af2aa22cbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重畫單位的工作量隨 tick 推進的動畫相位改變，兩邊快照的 tick 不同 | ghidra 0x127F1-0x12810, 0x128E7-0x12935 fd2_paint_char_sprite_at_world_pos；run 讀 CH02 待命快照的 0x46C：原版 563、重建版 649 | 保留 | |
| 計數由它自己的規格負責 | repo tests/timing/composite_all_chars_overlay.md | 保留 | 改成連到那份規格的連結 |
| 沒有參數與回傳值，寫像素與動畫的狀態，本函式的分支不看 | ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；ghidra 0x12801-0x12810 fd2_paint_char_sprite_at_world_pos；ghidra 0x220B8-0x220FF fd2_render_filled_circle_band_anim | 修改 | 原寫「只寫工作區的像素」；它也改寫單位抖動的狀態與 tick 紀錄 |

## L9-16 8:fcd40dbb0982

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 半徑 0xB 是傳送動畫的半徑，左右都不裁切 | ghidra 0x2237E fd2_animate_warp_teleport_char；ghidra 0x225EF fd2_animate_warp_light_rise；ghidra 0x2269A fd2_animate_warp_light_fade_out；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：帶狀區從第 115 欄起寬 34 | 保留 | |
| 起始列 0x12、0x48 由圓心列除以 5 再乘畫格計數得到 | ghidra 0x225DD-0x225EE fd2_animate_warp_light_rise | 修改 | 補上是計數 1 與 4 |
| 圓心 0xC 只有左端裁切、0x12C 只有右端裁切 | ghidra 0x220B8-0x220DD fd2_render_filled_circle_band_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：兩者都寬 29，分別從第 0 欄與第 283 欄起 | 保留 | |
| 半徑 0x69 只有左端裁切，圓的上下端被截斷 | ghidra 0x220B8-0x220DF fd2_render_filled_circle_band_anim；ghidra 0x21A19-0x21A35 fd2_render_circle_anim_row；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：帶狀區從第 0 欄起寬 300，第一次畫圓畫滿 192 列 | 修改 | 原寫「左右兩端同時裁切」，這不正確：半寬 168，右端是 132 + 168 = 300，沒有到 312 |
| 起始列等於圓心列時迴圈一次都不跑；光柱上升的第一格會這樣 | ghidra 0x220FB-0x220FF fd2_render_filled_circle_band_anim；ghidra 0x225AB, 0x225DD-0x225EE fd2_animate_warp_light_rise；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：帶狀區 0 列 | 修改 | 補上遊戲中什麼時候發生：第一格的計數是 5，圓心列除得盡時起始列等於圓心列 |

## L18-18 1:69c890f75bf1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圓心列是格子列數乘 24 加 15 或 16 | ghidra 0x222F8-0x222FF fd2_animate_warp_teleport_char；ghidra 0x21ED4-0x21EDB fd2_play_variant_b_slide_pre_effect；ghidra 0x2463E-0x24643 fd2_cast_screen_wide_spell_with_fade | 修改 | 新增：說明規格用了遊戲不會傳的值 |
| 最大的半徑是 90 | ghidra 0x252DD-0x252DF fd2_chapter_27_end；ghidra 0x2468D-0x2470C fd2_cast_screen_wide_spell_with_fade；ghidra 0x21F10-0x21FA0 fd2_play_variant_b_slide_pre_effect；run 反組譯 `fd2_cast_screen_wide_spell_with_fade` 的 8 個與 `fd2_play_variant_b_slide_pre_effect` 的 4 個呼叫點：半徑與增量是（10, 8）、（10, 10）、（2, 2）與（1, 2）、（2, 4）、（8, 4）、（6, 6），第 9 格最大是 10 + 8 × 10 | 修改 | 新增 |

## L20-20 1:8fe67737a754

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有兩端同時裁切的呼叫，兩端的分支各自都有走到 | ghidra 0x220BA, 0x220D2 fd2_render_filled_circle_band_anim；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫並記錄執行過的位址：原版本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 新增：規格沒有涵蓋的組合要寫明 |
| 半寬至少要 156，遊戲最大 144 | ghidra 0x2209F-0x220D2 fd2_render_filled_circle_band_anim；ghidra 0x50208；ghidra 0x252DD-0x252DF fd2_chapter_27_end | 修改 | 新增；左端要半寬大於圓心欄、右端要圓心欄加半寬不小於 312，90 × 1.6 = 144 |

## L22-24 3:8c22716f89f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 帶狀區的列範圍、半寬與裁切取決於圓心、半徑與起始列；結束列只傳給畫圓的函式 | ghidra 0x2205C, 0x22080, 0x2209B-0x220DF, 0x220FB fd2_render_filled_circle_band_anim；ghidra 0x21A19 fd2_render_circle_anim_row | 修改 | 原寫這些都取決於前五個參數；結束列不影響帶狀區，只影響圓 |
| 換色表只當資料轉傳，兩邊位址不同 | ghidra 0x22058, 0x2207C, 0x22107 fd2_render_filled_circle_band_anim；ghidra 0x4DBA1-0x4DBB3 fd2_apply_palette_remap_run | 保留 | |

## L26-26 1:a32beff6359c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾由條件跳躍進入別的函式的結尾，沒有多出的 `JMP`，不需要共用結尾紀錄 | ghidra 0x220FF fd2_render_filled_circle_band_anim；ghidra 0x21DAD fd2_animate_radial_scatter_rising_sprites；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 7 個驅動呼叫：重建版也以 `JGE` 進入相同的五條結尾指令，7 個呼叫的指令數兩邊逐一相同 | 保留 | |

## L28-39 12:12f3bb48ed28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、一個替身、7 個呼叫的參數與正文相同、換色表是第 0 張、追蹤前五個參數 | repo tools/timing/spec.md；ghidra 0x225B5-0x225C1 fd2_animate_warp_light_rise；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：7 個驅動呼叫 | 保留 | |

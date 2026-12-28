# 傳送光圈淡出動畫的逐次呼叫計數

`fd2_animate_warp_light_fade_out(anim_tile_x, anim_tile_y, snapshot, circle_x, circle_y, portal_sprite, palette_remap)`（`src/spell/spellcin.c`，原版 0x22656）是時序敏感的一般 C 函式：10 個畫格，每格等 1 個 BIOS tick（0x226D7），格長是繪製時間取整到 tick 邊界。每格先把工作區從快照還原（`memmove` 0x25680 byte），再以 `fd2_render_filled_circle_band_anim` 重畫單位並換色，最後以 `fd2_blit_rectangle` 把戰場視窗拷到畫面；除了等待 tick 與重畫單位，都照常執行並計入。

驅動：從 CH02 待命快照直接呼叫。圓心照唯一呼叫者的算式取游標在視窗中的欄 × 24 + 12、列 × 24 + 15（0x222EA-0x22302）；第 3 個參數傳測試緩衝區 0（內容全 0），函式只把它整塊複製進工作區。第 1、2、6、7 個參數函式不讀取，傳 0。這個緩衝區的位址比工作區高，所以還原工作區的 `memmove` 走來源較高的路徑（0x373D6）；遊戲中的快照由 `malloc` 配置（0x22283），位址比工作區低時每次還原多三條指令（0x373D8-0x373DD），這份規格沒有走到。

| 呼叫 | 涵蓋 |
| --- | --- |
| 圓心（0x9C, 0x57） | 視窗中間的格子（欄與列從 0 起算的欄 6、列 3），帶狀區左右都不裁切 |
| 圓心（0xC, 0xF） | 視窗左上角的格子，帶狀區左端裁切（0x220BC） |
| 圓心（0x12C, 0xB7） | 視窗右下角的格子，帶狀區右端裁切（0x220D4），圓的下端由結束列 0xC0 截斷（0x21A19-0x21A1D） |

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `fd2_composite_all_chars_overlay` | 無 | 每格重畫全部存活的單位（由 `fd2_render_filled_circle_band_anim` 呼叫），工作量隨兩邊快照不同的動畫相位改變；它自己的計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責。它沒有回傳值，之後的路徑也不看它畫在工作區的像素 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_warp_light_fade_out` | 第 4、5 個參數的值（圓心） | 本體唯一的條件跳躍是固定 10 次的迴圈（0x226E0-0x226E3）；半徑、起始列、結束列與拷貝的大小都是常數（0x22693-0x2269A、0x226A9-0x226C8），圓的列範圍與裁切只取決於圓心；換色表與快照的內容只當資料讀，不影響路徑（0x4DBAE-0x4DBB3）。快照兩邊都是測試緩衝區 0，不列入 |

```timing
snapshots idle 2
call fd2_animate_warp_light_fade_out 0 0 buf0 0x9c 0x57 0 0
call fd2_animate_warp_light_fade_out 0 0 buf0 0xc 0xf 0 0
call fd2_animate_warp_light_fade_out 0 0 buf0 0x12c 0xb7 0 0
marker fd2_wait_n_bios_ticks
stub fd2_composite_all_chars_overlay
track fd2_animate_warp_light_fade_out arg0:x arg1:x arg2:x arg3:v arg4:v arg5:x arg6:x
```

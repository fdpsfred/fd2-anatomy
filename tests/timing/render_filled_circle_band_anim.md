# 光柱畫格函式的逐次呼叫計數

`fd2_render_filled_circle_band_anim(cx, cy, r, start_row, end_row, palette_remap_src)`（`src/gfx/rndscene.c`，原版 0x22046）是時序敏感的一般 C 函式，畫光柱特效的一格：先以 `fd2_render_circle_anim_row` 替整個圓換色，以 `fd2_composite_all_chars_overlay` 重畫單位，再從圓心列往下畫一次圓，最後從起始列到圓心的上一列，逐列以 `fd2_apply_palette_remap_run` 替圓上方的帶狀區換色。帶狀區的半寬是半徑的 1.6 倍，捨去小數。

它在四個法術與傳送動畫函式的畫格迴圈中每格執行一次（0x21F4C、0x21FE0、0x225F6、0x226A1、0x246C7），`fd2_animate_warp_teleport_char` 另外單獨呼叫一次（0x22388）。待命與顯示移動範圍這兩種計時快照都不會呼叫到它，所以從 CH02 待命快照直接呼叫。`fd2_render_circle_anim_row` 與 `fd2_apply_palette_remap_run` 照常執行並計入。

`fd2_composite_all_chars_overlay` 不執行：它的工作量隨 BIOS tick 推進的動畫相位改變，而兩邊快照的 tick 不同，計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責。它沒有參數也沒有回傳值，只寫工作區的像素與動畫的狀態，本函式的分支都不看這些。

| 呼叫 | 涵蓋 |
| --- | --- |
| 半徑 0xB、圓心（0x84, 0x5A）、起始列 0 | 傳送動畫的半徑（0x2237E、0x225EF、0x2269A），左右都不裁切 |
| 同上，起始列 0x12、0x48 | `fd2_animate_warp_light_rise` 的起始列是圓心列除以 5 再乘畫格計數（0x225DD-0x225EE），這兩個值是計數 1 與 4 |
| 圓心（0xC, 0x5A） | 只有左端裁切（0x220BC） |
| 圓心（0x12C, 0x5A） | 只有右端裁切（0x220D4） |
| 半徑 0x69 | 半寬 168：左端裁切，右端到第 300 欄，沒有裁切；圓的上下端超出視窗，由起始列與結束列截斷 |
| 起始列等於圓心列 | 帶狀區的迴圈一次都不跑（0x220FF）。`fd2_animate_warp_light_rise` 的第一格在圓心列是 5 的倍數時就是這樣 |

圓心列 0x5A 與半徑 0x69 不是遊戲會傳的值：遊戲的圓心列是格子的列數乘 24 再加 15 或 16，最大的半徑是 90（`fd2_chapter_27_end` 傳給 `fd2_cast_screen_wide_spell_with_fade` 的 10 與每格增量 10，0x252DD-0x252DF）。

左右兩端同時裁切的組合沒有涵蓋，兩端的分支各自都有走到。視窗寬 312，兩端同時裁切時半寬至少要 156，而遊戲最大的半寬是 144，所以遊戲中不會發生。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_filled_circle_band_anim` | 前五個參數的值 | 帶狀區的列範圍（0x2209B、0x220FB）、半寬（0x2209F-0x220AE）與左右裁切（0x220B8、0x220CC）只取決於圓心、半徑與起始列；結束列只傳給畫圓的函式（0x2205C、0x22080），決定圓畫到哪一列。換色表只當資料轉傳（0x22058、0x2207C、0x22107），兩邊位址不同，不列入 |

原版的結尾由迴圈的條件跳躍（0x220FF `JGE 0x21DAD`）直接進入別的函式的結尾，沒有多出的 `JMP`，所以不需要共用結尾紀錄。

```timing
snapshots idle 2
stub fd2_composite_all_chars_overlay
call fd2_render_filled_circle_band_anim 0x84 0x5a 0xb 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0x84 0x5a 0xb 0x12 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0x84 0x5a 0xb 0x48 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0xc 0x5a 0xb 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0x12c 0x5a 0xb 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0x84 0x5a 0x69 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_filled_circle_band_anim 0x84 0x5a 0xb 0x5a 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
track fd2_render_filled_circle_band_anim arg0:v arg1:v arg2:v arg3:v arg4:v arg5:x
```

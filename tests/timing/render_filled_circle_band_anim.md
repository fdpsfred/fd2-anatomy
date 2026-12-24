# 光柱畫格函式的逐次呼叫計數

`fd2_render_filled_circle_band_anim(cx, cy, r, start_row, end_row, palette_remap_src)`（`src/gfx/rndscene.c`）畫光柱特效的一格：兩次 `fd2_render_circle_anim_row`、中間一次 `fd2_composite_all_chars_overlay`，再對圓心以上的帶狀區逐列呼叫 `fd2_apply_palette_remap_run`。它在法術與傳送動畫的畫格迴圈中每格執行一次（0x21F4C、0x21FE0、0x225F6、0x226A1、0x246C7），`fd2_animate_warp_teleport_char` 另外單獨呼叫一次（0x22388）；兩種計時快照都不會呼叫到，所以從 CH02 待命快照直接呼叫。`fd2_render_circle_anim_row` 與 `fd2_apply_palette_remap_run` 照常執行並計入；`fd2_composite_all_chars_overlay` 不執行：它是別的單位，工作量隨 BIOS tick 推進的動畫相位改變，而兩邊快照的 tick 不同，計數由它自己的規格 `composite_all_chars_overlay.md` 負責。它沒有參數也沒有回傳值，只寫工作區的像素，本函式的分支不讀像素。

| 呼叫 | 涵蓋 |
| --- | --- |
| 半徑 0xB、圓心（0x84, 0x5A）、起始列 0 | 傳送動畫的半徑（0x2237E、0x225EF、0x2269A），左右都不裁切 |
| 同上，起始列 0x12、0x48 | `fd2_animate_warp_light_rise` 的起始列是圓心列除以 5 再乘畫格計數（0x225DD-0x225EE） |
| 圓心（0xC, 0x5A） | 只有左端裁切（0x220BC） |
| 圓心（0x12C, 0x5A） | 只有右端裁切（0x220D4） |
| 半徑 0x69 | 左右兩端同時裁切 |
| 起始列等於圓心列 | 帶狀區的迴圈一次都不跑（0x220FF） |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_filled_circle_band_anim` | 前五個參數的值 | 列的範圍（0x2209B、0x220FB）、半寬（0x2209F-0x220AE）與左右裁切（0x220B8、0x220CC）只取決於它們；換色表只當資料轉傳（0x22058、0x2207C、0x22107），兩邊位址不同，不列入 |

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

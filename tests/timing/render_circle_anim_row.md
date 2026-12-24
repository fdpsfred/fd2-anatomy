# 畫圓函式的逐次呼叫計數

`fd2_render_circle_anim_row(cx, cy, r, scale_num, start_row, end_row, palette_remap_src)`（`src/gfx/rndscene.c`）逐列算出圓在戰場視窗中的一段像素，交給 `fd2_apply_palette_remap_run` 換色。它在 `fd2_play_rising_pre_cast_effect` 的畫格迴圈中（0x21955）每格執行一次，格與格之間沒有等待，速度由指令數決定；兩種計時快照都不會呼叫到，所以從 CH02 待命快照直接呼叫。被呼叫的 `abs`、`sqrt`、`__CHP` 與 `fd2_apply_palette_remap_run` 照常執行並計入。

| 呼叫 | 涵蓋 |
| --- | --- |
| 半徑 0xF、0x69、0xAE，水平比例 0xC，圓心（0x84, 0x5A） | `fd2_play_rising_pre_cast_effect` 實際傳的最小半徑，以及兩組引數的最後一格（0xF + 9 × 10、0x1E + 9 × 0x10）；半徑 0xAE 時左右兩端同時裁切（0x21A95、0x219DE） |
| 圓心（0xC, 0x12）、（0x12C, 0xBA） | 視窗左上角與右下角的格子：只有左端或只有右端裁切，上下端由起始列與結束列截斷 |
| 半徑 0xB，水平比例 0x10，起始列 0 與圓心列 | `fd2_render_filled_circle_band_anim` 的兩次呼叫（0x2206F、0x22093） |
| 半徑 1、半徑 0、起始列等於結束列 | 只有一列在圓內、每一列都不畫（0x21A2B、0x21A35）、迴圈一次都不跑（0x219CA、0x21A1D） |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_circle_anim_row` | 前六個參數的值 | 列的範圍（0x21A19-0x21A35）、半寬（0x21A46-0x21A83）與左右裁切（0x219D6、0x21A8D）只取決於它們；換色表只當資料轉傳（0x21A0C），兩邊位址不同，不列入 |

原版的結尾由迴圈的條件跳躍（0x21A1D `JGE 0x1951B`）直接進入別的函式的結尾，沒有多出的 `JMP`，所以不需要共用結尾紀錄。

```timing
snapshots idle 2
call fd2_render_circle_anim_row 0x84 0x5a 0xf 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0x69 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a]
call fd2_render_circle_anim_row 0x84 0x5a 0xae 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a]
call fd2_render_circle_anim_row 0xc 0x12 0x1e 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x12c 0xba 0x1e 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0xb 0x10 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0xb 0x10 0x5a 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0x1 0x10 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0x0 0xc 0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_render_circle_anim_row 0x84 0x5a 0xb 0xc 0xc0 0xc0 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
track fd2_render_circle_anim_row arg0:v arg1:v arg2:v arg3:v arg4:v arg5:v arg6:x
```

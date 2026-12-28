# 畫圓函式的逐次呼叫計數

`fd2_render_circle_anim_row(cx, cy, r, scale_num, start_row, end_row, palette_remap_src)`（`src/gfx/rndscene.c`，原版 0x219AD）把一個實心圓落在戰場視窗中的部分換色：從起始列到結束列（不含）逐列算出圓在這一列的像素段，交給 `fd2_apply_palette_remap_run` 就地換色。`scale_num` 是水平拉寬的比例，以十分之一為單位（0x21A72-0x21A78）。

它有兩個呼叫者，兩種計時快照都不會呼叫到，所以從 CH02 待命快照直接呼叫：

- `fd2_play_rising_pre_cast_effect` 的 10 個畫格每格呼叫一次（0x21955），格與格之間沒有等待，動畫的速度由指令數決定。
- `fd2_render_filled_circle_band_anim` 每次執行呼叫兩次（0x2206F、0x22093）。

被呼叫的 `__CHK`、`abs`、`sqrt`、`__CHP` 與 `fd2_apply_palette_remap_run` 照常執行並計入。

| 呼叫 | 涵蓋 |
| --- | --- |
| 半徑 0xF、0x69、0xAE，水平比例 0xC，圓心（0x84, 0x5A） | `fd2_play_rising_pre_cast_effect` 實際使用的半徑：最小的 0xF，以及兩組引數的最後一格（0xF + 9 × 10、0x1E + 9 × 0x10）。前兩個左右都不裁切；0xAE 的每一列都裁切左端（0x21A95），其中離圓心列 88 列以內的同時裁切右端（0x219DE） |
| 半徑 0x1E，水平比例 0xC，圓心（0xC, 0x12）、（0x12C, 0xBA） | 施法者站在視窗左上角與右下角的格子：前者只裁切左端，圓的上緣由起始列截斷；後者只裁切右端，下緣由結束列截斷 |
| 半徑 0xB，水平比例 0x10，起始列 0 與圓心列 | `fd2_render_filled_circle_band_anim` 的兩次呼叫：第一次從它自己的起始列開始（0x22060），第二次從圓心列開始（0x22084） |
| 半徑 1，水平比例 0x10 | 只有圓心那一列在圓內；治療術的第一格就是這個半徑（0x21AF7） |
| 半徑 0、起始列等於結束列 | 每一列都不畫（0x21A2B、0x21A35）、迴圈一次都不跑（0x219CA、0x21A1D）。兩者是刻意取的邊界值，呼叫者不會傳 |

這些呼叫走到本函式的每一條路徑。`sqrt` 處理負數的分支（0x3C703）不會走到：要計算的列與圓心列的距離都小於半徑（0x21A29-0x21A35），根號內一定是正數。

換色表取 FDOTHER.DAT 第 3 筆資源（從 0 起算）中的真實資料：位移 0x6 指到第 0 張表，位移 0x2A 指到第 9 張，也就是 `fd2_play_rising_pre_cast_effect` 第一格與最後一格用的表（0x21928）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_circle_anim_row` | 前六個參數的值 | 列的範圍（0x21A19-0x21A35）、半寬（0x21A37-0x21A83）與左右裁切（0x219D6、0x21A8D）只取決於它們；換色表只當資料轉傳（0x21A0C），內容不影響 `fd2_apply_palette_remap_run` 的指令數，而且兩邊位址不同，不列入 |

原版的迴圈以條件跳躍（0x21A1D `JGE 0x1951B`）直接進入 `fd2_handle_tile_event_interaction` 的結尾，沒有多出的 `JMP`；重建版的同一條 `JGE` 跳到自己的結尾，條數相同，所以不需要共用結尾紀錄。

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

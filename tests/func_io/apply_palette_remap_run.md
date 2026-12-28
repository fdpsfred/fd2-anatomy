# 換色函式

`fd2_apply_palette_remap_run(remap_table, byte_count, buf)`（`src/gfx/palette.c`，0x4DB9C）把緩衝區中連續 `byte_count` 個像素經換色表就地替換。呼叫者只有畫圓形與光柱特效的 `fd2_render_circle_anim_row`（呼叫點 0x21A10）與 `fd2_render_filled_circle_band_anim`（呼叫點 0x2210B），兩者都在 `src/gfx/rndscene.c`；法術、AI 使用道具與劇情過場的程式都會呼叫這些特效。

輸入取自 CH02 顯示移動範圍的快照，都是遊戲真正使用的資料：

- 緩衝區 0 是換色表。快照中的整組換色表就是 `FDOTHER.DAT[3]`，共 23 張，第 i 張的位址是 `base + [base + 6 + i*4]`（`base` 是 `data_fd2_graphics_palette_remap_tables_base` 的值）。這些特效（`src/spell/spellcin.c`）只用第 0～9 張，案例 `table0`～`table9` 各用一張。函式以像素的色號為索引讀表，索引一定在 0～0xFF（0x4DBAC 清零 EAX，迴圈內只改 AL），所以每張複製 0x100 bytes。
- 緩衝區 1 是戰場畫面在工作區中的第一列（`data_fd2_graphics_work_area_ptr + 0x8088`，也是兩個呼叫者計算像素位址的起點），從快照複製 0x138 bytes。函式從同一個位址讀出再寫回（0x4DBAA），所以它是輸入也是輸出。
- 長度有兩種。十個 `table` 案例用 0x138，是戰場畫面的整列寬度，也是呼叫者左右裁切後的最大長度；特效的圓夠大時，遊戲真的會傳這個值。`single` 案例用 1，讓迴圈只跑一次；這是為了涵蓋迴圈的邊界，遊戲不會傳這個值：圓心在畫面內時，最短的一段是 2 個像素（半徑 1 的圓，圓心左右各一個）。

函式的迴圈內沒有分支。它先換色才遞減計數（0x4DBB3），`byte_count` 為 0 時會執行 2^32 次，因此沒有長度 0 的案例。

函式沒有回傳值，EAX 留著最後一個像素的新色號，不比對。

```funcio
snapshot range 2
returns fd2_apply_palette_remap_run void
case table0
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table1
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table2
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table3
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table4
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table5
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table6
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table7
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x22]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table8
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x26]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table9
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case single
buf 0 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 1 snap 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x1 buf1
```

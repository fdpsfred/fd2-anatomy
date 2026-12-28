# 換色函式的逐次呼叫計數

`fd2_apply_palette_remap_run(remap_table, byte_count, buf)`（`src/gfx/palette.c`，0x4DB9C）把緩衝區中連續 `byte_count` 個像素經換色表就地替換。執行的指令只取決於 `byte_count`：它是 `LOOP` 的次數（0x4DBA4 載入 ECX，0x4DBB3 遞減並判斷），除了這條 `LOOP` 沒有別的分支；換色表與緩衝區的內容只當資料讀寫（0x4DBAE、0x4DBAF、0x4DBB2），不影響路徑。

呼叫者只有畫圓形與光柱特效的 `fd2_render_circle_anim_row`（呼叫點 0x21A10）與 `fd2_render_filled_circle_band_anim`（呼叫點 0x2210B），兩者都在 `src/gfx/rndscene.c`；法術、AI 使用道具與劇情過場會播放這些特效。計時快照停在等指令或顯示移動範圍的時候，這時沒有特效，所以以快照中遊戲真正使用的資料直接呼叫。函式不讀遊戲狀態，只用一張快照：

- 換色表：以 `data_fd2_graphics_palette_remap_tables_base` 的值為 `base`，第 i 張在 `base + [base + 6 + i*4]`，i 從 0 起算。整組是 `FDOTHER.DAT[3]`，共 23 張；這些特效（`src/spell/spellcin.c`）只用第 0～9 張，規格各呼叫一次。
- 緩衝區：戰場畫面在工作區中的第一列（`data_fd2_graphics_work_area_ptr + 0x8088`，也是兩個呼叫者計算像素位址的起點）。
- 長度：十張表都用 0x138，是戰場畫面的整列寬度，也是呼叫者左右裁切後的最大長度，特效的圓夠大時遊戲真的會傳這個值。最後一個呼叫用 1，讓迴圈只跑一次；這是為了涵蓋迴圈的邊界，遊戲不會傳這個值：一列的長度是圓心左右兩半相加，圓心在畫面內時最短是 2 個像素。函式先換色才遞減計數，長度 0 會執行 2^32 次，所以不列入。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_apply_palette_remap_run` | `byte_count` 的值 | 只有 ECX（0x4DBA4）決定 `LOOP`（0x4DBB3）的次數；換色表（EDX，0x4DBA1）與緩衝區（ESI、EDI，0x4DBA7、0x4DBAA）只當資料讀寫，兩邊位址不同而且不影響路徑，不列入 |

```timing
snapshots idle 1
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x22] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x26] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a] 0x138 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6] 0x1 *data_fd2_graphics_work_area_ptr+0x8088
track fd2_apply_palette_remap_run arg0:x arg1:v arg2:x
```

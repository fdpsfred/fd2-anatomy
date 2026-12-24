# 套色圖塊繪製

`fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)`（`src/gfx/blittile.c`）把一個 24 × 24 的 RLE 圖塊經換色表畫進緩衝區。輸入取自 CH08 待命快照：圖塊表是遊戲為這一章從 FDSHAP.DAT 載入的圖塊表 7（`data_fd2_battle_scene_tile_gfx_ptr` 所指），換色表是 `data_fd2_graphics_palette_remap_tables_base` 的換色表，都是遊戲的真實資料。

選的 4 個圖塊與它們涵蓋的路徑同 `tests/timing/tile_blit_24x24_remap.md`：圖塊 9（四種命令，真實資料中的全部路徑）、圖塊 12（連續填色長度 24）、圖塊 3（逐像素轉換長度 24）、圖塊 86（就地轉換長度 24）。列距照遊戲的工作區 0x1C8，另有一個案例用 0x140。

緩衝區：

- 緩衝區 0：整個圖塊表，從快照複製 0x2D484 bytes（圖塊表 7 的資源長度），呼叫時傳表起點加上該圖塊在表中的位移；函式只讀那個圖塊的命令串流。
- 緩衝區 1：換色表，從快照複製 0x100 bytes（函式以像素值 0～0xFF 為索引）。
- 緩衝區 2：目的緩衝區，清零；就地轉換讀回目的 byte 來查表（原版 0x4DD3A），所以它是輸入；隔點填色略過的像素保持 0，緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後一個像素），也不寫遊戲全域。

```funcio
snapshot idle 8
returns fd2_tile_blit_24x24_remap void
case tile9_all_commands
buf 0 snap 0x2d484 *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0x1576 buf2 0x1c8 buf1
case tile12_fill_row
buf 0 snap 0x2d484 *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0x1bd2 buf2 0x1c8 buf1
case tile3_copy_row
buf 0 snap 0x2d484 *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0xa08 buf2+0x10 0x140 buf1
case tile86_in_place_row
buf 0 snap 0x2d484 *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0x704b buf2 0x1c8 buf1
```

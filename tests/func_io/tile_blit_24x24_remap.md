# 套色圖塊繪製

`fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)`（`src/gfx/blittile.c`，原版 0x4DCC6）把一個 24 × 24 的 RLE 圖塊經換色表畫進緩衝區。唯一的呼叫者 `fd2_composite_battle_tile_map` 對範圍標記不是 0xFF 的格子使用它。輸入取自 CH26 待命快照：圖塊表是 `data_fd2_battle_scene_tile_gfx_ptr` 指向的圖塊表 25（內容就是 FDSHAP.DAT 第 50 筆），換色表在 `data_fd2_graphics_palette_remap_tables_base` 指向的資料中（內容就是 FDOTHER.DAT 第 3 筆），都是遊戲的真實資料。

選的 3 個圖塊，第 26 章地圖的初始內容都會畫到：

- 圖塊 38：四種命令都有，其中一個隔點填色的長度是 2，`LOOP` 會跳回（0x4DD12）。FDSHAP.DAT 的隔點填色長度最多是 2，只有 5 個圖塊有這種長度；
- 圖塊 1：連續填色、逐像素轉換與就地轉換的長度都到 24；
- 圖塊 75：這一章地圖用得最多的圖塊（433 格），有連續填色、逐像素轉換與就地轉換。

FDSHAP.DAT 的圖塊沒有以隔點填色結束的列（0x4DD18 的 `JMP`），也沒有命令超出列尾而繞回的列，所以案例沒有走到。

圖塊 38 用兩個案例，其餘各一個；4 個案例依序使用第 0～3 張換色表。呼叫者依圖塊動畫畫格選用第 0～10 張；換色表只決定寫入的值，不影響路徑。列距照遊戲的呼叫傳 `WORK_AREA_PITCH`（0x1C8）；圖塊 75 的案例改用 0x140，目的位址也從緩衝區的 +0x10 開始，用來驗證換列的位移。

緩衝區：

- 緩衝區 0：整個圖塊表，從快照複製 0xAA2C bytes（FDSHAP.DAT 第 50 筆的長度），呼叫時傳表起點加上該圖塊在表中的位移；函式只讀那個圖塊的命令串流。
- 緩衝區 1：換色表，從快照複製 0x100 bytes（函式以像素值 0～0xFF 為索引）。
- 緩衝區 2：目的緩衝區。就地轉換讀回目的 byte 來查表（0x4DD3A），所以它是輸入。
  - 兩個名稱以 `over_view` 結尾的案例從快照複製戰場視窗左上角（`data_fd2_graphics_work_area_ptr + 0x8088`）起、工作區的 24 列（0x2AC0 = 24 × 0x1C8 bytes），是真實的戰場畫面。就地轉換讀到的 byte 都不是 0，圖塊 1 的案例有 22 種值，圖塊 38 的有 20 種，在各自的換色表中換成的值都與原值不同。
  - 另外兩個案例清零，就地轉換只查到換色表的第 0 項。隔點填色略過的像素保持 0，而寫入的像素都不是 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 AL 留著最後一個寫入的像素值），所以不比對 EAX；它也不寫遊戲全域。

```funcio
snapshot idle 26
returns fd2_tile_blit_24x24_remap void
case tile38_all_commands
buf 0 snap 0xaa2c *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0x455f buf2 0x1c8 buf1
case tile1_length24_over_view
buf 0 snap 0xaa2c *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
buf 2 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_remap buf0+0x26c buf2 0x1c8 buf1
case tile75_other_pitch
buf 0 snap 0xaa2c *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
buf 2 zero
call fd2_tile_blit_24x24_remap buf0+0x8edd buf2+0x10 0x140 buf1
case tile38_over_view
buf 0 snap 0xaa2c *data_fd2_battle_scene_tile_gfx_ptr
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
buf 2 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_remap buf0+0x455f buf2 0x1c8 buf1
```

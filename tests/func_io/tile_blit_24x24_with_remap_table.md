# 移動範圍內蓋住角色的圖塊繪製

`fd2_tile_blit_24x24_with_remap_table(src, dst, stride, remap_table)`（`src/gfx/blittile.c`）把一張 24 × 24 的圖塊圖像經換色表畫進緩衝區。圖像取自 CH27 待命快照中 `data_fd2_battle_scene_tile_gfx_ptr` 的圖塊表（FDSHAP.DAT 第 52 筆），換色表取自同一張快照中 `data_fd2_graphics_palette_remap_tables_base` 的換色表，都是遊戲的真實資料。

第 27 章圖塊表中屬性帶 `TILE_ATTR_OVER_CHARS` 的圖塊會傳進來的圖像有 22 張，四種命令都有用到（`tests/timing/tile_blit_24x24_with_remap_table.md` 的解碼）。選的 7 張（以圖像編號表示）：

- 225：隔點填色最多（9 個），四種命令都有；
- 33：帶 `TILE_ATTR_ANIM_STEP_2` 的圖塊的圖像，四種命令都有，跳過 78 個；
- 41：連續填色與逐像素轉換，沒有跳過；
- 183：只有逐像素轉換與跳過；
- 189：最長（494 bytes），有一個隔點填色；
- 171：連續填色與逐像素轉換、沒有跳過（341 bytes）；
- 45：每列兩個跳過。

列距照遊戲的呼叫，`WORK_AREA_PITCH`（0x1C8）。

緩衝區：

- 緩衝區 0：圖像，從快照複製 0x258 bytes（最長的真實圖像 600 bytes；函式只讀圖像本身）。
- 緩衝區 1：換色表，從快照複製 0x100 bytes（函式以來源像素值 0～0xFF 為索引）。
- 緩衝區 2：目的緩衝區，清零；函式只寫不讀，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後讀進 AL 的值），不寫遊戲全域。

```funcio
snapshot idle 27
returns fd2_tile_blit_24x24_with_remap_table void
case img225_spaced_fill
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x38a]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img33_anim_step
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x8a]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img41_no_skip
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0xaa]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img183_copy_skip
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x2e2]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img189_longest
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x2fa]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img171_fill_copy
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x2b2]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
case img45_two_skips
buf 0 snap 0x258 *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0xba]
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e]
buf 2 zero
call fd2_tile_blit_24x24_with_remap_table buf0 buf2 0x1c8 buf1
```

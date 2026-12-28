# 範圍標記內蓋住角色的圖塊繪製

`fd2_tile_blit_24x24_with_remap_table(src, dst, stride, remap_table)`（`src/gfx/blittile.c`，原版 0x4DD52）把一張 24 × 24 的圖塊圖像經換色表畫進緩衝區。唯一的呼叫者 `fd2_blit_animated_tile_at_pos` 在重畫蓋住角色的圖塊時，對範圍標記不是 0xFF 的格子使用它；選移動目的地，以及選攻擊、法術與道具的目標時，可選範圍內的格子都有這種標記。圖像取自 CH27 待命快照中 `data_fd2_battle_scene_tile_gfx_ptr` 指向的圖塊表（內容就是 FDSHAP.DAT 第 52 筆），換色表取自同一張快照中 `data_fd2_graphics_palette_remap_tables_base` 指向的換色表（內容就是 FDOTHER.DAT 第 3 筆），都是遊戲的真實資料。

呼叫者對帶 `TILE_ATTR_OVER_CHARS` 的圖塊取「圖塊編號 + 1」的圖像，圖塊另外帶 `TILE_ATTR_ANIM_STEP_2` 時也會取「圖塊編號 + 3」的圖像。第 27 章的圖塊表照這個規則共有 19 張不同的圖像，合起來四種命令都有用到。選的 7 張（以圖像編號表示，「最多」「最長」都是在這 19 張中比較）：

- 225：隔點填色最多（9 個，圖像 229 同數），四種命令都有；
- 33：帶 `TILE_ATTR_ANIM_STEP_2` 的圖塊 32 的「編號 + 1」圖像，四種命令都有，跳過最多（78 個，圖像 39 同數）；
- 41：帶 `TILE_ATTR_ANIM_STEP_2` 的圖塊 38 的「編號 + 3」圖像，只有連續填色與逐像素轉換，沒有跳過；
- 183：只有逐像素轉換與跳過；
- 189：最長（494 bytes），四種命令都有，其中隔點填色一個；
- 171：只有連續填色與逐像素轉換，沒有跳過（341 bytes）；
- 45：連續填色、逐像素轉換與跳過，每列都是兩個跳過。

圖像 41 與 45 所屬的圖塊 38、44 在圖塊表中有定義，但第 27 章地圖的初始內容沒有用到。

7 個案例依序使用第 0～6 張換色表。呼叫者依圖塊動畫畫格選用第 0～10 張；換色表只決定寫入的值，不影響路徑。

真實資料沒有走到的情形：命令超出列尾而繞回的列、長度大於 1 的隔點填色，以及以隔點填色結束的列。

列距照遊戲的呼叫，傳 `WORK_AREA_PITCH`（0x1C8）。

緩衝區：

- 緩衝區 0：圖像，從快照複製 0x258 bytes。這是 FDSHAP.DAT 所有圖塊表中這類圖像的最大長度（600 bytes），函式只讀圖像本身。
- 緩衝區 1：換色表，從快照複製 0x100 bytes（函式以來源像素值 0～0xFF 為索引）。
- 緩衝區 2：目的緩衝區，清零；函式只寫不讀。跳過與隔點填色略過的像素保持 0，而這 7 個案例換色後寫入的像素都不是 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 AL 留著最後一個命令 byte 或換色後的像素值），所以不比對 EAX；它也不寫遊戲全域。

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

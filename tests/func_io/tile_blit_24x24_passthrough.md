# 原色 24 × 24 圖塊繪製

`fd2_tile_blit_24x24_passthrough(src, dst, stride)`（`src/gfx/blittile.c`，原版 0x4DEDA）把 24 × 24 的 RLE 精靈照原色畫進緩衝區。精靈取自遊戲檔 FDICON.B24（精靈快取由 `fd2_load_map_sprites_to_cache` 從這個檔讀入），戰場圖塊與目的緩衝區的原有內容取自 CH26 待命快照，列距取呼叫者會傳的 0x1C8、0x140、0x18，都是遊戲的真實資料。

選的 6 張精靈與列距和計數規格 [`tests/timing/tile_blit_24x24_passthrough.md`](../timing/tile_blit_24x24_passthrough.md) 相同，案例名稱中 `sprite` 後面的數字是精靈在檔中的編號：

- 精靈 1：連續填色、字面複製與跳過；
- 精靈 48：含一個長度 24 的字面複製；
- 精靈 61：含一個長度 24 的連續填色；
- 精靈 72：四種命令都有，含 8 個長度 1 的隔點填色，三種列距各畫一次；
- 精靈 468：全部透明，每列一個長度 24 的跳過；
- 精靈 218：504 bytes，是每個單位面向下方的三張（12 張中的第 0～2 張）裡最長的。

案例 `chapter26_tile38_spaced_fill2` 畫第 26 章的戰場圖塊 38（圖塊表是 FDSHAP.DAT 第 50 項），四種命令都有，其中一個隔點填色的長度是 2，`LOOP` 會跳回（0x4DF19）。這種命令 FDICON.B24 沒有，戰場圖塊只有 5 個，長度都是 2：第 50 項的圖塊 38、40，第 56 項的 218，第 58 項的 167、219。圖塊 38 在第 26 章地圖的初始內容中有 7 格。

案例沒有走到的情形，FDICON.B24 與 FDSHAP.DAT 的圖塊也都沒有：以隔點填色結束的列（0x4DF1F 的 `JMP`），以及命令減過頭而使剩餘欄數繞回的列。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳該精靈在檔中的位移（位移表的值）；函式只讀精靈本身。圖塊 38 的案例從快照複製該圖塊的 0x1AD bytes，正好是它的長度。
- 緩衝區 1：目的緩衝區，從原版快照複製戰場視窗左上角起、工作區的 24 列（0x2AC0 = 24 × 0x1C8 bytes，涵蓋三種列距寫到的範圍）。函式只寫不讀；複製真實的畫面而不清零，跳過與隔點填色略過的像素若被誤寫成 0 才看得出來。列距 0x1C8 的案例略過的像素，底都不是 0；列距 0x140 與 0x18 的案例會碰到視窗外的留白，略過的 102 個像素中各有 28 與 17 個的底是 0。FDICON.B24 與圖塊 38 都沒有值為 0 的像素。

函式沒有回傳值（原版結束時 AL 留著最後一次 `LODSB` 讀到的 byte），不寫遊戲全域。

```funcio
snapshot idle 26
returns fd2_tile_blit_24x24_passthrough void
case sprite1_fill_copy_skip
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x1c0b buf1 0x1c8
case sprite48_copy24
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x6922 buf1 0x1c8
case sprite61_fill24
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x7c35 buf1 0x1c8
case sprite72_spaced_fill
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x8eea buf1 0x1c8
case sprite72_screen_pitch
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x8eea buf1 0x140
case sprite72_tile_library
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x8eea buf1 0x18
case sprite468_transparent
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x32428 buf1 0x1c8
case sprite218_longest
buf 0 file fd2_game_files/FDICON.B24
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0+0x18422 buf1 0x1c8
case chapter26_tile38_spaced_fill2
buf 0 snap 0x1ad *data_fd2_battle_scene_tile_gfx_ptr+[*data_fd2_battle_scene_tile_gfx_ptr+0x9e]
buf 1 snap 0x2ac0 *data_fd2_graphics_work_area_ptr+0x8088
call fd2_tile_blit_24x24_passthrough buf0 buf1 0x1c8
```

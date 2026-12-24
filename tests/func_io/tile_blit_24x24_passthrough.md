# 原色 24 × 24 圖塊繪製

`fd2_tile_blit_24x24_passthrough(src, dst, stride)`（`src/gfx/blittile.c`）把 24 × 24 的 RLE 精靈照原色畫進緩衝區。精靈取自遊戲檔 FDICON.B24（精靈快取由 `fd2_load_map_sprites_to_cache` 從這個檔讀入），目的緩衝區的原有內容取自 CH02 待命快照的戰場畫面，列距取呼叫者會傳的 0x1C8、0x140、0x18，都是遊戲的真實資料。

選的 6 張精靈、列距與它們涵蓋的路徑同 `tests/timing/tile_blit_24x24_passthrough.md`：連續填色、字面複製與跳過；長度 24 的字面複製；長度 24 的連續填色；四種命令都有、含 8 個隔點填色（另以列距 0x140 與 0x18 各一次）；全部透明；肖像第 0～2 張中最長的一張。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳該精靈在檔中的位移（位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，從原版快照複製戰場工作區畫面左上角起 24 列（0x2AC0 = 24 × 0x1C8 bytes，涵蓋三種列距寫到的範圍）。函式只寫不讀，但跳過與隔點填色略過的像素保留原有的畫面，精靈像素也可能是 0，所以以非零的真實畫面當初值，緩衝區的比對同時看出哪些像素被寫、哪些沒有。

函式沒有回傳值（原版結束時 EAX 留著最後讀到的 byte），不寫遊戲全域。

```funcio
snapshot idle 2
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
```

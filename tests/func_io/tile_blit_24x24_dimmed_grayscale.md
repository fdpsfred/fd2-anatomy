# 暗色圖塊繪製

`fd2_tile_blit_24x24_dimmed_grayscale(src, dst, stride)`（`src/gfx/blittile.c`）把 24 × 24 的 RLE 精靈畫進緩衝區，每個畫出的像素換成 `(來源像素 & 7) + 0x18`。精靈取自遊戲檔 FDICON.B24（精靈快取由 `fd2_load_map_sprites_to_cache` 從這個檔讀入），列距取兩個呼叫者傳的 0x1C8（`fd2_paint_char_sprite_at_world_pos`，0x12961）與 0x140（`fd2_render_recruitment_select_screen`，0x31FEF），都是遊戲的真實資料。

選的 6 張精靈與它們涵蓋的路徑同 `tests/timing/tile_blit_24x24_dimmed_grayscale.md`：連續填色、逐像素上色與長度 24 的跳過；長度 24 的逐像素上色；長度 24 的連續填色；四種命令都有、含 8 個隔點填色；全部透明；整個檔最長的一張。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳該精靈在檔中的位移（位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。畫出的像素落在 0x18～0x1F，都不為 0，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後一個像素與遮罩 7），不寫遊戲全域。

```funcio
snapshot idle 2
returns fd2_tile_blit_24x24_dimmed_grayscale void
case sprite1_fill_copy_skip
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x1c0b buf1 0x1c8
case sprite48_copy24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x6922 buf1 0x140
case sprite61_fill24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x7c35 buf1 0x1c8
case sprite72_spaced_fill
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x8eea buf1 0x140
case sprite468_transparent
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x32428 buf1 0x1c8
case sprite729_longest
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_dimmed_grayscale buf0+0x4ab1d buf1 0x1c8
```

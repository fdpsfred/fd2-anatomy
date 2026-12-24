# 法術命中標示圖塊繪製

`fd2_tile_blit_24x24_with_tint_offset(rle_stream, dst_buf, stride, color_base, tint_offset)`（`src/gfx/blittile.c`）把 24 × 24 的 RLE 精靈畫進緩衝區，每個畫出的像素換成 `((來源像素 + tint_offset) & 7) + color_base`。精靈取自遊戲檔 FDICON.B24（精靈快取由 `fd2_load_map_sprites_to_cache` 從這個檔讀入），色帶起點取 `data_fd2_animation_spell_overlay_blink_color_base_table` 中出現的值、旋轉量取呼叫者 `fd2_animate_spell_overlay_blink` 會傳的 0～7、列距是它傳的 0x1C8，都是遊戲的真實資料。

選的 6 張精靈與它們涵蓋的路徑同 `tests/timing/tile_blit_24x24_with_tint_offset.md`：連續填色、逐像素上色與長度 24 的跳過；長度 24 的逐像素上色；長度 24 的連續填色；四種命令都有、含 8 個隔點填色；全部透明；肖像第 0～2 張中最長的一張。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳該精靈在檔中的位移（位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。表中的色帶起點都不為 0，畫出的像素 `((來源 + 旋轉量) & 7) + 起點` 也都不為 0，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後一個像素與旋轉量），不寫遊戲全域。

```funcio
snapshot idle 2
returns fd2_tile_blit_24x24_with_tint_offset void
case sprite1_fill_copy_skip
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x1c0b buf1 0x1c8 0x20 7
case sprite48_copy24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x6922 buf1 0x1c8 0x08 6
case sprite61_fill24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x7c35 buf1 0x1c8 0xc8 5
case sprite72_spaced_fill
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x8eea buf1 0x1c8 0x10 4
case sprite468_transparent
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x32428 buf1 0x1c8 0x20 1
case sprite218_longest
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_tint_offset buf0+0x18422 buf1 0x1c8 0x08 0
```

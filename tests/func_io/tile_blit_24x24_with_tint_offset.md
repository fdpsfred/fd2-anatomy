# 法術命中標示圖塊繪製

`fd2_tile_blit_24x24_with_tint_offset(rle_stream, dst_buf, stride, color_base, tint_offset)`（`src/gfx/blittile.c`，原版 0x4DC34）把 24 × 24 的 RLE 精靈畫進緩衝區，每個畫出的像素換成 `((來源像素 + tint_offset) & 7) + color_base`。輸入都是遊戲的真實資料：

- 精靈取自遊戲檔 FDICON.B24，精靈快取由 `fd2_load_map_sprites_to_cache` 從這個檔讀入；
- 列距是唯一的呼叫者 `fd2_animate_spell_overlay_blink` 傳的 0x1C8；
- 色帶起點取呼叫者依法術查的表 `data_fd2_animation_spell_overlay_blink_color_base_table`（0x52006）中出現的四個值 0x08、0x10、0x20、0xC8；
- 旋轉量取呼叫者會傳的 0～7 之中的六個值。

選的 6 張精靈、色帶起點與旋轉量和計數規格 [`tests/timing/tile_blit_24x24_with_tint_offset.md`](../timing/tile_blit_24x24_with_tint_offset.md) 相同，真實資料沒有走到的情形也見該文件。案例名稱中的數字是精靈在檔中的編號（從 0 起算），各涵蓋：

- 精靈 1：連續填色、逐像素上色與長度 24 的跳過；
- 精靈 48：長度 24 的逐像素上色；
- 精靈 61：長度 24 的連續填色；
- 精靈 72：四種命令都有，含 8 個隔點填色；
- 精靈 468：全部透明，每列一個長度 24 的跳過；
- 精靈 218：呼叫者會畫的精靈（每個肖像的第 0～2 張）中資料最長的一張。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳該精靈在檔中的位移（檔案位移 6 的位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。這些案例畫出的像素值都不小於色帶起點，所以都不為 0，而跳過與隔點填色略過的像素保持 0，因此比對緩衝區內容時也比對到哪些像素沒有被寫。

函式沒有回傳值，不寫遊戲全域。原版結束時 AH 是旋轉量；AL 是最後一個像素，但精靈以跳過命令結尾時是那個命令 byte。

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

# 單色剪影圖塊繪製

`fd2_tile_blit_24x24_solid_color(src, dst, color_or_stride, unused_color)`（`src/gfx/blittile.c`，原版 0x4DDD7）把 24 × 24 的 RLE 精靈畫成單色剪影，填色是列距參數的低 byte。精靈取自遊戲檔 FDICON.B24，也就是遊戲讀進單位圖像快取 `data_fd2_map_sprite_cache`、再傳給這個函式的那些精靈。

選的 6 張精靈與列距和計數規格 [`tests/timing/tile_blit_24x24_solid_color.md`](../timing/tile_blit_24x24_solid_color.md) 相同，案例名稱中的數字是精靈在檔中的編號（從 0 起算）。每一張都有連續填色、逐 byte 填色與跳過，另外各涵蓋：

- 精靈 1：含一個長度 24 的跳過（整列透明）；
- 精靈 3：含 1 個隔 byte 填色；
- 精靈 7：含長度 24 的逐 byte 填色；
- 精靈 61：含一個長度 24 的連續填色；
- 精靈 72：含 8 個隔 byte 填色；
- 精靈 73：含 8 個隔 byte 填色與一個長度 24 的跳過。

案例沒有走到的情形，FDICON.B24 的 1680 張精靈也都沒有：長度大於 1 的隔 byte 填色（0x4DE1F 的 `LOOP` 跳回）、以隔 byte 填色結束的列（0x4DE25），以及命令減過頭而使剩餘欄數繞回的列。

列距取遊戲傳的兩種值：0x1C8（填色 0xC8）與 0x140（填色 0x40，只有 `fd2_animate_attack_hit_sequence` 在 0x1EA4F 傳入）。第 4 個參數函式不讀，案例用 `fd2_paint_char_sprite_at_world_with_mode` 的剪影模式轉傳的 0xFD；另一個呼叫者 `fd2_animate_status_effect_overlay_flicker` 傳的是依法術查表的值（0x1C34B）。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳精靈在檔中的位移（檔案位移 6 的位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。填色不為 0，跳過與隔 byte 填色略過的像素保持 0，所以比對緩衝區內容時也比對到哪些像素沒有被寫。

函式沒有回傳值，不寫遊戲全域。原版結束時 AH 是填色值；AL 也是填色值，但精靈以跳過命令結尾時是那個命令 byte。

```funcio
snapshot idle 2
returns fd2_tile_blit_24x24_solid_color void
case sprite1_skip24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x1c0b buf1 0x1c8 0xfd
case sprite3_spaced1
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x1f8e buf1 0x1c8 0xfd
case sprite7_copy24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x264f buf1 0x1c8 0xfd
case sprite61_fill24
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x7c35 buf1 0x1c8 0xfd
case sprite72_spaced8_stride140
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x8eea buf1 0x140 0xfd
case sprite73_spaced8_skip24_stride140
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_solid_color buf0+0x90cb buf1 0x140 0xfd
```

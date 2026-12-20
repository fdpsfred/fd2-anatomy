# 單色剪影圖塊繪製

`fd2_tile_blit_24x24_solid_color(src, dst, color_or_stride, unused_color)`（`src/gfx/blittile.c`）把 24×24 的 RLE 精靈畫成單色剪影，填色是列距參數的低 byte。精靈是遊戲檔 FDICON.B24 的真實資料，也就是遊戲讀進單位圖像快取 `data_fd2_portrait_sprite_cache`、傳給這個函式的那些精靈。

選的 6 張精靈與它們涵蓋的路徑同 `tests/timing/tile_blit_24x24_solid_color.md`：長度 24 的跳過、隔 byte 填色（1 個與 8 個）、長度 24 的逐 byte 填色、長度 24 的連續填色。列距照遊戲的兩種呼叫：0x1C8（填色 0xC8）與 0x140（填色 0x40）；第 4 個參數照呼叫者推入的 0xFD。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（`file`），呼叫時傳精靈在檔中的位移（檔案位移 6 的位移表的值）；函式只讀精靈本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀，跳過與隔 byte 填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著填色值與最後一個命令 byte），不寫遊戲全域。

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

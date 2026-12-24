# 城鎮清單面板頭像格繪製

`fd2_tile_blit_24x24_with_dialog_bg_fill(rle_stream, dst_buf, stride)`（`src/gfx/blittile.c`）把一張 24 × 24 的角色圖示畫進城鎮清單面板的頭像格，透明處填成面板底色 0x49。圖像取自遊戲檔 FDICON.B24，就是 `fd2_load_map_sprites_to_cache` 讀進頭像快取、呼叫者傳進來的圖像。

FDICON.B24 140 個頭像的第 0～2 張圖像四種命令都有用到（`tests/timing/tile_blit_24x24_with_dialog_bg_fill.md` 的解碼）。選的 9 張與計數規格相同（以頭像編號與畫格表示，括號內是圖像在檔案中的位移）：

- 頭像 85 第 2 張（0x6419D）：連續填色與逐像素複製最多；
- 頭像 6 第 0 張（0x8EEA）：隔點填色最多，四種命令都有；
- 頭像 13 第 0 張（0x119C9）：填底色最多；
- 頭像 18 第 2 張（0x18422）：最長（504 bytes）；
- 頭像 39 第 0 張（0x32428）：最短（24 bytes），只有填底色；
- 頭像 0 第 0、1、2 張（0x1A4A、0x1C0B、0x1DCD）：第一個頭像的三張動畫畫格；
- 頭像 139 第 2 張（0x9849A）：檔案中最後一個頭像的第 2 張。

列距照遊戲的呼叫，`SCREEN_PITCH`（0x140）。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（624010 bytes；函式只讀圖像本身），呼叫時傳「緩衝區 0 + 圖像的檔案位移」。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀，隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後讀進 AL 的值），不寫遊戲全域。

```funcio
snapshot idle 1
returns fd2_tile_blit_24x24_with_dialog_bg_fill void
case p85f2_fill_copy
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x6419d buf1 0x140
case p6f0_spaced_fill
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x8eea buf1 0x140
case p13f0_background
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x119c9 buf1 0x140
case p18f2_longest
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x18422 buf1 0x140
case p39f0_shortest
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x32428 buf1 0x140
case p0f0
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1a4a buf1 0x140
case p0f1
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1c0b buf1 0x140
case p0f2
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1dcd buf1 0x140
case p139f2_last
buf 0 file fd2_game_files/FDICON.B24
buf 1 zero
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x9849a buf1 0x140
```

# 城鎮清單面板頭像格繪製

`fd2_tile_blit_24x24_with_dialog_bg_fill(rle_stream, dst_buf, stride)`（`src/gfx/blittile.c`，原版 0x4DF4C）把一張 24 × 24 的角色圖示畫進城鎮清單面板的頭像格，透明處填成面板底色 0x49。圖像取自遊戲檔 FDICON.B24；遊戲中由 `fd2_load_map_sprites_to_cache` 把同樣的內容讀進地圖小圖快取，呼叫者再傳入快取中的圖像。

呼叫者只畫每個形態 12 張圖像中的第 0～2 張。選的 9 張與計數規格 [`tests/timing/tile_blit_24x24_with_dialog_bg_fill.md`](../timing/tile_blit_24x24_with_dialog_bg_fill.md) 相同，合起來涵蓋四種命令。案例名稱中 `p` 後面是形態編號，`f` 後面是第幾張，括號內是圖像在檔案中的位移，「最多」「最長」「最短」都是在 140 個形態的第 0～2 張中比較：

- 形態 85 第 2 張（0x6419D）：連續填色與逐像素複製最多；
- 形態 6 第 0 張（0x8EEA）：隔點填色最多（8 個，另有幾張同數），四種命令都有；
- 形態 13 第 0 張（0x119C9）：填底色最多（54 個，另有兩張同數）；
- 形態 18 第 2 張（0x18422）：最長（504 bytes）；
- 形態 39 第 0 張（0x32428）：最短（24 bytes，另有許多張同長），每列只有一個填底色命令，整張是空白的；
- 形態 0 第 0、1、2 張（0x1A4A、0x1C0B、0x1DCD）：第一個形態的三張動畫畫格；
- 形態 139 第 2 張（0x9849A）：最後一個形態的第 2 張，也是空白的。

真實資料沒有走到的情形：命令超出列尾而繞回的列、長度大於 1 的隔點填色，以及以隔點填色結束的列。

列距照遊戲的呼叫，五個呼叫點都傳 `SCREEN_PITCH`（0x140）。

緩衝區：

- 緩衝區 0：整個 FDICON.B24（624010 bytes；函式只讀圖像本身），呼叫時傳「緩衝區 0 + 圖像的檔案位移」。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。隔點填色略過的像素保持 0，而這 9 張圖像寫入的像素都不是 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 AL 留著最後一個命令 byte、像素值或底色 0x49），所以不比對 EAX；它也不寫遊戲全域。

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

# RLE 圖像三種模式繪製

`fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)`（`src/gfx/blitspr.c`）把 RLE 圖像以原色、剪影或疊色模式畫進緩衝區，並把圖像的寬度與列數存進 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows`。圖像是遊戲檔 BG.DAT、TAI.DAT 的真實資源（施法演出以這個函式畫它們），快照是 CH02 待命（函式不讀遊戲狀態，只需要能執行程式碼）。

選的 10 張圖像與它們涵蓋的路徑同 `tests/timing/rle_blit_sprite.md`：只有連續填色、連續填色與逐像素複製（長度到 64）、寬度 318、101 列、10 × 3 的空白圖像（只有跳過）、寬度 154 的地形底座（填色、複製與跳過）、用到隔點填色的三張、39 列的地形底座。座標與列距照施法演出的兩種呼叫：背景 (0, 0x32)、地形底座 (0xA4, 0x9D)，列距 0x140。每張各以三種 `palette_op` 一個案例：`0xFFFFFFFF` 原色、`0x21`（`HIT_FLASH_SILHOUETTE_COLOR`）剪影、`0x820`／`0x2B0`（施法演出受擊時的疊色，背景用前者、地形底座用後者）疊色；疊色的兩個值 bit 8～15 不同，旋轉量的加法也有兩種。

緩衝區：

- 緩衝區 0：整個 BG.DAT 或 TAI.DAT（`file`），呼叫時傳該資源在檔中的位移（檔頭位移表的值）；函式只讀圖像本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後一個像素或命令 byte），寫入的兩個遊戲全域由工具依名稱比對。

```funcio
snapshot idle 2
returns fd2_rle_blit_sprite void
case bg0_fill_only_passthrough
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xea 0 0x32 buf1 0x140 0xffffffff
case bg5_fill_copy_passthrough
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x6b22 0 0x32 buf1 0x140 0xffffffff
case bg34_width318_passthrough
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x59050 0 0x32 buf1 0x140 0xffffffff
case bg36_101rows_passthrough
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5d384 0 0x32 buf1 0x140 0xffffffff
case bg11_skip_only_passthrough
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x1e139 0 0x32 buf1 0x140 0xffffffff
case tai4_width154_passthrough
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x106 0xa4 0x9d buf1 0x140 0xffffffff
case tai17_spaced_fill_passthrough
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5582 0xa4 0x9d buf1 0x140 0xffffffff
case tai24_spaced_fill_passthrough
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x7a2a 0xa4 0x9d buf1 0x140 0xffffffff
case tai29_spaced_fill_passthrough
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x96a0 0xa4 0x9d buf1 0x140 0xffffffff
case tai32_39rows_passthrough
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xb45b 0xa4 0x9d buf1 0x140 0xffffffff
case bg0_fill_only_silhouette
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xea 0 0x32 buf1 0x140 0x21
case bg5_fill_copy_silhouette
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x6b22 0 0x32 buf1 0x140 0x21
case bg34_width318_silhouette
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x59050 0 0x32 buf1 0x140 0x21
case bg36_101rows_silhouette
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5d384 0 0x32 buf1 0x140 0x21
case bg11_skip_only_silhouette
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x1e139 0 0x32 buf1 0x140 0x21
case tai4_width154_silhouette
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x106 0xa4 0x9d buf1 0x140 0x21
case tai17_spaced_fill_silhouette
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5582 0xa4 0x9d buf1 0x140 0x21
case tai24_spaced_fill_silhouette
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x7a2a 0xa4 0x9d buf1 0x140 0x21
case tai29_spaced_fill_silhouette
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x96a0 0xa4 0x9d buf1 0x140 0x21
case tai32_39rows_silhouette
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xb45b 0xa4 0x9d buf1 0x140 0x21
case bg0_fill_only_tint
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xea 0 0x32 buf1 0x140 0x820
case bg5_fill_copy_tint
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x6b22 0 0x32 buf1 0x140 0x820
case bg34_width318_tint
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x59050 0 0x32 buf1 0x140 0x820
case bg36_101rows_tint
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5d384 0 0x32 buf1 0x140 0x820
case bg11_skip_only_tint
buf 0 file fd2_game_files/BG.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x1e139 0 0x32 buf1 0x140 0x820
case tai4_width154_tint
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x106 0xa4 0x9d buf1 0x140 0x2b0
case tai17_spaced_fill_tint
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x5582 0xa4 0x9d buf1 0x140 0x2b0
case tai24_spaced_fill_tint
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x7a2a 0xa4 0x9d buf1 0x140 0x2b0
case tai29_spaced_fill_tint
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0x96a0 0xa4 0x9d buf1 0x140 0x2b0
case tai32_39rows_tint
buf 0 file fd2_game_files/TAI.DAT
buf 1 zero
call fd2_rle_blit_sprite buf0+0xb45b 0xa4 0x9d buf1 0x140 0x2b0
```

# RLE 圖像三種模式繪製

`fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)`（`src/gfx/blitspr.c`，原版 0x4E63D）把 RLE 圖像以原色、剪影或疊色模式畫進緩衝區，並把圖像的寬度與列數存進 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`；後者每畫完一列減 1，結束時是 0。圖像取自遊戲檔 BG.DAT、TAI.DAT（施法演出畫的背景與地形底座）與 FIGANI.DAT（單位畫格），快照是 CH02 待命（函式不讀遊戲狀態，只需要能執行程式碼）。

選的 11 張圖像與 [`tests/timing/rle_blit_sprite.md`](../timing/rle_blit_sprite.md) 相同，案例名稱中 `bg`、`tai`、`figani` 後面的數字是資源在檔中的編號：

- BG.DAT 0：只有連續填色；
- BG.DAT 5：連續填色與逐像素複製，長度都到 64；
- BG.DAT 34：寬度 318；
- BG.DAT 36：101 列；
- BG.DAT 11：10 × 3 的空白圖像，只有跳過；
- TAI.DAT 4：寬度 154 的地形底座，有填色、複製與跳過；
- TAI.DAT 17、24、29：四種命令都有，隔點填色各 1、1、2 個；
- TAI.DAT 32：39 列的地形底座，四種命令都有，隔點填色 4 個；
- FIGANI.DAT 343 的第 11 個畫格（從 0 起算）：150 × 118，四種命令都有，隔點填色 23 個，長度 1～64。只有這張的隔點填色長度大於 1，隔點填色的迴圈（0x4E6BC、0x4E72F、0x4E7B1）會跑一圈以上。

案例沒有走到的情形：以隔點填色結束的列（0x4E6C5、0x4E738、0x4E7BA 的 `JMP`）、命令減過頭而使剩餘欄數繞回的列，以及寬度或列數為 0 的圖像。BG.DAT、TAI.DAT 與 FIGANI.DAT 的圖像都沒有這些情形。

座標與列距照遊戲的呼叫：背景 (0, 0x32)，地形底座 (0xA4, 0x9D)，單位畫格用它的畫格檔頭記的座標 (0x16, 0x20)，列距都是 0x140。每張各以三種 `palette_op` 一個案例：

- `0xFFFFFFFF`：原色，畫背景、地形底座與沒有被擊中的單位時傳的值；
- `0x21`（`HIT_FLASH_SILHOUETTE_COLOR`）：剪影，戰鬥與特殊攻擊演出在擊中目標的畫格用來畫目標；
- `0x820`（背景的案例）、`0x2B0`（地形底座與單位畫格的案例）：疊色，法術命中目標時，施法演出用來畫目標。每個像素寫成 `((來源 + bit 8～15) & 7) + bit 0～7`；`0x820` 加 8，色階不變，`0x2B0` 加 2，色階會移動。

這些演出以剪影與疊色畫的是 FIGANI.DAT 的單位畫格；背景與地形底座的案例只是借真實圖像走這兩種模式。

緩衝區：

- 緩衝區 0：整個 BG.DAT 或 TAI.DAT（`file`），呼叫時傳該資源在檔中的位移（檔頭位移表的值）；FIGANI.DAT 比緩衝區大，只取第 343 筆資源（`dat`），呼叫時傳圖像在資源中的位移，也就是畫格的位移 0xF87A 加上 9 bytes 的畫格檔頭。函式只讀圖像本身。
- 緩衝區 1：目的緩衝區，清零；函式只寫不讀。這些案例寫入的像素都不是 0，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 的最低 byte 留著最後一個像素或命令 byte），所以不比 EAX；寫入的兩個遊戲全域由工具依名稱比對。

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
case figani343_long_spaced_fill_passthrough
buf 0 empty
buf 1 zero
dat fd2_game_files/FIGANI.DAT 343 buf0
call fd2_rle_blit_sprite buf0+0xf883 0x16 0x20 buf1 0x140 0xffffffff
case figani343_long_spaced_fill_silhouette
buf 0 empty
buf 1 zero
dat fd2_game_files/FIGANI.DAT 343 buf0
call fd2_rle_blit_sprite buf0+0xf883 0x16 0x20 buf1 0x140 0x21
case figani343_long_spaced_fill_tint
buf 0 empty
buf 1 zero
dat fd2_game_files/FIGANI.DAT 343 buf0
call fd2_rle_blit_sprite buf0+0xf883 0x16 0x20 buf1 0x140 0x2b0
```

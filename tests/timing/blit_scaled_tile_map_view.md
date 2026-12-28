# 縮放戰場地圖一格的逐次呼叫計數

從 CH02 待命快照直接呼叫 `fd2_blit_scaled_tile_map_view(src_cx_fp, src_cy_fp, scale, tile_data_table)`（`src/gfx/blittile.c`，原版 0x1F558）。它是時序敏感的一般 C 函式：戰場總覽的 13 格縮放動畫每格呼叫一次，畫格之間沒有等待（0x2014A-0x201C5、0x20309-0x20386）；每格除了它，只有一次把 64000 byte 搬到 VGA 的 `memmove`，所以動畫執行的指令大部分是它的。

十次都是兩個呼叫者在這張快照的狀態下會傳的值。地圖是 27 × 21 格，視窗原點是 (10, 13)、大小是 13 × 8 格，所以視窗中心是 (50688, 52224)、地圖中心是 (41472, 32256)（0xC00 是一格）。

- 前七次是 `fd2_open_tactical_overview_zoom` 開場的 frame = 1～7：中心從視窗中心往地圖中心移動 (frame + 1) / 8，步長是 0x280 × frame / 7 + 0x80，除法都捨去小數。0x280 是高度不超過 40 格的地圖用的值（0x20055）。結束的 6 格用 frame = 6～1 的同一組值。
- 後三次是 `fd2_cast_earthquake_spell_with_screen_shake` 慢速抖動的三格（0x2166C-0x216D0，偏移與步長的初值在 0x52096）：視窗中心加上 (0x80, 0x80)、(0, 0)、(−0x80, 0x80)，步長 0x83、0x80、0x7D。

這些值讓每個條件跳躍的兩個方向都走到：左上角的來源座標除以一格的餘數，y（0x1F5C9）與 x（0x1F5D5）都有負的與不是負的，地圖四邊之外都有跳過的列（0x1F6C8、0x1F6D4）與像素（0x1F61C、0x1F624）。

圖塊指標表放在測試緩衝區 0 的 0x100 起，內容為 0：地圖左邊之外的項也會被讀取，在第 0 列時位於表的前面。表項只變成讀取像素的位址，像素的值只被複製（0x1F63C-0x1F63E），都不影響執行的指令。`memset`（0x375C0）照常執行並計入，它的指令數還取決於工作畫面位址除以 32 的餘數（0x3DD16、0x3DD4B），兩邊的快照都是 0x18；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_scaled_tile_map_view` | 第 1～3 個參數、地圖寬與高的值 | 分支只看來源座標與地圖寬高（0x1F61A-0x1F624、0x1F645、0x1F67B、0x1F6C3-0x1F6D4），座標由這三個參數算出（0x1F569-0x1F5DE），列數與欄數固定（0x1F612、0x1F69D）；第 4 個參數只是讀取的位址 |

```timing
snapshots idle 2
call fd2_blit_scaled_tile_map_view 48384 47232 219 buf0+0x100   # zoom, frame = 1
call fd2_blit_scaled_tile_map_view 47232 44736 310 buf0+0x100   # frame = 2
call fd2_blit_scaled_tile_map_view 46080 42240 402 buf0+0x100   # frame = 3
call fd2_blit_scaled_tile_map_view 44928 39744 493 buf0+0x100   # frame = 4
call fd2_blit_scaled_tile_map_view 43776 37248 585 buf0+0x100   # frame = 5
call fd2_blit_scaled_tile_map_view 42624 34752 676 buf0+0x100   # frame = 6
call fd2_blit_scaled_tile_map_view 41472 32256 768 buf0+0x100   # frame = 7
call fd2_blit_scaled_tile_map_view 50816 52352 131 buf0+0x100   # slow shake, j = 0
call fd2_blit_scaled_tile_map_view 50688 52224 128 buf0+0x100   # j = 1
call fd2_blit_scaled_tile_map_view 50560 52352 125 buf0+0x100   # j = 2
track fd2_blit_scaled_tile_map_view arg0:v arg1:v arg2:v mem:data_fd2_battle_map_width_tiles+0:4 mem:data_fd2_battle_map_height_tiles+0:4
```

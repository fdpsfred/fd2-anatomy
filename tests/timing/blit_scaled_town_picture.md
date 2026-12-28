# 城鎮畫面縮放一格的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `fd2_blit_scaled_town_picture(src_cx, src_cy, src_bitmap, scale_fp_step)`（`src/gfx/blittile.c`，原版 0x2FB9F）。它是時序敏感的一般 C 函式：進入與離開城鎮設施的縮放動畫，每個畫格呼叫它一次，畫格之間沒有等待。每格除了它，只有一次把 64000 byte 搬到 VGA 的 `memmove` 與一次設定 256 色的調色盤，所以動畫執行的指令大部分是它的。

前六次是呼叫者會傳的值。四個呼叫者都以畫格 i 算出參數：進入的 `fd2_enter_town_facility`（0x2D1CB-0x2D227）i 由 1 到 10，離開的 `fd2_run_town_shop_menu`（0x2E5EB-0x2E647）、`fd2_run_town_tavern_menu`（0x2FEE9-0x2FF45）與 `fd2_run_town_church_menu`（0x3095F-0x309BB）i 由 10 到 0。步長是 0x80 − 9 × i，中心是 ((x 表值 − 0x96) × i / 10) × 0x80 + 0x5000 與 ((y 表值 − 0x64) × i / 10) × 0x80 + 0x3200，除法捨去小數。x、y 表值是設施在城鎮畫面上的位置（0x52635 與 0x52647，各 18 筆）。

- i = 0：1:1，整張來源剛好填滿輸出，沒有跳過的列與欄。
- 表值 (10, 10)，i = 1、5、10：來源的左邊與上邊在畫面外，跳過的列（0x2FC35）與欄（0x2FC5D）隨放大倍率增加。
- 表值 (196, 8)，i = 10：只有來源的上邊在畫面外，有跳過的列，沒有跳過的欄。
- 表值 (59, 163)，i = 10：整個輸出都在來源內，沒有跳過的列與欄；中心靠近來源的左下。

呼叫者的值走不到來源的下邊與右邊之外（0x2FC3F、0x2FC65 的 `JGE`）：18 筆表值配上每一個 i 都不會超出。所以最後一次以步長 0x100（縮小一半）、中心在畫面中央直接呼叫，四邊都有跳過的列與欄；遊戲不會傳這組值。七次合起來，函式內每個條件跳躍的兩個方向都走到。

來源是測試緩衝區 0，內容為 0：像素的值只被複製（0x2FC76-0x2FC79），不影響執行的指令。`memset`（0x375C0）照常執行並計入，它的指令數還取決於工作畫面位址除以 32 的餘數（0x3DD16、0x3DD4B），兩邊的快照都是 0x18。沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_scaled_town_picture` | 第 1、2、4 個參數的值 | 分支只看來源座標（0x2FC30-0x2FC3F、0x2FC5B-0x2FC65），座標由這三個參數算出（0x2FBAF-0x2FBD2、0x2FBF5、0x2FC4E），輸出的列數與欄數固定（0x2FC07、0x2FC53）；第 3 個參數只是讀取的位址 |

```timing
snapshots idle 2
call fd2_blit_scaled_town_picture 20480 12800 buf0 128   # i = 0
call fd2_blit_scaled_town_picture 18688 11648 buf0 119   # (10, 10), i = 1
call fd2_blit_scaled_town_picture 11520 7040 buf0 83     # (10, 10), i = 5
call fd2_blit_scaled_town_picture 2560 1280 buf0 38      # (10, 10), i = 10
call fd2_blit_scaled_town_picture 26368 1024 buf0 38     # (196, 8), i = 10
call fd2_blit_scaled_town_picture 8832 20864 buf0 38     # (59, 163), i = 10
call fd2_blit_scaled_town_picture 20480 12800 buf0 256   # all four edges
track fd2_blit_scaled_town_picture arg0:v arg1:v arg2:x arg3:v
```

# 姿勢縮放一格的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `fd2_blit_scaled_chapter_pose(src_cx, src_cy, src_bitmap, scale_fp_step)`（`src/gfx/blittile.c`，原版 0x2FB9F）。它是時序敏感的一般 C 函式：四個呼叫者的縮放動畫每個畫格呼叫一次，畫格之間沒有等待，動畫的長度由它的指令數決定。

前六次是呼叫者會傳的值。呼叫者以 i（進入時 1～10，離開時 10～0）算出參數（`fd2_chapter_transition_with_intro` 0x2D1CB-0x2D222、`fd2_run_chapter_intro_menu_main` 0x2E5EB-0x2E648）：步長 0x80 − 9 × i，中心是 ((x 表值 − 0x96) × i / 10) × 0x80 + 0x5000 與 ((y 表值 − 0x64) × i / 10) × 0x80 + 0x3200。

- i = 0：1:1，整張來源剛好填滿輸出，沒有跳過的列與欄。
- 表值 (10, 10)，i = 1、5、10：來源的左邊與上邊在畫面外，跳過的列（0x2FC35）與欄（0x2FC5D）隨放大倍率改變。
- 表值 (242, 31)，i = 10：只有上邊在來源外。
- 表值 (59, 163)，i = 10：整個輸出都在來源內。

呼叫者的值走不到來源的下邊與右邊（0x2FC3F、0x2FC65 的 `JGE`），所以最後一次以步長 0x100（縮小一半）、中心在畫面中央直接呼叫，四邊都有跳過的列與欄。

來源是測試緩衝區 0，內容為 0：像素的值只被複製（0x2FC76-0x2FC79），不影響執行的指令。`memset`（0x375C0）照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_scaled_chapter_pose` | 第 1、2、4 個參數的值 | 分支只看來源座標（0x2FC30-0x2FC3F、0x2FC5B-0x2FC65），座標由這三個參數算出（0x2FBAF-0x2FBD2、0x2FBF5、0x2FC4E）；第 3 個參數只是讀取的位址 |

```timing
snapshots idle 2
call fd2_blit_scaled_chapter_pose 20480 12800 buf0 128   # i = 0
call fd2_blit_scaled_chapter_pose 18688 11648 buf0 119   # (10, 10), i = 1
call fd2_blit_scaled_chapter_pose 11520 7040 buf0 83     # (10, 10), i = 5
call fd2_blit_scaled_chapter_pose 2560 1280 buf0 38      # (10, 10), i = 10
call fd2_blit_scaled_chapter_pose 32256 3968 buf0 38     # (242, 31), i = 10
call fd2_blit_scaled_chapter_pose 8832 20864 buf0 38     # (59, 163), i = 10
call fd2_blit_scaled_chapter_pose 20480 12800 buf0 256   # all four edges
track fd2_blit_scaled_chapter_pose arg0:v arg1:v arg2:x arg3:v
```

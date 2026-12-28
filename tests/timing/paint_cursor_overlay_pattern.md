# 游標與範圍框繪製的逐次呼叫計數

`fd2_paint_cursor_overlay_pattern()`（`src/gfx/rndscene.c`，原版 0x122DC）依游標疊圖模式，以游標格為中心畫 1、5、13 或 21 個游標精靈，或把游標格的 `range_mark` 寫成 0（標成範圍內），其他值什麼都不做。執行的指令只取決於 `data_fd2_battle_cursor_overlay_mode`：0x122E6、0x122FC、0x12309、0x12385、0x124B8、0x126D0 依序與 1～6 比較，各分支之內沒有條件跳躍；游標座標只當成引數（0x122F1、0x12376 等）或用來算格子的位址（0x126D9-0x126F1）。沒有參數。

函式只讀遊戲全域，用一張快照（CH01 待命）；每個驅動呼叫之前以 `set` 寫入模式，每一條路徑至少一次。這些值都是遊戲執行中會出現的：

- 0：不畫（例如過場與換回合時，0x3238A、0x1A5F0），六個比較都不相等，0x126D7 跳到 0x126F6 返回；
- 1：平常的游標；
- 2～5：效果範圍 0～3；
- 6：把游標格的 `range_mark` 寫成 0（電腦使用直線範圍的道具時，0x151DD）；
- 7、9、11：碎岩術、地震術、裂地術的範圍值 5、7、9 加 2，與 0 走同一條路徑。電腦施放時寫入這個值（0x153AA-0x153B1，不檢查範圍），隨後移動游標就會畫到。玩家施放時也會寫入（0x1D181-0x1D188），但這三個法術的施放距離是 0，在畫任何畫格之前就改成 1（0x1D36E）。

`fd2_blit_24x24_at_window_relative_pos` 設為 `stub`：它沒有回傳值，也有自己的規格（[`blit_24x24_at_window_relative_pos.md`](blit_24x24_at_window_relative_pos.md)）。這份規格只數本函式自己的指令（含每個 `CALL` 前的推入、之後的清堆疊，以及各分支之間共用尾段的 `JMP`）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_paint_cursor_overlay_pattern` | `mem:data_fd2_battle_cursor_overlay_mode+0:4` | 0x122E6 到 0x126D0 的六個比較讀的都是這個 dword，是僅有的條件；游標座標、地圖寬與 tile map 指標只影響引數與寫入的位址 |

```timing
snapshots idle 1
set data_fd2_battle_cursor_overlay_mode 0x00 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x01 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x02 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x03 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x04 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x05 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x06 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x07 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x09 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
set data_fd2_battle_cursor_overlay_mode 0x0B 0x00 0x00 0x00
call fd2_paint_cursor_overlay_pattern
stub fd2_blit_24x24_at_window_relative_pos
track fd2_paint_cursor_overlay_pattern mem:data_fd2_battle_cursor_overlay_mode+0:4
```

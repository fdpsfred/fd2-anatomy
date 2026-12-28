# CH24 背景往下捲的逐次呼叫計數

從 CH24 待命計時快照直接呼叫 `fd2_scroll_map_bg_down_by_rows(rows)`（`src/dialog/dialog.c`，原版 0x24D22）。快照中 0x53AFF 已指向載入好的 312 × 192 森林圖（0x107DD-0x1081B）。

驅動照遊戲的用法：先把每次捲動的列數寫成初值 1，以參數 0 捲動一次（戰場中每次 tick 改變時的 0x120AF、載入背景後的 0x1083B）；接著依 `fd2_chapter_24_end` 的順序，以 2～9（0x24C82）與 10～14（0x24CF3）設定列數，每設定一次就以參數 0 捲動一次。兩條路徑都走到：非 0 時只存下低 byte（0x24D35-0x24D40），0 時搬移整張圖（0x24D41-0x24DF1），逐列搬移的迴圈是 192 − N 次（N 是列數）。

時序敏感的是戰場的重繪迴圈：每次 BIOS tick 改變時整張背景搬移一次。`memmove` 照常執行並計入；沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

替身：

| 函式 | 效果 | 理由 |
| --- | --- | --- |
| `malloc` | 回傳測試緩衝區 0 | 0x24D4F 配置 N × 0x138 byte 的暫存區；CRT 逐一走訪空閒區塊（0x3D2A5-0x3D2C0），執行的指令取決於快照當時的 heap，不在指紋之內。回傳值沒有檢查（0x24D57）。暫存區在哪裡也不影響計數：它不與圖重疊時，`memmove` 都由前往後搬，來源位址比目的位址低時才多執行 3 條指令（0x373D8-0x373DD）；存入暫存區（0x24D7E）與搬回圖的頂端（0x24DDE）方向相反，兩次中恰好有一次多這 3 條，合計相同 |
| `free` | 不執行 | 0x24DE7 釋放暫存區；測試緩衝區不是 heap 的區塊 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_scroll_map_bg_down_by_rows` | `rows` 的值、`data_fd2_graphics_map_bg_scroll_row_count` 的 1 byte | 0x24D2E 只看參數是不是 0；捲動時的長度與迴圈次數只由列數決定（0x24D48、0x24D60、0x24D86-0x24D94、0x24DD0）。圖的內容只被複製，不影響執行的指令 |

```timing
snapshots idle 24
set data_fd2_graphics_map_bg_scroll_row_count 0x01
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 2
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 3
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 4
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 5
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 6
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 7
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 8
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 9
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 10
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 11
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 12
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 13
call fd2_scroll_map_bg_down_by_rows 0
call fd2_scroll_map_bg_down_by_rows 14
call fd2_scroll_map_bg_down_by_rows 0
stub malloc eax=buf0
stub free
track fd2_scroll_map_bg_down_by_rows arg0:v mem:data_fd2_graphics_map_bg_scroll_row_count+0:1
```

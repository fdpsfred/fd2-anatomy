# 傳送門開啟動畫的逐次呼叫計數

`fd2_animate_warp_portal_open_at(tile_x, tile_y, snapshot)`（`src/spell/spellcin.c`，原版 0x22470）是時序敏感的一般 C 函式：11 個畫格，每格畫完後等 1 個 BIOS tick（0x2252E-0x22530），所以格長是繪製時間向上取整到 tick 邊界。每格依序把工作區從快照還原（`memmove` 0x25680 byte）、以 `fd2_blit_sprite_with_decoded_pixels` 畫這一格的傳送門精靈（精靈表的第 0x72～0x7C 項）、重畫單位、以 `fd2_blit_rectangle` 把戰場視窗拷到畫面。除了下表列出的等待與重畫單位，都照常執行並計入。

驅動：從 CH02 待命快照直接呼叫兩次，圖塊取戰場視窗中欄 6、列 4 的格子（從 0 起算）與左上角的格子。精靈表 `data_fd2_resource_effect_sheet_ptr` 是 `main` 在遊戲啟動時載入的（0x25D2E），快照中已經有。每次呼叫都把 11 個畫格的精靈各畫一次，本函式沒有走不到的路徑。

第 3 個參數傳測試緩衝區 0（內容全 0）：函式只把它整塊複製進工作區，精靈解碼與拷貝都不看目的地原有的內容（0x4E87B-0x4E88E、0x373FE-0x37411）。這個緩衝區的位址比工作區高，所以 `memmove` 走來源較高的路徑（0x373D6）；遊戲中的快照由唯一的呼叫者 `fd2_animate_warp_teleport_char` 以 `malloc` 配置（0x22283），位址比工作區低時每次還原多三條指令（0x373D8-0x373DD），這份規格沒有走到。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `fd2_composite_all_chars_overlay` | 無 | 每格重畫全部存活的單位（0x224FD），工作量隨兩邊快照不同的動畫相位改變；它自己的計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責。它沒有回傳值，之後的路徑也不看它畫在工作區的像素 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_warp_portal_open_at` | 第幾個驅動呼叫 | 本函式唯一的條件跳躍是固定 11 次的迴圈（0x22539-0x2253C），每格的精靈只由格數決定（0x22489-0x22496）。圖塊座標只決定精靈的寫入位址（0x224AF-0x224E9）；快照只是 `memmove` 的來源，兩邊都是測試緩衝區 0。三個參數都不影響兩邊的路徑是否相同，所以不列入指紋 |

```timing
snapshots idle 2
call fd2_animate_warp_portal_open_at *data_fd2_battle_view_window_origin_x+6 *data_fd2_battle_view_window_origin_y+4 buf0
call fd2_animate_warp_portal_open_at *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y buf0
marker fd2_wait_n_bios_ticks
stub fd2_composite_all_chars_overlay
track fd2_animate_warp_portal_open_at drv arg0:x arg1:x arg2:x
```

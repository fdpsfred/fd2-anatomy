# 傳送門開啟動畫的逐次呼叫計數

`fd2_animate_warp_portal_open_at(tile_x, tile_y, snapshot)`（`src/spell/spellcin.c`，原版 0x22470）是時序敏感的一般 C 函式：11 個畫格，每格等 1 個 BIOS tick（0x22530），格長是繪製時間取整到 tick 邊界。每格把工作區從快照還原（`memmove` 0x25680 byte）、畫傳送門精靈（`fd2_blit_sprite_with_decoded_pixels`）、重畫全部單位、把戰場視窗拷到畫面（`fd2_blit_rectangle`）；除了重畫單位都照常執行並計入。

驅動：從 CH02 待命快照直接呼叫兩次，圖塊取視窗內的兩格。第 3 個參數傳測試緩衝區 0（內容全 0）：函式只把它整塊複製進工作區，精靈解碼與拷貝都不看目的地原有的內容。精靈表 `data_fd2_resource_portrait_sheet_ptr` 是遊戲啟動時載入、快照中已經在的那一張。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `fd2_composite_all_chars_overlay` | 無 | 每格重畫全部單位（0x224FD），工作量隨兩邊快照不同的動畫相位改變；它自己的計數由 `composite_all_chars_overlay.md` 負責，沒有回傳值 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_warp_portal_open_at(tile_x, tile_y, snapshot)` | 第幾個驅動呼叫 | 唯一的條件跳躍是固定 11 次的迴圈（0x22539-0x2253C）；圖塊座標只決定寫入的位址（0x224AF-0x224E9），快照只是 `memmove` 的來源，都不影響路徑 |

```timing
snapshots idle 2
call fd2_animate_warp_portal_open_at *data_fd2_battle_view_window_origin_x+6 *data_fd2_battle_view_window_origin_y+4 buf0
call fd2_animate_warp_portal_open_at *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y buf0
marker fd2_wait_n_bios_ticks
stub fd2_composite_all_chars_overlay
track fd2_animate_warp_portal_open_at drv arg0:x arg1:x arg2:x
```

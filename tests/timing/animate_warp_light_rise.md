# 傳送光柱動畫的逐次呼叫計數

`fd2_animate_warp_light_rise(tile_x, tile_y, snapshot, circle_x, circle_y, portal_sprite)`（`src/spell/spellcin.c`，原版 0x22547）是時序敏感的一般 C 函式：6 個畫格，每格只等固定的 `delay(10)`（0x2262C），格長是繪製時間加 10 毫秒。開頭先以 `fd2_blit_sprite_with_decoded_pixels` 把傳送門精靈畫進快照（0x225A3）；之後每格把工作區從快照還原（`memmove` 0x25680 byte），以 `fd2_render_filled_circle_band_anim` 重畫單位並替圓與圓以上的帶狀區換色，再以 `fd2_blit_rectangle` 把戰場視窗拷到畫面。除了下表列出的等待與重畫單位，都照常執行並計入。

驅動：從 CH02 待命快照直接呼叫兩次，引數照唯一的呼叫者 `fd2_animate_warp_teleport_char` 的算法：圓心是游標在視窗中的欄 × 24 + 12、列 × 24 + 15（0x222EA-0x22302），精靈是精靈表的第 0x7C 項（0x222D9-0x222E6）。精靈表 `data_fd2_resource_effect_sheet_ptr` 與換色表 `data_fd2_graphics_palette_remap_tables_base` 都是 `main` 在遊戲啟動時載入的（0x25D2E、0x25CC6）。

| 呼叫 | 涵蓋 |
| --- | --- |
| 圓心（0x9C, 0x6F） | 視窗中欄 6、列 4 的格子（從 0 起算），帶狀區左右都不裁切；起始列每格往上移 22 列 |
| 圓心（0xC, 0xF） | 視窗左上角的格子，圓與帶狀區在左端裁切（0x21A95、0x220BC）；起始列每格只往上移 3 列，第一格的起始列就是圓心列，帶狀區的迴圈一次都不跑（0x220FF） |

右端裁切與圓的下端被結束列截斷的情形在這裡沒有走到，由 [`render_filled_circle_band_anim.md`](render_filled_circle_band_anim.md) 的呼叫涵蓋。

快照傳測試緩衝區 0（初值全 0）：函式只在上面畫一個精靈、再整塊複製進工作區，精靈解碼與拷貝都不看目的地原有的內容（0x4E87B-0x4E88E、0x373FE-0x37411）。這個緩衝區的位址比工作區高，所以 `memmove` 走來源較高的路徑（0x373D6）；遊戲中的快照由 `malloc` 配置（0x22283），位址比工作區低時每次還原多三條指令（0x373D8-0x373DD），這份規格沒有走到。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等（0x3DCFB-0x3DD02），模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_wait_n_bios_ticks` | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動；最後一格之後呼叫兩次（0x2263F、0x22649） |
| `fd2_composite_all_chars_overlay` | 無 | `fd2_render_filled_circle_band_anim` 每格以它重畫全部存活的單位（0x22077），工作量隨兩邊快照不同的動畫相位改變；它自己的計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責。它沒有回傳值，之後的路徑也不看它畫在工作區的像素 |

原版以 0x22651 的 `JMP` 進入 `fd2_roll_stat_gain_and_show_message` 的共用結尾（0x1E5B9），重建版是自己的結尾，少這一條，所以規格寫 `epilogue`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_warp_light_rise` | 第 4、5 個參數的值（圓心） | 本函式唯一的條件跳躍是固定 6 次的迴圈（0x22635-0x22637）；圓心決定換色的起始列、列數與裁切（0x225DD-0x225F6），半徑、結束列與拷貝的大小都是常數（0x225D8、0x225EF、0x225FE-0x2261D）。圖塊座標只決定精靈的寫入位址（0x2255D-0x22594），快照只是繪製的目的地與 `memmove` 的來源，兩邊都是測試緩衝區 0；精靈固定是同一個 |

```timing
snapshots idle 2
call fd2_animate_warp_light_rise *data_fd2_battle_view_window_origin_x+6 *data_fd2_battle_view_window_origin_y+4 buf0 0x9c 0x6f *data_fd2_resource_effect_sheet_ptr+[*data_fd2_resource_effect_sheet_ptr+0x1f6]
call fd2_animate_warp_light_rise *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y buf0 0xc 0xf *data_fd2_resource_effect_sheet_ptr+[*data_fd2_resource_effect_sheet_ptr+0x1f6]
marker delay
stub fd2_wait_n_bios_ticks
stub fd2_composite_all_chars_overlay
track fd2_animate_warp_light_rise arg0:x arg1:x arg2:x arg3:v arg4:v arg5:x
epilogue fd2_animate_warp_light_rise
```

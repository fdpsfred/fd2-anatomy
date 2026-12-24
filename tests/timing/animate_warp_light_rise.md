# 傳送光柱動畫的逐次呼叫計數

`fd2_animate_warp_light_rise(tile_x, tile_y, snapshot, circle_x, circle_y, portal_sprite)`（`src/spell/spellcin.c`，原版 0x22547）是時序敏感的一般 C 函式：6 個畫格，每格只等固定的 `delay(10)`（0x2262C），格長是繪製時間加 10 毫秒。每格把工作區從快照還原（`memmove` 0x25680 byte）、以換色表重畫圓與圓以上的帶狀區（`fd2_render_filled_circle_band_anim`）、把戰場視窗拷到畫面（`fd2_blit_rectangle`）；這些都照常執行並計入，開頭畫傳送門精靈的 `fd2_blit_sprite_with_decoded_pixels` 也是。

驅動：從 CH02 待命快照直接呼叫兩次，引數照唯一的呼叫者 `fd2_animate_warp_teleport_char` 的算法（圓心是游標格 × 0x18 加 0xC、0xF，0x222EA-0x22302；精靈是第 0x7C 項，0x222D9-0x222E6）：第 1 次是視窗內第 (6, 4) 格，第 2 次是左上角的格，帶狀區在左端裁切，每格往上只多 3 列。快照傳測試緩衝區 0（內容全 0）：函式只在上面畫一個精靈、再整塊複製進工作區，精靈解碼與拷貝都不看目的地原有的內容。精靈表 `data_fd2_resource_effect_sheet_ptr` 與換色表 `data_fd2_graphics_palette_remap_tables_base` 都是遊戲啟動時載入的。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_wait_n_bios_ticks` | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動；最後一格之後呼叫兩次（0x2263F、0x22649） |
| `fd2_composite_all_chars_overlay` | 無 | `fd2_render_filled_circle_band_anim` 每格重畫全部單位，工作量隨兩邊快照不同的動畫相位改變；它自己的計數由 `composite_all_chars_overlay.md` 負責，沒有回傳值 |

原版以 0x22651 的 `JMP` 進入 `fd2_roll_stat_gain_and_show_message` 的共用結尾（0x1E5B9），重建版是自己的結尾，少這一條（`epilogue`）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_warp_light_rise(tile_x, tile_y, snapshot, circle_x, circle_y, portal_sprite)` | 圓心的兩個座標 | 本函式唯一的條件跳躍是固定 6 次的迴圈（0x22635-0x22637）；圓心決定畫圓的函式畫幾列、怎麼裁切（0x225DD-0x225F6）。圖塊座標只決定精靈的寫入位址（0x2255D-0x22594），快照只是繪製的目的地與 `memmove` 的來源，精靈固定是同一個 |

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

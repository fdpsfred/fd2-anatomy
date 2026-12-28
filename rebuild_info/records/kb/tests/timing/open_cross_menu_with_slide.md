# tests/timing/open_cross_menu_with_slide.md

判斷者：agent
commit：a93069d22

## L3-3 1:107681b10d35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的所在檔案、位址與兩個參數 | src src/ui_menu/menucfg.c:125-192 fd2_open_cross_menu_with_slide；ghidra 0x1741C fd2_open_cross_menu_with_slide | 保留 |  |
| 4 格之間沒有等待 | ghidra 0x1757C-0x175A7, 0x174F4-0x17578 fd2_open_cross_menu_with_slide | 保留 |  |
| 自己的路徑只有游標格上有沒有單位這個條件，兩層迴圈各固定 4 次 | ghidra 0x17431-0x17436, 0x17534-0x17544, 0x174EC, 0x1757C-0x17581 fd2_open_cross_menu_with_slide | 修改 | 原寫「執行的路徑只有一個條件」；計數含照常執行的 callee，它們另有條件，改成「它自己的路徑」 |

## L5-5 1:2c7ff9a52778

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從補拍快照呼叫兩次，參數是選單自己的兩個陣列 | ghidra 0x16F8D-0x16FA9 fd2_field_command_menu_loop；src src/ui_menu/menu.c:35-50；run 以 `timing.py` 的解析程式從原版快照取 `frame:` 兩項：指到的內容是 7、5、6、4 與 0、0、0、0，等於 `sprite_groups`、`slot_disabled` 的初值 | 保留 |  |

## L7-10 4:417fd003483b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫 0：游標在第 21、14 格，沒有單位 | run 讀原版快照：游標地圖座標 21、14，畫面座標 11、1；run 以 x86 模擬器從原版快照執行規格，`fd2_paint_char_sprite_at_world_pos` 沒有被呼叫 | 保留 |  |
| 呼叫 1：游標左移一格，0 號單位在這格，每格重畫 | run 讀原版快照：0 號單位在 20、14，視窗原點 10、13；run 以 x86 模擬器從原版快照執行規格，`fd2_paint_char_sprite_at_world_pos` 從 0x17544 被呼叫 4 次 | 保留 |  |

## L12-12 1:59f7b89a859b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式的路徑取決於 BIOS tick 與隨 tick 推進的全域 | ghidra 0x12987-0x129E1 fd2_tick_map_anim_phases；ghidra 0x11EFF-0x11F1E, 0x1210F-0x12164 fd2_composite_battle_tile_map；ghidra 0x127F1-0x12810, 0x128FC-0x1291E fd2_paint_char_sprite_at_world_pos | 修改 | 原寫兩邊快照的值「不同」，實際是隨拍攝時刻而定，改成「可能不同」 |
| `fd2_composite_all_chars_overlay` 逐一呼叫重畫單位的函式，所以設為替身 | ghidra 0x127B9-0x127D9 fd2_composite_all_chars_overlay | 修改 | 原來沒有寫它為什麼設為替身 |
| 其他三個各有自己的計數規格 | repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_all_chars_overlay.md；repo tests/timing/paint_char_sprite_at_world_pos.md | 保留 |  |
| 四個函式沒有回傳值，沒有分支看結果 | ghidra 0x1749D-0x174A2, 0x174C2-0x174D4, 0x17544-0x1755B fd2_open_cross_menu_with_slide | 保留 |  |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x1741C-0x175A7 fd2_open_cross_menu_with_slide；run 以 x86 模擬器從原版快照執行規格並記錄進入的函式：沒有等待 tick 的函式，兩個呼叫都返回 | 保留 |  |

## L14-18 4:268820a946aa

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其餘被呼叫的函式照常執行並計入；選項精靈在上、左、右、下 | ghidra 0x17495, 0x174DF, 0x174E7, 0x1752B, 0x17570, 0x175A0 fd2_open_cross_menu_with_slide；ghidra 0x1743F-0x1746A fd2_open_cross_menu_with_slide；run 以自寫的 Unicorn 腳本從原版 `battle_field_menu.md` 快照執行規格的 2 個驅動呼叫：列出的都執行到 | 修改 | 原寫「四角的精靈」；四個選項排成十字，不在四角 |
| 沒有音效驅動，播音效的函式在第一個檢查就返回 | ghidra 0x25AA4-0x25AAB fd2_play_sfx_with_handle；run 讀原版快照：`data_fd2_audio_sfx_driver_available_flag` 是 0；run 以 x86 模擬器從原版快照執行規格，0x25AB1 之後到 0x25B3D 沒有執行到 | 修改 | 新增；原來寫播音效「照常執行並計入」，看不出真正播放的部分沒有執行 |
| 地形資訊面板不換邊 | ghidra 0x1AD2A-0x1AD5A fd2_render_terrain_info_hud_panel；run 以 x86 模擬器從原版快照執行規格：0x1AD33-0x1AD46 與 0x1AD51-0x1AD5A 沒有執行到 | 修改 | 新增；規格沒有走到的路徑要寫明 |
| 面板依隨 tick 推進的全域選單位的圖，驅動呼叫 1 之前以 `set` 寫成 0；驅動呼叫 0 不讀它 | ghidra 0x1AE4D-0x1AE86 fd2_render_terrain_info_hud_panel；ghidra 0x129AC fd2_tick_map_anim_phases；run 以 x86 模擬器從原版快照執行規格，把這個全域分別設成 0、1、2、3：呼叫 1 是 170756、170692、170756、170693 條，呼叫 0 都是 167290 條；run 以自寫的 Unicorn 腳本從原版 `battle_field_menu.md` 快照執行規格的 2 個驅動呼叫：兩次都返回，呼叫 1 之前這個全域是 0 | 修改 | 原來沒有固定這個值，兩邊快照不同時會誤報；改以 `set` 固定 |

## L20-20 1:2fafd7eb21f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地形資訊面板畫完 HP 後以 `JMP` 進入共用的結尾，重建版是自己的結尾 | ghidra 0x1AEA4-0x1AEAC fd2_render_terrain_info_hud_panel；repo tests/timing/shared_epilogue.tsv:15 | 保留 |  |

## L22-26 4:9fdf84761a65

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 陣列決定四個選項的精靈 | ghidra 0x174F9-0x1751C fd2_open_cross_menu_with_slide | 修改 | 原寫「四角」；四個選項在上、左、右、下 |
| 地圖座標決定找不找得到單位與面板的內容 | ghidra 0x12C36-0x12C44 fd2_find_char_at_cursor_pos；ghidra 0x1AD91-0x1AD9D, 0x1AE0A fd2_render_terrain_info_hud_panel | 保留 |  |
| 畫面座標決定四個選項精靈的位置 | ghidra 0x1743F-0x1746A fd2_open_cross_menu_with_slide | 修改 | 同上 |

## L28-42 15:b35805622d3c

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、兩個驅動呼叫、游標與動畫相位的寫入 | repo tests/timing/snap/battle_field_menu.md；repo tools/timing/spec.md；run 以自寫的 Unicorn 腳本從原版 `battle_field_menu.md` 快照執行規格的 2 個驅動呼叫：兩次都返回，寫入後游標在 0 號單位的格子 | 修改 | 加上動畫相位的 `set` |
| `epilogue`、`stub`、`track` 各行與正文相同 | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv:15 | 保留 |  |

# tests/timing/close_cross_menu_with_slide.md

判斷者：agent
commit：f5dbb7afd

## L3-3 1:b435dd52281e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址與兩個參數；播放音效，4 格動畫把四個精靈往游標格收攏 | src src/ui_menu/menucfg.c:226-284 fd2_close_cross_menu_with_slide；ghidra 0x176C9-0x176D3, 0x17715-0x1772C, 0x177C4-0x177DC fd2_close_cross_menu_with_slide | 修改 | 補上原版位址與播放音效；原文沒有提到音效 |
| 玩家確認或取消後由指令選單呼叫 | ghidra 0x16FA9-0x16FC1 fd2_field_command_menu_loop；ghidra 0x177FC-0x17897 fd2_settings_menu_input_step；src src/ui_menu/menu.c:48-52 fd2_field_command_menu_loop | 修改 | 原寫「選單選定後」，漏了取消時也會收起 |

## L5-5 1:974bd4880217

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從補拍快照呼叫一次，遊戲停在等鍵 | repo tests/timing/snap/battle_field_menu.md；repo tests/timing/close_cross_menu_with_slide.md | 保留 |  |
| 參數是選單自己的兩個陣列 | ghidra 0x16F9F-0x16FA9, 0x16FB7-0x16FC1 fd2_field_command_menu_loop；run 以 `timing.py` 的解析程式從原版快照取 `frame:` 兩項：指到的內容是 7、5、6、4 與 0、0、0、0，等於 `sprite_groups`、`slot_disabled` 的初值；repo tools/timing/spec.md | 保留 |  |

## L7-7 1:d3a2e1b5ca64

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每格依序還原 3 × 3 格、畫四個精靈、重畫單位、拷到畫面 | ghidra 0x17741-0x177EB fd2_close_cross_menu_with_slide；ghidra 0x1764F-0x176AF fd2_restore_cross_menu_area_from_buffer；run 以 x86 模擬器從原版快照執行規格的驅動呼叫：還原 5 次、畫精靈 16 次、拷到畫面 4 次 | 修改 | 原寫還原「對話框區域」、畫在「四角」，實際是工作區中游標周圍的 3 × 3 格，四個精靈在上、左、右、下；補上位址 |
| 最後再還原一次工作區並清空鍵盤緩衝區 | ghidra 0x177ED-0x177F2 fd2_close_cross_menu_with_slide；ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 保留 |  |
| 沒有等待，不需要 `marker` | ghidra 0x176B4-0x177F7 fd2_close_cross_menu_with_slide；run 以 x86 模擬器從原版快照執行規格的驅動呼叫：進入的函式都沒有等待 tick，呼叫正常返回 | 保留 |  |

## L9-12 3:310cc8f4b357

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 游標格沒有單位，沒有執行重畫 | ghidra 0x17781-0x17791 fd2_close_cross_menu_with_slide；ghidra 0x12C58 fd2_find_char_at_cursor_pos；run 以 x86 模擬器從原版快照執行規格的驅動呼叫：游標在地圖第 21、14 格，0x17788-0x17791 沒有執行到 | 修改 | 新增；原文提到重畫角色，看不出規格沒有走到這條路徑 |
| 沒有音效驅動，在第一個檢查就返回 | ghidra 0x25AA4-0x25AAB fd2_play_sfx_with_handle；run 以 x86 模擬器從原版快照執行規格的驅動呼叫：0x25AB1-0x25B3D 沒有執行到 | 修改 | 新增；規格沒有走到的路徑要寫明 |

## L14-19 5:fa9870b905f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 陣列決定四個選項的精靈 | ghidra 0x17741-0x17759 fd2_close_cross_menu_with_slide | 保留 |  |
| 畫面座標決定位置，有沒有單位由地圖座標決定 | ghidra 0x176E9-0x17713 fd2_close_cross_menu_with_slide；ghidra 0x12C2F-0x12C44 fd2_find_char_at_cursor_pos；ghidra 0x53AB1 data_fd2_battle_cursor_world_x；ghidra 0x53AB5 data_fd2_battle_cursor_world_y | 修改 | 原寫游標的畫面格也決定要不要重畫角色；`fd2_find_char_at_cursor_pos` 比較的是地圖座標，並說明它為什麼不在指紋內 |
| 還原函式沒有參數，一次動畫呼叫 5 次，以次序區分 | ghidra 0x177C4-0x177ED fd2_close_cross_menu_with_slide；run 以 x86 模擬器從原版快照執行規格的驅動呼叫：呼叫 5 次；repo tools/timing/spec.md | 修改 | 原寫還原的內容由緩衝區決定、兩邊快照相同；內容不影響路徑，這不是用次序當指紋的理由 |
| 還原函式的路徑與計數 | repo tests/timing/restore_cross_menu_area_from_buffer.md | 改成連結 | 細節只留在那份規格 |

## L21-26 6:a4cf481afceb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、驅動呼叫、追蹤的兩個函式與指紋，與正文相同 | repo tools/timing/spec.md；repo tests/timing/snap/battle_field_menu.md；ghidra 0x53AB9 data_fd2_battle_cursor_screen_x；ghidra 0x53ABD data_fd2_battle_cursor_screen_y；run 以 `timing.py` 的解析程式讀規格並產生工作：1 個驅動呼叫、2 個追蹤的函式 | 保留 |  |

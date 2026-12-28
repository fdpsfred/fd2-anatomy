# tests/timing/snap/battle_field_menu.md

判斷者：agent
commit：f7c446b78

## L3-3 1:641d7badfa2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀檔後游標停在第 21、14 格，存檔中沒有單位在這格 | repo tests/saves/battle/ch02.sav；src src/include/save.h:75-83；run 寫小腳本解密 `ch02.sav`：章節編號 1、游標 (21, 14)，21 個單位的座標都不是 (21, 14)；run 讀原版這份規格的快照，游標與全部單位的座標和存檔相同 | 修改 | 原來以 `idle_ch02` 快照當依據，讀者看不到那張快照；改成直接說存檔的內容，並補上座標從 0 起算 |
| 按 `Enter` 時 `fd2_game_main_loop` 找不到游標下的角色，呼叫 `fd2_field_command_menu_loop` | ghidra 0x11889-0x1188C, 0x118B3-0x118C1 fd2_game_main_loop；ghidra 0x12C0D-0x12C5F fd2_find_char_at_cursor_pos；ghidra 0x16F55 fd2_field_command_menu_loop；src src/ui_menu/menu.c:33 fd2_field_command_menu_loop | 保留 | |
| 滑出十字選單後反覆呼叫 `fd2_settings_menu_input_step` 等鍵，直到確認或取消 | ghidra 0x16F8D-0x16FB5 fd2_field_command_menu_loop；ghidra 0x177FC-0x17897 fd2_settings_menu_input_step；src src/ui_menu/menu.c:47-51 fd2_field_command_menu_loop | 修改 | 只改用詞：原寫「四角選單」；四個選項在上、左、右、下，以方向鍵選（0x17835-0x17894），不在四個角 |
| 等鍵的迴圈只重畫畫面、推進動畫，不抽亂數，所以檢查點會穩定 | ghidra 0x17898-0x179D4 fd2_wait_input_with_dialog_repaint；ghidra 0x4E893 fd2_advance_rng_state；src src/input/input.c:533-565 fd2_wait_input_with_dialog_repaint；repo tools/wgd/decode.py；run 查這個迴圈的整棵呼叫樹，沒有 `fd2_advance_rng_state`，原版快照紀錄的檢查點狀態是 settled | 保留 | |

## L5-9 4:b07327b9f5b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_field_command_menu_loop` 在呼叫鏈上：從戰場進入了指令選單 | ghidra 0x118C1 fd2_game_main_loop；run 以 `frames.py` 還原原版快照的呼叫鏈，`fd2_game_main_loop` 呼叫它，返回位址是 0x118C6 | 修改 | 原寫「選單開著」；它底下的子選單與確認框開著時，這個函式也在呼叫鏈上，單憑這項不能說是指令選單本身開著 |
| `fd2_settings_menu_input_step` 在呼叫鏈上：選單已經展開，正在等鍵 | ghidra 0x16F97, 0x16FA9 fd2_field_command_menu_loop；run 原版快照的呼叫鏈上，返回位址是 0x16FAE | 修改 | 原來沒有說明這項代表什麼狀態 |
| 兩個參數是 `fd2_field_command_menu_loop` 框架中的兩個陣列 | ghidra 0x16F62-0x16F81, 0x16F9F-0x16FA9 fd2_field_command_menu_loop；run 讀原版快照中的兩個參數，指向的內容是 7、5、6、4 與 0、0、0、0，和 0x51E9F、0x53EF2 的初值相同 | 保留 | |
| 展開與收起選單的計數規格以 `frame:` 取用這兩個參數 | repo tests/timing/open_cross_menu_with_slide.md；repo tests/timing/close_cross_menu_with_slide.md；repo tests/timing/restore_cross_menu_area_from_buffer.md | 修改 | 原寫「計數規格」；引用這份快照的三份規格中，`restore_cross_menu_area_from_buffer.md` 不用這兩個參數 |
| 章節編號的全域是 1，也就是 CH02 | ghidra 0x53C03 data_fd2_chapter_current_chapter_id；run 原版快照中的值是 1 | 修改 | 只補上檢查的是哪一個全域 |

## L11-11 1:05f8867bf974

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 底下的系統選單與遊戲設定選單也用同一個函式等鍵，前兩項分不出是哪一個 | ghidra 0x16FED, 0x171B9 fd2_field_command_menu_loop；ghidra 0x19EC6 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x17334 fd2_game_options_menu_loop | 修改 | 新增的說明；原來沒有交代這兩項檢查的限制 |
| 排程打開指令選單後就不再按鍵，所以開著的是指令選單本身 | repo tools/wgd/keyinj.py；run 以 `state_snap.load` 解析規格，共 9 個鍵，最後一鍵是在戰場按的 `Enter` | 修改 | 新增的說明，理由同上一列 |

## L13-22 10:900f6e6caa4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔與第一行按鍵排程，註解說它是 `macro.py` 的 `LOAD` | repo tests/saves/battle/ch02.sav；repo tools/wgd/macro.py；run 以 `keyinj.parse` 比較，前 8 個鍵與延遲和 `macro.LOAD` 全部相同 | 保留 | |
| 第二行排程：靜置後按 `Enter`，打開指令選單 | ghidra 0x118C1 fd2_game_main_loop；repo tools/wgd/keyinj.py | 保留 | |
| `at 9`：9 是排程結尾，是檢查點，要求穩定 | repo tools/state_snap/state_snap.py；run 以 `state_snap.load` 解析，檢查點是 8 與 9，原版快照在這裡判定為 settled | 保留 | |
| 兩行 `stack` 與一行 `expect` 和正文的狀態檢查相同，寬度 4 byte | src src/field/chend1.c:1068 data_fd2_chapter_current_chapter_id；run `python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md --sides orig`，ok、exit 0 | 保留 | |

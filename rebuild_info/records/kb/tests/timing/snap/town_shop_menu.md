# tests/timing/snap/town_shop_menu.md

判斷者：agent
commit：2db9c0842

## L3-3 1:98cca4b088cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ch02-05.sav` 的第 0 格是 CH02 的城鎮 | run 以 `gen_battle_saves` 的 `town_index`、`slot_roster` 與章節類別表解開存檔：第 0 格的 `chapter_id` 是 1、隊員 5 人、類別 0（有地點選單）；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table | 保留 | |
| 在標題讀第 0 格，按鍵與 `tools/wgd/town.py` 的 `load(0)` 相同 | repo tools/wgd/town.py:107-112；src src/life/main.c:252-315 fd2_main_menu_dispatcher；run 以 `keyinj.parse` 比較規格的排程與 `town.load(0)` 加上 `+500 left +18 enter`，11 個鍵與延遲全部相同 | 修改 | 只改用詞：原寫「`town.py` 的 `load`」，寫明是按鍵相同、格號為 0 |
| 遊戲停在 `fd2_chapter_transition_menu` 的地點選單，游標在 0（酒館） | ghidra 0x2CD3C, 0x2CDC6-0x2CE10 fd2_chapter_transition_menu；src src/include/ui_menu.h:24 | 保留 | |
| `Left` 使游標加 1 到武器店，`Enter` 進入 `fd2_run_town_shop_menu` | ghidra 0x2CEAC-0x2CEC3, 0x2CF34 fd2_chapter_transition_menu；ghidra 0x2D2EB fd2_enter_town_facility；src src/include/ui_menu.h:25 | 保留 | |
| 載入選單圖集、畫出金錢面板與招呼語 | ghidra 0x2E39F-0x2E3A7, 0x2E3E8-0x2E454, 0x2E465-0x2E48F fd2_run_town_shop_menu；src src/ui_menu/chintro.c:136-170 fd2_run_town_shop_menu | 修改 | 只改用詞：原寫「錢幣面板」；面板上顯示的是隊伍的金錢數字 |
| `fd2_animate_town_menu_options_spread(0)` 把四個選項由中央向左右展開成一列 | ghidra 0x2E4BB-0x2E4BD fd2_run_town_shop_menu；ghidra 0x2D6F9, 0x2D75F-0x2D77A fd2_animate_town_menu_options_spread；ghidra 0x526DA data_fd2_ui_town_menu_option_x_offset_table_a | 修改 | 原寫「打開對話框的四角」；函式畫的是四個選項的圖，同一列上的水平位移 -39、-13、13、39 依序除以 4、3、2、1，與對話框的角無關 |
| 在 `fd2_town_facility_menu_input_loop` 等鍵，選項是買、賣、裝備、贈送 | ghidra 0x2E4C5, 0x2E50D-0x2E543 fd2_run_town_shop_menu；ghidra 0x2D7CC fd2_town_facility_menu_input_loop；src src/include/ui_menu.h:171-176 | 修改 | 標題原寫「四向選單」；四個選項排成一列，只用左右鍵選（0x2D7D4、0x2D806），不是上下左右四個方向。標題同時加上 CH02，與 CH10 的規格區分 |
| 按 `Enter`、空白鍵或 `Esc` 結束選單後，下一步是 `fd2_animate_town_menu_options_spread(1)`，把四個選項收回中央 | ghidra 0x2D838-0x2D84E fd2_town_facility_menu_input_loop；ghidra 0x2E4DC-0x2E4DE fd2_run_town_shop_menu；ghidra 0x2D784-0x2D7A1 fd2_animate_town_menu_options_spread | 修改 | 原寫「選定後收起四角」；收回的是四個選項，而且按 `Esc` 取消時也會執行 |

## L5-5 1:90682a5705d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待按鍵時人像眨眼的間隔由亂數決定，種子一直改變 | ghidra 0x2D88F, 0x2D95D fd2_wait_input_with_town_menu_blink；src src/input/input.c:352-353,391-394 fd2_wait_input_with_town_menu_blink | 修改 | 原來只寫「等待會抽亂數」並引用驗證文件，補上直接的原因 |
| 檢查點不會判定為穩定，所以標成 `unsettled` | repo tools/wgd/snapshot.py:252,268；repo tools/wgd/decode.py:83-106；repo tools/state_snap/state_snap.py:256-260 | 保留 | |
| 檢查點在排程的結尾，取的是最後一張快照 | repo tools/wgd/keyinj.py:16-18,49-51；repo tools/wgd/decode.py:160；run 以 `keyinj.parse` 解析規格的排程，共 11 個鍵，`at 11` 就是結尾 | 修改 | 原寫「取下一個鍵送出前的最後一張快照」；這份規格在第 11 個鍵之後沒有下一個鍵 |

## L7-12 5:3d5439246224

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式都在呼叫鏈上，停在商店的選單 | ghidra 0x2E4C5 fd2_run_town_shop_menu；ghidra 0x2D7CC fd2_town_facility_menu_input_loop | 修改 | 原寫「四向選單」，理由同上 |
| 地點游標是 1（`TOWN_MENU_WEAPON_SHOP`） | src src/include/ui_menu.h:25；ghidra 0x5412B data_fd2_ui_town_menu_cursor | 保留 | |
| 章節是 CH02，`chapter_id` 的值是 1 | ghidra 0x53C03 data_fd2_chapter_current_chapter_id；run 解開 `ch02-05.sav` 第 0 格，`chapter_id` 是 1 | 保留 | |
| 選單圖集的指標不是 0 | ghidra 0x54147 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr；ghidra 0x2E3A7 fd2_run_town_shop_menu | 保留 | |

## L14-25 12:6b6dd6b8c25d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔與按鍵排程（`save`、三行 `keys`） | repo tests/saves/town/ch02-05.sav；repo tools/wgd/town.py:107-112；run 以 `keyinj.parse` 比較，與 `town.load(0)` 加上 `+500 left +18 enter` 相同 | 保留 | |
| `at 11 unsettled`：11 是排程結尾，是檢查點 | repo tools/wgd/keyinj.py:49-51；repo tools/state_snap/state_snap.py:131-162 | 保留 | |
| 兩行 `stack` 與三行 `expect` 和正文的狀態檢查逐項相同，寬度都是 4 byte | src src/include/ui_menu.h:347-348；src src/include/field.h:175 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮裡只有地點選單的等待不抽亂數 | repo rebuild_info/verification.md:123-125 | 刪除 | 這是整個城鎮的通則，正本在驗證文件；這份規格只需要說明商店選單為什麼不穩定 |

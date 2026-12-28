# tests/timing/snap/town_shop_menu_ch10.md

判斷者：agent
commit：e8263add2

## L3-3 1:ea7aaee6eb60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與 `town_shop_menu.md` 相同的情境，換成隊伍 11 人的 CH10 | repo tests/timing/snap/town_shop_menu.md；run 以 `gen_battle_saves` 解開 `tests/saves/town/ch10-13.sav` 第 0 格：`chapter_id` 是 9、隊員 11 人 | 保留 | |
| 在標題讀第 0 格後到地點選單，`Left` 使游標加 1 到武器店，`Enter` 進入 `fd2_run_town_shop_menu` | src src/life/main.c:285-315；src src/field/chtrans.c:416,476-482,494-503,663 fd2_chapter_transition_menu；ghidra 0x2CEC3 fd2_chapter_transition_menu；ghidra 0x2D2EB fd2_enter_town_facility；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；run 讀 `data_fd2_chapter_no_town_flag_table` 的 CH10 那一筆是 0，所以有地點選單 | 保留 | |
| 停在 `fd2_town_facility_menu_input_loop` 的選單，買、賣、裝備、贈送四個選項排成一列 | ghidra 0x2E4C5 fd2_run_town_shop_menu；ghidra 0x2D7BD fd2_town_facility_menu_input_loop；ghidra 0x526EA data_fd2_ui_town_menu_option_x_offset_table_b；src src/include/ui_menu.h:171-176 | 修改 | 原寫「四向選單」（標題也是）；四個選項的水平位移是 -39、-13、13、39，只用左右鍵選，不是上下左右四個方向 |
| 隊員名單一頁 6 格，隊員多於 6 名才會捲動 | ghidra 0x2EABE fd2_render_party_roster_grid；src src/ui_menu/chintro.c:616-633 fd2_party_roster_single_select_loop | 修改 | 只改用詞：原寫「名單一頁 6 格的選單要多於 6 名隊員才會捲動」 |
| CH02 的隊伍不夠 | run 以 `gen_battle_saves` 解開 `tests/saves/town/ch02-05.sav` 第 0 格：`chapter_id` 是 1、隊員 5 人 | 修改 | 補上人數 |

## L5-5 1:341f0192d9a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地點選單開啟之前，`fd2_chapter_transition_menu` 清空快取，依隊伍順序載入每名隊員的角色圖示 | ghidra 0x2CB88-0x2CBE7 fd2_chapter_transition_menu；src src/field/chtrans.c:353-368 fd2_chapter_transition_menu | 修改 | 原寫由 `fd2_enter_town_facility` 在進城鎮時載入；那個函式（0x2D093）沒有載入圖示，載入是在它的呼叫者中、顯示地點選單之前。另把「頭像」改成「角色圖示」：來源是 FDICON.B24 的地圖角色圖，不是對話的人像 |
| 相同的形態只占一格 | ghidra 0x11117-0x11133 fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:267-271 fd2_load_map_sprites_to_cache | 修改 | 新增：說明為什麼要形態不重複才會一一對應 |
| 11 名隊員的形態都不相同，快取的 11 格與隊員一一對應 | run 解開 `ch10-13.sav` 第 0 格，11 名隊員的 `form_id` 是 0x00、0x09、0x36、0x1E、0x33、0x3A、0x22、0x3C、0x3F、0x2C、0x37，沒有重複 | 修改 | 原來沒有寫對應成立的條件 |

## L7-7 1:2e7621a558f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待按鍵時人像眨眼的間隔由亂數決定，種子一直改變 | ghidra 0x2D88F fd2_wait_input_with_town_menu_blink；ghidra 0x2D95D fd2_wait_input_with_town_menu_blink；src src/input/input.c:352-353,391-394 fd2_wait_input_with_town_menu_blink | 修改 | 原來只寫「等待會抽亂數」，補上抽亂數的原因 |
| 檢查點不會判定為穩定，所以標成 `unsettled` | repo tools/wgd/snapshot.py:252,268；repo tools/wgd/decode.py:83-106；repo tools/state_snap/spec.md | 保留 | |

## L9-15 6:53dccec6ea9e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式都在呼叫鏈上，停在商店的選單 | ghidra 0x2E4C5 fd2_run_town_shop_menu；ghidra 0x2D7CC fd2_town_facility_menu_input_loop | 修改 | 原寫「四向選單」，理由同上 |
| 地點游標是 1（`TOWN_MENU_WEAPON_SHOP`） | src src/include/ui_menu.h:23-31；ghidra 0x5412B data_fd2_ui_town_menu_cursor | 保留 | |
| 章節是 CH10，`chapter_id` 的值是 9 | ghidra 0x53C03 data_fd2_chapter_current_chapter_id；run 解開 `ch10-13.sav` 第 0 格，`chapter_id` 是 9 | 保留 | |
| 隊員 11 人，角色圖示快取也是 11 格 | ghidra 0x53BFB data_fd2_shared_menu_party_member_count；ghidra 0x53BDF data_fd2_resource_map_sprite_cache_count；ghidra 0x111A2-0x111AB fd2_load_map_sprites_to_cache；run 解開 `ch10-13.sav` 第 0 格，隊員 11 人、形態不重複 | 修改 | 只改用詞：「頭像」改成「角色圖示」 |
| 三個指標都不是 0；`runtime_char` 陣列由 `fd2_enter_town_facility` 指向隊伍名單 | ghidra 0x2D190-0x2D195 fd2_enter_town_facility；ghidra 0x110B0 fd2_load_map_sprites_to_cache；ghidra 0x2E3A7 fd2_run_town_shop_menu | 修改 | 補上陣列指標的來源：戰場的陣列在開啟地點選單前已釋放並清成 0（0x2CB1B），這裡指向的是隊伍名單；「頭像」改成「角色圖示」 |

## L17-32 16:d8cbe251bbf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔與按鍵排程（`save`、三行 `keys`）：前 9 個鍵與 `tools/wgd/town.py` 的 `load(0)` 相同，之後 `left`、`enter` | repo tests/saves/town/ch10-13.sav；repo tools/wgd/town.py；run 以 `town.load(0)` 加上 `+500 left +18 enter` 經 `keyinj.parse` 得到 11 個鍵 | 保留 | |
| `at 11 unsettled`：11 是排程結尾，是檢查點 | repo tools/wgd/keyinj.py:49-51；repo tools/state_snap/state_snap.py:131-162 | 保留 | |
| 兩行 `stack` 與七行 `expect` 和正文的狀態檢查逐項相同，寬度都是 4 byte | src src/include/ui_menu.h:347-348；src src/include/field.h:175；src src/include/util.h:80；src src/include/rsrc.h:233-235；src src/include/battle.h:298 | 保留 | |

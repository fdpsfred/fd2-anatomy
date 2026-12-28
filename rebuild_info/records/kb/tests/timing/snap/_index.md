# tests/timing/snap/_index.md

判斷者：agent
commit：ecd0373ec

## L3-3 1:2f6c0c4896db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格供 `tools/state_snap/` 補拍狀態快照 | repo tools/state_snap/state_snap.py:2-22 | 保留 | |
| 計時快照的內容 | repo tools/timing/snapshots.md | 改成連結 | 原在括號中重述「30 章待命與顯示移動範圍」 |
| 同一個情境共用一份，`tests/timing/`、`tests/func_io/` 的規格以 `snapshot` 行引用 | repo tests/timing/party_roster_grid.md:28；repo tests/func_io/dialog_pixel_blits.md:18 | 修改 | 原來只寫計數規格引用；`tests/func_io/dialog_pixel_blits.md` 也引用 `battle_march_prompt.md` |
| 格式、狀態檢查與哪些等待能穩定 | repo tools/state_snap/spec.md | 改成連結 | 原是反引號路徑 |

## L5-5 1:6f7637294261

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有列進表中時測試失敗 | repo tools/state_snap/test_state_snap.py:200-212 | 修改 | 新增：原來沒有說新增規格時要更新這張表 |

## L7-12 6:1a80c3f68d30

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四列就是資料夾中的全部規格 | run 列出 `tests/timing/snap/*.md` 並以 `state_snap.load` 逐份解析，除 `_index.md` 外恰好這四份 | 保留 | |
| `battle_field_menu.md` 是 CH02 戰場、沒有單位的格子按 `Enter` 開出的指令選單 | repo tests/timing/snap/battle_field_menu.md:13-22；src src/ui_menu/menu.c:246-267 | 修改 | 原寫「空格按 `Enter`」，容易看成空白鍵；程式是在游標下找不到單位時開選單 |
| 指令選單的檢查點穩定：等待時不抽亂數 | ghidra 0x177FC fd2_settings_menu_input_step；ghidra 0x17898 fd2_wait_input_with_dialog_repaint；ghidra 0x4E893 fd2_advance_rng_state；run 查 `fd2_advance_rng_state` 的全部 23 個呼叫者，選單等待迴圈與它呼叫的重繪函式都不在其中；run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，兩邊的檢查點狀態都是 settled | 保留 | |
| `battle_march_prompt.md` 是「行軍」的確認框，等待時抽亂數，不穩定 | repo tests/timing/snap/battle_march_prompt.md:14-24；ghidra 0x16F55 fd2_field_command_menu_loop；ghidra 0x19953 fd2_dialog_yes_no_prompt_loop；data FDTXT.DAT[0]；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 0`，第 417 頁（0x1A1，`fd2_field_command_menu_loop` 在這個分支顯示的頁）是「決定要行軍嗎？」；run 讀原版與重建版這份規格的快照紀錄，檢查點狀態都是 unsettled | 修改 | 原寫「出擊」；遊戲在這個確認框顯示的字是「行軍」 |
| `town_shop_menu.md` 是 CH02 城鎮武器店的買、賣、裝備、贈送選單 | repo tests/timing/snap/town_shop_menu.md:14-25；src src/include/ui_menu.h:171-176；ghidra 0x526EA data_fd2_ui_town_menu_option_x_offset_table_b；ghidra 0x2D7BD fd2_town_facility_menu_input_loop | 修改 | 原寫「四向選單」；四個選項排成一列（水平位移 -39、-13、13、39），只用左右鍵選，不是上下左右四個方向 |
| `town_shop_menu_ch10.md` 是同一個選單，CH10、隊伍 11 人 | repo tests/timing/snap/town_shop_menu_ch10.md:17-32；run 解開 `tests/saves/town/ch10-13.sav`，第 0 格的 `chapter_id` 是 9、隊員 11 人 | 修改 | 同上，原寫「四向選單」 |
| 商店選單等待時抽亂數，不穩定 | ghidra 0x2D85F fd2_wait_input_with_town_menu_blink；src src/input/input.c:352-399 fd2_wait_input_with_town_menu_blink；run 讀原版 `town_shop_menu.md` 的快照紀錄，檢查點狀態是 unsettled | 保留 | |
| 引用每份規格的規格 | run 搜尋 `tests/` 中全部規格的 `snapshot` 行，共 13 個引用，與表逐一相符 | 修改 | 原來漏了 `open_cross_menu_with_slide.md`、`restore_cross_menu_area_from_buffer.md`、`render_town_menu_panels.md` 與 `tests/func_io/dialog_pixel_blits.md`；欄名原是「用它的計數規格」 |
| `town_shop_menu_ch10.md` 由 `render_town_menu_panels.md` 引用 | repo tests/timing/render_town_menu_panels.md | 修改 | 規格的檔名改成與函式名稱一致，原是 `chapter_intro_dialog_panels.md` |

## L14-19 5:2ab43f22b221

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選項、輸出位置與何時要重拍 | repo tools/state_snap/_index.md | 改成連結 | 新增：原來只有兩行指令，沒有說選項與輸出在哪裡查 |
| `take` 的例子 | run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，exit 0，原版與重建版各拍一張，呼叫鏈都含 `fd2_field_command_menu_loop` 與 `fd2_settings_menu_input_step` | 保留 | |
| `check` 的例子 | run `python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md`，exit 0，原版與重建版都是 ok | 保留 | |

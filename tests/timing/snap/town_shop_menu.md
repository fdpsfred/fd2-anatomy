# 城鎮武器店四向選單的狀態快照

在標題讀城鎮存檔 `ch02-05.sav` 的第 0 格（CH02 的城鎮，`tools/wgd/town.py` 的 `load`），遊戲停在 `fd2_chapter_transition_menu`（`src/field/chtrans.c`）的地點選單，游標在 0（酒館）。`Left` 使游標加 1 到武器店，`Enter` 進入 `fd2_run_chapter_intro_menu_main`（`src/ui_menu/chintro.c`）：載入選單圖集（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）、畫出錢幣面板與招呼語、以 `fd2_animate_chapter_intro_dialog_wings(0)` 打開對話框的四角，然後在 `fd2_chapter_intro_menu_input_loop` 等鍵（買、賣、裝備、贈送）。選單選定後下一步是 `fd2_animate_chapter_intro_dialog_wings(1)` 收起四角。

城鎮裡只有地點選單的等待不抽亂數（`rebuild_info/verification.md`）；商店選單的等待會抽，檢查點不會判定為穩定，所以標成 `unsettled`：取下一個鍵送出前的最後一張快照。

狀態檢查：

- `fd2_run_chapter_intro_menu_main` 與 `fd2_chapter_intro_menu_input_loop` 都在呼叫鏈上：停在商店的四向選單。
- 地點游標（`data_fd2_ui_town_menu_cursor`）是 1（`TOWN_MENU_WEAPON_SHOP`）。
- 章節是 CH02（從 0 起算為 1）。
- 選單圖集的指標不是 0。

```statesnap
save tests/saves/town/ch02-05.sav
keys gap=1 rest=500
keys +60 esc*6 +36 down +18 enter +18 enter     # tools/wgd/town.py load(0): town slot 0
keys +500 left +18 enter                         # place cursor 0 -> 1 (weapon shop), enter it
at 11 unsettled
stack fd2_run_chapter_intro_menu_main
stack fd2_chapter_intro_menu_input_loop
expect data_fd2_ui_town_menu_cursor:4 == 1
expect data_fd2_chapter_current_chapter_id:4 == 1
expect data_fd2_ui_menu_screen_sprite_atlas_buf_ptr:4 != 0
```

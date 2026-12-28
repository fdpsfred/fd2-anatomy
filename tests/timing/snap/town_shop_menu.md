# CH02 城鎮武器店選單的狀態快照

在標題讀城鎮存檔 `ch02-05.sav` 的第 0 格（CH02 的城鎮，按鍵與 `tools/wgd/town.py` 的 `load(0)` 相同），遊戲停在 `fd2_chapter_transition_menu`（`src/field/chtrans.c`，0x2CAD7）的地點選單，游標在 0（酒館）。`Left` 使游標加 1 到武器店，`Enter` 進入 `fd2_run_town_shop_menu`（`src/ui_menu/chintro.c`，0x2E341）：載入選單圖集（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）、畫出金錢面板與招呼語，以 `fd2_animate_town_menu_options_spread(0)` 把買、賣、裝備、贈送四個選項由中央向左右展開成一列，然後在 `fd2_town_facility_menu_input_loop`（0x2D7BD）等鍵。按 `Enter`、空白鍵或 `Esc` 結束選單後，下一步是 `fd2_animate_town_menu_options_spread(1)` 把四個選項收回中央。

商店選單等待按鍵時，人像眨眼的間隔由亂數決定，亂數種子會一直改變，檢查點不會判定為穩定，所以標成 `unsettled`。檢查點在按鍵排程的結尾，取的是最後一張快照。

狀態檢查：

- `fd2_run_town_shop_menu` 與 `fd2_town_facility_menu_input_loop` 都在呼叫鏈上：停在商店的選單。
- 地點游標（`data_fd2_ui_town_menu_cursor`）是 1（`TOWN_MENU_WEAPON_SHOP`）。
- 章節是 CH02（`chapter_id` 從 0 起算，值是 1）。
- 選單圖集的指標不是 0。

```statesnap
save tests/saves/town/ch02-05.sav
keys gap=1 rest=500
keys +60 esc*6 +36 down +18 enter +18 enter     # tools/wgd/town.py load(0): town slot 0
keys +500 left +18 enter                         # place cursor 0 -> 1 (weapon shop), enter it
at 11 unsettled
stack fd2_run_town_shop_menu
stack fd2_town_facility_menu_input_loop
expect data_fd2_ui_town_menu_cursor:4 == 1
expect data_fd2_chapter_current_chapter_id:4 == 1
expect data_fd2_ui_menu_screen_sprite_atlas_buf_ptr:4 != 0
```

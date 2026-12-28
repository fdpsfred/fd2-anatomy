# CH10 城鎮武器店選單的狀態快照

與 [`town_shop_menu.md`](town_shop_menu.md) 相同的情境，換成隊伍有 11 人的 CH10：在標題讀城鎮存檔 `ch10-13.sav` 的第 0 格，地點選單上按 `Left` 到武器店、`Enter` 進入 `fd2_run_town_shop_menu`（`src/ui_menu/chintro.c`，0x2E341），停在 `fd2_town_facility_menu_input_loop`（0x2D7BD）的選單（買、賣、裝備、贈送四個選項排成一列）。隊員名單一頁 6 格，隊員多於 6 名才會捲動；`town_shop_menu.md` 的 CH02 隊伍只有 5 人，不夠。

開啟地點選單之前，`fd2_chapter_transition_menu`（`src/field/chtrans.c`，0x2CAD7）把角色圖示快取清空，再依隊伍順序載入每名隊員目前形態（`form_id`）的角色圖示。相同的形態只占一格，而這 11 名隊員的形態都不相同，所以快照中快取的 11 格與隊員一一對應。

商店選單等待按鍵時，人像眨眼的間隔由亂數決定，亂數種子會一直改變，檢查點不會判定為穩定，所以標成 `unsettled`。

狀態檢查：

- `fd2_run_town_shop_menu` 與 `fd2_town_facility_menu_input_loop` 都在呼叫鏈上：停在商店的選單。
- 地點游標（`data_fd2_ui_town_menu_cursor`）是 1（`TOWN_MENU_WEAPON_SHOP`）。
- 章節是 CH10（`chapter_id` 從 0 起算，值是 9）。
- 隊員 11 人，角色圖示快取也是 11 格。
- `runtime_char` 陣列（進入商店時由 `fd2_enter_town_facility` 指向隊伍名單）、角色圖示快取與選單圖集的指標都不是 0。

```statesnap
save tests/saves/town/ch10-13.sav
keys gap=1 rest=500
keys +60 esc*6 +36 down +18 enter +18 enter     # tools/wgd/town.py load(0): town slot 0
keys +500 left +18 enter                         # place cursor 0 -> 1 (weapon shop), enter it
at 11 unsettled
stack fd2_run_town_shop_menu
stack fd2_town_facility_menu_input_loop
expect data_fd2_ui_town_menu_cursor:4 == 1
expect data_fd2_chapter_current_chapter_id:4 == 9
expect data_fd2_shared_menu_party_member_count:4 == 11
expect data_fd2_resource_map_sprite_cache_count:4 == 11
expect data_fd2_battle_runtime_char_array_ptr:4 != 0
expect data_fd2_map_sprite_cache:4 != 0
expect data_fd2_ui_menu_screen_sprite_atlas_buf_ptr:4 != 0
```

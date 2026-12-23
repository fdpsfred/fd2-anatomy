# CH10 城鎮武器店四向選單的狀態快照

與 `town_shop_menu.md` 相同的情境，換成隊伍有 11 人的 CH10：在標題讀城鎮存檔 `ch10-13.sav` 的第 0 格，地點選單上 `Left` 到武器店、`Enter` 進入 `fd2_run_chapter_intro_menu_main`（`src/ui_menu/chintro.c`），停在 `fd2_chapter_intro_menu_input_loop` 的四向選單（買、賣、裝備、贈送）。名單一頁 6 格的選單要多於 6 名隊員才會捲動，CH02 的隊伍不夠。

進城鎮時 `fd2_chapter_transition_with_intro`（`src/field/chtrans.c`）把每名隊員的頭像依隊伍順序載入頭像快取，所以快照中頭像快取的前 11 格與隊員一一對應。

商店選單的等待會抽亂數，檢查點不會判定為穩定，所以標成 `unsettled`。

狀態檢查：

- `fd2_run_chapter_intro_menu_main` 與 `fd2_chapter_intro_menu_input_loop` 都在呼叫鏈上：停在商店的四向選單。
- 地點游標（`data_fd2_ui_town_menu_cursor`）是 1（`TOWN_MENU_WEAPON_SHOP`）。
- 章節是 CH10（從 0 起算為 9）。
- 隊員 11 人，頭像快取也是 11 格。
- `runtime_char` 陣列、頭像快取與選單圖集的指標都不是 0。

```statesnap
save tests/saves/town/ch10-13.sav
keys gap=1 rest=500
keys +60 esc*6 +36 down +18 enter +18 enter     # tools/wgd/town.py load(0): town slot 0
keys +500 left +18 enter                         # place cursor 0 -> 1 (weapon shop), enter it
at 11 unsettled
stack fd2_run_chapter_intro_menu_main
stack fd2_chapter_intro_menu_input_loop
expect data_fd2_ui_town_menu_cursor:4 == 1
expect data_fd2_chapter_current_chapter_id:4 == 9
expect data_fd2_shared_menu_party_member_count:4 == 11
expect data_fd2_resource_portrait_cache_count:4 == 11
expect data_fd2_battle_runtime_char_array_ptr:4 != 0
expect data_fd2_portrait_sprite_cache:4 != 0
expect data_fd2_ui_menu_screen_sprite_atlas_buf_ptr:4 != 0
```

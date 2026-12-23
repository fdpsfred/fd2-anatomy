# 戰場指令選單開著的狀態快照

CH02 戰場讀檔後，游標所在的格子沒有單位（第 21、14 格；`idle_ch02` 快照的 runtime_char 中沒有單位在這格），按 `Enter` 時 `fd2_game_main_loop` 找不到游標下的角色，進入 `fd2_field_command_menu_loop`（`src/ui_menu/menu.c`）。它以 `fd2_open_settings_dialog_with_slide` 滑出四角選單，然後反覆呼叫 `fd2_settings_menu_input_step(sprite_groups, slot_disabled)` 等鍵。這個等待不抽亂數，所以檢查點會穩定。

狀態檢查：

- `fd2_field_command_menu_loop` 在呼叫鏈上：選單開著。
- `fd2_settings_menu_input_step` 在呼叫鏈上：它的兩個參數是選單自己的 `sprite_groups`、`slot_disabled`（`fd2_field_command_menu_loop` 框架中的兩個陣列），計數規格以 `frame:` 取用。
- 章節是 CH02（從 0 起算為 1）。

```statesnap
save tests/saves/battle/ch02.sav
keys gap=1 rest=500
keys +60 esc*6 +36 up +18 enter     # tools/wgd/macro.py LOAD: the battle-start save at the title
keys +500 enter                     # Enter on the empty cursor tile: the field command menu
at 9
stack fd2_field_command_menu_loop
stack fd2_settings_menu_input_step
expect data_fd2_chapter_current_chapter_id:4 == 1
```

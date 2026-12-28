# 戰場指令選單開著的狀態快照

CH02 的戰場存檔讀進來後，游標停在第 21、14 格（地圖座標 x、y，從 0 起算），存檔中沒有單位在這格。按 `Enter` 時，`fd2_game_main_loop` 找不到游標下的角色，呼叫 `fd2_field_command_menu_loop`（`src/ui_menu/menu.c`，0x16F55）。它以 `fd2_open_cross_menu_with_slide` 滑出十字選單，然後反覆呼叫 `fd2_settings_menu_input_step(sprite_groups, slot_disabled)` 等鍵，直到玩家確認或取消。等鍵的迴圈只重畫畫面、推進動畫，不抽亂數，所以檢查點會穩定。

狀態檢查：

- `fd2_field_command_menu_loop` 在呼叫鏈上：從戰場進入了指令選單。
- `fd2_settings_menu_input_step` 在呼叫鏈上：選單已經展開，正在等鍵。它的兩個參數是選單自己的 `sprite_groups`、`slot_disabled`（`fd2_field_command_menu_loop` 框架中的兩個陣列），展開與收起選單的計數規格以 `frame:` 取用。
- `data_fd2_chapter_current_chapter_id` 是 1：章節是 CH02（這個全域從 0 起算）。

指令選單底下的系統選單與遊戲設定選單也用 `fd2_settings_menu_input_step` 等鍵，前兩項分不出開著的是哪一個。這份排程打開指令選單後就不再按鍵，所以開著的一定是指令選單本身。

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

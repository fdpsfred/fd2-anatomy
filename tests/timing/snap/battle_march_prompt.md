# CH02 戰場「決定要行軍嗎？」確認框的狀態快照

前 9 個鍵與 [`battle_field_menu.md`](battle_field_menu.md) 相同，打開戰場的指令選單。接著按 `Left` 選左邊的「行軍」（`MENU_SLOT_LEFT`，值 1）、按 `Enter` 確認。`fd2_field_command_menu_loop`（`src/ui_menu/menu.c`，0x16F55）關閉選單，開出戰場上編號 0 的單位的頭像，顯示「決定要行軍嗎？」，然後呼叫 `fd2_dialog_yes_no_prompt_loop`（`src/dialog/dialog.c`，0x19953）等玩家選是或否。

確認框等待按鍵時，頭像眨眼的間隔由亂數決定：進入時抽一次（0x1997C），之後每次眨完眼再抽一次（0x19BE0）。亂數種子會一直改變，檢查點不會判定為穩定，所以標成 `unsettled`。檢查點在按鍵排程的結尾，取的是最後一張快照。兩邊的亂數種子因此可能不同，對計數的影響見 [`tools/state_snap/spec.md`](../../../tools/state_snap/spec.md#選檢查點)。

狀態檢查：

- `fd2_field_command_menu_loop` 與 `fd2_dialog_yes_no_prompt_loop` 都在呼叫鏈上：確認框開著，而且是從指令選單開的。
- 游標（`data_fd2_ui_menu_cursor_idx`）是 0（`DIALOG_CHOICE_YES`）：指令選單與確認框共用這個全域，選「行軍」時它是 1，確認框一進入就設成 0（0x19972），所以 0 表示確認框已經開始執行，選在「是」。

這兩項分不出是哪一個確認框：指令選單的「結束回合」與它底下的系統選單也會呼叫同一個函式。開的是行軍的確認框，由按鍵決定。

```statesnap
save tests/saves/battle/ch02.sav
keys gap=1 rest=500
keys +60 esc*6 +36 up +18 enter     # tools/wgd/macro.py LOAD
keys +500 enter                     # the field command menu (battle_field_menu.md)
keys +18 left +18 enter             # item 1, the march prompt
at 11 unsettled
stack fd2_field_command_menu_loop
stack fd2_dialog_yes_no_prompt_loop
expect data_fd2_ui_menu_cursor_idx:4 == 0
```

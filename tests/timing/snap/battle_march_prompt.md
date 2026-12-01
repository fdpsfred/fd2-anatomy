# 戰場「出擊」是否確認框的狀態快照

接 `battle_field_menu.md` 的按鍵：指令選單開著時按 `Left` 選第 1 項、`Enter` 確認，`fd2_field_command_menu_loop`（`src/ui_menu/menu.c`）的 `MENU_SLOT_LEFT` 分支開出說話者頭像與「出擊」提示文字，進入 `fd2_text_dialog_typewriter_loop` 等是／否。

這個等待進入時抽一次亂數，之後每 2 tick 的倒數歸零再抽（`rebuild_info/verification.md`），遊戲狀態一直在變，檢查點不會判定為穩定，所以標成 `unsettled`：取下一個鍵送出前的最後一張快照。兩邊的亂數種子因此可能不同；計數只比兩邊指紋相同的呼叫。

狀態檢查：

- `fd2_text_dialog_typewriter_loop` 與 `fd2_field_command_menu_loop` 都在呼叫鏈上：確認框開著，而且是指令選單開的。
- 選單游標（`data_fd2_ui_menu_cursor_idx`）是 0（`DIALOG_CHOICE_YES`）：`fd2_text_dialog_typewriter_loop` 一進入就把它設成「是」（`src/dialog/dialog.c`），之後只有 `Left`／`Right` 改它，所以它是 0 表示確認框還沒收到任何鍵。指令選單中開確認框的是 `MENU_SLOT_LEFT`（出擊）與 `MENU_SLOT_DOWN`（結束回合）兩個分支，走哪一個由按鍵（`Left`）決定。

```statesnap
save tests/saves/battle/ch02.sav
keys gap=1 rest=500
keys +60 esc*6 +36 up +18 enter     # tools/wgd/macro.py LOAD
keys +500 enter                     # the field command menu (battle_field_menu.md)
keys +18 left +18 enter             # item 1, the march prompt
at 11 unsettled
stack fd2_field_command_menu_loop
stack fd2_text_dialog_typewriter_loop
expect data_fd2_ui_menu_cursor_idx:4 == 0
```

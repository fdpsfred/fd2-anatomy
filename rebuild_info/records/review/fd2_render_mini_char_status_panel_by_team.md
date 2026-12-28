# fd2_render_mini_char_status_panel_by_team

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002a289-0002a28e | src/battle/battle.c:549-552 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 2 個參數（入口 +4 workspace_buf、+8 char_unit_id），沒有回傳值；screen_off 放在 EAX，沒有堆疊區域 |
| 0002a293-0002a2ae | src/battle/battle.c:554-555 | 行為相同 | 入口 +8 的 char_unit_id 乘 0x50（左移 2、加回、左移 4）當位移，加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的陣列起點，`MOVZX` 讀 +6 的 `team`（uint8）零擴展；`TEST`／`JNZ` 是與 0（`TEAM_ENEMY`）的相等比較，不等於 0 跳到 else |
| 0002a2b0-0002a2b5 | src/battle/battle.c:556 | 行為相同 | `team` 為 `TEAM_ENEMY`：screen_off = 0xC080（`PIXEL_ADDR(0, SCREEN_PITCH, 0, 154)`，154 × 0x140），跳過 else |
| 0002a2b7 | src/battle/battle.c:557-558 | 行為相同 | else：screen_off = 0x5AB（`PIXEL_ADDR(0, SCREEN_PITCH, 171, 4)`，4 × 0x140 + 171）；兩個分支的先後與 src/ 相同 |
| 0002a2bc-0002a2ca | src/battle/battle.c:560-561 | 行為相同 | `data_fd2_chapter_current_chapter_id`（0x53C03，dword）與 0x18（`CH25`）相等比較，不等時跳到 0x2A2D1；再以入口 +8 的 char_unit_id 與 0x11 相等比較，不等時跳到 0x2A2D1；`&&` 的短路順序與原版相同，兩個都是相等比較，沒有號性問題 |
| 0002a2cc | src/battle/battle.c:562 | 行為相同 | 第 25 章且單位槽 0x11：screen_off 改成 0xC080（`PIXEL_ADDR(0, SCREEN_PITCH, 0, 154)`），覆蓋依隊伍選出的值 |
| 0002a2d1-0002a2e7 | src/battle/battle.c:564-565 | 行為相同 | 依 cdecl 由右而左推入 char_unit_id（入口 +8）、0x140（`SCREEN_PITCH`）、workspace_buf（兩次推入後的 `[ESP+0xC]` 即入口 +4）加 screen_off，呼叫 fd2_render_mini_char_status_panel（0x18C6D），`ADD ESP,0xC` 清除參數後 `RET`；呼叫後不設 EAX，與 src/ 的 void 回傳相同 |

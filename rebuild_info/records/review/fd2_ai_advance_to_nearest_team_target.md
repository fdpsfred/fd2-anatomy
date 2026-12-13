# fd2_ai_advance_to_nearest_team_target

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013e9c-00013eaa | src/battle/btl_aitg.c:832-846 | 行為相同 | 編譯器序言 `PUSH 0x3c`、`CALL __CHK`（0x36CD7）的堆疊探測，重建版同為 0x3C；保存 EBX／ESI／EDI／EBP 後 `SUB ESP,0x18`，ESP 為入口 −0x28。兩個參數是 cdecl 堆疊參數（入口 +4 `char_idx`、+8 `team_selector`），唯一的呼叫者 fd2_enemy_turn_action_dispatcher（0x13B19）推入兩個 dword 後自己清堆疊，本函式以不帶位元組數的 `RET` 返回 |
| 00013ead-00013ebd | src/battle/btl_aitg.c:847-851 | 行為相同 | `MOV [ESP+0x14],0xffff`（`best_dist`，`int`）、`MOV [ESP+0x10],0xffffffff`（`best_x` 的「還沒找到」哨兵）、`MOV [ESP],0`（`moved`）。框架 −0x24（`best_y`）沒有初值，src/ 同樣不設：它只在 0x13F5D 寫入、與 `best_x` 同時更新，`best_x` 仍是哨兵時 0x13F6E 就返回，不會讀到未設定的值 |
| 00013ec4-00013ee5 | src/battle/btl_aitg.c:852-854 | 行為相同 | 讀入口 +4 的 `char_idx`，`SHL 2`／`ADD`／`SHL 4` 得 ×0x50（`sizeof(runtime_char)`），加上 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）的值得行動角色紀錄；`MOVZX` 零擴展讀 +0 `pos_x`、+1 `pos_y`（`uint8`）存到框架 −0x20（`self_x`）、−0x1C（`self_y`）。索引沒有範圍檢查，src/ 也沒有 |
| 00013ee9-00013ef4 | src/battle/btl_aitg.c:856 | 行為相同 | `XOR EBX,EBX` 後 `JMP` 先到測試、遞增 `INC EBX` 排在測試之前（`for` 本體有 `continue` 的排列）；`CMP EBX,[0x53BEB]`（`data_fd2_battle_runtime_char_count`，`int32`）／`JGE` 有號比較，與 src/ 的 `int i < int32` 相同；計數 ≤ 0 時迴圈 0 次，`best_x` 留在哨兵 |
| 00013efa-00013f28 | src/battle/btl_aitg.c:857-859 | 行為相同 | EAX = 陣列基底 + `i`×0x50（`unit`）。`CMP [ESP+0x30],0`（`team_selector`）為 0 時讀 +6 `team`（`MOVZX`／`TEST`），非 0（不是 `TEAM_ENEMY`）就跳到 0x13F2A 計算；否則 0x13F1B 再比一次 `team_selector`，為 0 跳回遞增，非 0 時 `team` 為 0（`TEAM_ENEMY`）才往下，否則跳回遞增。這正是 `(sel == 0 && team != TEAM_ENEMY) \|\| (sel != 0 && team == TEAM_ENEMY)` 的短路求值，都是相等比較。沒有檢查 `flags` 的 `CHARFLAG_DEAD`，src/ 也不檢查 |
| 00013f2a-00013f51 | src/battle/btl_aitg.c:860-862 | 行為相同 | 先把 +0 `pos_x`、+1 `pos_y` 零擴展到 ESI（`x`）、EBP（`y`）；`self_x − x` 推入後 `CALL 0x375E2`（`abs`，cdecl，`ADD ESP,4`），結果存 EDI；`self_y − y` 同樣呼叫 `abs`，`ADD EAX,EDI` 得曼哈頓距離。兩次相減是 32 位元整數減法（值在 0～255），`abs` 取 `int` |
| 00013f53-00013f65 | src/battle/btl_aitg.c:863-867 | 行為相同 | `CMP EAX,[ESP+0x14]`／`JGE` 回遞增：有號比較，`dist` 與 `best_dist` 都是 `int`；不小於就保留先前的目標，所以同距離時保留先掃到的單位。較小時 ESI → 框架 −0x18（`best_x`）、EBP → −0x24（`best_y`）、EAX → −0x14（`best_dist`），`JMP` 回遞增 |
| 00013f67-00013f70 | src/battle/btl_aitg.c:869 | 行為相同 | 迴圈結束後 `CMP [ESP+0x10],-1`／`JNZ`：`best_x` 仍是哨兵 0xFFFFFFFF 時 `XOR EAX,EAX`、`JMP 0x13FCC` 回傳 0 |
| 00013f72-00013f84 | src/battle/btl_aitg.c:870 | 行為相同 | `best_x` 與 `self_x` 相等比較，不等就跳到 0x13F86 移動；相等時 `best_y` 與 `self_y` 相等比較，相等就跳到 0x13FC9 回傳框架 −0x28 的 `moved`（0）。`&&` 的短路順序與 src/ 相同 |
| 00013f86-00013f99 | src/battle/btl_aitg.c:872-873 | 行為相同 | `MOV dword [0x51A83],0`（`data_fd2_battle_cursor_overlay_mode` = `CURSOR_OVERLAY_NONE`，`uint32` 全域）；推入入口 +4 的 `char_idx`，`CALL 0x12D7B`（`fd2_pan_cursor_to_char`，cdecl 一個參數），`ADD ESP,4` |
| 00013f9c-00013fb8 | src/battle/btl_aitg.c:874-875 | 行為相同 | 由右而左推入 `team_selector`（入口 +8）、`char_idx`（入口 +4）、`best_y`（−0x24）、`best_x`（−0x18），`CALL 0x14B78`（`fd2_ai_walk_to_target_tile`，cdecl 四個 `uint32` 參數），`ADD ESP,0x10`；`TEST EAX,EAX`／`JZ`，非 0 時 `MOV [ESP],1`（`moved` = 1） |
| 00013fbf-00013fd3 | src/battle/btl_aitg.c:876-878 | 行為相同 | `MOV dword [0x51A83],1`（`CURSOR_OVERLAY_CURSOR_ONLY`），無論走動成敗都恢復；`MOV EAX,[ESP]` 回傳 `moved`。0x13FCC 起的 `ADD ESP,0x18`／四個 POP／`RET` 是共用尾段（其他四個框架同為入口 −0x28 的函式也跳進來），重建版是自己的尾段，指令相同。全域寫入只有游標疊圖模式兩處，本體沒有 I/O 或亂數抽取 |

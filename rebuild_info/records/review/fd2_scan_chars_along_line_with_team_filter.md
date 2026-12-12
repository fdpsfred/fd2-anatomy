# fd2_scan_chars_along_line_with_team_filter

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000149f8-00014a05 | src/battle/btl_aitg.c:264-268 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX/ESI/EDI`、`SUB ESP,0x10` 配出 4 個 dword 的框架（[ESP] 保存的游標 X、[ESP+4] 保存的游標 Y、[ESP+8] `step_x`、[ESP+0xC] `step_y`）。函式以 cdecl 從堆疊取 7 個參數（入口 +4 起依序是 `target_x`、`target_y`、`out_buf`、`start_x`、`start_y`、`step_count`、`team_filter`），與 battle.h 的原型相同 |
| 00014a08-00014a1c | src/battle/btl_aitg.c:267,278-280 | 行為相同 | `MOV EDI,[ESP+0x38]` 讀入口 +0x1C 的 `team_filter`，之後只以 `TEST EDI,EDI` 使用；`step_x`、`step_y` 兩個框架變數寫 0，`XOR EBX,EBX` 是 `hit_count` 的 0 |
| 00014a1e-00014a26 | src/battle/btl_aitg.c:284 | 行為相同 | `start_x`（入口 +0x10）與 `target_x`（入口 +4）比較，`JNZ 0x14A46` 不相等時走水平分支；相等比較，號性無關 |
| 00014a28-00014a44 | src/battle/btl_aitg.c:285-289 | 行為相同 | `start_y`（入口 +0x14）與 `target_y`（入口 +8）比較，`JLE` 是有號的「start_y ≤ target_y」，跳到 `step_y = 1`；否則 `step_y = −1`（0xFFFFFFFF），與 src/ 的 `(int)start_y > (int)target_y` 相同；兩條路都跳到 0x14A5A |
| 00014a46-00014a52 | src/battle/btl_aitg.c:290-294 | 行為相同 | 沿用 0x14A22 `CMP start_x,target_x` 的旗標，`JLE` 是有號的「start_x ≤ target_x」，跳到 `step_x = 1`；否則 `step_x = −1`，與 src/ 的 `(int)start_x > (int)target_x` 相同（相等的情況已在上一段分走） |
| 00014a5a-00014a78 | src/battle/btl_aitg.c:296-299 | 行為相同 | 讀 `data_fd2_battle_cursor_world_x`（0x53AB1）、`data_fd2_battle_cursor_world_y`（0x53AB5）存進框架 [ESP]、[ESP+4]，再把 `start_x`、`start_y` 寫進兩個全域；dword 讀寫，順序與 src/ 相同 |
| 00014a7d-00014a86 | src/battle/btl_aitg.c:301 | 行為相同 | `XOR ESI,ESI` 是 `step = 0`；0x14A81 `INC ESI` 是遞增；`CMP ESI,[ESP+0x34]`（`step_count`，入口 +0x18）、`JGE 0x14AFE` 是有號的「step ≥ step_count」結束迴圈，與 src/ 的 `step < (int)step_count` 相同；`step_count` 為 0 或負值時一次都不執行 |
| 00014a8c-00014a9a | src/battle/btl_aitg.c:302-303 | 行為相同 | 把 `step_x`、`step_y` 以 dword `ADD` 加到 0x53AB1、0x53AB5，先 X 後 Y |
| 00014aa0-00014ac0 | src/battle/btl_aitg.c:304-310 | 行為相同 | 游標 X 載入 EAX，`CMP EAX,[0x53AC1]`（`data_fd2_battle_map_width_tiles`）、`JGE` 有號，再 `TEST EAX,EAX`、`JL` 有號；游標 Y 對 `data_fd2_battle_map_height_tiles`（0x53AC5）同樣兩步；任何一項不成立就跳回 0x14A81 遞增。src/ 依同一順序以 `(int)` 轉型的有號比較寫出；四個條件都沒有副作用 |
| 00014ac2-00014ace | src/battle/btl_aitg.c:311-312 | 行為相同 | `CALL 0x12C0D`（`fd2_find_char_at_cursor_pos`，無參數、EAX 回傳）；`MOV EDX,EAX`、`MOV ECX,EAX` 保留索引（ECX 的低 byte 之後寫進緩衝區）；`CMP EAX,-1`、`JZ 0x14A81` 是 `CHAR_IDX_NONE` 的相等比較，跳過這一格 |
| 00014ad0-00014ade | src/battle/btl_aitg.c:313 | 行為相同 | `SHL EAX,2`、`ADD EAX,EDX`、`SHL EAX,4` 是索引 ×0x50（`runtime_char` 大小），加上 `MOV EDX,[0x53A45]` 讀到的 `data_fd2_battle_runtime_char_array_ptr`，得到 `unit` 的位址 |
| 00014ae0-00014af2 | src/battle/btl_aitg.c:314-319 | 行為相同 | `TEST EDI,EDI`、`JNZ 0x14AEA`：`team_filter` 為 0 時 `CMP byte ptr [EAX+0x6],0x0`（`team`，uint8）、`JNZ 0x14AF4` 隊伍不是 `TEAM_ENEMY`（0）就收集；否則（含篩選非 0 的路徑）0x14AEA 再 `TEST EDI,EDI`、`JZ 0x14A81` 篩選為 0 時不收集，篩選非 0 時 `CMP byte ptr [EAX+0x6],0x0`、`JNZ 0x14A81` 隊伍不是 0 就不收集。與 src/ 的 `(team_filter == 0 && unit->team) \|\| (team_filter != 0 && !unit->team)` 相同（短路順序一致）；src/ 以真假測試 byte 是為了產生 `CMP byte [mem],0`（original_compiler.md 的對照表），`TEAM_ENEMY` 為 0 寫在註解中 |
| 00014af4-00014afc | src/battle/btl_aitg.c:320-321 | 行為相同 | `MOV EAX,[ESP+0x28]` 讀 `out_buf`（入口 +0xC），`MOV byte ptr [EBX+EAX],CL` 把索引的低 byte 寫到 `out_buf[hit_count]`，`INC EBX` 是 `hit_count++`，`JMP 0x14A81` 回到遞增；src/ 的 `(uint8)char_idx` 寫 1 byte |
| 00014afe-00014b11 | src/battle/btl_aitg.c:327-330 | 行為相同 | 從框架讀回保存的游標 X、Y 寫回 0x53AB1、0x53AB5，`MOV EAX,EBX` 回傳 `hit_count`；`JMP 0x114FF` 進入另一個函式的共用尾段（`ADD ESP,0x10`、`POP EDI/ESI/EBX`、`RET`），是編譯器併合相同尾段，重建版自己的尾段指令相同 |

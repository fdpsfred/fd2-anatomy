# fd2_mark_opposing_unit_tiles

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000145cd-000145da | src/gfx/rndscene.c:440-445 | 行為相同 | 入口 `PUSH 0x18`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有配置區域變數。cdecl、一個堆疊參數：`[ESP+0x10]` 是入口 +4，讀進 EDI 後整個函式只拿來 `TEST EDI,EDI`；呼叫者以 `ADD ESP,4` 清除（`watcom_abi.md`）。src/ 的 `uint32 acting_team` 同為一個 32 位元堆疊參數；重建版的探測量、保存的暫存器與參數位置相同 |
| 000145de-000145e6 | src/gfx/rndscene.c:452-453 | 行為相同 | 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值在迴圈前讀進 EBX 一次、迴圈內不重讀，ESI（索引）清 0，跳到 0x145EC 的條件。src/ 在迴圈前把指標指定給 `unit`、for 的初始式把 `i` 設 0，重建版同為 `MOV EBX,[...]`、`XOR ESI,ESI`、`JMP` 到條件 |
| 000145e8-000145f2 | src/gfx/rndscene.c:453 | 行為相同 | 遞增 `ADD EBX,0x50`（`runtime_char` 大小，`unit++`）再 `INC ESI`（`i++`）；條件 `CMP ESI,[0x53BEB]`（`data_fd2_battle_runtime_char_count`，每輪重讀）、`JGE` 有號比較，索引 ≥ 筆數時跳到 0x145C9 的共用收尾（`POP EDI`、`POP ESI`、`POP EBX`、`RET`，與本函式的保存順序相符）。筆數 0 或負數時 0 次。src/ 的 `int32 i` 與 `int32` 全域比較，同為有號跳躍；`unit++, i++` 的順序與原版的兩條遞增相同。重建版跳到自己模組中同樣內容的收尾，不影響行為 |
| 000145f4-000145ff | src/gfx/rndscene.c:454-458 | 行為相同 | `MOVZX EAX,byte [EBX]`（`pos_x`）、`MOVZX ECX,byte [EBX+1]`（`pos_y`）在死亡判斷之前零延伸讀出；`TEST byte ptr [EBX+5],1`（`flags` 的 `CHARFLAG_DEAD`）、`JNZ 0x145E8`：死亡角色跳到下一筆，先讀的座標不使用。src/ 先把兩個 uint8 欄位指定給 uint32 的 `x`、`y`，再以 `flags & (int)CHARFLAG_DEAD` 判斷後 `continue`，重建版同為兩條 `MOVZX` 與 `TEST byte ptr`；只差 x 放 EDX（原版 EAX） |
| 00014601-00014617 | src/gfx/rndscene.c:459-460 | 行為相同 | `TEST EDI,EDI`、`JNZ 0x1460D`：參數為 0 時 `MOVZX EDX,byte [EBX+6]`（`team`）、`TEST`、`JNZ 0x14619`，隊伍不是 0 就標記；隊伍是 0 時落到 0x1460D 再測一次參數，為 0 而 `JZ 0x145E8` 跳過。參數不為 0 時 0x1460D 不跳，再讀 `team`，不是 0 就 `JNZ 0x145E8` 跳過、是 0（`TEAM_ENEMY`）就落到 0x14619 標記。src/ 的 `(acting_team == TEAM_ENEMY && team != TEAM_ENEMY) \|\| (acting_team != TEAM_ENEMY && team == TEAM_ENEMY)` 都是相等比較，重建版編出同樣的兩次參數測試與兩次 `team` 讀取；只差 team 放 EAX（原版 EDX） |
| 00014619-00014623 | src/gfx/rndscene.c:461 | 行為相同 | 由右到左推入 y（ECX）、x（EAX），呼叫 fd2_mark_unit_and_adjacent_tiles（0x14625，cdecl 兩個參數），`ADD ESP,8`，`JMP 0x145E8` 回到遞增。src/ 以 `x`、`y` 呼叫 battle.h 宣告的 `(uint32 x, uint32 y)`，推入順序相同；重建版推入 ECX、EDX |

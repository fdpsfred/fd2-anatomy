# fd2_check_battle_end_condition

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000205be-000205c3 | src/battle/btl_turn.c:327-328 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；沒有參數、沒有回傳值（`watcom_abi.md`） |
| 000205c8-000205c9 | src/battle/btl_turn.c:333 | 行為相同 | 保存 EBX 後把 2（`BATTLE_END_VICTORY`）以 32 位元寫入 `data_fd2_battle_end_code`（0x53ECC，src/ 宣告為 `uint32`）；這是掃描之前的唯一寫入 |
| 000205d3-000205d5 | src/battle/btl_turn.c:334 | 行為相同 | `i = 0`（EDX 清 0）後跳到迴圈條件 0x2067E；迴圈本體被編譯器排在下一個函式 `fd2_init_battle_state_for_chapter`（0x205DA）之後，屬於版面，不影響行為 |
| 0002067d-00020684 | src/battle/btl_turn.c:334 | 行為相同 | `i++` 後與 `data_fd2_battle_runtime_char_count`（0x53BEB，`int32`）比較，`JGE` 跳出是有號比較；src/ 的 `int i < int32` 同為有號。計數 ≤ 0 時迴圈 0 次，結束碼維持 2 |
| 00020686-00020696 | src/battle/btl_turn.c:335 | 行為相同 | i 經 SHL 2、ADD、SHL 4 成為 i×0x50（`sizeof(runtime_char)`），加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的指標值，就是 `&ptr[i]`；只讀記憶體 |
| 00020698-0002069e | src/battle/btl_turn.c:338 | 行為相同 | 讀 +0x06 `team`（`MOVZX` 零擴展的 uint8）、`TEST`／`JNZ`：不是 0（`TEAM_ENEMY`）就跳回遞增，與 `unit->team == TEAM_ENEMY` 的短路求值相同 |
| 000206a0-000206a4 | src/battle/btl_turn.c:339 | 行為相同 | `TEST byte ptr [EAX+0x5],0x1`：+0x05 `flags` 的位元 0（`CHARFLAG_DEAD`）為 1（已死亡）就跳回遞增；src/ 以 `(int)CHARFLAG_DEAD` 遮罩，編出同樣在原位測試位元組的指令 |
| 000206a6-000206ac | src/battle/btl_turn.c:340 | 行為相同 | 存活的敵方角色：把 EBX 寫入結束碼，EBX 此時是剛讀出而為 0 的 `team`，即 0（`BATTLE_END_CONTINUE`）；寫入後不跳出，繼續掃描到最後，與 src/ 沒有 `break` 相同 |
| 000206ae-000206b7 | src/battle/btl_turn.c:344 | 行為相同 | 迴圈後重新讀 `data_fd2_battle_runtime_char_array_ptr`，不加索引位移，即第 0 個元素的 +0x05 `flags`；`TEST byte ptr [EAX+0x5],0x1`／`JZ`：位元 0 為 0 就跳過寫入。不論計數多少都讀第 0 個元素，src/ 相同 |
| 000206b9 | src/battle/btl_turn.c:345 | 行為相同 | 把 1（`BATTLE_END_DEFEAT`）以 32 位元寫入結束碼；排在掃描之後，所以覆蓋 2 與 0 |
| 000206c3-000206c4 | src/battle/btl_turn.c:347 | 行為相同 | 還原 EBX 後 `RET`，沒有回傳值 |

# fd2_chapter_26_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020b3c-00020b41 | src/field/chpost.c:581-583 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI`、0x11982 `ADD ESP,0x4` 清除），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020b46 | src/field/chpost.c:585 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 00020b4b-00020b57 | src/field/chpost.c:588 | 行為相同 | 推入立即數 1 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JNZ 0x20B67` 在回傳非 0 時直接跳到寫入，是短路 OR 的第一項（只比零，沒有有號或無號之分）；1 是戰場 runtime_char 陣列索引，不是角色編號：第 26 章（章節編號 0x19）出擊確認時 0x31D28-0x31D39 先後以悠妮（9）與亞齊梅吉（0x1D）呼叫 `fd2_pin_required_char_to_party_slot1`，後者把亞齊梅吉放進槽位 1、其餘依序後移，所以槽位 1 是亞齊梅吉 |
| 00020b59-00020b65 | src/field/chpost.c:589 | 行為相同 | 只在槽位 1 存活時執行；推入立即數 2 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20B71` 在回傳 0 時跳過寫入，與 src/ 短路 OR 第二項的 `!= 0` 相同；槽位 2 是先被釘到槽位 1、再被亞齊梅吉擠到槽位 2 的悠妮 |
| 00020b67 | src/field/chpost.c:590 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020b71 | src/field/chpost.c:592 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

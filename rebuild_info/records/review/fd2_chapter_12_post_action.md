# fd2_chapter_12_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002073d-00020742 | src/field/chpost.c:90-92 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020747 | src/field/chpost.c:94 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 0002074c-00020758 | src/field/chpost.c:96-97 | 行為相同 | 推入立即數 0xE 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20764` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 條件相同（只比零，沒有有號或無號之分）；0xE 是戰場 runtime_char 陣列索引（米亞斯多德），不是角色編號 |
| 0002075a | src/field/chpost.c:98 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020764 | src/field/chpost.c:100 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

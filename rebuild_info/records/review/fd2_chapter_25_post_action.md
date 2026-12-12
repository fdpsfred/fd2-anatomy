# fd2_chapter_25_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020b14-00020b19 | src/field/chpost.c:520-522 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI`、0x11982 `ADD ESP,0x4` 清除），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020b1e | src/field/chpost.c:524 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 00020b23-00020b2f | src/field/chpost.c:526-527 | 行為相同 | 推入立即數 0x10 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20B3B` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 條件相同（只比零，沒有有號或無號之分）；0x10 是戰場 runtime_char 陣列索引（第 25 章 FDFIELD.DAT 戰場資料 byte[1] 為 16，fd2_load_chapter_battle_data 在 0x1099A 以它起算空位、0x10B3E 生成群組 0，第 0 筆出場紀錄是聖寇拉斯），不是角色編號 |
| 00020b31 | src/field/chpost.c:528 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020b3b | src/field/chpost.c:530 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

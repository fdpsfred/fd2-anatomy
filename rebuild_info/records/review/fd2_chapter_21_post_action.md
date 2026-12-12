# fd2_chapter_21_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020a51-00020a56 | src/field/chpost.c:415-417 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020a5b | src/field/chpost.c:419 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 00020a60-00020a6c | src/field/chpost.c:421-422 | 行為相同 | 推入立即數 0x10 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JNZ 0x20A7C` 在回傳非 0 時直接跳到寫入，是 `\|\|` 左項成立時的短路，只比零，沒有有號或無號之分；0x10 是戰場 runtime_char 陣列索引（希爾法），不是角色編號 |
| 00020a6e-00020a7a | src/field/chpost.c:423 | 行為相同 | 只在左項回傳 0 時執行：推入立即數 0x11 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20A86` 在回傳 0 時跳過寫入，與 `!= 0` 條件相同；0x11 是戰場 runtime_char 陣列索引（羅蘭） |
| 00020a7c | src/field/chpost.c:424 | 行為相同 | 兩條路徑（0x20A6C 跳入、0x20A7A 不跳）都到這裡：以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020a86 | src/field/chpost.c:426 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

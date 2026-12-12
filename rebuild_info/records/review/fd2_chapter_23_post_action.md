# fd2_chapter_23_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020aaf-00020ab4 | src/field/chpost.c:488-490 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI` 推入、0x11982 `ADD ESP,0x4` 清除），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020ab9-00020ac5 | src/field/chpost.c:492 | 行為相同 | 推入立即數 0 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JNZ 0x20AF1` 在回傳非 0 時直接跳到寫入敗北碼，即 `\|\|` 的短路；只比零，沒有有號或無號之分 |
| 00020ac7-00020ad3 | src/field/chpost.c:493 | 行為相同 | 只在戰場槽 0 存活時走到；以立即數 1 呼叫 `fd2_check_char_is_dead` 並清除參數，回傳非 0 時 `JNZ 0x20AF1` 短路到寫入敗北碼 |
| 00020ad5-00020ae1 | src/field/chpost.c:494 | 行為相同 | 只在槽 0、1 都存活時走到；以立即數 0x10（卡里斯）呼叫 `fd2_check_char_is_dead` 並清除參數，回傳非 0 時 `JNZ 0x20AF1` 短路到寫入敗北碼 |
| 00020ae3-00020aef | src/field/chpost.c:495 | 行為相同 | 只在槽 0、1、0x10 都存活時走到；以立即數 0x11（羅德曼）呼叫 `fd2_check_char_is_dead` 並清除參數，回傳 0 時 `JZ 0x20AFB` 跳過寫入，非 0 時落到 0x20AF1，與 `\|\|` 最後一項的條件相同 |
| 00020af1 | src/field/chpost.c:496 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值；四條路徑（三個 JNZ 與最後一項落下）都到這裡 |
| 00020afb-00020b07 | src/field/chpost.c:499 | 行為相同 | 不論前段是否寫入都執行；以立即數 0x12（機甲隊長）呼叫 `fd2_check_char_is_dead` 並清除參數，回傳 0 時 `JZ 0x20B13` 跳過寫入，與 src/ 的 `!= 0` 條件相同 |
| 00020b09 | src/field/chpost.c:500 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code` 立即數 2（`BATTLE_END_VICTORY`），在 0x20AF1 的寫入之後執行，所以兩條件同時成立時留下 2，與 src/ 的敘述順序相同 |
| 00020b13 | src/field/chpost.c:502 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

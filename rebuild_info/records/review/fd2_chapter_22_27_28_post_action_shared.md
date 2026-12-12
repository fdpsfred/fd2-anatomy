# fd2_chapter_22_27_28_post_action_shared

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020a87-00020a8c | src/field/chpost.c:446-448 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI`、0x11982 `ADD ESP,0x4`），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020a91 | src/field/chpost.c:450 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 00020a96-00020aa2 | src/field/chpost.c:452-453 | 行為相同 | 推入立即數 1 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20AAE` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 條件相同（只比零，沒有有號或無號之分）；1 是戰場 runtime_char 陣列索引（出戰確認選單以 `fd2_pin_required_char_to_party_slot1` 釘進第 1 格的必要同伴：第 22 章希爾法、第 27、28 章悠妮），不是角色編號 |
| 00020aa4 | src/field/chpost.c:454 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020aae | src/field/chpost.c:456 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

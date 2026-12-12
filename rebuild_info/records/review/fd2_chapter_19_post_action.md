# fd2_chapter_19_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020926-0002092b | src/field/chpost.c:305-307 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（各派送點如 0x1197A `PUSH ESI`、0x11982 `ADD ESP,0x4`），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020930 | src/field/chpost.c:309 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值，與 src/ 的呼叫敘述相同 |
| 00020935-0002093c | src/field/chpost.c:312 | 行為相同 | 以 dword 讀 `data_fd2_battle_turn_counter`（0x53BEF）與立即數 6 比較，`JLE 0x20956` 是有號比較，在回合 ≤ 6 時跳到 RET；src/ 中該全域宣告為 `int32`，`> 6` 也是有號比較，條件相同；6 是第 19 章劇情指定的回合門檻，保留字面 |
| 0002093e-0002094a | src/field/chpost.c:314 | 行為相同 | 推入立即數 0x40 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），呼叫後 `ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20956` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 條件相同（只比零）；0x40 是戰場 runtime_char 陣列索引（巴拿羅西亞），不是角色編號 |
| 0002094c | src/field/chpost.c:315 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 00020956 | src/field/chpost.c:318 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

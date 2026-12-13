# fd2_chapter_30_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020bf5-00020bfa | src/field/chpost.c:680-682 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI`、0x11982 `ADD ESP,0x4` 清除），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值；不呼叫 `fd2_check_battle_end_condition`，src/ 也沒有呼叫 |
| 00020bff-00020c0b | src/field/chpost.c:685 | 行為相同 | 推入立即數 0x14 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20C17` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 相同（只比零，沒有有號或無號之分）；0x14 是戰場 runtime_char 陣列索引，不是角色編號：第 30 章 FDFIELD.DAT 戰場標頭的隊伍槽數是 20（0..0x13），spawn 記錄 0（char_id 0x7E `UNIT_SKY_FIEND`，空魔神）排在其後的槽位 0x14 |
| 00020c0d | src/field/chpost.c:686 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 2（`BATTLE_END_VICTORY`），宣告為 uint32，寬度相同；寫前不讀原值；之後落到 0x20C17，與 src/ 的下一個 if 相同 |
| 00020c17-00020c23 | src/field/chpost.c:689 | 行為相同 | 不論前一項結果都會執行；推入立即數 0 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20C2F` 在回傳 0 時跳過寫入；槽位 0 是隊伍的主角索爾 |
| 00020c25 | src/field/chpost.c:690 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code` 立即數 1（`BATTLE_END_DEFEAT`），覆蓋 0x20C0D 可能寫入的 2 |
| 00020c2f-00020c3b | src/field/chpost.c:693 | 行為相同 | 不論前兩項結果都會執行；推入立即數 1 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20C6E` 在回傳 0 時直接跳到 `RET`；槽位 1 是悠妮：第 30 章大於 CH26，出擊確認時以悠妮（9）呼叫 `fd2_pin_required_char_to_party_slot1` 把她放進隊伍槽位 1 |
| 00020c3d-00020c61 | src/field/chpost.c:694-695 | 行為相同 | 由右至左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 7，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 `fd2_display_dialog_scene`（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00020c64 | src/field/chpost.c:696 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code` 立即數 1（`BATTLE_END_DEFEAT`），是函式最後一次寫入 |
| 00020c6e | src/field/chpost.c:698 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

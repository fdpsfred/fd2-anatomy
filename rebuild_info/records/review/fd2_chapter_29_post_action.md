# fd2_chapter_29_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020b72-00020b77 | src/field/chpost.c:627-629 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg（派送點 0x1197A `PUSH ESI` 經 0x51B19 表的 0x51B89 表項呼叫、0x11982 `ADD ESP,0x4` 清除），本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020b7c-00020b85 | src/field/chpost.c:632 | 行為相同 | 0x20B7C 以 dword 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（0x53AD5，宣告為 `uint8 *`）到 EAX，0x20B81 以 byte 讀 [EAX+0x12] 與 0 比較，等於 0 時 `JZ 0x20B9D` 跳過其餘兩項與勝利碼寫入，是短路 AND 的第一項（只比零，沒有有號或無號之分）；第 0x12 項由第 29 章第一隻龍的掉落事件 `fd2_chapter_event_handler_49__ch29_dragon_down_1` 寫成 1 |
| 00020b87-00020b8b | src/field/chpost.c:633 | 行為相同 | 沿用 EAX 中的同一個指標（期間沒有寫入，src/ 第二次讀全域與重用相同），byte 讀 [EAX+0x13] 與 0 比較，等於 0 時 `JZ 0x20B9D`；第 0x13 項由 `fd2_chapter_event_handler_4d__ch29_dragon_down_2` 寫成 1 |
| 00020b8d-00020b91 | src/field/chpost.c:634 | 行為相同 | byte 讀 [EAX+0x14] 與 0 比較，等於 0 時 `JZ 0x20B9D`；第 0x14 項由 `fd2_chapter_event_handler_4e__ch29_dragon_down_3` 寫成 1；三項都非 0 才落到寫入 |
| 00020b93 | src/field/chpost.c:635 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC，宣告為 uint32）立即數 2（`BATTLE_END_VICTORY`），寫前不讀原值 |
| 00020b9d-00020ba9 | src/field/chpost.c:638 | 行為相同 | 不論前面結果都執行；推入立即數 0 作為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20BB5` 在回傳 0 時跳過寫入，與 src/ 的 `!= 0` 相同；0 是戰場 runtime_char 陣列索引，槽位 0 是主角 |
| 00020bab | src/field/chpost.c:639 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code` 立即數 1（`BATTLE_END_DEFEAT`），覆蓋 0x20B93 可能寫入的勝利碼 |
| 00020bb5-00020bc1 | src/field/chpost.c:643 | 行為相同 | 不論前面結果都執行；推入立即數 1 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX` 加 `JZ 0x20BF4` 在回傳 0 時直接跳到 `RET`；1 是戰場 runtime_char 陣列索引，不是角色編號：出擊確認 `fd2_run_recruitment_or_branch_screen` 在章節編號大於 0x19 時（0x31CEF `CMP [0x53C03],0x19`、`JLE` 不成立）推入 9 並在 0x31D34 呼叫 `fd2_pin_required_char_to_party_slot1`，第 29 章（章節編號 0x1C）因此把悠妮（9）放進槽位 1 |
| 00020bc3-00020be7 | src/field/chpost.c:644-645 | 行為相同 | 依 cdecl 由右到左推入 9 個參數：blink_flag 1、`DIALOG_LINE_HEIGHT` 0x13、`DIALOG_TEXT_BG_COLOR` 0x4A、`DIALOG_TEXT_SHADOW_COLOR` 0x4C、`DIALOG_TEXT_FILL_COLOR` 0xCD、`SCREEN_PITCH` 0x140、`SCREEN_BASE` 0xA0000、頁 9，最後以 dword 推入 `data_fd2_current_chapter_text_ptr`（0x53A79）的值（src/ 轉成 uint32 傳入，寬度相同）；`CALL 0x15F84`（`fd2_display_dialog_scene`），回傳值不用；`ADD ESP,0x24` 清除 9 個參數 |
| 00020bea | src/field/chpost.c:646 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code` 立即數 1（`BATTLE_END_DEFEAT`），在對話顯示完之後，覆蓋前面寫入的結束碼 |
| 00020bf4 | src/field/chpost.c:648 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

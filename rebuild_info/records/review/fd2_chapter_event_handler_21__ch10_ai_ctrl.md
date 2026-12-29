# fd2_chapter_event_handler_21__ch10_dialog_with_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034c1e-00034c23 | src/field/chevt1.c:1484-1486 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034c28-00034c4c | src/field/chevt1.c:1488-1489 | 行為相同 | 由右到左推入 blink_flag 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 2、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr`，第 1 個參數），`CALL fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 由呼叫者清除 9 個參數；回傳值不使用 |
| 00034c4f-00034c59 | src/field/chevt1.c:1490 | 行為相同 | 讀 `data_fd2_battle_runtime_char_array_ptr`（[0x53A45]），加 0x3C0（0xC × `RUNTIME_CHAR_SIZE` 0x50）指向第 0xC 個元素，以 byte MOV 把 +0x34 的 `ai_class` 整個寫成 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0），寫前不讀原值，與 src/ 的整欄指派相同 |
| 00034c5d-00034c6b | src/field/chevt1.c:1491-1492 | 行為相同 | 重新讀 [0x53A45]，加 0x410（0xD × 0x50）指向第 0xD 個元素，同樣以 byte MOV 把 `ai_class` 寫成 0；兩次寫入在對話之後、先 0xC 後 0xD，與 src/ 順序相同；`RET` 返回，本體沒有其他全域寫入 |

# fd2_chapter_event_handler_24__ch12_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034cb3-00034cb8 | src/field/chevt1.c:1644-1646 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00034cbd-00034cc7 | src/field/chevt1.c:1648 | 行為相同 | 讀出 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的指標值，加 0x460（角色槽 0xE × `RUNTIME_CHAR_SIZE` 0x50）指向第 0xE 個元素，再以 byte 寫入 +0x34（`ai_class`）立即數 0x83（`AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_CHASE_CHAR`）；寫前不讀原值，整個 byte 被覆蓋，與 src/ 的指定相同；沒有其他全域寫入 |
| 00034ccb | src/field/chevt1.c:1649 | 行為相同 | 一般 `RET`，不清除參數，與 cdecl 相同 |

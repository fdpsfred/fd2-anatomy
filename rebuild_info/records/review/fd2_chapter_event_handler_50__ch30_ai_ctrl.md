# fd2_chapter_event_handler_50__ch30_ai_ctrl

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035f5a-00035f5f | src/field/chevt2.c:1438 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`__CHK` 返回時彈出自己的參數，ESP 回到入口；函式以 cdecl 從堆疊取 1 個參數 `stepping_char_id`（事件處理表 0x51CD1 項的統一參數），本體與借用的尾段都不讀它，對應 src/ 的 `(void)stepping_char_id;`（1440 行）；沒有回傳值 |
| 00035f64-00035f6a | src/field/chevt2.c:1442 | 行為相同 | 依 cdecl 由右到左推入 `AI_CLASS_SCORED_ACTION`（0xB）、結束索引 0x14、起始索引 0x14，與 src/ 的三個引數順序相同；`JMP 0x356AE` 進入 fd2_chapter_event_handler_3c__ch26_ai_ctrl 第二次呼叫的尾段：`CALL 0x3419C`（fd2_set_combat_aux_block_byte_d_low4_for_char_range）、`ADD ESP,0xC` 由呼叫者清除三個參數、bare `RET`（0x356B6）返回本函式的呼叫者。進入 0x356AE 時堆疊只有三個參數與返回位址，與一般的 CALL／ADD／RET 相同，是編譯器合併相同尾段；回傳值不使用，本函式沒有其他全域寫入 |

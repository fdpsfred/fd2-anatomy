# fd2_chapter_event_handler_3f__ch27_portrait_cutscene

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000358c7-000358cc | src/field/chevt2.c:740-743 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體與借用的尾段都不讀它（src/ 以 `(void)event_arg` 表示），沒有保存暫存器、沒有區域變數，沒有回傳值 |
| 000358d1-000358dc | src/field/chevt2.c:744 | 行為相同 | 依 cdecl 由右到左推入出場群組值 1、目標 Y 0x1B、目標 X 3，與 src/ 的三個引數順序相同；`CALL 0x35822`（fd2_cinematic_chapter_portrait_dump_with_white_flash，cdecl）後 `ADD ESP,0xc` 清除；沒有回傳值可用 |
| 000358df-000358e5 | src/field/chevt2.c:745-746 | 行為相同 | 依 cdecl 由右到左推入出場群組值 2、目標 Y 0x1B、目標 X 0xF，`JMP 0x35318` 進入 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash 的 `CALL 0x35822`、`ADD ESP,0xc`、`RET`：callee 收到的三個參數與直接呼叫相同，`RET` 回到本函式的呼叫者。src/ 呼叫 fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash，它以同樣三個參數呼叫 callee 後返回，callee 收到的參數與返回後的狀態都相同；全函式沒有全域寫入、迴圈與亂數抽取 |

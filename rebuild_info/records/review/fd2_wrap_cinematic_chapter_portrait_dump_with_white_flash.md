# fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035318-00035320 | src/field/chevt2.c:228-230、718 | 行為相同 | 原版沒有序言，入口時 ESP +0、+4、+8 是進入者推好的目標 X、目標 Y 與出場群組值，+0xC 是進入者的返回位址；進入者是 fd2_chapter_event_handler_34__ch23_portrait_cutscene（0x35316 後落入）與 fd2_chapter_event_handler_3f__ch27_portrait_cutscene（0x358E5 `JMP`），沒有 CALL 呼叫這個入口。`CALL 0x35822`（fd2_cinematic_chapter_portrait_dump_with_white_flash，cdecl）以這三個值原樣當第 1～3 個參數，`ADD ESP,0xc` 清掉它們，`RET` 回到進入者的呼叫者，沒有設定 EAX。這是兩個沒有框架的 handler 共用的結尾，進入時沿用進入者的堆疊，不是可以獨立呼叫的函式，src/ 沒有定義（`rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」）；重建版的兩個 handler 各自以同樣三個參數直接呼叫 fd2_cinematic_chapter_portrait_dump_with_white_flash 後返回，callee 收到的參數與返回後的狀態都相同；沒有全域寫入、迴圈與亂數抽取 |

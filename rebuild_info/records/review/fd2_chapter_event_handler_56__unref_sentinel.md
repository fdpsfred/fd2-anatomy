# fd2_chapter_event_handler_56__unref_sentinel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360e3-000360e8 | src/field/chevt2.c:1665-1668 | 行為相同 | 編譯器序言 `PUSH 0x4` 後 `JMP 0x360DD`，跳進 fd2_chapter_event_handler_55__unref_sentinel 本體內的 `CALL __CHK`（0x36CD7）與 `RET`（0x360E2）共用尾段：淨效果是探測量 4 的堆疊探測後直接返回，與 handler 0x55 的本體相同，src/ 同樣是空本體，重建版的探測量也是 4。`RET` 不帶清除量（cdecl，由呼叫者如 0x1A861、0x1AC21 以 `ADD ESP,4` 清除，`watcom_abi.md`）；不讀入口 ESP 以上的堆疊，src/ 的 `(void)event_arg` 不產生指令。沒有回傳值，原型是 void；沒有記憶體寫入、呼叫、I/O 與亂數抽取，沒有分支與迴圈 |

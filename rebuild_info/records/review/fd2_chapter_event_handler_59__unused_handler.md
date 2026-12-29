# fd2_chapter_event_handler_59__unref_sentinel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360f8-000360f8 | src/field/chevt2.c:1743-1744 | 行為相同 | 編譯器序言的 `PUSH 0x4`，是堆疊探測量，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。重建版的探測量同為 4 |
| 000360fd-000360fd | src/field/chevt2.c:1745-1746 | 行為相同 | `JMP 0x360DD` 進 fd2_chapter_event_handler_55__unref_sentinel 的 `CALL __CHK`（0x36CD7）／`RET` 尾段，是相同尾段合併，效果等於自己做堆疊探測後直接 `RET`；src/ 是空本體，共用與否不改變行為。`RET` 不帶清除量（cdecl，由呼叫者如 0x1A861、0x1AC21 以 `ADD ESP,4` 清除，`watcom_abi.md`）；不讀入口 ESP 以上的堆疊，src/ 的 `(void)event_arg` 不產生指令。沒有回傳值，原型是 void；沒有記憶體寫入、呼叫、I/O 與亂數抽取 |

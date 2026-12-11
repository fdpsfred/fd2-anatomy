# fd2_chapter_event_handler_58__unref_sentinel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360f1-000360f6 | src/field/chevt2.c:1720-1723 | 行為相同 | 編譯器序言 `PUSH 0x4` 推入堆疊探測量，接著 `JMP 0x360DD` 跳進 fd2_chapter_event_handler_55__unref_sentinel 的 `CALL __CHK`（0x36CD7）`; RET` 尾段，是內容相同的空本體被合併成同一個尾段；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。重建版的探測量同為 4，共用尾段與否不改變行為：__CHK 檢查堆疊後以 `RET 4` 清掉推入的 4，回到 0x360E2 的 `RET`。該 `RET` 不帶清除量（cdecl，由呼叫者如 0x1A861、0x1AC21 以 `ADD ESP,4` 清除，`watcom_abi.md`）；本體與尾段都不讀入口 ESP 以上的堆疊，src/ 的 `(void)event_arg` 不產生指令。沒有回傳值，原型是 void；沒有記憶體寫入、呼叫遊戲函式、I/O 與亂數抽取 |

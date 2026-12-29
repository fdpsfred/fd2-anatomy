# fd2_chapter_event_handler_57__unref_sentinel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360ea-000360ea | src/field/chevt2.c:1692-1693 | 行為相同 | 編譯器序言 `PUSH 0x4`，是 `__CHK` 的堆疊探測量，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。重建版的探測量同為 4 |
| 000360ef-000360ef | src/field/chevt2.c:1694-1695 | 行為相同 | `JMP 0x360DD` 進入 fd2_chapter_event_handler_55__unref_sentinel 的 `CALL __CHK`（0x36CD7）；`RET` 尾段（0x360E2）：探測後直接 `RET`，不帶清除量（cdecl，由呼叫者如 0x1A861、0x1AC21 以 `ADD ESP,4` 清除，`watcom_abi.md`）。共用尾段是編譯器的合併，src/ 的空本體產生自己的 `CALL __CHK; RET`，行為相同。本體與尾段都不讀入口 ESP 以上的堆疊，src/ 的 `(void)event_arg` 不產生指令。沒有回傳值，原型是 void；沒有記憶體寫入、遊戲函式呼叫、I/O 與亂數抽取 |

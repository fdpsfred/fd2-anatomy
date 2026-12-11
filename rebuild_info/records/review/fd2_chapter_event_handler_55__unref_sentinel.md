# fd2_chapter_event_handler_55__unref_sentinel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000360d8-000360dd | src/field/chevt2.c:1640-1641 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，src/ 沒有區域變數。重建版的探測量同為 4。0x360DD 的 `CALL __CHK` 同時是 handler 0x56..0x59 以 `JMP` 共用的尾段起點（0x360E8、0x360EF、0x360F6、0x360FD），它們推入的探測量也是 4，src/ 各自是空本體，共用與否不改變行為 |
| 000360e2-000360e2 | src/field/chevt2.c:1642-1643 | 行為相同 | 直接 `RET`，不帶清除量（cdecl，由呼叫者如 0x1A861、0x1AC21 以 `ADD ESP,4` 清除，`watcom_abi.md`）；本體不讀入口 ESP 以上的堆疊，src/ 的 `(void)event_arg` 不產生指令。沒有回傳值，原型是 void；沒有記憶體寫入、呼叫、I/O 與亂數抽取 |

# fd2_set_confirm_check_done_flag

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033faf-00033fb4 | src/battle/btl_init.c:466-467 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有保存暫存器、沒有 `SUB ESP`，函式不讀任何暫存器或堆疊參數，與 src/ 的 `void` 參數列相同 |
| 00033fb9-00033fc0 | src/battle/btl_init.c:468-469 | 行為相同 | `MOV byte ptr [0x53A44],1` 是 byte 寬度寫入 `data_fd2_ui_confirm_check_done_flag`（src/ 宣告為 `uint8`），無條件、值 1；沒有其他全域寫入、I/O 或亂數抽取。`RET` 不清堆疊，沒有回傳值，與 `void` 相同 |

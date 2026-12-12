# fd2_check_battle_end_default_handler

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000205b4-000205b9 | src/battle/btl_turn.c:379-382 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，之後沒有自己的 `RET`，直接落入緊接其後的 `fd2_check_battle_end_condition`（0x205BE，無參數、無回傳值）並由它的 `RET` 返回；src/ 寫成呼叫 `fd2_check_battle_end_condition()` 的包裝函式，執行的工作與返回點相同。堆疊參數 `char_idx`（入口 ESP+4，呼叫者以 `ADD ESP,4` 清除，`watcom_abi.md` 的 cdecl 堆疊呼叫）兩邊都沒有讀取；沒有全域寫入，副作用全在被落入的函式 |

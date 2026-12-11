# fd2_check_party_has_char_id

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033499-000334a3 | src/util/misc.c:118-120 | 行為相同 | `PUSH 0x8`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的 8，回來時 ESP 等於入口值；`PUSH EBX` 保存迴圈中用來放「索引 × 0x50」的 EBX。重建版的序言與保存相同（`PUSH 8`、fixup 指向 `__CHK`、`PUSH EBX`），探測值 8 與原版相同 |
| 000334a4-000334b3 | src/util/misc.c:122 | 行為相同 | `[ESP+8]` 是保存 EBX 之後的第 1 個堆疊參數 char_id（`-3s` 堆疊呼叫，入口 ESP+4），整個 dword 載入 ECX、不做擴展，對應參數 `uint32 char_id`。`XOR EDX,EDX` 把索引 i 設成 0，`JMP` 到測試；`INC EDX` 是 `i++`；`CMP EDX,[0x53BFB]`（fixup 指向 `data_fd2_shared_menu_party_member_count`，dword）後 `JGE` 離開，是有號比較，對應 `int i` 與 `int32` 全域的 `i < data_fd2_shared_menu_party_member_count`。計數是 0 或負數時迴圈 0 次，直接到 0x334D5 回 0 |
| 000334b5-000334cc | src/util/misc.c:123-127 | 行為相同 | `MOV EAX,EDX`、`SHL EAX,2`、`LEA EBX,[EDX+EAX]`、`SHL EBX,4` 得 i × 0x50（`sizeof(runtime_char)`，32 位元乘法），`MOV EAX,[0x53BF7]`（fixup 指向 `data_fd2_shared_menu_party_roster_buffer_ptr`）每次迭代重讀名冊指標，`MOVZX EAX,byte [EBX+EAX+8]` 讀第 i 筆 `runtime_char` 的 +0x08 `char_id`（uint8，零擴展），與 ECX 的 char_id 做 32 位元相等比較，不相等就 `JNZ` 回到 0x334AC 遞增；相等比較沒有號性問題，char_id 大於 0xFF 時永遠不相等，兩邊相同。重建版以 `(*(runtime_char **)&global)[i].char_id` 讀出的指令逐條相同（暫存器、定址模式都一樣）；把全域的值轉成指標或以整數相加的寫法會變成 `ADD EAX,[指標]`、`[EAX+8]`，不用 EBX，見 src 第 123-126 行的註解。迴圈內沒有寫入、沒有呼叫 |
| 000334ce-000334d4 | src/util/misc.c:128 | 行為相同 | 找到時 `MOV EAX,1`、`POP EBX`、`RET`：回傳 1 在 EAX，還原 EBX；`RET` 不清除參數，由呼叫者清除（`-3s`，`watcom_abi.md`） |
| 000334d5-000334d8 | src/util/misc.c:131 | 行為相同 | 迴圈跑完（含 0 次）時 `XOR EAX,EAX`、`POP EBX`、`RET` 回傳 0。整個函式沒有全域寫入、I/O 或亂數抽取 |

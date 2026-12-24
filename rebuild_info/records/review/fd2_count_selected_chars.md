# fd2_count_selected_chars

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000320ce-000320d8 | src/util/misc.c:208-210 | 行為相同 | `PUSH 0x8`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的 8；`PUSH EBX` 保存迴圈中放計數的 EBX。重建版的序言與保存相同（`PUSH 8`、fixup 指向 `__CHK`、`PUSH EBX`），探測值 8 與原版相同 |
| 000320d9-000320e1 | src/util/misc.c:213-214 | 行為相同 | `[ESP+8]` 是保存 EBX 之後的第 1 個堆疊參數 sel_state（`-3s` 堆疊呼叫，入口 ESP+4），整個 dword 載入 ECX，對應 `uint32 sel_state`；`XOR EBX,EBX` 是 `count = 0`，`XOR EAX,EAX` 是 `i = 0`，`JMP` 跳到測試。迴圈本體沒有 `continue`，重建版的排列（先跳到測試、遞增在測試之前）與原版相同 |
| 000320e3-000320ed | src/util/misc.c:214,221 | 行為相同 | `INC EAX` 是 `i++`；每圈以 32 位元重讀 `[0x53BFB]`（fixup 指向 `data_fd2_shared_menu_party_member_count`，int32）、`DEC EDX` 減 1，`CMP EAX,EDX`、`JGE` 離開是有號比較，對應 `int i` 與 `int32` 全域的 `i < data_fd2_shared_menu_party_member_count - 1`（兩邊都有號，減 1 在 32 位元做）。人數是 1 以下時迴圈 0 次，回傳 0。原版的 `JGE` 落在 fd2_town_facility_menu_input_loop 本體內 0x2D85B 的共用尾段（不同的 src 檔），重建版落在本函式自己的尾段。共用尾段 `MOV EAX,EBX`、`POP EBX`、`RET`（位在擁有者的本體內，所以不另成一段）是 `return count`：回傳 count（int）在 EAX，還原 EBX，`RET` 不清除參數，由呼叫者清除（`-3s`，`watcom_abi.md`）；重建版自己的尾段是同樣三條指令 |
| 000320f3-000320fa | src/util/misc.c:217-218 | 行為相同 | `CMP byte ptr [ECX+EAX],0` 讀陣列第 i 個 byte 與 0 比較，`JZ` 為 0 時回到遞增，否則 `INC EBX` 是 `count++`、`JMP` 回到遞增。src/ 寫成真值測試 `if (((const uint8 *)sel_state)[i])`，重建版編成同一條 `CMP byte [ECX+EAX],0`（寫成 `!= 0` 會變成 `MOVZX`、`TEST`，`original_compiler.md`「比較、遮罩、常數與迴圈」）；索引是 int、位址是 sel_state 加 i，只讀不寫，沒有呼叫。整個函式沒有全域寫入、I/O 或亂數抽取 |

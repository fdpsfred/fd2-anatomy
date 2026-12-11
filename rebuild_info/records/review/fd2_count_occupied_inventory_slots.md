# fd2_count_occupied_inventory_slots

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b8a6-0001b8b0 | src/ui_menu/status.c:125-130 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `count`（EBX）、`unit`（ECX）、`slot`（EAX）、`entry`（EDX）都在暫存器，沒有堆疊上的區域變數 |
| 0001b8b1-0001b8b1 | src/ui_menu/status.c:132 | 行為相同 | `XOR EBX,EBX` 是 `count = 0` |
| 0001b8b3-0001b8c7 | src/ui_menu/status.c:125,133 | 行為相同 | `MOV EDX,[ESP+0x8]` 以 32 位元讀第 1 個堆疊參數（一次 PUSH 後的 +0x8 即入口 ESP+4，cdecl，由呼叫者清除），是 `char_idx`（uint32）；`MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EAX,EDX`、`SHL EAX,0x4` 把它乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），乘法不分號性、不檢查範圍；`MOV ECX,[0x53A45]` 以 32 位元讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45）一次，`ADD ECX,EAX` 得該角色的位址，是 `unit = &data_fd2_battle_runtime_char_array_ptr[char_idx]`，在迴圈之前只算一次。不檢查指標是不是 0，src/ 也不檢查 |
| 0001b8c9-0001b8cb | src/ui_menu/status.c:134 | 行為相同 | `XOR EAX,EAX` 是 `slot = 0`；`JMP 0x1B8CE` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001b8cd-0001b8cd | src/ui_menu/status.c:134 | 行為相同 | `INC EAX` 是 `slot++`；跳過空格（0x1B8DE）與計數之後（0x1B8E1）都跳來這裡，每格不論計不計數索引都只前進一次。遞增排在條件之前、本體之後無條件跳回遞增，是本體有 `continue` 的 `for` 的排列（`original_compiler.md`「比較、遮罩、常數與迴圈」），所以 src/ 把空格寫成 `continue` |
| 0001b8ce-0001b8d1 | src/ui_menu/status.c:134 | 行為相同 | `CMP EAX,0x8`、`JGE 0x1B8E3` 是有號比較，`slot` 不小於 `INVENTORY_SLOT_COUNT`（8）就離開；src/ 的 `slot` 是 int，與 enum 常數比大小同為有號的 `JGE`。迴圈固定 8 次，沒有 0 次或提早離開的路徑 |
| 0001b8d3-0001b8d8 | src/ui_menu/status.c:135-137 | 行為相同 | `LEA EDX,[EAX+EAX*1]` 是格索引乘 2（`sizeof(inventory_slot)`，`ASSERT_SIZE` 固定），`ADD EDX,ECX` 加上角色位址，`ADD EDX,0xa` 最後才加 `offsetof(runtime_char, inventory)`（0x0A，`ASSERT_OFFSET` 固定）：EDX 是第 slot 格的位址，即 `&unit->inventory[slot]`。src/ 把這個位址存進指標 `entry`、依「格位移在前、成員位移在後」的順序寫，才是這三條指令；直接寫 `unit->inventory[slot].flags` 或不經指標時編成一條 `[ECX+EDX*2+0xA]` 的定址，位址相同、指令不同 |
| 0001b8db-0001b8de | src/ui_menu/status.c:138-140 | 行為相同 | `TEST byte ptr [EDX],0x80` 以 1 byte 讀 `inventory_slot.flags`（格的 +0），遮罩是 `SLOT_EMPTY`（0x80）；`JNZ 0x1B8CD`：位元已設（空格）就跳到遞增，不計數。src/ 寫成 `entry->flags & (int)SLOT_EMPTY` 才是直接對記憶體位元組的 `TEST`（`src_conventions.md`「列舉、旗標與常數」）。只讀不寫，`SLOT_EQUIPPED` 等其他位元不影響結果 |
| 0001b8e0-0001b8e1 | src/ui_menu/status.c:141-142 | 行為相同 | `INC EBX` 是 `count++`，只有 `SLOT_EMPTY` 為 0（有道具）的格走到；`JMP 0x1B8CD` 回到遞增 |
| 0001b8e3-0001b8e6 | src/ui_menu/status.c:143-144 | 行為相同 | `MOV EAX,EBX` 回傳 `count`（int，0～8）；`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`）。全函式沒有任何寫入、I/O 與亂數抽取，只讀全域指標一次與該角色 8 格的旗標各一次 |

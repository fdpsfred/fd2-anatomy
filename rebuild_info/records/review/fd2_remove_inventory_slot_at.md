# fd2_remove_inventory_slot_at

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b8e7-0001b8ec | src/ui_menu/status.c:510-511 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 2 個參數（`watcom_abi.md`），沒有回傳值 |
| 0001b8f1-0001b906 | src/ui_menu/status.c:512-514 | 行為相同 | 保存 EBX；入口 +4 的 char_idx 以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`sizeof(runtime_char)`），加到 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 讀出的指標，結果留在 EBX，即 `unit`；不檢查範圍，32 位元乘法溢位時兩邊同樣回繞。沒有記憶體寫入 |
| 0001b908-0001b913 | src/ui_menu/status.c:522 | 行為相同 | `MOV EAX,7`、`SUB EAX,[入口 +8]`、`ADD EAX,EAX`：(7 − slot)×2，32 位元運算，slot 大於 7 時回繞成很大的無號值；src/ 的 `(INVENTORY_SLOT_COUNT - 1 - slot) * sizeof(inventory_slot)` 中 slot 是 uint32、`sizeof` 是無號，常數摺成 7 與 2，同樣回繞。最先推入，是 memmove 的第 3 個引數（cdecl 由右至左） |
| 0001b914-0001b923 | src/ui_menu/status.c:515-521 | 行為相同 | 再讀入口 +8 的 slot，`ADD EAX,EAX` 乘 2（`sizeof(inventory_slot)`）後加 `unit`（EBX）；`LEA EDX,[EAX+0xc]` 是來源（`offsetof(runtime_char, inventory)` 0xA 加一格 2 byte，即第 slot + 1 格），先推入成為第 2 個引數；`ADD EAX,0xa` 是目的（第 slot 格），後推入成為第 1 個引數。src/ 兩個引數都寫成「`unit` 加 slot × 元素大小、最後加成員位移」，與原版的運算順序相同 |
| 0001b924-0001b929 | src/ui_menu/status.c:518-522 | 行為相同 | `CALL` 0x373C4 是 CRT 的 memmove，`ADD ESP,0xc` 由呼叫者清除 3 個引數；來源與目的重疊（相差 2 byte、目的在前），memmove 處理重疊；回傳值不用。slot 為 7 時 byte 數是 0，不搬移 |
| 0001b92c | src/ui_menu/status.c:523 | 行為相同 | `MOV byte ptr [EBX+0x18],0x80`：`unit` +0x18 是 `inventory[7].flags`（0xA + 7×2），整個 byte 寫成 `SLOT_EMPTY`（0x80）；EBX 是 callee-saved，memmove 不改。src/ 的 `inventory[INVENTORY_SLOT_COUNT - 1].flags = SLOT_EMPTY` 寫同一個 byte、同一個值；同一格的 `item_id`（+0x19）不寫。這是函式除 memmove 之外唯一的記憶體寫入 |
| 0001b930-0001b931 | src/ui_menu/status.c:524 | 行為相同 | 還原 EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |

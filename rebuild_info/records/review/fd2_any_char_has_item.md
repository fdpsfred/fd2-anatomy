# fd2_any_char_has_item

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024b14-00024b20 | src/util/misc.c:45-47 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL 0x36CD7`（__CHK）的堆疊探測，保存 EBX／ESI，沒有堆疊框架。cdecl 堆疊參數：推入兩個暫存器後 `MOV ESI,[ESP+0xC]` 是入口 +4 的 `item_id`（int，dword），整個函式留在 ESI。重建版相同 |
| 00024b24-00024b2c | src/util/misc.c:53 | 行為相同 | `XOR EBX,EBX` 是 `char_idx = 0`（int，放在 EBX），`JMP 0x24B29` 先跳到迴圈測試；`INC EBX` 是 `char_idx++`；`CMP EBX,0x10`／`JGE 0x24B45` 是 `char_idx < 0x10` 的有號比較，不成立時跳到回傳 −1。本體最多 16 次（角色槽 0～15），不會 0 次。字面值 0x10 依 runtime_char 資料物件紀錄保留。重建版相同 |
| 00024b2e-00024b3b | src/util/misc.c:54 | 行為相同 | 由右而左推入 `item_id`（ESI）、`char_idx`（EBX），`CALL 0x31860` 呼叫 fd2_find_inventory_slot_with_item（cdecl 兩個 dword 參數，int 的 `char_idx` 與 `item_id` 轉成 uint32 參數不改位元），`ADD ESP,0x8` 由呼叫者清除。`CMP EAX,-0x1`／`JZ 0x24B28` 是 `!= INVENTORY_SLOT_NOT_FOUND` 的 32 位元相等比較，等於 −1 時回到遞增換下一個角色。重建版相同 |
| 00024b3d-00024b44 | src/util/misc.c:55 | 行為相同 | `MOV EAX,0x1` 是 `return PARTY_HAS_ITEM`（32 位元回傳值 1），`POP ESI`／`POP EBX` 後 `RET`（不帶 byte 數，cdecl）。第一個找到的角色就立即回傳，不再呼叫後面的角色。重建版相同 |
| 00024b45-00024b4c | src/util/misc.c:58-59 | 行為相同 | 16 個角色都找不到時由 0x24B2C 跳來：`MOV EAX,0xffffffff` 是 `return PARTY_LACKS_ITEM`（32 位元回傳值 −1），`POP ESI`／`POP EBX` 後 `RET`。函式本體沒有全域寫入或 I/O。重建版相同 |

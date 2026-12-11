# fd2_get_inventory_slot_item_id

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b722-0001b727 | src/battle/battle.c:607-608 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述。函式沒有區域堆疊框架，也不保存暫存器 |
| 0001b72c-0001b73f | src/battle/battle.c:612-613 | 行為相同 | `MOV EDX,[ESP+4]` 取第 1 個堆疊參數 `char_idx`（cdecl，呼叫者推入兩個參數後自行 `ADD ESP,8`，例如 0x1C033-0x1C041）；`MOV EAX,EDX`、`SHL EAX,2`、`ADD EDX,EAX`、`SHL EDX,4` 得 `char_idx * 0x50`（`sizeof(runtime_char)`，32 位元乘法，溢位時截斷，兩邊相同）；`MOV EAX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`ADD EDX,EAX` 得該單位紀錄的位址。src/ 是 `(const uint8 *)&data_fd2_battle_runtime_char_array_ptr[char_idx]`。索引不檢查範圍 |
| 0001b741-0001b749 | src/battle/battle.c:614-615 | 行為相同 | `MOV EAX,[ESP+8]` 取第 2 個堆疊參數 `slot`，`ADD EAX,EAX` 乘 2（`sizeof(inventory_slot)`），`ADD EAX,EDX` 加上紀錄位址，`ADD EAX,0xB` 加上 `offsetof(runtime_char, inventory)`（0x0A）與 `offsetof(inventory_slot, item_id)`（1）。src/ 把 `slot` 宣告成 `int`、乘 `(int)sizeof(inventory_slot)`，以 byte 指標相加並存進區域指標 `item_id`：32 位元加法對有號與無號的結果相同，`slot` 為 -1（`EQUIPPED_SLOT_NONE`）時位址是紀錄 +0x09（`reserved_09`）。寫成這個形式是因為只有它編出與原版相同的四條指令（位址先算在 EAX，不併進定址模式）；`slot` 不檢查範圍，也不看該格的 `flags` |
| 0001b74c-0001b74f | src/battle/battle.c:617-618 | 行為相同 | `MOVZX EAX,byte ptr [EAX]` 以 byte 讀出該格的 `item_id` 並零延伸成 32 位元放在 EAX，`RET` 不帶運算元（堆疊參數由呼叫者清除）。src/ 是 `return *item_id;`，回傳型別 `int`，`uint8` 提升成 `int` 就是零延伸。全部 20 個呼叫點都直接使用整個 EAX（例如 0x1C03F `MOV EDI,EAX`、0x31898 `CMP EAX,EBP`、0x2F7A9 `LEA EDX,[EAX+0xB5]`、0x18DF7 `PUSH EAX`），沒有一處先做 `MOVZX`，所以回傳型別是 32 位元整數。函式只讀記憶體，沒有寫入、呼叫或 I/O |

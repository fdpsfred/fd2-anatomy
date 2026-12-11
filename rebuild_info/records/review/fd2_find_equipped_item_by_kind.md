# fd2_find_equipped_item_by_kind

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b83d-0001b848 | src/battle/battle.c:1050-1054 | 行為相同 | 入口 `PUSH 0xC`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI，沒有區域變數的堆疊框架。cdecl、兩個堆疊參數在入口 +4、+8，呼叫者以 `ADD ESP,8` 清除（`watcom_abi.md`）。重建版的探測量與保存的暫存器相同；整個函式的指令序列與原版逐條相同（40 條，含暫存器配置） |
| 0001b849-0001b849 | src/battle/battle.c:1050 | 行為相同 | `MOV ECX,[ESP+0x10]`：兩次 PUSH 後 ESP 為入口 −8，讀的是入口 +8 的第 2 個參數 `kind`，整個 dword 放 ECX，之後只在 0x1B87A、0x1B88A 以 `TEST ECX,ECX` 判斷是否為 0 |
| 0001b84d-0001b861 | src/battle/battle.c:1056 | 行為相同 | `MOV EDX,[ESP+0xC]` 讀入口 +4 的第 1 個參數 `char_idx`；`SHL 2`、`ADD`、`SHL 4` 乘 0x50（`runtime_char` 的大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 讀出的指標，角色紀錄位址放 ESI。32 位元無號乘加、沒有範圍檢查；src/ 以 `runtime_char *` 的索引取址，fixup 指向同名符號。只在迴圈前算一次 |
| 0001b863-0001b86b | src/battle/battle.c:1057 | 行為相同 | `XOR EDX,EDX` 把格索引設 0 後 `JMP` 到條件；0x1B867 `INC EDX` 是遞增，也是 `continue`（0x1B878）與兩個「不符合」跳躍（0x1B88C、0x1B897）的落點；`CMP EDX,8`、`JGE 0x1B89E` 是有號比較，索引 ≥ 8（`INVENTORY_SLOT_COUNT`）時離開。src/ 的 `slot_idx` 是 int、`< (int)INVENTORY_SLOT_COUNT` 有號；迴圈最多 8 次，至少進入本體 1 次。遞增排在條件之前的排列來自本體的 `continue` |
| 0001b86d-0001b872 | src/battle/battle.c:1058-1061 | 行為相同 | `LEA EAX,[EDX+EDX*1]` 格索引 ×2（`inventory_slot` 2 byte），`ADD EAX,ESI` 加角色紀錄位址，`ADD EAX,0xA` 加 `offsetof(runtime_char, inventory)`，得第 EDX 格的位址。src/ 照同樣的先後寫成「紀錄位址 + 索引 × `sizeof(inventory_slot)` + 成員位移」（`&rc->inventory[slot_idx]` 會編成 `LEA EBX,[ESI+0xA]`、`ADD EAX,EBX`，位址相同但指令不同） |
| 0001b875-0001b878 | src/battle/battle.c:1062-1064 | 行為相同 | `TEST byte [EAX],0x40`、`JZ 0x1B867`：該格 `flags` 的 `SLOT_EQUIPPED` 位元沒有設時換下一格；只測這一個位元，不看 `SLOT_EMPTY`（0x80）。src/ 的 `!(slot->flags & (int)SLOT_EQUIPPED)` 接 `continue`，同為位元組的 `TEST`。只讀不寫 |
| 0001b87a-0001b888 | src/battle/battle.c:1065 | 行為相同 | `TEST ECX,ECX`、`JNZ 0x1B88A`：`kind` 非 0 時跳過前半；為 0 時 `MOVZX EBX,byte [EAX+1]` 零延伸讀出該格的 `item_id`，`CMP EBX,0x80`、`JL 0x1B899`：小於 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 就回傳。零延伸後值在 0～0xFF，有號的 JL 與無號比較結果相同。src/ 的 `kind == 0 && slot->item_id < EQUIP_CLASS_ARMOR_FIRST_ITEM`：uint8 欄位與 enum 常數比大小同樣是 `MOVZX`、`CMP r32,0x80`、`JL` |
| 0001b88a-0001b897 | src/battle/battle.c:1066 | 行為相同 | `TEST ECX,ECX`、`JZ 0x1B867`：`kind` 為 0（前半的道具編號不小於 0x80）時換下一格；非 0 時 `MOVZX EAX,byte [EAX+1]` 再讀一次 `item_id`，`CMP EAX,0x80`、`JL 0x1B867`：小於 0x80 換下一格，≥ 0x80 落到 0x1B899 回傳。src/ 的 `kind != 0 && slot->item_id >= EQUIP_CLASS_ARMOR_FIRST_ITEM`，比較的常數是 0x80 本身（改寫前寫成 `0x80 - 1 < item_id`，編成 `CMP EAX,0x7F`、`JLE`，結果相同、指令不同） |
| 0001b899-0001b89d | src/battle/battle.c:1067 | 行為相同 | `MOV EAX,EDX` 回傳格索引（0～7），`POP ESI`、`POP EBX`、`RET`（呼叫者清堆疊）。src/ 的 `return slot_idx`，int 轉回傳型別 uint32 不改變位元 |
| 0001b89e-0001b8a5 | src/battle/battle.c:1070 | 行為相同 | 8 格都不符合時由 0x1B86B 跳到這裡：`MOV EAX,0xFFFFFFFF`（`EQUIPPED_SLOT_NONE`＝−1），`POP ESI`、`POP EBX`、`RET`。整個函式沒有記憶體寫入、沒有呼叫（探測除外）、不抽亂數 |

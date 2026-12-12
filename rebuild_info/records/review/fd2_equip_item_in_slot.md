# fd2_equip_item_in_slot

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c142-0001c14d | src/ui_menu/status.c:1012-1017 | 行為相同 | 入口 `PUSH 0x14`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI，沒有堆疊框架，ESP 為入口 −8。兩個參數 char_idx、slot_idx 都是 cdecl 堆疊參數（入口 +4、+8），回傳 void，呼叫者清除參數。重建版的序言逐條相同（堆疊探測同為 0x14） |
| 0001c14e-0001c162 | src/ui_menu/status.c:1019 | 行為相同 | `MOV EDX,[ESP+0xC]` 讀 char_idx，`SHL 2`、`ADD`、`SHL 4` 乘 0x50（`sizeof(runtime_char)`），`MOV ESI,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr` 後相加得角色紀錄指標 ESI，在呼叫之前算好；不檢查範圍。src/ 以 `&ptr[char_idx]` 寫在呼叫之前，重建版是同一組指令，fixup 指向同一個全域 |
| 0001c164-0001c171 | src/ui_menu/status.c:1020 | 行為相同 | 推入 slot_idx（`[ESP+0x10]`）與 char_idx（EDX），`CALL fd2_get_inventory_slot_item_id`（0x1B722，cdecl），`ADD ESP,8` 由呼叫者清除；回傳的 int 道具編號原樣 `MOV EBX,EAX`，不截斷也不擴展。src/ 的 `item_id` 是 `int`、直接接回傳值，重建版同為 `MOV EBX,EAX`；被呼叫者讀的是 byte 欄位，值在 0～0xFF |
| 0001c173-0001c17b | src/ui_menu/status.c:1021 | 行為相同 | `XOR EDX,EDX` 後跳到測試，`CMP EDX,8`／`JGE` 是有號比較，`INC EDX` 排在測試之前：slot_iter 是 `int`，上限寫成 `(int)INVENTORY_SLOT_COUNT`，0～7 共 8 次，不會 0 次；離開迴圈跳到 0x1C1B7 |
| 0001c17d-0001c188 | src/ui_menu/status.c:1022-1025 | 行為相同 | `LEA EAX,[EDX+EDX]`、`ADD EAX,ESI`、`ADD EAX,0xA` 先算出整個背包格位址（紀錄 + 格索引 × 2 + `offsetof(runtime_char, inventory)`），`TEST byte ptr [EAX],0x40` 測 `flags` 的 `SLOT_EQUIPPED`，為 0 時 `JZ` 回到 `INC EDX` 換下一格。src/ 以 byte 指標運算算出格指標（索引乘 `(int)sizeof`，有號）再讀、遮罩寫成 `(int)SLOT_EQUIPPED`，重建版逐條相同 |
| 0001c18a-0001c19c | src/ui_menu/status.c:1026-1027 | 行為相同 | `CMP EBX,0x80`／`JGE` 有號比較要裝備的道具編號：小於 `EQUIP_CLASS_ARMOR_FIRST_ITEM`（武器類）才 `MOVZX ECX,byte ptr [EAX+1]` 讀該格 `item_id`（零延伸）再 `CMP ECX,0x80`／`JL`，也小於分界就跳到 0x1C1B2 清除；否則落到下一段。src/ 的 `item_id` 是 int、欄位是 `uint8` 升成 int，兩個比較都是有號的 `<`，常數寫成 `(int)EQUIP_CLASS_ARMOR_FIRST_ITEM`，重建版逐條相同 |
| 0001c19e-0001c1b0 | src/ui_menu/status.c:1028-1029 | 行為相同 | `CMP EBX,0x80`／`JL` 再比一次要裝備的道具編號：小於分界（武器類，且上一段已知該格不是武器類）就回到 `INC EDX`；大於等於分界（防具類）才 `MOVZX ECX,byte ptr [EAX+1]` 讀該格 `item_id`、`CMP ECX,0x80`／`JL`，該格是武器類就回到 `INC EDX`，同為防具類才落到清除。src/ 是 `\|\|` 的第二個子句，兩個 `>=` 有號比較，重建版逐條相同 |
| 0001c1b2-0001c1b5 | src/ui_menu/status.c:1030 | 行為相同 | `MOV byte ptr [EAX],0` 把同類且已裝備那格的整個 `flags` byte 寫成 0（卸下，不是只清一個位元），`JMP` 回到 `INC EDX`；要裝備的那一格本身已裝備時也在這裡被清除。src/ 的 `slot->flags = 0` 寫同一個 byte |
| 0001c1b7-0001c1c2 | src/ui_menu/status.c:1033-1034 | 行為相同 | 迴圈結束後 `MOV EAX,[ESP+0x10]` 讀 slot_idx，`MOV byte ptr [ESI+EAX*2+0xA],0x40` 把該格 `flags` 寫成 `SLOT_EQUIPPED`（整個 byte，不檢查該格是否有道具、不檢查範圍）；`POP ESI`、`POP EBX`、`RET`。src/ 以 `rc->inventory[slot_idx].flags` 指定，重建版逐條相同 |

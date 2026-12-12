# fd2_check_can_counter_attack

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f0dc-0001f0e8 | src/battle/battle.c:842-851 | 行為相同 | 入口 `PUSH 0x18`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有堆疊框架，ESP 為入口 −0xC，兩個 cdecl 堆疊參數 attacker_idx、defender_idx 在 [ESP+0x10]、[ESP+0x14]；回傳 int、呼叫者以 `ADD ESP,8` 清除。src/ 的原型 `(uint32, uint32)` 回傳 `int`，重建版序言逐條相同（堆疊探測同為 0x18） |
| 0001f0e9-0001f0fc | src/battle/battle.c:852 | 行為相同 | `MOV EAX,[ESP+0x10]` 讀 attacker_idx，`MOV EBX,EAX`／`SHL EBX,2`／`ADD EBX,EAX`／`SHL EBX,4` 得 attacker_idx × 0x50（`sizeof(runtime_char)`），`MOV EAX,[0x53A45]`（fixup 指向 `data_fd2_battle_runtime_char_array_ptr`）後 `LEA ESI,[EAX+EBX]`，ESI 是攻擊方指標。無號乘法不檢查範圍，與 src/ `&ptr[attacker_idx]`（uint32 索引）相同 |
| 0001f0ff-0001f10d | src/battle/battle.c:853 | 行為相同 | `MOV EDI,[ESP+0x14]` 讀 defender_idx，同樣乘 0x50，`ADD EBX,EAX` 沿用 EAX 中的陣列基底，EBX 是防守方指標。src/ 兩次讀同一個全域指標，中間沒有寫入，編譯器只讀一次，結果相同 |
| 0001f10f-0001f11f | src/battle/battle.c:854-856 | 行為相同 | `MOVZX EAX,byte [EBX+0x26]`（`status_turns` +0x22 加 `STATUS_PARALYSIS` 4）／`TEST EAX,EAX`／`JZ 0x1F120`；不為 0 時落到 0x1F117 `MOV EAX,-1`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`。src/ `!= 0` 依寫法對照表編成 MOVZX／TEST，回傳 −1；0x1F14B 與 0x1F17D 也跳到這段 |
| 0001f120-0001f130 | src/battle/battle.c:857 | 行為相同 | `MOVZX EAX,byte [ESI]`（攻擊方 `pos_x` +0x00，零延伸）、`MOVZX EDI,byte [EBX]`（防守方 `pos_x`），`SUB EAX,EDI` 32 位元減法後推入呼叫 `abs`（0x375E2，cdecl），`MOV EDI,EAX` 保存、`ADD ESP,4`。src/ `abs((int)attacker->pos_x - (int)defender->pos_x)` 是兩個零延伸 byte 的 int 減法，位元結果相同，存進 uint32 dx_dist 不改變位元 |
| 0001f133-0001f143 | src/battle/battle.c:858 | 行為相同 | `MOVZX EAX,byte [ESI+1]`（攻擊方 `pos_y` +0x01）、`MOVZX EBX,byte [EBX+1]`（防守方 `pos_y`），`SUB EAX,EBX`，推入呼叫 `abs`、`ADD ESP,4`；EBX 從此不再當防守方指標用。src/ 與上一句同形，攻擊方減防守方的順序相同 |
| 0001f146-0001f14b | src/battle/battle.c:859-861 | 行為相同 | `ADD EAX,EDI` 得兩個絕對值的和，`CMP EAX,1`／`JNZ 0x1F117` 回傳 −1：距離 0 與大於 1 都不成立。src/ `dx_dist + dy_dist != MELEE_DISTANCE`（1），不等比較沒有號性問題 |
| 0001f14d-0001f15e | src/battle/battle.c:862-865 | 行為相同 | 推入 0（`EQUIP_CLASS_WEAPON`）與 `[ESP+0x18]`（推入一個值後 ESP 為入口 −0x10，仍是 defender_idx），`CALL fd2_find_equipped_item_by_kind`（0x1B83D）、`ADD ESP,8`；`CMP EAX,-1`／`JZ 0x1F17F` 直接以 EAX＝−1 返回。src/ 比較 `EQUIPPED_SLOT_NONE`（−1，相等比較）後 `return -1`，回傳值相同；重建版同樣跳到結尾的 POP／RET |
| 0001f160-0001f16a | src/battle/battle.c:866-868 | 行為相同 | 推入格索引 EAX 與 `[ESP+0x18]`（defender_idx），`CALL fd2_get_inventory_slot_item_id`（0x1B722）、`ADD ESP,8`；回傳值不截斷，留在 EAX。src/ 的 weapon_id 是 `int`（callee 的回傳型別），重建版同樣不加 `MOVZX EAX,AL`；callee 回傳的是零延伸的 byte，宣告成 uint8 時數值也相同，只多一條指令 |
| 0001f16d-0001f173 | src/battle/battle.c:869 | 行為相同 | `PUSH EAX` 把道具 ID 原樣推入 `CALL fd2_get_item_effect_entry`（0x4E56C）、`ADD ESP,4`；回傳指向該筆 `item_effect` 的指標。src/ `fd2_get_item_effect_entry(weapon_id)` 參數是 int |
| 0001f176-0001f17d | src/battle/battle.c:870-872 | 行為相同 | `MOVZX EAX,byte [EAX+0xB]`（`range_min`）／`CMP EAX,1`／`JNZ 0x1F117`：不等於 1 回傳 −1，0 與大於 1 都不成立。src/ `range_min != (int)MELEE_DISTANCE` 是相等比較，沒有號性問題 |
| 0001f17f-0001f182 | src/battle/battle.c:873 | 行為相同 | 結尾 `POP EDI`、`POP ESI`、`POP EBX`、`RET`：從 0x1F17D 落入時 EAX 是 `MOVZX` 讀到的 1，即回傳 1；從 0x1F15E 跳入時 EAX 是 −1。src/ `return 1` 與上一段的 `return -1`，重建版逐條相同（編譯器同樣利用 EAX 已是 1 與 −1） |

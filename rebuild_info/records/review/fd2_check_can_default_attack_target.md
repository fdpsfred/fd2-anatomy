# fd2_check_can_default_attack_target

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001debe-0001dec9 | src/battle/battle.c:866-875 | 行為相同 | 入口 `PUSH 0x14`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI，沒有堆疊框架，ESP 為入口 −8，三個 cdecl 堆疊參數 char_idx、tile_x、tile_y 依序在 [ESP+0xC]、[ESP+0x10]、[ESP+0x14]；回傳 int、呼叫者清除參數。src/ 的原型 `(uint32, uint32, uint32)` 回傳 `int`，重建版序言逐條相同（堆疊探測同為 0x14） |
| 0001deca-0001dede | src/battle/battle.c:876 | 行為相同 | `MOV EAX,[ESP+0xC]` 讀 char_idx，`MOV EBX,EAX`／`SHL EBX,2`／`ADD EAX,EBX`／`SHL EAX,4` 得 char_idx × 0x50（`sizeof(runtime_char)`），`MOV EBX,[0x53A45]`（fixup 指向 `data_fd2_battle_runtime_char_array_ptr`）後 `ADD EBX,EAX`，EBX 是角色指標並保留到 0x1DF04。無號乘法不檢查範圍，與 src/ `&ptr[char_idx]`（uint32 索引）相同；重建版逐條相同 |
| 0001dee0-0001deef | src/battle/battle.c:877-879 | 行為相同 | `MOVZX EAX,byte [EBX+0x26]`（`status_turns` +0x22 加 `STATUS_PARALYSIS` 4）／`TEST EAX,EAX`／`JZ 0x1DEF0`；不為 0 時落到 0x1DEE8 `MOV EAX,-1`、`POP ESI`、`POP EBX`、`RET`。src/ `!= 0` 依寫法對照表編成 MOVZX／TEST，回傳 −1 |
| 0001def0-0001df01 | src/battle/battle.c:880 | 行為相同 | `MOVZX EAX,byte [EBX]`（`pos_x` +0x00，零延伸），`MOV ESI,[ESP+0x10]`（tile_x）`SUB ESI,EAX`，32 位元減法後推入呼叫 `abs`（0x375E2，cdecl），`MOV ESI,EAX` 保存、`ADD ESP,4`。src/ `abs((int)tile_x - (int)rc->pos_x)` 是 int 減法，位元結果相同，結果存進 uint32 dx_dist 不改變位元 |
| 0001df04-0001df14 | src/battle/battle.c:881 | 行為相同 | `MOVZX EAX,byte [EBX+1]`（`pos_y` +0x01），`MOV EBX,[ESP+0x14]`（tile_y，ESP 仍為入口 −8）`SUB EBX,EAX`，推入呼叫 `abs`、`ADD ESP,4`；EBX 從此不再當角色指標用。src/ 與上一句同形 |
| 0001df17-0001df1c | src/battle/battle.c:882-884 | 行為相同 | `ADD EAX,ESI` 得兩個絕對值的和，`CMP EAX,1`／`JNZ 0x1DEE8` 回傳 −1：距離 0 與大於 1 都不成立。src/ `dx_dist + dy_dist != MELEE_DISTANCE`（1），不等比較沒有號性問題 |
| 0001df1e-0001df2f | src/battle/battle.c:885-888 | 行為相同 | 推入 0（`EQUIP_CLASS_WEAPON`）與 `[ESP+0x10]`（推入一個值後 ESP 為入口 −0xC，仍是 char_idx），`CALL fd2_find_equipped_item_by_kind`（0x1B83D）、`ADD ESP,8`；`CMP EAX,-1`／`JZ 0x1DF55` 直接以 EAX＝−1 返回。src/ 比較 `EQUIPPED_SLOT_NONE`（−1）後 `return -1`，回傳值相同；重建版同樣跳到結尾的 POP／RET |
| 0001df31-0001df3b | src/battle/battle.c:889 | 行為相同 | 推入格索引 EAX 與 `[ESP+0x10]`（char_idx），`CALL fd2_get_inventory_slot_item_id`（0x1B722）、`ADD ESP,8`；回傳值不截斷，留在 EAX。src/ 的 weapon_id 是 `int`（callee 的回傳型別），重建版同樣不加 `MOVZX EAX,AL`；callee 回傳的是零延伸的 byte，兩種寫法數值相同 |
| 0001df3e-0001df44 | src/battle/battle.c:890 | 行為相同 | `PUSH EAX` 把道具 ID 原樣推入 `CALL fd2_get_item_effect_entry`（0x4E56C）、`ADD ESP,4`；回傳指向該筆 `item_effect` 的指標。src/ `fd2_get_item_effect_entry(weapon_id)` 參數是 int |
| 0001df47-0001df4e | src/battle/battle.c:891-893 | 行為相同 | `MOVZX EAX,byte [EAX+0xB]`（`range_min`）／`CMP EAX,1`／`JG 0x1DEE8`（有號）：大於 1 回傳 −1，0 或 1 通過。src/ `range_min > (int)MELEE_DISTANCE` 是 uint8 升成 int 與 int 比較（有號），與原版相同 |
| 0001df50-0001df57 | src/battle/battle.c:894 | 行為相同 | `MOV EAX,1` 後落到共用結尾 `POP ESI`、`POP EBX`、`RET`（0x1DF2F 的 −1 也從 0x1DF55 進入） |

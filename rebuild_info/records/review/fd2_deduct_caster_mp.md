# fd2_deduct_caster_mp

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001ca89-0001ca93 | src/battle/battle.c:53-57 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的 EBX（本函式用它放索引與目前 MP）。沒有 `SUB ESP`：src/ 的 `spell`（EDX）、`caster`（EAX）、`mp`（EBX）都在暫存器 |
| 0001ca94-0001ca9f | src/battle/battle.c:59 | 行為相同 | `PUSH dword ptr [ESP+0xC]`（`PUSH EBX` 後的 +0xC 即入口 ESP+8）以整個 dword 傳第 2 個堆疊參數 `spell_id` 給 `CALL 0x4E516`（fd2_get_spell_effect_entry，參數型別 int，uint32 原值照傳），`ADD ESP,0x4` 由本函式清除（cdecl，`watcom_abi.md`）；`MOV EDX,EAX` 把回傳的 `spell_effect` 元素位址存進 `spell`。取表項排在定址施法者之前，src/ 的敘述順序相同；不檢查法術編號範圍 |
| 0001caa2-0001cab5 | src/battle/battle.c:60 | 行為相同 | `MOV EBX,[ESP+0x8]` 讀第 1 個堆疊參數 `caster_idx`（入口 ESP+4）；`MOV EAX,EBX`、`SHL EAX,0x2`、`ADD EBX,EAX`、`SHL EBX,0x4` 乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），32 位元運算、溢位截斷，與 src/ 的 `uint32` 索引相同；`MOV EAX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`ADD EAX,EBX` 得到施法者元素的位址存進 `caster`。不檢查索引範圍或指標是否為 0，src/ 也不檢查 |
| 0001cab7-0001cac1 | src/battle/battle.c:64-66 | 行為相同 | `MOVZX EBX,word ptr [EAX+0x44]` 以 word 零擴展讀 `runtime_char.mp_current` 進 32 位元的 `mp`；`MOVZX EDX,byte ptr [EDX+0x5]` 以 byte 零擴展讀 `spell_effect.mp_cost`；`SUB EBX,EDX` 是 `mp -= spell->mp_cost` 的 32 位元無號減法；`MOV word ptr [EAX+0x44],BX` 以 word 寫回低 16 bit，即 src/ 的 `(uint16)mp`。沒有下限檢查也沒有分支：消耗大於目前 MP 時兩邊都存入差的低 16 bit（模 0x10000）。原版把兩個運算元都擴展到 32 位元再減，src/ 照原版經 32 位元變數相減（直接對欄位 `-=` 會編成 16 位元的 `SUB word [mem],DX`，行為相同但指令不同） |
| 0001cac5-0001cac6 | src/battle/battle.c:67 | 行為相同 | `POP EBX`、`RET` 不帶清除量（cdecl，呼叫者 `ADD ESP,8`）；函式沒有回傳值，src/ 為 `void`。全函式只寫 `mp_current` 一個 word，沒有 I/O 與亂數抽取，除了查表 callee 沒有其他呼叫 |

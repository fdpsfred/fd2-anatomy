# fd2_find_tile_with_attribute_match

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015df3-00015e07 | src/battle/btl_aitg.c:68-74 | 行為相同 | `PUSH 0x28`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存放 `x`（EBX）、`target_tag`（ESI）與 `out_pos`（EDI）的暫存器；`SUB ESP,0xC` 配置 12 byte：入口 −0x18 起 8 byte 是 `info`（`tile_info`，`ASSERT_SIZE` 為 8），[ESP+0x8]（入口 −0x10）是 `y`。`MOV ESI,[ESP+0x1C]` 是入口 +4 的第 1 個參數 `target_tag`，`MOV EDI,[ESP+0x20]` 是入口 +8 的第 2 個參數 `out_pos`，與原型 `(uint32 target_tag, uint32 out_pos)` 的順序相同；唯一呼叫者 0x13C57-0x13C5E 依由右到左推入區塊位址與 EBP（目標編號），以 `ADD ESP,0x8` 清除。`tile_event`、`attr_flags` 只在暫存器 |
| 00015e0b-00015e23 | src/battle/btl_aitg.c:76 | 行為相同 | `MOV dword ptr [ESP+0x8],0x0` 是 `y = 0`，`JMP 0x15E19` 先檢查條件；0x15E15 `INC dword ptr [ESP+0x8]` 是 `y++`。`MOV EAX,[ESP+0x8]`、`CMP EAX,[0x53AC5]`、`JGE 0x15E67` 是有號比較：`y` 是 `int`，`data_fd2_battle_map_height_tiles`（0x53AC5）轉成 `int` 比較；高度為 0 或負時迴圈 0 次，直接回傳 −1 |
| 00015e25-00015e30 | src/battle/btl_aitg.c:77 | 行為相同 | `XOR EBX,EBX` 是 `x = 0`，`JMP 0x15E2A` 先檢查條件；0x15E29 `INC EBX` 是 `x++`。`CMP EBX,[0x53AC1]`、`JGE 0x15E15` 是有號比較，與 `x < (int)data_fd2_battle_map_width_tiles`（0x53AC1）相同；條件不成立時回到外層的 `y++` |
| 00015e32-00015e3f | src/battle/btl_aitg.c:78 | 行為相同 | `MOV EAX,ESP` 取 `info` 的位址（入口 −0x18），依由右到左推入 `&info`、`y`（`PUSH [ESP+0xC]`：推入一個後 ESP 為入口 −0x1C，即入口 −0x10 的 `y`）、`x`（EBX），`CALL 0x12E38` 是 `fd2_read_tile_attribute_at_pos(uint32 x, uint32 y, tile_info *info)`，呼叫者以 `ADD ESP,0xC` 清除，與原型的參數順序相同；`x`、`y` 是 0 以上的 `int`，轉成 `uint32` 值不變。callee 寫入 `info` 的 +0 圖塊編號、+2 格事件編號、+4～+7 圖塊屬性項複本 |
| 00015e42-00015e42 | src/battle/btl_aitg.c:79 | 行為相同 | `MOVZX EAX,word ptr [ESP+0x2]` 讀 `info.tile_event`（+2，`uint16`）到 EAX，是 `uint16 tile_event` 零擴展後的值；值是 `battle_tile.flags & BATTLE_TILE_EVENT_MASK`（0～0x1F） |
| 00015e47-00015e51 | src/battle/btl_aitg.c:80-81 | 行為相同 | `MOV DL,[ESP+0x4]` 讀 `info.attr.flags`（+4 的 `tile_attribute.flags`）成 `uint8 attr_flags`；`AND DL,0x60`、`CMP DL,0x20`、`JNZ 0x15E29` 是 `(attr_flags & TILE_ATTR_PICKUP_MASK) == TILE_ATTR_PICKUP_CHEST`，位元組寬的遮罩與相等比較在零擴展後結果相同；不是寶箱格就跳到 `x++` 處理下一格，`&&` 的右邊不求值 |
| 00015e53-00015e55 | src/battle/btl_aitg.c:82 | 行為相同 | `CMP EAX,ESI`、`JNZ 0x15E29` 是 `(uint32)tile_event == target_tag`，32 位元相等比較，與號性無關；不相等就處理下一格 |
| 00015e57-00015e5d | src/battle/btl_aitg.c:83-84 | 行為相同 | `MOV byte ptr [EDI],BL` 是 `((tile_pos *)out_pos)->x = (uint8)x`（`tile_pos.x` 在 +0）；`MOV AL,[ESP+0x8]`、`MOV byte ptr [EDI+0x1],AL` 是 `->y = (uint8)y`（+1，取 `y` 的低 byte）。唯一呼叫者 0x13C6B、0x13C71 以 MOVZX byte 讀回 +1、+0 |
| 00015e60-00015e62 | src/battle/btl_aitg.c:85 | 行為相同 | `XOR EAX,EAX` 是 `return 0`；`JMP 0x15677` 跳到 fd2_execute_ai_physical_attack 內的相同尾段（`ADD ESP,0xC`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`），是編譯器合併相同函式尾段的產物，釋放區域、還原保存的暫存器，`RET` 不清參數 |
| 00015e67-00015e6c | src/battle/btl_aitg.c:89-90 | 行為相同 | 外層條件不成立時到這裡：`MOV EAX,0xFFFFFFFF` 是 `return -1`，`JMP 0x15677` 走同一個尾段；唯一呼叫者 0x13C61 只以 `TEST EAX,EAX`／`JNZ` 判斷非 0 |

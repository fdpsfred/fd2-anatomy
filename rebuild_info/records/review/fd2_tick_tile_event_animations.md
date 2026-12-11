# fd2_tick_tile_event_animations

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012263-0001226f | src/anim/aniwalk.c:27-34 | 行為相同 | `PUSH 0x20`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX`、`PUSH ESI` 保存放 `col`（EBX）與 `row`（ESI）的暫存器；`SUB ESP,0x8` 配置 8 byte 的 `info`（`tile_info`，`ASSERT_SIZE` 為 8），起點是入口 −0x10。`tile_event`、`attr_flags`、`tile` 都只在暫存器。函式不讀入口 ESP 以上的堆疊、不回傳值，與 `void` 參數列相同 |
| 00012272-0001227d | src/anim/aniwalk.c:36 | 行為相同 | `XOR ESI,ESI` 是 `row = 0`，`JMP 0x12277` 先檢查條件；0x12276 `INC ESI` 是 `row++`。`CMP ESI,[0x53AC5]`、`JGE 0x122D6` 是有號比較：`row` 是 `int`，`data_fd2_battle_map_height_tiles`（0x53AC5）是 `int32`，與 `row < data_fd2_battle_map_height_tiles` 相同；高度為 0 或負時迴圈 0 次 |
| 0001227f-0001228a | src/anim/aniwalk.c:37 | 行為相同 | `XOR EBX,EBX` 是 `col = 0`，`JMP 0x12284` 先檢查條件；0x12283 `INC EBX` 是 `col++`。`CMP EBX,[0x53AC1]`、`JGE 0x12276` 是有號比較，與 `col < data_fd2_battle_map_width_tiles`（0x53AC1，`int32`）相同；條件不成立時回到外層的 `row++`，寬度為 0 時內層 0 次 |
| 0001228c-00012296 | src/anim/aniwalk.c:38 | 行為相同 | `MOV EAX,ESP` 取 `info` 的位址（入口 −0x10），依由右到左推入 `&info`、`row`（ESI）、`col`（EBX），`CALL 0x12E38` 是 `fd2_read_tile_attribute_at_pos(uint32 x, uint32 y, tile_info *info)`，呼叫者以 `ADD ESP,0xC` 清除，與原型的參數順序相同；`row`、`col` 是 0 以上的 `int`，轉成 `uint32` 值不變。callee 寫入 `info` 的 +0 圖塊編號、+2 格事件編號、+4～+7 圖塊屬性項複本 |
| 00012299-00012299 | src/anim/aniwalk.c:39 | 行為相同 | `MOVZX EDX,word ptr [ESP+0x2]` 讀 `info.tile_event`（+2，`ASSERT_OFFSET` 為 2）零擴展成 `int tile_event`；值是 `flags & BATTLE_TILE_EVENT_MASK`（0～0x1F），零擴展與有號 `int` 的值相同。宣告成 `uint16` 時這次載入排到條件之後（`MOVZX EAX`、`ADD EAX,[指標]`），行為相同而指令不同；宣告成 `int` 才與原版一樣在呼叫後立刻載入 EDX |
| 0001229e-000122a6 | src/anim/aniwalk.c:40-42 | 行為相同 | `MOV AL,[ESP+0x4]` 讀 `info.attr.flags`（+4 的 `tile_attribute.flags`）成 `uint8 attr_flags`；`AND AL,0x60`、`CMP AL,0x20`、`JNZ 0x12283` 是 `(attr_flags & (int)TILE_ATTR_PICKUP_MASK) == (int)TILE_ATTR_PICKUP_CHEST`，位元組寬的遮罩與比較在零擴展後結果相同；不是寶箱格就跳到 `col++` 處理下一格，`&&` 的右邊不求值 |
| 000122a8-000122b3 | src/anim/aniwalk.c:43 | 行為相同 | `MOV EAX,[0x53AD5]` 載入 `data_fd2_field_map_tile_event_consumed_flags_ptr`，`MOVZX EAX,byte ptr [EDX+EAX]` 讀第 `tile_event` 項（`uint8`，零擴展），`TEST EAX,EAX`、`JZ 0x12283` 是 `!= 0`：未觸發就處理下一格。只讀不寫 |
| 000122b5-000122ca | src/anim/aniwalk.c:45-47 | 行為相同 | `MOV EAX,[0x53AC1]`、`IMUL EAX,ESI`、`ADD EAX,EBX` 是 `data_fd2_battle_map_width_tiles * row + col`（32 位元有號乘法，低 32 位元與 src/ 相同）；`SHL EAX,2` 是乘 `(int)sizeof(battle_tile)`（4）；`MOV EDX,[0x53A51]`（`data_fd2_battle_tile_map_ptr`）、`ADD EAX,EDX` 加上 tile map 起點，`ADD EAX,0x4` 加 `offsetof(battle_tile_map, tiles)`。結果是 `tiles[row * width + col]`，與 `fd2_read_tile_attribute_at_pos` 在 0x12E59-0x12E64 讀同一格的位址相同，是本格而不是下一格 |
| 000122cd-000122cd | src/anim/aniwalk.c:48 | 行為相同 | `INC word ptr [EAX]` 是 `tile->tile_word++`（`uint16`，+0）：整個 word 加 1，圖塊編號換成下一號；圖塊編號為 0x3FF 時進位到位元 10～15，src/ 同為 word 寬的遞增，結果相同 |
| 000122d0-000122d4 | src/anim/aniwalk.c:49 | 行為相同 | `MOV byte ptr [EAX+0x2],0x0` 是 `tile->flags = 0`（+2，`ASSERT_OFFSET` 為 2），整個 byte 清 0，格事件編號與位元 5～7 一起清掉；`JMP 0x12283` 回到 `col++` |
| 000122d6-000122db | src/anim/aniwalk.c:52-53 | 行為相同 | 外層條件不成立時到這裡：`ADD ESP,0x8` 釋放 `info`，`POP ESI`、`POP EBX` 還原保存的暫存器，`RET` 不清參數（沒有參數），沒有回傳值，與 `void` 相同 |

# fd2_mark_tile_unit_adjacent

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000146a7-000146ac | src/battle/btl_aitg.c:328-329 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項與編譯器產生，src/ 沒有對應的敘述；重建版的探測量同為 4（目的檔的 `PUSH 4`，`CALL` 的自我相對 fixup 指向 `__CHK`）。函式不保存任何暫存器，入口後不讀 EAX、EDX、EBX、ECX 的入口值，兩個參數都從堆疊讀 |
| 000146b1-000146c0 | src/battle/btl_aitg.c:335 | 行為相同 | `MOV EDX,[ESP+0x8]` 讀第 2 個堆疊參數 y（`__CHK` 返回後 ESP 回到入口值）；`IMUL EDX,dword ptr [0x53AC1]` 乘 data_fd2_battle_map_width_tiles（32 位元讀取，重建版目的檔的 fixup 指向同名符號），取乘積的低 32 位元，有號與無號乘法在這裡結果相同（src/ 的 y 是 uint32、寬度是 int32，乘積同為低 32 位元）；`ADD EDX,[ESP+0x4]` 加第 1 個堆疊參數 x；`SHL EDX,0x2` 乘 `sizeof(battle_tile)`（4），溢位的位元丟棄，與 src/ 的 32 位元無號運算相同。沒有邊界檢查，src/ 也沒有 |
| 000146c3-000146ca | src/battle/btl_aitg.c:334-336 | 行為相同 | `MOV EAX,[0x53A51]` 讀 data_fd2_battle_tile_map_ptr（32 位元，fixup 指向同名符號）；`ADD EAX,EDX` 加格的 byte 位移；`ADD EAX,0x6` 加 `offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)`（4 + 2）。src/ 把這個位址先存進區域變數 `flags` 再寫入，重建版因此產生同樣的三條指令（位址在 EAX 中算完才存取）；直接對運算式寫入時編成 `ADD EAX,[指標]` 加 `OR byte ptr [EAX+0x6]`，行為相同但指令不同 |
| 000146cd-000146cd | src/battle/btl_aitg.c:337 | 行為相同 | `OR byte ptr [EAX],0x80` 對該格的 `battle_tile.flags` 做位元組寬度的讀改寫，只設 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（0x80），低 5 bit 的格事件編號與 `BATTLE_TILE_FLAG_UNIT`（0x40）不變。src/ 的 `*flags \|= BATTLE_TILE_FLAG_UNIT_ADJACENT` 是同一條位元組 OR；這是函式唯一的記憶體寫入，沒有呼叫 |
| 000146d0-000146d0 | src/battle/btl_aitg.c:338 | 行為相同 | `RET` 不清除參數，由呼叫者 `ADD ESP,0x8` 清除（堆疊呼叫）；函式是 void，EAX、EDX 留著暫存值，唯一的呼叫者 fd2_mark_unit_and_adjacent_tiles 不使用 |

# fd2_read_tile_attribute_at_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012e38-00012e43 | src/battle/battle.c:619-624 | 行為相同 | 原版 `PUSH 0xc`／`CALL __CHK`、`PUSH EBX`、`SUB ESP,0x4` 配置 4 byte 的區域槽；重建版同樣以 `PUSH 0xc` 探測、`SUB ESP,0x4` 配置一個區域槽（編譯器拿來暫存格位移），堆疊用量相同。三個參數都走堆疊（`-3s`），呼叫者以 `ADD ESP,0xc` 清除，與 `watcom_abi.md` 相符；第 3 個參數的型別由 `uint32` 改成 `tile_info *`，22 個呼叫處只改成指標轉型，機器碼比對確認它們的編譯結果不變。 |
| 00012e46-00012e64 | src/battle/battle.c:619, 626 | 行為相同 | 原版讀入口 +0xC 的輸出區塊位址（全程不變）、入口 +8 的 y 乘 `data_fd2_battle_map_width_tiles`（0x53AC1，int32）、加入口 +4 的 x、左移 2、加 `data_fd2_battle_tile_map_ptr`（0x53A51）再加 4。src/ 的 `&data_fd2_battle_tile_map_ptr->tiles[y * width + x]`：`tiles` 位於 +4、`battle_tile` 每格 4 byte，位址相同；y 為 uint32 使乘法以無號進行，但 32 位元乘積的低 32 bit 與原版 `IMUL` 相同，沒有比較或除法受號性影響。x、y 都沒有範圍檢查，與原版相同。 |
| 00012e67-00012e6a | src/battle/battle.c:627 | 行為相同 | 原版讀格 +0 word 到 BX，`AND BH,0x3` 只留低 10 bit；src/ 讀 `tile->tile_word`（+0，uint16）與 `BATTLE_TILE_ID_MASK`（0x3FF）相交，結果相同。 |
| 00012e6d-00012e72 | src/battle/battle.c:628 | 行為相同 | 原版讀格 +2 byte、`AND AL,0x1F`、`MOVZX` 成 word；src/ 讀 `tile->flags`（+2，uint8）與 `BATTLE_TILE_EVENT_MASK`（0x1F）相交，以 `(uint8)` 轉型讓遮罩在位元組上做完再零擴展成 uint16，順序與原版相同；先擴展再遮罩得到的值也相同（遮罩只留低 5 bit）。這筆讀取在兩筆寫入之前，與原版的讀寫順序相同。 |
| 00012e76-00012e79 | src/battle/battle.c:629-630 | 行為相同 | 原版依序寫輸出 +0 word（圖塊編號）與 +2 word（格事件編號）；src/ 依序寫 `info->tile_id`（+0）與 `info->tile_event`（+2），順序與寬度相同。 |
| 00012e7d-00012e8b | src/battle/battle.c:633 | 行為相同 | 原版 `MOVSX` 圖塊編號、左移 2、經框架 −8 暫存後加 `data_fd2_tile_attribute_flags_buffer_ptr`（0x53A69）；src/ 以 `(int16)tile_id` 保留有號擴展（值不超過 0x3FF，擴展後不變）索引 `tile_attribute`（每項 4 byte），位址相同。原版用框架槽暫存位移、重建版不用，只是暫存位置不同，沒有可觀察的差異。 |
| 00012e8e-00012ea2 | src/battle/battle.c:632, 634-637 | 行為相同 | 原版逐 byte 讀屬性項 +0～+3，依序寫到輸出 +4～+7；src/ 依序把 `attr->flags`、`terrain_class`、`cinematic_terrain`、`reserved_03`（+0～+3）寫到 `info->attr` 的同名欄位（輸出 +4～+7），以 4 筆 byte 寫入保持原版的寬度與順序。 |
| 00012ea5-00012ea9 | src/battle/battle.c:638 | 行為相同 | 原版 `ADD ESP,0x4`、`POP EBX`、`RET`（呼叫者清參數）；函式沒有回傳值，src/ 的 `void` 函式結尾產生相同的收尾。 |

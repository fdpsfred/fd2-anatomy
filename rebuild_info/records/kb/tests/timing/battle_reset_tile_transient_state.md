# tests/timing/battle_reset_tile_transient_state.md

判斷者：agent
commit：5c25ae1b9

## L3-3 1:3025002bcb05

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；src src/save/save.c:279-297 fd2_battle_reset_tile_transient_state | 修改 | 補上位址 |
| `range_mark` 設成 0xFF，清掉 `flags` 的位元 5～7 與 `tile_word` 的路徑權重 | ghidra 0x4DC13-0x4DC27 fd2_battle_reset_tile_transient_state；src src/include/battle.h:106-110,133-136,159-161 | 保留 | |
| 寬與高的低 byte 以 8 位元 MUL 相乘，乘積是迴圈的次數 | ghidra 0x4DC05-0x4DC0E, 0x4DC2D fd2_battle_reset_tile_transient_state | 修改 | 只改語句，拆成兩句 |
| 迴圈內沒有條件跳躍，格的內容不決定路徑 | ghidra 0x4DC15-0x4DC2D fd2_battle_reset_tile_transient_state | 保留 | |

## L5-5 1:d83fd58d4378

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五章的地圖大小各不相同 | data FDFIELD.DAT[3]；data FDFIELD.DAT[24]；data FDFIELD.DAT[45]；data FDFIELD.DAT[66]；data FDFIELD.DAT[87]；run 自寫腳本讀這五筆的 header：27 × 21、25 × 36、40 × 40、41 × 40、45 × 40，與原版五張待命快照中的地圖相同 | 修改 | 補上每一章的寬高，看得出五次呼叫的格數都不同 |
| 每個呼叫者傳的都是 `data_fd2_battle_tile_map_ptr` | ghidra 0x53A51 data_fd2_battle_tile_map_ptr；run 對 Ghidra 列出的 32 個呼叫點逐一看 CALL 前一條指令，全部是 `PUSH dword ptr [0x00053a51]` | 保留 | |
| 待命時地圖上沒有要清除的標記 | run 自寫腳本讀原版的五張待命快照：`range_mark` 不是 0xFF 的、`flags` 位元 5～7 有值的、`tile_word` 位元 10～15 有值的格數都是 0 | 修改 | 新增：說明為什麼要另外用顯示移動範圍的快照 |
| 顯示移動範圍時有填充留下的 `range_mark` 與兩種單位旗標 | ghidra 0x18926-0x1894D fd2_player_action_menu_loop；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles；ghidra 0x14639-0x146A1 fd2_mark_unit_and_adjacent_tiles；ghidra 0x146CD fd2_mark_tile_unit_adjacent；run 自寫腳本讀原版的 CH02 range 快照：31 格有 `range_mark`，10 格與 23 格帶兩種旗標 | 修改 | 原寫「被標出單位」；改成寫明是敵方單位所在格與鄰格 |
| 玩家選定目的地或取消之後，遊戲呼叫這個函式清除標記 | ghidra 0x18981-0x189A0 fd2_player_action_menu_loop | 修改 | 原寫「是遊戲中真正要清除標記的狀態」；改成寫明是哪一次呼叫 |
| 乘積為 0 時跑 2^32 輪；遊戲中沒有這樣的地圖 | ghidra 0x4DC0E-0x4DC2D fd2_battle_reset_tile_transient_state；run 自寫腳本讀 FDFIELD.DAT 的全部 33 張地圖：寬 18 到 50、高 20 到 64 | 修改 | 原寫「遊戲中不存在」；寫明檢查的檔案 |

## L7-11 4:0855d2b155e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 header 4 bytes 的雜湊 | repo tests/timing/battle_reset_tile_transient_state.md；repo tools/timing/spec.md | 保留 | |
| 只讀 header 的 +0、+2 byte，乘積是唯一決定指令數的值；+1、+3 byte 不影響路徑 | ghidra 0x4DC02-0x4DC10, 0x4DC2D fd2_battle_reset_tile_transient_state | 保留 | |
| 格的內容只決定寫入的值 | ghidra 0x4DC15-0x4DC27 fd2_battle_reset_tile_transient_state | 保留 | |

## L13-18 6:b3c994a33e36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L14-15：第 2、9、16、23、30 章待命與第 2 章顯示移動範圍的快照 | repo tools/timing/spec.md；repo tools/timing/snapshots.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功 | 保留 | |
| L16：以 tile map 的位址呼叫一次；每張快照各執行一次 | ghidra 0x4DC02 fd2_battle_reset_tile_transient_state；repo tools/timing/spec.md | 保留 | |
| L17：追蹤這個函式，指紋與表格相同 | repo tools/timing/spec.md | 保留 | |

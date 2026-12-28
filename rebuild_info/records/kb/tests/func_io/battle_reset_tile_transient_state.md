# tests/func_io/battle_reset_tile_transient_state.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:023c05e32290

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；src src/save/save.c:279-297 fd2_battle_reset_tile_transient_state | 修改 | 補上位址 |
| `range_mark` 設成 0xFF、`flags` 只留低 5 位元、`tile_word` 高 byte 只留低 2 位元 | ghidra 0x4DC13-0x4DC27 fd2_battle_reset_tile_transient_state；src src/include/battle.h:106-110,133-136,159-161 | 保留 | |
| 輸入取自 CH02 顯示移動範圍的計時快照 | repo tests/func_io/battle_reset_tile_transient_state.md；repo tools/func_io/func_io.py:301-306；repo tools/timing/snapshots.md:9-10 | 保留 | |

## L5-5 1:76f2ec87b018

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖 27 × 21 格，共 0x8E0 bytes | run 自寫腳本讀原版的 CH02 range 快照：寬 27、高 21，4 + 27 × 21 × 4 = 0x8E0；data FDFIELD.DAT[3] | 保留 | |
| 讀 header 的寬與高的低 byte；每格 +1、+2 讀寫，+3 只寫入 | ghidra 0x4DC07-0x4DC27 fd2_battle_reset_tile_transient_state | 修改 | 原寫「逐格讀寫 +1～+3 byte」；+3 byte 只寫入、沒有讀 |
| 快照拍在選移動目的地時，遊戲接著呼叫這個函式 | ghidra 0x18926-0x18998 fd2_player_action_menu_loop；repo tools/timing/snapshots.md:10 | 修改 | 原寫「遊戲中真正要清除標記的狀態」；改成寫明是哪一次呼叫 |
| 31 格有 `range_mark`，10 格與 23 格帶兩種旗標 | run 自寫腳本讀同一張快照，三個格數相同 | 修改 | 補上格數 |
| 旗標由 `fd2_mark_opposing_unit_tiles(1)` 標在敵方單位所在格與鄰格 | ghidra 0x18926-0x18928 fd2_player_action_menu_loop；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles；ghidra 0x14639-0x146A1 fd2_mark_unit_and_adjacent_tiles；ghidra 0x146CD fd2_mark_tile_unit_adjacent | 修改 | 補上標的是敵方單位與它們的鄰格 |
| 多處理一格時案例會失敗 | ghidra 0x4DC18 fd2_battle_reset_tile_transient_state；src src/save/save.c:288-296 fd2_battle_reset_tile_transient_state；repo tools/func_io/func_io.py:695-704；repo tools/func_io/FuncIo.java:88-100 | 保留 | |

## L7-7 1:3f475a13ce21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個案例；第二次呼叫的輸入是已清除的地圖，內容不再改變 | repo tests/func_io/battle_reset_tile_transient_state.md；run 自寫腳本照 asm 對快照的地圖清除兩次：第二次的結果與第一次相同 | 修改 | 補上第二次呼叫不改變內容 |

## L9-9 1:f3e7c18865fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一條路徑；次數是寬與高低 byte 的乘積 | ghidra 0x4DC05-0x4DC2D fd2_battle_reset_tile_transient_state | 修改 | 原寫「迴圈內沒有條件跳躍」；補上結尾的 `LOOP` 與次數的來源 |
| 乘積為 0 時跑 2^32 輪；遊戲中沒有這樣的地圖 | ghidra 0x4DC0E-0x4DC2D fd2_battle_reset_tile_transient_state；src src/rsrc/rsrc.c:359-379 fd2_load_chapter_battle_data；run 自寫腳本讀 FDFIELD.DAT 的全部 33 張地圖：寬 18 到 50、高 20 到 64 | 修改 | 補上會跑的輪數與檢查的檔案 |

## L11-15 4:cf3bd0d6610b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tile_word` 高 byte 的遮罩驗不到：圖塊編號最大 185，沒有路徑權重 | ghidra 0x4DC21-0x4DC27 fd2_battle_reset_tile_transient_state；run 自寫腳本讀同一張快照：567 格的高 byte 全是 0，清除前後沒有一個高 byte 改變 | 修改 | 新增：原文沒有指出這個限制 |
| `flags` 的位元 5 沒有任何一格設定 | ghidra 0x4DC1B fd2_battle_reset_tile_transient_state；run 自寫腳本讀同一張快照：設定位元 5 的格數是 0 | 修改 | 新增：原文沒有指出這個限制 |
| 少跑最後一格驗不出來 | run 自寫腳本讀同一張快照：最後一格是 52 00 00 FF，清除後相同 | 修改 | 新增：原文沒有指出這個限制 |

## L17-17 1:fc543a45c7b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值；EAX 是迴圈留下的值，所以 `returns void` | ghidra 0x4DC13-0x4DC33 fd2_battle_reset_tile_transient_state；src src/save/save.c:279-297 fd2_battle_reset_tile_transient_state；repo tools/func_io/spec.md:16 | 修改 | 原寫 C 版的 EAX「不同」；C 版的 EAX 沒有定義，只能說「可能不同」 |

## L19-29 11:089293fe3dab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章顯示移動範圍的快照、不比回傳值、兩個案例各一個緩衝區，分別呼叫一次與兩次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本以 func_io.py 的 parse_spec 解析：長度 2272 bytes、來源與呼叫都與正文相同；ghidra 0x4DC02 fd2_battle_reset_tile_transient_state | 保留 | |

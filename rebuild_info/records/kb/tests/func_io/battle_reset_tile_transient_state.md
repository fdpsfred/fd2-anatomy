# tests/func_io/battle_reset_tile_transient_state.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:b3e06ae9df4f

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址與所在檔案 | ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；src src/save/save.c:279-297 fd2_battle_reset_tile_transient_state | 修改 | 補上位址 |
| `range_mark` 設成 0xFF、`flags` 只留低 5 位元、`tile_word` 高 byte 只留低 2 位元 | ghidra 0x4DC13-0x4DC27 fd2_battle_reset_tile_transient_state；src src/include/battle.h:106-110,133-136,159-161 | 保留 | |
| 輸入取自 CH02 顯示移動範圍的計時快照與 FDFIELD.DAT | repo tests/func_io/battle_reset_tile_transient_state.md；repo tools/func_io/func_io.py:301-306；repo tools/timing/snapshots.md:9-10；data FDFIELD.DAT[21] | 修改 | 新增的案例用 FDFIELD.DAT 的第 8 章地圖 |

## L5-6 2:bceff0c5041f

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖 27 × 21 格，共 0x8E0 bytes | run 自寫腳本讀原版的 CH02 range 快照：寬 27、高 21，4 + 27 × 21 × 4 = 0x8E0；data FDFIELD.DAT[3] | 保留 | |
| 讀 header 的寬與高的低 byte；每格 +1、+2 讀寫，+3 只寫入 | ghidra 0x4DC07-0x4DC27 fd2_battle_reset_tile_transient_state | 修改 | 原寫「逐格讀寫 +1～+3 byte」；+3 byte 只寫入、沒有讀 |
| 快照拍在選移動目的地時，遊戲接著呼叫這個函式 | ghidra 0x18926-0x18998 fd2_player_action_menu_loop；repo tools/timing/snapshots.md:10 | 修改 | 原寫「遊戲中真正要清除標記的狀態」；改成寫明是哪一次呼叫 |
| 31 格有 `range_mark`，10 格與 23 格帶兩種旗標 | run 自寫腳本讀同一張快照，三個格數相同 | 修改 | 補上格數 |
| 旗標由 `fd2_mark_opposing_unit_tiles(1)` 標在敵方單位所在格與鄰格 | ghidra 0x18926-0x18928 fd2_player_action_menu_loop；ghidra 0x145FB-0x1461B fd2_mark_opposing_unit_tiles；ghidra 0x14639-0x146A1 fd2_mark_unit_and_adjacent_tiles；ghidra 0x146CD fd2_mark_tile_unit_adjacent | 修改 | 補上標的是敵方單位與它們的鄰格 |
| 多處理一格時案例會失敗 | ghidra 0x4DC18 fd2_battle_reset_tile_transient_state；src src/save/save.c:288-296 fd2_battle_reset_tile_transient_state；repo tools/func_io/func_io.py:695-704；repo tools/func_io/FuncIo.java:88-100 | 保留 | |
| `raw_ch08_map` 是整個 FDFIELD.DAT，第 8 章地圖在 0x6E8B，29 × 45 格 | data FDFIELD.DAT[21]；src src/rsrc/rsrc.c:359-379 fd2_load_chapter_battle_data；run 自寫腳本讀位移表與地圖的 header：第 21 筆的位移是 0x6E8B，寬 29、高 45 | 修改 | 新增案例的緩衝區 |
| 緩衝區 1～3 是搜尋的參數，與 `tiebreak_path` 相同 | repo tests/func_io/pathfind_to_destination.md；ghidra 0x4E1AA-0x4E207 fd2_pathfind_to_destination；run 逐行對照兩份規格區塊，相同 | 修改 | 新增案例的緩衝區 |

## L8-13 5:3d8c6e4a941c

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個案例；`reset_twice` 第二次呼叫的輸入是已清除的地圖，內容不再改變 | repo tests/func_io/battle_reset_tile_transient_state.md；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：`range_map` 與 `reset_twice` 結束時緩衝區 0 相同 | 修改 | 原有兩個案例；補上第二次呼叫不改變內容 |
| `raw_ch08_map`：+3 byte 都是 0，1305 格都會改變；391 格的圖塊編號不小於 256 | ghidra 0x4DC15-0x4DC2D fd2_battle_reset_tile_transient_state；data FDFIELD.DAT[21]；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：1305 格全部改變，地圖之外的 byte 沒有改變，自寫腳本數圖塊編號：391 格不小於 256 | 修改 | 新增案例：原本看不出少跑最後一格，也驗不到圖塊編號高 2 位元的保留 |
| `path_weights`：搜尋在 91 格寫進不是 0 的方向變化權重，再清除；遊戲在搜尋之後也這樣清 | ghidra 0x4E37A-0x4E382 fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x189F8, 0x18A0C fd2_player_action_menu_loop；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：搜尋之後 91 格的高 byte 是 4～28，清除之後全部是 0，結果與 `range_map` 相同 | 修改 | 新增案例：原本驗不到高 byte 的遮罩 |

## L15-15 1:f3e7c18865fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一條路徑；次數是寬與高低 byte 的乘積 | ghidra 0x4DC05-0x4DC2D fd2_battle_reset_tile_transient_state | 修改 | 原寫「迴圈內沒有條件跳躍」；補上結尾的 `LOOP` 與次數的來源 |
| 乘積為 0 時跑 2^32 輪；遊戲中沒有這樣的地圖 | ghidra 0x4DC0E-0x4DC2D fd2_battle_reset_tile_transient_state；src src/rsrc/rsrc.c:359-379 fd2_load_chapter_battle_data；run 自寫腳本讀 FDFIELD.DAT 的全部 33 張地圖：寬 18 到 50、高 20 到 64 | 修改 | 補上會跑的輪數與檢查的檔案 |

## L17-17 1:3ba025499587

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `flags` 的位元 5 驗不到，沒有任何一格設定 | ghidra 0x4DC1B fd2_battle_reset_tile_transient_state；data FDFIELD.DAT[21]；run 自寫腳本讀 CH02 range 快照與第 8 章地圖：設定位元 5 的格數都是 0 | 修改 | 原本列出三種驗不到的情形；另外兩種（高 byte 的遮罩、少跑最後一格）已由新增的案例驗到 |

## L19-19 1:9f867bd9de22

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值；EAX 是迴圈留下的值，所以 `returns void` | ghidra 0x4DC13-0x4DC33 fd2_battle_reset_tile_transient_state；src src/save/save.c:279-297 fd2_battle_reset_tile_transient_state；repo tools/func_io/spec.md:16 | 修改 | 原寫 C 版的 EAX「不同」；C 版的 EAX 沒有定義，只能說「可能不同」 |
| `fd2_pathfind_to_destination` 的回傳值整個都比 | ghidra 0x4E273-0x4E275 fd2_pathfind_to_destination；repo tools/func_io/spec.md:16 | 修改 | 新增案例會呼叫它 |

## L21-42 22:e5cf14f35d95

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章顯示移動範圍的快照、不比清除函式的回傳值、四個案例 | repo tools/func_io/func_io.py:121-255；ghidra 0x4DC02 fd2_battle_reset_tile_transient_state；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：四個案例都執行完，沒有讀到沒提供的 byte | 修改 | 多了 `raw_ch08_map` 與 `path_weights` |

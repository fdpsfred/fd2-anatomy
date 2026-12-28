# fd2_ai_score_physical_attack

這份規格是 `tools/emu/` 的驗收輸入，用來確認執行步數很多、又會配置記憶體並改寫戰場地圖的函式，能在兩邊執行並比對。它不能當這個函式（0x14237）的關卡規格。關卡用的是 [`rebuild_info/records/emulation/fd2_ai_score_physical_attack.md`](../../rebuild_info/records/emulation/fd2_ai_score_physical_attack.md)，那一份另外從 CH26 出發，涵蓋下面列出的沒走到的情形，並依 asm 說明輸入怎麼取。

輸入：從 CH02 戰場起點出發，第一個參數是行動單位的索引，取場上的 21 個單位（0～20）；第二個參數是行動方的陣營，取 0～2。共 21 × 3 = 63 次執行。函式不抽亂數，所以不設種子。陣營不必與單位實際的隊伍相同，因此也會出現以自己或同隊單位為目標的組合。

這組輸入會走到下列情形：

- 沒有裝備武器而直接返回（0x14296）：單位 5～10。
- 移動到的格子周圍沒有目標，以及有目標時的三種分數：0（估計傷害不大於 2）、8（一般命中）與 0x12（估計傷害大於目標的 HP）。
- 目標能反擊時的加減分（0x144A3），以及目標是索爾時乘以 1.5（0x144B3）。

沒走到的是飛行單位（移動消耗改用飛行職業的表，並套用地形修正），以及最小射程大於 1 的武器：場上沒有飛行單位，裝備的武器射程都是 1～1 或 1～2。

步數：沒有武器時每次 147 步。其餘的步數隨可到達的格數增加，因為每一格都要掃過整張地圖（27 × 21 格）好幾遍，找出射程內的目標並清除暫存標記，平均每格約 2.6 萬到 2.9 萬步。最多的是單位 2 配陣營 1 或 2，有 50 格，約 133 萬步。`maxsteps` 設為 300 萬，比預設的 200 萬多留一些餘裕。

回傳值固定是 0（0x145C3），評分的結果寫在 `data_fd2_battle_ai_best_physical_` 開頭的四個全域，由遊戲資料寫入的比對涵蓋。洪水填充寫入的 `data_fd2_battle_pathfind_step_stack` 是純暫存，依[例外紀錄](../../rebuild_info/records/exceptions/pathfind-step-stack-scratch.md)不比。

堆積擁有者與指標欄位：

- `data_fd2_battle_runtime_char_array_ptr` 由函式本身（0x14266、0x14523）與多個 callee 讀取。
- `data_fd2_battle_tile_map_ptr` 由函式傳給洪水填充（0x14337）與清除圖塊暫存狀態的函式（0x1436C、0x14456），它所指的地圖會被改寫。
- `data_fd2_tile_attribute_table_ptr` 由函式傳給洪水填充（0x14331），用來查圖塊的地形。
- 三個 `data_fd2_battle_pathfind_` 開頭的指標欄位，由 `fd2_init_movement_range_floodfill` 寫入（0x4E047、0x4E068、0x4E081），內容是指標，所以要列成指標欄位才能跨佈局比對。

```emu
function fd2_ai_score_physical_attack
returns value
snapshots 2
arg 0-20
arg 0-2
maxsteps 3000000
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_table_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_table_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
```

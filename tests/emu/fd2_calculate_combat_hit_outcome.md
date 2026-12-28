# fd2_calculate_combat_hit_outcome

這份規格是 `tools/emu/` 的驗收輸入，用來確認以測試緩衝區當輸出參數的函式能在兩邊執行並比對。它不能當這個函式（0x29F72）的關卡規格。關卡用的是 [`rebuild_info/records/emulation/fd2_calculate_combat_hit_outcome.md`](../../rebuild_info/records/emulation/fd2_calculate_combat_hit_outcome.md)，那一份另外涵蓋下面列出的沒走到的情形，並依 asm 說明輸入怎麼取。

輸入：從 CH02 戰場起點出發，場上的 21 個單位（0～20）兩兩當攻擊方與防守方，包括自己打自己；第三個參數是輸出緩衝區的位址，由測試提供；亂數種子取 0～63。共 21 × 21 × 64 = 28224 次執行。

這組輸入會走到命中與未命中、暴擊、傷害為 0，以及計算經驗值的那一段。沒走到的是武器特效（中毒、暴擊加成、連擊）、飛行單位跳過地形修正，以及攻擊方等級的加成：場上單位裝備的武器都沒有特效，沒有飛行單位，隊伍 2 的攻擊方也都不符合加成的條件。

不比回傳值：函式把結果寫進輸出緩衝區，唯一的呼叫者 `fd2_execute_combat_hit_cinematic` 在 0x294C8 呼叫之後沒有使用 `EAX`。

堆積擁有者與指標欄位：

- `data_fd2_battle_runtime_char_array_ptr` 由函式本身（0x29FC6）與查裝備、查道具、判斷飛行的 callee 讀取。
- `data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_table_ptr` 由 `fd2_read_tile_attribute_at_pos` 讀取（0x12E5C、0x12E86），用來取得單位所在圖塊的地形。
- 三個 `data_fd2_battle_pathfind_` 開頭的指標欄位，函式與它的 callee 都不讀寫，列出來不影響比對。

```emu
function fd2_calculate_combat_hit_outcome
returns void
snapshots 2
arg 0-20
arg 0-20
arg buf
seed 0-63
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

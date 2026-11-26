# fd2_ai_score_physical_attack

堆積擁有者與指標欄位沿用規劃票 05 的判斷（`.scratch/src-ghidra-refine/issues/05-function-emulation-differential-prototype.md` 文末 Answer 第 3 項）。這份規格是 `tools/emu/` 的驗收輸入，重現該票的試做，不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）。

輸入：CH02 戰場起點的 21 個單位（0～20）× 陣營 0～2，共 63 組；不抽亂數。洪水填充最多約 137 萬步。

```emu
function fd2_ai_score_physical_attack
returns value
snapshots 2
arg 0-20
arg 0-2
maxsteps 3000000
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
```

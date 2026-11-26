# fd2_calculate_combat_hit_outcome

堆積擁有者與指標欄位沿用規劃票 05 的判斷（`.scratch/src-ghidra-refine/issues/05-function-emulation-differential-prototype.md` 文末 Answer 第 3 項）。這份規格是 `tools/emu/` 的驗收輸入，重現該票的試做，不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）。

輸入：CH02 戰場起點的 21 個單位兩兩為攻擊方與防守方（0～20）、第三個參數是測試提供的輸出緩衝區、亂數種子 0～63，共 28224 組。函式回傳 void，不比 EAX。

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
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
pointer data_fd2_battle_pathfind_battle_tile_map_ptr+0
pointer data_fd2_battle_pathfind_move_cost_table_ptr+0
pointer data_fd2_battle_pathfind_tile_attribute_table_ptr+0
```

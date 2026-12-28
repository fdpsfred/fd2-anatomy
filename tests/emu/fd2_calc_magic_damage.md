# fd2_calc_magic_damage

這份規格是 `tools/emu/` 的驗收輸入，用來確認參數與亂數種子的組合能在兩邊執行並比對。它不能當這個函式（0x1C75E）的關卡規格。關卡用的是 [`rebuild_info/records/emulation/fd2_calc_magic_damage.md`](../../rebuild_info/records/emulation/fd2_calc_magic_damage.md)，那一份另外涵蓋下面列出的沒走到的情形，並依 asm 說明輸入怎麼取。

輸入：從 CH02 戰場起點出發，第一個參數是目標，取場上的 21 個單位（0～20，都沒有陣亡）；第二個參數是法術編號，取法術效果表的全部 36 項（0～35）；亂數種子取 0～63。共 21 × 36 × 64 = 48384 次執行。

這組輸入會走到命中與未命中、打倒與沒打倒目標，以及目標是敵方資料表的單位時計算經驗值的那一段。沒走到的是飛行單位不受碎岩術、地震術、裂地術影響的分支（0x1C7EB），因為場上沒有飛行單位。目標的職業也只有 7 種（0x01、0x02、0x03、0x05、0x07、0x19、0x1B），職業魔法抗性表的其他項不影響結果。

回傳值比對整個 `EAX`：命中時是實際傷害，未命中時是 0（0x1C816），八個呼叫者都以它是否為 0 判斷有沒有命中，除了 `fd2_play_spell_cast_sequence`，其餘七個還會把它顯示成傷害數字。

堆積擁有者與指標欄位：

- `data_fd2_battle_runtime_char_array_ptr` 由函式本身（0x1C78D）、判斷飛行的 `fd2_check_char_is_flying`（0x1F19B）與扣 HP 的 `fd2_apply_damage_and_award_xp`（0x1C83E）讀取。
- 其餘的擁有者與指標欄位（戰場地圖、圖塊屬性表與三個 `data_fd2_battle_pathfind_` 開頭的指標），函式與它的 callee 都不讀寫，列出來不影響比對。

```emu
function fd2_calc_magic_damage
returns value
snapshots 2
arg 0-20
arg 0-35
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

# tests/emu/fd2_calc_magic_damage.md

判斷者：agent
commit：39b953171

## L3-3 1:d5694fc06801

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `tools/emu/` 的驗收輸入，確認參數與亂數種子的組合能在兩邊執行並比對 | repo tools/emu/test_emu.py:567-589；repo tools/emu/spec.md:24 | 修改 | 原寫「重現該票的試做」，依據是一張規劃票；規劃票不能當長存的依據，改寫這份規格的用途 |
| 不能當關卡規格；關卡用的是 `rebuild_info/records/emulation/` 的同名規格，另外涵蓋沒走到的情形，並依 asm 說明輸入怎麼取 | repo rebuild_info/records/emulation/fd2_calc_magic_damage.md；ghidra 0x1C75E-0x1C81E fd2_calc_magic_damage | 修改 | 原寫「不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）」；改成直接連到那一份並說明差別 |

## L5-5 1:8e98504ab904

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 戰場起點有 21 個單位（0～20），都沒有陣亡 | run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：`data_fd2_battle_runtime_char_count` 是 21，21 個單位的 `flags` 都是 0；src src/include/common.h:71-76 | 修改 | 原寫「全部在場」；改寫成可以查證的說法（陣亡旗標沒有設） |
| 第一個參數是目標，第二個是法術編號 | ghidra 0x1C77C-0x1C792,0x1C797-0x1C79E fd2_calc_magic_damage；src src/battle/battle.c:325-325 fd2_calc_magic_damage | 保留 |  |
| 0～35 是法術效果表的全部 36 項 | ghidra 0x619FD-0x61AF8 data_fd2_battle_spell_effect_table；ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 保留 |  |
| 種子 0～63，共 48384 次執行 | repo tools/emu/spec.md:24；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：48384 個執行鍵 | 保留 |  |

## L7-7 1:366cf34a4fee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走到命中與未命中、打倒與沒打倒、敵方資料表單位的經驗值計算 | ghidra 0x1C802,0x1C816 fd2_calc_magic_damage；ghidra 0x1C89B,0x1C8AA,0x1C8CD fd2_apply_damage_and_award_xp；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：角色編號小於與不小於 0x44 的目標都有未命中、打倒、沒打倒三種結果 | 修改 | 新增：原本沒有交代這組輸入涵蓋哪些情形 |
| 沒走到飛行單位不受碎岩術、地震術、裂地術影響的分支 | ghidra 0x1C7C6-0x1C7EB fd2_calc_magic_damage；ghidra 0x1F1A3-0x1F1C9 fd2_check_char_is_flying；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：21 個單位的種族是 1 或 6，職業沒有 0x13 | 修改 | 新增：說明這份規格不足以當關卡規格的原因 |
| 目標的職業只有 7 種，抗性表的其他項不影響結果 | ghidra 0x1C76E-0x1C77A,0x1C7AB fd2_calc_magic_damage；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：職業是 0x01、0x02、0x03、0x05、0x07、0x19、0x1B | 修改 | 新增，理由同上 |

## L9-9 1:529eba5bf655

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比對整個 `EAX`；命中時是實際傷害，未命中時是 0 | ghidra 0x1C80C-0x1C81E fd2_calc_magic_damage；ghidra 0x1C867,0x1C895 fd2_apply_damage_and_award_xp；src src/battle/battle.c:281-287 fd2_apply_damage_and_award_xp；repo tools/emu/spec.md:10 | 修改 | 新增：原本沒有說明為什麼要比回傳值 |
| 八個呼叫者都以它是否為 0 判斷有沒有命中，除了 `fd2_play_spell_cast_sequence`，其餘七個還會把它顯示成傷害數字 | ghidra 0x20FD3 fd2_apply_use_effect_dispatch；ghidra 0x21158-0x21180 fd2_apply_attack_spell_damage；ghidra 0x212A7 fd2_execute_offensive_targeted_spell；ghidra 0x21339 fd2_execute_offensive_targeted_spell_variant_b；ghidra 0x21437 fd2_execute_offensive_full_screen_flash_spell；ghidra 0x214F5 fd2_execute_offensive_single_target_spell_id_9；ghidra 0x21836 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x2B11C fd2_play_spell_cast_sequence；src src/anim/anispell.c:811 | 修改 | 新增，理由同上 |

## L11-14 3:9be670676158

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色陣列指標由函式本身、`fd2_check_char_is_flying` 與 `fd2_apply_damage_and_award_xp` 讀取 | ghidra 0x1C78D fd2_calc_magic_damage；ghidra 0x1F19B fd2_check_char_is_flying；ghidra 0x1C83E fd2_apply_damage_and_award_xp | 修改 | 原寫「沿用規劃票 05 的判斷」；改成 asm 依據 |
| 其餘的擁有者與指標欄位，函式與 callee 都不讀寫，列出來不影響比對 | ghidra 0x1C75E-0x1C81E fd2_calc_magic_damage；ghidra 0x1C81F-0x1C8E8 fd2_apply_damage_and_award_xp；ghidra 0x1F183-0x1F1CB fd2_check_char_is_flying；ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry；ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；repo tools/emu/emu.py:538-556；run 自寫腳本讀 `python tools/emu/test_emu.py` 產生的 CH02 原版快照與這份規格的原版輸出：讀寫的全域都不含這些 | 修改 | 同上；原本沒有說明這個函式用不到它們 |

## L16-32 17:673063ddf6e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：受測函式、`returns value`、CH02、兩個參數與種子的範圍，都與正文相同 | repo tools/emu/spec.md:7-24；ghidra 0x1C75E-0x1C81E fd2_calc_magic_damage | 保留 |  |
| 三個堆積擁有者、六個指標欄位，名稱都存在而且是指標全域 | ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x53A51 data_fd2_battle_tile_map_ptr；ghidra 0x53A69 data_fd2_tile_attribute_table_ptr；ghidra 0x60060 data_fd2_battle_pathfind_tile_attribute_table_ptr；ghidra 0x60064 data_fd2_battle_pathfind_battle_tile_map_ptr；ghidra 0x6006A data_fd2_battle_pathfind_move_cost_table_ptr | 保留 |  |

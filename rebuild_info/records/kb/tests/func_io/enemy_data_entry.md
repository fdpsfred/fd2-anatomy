# tests/func_io/enemy_data_entry.md

判斷者：agent
commit：43752902a

## L3-3 1:0ac0d8f24d9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳敵方資料表第 `idx` 筆的位址；各指令的位址 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；src src/table/table.c:166-169 fd2_get_enemy_data_entry | 修改 | 補上讀參數的 0x4E502，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 修改 | 原寫「函式不讀記憶體，輸入只有參數，取自 CH01 待命快照」；參數是從堆疊讀的（0x4E502），值由規格寫出，不是取自快照 |

## L5-5 1:68a766e3f476

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 68 筆，索引 0～67，每個一個案例 | ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；src src/include/table.h:204-206；run 自寫腳本解析規格區塊：68 個案例，參數依序是 0～67，沒有缺漏或重複 | 保留 | |
| 沒有分支，只有一條路徑 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 保留 | |
| 四個呼叫者先以有號比較略過小於 0x44 的編號，再傳編號減 0x44 | ghidra 0x10D99-0x10DAC, 0x1C8A7-0x1C8B4, 0x1EFDF-0x1EFE8, 0x2A216-0x2A21F；src src/include/common.h:527 | 保留 | |
| 編號的來源：一處是出場紀錄的 `char_id`，三處是單位的 `form_id` | ghidra 0x10D79-0x10DAB, 0x1C8A3-0x1C8B3, 0x1EFDB-0x1EFE7, 0x2A212-0x2A21E；src src/battle/btl_init.c:175-177 fd2_init_runtime_char_for_battle；src src/battle/battle.c:277-278 fd2_apply_damage_and_award_xp；src src/battle/battle.c:589-590 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:1217-1218 fd2_execute_attack_damage_calculation | 修改 | 原寫都傳「角色編號」；戰鬥計算的三處讀的是單位 +7 的 `form_id`，不是 `char_id` |
| 呼叫者與函式都不檢查上限 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；ghidra 0x10D99-0x10DAC, 0x1C8A7-0x1C8B4, 0x1EFDF-0x1EFE8, 0x2A216-0x2A21F | 修改 | 新增：原文只說擋掉下限，沒有交代上限 |

## L7-7 1:9c7a1b641a92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 10 × `idx` | repo tools/func_io/func_io.py:433-441,624-630；ghidra 0x4E505-0x4E512 fd2_get_enemy_data_entry | 保留 | |

## L9-148 140:ccc5fbe384b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、案例 `idx0`～`idx67` 各以自己的索引呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：68 個案例，名稱的編號與參數都相同，另有 `snapshot`、`returns` 各一行 | 保留 | |

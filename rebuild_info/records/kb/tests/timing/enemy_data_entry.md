# tests/timing/enemy_data_entry.md

判斷者：agent
commit：07af11b3f

## L3-3 1:90833cc08807

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳敵方資料表第 `idx` 筆的位址 | src src/table/table.c:166-169 fd2_get_enemy_data_entry；ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 保留 | |
| 一筆 `enemy_data` 是 10 byte | ghidra 0x4E505 fd2_get_enemy_data_entry；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table | 保留 | 乘數 0xA；表長 0x2A8 ÷ 10 = 68，沒有餘數 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 保留 | 23 個 byte 逐一對照過 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:49d7e3f0f136

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E502, 0x4E50C fd2_get_enemy_data_entry | 修改 | 原寫「不讀任何資料（只算位址）」；0x4E502 會讀堆疊上的參數，沒有讀的是遊戲狀態與表（0x4E50C 是 LEA，只取位址） |
| 驅動是全部 68 個索引 0～67，各一次 | src src/include/table.h:204-206；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功，`call` 行的參數依序是 0～67 | 保留 | |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry | 保留 | |

## L7-7 1:38b5d3f3a99e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者共四個，都先以有號比較略過小於 0x44 的編號，再推入編號減 0x44 | ghidra 0x10D99-0x10DAC fd2_init_runtime_char_for_battle；ghidra 0x1C8A7-0x1C8B4 fd2_apply_damage_and_award_xp；ghidra 0x1EFDF-0x1EFE8 fd2_execute_attack_damage_calculation；ghidra 0x2A216-0x2A21F fd2_calculate_combat_hit_outcome；src src/include/common.h:527 | 修改 | 事實與位址沒有變；原來塞在驅動那一句的括號裡，移成獨立一段，並補上 `UNIT_ID_BASE` 的值 |
| 索引不會是負數 | ghidra 0x10D7F, 0x10DA4 fd2_init_runtime_char_for_battle；ghidra 0x1C8A3 fd2_apply_damage_and_award_xp；ghidra 0x1EFDB fd2_execute_attack_damage_calculation；ghidra 0x2A212 fd2_calculate_combat_hit_outcome | 修改 | 新增；編號都是 MOVZX 讀出的 byte，小於 0x44 的已略過。0x10D99 比較的與 0x10DA4 重讀的是同一個 byte（出場紀錄 +0x84） |
| 呼叫者與函式都不檢查上限 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；ghidra 0x10D99-0x10DAC, 0x1C8A7-0x1C8B4, 0x1EFDF-0x1EFE8, 0x2A216-0x2A21F | 修改 | 新增；原來只說擋掉下限，沒有交代上限 |
| 索引大小不影響執行的指令，驅動不放表以外的值 | ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；repo tests/timing/enemy_data_entry.md | 修改 | 新增；說明為什麼不補案例 |

## L9-13 4:66cbaa671808

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/enemy_data_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E502 讀入、0x4E50A 乘以 0xA、0x4E512 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E502, 0x4E50A, 0x4E512 fd2_get_enemy_data_entry | 修改 | 原寫參數在 0x4E50A「當乘數」；乘數是 EDX 的 0xA，參數在 EAX，是被乘數 |

## L15-86 72:9f574c4784de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L16：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L17-84：68 個驅動呼叫 | run 自寫腳本讀 `call` 行：68 個，參數依序是 0～67，沒有缺漏或重複 | 保留 | |
| L85：追蹤 `fd2_get_enemy_data_entry` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |

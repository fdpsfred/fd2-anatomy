# tests/timing/spell_learning_entry.md

判斷者：agent
commit：4694344d5

## L3-3 1:221cb60985f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳法術學習表第 `idx` 筆的位址，一筆 12 byte | src src/table/table.c:402-405 fd2_get_spell_learning_entry；src src/include/table.h:345；ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry；ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table | 保留 | |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:9359895e5127

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E4A5, 0x4E4AF fd2_get_spell_learning_entry | 修改 | 原寫「不讀任何資料（只算位址）」；0x4E4A5 會讀堆疊上的參數，沒有讀的是遊戲狀態與表（0x4E4AF 是 LEA，只取位址） |
| 驅動是表的全部 20 個索引 0～19，各一次 | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；src src/include/table.h:413；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：20 個驅動呼叫，參數依序是 0～19 | 修改 | 補上這 20 個索引就是表的全部筆數 |
| 每個索引在成長表中都有出現 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；run 自寫腳本讀 FD2.LE 成長表 68 筆的 +10：0～19 每個值都出現，其餘是 0xFF | 保留 | |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 保留 | |

## L7-7 1:98c2d2103481

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的呼叫者是 `fd2_process_xp_and_level_up_for_char` | ghidra 0x1E4E5 fd2_process_xp_and_level_up_for_char | 保留 | 0x4E4A2 的交叉參考只有這一筆 |
| 0x1E4D5 讀 `spell_learning_idx`，等於 `SPELL_LEARNING_IDX_NONE` 時不呼叫，否則在 0x1E4E4 推入 | ghidra 0x1E4D5-0x1E4E5 fd2_process_xp_and_level_up_for_char；src src/battle/btl_turn.c:1178-1184 fd2_process_xp_and_level_up_for_char；src src/include/table.h:281,294 | 保留 | |
| 函式不檢查索引的範圍 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 修改 | 新增；原來沒有寫 |

## L9-13 4:bdd85af036cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/spell_learning_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E4A5 讀入、0x4E4AD 乘以 0xC、0x4E4B5 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E4A5, 0x4E4AD, 0x4E4B5 fd2_get_spell_learning_entry | 修改 | 原寫參數在 0x4E4AD「當乘數」；乘數是 EDX 的 0xC，參數在 EAX，是被乘數 |

## L15-38 24:2ff630688804

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L16：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L17-36：20 個驅動呼叫 | run `parse_spec` 讀出 20 個呼叫，參數依序是 0～19，沒有缺漏或重複 | 保留 | |
| L37：追蹤 `fd2_get_spell_learning_entry` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |

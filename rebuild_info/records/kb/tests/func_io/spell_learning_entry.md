# tests/func_io/spell_learning_entry.md

判斷者：agent
commit：3728c4782

## L3-3 1:2ce6857bb327

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳法術學習表第 `idx` 筆的位址；各指令的位址 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry；ghidra 0x626B3 data_fd2_battle_spell_learning_table；src src/table/table.c:402-405 fd2_get_spell_learning_entry | 修改 | 補上讀參數的 0x4E4A5，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 修改 | 原寫「函式不讀記憶體，輸入只有參數，取自 CH01 待命快照」；參數是從堆疊讀的（0x4E4A5），值由規格寫出，不是取自快照 |

## L5-5 1:f04a23f55ae4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 20 筆，索引 0～19，每個一個案例 | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；src src/include/table.h:413；run 自寫腳本解析規格區塊：20 個案例，參數依序是 0～19，沒有缺漏或重複 | 修改 | 補上這 20 個索引就是表的全部筆數 |
| 這 20 個索引在成長表中都有出現 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；run 自寫腳本讀 FD2.LE 成長表 68 筆的 +10：0～19 每個值都出現，其餘是 0xFF | 保留 | |
| 沒有分支，只有一條路徑；不檢查索引的範圍 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry | 修改 | 新增不檢查範圍這一句；沒有分支的說法原來就正確 |
| 唯一的呼叫者是 `fd2_process_xp_and_level_up_for_char` | ghidra 0x1E4E5 fd2_process_xp_and_level_up_for_char；run 自寫腳本掃描 FD2.LE 中目標是 0x4E4A2 的 `CALL`：只有 0x1E4E5 一處，與 Ghidra 的交叉參考相同 | 保留 | |
| 0x1E4D5 讀 `spell_learning_idx`，等於 `SPELL_LEARNING_IDX_NONE` 時不呼叫，否則在 0x1E4E4 推入 | ghidra 0x1E4D5-0x1E4E5 fd2_process_xp_and_level_up_for_char；src src/battle/btl_turn.c:1178-1184 fd2_process_xp_and_level_up_for_char；src src/include/table.h:281,294 | 保留 | |

## L7-7 1:1557911d793f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 12 × `idx` | repo tools/func_io/func_io.py:435-442,624-635；ghidra 0x4E4A8-0x4E4B5 fd2_get_spell_learning_entry | 保留 | |

## L9-52 44:5fcfa0303e49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、案例 `idx0`～`idx19` 各以自己的編號呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：20 個案例，名稱的編號與參數都相同，另有 `snapshot`、`returns` 各一行 | 保留 | |

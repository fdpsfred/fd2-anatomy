# tests/func_io/spell_effect_entry.md

判斷者：agent
commit：07af11b3f

## L3-3 1:fce8811e18f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳法術效果表第 `spell_id` 筆的位址；各指令的位址 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry；ghidra 0x619FD data_fd2_battle_spell_effect_table；src src/table/table.c:105-108 fd2_get_spell_effect_entry | 修改 | 補上讀參數的 0x4E519，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 修改 | 原寫「函式不讀記憶體，輸入只有參數，取自 CH01 待命快照」；參數是從堆疊讀的（0x4E519），值由規格寫出，不是取自快照 |

## L5-5 1:1a000df6c3b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 36 筆，編號 0～35，每個一個案例 | ghidra 0x619FD data_fd2_battle_spell_effect_table；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；src src/include/table.h:410；run 自寫腳本解析規格區塊：36 個案例，參數依序是 0～35，沒有缺漏或重複 | 保留 | |
| 沒有分支，只有一條路徑；不檢查編號的範圍 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 修改 | 新增不檢查範圍這一句；沒有分支的說法原來就正確 |
| 呼叫者共 11 個 | ghidra 0x1CF7F, 0x1D175, 0x1D698, 0x14FC0, 0x15327, 0x15939, 0x15A2F, 0x15B92, 0x1C79E, 0x1C8FC, 0x1CA98；run 自寫腳本掃描 FD2.LE 中目標是 0x4E516 的 `CALL`：同樣 11 處，沒有存放這個位址的指標 | 保留 | |
| 四處取自已學會的法術清單 | ghidra 0x1CF7A-0x1CF7F, 0x1D150-0x1D175, 0x1D67B-0x1D698, 0x15A29-0x15A2F；ghidra 0x1C269-0x1C2D5 fd2_build_usable_spell_list；src src/spell/spellsel.c:146,173 fd2_draw_spell_selection_list；src src/battle/btl_aisc.c:301-309 fd2_ai_score_offensive_spell | 修改 | 原文只舉三個位址當例子，改成交代全部 11 處的來源 |
| 兩處是 AI 選定的法術 | ghidra 0x14FBA-0x14FC0, 0x15321-0x15327；ghidra 0x53C2F data_fd2_battle_ai_best_spell_id；src src/battle/btl_aisc.c:353 fd2_ai_score_offensive_spell | 修改 | 同上 |
| 一處是以法術造成傷害的道具的 `use_param` | ghidra 0x1589F-0x158A3, 0x15929-0x15939 fd2_score_item_candidate；ghidra 0x602AD data_fd2_battle_item_effect_table；run 自寫腳本讀 FD2.LE 的道具表：使用效果是 0x14、0x15、0x18 的 8 個道具，參數都在 0～7，是法術編號 | 修改 | 同上 |
| 四處轉傳自己收到的法術編號參數 | ghidra 0x15B77-0x15B92, 0x1C77C-0x1C79E, 0x1C8ED-0x1C8FC, 0x1CA89-0x1CA98；src src/battle/battle.c:131-137 fd2_deduct_caster_mp；src src/battle/battle.c:218-222 fd2_apply_heal_spell_to_target；src src/battle/battle.c:325-342 fd2_calc_magic_damage；src src/battle/btl_aisc.c:44-58 fd2_score_spell_candidate | 修改 | 同上 |

## L7-7 1:2de5b8c2767e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 7 × `spell_id` | repo tools/func_io/func_io.py:433-441,624-630；ghidra 0x4E51C-0x4E529 fd2_get_spell_effect_entry | 保留 | |

## L9-84 76:e8a5cd2d447f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、案例 `id0`～`id35` 各以自己的編號呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：36 個案例，名稱的編號與參數都相同，另有 `snapshot`、`returns` 各一行 | 保留 | |

# tests/timing/spell_effect_entry.md

判斷者：agent
commit：b9c357af3

## L3-3 1:f4695d89a0ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳法術效果表第 `spell_id` 筆的位址 | src src/table/table.c:105-108 fd2_get_spell_effect_entry；ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry；ghidra 0x619FD data_fd2_battle_spell_effect_table | 保留 | |
| 一筆 `spell_effect` 是 7 byte | ghidra 0x4E51C fd2_get_spell_effect_entry | 保留 | 乘數是 7 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 保留 | 逐條對照過 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:e33550f2814a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E519, 0x4E523 fd2_get_spell_effect_entry | 修改 | 原寫「不讀任何資料（只算位址）」；0x4E519 會讀堆疊上的參數，沒有讀的是遊戲狀態與表（0x4E523 是 LEA，只取位址） |
| 驅動是全部 36 個法術編號 0～35，各一次 | src src/include/table.h:410；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：36 個驅動呼叫，參數依序是 0～35 | 保留 | |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 保留 | |

## L7-7 1:fb6a3ac15353

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版共有 11 個呼叫點，傳的都是法術編號 | ghidra 0x1CF7F, 0x1D175, 0x1D698, 0x14FC0, 0x15327, 0x15939, 0x15A2F, 0x15B92, 0x1C79E, 0x1C8FC, 0x1CA98 | 保留 | 11 處的推入指令都看過 |
| 各呼叫點的編號來源 | repo tests/func_io/spell_effect_entry.md；ghidra 0x1CF7A, 0x1D16C, 0x1D693, 0x15A29, 0x14FBA, 0x15321, 0x15938, 0x15B8E, 0x1C797, 0x1C8F8, 0x1CA94 | 改成連結 | 原文寫來源是法術清單的 byte、`data_fd2_battle_ai_best_spell_id` 或參數，漏了 0x15938 推入的道具 `use_param`；函式輸入輸出的規格已有 11 處的完整說明，這裡改成連結 |

## L9-13 4:30eca403fc23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/spell_effect_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E519 讀入、0x4E521 乘以 7、0x4E529 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E519, 0x4E521, 0x4E529 fd2_get_spell_effect_entry | 修改 | 原寫參數在 0x4E521「當乘數」；乘數是 EDX 的 7，參數在 EAX，是被乘數 |

## L15-54 40:698de610792c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照一張、36 個驅動呼叫、追蹤 `fd2_get_spell_effect_entry` | repo tools/timing/spec.md；run `parse_spec` 讀出起始快照是 idle 第 1 章，36 個呼叫的參數依序是 0～35，追蹤的函式只有它，指紋 `arg0:x` | 保留 | |

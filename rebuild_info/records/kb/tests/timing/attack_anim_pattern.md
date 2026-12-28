# tests/timing/attack_anim_pattern.md

判斷者：agent
commit：a63c87353

## L3-3 1:1627cb9f71a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，以武器的道具種類為索引，從指標表讀出腳本的指標 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon；ghidra 0x61955-0x619A8 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；src src/table/table.c:517-520 fd2_get_attack_anim_pattern_for_weapon | 保留 | |
| 本體 7 條指令與位址範圍，沒有分支 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:59f72cf02707

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀堆疊上的參數與唯讀的指標表，不讀遊戲狀態，所以只用一張快照 | ghidra 0x4E530, 0x4E536 fd2_get_attack_anim_pattern_for_weapon；src src/include/table.h:437；ghidra 0x61955 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 | 修改 | 補上函式讀的是哪兩項；指標表的交叉參考只有 0x4E536 的讀取 |
| 驅動是多件武器共用的七種道具種類（1、3～8），各一次 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/include/table.h:76-83；run 自寫腳本讀 FD2.LE 道具表 215 筆的 `type`：種類 1、3～8 依序有 41、12、12、11、11、11、4 筆，沒有種類 0 與 2 | 修改 | 原寫「遊戲中武器實際有的七種道具種類」；武器種類其實有 19 種（1、3～20），這七種是有多件武器共用的 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 保留 | |
| 另有 12 種武器種類 9～20，道具 0x4C～0x57 各一種，規格沒有列，執行的指令相同 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/include/table.h:96-100；run 自寫腳本讀 FD2.LE 道具表 215 筆的 `type`：9～20 各只有一筆，依序是道具 0x4C～0x57；ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 修改 | 新增：原文沒有交代規格沒列的武器種類 |

## L7-7 1:3f788301e34e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的呼叫者在 0x1E9C5 以 `MOVZX` 讀武器的 `type`，在 0x1E9C8 推入 | ghidra 0x1E9BD-0x1E9C9 fd2_animate_attack_hit_sequence；src src/anim/anicombt.c:971-975 fd2_animate_attack_hit_sequence | 修改 | 從上一段的括號移出成為獨立一段，補上推入的位址；0x4E52D 的交叉參考只有 0x1E9C9 這一筆 |

## L9-13 4:713d6268897f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/attack_anim_pattern.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E530 讀入 EBX、0x4E533 左移、0x4E536 當位址的一部分，沒有比較或條件跳躍 | ghidra 0x4E530, 0x4E533, 0x4E536 fd2_get_attack_anim_pattern_for_weapon | 保留 | |

## L15-25 11:06150f343634

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L16：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L17-23：七個驅動呼叫 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：七個呼叫，參數依序是 1、3、4、5、6、7、8 | 保留 | |
| L24：追蹤 `fd2_get_attack_anim_pattern_for_weapon` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |

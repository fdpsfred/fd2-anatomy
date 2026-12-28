# tests/func_io/attack_anim_pattern.md

判斷者：agent
commit：b48ffe808

## L3-3 1:8afff983c850

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳指標表第 `weapon_type` 個元素；各指令的位址 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon；ghidra 0x61955 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；src src/table/table.c:517-520 fd2_get_attack_anim_pattern_for_weapon | 修改 | 補上讀參數的 0x4E530，其餘兩個位址原來就正確 |
| 回傳的是腳本池中一筆 `attack_anim_script` 的位址 | ghidra 0x61955-0x619A8 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；ghidra 0x619A9-0x619FC data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；src src/table/btltab3.c:462-507 | 保留 | |
| 只讀參數與唯讀的表，結果與遊戲狀態無關，只用 CH01 待命快照 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon；src src/include/table.h:437 | 修改 | 原寫「輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）」；參數的值由規格寫出，不是取自快照，表也是輸入 |

## L5-5 1:0ed9d9b58a3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；參數是多件武器共用的七種道具種類（1、3～8），每種一個案例 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/include/table.h:76-83；run 自寫腳本讀 FD2.LE 道具表 215 筆的 `type`：種類 1、3～8 依序有 41、12、12、11、11、11、4 筆，種類 0 與 2 沒有 | 修改 | 原寫「遊戲中武器實際有的七種道具種類」；武器種類其實有 19 種 |
| 沒有分支，只有一條路徑 | ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon | 保留 | |
| 唯一的呼叫者在 0x1E9C5 以 `MOVZX` 讀武器的 `type` 後推入 | ghidra 0x1E9BD-0x1E9C9 fd2_animate_attack_hit_sequence；src src/anim/anicombt.c:971-975 fd2_animate_attack_hit_sequence | 保留 | |
| 另有 12 種武器種類 9～20，道具 0x4C～0x57 各一種，規格沒有列，走同一條路徑 | ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon；src src/include/table.h:96-100；run 自寫腳本讀 FD2.LE 道具表的 `type`：9～20 各只有一筆，依序是道具 0x4C～0x57 | 修改 | 新增：原文沒有交代規格沒列的武器種類 |

## L7-7 1:fa6ed9ad51ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個案例的回傳值落在 +0、+13、+26、+39、+56、+73，是池中全部六筆腳本的開頭；種類 6 與 8 同為 +56 | ghidra 0x61955-0x619A8 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；ghidra 0x619A9-0x619FC data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；src src/table/btltab3.c:462-507 | 修改 | 位移原來就正確；補上這六筆就是池中的全部腳本 |

## L9-9 1:ca192745caf4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表有 21 個元素，都是指向腳本池的指標，以 `pointer` 宣告，讀到時比記號 | ghidra 0x61955-0x619A8 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；repo tools/func_io/func_io.py:178-184,459-479 | 保留 | |
| 回傳值以 `returns ... pointer` 比記號，同一位移才相等 | repo tools/func_io/func_io.py:435-441,624-635 | 保留 | |

## L11-29 19:d2ea240aa7f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值與表的 21 個元素是 `pointer`、七個案例各呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：七個案例的參數是 1、3、4、5、6、7、8，名稱與 `item_type` 的列舉名稱相符 | 保留 | |

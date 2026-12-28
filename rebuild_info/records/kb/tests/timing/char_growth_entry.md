# tests/timing/char_growth_entry.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:5eca4e25f970

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳成長表中形態編號 `idx` 那一筆的位址 | src src/table/table.c:283-286 fd2_get_char_growth_entry；ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；ghidra 0x620A1 data_fd2_battle_character_growth_table | 保留 | |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:8afdc66e0c0b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E4D4, 0x4E4DE fd2_get_char_growth_entry | 修改 | 原寫「不讀會隨遊戲狀態改變的資料」；改為寫明讀的是參數，表只用 LEA 取位址 |
| 0 是第一個角色、5 是一般角色、0x1F 是未轉職的最後一個、0x20 是轉職後的第一個 | src src/include/common.h:412-446 char_id | 保留 | |
| 0x43 是表的最後一筆；遊戲中不會用到，因為米亞斯多德（0x11）沒有對應的轉職道具，加上它是為了涵蓋表尾 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；ghidra 0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x31860-0x318AC fd2_find_inventory_slot_with_item；ghidra 0x1B8A6-0x1B8E6 fd2_count_occupied_inventory_slots | 修改 | 原寫五個參數都是「呼叫者實際會傳的形態編號」；0x43（0x11 + 0x32）要持有編號 0xFF 的道具才會轉成，沒有這種道具 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 保留 | |

## L7-7 1:835eebc95197

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版有 4 個呼叫點 | ghidra 0x10E3A fd2_init_runtime_char_for_battle；ghidra 0x112E2 fd2_init_runtime_char_from_base_growth；ghidra 0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x3162A fd2_execute_class_promotion_with_dialog；run Ghidra 對 0x4E4D1 的交叉參考：只有這 4 個 CALL | 保留 | |
| 0x10E3A 傳入在 0x10D99 確認小於 0x44 的角色編號 | ghidra 0x10D7F-0x10D9E, 0x10E36-0x10E3A fd2_init_runtime_char_for_battle；src src/include/common.h:527 | 保留 | |
| 0x112E2 傳入角色編號參數 | ghidra 0x112A5-0x112E2 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:304 fd2_init_runtime_char_from_base_growth | 保留 | |
| 0x1E2FD 與 0x3162A 傳入 `form_id` | ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x31625-0x3162A fd2_execute_class_promotion_with_dialog | 保留 | |
| 函式不檢查上限；友軍攻擊敵人後，0x1E2FD 可能傳入 0x44 以上的敵人編號；規格沒有這種參數，執行的指令也相同 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2C9-0x1E2FD fd2_process_xp_and_level_up_for_char；repo program_info/known_bugs.md | 修改 | 新增；原來沒有寫。結算經驗值的函式不檢查陣營，所以會以敵人的編號查表 |

## L9-13 4:ba9fdc3e65d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tools/timing/spec.md:62；repo tests/timing/char_growth_entry.md | 保留 | |
| 參數在 0x4E4D4 讀入、0x4E4DC 乘以 0xB、0x4E4E4 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E4D4, 0x4E4DC, 0x4E4E4 fd2_get_char_growth_entry | 修改 | 只改語句：原寫「參與乘法」「參與加法」，改成寫明乘以什麼、加上什麼 |

## L15-23 9:b156979a5382

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照一張，五個驅動呼叫依序傳入 0、5、31、32、67（與正文的 0、5、0x1F、0x20、0x43 相同），只追蹤這個函式、指紋 `arg0:x` | repo tools/timing/spec.md:13-15,62；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、5 個呼叫、追蹤函式與指紋都相符 | 保留 | |

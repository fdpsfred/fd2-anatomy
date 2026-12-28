# tests/func_io/char_growth_entry.md

判斷者：agent
commit：bbdde31aa

## L3-3 1:87b75f758491

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳成長表第 `idx` 筆的位址；各指令的位址 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；ghidra 0x620A1 data_fd2_battle_character_growth_table；src src/table/table.c:283-286 fd2_get_char_growth_entry | 修改 | 補上讀參數的 0x4E4D4，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 修改 | 原寫「輸入只有參數，取自 CH01 待命快照」；參數由規格寫出，不是取自快照，函式也不讀表的內容 |

## L5-5 1:161f97432960

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 68 筆，對應形態 0x00～0x43 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；data FD2.LE+0x535e9-0x538d4；src src/table/btltab3.c:684-753 data_fd2_battle_character_growth_table；run 自寫腳本比對 FD2.LE 的 748 bytes 與 src/ 的初始值：完全相同 | 保留 | |
| 0 是第一個角色、5 是一般角色、0x1F 是未轉職的最後一個、0x20 是轉職後的第一個 | src src/include/common.h:412-446 char_id | 保留 | |
| 0x43 是最後一筆；遊戲中不會用到，因為米亞斯多德沒有對應的轉職道具 | ghidra 0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x317EB-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x31860-0x318AC fd2_find_inventory_slot_with_item；ghidra 0x1B8A6-0x1B8E6 fd2_count_occupied_inventory_slots；run 自寫腳本列出 FDFIELD.DAT 33 份戰場設定（30 章、結局與序章）的出場紀錄：小於 0x44 的編號中，轉職後的形態只有序章第一個場景的 0x30 與 0x42，沒有 0x43 | 修改 | 原寫五個參數都是「呼叫者實際會傳的形態編號」；0x43 要持有編號 0xFF 的道具才會轉成，而比對只看有道具的格子，沒有這種道具 |

## L7-11 4:4f3adf492a61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x10E3A 傳出場紀錄的角色編號，已確認小於 0x44 | ghidra 0x10D7F-0x10D9E, 0x10E36-0x10E3A fd2_init_runtime_char_for_battle | 修改 | 原文把 4 個呼叫點合寫成「都推入形態編號 0x00～0x43」，改成逐一說明 |
| 0x112E2 傳新隊員的角色編號 | ghidra 0x112DE-0x112E2 fd2_init_runtime_char_from_base_growth | 修改 | 同上 |
| 0x1E2FD、0x3162A 傳單位的 `form_id`；呼叫者只有這 4 個 | ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x31625-0x3162A fd2_execute_class_promotion_with_dialog；run Ghidra 對 0x4E4D1 的引用：只有這 4 個 CALL | 修改 | 同上 |

## L13-13 1:9e9851b04c8b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不檢查上限；友軍攻擊敵人後，0x1E2FD 可能傳入 0x44 以上的編號，讀到表以外的資料 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2C9-0x1E2FD fd2_process_xp_and_level_up_for_char；repo program_info/known_bugs.md | 修改 | 原寫呼叫者傳入的都是 0x00～0x43；結算經驗值的函式不檢查陣營與編號，友軍攻擊的對象是敵人，經驗值殘留時就會以敵人的編號查表 |
| 這份規格沒有 0x44 以上的案例；本體沒有分支，五個案例走同一條路徑 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 修改 | 補上沒有這種案例的說明 |

## L15-15 1:8d42502c67af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 11 × `idx` | repo tools/func_io/func_io.py:433-441,624-640；ghidra 0x4E4D7-0x4E4E4 fd2_get_char_growth_entry | 保留 | |

## L17-30 14:a2c4f0d7b52e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、五個案例依序傳入 0、5、31、32、67，與正文的 0、5、0x1F、0x20、0x43 相同，寫法合乎工具語法 | repo tools/func_io/func_io.py:121-255 | 保留 | |

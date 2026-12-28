# tests/func_io/class_promotion.md

判斷者：agent
commit：b0790f8ed

## L3-3 1:50d60a0e62b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳第 `form_id - PROMOTED_FORM_BASE` 筆的位址；各指令的位址 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry；ghidra 0x615FE data_fd2_battle_class_promotion_data_table；src src/table/table.c:460-463 fd2_get_class_promotion_data_entry | 修改 | 補上讀參數的 0x4E490，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 修改 | 原寫「不讀記憶體，輸入只有參數，取自 CH01 待命快照」；參數是從堆疊讀的（0x4E490），值由規格寫出，不是取自快照 |

## L5-9 4:a16abb1e2423

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；參數是 `fd2_build_promotion_candidates_with_targets` 決定的轉職後形態 | ghidra 0x31793-0x3185F fd2_build_promotion_candidates_with_targets；ghidra 0x310F8-0x31107 fd2_render_promote_candidates_grid；ghidra 0x31565-0x3157A fd2_run_class_promotion_menu_main；ghidra 0x316FB-0x31700 fd2_execute_class_promotion_with_dialog | 保留 | |
| 基本形態加 0x20：0x20、0x25、0x31；0x20 是第一筆 | ghidra 0x317EB-0x31808 fd2_build_promotion_candidates_with_targets；src src/include/common.h:771 | 保留 | |
| 持有轉職道具時加 0x32：0x32、0x3B | ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x526A7, 0x526B0 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/include/common.h:772 | 修改 | 原文沒有寫要持有道具，並把 0x43 也列在這一組；0x43 另列在下一段 |
| 悠妮持有精靈契印時固定是 0x34 | ghidra 0x31829-0x31846 fd2_build_promotion_candidates_with_targets；src src/include/common.h:451 | 修改 | 原文只寫出名稱，補上條件 |

## L11-11 1:a1e0b7fc75cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x43 是表的最後一筆 | ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；src src/include/table.h:432 | 保留 | |
| 遊戲中不會傳入 0x43：米亞斯多德的道具欄是 0xFF，沒有對應的道具 | ghidra 0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x31860-0x318AC fd2_find_inventory_slot_with_item；ghidra 0x1B8A6-0x1B8E6 fd2_count_occupied_inventory_slots；ghidra 0x61DA1-0x61F50 data_fd2_battle_character_base_table；src src/battle/btl_init.c:317-333 fd2_init_runtime_char_from_base_growth | 修改 | 原寫七個參數都是「轉職實際會用到的目標形態」；0x43 要持有編號 0xFF 的道具才會出現，而比對只看有道具的格子，沒有這種道具 |

## L13-13 1:1cb72f3f59a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本體沒有分支，只有一條路徑，七個案例都走這一條 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 保留 | |

## L15-15 1:3a92fd3fb51c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 2 × (`form_id` - 0x20) | repo tools/func_io/func_io.py:433-441,624-640；ghidra 0x4E493-0x4E49E fd2_get_class_promotion_data_entry | 保留 | |

## L17-34 18:ce0c26347a4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、七個案例依序傳入 0x20、0x25、0x31、0x32、0x34、0x3B、0x43，與正文相同 | repo tools/func_io/func_io.py:121-255；src src/include/common.h:451 | 保留 | |

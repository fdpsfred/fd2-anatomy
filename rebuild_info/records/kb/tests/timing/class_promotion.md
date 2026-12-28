# tests/timing/class_promotion.md

判斷者：agent
commit：316ca6a93

## L3-3 1:5484e161f8a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，以形態減 0x20 為索引，回傳那一筆的位址 | src src/table/table.c:460-463 fd2_get_class_promotion_data_entry；ghidra 0x4E493-0x4E49E fd2_get_class_promotion_data_entry；src src/include/common.h:771 | 修改 | 原寫「以轉職後的形態為索引」；0x4E493 先減 0x20 才是索引 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 保留 | |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-9 4:7c88a225ac4d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表，所以只用一張快照 | ghidra 0x4E490, 0x4E498 fd2_get_class_promotion_data_entry | 修改 | 原寫「不讀記憶體」；0x4E490 會讀堆疊上的參數，0x4E498 是 LEA，只取表的位址 |
| 參數是 `fd2_build_promotion_candidates_with_targets` 決定的轉職後形態 | ghidra 0x31793-0x3185F fd2_build_promotion_candidates_with_targets | 保留 | |
| 基本形態加 0x20：0x20、0x25、0x31；0x20 是第一筆 | ghidra 0x317EB-0x31808 fd2_build_promotion_candidates_with_targets；src src/include/common.h:771 | 保留 | 基本形態限 0x00～0x11 且不是 0x07，三個值都在內 |
| 持有轉職道具時加 0x32：0x32、0x3B | ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x526A7, 0x526B0 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/include/common.h:772 | 修改 | 原文沒有寫要持有道具，並把 0x43 也列在這一組；0x43 改列在下一段 |
| 悠妮持有精靈契印時固定是 0x34 | ghidra 0x31829-0x31846 fd2_build_promotion_candidates_with_targets；src src/include/common.h:451 | 修改 | 原文只寫出名稱，補上條件 |

## L11-11 1:24049ebb6560

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x43 是表的最後一筆 | ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；src src/include/table.h:432 | 保留 | 36 筆，0x20 + 35 = 0x43 |
| 遊戲中不會傳入 0x43：米亞斯多德沒有對應的轉職道具 | ghidra 0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x31860-0x318AC fd2_find_inventory_slot_with_item；ghidra 0x1B8A6-0x1B8E6 fd2_count_occupied_inventory_slots；ghidra 0x61DA1-0x61F50 data_fd2_battle_character_base_table | 修改 | 原寫七個參數都是「轉職實際會用到的目標形態」；0x43 要持有編號 0xFF 的道具才會出現，而比對只看有道具的格子，沒有這種道具 |
| 只有一條路徑，每次呼叫都走這一條 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 保留 | |

## L13-17 4:107d07cb7250

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/class_promotion.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E490 讀入、0x4E493 減 0x20、0x4E496 左移一位、0x4E49E 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E490, 0x4E493, 0x4E496, 0x4E49E fd2_get_class_promotion_data_entry | 保留 | 只補上減與左移的數量 |

## L19-29 11:acb5884cf174

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、七個呼叫依序傳入 0x20、0x25、0x31、0x32、0x34、0x3B、0x43、追蹤 `fd2_get_class_promotion_data_entry` 且指紋是 `arg0:x`，與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功，快照、七個參數與追蹤項如左 | 保留 | |

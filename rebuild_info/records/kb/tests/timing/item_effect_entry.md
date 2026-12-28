# tests/timing/item_effect_entry.md

判斷者：agent
commit：1c42743eb

## L3-3 1:d8124f4d4e15

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳道具 `item_id` 那一筆的位址 | src src/table/table.c:59-62 fd2_get_item_effect_entry；ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 保留 | |
| 一筆 `item_effect` 是 23 byte | ghidra 0x4E572 fd2_get_item_effect_entry；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 保留 | 乘數 0x17；表長 0x1351 ÷ 23 = 215，沒有餘數 |
| 本體 9 條指令與位址範圍，沒有分支 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 保留 | 23 個 byte 逐一對照過 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:a1767d872fca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數，不讀遊戲狀態與表的內容，所以只用一張快照 | ghidra 0x4E56F fd2_get_item_effect_entry；ghidra 0x4E579 fd2_get_item_effect_entry | 修改 | 原寫「不讀任何資料」；0x4E56F 會讀堆疊上的參數，沒有讀的是遊戲狀態與表（0x4E579 是 LEA，只取位址） |
| 驅動是全部 215 個道具編號 0～0xD6，各一次 | src src/include/table.h:409；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：215 個驅動呼叫，參數依序是 0～214 | 保留 | |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 保留 | |

## L7-7 1:c7a5b9feefe7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共有 23 個呼叫點 | ghidra 0x114B7, 0x142AA, 0x15091, 0x15723, 0x15897, 0x1873D, 0x18DF8, 0x1B7BE, 0x1BB64, 0x1BD03, 0x1C1F6, 0x1DF3F, 0x1E8A5, 0x1E9BD, 0x1ED6A, 0x1F16E, 0x20CAD, 0x2A042, 0x2DF1B, 0x2EFCC, 0x2F043, 0x2F220, 0x2F7B6 | 保留 | |
| 其中 20 個傳的是以 MOVZX 讀出的道具編號 byte | ghidra 0x114B2, 0x1571A, 0x18734, 0x1B7B9, 0x1BB5E, 0x2DF13, 0x2F03E, 0x2F21B；ghidra 0x1B74C fd2_get_inventory_slot_item_id | 保留 | 8 個自己讀，12 個取 `fd2_get_inventory_slot_item_id` 的回傳值 |
| 另外 3 個（0x15897、0x1C1F6、0x2EFCC）轉傳自己的參數，來源也是這種 byte | ghidra 0x157F4 fd2_ai_score_item_use；ghidra 0x1C03A-0x1C060 fd2_equip_unequip_inventory_menu；ghidra 0x2F117, 0x2F31C fd2_run_buy_item_menu；ghidra 0x2E981-0x2E98D, 0x2EA12-0x2EA1E fd2_party_roster_class_select_loop；ghidra 0x2EC3D fd2_render_party_roster_with_item_stat_preview | 保留 | 逐一追到上層呼叫者 |
| 0x114B6 推入道具格 +1 的編號 | ghidra 0x114B2-0x114B7 fd2_recompute_runtime_char_total_stats | 保留 | |
| 函式不檢查範圍；0x2F043 對 8 格逐格呼叫，之後才檢查裝備旗標，所以空格的編號也會傳入 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；ghidra 0x2F030-0x2F050 fd2_compute_equipped_stats_with_item_preview | 修改 | 原來沒有寫，只說傳的是道具編號，讀起來像輸入一定在 0～0xD6 之內 |
| 入隊時沒有道具的格存 0xFF | ghidra 0x11365-0x1138F fd2_init_runtime_char_from_base_growth；ghidra 0x61DA1-0x61DB8 data_fd2_battle_character_base_table | 修改 | 新增；第一筆角色的攜帶道具是 C0 FF FF FF，0x1136F 把 0xFF 原樣寫進道具格 |
| 這種值不影響執行的指令，驅動沒有放 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；repo tests/timing/item_effect_entry.md | 修改 | 新增；說明為什麼不補案例 |

## L9-13 4:bdfdd2748dbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/item_effect_entry.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E56F 讀入、0x4E577 乘以 0x17、0x4E57F 加上表的位址，沒有比較或條件跳躍 | ghidra 0x4E56F, 0x4E577, 0x4E57F fd2_get_item_effect_entry | 修改 | 原寫參數在 0x4E577「當乘數」；乘數是 EDX 的 0x17，參數在 EAX，是被乘數 |

## L15-233 219:de6be2c1a96e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L16：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L17-231：215 個驅動呼叫 | run `parse_spec` 讀出 215 個呼叫，參數依序是 0～214，沒有缺漏或重複 | 保留 | |
| L232：追蹤 `fd2_get_item_effect_entry` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |

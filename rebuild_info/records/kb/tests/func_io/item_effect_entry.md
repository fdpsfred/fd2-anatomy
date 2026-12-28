# tests/func_io/item_effect_entry.md

判斷者：agent
commit：1c42743eb

## L3-3 1:f800389cda0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳道具 `item_id` 那一筆的位址；各指令的位址 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/table/table.c:40-43 fd2_get_item_effect_entry | 修改 | 補上讀參數的 0x4E56F，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 修改 | 原寫「函式不讀記憶體，輸入只有參數，取自 CH01 待命快照」；參數是從堆疊讀的（0x4E56F），值由規格寫出，不是取自快照 |

## L5-5 1:db8627a3105c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 215 筆，編號 0～0xD6，每個一個案例 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/include/table.h:409；run 自寫腳本解析規格區塊：215 個案例，參數依序是 0～214，沒有缺漏或重複 | 保留 | |
| 沒有分支，只有一條路徑 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 保留 | |
| 23 個呼叫點傳的都是道具格或商店清單中零擴展的 byte；例子 0x114B6 | ghidra 0x114B2-0x114B7, 0x142A1-0x142AA, 0x15083-0x15091, 0x1571A-0x15723, 0x157F4-0x157F8, 0x15893-0x15897, 0x18734-0x1873D, 0x18DEF-0x18DF8, 0x1B7B9-0x1B7BE, 0x1BB5E-0x1BB64, 0x1BCFA-0x1BD03, 0x1C1F2-0x1C1F6, 0x1C03A-0x1C060, 0x2F117-0x2F120；ghidra 0x1DF36-0x1DF3F, 0x1E89C-0x1E8A5, 0x1E9B4-0x1E9BD, 0x1ED61-0x1ED6A, 0x1F165-0x1F16E, 0x20CA4-0x20CAD, 0x2A039-0x2A042, 0x2DF13-0x2DF1B, 0x2EC3D-0x2EC42, 0x2EFC8-0x2EFCC, 0x2F03E-0x2F043, 0x2F21B-0x2F220, 0x2F7A1-0x2F7B6；ghidra 0x1B722-0x1B74F fd2_get_inventory_slot_item_id；src src/ui_menu/shop.c:399-401 fd2_run_buy_item_menu | 修改 | 補上編號的來源；逐一看過 23 個呼叫點，其中三個（0x15897、0x1C1F6、0x2EFCC）轉傳自己的參數，追到它們的呼叫者 |
| 四個呼叫點不檢查有沒有裝備武器，沒有時等於傳 0 | ghidra 0x1E88F-0x1E8A5, 0x1E9A7-0x1E9BD, 0x1ED54-0x1ED6A, 0x2A02C-0x2A042；ghidra 0x1B83D-0x1B8A5 fd2_find_equipped_item_by_kind；ghidra 0x1B722-0x1B74F fd2_get_inventory_slot_item_id；ghidra 0x10F02 fd2_init_runtime_char_for_battle；ghidra 0x11349 fd2_init_runtime_char_from_base_growth | 修改 | 新增：原寫傳的都是道具編號 byte，這四處在沒有裝備武器時以道具格 -1 讀到的不是道具編號，而是 `runtime_char` +9 的 0；其餘用到這個查詢的呼叫點都先擋掉 -1 |
| 0x2F043 先呼叫、後檢查裝備旗標，空格的編號（例如 0xFF）也會傳入；0xFF 不在案例中，指令相同，回傳位址不會被使用 | ghidra 0x2F02B-0x2F050 fd2_compute_equipped_stats_with_item_preview；ghidra 0x11365-0x1138F fd2_init_runtime_char_from_base_growth；ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 修改 | 新增：原寫傳的都是道具編號，漏了空格的 0xFF 超出表的 0～0xD6 |

## L7-7 1:fcaf85a50912

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 23 × `item_id` | repo tools/func_io/func_io.py:433-441,624-630；ghidra 0x4E572-0x4E57F fd2_get_item_effect_entry | 保留 | |

## L9-442 434:a3209c797388

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、案例 `id0`～`id214` 各以自己的編號呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：215 個案例，名稱的編號與參數都相同，另有 `snapshot`、`returns` 各一行 | 保留 | |

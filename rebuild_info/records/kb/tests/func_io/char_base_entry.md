# tests/func_io/char_base_entry.md

判斷者：agent
commit：bbdde31aa

## L3-3 1:6d040062e916

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，回傳角色基礎表第 `idx` 筆的位址；各指令的位址 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry；ghidra 0x61DA1 data_fd2_battle_character_base_table；src src/table/table.c:223-226 fd2_get_char_base_entry | 修改 | 補上讀參數的 0x4E4EB，其餘四個位址原來就正確 |
| 只算位址，不讀表與其他遊戲資料；結果只取決於參數，只用 CH01 待命快照 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 修改 | 原寫「表是唯讀的，輸入只有參數，取自 CH01 待命快照（遊戲的真實狀態，表的內容與原版相同）」；參數由規格寫出，不是取自快照，函式也不讀表的內容，表的內容是否相同與結果無關 |

## L5-5 1:eab83e4d947e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；表有 32 筆，索引是角色編號 0x00～0x1F | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x620A1 data_fd2_battle_character_growth_table；src src/include/table.h:429-430 | 修改 | 原來沒有寫筆數；到下一張表的距離 0x300 bytes 除以每筆 0x18 是 32 筆 |
| 案例取第一筆、第二筆、中間兩筆與最後一筆 | ghidra 0x61DA1 data_fd2_battle_character_base_table；repo tests/func_io/char_base_entry.md | 保留 | |
| 沒有分支，只有一條路徑 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 保留 | |

## L7-10 3:5913c5016465

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個呼叫者各把角色編號當唯一的參數推入堆疊；呼叫點 0x10E2C、0x112D2 | ghidra 0x10E28-0x10E33 fd2_init_runtime_char_for_battle；ghidra 0x112CE-0x112D9 fd2_init_runtime_char_from_base_growth | 保留 | |
| 函式與呼叫者都不檢查編號是否超出這張表 | ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry；ghidra 0x10D99-0x10E2C fd2_init_runtime_char_for_battle；ghidra 0x112A5-0x112D2 fd2_init_runtime_char_from_base_growth | 修改 | 新增：原文沒有交代參數的上限 |
| `fd2_init_runtime_char_for_battle` 用出場紀錄的 `char_id`，只先把 0x44 以上的編號分到敵方資料表 | ghidra 0x10D6C-0x10DAC, 0x10E28-0x10E2C fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:168-187 fd2_init_runtime_char_for_battle | 修改 | 新增：說明參數從哪裡來 |
| 出場紀錄中小於 0x44 的編號，只有序章第一個場景（chapter_id 32）的 0x30 與 0x42 超出 0x1F，得到的位址在表外；這份規格沒有這種案例 | data FDFIELD.DAT[97]；src src/include/field.h:113-117；ghidra 0x10B4E-0x10BEE fd2_place_spawn_group_and_dump_tmp；run 自寫腳本讀 `FDFIELD.DAT` 第 3n+1 筆（n 為 0～32）的全部出場紀錄（筆數在 +2，紀錄從 +0x83 起、每筆 0x1A bytes，`char_id` 在 +1）：0x20～0x43 的只有第 97 筆的前兩筆，出場群組都是 0，載入地圖時就放置 | 修改 | 新增：說明遊戲實際會傳的值，包括超出表的兩筆 |
| `fd2_init_runtime_char_from_base_growth` 用自己的參數；它的呼叫者傳入的都是 0x00～0x1F 的常數 | ghidra 0x112CE-0x112D2 fd2_init_runtime_char_from_base_growth；ghidra 0x235B7, 0x238D7, 0x23A05, 0x24E7B；run 逐一檢查 Ghidra 列出的 28 個呼叫點：前一道指令都是 `PUSH` 立即值，另有四處推入 5、3、0xF、0x1D 後跳到共用的呼叫點，值都在 0x00～0x1F 之內 | 修改 | 新增：說明遊戲實際會傳的值都在表內 |

## L12-12 1:fabbf36ca753

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳值以 `pointer` 比記號，兩邊在同一位移才相等；位移是 0x18 × `idx` | repo tools/func_io/func_io.py:433-441,624-630；ghidra 0x4E4EE-0x4E4FB fd2_get_char_base_entry | 修改 | 補上每筆的位移，其餘不變 |

## L14-27 14:5251f6f8b364

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值是 `pointer`、五個案例各呼叫一次，參數是 0、1、15、16、31 | repo tools/func_io/func_io.py:121-255；ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry | 保留 | |

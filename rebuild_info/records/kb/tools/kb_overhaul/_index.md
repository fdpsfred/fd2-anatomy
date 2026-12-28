# tools/kb_overhaul/_index.md

判斷者：agent
commit：5b2cab3f1

## L3-3 1:0a02838b4ad2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 產生各章「敵人配置」、「寶物」、「商店」三段的 markdown，當底稿或用來核對 | repo tools/kb_overhaul/gen_ch_section3.py:90-115；repo tools/kb_overhaul/gen_ch_shops.py:48-61；run 把 30 章的輸出逐行對照章節文件，有城鎮的 23 章「商店」清單全部相同，「敵人配置」與「寶物」的表格多數相同，其餘是章節文件合併或補充過的列 | 修改 | 原寫「KB 全面翻新過程用的產生器」，只說來歷；改寫成它做什麼、什麼時候用 |
| 名稱取自 FDTXT.DAT 的名稱表 | repo tools/kb_overhaul/gen_ch_section3.py:31-50；repo tools/proper_noun_inventory/extract_names.py:46-54 | 保留 | |
| 只讀遊戲檔與 repo 的檔案，不需要 Ghidra，不改章節文件 | repo tools/kb_overhaul/gen_ch_encounters.py:127-154；repo tools/kb_overhaul/gen_ch_section3.py:118-133；repo tools/kb_overhaul/gen_ch_shops.py:64-79；repo tools/fd2_play/expect.py:51,100-102 | 修改 | 新增；原來寫輸出目的地是 `chapters/`，三支程式都不寫那裡 |

## L5-11 7:b225d183215c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `gen_ch_section3.py` 產生兩段，依陣營與出場群組分列 | repo tools/kb_overhaul/gen_ch_section3.py:90-115；ghidra 0x10BE4-0x10BEE fd2_place_spawn_group_and_dump_tmp；run `gen_ch_section3.py --chapter 5`，敵方、友軍、我方各一張表，每列一個出場群組 | 修改 | 補上依陣營分表 |
| `gen_ch_encounters.py` 解出出場紀錄、掉落與地圖上的寶物，可以寫成 JSON | repo tools/kb_overhaul/gen_ch_encounters.py:67-124,148-150；ghidra 0x190E6-0x19511 fd2_handle_tile_event_interaction；ghidra 0x1AC5C-0x1ACCC fd2_process_battle_drop_entries | 保留 | |
| 解碼用 `tools/decoders/`，寶物位置用 `enum_live_consequence.py` | repo tools/kb_overhaul/gen_ch_encounters.py:34-38,98；repo tools/chevt_audit/enum_live_consequence.py:97 | 修改 | 原來只寫 `tools/decoders/`，漏了另一個來源 |
| `gen_ch_shops.py` 產生「商店」段，章與城鎮資料的對應見 `chapter_town_metadata.md` | repo tools/kb_overhaul/gen_ch_shops.py:48-61；ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x2CBF2-0x2CBFE fd2_chapter_transition_menu；repo assets/tables/chapter_town_metadata.md:29-32 | 保留 | 檔名改成連結 |
| 兩支測試各測什麼、出場紀錄的測試在 `tools/decoders/` | repo tools/kb_overhaul/test_gen_ch_section3.py；repo tools/kb_overhaul/test_gen_ch_shops.py；repo tools/decoders/test_fdfield_char_spawn_decoder.py:41-90 | 保留 | |
| 檔案清單與資料夾相同 | run 列出資料夾，除 `_index.md` 與 `__pycache__` 外就是這五個檔 | 保留 | |

## L15-21 7:90fb2a0a6f84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支產生器的指令 | run `gen_ch_section3.py --chapter 5` 與 `gen_ch_shops.py --chapter 5` 印出該章的段落，exit 0；run `gen_ch_encounters.py --all --write-json` 把輸出資料夾改到暫存處，寫出 30 個 JSON，exit 0 | 修改 | 新增；原來沒有寫用法 |
| 兩支測試的指令 | run `python tools/kb_overhaul/test_gen_ch_section3.py` 3 項 OK，exit 0；run `python tools/kb_overhaul/test_gen_ch_shops.py` 3 項 OK，exit 0 | 保留 | |

## L23-26 4:427d0871ee48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章號從 1 起算；不加 `--chapter` 的範圍 | repo tools/kb_overhaul/gen_ch_section3.py:127；repo tools/kb_overhaul/gen_ch_shops.py:73；repo tools/kb_overhaul/gen_ch_encounters.py:136-140；run 兩支產生器不加參數與加 `--all` 的輸出相同；run `gen_ch_encounters.py` 不加參數只印說明，exit 1 | 修改 | 新增；原來沒有寫 |
| `--write` 與 `--check` | repo tools/kb_overhaul/gen_ch_section3.py:26,122-132；repo tools/kb_overhaul/gen_ch_shops.py:22,68-78；run 兩支各以 `--check` 執行，沒有輸出，exit 0；run 兩支各以 `--all --write` 執行，輸出資料夾改到暫存處，各寫出 30 個 `chNN.md` | 修改 | 原來只寫 `workspace/kb_overhaul/`；改成各自的子資料夾 |
| `--write-json` 才輸出，不加時只檢查筆數 | repo tools/kb_overhaul/gen_ch_encounters.py:40,105-109,142-154；run `gen_ch_encounters.py --chapter 4` 沒有輸出，exit 0；run `gen_ch_encounters.py --all`，30 章共 1826 筆出場紀錄都對得上 | 修改 | 新增；只給 `--chapter` 時什麼都不印，容易誤會 |
| 出場群組何時由哪個函式放置不在資料裡 | ghidra 0x10BE4-0x10BEE fd2_place_spawn_group_and_dump_tmp；src src/field/chinit.c:235,245；src src/field/chevt1.c:176,186 | 保留 | 從檔案清單移到用法 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料表語意皆對照 Ghidra 與 `src/` 已驗證 | repo tools/kb_overhaul/gen_ch_encounters.py | 刪除 | 只說明驗證過，對使用者沒有用處 |
| 成品輸出到 `chapters/` | repo tools/kb_overhaul/gen_ch_section3.py:26,129-130；repo tools/kb_overhaul/gen_ch_shops.py:22,75-76 | 刪除 | 程式只寫 `workspace/kb_overhaul/`，章節文件由人編寫 |

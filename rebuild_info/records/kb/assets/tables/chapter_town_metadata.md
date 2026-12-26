# assets/tables/chapter_town_metadata.md

判斷者：agent
commit：3c8f83beb

## L3-8 5:fd7f743727d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x6238D，26 筆，每筆 31 bytes，共 806 bytes | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x4E4C0-0x4E4CD fd2_get_chapter_town_metadata_entry | 保留 | |
| 前後緊接成長表與法術習得表，沒有填充 | ghidra 0x6238C data_fd2_battle_character_growth_table；ghidra 0x626B3 data_fd2_battle_spell_learning_table | 保留 | |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x5618D-0x564B2 | 保留 | |
| 每筆是一章出戰前的城鎮：外觀、隱藏熱鍵、三家商店的清單 | ghidra 0x2CD16-0x2CD29, 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu；ghidra 0x2D3A5-0x2D3ED fd2_load_chapter_shop_item_ids | 修改 | 原寫「每筆對應一章的城鎮」，補上城鎮是在該章出戰之前 |
| 型別是 `chapter_town_metadata_entry[26]`，struct 在 table.h，資料在 chtab3.c | ghidra /fd2/table/chapter_town_metadata_entry；src src/include/table.h:353-360 chapter_town_metadata_entry；src src/table/chtab3.c:52-79 data_fd2_chapter_town_metadata_table | 修改 | 原本只寫 Ghidra 型別，補上 src/ 的定義位置 |

## L12-22 10:6e9b77333f42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0x00 `category` 是城鎮圖的外觀編號 0～2，決定城鎮圖與設施位置 | ghidra 0x2CD29, 0x2CD46-0x2CD58 fd2_chapter_transition_menu；ghidra 0x2CF8D, 0x2D023-0x2D053 fd2_render_town_screen；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 修改 | 原欄名寫 `bCategory`，實際欄名是 `category` |
| +0x01 `hotkey_cursor` 是按熱鍵時游標必須停在的選項 | ghidra 0x2CEEB-0x2CEF5 fd2_chapter_transition_menu；src src/include/table.h:355 | 修改 | 原欄名寫 `bHotkey_state`，說它是「對應的游標值」，沒有說這是按熱鍵的條件 |
| +0x02 `hotkey_scancode` 是熱鍵的掃描碼 | ghidra 0x2CEE3-0x2CEE9 fd2_chapter_transition_menu；src src/include/table.h:356 | 修改 | 原欄名寫 `bHotkey_scancode` |
| +0x03 起 12 個是武器店、+0x0F 起 8 個是道具店、+0x17 起 8 個是神秘商店的道具編號 | ghidra 0x2D3A5-0x2D3CA fd2_load_chapter_shop_item_ids；src src/include/table.h:357-359 | 修改 | 原欄名寫 `bWeapons`、`bItems`、`bMystery` |
| 清單沒放滿時空位填 0xFF | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x2D3ED-0x2D3F6 fd2_load_chapter_shop_item_ids | 保留 | |
| 外觀編號怎麼選圖與設施位置，見 `town_menu.md` | repo program_info/town_menu.md | 改成連結 | 原本用一節說明城鎮圖資源 0x0B、0x3D、0x3E 與設施位置表，和 `program_info/town_menu.md`「城鎮外觀變體碼」重複 |

## L26-31 5:6ce2b9b7ce60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 `chapter_id − 1` 為索引，不檢查範圍 | ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；src src/table/table.c:343-346 fd2_get_chapter_town_metadata_entry | 修改 | 公式原本就對；補上不檢查範圍 |
| `chapter_id` 從 0 起算，比章號小 1 | ghidra 0x25ED6 fd2_main_menu_dispatcher；src src/include/common.h:52-62 chapter_id | 保留 | |
| 第 N 章用第 N − 2 筆：第 0 筆是第 2 章，第 25 筆是第 27 章 | ghidra 0x4E4BF fd2_get_chapter_town_metadata_entry；ghidra 0x22F2C fd2_chapter_01_end；ghidra 0x2CD16-0x2CD1C fd2_chapter_transition_menu | 修改 | 原寫「第 N 章是第 N − 1 筆，對應第 1～26 章」，整整差一章：函式的參數是從 0 起算的 `chapter_id`，原文把它當成章號 |
| 打完一章時，結束處理先改成下一章，再進入 `fd2_chapter_transition_menu` | ghidra 0x25E1E-0x25E2A main；ghidra 0x51DE9 data_fd2_chapter_end_handler_table；ghidra 0x22F2C fd2_chapter_01_end；src src/life/main.c:154-161 main | 修改 | 原文沒有寫城鎮出現的時間，補上 |
| 第 0 筆是第 1 章之後、第 2 章之前的城鎮 | ghidra 0x22F2C fd2_chapter_01_end；ghidra 0x25E2A main；ghidra 0x4E4BF fd2_get_chapter_town_metadata_entry | 修改 | 原寫「entry0 = 第 1 章起始裝備」 |
| 新遊戲直接從第 1 章開始，不經過城鎮，所以沒有對應的筆 | ghidra 0x25ED6-0x25F3A fd2_main_menu_dispatcher | 修改 | 原文把第 1 章寫成有城鎮；新遊戲設好第 1 章後直接執行章節初始化 |

## L33-35 3:4073f7aa9d00

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有沒有城鎮由 `data_fd2_chapter_no_town_flag_table` 決定，不看本表內容 | ghidra 0x2CBF2-0x2CBFE fd2_chapter_transition_menu；repo assets/tables/chapter_no_town_flag.md | 保留 | |
| 第 23、24、25、28、29、30 章沒有城鎮 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table | 保留 | |
| 第 21～23 筆全部是 0，屬於第 23～25 章，不會用到 | ghidra 0x62618-0x62674 data_fd2_chapter_town_metadata_table；ghidra 0x526CF-0x526D1 data_fd2_chapter_no_town_flag_table；ghidra 0x2CBF2-0x2CBFE fd2_chapter_transition_menu；ghidra 0x302BF-0x302C6 fd2_load_state_from_selected_slot | 修改 | 原寫第 22 章的筆全部是 0；其實第 22 章用第 20 筆，有完整的商店，全部是 0 的三筆正好是沒有城鎮的三章 |
| 第 28～30 章在本表沒有對應的筆 | ghidra 0x4E4BF-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 修改 | 原寫「某些 battle 章反而帶有已填但不會被讀取的 entry」；沒有這種情形 |
| 第 23～25 章空白的三筆見 C078 | repo cut_content/story.md | 改成連結 | 新增的連結 |

## L39-49 9:0135ef98a124

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左右鍵只在酒店、武器店、出口、道具店、教會之間循環 | ghidra 0x2CE91-0x2CEA0, 0x2CEC3-0x2CED2 fd2_chapter_transition_menu；src src/include/ui_menu.h:23-31 town_menu_option | 修改 | 原文沒有寫，補上 |
| 游標停在指定選項時按組合鍵，游標移到神秘商店 | ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu | 修改 | 原文只說神秘商店「由隱藏 hotkey 開啟」，沒有說游標要先停在指定的選項 |
| 移過去後要再按 Enter 或空白鍵才進店 | ghidra 0x2CF01-0x2CF34 fd2_chapter_transition_menu | 修改 | 原文讓人以為按熱鍵就直接進店 |
| 掃描碼 0x54～0x5D、0x5E～0x67、0x68～0x71 是 Shift、Ctrl、Alt 加 F1～F10 | ext IBM PC BIOS INT 16h 的掃描碼表；ghidra 0x2CE12-0x2CE2D fd2_chapter_transition_menu | 保留 | |

## L53-79 26:b508990ccc72

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各筆的章、外觀、熱鍵與熱鍵的條件 | compare 外觀與熱鍵 | 修改 | 原本這一節沒有內容，只叫人去看各章文件；補上全表 |
| 「停在」欄的選項名稱 | src src/include/ui_menu.h:23-31 town_menu_option；ghidra 0x2D28C-0x2D2EB fd2_enter_town_facility | 修改 | 新增 |
| 沒有列出的第 21～23 筆全部是 0 | ghidra 0x62618-0x62674 data_fd2_chapter_town_metadata_table | 修改 | 新增 |

## L83-87 4:66c85ebcf1cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依游標選清單：武器店最多 12 個、道具店最多 8 個，其他選項讀神秘商店、最多 8 個 | ghidra 0x2D3A0-0x2D3E2 fd2_load_chapter_shop_item_ids；src src/rsrc/rsrc.c:691-723 fd2_load_chapter_shop_item_ids | 保留 | |
| 讀到 0xFF 就停 | ghidra 0x2D3ED-0x2D3F6 fd2_load_chapter_shop_item_ids | 保留 | |
| 結果只交給 `fd2_run_buy_item_menu`；賣出、裝備、給予不看這份清單 | ghidra 0x2E4E6-0x2E543 fd2_run_town_shop_menu；src src/ui_menu/chintro.c:182-194 fd2_run_town_shop_menu | 修改 | 原寫清單也交給賣出與給予的選單；那兩個選單沒有收到清單 |
| 各章賣什麼見各章文件的「商店」 | repo chapters/chapter_02.md | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位址 0x62390 不是獨立的商店表，也沒有 28×28 的商店表 | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 刪除 | 原在「商店資料」；是在反駁一個已經不存在的舊說法，欄位表已經說明商店清單在哪裡 |
| 第 0 筆的 31 個 byte 與逐欄拆解 | ghidra 0x6238D-0x623AB data_fd2_chapter_town_metadata_table | 刪除 | 原在「entry sample」，標為第 1 章，其實是第 2 章；外觀與熱鍵已在全表，商店清單在各章文件 |
| `data_fd2_chapter_town_picture_resource_table` 是選城鎮圖的表 | ghidra 0x2CAF3-0x2CAFE, 0x2CD46-0x2CD49 fd2_chapter_transition_menu；src src/field/chtrans.c:330-333 fd2_chapter_transition_menu | 刪除 | 原在「bCategory 語意」；0x526D7 是 `fd2_chapter_transition_menu` 區域陣列 `town_picture_resource` 的初值，說明由 `town_menu.md` 負責 |
| 第 22 章的筆全部是 0，沒有商店 | ghidra 0x625F9-0x62617 data_fd2_chapter_town_metadata_table；ghidra 0x4E4BF fd2_get_chapter_town_metadata_entry | 刪除 | 原在「商店資料」與「entry count 與存取」；第 22 章用第 20 筆，三家商店都有貨 |

## 比對 外觀與熱鍵

```toml
kind = "table"
basis = "table.h 的 struct chapter_town_metadata_entry；第 i 筆屬於 chapter_id i + 1，也就是第 i + 2 章（0x4E4BF）；停在的選項名稱依 ui_menu.h 的 enum town_menu_option；0x54 起每 10 個掃描碼依序是 Shift、Ctrl、Alt 加 F1～F10。第 21～23 筆全部是 0，不列"
heading = "各筆的外觀與熱鍵"
index = 'int(cells[0])'
indexes = '[k for k, s in enumerate(table("data_fd2_chapter_town_metadata_table")) if s.hotkey_scancode]'

[source]
symbol = "data_fd2_chapter_town_metadata_table"

[columns]
"筆" = 'i'
"章" = 'i + 2'
"`category`" = 'e.category'
"`hotkey_cursor`" = 'e.hotkey_cursor'
"停在" = '("酒店", "武器店", "出口", "道具店", "教會")[e.hotkey_cursor]'
"`hotkey_scancode`" = 'e.hotkey_scancode'
"熱鍵" = 'f"{("Shift", "Ctrl", "Alt")[(e.hotkey_scancode - 0x54) // 10]}+F{(e.hotkey_scancode - 0x54) % 10 + 1}"'
```

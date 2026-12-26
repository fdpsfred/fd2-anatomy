# data_fd2_chapter_town_metadata_table

`.object3 @ 0x6238D`，26 筆，每筆 31 bytes，共 806 bytes。前面緊接
`data_fd2_battle_character_growth_table`，後面緊接 `data_fd2_battle_spell_learning_table @ 0x626B3`，
都沒有填充。與檔案 offset 的換算見 [`_index.md`](_index.md)。

每筆是一章出戰前的城鎮：城鎮圖的外觀、神秘商店的隱藏熱鍵，以及三家商店的道具清單。型別是
`chapter_town_metadata_entry[26]`，struct 定義在 `src/include/table.h`，資料在 `src/table/chtab3.c`。

## 欄位

| offset | 大小 | 欄位 | 意義 |
|---|---|---|---|
| +0x00 | 1 | `category` | 城鎮圖的外觀編號（0～2），決定用哪一張城鎮圖，以及各設施在圖上的位置 |
| +0x01 | 1 | `hotkey_cursor` | 按隱藏熱鍵時，城鎮選單的游標必須停在的選項 |
| +0x02 | 1 | `hotkey_scancode` | 隱藏熱鍵的鍵盤掃描碼 |
| +0x03 | 12 | `weapon_shop_items` | 武器店的道具編號 |
| +0x0F | 8 | `item_shop_items` | 道具店的道具編號 |
| +0x17 | 8 | `mystery_shop_items` | 神秘商店的道具編號 |

商店清單沒放滿時，剩下的空位全部填 0xFF。外觀編號怎麼選圖與設施位置，見
[`town_menu.md`](../../program_info/town_menu.md)。

## 哪一筆屬於哪一章

`fd2_get_chapter_town_metadata_entry @ 0x4E4B9` 以 `chapter_id − 1` 為索引，不檢查範圍。`chapter_id`
從 0 起算，比章號小 1，所以**第 N 章用第 N − 2 筆**：第 0 筆是第 2 章，第 25 筆是第 27 章。

城鎮在該章出戰之前出現：打完一章時，結束處理先把 `chapter_id` 改成下一章，再進入
`fd2_chapter_transition_menu` 顯示城鎮。例如第 0 筆是打完第 1 章之後、第 2 章出戰之前的城鎮。
新遊戲直接從第 1 章開始，不經過城鎮，所以第 1 章沒有對應的筆。

有沒有城鎮由另一張表 [`data_fd2_chapter_no_town_flag_table`](chapter_no_town_flag.md) 決定，不看本表的
內容。第 23、24、25、28、29、30 章沒有城鎮：前三章在本表的第 21～23 筆全部是 0，不會用到（見 [cut_content/story.md 的 C078](../../cut_content/story.md#c078-第-2325-章空白的城鎮資料)）；後三章在本表
沒有對應的筆。

## 神秘商店的隱藏熱鍵

左右鍵只會在酒店、武器店、出口、道具店、教會之間循環，選不到神秘商店。游標停在 `hotkey_cursor` 指定的
選項時按下 `hotkey_scancode` 的組合鍵，游標就移到神秘商店；這時還沒有進店，要再按 Enter 或空白鍵。
判斷在 `fd2_chapter_transition_menu`（0x2CEDE）。

掃描碼與組合鍵的對應：

| 掃描碼 | 組合鍵 |
|---|---|
| 0x54～0x5D | Shift+F1～F10 |
| 0x5E～0x67 | Ctrl+F1～F10 |
| 0x68～0x71 | Alt+F1～F10 |

## 各筆的外觀與熱鍵

「停在」是按熱鍵時游標要停在的選項。沒有列出的第 21～23 筆全部是 0。

| 筆 | 章 | `category` | `hotkey_cursor` | 停在 | `hotkey_scancode` | 熱鍵 |
|---|---|---|---|---|---|---|
| 0 | 2 | 0 | 0 | 酒店 | 0x54 | Shift+F1 |
| 1 | 3 | 2 | 1 | 武器店 | 0x5F | Ctrl+F2 |
| 2 | 4 | 0 | 2 | 出口 | 0x6A | Alt+F3 |
| 3 | 5 | 0 | 3 | 道具店 | 0x57 | Shift+F4 |
| 4 | 6 | 2 | 4 | 教會 | 0x62 | Ctrl+F5 |
| 5 | 7 | 2 | 0 | 酒店 | 0x6D | Alt+F6 |
| 6 | 8 | 0 | 1 | 武器店 | 0x5A | Shift+F7 |
| 7 | 9 | 0 | 2 | 出口 | 0x65 | Ctrl+F8 |
| 8 | 10 | 2 | 3 | 道具店 | 0x70 | Alt+F9 |
| 9 | 11 | 2 | 4 | 教會 | 0x5D | Shift+F10 |
| 10 | 12 | 1 | 0 | 酒店 | 0x5E | Ctrl+F1 |
| 11 | 13 | 1 | 1 | 武器店 | 0x69 | Alt+F2 |
| 12 | 14 | 1 | 2 | 出口 | 0x56 | Shift+F3 |
| 13 | 15 | 1 | 3 | 道具店 | 0x61 | Ctrl+F4 |
| 14 | 16 | 1 | 4 | 教會 | 0x6C | Alt+F5 |
| 15 | 17 | 1 | 0 | 酒店 | 0x58 | Shift+F5 |
| 16 | 18 | 1 | 1 | 武器店 | 0x64 | Ctrl+F7 |
| 17 | 19 | 2 | 2 | 出口 | 0x6F | Alt+F8 |
| 18 | 20 | 1 | 3 | 道具店 | 0x5C | Shift+F9 |
| 19 | 21 | 1 | 4 | 教會 | 0x67 | Ctrl+F10 |
| 20 | 22 | 1 | 0 | 酒店 | 0x68 | Alt+F1 |
| 24 | 26 | 0 | 4 | 教會 | 0x58 | Shift+F5 |
| 25 | 27 | 0 | 0 | 酒店 | 0x63 | Ctrl+F6 |

## 商店清單的讀取

`fd2_load_chapter_shop_item_ids @ 0x2D392` 依城鎮選單的游標選清單：武器店最多 12 個、道具店最多 8 個，
其他選項一律讀神秘商店的清單，最多 8 個；讀到 0xFF 就停。結果只交給買道具的選單
`fd2_run_buy_item_menu`，賣出、裝備、給予道具都不看這份清單。

各章賣什麼，見各章 `chapters/chapter_NN.md` 的「商店」。

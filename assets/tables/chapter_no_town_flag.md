# data_fd2_chapter_no_town_flag_table

`.object2 @ 0x526B9`，30 筆，每筆 1 byte。與檔案 offset 的換算見 [`_index.md`](_index.md)。

這張表標示各章出戰前有沒有城鎮。Ghidra 的型別是 `byte[30]`；`src/table/chtab3.c` 的定義是
`const uint8 data_fd2_chapter_no_town_flag_table[30]`。

## 值的意義

以 `chapter_id`（從 0 起算，比章號小 1）為索引：0 表示這一章出戰前有城鎮，非 0 表示沒有。程式只判斷是不是
0，表中非 0 的值都是 1。

有沒有城鎮只看這張表。城鎮的外觀與商店清單在另一張表，見
[`chapter_town_metadata.md`](chapter_town_metadata.md)；它的 `category` 是城鎮圖的外觀編號，與有沒有城鎮無關。

## 全表

| `chapter_id` | 章 | 值 | 出戰前的城鎮 |
|---|---|---|---|
| 0 | 1 | 0 | 沒有（這個 0 沒有作用，見下） |
| 1～21 | 2～22 | 0 | 有 |
| 22～24 | 23～25 | 1 | 沒有 |
| 25～26 | 26～27 | 0 | 有 |
| 27～29 | 28～30 | 1 | 沒有 |

第 1 章的值雖然是 0，但不會有城鎮：新遊戲直接執行第 1 章的初始化，不經過
`fd2_chapter_transition_menu`；打完第 1 章時，結束處理先把 `chapter_id` 改成第 2 章，才進入這個函式。

## 讀取這張表的函式

| 函式 | 索引 | 值為 0 | 值非 0 |
|---|---|---|---|
| `fd2_chapter_transition_menu @ 0x2CAD7` | 目前的章 | 進入城鎮選單 | 先問「要記錄戰況嗎？」，選「是」就開存檔畫面，然後進入出戰編成畫面 |
| `fd2_save_current_state_to_slot @ 0x30012` | 目前的章 | 存檔後顯示「記錄儲存完畢！」 | 照樣存檔，但不顯示這句話 |
| `fd2_load_state_from_selected_slot @ 0x301F4`（酒店的讀取記錄） | 存檔中的章 | 讀取存檔 | 不讀取，顯示「本章不能由商店內讀取！」，再回到選擇存檔的畫面 |

酒店不能讀取的存檔，仍然可以從標題選單讀取：標題選單不看這張表，讀完存檔後直接進入
`fd2_chapter_transition_menu`。

城鎮選單與兩條路的完整流程見 [`town_menu.md`](../../program_info/town_menu.md)。

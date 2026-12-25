# assets/tables/chapter_no_town_flag.md

判斷者：agent
commit：41778919a

## L3-6 3:f812aae6a1ab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x526B9，30 筆，每筆 1 byte | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table | 保留 | |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x524B9-0x524D6 | 保留 | |
| 標示各章出戰前有沒有城鎮 | ghidra 0x2CBF2-0x2CBFE, 0x2CD04-0x2CD24 fd2_chapter_transition_menu；src src/field/chtrans.c:372-407 fd2_chapter_transition_menu | 修改 | 原文沒有先說這張表做什麼，補上 |
| Ghidra 型別 `byte[30]`，src/ 是 `const uint8 [30]`，定義在 chtab3.c | ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table | 修改 | 補上 src/ 的定義位置 |

## L10-14 4:1baae01d48c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 `chapter_id`（從 0 起算，比章號小 1）為索引 | ghidra 0x2CBF2-0x2CBF7 fd2_chapter_transition_menu；ghidra 0x25ED6 fd2_main_menu_dispatcher；ghidra 0x22F2C fd2_chapter_01_end | 保留 | |
| 0 是出戰前有城鎮，非 0 是沒有 | ghidra 0x2CBF7-0x2CBFE fd2_chapter_transition_menu | 修改 | 原寫「0 = story 章、非 0 = battle 章」；這張表只表示有沒有城鎮，每一章都有劇情與戰鬥，所以改用直接的說法 |
| 程式只判斷是不是 0，表中非 0 的值都是 1 | ghidra 0x2CBF7-0x2CBFE fd2_chapter_transition_menu；ghidra 0x3017C-0x30183 fd2_save_current_state_to_slot；ghidra 0x302BF-0x302C6 fd2_load_state_from_selected_slot；ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table | 修改 | 新增 |
| 有沒有城鎮只看這張表 | ghidra 0x2CBF2-0x2CBFE fd2_chapter_transition_menu | 保留 | |
| `category` 是城鎮圖的外觀編號，與有沒有城鎮無關；外觀與商店清單見 `chapter_town_metadata.md` | ghidra 0x2CD16-0x2CD29, 0x2CD46-0x2CD58 fd2_chapter_transition_menu；src src/include/table.h:353-360 chapter_town_metadata_entry | 修改 | 原欄名寫 `bCategory`，實際欄名是 `category` |

## L18-27 9:7d9f60db4669

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `chapter_id` 0～21、25～26 的值是 0，22～24、27～29 是 1 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；data FD2.EXE+0x524B9-0x524D6；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table | 保留 | |
| 第 2～22、26、27 章出戰前有城鎮；第 23～25、28～30 章沒有 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；ghidra 0x2CBF2-0x2CBFE fd2_chapter_transition_menu | 修改 | 原本把第 1 章也列為有城鎮的章 |
| 第 1 章沒有城鎮：新遊戲直接執行第 1 章的初始化，不經過 `fd2_chapter_transition_menu` | ghidra 0x25ED6-0x25F3A fd2_main_menu_dispatcher | 修改 | 新增；第 1 章的 0 沒有作用 |
| 打完第 1 章時，結束處理先改成第 2 章，才進入 `fd2_chapter_transition_menu` | ghidra 0x22F2C fd2_chapter_01_end；ghidra 0x25E1E-0x25E2A main；src src/life/main.c:151-157 main | 修改 | 新增；說明第 1 章的值為什麼不會被用到 |

## L31-38 7:f2469f7578c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀取這張表的只有三個函式 | ghidra 0x2CBF7 fd2_chapter_transition_menu；ghidra 0x3017C fd2_save_current_state_to_slot；ghidra 0x302BF fd2_load_state_from_selected_slot | 保留 | |
| `fd2_chapter_transition_menu`：以目前的章為索引，0 時進入城鎮選單 | ghidra 0x2CBF2-0x2CBFE, 0x2CD04-0x2CF6A fd2_chapter_transition_menu | 保留 | |
| 非 0 時先問「要記錄戰況嗎？」，選「是」就開存檔畫面，然後進入出戰編成畫面 | ghidra 0x2CC04-0x2CCFF fd2_chapter_transition_menu；data FDTXT.DAT[0]+0x1056；src src/field/chtrans.c:372-406 fd2_chapter_transition_menu | 修改 | 原寫「直接進出戰編成」；其實會先問要不要存檔 |
| `fd2_save_current_state_to_slot`：不論值是多少都會存檔，0 時才顯示「記錄儲存完畢！」 | ghidra 0x300AA-0x301D8 fd2_save_current_state_to_slot；data FDTXT.DAT[0]+0x1DC4 | 修改 | 原寫「判斷該章是否允許存讀檔」；存檔時這張表只決定要不要顯示存檔完成的訊息 |
| `fd2_load_state_from_selected_slot` 由酒店的讀取記錄呼叫，以存檔中的章為索引，0 時讀取 | ghidra 0x2FDA0-0x2FDA9 fd2_run_town_tavern_menu；ghidra 0x302AD-0x30347 fd2_load_state_from_selected_slot | 修改 | 原文沒有寫索引是存檔中的章，不是目前的章 |
| 非 0 時不讀取，顯示「本章不能由商店內讀取！」，再回到選擇存檔的畫面 | ghidra 0x302C8-0x302F4, 0x303FA-0x30424 fd2_load_state_from_selected_slot；data FDTXT.DAT[0]+0x142C | 修改 | 原文只說「判斷是否允許」，補上實際結果 |
| 標題選單不看這張表，讀完存檔後直接進入 `fd2_chapter_transition_menu` | ghidra 0x2602C-0x260E5 fd2_main_menu_dispatcher | 修改 | 新增；說明酒店不能讀取的存檔並沒有失效 |

## L40-40 1:b1b13fea894c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮選單與兩條路的完整流程見 `town_menu.md` | repo program_info/town_menu.md | 改成連結 | 原寫逐章分類與流程見 `chapters/_index.md`；那份文件沒有這個分類，流程的正本是 `town_menu.md` |

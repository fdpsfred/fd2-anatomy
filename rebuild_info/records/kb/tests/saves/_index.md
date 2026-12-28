# tests/saves/_index.md

判斷者：agent
commit：392888303

## L3-10 7:7095a388e42b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 是測試的起始存檔 | repo tools/wgd/town.py:95；repo tools/emu/emu.py；repo tools/fd2_diff/verify_battle_saves.py | 修改 | 原寫「整局差分與 playthrough 測試」；playthrough 的場景沒有用這些存檔，函式級模擬與計數工具則有用，所以改成不列舉 |
| 每個 `.sav` 是完整的 `FD2.SAV`，0x59CB bytes | run 自寫腳本以遊戲的加擾與檢查碼算法解開 38 個 `.sav`，大小都是 0x59CB，檢查碼都相符；src src/include/save.h:9-20 | 修改 | 原寫「所有檔案都是」；資料夾中還有 `.keys.txt`，格式說明改成連結 |
| 檔名用章號，`chapter_id` 比章號小 1 | run 自寫腳本，battle/ 30 個檔的戰場 `chapter_id` 都是檔名的章號減 1 | 保留 | |
| 兩個資料夾的內容，在標題選單分別由第 2、第 3 個選項載入 | src src/include/anim.h:399-401；src src/life/main.c:252-335 fd2_main_menu_dispatcher；run 自寫腳本，town/ 的 slot 合起來是第 2～30 章 | 修改 | 新增：原文沒有說兩種存檔在標題選單的載入方式不同 |

## L12-26 13:64a0337e5208

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用者實際遊玩留下的存檔 | commit b87093165 | 保留 | |
| 每檔 4 個 slot 各一章，章節 byte 在 slot 內 `+0xA00`，工具不從檔名推算 | repo tools/fd2_play/gen_battle_saves.py:114-126；repo tools/wgd/town.py:95；repo tools/wgd/townmenu.py:123；run 自寫腳本讀出每個 slot 的章節 | 保留 | |
| 第 1 章從新遊戲進入 | src src/life/main.c:233-249 fd2_main_menu_dispatcher | 保留 | |
| 8 個檔各 slot 的章號，`ch30.sav` 後三個 slot 與 `ch26-29.sav` 的相同 | run 自寫腳本讀 8 個檔，`ch30.sav` 的 slot 1～3 與 `ch26-29.sav` 的同號 slot 除檢查碼外逐 byte 相同 | 保留 | |

## L28-28 1:7c15478908c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 23～25、28～30 章沒有城鎮，先問存檔再進出戰編成；其餘進城鎮選單 | ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；run 自寫腳本由 `FD2.LE` 讀出 `data_fd2_chapter_no_town_flag_table`（0x526B9）的 30 bytes，非 0 的是第 23、24、25、28、29、30 章；src src/field/chtrans.c:372-405 fd2_chapter_transition_menu | 修改 | 原寫「劇情章」「戰鬥章」，改成有沒有城鎮，並列出是哪幾章 |

## L30-33 4:1410dd8cf1b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2～17 章戰鬥中的升級每級都不低於成長表的上界，原版到不了 | run 自寫腳本比對相鄰兩章同一角色同一形態的五項能力：到第 18 章的存檔為止，增加量全都等於或大於「升級數 × 上界」；ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message | 修改 | 原寫「有的由 2005 年流傳的修改版產生、有的由重建版產生」；年份與「由重建版產生」找不到證據，改寫成存檔數值能證明的事 |
| 第 18 章起的升級沒有超出原版的範圍 | run 同一支腳本：第 18 章的存檔之後，增加量全都不超過「升級數 ×（上界減 1）」 | 修改 | 同上 |
| 修改版的說明 | repo assets/tables/character_growth.md | 改成連結 | 原文自己描述修改版 |
| 不影響差分測試 | repo tools/fd2_diff/verify_battle_saves.py:120-145 | 保留 | |

## L37-40 4:dfcf3977469f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場第 1 回合的戰場存檔，由遊戲自己寫出 | run 自寫腳本，30 個檔的 `turn_counter` 都是 1；src src/ui_menu/menufld.c:273-343 fd2_field_menu_status_save_load_quit_dispatch；repo tools/fd2_play/gen_battle_saves.py:177-219 | 修改 | 原寫「第一次等待指令時存下」；實際上先移動游標、開選單才存檔，改成「還沒有行動時」 |
| `.keys.txt` 是實際送出的全部按鍵與它的格式 | repo tests/play/replay.c:104-120；repo tools/fd2_play/gen_battle_saves.py:216；run 自寫腳本，30 個檔每一行都符合 `KEY <2 位十六進位> <2 位十六進位>` | 保留 | |

## L50-51 2:0cf00d9fe696

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--only` 用章號，不給就是 30 章 | repo tools/fd2_play/gen_battle_saves.py:229-246；repo tools/fd2_diff/verify_battle_saves.py:153-163 | 保留 | |
| 兩支都用 `FD2RP.EXE`，產生時可加 `--build` | repo tools/fd2_play/run_play.py:40；repo tools/fd2_play/gen_battle_saves.py:235-236；repo tools/fd2_diff/verify_battle_saves.py:66-75 | 修改 | 新增：原文沒有說執行前要先有這個建置 |

## L42-48 7:ba20de098635

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 產生的指令、起點與輸出位置，不覆寫這裡的檔案 | run `python tools/fd2_play/gen_battle_saves.py --build`，exit 0，30/30 ok；repo tools/fd2_play/gen_battle_saves.py:52-59,163-219 | 修改 | 新增指令與輸出位置；原文只寫程式名稱 |
| 做法見工具的說明 | repo tools/fd2_play/_index.md | 改成連結 | 原文逐步描述選單操作 |
| 驗證的指令，30 章全部一致 | run `python tools/fd2_diff/verify_battle_saves.py --dir tests/saves/battle`，exit 0，30/30 ok，每章的狀態全域與堆積區塊都沒有差異 | 保留 | |
| 結果與畫面對照圖的位置，左邊重建版、右邊原版；`--dir` 換資料夾 | repo tools/fd2_diff/verify_battle_saves.py:49,114-117,143,155 | 修改 | 新增輸出位置、左右哪一邊與 `--dir`；原文只說會輸出對照圖 |

## L53-61 7:b678055c1dab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 少則差幾個 byte，多則近一千個，其餘內容相同 | run `python tools/fd2_play/gen_battle_saves.py --build` 後以自寫腳本與版控的 30 組檔案逐 byte 比對：24 章不同，差 4～967 bytes，全部落在下列兩處與檢查碼，另外 6 章與 30 份按鍵紀錄完全相同 | 修改 | 原寫只有第 26、29、30 章各有兩個值不同，那只對當時的建置成立 |
| 存檔固定寫出 0x8A3 bytes 的章節戰場設定 | ghidra 0x19FE9-0x19FF5 fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:305-307 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原寫「地形事件表段」；這一段是整份章節戰場設定（回合事件、踩格事件、撿拾、出場單位） |
| 多數章節載入的設定比較短，超出的部分不是載入寫入的 | run 自寫腳本由 `FDFIELD.DAT` 算出 30 章的大小，只有第 15、21、27 章剛好是 0x8A3，其餘是 937～2107 bytes；src src/rsrc/rsrc.c:59-66 fd2_load_dat_resource | 保留 | |
| 第 1 章索爾的座標與小圖編號加入隊伍時沒有填值，進戰場時才填 | ghidra 0x11337-0x1144C fd2_init_runtime_char_from_base_growth；src src/rsrc/rsrc.c:432-435 fd2_load_chapter_battle_data；run 比對重新產生的第 1 章存檔，隊伍名單只有 `+0x8A3`～`+0x8A5` 不同，戰場角色陣列中的索爾相同 | 修改 | 新增：原文沒有提到這一處 |
| 不影響差分 | repo tools/fd2_diff/verify_battle_saves.py | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 產生存檔時逐步的選單操作 | repo tools/fd2_play/gen_battle_saves.py:9-17,72-96,163-181；repo tools/fd2_play/_index.md | 刪除 | 索引不寫內部步驟，產生程式與它的說明已有這些內容 |
| 各章必帶角色表（第 17、19、21、22、26 章）與被拒絕後重跑的做法 | src src/ui_menu/promote.c:790-815 fd2_run_recruitment_or_branch_screen；repo program_info/util.md；repo tools/fd2_play/gen_battle_saves.py:89-93 | 刪除 | 表只列出工具要改起勾位置的章節，規則在 util.md，做法在產生程式 |
| 比對 14 個狀態全域與五個堆積區塊的明細 | repo tools/fd2_diff/verify_battle_saves.py:16-28 | 刪除 | 索引不寫測試內容，比對項目寫在驗證程式的開頭 |
| 30 章的單位數、RUNCHAR 與 TILEMAP 大小、狀態比對表 | run 自寫腳本由存檔與 `FDFIELD.DAT` 重算 30 章的單位數與兩種大小，與原表全部相同 | 刪除 | 數字正確，但都能由存檔與地圖直接算出，驗證程式的 `report.json` 也會寫出，不必在索引重列 |

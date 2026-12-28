# tools/dialog_speakers/judging.md

判斷者：agent
commit：11365b0c2

## L3-3 1:43c2c19552d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄的檔案與欄位見紀錄格式的「dialog_speakers/」一節 | repo rebuild_info/records/_index.md | 改成連結 | 原來只寫路徑，補上 Markdown 連結；正本確實列出三種檔案與每一欄 |
| 由讀過證據的人逐處決定，不可由腳本產生或整組套用 | repo rebuild_info/records/_index.md:453-473；repo tools/dialog_speakers/speakers.py:77-93,161-162 | 保留 | 點名拒絕空的或寫 script 的判斷者 |

## L7-10 3:bd9dffb89757

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| BY_CHAR_ID 以運算元查人，畫那筆紀錄的 form_id | ghidra 0x1617E-0x161C5 fd2_display_dialog_scene；ghidra 0x16268-0x162AA fd2_display_dialog_scene；src src/dialog/dialog.c:175-232 fd2_display_dialog_scene | 保留 | |
| 先找戰場單位中第一個活著的，都陣亡時取最後一個陣亡的；完全沒有才找名冊 | ghidra 0x12C71-0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x3453E fd2_check_char_is_dead；src src/battle/btl_turn.c:166-196 fd2_find_char_by_id_or_template | 修改 | 原寫「找戰場單位，再找隊伍名冊」，沒說同編號有好幾個或已陣亡時取哪一個；共用編號的單位要靠這一點判斷 |
| 0x27 直接當 DATO.DAT 編號，只有上方對話框有這個例外 | ghidra 0x161A2-0x161B8 fd2_display_dialog_scene；ghidra 0x1628C-0x162A2 fd2_display_dialog_scene；src src/dialog/dialog.c:187-194 fd2_display_dialog_scene | 修改 | 補上下方對話框沒有這個例外 |
| BY_SLOT 的運算元是戰場單位陣列的索引，當場讀 form_id，不檢查陣亡 | ghidra 0x163A1-0x163C3 fd2_display_dialog_scene；ghidra 0x1641D-0x1643F fd2_display_dialog_scene；src src/dialog/dialog.c:233-280 fd2_display_dialog_scene | 修改 | 補上不檢查是否陣亡 |

## L12-16 4:a29c4f1c3069

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次載入一章都重建陣列 | ghidra 0x109B7-0x10A0B fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:388-402 fd2_load_chapter_battle_data | 修改 | 原寫「戰場單位陣列的內容」，補上重建的時機與函式位址 |
| 前 party_slot_count 格依名冊順序放我方 | ghidra 0x10A5B-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:417-446 fd2_load_chapter_battle_data；run 以自寫腳本依此規則由名冊推算 tests/saves/battle/ 的 ch01～ch30 我方各格，30 份全部相符 | 保留 | |
| 第 4～13 章格 6 保留給鐵諾，不是他就空著，那名隊員放到下一格 | ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-428 fd2_load_chapter_battle_data；run 解 FDFIELD.DAT 各章的 party_slot_count，第 1～3 章是 4、5、6，第 4 章起至少 7 | 修改 | 原寫「第 14 章以前，格 6 保留給鐵諾」，看不出含不含第 14 章；比較的是 chapter_id 小於 0x0D，而第 1～3 章的我方沒有格 6。補上隊員往後移一格 |
| 空格整格填 0，只設陣亡旗標 | ghidra 0x10B06-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:426-427 fd2_load_chapter_battle_data | 修改 | 原寫填 0，漏了 flags 設為陣亡 |
| 出戰編成選上的人移到名冊中索爾之後，這些格隨玩家而不同 | ghidra 0x31A71-0x31A79 fd2_run_recruitment_or_branch_screen；ghidra 0x320FC-0x321C3 fd2_reorder_party_by_selection；src src/util/misc.c:269-303 fd2_reorder_party_by_selection；src src/field/chinit.c:156-159 fd2_chapter_01_init | 修改 | 原來只說會隨玩家而不同，補上原因與函式 |
| 之後依呼叫順序接上，群組 0 在載入時放，同群組依紀錄順序 | ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；ghidra 0x10BC7-0x10BF6 fd2_place_spawn_group_and_dump_tmp；ghidra 0x10C69-0x10C81 fd2_init_runtime_char_for_battle；ghidra 0x1100B fd2_init_runtime_char_for_battle；run 以自寫腳本比對 ch01～ch30 的戰場存檔，我方之後的格與 FDFIELD.DAT 群組 0 的紀錄順序全部相符 | 保留 | |
| 其他群組由 init、end、事件函式放，有的經過共用的演出函式 | ghidra 0x32A02 fd2_animate_party_addition_with_appear_effect；ghidra 0x35842 fd2_cinematic_place_spawn_group_with_white_flash；run 查 0x10B4E 的全部呼叫者，除載入外只有章節 init、end、事件函式與三個共用函式，而這三個也只由 init 與事件函式呼叫 | 修改 | 補上經過共用函式的情形，否則只搜尋直接呼叫會漏掉 |
| 單位陣亡後仍佔著它的格，form_id 不變 | ghidra 0x32993 fd2_mark_char_as_dead；ghidra 0x1DC61 fd2_play_death_animation_and_mark_dead；ghidra 0x1DD4C fd2_play_death_animation_and_mark_dead；run 查 0x53BEB 的全部寫入，只有載入章節、讀檔與放單位時加 1，沒有減少 | 修改 | 補上 form_id 不變 |
| 只有兩個處理函式改寫 form_id 與 char_id | ghidra 0x34AC8-0x34AEA fd2_chapter_event_handler_1e__ch9_laiten_defeat；ghidra 0x254BE-0x254D8 fd2_chapter_29_end；ghidra 0x35BBA-0x35BF1 fd2_kill_runtime_chars_from_index_to_end；src src/field/chevt1.c:1302-1309 fd2_chapter_event_handler_1e__ch9_laiten_defeat；src src/field/chend2.c:1065-1067 fd2_chapter_29_end；run 在 src/ 搜尋對 form_id 與 char_id 的賦值，其餘是放單位、加入名冊、轉職與結局專用的兩格陣列 | 修改 | 原寫「少數處理函式會直接改寫陣列（換人、清空、重用格）」，沒說是哪些；清空其實只設陣亡旗標，不影響頭像，換人與重用格就是這兩處 |

## L20-20 1:8204790e4211

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1～30 筆是同號的章，第 31 筆是結局，第 32、33 筆是序章 | ghidra 0x108AB-0x108C4 fd2_load_chapter_battle_data；src src/include/common.h:55-63；src src/field/chinit.c:56-160 fd2_chapter_01_init；src src/anim/aniend.c:766 fd2_play_final_chapter_30_ending | 修改 | 原來的標題是「每一章要做的事」，沒說筆號與章的對應，也漏了序章與結局 |

## L22-27 6:f5e3c411f279

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| evidence.py 的指令與輸出；第 31～33 筆沒有戰場存檔 | repo tools/dialog_speakers/evidence.py:64-76,97-114；run `python tools/dialog_speakers/evidence.py <筆號> --out <檔>` 對第 1～33 筆逐一執行，全部成功，第 31 筆印出沒有這一章的戰場存檔 | 修改 | 補上第 31～33 筆沒有存檔 |
| 每個 BY_SLOT 標記都要寫一列 | repo tools/dialog_speakers/speakers.py:165-184；repo rebuild_info/records/_index.md:453-473 | 修改 | 原來沒說要寫在哪裡 |
| 顯示頁面的程式：init、end、post、事件函式、對話掉落 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；src src/battle/btl_turn.c:1004-1013 fd2_process_battle_drop_entries；run 查 0x53A79 的全部讀取，用本章文字顯示的只有章節 init、end、post、事件函式、掉落處理與結局 | 修改 | 原寫「掉落物事件」，會與呼叫事件函式的掉落混在一起；改成直接以頁碼顯示對話的那一種，補上函式 |
| 戰場存檔是第 1 回合的狀態 | run 解密 tests/saves/battle/ 的 ch01～ch30，回合計數全部是 1 | 修改 | 補上，之後才放的群組不能用存檔核對 |
| 與對照表不同時寫一列，沒有的編號先加進對照表 | repo tools/dialog_speakers/speakers.py:142-143,165-184 | 修改 | 原寫「與名稱表不同」；程式與紀錄格式比的是 characters.tsv，不是遊戲的名稱表 |
| 確定與待確認的寫法 | repo tools/dialog_speakers/speakers.py:77-93 | 修改 | 補上原因寫在 note 欄 |
| 讀完整筆後在 entries.tsv 登記標記數量 | repo tools/dialog_speakers/speakers.py:148-163,174-184 | 修改 | 原來漏了這一步，沒登記點名不會通過 |
| speakers.py --entry 以 exit 0 結束，其他紀錄檔的格式問題也會列出 | repo tools/dialog_speakers/speakers.py:187-206；run `python tools/dialog_speakers/speakers.py --entry 14` 印出 25 個標記、0 個問題，exit 0，不加參數時 1450 個標記、0 個問題，exit 0 | 修改 | 原寫「沒有這一筆的問題」；加了 --entry 仍會因別筆的紀錄錯誤而 exit 1 |

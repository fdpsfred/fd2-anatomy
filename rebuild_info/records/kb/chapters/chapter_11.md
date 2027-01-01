# chapters/chapter_11.md

判斷者：agent
commit：ccd029bce

## L3-4 2:e396b6855eda

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 追趕約拿時迷路，遇上搶寶的獸人；珊是貝克威的舊識、穆勒的徒弟；結界失效 | data FDTXT.DAT[11]；src src/field/chinit.c:613-629 fd2_chapter_11_init | 修改 | 原文沒有寫一行人為什麼來到這裡，依第 0 頁補上 |
| 戰後珊加入並帶路 | data FDTXT.DAT[11]；src src/field/chend1.c:580-587 fd2_chapter_11_end | 保留 |  |

## L8-13 5:33a1aeddfce4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 珊過關後無條件加入，陣亡也會加入 | ghidra 0x237B9-0x237D0 fd2_chapter_11_end；src src/field/chend1.c:580-587 fd2_chapter_11_end | 修改 | 原只寫「End handler 加入」；結尾函式沒有任何判斷 |
| 加入時重新建立，戰鬥中的狀態不保留 | ghidra 0x237C1, 0x237C8 fd2_chapter_11_end；ghidra 0x11555-0x1155F fd2_save_runtime_char_to_template；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫；先寫回名單、再加入，寫回時名單裡還沒有珊 |
| 友軍時 15 級、拿巨鎚；加入時 16 級、拿槤枷 | data FDFIELD.DAT[31]+0x83-0x9C；ghidra 0x61EF1-0x61F08 data_fd2_battle_character_base_table | 修改 | 原文沒有寫 |
| 珊的數值 | repo assets/characters.md | 改成連結 | 原文沒有寫，連到正本 |

## L17-26 7:39adc48bd1d0

commit：8f9a49ba7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 31 筆，共 40 筆出場紀錄 | data FDFIELD.DAT[31]+0x02 | 保留 |  |
| 25 名敵人都是群組 0，載入戰場時放置，沒有援軍 | data FDFIELD.DAT[31]+0x03-0x32；data FDFIELD.DAT[31]+0x9D-0x326；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 修改 | 原說含「各回合援軍波次」；本章沒有回合事件，也沒有其他群組的敵人 |
| 群組 1 只有珊，由開場函式放置 | data FDFIELD.DAT[31]+0x83-0x9C；ghidra 0x333B3-0x333B5 fd2_chapter_11_init | 修改 | 原把珊和 25 名敵人合稱 26 個會生成的紀錄，沒有寫由誰放置 |
| 紀錄 26～39 的群組是 0xFF，單位是盜賊，不會出場 | data FDFIELD.DAT[31]+0x327-0x492；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；+0x15 是出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 5、3 的意義 | repo program_info/battle.md；ghidra 0x13B66-0x13BD7, 0x13C19-0x13D24 fd2_enemy_turn_action_dispatcher | 改成連結 | 原用 item_pickup、targeted_approach 兩個舊名稱；兩類都是移動後打得到對手才攻擊 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L28-42 11:7de277ad24e1

commit：8f9a49ba7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方兩列的群組、紀錄、等級、數量與 AI 類別 | data FDFIELD.DAT[31]+0x9D-0x326；run 自寫腳本逐筆解出 40 筆，與表相同 | 修改 | 數量與等級原本就對；補上群組與紀錄，單位改寫成名稱加單位編號 |
| 珊 15 級，AI 類別 3，指定的角色是 0x0D | data FDFIELD.DAT[31]+0x83-0x9C | 保留 |  |
| 單位編號的排列 | data FDFIELD.DAT[31]+0x01；ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原文沒有寫；我方 13 格，其餘依放置的順序接在後面 |
| 單位 6 保留給鐵諾；隊員不足時最後面的編號空著 | ghidra 0x10AE1-0x10B13 fd2_load_chapter_battle_data；src src/field/chend1.c:305-335 fd2_chapter_07_end | 修改 | 原文沒有寫；哈諾不在時鐵諾排到單位 5，單位 6 也空著；凱麗的加入有條件，名單可能少一人 |

## L46-61 15:192dac821276

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十二個寶物的位置、種類與內容 | data FDFIELD.DAT[30]；data FDFIELD.DAT[31]+0x53-0x76；data FDSHAP.DAT[21]；run 自寫腳本掃過 35×45 格，有寶物屬性的只有這十二格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 敵人出場時沒有掉落物 | data FDFIELD.DAT[31]+0x9D-0x326；run 自寫腳本逐筆解出，掉落種類都是 0xFF | 修改 | 原文沒有寫 |
| 敵人會搶寶物 0～7 | data FDFIELD.DAT[31]+0x9D-0x326；ghidra 0x13CBF-0x13D05 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；取自出場紀錄 +0x02 |

## L65-69 4:9a120a66cecb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 9 筆是第 11 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x624A4-0x624C2 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526BD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 11` | 修改 | 原列的是第 10 筆，也就是第 12 章的商店；熱鍵原寫 Ctrl+F1，草藥改成藥草 |

## L73-99 25:7a5dcc4efece

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | repo program_info/field.md；ghidra 0x51B41 data_fd2_chapter_post_action_handler_table | 改成連結 | 原在三處重複說明 |
| 珊陣亡不算戰敗 | ghidra 0x205BE；ghidra 0x51B41 data_fd2_chapter_post_action_handler_table | 修改 | 原文沒有寫；一般判定只看敵人與單位 0 |
| 每名敵人的目標寶物與離場格 | data FDFIELD.DAT[31]+0x9D-0x326；run 自寫腳本逐筆解出 +0x02、+0x12、+0x13，與表相同 | 修改 | 原只寫 AI 是 item_pickup |
| 搶到的寶物變成掉落物，由我方打倒就能拿回來 | ghidra 0x13CDD-0x13CF8 fd2_enemy_turn_action_dispatcher；ghidra 0x1B6ED-0x1B717 fd2_collect_pending_death_drops；ghidra 0x1AB95-0x1ABFD, 0x1AC7B-0x1ACCC fd2_process_battle_drop_entries | 修改 | 原文沒有寫 |
| 得手後走向離場格，到達就離場並算陣亡 | ghidra 0x13D20-0x13D8D fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫 |
| 得手後在相鄰格被攻擊仍會反擊，麻痺時除外 | ghidra 0x1F0DC-0x1F182 fd2_check_can_counter_attack；ghidra 0x28EA6-0x28EE0；ghidra 0x60411；data FDFIELD.DAT[31]+0x9D-0x326；src src/battle/battle.c:980-1012 fd2_check_can_counter_attack | 修改 | 原文沒有寫；能不能反擊只看麻痺、距離與武器的最短射程，不看 AI 類別，獸人的盜賊匕首最短射程是 1 |
| 目標已被拿走時改成找對手攻擊；寶物 8～11 沒有敵人去拿 | ghidra 0x13C42-0x13C4D fd2_enemy_turn_action_dispatcher；data FDFIELD.DAT[31]+0x9D-0x326 | 修改 | 原文沒有寫 |
| 珊打不到敵人時走向貝克威；貝克威陣亡後改成找敵人攻擊 | ghidra 0x13B66-0x13BD7 fd2_enemy_turn_action_dispatcher；ghidra 0x12C97-0x12CAC, 0x12CE1 fd2_find_char_by_id_or_template；data FDFIELD.DAT[31]+0x83-0x9C | 修改 | 原以攻略本的說法為主，沒有寫她會先攻擊，也沒有寫貝克威陣亡後的情形 |
| 寶物因珊打倒獸人而消失 | repo program_info/known_bugs.md；ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1B68F-0x1B692 fd2_collect_dead_char_drops；ghidra 0x1564C-0x15652 fd2_execute_ai_physical_attack；ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries | 改成連結 | 原文沒有寫；法術只收集對話，武器攻擊與反擊的接收者都不是我方 |
| 寶物因獸人死於中毒而消失；黑暗劍會下毒 | repo program_info/known_bugs.md；ghidra 0x624A8 data_fd2_chapter_town_metadata_table | 改成連結 | 原文沒有寫 |
| 珊用武器攻擊可能讓敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack | 改成連結 | 原文沒有寫 |
| 哈諾不在時的頭像；哈諾與鐵諾只少一人時貝克威站到畫面外，都不在時轉身的不是貝克威 | repo program_info/known_bugs.md；data FDTXT.DAT[11]；ghidra 0x12C77, 0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x10AE1-0x10AF4, 0x10B06-0x10B17 fd2_load_chapter_battle_data | 改成連結 | 原文沒有寫；第 0 頁有一句哈諾的台詞。第 6 號單位留空時出場的位置不跳過，所以貝克威站到前一個位置 |

## L105-111 6:cdd60f07ace7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x33367-0x333F4 fd2_chapter_11_init；ghidra 0x23790-0x237D4 fd2_chapter_11_end；ghidra 0x51D99 data_fd2_chapter_init_handler_table；ghidra 0x51E11 data_fd2_chapter_end_handler_table | 保留 |  |
| 兩個函式的尾段與別章共用 | ghidra 0x333EE-0x333F0 fd2_chapter_11_init；ghidra 0x3310C-0x3314A fd2_chapter_05_init；ghidra 0x237D0 fd2_chapter_11_end；ghidra 0x231F2 fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L115-124 10:2feeaca57eb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33367-0x333F4 fd2_chapter_11_init；ghidra 0x3310C-0x3314A fd2_chapter_05_init；src src/field/chinit.c:613-629 fd2_chapter_11_init | 修改 | 步驟與參數原本就對，補上每一步在做什麼 |
| 珊在 (17,5) 出場，不在畫面內 | data FDFIELD.DAT[32]+0x02-0x07；src src/ui_menu/cursor.c:308-336 fd2_pan_cursor_and_window；src src/include/gfx.h:43-44 | 修改 | 原文沒有寫；畫面是 13×8 格，這時看到 y 7～14 |
| 過場腳本 0x26、0x27 的動作 | ghidra 0x62870-0x62877；ghidra 0x62D80-0x62D99；ghidra 0x136BC-0x1398A fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 貝克威是單位 8，站在 (16,13)；少了哈諾或鐵諾時站在 (8,15)，不在畫面內 | data FDFIELD.DAT[32]+0xF2-0x13F；ghidra 0x10A77-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:422-448 | 修改 | 原文沒有寫；第 6 格留空時不會用掉一個出場位置，後面的人往前移一個位置 |
| 所有單位面向下方，游標移到索爾 | src src/battle/btl_init.c:410-423 fd2_clear_all_chars_facing；src src/ui_menu/cursor.c:281-286 fd2_pan_cursor_to_char | 保留 |  |

## L128-131 4:13a401e2c595

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾的步驟與順序 | ghidra 0x237B1-0x237D0 fd2_chapter_11_end；ghidra 0x231F2 fd2_chapter_04_end；src src/field/chend1.c:580-587 fd2_chapter_11_end | 保留 |  |

## L135-140 5:dea7619b517d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 11 筆，共 4 頁 | data FDTXT.DAT[11]+0x00-0x07 | 保留 |  |
| 每一頁由誰顯示 | ghidra 0x33395, 0x333E6 fd2_chapter_11_init；ghidra 0x3312B-0x33133 fd2_chapter_05_init；ghidra 0x237B9 fd2_chapter_11_end | 保留 |  |

## L144-144 1:4c24bec9fe63

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回合、踩格、調查與擊倒觸發的事件 | data FDFIELD.DAT[31]+0x03-0x82；data FDFIELD.DAT[31]+0x83-0x326 | 修改 | 原只寫回合事件是空的，補上其他三種 |

## L148-314 160:bd10ccc930e4

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_11.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_11.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x237C8 fd2_chapter_11_end；ghidra 0x333BD, 0x333EE fd2_chapter_11_init | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 16 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x33395 fd2_chapter_11_init | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 10"
file = "FDTXT.DAT"
entry = 11
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

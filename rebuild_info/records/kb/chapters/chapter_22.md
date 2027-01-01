# chapters/chapter_22.md

判斷者：agent
commit：305fd7513

## L3-4 2:a216c8dc1981

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 塔頂遇見風魔神，他自稱支配者的手下，要建立傳送點 | data FDTXT.DAT[22]；src src/field/chinit.c:934-944 fd2_chapter_22_init | 修改 | 原稱「與敵方支配者的部下決戰」，沒有寫是風魔神與他的目的 |
| 莎拉在戰鬥中加入，她剛逃出塔內的牢房 | data FDTXT.DAT[22]；ghidra 0x3526B-0x3528D fd2_chapter_event_handler_32__ch22_sara_recruit | 修改 | 原來劇情概要沒有寫 |
| 戰後用傳送法杖啟動魔法陣，前往敵人的根據地 | data FDTXT.DAT[22]；ghidra 0x244F3-0x24613 fd2_chapter_22_end | 保留 |  |

## L8-15 7:2e821543d4c6

commit：9496147b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 莎拉在第 5 回合我方行動前登場，同時加入 | data FDFIELD.DAT[64]+0x06-0x08；ghidra 0x3526B-0x3528D fd2_chapter_event_handler_32__ch22_sara_recruit；ghidra 0x1A78B-0x1A78D fd2_run_full_turn_cycle | 修改 | 原只寫「章中」，沒有寫回合 |
| 第 4 回合結束之前打倒全部敵人就不會登場，結尾也不補上 | ghidra 0x1A566-0x1A5B9 fd2_run_full_turn_cycle；ghidra 0x244B6-0x24613 fd2_chapter_22_end；repo program_info/known_bugs.md | 改成連結 | 原寫「在莎拉出場前消滅完敵人，莎拉不會加入」，沒有寫期限，也沒有說是原版的 bug |
| 登場位置、等級、裝備與道具 | data FDFIELD.DAT[64]+0x633-0x64C；data FDFIELD.DAT[65]+0x152-0x157；ghidra 0x10CB7-0x10D5A fd2_init_runtime_char_for_battle；ghidra 0x53AFA data_fd2_chapter_spawn_exact_position_flag | 修改 | 原文沒有寫；這一章的函式都不寫入 0x53AFA，所以指定的格子有單位時改放在最近的空格 |
| 戰場上的狀態會寫回隊伍名單 | ghidra 0x239AC fd2_chapter_14_end；src src/save/save.c:34-69 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；她在戰鬥中就進了名單，結尾寫回時找得到 |

## L19-31 9:0a5c336f8373

commit：9496147b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 64 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[64]+0x02；data FDFIELD.DAT[64]+0x83-0x79E | 修改 | 原稱「63 個會生成的 spawn 記錄」 |
| 群組 0 在載入時放置，共 50 名 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；data FDFIELD.DAT[64]+0x83-0x596 | 修改 | 原文沒有寫各群組的時機與人數 |
| 群組 1、3 由事件 0x31 在第 3、7 回合放置，各 6 名魔鬼 | ghidra 0x351F3-0x35202 fd2_chapter_event_handler_31__ch22_reinforcement；data FDFIELD.DAT[64]+0x03-0x0B；data FDFIELD.DAT[64]+0x597-0x632；data FDFIELD.DAT[64]+0x64D-0x6E8 | 保留 |  |
| 群組 2 由事件 0x32 放置，只有莎拉 | ghidra 0x3526B-0x3526D fd2_chapter_event_handler_32__ch22_sara_recruit；data FDFIELD.DAT[64]+0x633-0x64C | 保留 |  |
| 兩批魔鬼的位置 | data FDFIELD.DAT[65]+0x12E-0x151；data FDFIELD.DAT[65]+0x158-0x17B；ghidra 0x10CB7-0x10D5A fd2_init_runtime_char_for_battle；ghidra 0x53AFA data_fd2_chapter_spawn_exact_position_flag | 修改 | 原只稱「左下／右下角」，沒有寫座標；這一章的函式都不寫入 0x53AFA，所以指定的格子有單位時改放在最近的空格 |
| 紀錄 63～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[64]+0x6E9-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0、1、2 的意義 | repo program_info/battle.md | 改成連結 | 原寫成 default_attacker／aggressive_physical／defensive_kiter，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L33-60 24:f688cb04cc3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[64]+0x83-0x632；data FDFIELD.DAT[64]+0x64D-0x6E8；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 原把各群組合成一列，只寫總數，AI 欄只寫舊類別名稱 |
| 莎拉的群組、紀錄與等級 | data FDFIELD.DAT[64]+0x633-0x64C | 修改 | 原表漏了她 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[64]+0x01；ghidra 0x31D09-0x31D34 fd2_run_recruitment_or_branch_screen | 修改 | 原只寫 char[1]；第 3、5、7 回合的先後固定，所以編號也固定 |

## L64-88 23:c912f5c5c2f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個寶物的位置、種類與內容 | data FDFIELD.DAT[63]；data FDFIELD.DAT[64]+0x53-0x6A；data FDSHAP.DAT[43]；run 自寫腳本掃過 45×50 格，有寶物屬性的是這 8 格 | 修改 | 原稱走上去就拾取，沒有寫位置與種類；寶物要調查才拿得到 |
| 擊倒單位的掉落 | data FDFIELD.DAT[64]+0x83-0x6E8；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的與個數 |
| 風魔神掉落傳送法杖 | data FDFIELD.DAT[64]+0x99-0x9B；ghidra 0x52748；ghidra 0x352A9-0x352BC fd2_chapter_event_handler_33__ch22_teleport_staff_drop | 修改 | 原文沒有寫傳送法杖怎麼取得 |

## L92-99 6:c74c520612a9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 20 筆是第 22 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x625F9-0x62617 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526CE data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 22` | 修改 | 原稱這一章的資料是空的、沒有商店；那是第 21 筆，也就是第 23 章的資料 |
| 第 23～25 章沒有城鎮，第 26 章才有 | ghidra 0x526CF-0x526D2 data_fd2_chapter_no_town_flag_table；repo assets/tables/chapter_no_town_flag.md | 改成連結 | 原寫在「特殊機制」，稱由章別分類決定；實際看的是另一張有沒有城鎮的表 |

## L103-116 14:91f66452a3d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20A91-0x20AA4 fd2_chapter_22_27_28_post_action_shared | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次，也沒有寫勝利條件 |
| 隊伍到這一章一定超過 16 人 | src src/field/chinit.c:156-159；src src/field/chend1.c:110,241,270,404,550-551,585,641,671,767,852,922-923；src src/field/chend2.c:157,316-317；src src/field/chtrans.c:597-605 | 修改 | 原文沒有寫；不附條件加入的就有 20 人 |
| 沒有選希爾法就不能出戰，他排在單位 1 | ghidra 0x31C97-0x31CCA, 0x31D09-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 改成連結 | 原寫在「Post-action handler」 |
| 打倒風魔神的隊員得到法杖，道具欄全滿時選擇不丟就沒有了 | ghidra 0x352B3-0x352BC fd2_chapter_event_handler_33__ch22_teleport_staff_drop；ghidra 0x1ACCA-0x1ACD7, 0x1AA56-0x1AB8E fd2_process_battle_drop_entries | 修改 | 原文沒有寫 |
| 法杖的用法 | repo assets/tables/item_effect.md | 改成連結 | 原文沒有寫 |
| 第 7 回合敵方行動前還有敵人才有群組 3，掉落耐力藥水與鑽石 | ghidra 0x1A4F5-0x1A554 fd2_run_full_turn_cycle；data FDFIELD.DAT[64]+0x09-0x0B；data FDFIELD.DAT[64]+0x64D-0x6E8 | 修改 | 原文沒有寫 |
| MP 不足時使用傳送法杖 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；這一章是得到法杖的地方 |
| 敵人死於中毒時掉落、傳送法杖與第 3 頁都沒有 | repo program_info/known_bugs.md；data FDFIELD.DAT[64]+0x99-0x9B | 改成連結 | 原文沒有寫 |
| 黑暗法師可能站著不動 | repo program_info/known_bugs.md；data FDFIELD.DAT[64]+0x209-0x270 | 改成連結 | 原文沒有寫；四名黑暗法師都裝備魔法杖 (0x38)，也會攻擊法術 |
| 哈諾不在時頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[22] | 改成連結 | 原文沒有寫；哈諾在第 0 頁有一句台詞 |

## L122-128 6:5233dd116eab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x3367E-0x3369B fd2_chapter_22_init；ghidra 0x51DC5 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x244B6-0x24613 fd2_chapter_22_end；ghidra 0x51E3D data_fd2_chapter_end_handler_table | 保留 |  |
| 兩個函式最後跳進第 12、14 章的函式 | ghidra 0x3369B fd2_chapter_22_init；ghidra 0x33440-0x33466 fd2_chapter_12_init；ghidra 0x24613 fd2_chapter_22_end；ghidra 0x239AC-0x239BC fd2_chapter_14_end | 修改 | 原文沒有寫 |

## L132-136 5:eecab1ef153e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33688-0x3369B fd2_chapter_22_init；ghidra 0x33440-0x33466 fd2_chapter_12_init；src src/field/chinit.c:934-944 fd2_chapter_22_init | 保留 |  |
| 16 名隊員一開始都疊在 (22,32) | data FDFIELD.DAT[65]+0x1A6-0x205；src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |
| 過場腳本 0x43 的動作 | ghidra 0x630EF-0x63131；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger；run 自寫腳本逐段解碼，走完後 16 人各在不同的格子 | 修改 | 原只列編號 |

## L140-153 14:847606e48aa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 人物的位置、面向與視窗 | ghidra 0x244C5-0x24512 fd2_chapter_22_end；ghidra 0x52273-0x522A2；src src/field/chtrans.c:210-258 fd2_setup_chars_and_camera_for_intro | 修改 | 原把讀位置表寫成單獨的步驟，只列參數 |
| 三張表的位址與大小 | ghidra 0x52273 data_fd2_chapter_ch22_end_scene_char_pos_x_table；ghidra 0x52283 data_fd2_chapter_ch22_end_scene_char_pos_y_table；ghidra 0x52293 data_fd2_chapter_ch22_end_scene_char_facing_table | 修改 | 原稱 scene tables，沒有寫是哪三張 |
| 過場腳本 0x41、0x42 的動作與順序 | ghidra 0x6301D-0x630EE；src src/field/chtrans.c:50-190 fd2_cutscene_event_trigger；run 自寫腳本逐段解碼並算出每個人的終點 | 修改 | 原只列編號 |
| 魔法陣中央在 (22,19) | data FDFIELD.DAT[63]；run 自寫腳本列出塔頂的圖磚，0x5C～0x64 這九格排成以 (22,19) 為中心的 3×3 | 修改 | 原文沒有寫 |
| 第 4～6 頁與視窗的移動 | ghidra 0x2451A-0x245B3 fd2_chapter_22_end；data FDTXT.DAT[22] | 保留 |  |
| 光柱在魔法陣中央升起並變寬，之後畫面變白 | ghidra 0x245BB-0x245CE fd2_chapter_22_end；ghidra 0x24618-0x2474F fd2_cast_screen_wide_spell_with_fade；ghidra 0x165CE-0x165D6 fd2_play_dialog_open_animation；src src/ui_menu/cursor.c:308-341 fd2_pan_cursor_and_window | 修改 | 原稱「大範圍 spell visual」；第 6 頁最後說話的希爾法在 (22,18)，游標停在他身上，視窗上移 2 格後再加 3 格就是 (22,19) |
| 等待 500 毫秒、填滿螢幕、變黑、清除 | ghidra 0x245D6-0x24610 fd2_chapter_22_end | 保留 |  |
| 色盤第 0xFF 格是白色 | data FDOTHER.DAT[0]+0x2FD-0x2FF；src src/life/main.c:233-239；src src/gfx/palette.c:550-558 fd2_play_palette_fade_to_black；src src/gfx/palette.c:75-96 fd2_set_vga_palette_range | 修改 | 原稱沒有證據說明是什麼顏色；遊戲中用的色盤是 FDOTHER.DAT 第 0 筆，這一格是 (63,63,63)，變黑的第一步就照原色寫入 |
| 寫回隊伍名單、章節加 1 | ghidra 0x239AC-0x239B1 fd2_chapter_14_end | 保留 |  |

## L157-165 8:a62d4ddb87dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 22 筆，共 7 頁 | data FDTXT.DAT[22]+0x00-0x0D | 保留 |  |
| 開場與結尾顯示的頁 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x24531, 0x24562, 0x2459F fd2_chapter_22_end | 保留 |  |
| 第 1～3 頁由事件 0x31～0x33 顯示 | ghidra 0x35236-0x3525C fd2_chapter_event_handler_31__ch22_reinforcement；ghidra 0x35295 fd2_chapter_event_handler_32__ch22_sara_recruit；ghidra 0x34808 fd2_chapter_event_handler_15__ch6_dialog；ghidra 0x352DB fd2_chapter_event_handler_33__ch22_teleport_staff_drop | 修改 | 原表漏了這三頁，只在導言籠統帶過 |

## L169-178 8:a617d1b54b34

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合事件與一個擊倒事件，沒有踩格與調查的事件 | data FDFIELD.DAT[64]+0x03-0x82；run 自寫腳本解出 70 筆出場紀錄，只有紀錄 0 的掉落物是事件 | 修改 | 原漏了擊倒事件 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 等稱呼觸發時機 |
| 事件 0x31 的內容 | ghidra 0x351F3-0x3525C fd2_chapter_event_handler_31__ch22_reinforcement；ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 修改 | 原稱「三角魔鬼 spawn」，沒有寫群組、畫面的移動與第 1 頁 |
| 事件 0x32 的內容 | ghidra 0x3526B-0x35295 fd2_chapter_event_handler_32__ch22_sara_recruit | 保留 |  |
| 事件 0x33 的內容 | ghidra 0x352A9-0x352DD fd2_chapter_event_handler_33__ch22_teleport_staff_drop；ghidra 0x51C5D data_fd2_chapter_event_handler_table | 修改 | 原文沒有寫 |
| 風魔神倒下後，第 1、2 頁仍有他的台詞 | repo program_info/known_bugs.md；ghidra 0x351E9-0x35295；ghidra 0x12C89-0x12CB9 fd2_find_char_by_id_or_template；data FDTXT.DAT[22] | 改成連結 | 原文沒有寫；找說話者時，倒下的單位也會記下來，所以頭像仍是他。成因寫在正本 |

## L182-376 182:6728ad3938b8

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_22.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_22.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 27 章的好結局路徑有同樣的收尾，不是本章獨有 | ghidra 0x245D6-0x24610 fd2_chapter_22_end | 刪除 | 原在劇情概要與「特殊機制」；是第 27 章的內容，與本章無關 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節，包括第 27、28 章的單位 1 是悠妮 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33699 fd2_chapter_22_init；ghidra 0x24541, 0x2457E fd2_chapter_22_end | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x352DB fd2_chapter_event_handler_33__ch22_teleport_staff_drop | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 21"
file = "FDTXT.DAT"
entry = 22
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

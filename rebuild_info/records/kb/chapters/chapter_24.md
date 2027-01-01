# chapters/chapter_24.md

判斷者：agent
commit：1fb2e6861

## L3-4 2:50ceb9b93aed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 飛過大陸西北部、接近惡魔之山 | data FDTXT.DAT[24] | 保留 |  |
| 被大惡魔發現，之後惡魔與龍人族接連來襲 | data FDTXT.DAT[24]；data FDFIELD.DAT[70]+0x03-0x0E；data FDFIELD.DAT[70]+0x83-0x69A | 修改 | 原稱遭龍人族空中部隊攔截；開場攔截的是四隻大惡魔，第 2 回合是惡魔，第 4 回合起才有龍人戰士 |
| 擊退後飛行岩下降，越來越快 | data FDTXT.DAT[24] | 修改 | 原稱「失控降落火焰之谷」；這一章的對話與結尾只演到急速下降 |

## L8-8 1:2ca13abdf559

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有人加入 | src src/field/chinit.c:1054-1073 fd2_chapter_24_init；src src/field/chend2.c:644-682 fd2_chapter_24_end；src src/field/chevt2.c:335-349 fd2_chapter_event_handler_36__ch24_reinforcement | 保留 |  |

## L12-21 7:4247e30b04f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 70 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[70]+0x02；data FDFIELD.DAT[70]+0x83-0x79E | 修改 | 原稱「60 個會生成的 spawn 記錄」 |
| 四隊的位置 | data FDFIELD.DAT[71]+0x02-0x169；run 自寫腳本列出 60 筆的位置，都在這四格的兩格之內 | 修改 | 原只寫「四個角落」 |
| 群組 1 由開場函式放置 | ghidra 0x338FA-0x338FC fd2_chapter_24_init；data FDFIELD.DAT[70]+0x633-0x69A | 修改 | 原文沒有寫群組 1 是誰、什麼時候出場 |
| 群組 2、4、7、10 由事件 0x36 以回合數當群組編號放置 | ghidra 0x35367-0x3536D fd2_chapter_event_handler_36__ch24_reinforcement；data FDFIELD.DAT[70]+0x03-0x0E | 保留 |  |
| 紀錄 60～69 的單位與群組 0xFF，不會出場 | data FDFIELD.DAT[70]+0x69B-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組，單位是九名盜賊與一座光束砲座 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 0 的意義 | repo program_info/battle.md | 改成連結 | 原寫 default_attacker，不是現行的類別名稱 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L23-38 14:8dcc221b7240

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[70]+0x83-0x69A；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 各單位的等級與總數原本正確；原把各群組合成一列，看不出哪一批有誰 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[70]+0x01；ghidra 0x1100B | 修改 | 原文沒有寫 |

## L42-95 51:5803dcb70e0e

commit：d71262ecb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的寶物是 (20,22) 埋藏的風精之羽 | data FDFIELD.DAT[69]；data FDFIELD.DAT[70]+0x53-0x55；data FDSHAP.DAT[47]；run 自寫腳本掃過 41×37 格，有寶物屬性的只有這一格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 在飛行岩南端，地面隊員走得到的最後一列 | data FDFIELD.DAT[69]；data FDSHAP.DAT[47]；run 自寫腳本列出地面的格子，最南的一列是 y = 22 | 修改 | 原文沒有寫 |
| 沒有寶箱的圖，這一格與北邊的一格散著藍灰色的碎石 | data FDFIELD.DAT[69]；data FDSHAP.DAT[46]；run 自寫腳本畫出地圖這一帶：(20,22) 是圖磚 76，(20,21) 是圖磚 77，整張地圖各只用一次，旁邊的岩地是圖磚 43 | 修改 | 原文沒有寫 |
| 60 名敵人都有掉落物，內容與紀錄 | data FDFIELD.DAT[70]+0x83-0x69A；run 自寫腳本逐筆解出 +0x16 的掉落物，表由它列出 | 修改 | 原只列種類，沒有寫是誰掉的與個數 |

## L99-100 2:94e96e1c2260

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出戰前沒有城鎮與商店，只詢問要不要記錄戰況 | ghidra 0x526D0 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:372-407 | 修改 | 原稱「不走 intro 商店選單」 |
| 城鎮資料是空白的 | repo cut_content/story.md；ghidra 0x62637-0x62655 data_fd2_chapter_town_metadata_table | 改成連結 | 原文沒有寫 |

## L104-119 16:053b4de06f9b

commit：d71262ecb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x51B75 data_fd2_chapter_post_action_handler_table | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 在援軍到來之前全滅敵人就過關，援軍不出現 | ghidra 0x1A4F5-0x1A554 fd2_run_full_turn_cycle；ghidra 0x205C9-0x206C3 fd2_check_battle_end_condition；data FDFIELD.DAT[70]+0x03-0x0E | 修改 | 原文沒有寫；事件在檢查結束碼之後才觸發 |
| 1517 格中 79 格是地面，其餘的空中、岩壁與石柱等是地形類別 1 | data FDFIELD.DAT[69]；data FDSHAP.DAT[47]；run 自寫腳本統計：類別 0 有 79 格，類別 1 有 1438 格 | 修改 | 原文沒有寫 |
| 隊員中只有會飛的人與龍劍士能走進地形類別 1 | repo assets/tables/movement_cost.md；ghidra 0x61646-0x61889 | 改成連結 | 原文沒有寫 |
| 敵人全都會飛 | ghidra 0x1F183-0x1F1CB fd2_check_char_is_flying；ghidra 0x61BAD-0x61BAE, 0x61C75-0x61C76, 0x61C7F-0x61C80, 0x61C93-0x61C94, 0x61C9D-0x61C9E | 修改 | 原文沒有寫；五種單位的種族是龍人或魔族，或職業是龍騎士 |
| 地系法術打不到飛行單位 | repo assets/spells.md；src src/battle/battle.c:325-372 fd2_calc_magic_damage | 改成連結 | 原文沒有寫 |
| 大惡魔、惡魔與龍人法師的法術，紀錄 49 的轟雷術用不出來 | data FDFIELD.DAT[70]+0x640-0x643；data FDFIELD.DAT[70]+0x90-0x93；data FDFIELD.DAT[70]+0x4A0-0x4A3；data FDFIELD.DAT[70]+0x58A-0x58D；ghidra 0x619FD-0x61AC7；src src/battle/btl_aisc.c:299-311 fd2_ai_score_offensive_spell | 修改 | 原文沒有寫；MP 係數乘以等級是大惡魔 72、惡魔 50 或 55、龍人戰士 0，神雷術要 60，轟雷術要 30 |
| 森林圖 312×192，每個 tick 往下捲 1 列 | data FDOTHER.DAT[42]+0x00-0x03；ghidra 0x51A10 data_fd2_graphics_map_bg_scroll_row_count；src src/gfx/rndscene.c:1461-1473；ghidra 0x24D86-0x24DE3 fd2_scroll_map_bg_down_by_rows | 保留 |  |
| 捲動的做法 | repo program_info/gfx.md | 改成連結 | 原列出呼叫 fd2_scroll_map_bg_down_by_rows 的函式與底部繞回頂端的說明 |
| 結尾之後回來打這一章，背景飛快捲動 | repo program_info/known_bugs.md；ghidra 0x24D39 fd2_scroll_map_bg_down_by_rows；ghidra 0x24C82, 0x24CF3 fd2_chapter_24_end | 改成連結 | 原文沒有寫 |
| 敵人死於中毒時沒有掉落 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 龍人法師在三種評分相同時不行動 | repo program_info/known_bugs.md；data FDFIELD.DAT[70]+0x493-0x4AC | 改成連結 | 原文沒有寫；龍人法師會攻擊法術，裝備龍之杖 (0x3C) |
| 莎拉不在隊伍時，第 1、2 頁的頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[24] | 改成連結 | 原文沒有寫；其他說話的隊員都是無條件加入的 |

## L125-132 7:93f402bc68ff

commit：d71262ecb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x338C4-0x33969 fd2_chapter_24_init；ghidra 0x51DCD data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x24C1E-0x24D21 fd2_chapter_24_end；ghidra 0x51E45 data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式最後跳進第 7 章的開場函式顯示第 1 頁，再跳進第 5 章的開場函式移動游標 | ghidra 0x33965 fd2_chapter_24_init；ghidra 0x331EA-0x33214 fd2_chapter_07_init；ghidra 0x33140-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |
| 沒有過場走位 | src src/field/chinit.c:1054-1073 fd2_chapter_24_init；src src/field/chend2.c:644-682 fd2_chapter_24_end | 保留 |  |

## L136-142 7:8182bcf34bc8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個步驟的順序與參數 | ghidra 0x338CE-0x33965 fd2_chapter_24_init；ghidra 0x33204-0x3320C fd2_chapter_07_init；ghidra 0x33140-0x33142 fd2_chapter_05_init | 保留 |  |
| 沒有群組 0 的單位 | data FDFIELD.DAT[70]+0x83-0x79E；run 自寫腳本逐筆解出，群組只有 1、2、4、7、10 與 0xFF | 修改 | 原文沒有寫 |
| 巡視時四個方向各有一隻大惡魔 | data FDFIELD.DAT[71]+0x152-0x169；ghidra 0x338FC-0x33960 fd2_chapter_24_init | 修改 | 原只稱預先讓玩家看到援軍出現的地方；大惡魔在移動視窗之前就放好了 |
| 各頁的內容 | data FDTXT.DAT[24] | 修改 | 原文沒有寫 |

## L146-155 9:31fdb342a450

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩段加速的列數、次數與等待 | ghidra 0x24C5A-0x24C8C, 0x24CB5-0x24CFD fd2_chapter_24_end | 保留 |  |
| 參數不是 0 時只設定列數，重畫戰場時才捲動 | ghidra 0x24D2E-0x24D41 fd2_scroll_map_bg_down_by_rows；src src/gfx/rndscene.c:1461-1466 | 保留 |  |
| 亮度減少量由 0 到 59，最後清成全黑 | ghidra 0x24C2B, 0x24CC1-0x24CE5, 0x24CFF-0x24D0B fd2_chapter_24_end；src src/gfx/palette.c:75-96 fd2_set_vga_palette_range | 保留 |  |
| 寫回隊伍名單，進入第 25 章 | ghidra 0x24D13-0x24D18 fd2_chapter_24_end | 保留 |  |
| 各頁的內容 | data FDTXT.DAT[24] | 修改 | 原文沒有寫 |

## L159-166 7:1ca49ca2836e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 24 筆，共 4 頁 | data FDTXT.DAT[24]+0x00-0x07 | 保留 |  |
| 四頁各由誰顯示 | ghidra 0x338EA fd2_chapter_24_init；ghidra 0x33204 fd2_chapter_07_init；ghidra 0x24C44, 0x24CA5 fd2_chapter_24_end | 保留 |  |

## L170-175 5:ee67eb6e7d21

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 70 筆，只有四個回合事件 | data FDFIELD.DAT[70]+0x03-0x82；run 自寫腳本解出踩格 16 項全空，60 筆掉落物都是道具或金錢 | 修改 | 原沒有寫踩格、調查與擊倒事件都沒有 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 事件 0x36 的時機與內容 | data FDFIELD.DAT[70]+0x03-0x0E；ghidra 0x3535D-0x353CB fd2_chapter_event_handler_36__ch24_reinforcement；ghidra 0x51C69 data_fd2_chapter_event_handler_table | 修改 | 原稱第 4、7、10 回合「不生成單位」；每次都以當回合數放置群組，這三批分別有 12、16、20 名 |

## L179-300 115:92a2168d3206

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_24.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_24.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | src src/field/chinit.c:1054-1073 fd2_chapter_24_init | 刪除 | 兩節都只寫沒有，併入加入角色與函式兩節 |
| 「Init 四段鏡頭巡場」一項 | ghidra 0x33904-0x33960 fd2_chapter_24_init | 刪除 | 與開場函式的步驟重複 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 載入背景後也以參數 0 呼叫一次捲動 | repo program_info/rsrc.md | 刪除 | 正本是 rsrc.md，玩家看不出來 |
| 對話一節的導言 | ghidra 0x24C44 fd2_chapter_24_end | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 23"
file = "FDTXT.DAT"
entry = 24
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

# chapters/chapter_16.md

判斷者：agent
commit：9ae770b1e

## L3-4 2:2cf1dd8a8415

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 蜜蒂受友人之託來調查一些事情，並託塞可邦勒回報獸人的動向；到達時她正在交戰 | data FDTXT.DAT[16]；data FDFIELD.DAT[46]+0x57D-0x64C | 修改 | 原寫「隊伍在冰原與劍聖蜜蒂會合」「帶著八名部下」；依第 0 頁塞可邦勒的說明補上來歷，八名部下是士兵。對白沒有說她調查什麼，去確認獸人侵攻的是塞可邦勒 |
| 敵軍在艾斯島集結；加入就帶路，否則獨自先走 | data FDTXT.DAT[16]；src src/field/chend1.c:957-1007 fd2_chapter_16_end | 修改 | 原寫「達成三項嚴苛條件即可說服蜜蒂」「全 30 章中條件最複雜」；改寫成對白的內容，沒有依據的評語不寫 |

## L8-20 10:a6dd3dac6926

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 蜜蒂過關後加入，三項條件都要成立 | ghidra 0x23A9A-0x23ABB, 0x23B48-0x23B4A fd2_chapter_16_end；src src/field/chend1.c:957-1007 fd2_chapter_16_end | 保留 | |
| 第 18 回合結束之前過關，友軍與敵方行動也算 | ghidra 0x23A9A-0x23AA1 fd2_chapter_16_end；ghidra 0x1A5B9 | 修改 | 原寫「18 回合內擊敗全部敵人」；回合數大於 18 才失敗，而回合數在敵方行動結束後才加 1，補上邊界 |
| 士兵最多陣亡四名 | ghidra 0x23A66-0x23A90 fd2_chapter_16_end | 保留 | |
| 索爾的 HP 上限至少 320 | ghidra 0x23AAD-0x23ABB fd2_chapter_16_end | 保留 | |
| 加入時重新建立，1 級，帶斬鐵劍與潛行服，戰鬥中的狀態不保留 | ghidra 0x61F51-0x61F68 data_fd2_battle_character_base_table；ghidra 0x112A5-0x1144C fd2_init_runtime_char_from_base_growth；ghidra 0x23A95 fd2_chapter_16_end；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫；先寫回名單、再加入，寫回時名單裡還沒有蜜蒂 |
| 蜜蒂的數值 | repo assets/characters.md | 改成連結 | 原文沒有寫，連到正本 |
| 沒有加入時第 17 章另外登場，陣亡就戰敗 | src src/field/chinit.c:834-843 fd2_chapter_17_init；src src/field/chpost.c:244-258 fd2_chapter_17_post_action | 修改 | 原文沒有寫 |
| 第 23 章的羅德曼只有她不在隊伍中才可能加入 | src src/field/chend2.c:545-569 fd2_chapter_23_end | 修改 | 原文沒有寫 |

## L24-28 4:71259a072493

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 46 筆，共 60 筆，全部是群組 0，沒有援軍 | data FDFIELD.DAT[46]+0x02；data FDFIELD.DAT[46]+0x03-0x32；data FDFIELD.DAT[46]+0x83-0x69A；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 修改 | 原說含「各回合援軍波次」；60 筆的出場群組都是 0，回合事件是空的 |
| AI 類別 2、3、5 與 0x80 的意義 | repo program_info/battle.md；ghidra 0x13B46-0x13BD7, 0x13C19-0x13D24 fd2_enemy_turn_action_dispatcher；data FDFIELD.DAT[46]+0x83-0x69A | 改成連結 | 原用 aggressive_physical、targeted_approach、item_pickup 等舊名稱 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L30-54 21:7680de2873a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方與友軍各列的群組、紀錄、等級、數量與 AI 類別 | data FDFIELD.DAT[46]+0x83-0x69A；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 數量與等級原本就對；補上群組與紀錄，兩種 AI 類別混在一格的分開列，單位改寫成名稱加單位編號 |
| 單位編號的排列，蜜蒂 0x41、士兵 0x42～0x49 | ghidra 0x10AE1-0x10B3E fd2_load_chapter_battle_data；data FDFIELD.DAT[46]+0x01；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原寫 runtime slots chars[..]；我方 16 格，紀錄依序接在後面。第 14 章起沒有保留給鐵諾的空格（0x10AE1） |

## L58-82 23:18cca56177b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個寶物的位置、種類與內容 | data FDFIELD.DAT[45]；data FDFIELD.DAT[46]+0x53-0x67；data FDSHAP.DAT[31]；run 自寫腳本掃過 40×40 格，有寶物屬性的只有這七格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類，力量藥水是埋藏的 |
| 擊倒單位的掉落 | data FDFIELD.DAT[46]+0x83-0x69A；run 自寫腳本逐筆解出，掉落種類不是 0xFF 的只有這十一筆 | 修改 | 原只列種類；再生藥與藍寶石各有兩份，補上由誰掉落 |
| 蜜蒂的掉落是第 1 頁對話 | data FDFIELD.DAT[46]+0x593-0x595 | 修改 | 原表沒有列 |

## L86-90 4:cb868eadf43f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 14 筆是第 16 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x6253F-0x6255D data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526C2 data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 16` | 修改 | 原列的是第 15 筆，也就是第 17 章的商店；熱鍵原寫 Shift+F5，退麻藥改成退麻劑 |

## L94-110 17:524b652ac5b8

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵人全滅過關，索爾或蜜蒂陣亡戰敗 | repo program_info/field.md；ghidra 0x20854-0x20871 fd2_chapter_16_post_action；ghidra 0x51B55 data_fd2_chapter_post_action_handler_table | 改成連結 | 原在三處重複說明 |
| 51 名敵人中有 22 名是類別 3，他們與八名士兵指定的角色都是蜜蒂 | data FDFIELD.DAT[46]+0x83-0x69A；ghidra 0x13B46-0x13BD7 fd2_enemy_turn_action_dispatcher | 修改 | 原寫蜜蒂與士兵「自走協戰」；蜜蒂是類別 2，打不到敵人就不動；士兵與 22 名敵人是類別 3，參數都是 0x12，也就是蜜蒂 |
| 兩名影之忍者的目標寶物與離場格 | data FDFIELD.DAT[46]+0x667-0x69A；data FDFIELD.DAT[47]+0x15E-0x169 | 修改 | 原只寫 AI 是 item_pickup |
| 搶到的寶物變成掉落物，打倒他就能拿回；走到離場格就消失，離場等同陣亡 | ghidra 0x13CBF-0x13D24, 0x13D29-0x13D8D fd2_enemy_turn_action_dispatcher；ghidra 0x1AB95-0x1ABFD, 0x1AC7B-0x1ACCC fd2_process_battle_drop_entries；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫 |
| 目標被拿走時改成找對手攻擊 | ghidra 0x13C42-0x13C4D fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫 |
| 沒有加入時都說「耗時太久了」 | data FDTXT.DAT[16]；ghidra 0x23AA1, 0x23AAB, 0x23ABB-0x23ADC fd2_chapter_16_end | 修改 | 原文沒有寫；三項條件失敗都到同一段程式，顯示第 2 頁 |
| 解毒劑用不到 | repo cut_content/items.md；data FDFIELD.DAT[46]+0x57D-0x666 | 改成連結 | 原文沒有寫 |
| 友軍打倒敵人、敵人死於中毒時掉落消失，影之忍者搶到的寶物也一樣 | repo program_info/known_bugs.md；ghidra 0x1564C-0x15652 fd2_execute_ai_physical_attack；ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；ghidra 0x13CE2-0x13CEC fd2_enemy_turn_action_dispatcher | 改成連結 | 原文沒有寫；本章有九名友軍，十名敵人帶著道具或金錢。搶到的寶物記在同一個掉落欄位 |
| 友軍用武器攻擊可能讓敵人升級 | repo program_info/known_bugs.md；ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack | 改成連結 | 原文沒有寫 |
| 凱麗不在時第 4 頁的頭像 | repo program_info/known_bugs.md；data FDTXT.DAT[16]；ghidra 0x23B40 fd2_chapter_16_end | 改成連結 | 原文沒有寫；第 4 頁有一句凱麗的台詞 |
| 最後一個單位打倒最後一名敵人之後，蜜蒂可能在友軍階段死於中毒，過關變成戰敗 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20854-0x20871 fd2_chapter_16_post_action；data FDFIELD.DAT[46]+0x3C3-0x548 | 改成連結 | 原文沒有寫，補上。敵方有會下毒的單位；依 asm 與出場資料，沒有實跑 |

## L116-121 5:b8d08fe0e9e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x335A0-0x335A5 fd2_chapter_16_init；ghidra 0x23A0A-0x23B5E fd2_chapter_16_end；ghidra 0x51DAD data_fd2_chapter_init_handler_table；ghidra 0x51E25 data_fd2_chapter_end_handler_table | 保留 | |
| 開場函式跳進第 13 章的開場函式 | ghidra 0x335A5 fd2_chapter_16_init；ghidra 0x33470-0x3347A fd2_chapter_13_init | 修改 | 原只寫 stub-tier |

## L125-127 3:fd798fc31f56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的三個步驟 | ghidra 0x33475-0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；src src/field/chinit.c:802-808 fd2_chapter_16_init | 保留 | |

## L131-141 11:a0023ae5ae84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位 0～0xF 面向下方，位置取自兩張表，索爾在 (28,28) | ghidra 0x23A1F-0x23A5E fd2_chapter_16_end；ghidra 0x52183-0x52192 data_fd2_chapter_ch16_end_scene_char_pos_x_table；ghidra 0x52193-0x521A2 data_fd2_chapter_ch16_end_scene_char_pos_y_table | 修改 | 表的位址與大小原本就對，補上朝向與索爾的位置 |
| 蜜蒂在 (28,30) 面向上方，視窗與游標在 (22,25)，畫面變暗再恢復 | ghidra 0x23A42-0x23A5E fd2_chapter_16_end；ghidra 0x233E0-0x234B1 fd2_setup_chars_and_camera_for_intro；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原只列出呼叫的參數 |
| 數陣亡的士兵、寫回名單、依序檢查三項 | ghidra 0x23A66-0x23ABB fd2_chapter_16_end | 保留 | |
| 成立時第 4 頁與加入；不成立時第 2 頁、腳本 0x31、第 3 頁 | ghidra 0x23ABD-0x23B4A fd2_chapter_16_end | 保留 | |
| 腳本 0x31 讓蜜蒂往下走 5 格，離開畫面 | ghidra 0x6289C；ghidra 0x62F07-0x62F0B；src src/field/chtrans.c:50-60 fd2_cutscene_event_trigger | 修改 | 原只列編號；從 y 30 走到 35，畫面是 13×8 格，這時看到 y 25～32 |
| 章節加 1 | ghidra 0x23B52 fd2_chapter_16_end | 保留 | |

## L145-152 7:11dc57d95f65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 16 筆，共 5 頁 | data FDTXT.DAT[16]+0x00-0x09 | 保留 | |
| 第 0 頁由開場函式顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x3320C fd2_chapter_07_init | 保留 | |
| 第 1 頁在蜜蒂被攻擊或法術打倒時顯示，中毒時不顯示 | data FDFIELD.DAT[46]+0x593-0x595；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1562F fd2_execute_ai_physical_attack；ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原表缺這一頁，只在對話的導言說是戰死時的台詞；中毒致死不收集掉落 |
| 第 2、3、4 頁由結尾函式顯示 | ghidra 0x23ADC, 0x23B17, 0x23B40 fd2_chapter_16_end | 保留 | |

## L156-156 1:e9e485a2fd6b

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回合、踩格、調查與擊倒觸發的事件 | data FDFIELD.DAT[46]+0x03-0x82；data FDFIELD.DAT[46]+0x83-0x69A | 修改 | 原只寫回合事件是空的，補上其他三種 |

## L160-365 197:ae35b2eecef9

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_16.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_16.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 特殊機制中的蜜蒂招募條件 | ghidra 0x23A9A-0x23ABB fd2_chapter_16_end | 刪除 | 與「加入角色」重複 |
| 全 30 章中最複雜的招募 | src src/field/chend1.c:957-1007 fd2_chapter_16_end | 刪除 | 評語，沒有依據 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23AF0, 0x23B4A fd2_chapter_16_end | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 16 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x23ADC, 0x23B17, 0x23B40 fd2_chapter_16_end | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 15"
file = "FDTXT.DAT"
entry = 16
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

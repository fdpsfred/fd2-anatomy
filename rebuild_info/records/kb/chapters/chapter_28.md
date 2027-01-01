# chapters/chapter_28.md

判斷者：agent
commit：8fa9f9fec

## L3-4 2:04c39c759900

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由轉送站進入黃金城，悠妮擔心最終兵器「黑暗之焰」被啟動 | data FDTXT.DAT[28] | 修改 | 原稱「黃金城（第一空中要塞）」，本章對話沒有這個稱呼；「黑暗之焰」依第 0 頁補上 |
| 遭到機甲防衛隊圍攻，戰後由悠妮帶路前往核心區域奪回中樞系統 | data FDTXT.DAT[28]；src src/field/chend2.c:1017-1023 fd2_chapter_28_end | 修改 | 原把帶路與奪回寫成本章戰鬥的內容；第 7 頁是戰後的打算 |

## L8-8 1:2ca13abdf559

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有角色加入 | ghidra 0x33C9D-0x33DB5 fd2_chapter_28_init；ghidra 0x25464-0x25487 fd2_chapter_28_end；data FDFIELD.DAT[82]+0x83-0x69A | 保留 |  |

## L12-22 8:05b385c5b55c

commit：803f4e096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 82 筆，共 60 筆，全部是敵方，沒有群組 0 | data FDFIELD.DAT[82]+0x02；data FDFIELD.DAT[82]+0x83-0x69A；run 自寫腳本逐筆解出 60 筆 | 修改 | 原只寫 44 個會生成，沒有分群組 |
| 援軍沒有固定的回合，達成條件才會來 | data FDFIELD.DAT[82]+0x03-0x0B；ghidra 0x359A5-0x359C3 fd2_chapter_event_handler_41__ch28_arm_turn_event | 修改 | 不寫成玩家做的事：事件 0x41 不檢查陣營，敵人踩到也算 |
| 群組 6、7 由開場函式放置，共 14 名 | ghidra 0x33D8F-0x33DA3 fd2_chapter_28_init；data FDFIELD.DAT[82]+0x83-0x152；data FDFIELD.DAT[82]+0x45F-0x4FA | 修改 | 原文沒有寫各群組的人數 |
| 群組 1、2 與 3～5 由事件 0x42、0x44、0x46 放置，人數 6、6、18 | ghidra 0x359F9-0x359FF fd2_chapter_event_handler_42__ch28_spawn_cutscene；ghidra 0x35A79-0x35A7F fd2_chapter_event_handler_44__ch28_spawn_cutscene；ghidra 0x35B44-0x35B66 fd2_chapter_event_handler_46__ch28_spawn_cutscene；data FDFIELD.DAT[82]+0x153-0x45E | 修改 | 原只稱「各回合援軍波次」 |
| 紀錄 44～59 是不會出場的盜賊，本章沒有函式放群組 0xFF | data FDFIELD.DAT[82]+0x4FB-0x69A；ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp | 修改 | 原寫「16 筆 race_id 0xFF 保留記錄」；0xFF 是出場群組，單位是盜賊 |
| AI 類別 0、2、3 與 0x80 的意義；類別 3 跟隨的是機甲隊長 | repo program_info/battle.md；src src/battle/btl_ai.c:653-725 fd2_enemy_turn_action_dispatcher；ghidra 0x158D1-0x158DC fd2_score_item_candidate；data FDFIELD.DAT[82]+0xC8-0xC9 | 改成連結 | 原寫成 aggressive_physical、targeted_approach 等舊名稱 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L24-52 26:571172ca7194

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[82]+0x83-0x4FA；run 自寫腳本逐筆解出，與表相同 | 修改 | 0x70 機甲突擊兵與 0x72 機甲射手原來互換；「光束炮座」改成「光束砲座」；原沒有分群組 |
| 光束砲座的移動力是 0 | ghidra 0x61CBB-0x61CC4 | 修改 | 原文沒有寫 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/battle/btl_init.c:119-257 fd2_init_runtime_char_for_battle；data FDFIELD.DAT[82]+0x01；ghidra 0x33D8F-0x33DA3 fd2_chapter_28_init | 修改 | 原只寫 chars[1] 是悠妮。單位依放置的順序接在後面，三波援軍的先後由事件狀態固定 |

## L56-74 16:5c84e46b4580

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個寶箱的位置與內容 | data FDFIELD.DAT[81]；data FDFIELD.DAT[82]+0x53-0x6A；data FDSHAP.DAT[55]；run 自寫腳本掃過 48×26 格，有寶物屬性的是這 8 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 衝擊手臂的寶箱步行到不了，會飛的可以 | data FDFIELD.DAT[81]；data FDSHAP.DAT[55]；ghidra 0x61646 data_fd2_battle_movement_cost_table；run 自寫腳本從起點走地形類別 0 的格子到不了 (40,9)，可走類別 1 時到得了 | 修改 | 原文沒有寫 |
| 敵人沒有道具或金錢，有反應的是三個單位 | data FDFIELD.DAT[82]+0x99-0x9B；data FDFIELD.DAT[82]+0xB3-0xB5；data FDFIELD.DAT[82]+0x169-0x16B；run 自寫腳本逐筆解出掉落物，其餘都是 0xFF | 修改 | 原文沒有寫 |

## L78-78 1:dac410489eee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮與商店，只問存檔並選擇隊員 | ghidra 0x526D4 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:370-409 fd2_chapter_transition_menu；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 28` | 修改 | 原稱「battle 章，不走 intro 商店選單」 |

## L82-97 16:31b5b46ec54d

commit：803f4e096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20A91-0x20AA4 fd2_chapter_22_27_28_post_action_shared | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 打倒兩名機甲隊長就過關 | ghidra 0x35B7A-0x35BB6 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；ghidra 0x35BC5-0x35BEB fd2_kill_runtime_chars_from_index_to_end；ghidra 0x1197B fd2_game_main_loop；ghidra 0x1D96C fd2_enemy_turn_phase_team0 | 修改 | 舊文件完全沒有提到 |
| 索爾之外要選滿 19 人（前面各章 15 人），悠妮必須出場並排在單位 1 | ghidra 0x2CCD6-0x2CCE7 fd2_chapter_transition_menu；ghidra 0x318BE, 0x318D7-0x318E0, 0x31A5D-0x31A6C, 0x31C70-0x31CCA, 0x31CEF-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原只寫 chars[1] 是悠妮（編成畫面固定） |
| 修理套件的恢復量 450～499 | ghidra 0x60BE4-0x60BEA；ghidra 0x1C947-0x1C98D | 修改 | 舊文件沒有寫。基礎值 500 的 90%，加上 0～9.9% 的亂數，不超過 HP 上限 |
| 機甲守衛的修理套件與使用條件 | data FDFIELD.DAT[82]+0xB7-0xEA；data FDFIELD.DAT[83]+0x0E-0x19；ghidra 0x60BE4-0x60BEA；ghidra 0x1589F-0x15927 fd2_score_item_candidate；src src/battle/btl_aisc.c:407-505 fd2_ai_score_item_use；ghidra 0x14EF0 fd2_attack_action_dispatch | 修改 | 舊文件沒有寫。隊長有 0x80 旗標，分數乘以 3：剩一半以下得 9 分，超過使用的門檻 6 分；其他敵人剩三分之一以下得 8 分、一半以下得 3 分 |
| 敵方行動時才達成條件，援軍就不來 | repo program_info/known_bugs.md；ghidra 0x1A554 fd2_run_full_turn_cycle；ghidra 0x359B5-0x359BB fd2_chapter_event_handler_41__ch28_arm_turn_event；ghidra 0x35A3E-0x35A44 fd2_chapter_event_handler_43__ch28_arm_turn_event | 改成連結 | 舊文件沒有寫 |
| 機甲隊長與機甲突擊兵死於中毒的後果 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；ghidra 0x1B6ED fd2_collect_pending_death_drops | 改成連結 | 舊文件沒有寫 |
| 最後一個能行動的單位踩到的事件會遺失 | repo program_info/known_bugs.md；ghidra 0x11985-0x1199C fd2_game_main_loop；ghidra 0x1D8F8 fd2_enemy_turn_phase_team0 | 改成連結 | 舊文件沒有寫 |
| 機甲隊長、機甲守衛、光束砲座、機甲兵的 DP 是 609、548、540、518 | ghidra 0x61CA7-0x61CE2；ghidra 0x612D9-0x61306；src src/battle/btl_init.c:183 fd2_init_runtime_char_for_battle；data FDFIELD.DAT[82]+0x83-0x152 | 修改 | 舊文件沒有寫。DP 是等級乘以每級係數，加上防具的 DP |
| 光束砲座的兩項 bug | repo program_info/known_bugs.md；ghidra 0x15941-0x15946 fd2_score_item_candidate | 改成連結 | 舊文件沒有寫 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md | 改成連結 | 舊文件沒有寫 |

## L103-109 6:152d95d1d5c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x33C9D-0x33DB9 fd2_chapter_28_init | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x25464-0x2548B fd2_chapter_28_end | 保留 |  |
| 兩個函式最後跳進別章的函式 | ghidra 0x33DB5 fd2_chapter_28_init；ghidra 0x33594 fd2_chapter_15_init；ghidra 0x25487 fd2_chapter_28_end；ghidra 0x231DF fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L113-121 9:9d615da2e408

commit：803f4e096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33CA8-0x33DB5 fd2_chapter_28_init；src src/field/chinit.c:1262-1297 fd2_chapter_28_init | 保留 |  |
| 標記陣亡不改變 HP，出戰的 20 人都會出現 | ghidra 0x33CAD-0x33CBE, 0x33CEA-0x33D11 fd2_chapter_28_init；ghidra 0x25098-0x250C8 fd2_restore_all_chars_full_hp_mp；ghidra 0x31A68-0x31A6C fd2_run_recruitment_or_branch_screen | 修改 | 原寫「HP=0 者不上場」；第 27 章結尾已經補滿 HP，編成畫面又一定要選滿，所以不會有 HP 是 0 的 |
| 光柱之後畫面全白 | src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade | 修改 | 原只列函式與參數 |
| 腳本 0x55 播三次，除悠妮外每人依各自排定的順序轉向左、上、右各一次，每次停 8 個 tick | ghidra 0x33D3B-0x33D51 fd2_chapter_28_init；ghidra 0x63225-0x6329D；src src/field/chtrans.c:50-173 fd2_cutscene_event_trigger | 修改 | 原稱「3 個並行 group」「多支隊伍同時出場」；三次是依序播放，內容是原地轉身，沒有走動 |
| 放置群組 6、7 的視窗位置 | ghidra 0x33D8F-0x33DA3 fd2_chapter_28_init；ghidra 0x3582C-0x35893 fd2_cinematic_place_spawn_group_with_white_flash | 保留 |  |

## L125-127 3:01f3061fbb92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾的步驟 | ghidra 0x2546E-0x25487 fd2_chapter_28_end；ghidra 0x231DF-0x231F8 fd2_chapter_04_end；src src/field/chend2.c:1017-1023 fd2_chapter_28_end | 保留 |  |

## L131-143 11:56dc1528cbe9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 28 筆，共 8 頁 | data FDTXT.DAT[28]+0x00-0x0F | 保留 |  |
| 第 0 頁與第 7 頁的來源 | ghidra 0x33D75 fd2_chapter_28_init；ghidra 0x25485 fd2_chapter_28_end | 保留 |  |
| 第 2～6 頁的來源 | ghidra 0x35B97 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；ghidra 0x359E9, 0x35A1E fd2_chapter_event_handler_42__ch28_spawn_cutscene；ghidra 0x35A69, 0x35A9E fd2_chapter_event_handler_44__ch28_spawn_cutscene；ghidra 0x35B34, 0x35B66 fd2_chapter_event_handler_46__ch28_spawn_cutscene | 修改 | 原表漏了這五頁，導言籠統稱由回合或踩格事件引用；第 2 頁其實由擊倒事件顯示 |
| 第 1 頁沒有顯示 | repo cut_content/story.md；data FDFIELD.DAT[82]+0x83-0x69A；ghidra 0x33D75 fd2_chapter_28_init | 改成連結 | 原稱由戰場事件引用；沒有函式傳入頁碼 1，也沒有掉落物指到它 |

## L147-162 14:245d4543bc9d

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合事件、兩個踩格事件、兩種擊倒事件，沒有調查事件 | data FDFIELD.DAT[82]+0x03-0x82；data FDFIELD.DAT[82]+0x99-0x9B；data FDFIELD.DAT[82]+0x169-0x16B；run 自寫腳本解出全部觸發項目 | 修改 | 原只列三個回合事件 |
| 觸發的方式，以及回合數 0xFF 由其他事件改寫 | repo program_info/field.md | 改成連結 | 原寫 0xFF「不會等於回合計數」；第 255 回合會相等，正本已說明 |
| 事件 0x41 的格子、只有一次、排在這一回合、不檢查陣營 | ghidra 0x359A5-0x359C3 fd2_chapter_event_handler_41__ch28_arm_turn_event；data FDFIELD.DAT[81]；data FDFIELD.DAT[82]+0x33-0x34 | 修改 | 原寫排到「下一回合」 |
| 事件 0x42 的內容 | ghidra 0x359D2-0x35A2E fd2_chapter_event_handler_42__ch28_spawn_cutscene | 修改 | 原只寫「待 tile-step 啟動」 |
| 事件 0x43 由紀錄 8 倒下觸發，排定事件 0x44 | ghidra 0x35A39-0x35A44 fd2_chapter_event_handler_43__ch28_arm_turn_event；data FDFIELD.DAT[82]+0x169-0x16B | 修改 | 原稱事件 0x44 也由踩格啟動 |
| 事件 0x44 的內容 | ghidra 0x35A52-0x35AB7 fd2_chapter_event_handler_44__ch28_spawn_cutscene | 修改 | 原只寫「待 tile-step 啟動」 |
| 事件 0x45 的格子與條件 | ghidra 0x35AC2-0x35B00 fd2_chapter_event_handler_45__ch28_arm_turn_event；data FDFIELD.DAT[81]；data FDFIELD.DAT[82]+0x35-0x36 | 修改 | 原文沒有寫 |
| 事件 0x46 的內容 | ghidra 0x35B0F-0x35B66 fd2_chapter_event_handler_46__ch28_spawn_cutscene；ghidra 0x341B6-0x341D6 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原只寫「待 tile-step 啟動」 |
| 事件 0x47 的內容 | ghidra 0x35B75-0x35BB9 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；ghidra 0x35BC5-0x35BEB fd2_kill_runtime_chars_from_index_to_end | 修改 | 舊文件沒有寫 |
| 援軍當回合就行動 | ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 修改 | 原寫「下回合敵方 turn」 |
| 兩組格子的位置，都是步行的唯一通道 | data FDFIELD.DAT[81]；data FDSHAP.DAT[54]；data FDSHAP.DAT[55]；run 自寫腳本畫出地圖，並以擋住這些格子後能否走到西側確認 | 修改 | 原只寫「藍色平台左側火焰」 |

## L166-300 120:d9869cc66d32

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_28.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_28.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與第 23 章同設計、範圍更大，差在不設面向 | ghidra 0x33CAD-0x33D11 fd2_chapter_28_init | 刪除 | 原在「特殊機制」與「Init handler」；兩章的步驟各自寫清楚，不需要互相比較 |
| 30 章中最小的結尾函式 | ghidra 0x25464-0x2548B fd2_chapter_28_end；ghidra 0x231DF fd2_chapter_04_end | 刪除 | 原在「特殊機制」等三處；40 bytes 只是因為編譯器把後半合併到第 4 章，沒有意義 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33D3B-0x33D51 fd2_chapter_28_init | 刪除 | 內容併入開場的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x35B97 fd2_chapter_event_handler_47__ch28_mech_captain_defeat | 刪除 | 與「對話頁的來源」重複，而且第 1、2 頁的來源不對 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 27"
file = "FDTXT.DAT"
entry = 28
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

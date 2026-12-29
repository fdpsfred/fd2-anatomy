# chapters/chapter_19.md

判斷者：agent
commit：256334f42

## L3-4 2:389ad5534395

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 黑森林中遭死亡骷髏傭兵團攔截，狂戰士為上次的損失報仇 | data FDTXT.DAT[19]；src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared | 修改 | 原稱「死亡骷髏殘部突襲」；對白說的是上次折損了不少弟兄，沒有說這批是殘部 |
| 巴拿羅西亞與凱拉斯舊識，途中加入 | data FDTXT.DAT[19]；ghidra 0x350D8-0x35109 fd2_chapter_event_handler_2e__ch19_banarosia_recruit | 修改 | 原稱「奉聖寇拉斯王之命前來支援」；第 3 頁說的是先來查看，而且那句的頭像是凱拉斯，改在對話頁的來源說明 |
| 戰後決定趕去與聖寇拉斯會合 | data FDTXT.DAT[19] | 修改 | 原文沒有寫 |

## L8-14 6:06bb168fe0e2

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 6 回合友軍行動前登場，同時加入隊伍 | data FDFIELD.DAT[55]+0x06-0x08；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle；ghidra 0x350D8-0x35109 fd2_chapter_event_handler_2e__ch19_banarosia_recruit | 修改 | 原稱登場後「須再消滅完全部敵人才會加入」；登場的當下就加入隊伍名單，結尾函式沒有加入的動作 |
| 登場前打倒所有敵人就不會加入 | ghidra 0x23E39-0x23E73 fd2_chapter_19_end；repo program_info/known_bugs.md | 改成連結 | 原文只說不會加入，補上這是原版 bug 與正本的連結 |
| 第 6 回合由最後一個能行動的單位打倒最後一名敵人時仍來得及登場 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫；過關判定之後仍會跑完整個回合循環，事件在檢查結束碼之前觸發。成因寫在正本 |
| 登場時等級 5，裝備護手刀與神祕裝，由玩家操作 | data FDFIELD.DAT[55]+0x563-0x57C；ghidra 0x62029-0x62040 | 修改 | 原文沒有寫；隊伍名單中的那一份等級與裝備相同 |
| 過關時戰場上的狀態寫回名單 | src src/save/save.c:35-68 fd2_save_runtime_char_to_template；ghidra 0x23E43 fd2_chapter_19_end | 修改 | 原文沒有寫；寫回時名單中已經有他 |

## L18-27 7:ce6f9137480c

commit：1fb2e6861

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 55 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[55]+0x02；data FDFIELD.DAT[55]+0x83-0x79E | 修改 | 原稱「49 個會生成的 spawn 記錄」 |
| 群組 0 載入時放置 48 名敵人；群組 1 由事件 0x2E 放置，只有巴拿羅西亞 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x350D6-0x350D8 fd2_chapter_event_handler_2e__ch19_banarosia_recruit；data FDFIELD.DAT[55]+0x83-0x57C | 修改 | 原稱敵軍含「各回合援軍波次」；敵人沒有援軍 |
| 他出現在 (3,39) | data FDFIELD.DAT[56]+0x122-0x127；data FDFIELD.DAT[54] | 修改 | 原文沒有寫；地圖是 25×40 |
| 紀錄 49～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[55]+0x57D-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id，並稱「保留記錄」；它是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 2、5、8 的意義 | repo program_info/battle.md；ghidra 0x13B46-0x13B64, 0x13C19-0x13D24, 0x13D97-0x13D9A fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫 aggressive_physical、hard_skip、item_pickup，不是現行的類別名稱 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |
| 巫師與大祭師會的法術 | data FDFIELD.DAT[55]+0x17A-0x17D；data FDFIELD.DAT[55]+0x1AE-0x1B1；run 自寫腳本解出 6 名巫師的位元都是 04 00 02 04、6 名大祭師都是 00 80 44 00；ghidra 0x1C269-0x1C2D5 fd2_build_usable_spell_list | 修改 | 原文沒有寫；位元 2、17、26 與 15、18、22 |

## L29-50 18:8bf4e603105a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[55]+0x83-0x562；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 等級與數量原本正確；原把 AI 類別不同的巫師與大祭師合成一列 |
| 巴拿羅西亞屬於我方 | data FDFIELD.DAT[55]+0x563-0x57C | 修改 | 原把 49 筆都算成敵軍 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；data FDFIELD.DAT[55]+0x01 | 修改 | 原只寫巴拿羅西亞的 0x40，並稱為 runtime slot |

## L54-77 21:ba3c9690362e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶物的位置、種類與內容 | data FDFIELD.DAT[54]；data FDFIELD.DAT[55]+0x53-0x64；data FDSHAP.DAT[37]；run 自寫腳本掃過 25×40 格，有寶物屬性的是這 6 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 寶物 0～2 是影之忍者的目標 | data FDFIELD.DAT[55]+0x515-0x562 | 修改 | 原文沒有寫 |
| 擊倒單位的掉落 | data FDFIELD.DAT[55]+0x83-0x562；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列種類，沒有寫是誰掉的與個數，也漏了狂戰士的對話 |

## L81-85 4:48b3ee1275d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 17 筆是第 19 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x6259C-0x625BA data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526CB data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 19` | 修改 | 原列的是第 18 筆，也就是第 20 章的商店；熱鍵原寫 Shift+F9 |

## L89-106 18:30fabc5566cf

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20930-0x20956 fd2_chapter_19_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 第 6 回合敵方行動時倒下，第 7 回合開始時判戰敗 | ghidra 0x20935-0x2094C fd2_chapter_19_post_action；ghidra 0x1A5B9, 0x1A797 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages | 修改 | 原稱他「尚未出現之前」戰死不算敗；當時他還不在戰場上，實際的差別只在第 6 回合 |
| 敵人分批進攻，八名巫師與大祭師之前不行動 | data FDFIELD.DAT[55]+0x83-0x514；ghidra 0x350AE-0x350B4 fd2_chapter_event_handler_2c__ch19_ai_ctrl；ghidra 0x350C3-0x350C7 fd2_chapter_event_handler_2d__ch19_ai_ctrl；ghidra 0x13D97-0x13D9A fd2_enemy_turn_action_dispatcher | 修改 | 原只寫 ai_setup |
| 狂戰士與他身邊的敵人第 10 回合才主動進攻，之前打得到才出擊 | data FDFIELD.DAT[56]+0x02-0x4F；ghidra 0x350C3-0x350C7 fd2_chapter_event_handler_2d__ch19_ai_ctrl | 修改 | 原文沒有寫；紀錄 0～12 都在狂戰士的 (20,7) 附近 |
| 影之忍者的起點、目標與離場格 | data FDFIELD.DAT[55]+0x515-0x562；data FDFIELD.DAT[56]+0x110-0x121 | 修改 | 原只寫 item_pickup |
| 搶到的寶物變成掉落物，離場就消失，目標被拿走時改成主動攻擊 | ghidra 0x13C42-0x13C4D, 0x13CBF-0x13D20, 0x13D72-0x13D8D fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫 |
| 400 格是地形類別 3 | data FDFIELD.DAT[54]；data FDSHAP.DAT[37]；run 自寫腳本統計 33 張地圖，只有這一張有類別 3，共 400 格 | 修改 | 原文沒有寫 |
| 各職業的移動花費 | repo assets/tables/movement_cost.md | 改成連結 | 原文沒有寫，正本是移動花費表 |
| 凱拉斯必須出場，不移到固定編號 | ghidra 0x31C7D-0x31C88, 0x31CDD-0x31D3C；src src/field/chtrans.c:597-605；repo program_info/util.md | 修改 | 原文沒有寫 |
| 敵人死於中毒時沒有掉落，影之忍者搶到的寶物也拿不到 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；ghidra 0x13CE2-0x13CEC fd2_enemy_turn_action_dispatcher | 改成連結 | 原文沒有寫；搶到的寶物記在同一個掉落欄位 |
| 巫師與大祭師在三種評分相同時不行動 | repo program_info/known_bugs.md；ghidra 0x14F84-0x15041 fd2_attack_action_dispatch；ghidra 0x15C21-0x15CAE fd2_score_spell_candidate；ghidra 0x15929-0x15981 fd2_score_item_candidate；ghidra 0x14586-0x1459A fd2_ai_score_physical_attack；ghidra 0x607B5-0x607CB；ghidra 0x61A66-0x61A6C data_fd2_battle_spell_effect_table；data FDFIELD.DAT[55]+0x16D-0x1D4；data FDFIELD.DAT[55]+0x4FB-0x514 | 改成連結 | 原文沒有寫；兩種單位都裝備魔法杖 (0x38)，對打不倒的目標三種評分都是 8。大祭師的 8 分來自再生術：同伴的 HP 不到上限的 1/3，而且他的 AI 類別是偶數。沒有實跑 |
| 哈諾與巴拿羅西亞不在隊伍時頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[19]；ghidra 0x12C60-0x12CE9 fd2_find_char_by_id_or_template | 改成連結 | 原文沒有寫 |

## L112-118 6:017d305090b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小，三章共用 | ghidra 0x33674-0x3367D fd2_chapter_19_20_21_init_shared；ghidra 0x51DB9-0x51DC4 data_fd2_chapter_init_handler_table | 保留 |  |
| 30 章中只有這一個開場函式是共用的 | src src/table/chtab.c:70-108 | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x23E39-0x23E73 fd2_chapter_19_end；ghidra 0x51E31 data_fd2_chapter_end_handler_table | 保留 |  |
| 兩個函式分別跳進第 13 章開場與第 4 章結尾 | ghidra 0x33679 fd2_chapter_19_20_21_init_shared；ghidra 0x33470 fd2_chapter_13_init；ghidra 0x23E6F fd2_chapter_19_end；ghidra 0x231F2-0x231F8 fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L122-132 8:59a7521f0c02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的三個步驟 | ghidra 0x33475-0x3347A fd2_chapter_13_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared | 保留 |  |
| 結尾的三個步驟 | ghidra 0x23E43-0x23E6F fd2_chapter_19_end；ghidra 0x231F2 fd2_chapter_04_end | 保留 |  |
| 開場與結尾都沒有過場走位 | src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared；src src/field/chend1.c:1033-1039 fd2_chapter_19_end | 保留 |  |

## L136-146 9:ec76874c3722

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 19 筆，共 4 頁 | data FDTXT.DAT[19]+0x00-0x07 | 保留 |  |
| 第 0、3 頁由開場與結尾顯示 | ghidra 0x33464 fd2_chapter_12_init；ghidra 0x23E5F fd2_chapter_19_end | 保留 |  |
| 第 1 頁由事件 0x2E 顯示 | ghidra 0x350F7-0x350FF fd2_chapter_event_handler_2e__ch19_banarosia_recruit | 修改 | 原表漏了這一頁 |
| 第 2 頁在狂戰士被打倒時由掉落物顯示 | data FDFIELD.DAT[55]+0x99-0x9B；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原表漏了這一頁，導言只稱「敵將陣亡的插話」 |
| 第 3 頁有兩句的頭像與內容不合 | data FDTXT.DAT[19]；repo rebuild_info/records/dialog_speakers/entry_19.tsv | 修改 | 原文沒有寫 |
| 推論：後一句是巴拿羅西亞說的，前一句不是 | infer 約拿接著追問聖寇拉斯的去向，由巴拿羅西亞回答，而且第 1 頁凱拉斯與巴拿羅西亞早就認識 | 修改 | 原文沒有寫；沒有其他資料能證明原意，正文寫明是推論 |

## L150-159 8:50ed9bfcc34b

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有三個回合事件 | data FDFIELD.DAT[55]+0x03-0x82；run 自寫腳本解出 70 筆出場紀錄，沒有事件類的掉落物 | 修改 | 原沒有寫踩格、調查與擊倒事件都沒有 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 new_player_turn_intro、end_of_player_turn 稱呼觸發時機 |
| 事件 0x2C：單位 0x1D～0x3B 改成類別 3，走向索爾 | ghidra 0x350A4-0x350B4 fd2_chapter_event_handler_2c__ch19_ai_ctrl；ghidra 0x3419C-0x341DA fd2_set_combat_aux_block_byte_d_low4_for_char_range；data FDFIELD.DAT[55]+0x1D5-0x4FA | 修改 | 原只寫 ai_setup；這些紀錄的參數 1 都是 0x00（索爾） |
| 事件 0x2E 的內容 | ghidra 0x350CC-0x35111 fd2_chapter_event_handler_2e__ch19_banarosia_recruit | 修改 | 原只寫 reinforcement_spawner，沒有寫第 1 頁與加入隊伍 |
| 事件 0x2D：單位 0x10～0x1F 改成類別 3，狂戰士走向索爾，其餘走向狂戰士 | ghidra 0x350B9-0x350C7 fd2_chapter_event_handler_2d__ch19_ai_ctrl；ghidra 0x34F37-0x34F39；ghidra 0x13B66-0x13BC2 fd2_enemy_turn_action_dispatcher；data FDFIELD.DAT[55]+0x83-0x222 | 修改 | 原只寫 ai_setup；紀錄 1～12 的參數 1 是 0x51（狂戰士） |
| 紀錄 44 與影之忍者不受影響 | ghidra 0x350B0 fd2_chapter_event_handler_2c__ch19_ai_ctrl；ghidra 0x350C5 fd2_chapter_event_handler_2d__ch19_ai_ctrl；data FDFIELD.DAT[55]+0x4FB-0x562 | 修改 | 原文沒有寫 |

## L163-353 184:e3f1022e225c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_19.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_19.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x23E39-0x23E73 fd2_chapter_19_end | 刪除 | 內容併入加入角色、開場與結尾的步驟 |
| 三章的差異都在勝敗判定與 FDFIELD | src src/field/chend1.c:1033-1039 fd2_chapter_19_end | 刪除 | 不完整；結尾函式與對話文字也各章不同，改寫成「差別只在各章的資料」並只限開場 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x1AC49 fd2_process_battle_drop_entries | 刪除 | 與「對話頁的來源」重複；巴拿羅西亞是一個人登場，沒有率領援軍 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 18"
file = "FDTXT.DAT"
entry = 19
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

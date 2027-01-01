# chapters/chapter_09.md

判斷者：agent
commit：c8c84eab3

## L3-4 2:42a01241e460

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 希莉亞帶眾人進城求見國王，萊汀奉命率軍捉拿 | data FDTXT.DAT[8]；data FDTXT.DAT[9] | 修改 | 原只寫希莉亞與萊汀「正面交鋒」；依第 8 章結尾與本章第 1 頁對白補清楚 |
| 萊汀被葛雷所騙，遭葛雷派來的騎兵逮捕，改與眾人並肩作戰 | data FDTXT.DAT[9]；ghidra 0x34AC8-0x34B40 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 原寫「戰後揭露葛雷大臣陰謀」；那是打倒萊汀當下的第 2、3 頁，戰鬥還沒結束 |
| 戰後衛兵來報葛雷被殺，萊汀先進王城探查 | data FDTXT.DAT[9]；ghidra 0x235F4 fd2_chapter_09_end | 修改 | 原寫「國王被擄」；本章對白沒有這件事，只有葛雷被殺的消息 |

## L8-8 1:e68c54db9b30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本章沒有人加入 | ghidra 0x3327D-0x3332A fd2_chapter_09_init；ghidra 0x235BC-0x235F8 fd2_chapter_09_end；ghidra 0x231C6-0x231F8 fd2_chapter_04_end | 修改 | 原稱結尾復活 char[11]，並說他是開場就建立、但標成陣亡的角色；單位 0xB 是開戰就在場的敵人萊汀，不是陣亡的隊員 |
| 萊汀先成為友軍，第 10 章結束時才加入 | ghidra 0x34AD6 fd2_chapter_event_handler_1e__ch9_laiten_defeat；ghidra 0x23779-0x2377B fd2_chapter_10_end | 修改 | 原文沒有寫 |

## L12-19 6:c908f0509300

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 25 筆，共 60 筆出場紀錄 | data FDFIELD.DAT[25]+0x02 | 修改 | 原寫 37 個會生成的紀錄加 23 筆保留紀錄；改寫總數，不出場的另外說明 |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data | 修改 | 原只寫「含初始佈署與各回合援軍波次」，改為逐群組寫明 |
| 群組 1 由事件 0x1E 放置，在地圖上緣中央 | ghidra 0x34B17-0x34B19 fd2_chapter_event_handler_1e__ch9_laiten_defeat；data FDFIELD.DAT[26]+0x8C-0xA9 | 修改 | 原說援軍全部由 0x1F 的函式放置；群組 1 是打倒萊汀時當場放的 |
| 群組 2、3 由事件 0x1F 放置，在地圖左右兩側 | ghidra 0x34B6C-0x34B82 fd2_chapter_event_handler_1f__ch9_reinforcement；ghidra 0x34AA7-0x34AC5, 0x34B57 fd2_chapter_event_handler_1e__ch9_laiten_defeat；data FDFIELD.DAT[26]+0xAA-0xD9 | 修改 | 原說從群組 0 起逐波推進；放第一批之前編號已設成 2 |
| 群組 4 由結尾函式放置，不參加戰鬥 | ghidra 0x235E0-0x235E2 fd2_chapter_09_end | 修改 | 原把這名士兵與其他敵人列在一起 |
| 紀錄 37～59 的群組是 0xFF，不會出場 | data FDFIELD.DAT[25]+0x445-0x69A；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp；repo cut_content/_index.md | 改成連結 | 原稱 0xFF 是 race_id；+0x15 是出場群組，紀錄的單位是盜賊 LV5。正本是排除清單的 C023 |

## L21-23 3:3855d99c7d6a

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AI 類別 0、2 與旗標 0x80 的意義；類別 2 會先走到打得到對手的格子 | repo program_info/battle.md；src src/include/common.h:390-406；src src/battle/btl_aisc.c:634-713 fd2_ai_score_physical_attack；src src/battle/btl_ai.c:187-190 fd2_execute_ai_physical_attack | 改成連結 | 原用 aggressive_physical、default_attacker 兩個舊名稱，意義也不對 |
| 打倒萊汀會改變類別 | ghidra 0x34A85-0x34AA5, 0x34AE6 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 原文沒有寫 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L25-41 16:d5024f95fce0

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[25]+0x83-0x444；run 自寫腳本逐筆解出 60 筆，與表相同 | 修改 | 原把各群組合成一列，沒有寫群組；改成分群組列出，單位改寫單位編號 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:499-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[25]+0x01 | 修改 | 原文沒有寫；我方 11 格，其餘依放置的順序接在後面 |
| 單位 6 只留給鐵諾；隊員不足時最後面的編號空著 | ghidra 0x10AE1-0x10B13 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；例如凱麗沒有加入時單位 0xA 空著 |

## L45-63 17:b62f537584d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶物的位置、種類與內容 | data FDFIELD.DAT[24]；data FDFIELD.DAT[25]+0x53-0x64；data FDSHAP.DAT[17]；run 自寫腳本掃過 25×36 格，有寶物屬性的只有這六格 | 修改 | 原只列內容，並說走上去就拾取；補上位置與種類 |
| 擊倒單位的掉落 | data FDFIELD.DAT[25]+0x83-0x69A；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列道具與金額，沒有寫是誰掉的；漏了萊汀的事件 0x1E |

## L67-71 4:8957d7be9d79

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 7 筆是第 9 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x62466-0x62484 data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526BD data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 9` | 修改 | 原列的是第 8 筆，也就是第 10 章的商店；熱鍵原寫 Alt+F9。草藥、祭師袍等錯字隨之消失 |

## L75-87 13:08f921294eea

commit：2ba2dd6c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用一般判定 | repo program_info/field.md；ghidra 0x51B39 data_fd2_chapter_post_action_handler_table | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 萊汀成為友軍後陣亡不影響勝敗 | ghidra 0x2067E-0x206B9 | 修改 | 原文沒有寫；一般判定只看敵方單位與單位 0 |
| 打倒萊汀之前敵人只在移動後打得到對手時出擊，之後全部主動進攻 | data FDFIELD.DAT[25]+0x83-0x2D8；src src/battle/btl_aisc.c:634-713 fd2_ai_score_physical_attack；ghidra 0x34A85-0x34AA5 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 原文沒有寫 |
| 下一批援軍出場前消滅所有敵人就直接過關 | ghidra 0x1A4C7-0x1A56D fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；data FDFIELD.DAT[25]+0x03-0x08 | 修改 | 原文沒有寫。援軍都在敵方行動前放置，而勝利在更早的 0x1A4D9 與 0x1A4F5 就返回，所以由最後一個能行動的單位打倒最後一名敵人時也一樣過關 |
| 打倒萊汀的那次行動沒有經驗值，範圍法術打中的其他敵人也不算 | ghidra 0x34B48 fd2_chapter_event_handler_1e__ch9_laiten_defeat；src src/ui_menu/menu.c:626-629；src src/battle/btl_ai.c:249-257；src src/spell/spellsel.c:478-493；src src/battle/battle.c:275-285；src src/battle/btl_turn.c:1133 fd2_process_xp_and_level_up_for_char | 修改 | 原文沒有寫；經驗值在行動中逐個目標累加，事件在結算之前把總數清成 0 |
| 原版 bug 第 5、7、13、35、36 項 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫。第 7 項適用於本章：紀錄 5、7、18、19、22 帶道具或金錢，改成友軍的萊汀會攻擊他們。第 13 項適用於有友軍的章節 |

## L93-98 5:65d1f72aa40b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x3327D-0x3332A fd2_chapter_09_init；ghidra 0x235BC-0x235F8 fd2_chapter_09_end；ghidra 0x51D91 data_fd2_chapter_init_handler_table；ghidra 0x51E09 data_fd2_chapter_end_handler_table | 保留 |  |
| 結尾跳進第 4 章的結尾函式 | ghidra 0x235F4 fd2_chapter_09_end；ghidra 0x231C6-0x231F8 fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L102-108 7:bd572476c02e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x33288-0x33324 fd2_chapter_09_init；src src/field/chinit.c:529-548 fd2_chapter_09_init | 修改 | 原漏了隱藏游標；「強制面朝 north」原在「特殊機制」又寫一次，併到這裡 |
| 過場腳本 0x23：單位 5 往上走 3 格 | ghidra 0x62D71-0x62D75；ghidra 0x62864；ghidra 0x13878-0x13988 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 單位 5 是希莉亞 | repo program_info/known_bugs.md；data FDTXT.DAT[9] | 保留 | 隊員依加入的順序編號，哈諾在隊伍中時第 5 號是希莉亞；例外已寫在「特殊機制」 |
| 所有單位面向下方 | src src/battle/btl_init.c:410-423 fd2_clear_all_chars_facing | 修改 | 原文沒有寫 |

## L112-118 7:1e9a925c0655

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清除單位 0xB 的旗標，萊汀陣亡也會重新出現 | ghidra 0x235C6-0x235D0 fd2_chapter_09_end | 修改 | 原稱復活 char[11]，沒有寫是誰 |
| 視窗移到 (6,1)，衛兵在 (12,0) 出場時還在畫面外 | ghidra 0x235D4-0x235E2 fd2_chapter_09_end；data FDFIELD.DAT[26]+0xDA-0xDF；src src/include/gfx.h:65-66 | 修改 | 原只列參數，沒有寫群組 4 是誰 |
| 過場腳本 0x24：單位 0x2F 往下走 5 格 | ghidra 0x62D76-0x62D7A；ghidra 0x62868；ghidra 0x235EA-0x235EC fd2_chapter_09_end | 修改 | 原只列編號 |
| 顯示第 4 頁、寫回名單、章節加 1 | ghidra 0x231DD-0x231F2 fd2_chapter_04_end；src src/field/chend1.c:439-450 fd2_chapter_09_end | 保留 |  |

## L122-128 6:58a8757a8758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 9 筆，共 5 頁 | data FDTXT.DAT[9]+0x00-0x01 | 保留 |  |
| 第 0、1 頁由開場、第 4 頁由結尾顯示 | ghidra 0x332D7, 0x33312 fd2_chapter_09_init；ghidra 0x231E5 fd2_chapter_04_end；ghidra 0x235F4 fd2_chapter_09_end | 保留 |  |
| 第 2、3 頁由事件 0x1E 顯示 | ghidra 0x34B07-0x34B40 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 原文沒有寫這兩頁由誰顯示 |

## L132-141 8:d5929c01e0a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[25]+0x03-0x82；data FDFIELD.DAT[25]+0x99-0x9B | 修改 | 原只列回合事件，把打倒萊汀的事件寫在一句附註裡 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原文以 dormant、fire、consequence_table 等詞解釋觸發機制 |
| 事件 0x1E 的內容 | ghidra 0x34A7A-0x34B5C fd2_chapter_event_handler_1e__ch9_laiten_defeat；ghidra 0x51C09 data_fd2_chapter_event_handler_table；src src/field/chevt1.c:1286-1319 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 原只提到它改寫回合數 |
| 事件 0x1F 的內容 | ghidra 0x34B5D-0x34BDD fd2_chapter_event_handler_1f__ch9_reinforcement；src src/field/chevt1.c:1349-1366 fd2_chapter_event_handler_1f__ch9_reinforcement；data FDFIELD.DAT[26]+0xAA-0xD9 | 修改 | 原稱萊汀一被打敗就由它放出騎兵；它在之後兩個回合放鎧甲武士與弓箭手，騎兵由 0x1E 放。漏了視窗的移動 |
| 兩個項目的回合在檔案中是 0xFF，由事件 0x1E 寫入 | data FDFIELD.DAT[25]+0x03-0x08；ghidra 0x34AB4, 0x34AC5 fd2_chapter_event_handler_1e__ch9_laiten_defeat；repo program_info/field.md | 改成連結 | 原段落冗長，並在同一段先說不會觸發、後說會觸發 |

## L145-313 160:9b17caf3a68e

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_09.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_09.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x235D0, 0x235EC fd2_chapter_09_end；ghidra 0x332EB fd2_chapter_09_init | 刪除 | 內容併入開場與結尾的步驟；角色沒有預先初始化 |
| 援軍編號的初值由 memset 清成 0，從出場群組 0 起算 | ghidra 0x34B52-0x34B57 fd2_chapter_event_handler_1e__ch9_laiten_defeat | 刪除 | 清成 0 沒錯，但使用之前已設成 2；清除事件狀態的正本是 field.md |
| 0xFF 只有第 255 回合才符合 | repo program_info/known_bugs.md | 刪除 | 各章共通，正本是 field.md 與 known_bugs.md 第 2 項 |
| 戰場設定的大小、我方欄位數與 14 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x3327D fd2_chapter_09_init | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 8"
file = "FDTXT.DAT"
entry = 9
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

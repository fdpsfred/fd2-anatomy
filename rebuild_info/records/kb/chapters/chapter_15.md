# chapters/chapter_15.md

判斷者：agent
commit：2fadf9a04

## L3-5 3:162bde1b0409

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 獸人由薩卡率領攻打豹人，索爾一行支援，遇到凱麗的師兄 | data FDTXT.DAT[15]；src src/field/chinit.c:763-782 fd2_chapter_15_init | 保留 |  |
| 運寶的獸人趕來會合又逃走，其中有光之眼 | data FDTXT.DAT[15]；src src/field/chevt1.c:1685-1692 fd2_chapter_event_handler_26__ch15_dialog | 修改 | 原寫「戰後揭露獸人正在收集光之眼」；第 10、11 頁都在戰鬥中顯示，不是戰後 |
| 戰後塞可邦勒說明幕後陰謀與冰島的集結，並同行 | data FDTXT.DAT[15]；ghidra 0x23A03 fd2_chapter_15_end | 修改 | 原文沒有寫，依第 12、13 頁補上 |
| 對白依有沒有凱麗分成兩套 | ghidra 0x334E9-0x33513 fd2_chapter_15_init；ghidra 0x239C7-0x239EF fd2_chapter_15_end | 保留 |  |

## L9-16 6:e4752dc7cee1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 塞可邦勒在結尾無條件加入 | ghidra 0x239BD-0x23A05 fd2_chapter_15_end | 保留 |  |
| 他陣亡就戰敗，過關時一定活著 | ghidra 0x20831-0x2083F fd2_chapter_15_post_action | 修改 | 原表沒有寫 |
| 加入的是新建的一份：等級 23、鐵爪與鬥士服，戰場上的狀態不保留 | ghidra 0x239FE-0x23A05 fd2_chapter_15_end；ghidra 0x61F09-0x61F20 data_fd2_battle_character_base_table；ghidra 0x112EE-0x113BE fd2_init_runtime_char_from_base_growth；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原文沒有寫；先寫回名單才加入，寫回時名單中還沒有他 |
| 戰場上帶著三個再生藥 | data FDFIELD.DAT[43]+0x563-0x57C | 修改 | 原文沒有寫 |
| 「賽可邦勒」是同一個人 | repo assets/names.md | 改成連結 | 原在這裡與「對話」一節各解釋一次 |

## L20-29 7:0732514ee806

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 43 筆，共 80 筆出場紀錄 | data FDFIELD.DAT[43]+0x02 | 保留 |  |
| 群組 0 在載入戰場時放置 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data | 修改 | 原只寫「含初始佈署與各回合援軍波次」 |
| 群組 1 由事件 0x26 在第 7 回合敵方行動前放置，是唯一的援軍 | ghidra 0x34F4C-0x34F4E fd2_chapter_event_handler_26__ch15_dialog；data FDFIELD.DAT[43]+0x03-0x32；run 自寫腳本列出 80 筆的出場群組，只有 0、1、0xFF | 修改 | 同上；援軍只有一批 |
| 紀錄 62～79 的群組是 0xFF，不會出場 | data FDFIELD.DAT[43]+0x6CF-0x8A2；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱 0xFF 是 race_id 的「保留記錄」；+0x15 是出場群組，紀錄的單位是盜賊 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別 2、4、7、8 與旗標 0x80 的意義 | repo program_info/battle.md；src src/battle/btl_ai.c:653-805 fd2_enemy_turn_action_dispatcher | 改成連結 | 原用 hard_skip、pass_turn、aggressive_physical、charge_dash 等舊名稱，意義也不對 |
| 單位的數值 | repo assets/enemies.md；repo assets/characters.md | 改成連結 | 原以 enemy_data 編號列出 |

## L31-59 25:39e72480e6fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列 | data FDFIELD.DAT[43]+0x83-0x562；data FDFIELD.DAT[43]+0x667-0x6CE；run 自寫腳本逐筆解出 80 筆，與表相同 | 修改 | 原表依單位種類合計，看不出誰有哪一種 AI 類別、哪些是援軍 |
| 友軍：塞可邦勒與九名豹人 | data FDFIELD.DAT[43]+0x563-0x666 | 修改 | 原表沒有 AI 類別 |
| 單位編號的排列 | data FDFIELD.DAT[43]+0x01；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原文只寫 `char[0x40]`；我方 16 格，其餘依放置的順序接在後面 |
| 隊員不足時最後面的編號空著 | ghidra 0x10AF6-0x10B13 fd2_load_chapter_battle_data | 修改 | 原文沒有寫 |

## L63-92 28:61b7091985d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個寶物的位置、種類與內容 | data FDFIELD.DAT[42]；data FDFIELD.DAT[43]+0x53-0x82；data FDSHAP.DAT[29]；run 自寫腳本掃過 50×50 格，有寶物屬性的只有這九格 | 修改 | 原只列內容，並說走上去就拾取；寶物要調查才拿得到，補上位置與種類 |
| 擊倒單位的掉落 | data FDFIELD.DAT[43]+0x83-0x6CE；run 自寫腳本逐筆解出 +0x16 的掉落物，與表相同 | 修改 | 原只列道具名稱，沒有寫是誰掉的，也漏了光之眼與兩筆對話；「退麻藥」改成正名退麻劑 |
| 紀錄 33 的種類是 0xCB，得不到東西 | data FDFIELD.DAT[43]+0x3F3-0x3F5；ghidra 0x1AC26-0x1AC29 fd2_process_battle_drop_entries | 修改 | 原文沒有寫 |
| 紀錄 58 的事件給光之眼 | ghidra 0x52742-0x52744；ghidra 0x34F83-0x34F96 fd2_chapter_event_handler_27__ch15_eye_gem_drop | 修改 | 原說光之眼「可於對話中得知」；其實打倒他就會得到 |

## L96-100 4:8ee7b74441d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 13 筆是第 15 章出戰前的城鎮，三家店的內容與熱鍵 | ghidra 0x62520-0x6253E data_fd2_chapter_town_metadata_table；ghidra 0x4E4B9 fd2_get_chapter_town_metadata_entry；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 15` | 修改 | 原列的是第 14 筆，也就是第 16 章的商店，熱鍵寫成 Alt+F5 |

## L104-123 20:c2ef223f319d

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20822-0x20849 fd2_chapter_15_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 開場與結尾檢查名單中有沒有凱麗，不看是否陣亡 | ghidra 0x334E9-0x334EB fd2_chapter_15_init；ghidra 0x239C7-0x239C9 fd2_chapter_15_end；ghidra 0x33499-0x334D8 fd2_check_party_has_char_id | 修改 | 原在三個地方重複說明，沒有寫陣亡的情形 |
| 凱麗是否加入在第 7 章決定 | src src/field/chend1.c:305-335 fd2_chapter_07_end | 保留 |  |
| 兩套只有台詞不同 | src src/field/chinit.c:763-782 fd2_chapter_15_init；src src/field/chend1.c:759-769 fd2_chapter_15_end | 修改 | 原文沒有寫；兩種情形只差頁碼 |
| 前三回合豹人往左退，獸人在後面追，雙方都不主動攻擊 | data FDFIELD.DAT[43]+0x271-0x3F6；data FDFIELD.DAT[43]+0x563-0x666；src src/battle/btl_ai.c:653-805 fd2_enemy_turn_action_dispatcher | 修改 | 原寫驅動機制「未經 Ghidra 核實」；出場紀錄的 AI 類別 4 與目的格就是原因 |
| 第 4 回合友軍行動前起雙方開始攻擊 | ghidra 0x34EC2-0x34EF8 fd2_chapter_event_handler_0d__ch15_dialog_with_state；data FDFIELD.DAT[43]+0x03-0x05 | 修改 | 原說事件 0x0D 只是對白，未必與此有關；它同時改了兩段單位的 AI 類別 |
| 薩卡的部隊第 9 回合才行動 | data FDFIELD.DAT[43]+0x83-0x270；data FDFIELD.DAT[43]+0x06-0x08；ghidra 0x34F33-0x34F39 fd2_chapter_event_handler_12__ch15_dialog_with_state | 修改 | 原文沒有寫 |
| 四名運寶獸人的出場與目的格，當回合就行動 | data FDFIELD.DAT[43]+0x667-0x6CE；data FDFIELD.DAT[44]；ghidra 0x1A552-0x1A58F fd2_run_full_turn_cycle | 修改 | 原文沒有寫 |
| 逃離等同陣亡，寶物拿不到 | ghidra 0x13D8D fd2_enemy_turn_action_dispatcher；ghidra 0x1B6ED fd2_collect_pending_death_drops | 修改 | 原文沒有寫 |
| 在第 7 回合友軍行動結束前全滅敵人就過關，寶物不出現 | ghidra 0x1A4F5-0x1A4FC, 0x1A554 fd2_run_full_turn_cycle | 修改 | 原文沒有寫；敵方行動前的事件在這次檢查之後 |
| 光之眼交給打倒獸人的隊員，用於第 21 章 | ghidra 0x1AC17-0x1AC1A fd2_process_battle_drop_entries；ghidra 0x34F92-0x34F96 fd2_chapter_event_handler_27__ch15_eye_gem_drop；src src/field/chend2.c:279-296 | 修改 | 原文沒有寫 |
| 友軍打倒敵人時道具消失 | repo program_info/known_bugs.md；ghidra 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries | 改成連結 | 原文沒有寫 |
| 帶光之眼的獸人死於中毒 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 友軍的攻擊使敵人升級 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；塞可邦勒與豹人從第 4 回合起會攻擊 |
| (37,15) 的獸人身上的藍寶石 | repo program_info/known_bugs.md；data FDFIELD.DAT[44] | 改成連結 | 原文沒有寫 |
| 最後一個單位打倒最後一名敵人之後，塞可邦勒可能在友軍階段死於中毒，過關變成戰敗 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x20822-0x20849 fd2_chapter_15_post_action；data FDFIELD.DAT[43]+0x139-0x1D4 | 改成連結 | 原文沒有寫，補上。敵方有會下毒的單位；依 asm 與出場資料，沒有實跑 |

## L129-134 5:dd13a32dbab4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場與結尾函式的位址與大小 | ghidra 0x334D9-0x3359F fd2_chapter_15_init；ghidra 0x239BD-0x23A09 fd2_chapter_15_end | 保留 |  |
| 結尾的最後兩步跳到別章的函式執行 | ghidra 0x23A05 fd2_chapter_15_end；ghidra 0x237C8-0x237D0；ghidra 0x231F2 | 修改 | 原文沒有寫 |

## L138-145 8:023abbd08600

commit：4a9afa409

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x334E4-0x33596 fd2_chapter_15_init；src src/field/chinit.c:763-782 fd2_chapter_15_init | 修改 | 原以反編譯的程式碼呈現，漏了載入戰場；改成逐步說明 |
| 各頁的內容 | data FDTXT.DAT[15] | 保留 |  |
| 視窗移到塞可邦勒所在的地方 | data FDFIELD.DAT[44]；ghidra 0x33522-0x33526 fd2_chapter_15_init | 修改 | 原只寫參數；他在 (30,21)，在視窗的範圍內 |
| 過場腳本 0x30 的內容 | ghidra 0x62898-0x6289B；ghidra 0x62EEE-0x62F06；ghidra 0x137E3-0x137E6, 0x1373C-0x1373F, 0x13937-0x13985 fd2_cutscene_event_trigger | 修改 | 原只列編號；六段都是單位 0x40，方向依序是 3、1、2、1、0、0，最後一段是跳一下。0 是下、1 是左、2 是上、3 是右 |

## L149-152 4:add8c9735b62

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾的步驟：選頁、寫回名單、塞可邦勒加入、章節加 1 | ghidra 0x239C7-0x23A05 fd2_chapter_15_end；src src/field/chend1.c:759-769 fd2_chapter_15_end | 保留 |  |

## L156-169 13:682c739224ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 15 筆，共 14 頁 | data FDTXT.DAT[15]+0x00-0x1B | 保留 |  |
| 第 0～5 頁由開場、第 12、13 頁由結尾顯示 | ghidra 0x3351A, 0x3354F, 0x3358C fd2_chapter_15_init；ghidra 0x239F6 fd2_chapter_15_end | 保留 |  |
| 第 6、8、10、11 頁由哪個事件顯示 | ghidra 0x34EBA fd2_chapter_event_handler_0d__ch15_dialog_with_state；ghidra 0x34F2B fd2_chapter_event_handler_12__ch15_dialog_with_state；ghidra 0x34F6D-0x34F6F fd2_chapter_event_handler_26__ch15_dialog；ghidra 0x34C15；ghidra 0x34FBD fd2_chapter_event_handler_27__ch15_eye_gem_drop | 修改 | 原只寫「其餘由回合事件引用」，沒有寫是哪一頁；第 11 頁不是回合事件 |
| 第 7、9 頁由塞可邦勒與薩卡的掉落物顯示，死於中毒時不顯示 | data FDFIELD.DAT[43]+0x579-0x57B；data FDFIELD.DAT[43]+0x99-0x9B；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原說由回合事件引用 |

## L173-184 10:6f7fc02a5a53

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合事件、一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[43]+0x03-0x82；data FDFIELD.DAT[43]+0x67D-0x67F | 修改 | 原只列回合事件，漏了事件 0x27 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原表以 end_of_player_turn、enemy_turn_intro 稱呼觸發時機 |
| 事件 0x0D 的內容 | ghidra 0x34E90-0x34F01 fd2_chapter_event_handler_0d__ch15_dialog_with_state；src src/field/chevt1.c:620-634 fd2_chapter_event_handler_0d__ch15_dialog_with_state | 修改 | 原語意欄只寫 dialog_with_state |
| 事件 0x26 的內容 | ghidra 0x34F42-0x34F6F fd2_chapter_event_handler_26__ch15_dialog；src src/field/chevt1.c:1685-1692 fd2_chapter_event_handler_26__ch15_dialog | 修改 | 原語意欄只寫 dialog_only，其實先放出四名獸人 |
| 事件 0x12 的內容 | ghidra 0x34F02-0x34F41 fd2_chapter_event_handler_12__ch15_dialog_with_state；src src/field/chevt1.c:814-821 fd2_chapter_event_handler_12__ch15_dialog_with_state | 修改 | 原語意欄只寫 dialog_with_state |
| 事件 0x27 的內容 | ghidra 0x34F74-0x34FCA fd2_chapter_event_handler_27__ch15_eye_gem_drop；ghidra 0x51C2D data_fd2_chapter_event_handler_table | 修改 | 原表沒有列 |
| 旗標不變 | ghidra 0x341C8-0x341D0 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文沒有寫 |
| 從第 4 回合起，友軍使用再生藥時優先選塞可邦勒 | src src/battle/btl_aisc.c:171-224 fd2_score_item_candidate；data FDFIELD.DAT[43]+0x563-0x666；src src/battle/btl_ai.c:653-805 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；旗標只在替回復道具評分時使用，前三回合的類別 4 不使用道具 |
| 薩卡的旗標沒有作用 | data FDFIELD.DAT[43]+0x83-0x562；data FDFIELD.DAT[43]+0x667-0x6CE；ghidra 0x602AD data_fd2_battle_item_effect_table；run 自寫腳本查出紀錄 0～47 攜帶的道具使用效果都是 0 | 修改 | 原文沒有寫；唯一帶著回復道具的敵人是紀錄 58（光之眼），他是類別 7，只會逃走 |
| 薩卡先被打倒時，第 9 回合仍出現他下令的對話 | repo program_info/known_bugs.md；ghidra 0x34F02-0x34F41 fd2_chapter_event_handler_12__ch15_dialog_with_state；data FDTXT.DAT[15]+0x63C-0x66B | 改成連結 | 原文沒有寫；第 8 頁以單位編號 0x10 指定說話者，倒下後資料仍在。成因寫在正本 |
| 時間界線是第 9 回合敵方行動前 | data FDFIELD.DAT[43]+0x03-0x32；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 原只寫第 9 回合之前 |
| 單位 0x1E 先倒下時，第 10 頁仍由他說話 | repo program_info/known_bugs.md；ghidra 0x34F42-0x34F6F fd2_chapter_event_handler_26__ch15_dialog；data FDTXT.DAT[15] | 改成連結 | 原文沒有寫，補上 |

## L188-696 482:487c33dea97b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_15.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_15.md`，相同 | 保留 |  |
| 標題括號中的使用時機（第 0～5、12、13 頁） | ghidra 0x334E9-0x3358C fd2_chapter_15_init；ghidra 0x239C7-0x239F6 fd2_chapter_15_end | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這是 30 章中第一個依隊員改變對白的章 | src src/field/chend1.c:305-335 fd2_chapter_07_end | 刪除 | 原在「特殊機制」；不成立，第 7 章結尾就依凱麗有沒有加入顯示第 4 或第 5 頁 |
| 攻略本說豹人前三回合往左退、第四回合起攻擊 | ghidra 0x34E90 fd2_chapter_event_handler_0d__ch15_dialog_with_state | 刪除 | 原在「特殊機制」；內容正確，已改用出場紀錄與事件函式說明，不再引用攻略本 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33561, 0x23A03 | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與 13 個空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x334D9 fd2_chapter_15_init | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 14"
file = "FDTXT.DAT"
entry = 15
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

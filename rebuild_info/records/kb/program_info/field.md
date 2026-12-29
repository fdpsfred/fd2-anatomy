# program_info/field.md

判斷者：agent
commit：3582bba4d

## L3-5 3:10b4283ef573

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每章的開場與結尾是寫死的函式，戰鬥中的事件由 FDFIELD.DAT 決定何時呼叫哪個函式 | src src/life/main.c:142-171 main；src src/battle/btl_turn.c:829-841 fd2_fire_chapter_turn_events_for_phase | 修改 | 原寫「每章有一組 init / end handler」並混用英文；補上每次行動後的勝敗判定 |
| 各章內容見 chapters/ | repo chapters/_index.md | 保留 |  |

## L7-8 2:7ff8ac5b6b18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位編號是戰場單位陣列的索引，不是 char_id，同一編號在不同章節是不同角色 | src src/battle/btl_turn.c:361-370 fd2_check_battle_end_condition；data FDFIELD.DAT[52]+0x83-0x9C；data FDFIELD.DAT[61]+0x83-0x9C | 修改 | 原在「char_idx 語意」一節，移到開頭供全文使用；第 18 章單位 0x10 是約拿，第 21 章是希爾法 |

## L10-17 8:b89435247af9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各檔案的內容 | src src/field/chinit.c:52-1405；src src/field/chend1.c:21-1020；src src/field/chend2.c:100-1255；src src/field/chpost.c:24-714；src src/field/chevt1.c:171-1925；src src/field/chevt2.c:28-1685；src src/field/chtrans.c:50-690 | 修改 | 原「驗證對象」清單列的位址在後文各節都有，只留下找程式有用的檔案；第 1～19 章與第 20～30 章的分界正確 |
| 觸發事件與判定勝敗的檔案 | src src/battle/btl_turn.c:77-79,829-841,1003-1005；src src/battle/btl_ai.c:53-58,112-117,130-135；src src/ui_menu/menu.c:97-105,291-298；src src/ui_menu/menufld.c:179-183 | 修改 | 原只列 btl_turn.c，漏了另外三個檔案 |

## L21-26 6:586e0677407a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四張表的位址、名稱與筆數 | ghidra 0x51D71 data_fd2_chapter_init_handler_table；ghidra 0x51DE9 data_fd2_chapter_end_handler_table；ghidra 0x51B19 data_fd2_chapter_post_action_handler_table；ghidra 0x51B91 data_fd2_chapter_event_handler_table | 修改 | 原寫四張都是 30 個指標；事件表是 90 個。前兩張的名稱 chapter_init_jump_table、chapter_end_jump_table 已經不存在 |
| 各表的用途 | ghidra 0x25E23, 0x25E3A main；ghidra 0x1197B fd2_game_main_loop；ghidra 0x1A85A fd2_fire_chapter_turn_events_for_phase | 修改 | 原說勝敗判定表是「每回合結束時」使用，實際在每次行動後就呼叫 |

## L28-30 3:cdab98c3f334

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三張以 0x53C03（章號減 1）索引，事件表的索引來自 FDFIELD.DAT | ghidra 0x25E1E-0x25E23, 0x25E35-0x25E3A main；ghidra 0x11975-0x1197B fd2_game_main_loop；ghidra 0x1A854-0x1A85A fd2_fire_chapter_turn_events_for_phase；src src/include/common.h:60-63 | 修改 | 原說四張表都以章節編號索引 |
| 每章使用哪個開場與結尾函式 | repo chapters/_index.md | 改成連結 | 原有兩張 30 列的表，與 chapters/_index.md 的總表重複；那份總表的名稱與位址已逐一和 0x51D71、0x51DE9 兩張表比對，全部相同 |
| 各章的回合音樂 | repo program_info/audio.md | 改成連結 | 原有「Per-chapter BGM track 表」一節，位址、索引與換曲順序在 audio.md，各章的值在 fdmus.md |
| 連到章節索引的錨點 | repo chapters/_index.md | 修改 | 索引的標題是「各章的開場與結尾函式」 |

## L34-47 12:70eba682194c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的三個呼叫處：新遊戲、讀取進度後離開選單、過關後離開選單 | ghidra 0x25F10, 0x260F5 fd2_main_menu_dispatcher；ghidra 0x25E3A main；src src/life/main.c:232-242,310-315 fd2_main_menu_dispatcher；src src/life/main.c:157-160 main | 修改 | 原說呼叫序列在「end handler 收尾與 main loop」；結尾函式中沒有這種呼叫，都在 main 與主選單 |
| 結束碼 0、1、2 的意義與 main 的處理，處理後設回 0 | ghidra 0x25DD5-0x25E76 main；src src/life/main.c:143-171 main | 保留 |  |
| 戰敗後回到標題畫面 | src src/life/main.c:139-150,171-178 main；ghidra 0x25DE5-0x25E00 main | 修改 | 原文沒有寫，補上 |
| 結尾函式演出劇情、加入新角色、寫回名單，並把目前章節改成下一章 | src src/field/chend1.c:21-26 fd2_chapter_01_end；src src/field/chend1.c:219-240 fd2_chapter_05_end；src src/field/chend1.c:938-988 fd2_chapter_16_end；src src/field/chend2.c:781-835 fd2_chapter_26_end | 修改 | 原文沒有寫由誰改章節編號，補上；30 個結尾函式都看過，除第 27 章壞結局與第 30 章外都寫回名單並改章節編號 |
| 第 27 章沒有天空之鑰的結局與第 30 章不會返回 | src src/field/chend2.c:926-988 fd2_chapter_27_end；src src/field/chend2.c:1252-1254 fd2_chapter_30_end | 修改 | 原文沒有寫，補上 |

## L49-50 2:ae560e17d50d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章節之間的選單 | repo program_info/town_menu.md | 保留 |  |
| 條件加入、隱藏獎勵與結局分歧 | repo chapters/_index.md | 改成連結 | 原有一節簡述這條鏈，也在回合門檻表列出第 16、20、23 章的加入條件，都與 chapters/_index.md 重複；正本已有第 16 章的三個條件（回合、HP 上限、部下陣亡數） |

## L54-56 3:c67b01fd333a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除了第 1 章，每個開場函式都先呼叫 fd2_init_battle_state_for_chapter | src src/field/chinit.c:219-221,279-281,331-333,376-378,420-422,455-457,495-497,529-533,573-577,613-615,659-661,699-701,728-730,763-767,802-804,834-836,867-869,906-908,934-936,980-984,1054-1056,1094-1096,1145-1147,1192-1194,1262-1266,1319-1321,1364-1366 | 修改 | 原說每章都先逐一建立出戰角色再初始化戰場；只有第 1 章如此，其他章的隊員來自隊伍名單 |
| 第 19、20、21 章共用一個函式，與第 13、16 章一樣只顯示第 0 頁對話再移動游標 | src src/field/chinit.c:699-705 fd2_chapter_13_init；src src/field/chinit.c:802-808 fd2_chapter_16_init；src src/field/chinit.c:906-912 fd2_chapter_19_20_21_init_shared；ghidra 0x33674-0x3367D fd2_chapter_19_20_21_init_shared | 修改 | 原只寫「三章共用」與大小 |

## L58-64 6:e2da1e5ce8dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 初始化依序做的五件事 | ghidra 0x205DA-0x20678 fd2_init_battle_state_for_chapter；src src/battle/btl_init.c:25-43 fd2_init_battle_state_for_chapter | 修改 | 原只寫設定文字與回合數，補齊其他動作 |
| 載入地圖、戰場設定與文字，放好隊員與出場群組 0 | src src/rsrc/rsrc.c:351-364,422-452 fd2_load_chapter_battle_data；repo program_info/rsrc.md | 修改 | 原把載入文字說成初始化函式自己做的 |

## L66-68 3:e425866537ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章依序把章節編號設成 0x20、0x1F、0，各初始化一次戰場 | ghidra 0x32326-0x32330, 0x3252E-0x32538, 0x327EB, 0x3281D fd2_chapter_01_init；src src/field/chinit.c:57-58,102-103,155-160 fd2_chapter_01_init | 修改 | 原把這個分段說成所有章節共同的「階段結構」，其實只有第 1 章；原把前兩段說成地圖編號，補上位址 |
| 四名角色先加入隊伍名單，再初始化戰場 | ghidra 0x327F7-0x3281D fd2_chapter_01_init；src src/field/chinit.c:156-160 fd2_chapter_01_init | 保留 |  |
| 逐段內容見 chapter_01.md | repo chapters/chapter_01.md | 保留 |  |

## L72-79 8:530e792ce50a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 放置出場群組並把小圖快取寫到 FD2.TMP | ghidra 0x10B4E-0x10C4F fd2_place_spawn_group_and_dump_tmp；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 保留 |  |
| 由出場紀錄建立一個戰場單位，只有一個呼叫者 | ghidra 0x10BEE fd2_place_spawn_group_and_dump_tmp；src src/battle/btl_init.c:93-175 fd2_init_runtime_char_for_battle | 保留 |  |
| 建立一名隊員，加到隊伍名單最後 | src src/battle/btl_init.c:287-329 fd2_init_runtime_char_from_base_growth；ghidra 0x112A5 fd2_init_runtime_char_from_base_growth | 修改 | 原說建立戰場單位；它寫的是隊伍名單 |
| 把旗標改成只有陣亡，用來讓單位離場 | src src/battle/btl_turn.c:311-314 fd2_mark_char_as_dead；ghidra 0x32975 fd2_mark_char_as_dead；src src/field/chinit.c:128,180 fd2_chapter_01_init | 修改 | 原只寫「標 dead」，補上會蓋掉其他旗標與用途 |
| 把視窗捲到指定位置 | src src/ui_menu/cursor.c:308-345 fd2_pan_cursor_and_window；ghidra 0x135DD fd2_pan_cursor_and_window | 修改 | 原寫移動游標與視窗原點，參數是視窗的位置 |
| 播放一段過場走位 | ghidra 0x1366A-0x1385A fd2_cutscene_event_trigger | 修改 | 原叫讀者看 dialog.md，那裡沒有這項內容；改指向本文新增的一節 |

## L81-83 3:fa8f9dbafa2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場群組與放置位置的規則 | repo resource_info/fdfield.md | 改成連結 | 原在表格中簡述，規則的正本在 fdfield.md |
| 單位通常放在最近的空格；旗標不是 0 時直接放在指定位置，不檢查有沒有人 | ghidra 0x10CB7-0x10D5A fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:136-157 fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫，補上 |
| 會設定旗標的開場函式與事件函式 | src src/field/chinit.c:244-246,461-463,663-665；src src/field/chevt1.c:331-333,407-409,450-452,703-705,1127-1129,1552-1554,1614-1623；ghidra 0x53AFA data_fd2_chapter_spawn_exact_position_flag | 修改 | 原文沒有寫，補上 |

## L87-88 2:497f53da3735

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依編號播放腳本，指標表 0x627D8 共 106 段，資料從 0x62980 開始 | ghidra 0x1367B-0x13684 fd2_cutscene_event_trigger；ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；run 讀 FD2.LE 的 106 個指標，第一段在 0x62980，最後一段結束於 0x634D1；src src/field/chtrans.c:68-69 fd2_cutscene_event_trigger | 修改 | 原文沒有這種腳本的格式，新增一節 |

## L90-91 2:1ff66e4dd9f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 腳本格式：組數、模式、對數、單位與方向；方向 0 下 1 左 2 上 3 右 | ghidra 0x13687-0x136BA fd2_cutscene_event_trigger；src src/field/chtrans.c:69-79,154-165 fd2_cutscene_event_trigger | 修改 | 新增 |

## L93-97 5:bfa376c650f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種模式的動作 | ghidra 0x136BC-0x1385A fd2_cutscene_event_trigger；src src/field/chtrans.c:81-169 fd2_cutscene_event_trigger；src src/include/field.h:158-165；src src/include/anim.h:255-255 | 修改 | 新增；350 組中走路 224 組、跳起 15 組、停住 111 組 |

## L99-102 4:cb828b9b3bce

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走路時亮度減量逐步加 1，畫面變暗 | src src/field/chtrans.c:142-150 fd2_cutscene_event_trigger；src src/field/chinit.c:74-76 fd2_chapter_01_init；src src/include/gfx.h:235-235 | 修改 | 新增 |
| 抄進 32 格陣列而不檢查對數，現有腳本最多 29 對（0x59，第 30 章結尾） | ghidra 0x1369A-0x136BA fd2_cutscene_event_trigger；src src/field/chtrans.c:65-79 fd2_cutscene_event_trigger；src src/field/chend2.c:1258-1258 fd2_chapter_30_end；run 逐段解析 FD2.LE 0x62980 起的 106 段 350 組，最大的對數依序是 29（0x59）、20（0x57）、19（0x55、0x56） | 修改 | 新增 |
| 腳本 0x18 的對數寫錯，0x54 後面還有一組不會播放 | ghidra 0x62BD0-0x62BDC；src src/field/chevt1.c:775-791 fd2_chapter_event_handler_11__ch5_orc_flee；run 比對每段解析用掉的長度與到下一段的距離，只有 0x18（多讀 2 bytes）與 0x54（剩 4 bytes）不一致 | 修改 | 新增；完整敘述的正本是 known_bugs.md |

## L106-108 3:ce685ee760c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合數從 1 起算，只在初始化、敵方行動後與讀取進度時寫入 | ghidra 0x2066E fd2_init_battle_state_for_chapter；ghidra 0x1A5B9 fd2_run_full_turn_cycle；ghidra 0x103DF fd2_load_save_and_init_engine；src src/battle/btl_turn.c:733,755-757 fd2_run_full_turn_cycle；src src/life/main.c:494 fd2_load_save_and_init_engine | 修改 | 原文沒有寫讀取進度會還原 |
| 同一回合依序是我方、友軍、敵方 | src src/battle/btl_turn.c:695-733 fd2_run_full_turn_cycle | 保留 |  |

## L110-119 8:2eb87542f7f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 什麼時候執行回合循環 | src src/battle/btl_turn.c:222-246 fd2_check_all_player_acted_or_incapacitated；src src/ui_menu/menu.c:88-111 fd2_field_command_menu_loop；ghidra 0x135C5 fd2_check_all_player_acted_or_incapacitated | 修改 | 原文沒有寫，補上 |
| 我方休息，並標記為已行動 | ghidra 0x1A3FC-0x1A47F fd2_run_full_turn_cycle；src src/battle/btl_turn.c:659-687 fd2_run_full_turn_cycle | 修改 | 原只寫 player heal pass |
| 友軍與敵方的步驟：橫幅、清除旗標、事件、結算、行動的順序 | ghidra 0x1A4C7, 0x1A4EB, 0x1A543, 0x1A554-0x1A55E, 0x1A58F fd2_run_full_turn_cycle | 修改 | 函式名稱與清除旗標原本寫在 battle.md，收到這裡 |
| 新的我方回合：回合數、橫幅、清除旗標、TURN n、事件、結算、移動游標的順序 | ghidra 0x1A5B9, 0x1A5FA, 0x1A78D-0x1A797 fd2_run_full_turn_cycle；src src/battle/btl_turn.c:611-800 fd2_run_full_turn_cycle | 修改 | 清除旗標與移動游標原本寫在 battle.md，收到這裡 |
| 休息與結算異常狀態的規則 | repo program_info/battle.md | 改成連結 | 正本是 battle.md；原本在表中重述回復量與條件 |

## L121-121 1:f578b1f05264

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2、3 步各檢查兩次結束碼，共四次，不是 0 就返回；第 4 步不檢查 | ghidra 0x1A4D9, 0x1A4F5, 0x1A566, 0x1A599 fd2_run_full_turn_cycle；src src/battle/btl_turn.c:697-699,703-705,719-721,728-730,795-799 fd2_run_full_turn_cycle | 修改 | 原只寫「多處檢查」 |

## L123-124 2:a2ef05300a9c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 回合會觸發 phase 1 與 0，不會觸發 phase 2 | ghidra 0x1A4C5, 0x1A552, 0x1A5B9, 0x1A78B fd2_run_full_turn_cycle；ghidra 0x205DA-0x20678 fd2_init_battle_state_for_chapter | 修改 | 原文說反了：說第 1 回合沒有 phase 1、0，但有 phase 2 |
| 第 12 章有一項在第 1 回合敵方行動前觸發 | data FDFIELD.DAT[34]+0x3-0x5 | 修改 | 補上實例 |

## L128-134 5:4ac02491222e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種呼叫時機：玩家操作後、友軍與敵方行動時每個單位編號、中毒結算後 | ghidra 0x1197B fd2_game_main_loop；ghidra 0x1D8A0 fd2_npc_turn_phase_team1；ghidra 0x1D96C, 0x1D9FC fd2_enemy_turn_phase_team0；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；src src/ui_menu/menu.c:290-292 fd2_game_main_loop；src src/battle/btl_ai.c:43-62 fd2_npc_turn_phase_team1；src src/battle/btl_ai.c:97-137 fd2_enemy_turn_phase_team0；src src/battle/btl_turn.c:77-81 fd2_tick_status_effects_and_show_messages | 修改 | 原說在回合結束時從 fd2_run_full_turn_cycle 呼叫；全部呼叫處是這五個，都不在那裡直接呼叫 |
| 傳入單位編號，判定函式都不使用 | src src/field/chpost.c:24-28,60-62,91-93,129-136,178-180,206-208,244-246,288-290,327-329,375-382,446-448,482-484,526-528,563-565,596-598,642-644,696-698；src src/battle/btl_turn.c:400-403 fd2_check_battle_end_default_handler | 保留 |  |

## L138-141 3:e958605f36c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一般判定的內容與順序，主角與最後一個敵人都倒下時算戰敗 | ghidra 0x205BE-0x205D5 fd2_check_battle_end_condition；ghidra 0x2067D-0x206C4；src src/battle/btl_turn.c:358-378 fd2_check_battle_end_condition | 修改 | 原只寫「敵全滅得 2、主角死得 1」，補上先後順序 |
| 11 章使用預設函式，它落入一般判定 | ghidra 0x205B4-0x205B9 fd2_check_battle_end_default_handler；ghidra 0x51B19 data_fd2_chapter_post_action_handler_table；run 讀 0x51B19 的 30 個指標，指向 0x205B4 的是第 1、3～9、11、14、24 章 | 保留 |  |

## L145-146 2:cbc0287d68df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其餘 19 章有自己的函式；沒有做一般判定的章節敵人全滅不算勝利 | ghidra 0x208CF-0x20925 fd2_chapter_18_post_action；ghidra 0x20AAF-0x20B13 fd2_chapter_23_post_action；ghidra 0x20B72-0x20BF4 fd2_chapter_29_post_action；ghidra 0x20BF5-0x20C6E fd2_chapter_30_post_action | 修改 | 原寫「bypass default」，改說明後果 |

## L148-166 19:4919713f7199

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各章的函式與位址 | run 讀 0x51B19 的 30 個指標，與本表的函式位址逐一相同；ghidra 0x51B19 data_fd2_chapter_post_action_handler_table | 保留 |  |
| 第 2、10、12、13、15、16、17 章的條件 | src src/field/chpost.c:24-40 fd2_chapter_02_post_action；src src/field/chpost.c:60-70 fd2_chapter_10_post_action；src src/field/chpost.c:91-101 fd2_chapter_12_post_action；src src/field/chpost.c:129-161 fd2_chapter_13_post_action；src src/field/chpost.c:178-187 fd2_chapter_15_post_action；src src/field/chpost.c:206-215 fd2_chapter_16_post_action；src src/field/chpost.c:244-258 fd2_chapter_17_post_action；ghidra 0x206C5-0x20706 fd2_chapter_02_post_action；ghidra 0x20765-0x20821 fd2_chapter_13_post_action；ghidra 0x20872-0x208CE fd2_chapter_17_post_action | 修改 | 原分成「五大模式」、角色對照與回合門檻三張表，同一章要查三處；合併成一張表 |
| 第 18、19、20、21 章與第 22、27、28 章的條件 | src src/field/chpost.c:288-301 fd2_chapter_18_post_action；src src/field/chpost.c:327-340 fd2_chapter_19_post_action；src src/field/chpost.c:375-423 fd2_chapter_20_post_action；src src/field/chpost.c:446-457 fd2_chapter_21_post_action；src src/field/chpost.c:482-492 fd2_chapter_22_27_28_post_action_shared；ghidra 0x208CF-0x20925 fd2_chapter_18_post_action；ghidra 0x20926-0x20956 fd2_chapter_19_post_action；ghidra 0x20957-0x20A50 fd2_chapter_20_post_action | 修改 | 同上；補上第 18 章也保護索爾 |
| 第 23、25、26、29、30 章的條件 | src src/field/chpost.c:526-540 fd2_chapter_23_post_action；src src/field/chpost.c:563-573 fd2_chapter_25_post_action；src src/field/chpost.c:596-607 fd2_chapter_26_post_action；src src/field/chpost.c:642-663 fd2_chapter_29_post_action；src src/field/chpost.c:696-714 fd2_chapter_30_post_action；ghidra 0x20AAF-0x20B13 fd2_chapter_23_post_action；ghidra 0x20B72-0x20BF4 fd2_chapter_29_post_action；ghidra 0x20BF5-0x20C6E fd2_chapter_30_post_action | 修改 | 原說第 29 章的勝利是啟動三個祭壇或控制台；那三個旗標由三隻龍的掉落物事件設定，是擊倒三隻龍 |
| 單位編號對應的角色 | run 以「我方欄位數 + 出場順序」由 FDFIELD.DAT 各章的出場紀錄算出表中每個編號的 char_id（第 2、10、12、13、15～21、23、25、30 章），再查 proper_nouns.md 的名稱；repo assets/proper_nouns.md | 修改 | 原把第 21 章的 0x10、0x11 寫成羅蘭、希爾法，順序相反；FDFIELD.DAT[61] 第 0 筆的 char_id 是 0x18（希爾法），第 1 筆是 0x17（羅蘭）。第 10 章也改成先卡納恩三世（0x32，char_id 0x87）、後索菲亞（0x33，char_id 0xB） |

## L168-173 6:b1c13f032e62

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位 1、2 是哪位隊員由出戰編成決定 | repo program_info/util.md；src src/rsrc/rsrc.c:420-446 fd2_load_chapter_battle_data | 改成連結 | 原以表格重複各章第 1、2 格的角色，正本在 util.md |
| 判定戰敗時先顯示對話的章節與頁碼 | src src/field/chpost.c:149-160 fd2_chapter_13_post_action；src src/field/chpost.c:250-257 fd2_chapter_17_post_action；src src/field/chpost.c:395-399 fd2_chapter_20_post_action；src src/field/chpost.c:658-662 fd2_chapter_29_post_action；src src/field/chpost.c:709-713 fd2_chapter_30_post_action | 修改 | 原漏了第 29 章的第 9 頁與第 13 章精靈全滅的第 10 頁 |
| 第 20 章不必打倒 0x10～0x23 的敵人 | src src/field/chpost.c:407-422 fd2_chapter_20_post_action；data FDFIELD.DAT[58]+0x83-0x28A | 修改 | 補上；這 20 個單位都是敵方的沼澤怪物 |
| 第 29 章看掉落物事件設定的旗標，中毒致死不會觸發 | ghidra 0x20B7C-0x20B93 fd2_chapter_29_post_action；src src/field/chevt2.c:1099-1104 fd2_chapter_event_handler_49__ch29_dragon_down_1；src src/field/chevt2.c:1303-1308 fd2_chapter_event_handler_4d__ch29_dragon_down_2；src src/field/chevt2.c:1328-1333 fd2_chapter_event_handler_4e__ch29_dragon_down_3；data FDFIELD.DAT[85]+0x83-0xD0；src src/battle/btl_turn.c:42-79 fd2_tick_status_effects_and_show_messages | 修改 | 補上；完整敘述的正本是 known_bugs.md |

## L175-176 2:bf949ebd18a3

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同時成立時，第 18、20、23 章算勝利，其他章算戰敗；前者是原版的缺陷，正常遊玩不會發生 | src src/field/chpost.c:292-300 fd2_chapter_18_post_action；src src/field/chpost.c:402-422 fd2_chapter_20_post_action；src src/field/chpost.c:530-539 fd2_chapter_23_post_action；src src/field/chpost.c:647-662 fd2_chapter_29_post_action；src src/field/chpost.c:701-713 fd2_chapter_30_post_action；src src/battle/btl_turn.c:364-377 fd2_check_battle_end_condition；run 相關結果 R-11 (a)；repo program_info/known_bugs.md | 修改 | 原漏了第 20 章（最後才判勝利）；原寫「在盟友倒下前擊殺 boss 仍算過關」不是覆寫的效果，刪掉 |

## L180-184 4:74ebb7cbf4bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x53AD5 指向 32 個 byte，初始化清成 0，會存進戰場進度 | ghidra 0x25D33-0x25D3D main；ghidra 0x20607-0x20611 fd2_init_battle_state_for_chapter；src src/ui_menu/menufld.c:312-315；src src/life/main.c:476-477 fd2_load_save_and_init_engine | 修改 | 原文沒有寫清除與存檔 |
| 以寶物編號為索引的項目表示已取走，寶箱據此換圖 | src src/ui_menu/menufld.c:62-63,97,177 fd2_handle_tile_event_interaction；src src/battle/btl_ai.c:728-751 fd2_enemy_turn_action_dispatcher；src src/anim/aniwalk.c:36-52 fd2_tick_tile_event_animations；run 掃描 33 張地圖的格子，事件編號最大是 12 | 修改 | 原文沒有寫這個主要用途，只寫「各章自訂用途」 |

## L186-196 11:48e51d83886d

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4、7、9、13、14、25、26 章的項目 | src src/field/chevt1.c:593-597 fd2_chapter_event_handler_0c__ch4_orc_flee；src src/field/chevt1.c:480-487 fd2_chapter_event_handler_08__ch13_hero_badge_pickup；src src/field/chevt1.c:1656-1660 fd2_chapter_event_handler_0a__ch14_ai_ctrl；src src/field/chevt1.c:1127-1135 fd2_chapter_event_handler_19__ch7_spawn_cutscene；src src/field/chevt1.c:1157-1160 fd2_chapter_event_handler_1a__ch7_ai_ctrl；src src/field/chend1.c:318-332 fd2_chapter_07_end；src src/field/chevt1.c:1319；src src/field/chevt1.c:1354-1356 fd2_chapter_event_handler_1f__ch9_reinforcement；src src/field/chevt2.c:388-398 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；src src/field/chevt2.c:622-660 fd2_chapter_event_handler_3d__ch26_ward_recruit；src src/field/chend2.c:814-826 fd2_chapter_26_end | 修改 | 原說第 26 章的 0xC 決定「寶箱路線」，它是渥德是否加入的旗標；原只列兩章，補齊全部使用處 |
| 第 25 章的項目 0：索爾與火龍（0x11）戰鬥後火龍倒下才設定，並給予炎龍劍 | src src/field/chevt2.c:385-398 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x353DA fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；data FDFIELD.DAT[73]+0x9D-0xB6 | 修改 | 原文沒有寫，補上 |
| 第 27～30 章的項目 | src src/field/chevt2.c:691-694 fd2_chapter_event_handler_3e__ch27_arm_turn_event；src src/field/chevt2.c:768-782 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；src src/field/chevt2.c:816-819 fd2_chapter_event_handler_41__ch28_arm_turn_event；src src/field/chevt2.c:925-931 fd2_chapter_event_handler_44__ch28_spawn_cutscene；src src/field/chevt2.c:958-963 fd2_chapter_event_handler_45__ch28_arm_turn_event；src src/field/chevt2.c:1041-1046 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；src src/field/chevt2.c:1143-1151 fd2_chapter_event_handler_4a__ch29_spawn_cutscene；src src/field/chevt2.c:1205-1208 fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；src src/field/chevt2.c:1256-1270 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；src src/field/chevt2.c:1443 fd2_chapter_event_handler_51__ch30_boss_defeat_pump；src src/field/chevt2.c:1489-1511 fd2_chapter_event_handler_52__ch30_fiend_warp；ghidra 0x35C41-0x35C4A fd2_chapter_event_handler_4a__ch29_spawn_cutscene | 修改 | 原說第 29 章的 0x12～0x14 是三個祭壇格子，實際是三隻龍被擊倒；0x10 是出場群組 |
| 第 25 章項目 0 也是寶物 0 的已取走標記，插著劍的圖會換掉 | ghidra 0x35455-0x35458 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x12263 fd2_tick_tile_event_animations；data FDFIELD.DAT[72]；data FDFIELD.DAT[73]；run 讀地圖：寶物編號 0 的格子只有 (10,0)，圖磚 48 | 修改 | 原文沒有寫，補上 |
| 第 26 章項目 0xC 也是寶物 12 的已取走標記 | ghidra 0x19246-0x1924B fd2_handle_tile_event_interaction；ghidra 0x12263 fd2_tick_tile_event_animations；data FDFIELD.DAT[75]；data FDFIELD.DAT[76]；run 讀地圖：寶物編號 12 的格子是 (1,44) 與 (1,45) | 修改 | 原文沒有寫，補上 |

## L200-202 3:b555050b6876

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有腳本直譯器，以編號查函式表；執行時的戰場設定在 0x53A55 | ghidra 0x1A831-0x1A85A fd2_fire_chapter_turn_events_for_phase；src src/rsrc/rsrc.c:359-361 fd2_load_chapter_battle_data | 保留 |  |
| 戰場設定的格式 | repo resource_info/fdfield.md | 改成連結 | 原重複寫了各表的位移、大小與欄位，還用舊名 event_code、consequence_idx、event_type；正本在 fdfield.md |

## L204-211 7:e833314f49a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種觸發方式、呼叫處與參數 | ghidra 0x1A858-0x1A85A fd2_fire_chapter_turn_events_for_phase；ghidra 0x19511 fd2_handle_tile_event_interaction；ghidra 0x1AC1A fd2_process_battle_drop_entries；ghidra 0x1199B-0x1199C fd2_game_main_loop；src src/battle/btl_turn.c:837-838 fd2_fire_chapter_turn_events_for_phase；src src/battle/btl_turn.c:1003-1005 fd2_process_battle_drop_entries；src src/ui_menu/menufld.c:179-182 fd2_handle_tile_event_interaction | 修改 | 原先說「雙重用途」，後面又列四條路徑，說法不一；合併成一張表，參數分別寫清楚 |

## L213-213 1:e0187fed433d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不檢查事件編號的範圍 | ghidra 0x1A854-0x1A85A fd2_fire_chapter_turn_events_for_phase；ghidra 0x1AC1A fd2_process_battle_drop_entries；ghidra 0x19511 fd2_handle_tile_event_interaction；ghidra 0x13A87-0x13A95 fd2_check_tile_event_post_action | 修改 | 原文沒有寫，補上 |

## L217-219 3:d891466ea7bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃過 16 項，turn 與 phase 都相等就呼叫；0xFF 沒有特別處理 | ghidra 0x1A823-0x1A864 fd2_fire_chapter_turn_events_for_phase；src src/battle/btl_turn.c:833-840 fd2_fire_chapter_turn_events_for_phase | 修改 | 原以「回合數最多約 30」解釋 0xFF 不會相等；程式沒有這個上限，刪掉 |
| 打到第 255 回合時空的回合事件全部符合，遊戲停住 | ghidra 0x1A840-0x1A85A fd2_fire_chapter_turn_events_for_phase；run 以未修改的原版在第 22 章打到第 255 回合，結束回合後停住，把空項的回合改成 1 就不會停 | 修改 | 原來只說平常不會等於回合數 |

## L223-225 3:07cbae8d6e4f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、寶物格與編號 0 的處理、比較觸發方式、記下 handler_idx | ghidra 0x13A44-0x13A9E fd2_check_tile_event_post_action；src src/battle/btl_turn.c:268-295 fd2_check_tile_event_post_action | 修改 | 原把格子的事件編號說成地形類別（terrain class）；0x13A6B 讀的是地圖格子 flags 的低 5 位元 |
| 走到格子上每格檢查一次，完成行動時檢查一次 | src src/anim/aniwalk.c:138-149,231-233,337-339,428-430；src src/ui_menu/menu.c:464-488；src src/battle/btl_ai.c:795-800 | 修改 | 原只寫走入與行動兩種，補上每走一格就檢查 |

## L227-233 6:77ae3d11b544

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 友軍與敵方行動前清成 0xFF，行動後立刻呼叫，再判定勝敗 | ghidra 0x1D853, 0x1D87E-0x1D8A0 fd2_npc_turn_phase_team1；ghidra 0x1D8F8, 0x1D94A-0x1D96C, 0x1D9B0, 0x1D9DA-0x1D9FC fd2_enemy_turn_phase_team0 | 修改 | 原只寫由 AI 行動迴圈呼叫；補上另外兩條路徑 |
| 不要敵方觸發的事件函式自己檢查陣營 | src src/field/chevt1.c:1157-1160 fd2_chapter_event_handler_1a__ch7_ai_ctrl；src src/field/chevt2.c:558-565 fd2_chapter_event_handler_3b__ch26_ai_ctrl；src src/field/chevt2.c:954-956 fd2_chapter_event_handler_45__ch28_arm_turn_event | 修改 | 補上 |
| 全體移動時每個單位走完就呼叫 | ghidra 0x17104-0x17134 fd2_field_command_menu_loop；src src/ui_menu/menu.c:99-107 fd2_field_command_menu_loop | 修改 | 補上 |
| 玩家操作後先判定勝敗、再跑回合循環、最後才呼叫 | ghidra 0x1197B-0x1199C fd2_game_main_loop；src src/ui_menu/menu.c:292-300 fd2_game_main_loop；src src/battle/btl_turn.c:222-246 fd2_check_all_player_acted_or_incapacitated；src src/battle/btl_ai.c:47,101,124 | 修改 | 原來沒有這段順序 |
| 當回合最後一個能行動的單位觸發的踩格事件會遺失 | ghidra 0x1197B-0x1199C fd2_game_main_loop；ghidra 0x1D853, 0x1D8F8, 0x1D9B0；run 以未修改的原版在第 28 章踩 (29,24)：最後一個行動時沒有觸發，下一回合還有別人沒行動時會觸發 | 修改 | 原來標為推論 |
| 行軍只觸發方式 0；方式 1 的檢查處 | ghidra 0x13167-0x13175；ghidra 0x18AE4-0x18AEF, 0x18B01-0x18B0C, 0x18B5B-0x18B66 fd2_player_action_menu_loop；ghidra 0x13E6C-0x13E77 | 修改 | 原文沒有寫，補上 |

## L237-241 4:bf4f6173784b

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具與金錢以外的種類都當成事件，不由這個函式標記為已取走 | ghidra 0x191C5-0x191D5, 0x194F8-0x19511 fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:84-86,151,179-183 fd2_handle_tile_event_interaction | 保留 |  |
| 只有第 26 章五個寶箱是事件寶物，都指向 0x3A；取得後五個都標記 | data FDFIELD.DAT[76]+0x53-0x61；src src/field/chevt2.c:514-538 fd2_chapter_event_handler_3a__ch26_pickup；run 掃描 30 章地圖的寶物格與 pickups，種類不是 0、1 的只有第 26 章編號 0～4，各有一格 | 保留 |  |
| 0 元的金錢寶物會加上舊值，但沒有這種寶物 | ghidra 0x19429-0x19434, 0x19477, 0x194E3-0x194E8 fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:151-177 fd2_handle_tile_event_interaction；run 掃描 33 張地圖的寶物格，金錢寶物的金額沒有 0；repo program_info/known_bugs.md | 改成連結 | 正本是 known_bugs.md |

## L245-246 2:94a53c3efeea

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個收集函式與各自收集的種類 | src src/battle/btl_turn.c:468-495 fd2_collect_dead_char_drops；src src/battle/btl_turn.c:518-546 fd2_collect_pending_death_drops；ghidra 0x1B6B7 fd2_collect_pending_death_drops；ghidra 0x1B653 fd2_collect_dead_char_drops | 修改 | 原只寫第一個函式 |
| AI 施法用第二個，中毒致死不收集 | src src/battle/btl_ai.c:345-352；ghidra 0x15433；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:77-79 fd2_tick_status_effects_and_show_messages | 修改 | 補上 |

## L250-262 12:fdeb0b33f57c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 9、27～30 章有 turn 是 0xFF 的事件，執行中寫入才觸發 | data FDFIELD.DAT[25]+0x3-0x8；data FDFIELD.DAT[79]+0x3-0x8；data FDFIELD.DAT[82]+0x3-0xB；data FDFIELD.DAT[85]+0x3-0xB；data FDFIELD.DAT[88]+0x3-0x5 | 修改 | 原漏了第 9 章 |
| 第 9、27、28 章的寫入者、時機與回合 | ghidra 0x34AA7-0x34AC5 fd2_chapter_event_handler_1e__ch9_laiten_defeat；ghidra 0x358AD-0x358BA fd2_chapter_event_handler_3e__ch27_arm_turn_event；ghidra 0x359B0-0x359BB fd2_chapter_event_handler_41__ch28_arm_turn_event；ghidra 0x35A39-0x35A44 fd2_chapter_event_handler_43__ch28_arm_turn_event；ghidra 0x35AED-0x35AF8 fd2_chapter_event_handler_45__ch28_arm_turn_event；src src/field/chevt2.c:691-694,814-817,888-889,954-959；data FDFIELD.DAT[82]+0x169-0x16B | 修改 | 原說都由踩格事件改寫；第 9 章與第 28 章的一項由擊倒單位觸發，第 28 章寫入的是這一回合。原只詳述第 27 章，其餘叫讀者看 Ghidra |
| 第 29、30 章的寫入者、時機與回合 | ghidra 0x35C64-0x35C71 fd2_chapter_event_handler_4a__ch29_spawn_cutscene；ghidra 0x35D38-0x35D5C fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；ghidra 0x35D90-0x35DF1 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；ghidra 0x35EF4-0x35F02 fd2_chapter_event_handler_4f__ch29_dragon_random_act；ghidra 0x35F81-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump；src src/field/chevt2.c:1139-1147,1199-1206,1252-1268,1372-1379,1439-1441；data FDFIELD.DAT[88]+0x83-0x104 | 修改 | 原只寫「以同型 handler 控制」，改成逐項列出；事件由回合事件自己與擊倒單位排定 |

## L264-267 3:be741c9986c1

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 29 章項目 1 的 phase 是 2，其餘是 0 | data FDFIELD.DAT[85]+0x3-0xB；data FDFIELD.DAT[25]+0x3-0x8；data FDFIELD.DAT[79]+0x3-0x8；data FDFIELD.DAT[82]+0x3-0xB；data FDFIELD.DAT[88]+0x3-0x5 | 修改 | 補上 |
| 第 27 章項目 1 沒有函式寫入回合 | data FDFIELD.DAT[79]+0x6-0x8；run 列出 0x53A55 的全部引用，寫入 turn_events 的函式中第 27 章只有 0x3E，寫的是項目 0 | 修改 | 補上 |
| 仍是 0xFF 的項目到第 255 回合才會符合，遊戲會停住 | ghidra 0x1A840-0x1A85A fd2_fire_chapter_turn_events_for_phase；repo program_info/known_bugs.md | 修改 | 原寫永遠不會觸發 |

## L271-272 2:6f749d3316e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 事件函式分在兩個檔案，名稱中的數字是編號 | src src/field/chevt1.c:171-1925；src src/field/chevt2.c:28-1685；run 讀 src/table/btltab.c 中 data_fd2_chapter_event_handler_table 的 90 個初值，與本表的名稱依序相同 | 修改 | 原寫位址範圍 0x34000-0x36100；改寫哪些編號在哪個檔案 |

## L274-365 92:f2e1a52b23d7

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 90 個函式的名稱 | run 讀 src/table/btltab.c 中 data_fd2_chapter_event_handler_table 的 90 個初值，與本表的名稱依序相同；src src/table/btltab.c:75 data_fd2_chapter_event_handler_table | 保留 |  |
| 90 個函式的編號、位址、使用的章與觸發次數 | compare 事件函式 | 修改 | 原「refs」欄只有總數，改成依觸發方式分開的項數；編號 0x41 補上第 27 章那一項。原有 category 欄，刪掉（見刪除） |

## L367-372 6:b9dd5ddb8d4b

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號 0x00 在第 1、2 章寶物表第 12 項出現，但沒有格子指到 | data FDFIELD.DAT[1]+0x77-0x79；data FDFIELD.DAT[4]+0x77-0x79；run 掃描第 1、2 章地圖的寶物格，沒有事件編號 12 | 修改 | 原以「地形類別 {0,1,2}」說明；那是格子的事件編號，不是地形類別 |
| 編號 0x55～0x59 沒有任何一章使用，見 C057 | ghidra 0x360D8-0x360FE；run 掃描 30 章戰場設定的四種事件資料，沒有一項的編號是 0x55～0x59；repo cut_content/story.md | 改成連結 | 原在這裡寫「只有堆疊檢查，沒有其他動作」；空函式的說明正本是 C057 |
| 編號 0x05 跳到、0x20 落入 0x34BE7，放群組 1 並顯示第 1 頁 | ghidra 0x34D68-0x34D6D fd2_chapter_event_handler_05__ch13_reinforcement；ghidra 0x34BE2 fd2_chapter_event_handler_20__ch10_ally_spawn；ghidra 0x34BE7-0x34C1D fd2_spawn_group_1_and_show_dialog_page_1；src src/field/chevt1.c:1439-1444 fd2_spawn_group_1_and_show_dialog_page_1 | 保留 |  |
| 對話都用目前這一章的文字，只有 0x3A 自己顯示共用文字 | src src/field/chevt2.c:514-529 fd2_chapter_event_handler_3a__ch26_pickup；run 在 chevt1.c、chevt2.c 搜尋 data_fd2_all_game_text_ptr，程式碼中只有 0x3A 的兩處 | 修改 | 原寫「唯一的 pickup handler」與頁碼，改成白話 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 個開場與 30 個結尾函式的大小、「最大」「stub」等註記 | ghidra 0x3231B fd2_chapter_01_init；ghidra 0x22EF6 fd2_chapter_01_end | 刪除 | 原在兩張對照表；編譯器讓函式共用結尾，大小不代表工作量，需要時 Ghidra 快照查得到 |
| fd2_chapter_transition_menu、一般判定等在共用函式表的列 | ghidra 0x2CAD7 fd2_chapter_transition_menu | 刪除 | 已寫在章節的流程與一般判定兩節，不重複 |
| 「N 回合內」與 binary 條件的對照表，以及第 13、16、19、20、23 章的回合門檻表 | src src/field/chpost.c:156 fd2_chapter_13_post_action；src src/field/chend1.c:972 fd2_chapter_16_end | 刪除 | 判定用的兩章已併入各章的條件表；加入條件的正本在 chapters/_index.md；換算式只是一般算術 |
| 第 16 章 0x42～0x49 是蜜蒂的 8 名部下 | src src/field/chend1.c:957-961 fd2_chapter_16_end；data FDFIELD.DAT[46]+0x597-0x666 | 刪除 | 內容正確，但屬於加入條件，正本在 chapters/_index.md |
| 90 個事件函式的 category 欄 | src src/field/chevt1.c:994-1025 fd2_chapter_event_handler_17__ch6_captain_defeat；src src/field/chevt1.c:1574-1580 fd2_chapter_event_handler_24__ch12_ai_ctrl | 刪除 | 分類沒有一致的定義，也與函式名稱重複；各函式做什麼的正本在各章文件 |
| unref 函式是刪減內容，以及各分類的刪減含義表 | ghidra 0x360D8-0x360FE；src src/field/chevt2.c:1099-1104 fd2_chapter_event_handler_49__ch29_dragon_down_1 | 刪除 | 表中大多數分類的函式其實都有章節使用（例如編號 0x49、0x4D、0x4E 是三隻龍的掉落物事件）；真正沒有使用的只有 0x55～0x59，是不是刪減不在這裡判定 |
| 一個事件函式被多章共用時會產生多組頁碼對應 | compare 事件函式 | 刪除 | 沒有這種情形；唯一被兩章引用的 0x41 不顯示對話 |
| 早期分析把一批函式誤標為 unref，以及列舉工具的注意事項 | compare 事件函式 | 刪除 | 是工作過程的紀錄，不是結論 |

## 比對 事件函式

```toml
kind = "table"
basis = "位址是 0x51B91 的 90 個指標（0x1A85A、0x1AC1A、0x19511 以事件編號查表）。使用的章與觸發方式由 30 章的戰場設定算出：turn_events 的 handler_idx 在 +0x04 起每 3 bytes，step_events 在 +0x33 起每 2 bytes，pickups 在 +0x53 起每 3 bytes（種類不是 0、1，而且地圖上有寶物格指到才算；寶物格是圖磚屬性第 0 個 byte 帶 0x60），出場紀錄的 drop 在 +0x99 起每 0x1A bytes（種類 2）"
heading = "事件函式對照表"

[source]
symbol = "data_fd2_chapter_event_handler_table"

[columns]
"編號" = 'f"0x{i:02X}"'
"函式 ~ @ (0x[0-9A-F]+)$" = 'e'
"函式 ~ handler_([0-9a-f]{2})__" = 'f"{i:02x}"'
"章" = '''"、".join(str(c + 1) for c in range(30) if sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 4 + 3 * k) == i for k in range(16)) + sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x33 + 2 * k) == i for k in range(16)) + sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x53 + 3 * k) not in (0, 1) and u16(dat("FDFIELD.DAT", c * 3 + 1), 0x54 + 3 * k) == i and any(u8(dat("FDFIELD.DAT", c * 3), 6 + 4 * t) & 31 == k and u8(dat("FDSHAP.DAT", c * 2 + 1), (u16(dat("FDFIELD.DAT", c * 3), 4 + 4 * t) & 0x3FF) * 4) & 0x60 for t in range(i16(dat("FDFIELD.DAT", c * 3), 0) * i16(dat("FDFIELD.DAT", c * 3), 2))) for k in range(16)) + sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x99 + 26 * k) == 2 and u16(dat("FDFIELD.DAT", c * 3 + 1), 0x9A + 26 * k) == i for k in range(u8(dat("FDFIELD.DAT", c * 3 + 1), 2)))) or "無"'''
"觸發方式" = '''"、".join(f"{n} {x}" for n, x in [("回合", sum(sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 4 + 3 * k) == i for k in range(16)) for c in range(30))), ("踩格", sum(sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x33 + 2 * k) == i for k in range(16)) for c in range(30))), ("調查", sum(sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x53 + 3 * k) not in (0, 1) and u16(dat("FDFIELD.DAT", c * 3 + 1), 0x54 + 3 * k) == i and any(u8(dat("FDFIELD.DAT", c * 3), 6 + 4 * t) & 31 == k and u8(dat("FDSHAP.DAT", c * 2 + 1), (u16(dat("FDFIELD.DAT", c * 3), 4 + 4 * t) & 0x3FF) * 4) & 0x60 for t in range(i16(dat("FDFIELD.DAT", c * 3), 0) * i16(dat("FDFIELD.DAT", c * 3), 2))) for k in range(16)) for c in range(30))), ("擊倒", sum(sum(u8(dat("FDFIELD.DAT", c * 3 + 1), 0x99 + 26 * k) == 2 and u16(dat("FDFIELD.DAT", c * 3 + 1), 0x9A + 26 * k) == i for k in range(u8(dat("FDFIELD.DAT", c * 3 + 1), 2))) for c in range(30)))] if x) or "無"'''
```

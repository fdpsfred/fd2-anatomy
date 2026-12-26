# chapters/chapter_01.md

判斷者：agent
commit：bb18ecae1

## L3-3 1:ce1c088d9688

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四人在前往馬拉大陸途中到小島休息，等漲潮後船夫來接 | data FDTXT.DAT[1]+0x18-0x13B；src src/field/chinit.c:155-166 fd2_chapter_01_init | 修改 | 原寫三人小憩，漏了同行的蓋亞；他在這一頁也有台詞，也一起出戰 |
| 海盜襲擊、哈瓦特父子與亞克斯王國海防隊幫忙、戰後帶哈諾同行 | data FDTXT.DAT[1]+0x13C-0xA8F；data FDTXT.DAT[1]+0xA90-0xC31；data FDTXT.DAT[1]+0xD52-0x10DF | 修改 | 原寫「戰後哈諾加入隊伍」；戰後的是劇情上的請託，程式在第 3 回合他登場時就讓他加入 |

## L5-5 1:18f903b25611

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 新遊戲時開場先播序章；王位、練劍、遇見悠妮與蓋亞、決定送她回馬拉大陸 | src src/life/main.c:232-242 fd2_main_menu_dispatcher；src src/field/chinit.c:56-152 fd2_chapter_01_init；data FDTXT.DAT[33]；data FDTXT.DAT[32]+0x16-0x7E7 | 修改 | 原只說本章是唯一含序章的章節，改成說明序章演了什麼 |

## L9-16 7:f2344b795b3c

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索爾、悠妮、亞雷斯、蓋亞在 0x327F7～0x32815 加入，早於戰場載入（0x3281D），沒有條件 | ghidra 0x327F5-0x3281D fd2_chapter_01_init；src src/field/chinit.c:155-160 fd2_chapter_01_init | 修改 | 原寫悠妮「暫未上場」、蓋亞是「暫時出場 NPC」；兩人都是正式隊員並出戰 |
| 哈諾在第 3 回合友軍行動前加入，前提是登場之前戰鬥還沒有結束；一般判定是敵人全滅就勝利；例外寫在「特殊機制」 | data FDFIELD.DAT[1]+0x3-0x5；ghidra 0x341E6-0x341E8 fd2_chapter_event_handler_00__ch1_dialog_with_state；src src/battle/btl_turn.c:358-379 fd2_check_battle_end_condition；ghidra 0x1A4C7-0x1A4E0 fd2_run_full_turn_cycle | 修改 | 原寫「那時還沒有過關」；第 3 回合由最後一個能行動的單位打倒最後一名敵人時已經判定過關，他仍會加入，所以改寫並指向例外 |
| 四人是單位 0～3，一開戰就能操作 | data FDFIELD.DAT[1]+0x1；src src/rsrc/rsrc.c:416-446 fd2_load_chapter_battle_data；src src/life/main.c:232-242 fd2_main_menu_dispatcher | 修改 | 原文沒有寫，補上；新遊戲直接呼叫開場，不經過出戰編成 |
| 哈諾登場就列入隊伍名單，陣亡後仍是隊員 | src src/battle/btl_init.c:287-345 fd2_init_runtime_char_from_base_growth；src src/save/save.c:41-69 fd2_save_runtime_char_to_template；ghidra 0x341E8 | 修改 | 原文沒有寫，補上；存回名單時只保留陣亡旗標 |
| 哈瓦特這一章不列入名單，第 13 章結尾加入 | src src/field/chevt1.c:171-194 fd2_chapter_event_handler_00__ch1_dialog_with_state；src src/field/chend1.c:666-673 fd2_chapter_13_end；ghidra 0x2389F fd2_chapter_13_end | 修改 | 原文沒有寫，補上 |

## L20-32 10:51f372f9001f

commit：c8c84eab3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 筆，共 30 筆紀錄；沒有群組 0 | data FDFIELD.DAT[1]+0x2；data FDFIELD.DAT[1]+0x83-0x38E | 修改 | 原寫「30 個會生成的 spawn 記錄」；其中 7 筆不會出場 |
| 出場紀錄的單位都由開場函式與回合事件放置 | ghidra 0x3289B, 0x328BB, 0x341F2, 0x3425C, 0x342CE, 0x34336, 0x34397；src src/rsrc/rsrc.c:416-452 fd2_load_chapter_battle_data | 修改 | 四名隊員不在出場紀錄中，載入戰場時就放好，所以限定為出場紀錄的單位 |
| 群組 1、2、4、5 的紀錄、單位、等級、數量與 AI 類別 0 | data FDFIELD.DAT[1]+0x83-0x152；data FDFIELD.DAT[1]+0x187-0x270 | 修改 | 原表不分群組，並把不出場的獸人隊長與敵方士兵算進去 |
| 群組 1、2 在開場放置，群組 4 在第 4 回合、群組 5 在第 5 回合敵方行動前放置 | ghidra 0x32899-0x3289B, 0x328B9-0x328BB fd2_chapter_01_init；ghidra 0x342CC-0x342CE fd2_chapter_event_handler_01__ch1_dialog_with_state；ghidra 0x34334-0x34336 fd2_chapter_event_handler_02__ch1_dialog_with_state；data FDFIELD.DAT[1]+0x6-0xB | 修改 | 新增「出場時機」欄 |
| 四個角落的位置 | data FDFIELD.DAT[2]+0x2-0x31；data FDFIELD.DAT[2]+0x3E-0x73；data FDFIELD.DAT[0]+0x0-0x3 | 修改 | 原文沒有寫位置；群組 1 在 (1～6,0～3)，群組 2 與 5 在 (0～4,21～23)，群組 4 在 (19～23,21～23)，地圖 24×24 |
| 群組 2 的一名盜賊離開去報信，開戰時敵人 7 名 | ghidra 0x32915-0x32917 fd2_chapter_01_init；src src/battle/btl_turn.c:311-314 fd2_mark_char_as_dead；data FDTXT.DAT[1]+0x13C-0x1CB | 修改 | 原把單位編號 9 當成角色編號 9，誤寫成悠妮退場 |

## L34-50 12:db498b58958b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 群組 6 是 4 名友軍士兵 (0x44) LV2，第 6 回合友軍行動前從右側進場 | data FDFIELD.DAT[1]+0x271-0x2D8；data FDFIELD.DAT[1]+0xC-0xE；data FDFIELD.DAT[2]+0x74-0x8B；ghidra 0x34395-0x34397 fd2_chapter_event_handler_03__ch1_dialog_with_state | 修改 | 原把單位寫成 0，改成單位編號 0x44，並補上群組與時機 |
| 哈諾是群組 3、哈瓦特是群組 7，等級 1 與 3，依序放置 | data FDFIELD.DAT[1]+0x153-0x186；ghidra 0x341F0-0x341F2, 0x3425A-0x3425C fd2_chapter_event_handler_00__ch1_dialog_with_state；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp | 修改 | 原把 +0x15 的群組編號當成種族（race=7、race=3），把放置群組寫成載入頭像 |
| AI 類別 0 主動接近並攻擊；細節見 battle.md | repo program_info/battle.md | 改成連結 | 原用已不存在的名稱 default_attacker |
| 玩家操作的單位不使用 AI 類別 | src src/battle/btl_ai.c:37-64 fd2_npc_turn_phase_team1；src src/battle/btl_ai.c:92-140 fd2_enemy_turn_phase_team0 | 修改 | 只有友軍與敵方的單位會交給電腦決定行動 |
| 紀錄 23～29 屬群組 11、10，沒有函式放置 | data FDFIELD.DAT[1]+0x2D9-0x38E；ghidra 0x3289B, 0x328BB, 0x341F2, 0x3425C, 0x342CE, 0x34336, 0x34397；repo cut_content/story.md | 改成連結 | 原把三名獸人隊長與四名士兵列為會出場的敵人 |
| 能力數值的位置 | repo assets/enemies.md；repo assets/characters.md | 保留 | |

## L54-71 14:224c88e00bf2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三處寶物的位置、種類與內容 | data FDFIELD.DAT[0]；data FDFIELD.DAT[1]+0x53-0x5B；data FDSHAP.DAT[1]；run 以自己的腳本解地圖格子與圖磚屬性：(7,13) 事件編號 0、屬性 0x20，(3,12) 編號 1、屬性 0x20，(0,10) 編號 2、屬性 0x40 | 修改 | 原只列內容，並把拿不到的寶物列進去；0xC0 的正名是藥草，不是草藥 |
| 寶物表第 12～15 項沒有格子指到 | data FDFIELD.DAT[1]+0x77-0x82；repo cut_content/items.md | 改成連結 | 原把光之杖、光之斧與空寶箱列為地圖寶物，把第 12 項寫成劇情事件觸發點 |
| 擊倒掉落的紀錄與內容 | data FDFIELD.DAT[1]+0x99-0x9B；data FDFIELD.DAT[1]+0xE7-0xE9；data FDFIELD.DAT[1]+0x1B7-0x1B9；data FDFIELD.DAT[1]+0x1EB-0x1ED | 修改 | 原只寫藥草與 1000 元，補上是哪些單位與數量 |
| 盜賊頭目與哈諾的掉落是對話與事件 | data FDFIELD.DAT[1]+0x205-0x207；data FDFIELD.DAT[1]+0x183-0x185；src src/battle/btl_turn.c:1006-1014 fd2_process_battle_drop_entries | 修改 | 原文沒有列出頭目的對話 |

## L73-73 1:3555f7f241d3

commit：c8c84eab3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵人被友軍打倒時，藥草與 1000 元消失 | ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；ghidra 0x15627-0x15652 fd2_execute_ai_physical_attack；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫，補上；接收者不是我方時不發道具與金錢 |
| 這一章的友軍是海防隊士兵與失控的哈瓦特 | ghidra 0x34397；ghidra 0x343F6；data FDFIELD.DAT[1]+0x271-0x2D8 | 修改 | 原文沒有寫，補上 |

## L77-77 1:8d557dda8b47

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章沒有城鎮與商店，新遊戲直接進入開場 | src src/life/main.c:232-242 fd2_main_menu_dispatcher；src src/life/main.c:151-164 main；src src/field/chend1.c:21-27 fd2_chapter_01_end | 修改 | 原列的三家商店是打完第 1 章之後、第 2 章出戰之前的城鎮，屬於第 2 章 |

## L81-86 6:b7410b045861

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵人全滅勝利、索爾陣亡戰敗 | ghidra 0x51B19 data_fd2_chapter_post_action_handler_table；src src/battle/btl_turn.c:358-379 fd2_check_battle_end_condition；repo program_info/field.md | 保留 | |
| 哈諾倒下時哈瓦特改成友軍，由電腦以 AI 類別 0 操作，到這一章結束 | ghidra 0x343EC-0x343F6 fd2_chapter_event_handler_04__ch1_hawat_berserk；src src/field/chevt1.c:368-375 fd2_chapter_event_handler_04__ch1_hawat_berserk；src src/battle/btl_ai.c:37-64 fd2_npc_turn_phase_team1；data FDFIELD.DAT[1]+0x164；data FDTXT.DAT[1]+0xC32-0xCEF | 修改 | 原說暴走來自 AI 的目標已死而失準；哈瓦特由玩家操作時根本不用 AI，類別 0 也不看指定目標，他只是改由電腦操作 |
| 太早過關哈諾不會加入 | src src/field/chevt1.c:171-194 fd2_chapter_event_handler_00__ch1_dialog_with_state；src src/field/chend1.c:21-27 fd2_chapter_01_end；repo program_info/known_bugs.md | 改成連結 | 原只有「加入條件」一句 |
| 這時結尾照常播放對話，哈諾與哈瓦特的台詞顯示成索爾的頭像 | ghidra 0x22F1F fd2_chapter_01_end；src src/dialog/dialog.c:181-193 fd2_display_dialog_scene；src src/battle/btl_turn.c:166-196 fd2_find_char_by_id_or_template；data FDTXT.DAT[1]+0xD52-0x10DF；repo program_info/known_bugs.md | 修改 | 原文沒有寫；第 9 頁兩人的台詞以角色編號 3、1 指定，這時戰場與名單都找不到。依程式推得，沒有實跑 |
| 哈諾在之後許多章的台詞也顯示索爾的頭像；第 8 章結尾起有幾段過場走錯人 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫，補上；這一章的結尾沒有過場，走錯人不在這一章發生 |
| 第 3～6 回合登場的單位都照固定的步數走進場，停下的格子有人時會疊在一起 | repo program_info/known_bugs.md；ghidra 0x3438E-0x3439F fd2_chapter_event_handler_03__ch1_dialog_with_state；ghidra 0x341F0-0x3427A fd2_chapter_event_handler_00__ch1_dialog_with_state；src src/field/chevt1.c:226-289 fd2_chapter_event_handler_02__ch1_dialog_with_state；ghidra 0x13930-0x13988 fd2_cutscene_event_trigger；data FDFIELD.DAT[2]+0x32-0x8B | 改成連結 | 原只寫第 6 回合的士兵；第 3～5 回合登場的單位會先找空格，但走位同樣不檢查終點 |
| 友軍攻擊敵人時偶爾讓敵人連升數級；這一章的起因是我方最後一次行動打傷敵人後被反擊打倒 | ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack；ghidra 0x1E2D6-0x1E2F2 fd2_process_xp_and_level_up_for_char；ghidra 0x10FDD fd2_init_runtime_char_for_battle；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫，補上。這一章的友軍是海防隊士兵與失控的哈瓦特，AI 類別都是 0，會攻擊。推論：正本的另一個起因是等級已滿，隊員在第 1 章練不到上限，所以沒有寫 |
| 章名「孤島」在遊戲中看不到 | data FDTXT.DAT+0x1878-0x187D；ghidra 0x30545 fd2_render_save_slot_grid；src src/gfx/rndmenu.c:657-692 fd2_render_save_slot_grid；src src/field/chend1.c:21-27 fd2_chapter_01_end；repo cut_content/story.md | 改成連結 | 原文沒有寫，補上 |
| 第 3 回合由最後一個能行動的單位打倒最後一名敵人時，哈諾仍會登場並加入 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；data FDFIELD.DAT[1]+0x3-0x5 | 改成連結 | 原文沒有寫，補上；登場的事件在檢查結束碼之前執行。依 asm，沒有實跑 |
| 哈瓦特先倒下時，哈諾倒下時他仍會說這裡有他擋著 | repo program_info/known_bugs.md；ghidra 0x343E2-0x34421 fd2_chapter_event_handler_04__ch1_hawat_berserk；ghidra 0x12C99-0x12CA0 fd2_find_char_by_id_or_template；data FDTXT.DAT[1]+0xC32-0xCEF | 改成連結 | 原文沒有寫，補上；事件函式不檢查哈瓦特是否倒下 |

## L92-101 7:72d9f3351b41

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的位址與大小 | ghidra 0x3231B-0x32974 fd2_chapter_01_init；ghidra 0x22EF6-0x22F36 fd2_chapter_01_end | 修改 | 開場的大小原寫「最大 init handler」，改成實際的 1626 bytes；勝敗判定與音樂的列刪去，正本在別處 |
| 三張地圖依序載入，換地圖時先改章節編號再初始化 | ghidra 0x32326-0x32330, 0x3252E-0x32538, 0x327EB-0x3281D fd2_chapter_01_init；src src/battle/btl_init.c:25-44 fd2_init_battle_state_for_chapter | 修改 | 原以 Phase A～D 稱呼；改成地圖與場景的名稱 |
| 鏡頭、過場、對話三個函式的意義 | src src/field/chinit.c:52-188 fd2_chapter_01_init；src src/field/chtrans.c:50-110 fd2_cutscene_event_trigger；repo program_info/field.md | 改成連結 | 原在「Cutscene events」一節解釋腳本格式，正本在 field.md |

## L103-118 12:cc57832f18e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 群組 0 的 21 個單位：國王、皇后、兩個索爾、亞雷斯、8 名士兵、8 名騎兵 | data FDFIELD.DAT[97]+0x83-0x2A4；src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data | 修改 | 原文沒有寫出場單位，補上 |
| 步驟 1～3：鏡頭、過場 0x63、往上走 15 與 13 格、第 0、1 頁、音樂淡出、過場 0x64 變暗 | ghidra 0x32335-0x323FD fd2_chapter_01_init；ghidra 0x63493-0x6349C；data FDTXT.DAT[33]+0xC-0x64F | 修改 | 原把暗化的旗標寫成 cutscene_event_state，補上走動的人與方向 |
| 步驟 4：不重新載入，移到 (0,0x2B)，循環播放第 0x0B 號音樂 | ghidra 0x32407-0x3241F fd2_chapter_01_init；src src/field/chinit.c:78-80 fd2_chapter_01_init | 保留 | |
| 地點是戶外 | data FDFIELD.DAT[96]；data FDSHAP.DAT[64]；run 以自己的腳本拼出第 96 筆地圖第 43～50 列，是草地與山崖 | 修改 | 原稱 Phase B，沒有寫地點 |
| 步驟 5～9：過場 0x65～0x69 與第 2～5 頁 | ghidra 0x32424-0x32524 fd2_chapter_01_init；ghidra 0x6349D-0x634D1；data FDTXT.DAT[33]+0x650-0xBCB | 修改 | 頁與過場的配對原來就正確，補上每一步在做什麼 |

## L120-131 10:defd0d5fd3c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有群組 0，另有不出場的單位 | data FDFIELD.DAT[94]+0x83-0x38E；repo cut_content/story.md | 改成連結 | 原文沒有寫，補上 |
| 步驟 10～12：群組 1 是索爾與亞雷斯，過場 0x5A～0x5C 與第 0～2 頁 | ghidra 0x32547-0x32604 fd2_chapter_01_init；data FDFIELD.DAT[94]+0x83-0xB6；data FDFIELD.DAT[95]+0x2-0xD；ghidra 0x633A0-0x633D2；data FDTXT.DAT[32]+0x16-0x1A7 | 修改 | 原只列編號，補上人物與動作 |
| 步驟 13、14：群組 3 是倒地的人與蓋亞，第 3 頁、過場 0x5D、第 4 頁 | ghidra 0x3260E-0x32683 fd2_chapter_01_init；data FDFIELD.DAT[94]+0xB7-0xEA；ghidra 0x633D3-0x63407；data FDTXT.DAT[32]+0x1A8-0x23B | 修改 | 同上 |
| 步驟 15：單位 2 離場，群組 5 在同一格放悠妮，第 5 頁 | ghidra 0x32690-0x326C3 fd2_chapter_01_init；data FDFIELD.DAT[94]+0xEB-0x104；data FDFIELD.DAT[95]+0xE-0x1F；data FDTXT.DAT[32]+0x23C-0x27B | 修改 | 原寫「移除 cutscene 角色」，補上是誰 |
| 推論：倒地的人（0x4B）是昏倒的悠妮 | infer 兩張地圖小圖的髮色與服裝相同，一躺一站，而且在同一格 (5,0x2C) 直接換成悠妮；data FDICON.B24+0x596CF-0x59875；data FDICON.B24+0xCB73-0xCD10；data FDFIELD.DAT[95]+0xE-0x1F；run 以自己的腳本解出 FDICON.B24 第 900～902 與 108 張圖 | 修改 | 原文沒有寫，補上並標明是推論；遊戲文字沒有寫明 |
| 步驟 16、17：過場 0x5E～0x61 與第 6～9 頁，音樂淡出，過場 0x62 變暗 | ghidra 0x326D5-0x327E1 fd2_chapter_01_init；ghidra 0x63408-0x63492；data FDTXT.DAT[32]+0x27C-0x7E7 | 修改 | 同步驟 10 |

## L133-141 8:f2df68ea231f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步驟 18：四人依序加入名單後載入戰場 | ghidra 0x327EB-0x3281D fd2_chapter_01_init | 修改 | 原說悠妮稍後標成未上場 |
| 步驟 19：過場 0 與第 0 頁 | ghidra 0x3282C-0x3286E fd2_chapter_01_init；ghidra 0x62980-0x6299A；data FDTXT.DAT[1]+0x18-0x13B | 修改 | 補上動作 |
| 步驟 20、21：鏡頭 (0,0) 與 (0,0x0F)，閃光放出群組 1、2，過場 1、2，第 1 頁 | ghidra 0x3288D-0x328EC fd2_chapter_01_init；ghidra 0x6299B-0x629D0；src src/anim/aniui.c:647-700 fd2_animate_party_addition_with_appear_effect | 修改 | 原漏了兩次鏡頭移動，也沒有寫是盜賊 |
| 步驟 22：過場 5 讓單位 9 離開並離場 | ghidra 0x3290B-0x32917 fd2_chapter_01_init；ghidra 0x62A01-0x62A05；data FDFIELD.DAT[1]+0x105-0x11E | 修改 | 原寫「悠妮退場」；參數是單位編號，單位 9 是群組 2 的第二名盜賊 |
| 步驟 23、24：第 2 頁、朝向、游標、金錢 | ghidra 0x32933-0x32969 fd2_chapter_01_init；data FDTXT.DAT[1]+0x1CC-0x485 | 保留 | |

## L145-149 4:e810f8ace73d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 9 頁、存回名單、章節改成 1 | ghidra 0x22F00-0x22F36 fd2_chapter_01_end；src src/save/save.c:34-70 fd2_save_runtime_char_to_template；data FDTXT.DAT[1]+0xD52-0x10DF | 保留 | |
| 沒有過場與新角色，不檢查哈諾 | src src/field/chend1.c:21-27 fd2_chapter_01_end | 修改 | 補上不檢查哈諾 |

## L153-165 12:2edf7e907274

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 筆共 12 頁 | data FDTXT.DAT[1]+0x0-0x17 | 保留 | |
| 第 0～2 頁在開場、第 9 頁在結尾 | ghidra 0x32866-0x3286E, 0x328E4-0x328EC, 0x3294A-0x32952 fd2_chapter_01_init；ghidra 0x22F17-0x22F1F fd2_chapter_01_end | 保留 | |
| 第 11、3、4、5、6 頁由回合事件顯示 | ghidra 0x34240-0x34248, 0x3429E-0x342A6 fd2_chapter_event_handler_00__ch1_dialog_with_state；ghidra 0x3430B-0x34313 fd2_chapter_event_handler_01__ch1_dialog_with_state；ghidra 0x34373-0x34375 fd2_chapter_event_handler_02__ch1_dialog_with_state；ghidra 0x343DB-0x343DD fd2_chapter_event_handler_03__ch1_dialog_with_state | 修改 | 原只說「其餘各頁由回合事件引用」 |
| 第 7 頁由事件 0x04、第 8 頁由頭目的掉落物顯示 | ghidra 0x34411-0x34419 fd2_chapter_event_handler_04__ch1_hawat_berserk；data FDFIELD.DAT[1]+0x205-0x207；src src/battle/btl_turn.c:1009-1013 fd2_process_battle_drop_entries | 修改 | 同上；這兩頁不是回合事件 |
| 第 10 頁不會顯示 | src src/field/chinit.c:52-188 fd2_chapter_01_init；src src/field/chevt1.c:171-375；src src/field/chend1.c:21-27 fd2_chapter_01_end；repo cut_content/story.md | 改成連結 | 原把它算進回合事件引用的頁 |

## L167-175 8:77cef338ab31

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 序章全文的位置 | repo assets/text/endgame_text.md | 改成連結 | 原只說另引用第 33、32 筆 |
| 第 33 筆第 0～5 頁的顯示處 | ghidra 0x32382, 0x323CB, 0x3244D, 0x32488, 0x324C3, 0x324FE fd2_chapter_01_init | 保留 | |
| 第 32 筆第 0～9 頁的顯示處 | ghidra 0x32586, 0x325C1, 0x325FC, 0x32643, 0x3267E, 0x326C3, 0x326FE, 0x32739, 0x32774, 0x327AF fd2_chapter_01_init | 保留 | |
| 第 32 筆第 10 頁不會顯示 | data FDTXT.DAT[32]+0x7E8-0x89B；ghidra 0x327A7-0x327EB fd2_chapter_01_init；repo cut_content/story.md | 改成連結 | 原文沒有寫，補上 |

## L179-188 9:eda4c80c5cba

commit：c8c84eab3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四項回合事件的回合、時機與編號；沒有踩格事件 | data FDFIELD.DAT[1]+0x3-0x52；repo program_info/field.md | 修改 | 原把 phase 1 寫成「玩家回合結束」、0 寫成「敵方回合開始」，改用各方行動前的說法 |
| 事件 0x00，包含鏡頭移到 (5,8)（0x341FA） | ghidra 0x341DB-0x342B4 fd2_chapter_event_handler_00__ch1_dialog_with_state；ghidra 0x62A1B-0x62A3C；ghidra 0x51B91 data_fd2_chapter_event_handler_table | 修改 | 補上兩次放置的群組與單位編號，以及鏡頭位置 |
| 兩人從第 4 回合起可以操作 | src src/battle/btl_init.c:93-250 fd2_init_runtime_char_for_battle；src src/battle/btl_ai.c:37-64 fd2_npc_turn_phase_team1 | 修改 | 原文沒有寫；兩人是我方單位，在第 3 回合我方行動之後才登場 |
| 事件 0x01 | ghidra 0x342B5-0x3431C fd2_chapter_event_handler_01__ch1_dialog_with_state；ghidra 0x629D1-0x629EF | 保留 | |
| 事件 0x02 | ghidra 0x3431D-0x34376 fd2_chapter_event_handler_02__ch1_dialog_with_state；ghidra 0x629F0-0x62A00 | 保留 | |
| 事件 0x03 | ghidra 0x34377-0x343E1 fd2_chapter_event_handler_03__ch1_dialog_with_state；ghidra 0x62A06-0x62A1A；data FDFIELD.DAT[2]+0x74-0x8B | 修改 | 原寫「portrait race=6 swap」，實際是放置群組 6 |
| 事件 0x04 與頭目的第 8 頁 | ghidra 0x343E2-0x34421 fd2_chapter_event_handler_04__ch1_hawat_berserk；data FDFIELD.DAT[1]+0x183-0x185；data FDFIELD.DAT[1]+0x205-0x207 | 修改 | 原只在「特殊機制」說明事件 0x04，沒有寫第 8 頁 |

## L194-692 477:fff6fb35cc7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_01.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_01.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 序章共 Phase A～D 四段，多數章節只有正式戰鬥段 | src src/field/chinit.c:52-188 fd2_chapter_01_init | 刪除 | 原在「特殊機制」；內容併入開場函式的步驟 |
| 索爾的英文名 Lan | repo assets/proper_nouns.md | 刪除 | 原在「加入角色」；這是以前的暫用寫法，識別字是 SOL |
| 哈瓦特以 ai_target_id = 1 保護哈諾，哈諾死後目標失效而暴走 | data FDFIELD.DAT[1]+0x83-0x38E；src src/include/field.h:80-91 | 刪除 | 原在「特殊機制」；+0x02 是 AI 類別 5 要拿的寶物編號，不是角色，30 筆中 29 筆都是 1 |
| 三個 AI 欄位搬到戰鬥資料的位置與數值 | src src/battle/btl_init.c:93-250 fd2_init_runtime_char_for_battle | 刪除 | 原在「特殊機制」；與保護行為無關，欄位的正本是 fdfield.md |
| 第 1 章的三家商店清單 | src src/life/main.c:151-164 main | 刪除 | 原在「商店」；屬於第 2 章出戰前的城鎮 |
| 勝敗判定函式與回合音樂的表列、Post-action handler 一節 | repo program_info/field.md；repo program_info/audio.md | 刪除 | 原在「Handler 流程」；正本是 field.md 與 audio.md |
| char_id 初始化序列、Cutscene events 兩節 | src src/field/chinit.c:52-188 fd2_chapter_01_init | 刪除 | 內容寫進開場的步驟，不再另列；其中過場 0～5「多章共用」也不對，第 1 章的腳本只在這一章使用 |
| 檔案含第 31 筆紀錄、索引算法與大小 | data FDFIELD.DAT[1]；repo resource_info/fdfield.md | 刪除 | 原在「FDFIELD event script」；正本是 fdfield.md |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；第 1 章的 chapter_id 是 0"
file = "FDTXT.DAT"
entry = 1
heading = "對話"
block = 'Page (?P<page>\d+)'
```

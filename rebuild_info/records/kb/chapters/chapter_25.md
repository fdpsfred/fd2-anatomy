# chapters/chapter_25.md

判斷者：agent
commit：8fa9f9fec

## L3-4 2:59e4f16ad8a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 飛行岩著陸在惡魔之山的熔岩洞窟，聖寇拉斯正與火魔神對峙 | data FDTXT.DAT[25]；data FDTXT.DAT[24] | 修改 | 原稱「著陸火焰之谷熔岩洞窟，與聖寇拉斯會師對抗火魔神」；補上他們到達之前兩人已在對峙 |
| 戰後得知通往古代人遺跡的通道，亞齊梅吉加入並帶路 | data FDTXT.DAT[25] | 保留 |  |

## L8-16 7:54b22734635c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 聖寇拉斯開戰時就在場、由玩家操作，結尾加入名單 | data FDFIELD.DAT[73]+0x83-0x9C；ghidra 0x24E6A-0x24E6C fd2_chapter_25_end | 修改 | 原只寫結尾加入，沒有寫戰鬥中就由玩家操作 |
| 聖寇拉斯在戰場上的成長與道具會保留 | ghidra 0x24E6C-0x24E74 fd2_chapter_25_end；src src/save/save.c:34-70 fd2_save_runtime_char_to_template | 修改 | 原只寫「進入 template」，沒有寫對玩家的意義 |
| 聖寇拉斯陣亡就戰敗 | ghidra 0x20B23-0x20B31 fd2_chapter_25_post_action | 保留 |  |
| 亞齊梅吉在寫回之後才加入，用基礎表的數值，從此在隊伍名單中 | ghidra 0x24E74-0x24E7B fd2_chapter_25_end；ghidra 0x237C8；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth | 修改 | 原稱「不被 template 保留」「屬 runtime-only」「可能由第 26 章重新初始化」，都不對：這個函式直接把他加到隊伍名單的最後 |
| 兩人的數值 | repo assets/characters.md | 改成連結 | 原寫職業名稱 |

## L20-30 8:33afd6984cfb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 73 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[73]+0x02；data FDFIELD.DAT[73]+0x83-0x79E | 修改 | 原稱「55 個會生成的 spawn 記錄」 |
| 群組 0 載入時放置，群組 1 由事件 0x38 放置，群組 2 由結尾函式放置 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x3549D-0x3549F fd2_chapter_event_handler_38__ch25_reinforcement；ghidra 0x24E2F-0x24E31 fd2_chapter_25_end；data FDFIELD.DAT[73]+0x83-0x618 | 修改 | 原沒有分群組，並稱有「各回合援軍波次」；援軍只有第 6 回合的一批 |
| 亞齊梅吉列為敵方，只在戰後出來說話 | data FDFIELD.DAT[73]+0x5FF-0x618；ghidra 0x24E31 fd2_chapter_25_end | 修改 | 原把他列在敵人表中，讀起來像戰鬥中的敵人 |
| 紀錄 55～69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[73]+0x619-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱「race_id 0xFF 保留記錄」；0xFF 是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單的 C023 |
| AI 類別的意義 | repo program_info/battle.md；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫 aggressive_physical、defensive_kiter 等舊名稱，不是現行的類別名稱 |
| 類別 3 的目標是聖寇拉斯 | data FDFIELD.DAT[73]+0x268-0x269；run 自寫腳本逐筆解出，14 名龍人的 +0x12 都是 0x1A | 修改 | 原文沒有寫 |
| 0x80 的作用 | src src/battle/btl_aisc.c:171-224 fd2_score_item_candidate | 修改 | 原文沒有寫 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L32-63 26:b979dc25bd65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三張表各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[73]+0x83-0x618；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 敵人的等級與總數原本正確；友軍 14 名原寫「龍劍士」，單位名稱是龍人 (0x49)。原漏列由玩家操作的聖寇拉斯 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[73]+0x01；ghidra 0x1100B | 修改 | 原寫成 chars[0x10] 與 char 0x11，容易與角色編號混淆 |

## L67-87 18:c1e1cf526c59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶箱的位置與內容 | data FDFIELD.DAT[72]；data FDFIELD.DAT[73]+0x56-0x67；data FDSHAP.DAT[49]；run 自寫腳本掃過 25×53 格，有寶物屬性的是這六格與 (10,0) | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 六個寶箱都走得到 | data FDFIELD.DAT[72]；data FDFIELD.DAT[74]；data FDSHAP.DAT[49]；ghidra 0x61646-0x61889；run 自寫腳本從我方出場位置以一般隊員走得進的地形搜尋，六格都到得了 | 修改 | 原文沒有寫 |
| 寶物 0 在 (10,0)，是插在地上的劍 | data FDFIELD.DAT[72]+0x2C-0x2F；data FDSHAP.DAT[48]；data FDSHAP.DAT[49]+0xC0-0xC7 | 修改 | 原文沒有列這個寶物；圖磚 48 畫的是劍，49 是劍拔走後的地面 |
| 六筆掉落物的單位與內容 | data FDFIELD.DAT[73]+0x83-0x618；run 自寫腳本逐筆解出 +0x16 的掉落物，其餘都是 0xFF | 修改 | 原只列種類，並把友軍身上的 15000 元寫成打倒敵人可得；也沒有寫兩筆對話 |

## L91-92 2:94e96e1c2260

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出戰前沒有城鎮與商店，只詢問要不要記錄戰況 | ghidra 0x526D1；src src/field/chtrans.c:372-407 | 修改 | 原稱「battle 章，不走 intro 商店選單」 |
| 城鎮資料是空白的 | repo cut_content/story.md | 改成連結 | 原文沒有寫 |

## L96-110 15:eb772bbc6fe4

commit：803f4e096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20B1E-0x20B3B fd2_chapter_25_post_action；ghidra 0x51B79 data_fd2_chapter_post_action_handler_table | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 只打倒火魔神不會過關 | ghidra 0x20B1E fd2_chapter_25_post_action；ghidra 0x205C9-0x206C3 fd2_check_battle_end_condition | 修改 | 原稱火魔神為 boss，沒有說明 |
| 四種敵人的法術 | data FDFIELD.DAT[73]+0xC4-0xC7；data FDFIELD.DAT[73]+0x31A-0x31D；data FDFIELD.DAT[73]+0x3EA-0x3ED；data FDFIELD.DAT[73]+0x4BA-0x4BD；data FDFIELD.DAT[73]+0x522-0x525；run 自寫腳本解出法術位元：龍人法師 0x0C001200，惡魔與大惡魔 0x40，地獄騎士 0x10000，火魔神 0x08 | 修改 | 原文沒有寫 |
| 各法術的施放次數 | repo assets/spells.md；ghidra 0x61B99-0x61BA2, 0x61C7F-0x61C88, 0x61C93-0x61CA6, 0x61D33-0x61D3C | 修改 | 原文沒有寫。MP 是係數乘以等級：龍人法師 720，火魔神 475，惡魔 70，大惡魔 78，地獄騎士 68；咒殺術要 30，天火術 42，轟雷術 30，神恩術 40 |
| 咒殺術打我方或友軍單位，沒有魔法抗性時約 900～1000 點，龍劍士約 720～800 點 | src src/battle/btl_aisc.c:326-339 fd2_ai_score_offensive_spell；ghidra 0x1C7A8-0x1C7BC fd2_calc_magic_damage；ghidra 0x51F96-0x52005；repo assets/spells.md；repo assets/jobs.md | 修改 | 原文沒有寫。敵方施法的目標是所有不是敵方的單位；龍劍士在抗性表的值是 8，999 × 8 / 10 = 799，實際 719～798 |
| 友軍龍人只會一般攻擊，各帶一瓶神聖之水；龍人剩一半以下、相鄰的我方單位剩三分之一以下時可能使用 | data FDFIELD.DAT[73]+0x257-0x270；data FDFIELD.DAT[73]+0x52F-0x5FE；src src/battle/btl_aisc.c:171-224 fd2_score_item_candidate；src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use | 修改 | 原文沒有寫。剩一半以下得 3 分，剩三分之一以下得 8 分（0x158B9～0x15927），達到 6 分才可能使用；龍人有 0x80，分數乘 3，所以一半以下就夠。對象是不屬於敵方的單位（0x15849～0x1584E 不反轉對象） |
| 開場有地震演出的只有這一章 | ghidra 0x339F5, 0x33A1E, 0x33A47, 0x33A70 fd2_chapter_25_init；run 搜尋 src/ 中 `fd2_animate_screen_shake` 的呼叫處，只有第 23 章結尾、本章開場與第 29 章結尾 | 修改 | 原稱「FD2 唯一在 init 階段自製程式化 cutscene + sfx 的章節」；確定的只有畫面震動，其他呼叫者是第 23、29 章的結尾 |
| 敵人死於中毒時沒有掉落物，第 4 頁也不顯示 | repo program_info/known_bugs.md；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 敵人被友軍打倒時沒有道具與金錢 | repo program_info/known_bugs.md；ghidra 0x1AB95-0x1AB9C, 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries | 改成連結 | 原文沒有寫；本章有會攻擊的友軍 |
| 友軍的攻擊使敵人升級 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 友軍龍人身上的 15000 元拿不到 | repo program_info/known_bugs.md；data FDFIELD.DAT[73]+0x2BB-0x2BD | 改成連結 | 原把 15000 元列為打倒敵人可得 |
| 龍人法師在三種評分相同時不行動 | repo program_info/known_bugs.md；data FDFIELD.DAT[73]+0xB7-0xD0 | 改成連結 | 原文沒有寫；龍人法師裝備龍之杖 (0x3C)，又會攻擊法術 |
| 巴拿羅西亞不在隊伍時，第 2 頁的頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[25] | 改成連結 | 原文沒有寫；其他說話的隊員都是無條件加入的 |
| 龍人援軍出場之前就過關時，亞齊梅吉不會走進場 | repo program_info/known_bugs.md；ghidra 0x63173-0x63177 | 改成連結 | 原文沒有寫；腳本移動的是寫死的單位 0x46 |

## L114-127 12:2640b0f9ea75

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 火龍站在 (10,0)，不移動也不主動攻擊 | data FDFIELD.DAT[73]+0x9D-0xB6；data FDFIELD.DAT[74]+0x08-0x0D；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher | 修改 | 原文沒有寫；AI 類別 8 直接返回 |
| 索爾在 (10,1) 完成行動才觸發，只限索爾 | data FDFIELD.DAT[73]+0x33-0x34；data FDFIELD.DAT[72]+0x90-0x93；ghidra 0x13A74-0x13A95 fd2_check_tile_event_post_action；ghidra 0x18B01-0x18B0C fd2_player_action_menu_loop；ghidra 0x353F3-0x353F8 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 原稱「領主首次踩上 gated tile」就觸發；觸發方式是 1，要在格子上完成行動 |
| (10,1) 四周索爾都走不進去，要靠傳送 | data FDFIELD.DAT[72]；data FDSHAP.DAT[49]；ghidra 0x61646-0x61889；ghidra 0x116A2-0x11709 fd2_wait_for_action_target_input；run 自寫腳本查出 (10,1) 是地形類別 0，(9,1) 與 (10,2) 是 1，(10,0) 與 (11,1) 是 5 | 修改 | 原文沒有寫 |
| 誰能傳送 | repo assets/spells.md；repo assets/characters.md；repo assets/items.md | 改成連結 | 原文沒有寫 |
| 火龍攻擊索爾一次、索爾反擊，火龍倒下才得到炎龍劍，否則可以再觸發 | ghidra 0x35403-0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x5274B；src src/anim/anicine.c:354-590 fd2_play_full_combat_cinematic | 修改 | 原稱「觸發對 char 0x11 的 scripted 戰鬥」，沒有寫攻擊的一方是火龍，也沒有寫獎勵與可以重複 |
| 沒有經驗值 | ghidra 0x35478 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 原文沒有寫 |
| 火龍的 HP、AP、DP | ghidra 0x61C61-0x61C6A；data FDFIELD.DAT[73]+0x9D-0xB6；repo assets/items.md | 修改 | 原文沒有寫。係數 80、20、10 乘以等級 16，再加火燄的 AP 350 與龍鱗的 DP 260 |
| 火龍已被敵人打倒時仍會說話並攻擊，然後索爾得到炎龍劍 | repo program_info/known_bugs.md；ghidra 0x353F3-0x3544E fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；src src/field/chevt2.c:383-402 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 改成連結 | 原文沒有寫；攻擊之前沒有檢查火龍是否倒下，成因寫在正本 |
| 道具欄已滿時選擇不丟，炎龍劍就沒有了 | src src/battle/btl_turn.c:891-1016 fd2_process_battle_drop_entries；ghidra 0x35455-0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 原文沒有寫；事件在交出道具之前就標記為用過 |
| 當回合最後一個能行動的單位觸發的事件會遺失 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 寶物 0 的短劍正常遊玩拿不到 | data FDFIELD.DAT[73]+0x53-0x55；data FDFIELD.DAT[72]+0x2C-0x2F；data FDSHAP.DAT[49]+0xC0-0xC3；ghidra 0x61646-0x61889；ghidra 0x11706-0x11709 fd2_wait_for_action_target_input | 修改 | 原文沒有寫。地形類別 5，每個職業的花費都是 20，傳送也不能選花費 20 的格子 |
| 標記為已取走之後換成劍已經拔走的圖 | ghidra 0x12263-0x122D0 fd2_tick_tile_event_animations；ghidra 0x35455-0x35458 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；data FDSHAP.DAT[48] | 修改 | 原文沒有寫 |

## L133-139 6:10ba8bda5ce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x3396A-0x33AAD fd2_chapter_25_init；ghidra 0x51DD1 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x24DF2-0x24E7F fd2_chapter_25_end；ghidra 0x51E49 data_fd2_chapter_end_handler_table | 保留 |  |
| 結尾函式最後跳進第 11 章與第 4 章的結尾函式 | ghidra 0x24E7B fd2_chapter_25_end；ghidra 0x237C8-0x237D0 fd2_chapter_11_end；ghidra 0x231F2-0x231F8 fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L143-152 9:f8fc6ed712dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個步驟的順序與參數 | ghidra 0x33974-0x33AA9 fd2_chapter_25_init | 保留 |  |
| 音效庫是 FDOTHER.DAT 第 0x58 筆 | ghidra 0x33983-0x33994 fd2_chapter_25_init | 保留 |  |
| 震動每 20 毫秒一個影格，前三次 20 個影格，第四次 60 個影格 | ghidra 0x24B93-0x24BD9 fd2_animate_screen_shake；ghidra 0x339F3, 0x33A1C, 0x33A45, 0x33A6E fd2_chapter_25_init | 修改 | 原稱「強度」0x14 與 0x3C；參數是格數，幅度固定是 1 列。原稱每次之間都等 600ms，第四次之後不等 |
| 視窗移到 (5,0) 時看得到火魔神與地獄騎士 | data FDFIELD.DAT[74]+0xF8-0x115；ghidra 0x33999-0x3399D fd2_chapter_25_init | 修改 | 原文沒有寫 |
| 各頁的內容 | data FDTXT.DAT[25] | 修改 | 原文沒有寫 |
| 沒有過場走位 | src src/field/chinit.c:1094-1121 fd2_chapter_25_init | 保留 |  |

## L156-164 9:9b4f17e0c24b

commit：803f4e096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九個步驟的順序與參數 | ghidra 0x24DFC-0x24E7B fd2_chapter_25_end；ghidra 0x237C8-0x237D0 fd2_chapter_11_end；ghidra 0x231F2 fd2_chapter_04_end | 保留 |  |
| 亞齊梅吉放在 (10,24)，有單位時放在最近的空格，往上走 4 格 | data FDFIELD.DAT[74]+0x146-0x14B；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle；ghidra 0x63173-0x63177 | 修改 | 原只寫腳本編號 0x4B；腳本是 1 組、4 格、單位 0x46 往上 |
| 各頁的內容 | data FDTXT.DAT[25] | 修改 | 原文沒有寫 |

## L168-179 11:a6e1b178b455

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 25 筆，共 8 頁 | data FDTXT.DAT[25]+0x00-0x0F | 保留 |  |
| 第 0、5 頁由事件顯示 | ghidra 0x3541F-0x35427 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x354C8-0x354D0 fd2_chapter_event_handler_38__ch25_reinforcement | 修改 | 原表漏列，只寫在導言 |
| 第 1、2、6、7 頁由開場與結尾函式顯示 | ghidra 0x339BC-0x339C4, 0x33A8F-0x33A97 fd2_chapter_25_init；ghidra 0x24E13-0x24E1B, 0x24E5A-0x24E62 fd2_chapter_25_end | 保留 |  |
| 第 3、4 頁是聖寇拉斯與火魔神的掉落物，死於中毒時不顯示 | data FDFIELD.DAT[73]+0x99-0x9B；data FDFIELD.DAT[73]+0x52B-0x52D；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原稱「不由任何 ch25 handler 或 post-action 引用」，沒有寫出顯示的途徑 |

## L183-191 7:77bf05ae8d04

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個回合事件與一個踩格事件，寶物與掉落物都不觸發事件 | data FDFIELD.DAT[73]+0x03-0x82；data FDFIELD.DAT[73]+0x83-0x618；run 自寫腳本解出三張表與掉落物，種類只有 0、1、3 | 修改 | 原只列回合事件，漏列踩格事件 0x37 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 end_of_player_turn 稱呼觸發時機 |
| 事件 0x37 的內容 | data FDFIELD.DAT[73]+0x33-0x34；ghidra 0x353F3-0x35478 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x51C6D data_fd2_chapter_event_handler_table | 修改 | 原稱第 0 頁是「火魔神被打擾的睡眠對白」；說話的是火龍，單位 0x11 |
| 事件 0x38 的時機與內容 | data FDFIELD.DAT[73]+0x03-0x05；ghidra 0x35491-0x354D8 fd2_chapter_event_handler_38__ch25_reinforcement；ghidra 0x63160-0x63172；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle | 修改 | 原只稱「對話事件」；它還放置 8 名龍人並播放走位 |
| 龍人停下的格子有人時會疊在同一格 | repo program_info/known_bugs.md；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle；ghidra 0x13930-0x13988 fd2_cutscene_event_trigger；ghidra 0x63160-0x63172；data FDFIELD.DAT[74]+0x116-0x145 | 改成連結 | 原把成因與停下的八格都寫在這裡，正本已經有，只留現象與連結 |
| (14,47) 是第 9 名隊員的出場位置 | data FDFIELD.DAT[74]+0x1D6-0x1DB；data FDFIELD.DAT[73] | 修改 | 原文沒有寫，補上 |

## L195-431 222:c490cc0589a5

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_25.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_25.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」「Cutscene events」與「DAT resources loaded」三節 | ghidra 0x33974-0x33AA9 fd2_chapter_25_init；ghidra 0x24DFC-0x24E7B fd2_chapter_25_end | 刪除 | 內容已寫在開場與結尾函式的步驟裡 |
| 「Save-split 加入」一項 | ghidra 0x24E6C-0x24E7B fd2_chapter_25_end | 刪除 | 結論錯誤，正確的說法已寫在「加入角色」 |
| 「Turn 6 dialog event」與「Init 從 page 1 開始」兩項 | ghidra 0x35427 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 刪除 | 與「事件」和「對話頁的來源」重複 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言，含「亞奇梅吉」是名稱變體的說明 | repo assets/names.md | 刪除 | 頁的來源與上面的表重複；名稱變體的正本是 names.md |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 24"
file = "FDTXT.DAT"
entry = 25
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

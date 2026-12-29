# chapters/chapter_26.md

判斷者：agent
commit：8fa9f9fec

## L3-4 2:5c22cb889be7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 通道是古代人所造，惡魔族之王禁止族人進入；機甲兵把眾人當成入侵者 | data FDTXT.DAT[26] | 修改 | 原只寫「通過古代人禁地通道」，依第 0 頁對話寫明 |
| 頭部打開的機甲兵渥德，裝回控制中樞就成為同伴 | data FDTXT.DAT[26]；ghidra 0x356F4-0x35819 fd2_chapter_event_handler_3d__ch26_ward_recruit | 修改 | 原稱「悠妮喚醒廢棄機甲兵」；喚醒靠控制中樞，悠妮回答的是啟動之後的詢問 |
| 戰後亞齊梅吉逼問悠妮，眾人繼續前往黃金城 | data FDTXT.DAT[26] | 修改 | 原文沒有寫；原句的「選 1 件最強武器」移到寶物一節 |

## L8-13 5:425841451d9c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 渥德在 (1,45) 出場並立刻加入，由玩家操作 | ghidra 0x357E4-0x357F0 fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDFIELD.DAT[76]+0x76B-0x784；data FDFIELD.DAT[77]；src src/battle/btl_init.c:93-258 fd2_init_runtime_char_for_battle | 修改 | 原只寫「通道內 tile event」，沒有寫位置 |
| 條件是持有控制中樞的隊員在 (1,46) 完成行動，不限人，道具用掉 | ghidra 0x356F4-0x35752 fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDFIELD.DAT[76]+0x37-0x38；data FDFIELD.DAT[75]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子 | 修改 | 原稱「悠妮輸入啟動碼」；程式只檢查行動的單位有沒有道具 0xD0 |
| 控制中樞在第 17 章的寶箱 | repo chapters/chapter_17.md；data FDFIELD.DAT[49]+0x56-0x58 | 改成連結 | 原文沒有寫道具從哪裡來 |
| 50 級、衝擊手臂、特殊裝甲 | data FDFIELD.DAT[76]+0x76B-0x784 | 修改 | 原文沒有寫 |
| 等級、裝備與陣亡狀態會寫回隊伍名單 | src src/save/save.c:34-70 fd2_save_runtime_char_to_template；ghidra 0x25042 fd2_chapter_26_end | 修改 | 原文沒有寫；加入時名單上是 25 級的資料，過關時被戰場上的紀錄整筆蓋過 |

## L17-28 9:0d450c3defbf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 76 筆，共 70 筆 | data FDFIELD.DAT[76]+0x02；data FDFIELD.DAT[76]+0x83-0x79E | 修改 | 原稱「69 個會生成的 spawn 記錄」都是敵人；其中紀錄 68 是我方的渥德 |
| 群組 0 載入時放置，群組 1 由事件 0x3D 放置 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x357E4-0x357E6 fd2_chapter_event_handler_3d__ch26_ward_recruit | 修改 | 原文沒有寫各群組由誰放置 |
| 其餘九個群組由事件 0x39 以回合數放置 | data FDFIELD.DAT[76]+0x03-0x1D；ghidra 0x354E7-0x354ED fd2_chapter_event_handler_39__ch26_reinforcement | 保留 |  |
| 三個出場位置，被佔住時改到最近的空格 | data FDFIELD.DAT[77]；src src/battle/btl_init.c:93-258 fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫 |
| 當回合就會行動 | ghidra 0x1A554-0x1A599 fd2_run_full_turn_cycle | 修改 | 原文沒有寫；事件在敵方行動之前觸發 |
| 紀錄 69 是盜賊，群組 0xFF，不會出場 | data FDFIELD.DAT[76]+0x785-0x79E；src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 原稱「race_id 0xFF 保留記錄」；0xFF 是 +0x15 的出場群組 |
| 只是填滿名單的空位 | repo cut_content/_index.md | 改成連結 | 正本是排除清單 |
| AI 類別 0、1、2、10 與 0x80 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫 aggressive_physical、defensive_kiter 等，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L30-61 28:0b40b307d14e

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[76]+0x83-0x784；run 自寫腳本逐筆解出 70 筆出場紀錄，與表相同 | 修改 | 原把機甲突擊兵與機甲射手的名稱對調，也沒有分出場群組 |
| 類別 10 走向的格子 | data FDFIELD.DAT[76]+0x4AD-0x548；run 自寫腳本逐筆解出 70 筆出場紀錄，與表相同 | 修改 | 原寫 hardcoded_attack，沒有寫目的地 |
| 單位 1 是亞齊梅吉、2 是悠妮 | src src/ui_menu/promote.c:645-856 fd2_run_recruitment_or_branch_screen | 保留 |  |
| 單位編號的排列 | data FDFIELD.DAT[76]+0x01；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data | 修改 | 原文沒有寫；單位 6 保留給鐵諾只到第 13 章，本章不適用 |

## L65-82 17:0146c80ac1bb

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 12 個寶箱的位置與內容 | data FDFIELD.DAT[75]；data FDFIELD.DAT[76]+0x53-0x76；data FDSHAP.DAT[51]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子 | 修改 | 原沒有寫位置，並稱走上去就拾取；寶箱要調查才會打開 |
| 五把武器與寶物編號的對應 | ghidra 0x5274E-0x52752；ghidra 0x355AF-0x355BB, 0x35603-0x35610 fd2_chapter_event_handler_3a__ch26_pickup | 保留 |  |
| 取得一把後五個都打開 | ghidra 0x3561D-0x35635 fd2_chapter_event_handler_3a__ch26_pickup；ghidra 0x122CD fd2_tick_tile_event_animations | 保留 |  |
| 道具欄滿了不能交換，寶箱保持關閉 | ghidra 0x3554B-0x35593 fd2_chapter_event_handler_3a__ch26_pickup；src src/field/chevt2.c:501-539 fd2_chapter_event_handler_3a__ch26_pickup | 修改 | 原文沒有寫 |
| 寶物 8、9 在浮島上，要會飛或用傳送術 | data FDFIELD.DAT[75]；data FDSHAP.DAT[51]；run 自寫腳本從 (15,46) 只走地形類別 0 搜尋，到不了 (0,19) 與 (30,19)，其他寶箱都到得了；ghidra 0x116A2-0x11714 fd2_wait_for_action_target_input | 修改 | 原文沒有寫 |
| 希爾法使用傳送法杖也可以 | ghidra 0x60BC0-0x60BD6；repo assets/tables/item_effect.md | 修改 | 原文沒有寫；道具 0x65 的使用效果是 0x17（傳送） |
| 這兩格開場時站著龍人法師，在的時候不能傳送過去 | data FDFIELD.DAT[77]；ghidra 0x11649-0x1169C fd2_wait_for_action_target_input | 修改 | 原文沒有寫；紀錄 7 在 (0,19)、紀錄 8 在 (30,19)，有活著的單位的格子不能當目的地 |

## L84-93 9:e5fc5c990da3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 帶掉落物的六名敵人 | data FDFIELD.DAT[76]+0x83-0x784；run 自寫腳本逐筆解出 70 筆出場紀錄，與表相同 | 修改 | 原只列種類，也漏了機甲隊長的對話 |

## L97-107 10:a0dedfe1fa7b

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寶物表第 12 項是道具 0（短劍），兩格指到它 | data FDFIELD.DAT[76]+0x77-0x79；data FDFIELD.DAT[75]；data FDSHAP.DAT[51]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子 | 修改 | 原稱「本章 pickups[12] 是空項」；內容是 0，但地圖上有兩格指到它 |
| 兩格畫的是殘骸，下一張圖是移開後的地面 | data FDSHAP.DAT[50]；run 自寫腳本畫出圖磚 88～91 與換圖前後的畫面 | 修改 | 原文沒有寫 |
| 渥德加入後設旗標並換圖，不再是寶物格，可以走 | ghidra 0x357D6-0x357DF fd2_chapter_event_handler_3d__ch26_ward_recruit；ghidra 0x12299-0x122D0 fd2_tick_tile_event_animations；data FDSHAP.DAT[51] | 修改 | 原文沒有寫；圖磚 89、91 的旗標與地形類別都是 0 |
| 設計上的用途（推論） | ghidra 0x357DB-0x357DF fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDSHAP.DAT[50] | 修改 | 原文沒有寫；依據是殘骸的下一張圖正好是地面，而且事件自己呼叫換圖 |
| 地形類別 5 每個職業都要 20 點 | repo assets/tables/movement_cost.md；ghidra 0x61646-0x61889；data FDSHAP.DAT[51] | 改成連結 | 原文沒有寫 |
| 不能傳送過去 | ghidra 0x116FD-0x11709 fd2_wait_for_action_target_input | 修改 | 原文沒有寫 |
| 第 25 章以前共 11 個風精之羽 | run 自寫腳本掃 30 章的寶物與掉落物：第 4、8、13、17、21、22、24、25 章寶物各 1 個，第 12、24 章掉落各 1 個；run 相關結果 R-03；ghidra 0x6238D data_fd2_chapter_town_metadata_table | 修改 | 原文沒有寫；另 1 個在第 4 章的神秘商店，錢只夠買一個 |
| 移動力 9 的隊員 | ghidra 0x61F88, 0x61E08, 0x61E20；ghidra 0x6162A-0x6162D | 修改 | 原文沒有寫；莎拉 9，亞雷斯與洛娜 7，轉職成龍騎士加 2 |
| 移動力剛好 20 就走得進去 | ghidra 0x4E188-0x4E1A0 fd2_flood_fill_neighbor_step；ghidra 0x4E34A-0x4E3AF fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原文沒有寫；減完剩 0 仍算走得到 |
| 取走短劍會設第 0xC 項，渥德不能加入，結尾顯示第 6、9 頁 | repo program_info/known_bugs.md；ghidra 0x190D8-0x190FC, 0x19246-0x19268 fd2_handle_tile_event_interaction；ghidra 0x356C9-0x356CD fd2_chapter_event_handler_3d__ch26_ward_recruit；ghidra 0x24F30-0x24F39, 0x24FB1-0x24FBA fd2_chapter_26_end | 改成連結 | 原稱第 0xC 項只有事件 0x3D 會寫；調查寶物格也會寫同一項 |
| 渥德的台詞配上索爾的頭像 | repo program_info/known_bugs.md；src src/battle/btl_turn.c:166-196 fd2_find_char_by_id_or_template | 修改 | 原文沒有寫；戰場與隊伍中都找不到渥德 |

## L111-115 4:ab2063250449

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用第 24 筆 | repo assets/tables/chapter_town_metadata.md；src src/table/table.c:345-348 fd2_get_chapter_town_metadata_entry | 修改 | 原用第 25 筆，那是第 27 章的 |
| 三家店的品項與熱鍵 | ghidra 0x62675-0x62693 | 修改 | 原列的是第 27 章的品項；「武神鬥服」的正名是武神護甲 |

## L119-132 14:b6c0c7509ff2

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20B46-0x20B67 fd2_chapter_26_post_action | 改成連結 | 原在兩處各寫一次 |
| 兩人必須出場 | repo program_info/util.md；src src/ui_menu/promote.c:645-856 fd2_run_recruitment_or_branch_screen | 改成連結 | 原只寫固定在 1、2 號，沒有寫必須出場 |
| 援軍到來之前全滅敵人就過關，援軍沒有掉落物 | ghidra 0x1A4F5-0x1A554 fd2_run_full_turn_cycle；data FDFIELD.DAT[76]+0x4AD-0x76A | 修改 | 原文沒有寫 |
| 露出波動背景的地方是地形類別 1 | data FDFIELD.DAT[75]；data FDSHAP.DAT[50]；data FDSHAP.DAT[51]；ghidra 0x61646-0x61889；run 自寫腳本解出地形類別 1 的 737 格，其中 340 格用的圖磚 73 整格透明 | 修改 | 原寫「黑色部分」，但透明的地方在遊戲中露出的是背景，不是黑色 |
| 會波動的背景 | repo program_info/gfx.md | 改成連結 | 原文沒有寫 |
| 敵人的法術與能施放的次數 | data FDFIELD.DAT[76]+0x83-0x76A；ghidra 0x61B99-0x61CE2；repo assets/spells.md | 修改 | 原文沒有寫；MP 係數乘以等級：龍人法師 720、地獄騎士 76、大惡魔 84、惡魔 70 |
| 機甲守衛帶六個修理套件，優先恢復機甲隊長 | data FDFIELD.DAT[76]+0x9D-0xD0；data FDFIELD.DAT[76]+0x94；ghidra 0x158D1 fd2_score_item_candidate | 修改 | 原文沒有寫 |
| 最後行動的隊員觸發的事件會遺失 | repo program_info/known_bugs.md；ghidra 0x1197B-0x1199C fd2_game_main_loop | 改成連結 | 原文沒有寫 |
| 死於中毒的敵人沒有掉落與對話 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 龍人法師同分時不行動 | repo program_info/known_bugs.md；data FDFIELD.DAT[76]+0x105-0x186 | 改成連結 | 原文沒有寫；裝備龍之杖，也會攻擊法術 |
| 第 9 頁的殘影 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 機甲隊長、機甲守衛、機甲兵的 DP 是 544、532、486 | data FDFIELD.DAT[76]+0x83-0x79E；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/battle/btl_init.c:173-199 fd2_init_runtime_char_for_battle；run 自寫腳本以等級乘以每級係數，再加裝備的 DP，逐筆算出 | 修改 | 原文沒有寫，補上 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C35 fd2_execute_special_attack_skill；ghidra 0x1C850-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 原文沒有寫，補上 |

## L138-143 5:ade4147f211e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x33AAE-0x33AF0 fd2_chapter_26_init | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x24E80-0x25051 fd2_chapter_26_end | 保留 |  |
| 開場函式跳進第 5 章的開場函式 | ghidra 0x33AEC fd2_chapter_26_init；ghidra 0x3312D-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫 |

## L147-151 5:9bdf8c6f271a

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步驟的順序與參數 | ghidra 0x33AB8-0x33AEC fd2_chapter_26_init；ghidra 0x3312D-0x33142 fd2_chapter_05_init | 保留 |  |
| 隊員都疊在 (15,46) | data FDFIELD.DAT[77] | 修改 | 原文沒有寫 |
| 過場 0x4C 的走位，走完後 16 人都面向上方 | ghidra 0x63178-0x631E2 | 修改 | 原寫「除了單位 4、6、7、0xB、0xC 都面向上方」，會讓人以為這五人不面向上方；他們最後一步就是往上走 |
| 第 0 頁的內容 | data FDTXT.DAT[26] | 修改 | 原文沒有寫 |

## L155-172 18:6e0560942e88

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 渥德移到 (16,6) | ghidra 0x24EBE-0x24EF0 fd2_chapter_26_end | 修改 | 原稱掃描到 party_member_count；上限是戰場的單位數（0x53BEB） |
| 排位、視窗與三張表 | ghidra 0x24E90-0x24EBC, 0x24EF2-0x24F11 fd2_chapter_26_end；ghidra 0x522D6-0x52305 | 保留 |  |
| 兩次依第 0xC 項選頁 | ghidra 0x24F30-0x24F43, 0x24FB1-0x24FC4 fd2_chapter_26_end | 保留 |  |
| 過場 0x4D～0x50 的走位 | ghidra 0x631E3-0x63208 | 修改 | 原只列編號 |
| 不檢查渥德是否活著 | src src/field/chend2.c:785-839 fd2_chapter_26_end | 修改 | 原文沒有寫 |
| 各頁的內容 | data FDTXT.DAT[26] | 修改 | 原把第 5、6 頁寫成追問來歷；這兩頁問的是古代人與機甲兵的秘密、機甲兵的啟動碼，問從哪裡來的是第 7 頁 |
| 寫回隊伍名單，進入第 27 章 | ghidra 0x25042-0x25047 fd2_chapter_26_end | 保留 |  |

## L176-194 17:2054d2f0f5ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 26 筆，共 12 頁 | data FDTXT.DAT[26]+0x00-0x17 | 保留 |  |
| 第 0 頁 | ghidra 0x33133 fd2_chapter_05_init | 保留 |  |
| 第 1 頁由機甲隊長的掉落物顯示 | data FDFIELD.DAT[76]+0x99-0x9B；ghidra 0x1AC49 fd2_process_battle_drop_entries | 修改 | 原稱第 1～4 頁都由事件 0x3D 引用 |
| 第 2、3、4 頁 | ghidra 0x35729, 0x35779, 0x35817 fd2_chapter_event_handler_3d__ch26_ward_recruit | 保留 |  |
| 第 5～11 頁 | ghidra 0x24F43, 0x24F7E, 0x24FC4, 0x24FFF, 0x2503A fd2_chapter_26_end | 保留 |  |
| 第 2、3 頁的頭像是行動的單位 | ghidra 0x356D3-0x356EC fd2_chapter_event_handler_3d__ch26_ward_recruit | 修改 | 原文沒有寫 |
| 第 8 頁最後一句的頭像（推論為填錯） | data FDTXT.DAT[26]；repo rebuild_info/records/dialog_speakers/entry_26.tsv | 修改 | 原文沒有寫 |
| 亞奇梅吉的寫法 | repo assets/names.md | 改成連結 | 原在對話導言 |

## L198-209 10:e05deaccb401

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 只有機甲隊長的掉落是對話，沒有擊倒事件 | data FDFIELD.DAT[76]+0x83-0x784；run 自寫腳本逐筆解出 70 筆出場紀錄，與表相同 | 修改 | 原文沒有寫 |
| 事件 0x39 | data FDFIELD.DAT[76]+0x03-0x1D；ghidra 0x354DD-0x354F9 fd2_chapter_event_handler_39__ch26_reinforcement；ghidra 0x353C4-0x353D9 | 保留 |  |
| 事件 0x3A | data FDFIELD.DAT[76]+0x53-0x61；ghidra 0x354FE-0x35640 fd2_chapter_event_handler_3a__ch26_pickup | 修改 | 原稱踩上去就拿到，實際要調查並確認 |
| 事件 0x3B | data FDFIELD.DAT[76]+0x33-0x34；data FDFIELD.DAT[75]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子；ghidra 0x3565F-0x3566C fd2_chapter_event_handler_3b__ch26_ai_ctrl | 修改 | 原文沒有寫這個事件 |
| 事件 0x3C | data FDFIELD.DAT[76]+0x35-0x36；data FDFIELD.DAT[75]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子；ghidra 0x35693-0x356AE fd2_chapter_event_handler_3c__ch26_ai_ctrl | 修改 | 原文沒有寫這個事件 |
| 換掉 AI 類別的低 4 位元 | ghidra 0x341C8-0x341D0 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文沒有寫 |
| 事件 0x3D | ghidra 0x356C3-0x35819 fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDOTHER.DAT[45] | 保留 |  |
| 只是經過或用「行軍」走到都不觸發 | data FDFIELD.DAT[76]+0x37-0x38；ghidra 0x13167-0x13175；src src/ui_menu/menu.c:85-130 fd2_field_command_menu_loop | 修改 | 原文沒有寫；行軍走路時只以觸發方式 0 檢查格子，這個事件的觸發方式是 1 |
| 第 36、22 列橫貫地圖 | data FDFIELD.DAT[75]；run 自寫腳本掃過 31×47 格，列出有寶物屬性或事件編號的格子 | 修改 | 原文沒有寫 |
| 敵人在 (1,46) 完成行動會說第 2 頁 | repo program_info/known_bugs.md；ghidra 0x1D94A-0x1D95C, 0x1D9DA-0x1D9EC fd2_enemy_turn_phase_team0；ghidra 0x356C3-0x35729 fd2_chapter_event_handler_3d__ch26_ward_recruit；ghidra 0x13E5A-0x13E94 fd2_enemy_turn_action_dispatcher | 改成連結 | 原文沒有寫；沒有實測。成因寫在正本 |

## L213-718 483:54066f069527

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_26.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_26.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節，以及與其他章的比較 | repo program_info/field.md | 刪除 | 正本是 field.md 與 util.md |
| 「char_id 初始化序列」與「Cutscene events」兩節 | src src/field/chinit.c:1145-1154 fd2_chapter_26_init | 刪除 | 併入加入角色與各步驟 |
| 第 0xC 項的取值表與「與 5 寶箱選擇無關」的說明 | ghidra 0x24F35, 0x24FB6 fd2_chapter_26_end | 刪除 | 與結尾函式的步驟重複；已直接寫明兩種情形 |
| 戰場設定的大小、欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x24F43 fd2_chapter_26_end | 刪除 | 與「對話頁的來源」重複，第 1 頁的來源也寫錯 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 25"
file = "FDTXT.DAT"
entry = 26
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

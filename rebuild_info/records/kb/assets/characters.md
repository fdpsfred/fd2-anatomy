# assets/characters.md

判斷者：agent
commit：58bafc84d

## L3-4 2:d5cf871fb7a2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 能加入的角色有 32 名，編號 0x00～0x1F | src src/include/common.h:413-444；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x112A5 fd2_init_runtime_char_from_base_growth | 保留 | |
| 名稱以名稱表為準，其他寫法見 names.md | data FDTXT.DAT[0]；repo assets/names.md | 改成連結 | 原寫「正名依據見 `assets/names.md`」，改成 Markdown 連結；欄位說明與種族的連結移到各節 |

## L8-9 2:7791c41ddefe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 加入都經過 `fd2_init_runtime_char_from_base_growth`，由各章的開場、結尾或事件函式呼叫 | ghidra 0x112A5, 0x1143E-0x1144C fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:287-354 fd2_init_runtime_char_from_base_growth；src src/field/chinit.c:156-159 fd2_chapter_01_init | 修改 | 原文沒有寫加入的機制；全 src/ 共 32 處呼叫，每名角色一處 |
| 沒有條件的角色一定會加入；戰鬥中加入的要進行到那個時候 | src src/field/chend1.c:654-656 fd2_chapter_13_end；src src/battle/btl_turn.c:828-841 fd2_fire_chapter_turn_events_for_phase | 修改 | 原表沒有交代有無條件，補上 |

## L11-44 34:dc43a5be2b62

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索爾、亞雷斯：第 1 章開場 | src src/field/chinit.c:156,158 fd2_chapter_01_init | 修改 | 原寫「索爾 (Lan)」，遊戲中沒有 Lan 這個名稱，刪去；開場的寫法改成中文 |
| 悠妮：第 1 章開場 | src src/field/chinit.c:157 fd2_chapter_01_init；src src/rsrc/rsrc.c:422-429 fd2_load_chapter_battle_data；data FDFIELD.DAT[1]+0x1 | 修改 | 原寫「ch1 預初始化，戰場不上」；第 1 章有 4 個我方欄位，隊伍的四人都會上場 |
| 蓋亞：第 1 章開場 | src src/field/chinit.c:159 fd2_chapter_01_init；src src/rsrc/rsrc.c:422-429 fd2_load_chapter_battle_data；data FDFIELD.DAT[1]+0x1 | 修改 | 原寫「cutscene NPC」；他是正式隊員，第 1 章就出戰 |
| 哈諾：第 1 章第 3 回合友軍行動前 | src src/field/chevt1.c:172-177 fd2_chapter_event_handler_00__ch1_hanno_recruit；data FDFIELD.DAT[1]+0x3-0x5；src src/battle/btl_turn.c:695 | 修改 | 原寫「ch1 turn 3 (FDFIELD event 0x00)」，補上是哪一方行動之前 |
| 鐵諾：第 3 章結尾，他沒有陣亡 | src src/field/chend1.c:153-164 fd2_chapter_03_end；data FDFIELD.DAT[7]+0x83-0x9C | 修改 | 原寫「char[6] alive 條件」；第 6 格就是鐵諾自己，所以寫明 |
| 哈瓦特：第 13 章結尾 | src src/field/chend1.c:671 fd2_chapter_13_end | 保留 | |
| 洛娜：第 8 章結尾 | src src/field/chend1.c:404 fd2_chapter_08_end | 保留 | |
| 萊汀、索菲亞：第 10 章結尾 | src src/field/chend1.c:550-551 fd2_chapter_10_end | 保留 | |
| 蘭斯洛特、約拿：第 18 章結尾 | src src/field/chend1.c:922-923 fd2_chapter_18_end | 保留 | |
| 希莉亞：第 2 章結尾 | src src/field/chend1.c:110 fd2_chapter_02_end | 保留 | |
| 瑪琳：第 5 章結尾 | src src/field/chend1.c:241 fd2_chapter_05_end | 保留 | |
| 凱麗：第 7 章結尾，在戰鬥中登場而且沒有陣亡 | src src/field/chend1.c:318-327 fd2_chapter_07_end；src src/field/chevt1.c:1127-1135 fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[19]+0x3F7-0x410 | 修改 | 原寫「tile_event[0x11] AND char[0x2B] alive」，改寫成玩家看得懂的條件；旗標 0x11 在她登場時設定，第 0x2B 格就是她 |
| 貝克威：第 6 章結尾 | src src/field/chend1.c:270 fd2_chapter_06_end | 保留 | |
| 珊：第 11 章結尾 | src src/field/chend1.c:585 fd2_chapter_11_end | 保留 | |
| 塞可邦勒：第 15 章結尾 | src src/field/chend1.c:767 fd2_chapter_15_end | 保留 | |
| 凱拉斯：第 17 章結尾 | src src/field/chend1.c:852 fd2_chapter_17_end | 保留 | |
| 米亞斯多德：第 12 章結尾 | src src/field/chend1.c:641 fd2_chapter_12_end | 保留 | |
| 蜜蒂：第 16 章結尾，三個條件都要成立 | ghidra 0x23A6B-0x23AA1, 0x23AAD-0x23ABB, 0x23B48 fd2_chapter_16_end；src src/include/field.h:11-13；data FDFIELD.DAT[46]+0x597-0x666 | 修改 | 原寫 `save_metadata<19`，那是回合計數 `data_fd2_battle_turn_counter`，至多 18；「部下」是與她一同出場的 8 名友軍士兵；HP 上限看的是第 0 格的索爾 |
| 羅德曼：第 23 章結尾，蜜蒂不在隊伍而且在 14 回合以內結束 | ghidra 0x24836-0x24842, 0x248B5-0x248BC, 0x24929-0x2492B fd2_chapter_23_end；src src/include/field.h:24 | 修改 | 原寫 `save_metadata<15`，那是回合計數 |
| 莎拉：第 22 章第 5 回合我方行動前 | src src/field/chevt2.c:142-149 fd2_chapter_event_handler_32__ch22_sara_recruit；data FDFIELD.DAT[64]+0x6-0x8；src src/battle/btl_turn.c:795 | 修改 | 原寫「FDFIELD event (ch22)」，補上回合與時機 |
| 卡里斯：第 23 章結尾，出戰的隊員持有天空之鑰 | ghidra 0x247BC-0x247C9, 0x247F2-0x247F4 fd2_chapter_23_end；src src/util/misc.c:45-59 fd2_any_char_has_item | 修改 | 改寫成文字；檢查的是戰場上前 16 格，也就是出戰的隊員 |
| 羅蘭、希爾法：第 21 章結尾 | src src/field/chend2.c:316-317 fd2_chapter_21_end | 保留 | |
| 謝多：第 20 章結尾 | ghidra 0x23FEF-0x23FF1 fd2_chapter_20_end | 保留 | |
| 聖寇拉斯、亞齊梅吉：第 25 章結尾 | src src/field/chend2.c:719-721 fd2_chapter_25_end | 保留 | |
| 巴拿羅西亞：第 19 章第 6 回合友軍行動前 | src src/field/chevt1.c:1922-1930 fd2_chapter_event_handler_2e__ch19_banarosia_recruit；data FDFIELD.DAT[55]+0x6-0x8 | 修改 | 原寫「FDFIELD event (ch19)」，補上回合與時機 |
| 達克塞：第 20 章結尾，在 15 回合以內結束 | ghidra 0x23FFE-0x24005, 0x240BC-0x240BE fd2_chapter_20_end；src src/include/field.h:18 | 修改 | 原寫 `save_metadata<16`，那是回合計數 |
| 渥德：第 26 章，持有控制中樞的單位在事件格上完成行動，道具會用掉 | src src/field/chevt2.c:616-659 fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDFIELD.DAT[76]+0x37-0x38 | 修改 | 原寫「FDFIELD event (ch26, item 0xD0=控制中樞)」，補上動作與道具會移除 |

## L46-47 2:8006e5764a6f

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場加入的四人都在第 1 章出戰 | src src/rsrc/rsrc.c:404-443 fd2_load_chapter_battle_data；data FDFIELD.DAT[1]+0x1；src src/field/chinit.c:156-160 fd2_chapter_01_init | 修改 | 原文說悠妮不上戰場、蓋亞是過場 NPC，都不對 |
| 索爾固定在隊伍第一格，陣亡就戰敗 | src src/util/misc.c:269-305 fd2_reorder_party_by_selection；src src/util/misc.c:339-378 fd2_pin_required_char_to_party_slot1；src src/battle/btl_turn.c:374-377 fd2_check_battle_end_condition | 修改 | 原寫「主角；任章死即 lose」，改用中文並寫明判斷的是第一格 |
| 凱麗登場的條件 | src src/field/chevt1.c:1127-1128 fd2_chapter_event_handler_19__ch7_spawn_cutscene；src src/field/chevt1.c:1157-1159 fd2_chapter_event_handler_1a__ch7_ai_ctrl；data FDFIELD.DAT[19]+0x3-0x5；data FDFIELD.DAT[19]+0x33-0x34 | 修改 | 原表只寫旗標編號，補上旗標怎麼來 |

## L51-53 3:8c734d28f595

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 基礎值表在 0x61DA1，每名角色一筆 | ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；src src/table/btltab3.c:641 data_fd2_battle_character_base_table | 保留 | |
| 欄位說明見 character_base.md | repo assets/tables/character_base.md | 改成連結 | 原本已指向它，改成 Markdown 連結 |
| HP、MP 是 1 級的值，AP、DP、DX 是還沒加上成長的值 | ghidra 0x112EE-0x1131B, 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth；ghidra 0x10E42-0x10EB9 fd2_init_runtime_char_for_battle | 修改 | 原文只寫公式，改成說明表中的數字是什麼 |
| 出場能力的公式 | repo program_info/battle.md | 改成連結 | 原文重複寫了 `program_info/battle.md` 的公式；敵人的算法不屬於這份文件，刪去 |
| AP、DP、DX 不含裝備 | ghidra 0x113E8, 0x11400, 0x11422, 0x1143E-0x11444 fd2_init_runtime_char_from_base_growth | 修改 | 原文沒有寫，補上 |

## L55-88 34:928409ef92b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 筆基礎值 | compare 基礎值 | 修改 | 原文沒有列數值，只有備註欄的職業；`character_base.md` 指向這裡，所以補上全表。原備註「聖寇拉斯 龍劍士」等職業改由這張表列出 |

## L90-90 1:4531287d1658

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 初始法術是加入時就會的法術 | ghidra 0x11399-0x113A3 fd2_init_runtime_char_from_base_growth | 修改 | 原本以 `--` 混在升級習得表中，改放在這張表 |
| 達克塞的職業是 0x1C，名稱與 0x1A 相同，都是「？？？」 | ghidra 0x62041-0x62042 data_fd2_battle_character_base_table；data FDTXT.DAT[0]；src src/include/dialog.h:17 | 修改 | 原寫「class_id 0x1C（顯示職業名未定）」；名稱頁 0xB2 的內容是「？？？」 |

## L94-97 4:83df1436c28f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 14 名角色加入後的等級、裝備、道具與法術來自出場紀錄 | ghidra 0x11555-0x11576 fd2_save_runtime_char_to_template；ghidra 0x10D8A, 0x10F06-0x10F69, 0x10F7F-0x10F8D fd2_init_runtime_char_for_battle；src src/save/save.c:41-76 fd2_save_runtime_char_to_template | 修改 | 原文只說基礎值表就是出場數值，沒有發現這 14 人的資料會被蓋掉 |
| 他們以我方單位的身分上戰場 | data FDFIELD.DAT[1]+0x16D-0x16E；data FDFIELD.DAT[22]+0x257-0x258；data FDFIELD.DAT[4]+0x2BF-0x2C0；data FDFIELD.DAT[13]+0x3F7-0x3F8；data FDFIELD.DAT[16]+0x479-0x47A；data FDFIELD.DAT[67]+0x9D-0x9E；data FDFIELD.DAT[64]+0x633-0x634；data FDFIELD.DAT[67]+0x83-0x84；data FDFIELD.DAT[61]+0x9D-0x9E；data FDFIELD.DAT[61]+0x83-0x84；data FDFIELD.DAT[58]+0x42B-0x42C；data FDFIELD.DAT[73]+0x83-0x84；data FDFIELD.DAT[55]+0x563-0x564；data FDFIELD.DAT[76]+0x76B-0x76C | 修改 | 同上；14 筆紀錄的第一個 byte 都是 2（我方） |
| 加入之後才寫回：結尾加入的 | src src/field/chend1.c:107-108 fd2_chapter_02_end；src src/field/chend1.c:238-239 fd2_chapter_05_end；src src/field/chend1.c:264-270 fd2_chapter_06_end；src src/field/chend1.c:395-396 fd2_chapter_08_end；src src/field/chend2.c:157-158 fd2_chapter_20_end；src src/field/chend2.c:316-318 fd2_chapter_21_end；src src/field/chend2.c:535-568 fd2_chapter_23_end；src src/field/chend2.c:715-716 fd2_chapter_25_end | 修改 | 同上 |
| 加入之後才寫回：戰鬥中加入的 | src src/field/chend1.c:25 fd2_chapter_01_end；src src/field/chend1.c:1016 fd2_chapter_19_end；src src/field/chend2.c:426 fd2_chapter_22_end；src src/field/chend2.c:833 fd2_chapter_26_end | 修改 | 同上 |
| 寫回的是戰鬥結束時的狀態，升的等級會保留 | ghidra 0x11572-0x11576 fd2_save_runtime_char_to_template | 修改 | 同上；整筆 0x50 bytes 複製，等級也在其中 |
| 能力由同一張基礎值表與成長算出，只是等級不同 | ghidra 0x10E28-0x10EB9 fd2_init_runtime_char_for_battle | 修改 | 同上 |

## L99-114 16:654943c59d5d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 14 筆出場紀錄的內容 | compare 出場紀錄 | 修改 | 新增的表 |

## L116-116 1:4941e95e4894

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章開場的四人以隊伍資料直接出戰 | src src/rsrc/rsrc.c:404-443 fd2_load_chapter_battle_data；src src/field/chinit.c:156-160 fd2_chapter_01_init | 修改 | 新增的說明 |
| 其餘 14 名在寫回之後才加入 | src src/field/chend1.c:146-160 fd2_chapter_03_end；src src/field/chend1.c:308-321 fd2_chapter_07_end；src src/field/chend1.c:533-535 fd2_chapter_10_end；src src/field/chend1.c:568-569 fd2_chapter_11_end；src src/field/chend1.c:624-625 fd2_chapter_12_end；src src/field/chend1.c:654-655 fd2_chapter_13_end；src src/field/chend1.c:750-751 fd2_chapter_15_end；src src/field/chend1.c:967-984 fd2_chapter_16_end；src src/field/chend1.c:803-833 fd2_chapter_17_end；src src/field/chend1.c:878-904 fd2_chapter_18_end；src src/field/chend2.c:158-175 fd2_chapter_20_end；src src/field/chend2.c:716-717 fd2_chapter_25_end | 修改 | 新增的說明 |

## L120-125 5:73dacfa6948d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 成長表在 0x620A1，索引是形態編號 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry | 修改 | 原寫「涵蓋各角色基礎職業與各轉職階段」，沒有說索引是什麼 |
| 0x00～0x1F 與角色編號相同，0x20 以後是轉職後的形態 | ghidra 0x1133F-0x11346 fd2_init_runtime_char_from_base_growth；ghidra 0x31800-0x31827 fd2_build_promotion_candidates_with_targets | 修改 | 原標題寫轉職後是「entries 0x21..0x43」，應從 0x20（索爾的劍聖）起 |
| 欄位與形態編號的規則見 character_growth.md | repo assets/tables/character_growth.md | 改成連結 | 原文重複了欄位、筆數與成長的程式流程；正本在 `character_growth.md` 與 `program_info/battle.md` |
| 上界不含在內，最大成長是上界減 1，索爾 AP 是 6 或 7 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；ghidra 0x620A1-0x620A2 data_fd2_battle_character_growth_table | 修改 | 意思不變；刪掉「均勻落在」，亂數取餘數並不是嚴格均勻 |
| 兩個值相等時固定成長 | ghidra 0x1E546-0x1E558 fd2_roll_stat_gain_and_show_message | 保留 | |
| 法術索引指向 0x626B3 的表，沒有索引就不學法術 | ghidra 0x1E4D5-0x1E4E5 fd2_process_xp_and_level_up_for_char；ghidra 0x626B3 data_fd2_battle_spell_learning_table | 修改 | 原本以 FF 表示，改成 — |

## L129-162 34:8c1f95f1b12c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 筆原本形態的成長 | compare 原本的形態 | 修改 | 數值不變；位址欄改成形態編號，加上職業。「龍劍士」在這份文件的每一處都是職業 0x0F 的名稱，不是同名的單位 0x49，寫法正確不改 |

## L166-203 38:81d3cf7cd9a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 36 筆轉職後形態的成長 | compare 轉職後的形態 | 修改 | 原表缺 0x27、0x30、0x39、0x42、0x43 五筆，補齊；位址欄改成形態編號 |

## L205-207 3:b2fdc94b43fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x27、0x39、0x42、0x43 用不到 | repo assets/tables/class_promotion.md；ghidra 0x317F0-0x317F3 fd2_build_promotion_candidates_with_targets；ghidra 0x526B7-0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table | 改成連結 | 原文沒有提到這四筆；理由的正本在 `class_promotion.md` |
| 0x30 是凱拉斯不該有的轉職 | repo program_info/known_bugs.md；ghidra 0x317EB-0x31808 fd2_build_promotion_candidates_with_targets；ghidra 0x6161E data_fd2_battle_class_promotion_data_table | 改成連結 | 原文在表後寫出這一筆的數值與後果；數值移進表中，後果的正本在 `known_bugs.md` |

## L211-212 2:3bad6f898f2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 升級後的等級等於表中的等級時學會 | ghidra 0x1E36F-0x1E39A, 0x1E440 fd2_process_xp_and_level_up_for_char | 修改 | 原文沒有寫學習的條件 |
| 學習內容依當時的形態決定 | ghidra 0x1E2F8-0x1E2FD, 0x1E4D1-0x1E4E5 fd2_process_xp_and_level_up_for_char | 修改 | 同上 |
| 轉職後等級從 1 算起 | src src/ui_menu/promote.c:362-363 fd2_execute_class_promotion_with_dialog | 修改 | 同上；沒有這句會讓人以為轉職後的等級是累計的 |
| 沒有列出的形態不學法術 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；ghidra 0x1E4D5-0x1E4DE fd2_process_xp_and_level_up_for_char | 修改 | 同上；其他形態的法術索引都是 0xFF |

## L214-236 23:c485cab3f275

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 21 個形態的學習等級與法術 | compare 升級習得的法術 | 修改 | 原表的達克塞漏了 23 級的地震術，亞齊梅吉漏了 4、8、12 級三項；「祛麻術」「麻痹術」「麻痺術」改成名稱表正名「袪麻術」「麻庳術」，「祭司」改成「祭師」；原本標 `--` 的初始法術移到基礎值與出場紀錄兩張表 |

## L238-239 2:8468bf6fe172

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 達克塞 23 級的地震術不會多學到東西 | ghidra 0x6277F-0x6278A data_fd2_battle_spell_learning_table；src src/spell/spellsel.c:91-99 fd2_grant_spell_to_char | 修改 | 新增；學會法術只是設定一個位元，重複設定沒有變化 |
| 亞齊梅吉升級不會再學到法術 | ghidra 0x6205B data_fd2_battle_character_base_table；ghidra 0x62713-0x6271E data_fd2_battle_spell_learning_table；ghidra 0x317EB-0x317EE fd2_build_promotion_candidates_with_targets；ghidra 0x1E37A-0x1E380 fd2_process_xp_and_level_up_for_char | 修改 | 新增；他的索引 8 與珊的大法師共用，等級要剛好相等才學得到 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 米亞斯多德轉職後是龍劍士 | compare 轉職後的形態 | 刪除 | 原在角色列表的備註欄；轉職後形態的表已經列出 |
| 蘭斯洛特是「二人組之一」 | src src/field/chend1.c:903-904 fd2_chapter_18_end | 刪除 | 原在加入章節欄；表中兩人都寫第 18 章結尾，不必另外註明 |
| `range = byte[1] - byte[0]`、`min + (RNG % range)` 的計算過程 | repo program_info/battle.md；repo assets/tables/character_growth.md | 刪除 | 原在「升級屬性」；與正本重複，這裡只留怎麼讀表 |

## 比對 基礎值

```toml
kind = "table"
basis = "table.h 的 struct character_base，索引是角色編號。名稱都在 FDTXT 第 0 筆：角色第 1 頁起、種族第 0x8C 頁起、職業第 0x96 頁起、道具第 0xB5 頁起、法術第 0x1B9 頁起。法術是位元陣列，第 n 個位元是法術 n（0x1D7D7-0x1D802）；道具 0xFF 是空格。"
heading = "基礎值"

[source]
symbol = "data_fd2_battle_character_base_table"

[columns]
"編號" = 'f"0x{i:02X}"'
"角色" = 'text(1 + i)'
"種族" = 'text(0x8C + e.race_id)'
"職業" = 'text(0x96 + e.job_id)'
"等級" = 'e.level'
"HP" = 'e.hp'
"MP" = 'e.mp'
"移動力" = 'e.move_range'
"AP" = 'e.ap'
"DP" = 'e.dp'
"DX" = 'e.dx'
"裝備" = '"、".join(text(0xB5 + e.equipped_items[k]) for k in range(2))'
"道具" = '"、".join(text(0xB5 + e.carried_items[k]) for k in range(4) if e.carried_items[k] != 0xFF) or "—"'
"初始法術" = '"、".join(text(0x1B9 + n) for n in range(32) if e.initial_spell_bitmap[n // 8] >> (n % 8) & 1) or "—"'
```

## 比對 出場紀錄

```toml
kind = "table"
basis = "FDFIELD.DAT 第 chapter_id × 3 + 1 筆 +0x83 起是出場紀錄，每筆 0x1A bytes，筆數在 +2（0x10D6C-0x10D7F）。取第 1 到 30 章中 team 是 2（我方）而且角色編號相同的第一筆：+1 角色編號、+4 等級、+5 起 8 格道具（前兩格是裝備）、+0xD 起 4 bytes 法術位元。應列出的角色就是有這種紀錄、而且該章寫回隊伍之前就加入的 14 名；萊汀（0x06）、哈瓦特（0x03）與蜜蒂（0x12）也有我方的出場紀錄，但萊汀在寫回之後才加入，哈瓦特與蜜蒂的紀錄不在加入的那一章。"
heading = "由出場紀錄決定的角色"
index = 'int(cells[0], 16)'
indexes = '[1, 5, 8, 10, 13, 19, 20, 22, 23, 24, 25, 26, 27, 31]'

[columns]
"編號" = 'f"0x{i:02X}"'
"角色" = 'text(1 + i)'
"章" = '[c + 1 for c in range(30) for b in [dat("FDFIELD.DAT", c * 3 + 1)] for k in range(b[2]) if b[0x83 + 26 * k] == 2 and b[0x84 + 26 * k] == i][0]'
"等級" = '[b[0x87 + 26 * k] for c in range(30) for b in [dat("FDFIELD.DAT", c * 3 + 1)] for k in range(b[2]) if b[0x83 + 26 * k] == 2 and b[0x84 + 26 * k] == i][0]'
"裝備" = '"、".join(text(0xB5 + x) for x in [b[0x88 + 26 * k:0x8A + 26 * k] for c in range(30) for b in [dat("FDFIELD.DAT", c * 3 + 1)] for k in range(b[2]) if b[0x83 + 26 * k] == 2 and b[0x84 + 26 * k] == i][0])'
"道具" = '"、".join(text(0xB5 + x) for x in [b[0x8A + 26 * k:0x90 + 26 * k] for c in range(30) for b in [dat("FDFIELD.DAT", c * 3 + 1)] for k in range(b[2]) if b[0x83 + 26 * k] == 2 and b[0x84 + 26 * k] == i][0] if x != 0xFF) or "—"'
"初始法術" = '"、".join(text(0x1B9 + n) for s in [[b[0x90 + 26 * k:0x94 + 26 * k] for c in range(30) for b in [dat("FDFIELD.DAT", c * 3 + 1)] for k in range(b[2]) if b[0x83 + 26 * k] == 2 and b[0x84 + 26 * k] == i][0]] for n in range(32) if s[n // 8] >> (n % 8) & 1) or "—"'
```

## 比對 原本的形態

```toml
kind = "table"
basis = "table.h 的 struct character_growth，索引是形態編號；0x00～0x1F 與角色編號相同（0x1133F-0x11346），職業取自基礎值表。"
heading = "原本的形態"
indexes = 'range(0x20)'

[source]
symbol = "data_fd2_battle_character_growth_table"

[columns]
"形態" = 'f"0x{i:02X}"'
"角色" = 'text(1 + i)'
"職業" = 'text(0x96 + table("data_fd2_battle_character_base_table")[i].job_id)'
"AP" = 'f"{e.ap.min}–{e.ap.max}"'
"DP" = 'f"{e.dp.min}–{e.dp.max}"'
"DX" = 'f"{e.dx.min}–{e.dx.max}"'
"HP" = 'f"{e.hp.min}–{e.hp.max}"'
"MP" = 'f"{e.mp.min}–{e.mp.max}"'
"法術索引" = '"—" if e.spell_learning_idx == 0xFF else f"0x{e.spell_learning_idx:02X}"'
```

## 比對 轉職後的形態

```toml
kind = "table"
basis = "table.h 的 struct character_growth，索引是形態編號。形態是原形態加 0x20 或 0x32（0x31802、0x31825），所以角色是 (形態 − 0x20) % 18，0x34 固定是悠妮（0x31829-0x31846）；職業取自轉職表第 形態 − 0x20 筆（0x4E493）。"
heading = "轉職後的形態"
index = 'row + 0x20'
indexes = 'range(0x20, 0x44)'

[source]
symbol = "data_fd2_battle_character_growth_table"

[columns]
"形態" = 'f"0x{i:02X}"'
"角色" = 'text(1 + (9 if i == 0x34 else (i - 0x20) % 18))'
"職業" = 'text(0x96 + table("data_fd2_battle_class_promotion_data_table")[i - 0x20].job_id)'
"AP" = 'f"{e.ap.min}–{e.ap.max}"'
"DP" = 'f"{e.dp.min}–{e.dp.max}"'
"DX" = 'f"{e.dx.min}–{e.dx.max}"'
"HP" = 'f"{e.hp.min}–{e.hp.max}"'
"MP" = 'f"{e.mp.min}–{e.mp.max}"'
"法術索引" = '"—" if e.spell_learning_idx == 0xFF else f"0x{e.spell_learning_idx:02X}"'
```

## 比對 升級習得的法術

```toml
kind = "table"
basis = "成長表 +10 的 spell_learning_idx 指向 struct spell_learning_entry，每筆 6 組（等級、法術），等級 0xFF 是空的（0x1E36F-0x1E39A）。列出所有有索引的形態；角色與職業的算法和成長的兩張表相同。"
heading = "升級習得的法術"
index = 'int(cells[0], 16)'
indexes = '[k for k, g in enumerate(table("data_fd2_battle_character_growth_table")) if g.spell_learning_idx != 0xFF]'

[source]
symbol = "data_fd2_battle_character_growth_table"

[columns]
"形態" = 'f"0x{i:02X}"'
"角色" = 'text(1 + (i if i < 0x20 else 9 if i == 0x34 else (i - 0x20) % 18))'
"職業" = 'text(0x96 + (table("data_fd2_battle_character_base_table")[i].job_id if i < 0x20 else table("data_fd2_battle_class_promotion_data_table")[i - 0x20].job_id))'
"等級與法術" = '"、".join(f"{p.level} {text(0x1B9 + p.spell_id)}" for p in table("data_fd2_battle_spell_learning_table")[e.spell_learning_idx].pairs if p.level != 0xFF)'
```

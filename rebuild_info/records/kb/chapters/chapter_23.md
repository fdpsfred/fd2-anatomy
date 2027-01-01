# chapters/chapter_23.md

判斷者：agent
commit：78549b37d

## L3-4 2:fd1d3860b50b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 傳送受到干擾，落在西北方沙漠綠洲的廢墟，遇見考古的卡里斯與羅德曼 | data FDTXT.DAT[23]；src src/field/chinit.c:980-1028 fd2_chapter_23_init | 保留 |  |
| 卡里斯教過索爾與亞雷斯武術，羅德曼是約拿的老友、邊防將軍 | data FDTXT.DAT[23] | 修改 | 原文沒有寫，依第 3、12 頁對話補上 |
| 擊敗機兵後，希爾法以傳送法杖啟動飛行岩，去向不明 | data FDTXT.DAT[23]；src src/field/chend2.c:514-614 fd2_chapter_23_end | 修改 | 原把第 8 頁的黃金城堡寫成目的地線索；第 17 頁說明沒有人知道要飛去哪裡 |

## L8-17 9:a831ab0e94fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 卡里斯開戰時就在場、由玩家操作，結尾有天空之鑰才加入 | data FDFIELD.DAT[67]+0x83-0x9C；ghidra 0x247BC-0x247F4 fd2_chapter_23_end | 修改 | 原只寫在結尾加入，沒有寫戰鬥中就由玩家操作 |
| 鑰匙要在單位 0～0xF 身上，交給卡里斯或羅德曼不算 | ghidra 0x24B24-0x24B4C fd2_any_char_has_item；src src/util/misc.c:45-59 fd2_any_char_has_item | 修改 | 原寫「隊伍持有」；程式只看出戰的 16 格 |
| 羅德曼加入的條件：蜜蒂不在隊伍名單，回合數小於 15 | ghidra 0x24836-0x24842, 0x248B5-0x248BC, 0x24929-0x2492B fd2_chapter_23_end；src src/util/misc.c:82-96 fd2_find_template_char_by_id | 修改 | 原寫「15 回合內結束」，會讓人以為第 15 回合還來得及 |
| 期限是第 14 回合結束之前，敵方行動時倒下也算數 | ghidra 0x20664-0x2066E；ghidra 0x1A599-0x1A5B9 fd2_run_full_turn_cycle；ghidra 0x248B5-0x248BC fd2_chapter_23_end | 修改 | 原文沒有寫邊界；回合數從 1 起算，敵方行動完才加 1，中途過關就直接返回 |
| 蜜蒂只看在不在名單，與出戰、陣亡無關 | ghidra 0x24BDE fd2_find_template_char_by_id；src src/util/misc.c:82-96 fd2_find_template_char_by_id | 修改 | 原寫「仍在隊伍」，沒有說明 |
| 天空之鑰的取得與第 27 章之後的影響 | repo assets/items.md | 改成連結 | 原在「寶物」與「特殊機制」各寫一次兌換鏈 |
| 兩人在戰鬥中的成長與道具會保留，沒加入的人帶走道具 | ghidra 0x11555-0x11576 fd2_save_runtime_char_to_template；ghidra 0x247F4, 0x2492B, 0x24933 fd2_chapter_23_end | 修改 | 原文沒有寫；先加入名單、後寫回，名單中的新資料會被戰場上的紀錄蓋過 |

## L21-33 10:b0b0971a8c45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 67 筆，共 70 筆出場紀錄 | data FDFIELD.DAT[67]+0x02；data FDFIELD.DAT[67]+0x83-0x79E | 修改 | 原稱 70 個都會生成，其實有 24 名不會出場 |
| 群組 0 載入時放置，群組 1 由開場函式放置，共 24 名 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；ghidra 0x3381E-0x33820 fd2_chapter_23_init；data FDFIELD.DAT[67]+0xB7-0x326 | 修改 | 原沒有分群組 |
| 群組 2、3 在第 15 回合，8、9 在第 18 回合，各 6 名與 4 名 | data FDFIELD.DAT[67]+0x03-0x0E；ghidra 0x352EC-0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene；data FDFIELD.DAT[67]+0x327-0x45E；data FDFIELD.DAT[67]+0x6CF-0x79E | 保留 |  |
| 群組 4～7 的 24 名永遠不會出場 | repo program_info/known_bugs.md；repo cut_content/story.md；data FDFIELD.DAT[67]+0x45F-0x6CE | 改成連結 | 原表把他們列在一起，援軍一段才說明 |
| AI 類別 0 與 2 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher | 改成連結 | 原寫成 default_attacker／aggressive_physical，名稱與意義都不對 |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L35-59 21:81ff54d993a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[67]+0xB7-0x45E；data FDFIELD.DAT[67]+0x6CF-0x79E；run 自寫腳本逐筆解出 70 筆，與表相同 | 修改 | 機甲突擊兵 (0x70) 與機甲射手 (0x72) 的名稱原來互換，第 18 回合的 8 名是機甲突擊兵；群組 4～7 移出表格 |
| 紀錄 14～25 的機甲兵各站在一個寶箱上 | data FDFIELD.DAT[68]+0x56-0x9D；data FDFIELD.DAT[66]；run 自寫腳本比對，12 個位置與 12 個寶箱相同 | 修改 | 原文沒有寫 |
| 卡里斯與羅德曼的等級與裝備 | data FDFIELD.DAT[67]+0x83-0xB6 | 修改 | 原文沒有寫 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[67]+0x01 | 修改 | 原寫成 char[..]，也沒有寫援軍的編號 |

## L63-85 21:d1e5683a2f44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 13 個寶物的位置、種類與內容 | data FDFIELD.DAT[66]；data FDFIELD.DAT[67]+0x53-0x79；data FDSHAP.DAT[45]；run 自寫腳本掃過 41×40 格，有寶物屬性的是這 13 格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 敵人沒有道具或金錢，有反應的是三個單位 | data FDFIELD.DAT[67]+0x99-0x9B；data FDFIELD.DAT[67]+0xB3-0xB5；data FDFIELD.DAT[67]+0xCD-0xCF；run 自寫腳本逐筆解出 +0x16 的掉落物，其餘都是 0xFF | 修改 | 原文沒有寫 |

## L89-89 1:dac410489eee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮與商店，只問存檔並選擇隊員 | ghidra 0x526CF data_fd2_chapter_no_town_flag_table；ghidra 0x62618-0x62636 data_fd2_chapter_town_metadata_table；src src/field/chtrans.c:347-385 fd2_chapter_transition_menu；run `python tools/kb_overhaul/gen_ch_shops.py --chapter 23` | 修改 | 原稱「battle 章，不走 intro 商店選單」 |

## L93-110 18:22ead5581be8

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20AB9-0x20B13 fd2_chapter_23_post_action | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 希爾法必須出場，排在單位 1 | ghidra 0x31CA0-0x31CCA, 0x31D12-0x31D34 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原只寫 chars[1] 是希爾法 |
| 首領倒下時全體倒下 | ghidra 0x35352-0x35354 fd2_chapter_event_handler_35__ch23_mech_captain_defeat | 修改 | 原文完全沒有提到事件 0x35 |
| 機甲守衛帶六個修理套件，範圍內一名剩三分之一以下或兩名以上剩一半以下時可能使用，各恢復 450～499 | data FDFIELD.DAT[67]+0xD1-0x104；ghidra 0x1C947-0x1C98D fd2_apply_hp_heal_and_award_xp；data FDFIELD.DAT[68]+0x14-0x1F；ghidra 0x60BE4-0x60BE9；ghidra 0x1589F-0x15927 fd2_score_item_candidate；ghidra 0x14EF0 fd2_attack_action_dispatch；src src/battle/btl_aisc.c:407-505 fd2_ai_score_item_use；src src/include/battle.h:198-209 | 修改 | 舊文件沒有寫。每名目標剩三分之一以下得 8 分、剩一半以下得 3 分，相加達到 6 分就可能使用 |
| 援軍事件四次中有兩次落空 | repo program_info/known_bugs.md；ghidra 0x352EC-0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene | 改成連結 | 原在三處重複說明成因；各回合的結果只留在「事件」 |
| 首領死於中毒時過關但沒有第 5 頁 | repo program_info/known_bugs.md；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages | 改成連結 | 原文沒有寫 |
| 結尾函式不移除還活著的敵人 | ghidra 0x24754-0x24B13 fd2_chapter_23_end | 修改 | 舊文件沒有寫；整個函式只對單位 0x11 標記陣亡（0x24881、0x248FB） |
| 第 12 頁的蜜蒂與第 2、17 頁的巴拿羅西亞頭像變成索爾 | repo program_info/known_bugs.md；data FDTXT.DAT[23]；ghidra 0x24836-0x24842, 0x248B5-0x248DD fd2_chapter_23_end | 改成連結 | 原文沒有寫 |
| 第 12 頁有三行太長，「行」只看得到左半邊，捲動後留在第一行右端 | repo program_info/known_bugs.md；repo cut_content/story.md；data FDTXT.DAT[23]；run 以未修改的原版播放這一頁，捲動前後都看到「行」的左半邊 | 改成連結 | 原寫捲動時留下 4 個點；那是字模模擬的結果，沒有算到超出文字區的部分 |
| 機甲隊長、機甲守衛、第 18 回合機甲突擊兵的 DP 是 466、452、450 | data FDFIELD.DAT[67]+0x83-0x79E；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/battle/btl_init.c:173-199 fd2_init_runtime_char_for_battle；run 自寫腳本以等級乘以每級係數，再加裝備的 DP，逐筆算出 | 修改 | 原文沒有寫，補上 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C35 fd2_execute_special_attack_skill；ghidra 0x1C850-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 原文沒有寫，補上 |
| 看過第 24 章的結尾之後重玩，起飛的背景捲動得很快 | repo program_info/known_bugs.md；ghidra 0x24D39 fd2_scroll_map_bg_down_by_rows；ghidra 0x24C82, 0x24CF3 fd2_chapter_24_end；ghidra 0x24957 fd2_chapter_23_end | 改成連結 | 原文沒有寫，補上；起飛前章節已經改成第 24 章，用的是同一個背景 |

## L116-121 5:a78792f0ddd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x336A0-0x338C3 fd2_chapter_23_init；ghidra 0x51DC9 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x24754-0x24B13 fd2_chapter_23_end；ghidra 0x51E41 data_fd2_chapter_end_handler_table | 保留 |  |
| 開場函式最後跳進第 15 章的開場函式 | ghidra 0x338BF fd2_chapter_23_init；ghidra 0x33594 fd2_chapter_15_init | 修改 | 原文沒有寫 |

## L125-136 12:1f93a6f36233

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的步驟、順序與參數 | ghidra 0x336AB-0x338BF fd2_chapter_23_init；src src/field/chinit.c:980-1028 fd2_chapter_23_init | 修改 | 原漏了最後讓所有單位面向下方 |
| 標記陣亡不改變 HP，HP 是 0 的隊員不出現 | ghidra 0x33709-0x33714 fd2_chapter_23_init；ghidra 0x32975 fd2_mark_char_as_dead | 保留 |  |
| 光柱之後畫面全白 | src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade | 修改 | 原只稱螢幕級特效 |
| 過場腳本 0x44～0x46 的動作 | ghidra 0x63132-0x63150；src src/field/chtrans.c:50-173 fd2_cutscene_event_trigger | 修改 | 原只列編號 |

## L140-159 20:2dc216735408

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 人物的位置、面向與視窗 | ghidra 0x24795-0x247B4 fd2_chapter_23_end；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原稱讀 5 個人的位置；實際是單位 0～0x10 共 17 人，另放羅德曼 |
| 三張表的位址與大小 | ghidra 0x522A3 data_fd2_chapter_ch23_end_scene_char_pos_x_table；ghidra 0x522B4 data_fd2_chapter_ch23_end_scene_char_pos_y_table；ghidra 0x522C5 data_fd2_chapter_ch23_end_scene_char_facing_table | 修改 | 原沒有寫位址 |
| 卡里斯與羅德曼去留的分支 | ghidra 0x247BC-0x24930 fd2_chapter_23_end；src src/field/chend2.c:514-614 fd2_chapter_23_end | 保留 |  |
| 過場腳本 0x47～0x49 的動作 | ghidra 0x63151-0x6315E；src src/field/chtrans.c:50-173 fd2_cutscene_event_trigger | 修改 | 原只列編號 |
| 卡里斯往下走開後，換成岩石的畫面時又站在岩石南端 | repo program_info/known_bugs.md；ghidra 0x522B3, 0x522C4；ghidra 0x63151-0x63155；ghidra 0x24822-0x24833 fd2_chapter_23_end；ghidra 0x24A3E-0x24B05 fd2_chapter_23_end | 改成連結 | 原寫他沒有標記為陣亡，與羅德曼不同；改寫成看得到的現象，成因與座標寫在正本 |
| 寫回隊伍名單，章節加 1 | ghidra 0x24933, 0x24957 fd2_chapter_23_end | 保留 |  |
| 起飛的光、震動與變白 | ghidra 0x2495D-0x24A3C fd2_chapter_23_end | 修改 | 光以單位 1 為中心，第三次之後沒有震動；原沒有寫中心 |
| 換成第 24 章的地圖，人物位置不變 | ghidra 0x24A3E-0x24A9A fd2_chapter_23_end；data FDFIELD.DAT[70]+0x00；data FDSHAP.DAT[46] | 修改 | 原稱「進入第二戰場」「兩段戰鬥」；這裡只是演出。變數名 `tile_attribute_flags_buffer` 也不對，0x24A87 寫的是 `data_fd2_tile_attribute_table_ptr` |
| 視窗移動、三次停頓與第 17 頁 | ghidra 0x24A9F-0x24B05 fd2_chapter_23_end；src src/ui_menu/cursor.c:308-336 fd2_pan_cursor_and_window | 保留 |  |
| 換成岩石畫面的是同一節的第 8、9 步 | ghidra 0x24A3E-0x24B05 fd2_chapter_23_end | 修改 | 原寫第 9 步；地圖在第 8 步就換了，第 9 步移動視窗並恢復畫面 |

## L163-178 14:fe6a31914b2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 第 23 筆，共 18 頁 | data FDTXT.DAT[23]+0x00-0x23 | 保留 |  |
| 開場與結尾顯示的頁與條件 | ghidra 0x33759, 0x33796, 0x337C7, 0x337F8, 0x338AA fd2_chapter_23_init；ghidra 0x247E2, 0x24812, 0x2485B, 0x248A0, 0x248D5, 0x24919, 0x2494F, 0x249A1, 0x249ED, 0x24AFD fd2_chapter_23_end | 修改 | 原把第 12、13 頁寫成「15 回合」的內外，沒有說明第 15 回合屬於哪一邊 |
| 第 5 頁由事件 0x35 顯示 | ghidra 0x35342-0x3534A fd2_chapter_event_handler_35__ch23_mech_captain_defeat | 修改 | 原表漏了這一頁 |
| 第 6、7 頁由掉落物直接顯示，中毒致死不顯示 | data FDFIELD.DAT[67]+0x99-0x9B；data FDFIELD.DAT[67]+0xB3-0xB5；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 原表漏了這兩頁 |

## L182-199 14:e024d02160e7

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個回合事件與一個擊倒事件，沒有踩格與調查事件 | data FDFIELD.DAT[67]+0x03-0x82；data FDFIELD.DAT[67]+0xCD-0xCF；run 自寫腳本解出全部觸發項目 | 修改 | 原漏了擊倒首領的事件 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原以 enemy_turn_intro 稱呼觸發時機 |
| 事件 0x34 的內容與四次的結果 | ghidra 0x352E2-0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene；ghidra 0x35822-0x35893 fd2_cinematic_place_spawn_group_with_white_flash；data FDFIELD.DAT[67]+0x03-0x0E | 修改 | 原把第 18 回合的 8 名寫成機甲射手 |
| 援軍當回合就行動 | ghidra 0x1A554-0x1A58F fd2_run_full_turn_cycle | 修改 | 原文沒有寫 |
| 事件 0x35 的內容 | ghidra 0x35321-0x3535C fd2_chapter_event_handler_35__ch23_mech_captain_defeat；ghidra 0x35BBA fd2_kill_runtime_chars_from_index_to_end | 修改 | 原文沒有寫 |
| 要讓羅德曼加入就不會遇到援軍 | ghidra 0x248B5-0x248BC fd2_chapter_23_end；data FDFIELD.DAT[67]+0x03-0x0E | 修改 | 原文沒有寫；第一批有人的援軍在第 15 回合 |

## L203-711 474:1f1328e0cc1f

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_23.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_23.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章中規模最大、開場與結尾都是各章之冠 | ghidra 0x3231B fd2_chapter_01_init | 刪除 | 原在概要與「特殊機制」；第 1 章的開場函式更大 |
| 唯一在章內重新載入地圖、進入第二戰場的章節 | ghidra 0x25757 fd2_chapter_30_end | 刪除 | 原在概要與「特殊機制」；第 30 章結尾也會載入地圖，而且本章換地圖後沒有戰鬥 |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33775, 0x337A6, 0x337D7 fd2_chapter_23_init；ghidra 0x2482C, 0x24875, 0x248EF, 0x24ABC fd2_chapter_23_end | 刪除 | 內容併入開場與結尾的步驟 |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 對話一節的導言 | ghidra 0x35342 fd2_chapter_event_handler_35__ch23_mech_captain_defeat | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 22"
file = "FDTXT.DAT"
entry = 23
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

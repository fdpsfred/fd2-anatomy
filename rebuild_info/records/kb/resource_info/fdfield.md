# resource_info/fdfield.md

判斷者：agent
commit：842d66e55

## L3-5 3:48f53b764ef1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張地圖三份資料：地圖格子、戰場設定、出場位置 | src src/include/rsrc.h:157-164；ghidra 0x108C9-0x108EB, 0x108F0-0x10907, 0x1090C-0x10920 fd2_load_chapter_battle_data | 修改 | 原寫「每章地圖、tile event 表、char spawn 位置表」，混用英文舊名 |
| 檔案 243,169 bytes、LLLLLL archive、99 筆 | data FDFIELD.DAT+0x0-0x195；repo resource_info/overview.md | 保留 | |

## L9-15 6:c40a728d19ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 chapter_id 占連續三筆，依序是地圖格子、戰場設定、出場位置表，由同一個函式載入到三個全域指標 | ghidra 0x108C9-0x108EB, 0x108F0-0x10907, 0x1090C-0x10920 fd2_load_chapter_battle_data；src src/include/rsrc.h:157-164；src src/rsrc/rsrc.c:355-364 fd2_load_chapter_battle_data | 修改 | 第二筆原稱 tile_event，改用 src/ 的型別名稱；原寫位置表「+0 是圖像參照、+2 是 x、+4 是 y」是錯的，正確格式寫在出場位置表一節 |

## L17-23 6:431d4e2717cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| chapter_id 0–29 是第 1–30 章，另外三個只演過場、不進入戰鬥 | src src/include/common.h:61-63；src src/field/chinit.c:52-155 fd2_chapter_01_init；ghidra 0x25855-0x25870 fd2_chapter_30_end | 保留 | |
| chapter_id 30 是結局：第 30 章結尾載入一次，最後的結局演出再載入一次 | ghidra 0x25855-0x25870 fd2_chapter_30_end；ghidra 0x2C437 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:766-766 fd2_play_final_chapter_30_ending；src src/field/chend2.c:1223-1226 fd2_chapter_30_end | 修改 | 原把職員表也列在第 30 章結尾下，那屬於後面的結局演出 |
| chapter_id 31 是序章第二個場景，放置群組 0、1、3、5 | ghidra 0x3252E-0x32538, 0x32553-0x32555, 0x3260E-0x32610, 0x3269A-0x3269C fd2_chapter_01_init；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 保留 | |
| chapter_id 32 是序章第一個場景，只放置群組 0 | ghidra 0x32326-0x32330 fd2_chapter_01_init；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 保留 | |

## L25-30 5:5d3e047f930b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 23 章結尾直接載入第 69 筆（第 24 章的地圖）當後半段演出的場景，不重新載入戰場設定與出場位置 | ghidra 0x24A3E-0x24A9A fd2_chapter_23_end；src src/field/chend2.c:592-603 fd2_chapter_23_end | 修改 | 原寫「第 23 章第二段戰場」，實際是戰鬥結束後的演出；原寫「唯一一個章內重新載入的章節」不精確，第 30 章結尾也會載入另一張地圖，只是經過共用的載入函式 |
| 讀取戰場進度時只從檔案載入地圖與出場位置表，戰場設定用存檔的那一份 | src src/life/main.c:420-447 fd2_load_save_and_init_engine；ghidra 0x1015D, 0x1020F fd2_load_save_and_init_engine | 修改 | 原文沒有寫，補上；檔名字串 0x51A59 的七處引用全部看過 |

## L34-70 36:fbe19b8db482

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33 張地圖的編號、寬高、各項數量 | compare 各地圖一覽 | 修改 | 原有兩張表，一張只是把編號公式算出 30 列，一張列檔案長度；合併成一張，補上地圖寬高、我方欄位數與踩格事件數 |
| 各地圖的名稱（第幾章、結局、序章場景） | src src/include/common.h:61-63；src src/field/chinit.c:52-155 fd2_chapter_01_init | 修改 | 原用 ending_map、prologue_map_a 等代號 |
| 回合事件與踩格事件每張地圖最多各 16 項，表中只算有內容的 | src src/include/field.h:42-46；run 逐張數 turn_events 不等於 FF FF 00 與 step_events 的 handler_idx 不等於 0xFF 的項目，合計 78 與 13 | 修改 | 原寫踩格事件「16 項全部使用、沒有空項」是錯的，只有 13 項有內容 |

## L74-83 8:c47651b83f04

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭是 int16 寬、高，之後逐列存放每格 4 bytes | ghidra 0x10925, 0x1092E fd2_load_chapter_battle_data；src src/include/battle.h:100-128；run 33 張地圖的長度都等於 4 + 寬 × 高 × 4 | 修改 | 原文只有名稱，沒有寫格式，補上 |
| tile_word 低 10 位元是圖磚編號，flags 低 5 位元是事件編號 | ghidra 0x12E4E-0x12E79 fd2_read_tile_attribute_at_pos；src src/include/battle.h:132-136 | 修改 | 原文沒有寫，補上 |
| 其餘位元與 range_mark 只在執行時使用，檔案裡都是 0；載入後清除並把 range_mark 設成 0xFF | ghidra 0x4DC07-0x4DC2D fd2_battle_reset_tile_transient_state；src src/include/battle.h:105-110；run 檢查 33 張地圖每一格，這三處全部是 0 | 修改 | 原文沒有寫，補上 |

## L85-88 3:88b76f2a2515

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚有寶箱或埋藏位元時，事件編號直接指向 pickups，0 也有效 | ghidra 0x190E6-0x190FC, 0x191BE-0x191D0 fd2_handle_tile_event_interaction；src src/include/field.h:116-116；run 列出有寶物位元的格子的事件編號，各章都從 0 開始 | 修改 | 原文沒有寫兩張表的分法，補上 |
| 其他圖磚指向 step_events[事件編號 − 1]，0 表示沒有事件 | ghidra 0x13A64-0x13A83 fd2_check_tile_event_post_action；src src/battle/btl_turn.c:276-295 fd2_check_tile_event_post_action | 修改 | 原文只寫「事件編號不為 0 時觸發」，沒有寫減 1 |

## L92-102 10:0e9d779db9db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭 0x83 bytes，後面每筆 0x1A bytes；七個欄位的位移與大小 | src src/include/field.h:110-126 | 修改 | 位移都對，欄位名稱全部改用 src/ 的 |
| tile_set_id 是圖磚組編號，33 份都等於自己的 chapter_id | ghidra 0x10937-0x1096F fd2_load_chapter_battle_data；run 逐張讀第 chapter_id × 3 + 1 筆的第一個 byte，33 筆依序是 0–32 | 修改 | 原名 shap_id |
| party_slot_count 是我方欄位數、spawn_record_count 是出場紀錄數 | ghidra 0x10987-0x1099A fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:381-386 fd2_load_chapter_battle_data | 修改 | 原寫「玩家方角色數」；隊員不足時欄位會空著，所以是欄位數 |

## L104-109 4:dc915f7cc2a8

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式只讀前 spawn_record_count 筆 | ghidra 0x10BCC-0x10BF6 fd2_place_spawn_group_and_dump_tmp；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp | 保留 | 原文附一段迴圈程式碼，改成一句話 |
| 第 1 章與 chapter_id 31 各多 1 筆且內容相同，chapter_id 32 多 10 筆盜賊 | data FDFIELD.DAT[1]+0x38F-0x3A8；data FDFIELD.DAT[94]+0x38F-0x3A8；data FDFIELD.DAT[97]+0x38F-0x492；repo assets/proper_nouns.md | 修改 | 改正：原寫「有兩份檔案」，實際有三份（chapter_id 0、31、32）；逐份比較筆數欄與資料長度，其他 30 份沒有多的紀錄 |
| 第 1 章與 chapter_id 31 另有列在筆數之內、卻不會出場的單位 | repo cut_content/story.md；ghidra 0x10BCC-0x10BF6 fd2_place_spawn_group_and_dump_tmp | 改成連結 | 補充；名單與出場組在 C073、C035 |

## L111-111 1:74e49031843c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| chapter_id 31 的三張表與第 1 章相同，但不進入戰鬥所以沒有作用 | data FDFIELD.DAT[1]+0x3-0x82；data FDFIELD.DAT[94]+0x3-0x82；ghidra 0x3252E-0x32538 fd2_chapter_01_init；ghidra 0x1A4C5, 0x1A552, 0x1A78B fd2_run_full_turn_cycle | 修改 | 原把這 4 項算進使用中的回合事件而沒有說明，補上 |

## L115-123 8:208fec671b88

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| turn 是觸發的回合，從 1 起算 | ghidra 0x1A828-0x1A85A fd2_fire_chapter_turn_events_for_phase；src src/battle/btl_init.c:41-41 | 保留 | |
| handler_idx 是事件函式表的索引 | ghidra 0x1A828-0x1A85A fd2_fire_chapter_turn_events_for_phase；src src/include/field.h:50-59 | 修改 | 原名 event_code |
| phase 是哪一方的回合開始前觸發：0 敵方、1 友軍、2 我方 | ghidra 0x1A4C5, 0x1A552, 0x1A78B fd2_run_full_turn_cycle；src src/battle/btl_turn.c:829-841 fd2_fire_chapter_turn_events_for_phase | 修改 | 原把 1 寫成「我方回合結束」，實際是接下來要行動的友軍，改用陣營說明 |
| 空項是 FF FF 00，程式沒有特別處理 0xFF | ghidra 0x1A828-0x1A85A fd2_fire_chapter_turn_events_for_phase；run 33 份的 528 項中 450 項是 FF FF 00 | 修改 | 原寫「30 章共 406 個空項」，數量可由一覽表算出，拿掉 |
| 第 9、27–30 章共 11 項的 turn 是 0xFF 而 handler_idx 有效，等劇情函式寫入回合數 | run 列出 turn 為 0xFF 而 handler_idx 不為 0xFF 的項目：第 9 章 2、第 27 章 2、第 28 章 3、第 29 章 3、第 30 章 1；ghidra 0x34AA7-0x34AC5 fd2_chapter_event_handler_1e__ch9_laiten_defeat；ghidra 0x358AD-0x358BA fd2_chapter_event_handler_3e__ch27_arm_turn_event；ghidra 0x359B0-0x359BB fd2_chapter_event_handler_41__ch28_arm_turn_event；ghidra 0x35A39-0x35A44 fd2_chapter_event_handler_43__ch28_arm_turn_event；ghidra 0x35AED-0x35AF8 fd2_chapter_event_handler_45__ch28_arm_turn_event；ghidra 0x35D38-0x35D5C fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；ghidra 0x35D90-0x35D9D, 0x35DE6-0x35DF1 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene；ghidra 0x35F81-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump | 修改 | 原只說是「動態啟動候選」，逐項找到啟動它的函式 |
| 第 27 章第 2 項沒有函式寫入回合，不會觸發 | data FDFIELD.DAT[79]+0x6-0x8；src src/field/chevt2.c:687-696；run 在 src/ 列出所有寫入 turn_events 的地方，第 27 章只寫第 1 項 | 修改 | 原文沒有寫，補上 |

## L125-125 1:19c2e493ba60

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發流程的說明在 field.md | repo program_info/field.md | 改成連結 | 原文在兩張事件表各寫一次觸發流程與動態啟動的說明，正本在 field.md，只留連結 |

## L129-135 6:f6c7c266af06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| handler_idx 是同一張函式表的索引，0xFF 表示沒有 | ghidra 0x13A87-0x13A95 fd2_check_tile_event_post_action；src src/include/field.h:62-65 | 修改 | 原名 consequence_idx |
| trigger 0 是走到格子上，1 是在格子上完成行動 | src src/include/field.h:71-75；ghidra 0x13175；ghidra 0x18AEF, 0x18B0C, 0x18B66 fd2_player_action_menu_loop；ghidra 0x13E6C-0x13E77 fd2_enemy_turn_action_dispatcher | 修改 | 原寫「0/1/2 對應 post-walk/post-attack/etc.」；沒有 2 這個值 |
| 528 項只有 13 項有內容 | run 數 33 份 step_events 中 handler_idx 不等於 0xFF 的項目，得 13 | 修改 | 原寫每章 16 項全部使用，是錯的 |
| 檢查函式只記下 handler_idx，由行動迴圈之後呼叫 | ghidra 0x13A87-0x13A95 fd2_check_tile_event_post_action；src src/battle/btl_turn.c:287-294 fd2_check_tile_event_post_action；repo program_info/field.md | 保留 | |

## L139-150 11:12c775bbaeaa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| kind 1 byte、param uint16 | src src/include/common.h:655-658；ghidra 0x191BE-0x191D0 fd2_handle_tile_event_interaction | 保留 | |
| 五個種類的名稱與 param 意義 | src src/include/common.h:379-385；ghidra 0x1AC73-0x1ACCC, 0x1AB90-0x1ABFD, 0x1AC05-0x1AC1A, 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原文沒有列種類，補上 |
| 3 與 0xFF 只用在出場紀錄的掉落物 | run 統計 33 份 pickups 的 kind，只有 0（484 項）、1（36 項）、2（8 項） | 修改 | 補上 |

## L152-154 3:6ffeb7f76b6b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 玩家調查寶物時讀取，0、1 以外都當成事件 | ghidra 0x191D5-0x19239, 0x19429, 0x194E3-0x194E8, 0x1950E-0x19511 fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:43-192 fd2_handle_tile_event_interaction | 修改 | 原只寫「寶箱、地圖物品由此觸發」 |
| AI 類別 5 走到寶物格時讀取 | ghidra 0x13CBF-0x13CD6 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:738-755 fd2_enemy_turn_action_dispatcher | 修改 | 補上 |
| 沒用到的項目多半填 0，要看地圖有沒有格子指到它 | run 對照 33 張地圖有寶物位元的格子與 pickups，沒有格子指到的項目，除第 1、2 章的第 12–15 項與 chapter_id 31（照抄第 1 章、地圖上沒有寶物）外都是 0 | 修改 | 原寫每章 16 項全部使用，是把 0 當成有內容 |

## L158-175 17:02beda2436f4

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由 fd2_init_runtime_char_for_battle 讀取，各欄位的位移與大小 | ghidra 0x10D6C-0x10FCE fd2_init_runtime_char_for_battle；src src/include/field.h:77-107 | 修改 | 位移都對，欄位名稱全部改用 src/ 的，C 結構改成表格 |
| team 0 敵方、1 友軍、2 我方 | ghidra 0x10D92 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:173-173 fd2_init_runtime_char_for_battle | 保留 | |
| char_id 小於 0x44 用角色基礎值與成長表，0x44 以上用 enemy_data | ghidra 0x10D99-0x10DA8, 0x10E28-0x10EB9 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:175-200 fd2_init_runtime_char_for_battle | 保留 | |
| +0x02 是 AI 類別 5 要去取的寶物編號 | ghidra 0x10FC8 fd2_init_runtime_char_for_battle；ghidra 0x13AEB, 0x13C42-0x13C59 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:683,726-759 fd2_enemy_turn_action_dispatcher | 修改 | 原寫「初始 AI 目標的角色編號」，是錯的 |
| +0x03 沒有程式讀取，見 C015 | repo cut_content/units.md；ghidra 0x10D6C-0x10FCE fd2_init_runtime_char_for_battle；ghidra 0x10BE4 fd2_place_spawn_group_and_dump_tmp | 改成連結 | 原列出檔案中的值「多半是 1，也有 2、11、255」；值的統計搬到 C015 |
| level、item_ids、spells_known_bitmap | ghidra 0x10D8A, 0x10F06-0x10F69, 0x10F7F-0x10F99 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:213-237 fd2_init_runtime_char_for_battle | 修改 | 原把 8 格道具拆成 8 個欄位，合併成一個陣列 |
| ai_class 低 4 位元是類別，0x40 與 0x80 是旗標 | ghidra 0x10FB6 fd2_init_runtime_char_for_battle；ghidra 0x13AD4-0x13AD9 fd2_enemy_turn_action_dispatcher；src src/include/common.h:390-406 | 修改 | 原寫「高 4 位元是旗標」，只有兩個位元有意義 |
| +0x12、+0x13 是 AI 類別的參數 | ghidra 0x10FBC, 0x10FC2 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:242-243 fd2_init_runtime_char_for_battle | 修改 | 原寫 +0x12 是類別 1、9、11 的目標，+0x13 是類別 7 的目的格；類別對不上，見下一段 |
| +0x14、+0x19 沒有程式讀取，都是 0 | ghidra 0x10D6C-0x10FCE fd2_init_runtime_char_for_battle；repo cut_content/units.md；run 統計全部 1899 筆（含筆數欄之外的 12 筆），兩個欄位全部是 0 | 改成連結 | 補上連結，細節在 C016；+0x19 改寫成「同 +0x14」 |
| +0x15 是出場群組 | ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp | 保留 | |
| +0x16 起 3 bytes 是掉落物，格式同 drop_record | ghidra 0x10FA8-0x10FB2 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:239-240 fd2_init_runtime_char_for_battle；src src/include/field.h:90-90 | 修改 | 原拆成三個 pickup 欄位，並對到舊的結構名稱 |

## L177-182 5:00fe10b2762e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前兩格視為已裝備；第一個是 0xFF 時第二個改放第 1 格，第 2 格留空 | ghidra 0x10F06-0x10F31 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:213-223 fd2_init_runtime_char_for_battle | 修改 | 原只寫在欄位註解，且沒有寫裝備狀態 |
| 第 2 格只寫旗標 0x80、編號不寫；會出場的只有第 2 章六名村民與第 10 章卡納恩三世 | ghidra 0x10F27-0x10F31 fd2_init_runtime_char_for_battle；run 掃過 1887 筆出場紀錄：第一個道具是 0xFF 的 26 筆中，只有這 7 筆會出場，第 3～8 格都是空的 | 保留 |  |
| 序章第一個場景第 0、1 筆的 char_id 是 0x30、0x42，超出 32 筆的角色基礎表 | ghidra 0x10E2C fd2_init_runtime_char_for_battle；ghidra 0x4E4E8；data FDFIELD.DAT[97] | 保留 |  |

## L184-189 5:e44b0d72a66a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 3、9 的 ai_param1 是目標單位的 char_id | ghidra 0x13B7D, 0x13DA5 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:696-712 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:769-778 fd2_enemy_turn_action_dispatcher | 修改 | 原寫類別 1、9、11 的目標角色 |
| 類別 4、7、10 的兩個參數是目的格 x、y | ghidra 0x13BF6-0x13BFA, 0x13D43-0x13D47, 0x13DFD fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:713-721 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:756-766 fd2_enemy_turn_action_dispatcher | 修改 | 原只寫 +0x13 是類別 7 的目的格 |
| 其他類別不使用 | src src/battle/btl_ai.c:675-795 fd2_enemy_turn_action_dispatcher | 修改 | 補上；類別 5 的分支把這兩個區域變數拿去放寶物的種類與參數，不讀紀錄的值 |

## L191-192 2:e8a6bb4ae387

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 5 取得寶物後改成類別 7，走到目的格離場 | ghidra 0x13D20, 0x13D72-0x13D8D fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:752-766 fd2_enemy_turn_action_dispatcher | 修改 | 補上 |
| 劇情函式會換掉類別，例如第 4 章的四個獸人 | ghidra 0x345AB-0x345B1 fd2_chapter_event_handler_0c__ch4_orc_flee；data FDFIELD.DAT[10]+0x23D-0x2A4；repo assets/proper_nouns.md | 修改 | 補上 |
| 其他類別的紀錄也可能填了這兩個參數 | run 統計各類別中參數不為 0 的紀錄：類別 0 有 77 筆、類別 2 有 82 筆、類別 8 有 48 筆 | 修改 | 補上 |

## L194-197 4:0cbf4c6f4963

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐筆比較 spawn_group 與引數，相等才放置 | ghidra 0x10BE4-0x10BEA fd2_place_spawn_group_and_dump_tmp；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp | 保留 | |
| 群組 0 在載入戰場資料時放置，其他由各章的函式放置 | ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；src src/field/chevt1.c:172-193 | 修改 | 補上群組 0 由誰放置 |
| 第 1 章第 3 回合放置群組 3，讓哈諾登場 | ghidra 0x341F0-0x341F2 fd2_chapter_event_handler_00__ch1_hanno_recruit；data FDFIELD.DAT[1]+0x3-0x5；data FDFIELD.DAT[1]+0x16D-0x186；repo assets/proper_nouns.md | 保留 | |

## L199-200 2:284f08ca0195

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 15 章第 33 筆的掉落種類是 0xCB，擊倒後什麼都不會得到 | data FDFIELD.DAT[43]+0x3F3-0x3F5；ghidra 0x1AC29 fd2_process_battle_drop_entries | 修改 | 原文沒有寫，補上 |
| 推論是原本要填道具 0xCB（藍寶石）而填錯一格 | infer 0xCB 正好是藍寶石的道具編號，其他 1886 筆的種類都在 0–3 與 0xFF 之內，檔案本身無法證明原意 | 修改 | 補上，標明是推論 |

## L204-213 8:67460882f4c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭 uint16 筆數，每筆 6 bytes：x、y、char_id，x 與 y 只讀低 byte，char_id 與筆數沒有程式讀取 | ghidra 0x10C85-0x10C9B fd2_init_runtime_char_for_battle；ghidra 0x10A83-0x10A97 fd2_load_chapter_battle_data；src src/include/rsrc.h:183-207；run 33 份的長度都是 2 + 6 × 筆數，前 spawn_record_count 筆的 char_id 都等於出場紀錄的 | 修改 | 原寫「每筆 +0 是圖像參照、+2 是 x、+4 是 y」，是漏看開頭的筆數而錯開 2 bytes |
| 前面依序對應出場紀錄，後面是我方隊員的位置，筆數等於兩者相加 | ghidra 0x10A5B-0x10A6A fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:414-434 fd2_load_chapter_battle_data；run 33 份的筆數都等於 party_slot_count + spawn_record_count | 修改 | 補上 |

## L215-216 2:f01bc92f3073

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 通常放在離指定位置最近、沒有其他單位的格子；旗標不是 0 時直接放在指定位置 | ghidra 0x10CB7-0x10D5A fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:136-157 fd2_init_runtime_char_for_battle | 修改 | 補上，原文與其他文件都沒有寫 |

## L220-222 3:2e21cdbf376a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支工具的用途 | run python tools/decoders/fdfield_event_decoder.py --chapter 7；run python tools/decoders/fdfield_char_spawn_decoder.py --chapter 7；run python tools/decoders/fdfield_layout_inspector.py --all | 修改 | 補上第三支工具 |

## 比對 各地圖一覽

```toml
kind = "table"
basis = "FDFIELD.DAT 第 i×3 筆開頭是 int16 寬、高（0x10925、0x1092E）；第 i×3+1 筆 +1、+2 是我方欄位數與出場紀錄數（0x10987-0x10995），+3 起 16 項 3 bytes 的回合事件，+0x33 起 16 項 2 bytes 的踩格事件。空項是 FF FF 00 與 handler_idx 0xFF。地圖名稱由判斷者依 enum chapter_id 寫"
heading = "各地圖一覽"
indexes = 'range(33)'

[columns]
"章" = 'str(i + 1) if i < 30 else v["extra"][i - 30]'
"chapter_id" = 'i'
"編號" = 'f"{i * 3}–{i * 3 + 2}"'
"地圖寬×高" = 'str(i16(dat("FDFIELD.DAT", i * 3), 0)) + "×" + str(i16(dat("FDFIELD.DAT", i * 3), 2))'
"我方欄位數" = 'u8(dat("FDFIELD.DAT", i * 3 + 1), 1)'
"出場紀錄數" = 'u8(dat("FDFIELD.DAT", i * 3 + 1), 2)'
"回合事件" = 'sum((u8(dat("FDFIELD.DAT", i * 3 + 1), 3 + k * 3), u8(dat("FDFIELD.DAT", i * 3 + 1), 4 + k * 3), u8(dat("FDFIELD.DAT", i * 3 + 1), 5 + k * 3)) != (0xFF, 0xFF, 0) for k in range(16))'
"踩格事件" = 'sum(u8(dat("FDFIELD.DAT", i * 3 + 1), 0x33 + k * 2) != 0xFF for k in range(16))'

[values]
extra = ["結局", "序章第二個場景", "序章第一個場景"]
```

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章的編號對照表 | src src/include/rsrc.h:157-164 | 刪除 | 只是把編號公式算出來，已併入「各地圖一覽」 |
| 各份戰場設定的檔案長度 | data FDFIELD.DAT[1] | 刪除 | 由出場紀錄數就能算出，例外的兩種情況已寫在戰場設定一節 |
| 三張額外地圖的各筆長度 | data FDFIELD.DAT[90]；data FDFIELD.DAT[93]；data FDFIELD.DAT[96] | 刪除 | 由寬高與筆數就能算出 |
| 第 23 章結尾先把目前章節編號加 1 | src src/field/chend2.c:569-601 fd2_chapter_23_end | 刪除 | 屬於章節流程，與檔案格式無關 |
| 出場紀錄總數 1887 | run 加總 33 份的 spawn_record_count，得 1887 | 刪除 | 數字正確，但由一覽表就能加總 |

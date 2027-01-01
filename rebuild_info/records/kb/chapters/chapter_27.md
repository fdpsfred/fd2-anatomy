# chapters/chapter_27.md

判斷者：agent
commit：2fa3e8dde

## L3-4 2:b2d5cfa9ae24

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抵達古代人的遺跡，尋找通往黃金城的轉送站 | data FDTXT.DAT[27] | 保留 |  |
| 機甲兵衝擊悠妮，想讓她恢復成控制中樞，反而使她恢復記憶 | data FDTXT.DAT[27]；ghidra 0x33B9E-0x33C98 fd2_chapter_27_init | 修改 | 原只寫被傳導衝擊喚醒記憶 |
| 有天空之鑰接第 28 章，沒有就在這裡結束 | ghidra 0x25186-0x25191, 0x25338, 0x25462 fd2_chapter_27_end | 修改 | 原以 GOOD／BAD ENDING 稱呼 |

## L8-8 1:2ca13abdf559

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有角色加入 | ghidra 0x33AF1-0x33C9C fd2_chapter_27_init；ghidra 0x250CC-0x25463 fd2_chapter_27_end；data FDFIELD.DAT[79]+0x83-0x8A2 | 保留 | 80 筆出場紀錄都是敵方，開場與結尾函式都沒有加入隊伍的呼叫 |

## L12-19 6:45d542f8a605

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 79 筆，共 80 筆，全部是敵人且都有機會出場 | data FDFIELD.DAT[79]+0x02；data FDFIELD.DAT[79]+0x83-0x8A2；run 自寫腳本逐筆解出 80 筆，出場群組只有 0～5，沒有 0xFF | 保留 |  |
| 群組 0 載入時放置，47 名 | src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；data FDFIELD.DAT[79]+0x83-0x548 | 修改 | 原沒有分群組 |
| 群組 1、2 的時機與人數 | ghidra 0x35898-0x358E5；src src/field/chevt2.c:687-696 fd2_chapter_event_handler_3e__ch27_arm_turn_event；src src/field/chevt2.c:722-728 fd2_chapter_event_handler_3f__ch27_spawn_cutscene；data FDFIELD.DAT[79]+0x549-0x680 | 修改 | 原只寫「各回合援軍波次」 |
| 群組 3、4、5 的時機與人數 | ghidra 0x35918-0x35949 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；data FDFIELD.DAT[79]+0x681-0x8A2 | 修改 | 原文沒有寫這三批援軍 |
| AI 類別 0、2、3 與 0x80 的意義 | repo program_info/battle.md；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher；ghidra 0x1589F-0x15927 fd2_score_item_candidate | 改成連結 | 原寫成 default_attacker／aggressive_physical／targeted_approach |
| 單位的數值 | repo assets/enemies.md | 改成連結 | 原以 enemy_data 編號列出 |

## L21-43 22:df255f3f3156

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的群組、紀錄、單位、等級、數量與 AI 類別 | data FDFIELD.DAT[79]+0x83-0x8A2；run 自寫腳本逐筆解出 80 筆，與表相同 | 修改 | 機甲射手 (0x72) 與機甲突擊兵 (0x70) 的名稱原來互換；光束炮座改成光束砲座；加上群組與紀錄編號 |
| 紀錄 11、12 跟隨機甲隊長 | data FDFIELD.DAT[79]+0x1A1-0x1D4；ghidra 0x13AEF-0x13DE0 fd2_enemy_turn_action_dispatcher | 修改 | 原稱 targeted_approach；AI 類別 3 的參數是 0x74 |
| 單位編號的排列 | src src/rsrc/rsrc.c:422-452 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-514 fd2_place_spawn_group_and_dump_tmp；data FDFIELD.DAT[79]+0x01 | 修改 | 原寫成 chars[1]，沒有寫其他單位的編號 |

## L47-58 10:fcf82630331b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個寶箱的位置與內容 | data FDFIELD.DAT[78]；data FDFIELD.DAT[79]+0x53-0x79；data FDSHAP.DAT[53]；run 自寫腳本掃過 31×57 格，有寶物屬性的是這六格 | 修改 | 原稱走上去就拾取，沒有寫位置；寶物要調查才拿得到 |
| 群組 3 有五名的出場位置在寶箱上 | data FDFIELD.DAT[80]；data FDFIELD.DAT[78]；run 自寫腳本比對紀錄 59～65 的位置 | 修改 | 原文沒有寫；只有 (15,48) 不是出場位置 |
| 敵人沒有道具或金錢，三個機甲隊長觸發事件 0x40 | data FDFIELD.DAT[79]+0x153-0x1A0；run 自寫腳本逐筆解出掉落物，其餘都是 0xFF | 修改 | 原文沒有寫 |

## L62-68 5:219c853ff8d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出戰前有城鎮，三家店的商品 | ghidra 0x62694-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:347-385 fd2_chapter_transition_menu | 修改 | 原稱本章沒有城鎮、第 26 章是最後一個；表從第 2 章開始，第 25 筆就是第 27 章 |
| 神秘商店停在酒店按 Ctrl+F6 | ghidra 0x62696 data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原文沒有寫；掃描碼 0x63 |
| 第 28～30 章都沒有城鎮 | repo assets/tables/chapter_no_town_flag.md；ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table | 改成連結 | 索引 27～29 都是 1 |

## L72-94 23:5ac9b8755d78

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件 | repo program_info/field.md；ghidra 0x20A87 fd2_chapter_22_27_28_post_action_shared；src src/field/chpost.c:482-492 fd2_chapter_22_27_28_post_action_shared | 改成連結 | 原在「特殊機制」與「Post-action handler」各寫一次 |
| 打倒第三個機甲隊長時敵人全部倒下 | ghidra 0x35979-0x3598A fd2_chapter_event_handler_40__ch27_mech_captain_defeat；src src/battle/btl_turn.c:1238-1247 fd2_kill_runtime_chars_from_index_to_end | 修改 | 原文沒有寫 |
| 悠妮必須出場，排在單位 1 | ghidra 0x31C70-0x31C7B, 0x31CEF-0x31CF8 fd2_run_recruitment_or_branch_screen；repo program_info/util.md | 修改 | 原寫成編成畫面的 pin 表 |
| 鑰匙要在出戰的 16 人身上，開場與結尾各查一次 | ghidra 0x24B24-0x24B4C fd2_any_char_has_item；src src/util/misc.c:45-59 fd2_any_char_has_item；ghidra 0x33B3F fd2_chapter_27_init；ghidra 0x25186 fd2_chapter_27_end | 修改 | 原寫「隊伍持有」；程式只看單位 0～0xF |
| 鑰匙的來源 | repo assets/items.md | 改成連結 | 原把跨章的兌換鏈整段寫在這裡；連到「天空之鑰」一節 |
| 過關後名單中的每個人都復原，陣亡的也復活 | ghidra 0x25089-0x250CB fd2_restore_all_chars_full_hp_mp；src src/battle/btl_init.c:376-393 fd2_restore_all_chars_full_hp_mp；ghidra 0x2533E fd2_chapter_27_end | 修改 | 原只寫結尾演出前復活 16 人，沒有寫整份名單都會復活 |
| 機甲守衛的修理套件 | data FDFIELD.DAT[79]+0x1A1-0x208；ghidra 0x60BD7-0x60BED；ghidra 0x1C947-0x1C98D fd2_apply_hp_heal_and_award_xp；ghidra 0x1589F-0x15927 fd2_score_item_candidate；src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use | 修改 | 原文沒有寫。目標剩三分之一以下得 8 分、一半以下得 3 分，帶 0x80 的機甲隊長加三倍，合計達到 6 分就可能使用 |
| 光束砲座不能移動，只沿直線射 15 格 | data FDFIELD.DAT[79]+0x83-0x152；data FDFIELD.DAT[79]+0x515-0x548；src src/battle/btl_ai.c:653-806 fd2_enemy_turn_action_dispatcher；repo assets/items.md | 修改 | 原文沒有寫；光束炮 (0x4F) 的基礎攻擊射程是 0 |
| 中央平台要會飛的隊員、龍劍士或傳送才上得去 | data FDFIELD.DAT[78]；data FDSHAP.DAT[53]；run 自寫腳本從 (15,56) 展開可走範圍，走不到平台；src src/input/input.c:930-956 fd2_wait_for_action_target_input；repo assets/tables/movement_cost.md | 修改 | 原文沒有寫；傳送只看目的地那一格能不能站 |
| 機甲隊長死於中毒時少算一個 | repo program_info/known_bugs.md；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages；ghidra 0x358F9-0x35997 fd2_chapter_event_handler_40__ch27_mech_captain_defeat | 改成連結 | 原文沒有寫；計數在事件 0x40，中毒死亡不執行掉落處理 |
| 最後一個隊員踩到的事件會遺失，用「行軍」走過 y = 39 不會 | repo program_info/known_bugs.md；ghidra 0x17104-0x1712D fd2_field_command_menu_loop | 改成連結 | 原文沒有寫；影響事件 0x3E 與 0x54，行軍時每個單位走完就執行事件 |
| 光束砲座不優先攻擊打得倒的隊員，發射動畫少播前幾格 | repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 沒有天空之鑰的結局，第 23 頁捲動後留下直線 | repo program_info/known_bugs.md；ghidra 0x2C0A1-0x2C0B7 fd2_play_game_ending_cinematic | 改成連結 | 原文沒有寫 |
| 介紹隊員時按鍵會跳到悠妮 | repo program_info/known_bugs.md；ghidra 0x2C0B7-0x2C18F fd2_play_game_ending_cinematic；ghidra 0x2C950-0x2C961 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:737-929 fd2_play_final_chapter_30_ending | 改成連結 | 原文沒有寫；本章的結局沒有分支地接到同一個函式，按鍵把隊員編號設成 1 |
| 機甲隊長、機甲守衛、機甲兵、光束砲座的 DP 是 596、548、518、480 | data FDFIELD.DAT[79]+0x83-0x8A2；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；ghidra 0x602AD data_fd2_battle_item_effect_table；src src/battle/btl_init.c:173-199 fd2_init_runtime_char_for_battle；run 自寫腳本以等級乘以每級係數，再加裝備的 DP，逐筆算出 | 修改 | 原文沒有寫，補上 |
| 鐵諾的熾炎刀可能替 DP 高的敵人補血 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C35 fd2_execute_special_attack_skill；ghidra 0x1C850-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 原文沒有寫，補上 |

## L100-106 6:28302059b75c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 | ghidra 0x33AF1-0x33C9C fd2_chapter_27_init；ghidra 0x51DD9 data_fd2_chapter_init_handler_table | 保留 |  |
| 結尾函式的位址與大小 | ghidra 0x250CC-0x25463 fd2_chapter_27_end；ghidra 0x51E51 data_fd2_chapter_end_handler_table | 保留 |  |
| 兩個函式的末段與別的函式共用 | ghidra 0x33C98 fd2_chapter_27_init；ghidra 0x25343 fd2_chapter_27_end；ghidra 0x3312D fd2_chapter_05_init；ghidra 0x1B5EA fd2_render_party_status_overview_content | 修改 | 原稱大型 init 並排名；改寫末段的去向 |

## L110-120 11:941ff2aa681c

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步驟 1～6 與頁碼 | ghidra 0x33AFB-0x33B9E fd2_chapter_27_init；src src/field/chinit.c:1192-1227 fd2_chapter_27_init；data FDFIELD.DAT[80] | 修改 | 原只列函式與頁碼 |
| 單位 0～0xE 散開後的位置，單位 0xF 留在 (15,56) | ghidra 0x63178-0x631CF；run 自寫腳本解出過場 0x4C 的五組動作，四組走路的名單只有單位 0～0xE | 修改 | 原只寫過場編號 |
| 三次光柱都以悠妮為中心 | ghidra 0x33BB9, 0x33C09, 0x33C66 fd2_chapter_27_init；src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade；data FDTXT.DAT[27]；infer 依對話捲動鏡頭與移動游標的規則逐頁推算，三次的中心都是 (16,54) | 修改 | 原稱三方人物施放魔法；對話中機甲兵說的是對悠妮的傳導衝擊 |
| 索爾轉向右邊停 15 個 tick | ghidra 0x33C24 fd2_chapter_27_init；run 自寫腳本解出過場 0x51 | 修改 | 原只寫過場編號 |
| 最後全部面向下方，游標移到索爾 | ghidra 0x3312D-0x33142 fd2_chapter_05_init；src src/field/chinit.c:1192-1227 fd2_chapter_27_init | 修改 | 原文漏寫清除面向 |

## L124-154 27:643080f76630

commit：af92ac231

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清除旗標、排到平台上、第 8 頁、檢查鑰匙 | ghidra 0x250CC-0x25191 fd2_chapter_27_end；ghidra 0x52306-0x52325；src src/field/chtrans.c:210-257 fd2_setup_chars_and_camera_for_intro | 修改 | 原寫成 chars[0..0xF].bFlags，沒有寫位置與面向 |
| 有天空之鑰的八個步驟 | ghidra 0x251AE-0x25343 fd2_chapter_27_end；src src/field/chend2.c:900-992 fd2_chapter_27_end；src src/gfx/palette.c:504-515 fd2_palette_overbright_settle_step_loop；data FDOTHER.DAT[0]；run 自寫腳本解出過場 0x53、0x54 | 修改 | 原以呼叫列出，沒有寫畫面上發生的事；六次閃白每級等 5、4、3、2、2、2 毫秒；色盤第 0xFF 格是 63,63,63 |
| 過場 0x54 後面沒有執行的停頓 | repo cut_content/story.md | 改成連結 | 原文沒有寫 |
| 沒有天空之鑰的七個步驟 | ghidra 0x2535F-0x25463 fd2_chapter_27_end；src src/field/chend2.c:900-992 fd2_chapter_27_end；src src/anim/anicombt.c:42-129 fd2_animate_status_effect_overlay_flicker；src src/spell/spellcin.c:559-641 fd2_animate_warp_teleport_char | 修改 | 原以呼叫列出 |
| 結局的內容 | repo assets/text/endgame_text.md | 改成連結 | 原只寫函式名 |

## L158-182 22:fbcf501f0340

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 27 筆，共 24 頁 | data FDTXT.DAT[27]+0x00-0x2F | 保留 |  |
| 第 0、3～7 頁由開場函式顯示 | ghidra 0x33B2D, 0x33B63, 0x33B8A, 0x33BE9, 0x33C43, 0x33C96 fd2_chapter_27_init | 保留 |  |
| 第 1、2 頁由事件 0x40 顯示 | ghidra 0x35918, 0x35979 fd2_chapter_event_handler_40__ch27_mech_captain_defeat | 修改 | 原稱由回合事件或踩格事件引用 |
| 第 8～16 頁由結尾函式顯示 | ghidra 0x25160, 0x251AE, 0x251E9, 0x25230, 0x25263, 0x2535F, 0x2539A, 0x253D5, 0x2543E fd2_chapter_27_end | 保留 |  |
| 第 17～23 頁在結局中顯示，頭像由程式指定 | ghidra 0x2BE44-0x2BE87, 0x2BF1C-0x2BF47, 0x2C080-0x2C0B7 fd2_play_game_ending_cinematic；src src/anim/aniend.c:540-541, 568-571, 601-604 fd2_play_game_ending_cinematic；data FDTXT.DAT[27] | 修改 | 原稱由回合事件或踩格事件引用 |

## L186-198 11:d460b346cdd5

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個踩格事件、一個回合事件、一個擊倒事件，沒有調查事件 | data FDFIELD.DAT[79]+0x03-0x82；data FDFIELD.DAT[79]+0x153-0x1A0；run 自寫腳本解出全部項目 | 修改 | 原只列回合事件 |
| 觸發的方式 | repo program_info/field.md | 改成連結 | 原有一長段說明改寫回合的機制 |
| 事件 0x3E | data FDFIELD.DAT[79]+0x33-0x52；data FDFIELD.DAT[78]；ghidra 0x35898-0x358C6 fd2_chapter_event_handler_3e__ch27_arm_turn_event；ghidra 0x51C89 data_fd2_chapter_event_handler_table；run 自寫腳本掃出觸發的 31 格 | 修改 | 原稱踩到石碑下方階梯；觸發的是 y = 39 整列 |
| 事件 0x3F | data FDFIELD.DAT[79]+0x03-0x05；ghidra 0x358C7-0x358E9 fd2_chapter_event_handler_3f__ch27_spawn_cutscene；src src/field/chevt2.c:267-282 fd2_cinematic_place_spawn_group_with_white_flash；src src/battle/btl_turn.c:268-300 fd2_check_tile_event_post_action | 修改 | 原稱「portrait 過場」；它只放置援軍，沒有對話 |
| 事件 0x40 | ghidra 0x358EA-0x3599A fd2_chapter_event_handler_40__ch27_mech_captain_defeat；src src/field/chevt2.c:761-783 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；ghidra 0x51C91 data_fd2_chapter_event_handler_table | 修改 | 原文沒有寫這個事件 |
| 事件 0x54 | data FDFIELD.DAT[78]；ghidra 0x360C0-0x360D3 fd2_chapter_event_handler_54__ch27_ai_ctrl；src src/field/chevt2.c:1567-1573 fd2_chapter_event_handler_54__ch27_ai_ctrl；ghidra 0x51CE1 data_fd2_chapter_event_handler_table；run 自寫腳本掃出觸發的格子 | 修改 | 原文沒有寫這個事件 |
| 用「行軍」走到不會觸發事件 0x54 | ghidra 0x13167-0x13175 fd2_walk_step_left；ghidra 0x18AEF, 0x18B0C, 0x18B66 fd2_player_action_menu_loop；ghidra 0x13E77 fd2_enemy_turn_action_dispatcher；ghidra 0x170C1-0x17145 fd2_field_command_menu_loop | 修改 | 原文沒有寫；行軍只經過走路函式，傳入的觸發方式是 0，這個事件要求 1 |
| 事件 0x41 沒有函式寫入回合 | repo program_info/field.md；data FDFIELD.DAT[79]+0x06-0x08 | 改成連結 | 原在三處重複說明 |

## L202-619 371:0f14ed123c89

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 |  |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_27.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_27.md`，相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合音樂的兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」表；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的列與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 正本是 field.md，特殊機制已有一句與連結 |
| 「char_id 初始化序列」與「Cutscene events」兩節 | ghidra 0x33AF1-0x33C9C fd2_chapter_27_init；ghidra 0x250CC-0x25463 fd2_chapter_27_end | 刪除 | 沒有角色加入已寫在加入角色，過場編號已寫在各步驟 |
| 跨章天空之鑰兌換鏈 | repo assets/items.md | 刪除 | 正本是 items.md |
| 戰場設定的大小、我方欄位數與空的回合事件 | repo resource_info/fdfield.md | 刪除 | 格式與各章項數的正本是 fdfield.md |
| 踩格事件改寫回合的機制說明 | repo program_info/field.md | 刪除 | 正本是 field.md；其中「寫入目前回合或下一回合」在本章只有下一回合 |
| 結尾函式的 0x52326 是閃爍目標的初值 | src src/field/chend2.c:900-992 fd2_chapter_27_end | 刪除 | 程式的實作細節，步驟中已寫明閃爍的是悠妮 |
| 對話一節的導言 | ghidra 0x35918, 0x35979 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；ghidra 0x2BE44-0x2C0B7 fd2_play_game_ending_cinematic | 刪除 | 第 1、2、17～23 頁的來源寫錯，正確的已寫在「對話頁的來源」 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 26"
file = "FDTXT.DAT"
entry = 27
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```

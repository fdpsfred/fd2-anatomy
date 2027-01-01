# tools/cut_content/reference_rules.md

判斷者：agent
commit：c4349225f

## L3-3 1:6ab3bfd82855

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則的三種來源，找不到指令就報錯 | repo tools/cut_content/program.py:156-164,257-284,406-413；repo tools/cut_content/kinds.py:74-77 | 修改 | 原寫「每一條都綁定一個函式與一個指令樣式」；呼叫引數、資料表與遊戲檔內容的規則不綁指令樣式，是執行時直接讀的 |
| 沒有規則的算出編號會報錯 | repo tools/cut_content/rules_graphics.py:140-145；repo tools/cut_content/rules_text.py:36-37,132-137；repo tools/cut_content/story.py:176-177；repo tools/cut_content/rules_sound.py:35-36,126-133 | 保留 | 原寫「條目編號」，編號還包括頁碼、出場組、曲目與取樣，改成「編號」 |

## L5-5 1:5602b84bea3c

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則只找引用，不判斷條件能不能成立 | repo tools/cut_content/rules_text.py | 修改 | 新增 |
| 第 437 頁有引用而看不到 | repo cut_content/items.md | 改成連結 | 新增；正本是 C105 |
| 文字的逐頁判定在 shown_text/ | repo rebuild_info/records/shown_text/_index.md | 改成連結 | 新增 |

## L9-15 7:0250acc80906

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個不連續的函式與找其他段的方法 | repo tools/cut_content/program.py:56-97；ghidra 0x205BE fd2_check_battle_end_condition；ghidra 0x2067D；ghidra 0x1F81E fd2_load_and_fade_in_cinematic_image；ghidra 0x1F503；run 以 Program 算出函式的各段，遊戲函式中只有這兩個是兩段 | 修改 | 原寫「Ghidra 的快照」；程式讀的是 Ghidra 的即時匯出，不是 ghidra_snapshot/ |
| 沒有 RET 或 JMP 的函式執行到下一個函式 | repo tools/cut_content/program.py:166-189；ghidra 0x34BE2 fd2_chapter_event_handler_20__ch10_ally_spawn；ghidra 0x34BE7 fd2_spawn_group_1_and_show_dialog_page_1 | 保留 | |
| 呼叫引數的找法 | repo tools/cut_content/program.py:257-284 | 保留 | |
| 走得到的函式與事件表的限制 | repo tools/cut_content/program.py:309-357；repo tools/cut_content/survey.py:41-44 | 保留 | |
| 每 3 條一張地圖，地圖編號等於章節 id | ghidra 0x108C9-0x10918 fd2_load_chapter_battle_data；repo tools/cut_content/game_data.py:140-160 | 修改 | 補上地圖編號從 0 起算、與第幾章的對應，後面的「地圖 24」等編號才看得懂 |
| 0x1E 是結局，0x20 與 0x1F 是序章場景 | ghidra 0x32326, 0x3252E fd2_chapter_01_init；run 以 Story.loaded_maps 列出自己載入地圖的函式，fd2_chapter_30_end 與 fd2_play_final_chapter_30_ending 載入 30，fd2_chapter_01_init 依序載入 32、31、0 | 保留 | |
| 陣營 2 由玩家操作 | ghidra 0x11912-0x11930 fd2_game_main_loop；repo tools/cut_content/units.py:141-145,168-176 | 保留 | |
| 玩家與電腦的全畫面施法條件 | ghidra 0x1D414-0x1D421 fd2_spell_selection_menu_main；ghidra 0x153DE-0x153F0 fd2_execute_ai_offensive_spell | 保留 | |
| 其他情形呼叫法術的處理函式 | ghidra 0x1D479 fd2_spell_selection_menu_main；ghidra 0x1541F fd2_execute_ai_offensive_spell；repo tools/cut_content/survey.py:196-205 | 修改 | 原寫「其他情形在地圖上播命中動畫」；不是每個處理函式都播命中動畫，工具也只算會呼叫 fd2_animate_spell_impact_per_target 的 |

## L19-30 12:2ea2d93e3f7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章節背景、標題、召喚圖的編號 | ghidra 0x1066A, 0x1070B, 0x10722, 0x10734, 0x1077B fd2_load_chapter_background_layers；ghidra 0x1FA1E, 0x1FA52 fd2_title_attract_and_main_menu；ghidra 0x2811E fd2_execute_summon_spell_cast | 保留 | |
| 法術圖查兩張表，音效庫與城鎮圖各一張表 | ghidra 0x2AAB9-0x2AACB fd2_play_spell_cast_sequence；repo tools/cut_content/rules_graphics.py:124-138,157-168；repo tools/cut_content/rules_sound.py:55-59 | 修改 | 原寫「法術圖……各由一張資源編號表決定」；法術圖有敵方與我方兩張表 |
| 圖集格的條件 | repo tools/cut_content/rules_graphics.py:181-282 | 保留 | |
| 頭像的條件 | repo tools/cut_content/rules_graphics.py:305-342 | 保留 | |
| 開對話時四個表情都會畫 | ghidra 0x16501-0x1652A fd2_portrait_blink_animation_step；ghidra 0x16D8B fd2_wait_for_input_dialog_with_blink | 修改 | 原以 0x16559 當底圖的依據，那只是繪圖函式的開頭；眨眼的計數 0 到 3 畫 0、1、2、1，已包括底圖。0x16D8B 在等待按鍵時執行，所以不寫「說話」 |
| 狀態結束的訊息用單位自己的頭像 | ghidra 0x1A9C2-0x1A9E6 fd2_tick_status_effects_and_show_messages | 修改 | 補上開頭像的 0x1A9C7 |
| 戰鬥背景與平台的條件 | repo tools/cut_content/rules_graphics.py:457-483；ghidra 0x278D6 fd2_execute_special_attack_skill；ghidra 0x28D79, 0x28C27-0x28C3C fd2_play_full_combat_cinematic；ghidra 0x2A2FB fd2_play_class_promotion_cinematic；ghidra 0x28833 fd2_play_figani_char_intro_animation | 修改 | 原寫「特技的背景 0～2」，但三個位址分屬特技、會捲動背景的攻擊與轉職；平台 3 原來沒有寫用在哪裡，也漏了結局對打的 0x28C3C |
| 地圖圖示 | repo tools/cut_content/rules_graphics.py:487-495；repo tools/cut_content/units.py:96-106 | 保留 | |
| 圖磚動畫旗標與換圖 | ghidra 0x121CB-0x121E6, 0x12250-0x1225F fd2_composite_battle_tile_map；ghidra 0x12B5C-0x12B7A fd2_blit_animated_tile_at_pos；ghidra 0x122A2-0x122CD fd2_tick_tile_event_animations | 修改 | 補上換圖的條件是旗標 0x60 的部分等於 0x20；寶箱以外的埋藏格不換圖 |
| 沒有其他指令改寫圖磚編號 | run 列出全部 fd2_ 函式中寫入記憶體的 16 位元指令，以及使用 data_fd2_battle_tile_map_ptr 的函式的全部寫入，寫到地圖格圖磚編號的只有 0x122CD | 保留 | |
| 字模與數字 | ghidra 0x160AE-0x16119 fd2_display_dialog_scene；repo tools/cut_content/rules_graphics.py:539-551 | 保留 | |
| ANI.DAT 的引數全部是立即數 | run 以 Program.call_args 列出兩個函式的引數：呼叫點都推立即數，其餘一個是 fd2_load_and_fade_in_cinematic_image 0x1F876 轉送自己的參數，0～8 都有用到 | 保留 | |
| TITLE.DAT 沒有檔名 | run 在 FD2.LE 搜尋 TITLE.DAT（不分大小寫），沒有；repo tools/cut_content/rules_graphics.py:562-566 | 保留 | |

## L34-45 10:b8bca2325d7f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰鬥載入待機圖與攻擊圖；沒有武器或射程 0 不攻擊也不反擊 | ghidra 0x28C57-0x28CA4, 0x28CF7-0x28D23 fd2_play_full_combat_cinematic；ghidra 0x14293-0x14296, 0x14448-0x14466 fd2_ai_score_physical_attack；ghidra 0x18DD9-0x18E38 fd2_player_inline_action_menu_dispatch；ghidra 0x1F15B-0x1F17D fd2_check_can_counter_attack；run 解道具表，最大射程 0 的武器只有 0x4F（最小射程也是 0），地圖 26 起的敵方帶著 | 修改 | 原來只列「沒有武器」的兩個位址，射程的說法沒有依據；補上電腦、玩家與反擊各自的判斷位址 |
| 全畫面施法的格 | ghidra 0x2A9FD-0x2AA5C, 0x2ABFB-0x2AC06, 0x2AB66 fd2_play_spell_cast_sequence；ghidra 0x2B6E2-0x2B6EE fd2_play_figani_animation_loop | 保留 | |
| 特技的施法圖整份，只有玩家操作時 | ghidra 0x27A04, 0x27B11, 0x27C91-0x27CBD fd2_execute_special_attack_skill；ghidra 0x2A7DB-0x2A7FB fd2_play_spell_cast_sequence；ghidra 0x153DE fd2_execute_ai_offensive_spell | 保留 | |
| 直線道具從攻擊圖第 1 格起 | ghidra 0x150CC-0x1511C, 0x1514A-0x15195 fd2_execute_ai_item_use；ghidra 0x2886D, 0x288FB, 0x2895F-0x28965 fd2_play_figani_char_intro_animation | 保留 | |
| 結局的隊員介紹 | ghidra 0x2C64B-0x2C77D fd2_play_final_chapter_30_ending | 保留 | |
| 結局的二十場對打 | ghidra 0x2BD1F, 0x2BD2F, 0x2C258-0x2C2AA fd2_play_game_ending_cinematic；ghidra 0x28EE8-0x28F17 fd2_play_full_combat_cinematic；ghidra 0x29B27-0x29B42 fd2_execute_combat_hit_cinematic；run 讀結局地形表，沒有 1，所以上排的攻擊不會提早結束 | 修改 | 補上 0x28EF1：下排攻擊前把模式改成 1，才會在最後一個命中格之後結束 |
| 召喚與轉職用的圖 | ghidra 0x280EB-0x2810C, 0x28189 fd2_execute_summon_spell_cast；ghidra 0x2A37C-0x2A3A8 fd2_play_class_promotion_cinematic；repo tools/cut_content/rules_graphics.py:368-388 | 修改 | 原來沒有寫這兩個載入戰鬥圖的場合；補上為什麼不需要另外的規則 |
| hold_count 是 0 的格畫不畫 | ghidra 0x29A3C-0x29A44, 0x29547-0x295BA, 0x29627-0x29696 fd2_execute_combat_hit_cinematic；ghidra 0x2B91E-0x2B928 fd2_play_figani_animation_loop；ghidra 0x27D82-0x27D88 fd2_execute_special_attack_skill；ghidra 0x288FD-0x28957 fd2_play_figani_char_intro_animation；ghidra 0x2C6FD-0x2C76A fd2_play_final_chapter_30_ending | 修改 | 原來只有戰鬥的 0x29A3C；其他場合補上各自的位址 |

## L49-58 10:430619d7247b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x01 | repo tools/cut_content/rules_graphics.py:213-214；run 以 Program.call_args 列出格號，都是 fd2_paint_cursor_overlay_pattern 的立即數 | 保留 | |
| 0x02 的編號算法與系統選項 | ghidra 0x17A60-0x17A8B fd2_repaint_cross_menu_icons；ghidra 0x172A5-0x17318 fd2_game_options_menu_loop | 修改 | 補上算法的位址 |
| 會停用選項的指令 | ghidra 0x18DE5, 0x18E38, 0x18E83, 0x18EA0, 0x18EC8 fd2_player_inline_action_menu_dispatch；ghidra 0x18A72 fd2_player_action_menu_loop；ghidra 0x19E71, 0x19EA4 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1BC58 fd2_item_command_menu_dispatch；run 列出五個使用十字選單的函式與 fd2_player_action_menu_loop 中寫入 1 的全部指令 | 修改 | 原寫「只有」六個，漏了 0x18E38（範圍內沒有對象）、0x18EC8（不能施法的狀態）與 0x18A72（移動之後）；停用的仍是攻擊與法術這兩項，不影響結果 |
| 0x03 | ghidra 0x12169-0x12176 fd2_composite_battle_tile_map；ghidra 0x12B85 fd2_blit_animated_tile_at_pos；ghidra 0x2B688-0x2B6B3, 0x2B782 fd2_play_figani_animation_loop；ghidra 0x2B30F, 0x2B33D-0x2B34C, 0x2B409 fd2_play_spell_cast_sequence；run 讀 data_fd2_graphics_range_mark_remap_table_idx_lookup，值是 0～0xA | 修改 | 0x2B409 是迴圈上限，改成取格號的 0x2B346；補上另一個查表的 0x12169 |
| 0x05 的格號算法 | repo tools/cut_content/rules_graphics.py:18-38,205-211；run 以 Program.find 找出 UI_RULES 每一列的指令，都找得到 | 修改 | 原寫法讓人以為 UI_RULES 每一列都用這個算式，加上「以固定位移」 |
| 0x06 | ghidra 0x1C67B-0x1C688 fd2_animate_spell_impact_per_target；ghidra 0x1EA63 fd2_animate_attack_hit_sequence；ghidra 0x1EB5B-0x1EB64 fd2_animate_combat_panels_open；ghidra 0x1CAD3, 0x1CAFA fd2_animate_spell_full_screen_flash；ghidra 0x22489 fd2_animate_warp_portal_open_at | 修改 | 補上閃光的兩個位址 |
| 過場、標題等圖集 | repo tools/cut_content/rules_graphics.py:44-69；run 以 Program.find 找出 SHEET_RULES 每一列的指令，都找得到 | 修改 | 原寫「各過場迴圈的上限」；0x07 是標題選單、0x4F 是遊戲結束，而且有幾列是立即數 |
| 法術圖與召喚圖 | repo tools/cut_content/rules_graphics.py:51-71,157-178；ghidra 0x26235 fd2_tick_cast_anim_fire；ghidra 0x263A4, 0x26422 fd2_tick_cast_anim_blaze；ghidra 0x26AFD fd2_tick_cast_anim_shock；ghidra 0x26DC2 fd2_tick_cast_anim_thunderbolt；ghidra 0x27547 fd2_tick_cast_anim_holy_bolt；ghidra 0x27273 fd2_tick_cast_anim_thunderclap；ghidra 0x2743D fd2_tick_cast_anim_divine_thunder；ghidra 0x268B9 fd2_tick_cast_anim_skyfire；ghidra 0x26599, 0x265C1, 0x265FA fd2_tick_cast_anim_flame_dragon；ghidra 0x2767B-0x2768B fd2_tick_cast_anim_death_curse；ghidra 0x282D0 fd2_execute_summon_spell_cast | 修改 | 原寫每個都是計數上限乘組數；火龍與死咒不是，補上各自的算法 |
| 設施圖集與交易動畫 | repo tools/cut_content/rules_graphics.py:73-98,259-272；ghidra 0x2F4D1-0x2F602 fd2_animate_shop_transaction_feedback；run 以 Program.find 找出 ATLAS_RULES 每一列的指令，都找得到 | 保留 | |

## L62-68 6:5307f36deed6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 n + 1 條是地圖 n 的文字 | ghidra 0x108AB-0x108BC fd2_load_chapter_battle_data | 保留 | |
| 頁碼屬於哪張地圖 | repo tools/cut_content/story.py:64-117 | 修改 | 原寫「載入別張地圖的函式另外處理」，沒有說怎麼處理；改寫成程式的做法 |
| 掉落種類 3 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；repo tools/cut_content/rules_text.py:40-43 | 保留 | |
| 算出來的頁碼與結局點名 | repo tools/cut_content/rules_text.py:47-58；ghidra 0x2C8E7-0x2C8F7 fd2_play_final_chapter_30_ending | 修改 | 補上最後的畫面用 0x2D |
| 名稱頁的固定值 | repo tools/cut_content/rules_text.py:61-119；run 以 Program.find 找出每一條名稱頁規則的指令，都找得到；ghidra 0x2C87D, 0x2C8D3 fd2_play_final_chapter_30_ending；ghidra 0x1E38F fd2_process_xp_and_level_up_for_char | 保留 | |
| 狀態畫面的兩個例外 | ghidra 0x118F8-0x11926, 0x119FC-0x11A17 fd2_game_main_loop；repo tools/cut_content/survey.py:220-227 | 保留 | |
| 第 2 章起每章開戰前都能存檔 | ghidra 0x25E23-0x25E3A main；ghidra 0x2CBF7, 0x2CC71-0x2CCB6 fd2_chapter_transition_menu；ghidra 0x2FD93 fd2_run_town_tavern_menu | 修改 | 原寫「有城鎮的在城鎮」，寫明是酒館並補上位址 |
| 內嵌的名稱與空白頁 | ghidra 0x16050-0x160A3 fd2_display_dialog_scene；ghidra 0x2F385-0x2F38C fd2_run_buy_item_menu；ghidra 0x2F6A2-0x2F6A8 fd2_run_sell_item_menu；run 列出兩個參數的全部寫入與 FDTXT.DAT 第 0 條的空白頁，轉職形態加 1 的頁都是空白 | 保留 | |

## L72-74 3:746ac339b3d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位的來源與兩處改寫形態 | ghidra 0x254D4 fd2_chapter_29_end；ghidra 0x34ADA fd2_chapter_event_handler_1e__ch9_laiten_defeat；repo tools/cut_content/units.py:71-106 | 保留 | |
| 出場紀錄 | ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；ghidra 0x10BCC-0x10BEE fd2_place_spawn_group_and_dump_tmp；repo tools/cut_content/story.py:19-43,129-132 | 保留 | |
| 轉職能選出的形態 | ghidra 0x317DE-0x31846 fd2_build_promotion_candidates_with_targets；repo tools/cut_content/units.py:48-69 | 修改 | 原來只列四個位址；寫出條件，並補上漏掉的形態 7 例外（0x317F0）與角色 9 的第三種轉職 |

## L78-80 3:9ebd7af2d0b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具的來源 | repo tools/cut_content/survey.py:69-140；repo tools/cut_content/rules_units.py:67-81 | 保留 | |
| 法術的來源 | repo tools/cut_content/units.py:129-176；repo tools/cut_content/rules_units.py:84-101 | 保留 | |
| 習得法術與等級上限 | ghidra 0x1E2BE-0x1E2F2 fd2_process_xp_and_level_up_for_char；repo tools/cut_content/units.py:109-139；run 讀成長表，形態 0x1E 與 0x1F 的習得列都是 0xFF，習得表的等級最大 30 | 修改 | 原來只寫 0x1E2EF 一個上限；形態 0x1E、0x1F 的上限是 99，補上為什麼不影響結果 |
| 空格與重複登記的格不算 | repo tools/cut_content/rules_units.py:104-130；run 讀習得表，同一列有重複法術的只有第 17 列，第 2 格是線索 | 保留 | |

## L84-85 2:ebef8bae0e3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音樂 | ghidra 0x2CE4D-0x2CE6D fd2_chapter_transition_menu；repo tools/cut_content/rules_sound.py:20-42 | 保留 | |
| 取樣編號的來源 | repo tools/cut_content/rules_sound.py:73-158 | 修改 | 原來漏了 LOCAL_VALUES 列的三個函式 |
| 畫格的音效在哪裡播 | ghidra 0x2B70A-0x2B730 fd2_play_figani_animation_loop；ghidra 0x25ABE-0x25AC5 fd2_play_sfx_with_handle；ghidra 0x28975-0x28982 fd2_play_figani_char_intro_animation；ghidra 0x27CDE-0x27CF1 fd2_execute_special_attack_skill；ghidra 0x297AC-0x297C0 fd2_execute_combat_hit_cinematic | 修改 | 結局不播原來沒有依據；補上播放函式在結局對打的模式下直接返回 |
| 施法庫的取樣 0 與召喚庫的取樣 2 | ghidra 0x2B7C7-0x2B7D1 fd2_play_figani_animation_loop；ghidra 0x282A0-0x282BD, 0x28352-0x28366 fd2_execute_summon_spell_cast | 保留 | |

## L89-93 5:f7eef74c882a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖 | repo tools/cut_content/rules_units.py:146-156 | 修改 | 原寫「章節 id 會是這個值」，改成明確的範圍 |
| 三種事件資料的條件 | repo tools/cut_content/rules_units.py:159-202；repo tools/cut_content/story.py:141-144,180-206 | 修改 | 原句把回合事件與踩踏事件的條件連在一起，看不出哪個條件屬於哪一種，分開寫 |
| 地圖 24 的 0 號與地圖 25 的 12 號 | ghidra 0x35450-0x35458 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x357D6-0x357DF fd2_chapter_event_handler_3d__ch26_ward_recruit；run 解 FDFIELD.DAT 與 FDSHAP.DAT，兩個編號的格子都是走不上去的地形，內容都是種類 0、參數 0 | 保留 | |
| 地圖事件標記 | repo tools/cut_content/story.py:193-206；repo tools/cut_content/rules_units.py:195-198 | 修改 | 補上寶箱與埋藏格不算，也要有處理函式 |
| 事件處理函式的觸發來源 | ghidra 0x1AC05-0x1AC1A fd2_process_battle_drop_entries；ghidra 0x19429, 0x194FC-0x19511 fd2_handle_tile_event_interaction；repo tools/cut_content/story.py:240-258；run 解 FDFIELD.DAT，地圖 25 的寶箱 0～4 是種類 2 | 修改 | 原來漏了寶箱與埋藏物也會觸發 |
| 過場腳本的引數全部是立即數 | repo tools/cut_content/rules_units.py:217-226；run 以 Program.call_args 列出 114 筆引數，沒有算出來的 | 保留 | |

## L97-99 3:65eb36aaf767

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮資料 | ghidra 0x2CBF7 fd2_chapter_transition_menu；repo tools/cut_content/survey.py:63-67；repo tools/cut_content/rules_units.py:229-236 | 修改 | 原句的「這一章」沒有說明是哪一章 |
| 執行檔資料 | repo tools/cut_content/rules_units.py:239-287；repo tools/cut_content/program.py:382-390；ghidra 0x172AA-0x17318 fd2_game_options_menu_loop | 保留 | |
| 遊戲檔案的條件 | repo tools/cut_content/rules_units.py:290-314 | 修改 | 原來的清單漏了 FD2.EXE 與音效驅動程式，也沒有寫執行檔本身直接算 |
| SAMPLE.AD 與 SAMPLE.OPL | ghidra 0x4387A-0x438F4 AIL_internal_mdi_driver_setup_full；run 執行檔案的規則，兩個檔的引用都來自 .MDI 驅動程式檔頭的副檔名 | 保留 | |
| 三個不算遊戲檔案的檔 | repo tools/cut_content/rules_units.py:317-318；repo tools/fd2_play/run_play.py:92-98；run 列出檔案時間與內容，FD2.EXE 是 1998 年，另外三個是 2026 年，R.TXT 只有 START；run 逐 byte 比對，FD2.LE 等於 FD2.EXE 從 0x28B8 到檔尾的內容，只有 LE 檔頭 0x80～0x82（資料頁的檔案位移）3 個 byte 不同；infer 兩個 TXT 是本專案產生的，依檔案日期與內容，沒有找到產生 R.TXT 的程式 | 修改 | 原寫「開發時產生的」，分不出是原開發者還是本專案 |

## L103-103 1:4b6b01f6057b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 NULL.MDI 判斷不出來 | run 重新產生全部種類的項目，狀態是「判斷不出來」的只有 NULL.MDI；run 在 AILDRVR.LST 搜尋 NULL，沒有；run 在 SETSOUND.EXE 搜尋萬用字元，有 `*.mdi` 與 `*.dig` | 保留 | |

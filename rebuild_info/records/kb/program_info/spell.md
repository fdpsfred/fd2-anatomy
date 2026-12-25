# program_info/spell.md

判斷者：agent
commit：3582bba4d

## L3-16 11:2fac1bd63227

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 施放流程的範圍；道具的使用效果借用同一批函式 | ghidra 0x1CFF0-0x1D4CA fd2_spell_selection_menu_main；ghidra 0x20CE0 fd2_apply_use_effect_dispatch；ghidra 0x20E87 fd2_apply_use_effect_dispatch | 修改 | 原文用「派遣層、運鏡層、效果套用層」三層的說法，運鏡層又說不套用效果；實際上地震、治療、劍技與召喚自己套用效果 |
| 法術的名稱與數值 | repo assets/spells.md | 改成連結 | 正本是 assets/spells.md |
| 傷害公式與電腦挑法術的方式 | repo program_info/battle.md | 改成連結 | 正本是 battle.md |
| 特寫與姿勢動畫 | repo program_info/anim.md | 改成連結 | 正本是 anim.md |
| `spellsel.c` 是選單、選目標與分派 | src src/spell/spellsel.c:333 fd2_spell_selection_menu_main | 保留 | |
| `spell.c` 有 24 個處理函式 | src src/spell/spell.c:39 fd2_spell_handler_id_0_via_targeted_blink；src src/spell/spell.c:643 fd2_cast_spell_1b_dispatch；run `grep -c "^void fd2_" src/spell/spell.c`，24 | 保留 | |
| `spelleff.c` 套用效果，也有 0x09、0x17、0x19 的處理函式 | src src/spell/spelleff.c:686 fd2_execute_offensive_single_target_spell_id_9；src src/spell/spelleff.c:509 fd2_cast_spell_17_teleport；src src/spell/spelleff.c:1016 fd2_execute_reactivate_spell_id_25 | 保留 | |
| `spellcin.c` 是地震、治療、傳送、劍技與召喚 | src src/spell/spellcin.c:69 fd2_cast_earthquake_spell_with_screen_shake；src src/spell/spellcin.c:243 fd2_execute_variant_b_heal_cast；src src/spell/spellcin.c:559 fd2_animate_warp_teleport_char；src src/spell/spellcin.c:1000 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1309 fd2_execute_summon_spell_cast | 保留 | |

## L22-46 18:77f4e38a7428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種施放方式與入口 | ghidra 0x2A6BD-0x2B5E0 fd2_play_spell_cast_sequence；data FDOTHER.DAT[80]；ghidra 0x1D446-0x1D487 fd2_spell_selection_menu_main；ghidra 0x1D4CB fd2_load_spell_sfx_bank | 保留 | |
| 玩家：0x00～0x08、0x18 與大於 0x1B 是全螢幕演出，其餘先閃爍調色盤再查表 | ghidra 0x1D404-0x1D487 fd2_spell_selection_menu_main；src src/spell/spellsel.c:475-491 fd2_spell_selection_menu_main | 保留 | |
| 電腦：編號小於 0x0A 且速度旗標是 0 時全螢幕演出，否則查表；沒有調色盤閃爍 | ghidra 0x153DB-0x1542E fd2_execute_ai_offensive_spell；src src/battle/btl_ai.c:335-348 fd2_execute_ai_offensive_spell | 修改 | 原寫快速模式改走簡化處理的是 0-8；比較的是 0x0A，所以是 0x00～0x09。也補上電腦沒有調色盤閃爍 |
| `data_fd2_ui_game_speed_flag` 0 是一般、1 是快速，由設定選單切換 | ghidra 0x173A5 fd2_game_options_menu_loop；src src/ui_menu/menucfg.c:80-81 fd2_game_options_menu_loop | 修改 | 原文沒有說明旗標由哪裡設定 |
| 玩家學不到咒殺術 | repo assets/spells.md；run 以 FD2.LE 的角色基礎表與法術學習表計算每位隊員與每種轉職會的法術，沒有 0x09 | 修改 | 新增；原文沒有說明表的 0x00～0x09 實際上誰會用到 |
| 0x20 以上是召喚；0x18 與 0x1C～0x1F 是劍技；其餘由函式本身處理 | ghidra 0x2A7B3-0x2A802 fd2_play_spell_cast_sequence | 修改 | 名稱「必殺技」改成法術表用的「劍技」 |
| 函式不檢查法術編號；動畫函式表只有 0x00～0x09，由呼叫者保證不超出；非敵方施法者的效果圖表缺咒殺術 | ghidra 0x2A784-0x2A7AF fd2_play_spell_cast_sequence；ghidra 0x2AACB fd2_play_spell_cast_sequence；ghidra 0x2AC2C fd2_play_spell_cast_sequence；run 以 FDFIELD.DAT 全部 33 份配置的出場紀錄計算，有法術 0x09 的只有第 25 章第 2～5 筆、第 26 章第 5～9 筆、第 29 章第 1 筆，隊伍都是敵方 | 修改 | 新增；原文沒有寫 |

## L50-73 21:db2de83698ee

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表在 0x51D01，28 項，以法術編號查 | data FD2.LE+0x0；ghidra 0x1D479 fd2_spell_selection_menu_main；ghidra 0x1541F fd2_execute_ai_offensive_spell；run 讀 Ghidra 0x51D01 起 112 bytes，28 個指標依序是 0x21206、0x2134B、0x21364、0x2137D、0x21396、0x21449、0x21462、0x2147B、0x21494、0x214AD、0x21527、0x2185F、0x21A9E、0x21AD9、0x21B99、0x2211C、0x22153、0x226EA、0x2282F、0x22960、0x22A85、0x22BC6、0x22BE1、0x2218A、0x22153、0x22C04、0x22CBF、0x22E41 | 保留 | |
| 查表不檢查編號；電腦對 0x1C 以上評 0 分，施放要 6 分 | ghidra 0x15B8C fd2_score_spell_candidate；ghidra 0x15D71-0x15D98 fd2_score_spell_candidate；ghidra 0x1534F fd2_execute_ai_offensive_spell | 修改 | 新增；原文沒有說明為什麼不會查到表外 |
| 0x00～0x03、0x08 與 0x04～0x07 的函式與閃爍方式 | ghidra 0x21206-0x21226 fd2_spell_handler_id_0_via_targeted_blink；ghidra 0x21256-0x21268 fd2_execute_offensive_targeted_spell；ghidra 0x213E6-0x213F8 fd2_execute_offensive_full_screen_flash_spell；src src/spell/spell.c:39-200 | 保留 | |
| 咒殺術只對第一個目標計算傷害 | ghidra 0x214E4-0x21513 fd2_execute_offensive_single_target_spell_id_9 | 修改 | 原寫「單體攻擊，AoE=0」；補上程式只讀目標陣列第一項 |
| 0x0A～0x0C 呼叫地震函式，後兩個先播光圈 | ghidra 0x21527-0x21547 fd2_cast_spell_0a_basic；ghidra 0x21883 fd2_cast_spell_0b_with_prefx；ghidra 0x21AC2 fd2_cast_spell_0c_with_prefx；src src/include/common.h:616-618 | 修改 | 原寫「升起特效」；畫的是以施法者為中心、半徑逐格增加的光圈（0x2198B） |
| 0x0D～0x10 先播光柱再治療 | ghidra 0x21AF9-0x21B0F fd2_cast_spell_0d_variant_b；ghidra 0x21BB9 fd2_cast_spell_0e_variant_b；ghidra 0x2213C fd2_cast_spell_0f_variant_b；ghidra 0x22173 fd2_cast_spell_10_variant_b | 保留 | |
| 0x11～0x13 的效果函式 | ghidra 0x22715-0x2271D fd2_cast_spell_11_ap_boost；ghidra 0x2285A-0x22862 fd2_cast_spell_12_dp_boost；ghidra 0x2298B-0x22993 fd2_cast_spell_13_speed_boost | 保留 | |
| 0x14、0x15 解除狀態，0x16、0x1A、0x1B 附加狀態 | ghidra 0x22A9F fd2_cast_spell_14_dispatch；ghidra 0x22AE0 fd2_apply_status_effect_with_anim；ghidra 0x22BF7 fd2_cast_spell_16_dispatch；ghidra 0x22D12 fd2_cast_status_inflict_spell_wrapper；repo assets/proper_nouns.md | 修改 | 法術名改成正名：「祛麻」是袪麻術，「封咒／毒擊／麻痺」是封咒術、毒擊術、麻庳術 |
| 0x17 傳送術、0x19 行動術 | ghidra 0x2218A-0x22252 fd2_cast_spell_17_teleport；ghidra 0x22C04-0x22CBE fd2_execute_reactivate_spell_id_25 | 保留 | |
| 第 0x18 項與第 0x10 項同是 0x22153；破龍擊走全螢幕演出，電腦評 0 分，所以用不到這一項 | ghidra 0x1D419-0x1D43C fd2_spell_selection_menu_main；ghidra 0x15D7E-0x15D98 fd2_score_spell_candidate；ghidra 0x22153-0x2217A fd2_cast_spell_10_variant_b；src src/include/common.h:631 | 保留 | |
| MP 由 `fd2_deduct_caster_mp` 扣除，不檢查夠不夠；魔刃術傳的是魔鎧術的編號，是沒有影響的缺陷 | ghidra 0x1CAAD-0x1CAC5 fd2_deduct_caster_mp；ghidra 0x226FE-0x22704 fd2_cast_spell_11_ap_boost；repo assets/spells.md；repo program_info/known_bugs.md | 修改 | 為什麼沒有影響寫在 known_bugs.md |

## L79-86 8:2947eb3d73a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描 5 bytes 的位元表，由小到大，不看 MP 與封咒 | ghidra 0x1C27E-0x1C2D3 fd2_build_usable_spell_list；src src/include/common.h:676 | 保留 | |
| 緩衝區是 0 時只回傳數量 | ghidra 0x1C2C1 fd2_build_usable_spell_list；ghidra 0x1D55A-0x1D562 fd2_spell_select_input_loop；ghidra 0x18E8A-0x18E95 fd2_player_inline_action_menu_dispatch | 修改 | 原寫「供先算緩衝大小」；沒有呼叫者用數量配置緩衝區 |
| 不檢查緩衝區大小；清單 12 格與 32 格；隊員最多 12 個，電腦單位最多 8 個 | src src/spell/spellsel.c:337 fd2_spell_selection_menu_main；src src/spell/spellsel.c:137 fd2_draw_spell_selection_list；ghidra 0x1D152-0x1D15F fd2_spell_selection_menu_main；run 以 FD2.LE 的角色基礎表、成長表、法術學習表與 FDFIELD.DAT 全部出場紀錄計算，悠妮轉職召喚師 12 個，悠妮轉職聖者 11 個，珊 10 個，出場紀錄最多 8 個 | 修改 | 新增 |
| `fd2_grant_spell_to_char` 設定位元，只有升級處理呼叫 | ghidra 0x1D7D3-0x1D80A fd2_grant_spell_to_char；ghidra 0x1E39A fd2_process_xp_and_level_up_for_char | 保留 | |

## L90-97 6:7b2739ddff75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 狀態畫面的版面，12 格滑入與滑出，還原畫面 | src src/spell/spellsel.c:349-386 fd2_spell_selection_menu_main；ghidra 0x1D0FD fd2_spell_selection_menu_main | 保留 | |
| 每欄 4 個，由上往下，滿了往右換欄 | ghidra 0x1CFAE-0x1CFD4 fd2_draw_spell_selection_list | 修改 | 原寫「4 欄格狀清單」，欄列說反了 |
| 名稱、MP 標籤、兩位數 MP；色號 0xC9 與 0xCD | ghidra 0x1CF36-0x1CFA0 fd2_draw_spell_selection_list；ghidra 0x1CFD7-0x1CFE6 fd2_draw_spell_selection_list | 修改 | 原寫 0xC9 是黃、0xCD 是紅；基本調色盤（FDOTHER.DAT 第 0 筆）中兩色分別是 (43,50,60) 與 (26,34,50)，都偏藍，所以只寫色號 |
| 上下繞回，左右 4 格 | ghidra 0x1D574-0x1D66C fd2_spell_select_input_loop | 保留 | |
| Enter、Space 確認時 MP 要足夠；Esc 取消 | ghidra 0x1D671-0x1D6C1 fd2_spell_select_input_loop | 保留 | |
| 回傳值 −1、0、1 | src src/include/spell.h:103-107；ghidra 0x1D3C9-0x1D3EE fd2_spell_selection_menu_main；ghidra 0x1D4BB fd2_spell_selection_menu_main；ghidra 0x19014-0x1901B fd2_player_inline_action_menu_dispatch | 修改 | 原文只寫了取消選目標的回傳值 |

## L101-111 9:81a74fbbc283

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `cast_range`、`area`、`target_side` 與範圍代碼的意義 | repo assets/tables/spell_effect.md | 改成連結 | 原寫 0x10 以上是直線長度；標出的範圍其實是十字形（0x148C7-0x1493E），正本已寫明 |
| 距離不是 0：選一格，再收集 `area` 範圍內的單位 | ghidra 0x1D287-0x1D337 fd2_spell_selection_menu_main | 保留 | |
| 音速刃改以直線收集敵人 | ghidra 0x1D2F8-0x1D361 fd2_spell_selection_menu_main；ghidra 0x149F8-0x14B15 fd2_scan_chars_along_line_with_team_filter | 保留 | |
| 距離是 0：收集施法者周圍的敵人，沒有敵人時只能取消 | ghidra 0x1D366-0x1D3B1 fd2_spell_selection_menu_main；src src/include/input.h:49-50 | 保留 | |
| 傳送術先選單位（不含施法者自己）再選目的地 | ghidra 0x1D1B0-0x1D260 fd2_spell_selection_menu_main | 保留 | |
| 目的地的全域變數、寫入點與讀取者 | ghidra 0x1D250-0x1D25A fd2_spell_selection_menu_main；ghidra 0x1BE06-0x1BE10 fd2_item_command_menu_dispatch；ghidra 0x2220F-0x22235 fd2_cast_spell_17_teleport | 保留 | |
| 施放後收集掉落、播放死亡動畫、處理掉落 | ghidra 0x1D488-0x1D4AE fd2_spell_selection_menu_main | 保留 | |

## L115-118 4:51d705a866df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 個音效播放一次，調色盤第 0 色閃 4 次，亮 1 tick、黑 1 tick | ghidra 0x1D6D7-0x1D796 fd2_play_spell_palette_flash_with_sfx；src src/spell/spellsel.c:514-539 fd2_play_spell_palette_flash_with_sfx | 修改 | 原寫「狀態類法術的特效」；玩家所有走地圖演出的法術都會播 |
| 三張 36 bytes 的顏色表 | ghidra 0x1D700-0x1D727 fd2_play_spell_palette_flash_with_sfx；ghidra 0x51AAD data_fd2_animation_spell_palette_flash_r_table；ghidra 0x51AD1 data_fd2_animation_spell_palette_flash_g_table；ghidra 0x51AF5 data_fd2_animation_spell_palette_flash_b_table | 保留 | |

## L122-145 20:18adc8b056ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地震、治療、劍技與召喚自己套用效果 | ghidra 0x2182E fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x21B77 fd2_execute_variant_b_heal_cast；ghidra 0x27C35 fd2_execute_special_attack_skill；ghidra 0x28594 fd2_execute_summon_spell_cast | 修改 | 原寫「實際傷害由呼叫端或效果函式負責，運鏡本身只管畫面」 |
| 地震先畫好 3 張畫面，再依 0、1、2、1 顯示 60 次，每次 10 ms | ghidra 0x21667-0x21744 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x21748-0x2178F fd2_cast_earthquake_spell_with_screen_shake；run 讀 Ghidra 0x52096 起 36 bytes，三組是 (128,0,-128)、(128,0,128)、(131,128,125) | 修改 | 原寫「3 幀大位移慢震 + 60 幀快抖」；前 3 張只在記憶體中畫，不顯示，位移也只有 1 個像素 |
| 前 43 次中每 6 次播放音效 | ghidra 0x21791-0x217B7 fd2_cast_earthquake_spell_with_screen_shake | 修改 | 原寫每 6 幀播放，沒有說明第 43 次以後不再播 |
| 逐一計算傷害，打不到飛行單位 | ghidra 0x21820-0x2182E fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x1C7C6-0x1C7E9 fd2_calc_magic_damage | 保留 | |
| 光圈以施法者為中心，共 10 格；使用者 | ghidra 0x218AF-0x21996 fd2_play_rising_pre_cast_effect；ghidra 0x21878-0x21883 fd2_cast_spell_0b_with_prefx；ghidra 0x21AB7-0x21AC2 fd2_cast_spell_0c_with_prefx；ghidra 0x151A2 fd2_execute_ai_item_use；ghidra 0x24978 fd2_chapter_23_end；ghidra 0x249C4 fd2_chapter_23_end；ghidra 0x24A10 fd2_chapter_23_end | 修改 | 原寫「升起火花」「召喚／劇情共用」；呼叫點共 6 個，沒有召喚 |
| 治療光柱的形狀、格數與四組參數 | ghidra 0x21EC6-0x22045 fd2_play_variant_b_slide_pre_effect；ghidra 0x22074-0x2211A fd2_render_filled_circle_band_anim；ghidra 0x21AF5-0x21AF7 fd2_cast_spell_0d_variant_b；ghidra 0x21BB5-0x21BB7 fd2_cast_spell_0e_variant_b；ghidra 0x22138-0x2213A fd2_cast_spell_0f_variant_b；ghidra 0x2216F-0x22171 fd2_cast_spell_10_variant_b | 修改 | 原寫「16 幀圓環滑動」；畫的是延伸到視窗頂端的光柱，後 7 格寬度不變 |
| 治療顯示的是截到上限前的恢復量，綠色數字 | ghidra 0x1C988-0x1C9D7 fd2_apply_hp_heal_and_award_xp；ghidra 0x21B7C-0x21B87 fd2_execute_variant_b_heal_cast；src src/include/gfx.h:409 | 修改 | 原寫「glyph 0x69」；0x69 是綠色數字精靈組的起始索引 |
| 章節過場光柱的格數、等待與加亮，不還原調色盤 | ghidra 0x2468D-0x24748 fd2_cast_screen_wide_spell_with_fade；src src/spell/spellcin.c:878-928 fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 光柱的使用處 | ghidra 0x245CE fd2_chapter_22_end；ghidra 0x336E5 fd2_chapter_23_init；ghidra 0x33BB9 fd2_chapter_27_init；ghidra 0x252EE fd2_chapter_27_end；ghidra 0x33CE2 fd2_chapter_28_init；ghidra 0x25848 fd2_chapter_30_end | 保留 | |
| 載入兩次音效庫都不釋放 | repo program_info/known_bugs.md；ghidra 0x2462D fd2_cast_screen_wide_spell_with_fade；ghidra 0x2474A fd2_cast_screen_wide_spell_with_fade | 改成連結 | 新增一句，完整說明的正本是 known_bugs.md |

## L149-159 9:52ddc4c15d66

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 傳送術呼叫兩次，先離開後到達 | ghidra 0x221E6-0x22244 fd2_cast_spell_17_teleport | 保留 | |
| 開門 11 格 | ghidra 0x22484-0x2253D fd2_animate_warp_portal_open_at | 保留 | |
| 到達播第 1 個音效，離開播第 0 個；音效庫第 0x51 筆 | ghidra 0x22264-0x22272 fd2_animate_warp_teleport_char；ghidra 0x22306-0x2232B fd2_animate_warp_teleport_char；data FDOTHER.DAT[81] | 修改 | 新增兩個音效的分別 |
| 光柱上升 6 格，寬度不變，回傳最後一格的換色表 | ghidra 0x225AB-0x22651 fd2_animate_warp_light_rise | 保留 | |
| 改寫座標、重畫、逐列更新 | ghidra 0x22352-0x22434 fd2_animate_warp_teleport_char | 保留 | |
| 淡出 10 格，範圍不變 | ghidra 0x2266C-0x226E3 fd2_animate_warp_light_fade_out | 保留 | |
| 其他使用處 | ghidra 0x33FA6 fd2_cinematic_warp_char_to_tile；ghidra 0x2541F fd2_chapter_27_end；ghidra 0x25535 fd2_chapter_29_end | 修改 | 新增；原文只寫了傳送術 |

## L163-174 11:98bedd5b5c27

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x18 破龍擊、0x1C 淒煌斬、0x1D 熾炎刀、0x1E 音速刃；0x1F 也會走到這裡 | ghidra 0x2A7DB-0x2A7FB fd2_play_spell_cast_sequence；src src/include/common.h:631-637；repo assets/spells.md | 保留 | |
| 倍率 1.5、2.0、1.2，其他 1.8 | ghidra 0x277B5-0x27804 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1054-1062 fd2_execute_special_attack_skill | 保留 | |
| 基礎傷害是 AP 乘倍率除以 10，減 DP，交給 0x1C81F；不判定命中 | ghidra 0x2781D-0x27836 fd2_execute_special_attack_skill；ghidra 0x27C1F-0x27C35 fd2_execute_special_attack_skill | 保留 | |
| 傷害可以是負數 | repo program_info/known_bugs.md；ghidra 0x27C31-0x27C44 fd2_execute_special_attack_skill；ghidra 0x1C893-0x1C89F fd2_apply_damage_and_award_xp | 改成連結 | 新增一句，完整說明的正本是 known_bugs.md |
| 先還原 HP，到命中的姿勢才扣；淒煌斬 8 次，其他 1 次 | ghidra 0x27C5B-0x27C81 fd2_execute_special_attack_skill；ghidra 0x27CF9-0x27D4D fd2_execute_special_attack_skill | 修改 | 補上次數由命中姿勢決定；函式只把次數當除數 |
| 命中姿勢數：羅德曼 8 個，其餘 1 個 | run 解 FIGANI.DAT 中形態 0x12、0x13、0x20、0x22 的施法姿勢表，第二段 kind 等於 1 的姿勢數依序是 1、8、1、1；repo resource_info/figani.md | 修改 | 新增 |
| 背景、地形底座與姿勢的資源檔 | ghidra 0x2787F-0x278C5 fd2_execute_special_attack_skill；ghidra 0x279F0-0x27A14 fd2_execute_special_attack_skill；repo resource_info/tai.md | 修改 | 原寫 TAI.DAT 是背景層；它是右側單位腳下的地形底座 |
| 淒煌斬同一個畫面，其他捲動到每個目標 | ghidra 0x27981-0x279C9 fd2_execute_special_attack_skill；ghidra 0x27B85-0x27BC6 fd2_execute_special_attack_skill | 修改 | 原寫「全角色對角色疊繪」，沒有說明差別 |
| 背景圖 free 兩次，沒有影響 | ghidra 0x27E80-0x27EB2 fd2_execute_special_attack_skill；ghidra 0x3D331；repo program_info/known_bugs.md | 改成連結 | 為什麼沒有影響寫在 known_bugs.md |

## L178-186 8:1c2483e57d4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 演出的順序、顏色與漸變 | repo program_info/anim.md；ghidra 0x2811B-0x2854E fd2_execute_summon_spell_cast | 改成連結 | 原文重寫演出步驟與四張表的位址，正本是 anim.md |
| 四種效果 | ghidra 0x2857F-0x286B0 fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1493-1537 fd2_execute_summon_spell_cast | 修改 | 原寫補血 800；800 是基礎值，實際是 720～799 |

## L192-205 11:a6a10f410020

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_apply_use_effect_dispatch` 執行道具的使用效果 | ghidra 0x1BE45 fd2_item_command_menu_dispatch；ghidra 0x152F0 fd2_execute_ai_item_use；ghidra 0x20C9F-0x20CB2 fd2_apply_use_effect_dispatch | 修改 | 原寫「道具／法術使用效果的頂層分派」；只有道具會走這裡 |
| 各效果代碼 0x05～0x18 的作用、消耗與道具 | repo assets/tables/item_effect.md；ghidra 0x20CBF-0x21043 fd2_apply_use_effect_dispatch | 改成連結 | 原本有 20 列的表，內容與 item_effect.md 重複，又用了舊欄名 |
| 不扣 MP；傳送法杖例外，MP 不足時會變成用不完 | ghidra 0x20CE0 fd2_apply_use_effect_dispatch；ghidra 0x2103E fd2_apply_use_effect_dispatch；ghidra 0x221AB fd2_cast_spell_17_teleport；repo program_info/known_bugs.md | 改成連結 | 新增；完整說明的正本是 known_bugs.md |
| 結束時清經驗值，再處理陣亡與掉落 | ghidra 0x21046-0x21077 fd2_apply_use_effect_dispatch | 保留 | |
| 六種永久提高能力的道具與借用的動畫 | ghidra 0x20D52-0x20DB3 fd2_apply_use_effect_dispatch；ghidra 0x20ED0-0x20F4B fd2_apply_use_effect_dispatch；repo assets/tables/item_effect.md | 修改 | 原寫「永久屬性卷軸」；遊戲中沒有卷軸 |
| 16-bit 加法會動到 `exp`，所以先存後還原 | ghidra 0x210D8 fd2_apply_item_stat_modifier_with_anim；ghidra 0x20F25-0x20F5A fd2_apply_use_effect_dispatch；src src/include/common.h:660-700 | 修改 | 舊欄名改成 `move_range` 與 `exp` |
| 能力加在第一個目標，重算的是使用者；現有道具沒有影響 | ghidra 0x210BB-0x210D8 fd2_apply_item_stat_modifier_with_anim；ghidra 0x210FC-0x21100 fd2_apply_item_stat_modifier_with_anim；repo assets/tables/item_effect.md；repo program_info/known_bugs.md | 改成連結 | 修改道具表時的後果寫在 known_bugs.md |

## L209-228 17:5703b4547f43

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `status_turns` 六個位移的意義 | ghidra 0x227AE fd2_cast_ap_boost_spell；ghidra 0x228F3 fd2_cast_dp_boost_spell；ghidra 0x22A22 fd2_cast_speed_boost_spell；ghidra 0x22A8F fd2_cast_spell_14_dispatch；ghidra 0x22BD0 fd2_cast_spell_15_dispatch；ghidra 0x22BEB fd2_cast_spell_16_dispatch | 修改 | 原用舊欄名 status_flags_block 與 combat_aux_block |
| 三種增益不疊加，回合數 2～5 | ghidra 0x227AE-0x227D0 fd2_cast_ap_boost_spell；ghidra 0x228F3-0x22915 fd2_cast_dp_boost_spell；ghidra 0x22A22-0x22A44 fd2_cast_speed_boost_spell | 保留 | |
| AP、DP 的增加量；風行術加 15 | ghidra 0x227D3-0x22804 fd2_cast_ap_boost_spell；ghidra 0x22918-0x22949 fd2_cast_dp_boost_spell；ghidra 0x22A47-0x22A4C fd2_cast_speed_boost_spell | 修改 | 風行術加的欄位改成現名 `hit` 與 `evade` |
| 解除狀態成功時恢復 9 點 | ghidra 0x22B79-0x22BB5 fd2_cast_status_cure_spell | 修改 | 新增；原文沒有寫附帶的恢復 |
| 附加狀態的三個條件與 9 點傷害 | ghidra 0x22DA5-0x22E01 fd2_cast_status_inflict_spell；src src/include/common.h:590-596 | 修改 | 「boss/免疫職」改成職業名機兵、？？？；補上附帶的傷害 |
| 行動術清除「已行動」 | ghidra 0x22C79-0x22C7F fd2_execute_reactivate_spell_id_25 | 保留 | |
| 基礎值 10 一定算出 9 | ghidra 0x1C947-0x1C982 fd2_apply_hp_heal_and_award_xp；ghidra 0x1C850-0x1C891 fd2_apply_damage_and_award_xp；ghidra 0x22B8C fd2_cast_status_cure_spell；ghidra 0x22DD0 fd2_cast_status_inflict_spell | 修改 | 新增 |
| 亂數產生器 | repo program_info/battle.md | 改成連結 | 正本是 battle.md |

## L237-253 14:4ad4482cdf03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 累加到 0x53EC8，用目標的等級；職業 0x09～0x18 加 30 | ghidra 0x2278B-0x227A9 fd2_cast_ap_boost_spell；ghidra 0x221B3-0x221E0 fd2_cast_spell_17_teleport | 修改 | 原文沒有說明是目標的等級 |
| 各類的倍率與是否加 30 | ghidra 0x22807-0x22810 fd2_cast_ap_boost_spell；ghidra 0x22BAC-0x22BAF fd2_cast_status_cure_spell；ghidra 0x22C98-0x22C9B fd2_execute_reactivate_spell_id_25；ghidra 0x22E04-0x22E0B fd2_cast_status_inflict_spell；ghidra 0x221DD-0x221E0 fd2_cast_spell_17_teleport | 保留 | |
| 恢復 HP 的經驗值 | ghidra 0x1C990-0x1C9D1 fd2_apply_hp_heal_and_award_xp | 修改 | 新增 |
| 造成傷害的經驗值 | ghidra 0x1C8A3-0x1C8E2 fd2_apply_damage_and_award_xp | 修改 | 新增 |
| 附帶的 9 點也計算經驗值 | ghidra 0x22B92 fd2_cast_status_cure_spell；ghidra 0x22DD6 fd2_cast_status_inflict_spell | 修改 | 新增 |
| 玩家施法後除以施法者的等級；職業編號大於 8 加 30，沒有上限 | ghidra 0x19029-0x19045 fd2_player_inline_action_menu_dispatch | 修改 | 原寫「若為進階職業」；這裡只比較大於 8，0x19 以上也加 |
| 電腦施法後清成 0 | ghidra 0x1546A fd2_execute_ai_offensive_spell | 修改 | 新增 |

## L266-275 8:8b59fdf77ab1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 移動過就停用「法術」，再開行動選單 | ghidra 0x18A35-0x18A82 fd2_player_action_menu_loop；src src/ui_menu/menu.c:446-449 fd2_player_action_menu_loop | 修改 | 原寫「法師」；程式不看職業，所有角色都一樣。舊名 menu_state 改成 slot_disabled |
| 三種形態例外 | ghidra 0x18A5F-0x18A70 fd2_player_action_menu_loop；src src/include/common.h:447 | 修改 | 舊名 portrait_id 改成 `form_id`，補上角色名 |
| 原地不動時不停用 | ghidra 0x18A38 fd2_player_action_menu_loop；ghidra 0x18B24-0x18B33 fd2_player_action_menu_loop | 保留 | |
| 沒有法術或被封咒時停用 | ghidra 0x18E8A-0x18EC8 fd2_player_inline_action_menu_dispatch | 修改 | 「沉默」改成封咒，舊欄名 combat_aux_block 刪去 |
| 「攻擊」看武器與射程內的敵人 | ghidra 0x18DB7-0x18E38 fd2_player_inline_action_menu_dispatch | 修改 | 原文只說不受移動影響，補上實際條件 |

## L232-233 2:6c9a474ae52d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定 `flags` 的 bit 7 | ghidra 0x13512-0x13535 fd2_mark_char_acted_this_turn；src src/battle/btl_turn.c:206-209 fd2_mark_char_acted_this_turn | 保留 | |
| 敵方階段與新的玩家回合開始時清除全部單位 | src src/battle/btl_turn.c:715 fd2_run_full_turn_cycle；src src/battle/btl_turn.c:742 fd2_run_full_turn_cycle；src src/battle/btl_init.c:440-451 fd2_clear_all_chars_acted_flag | 修改 | 原寫這個函式在 btl_turn.c；它定義在 btl_init.c，由 btl_turn.c 呼叫 |

## L257-262 5:421272c5fb5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數是已用的格數，也是下一筆的位置；每筆 4 格 | ghidra 0x1E18E-0x1E1D0 fd2_show_damage_number；ghidra 0x1E249-0x1E286 fd2_show_miss_indicator | 保留 | |
| 不在視窗附近的目標不排入 | ghidra 0x1E118-0x1E158 fd2_show_damage_number；ghidra 0x1E20F-0x1E243 fd2_show_miss_indicator | 修改 | 新增 |
| 套用前設成 0 | ghidra 0x2123D fd2_execute_offensive_targeted_spell；ghidra 0x20C8C fd2_apply_use_effect_dispatch；ghidra 0x28570 fd2_execute_summon_spell_cast | 保留 | |
| 一起播放；是 0 時直接返回 | ghidra 0x1DF7A-0x1E0D6 fd2_animate_floating_damage_queue | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」的函式與位址清單 | src src/spell/spellsel.c:333 fd2_spell_selection_menu_main | 刪除 | 每個函式與位址都已寫在說明它的那一段 |
| 效果 0x08～0x0A、0x11～0x13 是永久屬性卷軸，與各效果的欄位舊名 | repo assets/tables/item_effect.md | 刪除 | 整張表改連結到正本 |
| 法術選單配置三個 64000 bytes 緩衝的名稱 | src src/spell/spellsel.c:350-352 fd2_spell_selection_menu_main | 刪除 | 實作細節，讀程式即可 |
| 地震參數表 int[9] 在 0x52096 | ghidra 0x2155D-0x2157A fd2_cast_earthquake_spell_with_screen_shake | 刪除 | 是三個區域陣列的初值，不是全域的表 |
| +0x3C 與「已行動」旗標無關的澄清 | src src/include/common.h:660-700 | 刪除 | 欄位現名 `exp` 已經清楚 |

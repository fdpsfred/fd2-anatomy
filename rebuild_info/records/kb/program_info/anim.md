# program_info/anim.md

判斷者：agent
commit：884731333

## L3-8 4:74b4df9dc2bd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 動畫大多在 `src/anim/`，分成全螢幕演出與地圖上的動畫 | src src/anim/anicine.c:354-590 fd2_play_full_combat_cinematic；src src/anim/anicombt.c:149-245 fd2_animate_spell_impact_per_target；src src/anim/aniwalk.c:447-468 fd2_walk_path_animation_loop | 修改 | 原寫所有動畫都由 `anim/` 驅動，並用 FIGANI；地圖上的動畫不用 FIGANI.DAT，也有動畫在別的資料夾 |
| 召喚、劍技與地震在 `spellcin.c` | src src/spell/spellcin.c:1309-1537 fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1000-1227 fd2_execute_special_attack_skill；src src/spell/spellcin.c:69-161 fd2_cast_earthquake_spell_with_screen_shake | 修改 | 原寫召喚與劍技也在 `anim/` |
| 劍技與地震的說明在 spell.md | repo program_info/spell.md | 改成連結 | 原文沒有指到說明在哪裡 |

## L12-21 10:40c9447d09a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `anicine.c` 的內容 | src src/anim/anicine.c:354-590 fd2_play_full_combat_cinematic；src src/anim/anicine.c:633-676 fd2_play_char_intro_slide_in_anim；src src/anim/anicine.c:1125-1241 fd2_play_figani_animation_loop；src src/anim/anicine.c:1365-1432 fd2_animate_spell_hit_cinematic；src src/anim/anicine.c:194-281 fd2_play_figani_char_intro_animation；src src/anim/anicine.c:122-150 fd2_display_cinematic_image_with_fade | 修改 | 原寫「章節登場 FIGANI 動畫」；那個函式只在電腦操作的單位使用直線範圍道具時呼叫 |
| `anispell.c` 的內容 | src src/anim/anispell.c:566-979 fd2_play_spell_cast_sequence；src src/anim/anispell.c:311-404 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:144-180 fd2_animate_bg_scroll_right_transition；src src/anim/anispell.c:45-100 fd2_play_ani_file_animation_sequence | 修改 | 新增；原文沒有這個檔案的說明 |
| `anisummn.c` 是 0x00～0x09 的效果圖，只有烈炎術在 `rndscene.c` | src src/table/btltab.c:257-269；src src/gfx/rndscene.c:1181-1296 fd2_tick_cast_anim_blaze；src src/anim/anisummn.c:1093-1165 fd2_tick_cast_anim_fire | 保留 | |
| `anicombt.c` 的內容 | src src/anim/anicombt.c:871-925 fd2_animate_combat_hit_with_hp_drain；src src/anim/anicombt.c:610-664 fd2_animate_floating_damage_queue；src src/anim/anicombt.c:463-589 fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:1130-1167 fd2_animate_phase_banner_slide_in | 修改 | 新增；原文沒有這個檔案的說明 |
| `aniwalk.c` 的內容 | src src/anim/aniwalk.c:447-468 fd2_walk_path_animation_loop；src src/anim/aniwalk.c:857-880 fd2_slide_panel_down_step；src src/anim/aniwalk.c:27-53 fd2_tick_tile_event_animations | 修改 | 原寫「tile 事件動畫 tick」；這個函式只把事件已發生的寶箱格換成下一張圖，不是逐格播放的動畫；另補上面板滑動 |
| `aniui.c` 的內容 | src src/anim/aniui.c:38-81 fd2_tick_walk_step_footstep_sfx；src src/anim/aniui.c:107-128 fd2_animate_screen_shake；src src/anim/aniui.c:811-824 fd2_animate_palette_flash_pulse_white；src src/anim/aniui.c:647-760 fd2_animate_party_addition_with_appear_effect；src src/anim/aniui.c:347-399 fd2_animate_town_menu_options_spread；src src/anim/aniui.c:559-607 fd2_animate_shop_transaction_feedback | 修改 | 原寫「入隊」特效；它放出地圖上的一個出場群組，不是加入隊伍。另補上腳步聲 |
| `aniend.c` 的內容 | src src/anim/aniend.c:60-320 fd2_title_attract_and_main_menu；src src/anim/aniend.c:345-363 fd2_play_game_over_sequence；src src/anim/aniend.c:390-433 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/aniend.c:484-686 fd2_play_game_ending_cinematic | 修改 | 刪去「索爾死亡時播 2 幀」：戰敗畫面不只在索爾陣亡時播放 |
| ANI.DAT 的解碼在 `anidec.c`，格式見 ani.md | src src/anim/anidec.c:254-258 fd2_ani_decoder_decode_frame_bytes；repo resource_info/ani.md | 改成連結 | 原文列出 chunk 的種類，正本在 ani.md |

## L25-26 2:e3f5c9cb4233

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 人物圖的格式與觸發效果 | repo resource_info/figani.md | 改成連結 | 原文重複寫了欄位、筆號公式與 entry 分布，而且「basic／extended／placeholder」與實際的待機、攻擊、施法不符 |
| 背景與平台的選用與繪製 | repo resource_info/bg.md；repo resource_info/tai.md | 改成連結 | 原文只列出檔名 |

## L28-33 6:1f7e48b390c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入 9 格、每格 10 像素、由暗變亮、敵軍從左、其他從右、沒有等待 | src src/anim/anicine.c:640-675 fd2_play_char_intro_slide_in_anim；ghidra 0x29164 fd2_play_char_intro_slide_in_anim | 保留 | |
| 播放施法者姿勢表的第一段，用於 0x00～0x09、劍技與召喚，戰鬥特寫不用 | src src/anim/anicine.c:1155-1158 fd2_play_figani_animation_loop；src src/anim/anispell.c:744-746 fd2_play_spell_cast_sequence；src src/spell/spellcin.c:1373-1374 fd2_execute_summon_spell_cast；src src/anim/anicine.c:354-590 fd2_play_full_combat_cinematic | 修改 | 原寫劍技與召喚的播放器，漏了一般攻擊法術 |
| 循環播放、每次一格、進度存在兩個共用的全域變數 | src src/anim/anicine.c:1293-1314 fd2_step_figani_pose_animation；ghidra 0x2B9A1 fd2_step_figani_pose_animation | 修改 | 原寫「單一 pose 的 stepper」；它會依序走完整張姿勢表再從頭開始 |
| 0x2A289 重畫小狀態面板，敵軍左下、其他右上，第 25 章第 0x11 格固定左下 | src src/battle/battle.c:632-643 fd2_flash_char_hit_sprite；src src/include/common.h:59；ghidra 0x2A289 fd2_flash_char_hit_sprite | 修改 | 原寫「受擊高光／施法閃光」與「ch24 char 0x11」；函式畫的是狀態面板，章號是第 25 章，0x11 是陣列索引不是角色編號 |

## L35-42 7:775236326469

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發姿勢扣 MP 並重畫小狀態面板 | src src/anim/anicine.c:1168-1170 fd2_play_figani_animation_loop | 修改 | 原寫「施法閃光」，實際是重畫狀態面板 |
| 0x00～0x09 與 0x20 以上播第 0 個取樣、染色背景與平台 | src src/anim/anicine.c:1171-1184 fd2_play_figani_animation_loop | 修改 | 補上播放音效，並說明兩次換色是背景與平台 |
| 染色的顏色：0x00～0x03 紅，聖光彈、熾天使、風妖精白，其他藍 | src src/anim/anicine.c:1143-1149 fd2_play_figani_animation_loop；ghidra 0x2B6AC-0x2B6AE | 修改 | 新增；原文沒有說明顏色怎麼選 |
| 6 格各閃 30 毫秒再變黑，RGB 三張表各 36 bytes | src src/anim/anicine.c:1214-1225 fd2_play_figani_animation_loop；src src/table/anitab.c:20-46；ghidra 0x51AAD data_fd2_animation_spell_palette_flash_r_table；ghidra 0x51AD1 data_fd2_animation_spell_palette_flash_g_table；ghidra 0x51AF5 data_fd2_animation_spell_palette_flash_b_table | 保留 | |

## L46-47 2:f00ab1214cb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 玩家的物理攻擊一律播放戰鬥特寫 | src src/ui_menu/menu.c:619 | 修改 | 新增；原文沒有說明何時播放特寫 |
| 電腦操作的單位看速度旗標決定 | src src/battle/btl_ai.c:198-246 fd2_execute_ai_physical_attack；ghidra 0x154FE fd2_execute_ai_physical_attack | 修改 | 新增；原文沒有提到快速模式 |

## L49-51 3:6a75f3a8b5b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入後演出攻擊，能反擊時雙方對調再演一次 | src src/anim/anicine.c:519-534 fd2_play_full_combat_cinematic；src src/anim/anicine.c:803-1059 fd2_execute_combat_hit_cinematic | 修改 | 新增；原文只在檔案清單提到「戰鬥 hit cinematic」 |
| 扣血、震動與閃光 | repo resource_info/figani.md | 改成連結 | 原文沒有；正本已有 |
| 分成兩幕時的背景捲動 | repo resource_info/bg.md | 改成連結 | 原文沒有；正本已有 |
| 結局的劇情對打也用它，不計算命中與傷害 | src src/anim/aniend.c:667 fd2_play_game_ending_cinematic；src src/anim/anicine.c:845-862 fd2_execute_combat_hit_cinematic | 修改 | 新增 |

## L53-58 5:2e58d8db0751

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快速模式的呼叫順序，防守者活著且能反擊時對調再呼叫一次 | src src/battle/btl_ai.c:198-242 fd2_execute_ai_physical_attack；ghidra 0x1548E fd2_execute_ai_physical_attack | 修改 | 新增；原文沒有快速模式 |
| 戰鬥面板用 10 格變大，每格 25 毫秒，攻擊者的面板只在能反擊時出現 | src src/anim/anicombt.c:1047-1078 fd2_animate_combat_panels_open | 修改 | 新增 |
| 一次或兩次攻擊，先播命中動畫再縮短 HP 條 | src src/anim/anicombt.c:884-923 fd2_animate_combat_hit_with_hp_drain | 修改 | 新增 |
| 命中動畫依武器類型，每張 80 毫秒 | src src/anim/anicombt.c:960-1010 fd2_animate_attack_hit_sequence | 修改 | 新增 |

## L62-64 3:76c5488ee96f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先分出召喚與劍技，自己處理 0x00～0x09 | src src/anim/anispell.c:651-660 fd2_play_spell_cast_sequence；ghidra 0x2A7B3-0x2A7FB fd2_play_spell_cast_sequence | 修改 | 新增；spell.md 指明這個函式的細節在本文件，原文卻沒有 |
| 玩家一律走這裡，電腦操作的單位只在速度旗標是 0 時 | src src/spell/spellsel.c:475-487；src src/battle/btl_ai.c:335-347 fd2_execute_ai_offensive_spell | 修改 | 新增 |

## L66-73 7:91f5e51db453

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入後播放施法姿勢表的第一段 | src src/anim/anispell.c:742-746 fd2_play_spell_cast_sequence | 修改 | 新增 |
| 開場段畫施法者與第一個目標 | src src/anim/anispell.c:769-795 fd2_play_spell_cast_sequence | 修改 | 新增 |
| 命中段每個目標一次，命中者變色晃動、HP 分次減少，落空者照常 | src src/anim/anispell.c:798-872 fd2_play_spell_cast_sequence | 修改 | 新增 |
| 換目標用 4 格移開、5 格移入 | src src/anim/anicine.c:1388-1431 fd2_animate_spell_hit_cinematic；ghidra 0x2BA22 fd2_animate_spell_hit_cinematic | 修改 | 新增 |
| 收尾段，染色用 3 格變淡再恢復原色，回到戰場 | src src/anim/anispell.c:884-978 fd2_play_spell_cast_sequence | 修改 | 新增 |
| 三段每格 1 tick，咒殺術讓施法者滑出再滑回 | src src/anim/anispell.c:750-764 fd2_play_spell_cast_sequence；src src/anim/anispell.c:794 fd2_play_spell_cast_sequence；src src/anim/anispell.c:871 fd2_play_spell_cast_sequence；src src/anim/anispell.c:904-919 fd2_play_spell_cast_sequence | 修改 | 新增 |

## L75-77 3:5c8bb5a19366

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 處理函式表在 0x523B9，10 項 | src src/table/btltab.c:257-269；ghidra 0x523B9 data_fd2_battle_spell_cast_cinematic_phase_handler_table | 修改 | 新增；原文只提到「tick state machine」 |
| 每段三種階段；前方階段回傳 1 時命中的目標扣一次 HP | src src/anim/anispell.c:769-793 fd2_play_spell_cast_sequence；src src/anim/anispell.c:833-860 fd2_play_spell_cast_sequence | 修改 | 新增 |
| 效果圖與音效庫的編號 | repo resource_info/fdother.md | 改成連結 | 原文沒有；正本已有 |

## L79-80 2:ef34093b9cc2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五顆雷球在開場段散開、收尾段收回 | src src/anim/anisummn.c:1258-1441 fd2_tick_cast_anim_thunderclap | 修改 | 新增 |
| 命中段有一顆的位置偏高 | ghidra 0x26F13-0x26F3A fd2_tick_cast_anim_thunderclap；src src/anim/anisummn.c:1258-1441 fd2_tick_cast_anim_thunderclap | 修改 | 新增；水平位置有互換，垂直位置寫回的是圓環半徑 |

## L84-90 6:02558527d403

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單獨滑入，播放攻擊姿勢表的第一段 | src src/spell/spellcin.c:1360-1375 fd2_execute_summon_spell_cast | 修改 | 新增；原文只說「多階段動畫」 |
| 施法者 8 格滑出、召喚獸 9 格滑入，每格 1 tick | src src/spell/spellcin.c:1378-1399 fd2_execute_summon_spell_cast | 修改 | 新增 |
| 召喚獸動畫每格 2 tick | src src/spell/spellcin.c:1407-1429 fd2_execute_summon_spell_cast | 修改 | 新增 |
| 熾天使與暗邪鬼交替 11 格並往目標色靠近 | src src/spell/spellcin.c:1436-1456 fd2_execute_summon_spell_cast | 修改 | 原寫召喚都有這一段；只有這兩種有 |
| 0x29 步淡回、每步 6 毫秒，再執行效果 | src src/spell/spellcin.c:1472-1534 fd2_execute_summon_spell_cast | 修改 | 補上每步的時間；原寫「召喚色淡入」，方向是從目標色回到原色 |

## L92-101 8:0ab5817d3570

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個區域陣列的值、索引與初值位址 | src src/spell/spellcin.c:1312-1314 fd2_execute_summon_spell_cast；ghidra 0x5254F-0x5255A；ghidra 0x27FDA-0x27FFA | 保留 | |
| 召喚獸的圖與音效庫 | repo resource_info/fdother.md | 改成連結 | 原文重複列出音效庫的編號陣列 |

## L103-105 3:b90eb8f8647a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 混色公式與 `blend` 的意義，只改寫一次調色盤 | src src/gfx/palette.c:462-479 fd2_interpolate_palette_range_toward_color；ghidra 0x286BD fd2_interpolate_palette_range_toward_color | 保留 | |
| 標題畫面用它在純紅與淡藍白之間轉場 | src src/anim/aniend.c:224 fd2_title_attract_and_main_menu；src src/anim/aniend.c:246 fd2_title_attract_and_main_menu | 修改 | 原寫「紅／青」；第二個顏色是 (0x38,0x3C,0x3F)，接近白色 |

## L109-113 4:b36cba70a21e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 舊造型滑入播 16 格，20 步變亮，新造型播 24 格，再回到原畫面，背景輪流三張 | src src/anim/anispell.c:323-395 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:457-478 fd2_cycle_sprite_anim_with_bg_frames | 修改 | 新增；原文沒有轉職演出 |
| 新造型第一張圖的 x 位移是 200，隨即被位移 0 的動畫蓋過 | ghidra 0x2A4C6-0x2A501 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:385-390 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:463 fd2_cycle_sprite_anim_with_bg_frames | 修改 | 新增；位移沿用前一個迴圈的計數 20 乘 10 |
| 新造型第一張圖整張在畫面外 | ghidra 0x2A4FC-0x2A508 fd2_play_class_promotion_cinematic；run 以未修改的原版轉職，閃光結束那一格的畫面只有背景 | 修改 | 原來只說隨即被位移 0 的動畫蓋過 |

## L117-121 4:023079191657

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入、播放攻擊姿勢表、回到戰場，唯一呼叫者是 0x15055 | src src/anim/anicine.c:194-281 fd2_play_figani_char_intro_animation；src src/battle/btl_ai.c:460-469 fd2_execute_ai_item_use；ghidra 0x15195 fd2_execute_ai_item_use | 修改 | 原寫「章節登場 FIGANI 動畫」，與章節無關 |
| 起始姿勢沒有設定，沿用目標數 | ghidra 0x288FB fd2_play_figani_char_intro_animation；ghidra 0x28960-0x28969 fd2_play_figani_char_intro_animation；ghidra 0x1511C fd2_execute_ai_item_use ；run 未修改的原版，第 27 章讓敵人以光束砲同時打中多個目標：攻擊姿勢從第「目標數」個開始播 | 修改 | 新增；EDI 在 0x1511C 存放目標數，到 0x28960 比較之前沒有人寫入 |

## L125-126 2:743dcddd589d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輔助、恢復、道具與快速模式的攻擊法術在地圖上演出，由四個函式組成 | src src/spell/spelleff.c:39-188 fd2_apply_use_effect_dispatch；src src/battle/btl_ai.c:341-347 fd2_execute_ai_offensive_spell；src src/spell/spelleff.c:795-836 fd2_cast_ap_boost_spell | 修改 | 原寫「大型攻擊法術以三個 animator 疊出」；三個函式不會同時使用，也不限攻擊法術 |
| 碎岩術、地震術、裂地術與傳送術另有演出 | src src/spell/spell.c:219-282 fd2_cast_spell_0a_basic；repo program_info/spell.md | 改成連結 | 原文沒有說明例外 |

## L128-133 6:408b90cdccea

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命中效果圖對所有目標同時播放，每格 1 tick | src src/anim/anicombt.c:182-241 fd2_animate_spell_impact_per_target；ghidra 0x1C4CC fd2_animate_spell_impact_per_target | 保留 | |
| 剪影閃 5 次，每張 1 tick | src src/anim/anicombt.c:114-124 fd2_animate_status_effect_overlay_flicker；ghidra 0x1C2DA fd2_animate_status_effect_overlay_flicker | 修改 | 新增；原文漏了這個函式 |
| 色帶 8 色、10 格、每格 1 tick | src src/anim/anicombt.c:367-420 fd2_animate_spell_overlay_blink | 保留 | |
| 0x4A、0x4B 交替 4 輪，每張 90 毫秒 | src src/anim/anicombt.c:288-309 fd2_animate_spell_full_screen_flash | 保留 | |

## L135-144 8:27a0af434e88

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 剪影用於恢復、能力上升、解除與附加狀態、行動術與同效果的道具 | src src/spell/spelleff.c:588 fd2_cast_group_hp_heal_spell；src src/spell/spelleff.c:445 fd2_cast_status_cure_spell；src src/spell/spelleff.c:1153 fd2_cast_status_inflict_spell；src src/spell/spelleff.c:1029 fd2_execute_reactivate_spell_id_25；src src/spell/spelleff.c:805 fd2_cast_ap_boost_spell；src src/spell/spelleff.c:97 fd2_apply_use_effect_dispatch | 修改 | 新增；原文沒有說明哪些法術用哪一種 |
| 色帶用於 0x00～0x03、0x08 與使用效果 0x14、0x18 | src src/spell/spelleff.c:642-643 fd2_execute_offensive_targeted_spell；src src/table/btltab.c:184-193；src src/spell/spelleff.c:147-152 fd2_apply_use_effect_dispatch；src src/include/table.h:129-133 | 修改 | 新增 |
| 精靈交替用於 0x04～0x07、熾天使與使用效果 0x15 | src src/spell/spelleff.c:343-344 fd2_execute_offensive_full_screen_flash_spell；src src/spell/spelleff.c:283-284 fd2_apply_attack_spell_damage；src src/spell/spelleff.c:169-171 fd2_apply_use_effect_dispatch；src src/spell/spellcin.c:1497-1499 fd2_execute_summon_spell_cast | 修改 | 新增 |
| 咒殺術只播效果圖 | src src/spell/spelleff.c:686-708 fd2_execute_offensive_single_target_spell_id_9 | 修改 | 新增 |
| 使用效果的編號 | repo assets/tables/item_effect.md | 改成連結 | 原文沒有；正本已有 |

## L146-157 11:0afdcf160d75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 效果圖取自 0x53AD1 | src src/anim/anicombt.c:184-186 fd2_animate_spell_impact_per_target；ghidra 0x53AD1 data_fd2_resource_effect_sheet_ptr | 修改 | 新增；原文沒有說明圖的來源 |
| 三個區域陣列、索引 0x00～0x20、初值位址，第三個是第 0 格的音效 | ghidra 0x1C4E4-0x1C514 fd2_animate_spell_impact_per_target；ghidra 0x1C647-0x1C65C fd2_animate_spell_impact_per_target；src src/anim/anicombt.c:156-170 fd2_animate_spell_impact_per_target | 修改 | 原寫三張全域表、索引 0..35，並把第三張說成「觸發 frame」；各只有 33 項，內容是音效編號 |
| 之後的格播放的音效 | src src/anim/anicombt.c:216-239 fd2_animate_spell_impact_per_target | 保留 | |

## L159-159 1:69b7009dd715

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 起點色號是區域陣列 `color_base`，0x00～0x1D，初值在 0x52006 | src src/anim/anicombt.c:352-360 fd2_animate_spell_overlay_blink；ghidra 0x1CD2C-0x1CD3A fd2_animate_spell_overlay_blink；ghidra 0x52006-0x52023 | 修改 | 原寫成全域表；程式把它複製到堆疊後才讀 |

## L161-163 3:1b5fb6425858

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 剪影永遠是 0xC8，`color_template` 對畫面沒有作用 | ghidra 0x4DDEB-0x4DDEE fd2_tile_blit_24x24_solid_color；src src/anim/anicombt.c:56-60 fd2_animate_status_effect_overlay_flicker；src src/anim/anicombt.c:110-111 fd2_animate_status_effect_overlay_flicker；ghidra 0x51F15-0x51F32 | 修改 | 新增；繪製函式只讀三個參數，顏色取自列寬參數 |

## L167-175 8:ee28cb1064c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收集的條件與範圍；沒有時只標記 | src src/anim/anicombt.c:478-514 fd2_play_death_animation_and_mark_dead；ghidra 0x1DBB0-0x1DBE5 fd2_play_death_animation_and_mark_dead | 保留 | |
| 第一段 13 格轉向，之後整個寫入 `flags` | src src/anim/anicombt.c:517-543 fd2_play_death_animation_and_mark_dead；ghidra 0x1DC61, 0x1DD4C | 保留 | |
| 第二段 12 格，音效、0x44 起的圖、前 6 格疊加後 6 格還原 | src src/anim/anicombt.c:546-585 fd2_play_death_animation_and_mark_dead；ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr | 保留 | |
| 每格等 1 tick | src src/anim/anicombt.c:536 fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:569 fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:584 fd2_play_death_animation_and_mark_dead | 保留 | |

## L179-185 6:5ea8b66d9924

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 格與格之間沒有等待 | src src/anim/aniwalk.c:857-880 fd2_slide_panel_down_step；src src/anim/aniwalk.c:915-945 fd2_render_status_screen_slide_frame；src src/ui_menu/status.c:465-474 fd2_open_party_status_overview_screen | 修改 | 新增 |
| 對話面板的一格：還原、貼 310×86、送出 | src src/anim/aniwalk.c:861-879 fd2_slide_panel_down_step；src src/include/dialog.h:121 | 保留 | |
| 狀態畫面三個面板各從哪一格移動、哪一格不畫 | src src/anim/aniwalk.c:920-944 fd2_render_status_screen_slide_frame | 修改 | 補上畫格 0 是定位 |
| 0x1839B 只貼下方面板，裁掉畫面外的列 | src src/anim/aniwalk.c:812-826 fd2_slide_panel_up_partial_step | 保留 | |

## L187-199 11:ca1b792ec57f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格 0～0xB 滑入、0xB～0 滑出，每格四個函式 | src src/ui_menu/status.c:465-505 fd2_open_party_status_overview_screen；ghidra 0x1B2E9-0x1B2EC fd2_open_party_status_overview_screen；ghidra 0x1B38E fd2_open_party_status_overview_screen | 修改 | 新增；原文漏了這組函式 |
| 主面板畫格 0 就看得到、4 起在定位 | src src/anim/aniwalk.c:503-511 fd2_slide_panel_step_left_main；src src/anim/aniwalk.c:557-588 fd2_slide_panel_step_right_main | 修改 | 新增 |
| 上方面板畫格 3 與 7 | src src/anim/aniwalk.c:609-649 fd2_slide_panel_step_top_small | 修改 | 新增 |
| 寬條畫格 6 與 9，畫格 5 沒有畫 | ghidra 0x1B0DD-0x1B108 fd2_slide_panel_step_bottom_main | 修改 | 新增；畫格 5 的列數算成負數 |
| 窄條畫格 9 起看得到，停在第 0xB0 列，畫格 8 沒有畫 | ghidra 0x1B17B-0x1B1A4 fd2_slide_panel_step_bottom_small | 修改 | 新增；畫格 0xB 時頂列是 0xB0，畫格 8 的列數算成負數 |
| 等待畫面在第 0xAC 列 | ghidra 0x1B349 fd2_open_party_status_overview_screen；ghidra 0x1B491-0x1B4AC fd2_render_party_status_overview_content | 修改 | 新增 |

## L203-207 4:96276d3494f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從最後一位往前，最後兩張是第 0 位與第 1 位 | ghidra 0x2C5D7-0x2C60C fd2_play_final_chapter_30_ending；src src/anim/aniend.c:804-812 fd2_play_final_chapter_30_ending | 修改 | 新增；原文沒有角色介紹 |
| 滑入、攻擊姿勢表第一段、文字畫面 220 與 440 tick，後半是結尾文字 | src src/anim/aniend.c:826-863 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:901-905 fd2_play_final_chapter_30_ending | 修改 | 新增 |
| 按鍵把索引設為 1，不中斷目前這張；最後一張會重播 | ghidra 0x2C959 fd2_play_final_chapter_30_ending；ghidra 0x2C5E8 fd2_play_final_chapter_30_ending；src src/anim/aniend.c:916-919 fd2_play_final_chapter_30_ending | 修改 | 新增 |

## L211-213 3:0f251b0b5226

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 電腦操作的單位沒有行動也沒有移動，或玩家沒有移動就待機 | src src/battle/btl_ai.c:704-791 fd2_enemy_turn_action_dispatcher；src src/ui_menu/menu.c:650-653；ghidra 0x13BC5 fd2_enemy_turn_action_dispatcher；ghidra 0x19082 fd2_player_inline_action_menu_dispatch | 修改 | 刪去 `case 1/3/5/7/11` 的編號，改用說明；AI 的分派以 battle.md 為準 |
| 條件、演出與回復最大值的五分之一 | src src/battle/btl_aitg.c:412-464 fd2_ai_pass_turn_with_heal；ghidra 0x13FD4 fd2_ai_pass_turn_with_heal | 修改 | 「麻痹」改成「麻痺」；原寫「glow 疊層與兩幀精靈」，實際是剪影一次再畫回原圖 |
| 電腦操作的單位何時走到這裡 | repo program_info/battle.md | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」清單 | repo program_info/anim.md | 刪除 | 原第 7～35 行；函式與位址都已寫在內文，改成「程式檔案」表 |
| 音效庫由姿勢表檔頭 +4 經 6-byte 對照表選出 | repo resource_info/figani.md | 刪除 | 原第 16、59 行；figani.md 與 fdother.md 已有完整說明 |
| 破龍擊等劍技播放姿勢的音效 | repo resource_info/figani.md | 刪除 | 原第 46 行；figani.md 已有，原文的範圍 0x1C..0x1E 正確 |
| 面板的 layer painter 屬於 gfx 模組 | src src/gfx/rndstat.c:278-342 fd2_paint_status_panel_layer_left | 刪除 | 原第 129～130 行；只說明函式放在哪裡，對了解動畫沒有幫助 |
| 標題畫面重用結局與 credit 的美術 | src src/anim/aniend.c:60-320 fd2_title_attract_and_main_menu | 刪除 | 原第 106 行；程式載入的是標題用的 FDOTHER.DAT 與 ANI.DAT 資源，找不到重用的依據 |
| 待機回復是重甲 boss「拖不死」的程式根源 | src src/battle/btl_aitg.c:412-464 fd2_ai_pass_turn_with_heal | 刪除 | 原第 149 行；函式對所有單位一視同仁，「重甲 boss」沒有依據 |

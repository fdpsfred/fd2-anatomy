# program_info/table.md

判斷者：agent
commit：cc4d0df30

## L3-5 3:a0f920db6f75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/table/` 收錄資料表、字串與函式指標表，大部分唯讀，少數是執行時才寫入的陣列 | src src/table/btltab3.c:89 data_fd2_battle_item_effect_table；src src/table/strtab.c:62 data_fd2_string_resource_filename_fdtxt_dat；src src/table/chtab.c:74 data_fd2_chapter_init_handler_table；src src/table/btltab2.c:64 data_fd2_battle_floating_damage_sprite_id_queue；src src/anim/anicombt.c:739 fd2_show_damage_number | 修改 | 原寫「唯讀資料表外加少數 BSS 陣列」；另有字串與函式指標表，而且 BSS 是連結的細節，改寫成執行時才寫入 |
| 欄位意義、數值與讀取端以 `assets/tables/` 為準 | repo assets/tables/_index.md | 改成連結 | 原本只說欄位細節在 assets，現在讀取端也以那邊為準，本檔不再重複 |

## L9-12 3:6a20d854061c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共 14 個檔案，`table.c` 只有函式，其餘 13 個只有資料 | repo src/table/table.c；repo src/table/orphan.c；run 列出 src/table/ 的檔案與每檔的定義，14 個檔，只有 table.c 有函式 | 保留 |  |
| 最後一欄是引用該檔內容的 `src/` 子資料夾 | run 去掉註解後逐一搜尋 src/ 對每個定義的引用，依函式所在的資料夾整理 | 修改 | 原欄「主要消費子系統」寫的是知識庫文件名，漏了好幾個；改成實際引用的資料夾 |

## L13-13 1:cf44a678d557

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 13 個存取函式；引用它的有 8 個資料夾 | src src/table/table.c:40 fd2_get_item_effect_entry；src src/table/table.c:742 fd2_get_password_answer_entry；src src/anim/anicombt.c:972 fd2_animate_attack_hit_sequence；src src/battle/battle.c:540 fd2_calculate_combat_hit_outcome；src src/field/chtrans.c:68 fd2_cutscene_event_trigger；src src/gfx/rndmenu.c:301 fd2_render_shop_item_grid；src src/input/input.c:949 fd2_wait_for_action_target_input；src src/save/save.c:575 fd2_load_state_from_selected_slot；src src/spell/spelleff.c:54 fd2_apply_use_effect_dispatch；src src/ui_menu/shop.c:325 fd2_run_buy_item_menu；ghidra 0x4E56C fd2_get_item_effect_entry | 修改 | 原寫「各子系統」，改成逐一列出 |

## L14-14 1:989df763d54c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是地形攻防修正、戰場視窗寬高、章節事件與法術的處理函式表、暴擊率、施法演出處理函式表 | src src/table/btltab.c:22 data_fd2_battle_tile_attr_ap_modifier_table；src src/table/btltab.c:31 data_fd2_battle_tile_attr_dp_modifier_table；src src/table/btltab.c:45 data_fd2_battle_view_window_width_tiles；src src/table/btltab.c:75 data_fd2_chapter_event_handler_table；src src/table/btltab.c:184 data_fd2_battle_spell_handler_table；src src/table/btltab.c:232 data_fd2_battle_job_crit_rate_table；src src/table/btltab.c:257 data_fd2_battle_spell_cast_cinematic_phase_handler_table | 修改 | 原寫「數值常數／修正表／施法動畫 handler 表」，漏了章節事件的處理函式表與視窗寬高 |
| 代表是 0x5239B 的暴擊率表 | ghidra 0x5239B data_fd2_battle_job_crit_rate_table | 修改 | 原本的代表是 0x51F96 的魔法傷害表，但它在 src/ 已不是 btltab.c 的資料 |
| 由 `anim`、`battle`、`gfx`、`spell`、`ui_menu` 引用 | src src/anim/anispell.c:769 fd2_play_spell_cast_sequence；src src/battle/battle.c:552 fd2_calculate_combat_hit_outcome；src src/gfx/rndstat.c:764 fd2_render_terrain_info_hud_panel；src src/spell/spellsel.c:485 fd2_spell_selection_menu_main；src src/ui_menu/menu.c:295 fd2_game_main_loop | 修改 | 原本只寫 `battle.md` |

## L15-15 1:fa28a0978665

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是雷系法術演出的水平位移與畫格計數、快速攻擊面板的位置、浮動傷害數字的佇列 | src src/table/btltab2.c:30 data_fd2_battle_cast_anim_thunderbolt_x_offset_table；src src/table/btltab2.c:89 data_fd2_battle_cast_anim_shock_frame_counter_array；src src/table/btltab2.c:49 data_fd2_battle_combat_panel_pos_pair；src src/table/btltab2.c:64 data_fd2_battle_floating_damage_sprite_id_queue；ghidra 0x26DD1-0x26DDF fd2_tick_cast_anim_thunderbolt | 修改 | 原寫「戰鬥面板位置」「施法動畫參數」，寫明是哪一種 |
| 代表是 0x53C6C 的浮動傷害佇列；只有 `anim` 引用 | ghidra 0x53C6C data_fd2_battle_floating_damage_sprite_id_queue；src src/anim/anicombt.c:739 fd2_show_damage_number；src src/anim/anisummn.c:615 fd2_tick_cast_anim_thunderbolt | 修改 | 原本的代表沒有位址，換成有位址、較好認的一項；原欄還列了 `battle.md` |

## L16-16 1:b3ec9d1585f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 張表，另有法術演出的狀態與尋路的堆疊 | src src/table/btltab3.c:89 data_fd2_battle_item_effect_table；src src/table/btltab3.c:326 data_fd2_battle_class_promotion_data_table；src src/table/btltab3.c:381 data_fd2_battle_movement_cost_table；src src/table/btltab3.c:419 data_fd2_battle_job_allowed_items_table；src src/table/btltab3.c:482 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；src src/table/btltab3.c:511 data_fd2_battle_spell_effect_table；src src/table/btltab3.c:559 data_fd2_battle_enemy_data_table；src src/table/btltab3.c:638 data_fd2_battle_character_base_table；src src/table/btltab3.c:681 data_fd2_battle_character_growth_table；src src/table/btltab3.c:759 data_fd2_battle_spell_learning_table；src src/table/btltab3.c:43 data_fd2_battle_cast_anim_thunderbolt_frame_counter_array；src src/table/btltab3.c:82 data_fd2_battle_pathfind_step_stack | 修改 | 原寫「10 張核心玩法資料表（+ 少量 BSS 暫存）」，改成逐一列出 |
| 代表 0x602AD；由 `anim`、`util` 直接引用，其餘經 `table` 的存取函式 | ghidra 0x602AD data_fd2_battle_item_effect_table；src src/anim/anisummn.c:493 fd2_tick_cast_anim_shock；src src/util/pathfnd.c:698 fd2_pathfind_to_destination；src src/table/table.c:42 fd2_get_item_effect_entry | 修改 | 原欄列的是間接使用的模組 |

## L17-17 1:2e96b3e50f8d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是各章初始化、結束與行動後檢查的處理函式表，閃光列號，第 3、5、7、8、10、12 章的站位 | src src/table/chtab.c:31 data_fd2_chapter_post_action_handler_table；src src/table/chtab.c:74 data_fd2_chapter_init_handler_table；src src/table/chtab.c:118 data_fd2_chapter_end_handler_table；src src/table/chtab.c:174 data_fd2_chapter_ch03_end_scene_char_pos_x_table；src src/table/chtab.c:203 data_fd2_chapter_ch05_end_scene_char_pos_x_table；src src/table/chtab.c:233 data_fd2_chapter_ch07_end_scene_char_pos_x_table；src src/table/chtab.c:264 data_fd2_chapter_ch08_end_scene_char_pos_x_table；src src/table/chtab.c:284 data_fd2_chapter_ch10_end_scene_char_pos_x_table；src src/table/chtab.c:304 data_fd2_chapter_ch12_end_scene_char_pos_x_table | 修改 | 原寫只有章末座標與片頭閃光，漏了三張處理函式表 |
| 0x5204E 是標題畫面捲動動畫的閃光列號 | ghidra 0x5204E data_fd2_animation_title_attract_flash_trigger_rows；ghidra 0x1FBBC-0x1FC32 fd2_title_attract_and_main_menu；src src/anim/aniend.c:66 fd2_title_attract_and_main_menu | 保留 |  |
| 由 `anim`、`battle`、`field`、`life`、`ui_menu` 引用 | src src/battle/btl_ai.c:116 fd2_enemy_turn_phase_team0；src src/field/chend1.c:143 fd2_chapter_03_end；src src/life/main.c:159 main；src src/ui_menu/menu.c:291 fd2_game_main_loop | 修改 | 補上原本漏掉的資料夾 |

## L18-18 1:7c7cea2b86b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是第 12、14、16、17、18 章的站位、戰鬥演出的預設地形、城鎮設施的位置 | src src/table/chtab2.c:18 data_fd2_chapter_ch12_end_scene_char_pos_y_table；src src/table/chtab2.c:39 data_fd2_chapter_ch14_end_scene_char_pos_x_table；src src/table/chtab2.c:68 data_fd2_chapter_ch16_end_scene_char_pos_x_table；src src/table/chtab2.c:88 data_fd2_chapter_ch17_end_scene_char_pos_x_table；src src/table/chtab2.c:107 data_fd2_chapter_ch18_end_scene_char_pos_x_table；src src/table/chtab2.c:146 data_fd2_chapter_combat_cinematic_default_terrain_table；src src/table/chtab2.c:168 data_fd2_chapter_town_facility_x_table | 修改 | 原本還寫「片尾 credit」；那段資料（0x525DC 起 60 bytes）在 src/ 是結局函式的區域陣列初值，不在這個檔 |
| 代表 0x52363；引用它的資料夾 | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table；src src/anim/anicine.c:406 fd2_play_full_combat_cinematic；src src/battle/btl_aitg.c:943 fd2_resolve_terrain_for_aoe_targets；src src/field/chtrans.c:629 fd2_enter_town_facility；src src/gfx/rndmenu.c:233 fd2_render_town_screen；src src/ui_menu/chintro.c:219 fd2_run_town_shop_menu | 修改 | 補上原本漏掉的資料夾 |

## L19-19 1:8996501f1ad8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是城鎮說話者的頭像、有沒有城鎮、城鎮資料、過場走位腳本 | src src/table/chtab3.c:15 data_fd2_ui_town_menu_speaker_portrait_id_table；src src/table/chtab3.c:34 data_fd2_chapter_no_town_flag_table；src src/table/chtab3.c:52 data_fd2_chapter_town_metadata_table；src src/table/chtab3.c:101 cutscene_event_script_data；src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106 | 修改 | 原本漏了頭像表與城鎮旗標表 |
| 代表 0x6238D；引用它的資料夾 | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/field/chtrans.c:372 fd2_chapter_transition_menu；src src/save/save.c:434 fd2_save_current_state_to_slot；src src/table/table.c:345 fd2_get_chapter_town_metadata_entry；src src/ui_menu/chintro.c:144 fd2_run_town_shop_menu | 修改 | 補上 `save` |

## L20-20 1:e3b7f5b241ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一張表：標示可到達格子時的亮度變化順序，0x51A97，由 `gfx` 引用 | src src/table/gfxtab.c:17 data_fd2_graphics_range_mark_remap_table_idx_lookup；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup；src src/gfx/rndscene.c:1480 fd2_composite_battle_tile_map | 修改 | 原本還寫「圓形／散射動畫浮點常數」，這個檔沒有 |

## L21-21 1:377bd4844c51

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是施法閃光的三原色、ANI.DAT 區塊的處理函式表、循環變色的調色盤 | src src/table/anitab.c:17 data_fd2_animation_spell_palette_flash_r_table；src src/table/anitab.c:76 data_fd2_animation_ani_decoder_frame_dispatch_table；src src/table/anitab.c:97 data_fd2_animation_palette_cycle_rgb_table；ghidra 0x60003 data_fd2_animation_palette_cycle_rgb_table | 修改 | 原寫「法術動畫參數、palette 循環表」，漏了 ANI 的處理函式表 |
| 由 `anim`、`gfx`、`spell` 引用 | src src/anim/anicine.c:1217 fd2_play_figani_animation_loop；src src/gfx/palette.c:235 fd2_update_palette_cycle_anim；src src/spell/spellsel.c:526 fd2_play_spell_palette_flash_with_sfx | 修改 | 原本只寫 `anim.md` |

## L22-22 1:566c059365e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有我方回合與敵方回合的音樂兩張表，由 `battle`、`life` 引用 | src src/table/audtab.c:19 data_fd2_audio_per_chapter_player_turn_bgm_track；src src/table/audtab.c:30 data_fd2_audio_per_chapter_enemy_turn_bgm_track；ghidra 0x51E63 data_fd2_audio_per_chapter_player_turn_bgm_track；src src/battle/btl_turn.c:709 fd2_run_full_turn_cycle；src src/life/main.c:162 main | 修改 | 原本還寫「SFX bank、腳步聲節奏」；那兩段資料在 src/ 是音效函式的區域陣列初值，不在這個檔 |

## L23-23 1:94a30398f4a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是是／否選項框的圖號與商店對話的文字頁，由 `dialog`、`ui_menu` 引用 | src src/table/dlgtab.c:18 data_fd2_dialog_advance_collapse_template；src src/table/dlgtab.c:26 data_fd2_dialog_prompt_expand_template；src src/table/dlgtab.c:59 data_fd2_dialog_shop_sell_for_dialog_text_id_table；src src/dialog/dialog.c:901 fd2_dialog_yes_no_prompt_loop；src src/ui_menu/shop.c:802 fd2_run_give_item_menu | 修改 | 原寫「對話框模板」，改成寫明是哪一種 |
| 代表是 0x5265F 的「帶不下」文字頁表 | src src/table/dlgtab.c:41 data_fd2_dialog_shop_inventory_full_dialog_text_id_table；ghidra 0x5265F data_fd2_dialog_shop_inventory_full_dialog_text_id_table；ghidra 0x2F0C5-0x2F0F4 fd2_run_buy_item_menu | 修改 | 原本的代表是 0x526FA 的表；那 48 bytes 是購買函式四個區域陣列的初值，src/ 已沒有這個全域 |

## L24-24 1:107b715b9bd8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是記憶體不足與找不到檔案的訊息、資源檔名、數字格式字串 | src src/table/strtab.c:12 data_fd2_string_save_load_oom_msg_load_pbuf；src src/table/strtab.c:50 data_fd2_string_field_map_fdicon_not_found_err；src src/table/strtab.c:117 data_fd2_string_ui_render_decimal_format_template；ghidra 0x51A43 data_fd2_string_resource_filename_fdtxt_dat | 保留 |  |
| 引用它的 9 個資料夾 | src src/anim/anicine.c:444 fd2_play_full_combat_cinematic；src src/audio/audio.c:60 fd2_set_bgm_track_with_fade；src src/dialog/dialog.c:192 fd2_display_dialog_scene；src src/field/chtrans.c:391 fd2_chapter_transition_menu；src src/gfx/rndstat.c:557 fd2_render_decimal_number_to_buffer；src src/life/main.c:111 main；src src/rsrc/rsrc.c:357 fd2_load_chapter_battle_data；src src/spell/spellcin.c:1345 fd2_execute_summon_spell_cast；src src/ui_menu/chintro.c:137 fd2_run_town_shop_menu | 修改 | 原本只列出四份文件 |

## L25-25 1:d05fb52d7c72

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是復活費用、第二種轉職所需的道具、城鎮設施選單的選項位置 | src src/table/uitab.c:40 data_fd2_ui_per_job_revive_cost_table；src src/table/uitab.c:59 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/table/uitab.c:72 data_fd2_ui_town_menu_option_x_offset_table_a | 修改 | 原寫「選單模板」「intro 對話角落偏移」；選單模板在 src/ 是各選單函式的區域陣列初值，偏移表是城鎮設施選單的四個選項 |
| 代表是 0x5266B 的復活費用表；引用它的資料夾 | ghidra 0x5266B data_fd2_ui_per_job_revive_cost_table；ghidra 0x16F65-0x16F81 fd2_field_command_menu_loop；src src/anim/aniui.c:360 fd2_animate_town_menu_options_spread；src src/gfx/rndmenu.c:804 fd2_render_revive_members_grid；src src/input/input.c:347 fd2_wait_input_with_town_menu_blink；src src/ui_menu/promote.c:931 fd2_run_revive_menu_main | 修改 | 原本的代表是 0x51E9F；那 16 bytes 是戰場指令選單函式的區域陣列初值，src/ 已沒有這個全域 |

## L26-26 1:553a35728fe5

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有程式使用的表，只有 `table` 的存取函式引用 | src src/table/orphan.c:19 data_fd2_ui_password_answer_table；ghidra 0x60181 data_fd2_ui_password_answer_table；src src/table/table.c:744 fd2_get_password_answer_entry；run 0x60181 的交叉參考只有 0x4DB92 | 修改 | 表的名稱改正：原為看不出用途的 packed3 表，它是密碼輸入畫面的答案表 |

## L28-29 2:2655297e5c0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 經存取函式取用的表都在 `.object3` 的 0x60181～0x634D1；其餘在 `.object2`，調色盤 0x60003 與堆疊 0x60079 例外 | ghidra 0x60181 data_fd2_ui_password_answer_table；ghidra 0x634D1；ghidra 0x60003 data_fd2_animation_palette_cycle_rgb_table；ghidra 0x60079 data_fd2_battle_pathfind_step_stack；run 列出 src/table/ 每個定義在 Ghidra 的位址，除上述兩項外都是 0x5xxxx | 修改 | 原寫核心表到 0x627D8、其他在 0x519xx～0x526xx；過場腳本到 0x634D1，字串從 0x50004 起、浮動傷害佇列在 0x53C6C，範圍都不對 |

## L31-37 6:ab896eac6b10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 20 章以後的站位在 chend2.c，閃爍位移表在 blitspr.c | src src/field/chend2.c:37 data_fd2_chapter_ch20_end_scene1_char_pos_x_table；src src/field/chend2.c:1128 data_fd2_chapter_ch30_end_scene_char_pos_x_table；src src/gfx/blitspr.c:85 data_fd2_graphics_shimmer_offset_table_16b | 修改 | 原文沒有寫，補上找不到表時該看哪裡 |
| 只當區域陣列初值的資料寫在函式裡，src/table/ 只留註解 | src src/table/btltab.c:220-223；src src/table/uitab.c:11-27；src src/table/dlgtab.c:50-51 | 修改 | 原文沒有寫，補上 |
| 0x51F96 是 `fd2_calc_magic_damage` 的 `job_damage_tenths` 的初值，整張複製後只讀副本 | ghidra 0x1C76E-0x1C77A, 0x1C7AB fd2_calc_magic_damage；ghidra 0x51F96 data_fd2_battle_job_magic_resist_table；src src/battle/battle.c:323-338 fd2_calc_magic_damage | 修改 | 原寫由各呼叫點直接以索引讀這張表；實際只有這個函式用到，而且讀的是堆疊上的副本 |
| 表的內容見 `job_magic_resist.md` | repo assets/tables/job_magic_resist.md | 改成連結 | 數值不在本檔重複 |

## L41-42 2:703e257ce048

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 13 個函式各接受一個索引、沒有副作用、不檢查範圍 | ghidra 0x4DB84-0x4DB9B fd2_get_password_answer_entry；ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry；ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry；ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；ghidra 0x4E4E8-0x4E4FE fd2_get_char_base_entry；ghidra 0x4E4FF-0x4E515 fd2_get_enemy_data_entry；ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry；ghidra 0x4E52D-0x4E53D fd2_get_attack_anim_pattern_for_weapon；ghidra 0x4E53E-0x4E554 fd2_get_job_allowed_items_table_entry；ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job；ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script | 修改 | 補上「不檢查範圍」；13 個函式的指令都讀過，沒有比較也沒有寫入記憶體 |
| 在原版是手寫組語函式 | data FD2.EXE+0x4E984-0x4E985；data FD2.EXE+0x4F28D-0x4F292；run 逐一讀 13 個函式開頭在 FD2.EXE 的 byte，都是 55 8B EC，沒有堆疊探測 | 修改 | 原文沒有寫，補上 |
| 每張表只有自己的存取函式直接引用 | run 以 Ghidra 腳本列出程式碼對 0x60181～0x634D1 的全部引用，每張表都只有一筆，來自它的存取函式，其餘的引用都落在 0x627A3～0x627D7 的繪圖與亂數變數 | 修改 | 原寫有些表沒有專屬函式、由各處直接讀；那些表（魔法傷害、暴擊率、地形修正）不在這一組，已移到前一節 |

## L46-47 2:76b5abda69b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄名：函式、表、筆數與每筆大小、索引、說明 | repo src/include/table.h | 保留 |  |

## L48-48 1:cdcde9e56cff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x615FE，36 × 2 bytes | src src/table/btltab3.c:326 data_fd2_battle_class_promotion_data_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table | 保留 |  |
| 索引是轉職後的 `form_id`，函式會減 0x20 | ghidra 0x4E490-0x4E49E fd2_get_class_promotion_data_entry；ghidra 0x31565-0x3157A fd2_run_class_promotion_menu_main；ghidra 0x316FB-0x31700 fd2_execute_class_promotion_with_dialog | 修改 | 原寫「class_id − 0x20」；傳入的值會寫進 `runtime_char` +0x07 的 `form_id`，不是職業編號 |

## L49-49 1:7e112d5598d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x626B3，20 × 12 bytes，索引是成長表的 `spell_learning_idx` | src src/table/btltab3.c:759 data_fd2_battle_spell_learning_table；ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；ghidra 0x1E4D5-0x1E4E5 fd2_process_xp_and_level_up_for_char | 修改 | 原寫「來自 growth +0x0A」，改用欄位名並寫出範圍 |

## L50-50 1:53b5fac5ceb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x6238D，26 × 31 bytes | src src/table/chtab3.c:52 data_fd2_chapter_town_metadata_table；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 保留 |  |
| 傳入從 0 起算的 `chapter_id`，函式會減 1，對應第 2～27 章 | ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x2CD16-0x2CD1C fd2_chapter_transition_menu | 修改 | 原寫索引是「1-based 章號」減 1；`chapter_id` 從 0 起算，減 1 是因為第 1 章沒有對應的筆 |

## L51-51 1:e6e3aeed7b85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x620A1，68 × 11 bytes，索引是 `form_id` | src src/table/btltab3.c:681 data_fd2_battle_character_growth_table；ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x4E4D1 fd2_get_char_growth_entry；repo program_info/known_bugs.md | 修改 | 補上函式不檢查範圍，敵人升級時讀到表外 |

## L52-52 1:0c224fb7179c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x61DA1，32 × 24 bytes，索引是 `char_id` | src src/table/btltab3.c:638 data_fd2_battle_character_base_table；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；ghidra 0x10E28-0x10E2C fd2_init_runtime_char_for_battle | 保留 |  |

## L53-53 1:b56a7e3acb3d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x61AF9，68 × 10 bytes，索引由呼叫者先減 0x44 | src src/table/btltab3.c:559 data_fd2_battle_enemy_data_table；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x10DA4-0x10DAC fd2_init_runtime_char_for_battle；ghidra 0x1C8B0-0x1C8B4 fd2_apply_damage_and_award_xp | 修改 | 原寫「class/portrait id」，那是單位編號；並寫明由呼叫者減 |

## L54-54 1:3c7c16f88109

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x619FD，36 × 7 bytes，索引是 `spell_id` | src src/table/btltab3.c:511 data_fd2_battle_spell_effect_table；ghidra 0x619FD-0x61AF8 data_fd2_battle_spell_effect_table；ghidra 0x4E516-0x4E52C fd2_get_spell_effect_entry | 保留 |  |

## L55-55 1:be9a9996448a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x6188A，29 × 7 bytes，索引是 `job_id` 0x00～0x1C | src src/table/btltab3.c:419 data_fd2_battle_job_allowed_items_table；ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；ghidra 0x1C1E2-0x1C1E8 fd2_check_job_can_equip_item | 修改 | 原寫只能定址到 0x1A；函式不檢查範圍，29 筆都是有效的職業 |

## L56-56 1:cd228b8c6913

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x61646，29 × 20 bytes，索引是 `job_id` 0x00～0x1C | src src/table/btltab3.c:381 data_fd2_battle_movement_cost_table；ghidra 0x61646-0x61889 data_fd2_battle_movement_cost_table；ghidra 0x4E555-0x4E56B fd2_get_movement_cost_table_for_job | 修改 | 原寫只能定址到 0x1A |
| 有些情形會用別的職業的列 | ghidra 0x18902-0x18908 fd2_player_action_menu_loop；ghidra 0x116C4-0x116DC fd2_wait_for_action_target_input；ghidra 0x14852-0x14854 fd2_compute_aoe_targets | 修改 | 原寫「移動類別（0x13 飛行、0x10 特殊單位）」；那兩個值是龍騎士與鬥士的職業編號，細節在 `movement_cost.md` |

## L57-57 1:34fafb63dfac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x602AD，215 × 23 bytes，索引是 `item_id` | src src/table/btltab3.c:89 data_fd2_battle_item_effect_table；ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table；ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 保留 |  |

## L59-59 1:9dd84f8358b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式回傳 `uint8 *`，其餘回傳 struct 的 `const` 指標 | repo src/include/table.h:445-472 | 修改 | 原寫只有五個函式回傳 struct 指標；城鎮資料與轉職表的函式也是 |

## L61-72 11:ff21a9ba6d43

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具表的存取函式有 22 個呼叫者，依用途列出 | ghidra 0x18DF8 fd2_player_inline_action_menu_dispatch；ghidra 0x1873D fd2_render_inventory_item_grid；ghidra 0x1B7BE fd2_recalculate_combat_stats；ghidra 0x1BB64 fd2_inventory_grid_input_step；ghidra 0x1BD03 fd2_item_command_menu_dispatch；ghidra 0x1C1F6 fd2_check_job_can_equip_item；ghidra 0x142AA fd2_ai_score_physical_attack；ghidra 0x15091 fd2_execute_ai_item_use；ghidra 0x15723 fd2_ai_score_item_use；ghidra 0x15897 fd2_score_item_candidate；ghidra 0x1DF3F fd2_check_can_default_attack_target；ghidra 0x1E8A5 fd2_animate_combat_hit_with_hp_drain；ghidra 0x1E9BD fd2_animate_attack_hit_sequence；ghidra 0x1ED6A fd2_execute_attack_damage_calculation；ghidra 0x1F16E fd2_check_can_counter_attack；ghidra 0x20CAD fd2_apply_use_effect_dispatch；ghidra 0x2A042 fd2_calculate_combat_hit_outcome；ghidra 0x2F220 fd2_run_buy_item_menu；ghidra 0x2DF1B fd2_render_shop_item_grid；ghidra 0x2EFCC fd2_compute_equipped_stats_with_item_preview；ghidra 0x2F7B6 fd2_run_sell_item_menu；ghidra 0x114B7 fd2_recompute_runtime_char_total_stats | 修改 | 原本只舉八個當例子，改成完整清單 |

## L76-76 1:592e8ffcbec6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每格是 4 bytes 的指標，指向長度不固定的腳本，函式回傳腳本的位址 | ghidra 0x4E533-0x4E536 fd2_get_attack_anim_pattern_for_weapon；ghidra 0x4E7FE-0x4E801 fd2_get_cutscene_event_script；src src/table/btltab3.c:459-477 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b | 保留 |  |

## L78-79 2:31c2bf5b5fbe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄名：函式、指標表、格數、索引、呼叫者 | repo src/include/table.h | 保留 |  |

## L80-80 1:91444709c7a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x61955，21 格，索引是武器的道具類型，只有一個呼叫者 | src src/table/btltab3.c:482 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；ghidra 0x61955-0x619A8 data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21；ghidra 0x1E9BD-0x1E9C9 fd2_animate_attack_hit_sequence | 修改 | 原寫 `weapon_type`；實際是武器在道具表的類型欄，補上呼叫者 |

## L81-81 1:3f545bfa6e76

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x627D8，106 格，索引是 `event_id`，只有一個呼叫者 | src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106；ghidra 0x627D8-0x6297F data_fd2_chapter_cutscene_event_script_ptr_table_106；ghidra 0x1367B-0x1367F fd2_cutscene_event_trigger | 修改 | 補上呼叫者 |

## L83-85 3:b2ee96cd586a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻擊動畫腳本共 6 段、連續放在 0x619A9，好幾種武器共用；先是步數，每步是圖號與音效編號，0xFF 不播 | ghidra 0x619A9 data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b；src src/table/btltab3.c:459-504；src src/anim/anicombt.c:970-990 fd2_animate_attack_hit_sequence | 修改 | 原文沒有寫，知識庫其他地方也沒有，補上 |
| 過場腳本從 0x62980 連續放到 0x634D1 | ghidra 0x62980-0x634D1；src src/table/chtab3.c:101 cutscene_event_script_data | 修改 | 原文沒有寫，補上 |

## L89-90 2:4f85f5d02397

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳 0x60181～0x602AC 的第 `idx` 筆，每筆 3 bytes，共 100 筆 | ghidra 0x4DB84-0x4DB9B fd2_get_password_answer_entry；src src/table/orphan.c:19 data_fd2_ui_password_answer_table；src src/table/table.c:742-745 fd2_get_password_answer_entry | 修改 | 函式與表的名稱改正：原為看不出用途的 packed3 表 |
| 沒有任何程式呼叫這個函式，這張表也只有它引用 | run 以 Ghidra 查對 0x4DB84 的引用是 0 筆，並在全部記憶體區塊搜尋 84 DB 04 00，找到 0 處；run 0x60181 的交叉參考只有 0x4DB92 | 修改 | 原寫「可能經章節腳本的間接呼叫觸及」；搜尋不到它的位址，這個可能不成立 |
| 推論屬於沒有使用的密碼輸入畫面，見 C001a | repo cut_content/code.md；src src/table/orphan.c:12-18；data FD2.EXE+0x53F81-0x540AC；infer 值域與筆數和密碼畫面吻合，沒有呼叫者可以證實 | 改成連結 | 改正：原寫用途不明、每個 byte 不超過 0x3F，後來又把關係寫成事實；標明是推論，說明的正本在條目 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭的「驗證對象」清單 | repo program_info/table.md | 刪除 | 主要檔案、存取函式與核心表都已列在正文的表格，不重複 |
| 轉職表兩個欄位的意義 | ghidra 0x31571-0x3175E；repo assets/tables/class_promotion.md | 刪除 | 原在「幾張表的語意重點」；正本 `class_promotion.md` 已有，表格中有連結 |
| 敵人表的 MV、EX 與每等級係數 | ghidra 0x10DB4-0x10E20 fd2_init_runtime_char_for_battle；repo assets/tables/enemy_data.md | 刪除 | 同上，正本是 `enemy_data.md`；MV、EX 是舊欄名 |
| 成長表 byte[0]、byte[1] 與學法索引 | ghidra 0x1E4D5-0x1E4DE fd2_process_xp_and_level_up_for_char；repo assets/tables/character_growth.md | 刪除 | 同上，正本是 `character_growth.md`；現在的欄名是 `min`、`max` |
| 城鎮資料的 `bCategory` 與有沒有城鎮的旗標 | src src/include/table.h:353-360；repo assets/tables/chapter_town_metadata.md；repo assets/tables/chapter_no_town_flag.md | 刪除 | 同上，兩份正本都有；欄名現在是 `category`，旗標表也不是「劇情章／戰鬥章」的分派 |
| 移動力消耗表的列交給搜尋函式使用 | repo assets/tables/movement_cost.md | 刪除 | 同上，正本是 `movement_cost.md` |
| 移動力消耗表的呼叫者舉例 | repo assets/tables/movement_cost.md；ghidra 0x15699-0x156A0 fd2_ai_score_item_use | 刪除 | 原在「消費鏈範例」，並說全部交給範圍搜尋；正本有完整的八個呼叫者，其中一個取得後沒有使用、傳送目的地的檢查只看一格 |
| 函式把位址計算集中成單一入口的說明 | ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry | 刪除 | 原在「核心玩法資料表與 accessor」；算式從函式本身就看得出來 |

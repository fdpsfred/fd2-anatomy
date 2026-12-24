# 第 3 階段過目清單

給使用者過目：第一部分是「只做靜態 review」的函式，第二部分是附理由的例外紀錄。

## 一、只做靜態 review 的函式

「靜態 review」是逐段對照原版組合語言與 `src/`，沒有靠執行來比對。清單上共 232 個函式，分三種：

| 種類 | 函式數 | 意思 |
| --- | --- | --- |
| 從來沒有案例進入 | 122 | 143 個完整遊玩案例都沒執行過它 |
| 只有部分路徑沒走到 | 94 | 案例執行過它，結果與原版一致；仍有分支沒走到 |
| 原版沒有呼叫者 | 16 | 原版遊戲本身就到不了，玩家遇不到 |

前兩種在清單檔中的理由都是「案例集沒有走到」。

### 從來沒有案例進入

| 分組 | 函式數 | 為什麼沒走到 | 例子 |
| --- | --- | --- | --- |
| 各章過關後的結束流程 | 30 | 30 章全部。案例沒有真的打贏任何一章 | `fd2_chapter_30_end` |
| 章節中的特定事件 | 42 | 頭目被擊敗、踩到特定格子、特定回合的增援與對話 | `fd2_chapter_event_handler_53__ch30_final_boss_defeat` |
| 攻擊法術與特殊法術 | 23 | 案例中沒有任何一方放出這些法術 | `fd2_apply_attack_spell_damage` |
| 片頭動畫的區塊解碼 | 7 | 4 個在遊戲的動畫檔中沒有任何畫格用到；另外 3 個用得到，已用真實動畫檔與原版比對過指令數 | `fd2_ani_decoder_chunk_palette_load_rle` |
| 結局、過場與片頭畫面 | 7 | 要通關或看完片頭才會播放 | `fd2_play_game_ending_cinematic` |
| 其他 | 13 | 商店捲動、戰場總覽、讀取存檔欄位、章末存回隊員等操作 | `fd2_open_tactical_overview_zoom` |

其中 12 個雖然沒有案例進入，但另外單獨執行並與原版比對過（附錄「其他證據」欄）。

### 只有部分路徑沒走到

這 94 個函式合計 4423 個程式區塊，案例執行了 3705 個（83%）。其中 46 個只差一兩個區塊。涵蓋不到六成的有 10 個：

| 函式 | 執行過／全部區塊 |
| --- | --- |
| `fd2_apply_use_effect_dispatch` | 51／89 |
| `fd2_execute_ai_item_use` | 19／52 |
| `fd2_field_menu_status_save_load_quit_dispatch` | 41／90 |
| `fd2_game_options_menu_loop` | 9／22 |
| `fd2_handle_tile_event_interaction` | 4／81 |
| `fd2_play_sfx_sample_from_bank` | 3／12 |
| `fd2_play_sfx_with_handle` | 3／12 |
| `fd2_process_battle_drop_entries` | 18／57 |
| `fd2_set_bgm_track_with_fade` | 7／26 |
| `fd2_wait_input_with_chapter_dialog_blink` | 19／32 |

### 原版沒有呼叫者

除錯殘留、沒用到的繪圖與法術變體，以及事件表末尾五個空函式。照原版保留，例如 `fd2_debug_print_ans_and_length`。

## 二、附理由的例外紀錄

比對時刻意容許的差異。每一項都附原版位址的依據，都不影響遊戲結果。

| 類別 | 筆數 | 容許什麼 | 為什麼可以 | 紀錄 |
| --- | --- | --- | --- | --- |
| 剛開機的標題畫面 | 1 | 隊伍名單與事件旗標兩塊記憶體的內容不同 | 還沒寫入過，是記憶體殘值；讀檔或開新遊戲時會先寫好才使用 | `boot-title-heap-residue.md` |
| 新遊戲的隊員紀錄 | 1 | 每名隊員前 5 個 byte（座標與圖像狀態）不同 | 原版建立隊員時就沒寫這 5 個 byte，進戰場時會另外設定 | `new-game-roster-position-bytes.md` |
| 戰敗後的標題畫面 | 1 | 單位資料區塊的內容不同 | 標題畫面重新配置了這塊卻不使用；讀檔時會重新配置 | `title-attract-runtime-char.md` |
| 城鎮與出戰編成 | 1 | 地圖事件旗標不同 | 城鎮不讀它，進戰場時會先清空 | `town-consumed-flags.md` |
| 尋路用的暫存表 | 1 | 執行後表中殘留的內容不同 | 只在同一次尋路中使用，之後沒有人讀；尋路結果照常比對 | `pathfind-step-stack-scratch.md` |
| 函式結尾的跳躍 | 20 | 每次呼叫差一條跳躍指令 | 原版的編譯器讓不同函式共用結尾；重建版的檔案分法不同，各有自己的結尾 | `tests/timing/shared_epilogue.tsv` |
| 暫存器搬移 | 3 | 原版多一條搬移指令 | 計算結果相同；試過多種寫法都無法讓編譯器產生同樣的指令 | `tests/timing/register_move.tsv` |
| 手寫組語的排列 | 2 | 多一條走不到的返回，以及一段相同結尾被合併 | 實際執行的指令與原版相同，只有合併處多一條跳躍 | `tests/asm_align/flow_exceptions.tsv` |

前五項的紀錄在 `rebuild_info/records/exceptions/`。

## 附錄：完整清單

「區塊」是案例執行過的區塊數／全部區塊數。「其他證據」：第 2 層是大量輸入的模擬比對，計數是逐次呼叫的指令數比對，輸入輸出是輸入輸出比對，golden 是重建版自己的回歸場景。

### 各章過關後的結束流程（30）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_chapter_01_end` | 0 | 0／4 | — |
| `fd2_chapter_02_end` | 0 | 0／29 | — |
| `fd2_chapter_03_end` | 0 | 0／11 | — |
| `fd2_chapter_04_end` | 0 | 0／5 | — |
| `fd2_chapter_05_end` | 0 | 0／6 | — |
| `fd2_chapter_06_end` | 0 | 0／10 | — |
| `fd2_chapter_07_end` | 0 | 0／12 | — |
| `fd2_chapter_08_end` | 0 | 0／12 | — |
| `fd2_chapter_09_end` | 0 | 0／9 | — |
| `fd2_chapter_10_end` | 0 | 0／16 | — |
| `fd2_chapter_11_end` | 0 | 0／5 | — |
| `fd2_chapter_12_end` | 0 | 0／8 | — |
| `fd2_chapter_13_end` | 0 | 0／6 | — |
| `fd2_chapter_14_end` | 0 | 0／9 | — |
| `fd2_chapter_15_end` | 0 | 0／7 | — |
| `fd2_chapter_16_end` | 0 | 0／22 | — |
| `fd2_chapter_17_end` | 0 | 0／20 | — |
| `fd2_chapter_18_end` | 0 | 0／13 | — |
| `fd2_chapter_19_end` | 0 | 0／5 | — |
| `fd2_chapter_20_end` | 0 | 0／29 | — |
| `fd2_chapter_21_end` | 0 | 0／37 | — |
| `fd2_chapter_22_end` | 0 | 0／16 | — |
| `fd2_chapter_23_end` | 0 | 0／54 | — |
| `fd2_chapter_24_end` | 0 | 0／25 | 計數 |
| `fd2_chapter_25_end` | 0 | 0／10 | — |
| `fd2_chapter_26_end` | 0 | 0／18 | — |
| `fd2_chapter_27_end` | 0 | 0／45 | — |
| `fd2_chapter_28_end` | 0 | 0／5 | — |
| `fd2_chapter_29_end` | 0 | 0／48 | — |
| `fd2_chapter_30_end` | 0 | 0／28 | — |

### 章節中的特定事件（42）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_chapter_event_handler_03__ch1_dialog_with_state` | 0 | 0／10 | — |
| `fd2_chapter_event_handler_04__ch1_hawat_berserk` | 0 | 0／3 | — |
| `fd2_chapter_event_handler_07__ch13_dialog_with_state` | 0 | 0／8 | — |
| `fd2_chapter_event_handler_0a__ch14_first_time` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_0c__ch4_orc_flee` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_13__ch5_boss_defeat` | 0 | 0／13 | — |
| `fd2_chapter_event_handler_17__ch6_captain_defeat` | 0 | 0／13 | — |
| `fd2_chapter_event_handler_18__ch7_captain_defeat` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_1d__ch8_captain_defeat` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_1e__ch9_laiting_defeat` | 0 | 0／8 | — |
| `fd2_chapter_event_handler_1f__ch9_reinforcement` | 0 | 0／12 | — |
| `fd2_chapter_event_handler_22__ch10_boss_defeat` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_25__ch12_orc_leader_defeat` | 0 | 0／12 | — |
| `fd2_chapter_event_handler_27__ch15_eye_gem_drop` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_29__ch17_eye_gem_drop` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_2a__ch18_dialog` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_33__ch22_teleport_staff_drop` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_35__ch23_mech_boss_defeat` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_37__ch25_first_time` | 0 | 0／14 | — |
| `fd2_chapter_event_handler_3a__ch26_pickup` | 0 | 0／21 | — |
| `fd2_chapter_event_handler_3c__ch26_ai_ctrl` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_3d__ch26_ward_recruit` | 0 | 0／27 | — |
| `fd2_chapter_event_handler_3e__ch27_dyn_turn_event` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_3f__ch27_portrait_cutscene` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_40__ch27_mech_defeat_seq` | 0 | 0／12 | — |
| `fd2_chapter_event_handler_41__ch28_dyn_turn_event` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_42__ch28_dialog_only` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_43__ch28_arm_turn_event` | 0 | 0／2 | — |
| `fd2_chapter_event_handler_44__ch28_dialog_with_state` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_45__ch28_dyn_turn_event` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_46__ch28_dialog_with_state` | 0 | 0／9 | — |
| `fd2_chapter_event_handler_47__ch28_mech_defeat_seq` | 0 | 0／6 | — |
| `fd2_chapter_event_handler_48__ch29_portrait_cutscene` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_49__ch29_dragon_down_1` | 0 | 0／3 | — |
| `fd2_chapter_event_handler_4a__ch29_dyn_turn_event` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_4c__ch29_major_cinematic` | 0 | 0／16 | — |
| `fd2_chapter_event_handler_4d__ch29_dragon_down_2` | 0 | 0／2 | — |
| `fd2_chapter_event_handler_4e__ch29_dragon_down_3` | 0 | 0／2 | — |
| `fd2_chapter_event_handler_4f__ch29_dyn_turn_event` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_50__ch30_ai_ctrl` | 0 | 0／4 | — |
| `fd2_chapter_event_handler_53__ch30_final_boss_defeat` | 0 | 0／5 | — |
| `fd2_chapter_event_handler_54__ch27_ai_ctrl` | 0 | 0／4 | — |

### 攻擊法術與特殊法術（23）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_animate_spell_full_screen_flash` | 0 | 0／14 | — |
| `fd2_animate_spell_overlay_blink` | 0 | 0／25 | 計數 |
| `fd2_apply_attack_spell_damage` | 0 | 0／15 | — |
| `fd2_cast_spell_0a_basic` | 0 | 0／3 | — |
| `fd2_cast_spell_17_teleport` | 0 | 0／10 | — |
| `fd2_cast_spell_1b_dispatch` | 0 | 0／4 | — |
| `fd2_composite_chars_with_spell_effect_overlay` | 0 | 0／24 | — |
| `fd2_execute_offensive_full_screen_flash_spell` | 0 | 0／16 | — |
| `fd2_execute_offensive_single_target_spell_id_9` | 0 | 0／12 | — |
| `fd2_execute_offensive_targeted_spell` | 0 | 0／16 | — |
| `fd2_execute_reactivate_spell_id_25` | 0 | 0／18 | 第 2 層 |
| `fd2_execute_special_attack_skill` | 0 | 0／104 | 第 2 層 |
| `fd2_grant_spell_to_char` | 0 | 0／2 | — |
| `fd2_spell_handler_id_0_via_targeted_blink` | 0 | 0／3 | — |
| `fd2_spell_handler_id_1_via_targeted_blink` | 0 | 0／4 | — |
| `fd2_spell_handler_id_2_via_targeted_blink` | 0 | 0／4 | — |
| `fd2_spell_handler_id_3_via_targeted_blink` | 0 | 0／4 | — |
| `fd2_spell_handler_id_4_via_full_screen_flash` | 0 | 0／3 | — |
| `fd2_spell_handler_id_5_via_full_screen_flash` | 0 | 0／4 | — |
| `fd2_spell_handler_id_6_via_full_screen_flash` | 0 | 0／4 | — |
| `fd2_spell_handler_id_7_via_full_screen_flash` | 0 | 0／4 | — |
| `fd2_spell_handler_id_8_via_targeted_blink` | 0 | 0／4 | — |
| `fd2_tick_summon_spell_main_animation_state` | 0 | 0／40 | 計數 |

### 片頭動畫的區塊解碼（7）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_ani_decoder_chunk_palette_fill_byte` | 0 | 0／1 | — |
| `fd2_ani_decoder_chunk_palette_load_rle` | 0 | 0／6 | — |
| `fd2_ani_decoder_chunk_palette_load_run_pairs` | 0 | 0／3 | — |
| `fd2_ani_decoder_chunk_pixels_copy_literal` | 0 | 0／1 | — |
| `fd2_ani_decoder_chunk_sparse_copy_literal` | 0 | 0／3 | 計數 |
| `fd2_ani_decoder_chunk_sparse_set_byte` | 0 | 0／3 | 計數 |
| `fd2_ani_decoder_chunk_sparse_set_run_byte` | 0 | 0／3 | 計數 |

### 結局、過場與片頭畫面（7）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_display_cinematic_image_with_fade` | 0 | 0／14 | — |
| `fd2_load_and_fade_in_cinematic_image` | 0 | 0／8 | 計數 |
| `fd2_palette_overbright_settle_step_loop` | 0 | 0／7 | — |
| `fd2_play_chapter_21_hidden_stage_unlock_cinematic` | 0 | 0／32 | — |
| `fd2_play_final_chapter_30_ending` | 0 | 0／92 | — |
| `fd2_play_game_ending_cinematic` | 0 | 0／121 | — |
| `fd2_show_portrait_dialog_with_input` | 0 | 0／10 | — |

### 其他（13）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_animate_scroll_down_in_shop_dialog` | 0 | 0／22 | — |
| `fd2_animate_scroll_up_in_shop_dialog` | 0 | 0／22 | — |
| `fd2_fill_screen_rect_with_byte` | 0 | 0／6 | — |
| `fd2_find_template_char_by_id` | 0 | 0／7 | — |
| `fd2_give_item_to_first_player_char` | 0 | 0／8 | — |
| `fd2_kill_runtime_chars_from_index_to_end` | 0 | 0／6 | — |
| `fd2_load_state_from_selected_slot` | 0 | 0／38 | — |
| `fd2_open_tactical_overview_zoom` | 0 | 0／45 | 計數 |
| `fd2_play_figani_char_intro_animation` | 0 | 0／44 | 計數 |
| `fd2_restore_all_chars_full_hp_mp` | 0 | 0／5 | — |
| `fd2_save_runtime_char_to_template` | 0 | 0／18 | — |
| `fd2_setup_chars_and_camera_for_intro` | 0 | 0／15 | — |
| `fd2_tile_blit_24x24_with_tint_offset` | 0 | 0／18 | 計數、輸入輸出 |

### 只有部分路徑沒走到（94）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_ai_advance_to_nearest_team_target` | 22 | 22／23 | — |
| `fd2_ai_seek_optimal_position` | 49 | 21／22 | — |
| `fd2_ai_walk_to_target_tile` | 57 | 57／58 | — |
| `fd2_animate_spell_impact_per_target` | 53 | 41／52 | 計數 |
| `fd2_animate_warp_teleport_char` | 2 | 22／23 | — |
| `fd2_apply_use_effect_dispatch` | 33 | 51／89 | — |
| `fd2_attack_action_dispatch` | 61 | 33／34 | — |
| `fd2_blit_scaled_tile_map_view` | 3 | 20／22 | — |
| `fd2_build_promotion_candidates_with_targets` | 23 | 15／16 | — |
| `fd2_calculate_combat_hit_outcome` | 39 | 42／43 | 第 2 層、golden |
| `fd2_cast_earthquake_spell_with_screen_shake` | 3 | 54／56 | — |
| `fd2_cast_status_cure_spell` | 10 | 15／18 | — |
| `fd2_chapter_02_post_action` | 3 | 6／9 | — |
| `fd2_chapter_event_handler_52__ch30_major_cinematic` | 1 | 12／14 | — |
| `fd2_chapter_transition_menu` | 52 | 73／95 | — |
| `fd2_chapter_transition_with_intro` | 46 | 47／49 | — |
| `fd2_check_party_has_char_id` | 5 | 6／7 | — |
| `fd2_composite_battle_tile_map` | 120 | 54／55 | 計數、golden |
| `fd2_compute_aoe_targets` | 90 | 43／44 | golden |
| `fd2_dialog_yes_no_prompt_loop` | 137 | 77／79 | 計數 |
| `fd2_display_dialog_scene` | 143 | 101／104 | 計數、golden |
| `fd2_enemy_turn_action_dispatcher` | 63 | 84／98 | — |
| `fd2_execute_ai_item_use` | 11 | 19／52 | — |
| `fd2_execute_ai_offensive_spell` | 28 | 28／29 | — |
| `fd2_execute_attack_damage_calculation` | 3 | 45／55 | 第 2 層 |
| `fd2_execute_combat_hit_cinematic` | 39 | 127／134 | 第 2 層、golden |
| `fd2_execute_summon_spell_cast` | 1 | 83／112 | — |
| `fd2_field_command_menu_loop` | 90 | 41／61 | golden |
| `fd2_field_menu_status_save_load_quit_dispatch` | 57 | 41／90 | — |
| `fd2_find_equipped_item_by_kind` | 89 | 10／11 | golden |
| `fd2_game_main_loop` | 120 | 72／83 | golden |
| `fd2_game_options_menu_loop` | 28 | 9／22 | — |
| `fd2_handle_tile_event_interaction` | 60 | 4／81 | — |
| `fd2_item_command_menu_dispatch` | 60 | 72／82 | — |
| `fd2_load_chapter_background_layers` | 120 | 38／42 | golden |
| `fd2_load_chapter_battle_data` | 31 | 35／43 | golden |
| `fd2_load_chapter_portraits_and_dump_tmp` | 56 | 16／20 | golden |
| `fd2_load_dat_resource` | 143 | 16／21 | golden |
| `fd2_load_save_and_init_engine` | 90 | 72／89 | 計數、golden |
| `fd2_main_menu_dispatcher` | 143 | 45／48 | golden |
| `fd2_paint_char_sprite_at_world_with_mode` | 27 | 23／25 | 計數 |
| `fd2_paint_cursor_overlay_pattern` | 120 | 54／55 | 計數、golden |
| `fd2_party_roster_class_select_loop` | 23 | 28／33 | — |
| `fd2_play_figani_animation_loop` | 23 | 55／59 | — |
| `fd2_play_full_combat_cinematic` | 39 | 107／113 | golden |
| `fd2_play_sfx_sample_from_bank` | 143 | 3／12 | golden |
| `fd2_play_sfx_with_handle` | 143 | 3／12 | golden |
| `fd2_play_spell_cast_sequence` | 23 | 175／177 | 第 2 層、計數 |
| `fd2_player_inline_action_menu_dispatch` | 60 | 69／70 | golden |
| `fd2_process_battle_drop_entries` | 71 | 18／57 | golden |
| `fd2_process_xp_and_level_up_for_char` | 86 | 35／42 | 第 2 層、golden |
| `fd2_promote_member_select_loop` | 12 | 27／32 | — |
| `fd2_render_chapter_intro_dialog_panels` | 23 | 35／40 | 計數 |
| `fd2_render_combat_hp_bar_segments` | 3 | 15／18 | 計數 |
| `fd2_render_decimal_number_to_buffer` | 143 | 16／17 | golden |
| `fd2_render_full_char_stat_panel` | 98 | 35／37 | — |
| `fd2_render_promote_candidates_grid` | 12 | 16／17 | — |
| `fd2_render_promote_members_grid` | 1 | 15／17 | — |
| `fd2_render_save_slot_grid` | 52 | 13／14 | — |
| `fd2_render_shop_item_grid` | 23 | 40／41 | — |
| `fd2_render_terrain_info_hud_panel` | 120 | 24／25 | golden |
| `fd2_require_char_id_in_active_party` | 12 | 8／13 | — |
| `fd2_rle_blit_sprite` | 143 | 48／51 | 計數、輸入輸出、golden |
| `fd2_rle_blit_with_palette_remap` | 23 | 17／18 | 計數、輸入輸出 |
| `fd2_run_buy_item_menu` | 23 | 63／66 | — |
| `fd2_run_chapter_intro_menu_main` | 23 | 59／60 | — |
| `fd2_run_chapter_intro_menu_typeB` | 23 | 40／55 | — |
| `fd2_run_class_promotion_menu_main` | 23 | 50／51 | — |
| `fd2_run_recruitment_or_branch_screen` | 15 | 108／119 | — |
| `fd2_run_revive_menu_main` | 23 | 36／40 | — |
| `fd2_save_current_state_to_slot` | 23 | 29／31 | — |
| `fd2_save_slot_selector_ui` | 52 | 38／40 | — |
| `fd2_scan_chars_along_line_with_team_filter` | 10 | 22／23 | — |
| `fd2_scan_chars_within_manhattan_range` | 59 | 18／20 | golden |
| `fd2_score_item_candidate` | 39 | 26／27 | 第 2 層 |
| `fd2_score_spell_candidate` | 43 | 54／56 | 第 2 層 |
| `fd2_set_bgm_track_with_fade` | 143 | 7／26 | golden |
| `fd2_shop_menu_input_loop` | 23 | 30／33 | — |
| `fd2_spell_selection_menu_main` | 58 | 73／75 | 計數 |
| `fd2_tick_status_effects_and_show_messages` | 63 | 36／37 | — |
| `fd2_tick_summon_anim_variant_c_5slot_radial` | 4 | 78／89 | 計數 |
| `fd2_tick_summon_spell_animation_state` | 4 | 43／49 | — |
| `fd2_tile_blit_24x24_dimmed_grayscale` | 103 | 17／18 | 計數、輸入輸出、golden |
| `fd2_tile_blit_24x24_passthrough` | 143 | 15／16 | 計數、輸入輸出、golden |
| `fd2_tile_blit_24x24_remap` | 62 | 19／20 | 計數、輸入輸出、golden |
| `fd2_tile_blit_24x24_solid_color` | 61 | 17／18 | 計數、輸入輸出 |
| `fd2_tile_blit_24x24_with_dialog_bg_fill` | 23 | 15／16 | 計數、輸入輸出 |
| `fd2_tile_blit_24x24_with_remap_table` | 7 | 17／18 | 計數、輸入輸出 |
| `fd2_title_attract_and_main_menu` | 143 | 115／145 | golden |
| `fd2_wait_for_action_target_input` | 61 | 39／61 | golden |
| `fd2_wait_for_input_dialog_with_blink` | 133 | 31／38 | golden |
| `fd2_wait_input_with_chapter_dialog_blink` | 23 | 19／32 | — |
| `fd2_wait_ticks_or_keypress_with_palette` | 27 | 9／10 | — |
| `main` | 143 | 34／54 | golden |

### 原版沒有呼叫者（16）

| 函式 | 進入的案例數 | 區塊 | 其他證據 |
| --- | --- | --- | --- |
| `fd2_blit_24x24_tile_to_battle_grid_position` | 0 | 0／3 | — |
| `fd2_blit_palette_remap_with_sprite_mask` | 0 | 0／7 | — |
| `fd2_blit_sprite_scaled_with_skip` | 0 | 0／11 | 輸入輸出 |
| `fd2_chapter_event_handler_55__unref_sentinel` | 0 | 0／2 | — |
| `fd2_chapter_event_handler_56__unref_sentinel` | 0 | 0／3 | — |
| `fd2_chapter_event_handler_57__unref_sentinel` | 0 | 0／3 | — |
| `fd2_chapter_event_handler_58__unref_sentinel` | 0 | 0／3 | — |
| `fd2_chapter_event_handler_59__unref_sentinel` | 0 | 0／3 | — |
| `fd2_debug_print_ans_and_length` | 0 | 0／6 | — |
| `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter` | 0 | 0／26 | — |
| `fd2_execute_offensive_targeted_spell_variant_b` | 0 | 0／16 | — |
| `fd2_fill_palette_blink_pattern_6byte` | 0 | 0／7 | — |
| `fd2_get_orphan_packed3_table_entry` | 0 | 0／1 | — |
| `fd2_noop_ret_pad` | 0 | 0／1 | — |
| `fd2_render_battle_scene_with_portrait_grid_layout` | 0 | 0／18 | — |
| `fd2_scatter_sprite_around_origin_with_random_offset` | 0 | 0／9 | — |

# 61：名稱與內容不符的遊戲全域與函式（第 102 張）

## 提議寫法

下列每組的舊名都與 asm 矛盾。同一個錯誤用語的函式、型別、enum 常數一起改，避免新舊用語並存。型別、值與內容都不變。

### 法術 0x00～0x09 的施法動畫

`data_fd2_battle_spell_cast_cinematic_phase_handler_table`（0x523B9）以法術編號為索引，第 0～9 項依序是火炎術、烈炎術、炎龍術、天火術、電擊術、落雷術、轟雷術、神雷術、聖光彈、咒殺術的動畫；召喚術（0x20 以上）在查表之前就轉去 `fd2_execute_summon_spell_cast`（0x2A7B3-0x2A7CE）。所以「summon」不對，改用 `SPELL_*` 的法術名。0x53F42 的計數器由火炎術與烈炎術共用。0x54095 是環的半徑（乘 cos、sin：0x26FCF、0x27021，每次增減 6：0x270F0、0x27106），命中階段放精靈編號（0x27120、0x271B7）；0x54090 是附加精靈的編號（0x2722D-0x27259）；0x540FA 在 CAST_PHASE_HIT_FRONT 使用（0x27668）。天火術的 12 項是落點的偏移，不是顏色（0x268C5-0x268E5）。

| 舊名 | 新名 |
|---|---|
| `fd2_tick_summon_spell_setup_pre_animation_8slot` | `fd2_tick_cast_anim_fire` |
| `fd2_render_summon_aura_sprite_ring` | `fd2_tick_cast_anim_blaze` |
| `fd2_tick_summon_spell_animation_state` | `fd2_tick_cast_anim_flame_dragon` |
| `fd2_tick_summon_spell_main_animation_state` | `fd2_tick_cast_anim_skyfire` |
| `fd2_tick_summon_anim_variant_a_6slot` | `fd2_tick_cast_anim_shock` |
| `fd2_tick_summon_anim_variant_b_6slot` | `fd2_tick_cast_anim_thunderbolt` |
| `fd2_tick_summon_anim_variant_c_5slot_radial` | `fd2_tick_cast_anim_thunderclap` |
| `fd2_tick_summon_anim_variant_d_3slot` | `fd2_tick_cast_anim_divine_thunder` |
| `fd2_tick_summon_anim_variant_e_16slot` | `fd2_tick_cast_anim_holy_bolt` |
| `fd2_tick_summon_spell_minor_animation_state` | `fd2_tick_cast_anim_death_curse` |
| `data_fd2_battle_summon_spell_shared_15slot_frame_counter_array` | `data_fd2_battle_cast_anim_fire_blaze_frame_counter_array` |
| `data_fd2_battle_summon_spell_anim_frame_idx` | `data_fd2_battle_cast_anim_flame_dragon_sprite_idx` |
| `data_fd2_battle_summon_spell_anim_aux_state_byte_unread` | `data_fd2_battle_cast_anim_flame_dragon_aux_state_byte_unread` |
| `data_fd2_battle_summon_spell_sprite_anim_tick_counter` | `data_fd2_battle_cast_anim_flame_dragon_hold_tick_counter` |
| `data_fd2_battle_summon_main_anim_12slot_frame_counter_array` | `data_fd2_battle_cast_anim_skyfire_frame_counter_array` |
| `data_fd2_battle_summon_main_anim_12slot_color_idx_array` | `data_fd2_battle_cast_anim_skyfire_spot_idx_array` |
| `data_fd2_battle_summon_main_anim_color_rotation_counter` | `data_fd2_battle_cast_anim_skyfire_spot_rotation_counter` |
| `data_fd2_battle_summon_main_anim_terminate_flag` | `data_fd2_battle_cast_anim_skyfire_terminate_flag` |
| `data_fd2_battle_summon_main_anim_odd_even_frame_toggle` | `data_fd2_battle_cast_anim_skyfire_odd_even_frame_toggle` |
| `data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array` | `data_fd2_battle_cast_anim_shock_frame_counter_array` |
| `data_fd2_battle_summon_anim_variant_a_6slot_x_offset_idx_array` | `data_fd2_battle_cast_anim_shock_x_offset_idx_array` |
| `data_fd2_battle_summon_anim_variant_a_6slot_sprite_base_array` | `data_fd2_battle_cast_anim_shock_sprite_base_array` |
| `data_fd2_battle_summon_anim_variant_a_x_offset_rotation_counter` | `data_fd2_battle_cast_anim_shock_x_offset_rotation_counter` |
| `data_fd2_battle_summon_anim_variant_a_terminate_flag` | `data_fd2_battle_cast_anim_shock_terminate_flag` |
| `data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array` | `data_fd2_battle_cast_anim_thunderbolt_frame_counter_array` |
| `data_fd2_battle_summon_anim_variant_b_6slot_x_offset_idx_array` | `data_fd2_battle_cast_anim_thunderbolt_x_offset_idx_array` |
| `data_fd2_battle_summon_anim_variant_b_6slot_sprite_base_array` | `data_fd2_battle_cast_anim_thunderbolt_sprite_base_array` |
| `data_fd2_battle_summon_anim_variant_b_x_offset_rotation_counter` | `data_fd2_battle_cast_anim_thunderbolt_x_offset_rotation_counter` |
| `data_fd2_battle_summon_anim_variant_b_terminate_flag` | `data_fd2_battle_cast_anim_thunderbolt_terminate_flag` |
| `data_fd2_battle_summon_anim_variant_b_x_offset_table` | `data_fd2_battle_cast_anim_thunderbolt_x_offset_table` |
| `data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array` | `data_fd2_battle_cast_anim_thunderclap_x_coord_array` |
| `data_fd2_battle_summon_anim_variant_c_5slot_y_coord_array` | `data_fd2_battle_cast_anim_thunderclap_y_coord_array` |
| `data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array` | `data_fd2_battle_cast_anim_thunderclap_frame_counter_array` |
| `data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array` | `data_fd2_battle_cast_anim_thunderclap_extra_sprite_idx_array` |
| `data_fd2_battle_summon_anim_variant_c_angle_accumulator` | `data_fd2_battle_cast_anim_thunderclap_radius_or_sprite_idx` |
| `data_fd2_battle_summon_anim_variant_c_swap_done_latch` | `data_fd2_battle_cast_anim_thunderclap_swap_done_latch` |
| `data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array` | `data_fd2_battle_cast_anim_divine_thunder_frame_counter_array` |
| `data_fd2_battle_summon_anim_variant_d_4slot_x_offset_idx_array` | `data_fd2_battle_cast_anim_divine_thunder_x_offset_idx_array` |
| `data_fd2_battle_summon_anim_variant_d_x_offset_rotation_counter` | `data_fd2_battle_cast_anim_divine_thunder_x_offset_rotation_counter` |
| `data_fd2_battle_summon_anim_variant_d_terminate_flag` | `data_fd2_battle_cast_anim_divine_thunder_terminate_flag` |
| `data_fd2_battle_summon_anim_variant_d_odd_even_frame_toggle` | `data_fd2_battle_cast_anim_divine_thunder_odd_even_frame_toggle` |
| `data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array` | `data_fd2_battle_cast_anim_holy_bolt_frame_counter_array` |
| `data_fd2_battle_summon_minor_anim_state5_frame_counter` | `data_fd2_battle_cast_anim_death_curse_hit_frame_counter` |
| `data_fd2_battle_summon_minor_anim_alternating_blit_toggle` | `data_fd2_battle_cast_anim_death_curse_alternating_blit_toggle` |
| `summon_anim_table_size` | `cast_anim_table_size` |
| `summon_anim_layout` | `cast_anim_layout` |
| `summon_aura_ring_layout` | `cast_anim_blaze_layout` |
| `SUMMON_PRE_ANIM_SLOT_COUNT` | `CAST_ANIM_FIRE_SLOT_COUNT` |
| `SUMMON_PRE_ANIM_FRAME_COUNT` | `CAST_ANIM_FIRE_FRAME_COUNT` |
| `SUMMON_AURA_RING_SLOT_COUNT` | `CAST_ANIM_BLAZE_SLOT_COUNT` |
| `SUMMON_AURA_RING_FRAME_COUNT` | `CAST_ANIM_BLAZE_FRAME_COUNT` |
| `SUMMON_MAIN_ANIM_SLOT_COUNT` | `CAST_ANIM_SKYFIRE_SLOT_COUNT` |
| `SUMMON_MAIN_ANIM_FRAME_COUNT` | `CAST_ANIM_SKYFIRE_FRAME_COUNT` |
| `SUMMON_MAIN_ANIM_COLOR_COUNT` | `CAST_ANIM_SKYFIRE_SPOT_COUNT` |
| `SUMMON_VARIANT_A_SLOT_COUNT` | `CAST_ANIM_SHOCK_SLOT_COUNT` |
| `SUMMON_VARIANT_A_FRAME_COUNT` | `CAST_ANIM_SHOCK_FRAME_COUNT` |
| `SUMMON_VARIANT_A_X_OFFSET_COUNT` | `CAST_ANIM_SHOCK_X_OFFSET_COUNT` |
| `SUMMON_VARIANT_B_SLOT_COUNT` | `CAST_ANIM_THUNDERBOLT_SLOT_COUNT` |
| `SUMMON_VARIANT_B_FRAME_COUNT` | `CAST_ANIM_THUNDERBOLT_FRAME_COUNT` |
| `SUMMON_VARIANT_B_X_OFFSET_COUNT` | `CAST_ANIM_THUNDERBOLT_X_OFFSET_COUNT` |
| `SUMMON_VARIANT_C_SLOT_COUNT` | `CAST_ANIM_THUNDERCLAP_SLOT_COUNT` |
| `SUMMON_VARIANT_C_FRAME_COUNT` | `CAST_ANIM_THUNDERCLAP_FRAME_COUNT` |
| `SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE` | `CAST_ANIM_THUNDERCLAP_EXTRA_FIRST_SPRITE` |
| `SUMMON_VARIANT_C_EXTRA_END_SPRITE` | `CAST_ANIM_THUNDERCLAP_EXTRA_END_SPRITE` |
| `SUMMON_VARIANT_D_SLOT_COUNT` | `CAST_ANIM_DIVINE_THUNDER_SLOT_COUNT` |
| `SUMMON_VARIANT_D_FRAME_COUNT` | `CAST_ANIM_DIVINE_THUNDER_FRAME_COUNT` |
| `SUMMON_VARIANT_D_X_OFFSET_COUNT` | `CAST_ANIM_DIVINE_THUNDER_X_OFFSET_COUNT` |
| `SUMMON_VARIANT_E_SLOT_COUNT` | `CAST_ANIM_HOLY_BOLT_SLOT_COUNT` |
| `SUMMON_VARIANT_E_FRAME_COUNT` | `CAST_ANIM_HOLY_BOLT_FRAME_COUNT` |
| `SUMMON_RADIAL_Y_AMPLITUDE_SCALE` | `CAST_ANIM_THUNDERCLAP_Y_AMPLITUDE_SCALE` |
| `SUMMON_RADIAL_Y_OFFSET` | `CAST_ANIM_THUNDERCLAP_Y_OFFSET` |

### 上列動畫的區域陣列初值與浮點字面值（只有 Ghidra 標籤）

改成與 src/ 區域陣列同義：0x523E1 選圖層（1 在 0x26243、0 在 0x262A0 畫）；0x523E8、0x52404 各 7 項（0x2617C、0x2618C、0x26202、0x2627F）；0x524F8、0x5250C 以正在畫的精靈編號為索引（0x27166-0x2716D、0x27187），0x5250C 的值是列數，在 0x27179 乘列距。

| 舊名 | 新名 |
|---|---|
| `data_fd2_battle_summon_spell_8slot_visibility_table` | `data_fd2_battle_cast_anim_fire_back_layer_table` |
| `data_fd2_battle_summon_spell_8slot_x_offset_table` | `data_fd2_battle_cast_anim_fire_x_offset_table` |
| `data_fd2_battle_summon_spell_8slot_row_multiplier_table` | `data_fd2_battle_cast_anim_fire_row_multiplier_table` |
| `data_fd2_battle_summon_aura_ring_8slot_x_offset_table` | `data_fd2_battle_cast_anim_blaze_x_offset_table` |
| `data_fd2_battle_summon_aura_ring_8slot_row_multiplier_table` | `data_fd2_battle_cast_anim_blaze_row_multiplier_table` |
| `data_fd2_battle_summon_main_anim_12color_x_offset_table` | `data_fd2_battle_cast_anim_skyfire_x_offset_table` |
| `data_fd2_battle_summon_main_anim_12color_v_offset_table` | `data_fd2_battle_cast_anim_skyfire_rows_up_table` |
| `data_fd2_battle_summon_main_anim_12color_sprite_offset_table` | `data_fd2_battle_cast_anim_skyfire_first_sprite_table` |
| `data_fd2_battle_summon_anim_variant_a_x_offset_table` | `data_fd2_battle_cast_anim_shock_x_offset_table` |
| `data_fd2_animation_summon_variant_c_radial_5slot_offsets` | `data_fd2_battle_cast_anim_thunderclap_x_offset_per_sprite_table` |
| `data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets` | `data_fd2_battle_cast_anim_thunderclap_row_offset_per_sprite_table` |
| `data_fd2_animation_summon_radial_y_amplitude_scale` | `data_fd2_battle_cast_anim_thunderclap_y_amplitude_scale` |
| `data_fd2_animation_summon_radial_y_offset_30` | `data_fd2_battle_cast_anim_thunderclap_y_offset_30` |
| `data_fd2_animation_summon_variant_d_x_offsets` | `data_fd2_battle_cast_anim_divine_thunder_x_offset_table` |
| `data_fd2_animation_summon_variant_e_16slot_sprite_base_table` | `data_fd2_battle_cast_anim_holy_bolt_sprite_base_table` |

### 其他區域陣列初值與字面值（只有 Ghidra 標籤）

0x52045 是輸出緩衝區 digits 的初值，格式字串在 0x501B6（0x1E171）；0x51F33 是特效圖集的精靈編號（0x1C67B-0x1C688）；0x5202C 是飄動數字的跳動列數；0x525AF 以法術編號為索引，是扣血分攤的畫格數（0x2AEC9-0x2AF09）；0x525B9、0x525C2 是整張圖集的 FDOTHER.DAT 編號（0x2AAD3-0x2AAE0），前者用於所有不是 TEAM_ENEMY 的施法者（0x2AABD-0x2AACB）；0x52604 是 BG.DAT 編號（0x2C29C-0x2C2A0、0x28CBD-0x28CCC），src/ 的區域陣列 duel_mode 一併改；0x526D7 是整張城鎮圖（0x2CD49-0x2CD58）；0x5271E 是「現在裝備嗎」的提問頁（0x2F441、0x2F469）；0x500AC、0x500D6 是檔名字面值，載入的是地圖小圖，不是頭像。

| 舊名 | 新名 |
|---|---|
| `data_fd2_battle_damage_number_format_buffer` | `data_fd2_battle_damage_number_digits_initial_value` |
| `data_fd2_animation_spell_sprite_offset_table` | `data_fd2_animation_spell_impact_first_sprite_table` |
| `data_fd2_animation_spell_projectile_y_offset_table` | `data_fd2_animation_floating_damage_hop_rows_table` |
| `data_fd2_battle_spell_hp_lerp_hits_per_target_table` | `data_fd2_battle_spell_hp_drop_step_count_table` |
| `data_fd2_battle_spell_player_team_caster_sprite_id_table` | `data_fd2_battle_spell_player_side_sprite_sheet_resource_table` |
| `data_fd2_battle_spell_enemy_team_caster_sprite_id_table` | `data_fd2_battle_spell_enemy_sprite_sheet_resource_table` |
| `data_fd2_chapter_ending_credit_roll_scripted_outcome_table` | `data_fd2_chapter_ending_credit_roll_terrain_table` |
| `data_fd2_chapter_intro_panel_resource_idx_per_metadata_category_table` | `data_fd2_chapter_town_picture_resource_table` |
| `data_fd2_dialog_shop_auto_equip_dialog_text_id_table` | `data_fd2_dialog_shop_equip_now_page_table` |
| `data_fd2_string_field_map_fdicon_b24_portrait_reload_500ac` | `data_fd2_string_field_map_fdicon_b24_500ac` |
| `data_fd2_string_field_map_tmpfile_portrait_swap_500d6` | `data_fd2_string_field_map_tmpfile_500d6` |
| `data_fd2_chapter_ending_credit_roll_top_portrait_id_table` | `data_fd2_chapter_ending_credit_roll_top_form_id_table` |
| `data_fd2_chapter_ending_credit_roll_bottom_portrait_id_table` | `data_fd2_chapter_ending_credit_roll_bottom_form_id_table` |

### 地圖小圖快取與出場群組

0x53A61 的快取放 FDICON.B24 的 24×24 地圖小圖，每個形態 12 格（0x1106A、0x11180、0x1291E-0x12935），不是對話頭像。`fd2_load_chapter_portraits_and_dump_tmp` 把一個出場群組放上戰場，再把快取寫進 FD2.TMP。0x53AFA 是放置方式（指定位置或最近的空格，0x10CB7-0x10CC0）；0x53BE3 是 spawn_record_count 的複本（0x10991-0x10995、0x10BCC）。三個呼叫它演出出場的事件函式一併改名。

| 舊名 | 新名 |
|---|---|
| `data_fd2_portrait_sprite_cache` | `data_fd2_map_sprite_cache` |
| `data_fd2_resource_portrait_cache_buffer_used` | `data_fd2_resource_map_sprite_cache_buffer_used` |
| `data_fd2_resource_portrait_cache_count` | `data_fd2_resource_map_sprite_cache_count` |
| `data_fd2_resource_portrait_cache_id_list_base` | `data_fd2_resource_map_sprite_cache_form_id_list` |
| `PORTRAIT_CACHE_SLOT_FRAME_COUNT` | `MAP_SPRITE_CACHE_SLOT_FRAME_COUNT` |
| `PORTRAIT_CACHE_SLOT_CAPACITY` | `MAP_SPRITE_CACHE_SLOT_CAPACITY` |
| `PORTRAIT_CACHE_OFFSET_TABLE_SIZE` | `MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE` |
| `PORTRAIT_CACHE_SIZE` | `MAP_SPRITE_CACHE_SIZE` |
| `PORTRAIT_FILE_HEADER_SIZE` | `MAP_SPRITE_FILE_HEADER_SIZE` |
| `PORTRAIT_FILE_SPRITE_COUNT` | `MAP_SPRITE_FILE_SPRITE_COUNT` |
| `PORTRAIT_FILE_OFFSET_TABLE_SIZE` | `MAP_SPRITE_FILE_OFFSET_TABLE_SIZE` |
| `fd2_load_portrait_to_cache` | `fd2_load_map_sprites_to_cache` |
| `fd2_restore_portrait_cache_from_tmp` | `fd2_restore_map_sprite_cache_from_tmp` |
| `fd2_load_chapter_portraits_and_dump_tmp` | `fd2_place_spawn_group_and_dump_tmp` |
| `fd2_cinematic_chapter_portrait_dump_with_white_flash` | `fd2_cinematic_place_spawn_group_with_white_flash` |
| `fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash` | `fd2_wrap_cinematic_place_spawn_group_with_white_flash` |
| `fd2_chapter_event_handler_34__ch23_portrait_cutscene` | `fd2_chapter_event_handler_34__ch23_spawn_cutscene` |
| `fd2_chapter_event_handler_3f__ch27_portrait_cutscene` | `fd2_chapter_event_handler_3f__ch27_spawn_cutscene` |
| `fd2_chapter_event_handler_48__ch29_portrait_cutscene` | `fd2_chapter_event_handler_48__ch29_spawn_cutscene` |
| `data_fd2_chapter_init_phase_flag` | `data_fd2_chapter_spawn_exact_position_flag` |
| `data_fd2_resource_field_char_record_count` | `data_fd2_chapter_spawn_record_count` |
| `portrait_sprite_cache_layout` | `map_sprite_cache_layout` |
| `portrait_file_layout` | `map_sprite_file_layout` |
| `MENU_PANEL_PORTRAIT_ROW` | `MENU_PANEL_MEMBER_LIST` |
| `MENU_PORTRAIT_ROW_VISIBLE_CELLS` | `MENU_MEMBER_LIST_VISIBLE_ROWS` |
| `fd2_render_battle_scene_with_portrait_grid_layout` | `fd2_render_battle_preview_screen` |

### 特效圖集

0x53AD1 的圖集放戰鬥面板（0x1E64D-0x1E66C、0x1EB64-0x1EB7E）、命中與法術特效（0x1EA61-0x1EA7B、0x1C67B-0x1C68C）、傳送門（0x22489-0x22496），main 以外的 10 處讀取沒有一處畫頭像。0x21BD0 只從參數取中心座標，畫的是這張圖集的精靈，沒有施法者也沒有頭像。

| 舊名 | 新名 |
|---|---|
| `data_fd2_resource_portrait_sheet_ptr` | `data_fd2_resource_effect_sheet_ptr` |
| `FDOTHER_PORTRAIT_SPRITES` | `FDOTHER_EFFECT_SPRITES` |
| `portrait_sheet_sprite` | `effect_sheet_sprite` |
| `PORTRAIT_SHEET_COMBAT_PANEL` | `EFFECT_SHEET_COMBAT_PANEL` |
| `PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST` | `EFFECT_SHEET_COMBAT_PANEL_OPEN_FIRST` |
| `PORTRAIT_SHEET_SPELL_FLASH_A` | `EFFECT_SHEET_SPELL_FLASH_A` |
| `PORTRAIT_SHEET_SPELL_FLASH_B` | `EFFECT_SHEET_SPELL_FLASH_B` |
| `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter` | `fd2_animate_radial_scatter_rising_sprites` |

### 戰鬥面板

0x1EB5A-0x1EBC0 播放戰鬥面板 0x27～0x30 的十格展開動畫；兩筆座標接著傳給畫血條與面板的函式（0x15558-0x15569、0x15585-0x15594、0x155FA）。沒有對話泡泡。

| 舊名 | 新名 |
|---|---|
| `data_fd2_battle_combat_speech_bubble_pos_pairs` | `data_fd2_battle_combat_panel_pos_pair` |
| `fd2_animate_combat_speech_bubbles` | `fd2_animate_combat_panels_open` |
| `fd2_compute_combat_bubble_screen_pos` | `fd2_compute_combat_panel_screen_pos` |
| `combat_bubble_pos` | `combat_panel_pos` |
| `combat_bubble_pos_sentinel` | `combat_panel_pos_sentinel` |
| `COMBAT_BUBBLE_POS_NONE` | `COMBAT_PANEL_POS_NONE` |
| `bubble_pos`（區域變數） | `panel_pos_pair` |

### 四圖示十字選單

這些函式開關的是游標格四周的四圖示選單，好幾種選單共用，包括戰場指令選單，不限於設定選單，也不是文字對話框；0x53A71 存游標格四周 72×72 像素（0x175CC-0x1763E）。

| 舊名 | 新名 |
|---|---|
| `fd2_open_settings_dialog_with_slide` | `fd2_open_cross_menu_with_slide` |
| `fd2_close_settings_dialog_with_slide` | `fd2_close_cross_menu_with_slide` |
| `fd2_repaint_settings_dialog_borders` | `fd2_repaint_cross_menu_icons` |
| `fd2_backup_dialog_area_to_buffer` | `fd2_backup_cross_menu_area_to_buffer` |
| `fd2_restore_dialog_area_from_buffer` | `fd2_restore_cross_menu_area_from_buffer` |
| `data_fd2_dialog_area_backup_buffer` | `data_fd2_cross_menu_area_backup_buffer` |
| `dialog_area_backup_geometry` | `cross_menu_area_backup_geometry` |
| `DIALOG_AREA_BACKUP_WIDTH` | `CROSS_MENU_AREA_BACKUP_WIDTH` |
| `DIALOG_AREA_BACKUP_HEIGHT` | `CROSS_MENU_AREA_BACKUP_HEIGHT` |
| `DIALOG_AREA_BACKUP_SIZE` | `CROSS_MENU_AREA_BACKUP_SIZE` |
| `settings_dialog_corner_offset` | `cross_menu_icon_offset` |
| `SETTINGS_CORNER_OFFSET_UP` | `CROSS_MENU_ICON_OFFSET_UP` |
| `SETTINGS_CORNER_OFFSET_LEFT` | `CROSS_MENU_ICON_OFFSET_LEFT` |
| `SETTINGS_CORNER_OFFSET_RIGHT` | `CROSS_MENU_ICON_OFFSET_RIGHT` |
| `SETTINGS_CORNER_OFFSET_DOWN` | `CROSS_MENU_ICON_OFFSET_DOWN` |
| `COMMON_SFX_SETTINGS_DIALOG` | `COMMON_SFX_CROSS_MENU` |

### 城鎮畫面

這一組服務城鎮選單與城鎮設施，不是章節開場。0x52659 以 `data_fd2_ui_town_menu_cursor` 為索引（0x2F251-0x2F256、0x2F8C3-0x2F8C8）；0x52635、0x52647 是設施在城鎮圖上的位置（0x2D031-0x2D05A、0x2D1EB-0x2D227）；0x526DA、0x526EA 的四個偏移都加在同一個位址上，四個選項排成一列，不是四角（0x2D8DD-0x2D8E1、0x2DA76-0x2DA7B、0x2D76C-0x2D777）；0x54133 是選單的動畫步數（0x2D001-0x2D016、0x2CDEA、0x2DA3B）；0x54153 是選單畫面中角色小圖的動畫相位（0x2EAA1、0x2EBF1、0x30A58、0x3102A）；0x526B9 只與 0 比較（0x2CBF7、0x3017C、0x302BF），1 表示這一章戰前沒有城鎮；0x5266B 只用於復活的價格（0x30B5A、0x30EE1），轉職不讀它，0x3102A 所在的函式畫的是陣亡成員。曲目 0x0A 在城鎮選單播放，`BGM_TRACK_TOWN` 已是 0x0B，所以叫 `BGM_TRACK_TOWN_MENU`。`fd2_show_chapter_intro_text_dialog_mode_3` 由戰場事件呼叫，顯示本章文字的第 3 頁，與章節開場無關。

| 舊名 | 新名 |
|---|---|
| `fd2_run_chapter_intro_menu_main` | `fd2_run_town_shop_menu` |
| `fd2_run_chapter_intro_menu_typeB` | `fd2_run_town_tavern_menu` |
| `fd2_run_chapter_intro_menu_typeC` | `fd2_run_town_church_menu` |
| `fd2_chapter_intro_menu_input_loop` | `fd2_town_facility_menu_input_loop` |
| `fd2_wait_input_with_chapter_dialog_blink` | `fd2_wait_input_with_town_menu_blink` |
| `fd2_render_chapter_intro_dialog_panels` | `fd2_render_town_menu_panels` |
| `fd2_animate_chapter_intro_dialog_wings` | `fd2_animate_town_menu_options_spread` |
| `fd2_render_chapter_intro_overlay` | `fd2_render_town_screen` |
| `fd2_chapter_transition_with_intro` | `fd2_enter_town_facility` |
| `fd2_blit_scaled_chapter_pose` | `fd2_blit_scaled_town_picture` |
| `fd2_get_chapter_intro_metadata_entry` | `fd2_get_chapter_town_metadata_entry` |
| `fd2_get_chapter_intro_metadata_entry_body` | `fd2_get_chapter_town_metadata_entry_body` |
| `chapter_intro_metadata_entry` | `chapter_town_metadata_entry` |
| `data_fd2_chapter_intro_metadata_table` | `data_fd2_chapter_town_metadata_table` |
| `data_fd2_chapter_intro_active_metadata_entry_ptr` | `data_fd2_chapter_town_active_metadata_entry_ptr` |
| `CHAPTER_INTRO_COUNT` | `CHAPTER_TOWN_METADATA_COUNT` |
| `data_fd2_chapter_intro_menu_overlay_buf_ptr` | `data_fd2_ui_town_menu_sign_panel_buf_ptr` |
| `FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES` | `FDOTHER_TOWN_MENU_SIGN_PANEL_SPRITES` |
| `data_fd2_chapter_intro_menu_speaker_portrait_id_table` | `data_fd2_ui_town_menu_speaker_portrait_id_table` |
| `data_fd2_chapter_intro_portrait_pose_x_column_table` | `data_fd2_chapter_town_facility_x_table` |
| `data_fd2_chapter_intro_portrait_pose_y_row_table` | `data_fd2_chapter_town_facility_y_table` |
| `data_fd2_chapter_intro_dialog_anim_frame_idx` | `data_fd2_ui_town_menu_anim_step` |
| `data_fd2_chapter_intro_dialog_subframe_anim_counter` | `data_fd2_ui_menu_char_sprite_anim_phase` |
| `data_fd2_ui_chapter_intro_dialog_corner_offset_table_a` | `data_fd2_ui_town_menu_option_x_offset_table_a` |
| `data_fd2_ui_chapter_intro_dialog_corner_offset_table_b` | `data_fd2_ui_town_menu_option_x_offset_table_b` |
| `MENU_PANEL_CORNER_CURSOR` | `MENU_PANEL_OPTION_CURSOR` |
| `MENU_SCREEN_SPRITE_CORNER_FIRST` | `MENU_SCREEN_SPRITE_OPTION_FIRST` |
| `corner_offs_ptr` | `option_offs_ptr` |
| `chapter_intro_wing_band` | `town_menu_option_band` |
| `CHAPTER_INTRO_WING_BAND_LEFT` | `TOWN_MENU_OPTION_BAND_LEFT` |
| `CHAPTER_INTRO_WING_BAND_TOP` | `TOWN_MENU_OPTION_BAND_TOP` |
| `CHAPTER_INTRO_WING_BAND_WIDTH` | `TOWN_MENU_OPTION_BAND_WIDTH` |
| `CHAPTER_INTRO_WING_BAND_HEIGHT` | `TOWN_MENU_OPTION_BAND_HEIGHT` |
| `CHAPTER_INTRO_WING_BAND_COLOR` | `TOWN_MENU_OPTION_BAND_COLOR` |
| `BGM_TRACK_CHAPTER_INTRO` | `BGM_TRACK_TOWN_MENU` |
| `pose_bitmap` | `town_picture_bitmap` |
| `fd2_show_chapter_intro_text_dialog_mode_3` | `fd2_show_dialog_page_3` |
| `fd2_render_promote_members_grid` | `fd2_render_revive_members_grid` |
| `data_fd2_ui_per_job_revive_or_promote_cost_table` | `data_fd2_ui_per_job_revive_cost_table` |
| `data_fd2_chapter_per_chapter_category_table` | `data_fd2_chapter_no_town_flag_table` |

### 飄動的傷害數字

0x1DF58 畫佇列中的傷害數字與 MISS，共 22 格（0x1DFE5-0x1E0B8），佇列空時立刻返回（0x1DF78）；0x53EC4 的寫入只有 0 與 += 4（0x1E1D0、0x1E286），是佇列已用的格數。

| 舊名 | 新名 |
|---|---|
| `fd2_animate_spell_projectile_paths` | `fd2_animate_floating_damage_queue` |
| `fd2_composite_then_animate_projectiles` | `fd2_composite_then_animate_floating_damage` |
| `data_fd2_battle_spell_aoe_count_and_fx_queue_idx` | `data_fd2_battle_floating_damage_queue_count` |

### 地圖動畫與繪圖

0x53C07、0x53C0B 選的是精靈格或圖塊影像，不是調色盤（0x1290A-0x12932、0x121CF-0x1225F）；0x53A40 只加在圖塊編號上（0x121E6、0x12258、0x12B61）；0x53A6D 是 FDOTHER.DAT 第 3 筆的 23 張換色表（0x12170-0x1217A、0x12B8C-0x12B96），0x51A97 是範圍標示圖塊用的換色表編號（0x121FE、0x12BDA）；0x53A55 指向整個 chapter_battle_setup（0x1093C、0x10987、0x10991、0x1A831-0x1A85A）；0x53A69 每筆是 4 byte 的 tile_attribute（0x12E8E-0x12EA2）；0x53AD5 除了「已觸發」旗標，還放出場群組編號（0x34B6C-0x34B82）、計數（0x35997、0x35BB6）與角色索引（0x35DD6-0x35DE3）；0x53AED、0x53AF1 是背景在目的緩衝區的欄、列偏移（0x11FC1-0x120FE），沒有裁切也沒有視差；0x53AF5 是整 byte 的捲動量（0x12F84、0x130B0）；0x627B4、0x627B6 也由畫面區塊的存取函式使用，那裡不遞減記憶體中的列數（0x4E96A、0x4E9B6）；0x627C4、0x627C6 是輸出的寬與高，`fd2_blit_sprite_scaled_with_skip` 的兩個參數一併改。

| 舊名 | 新名 |
|---|---|
| `data_fd2_graphics_chapter_walk_anim_alt_palette_idx` | `data_fd2_graphics_walk_anim_phase` |
| `data_fd2_graphics_chapter_ambient_palette_anim_idx` | `data_fd2_graphics_ambient_anim_phase` |
| `data_fd2_graphics_chapter_ambient_palette_anim_tick_latch` | `data_fd2_graphics_ambient_anim_tick_latch` |
| `fd2_tick_chapter_palette_animation` | `fd2_tick_map_anim_phases` |
| `data_fd2_graphics_bg_anim_flip_flag` | `data_fd2_graphics_tile_anim_flip_flag` |
| `data_fd2_graphics_tile_anim_palette_phase_lookup` | `data_fd2_graphics_range_mark_remap_table_idx_lookup` |
| `data_fd2_tile_anim_table_base` | `data_fd2_graphics_palette_remap_tables_base` |
| `data_fd2_tile_event_data_table_ptr` | `data_fd2_chapter_battle_setup_ptr` |
| `data_fd2_tile_attribute_flags_buffer_ptr` | `data_fd2_tile_attribute_table_ptr` |
| `data_fd2_field_map_tile_event_consumed_flags_ptr` | `data_fd2_chapter_event_state_ptr` |
| `tile_event_flags` | `chapter_event_state` |
| `tile_event_flags_layout` | `chapter_event_state_layout` |
| `TILE_EVENT_FLAGS_SIZE` | `CHAPTER_EVENT_STATE_SIZE` |
| `data_fd2_battle_compose_left_edge_clip_offset` | `data_fd2_battle_compose_bg_dst_x_offset` |
| `data_fd2_battle_compose_parallax_scroll_y_rows` | `data_fd2_battle_compose_bg_dst_y_rows` |
| `data_fd2_battle_compose_walk_step_sub_pixel_offset` | `data_fd2_battle_compose_walk_scroll_offset` |
| `data_fd2_graphics_rle_blit_cur_width` | `data_fd2_graphics_blit_width` |
| `data_fd2_graphics_rle_blit_remaining_rows` | `data_fd2_graphics_blit_row_count` |
| `data_fd2_graphics_sprite_blit_scale_num` | `data_fd2_graphics_sprite_blit_dst_width` |
| `data_fd2_graphics_sprite_blit_scale_den` | `data_fd2_graphics_sprite_blit_dst_height` |

### 其餘

0x53C43、0x53C47 是攻擊者要走到的格子（0x144DD、0x144E6、0x154BA-0x154C6）；0x53A44、0x51A42 只出現在確認鍵的無作用等待（0x11892-0x118B3、0x33FB9）；0x54103 是攻擊者的背景，0x54107 是主要背景，雙場景時是防守者的（0x28DFD-0x28E16）；0x52363 是預設地形的資源編號（0x28C41、0x28CBD、0x2A90F）；0x5411F 也存一般法術的音效庫（0x2AA1E-0x2AA40）；0x53B13 是地圖上法術動畫的音效庫，不是 handle，也不限於狀態效果（0x1D4DF-0x1D4F0、0x33983-0x33994）；0x53AE9 是下次搜尋可行動單位的起點（0x1180D、0x1184E-0x1185E）；0x53C53 只在給出道具後設為 1（0x1BFA7）；0x53AFB 是漸暗的級數（0x138CC-0x138DA、0x11D91）；0x6017A 只與 1、2 比較是否相等（0x4E35B、0x4E385）；0x526A7 以 form_id 為索引（0x317DE、0x31521），`object2_00052539.md` 原本保留舊名，這次改掉；0x53AFF 的圖會隨視窗捲動（0x1204E-0x12073），也會在緩衝區內捲動（0x120B1），所以不是「靜態」，改稱地圖後面的背景。

| 舊名 | 新名 |
|---|---|
| `data_fd2_battle_ai_best_physical_target_x` | `data_fd2_battle_ai_best_physical_move_x` |
| `data_fd2_battle_ai_best_physical_target_y` | `data_fd2_battle_ai_best_physical_move_y` |
| `data_fd2_chapter_init_done_flag` | `data_fd2_ui_confirm_wait_done_flag` |
| `fd2_set_chapter_init_done_flag` | `fd2_set_confirm_wait_done_flag` |
| `data_fd2_ui_click_debounce_skip_count` | `data_fd2_ui_confirm_wait_skip_count` |
| `data_fd2_battle_combat_cinematic_split_bg_b_buf_ptr` | `data_fd2_battle_combat_cinematic_attacker_bg_buf_ptr` |
| `data_fd2_battle_combat_cinematic_spotlight_bg_buf_ptr` | `data_fd2_battle_combat_cinematic_main_bg_buf_ptr` |
| `data_fd2_chapter_combat_cinematic_mode_per_chapter` | `data_fd2_chapter_combat_cinematic_default_terrain_table` |
| `data_fd2_audio_summon_spell_sfx_bank_buf_ptr` | `data_fd2_audio_cast_cinematic_sfx_bank_buf_ptr` |
| `data_fd2_audio_status_effect_sfx_handle_ptr` | `data_fd2_audio_spell_sfx_bank_buf_ptr` |
| `fd2_load_status_effect_sfx` | `fd2_load_spell_sfx_bank` |
| `fd2_stop_and_free_status_effect_sfx` | `fd2_stop_and_free_spell_sfx_bank` |
| `data_fd2_battle_current_active_char_idx` | `data_fd2_battle_next_ready_unit_search_idx` |
| `data_fd2_battle_player_action_result_code` | `data_fd2_battle_player_item_given_flag` |
| `data_fd2_chapter_cutscene_event_state` | `data_fd2_chapter_cutscene_fade_level` |
| `data_fd2_battle_pathfind_mode_flags` | `data_fd2_battle_pathfind_mode` |
| `data_fd2_ui_per_basic_portrait_class_change_key_item_id_table` | `data_fd2_ui_per_basic_form_class_change_key_item_id_table` |
| `data_fd2_graphics_static_bg_buffer_ptr` | `data_fd2_graphics_map_bg_buffer_ptr` |
| `data_fd2_graphics_static_bg_scroll_row_count` | `data_fd2_graphics_map_bg_scroll_row_count` |
| `fd2_scroll_static_bg_down_by_rows` | `fd2_scroll_map_bg_down_by_rows` |
| `static_bg_scroll_command` | `map_bg_scroll_command` |
| `STATIC_BG_SCROLL_RUN` | `MAP_BG_SCROLL_RUN` |
| `duel_mode` | `duel_terrain` |

### 保留的名稱

- `fd2_execute_summon_spell_cast`、0x5254F～0x5255B 的四張 `summon_spell_*` 表、`FDOTHER_SUMMON_SPRITE_SPELL_BIAS`、`summon_spell_rule`：真的是召喚術 0x20～0x23 用的。
- `data_fd2_portrait_sprite_buf_ptr`（0x53A85）、眨眼與對話框的 portrait 名稱：真的是對話頭像。
- `BGM_TRACK_TOWN`（0x0B）：在教會、轉職與復活之後、第 1 章的城鎮場景播放，名稱沒有錯。
- 各函式名稱中的 `variant_b`：清單沒有列，也不與內容矛盾。

## 理由與 asm 位址（提出者）

見上面各組的說明。

## 提出者

第 102 張。

## 狀態

通過。

## 套用的分工

全部由第 102 張在主線做：以 `rename.py --list` 一次改名，再改正註解散文、Ghidra 的函式與資料註解、知識庫與仍在使用的工具。`tools/code_emit/data/`、`tools/data_emit/data/`、`tools/src_refine/data/` 的產出紀錄與歷史說明維持原文。

## 受影響的函式

沒有行為或型別的改變。`FD2.EXE` 的程式碼、資料與標頭與 baseline 逐 byte 相同（`eqcheck.py` STRICT 通過），只有 LE 重定位表的紀錄順序因符號名稱而不同。

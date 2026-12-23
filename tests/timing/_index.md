# tests/timing — 逐次呼叫計數的驗收規格

`tools/timing/` 的驗收輸入：比較[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)試做的手寫組語函式與存檔加解密共 17 個函式在組語版與原版上相同輸入的每次呼叫計數；src/ 已有組語版的函式（`tests/asm_align/functions.tsv` 的 `asm` 列）以正式建置（`rebuild` 邊）比對，其餘以 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版比對。其中 4 個 ANI 區塊處理函式遊戲中不會執行，沒有真實輸入（見 `ani_decode.md`）。規格寫法見 `tools/timing/spec.md`，結果的讀法見 `tools/timing/output.md`。

這裡也是改動 src/ 後時序關卡用的規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）；時序敏感的一般 C 函式的規格也寫在這裡，新增的規格加進下表。

| 檔案 | 驅動 | 追蹤的函式 |
| --- | --- | --- |
| `composite_battle_frame.md` | 30 章兩種計時快照各呼叫一次 `fd2_composite_battle_frame(0)` | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `composite_battle_tile_map.md` | 30 章兩種計時快照，每張直接呼叫七次，先寫入 BIOS tick 與由它推進的全域以涵蓋推進、歸 0、不推進與 tick 倒退，另含多一列與多一欄；CH24 的背景捲動設為 `stub` | `fd2_composite_battle_tile_map` |
| `ani_decode.md` | ANI.DAT 9 段動畫共 289 格逐格解碼 | `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` 與會被執行到的 6 個區塊處理函式 |
| `save_compute_checksum.md` | 30 份真實存檔各算一次校驗 | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | 30 份真實存檔各解密一次、再加密解出的明文一次 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | 第 1 章待命快照，施法特效用的 10 張換色表各換一列，另換一個像素 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍快照 `snap/battle_march_prompt.md`，直接呼叫三個繪製函式：死亡動畫 12 格、兩張狀態面板、已載入肖像的四格（正向與鏡像各一次） | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`、`fd2_decode_dialog_pixel_byte` |
| `restore_dialog_area_from_buffer.md` | 補拍快照 `snap/battle_field_menu.md`，以快照中的游標格與戰場視窗的左上、右下兩格各直接呼叫一次 | `fd2_restore_dialog_area_from_buffer` |
| `open_settings_dialog_with_slide.md` | 補拍快照 `snap/battle_field_menu.md`，以選單自己的兩個陣列直接呼叫兩次（游標格上沒有單位、有單位）；讀 BIOS tick 的函式與單位層的重畫設為 `stub` | `fd2_open_settings_dialog_with_slide` |
| `close_settings_dialog_with_slide.md` | 補拍快照 `snap/battle_field_menu.md`，以選單自己的兩個陣列呼叫一次 `fd2_close_settings_dialog_with_slide` | `fd2_close_settings_dialog_with_slide`、`fd2_restore_dialog_area_from_buffer` |
| `animate_dialog_page_advance_collapse.md` | 補拍快照 `snap/battle_march_prompt.md`，呼叫一次 `fd2_animate_dialog_page_advance_collapse` | `fd2_animate_dialog_page_advance_collapse` |
| `dialog_yes_no_prompt_loop.md` | 補拍快照 `snap/battle_march_prompt.md`，呼叫一次 `fd2_dialog_yes_no_prompt_loop`；鍵盤以 `stub` 的效果代替（有鍵、掃描碼 Enter），初始化的戰場重畫、畫框的 `fd2_blit_sprite_with_stride_setup` 與 `fd2_advance_rng_state` 設為 `stub` | `fd2_dialog_yes_no_prompt_loop` |
| `animate_money_increment.md` | 補拍快照 `snap/town_shop_menu.md`，直接呼叫五次，每次先寫入加總前的金額（增量 0、兩個位數步數不同、9 繞回 0、跨多個位數的進位、一個位數推進 9 次） | `fd2_animate_money_increment` |
| `animate_party_addition_with_appear_effect.md` | 第 1 章待命快照，以替身改寫單位人數與一個單位的座標後呼叫 `fd2_animate_party_addition_with_appear_effect` 八次（視窗的四個邊界內外、死亡的新單位與原有單位）；載入、音效、記憶體配置與四個場景重畫函式設為 `stub` | `fd2_animate_party_addition_with_appear_effect` |
| `animate_chapter_intro_dialog_wings.md` | 補拍快照 `snap/town_shop_menu.md`，先後呼叫 `fd2_animate_chapter_intro_dialog_wings` 的收起（1）與打開（0） | `fd2_animate_chapter_intro_dialog_wings` |
| `chapter_intro_dialog_panels.md` | 補拍快照 `snap/town_shop_menu_ch10.md`，每次先寫入面板畫格、動畫計數、游標、捲動位移與項目數，再以四種模式直接呼叫 15 次 | `fd2_render_chapter_intro_dialog_panels` |
| `char_intro_slide_in.md` | CH02 待命快照，以 FIGANI.DAT 的兩張待機表與 TAI.DAT 的一張底座直接呼叫四次（我方與敵方、畫與不畫另一方單位）；沒有替身 | `fd2_play_char_intro_slide_in_anim`、`fd2_blit_indexed_sprite` |
| `figani_char_intro.md` | CH02 待命快照，以 FIGANI.DAT 的攻擊姿勢表呼叫三次：直接呼叫（畫格索引從 0 開始）一次、經由 `fd2_execute_ai_item_use`（目標數 4）兩次，涵蓋從中間的畫格開始與一格都不播放；讀檔、配置記憶體與繪圖函式設為 `stub` | `fd2_play_figani_char_intro_animation` |
| `animate_bg_scroll_left_transition.md` | CH02 待命快照，以 BG.DAT 的三張圖層、三張場景背景、FIGANI.DAT 的兩張待機表與 TAI.DAT 的兩張底座直接呼叫三次；沒有替身 | `fd2_animate_bg_scroll_left_transition` |
| `cycle_sprite_anim_with_bg_frames.md` | CH02 待命快照，以 FIGANI.DAT 的七張待機姿勢表直接呼叫 `fd2_cycle_sprite_anim_with_bg_frames` 十次（三組真實轉職的 16 與 24 畫格、單一姿勢的表、畫格數 0、−1、1）；三個繪圖函式設為 `stub` | `fd2_cycle_sprite_anim_with_bg_frames` |
| `animate_bg_scroll_right_transition.md` | CH02 待命快照，以 BG.DAT 的三張背景圖層、三張場景背景與 FIGANI.DAT 的兩張待機姿勢表直接呼叫三次（敵方與我方單位）；沒有替身 | `fd2_animate_bg_scroll_right_transition` |
| `blit_animated_tile_at_pos.md` | 30 章兩種計時快照各呼叫一次 `fd2_redraw_terrain_tiles_under_chars()`，再以視窗外的五個座標與視窗內的 13 × 8 格直接呼叫；兩個繪圖函式設為 `stub` | `fd2_blit_animated_tile_at_pos` |
| `blit_scaled_chapter_pose.md` | CH02 待命計時快照，以測試緩衝區為來源直接呼叫七次（縮放動畫實際傳的六組中心與步長，以及縮小一半） | `fd2_blit_scaled_chapter_pose` |
| `blit_24x24_at_window_relative_pos.md` | 30 章待命計時快照，游標模式設成半徑 3 的範圍後呼叫一次 `fd2_paint_cursor_overlay_pattern()`，再以視窗的兩個角、四條邊界外與負座標直接呼叫八次；繪圖函式設為 `stub` | `fd2_blit_24x24_at_window_relative_pos` |
| `party_roster_grid.md` | 補拍快照 `snap/town_shop_menu_ch10.md`，每次先寫入隊員數、捲動位移與動畫計數再直接呼叫七次（整頁、中段、尾端 5 格、剛好滿頁、不足一頁、沒有隊員） | `fd2_render_party_roster_grid` |
| `blit_money_digit_sprite.md` | 補拍快照 `snap/town_shop_menu.md`，以測試緩衝區為目的直接呼叫六次（數字條的第一列、捲動中的一列、中段、兩個呼叫者各自的最大值，以及列距 1） | `fd2_blit_money_digit_sprite` |
| `animate_combat_speech_bubbles.md` | CH01 待命快照，以相鄰的兩個單位（兩種順序）與不相鄰的一對直接呼叫三次（防守方能反擊與不能反擊）；繪圖、還原與釋放設為 `stub` | `fd2_animate_combat_speech_bubbles` |
| `animate_money_decrement.md` | 補拍快照 `snap/town_shop_menu.md`，每次先寫入金額再直接呼叫五次（不變、步數不同、由 0 繞回 9、跨多位借位、一個位數後退 9 次） | `fd2_animate_money_decrement` |
| `blit_rectangle.md` | CH01 待命計時快照，以測試緩衝區直接呼叫 16 次（呼叫者實際傳的四種形狀、列數 0 與 -1、每列 0～7 bytes、來源與目的重疊的三種先後） | `fd2_blit_rectangle` |
| `paint_status_panel_layer_right.md` | CH01 待命計時快照，以測試緩衝區直接呼叫八次（滑動動畫實際傳的六種列位移，以及剛好沒有列可畫的兩種） | `fd2_paint_status_panel_layer_right` |
| `render_status_screen_slide_frame.md` | CH01 待命計時快照，以三塊測試緩衝區直接呼叫 12 次（狀態畫面滑入滑出的全部畫格索引 0～0xB），三個面板函式照常執行 | `fd2_render_status_screen_slide_frame` |
| `slide_panel_step_top_small.md` | CH01 待命計時快照，以兩塊測試緩衝區直接呼叫 12 次（隊伍狀態總覽滑入滑出的全部畫格索引 0～0xB） | `fd2_slide_panel_step_top_small` |
| `redraw_terrain_tiles_under_chars.md` | 30 章待命快照，直接呼叫一次，再讓 0 號單位上、下、左、右各走一步，由每個畫格的合成呼叫；`fd2_blit_animated_tile_at_pos` 設為 `stub` | `fd2_redraw_terrain_tiles_under_chars` |
| `walk_step.md` | 30 章待命快照，對 0 號單位直接呼叫上 7 次、下 7 次、左 3 次、右 6 次；被呼叫的函式都不執行 | `fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、`fd2_walk_step_right` |
| `movement_range_floodfill.md` | 5 章待命快照，照遊戲的順序清標記、標出擋路的單位後從游標所在格填充，四種消耗列與步數；另有不清標記與不標單位各一次 | `fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |
| `pathfind_to_destination.md` | 5 章待命快照，照遊戲的順序清標記、標出擋路的單位後從游標所在格搜尋到附近的格，三種模式、起點即目的地、不清標記與不標單位各一次 | `fd2_pathfind_to_destination`、`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path` |
| `load_save_and_init_engine.md` | CH02 待命快照，以真實存檔 `tests/saves/battle/ch02.sav` 呼叫一次 `fd2_load_save_and_init_engine()`；檔案 I/O、配置、別的單位的繪圖與戰場重畫設為 `stub` | `fd2_load_save_and_init_engine` |
| `dialog_scene.md` | CH02 待命快照，直接呼叫 `fd2_display_dialog_scene` 十一次（共用文字的人名、勝敗條件與四張訊息頁，本章劇情文字第 1～4 頁）與 `fd2_play_dialog_open_animation` 三次；肖像以 DATO.DAT 的真實資源代替檔案讀取 | `fd2_display_dialog_scene`、`fd2_play_dialog_open_animation` |
| `scroll_portrait_dialog_text.md` | CH02 待命快照，直接呼叫三次，每次先寫入肖像位置（上方框、下方框、沒有開著的框） | `fd2_scroll_portrait_dialog_text_up_one_line` |
| `scroll_static_bg_down.md` | CH24 待命快照，先以列數初值 1 捲動一次，再依結尾事件的順序設定 2～14 並各捲動一次；`malloc`、`free` 設為 `stub` | `fd2_scroll_static_bg_down_by_rows` |
| `status_screens.md` | CH02 待命快照，呼叫 `fd2_equip_unequip_inventory_menu(0)`（讀到 Esc 離開）、`fd2_open_party_status_overview_screen()`（有鍵離開）與 `fd2_inventory_selection_modal_dispatch(0, 0)`、`(0, 1)`（按 Esc 取消） | `fd2_open_status_screen_with_slide_in`、`fd2_equip_unequip_inventory_menu`、`fd2_open_party_status_overview_screen`、`fd2_inventory_selection_modal_dispatch` |
| `slide_panel_step_left_main.md` | CH02 待命快照，以測試緩衝區當來源，畫格 11 遞減到 0 各直接呼叫一次 | `fd2_slide_panel_step_left_main` |
| `slide_panel_step_right_main.md` | CH02 待命計時快照，以測試緩衝區為來源、畫格 0～0xB 各直接呼叫一次 | `fd2_slide_panel_step_right_main` |
| `tick_summon_spell_main_animation_state.md` | CH02 待命快照，對我方與敵方施法者各走一次天火術演出的全部階段（開場 2 格、命中 40 格、收尾 20 格），精靈表取自 FDOTHER.DAT；兩個音效函式設為 `stub` | `fd2_tick_summon_spell_main_animation_state` |
| `spell_target_animations.md` | CH02 待命快照，`fd2_animate_spell_projectile_paths()` 在空佇列與排入一筆三位數飄字後各呼叫一次，`fd2_animate_spell_impact_per_target` 以四個法術直接呼叫 | `fd2_animate_spell_projectile_paths`、`fd2_animate_spell_impact_per_target` |
| `animate_spell_overlay_blink.md` | CH02 待命快照，直接呼叫：待命畫格計數 0～3、目標數 0／1／3，以及目標落在視窗四個邊界之外 | `fd2_animate_spell_overlay_blink` |
| `tick_summon_spell_minor_animation_state.md` | CH02 待命快照，以 FDOTHER.DAT 的真實精靈表直接呼叫 20 次（階段碼 0～9 與高位不為 0 的 0x100、隔次繪製的兩種旗標、命中段畫格計數的音效與回傳值邊界）；兩個音效函式設為 `stub` | `fd2_tick_summon_spell_minor_animation_state` |
| `play_death_animation.md` | CH02 待命快照，以 `fd2_kill_runtime_chars_from_index_to_end` 由後往前分批讓單位倒下（沒有單位、全在視窗外、一到四個在視窗內，涵蓋四個邊界）；各合成函式與音效設為 `stub` | `fd2_play_death_animation_and_mark_dead` |
| `render_circle_anim_row.md` | CH02 待命快照，以兩個呼叫者實際傳的半徑與比例，加上左右端裁切、上下端截斷與不畫任何一列的情形，直接呼叫十次 | `fd2_render_circle_anim_row` |
| `summon_anim_variant_c_radial.md` | CH02 待命快照，以 FDOTHER.DAT 的轟雷術精靈表照一次施放的階段順序直接呼叫，我方與敵方施法者各 60 次；`cos`、`sin` 與音效設為 `stub` | `fd2_tick_summon_anim_variant_c_5slot_radial` |
| `animate_warp_portal_open_at.md` | CH02 待命快照，在視窗內兩格各直接呼叫一次；重畫單位的函式設為 `stub` | `fd2_animate_warp_portal_open_at` |
| `render_filled_circle_band_anim.md` | CH02 待命快照，以傳送動畫的半徑、三種起始列、左右端裁切與起始列等於圓心列的情形，直接呼叫七次；`fd2_composite_all_chars_overlay` 設為 `stub` | `fd2_render_filled_circle_band_anim` |
| `animate_warp_light_fade_out.md` | CH02 待命快照，以視窗中間、左上角與右下角三格的圓心各直接呼叫一次；重畫單位的函式設為 `stub` | `fd2_animate_warp_light_fade_out` |
| `animate_warp_light_rise.md` | CH02 待命快照，在視窗內兩格各直接呼叫一次，圓心照呼叫者的算法；重畫單位的函式設為 `stub` | `fd2_animate_warp_light_rise` |
| `cast_screen_wide_spell_with_fade.md` | CH27 待命快照，以章節過場實際傳的三組半徑與增量，在視窗中間與兩個角的格子直接呼叫五次；重畫戰場與單位、音效的函式設為 `stub` | `fd2_cast_screen_wide_spell_with_fade` |
| `spell_pre_cast_effects.md` | CH02 待命快照，以呼叫者實際傳的半徑直接呼叫兩個施法前效果各兩次 | `fd2_play_variant_b_slide_pre_effect`、`fd2_play_rising_pre_cast_effect` |
| `open_tactical_overview_zoom.md` | 四章待命快照（地圖高度 21、45、40、37 格），每章直接呼叫兩次，第二次之前以 `memset` 讓三個單位各符合一種不畫的條件；鍵盤以寫 BIOS 緩衝區的效果代替，繪圖、配置與 `int386` 設為 `stub` | `fd2_open_tactical_overview_zoom` |
| `animate_combat_hit_with_hp_drain.md` | CH27 待命快照，直接呼叫八次，每次先寫入亂數種子（一擊、亂數與連擊武器的兩擊、第一擊與第二擊倒下、沒有命中而畫一格或不畫）；攻擊動畫與畫一段 HP 條的繪圖函式設為 `stub` | `fd2_animate_combat_hit_with_hp_drain`、`fd2_render_combat_hp_bar_segments` |
| `animate_attack_hit_sequence.md` | CH12 待命快照，以裝備七種武器的七個單位為攻擊者直接呼叫，命中與沒有命中各一輪；播音效與繪製角色的函式設為 `stub` | `fd2_animate_attack_hit_sequence`、`fd2_get_attack_anim_pattern_for_weapon` |
| `attack_anim_pattern.md` | CH01 待命快照，以武器實際有的七種道具種類各直接呼叫一次 | `fd2_get_attack_anim_pattern_for_weapon` |
| `spell_learning_entry.md` | CH01 待命快照，以成長表實際出現的 20 個法術學習表索引各直接呼叫一次 | `fd2_get_spell_learning_entry` |
| `char_growth_entry.md` | CH01 待命快照，以呼叫者會傳的五個形態編號（0、5、0x1F、0x20、0x43）各直接呼叫一次 | `fd2_get_char_growth_entry` |
| `play_class_promotion_cinematic.md` | CH02 待命快照，以 FIGANI.DAT 的兩張待機姿勢表直接呼叫 `fd2_play_class_promotion_cinematic` 三次（BIOS tick 為 0 與不為 0、單一姿勢的表）；讀檔、配置記憶體、淡入淡出與三個繪圖函式設為 `stub` | `fd2_play_class_promotion_cinematic` |
| `play_spell_cast_sequence.md` | CH02 待命快照，敵方施法者施放法術 0～9、我方施法者施放法術 0～8（目標數 1～3），加上轉交給別的演出的四個法術；傷害計算以回傳固定傷害的 `stub` 代替，讀檔、配置記憶體、音效與繪圖函式設為 `stub` | `fd2_play_spell_cast_sequence` |
| `play_spell_cast_sequence_miss.md` | 同上一列的施法組合，傷害計算的 `stub` 回傳 0（未命中） | `fd2_play_spell_cast_sequence` |
| `class_promotion.md` | CH01 待命快照，以轉職實際會用到的七個目標形態各直接呼叫一次 | `fd2_get_class_promotion_data_entry` |
| `char_base_entry.md` | CH01 待命快照，以角色基礎表的五個 char_id 各直接呼叫一次 | `fd2_get_char_base_entry` |
| `movement_cost_table_for_job.md` | CH01 待命快照，以移動消耗表的五個職業編號各直接呼叫一次 | `fd2_get_movement_cost_table_for_job` |
| `enemy_data_entry.md` | CH01 待命快照，以敵方資料表的全部 68 個索引各直接呼叫一次 | `fd2_get_enemy_data_entry` |
| `item_effect_entry.md` | CH01 待命快照，以道具效果表的全部 215 個道具編號各直接呼叫一次 | `fd2_get_item_effect_entry` |
| `chapter_intro_metadata_entry.md` | CH01 待命快照，以 `CH02`、`CH06`、`CH14`、`CH23`、`CH27` 各直接呼叫一次 | `fd2_get_chapter_intro_metadata_entry` |
| `job_allowed_items_entry.md` | CH01 待命快照，以職業可裝備道具表的五個職業編號（0、1、0x0E、0x0F、0x1C）各直接呼叫一次 | `fd2_get_job_allowed_items_table_entry` |
| `spell_effect_entry.md` | CH01 待命快照，以法術效果表的全部 36 個法術編號各直接呼叫一次 | `fd2_get_spell_effect_entry` |
| `cutscene_event_script.md` | CH01 待命快照，以過場事件 0、10、24、84、105 各直接呼叫一次 | `fd2_get_cutscene_event_script` |
| `cinematic_playback.md` | CH02 待命快照，以 ANI.DAT 的三段動畫當畫格資料緩衝區，呼叫 `fd2_play_ani_file_animation_sequence` 兩次、`fd2_load_and_fade_in_cinematic_image` 兩次、`fd2_play_palette_fade_to_black` 一次；檔案 I/O 與解碼器設為 `stub` | `fd2_play_ani_file_animation_sequence`、`fd2_load_and_fade_in_cinematic_image`、`fd2_play_palette_fade_to_black` |
| `tile_blit_24x24_remap.md` | CH02 待命快照，以 FDSHAP.DAT 圖塊表 7 的 4 個圖塊與 4 張換色表直接呼叫 | `fd2_tile_blit_24x24_remap` |
| `rle_blit_with_palette_remap.md` | CH02 待命快照，以 BG.DAT 五張、TAI.DAT 五張真實圖像與 10 張換色表直接呼叫，照施法演出的座標與列距 | `fd2_rle_blit_with_palette_remap` |
| `rle_blit_sprite.md` | CH02 待命快照，以 BG.DAT 五張、TAI.DAT 五張真實圖像直接呼叫，每張以原色、剪影（0x21）、疊色（0x820／0x2B0）三種模式各一次，照施法演出的座標與列距 | `fd2_rle_blit_sprite` |
| `advance_rng_state.md` | CH01 待命快照，從快照中的種子連續呼叫 8 次 | `fd2_advance_rng_state` |
| `stride_sprite_blit.md` | CH02 待命快照，以對話框精靈表的九張圖（一般、全部透明、高 16）直接呼叫，畫到工作區（列距 0x1C8）與測試緩衝區（列距 0x140） | `fd2_blit_sprite_with_stride_setup`、`fd2_blit_sprite_with_stride_loop` |
| `raw_sprite_blit.md` | CH02 待命快照，以介面精靈表中這個函式真正畫的十張圖（對話框框線與底、提示箭頭、HP 條、陣營旗、狀態圖示、道具框、數值標籤，涵蓋每一種寬高）直接呼叫，畫到工作區（列距 0x1C8）與測試緩衝區（列距 0x140） | `fd2_blit_sprite_raw_with_header` |
| `screen_block_save.md` | CH02 待命快照，以快照畫面中遊戲的三種區塊尺寸（24 × 20、24 × 16、0x136 × 0x56）直接呼叫 | `fd2_save_screen_block_to_buffer`、`fd2_save_block_loop` |
| `battle_reset_tile_transient_state.md` | 2、9、16、23、30 章待命快照與 CH02 顯示移動範圍快照，以遊戲自己的 tile map 各呼叫一次 | `fd2_battle_reset_tile_transient_state` |
| `blit_glyph_1bpp_with_outline.md` | CH02 待命快照，以遊戲已載入的字模表直接呼叫 19 次（背景 0x4A 畫字形 0～10、181、342、370、557，背景 0 畫字形 1、10、370、557） | `fd2_blit_glyph_1bpp_with_outline` |
| `tile_blit_24x24_with_tint_offset.md` | CH02 待命快照，以 FDICON.B24 六張真實精靈直接呼叫，列距 0x1C8，色帶起點與旋轉量取呼叫者會傳的值 | `fd2_tile_blit_24x24_with_tint_offset` |
| `tile_blit_24x24_with_remap_table.md` | CH02 待命快照，以 FDSHAP.DAT 六章圖塊表中蓋住角色的 9 張圖塊圖像與 9 張換色表直接呼叫，列距 0x1C8 | `fd2_tile_blit_24x24_with_remap_table` |
| `tile_blit_24x24_solid_color.md` | CH02 待命快照，以 FDICON.B24 的六張真實精靈直接呼叫，列距 0x1C8 與 0x140 | `fd2_tile_blit_24x24_solid_color` |
| `tile_blit_24x24_dimmed_grayscale.md` | CH02 待命快照，以 FDICON.B24 六張真實精靈直接呼叫，列距 0x1C8 與 0x140 | `fd2_tile_blit_24x24_dimmed_grayscale` |
| `tile_blit_24x24_with_dialog_bg_fill.md` | CH01 待命快照，以 FDICON.B24 中 9 張頭像快取會用到的角色圖示（頭像的第 0～2 張）直接呼叫，列距 0x140 | `fd2_tile_blit_24x24_with_dialog_bg_fill` |
| `tile_blit_24x24_passthrough.md` | CH02 待命快照，以 FDICON.B24 六張真實精靈直接呼叫，列距 0x1C8，其中四種命令都有的一張另以列距 0x140 與 0x18 各呼叫一次 | `fd2_tile_blit_24x24_passthrough` |
| `read_bios_midnight_tick.md` | CH01 待命快照，直接連續呼叫 4 次 | `fd2_read_bios_midnight_tick` |
| `clear_keyboard_buffer.md` | CH01 待命快照，從快照中的 BIOS 鍵盤緩衝區指標直接連續呼叫 4 次 | `fd2_clear_keyboard_buffer` |
| `screen_block_restore.md` | CH02 待命快照，先以 `fd2_save_screen_block_to_buffer` 存下快照畫面中遊戲的三種區塊尺寸（24 × 20、24 × 16、0x136 × 0x56），再以同一個表面還原 | `fd2_restore_screen_block_from_buffer`、`fd2_restore_block_loop` |
| `palette_cycle_anim.md` | CH01 待命快照，以 `bda` 與 `set` 把 tick、上一次的 tick、畫格索引寫成 7 組真實值（提早返回、前進、前進並歸 0、16 位元進位、午夜歸零）直接呼叫，其中一組連呼兩次，共 8 次 | `fd2_update_palette_cycle_anim` |
| `blit_battle_view_mosaic.md` | CH02 待命快照，以工作區為來源、測試緩衝區為目的，以呼叫者會傳的全部 17 個方塊邊長（1～0x11）直接呼叫 | `fd2_blit_battle_view_mosaic` |
| `per_row_offset_blit.md` | CH10 待命快照，以遊戲的靜態背景與動畫背景緩衝區直接呼叫五次（起始索引取快照中的畫格索引與 0、1、7、15） | `fd2_blit_buffer_with_per_row_offset` |
| `composite_all_chars_overlay.md` | 30 章待命快照，各呼叫兩次 `fd2_composite_all_chars_overlay()`，第二次之前把 0 號單位標成死亡；兩個繪圖函式設為 `stub` | `fd2_composite_all_chars_overlay` |
| `paint_cursor_overlay_pattern.md` | CH01 待命快照，以 `set` 把游標疊圖模式依序寫成 0～7、9、11 直接呼叫（六種模式與不畫的值各走一次） | `fd2_paint_cursor_overlay_pattern` |
| `wait_input_with_status_panel_repaint.md` | CH01 待命快照，以 `bda` 與 `set` 寫入鍵盤緩衝區指標、tick 與游標畫面欄，直接呼叫四次（已經有鍵、面板放右側與左側各重畫一次、同一個 tick 不重畫）；繪圖與調色盤函式設為 `stub`，由替身的效果放入一個鍵 | `fd2_wait_input_with_status_panel_repaint` |
| `paint_char_sprite_at_world_pos.md` | 30 章待命快照，以 `bda` 與 `set` 固定 tick 與畫格計數後，由疊圖函式、四個行走函式與直接呼叫驅動，另把視窗移到第 10 章的兩個麻痺單位；兩個繪圖函式設為 `stub` | `fd2_paint_char_sprite_at_world_pos` |
| `paint_status_panel_layer_left.md` | CH01 待命快照，以測試緩衝區直接呼叫 11 次（停住與滑動各畫格的位移、0 與 -1、每列長度 0，以及來源在目的之前） | `fd2_paint_status_panel_layer_left` |
| `slide_panel_up_partial_step.md` | CH01 待命快照，以快照的畫面為來源、測試緩衝區為目的，以呼叫者會傳的全部 7 個頂列（0x5E～0xBE）直接呼叫 | `fd2_slide_panel_up_partial_step` |
| `slide_panel_down_step.md` | CH02 待命快照，呼叫 `fd2_dialog_open_speaker_portrait(0)` 滑入 6 格、`fd2_close_battle_dialog_with_slide_out()` 滑出 5 格；讀檔與戰場重畫設為 `stub` | `fd2_slide_panel_down_step` |
| `slide_panel_step_bottom_small.md` | CH01 待命快照，以測試緩衝區為來源、遊戲工作區為目的，以畫格索引 0～0xD 直接呼叫（呼叫者只傳 0～0xB） | `fd2_slide_panel_step_bottom_small` |
| `chapter_24_end.md` | CH24 待命快照，呼叫一次 `fd2_chapter_24_end()`；顯示對話與重畫戰場的函式設為 `stub` | `fd2_chapter_24_end` |
| `slide_panel_step_bottom_main.md` | CH02 待命快照，以測試緩衝區當來源，畫格 0～11 各直接呼叫一次 | `fd2_slide_panel_step_bottom_main` |
| `spell_selection_menu_main.md` | CH02 待命快照，對學會一個法術的 1 號單位直接呼叫一次，選第一個法術、確認目標並施放；讀鍵、選目標、施法演出與戰場重畫設為 `stub` | `fd2_spell_selection_menu_main` |
| `open_char_status_screen.md` | CH02 待命快照，對沒有學會法術的 0 號與學會法術的 1 號單位各直接呼叫一次；讀檔、讀鍵、音效與兩個繪圖函式設為 `stub` | `fd2_open_char_status_screen` |
| `paint_char_sprite_at_world_with_mode.md` | 第 1、2 章待命快照，以 `set` 固定畫格計數後，對視窗內外的單位以剪影與原色各直接呼叫一次，再讓 0 號單位左、上、右各走一格並寫入行走相位；兩個繪圖函式設為 `stub` | `fd2_paint_char_sprite_at_world_with_mode` |

`shared_epilogue.tsv` 是共用結尾的判斷者紀錄：原版與別的函式共用結尾、重建版卻有自己的結尾（或反過來多一條 `JMP`）的函式，每一處一列，附 asm 依據；計數規格以 `epilogue 函式` 套用。格式、判準與工具的核對見 `tools/timing/exceptions.md`「與別的函式共用的結尾」。

`register_move.tsv`是暫存器搬移的判斷者紀錄：同一句 C 在兩邊因暫存器配置而差一條 `MOV`、又找不到自然寫法重現原版的地方，每一處一列；計數規格以 `allocation 函式` 套用。條件與格式見 `tools/timing/exceptions.md`「多一條暫存器搬移」。

組語版的尾段合併（同一原始檔裡兩個組語版的結尾相同，編譯器把其中一個換成跳進另一個本體的 `JMP`）不在這裡另外記：紀錄是 `tests/asm_align/flow_exceptions.tsv` 的 `tailmerge` 列，計數規格以 `tailmerge 函式` 套用。見 `tools/timing/exceptions.md`「組語版的尾段合併」。

計時快照呼叫不到的函式從 `tools/state_snap/` 補拍的狀態快照出發；補拍規格與它們的情境列在 `snap/_index.md`。

執行：

```
python tools/timing/timing.py snap
python tools/timing/timing.py count tests/timing/save_crypt_buffer.md --sides orig,rebuild
python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md
python tools/timing/timing.py count tests/timing/close_settings_dialog_with_slide.md --sides orig,rebuild
```

## 手寫組語函式的規格

改成組語版的每個處理單位在這裡有一份規格（一組函式一份，檔名取它們共同的主題），並在上表加一列。格式見 `tools/timing/spec.md`「規格」。

- **追蹤每個成員**：單位的每個函式各有一行 `track`。原版沒有呼叫者、或只能經遊戲不會提供的輸入進入的成員不追蹤，在正文寫出引用鏈的 asm 位址（例如 `ani_decode.md` 中沒有任何畫格用到的 4 個區塊處理函式），送件時列為只做靜態 review。
- **輸入是遊戲的真實資料**：快照中的緩衝區、遊戲檔或真實存檔。不讀遊戲狀態的函式只用一張快照（`snapshots idle 1`）；兩種計時快照呼叫得到的，呼叫它所在的畫格函式或以快照中的資料直接呼叫，章數依輸入隨章變化的程度取；呼叫不到的從補拍快照出發。計數為 0 這類會跑到指令上限的輸入不放進規格。
- **驅動要走到每一條路徑**：命令 byte 的每種模式、每個分支、邊界（地圖邊緣、最後一列）都要有真實輸入涵蓋；真實資料沒有用到的路徑在正文寫明。
- **指紋**：決定執行路徑的輸入都要在指紋內，每個函式附 asm 理由。
  - 指標參數取它所指內容的雜湊（`argI:hLEN`），長度涵蓋最長的真實輸入，而且不讀過緩衝區的結尾；
  - 不影響路徑的參數與兩邊位址不同的指標寫 `argI:x`，理由寫明為什麼不影響；
  - 經暫存器傳遞的成員以 `reg:` 取入口的暫存器；
  - 路徑取決於無法以固定長度雜湊表示的記憶體（整張地圖、跨呼叫延續的串流游標）時用 `drv`、`seq`，並寫明為什麼兩邊同一序號的呼叫輸入相同。
- **兩邊快照不會相同的狀態**：函式的路徑取決於 BIOS 資料區（例如 tick 的 `0x46C`）或由計時器推進的遊戲全域時，快照中的值隨拍攝時刻而定、兩邊不同，同一個指紋在兩邊不會同時出現。由規格在驅動呼叫之前以 `bda 位址 byte...`、`set 名稱[+位移] byte...` 把它在兩邊寫成同一組值，每一條路徑一組；值取遊戲執行中會出現的真實值，正文依 asm 寫明每組值讓函式走哪一條路徑。這些全域仍以 `mem:` 放進指紋；BIOS 資料區沒有名稱、放不進指紋，由 `drv` 區分各組（兩邊同一個驅動呼叫之前寫的是同一組 bytes）。只用在兩邊快照本來就不會相同的狀態。
- **尾段合併**：單位的成員在 `tests/asm_align/flow_exceptions.tsv` 有 `tailmerge` 列、而且那條 `JMP` 會被規格執行到時，為該列的函式加一行 `tailmerge <函式>`，並在正文寫明是哪一條 `JMP`。不加，那個函式與計數包含它的呼叫者每次都差一條；加了卻沒被執行到，規格不通過。

樣板（實際的規格中，三個反引號寫在行首）：

    # <主題>的逐次呼叫計數

    <函式>（`src/<檔>`）<做什麼>。執行的指令只取決於<哪些輸入>（<asm 位址>）；<哪些參數不影響路徑>。

    <用哪張快照、為什麼；驅動呼叫哪些函式、輸入取自哪裡、涵蓋哪些路徑>

    指紋：

    | 函式 | 指紋 | 理由 |
    | --- | --- | --- |
    | `<函式>` | <取哪些輸入> | <asm 理由> |

    ```timing
    snapshots idle 1
    call <函式> <參數運算式>...
    track <函式> arg0:h<長度> arg1:v arg2:x
    tailmerge <函式>    # 只在這個函式有 tailmerge 列而且會被執行到時
    ```

實例：直接呼叫、輸入來自檔案的 `save_compute_checksum.md`；呼叫畫格函式的 `composite_battle_frame.md`；從補拍快照出發、含經暫存器傳遞的成員的 `dialog_pixel_blits.md`；以 `drv`、`seq` 指認的 `movement_range_floodfill.md`。

規格一律以正式建置計數（`--sides orig,rebuild`）：src/ 的每個手寫組語函式都有組語版。

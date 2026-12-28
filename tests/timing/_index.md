# tests/timing — 逐次呼叫計數的驗收規格

`tools/timing/timing.py count` 的輸入：手寫組語函式與時序敏感函式在原版與重建版上，相同輸入的每次呼叫，指令數與字串重複次數都要相等。它們是改動 src/ 後的時序關卡用的規格，什麼時候要跑見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「改動 src/ 後的驗證關卡」。規格的語法見 [`tools/timing/spec.md`](../../tools/timing/spec.md)，結果的讀法見 [`tools/timing/output.md`](../../tools/timing/output.md)。

每份規格的驅動呼叫、替身、指紋與涵蓋的路徑寫在它自己的正文。新增的規格要加進下表，沒有列出時 `tools/timing/test_timing.py` 會失敗。「起始快照」是執行規格之前要拍好的快照：章與狀態以 `timing.py snap` 拍，「補拍」的以 `tools/state_snap/state_snap.py take` 拍。

| 檔案 | 起始快照 | 追蹤的函式 |
| --- | --- | --- |
| `composite_battle_frame.md` | 30 章待命與顯示移動範圍 | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `composite_battle_tile_map.md` | 30 章待命與顯示移動範圍 | `fd2_composite_battle_tile_map` |
| `ani_decode.md` | CH01 待命 | `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` 與會被執行到的 6 個區塊處理函式 |
| `save_compute_checksum.md` | CH01 待命 | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | CH01 待命 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | CH01 待命 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍 `snap/battle_march_prompt.md` | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`、`fd2_decode_dialog_pixel_byte` |
| `restore_cross_menu_area_from_buffer.md` | 補拍 `snap/battle_field_menu.md` | `fd2_restore_cross_menu_area_from_buffer` |
| `open_cross_menu_with_slide.md` | 補拍 `snap/battle_field_menu.md` | `fd2_open_cross_menu_with_slide` |
| `close_cross_menu_with_slide.md` | 補拍 `snap/battle_field_menu.md` | `fd2_close_cross_menu_with_slide`、`fd2_restore_cross_menu_area_from_buffer` |
| `animate_dialog_page_advance_collapse.md` | 補拍 `snap/battle_march_prompt.md` | `fd2_animate_dialog_page_advance_collapse` |
| `dialog_yes_no_prompt_loop.md` | 補拍 `snap/battle_march_prompt.md` | `fd2_dialog_yes_no_prompt_loop` |
| `animate_money_increment.md` | 補拍 `snap/town_shop_menu.md` | `fd2_animate_money_increment` |
| `animate_party_addition_with_appear_effect.md` | CH01 待命 | `fd2_animate_party_addition_with_appear_effect` |
| `animate_town_menu_options_spread.md` | 補拍 `snap/town_shop_menu.md` | `fd2_animate_town_menu_options_spread` |
| `render_town_menu_panels.md` | 補拍 `snap/town_shop_menu_ch10.md` | `fd2_render_town_menu_panels` |
| `char_intro_slide_in.md` | CH02 待命 | `fd2_play_char_intro_slide_in_anim`、`fd2_blit_indexed_sprite` |
| `figani_char_intro.md` | CH02 待命 | `fd2_play_figani_char_intro_animation` |
| `animate_bg_scroll_left_transition.md` | CH02 待命 | `fd2_animate_bg_scroll_left_transition` |
| `cycle_sprite_anim_with_bg_frames.md` | CH02 待命 | `fd2_cycle_sprite_anim_with_bg_frames` |
| `animate_bg_scroll_right_transition.md` | CH02 待命 | `fd2_animate_bg_scroll_right_transition` |
| `blit_animated_tile_at_pos.md` | 30 章待命與顯示移動範圍 | `fd2_blit_animated_tile_at_pos` |
| `blit_scaled_tile_map_view.md` | CH02 待命 | `fd2_blit_scaled_tile_map_view` |
| `blit_scaled_town_picture.md` | CH02 待命 | `fd2_blit_scaled_town_picture` |
| `blit_24x24_at_window_relative_pos.md` | 30 章待命 | `fd2_blit_24x24_at_window_relative_pos` |
| `party_roster_grid.md` | 補拍 `snap/town_shop_menu_ch10.md` | `fd2_render_party_roster_grid` |
| `blit_money_digit_sprite.md` | 補拍 `snap/town_shop_menu.md` | `fd2_blit_money_digit_sprite` |
| `animate_combat_panels_open.md` | CH01 待命 | `fd2_animate_combat_panels_open` |
| `animate_money_decrement.md` | 補拍 `snap/town_shop_menu.md` | `fd2_animate_money_decrement` |
| `blit_rectangle.md` | CH01 待命 | `fd2_blit_rectangle` |
| `paint_status_panel_layer_right.md` | CH01 待命 | `fd2_paint_status_panel_layer_right` |
| `render_status_screen_slide_frame.md` | CH01 待命 | `fd2_render_status_screen_slide_frame` |
| `slide_panel_step_top_small.md` | CH01 待命 | `fd2_slide_panel_step_top_small` |
| `redraw_terrain_tiles_under_chars.md` | 30 章待命 | `fd2_redraw_terrain_tiles_under_chars` |
| `walk_step.md` | 30 章待命 | `fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、`fd2_walk_step_right` |
| `movement_range_floodfill.md` | CH02、CH09、CH16、CH23、CH30 待命 | `fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |
| `pathfind_to_destination.md` | CH02、CH09、CH16、CH23、CH30 待命 | `fd2_pathfind_to_destination`、`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path` |
| `load_save_and_init_engine.md` | CH02 待命 | `fd2_load_save_and_init_engine` |
| `dialog_scene.md` | CH02 待命 | `fd2_display_dialog_scene`、`fd2_play_dialog_open_animation` |
| `scroll_portrait_dialog_text.md` | CH02 待命 | `fd2_scroll_portrait_dialog_text_up_one_line` |
| `scroll_static_bg_down.md` | CH24 待命 | `fd2_scroll_map_bg_down_by_rows` |
| `status_screens.md` | CH02 待命 | `fd2_open_status_screen_with_slide_in`、`fd2_equip_unequip_inventory_menu`、`fd2_open_party_status_overview_screen`、`fd2_inventory_selection_modal_dispatch` |
| `slide_panel_step_left_main.md` | CH02 待命 | `fd2_slide_panel_step_left_main` |
| `slide_panel_step_right_main.md` | CH02 待命 | `fd2_slide_panel_step_right_main` |
| `tick_cast_anim_skyfire.md` | CH02 待命 | `fd2_tick_cast_anim_skyfire` |
| `spell_target_animations.md` | CH02 待命 | `fd2_animate_floating_damage_queue`、`fd2_animate_spell_impact_per_target` |
| `animate_spell_overlay_blink.md` | CH02 待命 | `fd2_animate_spell_overlay_blink` |
| `tick_cast_anim_death_curse.md` | CH02 待命 | `fd2_tick_cast_anim_death_curse` |
| `play_death_animation.md` | CH02 待命 | `fd2_play_death_animation_and_mark_dead` |
| `render_circle_anim_row.md` | CH02 待命 | `fd2_render_circle_anim_row` |
| `summon_anim_variant_c_radial.md` | CH02 待命 | `fd2_tick_cast_anim_thunderclap` |
| `animate_warp_portal_open_at.md` | CH02 待命 | `fd2_animate_warp_portal_open_at` |
| `render_filled_circle_band_anim.md` | CH02 待命 | `fd2_render_filled_circle_band_anim` |
| `animate_warp_light_fade_out.md` | CH02 待命 | `fd2_animate_warp_light_fade_out` |
| `animate_warp_light_rise.md` | CH02 待命 | `fd2_animate_warp_light_rise` |
| `cast_screen_wide_spell_with_fade.md` | CH27 待命 | `fd2_cast_screen_wide_spell_with_fade` |
| `spell_pre_cast_effects.md` | CH02 待命 | `fd2_play_variant_b_slide_pre_effect`、`fd2_play_rising_pre_cast_effect` |
| `open_tactical_overview_zoom.md` | CH02、CH08、CH14、CH24 待命 | `fd2_open_tactical_overview_zoom` |
| `animate_combat_hit_with_hp_drain.md` | CH27 待命 | `fd2_animate_combat_hit_with_hp_drain`、`fd2_render_combat_hp_bar_segments` |
| `animate_attack_hit_sequence.md` | CH12 待命 | `fd2_animate_attack_hit_sequence`、`fd2_get_attack_anim_pattern_for_weapon` |
| `attack_anim_pattern.md` | CH01 待命 | `fd2_get_attack_anim_pattern_for_weapon` |
| `spell_learning_entry.md` | CH01 待命 | `fd2_get_spell_learning_entry` |
| `char_growth_entry.md` | CH01 待命 | `fd2_get_char_growth_entry` |
| `play_class_promotion_cinematic.md` | CH02 待命 | `fd2_play_class_promotion_cinematic` |
| `play_spell_cast_sequence.md` | CH02 待命 | `fd2_play_spell_cast_sequence` |
| `play_spell_cast_sequence_miss.md` | CH02 待命 | `fd2_play_spell_cast_sequence` |
| `class_promotion.md` | CH01 待命 | `fd2_get_class_promotion_data_entry` |
| `char_base_entry.md` | CH01 待命 | `fd2_get_char_base_entry` |
| `movement_cost_table_for_job.md` | CH01 待命 | `fd2_get_movement_cost_table_for_job` |
| `enemy_data_entry.md` | CH01 待命 | `fd2_get_enemy_data_entry` |
| `item_effect_entry.md` | CH01 待命 | `fd2_get_item_effect_entry` |
| `chapter_town_metadata_entry.md` | CH01 待命 | `fd2_get_chapter_town_metadata_entry` |
| `job_allowed_items_entry.md` | CH01 待命 | `fd2_get_job_allowed_items_table_entry` |
| `spell_effect_entry.md` | CH01 待命 | `fd2_get_spell_effect_entry` |
| `cutscene_event_script.md` | CH01 待命 | `fd2_get_cutscene_event_script` |
| `cinematic_playback.md` | CH02 待命 | `fd2_play_ani_file_animation_sequence`、`fd2_load_and_fade_in_cinematic_image`、`fd2_play_palette_fade_to_black` |
| `tile_blit_24x24_remap.md` | CH02 待命 | `fd2_tile_blit_24x24_remap` |
| `rle_blit_with_palette_remap.md` | CH02 待命 | `fd2_rle_blit_with_palette_remap` |
| `rle_blit_sprite.md` | CH02 待命 | `fd2_rle_blit_sprite` |
| `advance_rng_state.md` | CH01 待命 | `fd2_advance_rng_state` |
| `stride_sprite_blit.md` | CH02 待命 | `fd2_blit_sprite_with_stride_setup`、`fd2_blit_sprite_with_stride_loop` |
| `raw_sprite_blit.md` | CH02 待命 | `fd2_blit_sprite_raw_with_header` |
| `screen_block_save.md` | CH02 待命 | `fd2_save_screen_block_to_buffer`、`fd2_save_block_loop` |
| `battle_reset_tile_transient_state.md` | CH02、CH09、CH16、CH23、CH30 待命；CH02 顯示移動範圍 | `fd2_battle_reset_tile_transient_state` |
| `blit_glyph_1bpp_with_outline.md` | CH02 待命 | `fd2_blit_glyph_1bpp_with_outline` |
| `tile_blit_24x24_with_tint_offset.md` | CH02 待命 | `fd2_tile_blit_24x24_with_tint_offset` |
| `tile_blit_24x24_with_remap_table.md` | CH02 待命 | `fd2_tile_blit_24x24_with_remap_table` |
| `tile_blit_24x24_solid_color.md` | CH02 待命 | `fd2_tile_blit_24x24_solid_color` |
| `tile_blit_24x24_dimmed_grayscale.md` | CH02 待命 | `fd2_tile_blit_24x24_dimmed_grayscale` |
| `tile_blit_24x24_with_dialog_bg_fill.md` | CH01 待命 | `fd2_tile_blit_24x24_with_dialog_bg_fill` |
| `tile_blit_24x24_passthrough.md` | CH02 待命 | `fd2_tile_blit_24x24_passthrough` |
| `read_bios_midnight_tick.md` | CH01 待命 | `fd2_read_bios_midnight_tick` |
| `clear_keyboard_buffer.md` | CH01 待命 | `fd2_clear_keyboard_buffer` |
| `screen_block_restore.md` | CH02 待命 | `fd2_restore_screen_block_from_buffer`、`fd2_restore_block_loop` |
| `palette_cycle_anim.md` | CH01 待命 | `fd2_update_palette_cycle_anim` |
| `blit_battle_view_mosaic.md` | CH02 待命 | `fd2_blit_battle_view_mosaic` |
| `per_row_offset_blit.md` | CH10 待命 | `fd2_blit_buffer_with_per_row_offset` |
| `composite_all_chars_overlay.md` | 30 章待命 | `fd2_composite_all_chars_overlay` |
| `paint_cursor_overlay_pattern.md` | CH01 待命 | `fd2_paint_cursor_overlay_pattern` |
| `wait_input_with_status_panel_repaint.md` | CH01 待命 | `fd2_wait_input_with_status_panel_repaint` |
| `paint_char_sprite_at_world_pos.md` | 30 章待命 | `fd2_paint_char_sprite_at_world_pos` |
| `paint_status_panel_layer_left.md` | CH01 待命 | `fd2_paint_status_panel_layer_left` |
| `slide_panel_up_partial_step.md` | CH01 待命 | `fd2_slide_panel_up_partial_step` |
| `slide_panel_down_step.md` | CH02 待命 | `fd2_slide_panel_down_step` |
| `slide_panel_step_bottom_small.md` | CH01 待命 | `fd2_slide_panel_step_bottom_small` |
| `chapter_24_end.md` | CH24 待命 | `fd2_chapter_24_end` |
| `slide_panel_step_bottom_main.md` | CH02 待命 | `fd2_slide_panel_step_bottom_main` |
| `spell_selection_menu_main.md` | CH20 待命 | `fd2_spell_selection_menu_main` |
| `open_char_status_screen.md` | CH02 待命 | `fd2_open_char_status_screen` |
| `paint_char_sprite_at_world_with_mode.md` | CH01、CH02 待命 | `fd2_paint_char_sprite_at_world_with_mode` |

其他檔案：

| 檔案 | 用途 |
| --- | --- |
| `snap/` | 計時快照呼叫不到的函式用的補拍規格與它們的情境，清單見 [`snap/_index.md`](snap/_index.md) |
| `shared_epilogue.tsv` | 判斷者紀錄：原版與別的函式共用結尾（以 `JMP` 進入，或不帶 `RET` 直接接上），重建版的結尾不同，兩邊因此差一條 `JMP` 的地方，規格以 `epilogue 函式` 套用 |
| `register_move.tsv` | 判斷者紀錄：同一句 C 因暫存器配置不同而差一條 `MOV` 的地方，規格以 `allocation 函式` 套用 |

這兩份紀錄的欄位、可以記錄的條件與工具的核對，以及記在 `tests/asm_align/flow_exceptions.tsv` 的第三種容許差別（組語版的尾段合併，以 `tailmerge 函式` 套用），見 [`tools/timing/exceptions.md`](../../tools/timing/exceptions.md)。

執行的例子（前兩行用計時快照，後兩行用補拍快照；只用補拍快照的規格也要先 `snap` 過一次）：

```
python tools/timing/timing.py snap --chapters 1
python tools/timing/timing.py count tests/timing/save_crypt_buffer.md --sides orig,rebuild
python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md
python tools/timing/timing.py count tests/timing/close_cross_menu_with_slide.md --sides orig,rebuild
```

## 手寫組語函式的規格

src/ 的每個手寫組語函式都有組語版，規格以正式建置計數（`--sides orig,rebuild`）。每個處理單位在這裡有一份規格（一組函式一份，檔名取它們共同的主題），並在上表加一列；全部成員都不能追蹤的單位沒有規格（例如原版沒有任何引用的 `fd2_noop_ret_pad`）。

- **追蹤每個成員**：單位的每個函式各有一行 `track`。原版沒有呼叫者、或只能經遊戲不會提供的輸入進入的成員不追蹤，在正文寫出引用鏈的 asm 位址（例如 `ani_decode.md` 中 ANI.DAT 沒有任何畫格用到的 4 個區塊處理函式），送件時列為只做靜態 review。
- **輸入是遊戲的真實資料**：快照中的緩衝區、遊戲檔或真實存檔。不讀遊戲狀態的函式只用一張快照（例如 `snapshots idle 1`）；兩種計時快照呼叫得到的，呼叫它所在的畫格函式或以快照中的資料直接呼叫，章數依輸入隨章變化的程度取；呼叫不到的以真實資料直接呼叫，需要遊戲其他情境的資料時從補拍快照出發。計數為 0 這類會跑到指令上限的輸入不放進規格。
- **驅動要走到每一條路徑**：命令 byte 的每種模式、每個分支、邊界（地圖邊緣、最後一列）都要有真實輸入涵蓋；真實資料沒有用到的路徑在正文寫明。
- **指紋**：決定執行路徑的輸入都要在指紋內，每個函式附 asm 理由。
  - 指標參數取它所指內容的雜湊（`argI:hLEN`），長度涵蓋最長的真實輸入，而且不讀過緩衝區的結尾；
  - 不影響路徑的參數與兩邊位址不同的指標寫 `argI:x`，理由寫明為什麼不影響；
  - 經暫存器傳遞的成員以 `reg:` 取入口的暫存器；
  - 路徑取決於無法以固定長度雜湊表示的記憶體（整張地圖、跨呼叫延續的串流游標）時用 `drv`、`seq`，並寫明為什麼兩邊同一序號的呼叫輸入相同。
- **以 `bda`、`set` 寫入狀態**：函式的路徑取決於 BIOS 資料區（例如 tick 的 `0x46C`）或由計時器推進的遊戲全域時，快照中的值隨拍攝時刻而定、兩邊不同，同一個指紋在兩邊不一定同時出現；快照中的全域只走得到一部分路徑時，也要換成別的值。這兩種情形由規格在驅動呼叫之前以 `bda 位址 byte...`、`set 名稱[+位移] byte...` 在兩邊寫成同一組值，每一條路徑一組；值取遊戲執行中會出現的真實值，正文依 asm 寫明每組值讓函式走哪一條路徑，刻意取遊戲不會出現的邊界值時也要寫明。寫入的全域會決定被追蹤函式的路徑時，以 `mem:` 放進指紋，或以 `drv` 區分各組；BIOS 資料區沒有名稱、不能用 `mem:`，由 `drv` 區分（兩邊同一個驅動呼叫之前寫的是同一組 bytes）。
- **尾段合併**：單位的成員在 `tests/asm_align/flow_exceptions.tsv` 有 `tailmerge` 列、而且那條 `JMP` 會被規格執行到時，為該列的函式加一行 `tailmerge <函式>`，並在正文寫明是哪一條 `JMP`。不加，那個函式與計數包含它的呼叫者每執行一次那條 `JMP` 就差一條；加了卻沒被執行到，規格不通過。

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

實例：直接呼叫、輸入來自檔案的 `save_compute_checksum.md`；呼叫畫格函式的 `composite_battle_frame.md`；從補拍快照出發、含經暫存器傳遞的成員的 `dialog_pixel_blits.md`；以 `drv`、`seq` 指認的 `movement_range_floodfill.md`；以 `bda`、`set` 寫入狀態的 `palette_cycle_anim.md`。

時序敏感的一般 C 函式的規格也由判斷者寫在這裡，指紋同樣要附 asm 理由（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」）。

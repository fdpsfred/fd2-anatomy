# 法術指令的逐次呼叫計數

`fd2_spell_selection_menu_main(caster_idx)`（`src/spell/spellsel.c`，原版 0x1CFF0）讓一個單位選法術、選目標並施放，是時序敏感的一般 C 函式：法術清單滑入（0x1D097-0x1D0BC）與滑出（0x1D0DD-0x1D100）各 12 格，格與格之間沒有等待，動畫長度取決於每格合成與複製執行的指令數。

從 CH20 待命快照直接呼叫一次，施法者是 10 號單位索菲亞，會 9 種法術，清單的第一個是聖光彈（MP 消耗 24，施法者有 773）。按 Enter 選定這個法術，選目標時把游標移到一個敵人的格子並按確認，走完這條路徑後回傳 `SPELL_MENU_CAST`：

- 施法距離不是 0、不是傳送術也不是音速刃的一般法術那一支（0x1D2A6-0x1D334）；
- 呼叫 `fd2_play_spell_cast_sequence` 的那一支（0x1D423-0x1D444）；
- 收集死亡掉落的收尾（0x1D488-0x1D4AE）。快照中沒有死亡的單位，收集到 0 筆。

遊戲中呼叫這個函式時，戰場游標在施法者的格子，所以呼叫之前以 `set` 把游標寫成施法者的位置 (29, 36)。聖光彈的施法距離是 8、目標是敵人、只作用在游標所在的一格；距離 8 之內的敵人只有 27 號單位，在 (29, 28)。兩次 `fd2_compute_aoe_targets` 都找到它：第一次以施法者的格子為中心算施法範圍，第二次以選定的格子為中心算作用範圍。

用 CH20 是因為它同時符合兩個條件：玩家單位清單上的第一個法術在距離內有真正的目標，而且原版快照的 heap 還放得下 0x1D009、0x1D01B、0x1D028 的三塊 64000 bytes（不夠時 CRT 以 INT 31h 要記憶體，模擬器不能執行）。

沒有走到的路徑：在清單按 Esc（0x1D149）、傳送術（0x1D1B0-0x1D282）、音速刃（0x1D339-0x1D364）、施法距離為 0（0x1D366-0x1D3B4）、取消選目標（0x1D3C9-0x1D3EE）、經處理函式表施放的法術（編號 0x09～0x17、0x19～0x1B，0x1D446-0x1D483）、編號 0x18 與大於 0x1B 的法術進入施法演出的判斷（0x1D419-0x1D421）、`fd2_spell_select_input_loop` 回傳 0 而再呼叫一次（0x1D0DB），以及它裡面 MP 不足時按 Enter（0x1D6A6）與 Enter 以外的按鍵。

照常執行並計入的有：

- 選單：`fd2_spell_select_input_loop`、`fd2_build_usable_spell_list`、`fd2_draw_spell_selection_list`；
- 靜態版面與文字：`fd2_render_status_screen_static_layout`、`fd2_assemble_dialog_frame_layered`、`fd2_render_full_char_stat_panel`、`fd2_display_dialog_scene`；
- 滑動的畫格：`fd2_render_status_screen_slide_frame` 與它呼叫的 `fd2_paint_status_panel_layer_left`、`fd2_paint_status_panel_layer_right`、`fd2_slide_panel_up_partial_step`；
- 目標與收尾：`fd2_compute_aoe_targets`、`fd2_battle_reset_tile_transient_state`、`fd2_collect_pending_death_drops`；
- `malloc`、`free`、`memmove`，以及上面各函式呼叫的其他函式（下表的除外）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 靜態版面用它讀單位的肖像，要做檔案 I/O；呼叫者取回傳資源的第 1 個 byte 當位移，畫出那裡的圖（0x17F28、0x17F35） |
| `fd2_wait_for_input_dialog_with_blink` | 回傳 0x1C | `fd2_spell_select_input_loop` 以它讀鍵（0x1D569），回傳值是掃描碼；0x1C 是 Enter，施法者的 MP 足夠時選定游標所在的法術 |
| `fd2_wait_for_action_target_input` | 回傳 1，並把游標的地圖座標寫成 (29, 28) | 選目標的等待迴圈（0x1D2E3），由按鍵離開；1 是確認（`TARGET_RESULT_CONFIRMED`）。遊戲中游標在這個迴圈移到目標上，範圍內有目標時按確認才會離開（0x1174C-0x11769） |
| `fd2_composite_battle_frame`、`fd2_play_spell_cast_sequence`、`fd2_play_death_animation_and_mark_dead`、`fd2_process_battle_drop_entries` | 無 | 戰場重畫、施法演出、死亡動畫與掉落對話；都在選單關閉之後呼叫，回傳值不讀（0x1D3FF、0x1D43C、0x1D497、0x1D4A9） |
| `fd2_blit_sheet_sprite_at_offset`、`fd2_render_hp_or_mp_bar_proportional` | 無 | 只寫像素的繪圖函式；都只在滑動的畫格迴圈之外，畫靜態版面與法術清單時被呼叫 |

套用的紀錄：`fd2_build_usable_spell_list` 的共用結尾（0x1C2D5）、`fd2_compute_aoe_targets` 的共用結尾（0x149F3）、`fd2_display_dialog_scene` 的共用結尾（0x164E3）、`fd2_assemble_dialog_frame_layered` 的暫存器搬移（0x16900）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_spell_selection_menu_main` | `caster_idx` 的值 | 唯一的參數，法術清單與能力值由它決定。其他影響路徑的輸入兩邊相同：快照的單位資料、地圖與游標位置相同，按鍵由替身固定，畫格數固定 |

```timing
snapshots idle 20
dat fd2_game_files/DATO.DAT 0 buf1
# the cursor on the caster's tile; the confirmed target is the enemy 8 tiles above
set data_fd2_battle_cursor_world_x 0x1D 0x00 0x00 0x00
set data_fd2_battle_cursor_world_y 0x24 0x00 0x00 0x00
call fd2_spell_selection_menu_main 10
stub fd2_load_dat_resource eax=buf1
stub fd2_wait_for_input_dialog_with_blink eax=0x1C
stub fd2_wait_for_action_target_input eax=1 &data_fd2_battle_cursor_world_x=1D000000 &data_fd2_battle_cursor_world_y=1C000000
stub fd2_composite_battle_frame
stub fd2_play_spell_cast_sequence
stub fd2_play_death_animation_and_mark_dead
stub fd2_process_battle_drop_entries
stub fd2_blit_sheet_sprite_at_offset
stub fd2_render_hp_or_mp_bar_proportional
track fd2_spell_selection_menu_main arg0:v
epilogue fd2_build_usable_spell_list
epilogue fd2_compute_aoe_targets
epilogue fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```

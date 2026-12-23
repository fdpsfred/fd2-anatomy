# 法術指令的逐次呼叫計數

`fd2_spell_selection_menu_main(caster_idx)`（`src/spell/spellsel.c`，原版 0x1CFF0）讓一個單位選法術、選目標並施放，是時序敏感的一般 C 函式：開啟法術清單的滑入（0x1D097-0x1D0BC）與關閉的滑出（0x1D0DD-0x1D100）各 12 格，格與格之間沒有等待，動畫長度取決於每格合成與複製執行的指令數。

從 CH02 待命快照直接呼叫一次，施法者是 1 號單位（學會一個法術）。按 Enter 選定清單的第一個法術，選目標時按確認，走完施法距離不是 0、不是傳送術也不是音速刃的一般法術那一支（0x1D2A6-0x1D334）、`fd2_play_spell_cast_sequence` 那一支（0x1D423-0x1D444）與死亡掉落的收尾，回傳 `SPELL_MENU_CAST`。

照常執行並計入的有 `fd2_spell_select_input_loop`、`fd2_build_usable_spell_list`、`fd2_draw_spell_selection_list`、`fd2_render_status_screen_static_layout`、`fd2_render_status_screen_slide_frame` 與三個面板函式、`fd2_compute_aoe_targets`、`fd2_battle_reset_tile_transient_state`、`fd2_collect_pending_death_drops`，以及 `malloc`、`free`、`memmove`。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 靜態版面讀單位的肖像，要做檔案 I/O；函式取回傳資源的第 1 個 byte 當位移後畫出（0x17F28、0x17F35） |
| `fd2_wait_for_input_dialog_with_blink` | 回傳 0x1C | `fd2_spell_select_input_loop` 以它讀鍵（0x1D569），回傳值是掃描碼；0x1C 是 Enter，施法者的 MP 足夠時選定游標所在的法術 |
| `fd2_wait_for_action_target_input` | 回傳 1 | 選目標的等待迴圈（0x1D2E3），由按鍵離開；1 是確認（`TARGET_RESULT_CONFIRMED`）。游標留在施法者的格子 |
| `fd2_composite_battle_frame`、`fd2_play_spell_cast_sequence`、`fd2_play_death_animation_and_mark_dead`、`fd2_process_battle_drop_entries` | 無 | 戰場重畫、施法演出與掉落對話，屬於別的單位；都在選單關閉之後呼叫，回傳值不讀（0x1D3FF、0x1D43C、0x1D497、0x1D4A9） |
| `fd2_play_sfx_with_handle`、`fd2_clear_keyboard_buffer` | 無 | 音效驅動與鍵盤緩衝區；不影響路徑 |
| `fd2_blit_sheet_sprite_at_offset`、`fd2_render_hp_or_mp_bar_proportional` | 無 | 屬於別的單位的繪圖函式；只寫像素，都只在畫格迴圈之外畫靜態版面與法術清單時被呼叫 |

套用的紀錄：`fd2_build_usable_spell_list` 的共用結尾（0x1C2D5）、`fd2_compute_aoe_targets` 的共用結尾（0x149F3）、`fd2_display_dialog_scene` 的共用結尾（0x164E3）、`fd2_assemble_dialog_frame_layered` 的暫存器搬移（0x16900）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_spell_selection_menu_main` | `caster_idx` 的值 | 唯一的參數；法術清單與數值由它決定，兩邊快照的單位資料相同，讀到的鍵由效果固定，畫格數固定 |

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_spell_selection_menu_main 1
stub fd2_load_dat_resource eax=buf1
stub fd2_wait_for_input_dialog_with_blink eax=0x1C
stub fd2_wait_for_action_target_input eax=1
stub fd2_composite_battle_frame
stub fd2_play_spell_cast_sequence
stub fd2_play_death_animation_and_mark_dead
stub fd2_process_battle_drop_entries
stub fd2_play_sfx_with_handle
stub fd2_clear_keyboard_buffer
stub fd2_blit_sheet_sprite_at_offset
stub fd2_render_hp_or_mp_bar_proportional
track fd2_spell_selection_menu_main arg0:v
epilogue fd2_build_usable_spell_list
epilogue fd2_compute_aoe_targets
epilogue fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```

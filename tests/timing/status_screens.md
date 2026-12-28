# 狀態畫面與部隊總覽的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `src/ui_menu/status.c` 的三個入口：

- `fd2_equip_unequip_inventory_menu(0)`：開 0 號單位的裝備選單，按 Esc 離開。它先呼叫 `fd2_open_status_screen_with_slide_in(0)`（一併追蹤）：配置三塊 64000 byte 的畫面緩衝區（CRT 的 `malloc` 在快照的 heap 中配置得出來，照常執行）、畫靜態版面（`fd2_render_status_screen_static_layout`、`fd2_render_full_char_stat_panel`、`fd2_render_inventory_item_grid`）、12 格滑入；選單讀到 Esc 後 12 格滑出、釋放三塊緩衝區。
- `fd2_open_party_status_overview_screen()`：部隊總覽 12 格滑入，等待迴圈執行一次就讀到有鍵，再 12 格滑出。
- `fd2_inventory_selection_modal_dispatch(0, 0)` 與 `(0, 1)`：開 0 號單位的背包選取畫面，按 Esc 取消。同樣先呼叫 `fd2_open_status_screen_with_slide_in(0)`，取消後 12 格滑出、釋放三塊緩衝區。

時序敏感的是滑入與滑出的畫格迴圈，格與格之間都沒有等待：`fd2_open_status_screen_with_slide_in` 的滑入（0x17EBD 的呼叫與 0x17EC8 的迴圈測試）、`fd2_equip_unequip_inventory_menu` 的滑出（0x1C0F9）、`fd2_inventory_selection_modal_dispatch` 的滑出（0x1B98A）與部隊總覽的滑入（0x1B2E9）和滑出（0x1B3EA）。

照常執行並計入的有：四個被追蹤的函式、`fd2_inventory_grid_input_step`、上面三個畫靜態版面的函式、`fd2_render_party_status_overview_content`、`fd2_display_dialog_scene`（畫單位、種族、職業與道具的名稱，以及部隊總覽的勝敗條件）、`fd2_assemble_dialog_frame_layered`、`fd2_blit_rectangle`、`fd2_dialog_sprite_blit_normal` 與它呼叫的 `fd2_decode_dialog_pixel_byte`、`fd2_get_inventory_slot_item_id`（裝備選單在判斷是不是 Esc 之前就在 0x1C03A 呼叫它，取消時回傳值不被使用），以及 CRT 的 `memmove`、`memset`、`malloc`、`free`。手寫組語函式 `fd2_blit_glyph_1bpp_with_outline` 與查表的 `fd2_get_item_effect_entry` 也照常執行（組語版的指令數等於原版）；道具格的分支依單位真正帶的道具決定。

沒有走到的路徑：`fd2_inventory_grid_input_step` 的方向鍵與確認鍵（0x1BA42-0x1BB3E、0x1BB49-0x1BB77），以及它回傳 0 時兩個選單再讀一次鍵（0x1C031、0x1B968）；在裝備選單中確認道具之後的部分（0x1C04D-0x1C0D4）；`fd2_display_dialog_scene` 的文字控制碼（0x15FCD-0x1645A 的各段處理；這裡畫的文字都沒有控制碼）；畫面內容中，能力上升與異常狀態的顯示、敵方的旗標（0 號單位沒有異常狀態，也不是敵方）、0 號單位沒有帶的道具種類（0x1864D-0x186DC），以及第 17 章改用前一章失敗條件的分支（0x1B5B5-0x1B5C3）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`、`fd2_wait_one_bios_tick`（`marker`） | 無 | 等待函式；這份規格的驅動呼叫都沒有走到它們 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 0x17F28 讀單位的肖像，要做檔案 I/O，第 0 筆就是 0 號單位的肖像；回傳載入好的資源位址，函式取它的第 1 個 byte 當位移（0x17F35）後畫出 |
| `fd2_wait_for_input_dialog_with_blink` | 回傳 1 | `fd2_inventory_grid_input_step` 以它讀鍵，回傳值是掃描碼；1 是 Esc，選單回報取消（玩家開選單後按 Esc 的情形） |
| `fd2_check_keyboard_buffer_nonempty` | 回傳 1 | 部隊總覽的等待迴圈（0x1B2EE 起）有鍵就離開；1 是原函式在緩衝區有鍵時的回傳值。`fd2_display_dialog_scene` 每畫一個字也呼叫它（0x16486），有鍵時只把 `blink_flag` 參數清成 0，這裡傳入的本來就是 0 |
| `fd2_count_active_chars_for_team_filter` | 回傳 3 | 部隊總覽的三個人數；回傳值只當成要畫的數字傳給不執行的繪圖函式，不影響路徑 |
| `fd2_render_status_screen_slide_frame`、五個 `fd2_slide_panel_step_*` | 無 | 每一格實際搬像素的函式，計數由它們自己的規格負責；只寫畫面與緩衝區的像素 |
| `fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_tick_map_anim_phases`、`fd2_update_palette_cycle_anim` | 無 | 部隊總覽重畫戰場、推進地圖動畫與調色盤循環；工作量隨 BIOS tick 與動畫相位改變，兩邊快照的值不同 |
| `fd2_blit_indexed_sprite_rle`、`fd2_blit_sheet_sprite_at_offset`、`fd2_render_decimal_number_to_buffer`、`fd2_render_hp_or_mp_bar_proportional`、`fd2_render_number_white_when_full` | 無 | 繪圖函式，只寫像素，呼叫者不用它們的回傳值 |
| `fd2_clear_keyboard_buffer`、`fd2_play_sfx_with_handle` | 無 | 清鍵盤緩衝區與播放音效；呼叫者不用回傳值，不影響路徑 |

套用的紀錄：`fd2_open_party_status_overview_screen` 的共用結尾（0x1B418）、`fd2_display_dialog_scene` 的共用結尾（0x164E3）、`fd2_assemble_dialog_frame_layered` 的暫存器搬移（0x16900）。`fd2_equip_unequip_inventory_menu` 的結尾（0x1C13D）不套用：重建版的它同樣以一條 `JMP` 進入同一個檔中 `fd2_open_party_status_overview_screen` 的相同結尾，兩邊條數相等。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_open_status_screen_with_slide_in(char_idx)` | 參數的值、第幾個驅動呼叫 | 畫的是哪個單位由參數決定，滑入固定 12 格。三次呼叫的參數相同，但 CRT `malloc` 的指令數隨前面配置與釋放後的 heap 狀態改變，所以再以驅動呼叫的序號區分 |
| `fd2_equip_unequip_inventory_menu(char_idx)` | 參數的值 | 畫的是哪個單位由參數決定；讀到的鍵由效果固定，滑出固定 12 格 |
| `fd2_open_party_status_overview_screen()` | 第幾個驅動呼叫 | 沒有參數。等待迴圈在 BIOS tick 與 `EBP` 不同時重畫一次（0x1B2FE），`EBP` 是呼叫者留下的值；驅動呼叫時它是 0，所以只要快照的 tick 不是 0，兩邊就都會重畫 |
| `fd2_inventory_selection_modal_dispatch(char_idx, usable_only)` | 兩個參數的值 | 畫的是哪個單位由第 1 個參數決定；第 2 個參數（呼叫者傳 0 或 1）在 0x1B95A 原樣傳給 `fd2_inventory_grid_input_step`，那裡只在按確認時才看它（0x1BB49）；讀到的鍵由效果固定，滑出固定 12 格 |

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_equip_unequip_inventory_menu 0
call fd2_open_party_status_overview_screen
call fd2_inventory_selection_modal_dispatch 0 0
call fd2_inventory_selection_modal_dispatch 0 1
marker delay
marker fd2_wait_n_bios_ticks
marker fd2_wait_one_bios_tick
stub fd2_load_dat_resource eax=buf1
stub fd2_check_keyboard_buffer_nonempty eax=1
stub fd2_wait_for_input_dialog_with_blink eax=1
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_tick_map_anim_phases
stub fd2_update_palette_cycle_anim
stub fd2_slide_panel_step_bottom_main
stub fd2_slide_panel_step_bottom_small
stub fd2_slide_panel_step_left_main
stub fd2_slide_panel_step_right_main
stub fd2_slide_panel_step_top_small
stub fd2_count_active_chars_for_team_filter eax=3
stub fd2_play_sfx_with_handle
stub fd2_blit_indexed_sprite_rle
stub fd2_blit_sheet_sprite_at_offset
stub fd2_clear_keyboard_buffer
stub fd2_render_decimal_number_to_buffer
stub fd2_render_hp_or_mp_bar_proportional
stub fd2_render_number_white_when_full
stub fd2_render_status_screen_slide_frame
track fd2_open_status_screen_with_slide_in arg0:v drv
track fd2_equip_unequip_inventory_menu arg0:v
track fd2_open_party_status_overview_screen drv
track fd2_inventory_selection_modal_dispatch arg0:v arg1:v
epilogue fd2_open_party_status_overview_screen
epilogue fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```

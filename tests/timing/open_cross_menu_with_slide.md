# 戰場指令選單展開的逐次呼叫計數

`fd2_open_cross_menu_with_slide(sprite_groups, disabled_flags)`（`src/ui_menu/menucfg.c`，原版 0x1741C）是時序敏感的一般 C 函式：4 格展開動畫之間沒有任何等待，速度完全取決於執行的指令。它自己的路徑只有一個條件：游標格上有沒有單位（0x17539 與 −1 比較），有的話每格多呼叫一次 `fd2_paint_char_sprite_at_world_pos`；兩層迴圈都固定 4 次（0x17534、0x1757C）。

從補拍快照 `snap/battle_field_menu.md`（CH02 戰場，指令選單開著）直接呼叫兩次，兩個參數取自快照呼叫鏈上 `fd2_settings_menu_input_step` 那次呼叫的參數，也就是選單自己的兩個陣列（`frame:` 項）：

| 驅動呼叫 | 涵蓋 |
| --- | --- |
| 0 | 游標在快照中的第 21、14 格，格上沒有單位 |
| 1 | 游標移到左邊一格（地圖第 20、14 格，視窗第 10、1 格），0 號單位在這格：每格重畫這個單位 |

`fd2_tick_map_anim_phases`、`fd2_composite_battle_tile_map` 與 `fd2_paint_char_sprite_at_world_pos` 設為 `stub`，因為它們的路徑取決於 BIOS tick 與隨 tick 推進的全域，兩邊快照的值可能不同；`fd2_composite_all_chars_overlay` 逐一呼叫 `fd2_paint_char_sprite_at_world_pos`，所以也設為 `stub`。除了 `fd2_tick_map_anim_phases`，其他三個各有自己的計數規格。四個函式都沒有回傳值，沒有分支看它們的結果。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

其餘被呼叫的函式（播音效、地形資訊面板、備份與還原、上左右下四個選項精靈、整塊拷到畫面）照常執行並計入，其中有三處要注意：

- 快照中沒有可用的音效驅動（`data_fd2_audio_sfx_driver_available_flag` 是 0），`fd2_play_sfx_with_handle` 在第一個檢查（0x25AA4）就返回，播放音效的指令不在計數內。
- 游標的畫面 y 座標是 1，地形資訊面板不換邊（0x1AD2A、0x1AD48），換邊的兩段沒有執行到。
- 游標格上有單位時，地形資訊面板以 `data_fd2_graphics_ambient_anim_phase` 選單位的圖（0x1AE54-0x1AE6B），圖不同，指令數就不同。這個全域隨 tick 推進，兩邊快照的值不一定相同，所以驅動呼叫 1 之前以 `set` 在兩邊都寫成 0；驅動呼叫 0 的游標格上沒有單位，不讀它。

`epilogue`：游標格上有單位時，地形資訊面板畫完 HP 後原版以 0x1AEAC 的 `JMP` 進入共用的結尾，重建版是自己的結尾（`shared_epilogue.tsv`）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_open_cross_menu_with_slide(sprite_groups, disabled_flags)` | 兩個陣列各 16 bytes 的雜湊；游標的地圖座標與畫面座標 | 陣列決定四個選項各畫哪一個精靈（`sprite_groups[i] * 3 + disabled_flags[i] * 2`，0x174FB-0x17511）；地圖座標決定找不找得到單位（`fd2_find_char_at_cursor_pos`，0x17431）與地形資訊面板的內容；畫面座標決定四個選項精靈的位置（0x1743F-0x1746A） |

```timing
snapshot tests/timing/snap/battle_field_menu.md
call fd2_open_cross_menu_with_slide frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1
# the cursor on the tile of unit 0, one tile to the left
set data_fd2_battle_cursor_world_x 0x14 0x00 0x00 0x00
set data_fd2_battle_cursor_screen_x 0x0A 0x00 0x00 0x00
set data_fd2_graphics_ambient_anim_phase 0x00 0x00 0x00 0x00
call fd2_open_cross_menu_with_slide frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1
epilogue fd2_render_terrain_info_hud_panel
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_paint_char_sprite_at_world_pos
track fd2_open_cross_menu_with_slide arg0:h0x10 arg1:h0x10 mem:data_fd2_battle_cursor_world_x+0:4 mem:data_fd2_battle_cursor_world_y+0:4 mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4
```

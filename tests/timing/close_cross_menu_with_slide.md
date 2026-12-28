# 戰場指令選單收起的逐次呼叫計數

`fd2_close_cross_menu_with_slide(sprite_groups, disabled_flags)`（`src/ui_menu/menucfg.c`，原版 0x176B4）播放選單音效，再以 4 格動畫把上、左、右、下四個選項精靈往游標格收攏。玩家在選單中確認或取消後，`fd2_field_command_menu_loop` 就呼叫它（0x16FC1）。

從補拍快照 `snap/battle_field_menu.md`（CH02 戰場，指令選單開著，遊戲在 `fd2_settings_menu_input_step` 等鍵）直接呼叫兩次：第一次的游標在快照中的第 21、14 格，格上沒有單位；第二次的游標移到左邊一格（地圖第 20、14 格，視窗第 10、1 格），0 號單位在這格，每格動畫都重畫這個單位。兩個參數取自快照呼叫鏈上 `fd2_settings_menu_input_step` 那次呼叫的參數，也就是選單自己的兩個陣列（`frame:` 項，見 [`tools/timing/spec.md`](../../tools/timing/spec.md)「參數運算式」）。

每格動畫先以 `fd2_restore_cross_menu_area_from_buffer` 還原工作區中游標周圍的 3 × 3 格（0x177E4），再畫上四個選項精靈（0x17773），游標格上有單位時重畫這個單位（0x1778C），最後把整個戰場視窗拷到畫面（0x177B8）。4 格之後再還原一次工作區（0x177ED），並清空鍵盤緩衝區（0x177F2）。格與格之間沒有任何等待，所以不需要 `marker`。

重畫單位的 `fd2_paint_char_sprite_at_world_pos` 設為 `stub`：它依隨 tick 推進的動畫相位選圖，兩邊快照的相位可能不同；它沒有回傳值，自己的計數見 [`paint_char_sprite_at_world_pos.md`](paint_char_sprite_at_world_pos.md)。其餘被呼叫的函式照常執行並計入。快照中沒有可用的音效驅動，`fd2_play_sfx_with_handle` 在第一個檢查（0x25AA4）就返回，播放音效的指令不在計數內。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_close_cross_menu_with_slide(sprite_groups, disabled_flags)` | 兩個陣列各 16 bytes 的雜湊；游標的地圖座標與畫面座標 | 陣列決定四個選項各畫哪一個精靈（`sprite_groups[i] * 3 + disabled_flags[i] * 2`，0x17741-0x17759）；畫面座標決定精靈的位置（0x176E9-0x17713）。地圖座標決定有沒有單位要重畫（`fd2_find_char_at_cursor_pos` 的 0x12C36-0x12C44，0x17786） |
| `fd2_restore_cross_menu_area_from_buffer()` | 第幾個驅動呼叫、其中的第幾次呼叫 | 沒有參數；一次收起動畫呼叫它 5 次，以次序對應兩邊的同一次呼叫。它的路徑與計數見 [`restore_cross_menu_area_from_buffer.md`](restore_cross_menu_area_from_buffer.md) |

```timing
snapshot tests/timing/snap/battle_field_menu.md
call fd2_close_cross_menu_with_slide frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1
# the cursor on the tile of unit 0, one tile to the left
set data_fd2_battle_cursor_world_x 0x14 0x00 0x00 0x00
set data_fd2_battle_cursor_screen_x 0x0A 0x00 0x00 0x00
call fd2_close_cross_menu_with_slide frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1
stub fd2_paint_char_sprite_at_world_pos
track fd2_close_cross_menu_with_slide arg0:h0x10 arg1:h0x10 mem:data_fd2_battle_cursor_world_x+0:4 mem:data_fd2_battle_cursor_world_y+0:4 mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4
track fd2_restore_cross_menu_area_from_buffer drv seq
```

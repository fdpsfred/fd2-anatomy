# 戰場指令選單收起的逐次呼叫計數

從補拍快照 `snap/battle_field_menu.md`（CH02 戰場，指令選單開著，遊戲在 `fd2_settings_menu_input_step` 等鍵）呼叫一次 `fd2_close_settings_dialog_with_slide(sprite_groups, disabled_flags)`（`src/ui_menu/menucfg.c`）：選單選定後 `fd2_field_command_menu_loop` 的下一步。兩個參數取自快照呼叫鏈上 `fd2_settings_menu_input_step` 那次呼叫的參數，也就是選單自己的兩個陣列（`frame:` 項，`tools/timing/spec.md`「參數運算式」）。

收起動畫 4 格：每格以 `fd2_restore_dialog_area_from_buffer` 還原對話框區域、依兩個陣列選出四角的精靈畫上、重畫游標下的角色、整塊拷到畫面；之後再還原一次並清空鍵盤緩衝區。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_close_settings_dialog_with_slide(sprite_groups, disabled_flags)` | 兩個陣列各 16 bytes 的雜湊；游標的畫面座標 | 陣列決定四角各畫哪一個精靈（`sprite_groups[i] * 3 + disabled_flags[i] * 2`）；游標的畫面格決定四角的位置與要不要重畫角色（`fd2_find_char_at_cursor_pos`） |
| `fd2_restore_dialog_area_from_buffer()` | 第幾次呼叫 | 沒有參數；還原的區域與內容由開選單時存下的緩衝區決定，兩邊快照相同 |

```timing
snapshot tests/timing/snap/battle_field_menu.md
call fd2_close_settings_dialog_with_slide frame:fd2_settings_menu_input_step:0 frame:fd2_settings_menu_input_step:1
track fd2_close_settings_dialog_with_slide arg0:h0x10 arg1:h0x10 mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4
track fd2_restore_dialog_area_from_buffer seq
```

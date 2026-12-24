# 還原游標周圍 3 × 3 格的逐次呼叫計數

`fd2_restore_cross_menu_area_from_buffer()`（`src/dialog/dialog.c`，原版 0x17643）把 `data_fd2_cross_menu_area_backup_buffer` 的 0x48 列、每列 0x48 byte 搬回工作區中以游標為中心的 3 × 3 格。沒有參數；本體唯一的條件是 0x176AC 的 `CMP EBX,0x48`，迴圈固定 0x48 次，游標座標（0x1764F、0x17664）只用來算目的位址。計數含它呼叫的 memmove（0x373C4），其中的分支取決於來源與目的位址的先後與有沒有重疊（0x373D2-0x373DD）；備份緩衝區與工作區是兩塊各自配置的記憶體，不重疊。

從補拍快照 `snap/battle_field_menu.md`（CH02 戰場，指令選單開著，備份緩衝區是 `fd2_open_cross_menu_with_slide` 剛存下的內容）直接呼叫：先以快照中的游標格呼叫一次，再以 `set` 把游標移到戰場視窗的左上角（0, 0）與右下角（12, 7）各呼叫一次。兩個角落時區塊超出視窗一格，仍落在工作區內視窗四周的邊界中。

在 `fd2_close_cross_menu_with_slide` 的畫格迴圈中的呼叫，由 `close_settings_dialog_with_slide.md` 追蹤；那份規格也比較收起動畫函式本身的總數。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_restore_cross_menu_area_from_buffer` | `mem:data_fd2_battle_cursor_screen_x+0:4`、`mem:data_fd2_battle_cursor_screen_y+0:4` | 函式讀的全域中，除了兩個指標（兩邊的位址不同）就是這兩個座標；它們決定目的位址，不影響路徑 |

```timing
snapshot tests/timing/snap/battle_field_menu.md
call fd2_restore_cross_menu_area_from_buffer
set data_fd2_battle_cursor_screen_x 0x00 0x00 0x00 0x00
set data_fd2_battle_cursor_screen_y 0x00 0x00 0x00 0x00
call fd2_restore_cross_menu_area_from_buffer
set data_fd2_battle_cursor_screen_x 0x0C 0x00 0x00 0x00
set data_fd2_battle_cursor_screen_y 0x07 0x00 0x00 0x00
call fd2_restore_cross_menu_area_from_buffer
track fd2_restore_cross_menu_area_from_buffer mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4
```

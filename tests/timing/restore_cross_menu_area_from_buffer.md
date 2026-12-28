# 還原游標周圍 3 × 3 格的逐次呼叫計數

`fd2_restore_cross_menu_area_from_buffer()`（`src/dialog/dialog.c`，原版 0x17643）把 `data_fd2_cross_menu_area_backup_buffer` 的 0x48 列、每列 0x48 byte 搬回工作區中以游標為中心的 3 × 3 格。它沒有參數；本體唯一的條件是 0x176AC 的 `CMP EBX,0x48`，迴圈固定 0x48 次，游標座標（0x1764F、0x17664）只用來算目的位址。

計數含它呼叫的 `__CHK`（0x17648）與每列一次的 `memmove`（0x1769D 呼叫 0x373C4）。`memmove` 的分支取決於來源與目的位址的先後與有沒有重疊（0x373D2-0x373DD）。備份緩衝區與工作區是兩塊各自配置的記憶體，不重疊，所以都由前往後搬；但是來源位址比目的位址低時，每列會多執行 0x373D8-0x373DD 的 3 條指令。快照中原版的備份緩衝區在工作區之後，不會執行這 3 條。如果兩邊的計數剛好差 216 條（0x48 列、每列 3 條），先檢查這兩塊記憶體在兩邊快照中的先後是否不同，再檢查函式的寫法。

從補拍快照 `snap/battle_field_menu.md`（CH02 戰場，指令選單開著）直接呼叫 3 次。備份緩衝區的內容是 `fd2_open_cross_menu_with_slide` 開選單時，在 0x174E7 呼叫 `fd2_backup_cross_menu_area_to_buffer` 存下的。

| 驅動呼叫 | 游標在戰場視窗中的格 | 涵蓋 |
| --- | --- | --- |
| 0 | 快照中的（11, 1） | 區塊完全在視窗內 |
| 1 | 以 `set` 移到左上角（0, 0） | 區塊往左、往上各超出視窗一格 |
| 2 | 以 `set` 移到右下角（12, 7） | 區塊往右、往下各超出視窗一格 |

視窗是 13 × 8 格，游標走到地圖的左上角與右下角時就在後兩格。工作區在視窗四周各有 3 格的邊界，所以超出視窗的部分仍在工作區內。

遊戲中的呼叫都在選單的滑動動畫裡：`fd2_open_cross_menu_with_slide` 每格一次（0x175A0），`fd2_close_cross_menu_with_slide` 每格一次（0x177E4）、迴圈結束後再一次（0x177ED）。收起動畫中的呼叫由 `close_cross_menu_with_slide.md` 追蹤；展開動畫中的呼叫計入 `open_cross_menu_with_slide.md` 追蹤的 `fd2_open_cross_menu_with_slide`。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_restore_cross_menu_area_from_buffer` | `mem:data_fd2_battle_cursor_screen_x+0:4`、`mem:data_fd2_battle_cursor_screen_y+0:4` | 函式讀的全域是這兩個座標與兩個指標（0x17658、0x17694）。座標決定目的位址，不影響路徑，用來區分 3 次驅動呼叫；指標在兩邊的位址不同，不放進指紋 |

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

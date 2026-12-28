# tests/timing/restore_cross_menu_area_from_buffer.md

判斷者：agent
commit：007571ad8

## L3-3 1:08491e6a6121

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 把備份緩衝區的 0x48 列、每列 0x48 byte 搬回工作區中以游標為中心的 3 × 3 格 | ghidra 0x1764F-0x176AF fd2_restore_cross_menu_area_from_buffer；src src/dialog/dialog.c:730-745 fd2_restore_cross_menu_area_from_buffer；run 以 Unicorn 對原版的補拍快照執行規格的 3 個驅動呼叫：各呼叫 `memmove` 72 次，目的區域的內容與緩衝區相同 | 保留 |  |
| 沒有參數，本體唯一的條件固定跑 0x48 次，游標座標只用來算目的位址 | ghidra 0x1764F-0x17681, 0x176AC-0x176AF fd2_restore_cross_menu_area_from_buffer | 保留 |  |

## L5-5 1:61e8154daf18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數含 `__CHK` 與每列一次的 `memmove` | ghidra 0x17648, 0x1769D fd2_restore_cross_menu_area_from_buffer；repo tools/timing/output.md | 修改 | 原文只寫 `memmove`，漏了入口的 `__CHK` |
| `memmove` 的分支取決於位址的先後與重疊；兩塊記憶體各自配置，不重疊 | ghidra 0x373D2-0x373DD memmove；ghidra 0x175CC-0x175D9 fd2_backup_cross_menu_area_to_buffer；ghidra 0x25D4F main；src src/life/main.c:119 main | 保留 |  |
| 來源在前時每列多 3 條指令；快照中備份緩衝區在工作區之後；整次相差 216 條 | ghidra 0x373D6-0x373DD memmove；run 以 Unicorn 對原版的補拍快照執行規格的 3 個驅動呼叫：工作區在 0x246018-0x26B698、備份緩衝區在 0x26C018，每次 2920 條指令，把緩衝區改放到工作區之前再執行，每次 3136 條，差 216 條 | 修改 | 新增；原文只說不重疊，看起來像分支不影響計數，其實兩塊記憶體的先後會讓指令數不同 |

## L7-7 1:818acbcb0144

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從補拍快照直接呼叫 3 次 | repo tests/timing/snap/battle_field_menu.md；repo tests/timing/restore_cross_menu_area_from_buffer.md | 保留 |  |
| 緩衝區的內容是開選單時存下的 | ghidra 0x174E7 fd2_open_cross_menu_with_slide；ghidra 0x175B5-0x1763E fd2_backup_cross_menu_area_to_buffer；run 以 Ghidra 列出 `data_fd2_cross_menu_area_backup_buffer` 的引用：只有備份函式寫入 | 修改 | 補上實際存檔的函式；原文只寫 `fd2_open_cross_menu_with_slide` |

## L9-13 5:5e95bfeb1048

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三次呼叫的游標格與區塊超出視窗的方向 | ghidra 0x1764F-0x17681 fd2_restore_cross_menu_area_from_buffer；src src/include/gfx.h:43-49；run 以 Unicorn 對原版的補拍快照執行規格的 3 個驅動呼叫：快照的游標在（11, 1），區塊左上角在工作區的第 72、48、216 列，第 312、48、336 行 | 修改 | 原文用一句話帶過，改成表格，並寫出快照中的游標格 |

## L15-15 1:8a88b2c339f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 視窗 13 × 8 格，工作區四周各有 3 格邊界，超出的部分仍在工作區內 | src src/include/gfx.h:43-49；run 以 Unicorn 對原版的補拍快照執行規格的 3 個驅動呼叫：最後寫到的位移是 0x200D0，小於工作區大小 0x25680 | 保留 |  |
| 游標走到地圖左上角與右下角時就在這兩格 | src src/ui_menu/cursor.c:38-47 fd2_cursor_move_up；src src/ui_menu/cursor.c:191-202 fd2_cursor_move_left；src src/ui_menu/cursor.c:91-101 fd2_cursor_move_down；src src/ui_menu/cursor.c:146-156 fd2_cursor_move_right；ghidra 0x11BA5-0x11BE0 fd2_cursor_move_down | 修改 | 新增；以 `set` 寫入的值要說明遊戲中會不會出現 |

## L17-17 1:330374ae7e9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個呼叫位置：展開每格一次，收起每格一次、結束後再一次 | ghidra 0x175A0 fd2_open_cross_menu_with_slide；ghidra 0x177E4, 0x177ED fd2_close_cross_menu_with_slide；run 以 Ghidra 列出引用：只有這三處 | 修改 | 原文只提到收起動畫迴圈中的呼叫，漏了展開動畫與收起之後的那一次 |
| 收起動畫的由那份規格追蹤，展開動畫的計入展開函式 | repo tests/timing/close_cross_menu_with_slide.md；repo tests/timing/open_cross_menu_with_slide.md；repo tools/timing/output.md | 修改 | 補上展開動畫的規格，它沒有單獨追蹤這個函式；原文「也比較收起動畫函式本身的總數」是那份規格自己的內容，刪掉 |

## L19-23 4:fb6f58a93cc8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式讀的全域是兩個座標與兩個指標；座標不影響路徑，指標兩邊位址不同 | ghidra 0x1764F, 0x17658, 0x17664, 0x17694 fd2_restore_cross_menu_area_from_buffer；run 以 Unicorn 對原版的補拍快照執行規格的 3 個驅動呼叫：三次的指令數與執行過的位址相同 | 修改 | 補上兩個指標的讀取位址，並說明座標的用途是區分三次驅動呼叫 |

## L25-35 11:21189559cdc4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：補拍快照、3 次呼叫、`set` 的值、追蹤的函式與指紋 | repo tools/timing/spec.md；repo tests/timing/snap/battle_field_menu.md；ghidra 0x53AB9 data_fd2_battle_cursor_screen_x；ghidra 0x53ABD data_fd2_battle_cursor_screen_y | 保留 |  |

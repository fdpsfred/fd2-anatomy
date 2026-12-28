# tests/timing/paint_cursor_overlay_pattern.md

判斷者：agent
commit：27e9ed597

## L3-3 1:19b4463bc2b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/gfx/rndscene.c`、原版 0x122DC，沒有參數 | src src/gfx/rndscene.c:148-204 fd2_paint_cursor_overlay_pattern；ghidra 0x122DC-0x126F6 fd2_paint_cursor_overlay_pattern；ghidra 0x11CF0 fd2_composite_battle_frame；ghidra 0x18BF7 fd2_wait_input_with_status_panel_repaint | 保留 | 兩個呼叫者呼叫前都沒有推入參數 |
| 以游標格為中心畫 1、5、13 或 21 個游標精靈 | ghidra 0x122EF-0x12384, 0x12392-0x124B3, 0x124C5-0x126CB fd2_paint_cursor_overlay_pattern | 修改 | 原寫「在游標周圍畫」；只畫 1 個時就畫在游標格上 |
| 或把游標格的 `range_mark` 寫成 0，也就是標成範圍內；其他值什麼都不做 | ghidra 0x126D0-0x126F6 fd2_paint_cursor_overlay_pattern；ghidra 0x4DC13-0x4DC15 fd2_battle_reset_tile_transient_state；ghidra 0x1173A-0x11745 fd2_wait_for_action_target_input | 修改 | 原寫「清掉游標格的範圍標記」，意思相反：沒有標記的值是 0xFF，寫成 0 會讓這一格變成範圍內；並補上其他值不做事 |
| 六個比較依序與 1～6 比較，各分支之內沒有條件跳躍 | ghidra 0x122E6, 0x122FC, 0x12309, 0x12385, 0x124B8, 0x126D0 fd2_paint_cursor_overlay_pattern | 保留 | 看過整個函式，條件跳躍只有這六個比較後面的 `JNZ` |
| 游標座標只當成引數或用來算格子的位址 | ghidra 0x122F1, 0x12376, 0x126D9-0x126F1 fd2_paint_cursor_overlay_pattern | 保留 | |

## L5-11 6:c66070978946

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀遊戲全域，用 CH01 待命一張快照 | ghidra 0x122E6-0x126F6 fd2_paint_cursor_overlay_pattern；run 讀原版 CH01 待命快照：模式是 1，游標 (8, 14) 在 24 × 24 的地圖內，模式 6 的寫入落在地圖中 | 保留 | |
| 十個值走過每一條路徑至少一次，都是遊戲執行中會出現的 | repo tests/timing/paint_cursor_overlay_pattern.md；ghidra 0x51A83 data_fd2_battle_cursor_overlay_mode | 修改 | 補上「都是遊戲執行中會出現的」；同資料夾的 `_index.md` 要求 `set` 的值要是真實值，各值的來源見下面各列 |
| 0：過場與換回合時的值，走到 0x126F6 返回 | ghidra 0x3238A fd2_chapter_01_init；ghidra 0x1A5F0 fd2_run_full_turn_cycle；ghidra 0x126D0-0x126F6 fd2_paint_cursor_overlay_pattern | 修改 | 原寫「過場、換回合時的值」，沒有位址，也像是只有這兩種；寫入 0 的地方還有很多，改成舉例並附位址 |
| 1：平常的游標 | ghidra 0x51A83 data_fd2_battle_cursor_overlay_mode；ghidra 0x1A79F fd2_run_full_turn_cycle | 保留 | 初值是 1，新回合開始時也寫回 1 |
| 2～5：效果範圍 0～3 | ghidra 0x1D181-0x1D188 fd2_spell_selection_menu_main；ghidra 0x153AA-0x153B1 fd2_execute_ai_offensive_spell；data FD2.LE+0x52F45-0x53040 | 保留 | 範圍值加 2；法術表中有距離不是 0 而範圍是 0、1、2、3 的法術 |
| 6：電腦使用直線範圍的道具時寫入 | ghidra 0x1514A-0x1514D, 0x151DD fd2_execute_ai_item_use | 修改 | 原來只寫清掉標記，沒有寫這個值何時出現 |
| 7、9、11 是碎岩術、地震術、裂地術的範圍值 5、7、9 加 2，與 0 走同一條路徑 | data FD2.LE+0x52F8B-0x52F9F；ghidra 0x126D0-0x126F6 fd2_paint_cursor_overlay_pattern | 修改 | 補上法術名稱；法術表中範圍大於 3 的只有這三個 |
| 電腦施放時寫入，不檢查範圍，隨後移動游標就會畫到 | ghidra 0x153AA-0x153C2 fd2_execute_ai_offensive_spell；ghidra 0x12CFF-0x12D01 fd2_pan_cursor_to_tile_animated；ghidra 0x11CF0 fd2_composite_battle_frame；run 自寫腳本讀 FDFIELD.DAT 的 30 章出場紀錄：第 10、22、24、25、26、30 章有會這三種法術的敵方單位 | 修改 | 原來把電腦與玩家兩處寫入並列，看不出哪一處會畫到 |
| 玩家施放時也寫入，但施放距離是 0，在畫畫格之前改成 1 | ghidra 0x1D181-0x1D193, 0x1D287-0x1D289, 0x1D366-0x1D36E fd2_spell_selection_menu_main；data FD2.LE+0x52F8B-0x52F9F | 修改 | 原來引用 0x1D181-0x1D188 當成 7、9、11 的來源；從寫入到改成 1 之間沒有任何呼叫，所以玩家施放時不會以這三個值執行本函式 |

## L13-13 1:1a2e0e8bb4be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 繪圖函式沒有回傳值，也有自己的規格 | ghidra 0x126F7-0x127A8 fd2_blit_24x24_at_window_relative_pos；repo tests/timing/blit_24x24_at_window_relative_pos.md | 修改 | 原寫「它是另一個處理單位」，看不出去哪裡找；改成連到它的規格 |
| 只數本函式自己的指令，包括推入、清堆疊與共用尾段的 `JMP` | repo tools/timing/spec.md；ghidra 0x122F7, 0x12307, 0x124B3, 0x126CB fd2_paint_cursor_overlay_pattern | 保留 | |

## L15-19 4:243e49a57869

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個比較讀的都是模式這個 dword，是僅有的條件 | ghidra 0x122E6-0x126D7 fd2_paint_cursor_overlay_pattern；ghidra 0x51A83 data_fd2_battle_cursor_overlay_mode | 保留 | |
| 游標座標、地圖寬與 tile map 指標只影響引數與寫入的位址 | ghidra 0x122F1, 0x12376, 0x126D9-0x126F1 fd2_paint_cursor_overlay_pattern | 保留 | |

## L21-45 25:ad0206893f37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L22：起始快照是 CH01 待命 | run `tools/timing/timing.py` 的 `parse_spec` 讀出 1 張起始快照 `idle` 1 | 保留 | |
| L23-42：十組 `set` 與 `call`，值依序是 0～7、9、11，與正文相同 | run `parse_spec` 讀出 10 組寫入與呼叫，值與次序同正文 | 保留 | |
| L43-44：一個替身、一個追蹤函式與它的指紋 | run `parse_spec` 讀出的替身、追蹤函式與指紋項同正文 | 保留 | |

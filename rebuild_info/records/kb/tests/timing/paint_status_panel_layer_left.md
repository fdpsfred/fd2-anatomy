# tests/timing/paint_status_panel_layer_left.md

判斷者：agent
commit：5be366136

## L3-3 1:b265855f4c85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列以 `memmove` 複製面板並裁掉左邊 | ghidra 0x182AD-0x18311 fd2_paint_status_panel_layer_left；src src/gfx/rndstat.c:278-304 fd2_paint_status_panel_layer_left | 修改 | 補上函式做什麼 |
| 三個每格呼叫它的地方，與各畫面的滑入、滑出 | ghidra 0x17B61, 0x17BB5-0x17BB8, 0x17C8C, 0x17CE0-0x17CE2, 0x17D05 fd2_open_char_status_screen；ghidra 0x18452 fd2_render_status_screen_slide_frame；ghidra 0x17EBD fd2_open_status_screen_with_slide_in；ghidra 0x1B981 fd2_inventory_selection_modal_dispatch；ghidra 0x1C0F0 fd2_equip_unequip_inventory_menu；ghidra 0x1D0B1, 0x1D0F4 fd2_spell_selection_menu_main；ghidra 0x319EE, 0x31B55 fd2_run_recruitment_or_branch_screen | 修改 | 原寫只有狀態畫面的滑動；法術選單與出戰編成畫面也用同一個畫格函式 |
| 畫格之間沒有等待，動畫長度由每格的繪製耗時決定 | ghidra 0x17B3A-0x17BB8, 0x17C65-0x17CE2, 0x17CF2-0x17D2E fd2_open_char_status_screen；ghidra 0x17EAA-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame | 修改 | 原寫動畫長度「就是這些複製的耗時」；每格還要複製背景、另外兩個面板與整個畫面到 VGA，這個函式只是一部分 |

## L5-5 1:b8e230c53bea

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式本身不讀全域，輸入只有 3 個堆疊參數，一張快照就夠 | ghidra 0x182AD-0x18311 fd2_paint_status_panel_layer_left；ghidra 0x36CEA-0x36D06；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫不讀任何全域；`__CHK` 會讀 0x52814 與 0x52794，補上 |
| CH01 待命快照；兩塊都是列距 320 的畫面 | ghidra 0x182E3-0x182EA fd2_paint_status_panel_layer_left；repo tools/timing/spec.md | 保留 | |

## L7-10 4:dc09bc4c17c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者傳的六種位移：5 與畫格 7～11 的五個負值 | ghidra 0x17B5F, 0x17BDF, 0x17C8A, 0x17D0E fd2_open_char_status_screen；ghidra 0x1842F-0x18450 fd2_render_status_screen_slide_frame；run 自寫腳本反組譯 `fd2_render_status_screen_slide_frame` 的 8 個呼叫點：畫格都只走 0～11 | 保留 | |
| 0 與 -1 是 `JGE` 的兩側 | ghidra 0x182C6-0x182C8 fd2_paint_status_panel_layer_left | 保留 | |
| -86 時每列長度是 0；更小的值繞成很大的無號數；呼叫者都不傳 | ghidra 0x182BF, 0x182CA fd2_paint_status_panel_layer_left；ghidra 0x37405-0x3740F memmove；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 11 個驅動呼叫：-86 的字串重複是 0 次 | 修改 | 補上呼叫者也不會傳 -86，它只用來涵蓋邊界 |
| 來源位址較低時 `memmove` 每列多走三條；兩塊由 `malloc` 配置 | ghidra 0x373D6-0x373DD memmove；ghidra 0x17E1B-0x17E47 fd2_open_status_screen_with_slide_in；ghidra 0x1D009-0x1D035 fd2_spell_selection_menu_main；ghidra 0x318EA-0x318F2, 0x31923-0x3192B fd2_run_recruitment_or_branch_screen；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 11 個驅動呼叫：對調後各多 258 條（86 列 × 3） | 修改 | 原寫「來源在目的之前」「多走一段比較」，改成明確的說法與位址 |

## L12-12 1:51861b264040

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 照常執行並計入，兩邊的程式碼相同 | ghidra 0x373C4-0x37415 memmove；run 比較原版與目前重建的 FD2.EXE：`memmove` 的 82 bytes 相同，本函式除兩個 `CALL` 的位移外也相同 | 修改 | 原寫是同一份程式庫的程式碼；改成直接比對過的說法 |
| 來源與目的不會相同或重疊，`memmove` 的兩條路徑沒有走到；本函式每條指令都走到 | ghidra 0x373D4, 0x373DF-0x373FC memmove；ghidra 0x17E1B-0x17E47 fd2_open_status_screen_with_slide_in；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 11 個驅動呼叫並記錄執行過的位址：沒有執行到的只有 `memmove` 的 0x373DF-0x373FC，0x373D4 沒有跳過 | 修改 | 新增：規格沒有走到的路徑要寫明 |

## L14-19 5:2c592ad72cbe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `x_offset` 取值：分支看正負，負值決定每列長度與 `MOVSD`、`MOVSB` 次數 | ghidra 0x182C6-0x182D0 fd2_paint_status_panel_layer_left；ghidra 0x37406-0x3740F memmove | 保留 | |
| 兩個緩衝區取位址記號：本函式沒有分支看它們，`memmove` 依先後與重疊選路徑 | ghidra 0x182D7-0x182FF fd2_paint_status_panel_layer_left；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 保留 | |

## L21-21 1:d2eec77c0f9a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列數固定 86 | ghidra 0x18308 fd2_paint_status_panel_layer_left | 保留 | |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x182B2, 0x182FF fd2_paint_status_panel_layer_left | 保留 | |

## L23-37 15:30b17b75296d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、11 個呼叫（9 個位移加緩衝區對調的 2 個）、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、11 個驅動呼叫、1 個追蹤 | 保留 | |

## L39-39 1:871cbedc9cba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 11 次呼叫、11 種指紋，計數相等，合計 43459 條指令與 15222 次字串重複 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 11 個驅動呼叫並計數：兩邊逐次相同，合計 43459／15222，11 組參數互不相同 | 保留 | |

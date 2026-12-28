# tests/timing/render_status_screen_slide_frame.md

判斷者：agent
commit：e8263add2

## L3-3 1:3c7c7c36b33e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；複製背景、畫三個面板、複製到 VGA | ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame；src src/anim/aniwalk.c:915-948 fd2_render_status_screen_slide_frame | 修改 | 參數改用程式中的名稱，並分步寫出這個函式做什麼 |
| 法術選單與出戰編成畫面也用它；8 個呼叫點都在逐畫格的迴圈內 | ghidra 0x17CEE-0x17D2E fd2_open_char_status_screen；ghidra 0x17EA3-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；ghidra 0x319D4-0x319FE, 0x31B3E-0x31B61 fd2_run_recruitment_or_branch_screen | 修改 | 原寫只提狀態畫面、呼叫點只舉三例；改成列出全部並補上另外兩個畫面 |
| 格與格之間沒有等待，滑動快慢由執行時間決定 | ghidra 0x17CEE-0x17D2E fd2_open_char_status_screen；ghidra 0x17EA3-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；ghidra 0x319D4-0x319FE, 0x31B3E-0x31B61 fd2_run_recruitment_or_branch_screen；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame | 修改 | 補上沒有等待的後果；迴圈中除了這個函式只有播放音效的呼叫 |

## L5-5 1:6a1cf637a665

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH01 待命快照直接呼叫，三塊測試緩衝區 | repo tools/timing/spec.md；run `parse_spec` 與 `write_job` 解析：1 張快照、12 個驅動呼叫 | 保留 |  |
| 除了 `__CHK` 讀兩個全域，函式與它呼叫的函式都不讀全域 | ghidra 0x36CEA-0x36D06；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame；ghidra 0x182AD-0x18311 fd2_paint_status_panel_layer_left；ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；ghidra 0x1839B-0x18408 fd2_slide_panel_up_partial_step；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫不讀任何全域；堆疊檢查 `__CHK` 會讀 0x52814 與 0x52794 |
| 呼叫者會傳的全部值是 0～11，滑入遞減、滑出遞增 | ghidra 0x17CEE-0x17D2E fd2_open_char_status_screen；ghidra 0x17EA3-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；ghidra 0x319D4-0x319FE, 0x31B3E-0x31B61 fd2_run_recruitment_or_branch_screen | 保留 |  |

## L7-9 3:b396757ef2b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左上面板每格都畫；0～5 在第 5 欄，6 起用算的，6 仍是第 5 欄，7 起每格往左 16 欄 | ghidra 0x1842F-0x18452 fd2_render_status_screen_slide_frame | 修改 | 原寫畫格 6 起滑出；6 走計算的路徑，但算出的位置仍是第 5 欄，實際移動從 7 開始 |
| 右上面板 0～2 在第 7 列，3～8 用算的，3 仍是第 7 列，4 起每格往上 16 列，9 起不畫 | ghidra 0x1845A-0x18487 fd2_render_status_screen_slide_frame | 修改 | 原寫 3～8 滑出；3 算出的位置仍是第 7 列，實際移動從 4 開始；補上 0x1847E 的判斷 |
| 下方面板 0～5 才畫，從第 94 列起每格往下 16 列 | ghidra 0x1848F-0x184A2 fd2_render_status_screen_slide_frame | 修改 | 補上位置與位址 |

## L11-11 1:15cc99c23794

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有不執行的函式；三個面板函式與 `memmove` 照常執行並計入 | ghidra 0x18427, 0x18452, 0x18487, 0x184A2, 0x184B5 fd2_render_status_screen_slide_frame | 保留 |  |
| 這個函式與三個面板函式的每一條指令都走到；`memmove` 只走來源較高的路徑 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：四個函式沒有漏掉的指令，條件跳躍的兩個方向都有走到，`memmove` 沒有執行到的是 0x373D8-0x373FC；ghidra 0x373D2-0x373FE memmove | 修改 | 新增：規格走到與沒有走到的路徑要寫明 |
| 緩衝區由 `malloc` 配置，來源較低時多三條，由左上面板的規格涵蓋；不會相同或重疊 | ghidra 0x17E16-0x17E47 fd2_open_status_screen_with_slide_in；ghidra 0x1D009-0x1D035 fd2_spell_selection_menu_main；ghidra 0x318E5-0x3192B fd2_run_recruitment_or_branch_screen；ghidra 0x373D2-0x373FC memmove；repo tests/timing/paint_status_panel_layer_left.md | 修改 | 新增：說明沒有走到的路徑為什麼不影響驗收 |

## L13-17 4:0ba3474fe478

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `frame_idx` 的值，它決定畫哪些面板、位移、列數與每列長度 | ghidra 0x1842F-0x184A2 fd2_render_status_screen_slide_frame；ghidra 0x182C6-0x182D0 fd2_paint_status_panel_layer_left；ghidra 0x18327-0x1833B, 0x18392 fd2_paint_status_panel_layer_right；ghidra 0x183AC-0x183C0 fd2_slide_panel_up_partial_step | 保留 |  |
| 三個緩衝區換成與佈局無關的位址；`memmove` 依先後與重疊選路徑；像素內容不影響指令數 | ghidra 0x373D2-0x37411 memmove；repo tools/timing/spec.md；run 兩邊驅動呼叫的參數都是 0x1100000、0x1200000、0x1300000 | 保留 |  |

## L19-34 16:add53c802eef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、畫格 0～11 各一次呼叫、四個指紋項，與正文相同 | repo tools/timing/spec.md；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：兩邊都返回 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊各 12 次呼叫、12 種共同指紋，計數全部相等 | repo tests/timing/_index.md | 刪除 | 單次執行的結果，工具每次重跑都會產生，不屬於規格 |

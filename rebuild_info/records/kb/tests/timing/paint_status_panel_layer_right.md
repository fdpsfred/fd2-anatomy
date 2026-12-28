# tests/timing/paint_status_panel_layer_right.md

判斷者：agent
commit：a3747fce9

## L3-3 1:d5defa72ab84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列以 `memmove` 複製，每列 0xDF byte、最多 0x56 列，裁掉畫面上緣以外的部分 | ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；src src/gfx/rndstat.c:321-343 fd2_paint_status_panel_layer_right | 修改 | 補上函式做什麼 |
| 每個畫格呼叫它的地方；滑動的畫格函式只在畫格 0～8 呼叫 | ghidra 0x17B77, 0x17BB5-0x17BB8, 0x17CA2, 0x17CE0-0x17CE2 fd2_open_char_status_screen；ghidra 0x1845A-0x18487 fd2_render_status_screen_slide_frame | 修改 | 原寫角色狀態畫面滑入滑出的「每個畫格都呼叫它」；畫格 9～11 不畫這個面板，另外換下方面板的兩個迴圈也呼叫它 |
| 狀態畫面、法術選單與出戰編成畫面共用這個畫格函式 | ghidra 0x17D05 fd2_open_char_status_screen；ghidra 0x17EBD fd2_open_status_screen_with_slide_in；ghidra 0x1B981 fd2_inventory_selection_modal_dispatch；ghidra 0x1C0F0 fd2_equip_unequip_inventory_menu；ghidra 0x1D0B1, 0x1D0F4 fd2_spell_selection_menu_main；ghidra 0x319EE, 0x31B55 fd2_run_recruitment_or_branch_screen | 修改 | 原來只提角色狀態畫面 |
| 畫格之間沒有等待，動畫長度由每格的繪製耗時決定 | ghidra 0x17B3A-0x17BB8, 0x17C65-0x17CE2, 0x17CF2-0x17D2E fd2_open_char_status_screen；ghidra 0x17EAA-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x18409-0x184BF fd2_render_status_screen_slide_frame | 修改 | 原來只寫沒有等待；補上這為什麼使它時序敏感 |

## L5-5 1:1289f6ba5258

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH01 待命快照，直接呼叫十次，目的與來源是兩塊測試緩衝區 | repo tools/timing/spec.md；repo tests/timing/paint_status_panel_layer_right.md | 修改 | 補上次數 |
| 函式本身不讀全域，輸入只有三個參數，起始快照不影響路徑 | ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；ghidra 0x36CEA-0x36D06；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫不讀任何全域；`__CHK` 會讀 0x52814 與 0x52794，補上 |

## L7-8 2:2b00825fa33b

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲傳的六種位移：7 與畫格 4～8 的五個負值 | ghidra 0x17B75, 0x17BF5, 0x17CA0 fd2_open_char_status_screen；ghidra 0x1845A-0x18485 fd2_render_status_screen_slide_frame；ghidra 0x17EA3, 0x17EC6-0x17EC8 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A, 0x1B98A fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9, 0x1C0F9 fd2_equip_unequip_inventory_menu；ghidra 0x1D097 fd2_spell_selection_menu_main；ghidra 0x319D4, 0x31B5E fd2_run_recruitment_or_branch_screen；run 反組譯 `fd2_render_status_screen_slide_frame` 的 8 個呼叫點：畫格都只走 0～11 | 保留 | |
| 負值進入裁切上緣的分支 | ghidra 0x18327-0x1833B fd2_paint_status_panel_layer_right | 保留 | |
| −86 的列數是 0、−87 是 −1，有號比較使迴圈不執行；遊戲不會傳 | ghidra 0x1832E-0x18332, 0x18392-0x18394 fd2_paint_status_panel_layer_right；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 8 個驅動呼叫：這兩個值各 35 條、字串重複 0 次 | 修改 | 原來只寫 0x18392；有號與否看的是 0x18394 的 `JL`，位址補成 0x18392-0x18394 |
| 7 與 −9 再對調緩衝區呼叫一次，來源位址較低時每列多三條指令；遊戲中的先後由 heap 決定 | ghidra 0x373D6-0x373DD memmove；ghidra 0x17E1B-0x17E47 fd2_open_status_screen_with_slide_in；ghidra 0x1D009-0x1D035 fd2_spell_selection_menu_main；run 以自寫的 Unicorn 腳本從原版 CH01 待命快照執行規格的 10 個驅動呼叫：位移 7 是 4674 與 4932 條，−9 是 4193 與 4424 條，各差三倍的列數 | 修改 | 新增；原來這條路徑只由左上面板的規格涵蓋 |

## L10-12 2:9a53c39daa0a

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有不執行的函式；呼叫的是 `__CHK` 與 `memmove` | ghidra 0x18317, 0x18389 fd2_paint_status_panel_layer_right | 修改 | 原寫唯一的 callee 是 `memmove`；開頭還呼叫堆疊檢查 `__CHK` |
| 本函式每條指令都走到；`memmove` 沒有走到來源與目的相同或重疊的路徑 | ghidra 0x373D2-0x373FE memmove；run 以自寫的 Unicorn 腳本從原版 CH01 待命快照執行規格的 10 個驅動呼叫：本函式全部執行到，`memmove` 沒有執行到的是 0x373DF-0x373FC，0x373D4 沒有跳走 | 修改 | 來源位址較低的路徑已由新增的呼叫走到 |
| 來源與目的不會相同或重疊；兩塊由 `malloc` 配置 | ghidra 0x373D4, 0x373DF-0x373FC memmove；ghidra 0x17E1B-0x17E47 fd2_open_status_screen_with_slide_in；ghidra 0x1D009-0x1D035 fd2_spell_selection_menu_main；ghidra 0x318EA-0x318F2, 0x31923-0x3192B fd2_run_recruitment_or_branch_screen | 修改 | 新增：沒有走到的理由 |

## L14-19 5:1e543446b9b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `y_offset` 取值：決定是否裁切與列數 | ghidra 0x18327, 0x18332, 0x18392 fd2_paint_status_panel_layer_right | 保留 | |
| 兩個緩衝區取與佈局無關的位址：`memmove` 依先後與是否重疊選路徑 | ghidra 0x18347-0x18389 fd2_paint_status_panel_layer_right；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 修改 | 原寫依先後與「對齊」選擇複製方式；`memmove` 沒有檢查對齊，看的是先後與重疊 |
| 像素內容不影響指令數 | ghidra 0x18312-0x1839A fd2_paint_status_panel_layer_right；ghidra 0x373C4-0x37415 memmove | 保留 | |

## L21-34 14:ba3b5effbddb

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、10 個呼叫的位移與緩衝區、指紋項與表格相同 | repo tools/timing/spec.md；run 以自寫的 Unicorn 腳本從原版 CH01 待命快照執行規格的 10 個驅動呼叫：全部返回，10 個指紋各不相同 | 修改 | 加上對調緩衝區的兩個呼叫 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果：兩邊各 8 次呼叫、8 種共同指紋，計數全部相等 | repo tests/timing/_index.md | 刪除 | 單次執行的結果，每次重跑都會產生，不是規格 |
| 來源位址較低的路徑由 `paint_status_panel_layer_left.md` 涵蓋 | ghidra 0x373D6-0x373DD memmove | 刪除 | 這份規格已有對調緩衝區的呼叫 |

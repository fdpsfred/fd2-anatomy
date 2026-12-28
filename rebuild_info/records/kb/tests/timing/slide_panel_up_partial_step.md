# tests/timing/slide_panel_up_partial_step.md

判斷者：agent
commit：2db9c0842

## L3-3 1:4ffde484a7c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列複製面板到第 `y_offset` 列，超出畫面底部的列不畫 | ghidra 0x1839B-0x18408 fd2_slide_panel_up_partial_step；src src/anim/aniwalk.c:805-827 fd2_slide_panel_up_partial_step | 修改 | 補上頂列的位置與裁掉的部分 |
| 三個呼叫點：狀態畫面的兩個迴圈每格呼叫；共用的畫格函式只在畫格 0～5 呼叫，法術選單與出戰編成畫面也用它；格與格之間沒有等待 | run Ghidra 的函式參照查詢（0x1839B）：恰好 0x17B94、0x17CBF、0x184A2 三處；ghidra 0x17B3A-0x17BB8, 0x17C5E-0x17CE2 fd2_open_char_status_screen；ghidra 0x1848F-0x184A2 fd2_render_status_screen_slide_frame；ghidra 0x17CEE-0x17D2E fd2_open_char_status_screen；ghidra 0x17EA3-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；ghidra 0x319D4-0x319FE, 0x31B3E-0x31B61 fd2_run_recruitment_or_branch_screen | 修改 | 原寫狀態畫面的滑動每一格呼叫一次；畫格 6～11 不呼叫，而且另外兩個畫面也用同一個畫格函式 |
| 執行的指令取決於 `y_offset`，它決定裁切與列數；每列 0x136 byte | ghidra 0x183A8-0x183C0, 0x183C6, 0x18401-0x18403 fd2_slide_panel_up_partial_step | 修改 | 原寫「只取決於」；緩衝區的先後也會影響 `memmove` 的指令數，在下面的段落說明 |

## L5-5 1:c0ba7754e43b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH01 待命快照直接呼叫；來源 0xA0000、目的是測試緩衝區，列距都是 0x140 | repo tools/timing/spec.md；ghidra 0x183CB-0x183F5 fd2_slide_panel_up_partial_step | 保留 |  |
| 呼叫者傳的 7 個值：畫格 × 0x10 + 0x5E，畫格 0～5 或 0～6 | ghidra 0x1848F-0x1849E fd2_render_status_screen_slide_frame；ghidra 0x17B8B-0x17BB8, 0x17C5E-0x17CE2 fd2_open_char_status_screen；ghidra 0x17CEE-0x17D2E fd2_open_char_status_screen；ghidra 0x17EA3-0x17EE6 fd2_open_status_screen_with_slide_in；ghidra 0x1B96A-0x1B98D fd2_inventory_selection_modal_dispatch；ghidra 0x1C0D9-0x1C0FC fd2_equip_unequip_inventory_menu；ghidra 0x1D097-0x1D0BC, 0x1D0DD-0x1D100 fd2_spell_selection_menu_main；ghidra 0x319D4-0x319FE, 0x31B3E-0x31B61 fd2_run_recruitment_or_branch_screen | 修改 | 數值不變；補上決定畫格範圍的比較與兩個迴圈的位址 |
| 0x5E 不裁切、102 列；其餘依序 90、74、58、42、26、10 列；每一條指令都走到 | ghidra 0x183AC-0x183C0 fd2_slide_panel_up_partial_step；run 以 Unicorn 對原版的 CH01 待命快照執行規格的 7 個驅動呼叫，另以來源較高的位址各執行一次：列數相符，本函式 41 條指令都有執行 | 修改 | 補上每一條指令都有走到 |
| 0xC8 以上一列都不複製，沒有呼叫者傳入 | ghidra 0x183BB-0x183C4, 0x18401-0x18403 fd2_slide_panel_up_partial_step；ghidra 0x1848F-0x18492 fd2_render_status_screen_slide_frame；ghidra 0x17BB5-0x17BB8, 0x17C5E fd2_open_char_status_screen | 修改 | 原寫「超出畫面（0 列）的值」，改成寫明是哪些值 |

## L7-7 1:b954abca4718

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 依先後與重疊選路徑；規格的來源較低，每列多三條判斷再往前複製；來源較高時由 0x373D6 直接跳過去 | ghidra 0x373D2-0x3740F memmove；run 以 Unicorn 對原版的 CH01 待命快照執行規格的 7 個驅動呼叫，另以來源較高的位址各執行一次：兩種都返回，0x5E 時相差 306 條（102 列 × 3），每個值都相差列數 × 3 | 修改 | 原寫規格與遊戲「路徑相同」；規格一定多走三條判斷，遊戲中來源較高時不會走 |
| 遊戲中的緩衝區由 `malloc` 分開配置，先後由 heap 決定，不會相同或重疊；不複製與倒著複製的路徑沒有走到 | ghidra 0x17E16-0x17E47 fd2_open_status_screen_with_slide_in；ghidra 0x1D004-0x1D035 fd2_spell_selection_menu_main；ghidra 0x318E5-0x3192B fd2_run_recruitment_or_branch_screen；ghidra 0x373D4, 0x373DF-0x373FC memmove；run 以 Unicorn 對原版的 CH01 待命快照執行規格的 7 個驅動呼叫，另以來源較高的位址各執行一次：倒著複製的指令都沒有執行 | 修改 | 補上沒有走到的路徑 |
| 來源較高的路徑由畫格函式的規格涵蓋 | repo tests/timing/render_status_screen_slide_frame.md；ghidra 0x18494-0x184A2 fd2_render_status_screen_slide_frame | 修改 | 新增；那份規格的目的是測試緩衝區 1、來源是測試緩衝區 2，本函式照常執行 |

## L9-13 4:09c08e5ce016

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `y_offset` 的值，列數只由它算出 | ghidra 0x183A8-0x183C0, 0x18401-0x18403 fd2_slide_panel_up_partial_step | 保留 |  |
| 兩個緩衝區位址不列入：會影響 `memmove` 的路徑，但每次呼叫、兩邊都相同；像素不影響指令與重複次數 | ghidra 0x183D6-0x183F8 fd2_slide_panel_up_partial_step；ghidra 0x373D2-0x373DD, 0x37405-0x3740F memmove；repo tools/timing/spec.md | 修改 | 原寫位址不影響指令；`memmove` 會比較兩個位址，不列入的理由改成兩邊位址相同 |

## L15-25 11:11d4091b77e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、7 個呼叫、一行 track，與正文相同 | repo tools/timing/spec.md；ghidra 0x183A8, 0x183D6, 0x183EC fd2_slide_panel_up_partial_step；run 以 `tools/timing/timing.py` 的 `parse_spec` 解析：1 張快照、7 個驅動呼叫、3 個指紋項 | 保留 |  |

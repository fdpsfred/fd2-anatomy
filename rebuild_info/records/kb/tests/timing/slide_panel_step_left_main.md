# tests/timing/slide_panel_step_left_main.md

判斷者：agent
commit：a93069d22

## L3-3 1:2ef6d077968a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；畫出主面板向左滑出的一個畫格，0x75 列，左緣外的欄不複製 | ghidra 0x1AF1E-0x1AF98 fd2_slide_panel_step_left_main；src src/anim/aniwalk.c:492-526 fd2_slide_panel_step_left_main | 修改 | 原文只寫直接呼叫它，補上函式做什麼 |

## L5-9 4:cf5eeb8fe26a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 快照呼叫；唯一的呼叫者的滑出迴圈由 11 遞減到 0 | ghidra 0x1B38E, 0x1B3AB, 0x1B3E9-0x1B3EC fd2_open_party_status_overview_screen；run Ghidra 對 0x1AF1E 的交叉引用：只有 0x1B3AB 一處 | 修改 | 原引 0x1B395-0x1B3EC 不含設定起始值 11 的 0x1B38E，範圍改從那裡開始 |
| 涵蓋全部路徑 | run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 原寫「涵蓋全部路徑」，改成指明是這個函式；`memmove` 有沒走到的路徑，另外寫明 |
| 11～5 停在欄 0x4B | ghidra 0x1AF30-0x1AF41 fd2_slide_panel_step_left_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：每次字串重複 5148 次（117 列 × 44） | 修改 | 補上每列 170 bytes |
| 4、3 的目的欄是 75、25，不裁切 | ghidra 0x1AF43-0x1AF57 fd2_slide_panel_step_left_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：每次字串重複 5148 次 | 修改 | 補上每列 170 bytes |
| 2、1、0 算出 −25、−75、−125，裁切後每列 145、95、45 bytes | ghidra 0x1AF55-0x1AF5D fd2_slide_panel_step_left_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：字串重複 4329、3042、1404 次（117 列 × 37、26、12） | 修改 | 原寫目的欄是負值；裁切後 0x1AF5D 把目的欄歸零，補上從欄 0 畫起 |

## L11-11 1:46792a8509c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源是測試緩衝區 0，遊戲中是呼叫者配置的 64000 byte 緩衝區 | ghidra 0x1B208-0x1B215, 0x1B3AA fd2_open_party_status_overview_screen；repo tools/timing/spec.md | 修改 | 補上配置的位址 |
| 內容只被複製，不影響指令 | ghidra 0x1AF70-0x1AF92 fd2_slide_panel_step_left_main；ghidra 0x373C4-0x37415 memmove | 保留 | |
| 目的是 `data_fd2_graphics_work_area_ptr` 指向的工作區 | ghidra 0x1AF72 fd2_slide_panel_step_left_main；src src/anim/aniwalk.c:521 fd2_slide_panel_step_left_main | 保留 | |

## L13-13 1:aaf635a76a35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑出迴圈的格與格之間沒有等待，動畫長度由每格搬移像素的時間決定 | ghidra 0x1B395-0x1B3EC fd2_open_party_status_overview_screen；src src/ui_menu/status.c:496-505 fd2_open_party_status_overview_screen | 修改 | 補上這個函式只是每一格工作的一部分；同一格還有另外三個面板與兩次整張畫面的複製 |
| 只呼叫 `__CHK` 與 `memmove`，照常執行並計入，不需要 `marker` | ghidra 0x1AF23, 0x1AF7A fd2_slide_panel_step_left_main；ghidra 0x36CD7-0x36D06；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫只呼叫 `memmove`，漏了 `__CHK` |

## L15-15 1:6350cd0c3a56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 依先後與重疊選路徑 | ghidra 0x373D2-0x373DD memmove | 修改 | 新增：原文沒有說明 `memmove` 走哪條路徑 |
| 規格的來源比兩邊的工作區高，只走往前複製；重疊判斷、不複製、倒著複製沒有走到 | ghidra 0x373D4-0x373FE memmove；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：來源 0x1000000，工作區在原版是 0x246018、重建版是 0x23E018，`memmove` 沒有執行到的是 0x373D8-0x373FC | 修改 | 新增：規格沒有走到的路徑要寫明 |
| 遊戲中兩者是各自配置的記憶體，不會相同也不會重疊 | ghidra 0x1B208-0x1B215 fd2_open_party_status_overview_screen；ghidra 0x25D42-0x25D4F main；src src/life/main.c:119 main | 修改 | 新增：說明後兩條路徑為什麼不會發生 |

## L17-19 3:b0823c564a45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分支與每列長度只由 `frame_idx` 決定，列數是常數 | ghidra 0x1AF3C-0x1AF5D, 0x1AF8F fd2_slide_panel_step_left_main | 修改 | 位址範圍補上 0x1AF41 的跳躍 |
| 來源的位址只影響 `memmove` 對先後與重疊的判斷 | ghidra 0x373D2-0x373DD, 0x373FE-0x3740F memmove；repo tools/timing/spec.md | 修改 | 原寫也決定對齊；asm 只比先後與重疊，沒有判斷對齊 |

## L21-36 16:cabc6196c0ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、畫格 11～0 的 12 個呼叫、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、12 個驅動呼叫、1 個追蹤 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊各 12 次呼叫、12 種共同指紋，計數全部相等 | repo tools/timing/timing.py | 刪除 | 原在文末；這是單次執行的結果，工具每次重跑都會產生，不是規格 |

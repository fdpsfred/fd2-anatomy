# tests/timing/slide_panel_step_bottom_main.md

判斷者：agent
commit：fa5021708

## L3-3 1:d33555d508e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；下方寬條的一個畫格，逐列以 `memmove` 複製到工作區 | ghidra 0x1B0AD-0x1B14A fd2_slide_panel_step_bottom_main；src src/anim/aniwalk.c:675-712 fd2_slide_panel_step_bottom_main | 修改 | 原文只寫直接呼叫這個函式，補上它做什麼 |
| 共 16 列，每列 170 byte，左緣固定在欄 75 | ghidra 0x1B0C3, 0x1B118, 0x1B11F fd2_slide_panel_step_bottom_main | 修改 | 新增 |

## L5-5 1:48d1775a8dd7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的呼叫者滑入時由 0 遞增到 11、滑出時由 11 遞減到 0，兩段的值相同 | ghidra 0x1B290, 0x1B2BC-0x1B2BE, 0x1B2E8-0x1B2EC, 0x1B38E, 0x1B3BD-0x1B3BF, 0x1B3E9-0x1B3EC fd2_open_party_status_overview_screen；run Ghidra 的函式參照查詢（0x1B0AD）：只有 0x1B2BE 與 0x1B3BF 兩處，都在 `fd2_open_party_status_overview_screen` | 保留 | |
| 12 個值走到這個函式的每一條路徑 | run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 保留 | |

## L7-10 4:9f411ca4122c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0～4 直接返回 | ghidra 0x1B0C8-0x1B0CB fd2_slide_panel_step_bottom_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：每次 27 條指令、沒有字串重複 | 保留 | |
| 5：頂列 191，列數是 191−200=−9，迴圈 0 次 | ghidra 0x1B0DD-0x1B102, 0x1B142-0x1B144 fd2_slide_panel_step_bottom_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：沒有字串重複 | 修改 | 原寫「底緣超過畫面，列數是 −9」；補上列數怎麼算出來 |
| 6～9：頂列 182、173、164、155，複製 16 列；畫格 9 仍經過計算 | ghidra 0x1B0D1-0x1B100 fd2_slide_panel_step_bottom_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：字串重複各 704 次，等於 16 列各 44 次 | 修改 | 補上跳躍的位址，以及畫格 9 已在定位但仍走計算的路徑 |
| 10、11：頂列固定 155，複製 16 列 | ghidra 0x1B0D1-0x1B0DB fd2_slide_panel_step_bottom_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：字串重複各 704 次 | 保留 | |

## L12-12 1:41df120ec79a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試緩衝區 0 的內容為 0 | repo tools/timing/spec.md；repo tools/timing/timing.py | 修改 | 補上內容 |
| 遊戲中的來源是 64000 byte 的配置，兩處推入 `ESI` | ghidra 0x1B208-0x1B215, 0x1B2BD, 0x1B3BE fd2_open_party_status_overview_screen | 修改 | 補上配置的位址 |
| 內容只被複製，不影響執行的指令 | ghidra 0x1B11F-0x1B144 fd2_slide_panel_step_bottom_main；ghidra 0x373C4-0x37415 memmove | 保留 | |
| 目的是 `data_fd2_graphics_work_area_ptr` 指向的工作區 | ghidra 0x1B125-0x1B12C fd2_slide_panel_step_bottom_main；src src/anim/aniwalk.c:675-712 fd2_slide_panel_step_bottom_main | 保留 | |

## L14-14 1:b2de194d82a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者的兩個迴圈格與格之間沒有等待，長度由搬移的執行時間決定 | ghidra 0x1B294-0x1B2EC, 0x1B395-0x1B3EC fd2_open_party_status_overview_screen；run 反組譯兩個迴圈呼叫的五個面板函式（0x1AF1E、0x1AF99、0x1B019、0x1B0AD、0x1B14B）：各只呼叫 `__CHK` 與 `memmove` | 修改 | 補上迴圈的位址，並寫明這個函式只是每一格的一部分 |
| 只呼叫 `__CHK` 與 `memmove`，沒有等待 tick 的呼叫，不需要 `marker` | ghidra 0x1B0B2, 0x1B12D fd2_slide_panel_step_bottom_main；ghidra 0x373C4-0x37415 memmove；repo tools/timing/spec.md | 修改 | 原文只提 `memmove`，漏了 `__CHK` |

## L16-16 1:6350cd0c3a56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依先後與重疊選路徑；測試緩衝區較高，直接往前複製，其餘路徑沒有走到 | ghidra 0x373D2-0x373FC memmove；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：來源 0x1000000，工作區在原版 0x246018、重建版 0x23E018，`memmove` 沒有執行到的只有 0x373D8-0x373FC | 修改 | 新增：規格沒有走到的路徑要寫明 |
| 遊戲中來源與工作區是各自配置的記憶體 | ghidra 0x1B208-0x1B215 fd2_open_party_status_overview_screen；ghidra 0x25D42-0x25D4F main | 修改 | 新增 |

## L18-20 3:dace026d5360

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個指紋項；分支與列數只由 `frame_idx` 決定，每列長度是常數 | ghidra 0x1B0C8-0x1B102, 0x1B11F fd2_slide_panel_step_bottom_main；repo tools/timing/spec.md | 保留 | |
| 來源的位址只影響 `memmove` 對先後與重疊的判斷 | ghidra 0x373D2-0x373DD, 0x373FE-0x37411 memmove | 修改 | 原寫「決定 `memmove` 走的方向與對齊」；`memmove` 不看對齊 |

## L22-37 16:0f4cd998f531

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、畫格 0～11 的 12 個呼叫、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、12 個驅動呼叫、1 個追蹤 | 保留 | |

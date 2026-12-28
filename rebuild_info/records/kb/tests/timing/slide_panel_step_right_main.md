# tests/timing/slide_panel_step_right_main.md

判斷者：agent
commit：a93069d22

## L3-3 1:7c6a6d53db26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列以 `memmove` 複製，0x75 列、每列最多 170 byte，超出右緣的欄不複製 | ghidra 0x1AF99-0x1B018 fd2_slide_panel_step_right_main；src src/anim/aniwalk.c:557-592 fd2_slide_panel_step_right_main | 修改 | 補上列數、每列長度與裁切 |
| 唯一的呼叫者在滑入迴圈的每個畫格呼叫一次 | ghidra 0x1B294-0x1B2EC, 0x1B2AA fd2_open_party_status_overview_screen；src src/ui_menu/status.c:464-474 fd2_open_party_status_overview_screen | 修改 | 補上呼叫位址 |
| 畫格之間沒有等待，動畫長度由每格的繪製耗時決定 | ghidra 0x1B294-0x1B2EC fd2_open_party_status_overview_screen；run 反組譯迴圈呼叫的四個面板函式（0x1AF99、0x1B019、0x1B0AD、0x1B14B）：各只呼叫 `__CHK` 與 `memmove` | 修改 | 補上沒有等待的後果 |

## L5-9 4:c1f32d44f643

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格索引是 0～0xB 的全部 12 個值 | ghidra 0x1B290, 0x1B2E8-0x1B2EC fd2_open_party_status_overview_screen | 保留 | |
| 畫格 0～2 左緣在欄 275、225、175，每列 45、95、145 byte | ghidra 0x1AFBE-0x1AFDE fd2_slide_panel_step_right_main；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：字串重複 1404、3042、4329 次，等於 117 列各 12、26、37 次 | 修改 | 補上左緣的欄；位址改成計算長度的指令 |
| 畫格 3、4 左緣在欄 125、75，每列 170 byte；畫格 4 已在定位 | ghidra 0x1AFBE-0x1AFD7 fd2_slide_panel_step_right_main | 修改 | 原寫畫格 3、4 都「還在移動」；畫格 4 的位移是 (4-4)*0x32=0，已在定位的欄 0x4B |
| 畫格 5～0xB 停在欄 75，不經過計算 | ghidra 0x1AFB0-0x1AFBC fd2_slide_panel_step_right_main | 修改 | 補上欄；位址改成設定定位的指令 |
| 走到這個函式的每一條路徑 | run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 新增 |

## L11-11 1:b37a53d862ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源是測試緩衝區 1，內容為 0，像素不影響執行的指令 | repo tools/timing/spec.md；ghidra 0x1AFF0-0x1AFFA fd2_slide_panel_step_right_main；ghidra 0x373C4-0x37415 memmove | 保留 | |
| 目的是 `data_fd2_graphics_work_area_ptr` 指向的工作區 | ghidra 0x1AFF2-0x1AFF9 fd2_slide_panel_step_right_main；src src/anim/aniwalk.c:557-592 fd2_slide_panel_step_right_main | 修改 | 新增 |

## L13-13 1:7e7db6348873

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只呼叫 `__CHK` 與 `memmove`，都照常執行並計入 | ghidra 0x1AF9E, 0x1AFFA fd2_slide_panel_step_right_main；ghidra 0x373C4-0x37415 memmove | 修改 | 原文只提 `memmove`，漏了 `__CHK` |
| `memmove` 的分支取決於先後與重疊，長度決定重複次數 | ghidra 0x373D2-0x373DD, 0x373FE-0x3740F memmove | 修改 | 原寫分支取決於先後、重疊與長度；長度只在判斷重疊時用到，其餘只影響重複次數 |
| 來源比工作區高；來源較低、相同、倒著複製的路徑沒有走到 | ghidra 0x373D2-0x373FC memmove；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的 12 個驅動呼叫：來源 0x1100000，工作區在原版 0x246018、重建版 0x23E018，`memmove` 沒有執行到的只有 0x373D8-0x373FC | 修改 | 新增：規格沒有走到的路徑要寫明 |
| 遊戲中來源與工作區是各自配置的記憶體 | ghidra 0x1B208-0x1B215, 0x1B2A9 fd2_open_party_status_overview_screen；ghidra 0x25D42-0x25D4F main | 保留 | |

## L15-15 1:765f3c8c7f50

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者不會傳負的索引；-1 時長度 -5，當成無號長度 | ghidra 0x1B290, 0x1B2E8-0x1B2EC fd2_open_party_status_overview_screen；ghidra 0x1AFBE-0x1AFDE fd2_slide_panel_step_right_main；ghidra 0x373CF, 0x37405-0x3740F memmove | 保留 | |

## L17-21 4:87eef7a09a3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個指紋項與理由 | ghidra 0x1AFB0, 0x1AFD2-0x1AFDE, 0x1B00F fd2_slide_panel_step_right_main；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 修改 | 原寫函式的分支只看畫格索引；列迴圈的分支看列數，補上列數是常數 |

## L23-38 16:2b72739621c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、畫格 0～11 的 12 個呼叫、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、12 個驅動呼叫、1 個追蹤 | 保留 | |

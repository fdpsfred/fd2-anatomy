# tests/timing/slide_panel_step_bottom_small.md

判斷者：agent
commit：92dbd49b6

## L3-3 1:415ff48bf151

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；下方窄條的一個畫格，逐列以 `memmove` 複製到工作區 | ghidra 0x1B14B-0x1B1E6 fd2_slide_panel_step_bottom_small；src src/anim/aniwalk.c:745-778 fd2_slide_panel_step_bottom_small | 修改 | 原寫「部隊總覽」，改成與其他文件相同的「隊伍狀態總覽」（標題也改）；並說明一次呼叫畫一個畫格 |
| 共 15 列，每列 0x3F byte，左緣固定在欄 0x81 | ghidra 0x1B161, 0x1B1B4, 0x1B1BE fd2_slide_panel_step_bottom_small | 修改 | 原來只寫每列的長度，補上列數與左緣 |

## L5-5 1:d3b8128972ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入與滑出的每一格各呼叫一次，沒有別的呼叫者 | ghidra 0x1B2C8, 0x1B3C9 fd2_open_party_status_overview_screen；run Ghidra 的函式參照查詢（0x1B14B）：只有這兩處 | 修改 | 補上呼叫者的名稱 |
| 格與格之間沒有等待，長度由搬移像素的執行時間決定 | ghidra 0x1B294-0x1B2EC, 0x1B395-0x1B3EC fd2_open_party_status_overview_screen；ghidra 0x1AF1E-0x1B14A | 修改 | 補上沒有等待的後果；同一格的另外四個面板函式也只呼叫 `__CHK` 與 `memmove` |

## L7-7 1:745d3197ab54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者傳 0～0xB，滑入遞增、滑出遞減 | ghidra 0x1B290, 0x1B2E8-0x1B2EC, 0x1B38E, 0x1B3E9-0x1B3EC fd2_open_party_status_overview_screen | 修改 | 補上兩段的方向與起始值的位址 |
| 14 個值走到這個函式的每一條路徑 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 修改 | 原來沒有明說涵蓋全部路徑 |

## L9-13 5:9b2b8a4469d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0～7 直接返回 | ghidra 0x1B166-0x1B169 fd2_slide_panel_step_bottom_small；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫：每次 27 條指令、沒有字串重複 | 保留 | |
| 8：頂列 0xBC，列數是 188−200=−12，一列也不複製 | ghidra 0x1B17B-0x1B19E, 0x1B1DE-0x1B1E0 fd2_slide_panel_step_bottom_small；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫：沒有字串重複 | 修改 | 原寫「超出下緣，列數成為負值」；補上列數怎麼算出來 |
| 9～0xB：頂列 0xB8、0xB4、0xB0，複製 15 列 | ghidra 0x1B17B-0x1B19C fd2_slide_panel_step_bottom_small；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫：字串重複各 270 次，等於 15 列各 18 次 | 修改 | 補上頂列 |
| 0xC 經過計算、位移 0，0xD 直接設成 0xAC，都複製 15 列；呼叫者不會傳 | ghidra 0x1B16F-0x1B18A fd2_slide_panel_step_bottom_small；ghidra 0x1B2E9, 0x1B38E fd2_open_party_status_overview_screen；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫：字串重複各 270 次 | 修改 | 原來把兩個分支都標成 0x1B174；0xC 其實走計算的那一條（0x1B17B），分開寫 |

## L15-15 1:d2aaa2ff4755

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源是測試緩衝區 1，列距 0x140；目的是工作區 | ghidra 0x1B1C1-0x1B1C8, 0x1B1D1-0x1B1D7 fd2_slide_panel_step_bottom_small；repo tools/timing/spec.md | 保留 | |
| 只呼叫 `__CHK` 與 `memmove`，都計入 | ghidra 0x1B150, 0x1B1C9 fd2_slide_panel_step_bottom_small；ghidra 0x373C4-0x37415 memmove；repo tools/timing/spec.md | 修改 | 新增 |

## L17-17 1:ed22efc94305

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依先後與重疊選路徑；測試緩衝區較高，直接往前複製，其餘路徑沒有走到 | ghidra 0x373D2-0x373FC memmove；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 14 個驅動呼叫：來源 0x1100000，工作區在原版 0x246018、重建版 0x244018，`memmove` 沒有執行到的只有 0x373D8-0x373FC | 修改 | 原寫遊戲中與規格中兩塊都不重疊，所以「路徑相同」；不重疊但來源較低時會多走三條判斷指令，不能說一定相同 |
| 遊戲中來源是另外配置的 64000 byte 緩衝區，與工作區不重疊 | ghidra 0x1B208-0x1B215, 0x1B2C7, 0x1B3C8 fd2_open_party_status_overview_screen；ghidra 0x25D42-0x25D4F main | 修改 | 補上大小與配置的位址 |

## L19-23 4:f1a2261cf156

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `frame_idx`；分支與列數只由它算出，每列長度是常數 | ghidra 0x1B166-0x1B19E, 0x1B1BE, 0x1B1DE fd2_slide_panel_step_bottom_small；repo tools/timing/spec.md | 修改 | 補上每列長度是常數 |
| `src_buffer` 不列入：只影響 `memmove` 的先後與重疊判斷，每次呼叫都傳同一個緩衝區；像素內容不影響計數 | ghidra 0x373D2-0x373DD, 0x373FE-0x3740F memmove | 修改 | 原寫來源位址不影響指令；它會影響 `memmove` 選的路徑，改寫不列入的理由 |

## L25-42 18:c156adc46150

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、畫格 0～0xD 的 14 個呼叫、`src_buffer` 不列入而 `frame_idx` 取值，都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、14 個驅動呼叫、1 個追蹤 | 保留 | |

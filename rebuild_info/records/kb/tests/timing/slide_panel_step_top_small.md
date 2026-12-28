# tests/timing/slide_panel_step_top_small.md

判斷者：agent
commit：4694344d5

## L3-3 1:25fe0e055a26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列以 `memmove` 複製 0x66 byte，最多 0x11 列，超出上緣的列不畫 | ghidra 0x1B019-0x1B0AC fd2_slide_panel_step_top_small；src src/anim/aniwalk.c:609-649 fd2_slide_panel_step_top_small | 修改 | 補上函式做什麼與裁切 |
| 滑入與滑出的每個畫格都呼叫它，沒有別的呼叫者 | ghidra 0x1B2B4, 0x1B3B5 fd2_open_party_status_overview_screen；src src/ui_menu/status.c:464-505 fd2_open_party_status_overview_screen | 修改 | 補上函式名稱與呼叫位址 |
| 畫格之間沒有等待，動畫長度由每格的繪製耗時決定 | ghidra 0x1B294-0x1B2EC, 0x1B395-0x1B3EC fd2_open_party_status_overview_screen；run 反組譯同一畫格的另外四個面板函式（0x1AF1E、0x1AF99、0x1B0AD、0x1B14B）：各只呼叫 `__CHK` 與 `memmove` | 修改 | 補上沒有等待的後果 |

## L5-10 5:962a789b7ca8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格索引是 0～0xB，滑入遞增、滑出遞減 | ghidra 0x1B290, 0x1B2E8-0x1B2EC, 0x1B38E, 0x1B3E9-0x1B3EC fd2_open_party_status_overview_screen | 修改 | 原引的 0x1B2B2、0x1B3B3 只是把索引推入堆疊的指令，改成決定範圍的指令 |
| 0～2 不畫、3 裁掉 5 列、4～7 上緣在第 1、7、13、19 列、8 以上停在第 19 列 | ghidra 0x1B02F-0x1B062 fd2_slide_panel_step_top_small；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫：字串重複 0、324（12 列 × 27）、459（17 列 × 27）、459 次 | 修改 | 補上每種畫格的上緣與列數，改成清單 |
| 走到這個函式的每一條路徑 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：本函式每條指令都有執行，每個條件跳躍的兩側都有走到 | 保留 | |

## L12-12 1:96caca8b5db8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源是測試緩衝區 1，`set` 把目的指到測試緩衝區 2（0x1200000） | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `write_job` 展開規格：來源 0x1100000，`set` 寫入 00 00 20 01 | 保留 | |
| 目的位址取自 `data_fd2_graphics_work_area_ptr`，以 `malloc` 配置 | ghidra 0x1B087 fd2_slide_panel_step_top_small；ghidra 0x25D42-0x25D4F main；src src/life/main.c:119 main；src src/anim/anispell.c:969；src src/anim/anicine.c:266 | 修改 | 原寫「遊戲啟動時配置」；戰鬥與法術動畫之後會重新配置，這裡只需要說是 `malloc` 配置的 |
| 函式本身不讀其他全域，`__CHK` 讀堆疊檢查用的兩個 | ghidra 0x1B019-0x1B0AC fd2_slide_panel_step_top_small；ghidra 0x36CEA-0x36D06 | 修改 | 原寫不讀其他全域；`__CHK` 會讀 0x52814 與 0x52794，補上 |

## L14-14 1:d2008280465c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只呼叫 `__CHK` 與 `memmove`，都照常執行並計入 | ghidra 0x1B01E, 0x1B08F fd2_slide_panel_step_top_small；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫唯一的 callee 是 `memmove`，漏了 `__CHK` |
| 來源較低時每列多走三條；沒有走到來源較高、相同、倒著複製的路徑 | ghidra 0x373D2-0x373FC memmove；ghidra 0x1B208-0x1B215 fd2_open_party_status_overview_screen；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫並記錄執行過的位址：`memmove` 沒有執行到的只有 0x373DF-0x373FC，0x373D4 與 0x373D6 沒有跳過 | 修改 | 新增：規格沒有走到的路徑要寫明 |

## L16-22 6:262d4bf7f6c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src_buffer` 取位址記號，像素內容不影響指令數 | ghidra 0x373D2-0x373DD, 0x373FE-0x3740F memmove；repo tools/timing/spec.md | 修改 | 原寫 `memmove` 也依對齊選複製方式；asm 只比先後與重疊，沒有判斷對齊 |
| `frame_idx` 取值，決定路徑與列數 | ghidra 0x1B039-0x1B041, 0x1B05A-0x1B05C, 0x1B060, 0x1B0A4 fd2_slide_panel_step_top_small | 修改 | 位址改成涵蓋比較與跳躍的範圍 |
| 工作緩衝區指標取 4 byte 內容，固定成測試緩衝區 2 | ghidra 0x1B087-0x1B08E fd2_slide_panel_step_top_small；repo tools/timing/spec.md | 修改 | 補上它與來源一起決定 `memmove` 的路徑 |

## L24-40 17:db4b169173b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、一個 `set`、畫格 0～11 的 12 個呼叫、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、12 個驅動呼叫、1 個追蹤 | 保留 | |

## L42-42 1:c01aa9d802e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 12 次呼叫、12 種指紋，計數相等，合計 6465 條指令與 3996 次字串重複 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 12 個驅動呼叫並計數：兩邊逐次相同，合計 6465／3996，12 個畫格索引互不相同 | 修改 | 補上合計 |

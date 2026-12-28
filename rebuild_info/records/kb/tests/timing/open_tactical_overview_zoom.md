# tests/timing/open_tactical_overview_zoom.md

判斷者：agent
commit：27e9ed597

## L3-3 1:c87309509cba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/ui_menu/menufld.c`，原版 0x2000A，是一般 C 函式 | src src/ui_menu/menufld.c:470-586 fd2_open_tactical_overview_zoom；ghidra 0x2000A-0x203BC fd2_open_tactical_overview_zoom | 保留 | |
| 開場 7 格、結束 6 格的縮放動畫沒有等待 | ghidra 0x20143-0x201C5, 0x20302-0x20386 fd2_open_tactical_overview_zoom | 保留 | 開場計數 1～7，結束計數 6～1；迴圈內只呼叫縮放繪圖與 memmove |
| 等鍵期間重畫方塊的時機 | ghidra 0x201CC-0x202E2 fd2_open_tactical_overview_zoom | 修改 | 原寫「每過 2 個 BIOS tick 重畫一次」；0x201E5-0x201EC 的條件是差值至少 2，或差值為負（tick 倒退） |

## L5-5 1:289e9e766b21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四章地圖高度是 21、45、40、37 格 | data FDFIELD.DAT[3]+0x0-0x3；data FDFIELD.DAT[21]+0x0-0x3；data FDFIELD.DAT[39]+0x0-0x3；data FDFIELD.DAT[69]+0x0-0x3；run 以自寫腳本讀四章原版待命快照的地圖寬高：27×21、29×45、40×40、41×37 | 修改 | 數值正確；原文只寫「四章」，補上是第 2、8、14、24 章，高度才對得起來 |
| 0x20055 是與 0x28 的有號比較，四章涵蓋兩邊與剛好 40 | ghidra 0x20055, 0x2005C fd2_open_tactical_overview_zoom | 保留 | 45 走不跳的一邊，40、37、21 走跳的一邊 |
| 填圖塊指標表的迴圈範圍，依真實寬高執行 | ghidra 0x200F0-0x20141 fd2_open_tactical_overview_zoom | 保留 | |
| 第二次呼叫前的三個 memset 寫 0、1、2 號單位的 `flags`、`form_id`、`race_id`，三個跳過條件各成立一次 | ghidra 0x20225-0x2024D fd2_open_tactical_overview_zoom；run 以自寫腳本讀四章原版待命快照：各章都有 20 個以上的單位，沒有死亡、`form_id` 0x79 或 `race_id` 0x0A 的單位 | 保留 | 一筆 0x50 byte；三個欄位在 +5、+7、+0x1F |

## L7-7 1:a5c8536d2ba4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tick 寫成 0x1234、0x1240，兩次進入等鍵迴圈的差值都不是 0 或 1 | ghidra 0x201D9-0x201EC fd2_open_tactical_overview_zoom | 修改 | 原寫「讓第一次進入等鍵迴圈時的差值不是 0 或 1」，語意只涵蓋一次；兩次呼叫都需要，差值是 0x1232 與 0x0C |
| 差值 0 或 1 時一直等 tick，模擬中 tick 不會前進 | ghidra 0x201E5-0x201EC fd2_open_tactical_overview_zoom；repo tools/timing/spec.md | 保留 | |
| 第一次讀到的上次重畫 tick 是堆疊殘值，第二次呼叫時是 0x1234 | ghidra 0x201E1, 0x202D6-0x202DE fd2_open_tactical_overview_zoom；ghidra 0x375C0-0x375E1 memset；ghidra 0x3DD10-0x3DD40 __STOSB；repo tools/timing/timing.py；run 以自寫腳本讀四章原版待命快照中這個堆疊位置（入口 ESP−0x1C）：都是 2 | 修改 | 補上第一次呼叫時的殘值。每個驅動呼叫的入口 ESP 相同；中間的 memset 與 `__CHK` 都沒有推入到這個深度，所以 0x1234 會留到第二次呼叫 |

## L9-9 1:aef3b3f15c35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| head 0x41A 寫成 0x1E，`fd2_clear_keyboard_buffer` 把 head 複製到 tail | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；ext IBM PC BIOS 資料區：鍵盤緩衝區從 0x41E 開始，指標是相對 0x400 的位移 | 保留 | |
| `fd2_check_keyboard_buffer_nonempty` 比較 head 與 tail，先重畫一輪，替身寫 tail 為 0x20 後離開 | ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty；ghidra 0x201CC-0x201D3 fd2_open_tactical_overview_zoom；src src/input/input.c:25-40 fd2_check_keyboard_buffer_nonempty | 保留 | 一個按鍵在緩衝區佔 2 byte |

## L11-11 1:7368ef34d786

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到相位反向的路徑 | ghidra 0x20032, 0x2003A, 0x202B4-0x202D2 fd2_open_tactical_overview_zoom | 修改 | 原寫「相位越界時反向的兩條路徑中，走到的是不反向的那一條」，不易懂；改寫成相位 7 減 1 是 6、沒有越界，反向的 0x202CA-0x202D2 沒有執行 |
| 差值 0、1 與負數的判斷沒有執行 | ghidra 0x201E1-0x201EC fd2_open_tactical_overview_zoom | 修改 | 原文沒有寫出這條沒走到的路徑，補上；差值是 0x1232 與 0x0C，0x201E8 一定跳 |

## L13-22 10:73b05cbd0772

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_convert_battle_tiles_to_24px` 解出 24×24 的圖塊，回傳值只當基底與釋放的對象 | ghidra 0x2004B-0x20050, 0x20108, 0x20394 fd2_open_tactical_overview_zoom；ghidra 0x139DE-0x13A3B fd2_convert_battle_tiles_to_24px | 修改 | 原寫「屬於別的單位」，與戰場單位混淆，也沒有說它做什麼；改寫函式的用途 |
| `malloc` 配置 0x4000 byte 的圖塊指標表，緩衝區 0 放得下；`free` 成對 | ghidra 0x200DF-0x200EC, 0x20388-0x2039F fd2_open_tactical_overview_zoom；repo tools/timing/spec.md | 保留 | 測試緩衝區 0x100000 byte |
| `fd2_read_tile_attribute_at_pos` 讀一格的圖塊編號與屬性，輸出只用來算指標 | ghidra 0x200F4-0x2012B fd2_open_tactical_overview_zoom；ghidra 0x12E38-0x12EA9 fd2_read_tile_attribute_at_pos | 修改 | 原寫「屬於別的單位」；改寫函式的用途 |
| `fd2_blit_scaled_tile_map_view` 的計數由 `blit_scaled_tile_map_view.md` 負責 | repo tests/timing/open_tactical_overview_zoom.md；ghidra 0x1F558-0x1F6EA fd2_blit_scaled_tile_map_view；ghidra 0x201A2-0x201A7, 0x20363-0x20368 fd2_open_tactical_overview_zoom；run `python tools/timing/timing.py count tests/timing/blit_scaled_tile_map_view.md --sides orig,rebuild` 兩邊 10 次呼叫的指令數都相同 | 修改 | 原來沒有規格追蹤這個函式，補上規格後改成連結 |
| `fd2_fill_screen_rect_with_byte` 填一個方塊，效果是把 0x41C 寫成 0x20 | ghidra 0x20278, 0x202AC fd2_open_tactical_overview_zoom；ghidra 0x1F6EF-0x1F73E fd2_fill_screen_rect_with_byte | 修改 | 原寫「屬於別的單位」；改寫函式的用途 |
| `int386` 讀出的鍵沒有被使用 | ghidra 0x202E7-0x203BC fd2_open_tactical_overview_zoom；repo tools/timing/spec.md | 保留 | |
| `fd2_composite_battle_frame` 在離開前重畫戰場，沒有使用回傳值 | ghidra 0x203AB-0x203BC fd2_open_tactical_overview_zoom | 修改 | 刪去「屬於別的單位」 |

## L24-24 1:b981009181f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 每格複製 64000 byte 到 VGA，與兩個鍵盤函式照常執行並計入 | ghidra 0x201AA-0x201BF, 0x201C7, 0x201CC, 0x2036B-0x20380 fd2_open_tactical_overview_zoom；repo tools/timing/CallCount.java | 保留 | 0xFA00 = 64000；三者都不在替身清單中 |

## L26-28 3:d86c6e2d5e9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有參數；路徑由地圖寬高、單位數與三個單位欄位決定 | ghidra 0x20055, 0x2012E, 0x20137, 0x2021D, 0x20237-0x2024D fd2_open_tactical_overview_zoom | 修改 | 等鍵迴圈還取決於 tick 與鍵盤緩衝區（0x201CC-0x201EC），原文沒有寫；補上，並說明以第幾個驅動呼叫區分 |
| 四章寬高各不相同，可指認是哪一章 | data FDFIELD.DAT[3]+0x0-0x3；data FDFIELD.DAT[21]+0x0-0x3；data FDFIELD.DAT[39]+0x0-0x3；data FDFIELD.DAT[69]+0x0-0x3 | 保留 | 27×21、29×45、40×40、41×37 |

## L30-49 20:a27c7c7f12a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：四張待命快照、兩組 `bda`、五個驅動呼叫、八個替身與指紋，與正文一致 | repo tools/timing/spec.md；src src/include/common.h:73, 508, 594；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格，沒有錯誤 | 保留 | 0x57 = 0x50 + 7，0xBF = 2 × 0x50 + 0x1F |

# tests/timing/blit_money_digit_sprite.md

判斷者：agent
commit：a93069d22

## L3-3 1:9b5447c075ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；從圖集的數字條複製 6 byte 寬、9 列高的一格，`sprite_idx` 是起始列 | ghidra 0x2D620-0x2D668 fd2_blit_money_digit_sprite；src src/gfx/blitspr.c:341-357 fd2_blit_money_digit_sprite | 修改 | 原文沒有說明函式做什麼，補上 |
| 兩個動畫函式每個畫格對每個變動中的位數呼叫一次，畫完才 `delay(10)`，畫格長度包含這些複製；沒有別的呼叫者 | ghidra 0x2D49C-0x2D4E1 fd2_animate_money_increment；ghidra 0x2D5C4-0x2D60A fd2_animate_money_decrement | 修改 | 補上兩個呼叫位址，句子改寫清楚 |

## L5-5 1:30854daaf27e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照停在武器店選單，圖集已載入、指標不是 0 | repo tests/timing/snap/town_shop_menu.md；ghidra 0x2D636 fd2_blit_money_digit_sprite；run 讀原版的這張快照：圖集在 0x26C018，數字條的寬高是 6 與 99 | 修改 | 原寫「商店選單」，改成快照實際所在的武器店 |
| 目的是測試緩衝區 0；列距 320 與兩個呼叫者相同 | ghidra 0x2D4CE fd2_animate_money_increment；ghidra 0x2D5F7 fd2_animate_money_decrement；repo tools/timing/spec.md | 保留 |  |
| 最後一個呼叫的列距是 1，遊戲不會傳，用來確認列距不影響指令數 | ghidra 0x2D4CE fd2_animate_money_increment；ghidra 0x2D5F7 fd2_animate_money_decrement；run 以 Unicorn 對原版快照執行規格的六個驅動呼叫：與列距 320 的呼叫同樣是 375 條指令 | 修改 | 原文只說另以列距 1 呼叫一次；`tests/timing/_index.md` 要求刻意取遊戲不會出現的值時要寫明 |

## L7-13 6:6f15107aad75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數字條 99 列，是 0～9 與再一個 0，各 9 列 | data FDOTHER.DAT[12]；data FDOTHER.DAT[13]；data FDOTHER.DAT[14]；data FDOTHER.DAT[29]；run 自寫腳本解這四筆圖集的第 2 張圖：寬 6、高 99，最後 9 列與最前 9 列相同，把資源 0x0C 的這張圖印成點陣，依序是數字 0～9 與 0 | 修改 | 補上數字條的排列，各個取值的意義才看得懂 |
| 0 是減少動畫的最小值，1 是增加動畫的最小值 | ghidra 0x2D5DE-0x2D5F5 fd2_animate_money_decrement；ghidra 0x2D487, 0x2D4B6-0x2D4CB fd2_animate_money_increment | 修改 | 原寫 1 是「數字 0 捲動中的一列」；補上它與 0 分別是哪個呼叫者的最小值 |
| 44 從數字 4 的最後一列開始 | ghidra 0x2D4BF-0x2D4CB fd2_animate_money_increment；ghidra 0x2D5E7-0x2D5F5 fd2_animate_money_decrement | 修改 | 原寫「數字 4 的最後一格」；數字 4 佔第 36～44 列，44 是它的最後一列。增加動畫中數字 4 的最後一格是 45，減少動畫中 44 是數字 4 的第一格 |
| 89 與 90 是兩個呼叫者會傳的最大值，90 複製第 90～98 列 | ghidra 0x2D5A5-0x2D5B5, 0x2D5E7-0x2D5F5 fd2_animate_money_decrement；ghidra 0x2D4BF-0x2D4CB, 0x2D4E4-0x2D500 fd2_animate_money_increment；run 以 Unicorn 對原版快照執行規格的六個驅動呼叫：複製出的 9 列與數字條的對應各列相同 | 保留 |  |

## L15-15 1:6cb9c511613e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只呼叫 `__CHK` 與 `memmove`，都照常執行並計入 | ghidra 0x2D625, 0x2D651 fd2_blit_money_digit_sprite；ghidra 0x373C4-0x37415 memmove | 修改 | 原文漏了 `__CHK` |
| 每次複製 9 列、每列 6 byte | ghidra 0x2D64D-0x2D662 fd2_blit_money_digit_sprite | 保留 |  |
| 兩邊的 `memmove` 是同一份程式碼 | run 自寫腳本比對原版與目前建置的 `FD2.EXE` 中 `memmove` 的 82 byte：完全相同 | 保留 |  |
| 每次呼叫 375 條指令、字串重複 27 次 | run 以 Unicorn 對原版快照執行規格的六個驅動呼叫：每次都是 375 與 27；ghidra 0x37405-0x3740F memmove | 修改 | 從原來的結果段移來，補上 27 次的由來 |

## L17-23 6:7baa7c5b4ed2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dst_buf` 只當目的位址並逐列加上列距 | ghidra 0x2D62E, 0x2D650, 0x2D659 fd2_blit_money_digit_sprite；ghidra 0x373D2-0x373DD memmove | 保留 |  |
| `dst_stride` 與 `sprite_idx` 沒有分支看它們，列入是為了分辨各個驅動呼叫 | ghidra 0x2D632, 0x2D659, 0x2D642-0x2D647, 0x2D65F-0x2D662 fd2_blit_money_digit_sprite；repo tools/timing/spec.md | 修改 | 原文只說沒有分支看它們，沒有說為什麼仍然列入 |

## L25-28 3:672ea1d050c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖集位址與數字條位移只算進來源位址；唯一的條件跳躍是固定 9 次的迴圈 | ghidra 0x2D620-0x2D668 fd2_blit_money_digit_sprite | 保留 |  |
| 測試緩衝區高於兩邊的圖集，兩邊走同一條路徑：先判斷是否重疊，再往前複製 | repo tools/timing/spec.md；ghidra 0x373D2-0x373DD, 0x373FE-0x37411 memmove；run 以 Unicorn 對原版快照執行規格的六個驅動呼叫：來源 0x26C018 起，目的 0x1000000 起，三條指令都有執行 | 修改 | 原文沒有說是哪一條路徑，補上 |

## L30-30 1:da3848a054a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲中的目的是 VGA 畫面，低於快照中的圖集，會跳過三條指令，一次呼叫少 27 條 | ghidra 0x2D4D6 fd2_animate_money_increment；ghidra 0x2D5FF fd2_animate_money_decrement；ghidra 0x373D6 memmove；run 以 Unicorn 對原版快照呼叫一次、目的取 0xA7A90：348 條指令，規格的呼叫是 375 條 | 修改 | 新增：規格走的路徑與遊戲中不同，要寫明 |
| 規格沒有走到不複製與倒著複製的路徑 | ghidra 0x373D4-0x373FC memmove；run 以 Unicorn 對原版快照執行規格的六個驅動呼叫並記錄執行過的位址：沒有執行到的只有 0x373DF-0x373FC | 修改 | 新增：沒有走到的路徑要寫明 |

## L32-32 1:d7131df82c1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x2D620-0x2D668 fd2_blit_money_digit_sprite | 保留 |  |

## L34-43 10:96039aadd854

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、六個呼叫、指紋項都與正文相同 | repo tests/timing/snap/town_shop_menu.md；repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 解析：1 張快照、6 個驅動呼叫、1 個追蹤 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：兩邊各 6 次呼叫、6 種共同指紋、計數全部相等 | repo tools/timing/output.md | 刪除 | 比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄；每次呼叫的指令數由輸入決定，移到正文 |

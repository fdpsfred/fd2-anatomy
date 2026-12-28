# tests/timing/palette_cycle_anim.md

判斷者：agent
commit：b9c357af3

## L3-3 1:14908ae9c297

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 差值至少 2 才前進一格，改寫 DAC 0xE0～0xEF 共 16 項，送出 RGB 表中的 48 byte | ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim；ghidra 0x60003 data_fd2_animation_palette_cycle_rgb_table；src src/gfx/palette.c:253-300 fd2_update_palette_cycle_anim | 修改 | 原寫「比上一次前進時晚了至少 2 個 tick」；比的是 16 位元無號差值，午夜歸零後 tick 變小也會前進。並補上 RGB 表的名稱 |
| 執行的指令只取決於 tick 與上一次的 tick 的差值是否小於 2，各指令的位址與作用 | ghidra 0x4DFCE-0x4DFDE, 0x4E02E fd2_update_palette_cycle_anim；ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；ghidra 0x60000 data_fd2_animation_palette_cycle_last_tick | 修改 | 補上「小於時」才跳走，原來沒有寫 JB 的條件 |
| 以及畫格索引遞增後是否等於 16，相等時多執行歸 0 | ghidra 0x4DFE0-0x4DFEF fd2_update_palette_cycle_anim；ghidra 0x60002 data_fd2_animation_palette_cycle_frame_idx | 保留 | |
| 寫 DAC 的迴圈固定 16 次，RGB 表的內容只決定送出的值 | ghidra 0x4E001-0x4E021 fd2_update_palette_cycle_anim | 保留 | |
| 沒有參數 | ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim；src src/gfx/palette.c:294 | 保留 | |

## L5-5 1:2d82e28a5d2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用 CH01 待命快照直接呼叫；兩邊快照的值不同，除了第 3 個以外，每個驅動呼叫之前以 `bda`、`set` 在兩邊寫成同一組值 | run 自寫腳本讀 CH01 待命的計時快照：原版的 tick 是 0x028D，組語版的是 0x0283；repo tools/timing/timing.py:272-310,864-867 | 修改 | 原寫「每個驅動呼叫之前」；第 3 個之前沒有寫入，與後面的說明矛盾 |
| 值都是遊戲中會出現的：tick 介於 0 與 0x1800AF 之間，上一次的 tick 是先前讀到的 tick 的低 16 位元，畫格索引在 0～15 | ghidra 0x4DFE0-0x4DFEF, 0x4E023-0x4E028 fd2_update_palette_cycle_anim；run 以 Ghidra 列出 0x60000 與 0x60002 的引用：只有這個函式讀寫；ext IBM PC BIOS 的 INT 1Ah：計時器一天 0x1800B0 個 tick 後歸零 | 保留 | |
| 0x028D 與畫格 9 的來源 | run 自寫腳本讀原版 CH01 待命的計時快照：tick 0x028D、上一次的 tick 0x028D、畫格 9，另一次拍攝的原版快照 tick 是 0x028C | 修改 | 原寫「0x028D 是原版 CH01 待命快照中的 tick」，像是固定的值；重拍後可能不同。並補上畫格 9 的來源 |
| 各組值與輸入輸出差分規格相同，寫入的全域與送往 DAC 的值由那份規格比對 | run 自寫腳本以兩個工具的 `parse_spec` 解析兩份規格：8 次呼叫的 tick、上一次的 tick、畫格依序全部相同；repo tests/func_io/palette_cycle_anim.md；repo tools/func_io/func_io.py:624-656 | 修改 | 原來只寫兩份規格相同；計數不檢查寫出的內容，補上由哪一份檢查，路徑改成連結 |
| 驅動呼叫的編號從 0 起算 | repo tools/timing/CallCount.java:217-225 | 修改 | 新增：原來沒有說明起算的數字 |

## L7-12 6:34d04ca3bb5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0、1 個：差 0、1，提早返回 | ghidra 0x4DFD3-0x4DFDE fd2_update_palette_cycle_anim；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 保留 | |
| 第 2 個：差 2，畫格 9 前進成 0x0A，寫 16 項並存回 tick；第 3 個延續存回的值，差 0，提早返回 | ghidra 0x4DFD3-0x4E028 fd2_update_palette_cycle_anim；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 修改 | 「第 3 個不再寫入」容易誤讀成函式不寫入，改成呼叫之前不再以 `bda`、`set` 寫入；補上此時的畫格 0x0A |
| 第 4 個：差 5，畫格 0x0F 前進後等於 16，多走歸 0 | ghidra 0x4DFE0-0x4DFEF fd2_update_palette_cycle_anim；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 修改 | 補上差值 5 |
| 第 5 個：16 位元差值 2，畫格 0x0E 前進成 0x0F，不歸 0 | ghidra 0x4DFD3-0x4DFED fd2_update_palette_cycle_anim；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 修改 | 原寫「低 16 位元剛進位」；tick 是進位後再多 1，改成「已從 0xFFFF 進位」 |
| 第 6 個：差 1，提早返回 | ghidra 0x4DFD3-0x4DFDE fd2_update_palette_cycle_anim；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 修改 | 補上畫格 0x0E，並寫明是 16 位元差值 |
| 第 7 個：午夜歸零，差值 0xFF51，無號比較會前進，畫格 3 變成 4 | ghidra 0x4DFD3-0x4DFEF fd2_update_palette_cycle_anim；ext IBM PC BIOS 的 INT 1Ah：計數到 0x1800B0 時歸零；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 保留 | |

## L14-18 4:8c12bcdaa9e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取上一次的 tick 的 word 與畫格索引的 byte，它們決定兩個跳躍 | ghidra 0x4DFD3-0x4DFED fd2_update_palette_cycle_anim；repo tools/timing/timing.py:784-813 | 保留 | |
| 0x46C 沒有名稱，放不進指紋，由 `drv` 區分各組；兩邊同一個驅動呼叫的輸入相同 | repo tools/timing/spec.md；repo tools/timing/timing.py:864-867；repo tools/timing/CallCount.java:217-270 | 保留 | |
| 迴圈次數固定，RGB 表只決定送出的值 | ghidra 0x4E009-0x4E021 fd2_update_palette_cycle_anim | 保留 | |

## L20-52 33:af61cc635f84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、8 個驅動呼叫、每組的 tick 與兩個全域的 byte、追蹤的函式與指紋 | src src/gfx/palette.c:14 data_fd2_animation_palette_cycle_last_tick；src src/gfx/palette.c:22 data_fd2_animation_palette_cycle_frame_idx；repo tools/timing/timing.py:313-408；run 自寫腳本以 `parse_spec` 解析規格，逐個呼叫算差值、路徑與新的畫格，與正文相同 | 保留 | |

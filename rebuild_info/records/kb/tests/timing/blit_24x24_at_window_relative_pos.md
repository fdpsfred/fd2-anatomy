# tests/timing/blit_24x24_at_window_relative_pos.md

判斷者：agent
commit：50ef7f76b

## L3-3 1:84cbeb784658

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；把 24 × 24 的游標 sprite 畫在戰場視窗中的一格，視窗外不畫 | src src/gfx/blittile.c:33-66 fd2_blit_24x24_at_window_relative_pos；ghidra 0x126F7-0x127A8 fd2_blit_24x24_at_window_relative_pos | 修改 | 原來沒有說明函式做什麼，補上一句 |
| 唯一的呼叫者是 `fd2_paint_cursor_overlay_pattern` | ghidra 0x122DC-0x126F6 fd2_paint_cursor_overlay_pattern | 保留 | 全部 37 個呼叫點都在這個函式內 |
| 呼叫者在每個戰場畫格都會執行，依模式呼叫 0、1、5、13 或 21 次 | ghidra 0x11CF0 fd2_composite_battle_frame；ghidra 0x122E6-0x126F6 fd2_paint_cursor_overlay_pattern | 修改 | 原寫「每個戰場畫格呼叫 1～21 次」；模式是 0、6 或大於 6 時一次都不呼叫，而且次數只有這幾種 |
| 執行的指令只取決於四個有號比較 | ghidra 0x12705-0x12745 fd2_blit_24x24_at_window_relative_pos | 保留 | 條件跳躍只有 `JL`、`JLE`、`JL`、`JLE` 四條 |
| `sprite_idx` 只用來查表 | ghidra 0x1277F-0x12783 fd2_blit_24x24_at_window_relative_pos | 保留 | |

## L5-11 6:7c1e172b4719

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模式 5 是 `CURSOR_OVERLAY_AREA_3`，呼叫 21 次，是最多的一種，座標是游標的 x、y 各加減 0～3 | src src/include/battle.h:37-45；ghidra 0x124B8-0x126CB, 0x1237C fd2_paint_cursor_overlay_pattern | 保留 | |
| 除了第 3、16 章，21 格中有 1～8 格落在視窗外 | run 自寫腳本讀原版 30 章待命快照的游標與視窗原點，套用 21 組位移：第 3、16 章全在視窗內，其他各章有 13～20 格在視窗內 | 修改 | 原寫「游標靠近視窗邊緣時有一部分落在視窗外」，沒有說快照中是否真的發生；改成實際情形 |
| 左上角格與右下角格是兩端最後一個會畫的座標 | ghidra 0x12709-0x12745 fd2_blit_24x24_at_window_relative_pos | 修改 | 原寫「條件的等號邊界」；只有左上角格等於比較的邊界值，右下角格比邊界值小 1 |
| x、y 剛好小於原點與剛好等於原點加寬或高，走四條提早返回的路徑 | ghidra 0x1270F, 0x12724, 0x12734, 0x12745 fd2_blit_24x24_at_window_relative_pos；run 自寫腳本以 30 章的視窗原點代入四個比較，每章都依序走這四條 | 修改 | 只改語句：寫明各呼叫與各路徑的順序 |
| x 為 −1、y 為 −1 時，有號與無號比較會從不同的地方返回 | ghidra 0x1270F, 0x12724, 0x12734, 0x12745 fd2_blit_24x24_at_window_relative_pos | 修改 | 補上兩種比較各自返回的位址；−1 當成無號數大於原點，會通過第一個比較而在第二個返回 |

## L13-13 1:1fc03f2d3650

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 繪圖函式設為 `stub`，有自己的規格；這份規格只數本函式的指令 | ghidra 0x1279C-0x127A8 fd2_blit_24x24_at_window_relative_pos；repo tests/timing/tile_blit_24x24_passthrough.md；repo tools/timing/spec.md | 修改 | 原寫「它是自己的處理單位」，那是改寫工作的分工用語；改成連到它的規格 |

## L15-21 6:220170cd70a1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 座標取值，四個比較決定是否提早返回 | ghidra 0x12709, 0x12720, 0x1272E, 0x12741 fd2_blit_24x24_at_window_relative_pos | 保留 | |
| `sprite_idx` 不列入，沒有分支看它 | ghidra 0x1277F-0x1279C fd2_blit_24x24_at_window_relative_pos | 保留 | |
| 視窗原點是比較的另一邊 | ghidra 0x12709, 0x12715, 0x1272E, 0x12736 fd2_blit_24x24_at_window_relative_pos；ghidra 0x53AA9 data_fd2_battle_view_window_origin_x；ghidra 0x53AAD data_fd2_battle_view_window_origin_y | 保留 | |

## L23-23 1:cab09030ee0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 視窗的寬與高固定是 13 與 8 格，沒有程式寫入 | ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles | 修改 | 原寫「常數」；它們是有初值的變數，兩者各 15 處引用全是讀取。補上數值 |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x126FC, 0x1279C fd2_blit_24x24_at_window_relative_pos | 保留 | 只呼叫堆疊探測與繪圖函式 |

## L25-39 15:077c412ebc8e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：30 張待命快照、模式 5 的一次呼叫與八次直接呼叫、替身、指紋，與正文相同 | repo tools/timing/spec.md；run `tools/timing/timing.py` 的 `parse_spec` 讀出 30 張快照、9 個呼叫、1 個追蹤函式，逐行與正文相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：30 章每張 29 次呼叫，兩邊各 870 次呼叫、864 種共同指紋，計數全部相等 | repo tools/timing/output.md；run 自寫腳本以原版快照的座標計算：呼叫 870 次，各章不同的指紋合計 864 種 | 刪除 | 比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄 |

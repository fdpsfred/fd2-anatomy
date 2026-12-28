# tests/timing/scroll_static_bg_down.md

判斷者：agent
commit：3728c4782

## L3-3 1:182390a6445f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH24 待命快照直接呼叫；函式的簽名、檔案與原版位址 | src src/dialog/dialog.c:1122-1152 fd2_scroll_map_bg_down_by_rows；ghidra 0x24D22 fd2_scroll_map_bg_down_by_rows | 保留 | |
| 快照中 0x53AFF 指向載入好的 312 × 192 森林圖 | ghidra 0x107DD-0x1081B fd2_load_chapter_background_layers；data FDOTHER.DAT[42]；run 讀原版 CH24 待命快照：0x53AFF 指向的 0xEA00 bytes 等於解碼後的第 42 筆資源（312 × 192）往下捲動若干列的結果 | 修改 | 位址範圍原寫到 0x10810，那只是推入緩衝區參數；解碼進緩衝區的呼叫在 0x1081B |

## L5-5 1:541dce744944

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列數初值是 1；戰場 tick 改變時與載入背景後以參數 0 捲動 | ghidra 0x51A10 data_fd2_graphics_map_bg_scroll_row_count；ghidra 0x1209F-0x120B1 fd2_composite_battle_tile_map；ghidra 0x1083B-0x1083D fd2_load_chapter_background_layers | 保留 | 其他呼叫只有 `fd2_chapter_24_end` 的兩處 |
| `fd2_chapter_24_end` 依序設定 2～9 與 10～14 | ghidra 0x24C5A-0x24C82, 0x24CEC-0x24CF3 fd2_chapter_24_end | 保留 | |
| 非 0 時只存低 byte；0 時搬移整張圖；逐列搬移 192 − N 次 | ghidra 0x24D2E-0x24DF1 fd2_scroll_map_bg_down_by_rows；run 以 Unicorn 對原版 CH24 待命快照依規格的順序執行（`malloc`、`free` 用規格的替身）：列數 1～14 的捲動各呼叫 `memmove` 193～180 次（192 − N 次加頭尾各一次），圖每次都循環下移 N 列 | 修改 | 補上 N 是列數，原文沒有說明 |

## L7-7 1:20dfd2f86372

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重繪迴圈中每次 BIOS tick 改變時搬移一次 | ghidra 0x1209F-0x120C1 fd2_composite_battle_tile_map | 保留 | |
| `memmove` 照常執行；沒有等 tick 的呼叫，不需要 `marker` | ghidra 0x24D27, 0x24D4F, 0x24D7E, 0x24DBC, 0x24DDE, 0x24DE7 fd2_scroll_map_bg_down_by_rows | 保留 | 本函式只呼叫堆疊探測、malloc、memmove、free |

## L9-14 5:63c77dd8fb01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `malloc` 配置 N × 0x138 byte；不執行的理由 | ghidra 0x24D41-0x24D57, 0x24D7E, 0x24DDE fd2_scroll_map_bg_down_by_rows；ghidra 0x3D2A5-0x3D2C0；ghidra 0x373D2-0x373DD memmove；run 讀原版 CH24 待命快照的 heap：最大空閒區塊 0x2F3DC bytes，最多只要 14 × 0x138 = 0x1110 bytes；run 以 Unicorn 對原版 CH24 待命快照依規格的順序執行（`malloc`、`free` 用規格的替身）：`memmove` 沒有走過反向複製的路徑；run 同上，把暫存區分別放在圖的後面（0x1000000）與前面（0x20000）：存入與搬回這兩次中，前者是存入那次走 0x373D8-0x373DD，後者是搬回那次走，列數 1～14 的總指令數兩種位置都相同 | 修改 | 原寫「快照的 heap 不夠時還會以 INT 31h 要記憶體」，這份快照的空閒區塊足夠，不會發生，刪去；真正的理由是走訪空閒區塊的指令數隨 heap 而變。並補上位址不影響計數的依據：暫存區在圖的哪一邊只決定哪一次搬移多 3 條指令，合計不變 |
| `free` 釋放暫存區；測試緩衝區不是 heap 的區塊 | ghidra 0x24DE6-0x24DE7 fd2_scroll_map_bg_down_by_rows；repo tools/timing/spec.md | 保留 | |

## L16-18 3:6cc33ec23650

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是參數與列數；只看參數是不是 0，長度與迴圈次數只由列數決定 | ghidra 0x24D2E-0x24D33, 0x24D48, 0x24D60, 0x24D86-0x24D94, 0x24DD0 fd2_scroll_map_bg_down_by_rows | 修改 | 補上最後一次搬移的長度 0x24DD0 |
| 圖的內容只被複製，不影響執行的指令 | ghidra 0x24D22-0x24DF1 fd2_scroll_map_bg_down_by_rows；ghidra 0x373C4-0x37415 memmove | 保留 | |

## L20-53 34:ccb23c34ef55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH24 待命快照；列數先寫成 1 並捲動一次，再依 2～14 各設定一次、捲動一次 | repo tools/timing/spec.md；ghidra 0x51A10 data_fd2_graphics_map_bg_scroll_row_count；run 以 Unicorn 對原版 CH24 待命快照依規格的順序執行（`malloc`、`free` 用規格的替身）：27 個呼叫都執行到返回 | 保留 | 涵蓋 `snapshots`、`set` 與全部 `call` 行 |
| 兩個替身與 `track` 的指紋同正文 | repo tools/timing/spec.md；ghidra 0x24D2E, 0x24D4F, 0x24DE7 fd2_scroll_map_bg_down_by_rows | 保留 | |

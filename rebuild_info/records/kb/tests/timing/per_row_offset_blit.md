# tests/timing/per_row_offset_blit.md

判斷者：agent
commit：a63c87353

## L3-3 1:9bca2591019c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址；把靜態背景的 0xC0 列、每列 0x138 bytes 複製到動畫背景緩衝區，每列的來源加上位移表的一項 | ghidra 0x4EB90-0x4EBD8 fd2_blit_buffer_with_per_row_offset；ghidra 0x627C8-0x627D7 data_fd2_graphics_shimmer_offset_table_16b；src src/gfx/blitspr.c:2247-2280 fd2_blit_buffer_with_per_row_offset | 修改 | 補上原版位址，並寫明哪個是列數、哪個是每列的 bytes |
| 執行的指令只取決於第 3 個參數；列數與每列重複次數是常數 | ghidra 0x4EB9F, 0x4EBA4, 0x4EBB4, 0x4EBB9 fd2_blit_buffer_with_per_row_offset | 保留 | |
| 除了列迴圈，唯一的分支是 `JB`，索引到 16 才執行 `XOR DX,DX` | ghidra 0x4EBC2-0x4EBD2 fd2_blit_buffer_with_per_row_offset | 修改 | 原寫「唯一的分支是 0x4EBC8 的 `JB`」，漏了 0x4EBD2 的列迴圈 `JNZ` |
| 像素的值與兩個緩衝區的位址不影響路徑 | ghidra 0x4EB96-0x4EB9C, 0x4EBAE-0x4EBBC, 0x4EBCD fd2_blit_buffer_with_per_row_offset | 保留 | |

## L5-5 1:12a0d6616efd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的呼叫者只在五章而且 tick 改變時呼叫，依序傳入三個全域 | ghidra 0x11F23-0x11F76 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1413-1423 fd2_composite_battle_tile_map；run 查 0x4EB90 的交叉參照，只有 0x11F76 一處呼叫 | 修改 | 補上 BIOS tick 改變才呼叫的條件（0x11F54-0x11F62） |
| 驅動呼叫五次：快照中的索引，與 0、1、7、15 | repo tests/timing/per_row_offset_blit.md；repo tools/timing/spec.md | 修改 | 原寫「再加上 0、1、7、15 四個值」，會讓人以為是加到快照的索引上 |
| 0 走完整段循環，15 在第一列之後歸 0，1 與 7 從中間開始 | ghidra 0x4EBAE, 0x4EBC2-0x4EBCA fd2_blit_buffer_with_per_row_offset；run 自寫腳本依 asm 模擬 DX：第一次歸 0 在第 16、15、9、1 列之後（索引 0、1、7、15） | 修改 | 原寫 15 是「第一列就歸 0」，實際上第一列用第 15 項，之後才歸 0；補上 1 與 7 的作用 |
| 快照中的索引隨拍攝時刻而定，兩邊不同時第一次呼叫可能比不到；後四次一定比得到 | ghidra 0x11F54-0x11F9A fd2_composite_battle_tile_map；repo tools/timing/timing.py | 修改 | 原文沒有提醒；索引隨 BIOS tick 前進，工具只比兩邊都有的指紋 |
| 函式不讀其他遊戲狀態，路徑不隨章變化，只用一張快照 | ghidra 0x4EB90-0x4EBD8 fd2_blit_buffer_with_per_row_offset | 保留 | |

## L7-7 1:657fd60245c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 起始索引 16 以上第一列就讀到表外 | ghidra 0x4EBAE, 0x4EBC2-0x4EBCA fd2_blit_buffer_with_per_row_offset；run 自寫腳本依 asm 模擬 DX：0x10、0x11、0x7FFF 都在第一列之後歸 0 | 修改 | 原寫「可能每列都不歸 0」，不成立：`CMP DX,0x10` 是無號比較，大於 16 時第一列之後就歸 0 |
| 遊戲中不會出現：呼叫者讓索引保持在 0～15 | ghidra 0x11F8B-0x11F9A fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1425-1429 fd2_composite_battle_tile_map；run 查 0x539FC 的交叉參照，只有這個呼叫者讀寫它 | 修改 | 位址範圍補上加 1 的 0x11F8B |

## L9-13 4:1ffbd79ab50d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取第 3 個參數的值；它決定在哪幾列之後歸 0，0～15 的歸 0 次數都是 12，指令數相同 | ghidra 0x4EB9F, 0x4EBA4, 0x4EBC2-0x4EBCA fd2_blit_buffer_with_per_row_offset；run 自寫腳本依 asm 模擬 0xC0 列：起始索引 0～15 都執行 `XOR DX,DX` 12 次 | 修改 | 原寫索引「決定 `XOR DX,DX` 執行幾次」；遊戲會傳的值次數都相同，不同的是位置 |
| 來源與目的只決定讀寫的位置，不列入 | ghidra 0x4EB96, 0x4EB9C fd2_blit_buffer_with_per_row_offset | 保留 | |

## L15-23 9:31062ab03f6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH10 待命快照、五個驅動呼叫的參數順序與起始索引、指紋項都與正文相同 | ghidra 0x4EB96, 0x4EB9C, 0x4EB9F fd2_blit_buffer_with_per_row_offset；repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 解析：1 張快照、5 個驅動呼叫、1 個追蹤 | 保留 | |

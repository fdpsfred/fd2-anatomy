# tests/func_io/per_row_offset_blit.md

判斷者：agent
commit：e5605b880

## L3-3 1:ad29abbcd229

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址；0xC0 列、每列 0x138 bytes（0x4E 個 dword）、列距 0x140 | ghidra 0x4EB90-0x4EBD8 fd2_blit_buffer_with_per_row_offset；src src/gfx/blitspr.c:2247-2280 fd2_blit_buffer_with_per_row_offset | 修改 | 補上原版位址，其餘不變 |
| 第 r 列的來源起點：標頭之後第 r 列加位移表第（起始索引 + r）mod 16 項，值 0～4 | ghidra 0x4EB96-0x4EBCA fd2_blit_buffer_with_per_row_offset；ghidra 0x627C8-0x627D7 data_fd2_graphics_shimmer_offset_table_16b；src src/gfx/blitspr.c:85-87 data_fd2_graphics_shimmer_offset_table_16b | 修改 | 意思不變，拆成兩句並註明列從 0 起算 |
| 唯一的呼叫者與它在 CH10 傳入的兩個緩衝區 | ghidra 0x4EB90 fd2_blit_buffer_with_per_row_offset；ghidra 0x11F23-0x11F2A, 0x11F64-0x11F76 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1413-1423 fd2_composite_battle_tile_map；run 查 0x4EB90 的交叉參照，只有 0x11F76 一處呼叫 | 修改 | 原本只並列兩個位址；改成寫明 0x11F70 傳來源、0x11F6A 傳目的 |

## L5-7 3:b23c01bc8f00

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個 FDOTHER.DAT 背景資源，0xFA04 bytes，4 byte 標頭加 0x140 × 0xC8 像素 | data FDOTHER.DAT[15]；ghidra 0x106AE-0x106CB, 0x1085E-0x10871 fd2_load_chapter_background_layers；run 自寫腳本：CH10 待命快照中這 0xFA04 bytes 與 FDOTHER.DAT 第 15 項全部相同 | 保留 | |
| 只讀來源，最多讀到起點後 0xF000 bytes，不超過資源 | ghidra 0x4EB96-0x4EB99, 0x4EBAE-0x4EBBC fd2_blit_buffer_with_per_row_offset；run 自寫腳本：16 種起始索引讀取範圍的終點最大是 0xF000，四個案例最大是 0xEFFF | 保留 | |
| 緩衝區 1 是目的，複製 0xF000 bytes；每列最後 8 bytes 不寫 | ghidra 0x4EB9C, 0x4EBB9, 0x4EBCD fd2_blit_buffer_with_per_row_offset；ghidra 0x10876-0x10883 fd2_load_chapter_background_layers；run 計算：0xC0 × 0x140 = 0xF000，不超過緩衝區配置的 0xFA00 | 保留 | |
| 底的每列前 0x138 bytes 是遊戲先前畫好的背景，最後 8 bytes 遊戲從不寫入、與背景像素不同；多寫這 8 bytes 或列距不對看得出來 | repo tools/func_io/compare.md；ghidra 0x10876-0x10883 fd2_load_chapter_background_layers；ghidra 0x11F6A-0x11F76, 0x11FB3 fd2_composite_battle_tile_map；run 查 0x53B03 的交叉參照：這一章的緩衝區配置之後，只有這個函式寫入它的內容；run 自寫腳本：四個案例的 192 列中，每一列多寫一個 dword 都與快照原有的內容不同，快照中的畫面是起始索引 2 的結果，四個案例的輸出都與它不同，彼此也不同 | 修改 | 原寫「目的區是輸入」，但函式不讀目的區；改成底是快照原有的內容，分開說明已畫好的背景與沒有寫過的 8 bytes，以及為什麼看得出來 |
| 起始索引 0、1、7、15；只有一條路徑，起始索引只決定每列的位移與歸 0 的位置 | ghidra 0x4EBA4, 0x4EBAE-0x4EBD2 fd2_blit_buffer_with_per_row_offset；src src/gfx/blitspr.c:2247-2280 fd2_blit_buffer_with_per_row_offset | 修改 | 原寫 15 是「第一列就歸 0」，實際上第一列用第 15 項，之後才歸 0；補上 1 與 7 的作用，刪掉與選值無關的「案例的參數只能是數字與緩衝區」 |
| 16 以上不在遊戲中出現 | ghidra 0x11F64, 0x11F8B-0x11F9A fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1425-1429 fd2_composite_battle_tile_map；run 查畫格索引 0x539FC 的交叉參照，只有這個呼叫者讀寫它 | 保留 | |

## L9-9 1:0f63789c5d92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，returns void；原版的 EAX 是位移表的位址，C 版不保證相同 | ghidra 0x4EBA8, 0x4EBD4-0x4EBD8 fd2_blit_buffer_with_per_row_offset；src src/include/gfx.h:730-731；repo tools/func_io/compare.md | 修改 | 原寫「位移表的位址（0x4EBA8）」，0x4EBA8 是載入位址的指令，表在 0x627C8；原寫 C 版的 EAX 不同，改成原型允許改變它、不保證相同 |
| 不寫任何遊戲全域 | ghidra 0x4EB90-0x4EBD8 fd2_blit_buffer_with_per_row_offset；src src/gfx/blitspr.c:2247-2280 fd2_blit_buffer_with_per_row_offset | 保留 | |

## L11-30 20:073d2c8aec0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（第 11-30 行）：CH10 待命快照、回傳值不比、四個案例各用同樣的兩個緩衝區；參數順序是來源、目的、起始索引 | ghidra 0x4EB96, 0x4EB9C, 0x4EB9F fd2_blit_buffer_with_per_row_offset；repo tools/func_io/spec.md；run 逐行對照正文與工具語法，相符 | 保留 | |

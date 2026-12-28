# tests/func_io/tile_blit_24x24_remap.md

判斷者：agent
commit：7bf284fb9

## L3-3 1:0ddbaba1cd81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的四個參數、所在檔案與位址；把 24 × 24 的 RLE 圖塊經換色表畫進緩衝區 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap；src src/gfx/blittile.c:852-912 fd2_tile_blit_24x24_remap | 修改 | 補上原版位址 |
| 唯一的呼叫者對範圍標記不是 0xFF 的格子使用它 | ghidra 0x121FA-0x12225 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1530-1534 fd2_composite_battle_tile_map | 修改 | 新增：原本沒有寫遊戲什麼時候呼叫它；0x4DCC6 只有 0x12220 一個引用 |
| 圖塊表取自 CH08 待命快照，是圖塊表 7，內容就是 FDSHAP.DAT 第 14 筆 | data FDSHAP.DAT[14]；data FDFIELD.DAT[22]；src src/life/main.c:451-455；run 自寫腳本比對快照：chapter_id 是 7，指標指向的 bytes 與第 14 筆整筆相同 | 修改 | 補上是哪一筆資源 |
| 換色表取自同一張快照，內容就是 FDOTHER.DAT 第 3 筆 | data FDOTHER.DAT[3]；ghidra 0x12164-0x1217C fd2_composite_battle_tile_map；run 自寫腳本比對快照：指標指向的 bytes 與第 3 筆的 5990 bytes 整筆相同 | 修改 | 補上換色表來自哪個遊戲檔 |

## L5-10 5:4300c97b3f0c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選的圖塊與計數規格相同 | repo tests/timing/tile_blit_24x24_remap.md | 修改 | 原寫純文字路徑，改成連結 |
| 圖塊 9 四種命令都有，走到真實資料中的全部路徑 | data FDSHAP.DAT[14]+0x1576；run 自寫腳本解碼 FDSHAP.DAT 33 個圖塊表的 8256 個圖塊：以命令種類加上是否結束一列區分，出現的路徑共 7 種，圖塊 9 全部都有，它的命令數是連續填色 27、隔點填色 1、逐像素轉換 49、就地轉換 39 | 保留 |  |
| 圖塊 12 每列都是一個長度 24 的連續填色 | data FDSHAP.DAT[14]+0x1BD2；run 自寫腳本解碼：24 個命令，都是長度 24 的連續填色 | 修改 | 原寫「連續填色長度 24」；補上整個圖塊只有這種命令 |
| 圖塊 3 逐像素轉換的長度到 24 | data FDSHAP.DAT[14]+0xA08；run 自寫腳本解碼：逐像素轉換 58 個，最長 24，出現一次，另有連續填色 42 個 | 保留 |  |
| 圖塊 86 就地轉換的長度到 24 | data FDSHAP.DAT[14]+0x704B；run 自寫腳本解碼：就地轉換 24 個，其中 17 個長度 24，另有連續填色 16 個、逐像素轉換 12 個 | 保留 |  |

## L12-12 1:59f0101e9ccd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 8 章地圖的初始內容只會畫到圖塊 3 | data FDFIELD.DAT[21]；data FDSHAP.DAT[15]；ghidra 0x12239-0x12261, 0x121CB-0x121F8 fd2_composite_battle_tile_map；run 自寫腳本讀 29 × 45 格並計入圖塊動畫換用的圖像：4 個圖塊中只有 3 會畫到，有 4 格 | 修改 | 新增：原本的寫法像是 4 個圖塊在這一章都會這樣畫 |
| 真實資料沒有走到以隔點填色結束的列與繞回的列 | ghidra 0x4DD02-0x4DD18, 0x4DCF3, 0x4DD23, 0x4DD38 fd2_tile_blit_24x24_remap；run 自寫腳本解碼 FDSHAP.DAT 33 個圖塊表的 8256 個圖塊：每列都剛好扣到 24 欄，沒有一列以隔點填色結束 | 修改 | 新增：原本沒有寫出沒走到的情形 |

## L14-14 1:eb3036bd7bd6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 4 個案例依序使用第 0～3 張換色表 | repo tests/func_io/tile_blit_24x24_remap.md；data FDOTHER.DAT[3] | 修改 | 新增：位移欄 0x6～0x12 是位移表的第 0～3 項 |
| 呼叫者依圖塊動畫畫格選用第 0～10 張 | ghidra 0x12164-0x1217C fd2_composite_battle_tile_map；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup | 修改 | 新增：查表的 20 個值是 0～10 再降回 1 |
| 換色表只決定寫入的值，不影響路徑 | ghidra 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C fd2_tile_blit_24x24_remap | 修改 | 新增：四處查表之後沒有分支看查到的值 |
| 遊戲的列距是 0x1C8 | run 自寫腳本：呼叫 fd2_composite_battle_tile_map 的 27 處，前面都有推入 0x1C8 的指令；src src/include/gfx.h:47 | 保留 |  |
| 圖塊 3 的案例用列距 0x140，目的位址從 +0x10 開始，驗證換列的位移 | ghidra 0x4DCD8, 0x4DD47 fd2_tile_blit_24x24_remap；repo tests/func_io/tile_blit_24x24_remap.md | 修改 | 原寫「另有一個案例用 0x140」；補上是哪個案例、起點與用途 |

## L16-20 4:485bf5391825

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 複製整個圖塊表 0x2D484 bytes，函式只讀那個圖塊的命令串流 | data FDSHAP.DAT[14]；ghidra 0x4DCE3, 0x4DCF5, 0x4DD0B, 0x4DD25 fd2_tile_blit_24x24_remap；run 自寫腳本：第 14 筆的長度是 0x2D484 | 保留 |  |
| 緩衝區 1 複製 0x100 bytes，以像素值為索引 | ghidra 0x4DCDD, 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C fd2_tile_blit_24x24_remap | 保留 |  |
| 緩衝區 2 清零；就地轉換讀回目的 byte 來查表，所以是輸入 | ghidra 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap；repo tools/func_io/func_io.py:517-522 | 保留 |  |
| 隔點填色略過的像素保持 0，寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | ghidra 0x4DD10-0x4DD11 fd2_tile_blit_24x24_remap；run 自寫腳本以各案例的換色表換算：第 0～3 張換色表都沒有值為 0 的項 | 修改 | 補上寫入值都不是 0，這是雜湊看得出略過像素的前提 |
| 就地轉換讀到的目的 byte 都是 0，沒有涵蓋目的像素不是 0 的情形 | ghidra 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap；run 自寫腳本模擬 4 個案例：圖塊 9 就地轉換 68 個像素、圖塊 86 是 491 個，讀到的值全部是 0 | 修改 | 新增：原本只寫目的緩衝區是輸入，沒有寫這份規格在這一點上的限制 |

## L22-22 1:4e123c4ec4f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，AL 留著最後一個寫入的像素值，不比對 EAX | ghidra 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C, 0x4DD47-0x4DD51 fd2_tile_blit_24x24_remap；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「EAX 留著最後一個像素」；寫明是換色後寫入的值，並寫出因此不比對 EAX |
| 不寫遊戲全域 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap | 保留 | 寫入只經 EDI 與堆疊 |

## L24-47 24:236afe27aaff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 8 章待命快照、回傳值不比、4 個案例的圖塊位移、換色表位移、列距與目的位址 | repo tools/func_io/func_io.py:121-255；data FDSHAP.DAT[14]；run 逐行對照：圖塊 9、12、3、86 在位移表中的值依序是 0x1576、0x1BD2、0xA08、0x704B，與四個呼叫相同 | 保留 |  |

# tests/func_io/tile_blit_24x24_remap.md

判斷者：agent
commit：7bf284fb9

## L3-3 1:922ebff62dbb

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的四個參數、所在檔案與位址；把 24 × 24 的 RLE 圖塊經換色表畫進緩衝區 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap；src src/gfx/blittile.c:852-912 fd2_tile_blit_24x24_remap | 修改 | 補上原版位址 |
| 唯一的呼叫者對範圍標記不是 0xFF 的格子使用它 | ghidra 0x121FA-0x12225 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1530-1534 fd2_composite_battle_tile_map | 修改 | 新增：原本沒有寫遊戲什麼時候呼叫它；0x4DCC6 只有 0x12220 一個引用 |
| 圖塊表取自 CH26 待命快照，是圖塊表 25，內容就是 FDSHAP.DAT 第 50 筆 | data FDSHAP.DAT[50]；src src/life/main.c:451-455；run 自寫腳本比對快照：章節編號是 25，指標指向的 bytes 與第 50 筆整筆相同 | 修改 | 原用 CH08 的圖塊表 7；那張表沒有長度 2 的隔點填色 |
| 換色表取自同一張快照，內容就是 FDOTHER.DAT 第 3 筆 | data FDOTHER.DAT[3]；ghidra 0x12164-0x1217C fd2_composite_battle_tile_map；run 自寫腳本比對 CH26 待命快照：指標指向的 bytes 與第 3 筆的 5990 bytes 整筆相同 | 修改 | 補上換色表來自哪個遊戲檔 |

## L5-9 4:a53076d7619f

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個圖塊在第 26 章地圖的初始內容都會畫到 | ghidra 0x12239-0x12261, 0x121CB-0x121F8 fd2_composite_battle_tile_map；data FDSHAP.DAT[51]；run 自寫腳本數 CH26 待命快照的 31 × 47 格：圖塊 38 有 7 格、1 有 44 格、75 有 433 格，屬性都沒有動畫旗標 | 修改 | 原本選圖塊 9、12、3、86，與計數規格相同；換了圖塊表，改選這一章真的會畫的圖塊 |
| 圖塊 38 四種命令都有，一個隔點填色長度 2；這種長度只有 5 個圖塊有 | ghidra 0x4DD10-0x4DD12 fd2_tile_blit_24x24_remap；data FDSHAP.DAT[50]+0x455F；run 自寫腳本解碼 FDSHAP.DAT 的 8256 個圖塊：第 50 筆的 38、40，第 56 筆的 218，第 58 筆的 167、219；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：0x4DD12 跳回 0x4DD10 | 修改 | 原本的案例沒有走到這個跳回 |
| 圖塊 1 的連續填色、逐像素轉換與就地轉換長度都到 24 | data FDSHAP.DAT[50]+0x26C；run 自寫腳本解碼：長度 24 的依序有 2、3、12 個 | 修改 | 取代圖塊 12、3、86 的三個案例 |
| 圖塊 75 是用得最多的圖塊，有連續填色、逐像素轉換與就地轉換 | data FDSHAP.DAT[50]+0x8EDD；run 自寫腳本解碼：連續填色 20 個、逐像素轉換 104 個、就地轉換 84 個，地圖中 433 格，比其他圖塊都多 | 修改 | 取代原有的圖塊 3 驗證另一種列距 |

## L11-11 1:08b3b2cb6551

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDSHAP.DAT 沒有以隔點填色結束的列與繞回的列，案例沒有走到 | ghidra 0x4DD02-0x4DD18, 0x4DCF3, 0x4DD23, 0x4DD38 fd2_tile_blit_24x24_remap；run 自寫腳本解碼 FDSHAP.DAT 33 個圖塊表的 8256 個圖塊：每列都剛好扣到 24 欄，沒有一列以隔點填色結束；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：沒走到的指令只有 0x4DD18 | 修改 | 新增：原本沒有寫出沒走到的情形 |

## L13-13 1:d50c37b12551

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖塊 38 兩個案例、其餘各一個；4 個案例依序使用第 0～3 張換色表 | repo tests/func_io/tile_blit_24x24_remap.md；data FDOTHER.DAT[3] | 修改 | 新增：位移欄 0x6～0x12 是位移表的第 0～3 項 |
| 呼叫者依圖塊動畫畫格選用第 0～10 張 | ghidra 0x12164-0x1217C fd2_composite_battle_tile_map；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup | 修改 | 新增：查表的 20 個值是 0～10 再降回 1 |
| 換色表只決定寫入的值，不影響路徑 | ghidra 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C fd2_tile_blit_24x24_remap | 修改 | 新增：四處查表之後沒有分支看查到的值 |
| 遊戲的列距是 0x1C8 | run 自寫腳本：呼叫 fd2_composite_battle_tile_map 的 27 處，前面都有推入 0x1C8 的指令；src src/include/gfx.h:47 | 保留 |  |
| 圖塊 75 的案例用列距 0x140，目的位址從 +0x10 開始，驗證換列的位移 | ghidra 0x4DCD8, 0x4DD47 fd2_tile_blit_24x24_remap；repo tests/func_io/tile_blit_24x24_remap.md | 修改 | 原寫「另有一個案例用 0x140」；補上是哪個案例、起點與用途 |

## L15-21 6:0ec209a2969a

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 複製整個圖塊表 0xAA2C bytes，函式只讀那個圖塊的命令串流 | data FDSHAP.DAT[50]；ghidra 0x4DCE3, 0x4DCF5, 0x4DD0B, 0x4DD25 fd2_tile_blit_24x24_remap；run 自寫腳本：第 50 筆的長度是 0xAA2C | 修改 | 圖塊表換成第 26 章的，長度跟著改 |
| 緩衝區 1 複製 0x100 bytes，以像素值為索引 | ghidra 0x4DCDD, 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C fd2_tile_blit_24x24_remap | 保留 |  |
| 就地轉換讀回目的 byte 來查表，所以緩衝區 2 是輸入；兩個案例清零、兩個從快照複製 | ghidra 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap；repo tools/func_io/func_io.py:517-522 | 修改 | 原本全部清零 |
| 清零的案例：隔點填色略過的像素保持 0，寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | ghidra 0x4DD10-0x4DD11 fd2_tile_blit_24x24_remap；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：圖塊 38 略過 5 個像素，四個案例寫入的值都不是 0，第 0～3 張換色表都沒有值為 0 的項 | 修改 | 補上寫入值都不是 0，這是雜湊看得出略過像素的前提 |
| `over_view` 的兩個案例讀到的目的 byte 都不是 0，有 22 種與 20 種值，換成的值都與原值不同；清零的只查到第 0 項 | ghidra 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap；src src/include/gfx.h:47-49；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：就地轉換圖塊 1 有 348 個像素、圖塊 38 有 304 個，逐一比對讀到的值與換色後的值 | 修改 | 原寫這份規格沒有涵蓋目的像素不是 0 的就地轉換；新的案例涵蓋了 |

## L23-23 1:4e123c4ec4f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，AL 留著最後一個寫入的像素值，不比對 EAX | ghidra 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C, 0x4DD47-0x4DD51 fd2_tile_blit_24x24_remap；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「EAX 留著最後一個像素」；寫明是換色後寫入的值，並寫出因此不比對 EAX |
| 不寫遊戲全域 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap | 保留 | 寫入只經 EDI 與堆疊 |

## L25-48 24:b4913591a178

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 26 章待命快照、回傳值不比、4 個案例的圖塊位移、換色表位移、列距與目的位址 | repo tools/func_io/func_io.py:121-255；data FDSHAP.DAT[50]；run 逐行對照：圖塊 38、1、75 在位移表中的值依序是 0x455F、0x26C、0x8EDD，與四個呼叫相同；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：四個案例都執行完，沒有讀到沒提供的 byte | 修改 | 換了快照、圖塊與兩個案例的目的緩衝區 |

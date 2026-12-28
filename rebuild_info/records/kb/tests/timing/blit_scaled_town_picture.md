# tests/timing/blit_scaled_town_picture.md

判斷者：agent
commit：bdd6dcfad

## L3-3 1:faaebb16fe7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的參數、檔案與位址，是一般 C 函式 | src src/gfx/blittile.c:286-323 fd2_blit_scaled_town_picture；ghidra 0x2FB9F-0x2FC84 fd2_blit_scaled_town_picture | 修改 | 標題原寫「姿勢縮放」；縮放的是城鎮畫面，不是人物的姿勢，標題改成城鎮畫面縮放 |
| 進入與離開設施的動畫每個畫格呼叫一次，畫格之間沒有等待 | ghidra 0x2D1CB-0x2D261 fd2_enter_town_facility；ghidra 0x2E5EB-0x2E680 fd2_run_town_shop_menu；ghidra 0x2FEE9-0x2FF7E fd2_run_town_tavern_menu；ghidra 0x3095F-0x309F4 fd2_run_town_church_menu；ghidra 0x11D40-0x11DED fd2_set_vga_palette_range；ghidra 0x37795-0x377A0 | 修改 | 原寫「四個呼叫者的縮放動畫」；補上是什麼動畫。設定調色盤的函式只有 `OUT`，沒有等待 |
| 每格另外只有 64000 byte 的 `memmove` 與 256 色的調色盤，動畫執行的指令大部分是本函式的 | ghidra 0x2D230-0x2D25A fd2_enter_town_facility；ghidra 0x373FE-0x3740F memmove；ghidra 0x11D5B-0x11DED fd2_set_vga_palette_range；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：遊戲會傳的六組每次 620351～1121493 條指令，`memmove` 是 16000 次 `MOVSD` 的重複，調色盤是 256 圈、每圈連同 4 次 `outp` 是 71～75 條 | 修改 | 原寫「動畫的長度由它的指令數決定」；寫 VGA 與調色盤所花的時間沒有量過，改成能查證的說法 |

## L5-5 1:1105b426dce0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個呼叫者的 i 的範圍與計算參數的位址 | ghidra 0x2D1BC-0x2D227, 0x2D25D-0x2D261 fd2_enter_town_facility；ghidra 0x2E5DC-0x2E647, 0x2E67D-0x2E680 fd2_run_town_shop_menu；ghidra 0x2FEDA-0x2FF45, 0x2FF7B-0x2FF7E fd2_run_town_tavern_menu；ghidra 0x30950-0x309BB, 0x309F1-0x309F4 fd2_run_town_church_menu | 修改 | 原來只列兩個呼叫者的位址，而且範圍沒有包含最後的 `PUSH`；補上酒館與教會 |
| 步長與中心的公式，除法捨去小數 | ghidra 0x2D1CB-0x2D227 fd2_enter_town_facility；src src/field/chtrans.c:625-638 fd2_enter_town_facility | 修改 | 公式不變；補上捨去小數（`IDIV`） |
| 表值是設施在城鎮畫面上的位置，各 18 筆 | ghidra 0x52635 data_fd2_chapter_town_facility_x_table；ghidra 0x52647 data_fd2_chapter_town_facility_y_table；src src/table/chtab2.c:168-172 data_fd2_chapter_town_facility_x_table | 修改 | 新增；原來沒有說明「表值」是哪一張表 |

## L7-10 4:0f8b5aa8b525

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| i = 0 是 1:1，沒有跳過的列與欄 | ghidra 0x2FBAF-0x2FBD2 fd2_blit_scaled_town_picture；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：0x2FC35、0x2FC3F、0x2FC5D、0x2FC65 都沒有跳 | 保留 |  |
| (10, 10) 的 i = 1、5、10：左邊與上邊在畫面外，跳過的列與欄隨倍率增加 | ghidra 0x2FC30-0x2FC35, 0x2FC5B-0x2FC5D fd2_blit_scaled_town_picture；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：跳過的列是 3、16、67，欄是 3、22、93 | 保留 | 「改變」寫明是增加 |
| (196, 8)、i = 10：只有來源的上邊在畫面外 | ghidra 0x52635, 0x52647；ghidra 0x2FC30-0x2FC35 fd2_blit_scaled_town_picture；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 7 個驅動呼叫：第 5 次有跳過的列、沒有跳過的欄，指令數與第 6 次不同 | 修改 | 原來第 5 次用 (242, 31)，與第 6 次走同樣的路徑；換成只有上邊在畫面外的表值 |
| (59, 163)、i = 10：整個輸出都在來源內 | run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：第 6 個呼叫的四個邊界跳躍都沒有跳 | 保留 |  |

## L12-12 1:77936c51d9b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者的值走不到下邊與右邊之外 | ghidra 0x2FC37-0x2FC3F, 0x2FC5F-0x2FC65 fd2_blit_scaled_town_picture；run 自寫腳本以記憶體中的 18 筆表值配上 i = 0～10 算出每一列與每一欄的來源座標：沒有一個達到 0x6400 或 0xA000 | 修改 | 結論不變；補上依據，並寫明最後一組值遊戲不會傳 |
| 步長 0x100 的呼叫四邊都有跳過的列與欄 | run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：第 7 個呼叫跳過上下各 50 列、左右各 80 欄 | 保留 |  |
| 每個條件跳躍的兩個方向都走到 | run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 7 個呼叫：0x2FC0F、0x2FC35、0x2FC3F、0x2FC59、0x2FC5D、0x2FC65 合計兩個方向都有執行 | 修改 | 新增：涵蓋的路徑要寫明 |

## L14-14 1:777819f57169

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來源是內容為 0 的緩衝區，像素的值只被複製 | repo tools/timing/spec.md；ghidra 0x2FC76-0x2FC79 fd2_blit_scaled_town_picture | 保留 |  |
| `memset` 照常執行並計入，沒有等待 tick 的呼叫 | ghidra 0x2FBA4, 0x2FBE3 fd2_blit_scaled_town_picture；ghidra 0x375C0；repo tools/timing/spec.md | 保留 | 函式只呼叫 `__CHK` 與 `memset` |
| `memset` 的指令數取決於位址除以 32 的餘數，兩邊都是 0x18 | ghidra 0x3DD16-0x3DD21, 0x3DD4B-0x3DD55；run 以 `timing.py` 的 `Snap` 讀原版與重建版的第 2 章待命快照：`data_fd2_graphics_work_area_ptr` 是 0x246018 與 0x23E018 | 修改 | 新增；這是指紋沒有涵蓋、但會影響計數的輸入 |

## L16-18 3:43fbae184a0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分支只看來源座標，座標由第 1、2、4 個參數算出，列數與欄數固定；第 3 個參數只是讀取的位址 | ghidra 0x2FBAF-0x2FBD2, 0x2FBF5-0x2FC0F, 0x2FC30-0x2FC48, 0x2FC4E-0x2FC65, 0x2FC76 fd2_blit_scaled_town_picture | 修改 | 結論不變；補上固定次數的兩個迴圈條件 |

## L20-30 11:365517302b6a

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章待命快照、7 個呼叫的參數與正文相同、指紋項與正文的表相同 | run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 7 個驅動呼叫：全部返回，每條指令與跳躍方向都走到，(196, 8)、i = 10 依公式算出 26368、1024、38；repo tools/timing/spec.md | 修改 | 第 5 次的參數改變 |

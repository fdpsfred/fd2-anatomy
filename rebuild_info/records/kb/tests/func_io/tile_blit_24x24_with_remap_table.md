# tests/func_io/tile_blit_24x24_with_remap_table.md

判斷者：agent
commit：01780eb35

## L3-3 1:516e0afe4b9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的四個參數、所在檔案與位址；把 24 × 24 的圖塊圖像經換色表畫進緩衝區 | ghidra 0x4DD52-0x4DDD6 fd2_tile_blit_24x24_with_remap_table；src src/gfx/blittile.c:1496-1556 fd2_tile_blit_24x24_with_remap_table | 修改 | 補上原版位址 |
| 唯一的呼叫者對範圍標記不是 0xFF 的格子使用它 | ghidra 0x12BD6-0x12C05 fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:139-145 fd2_blit_animated_tile_at_pos | 修改 | 新增：原本只有標題提到移動範圍，沒有寫遊戲什麼時候呼叫它 |
| 選移動目的地，以及選攻擊、法術與道具的目標時，可選範圍內的格子都有標記 | ghidra 0x18F6A-0x18F86 fd2_player_inline_action_menu_dispatch；src src/ui_menu/menu.c:417-428,611-616；src src/spell/spellsel.c:425-434；src src/ui_menu/status.c:698-706；src src/battle/btl_aitg.c:685-735 fd2_compute_aoe_targets | 修改 | 新增；標題原寫「移動範圍內」，但標記也用在選目標的範圍，標題改成「範圍標記內」 |
| 圖像取自 CH27 待命快照的圖塊表，內容就是 FDSHAP.DAT 第 52 筆 | data FDSHAP.DAT[52]；ghidra 0x12B74-0x12B7E fd2_blit_animated_tile_at_pos；run 自寫腳本比對快照：指標指向的 bytes 與第 52 筆整筆相同，圖塊屬性表與第 53 筆整筆相同 | 保留 | |
| 換色表取自同一張快照，內容就是 FDOTHER.DAT 第 3 筆 | data FDOTHER.DAT[3]；ghidra 0x12B8C-0x12B96 fd2_blit_animated_tile_at_pos；run 自寫腳本比對快照：指標指向的 bytes 與第 3 筆的 5990 bytes 整筆相同 | 修改 | 補上換色表來自哪個遊戲檔 |

## L5-13 8:67fee5970c96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者對帶 `TILE_ATTR_OVER_CHARS` 的圖塊取「編號 + 1」的圖像，另帶 `TILE_ATTR_ANIM_STEP_2` 時也會取「編號 + 3」 | ghidra 0x12B5C-0x12B7E fd2_blit_animated_tile_at_pos；src src/include/battle.h:75-79,97-99 | 修改 | 新增：原本沒有寫「會傳進來的圖像」怎麼算出來 |
| 第 27 章的圖塊表照這個規則有 19 張不同的圖像，合起來四種命令都有 | data FDSHAP.DAT[52]；data FDSHAP.DAT[53]；run 自寫腳本：帶這個屬性的圖塊取到的圖像共 22 次，圖像 35、37、39 各被兩個圖塊取到，不同的圖像是 19 張，命令數是連續填色 439、隔點填色 35、逐像素轉換 670、跳過 667 | 修改 | 原寫「有 22 張」；22 把被兩個圖塊取到的三張圖像重複計算。原本引用計數規格的解碼當依據，那份文件沒有單獨寫出這個數字，刪掉引用 |
| 圖像 225 的隔點填色最多（9 個），四種命令都有 | run 自寫腳本解碼 19 張：20、9、16、28 個命令，圖像 229 同數 | 修改 | 補上圖像 229 同數 |
| 圖像 33 是圖塊 32 的「編號 + 1」圖像，四種命令都有，跳過最多（78 個） | data FDSHAP.DAT[53]；run 自寫腳本解碼：16、4、58、78 個命令，圖像 39 的跳過也是 78 個，其他都較少 | 修改 | 補上是哪個圖塊的哪一張，以及 78 是最大值、圖像 39 同數 |
| 圖像 41 是圖塊 38 的「編號 + 3」圖像，只有連續填色與逐像素轉換 | data FDSHAP.DAT[53]；run 自寫腳本解碼：40、0、51、0 個命令，圖塊 38 的屬性是 0x88，圖塊 40 的屬性是 0 | 修改 | 補上它是「編號 + 3」的圖像 |
| 圖像 183 只有逐像素轉換與跳過 | run 自寫腳本解碼：0、0、24、48 個命令 | 保留 | |
| 圖像 189 最長（494 bytes），四種命令都有，隔點填色一個 | run 自寫腳本解碼 19 張：27、1、49、39 個命令，494 是唯一的最大值 | 修改 | 補上四種命令都有 |
| 圖像 171 只有連續填色與逐像素轉換，沒有跳過，341 bytes | run 自寫腳本解碼：26、0、22、0 個命令，341 bytes | 保留 | |
| 圖像 45 有連續填色、逐像素轉換與跳過，每列兩個跳過 | run 自寫腳本解碼：24、0、48、48 個命令，24 列都是兩個跳過 | 修改 | 原寫只有「每列兩個跳過」；圖像 183 也是每列兩個，補上命令組合才看得出差別 |

## L15-19 3:2393f98f490a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖塊 38、44 有定義，但第 27 章地圖的初始內容沒有用到 | data FDFIELD.DAT[78]；data FDSHAP.DAT[53]；run 自寫腳本讀 31 × 57 格：帶 `TILE_ATTR_OVER_CHARS` 的圖塊編號只有 32、36、160、164、166、168、170、172、180、182、188、190、224、228，快照中的地圖與檔案的圖塊編號相同 | 修改 | 新增：原寫「會傳進來」，像是每張在遊戲中都會用到 |
| 7 個案例依序使用第 0～6 張換色表 | repo tests/func_io/tile_blit_24x24_with_remap_table.md；data FDOTHER.DAT[3] | 修改 | 新增：位移欄 0x6～0x1E 是位移表的第 0～6 項 |
| 呼叫者依圖塊動畫畫格選用第 0～10 張 | ghidra 0x12B80-0x12B96 fd2_blit_animated_tile_at_pos；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup | 修改 | 新增：查表的 20 個值是 0～10 再遞減到 1 |
| 換色表只決定寫入的值，不影響路徑 | ghidra 0x4DD61, 0x4DD82, 0x4DD98, 0x4DDB2, 0x4DD6F-0x4DDD0 fd2_tile_blit_24x24_with_remap_table | 修改 | 新增 |
| 真實資料沒有走到繞回的列、長度大於 1 的隔點填色與以隔點填色結束的列 | ghidra 0x4DD7F-0x4DD8A, 0x4DD93-0x4DDA4 fd2_tile_blit_24x24_with_remap_table；run 自寫腳本解碼 FDSHAP.DAT 全部 33 份圖塊表的這類圖像共 243 張：每列都剛好扣到 24 欄，隔點填色的長度全部是 1，而且都不在列尾 | 修改 | 新增：原本沒有寫出沒走到的情形 |

## L21-27 5:390d13b71fa7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列距是 `WORK_AREA_PITCH`（0x1C8） | ghidra 0x12BF9 fd2_blit_animated_tile_at_pos；src src/include/gfx.h:47 | 保留 | |
| 緩衝區 0 複製 0x258 bytes，是所有圖塊表中這類圖像的最大長度；函式只讀圖像本身 | data FDSHAP.DAT[2]；ghidra 0x4DD6F, 0x4DD81, 0x4DD97, 0x4DDB1 fd2_tile_blit_24x24_with_remap_table；run 自寫腳本解碼 243 張，最大值 600 bytes | 修改 | 原寫「最長的真實圖像」，沒有說比較的範圍；與正文的「最長（494 bytes）」看起來矛盾 |
| 緩衝區 1 複製 0x100 bytes，以來源像素值為索引 | ghidra 0x4DD69, 0x4DD82, 0x4DD98, 0x4DDB2 fd2_tile_blit_24x24_with_remap_table | 保留 | |
| 緩衝區 2 清零，函式只寫不讀 | ghidra 0x4DD86, 0x4DD9C-0x4DD9D, 0x4DDB6, 0x4DDC4 fd2_tile_blit_24x24_with_remap_table；repo tools/func_io/func_io.py:517-522 | 保留 | |
| 7 個案例寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | run 自寫腳本以各案例的換色表換算寫入值：7 個案例都沒有 0 | 修改 | 補上寫入值都不是 0，這是雜湊看得出略過像素的前提 |

## L29-29 1:673995c747b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，AL 留著最後一個命令 byte 或換色後的像素值，不比對 EAX | ghidra 0x4DD6F, 0x4DD82, 0x4DD98, 0x4DDB2, 0x4DDCC-0x4DDD6 fd2_tile_blit_24x24_with_remap_table；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「EAX 留著最後讀進 AL 的值」；寫明是哪兩種值，並寫出因此不比對 EAX |
| 不寫遊戲全域 | ghidra 0x4DD52-0x4DDD6 fd2_tile_blit_24x24_with_remap_table | 保留 | 寫入只經 EDI 與堆疊 |

## L31-69 39:39201594ad9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 27 章待命快照、回傳值不比、7 個案例的圖像與換色表位移、列距 | repo tools/func_io/func_io.py:121-255；data FDSHAP.DAT[52]；run 逐行對照：圖像 N 的位移欄都等於 6 + 4 × N，與正文的 7 個圖像編號相同，列距都是 0x1C8 | 保留 | |

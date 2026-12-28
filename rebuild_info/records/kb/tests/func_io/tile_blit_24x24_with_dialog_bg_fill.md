# tests/func_io/tile_blit_24x24_with_dialog_bg_fill.md

判斷者：agent
commit：9101ac46b

## L3-3 1:e77bc0c7723a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；畫 24 × 24、透明處填 0x49 | ghidra 0x4DF4C-0x4DFBF fd2_tile_blit_24x24_with_dialog_bg_fill；ghidra 0x4DF60-0x4DF62, 0x4DFA6-0x4DFAF；src src/gfx/blittile.c:1290-1352 fd2_tile_blit_24x24_with_dialog_bg_fill | 修改 | 補上原版位址 |
| 畫的是城鎮清單面板的頭像格 | ghidra 0x2DC43 fd2_render_town_menu_panels；ghidra 0x2EBAF fd2_render_party_roster_grid；ghidra 0x2ECBE fd2_render_party_roster_with_item_stat_preview；ghidra 0x30BFA fd2_render_revive_members_grid；ghidra 0x311AC fd2_render_promote_candidates_grid | 保留 | 呼叫者只有這五處 |
| 圖像取自 FDICON.B24，遊戲中由 `fd2_load_map_sprites_to_cache` 讀進快取，呼叫者傳入快取中的圖像 | ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；ghidra 0x2DC17-0x2DC25, 0x2EB80-0x2EB8F, 0x2EC90-0x2ECA0, 0x30BCB-0x30BDC, 0x3117E-0x3118E；ghidra 0x53A61 data_fd2_map_sprite_cache | 修改 | 原寫「頭像快取」；這個快取放的是地圖小圖，不是對話頭像，改稱地圖小圖快取 |

## L5-13 8:11a8085342a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個形態 12 張圖像，呼叫者只畫第 0～2 張 | ghidra 0x2DBE8-0x2DBF3, 0x2EAA1-0x2EAAE, 0x2EBF1-0x2EBFF, 0x30A58-0x30A66, 0x3102A-0x31038；ghidra 0x2DA19-0x2DA28；ghidra 0x111A2-0x111AB, 0x11180 fd2_load_map_sprites_to_cache | 修改 | 原寫「140 個頭像」；檔案的分組是形態（form_id），不是頭像編號，全文改稱形態。畫格計數是 0～3，3 改用第 1 張 |
| 9 張與計數規格相同，合起來涵蓋四種命令 | repo tests/timing/tile_blit_24x24_with_dialog_bg_fill.md；run 自寫腳本解析兩份規格區塊：9 個圖像位移相同、順序相同，解碼 9 張圖像，四種命令的總數都不是 0 | 修改 | 原寫「第 0～2 張圖像四種命令都有用到」，像是每張都有；420 張中只有 79 張四種都有。改寫成選的 9 張合起來涵蓋，並加連結 |
| 案例名稱的 `p`、`f` 是形態編號與第幾張；括號內是檔案位移 | data FDICON.B24+0x6-0x1A45；run 自寫腳本：9 個案例的位移都等於位移表第 12 × 形態 + 張 項 | 修改 | 新增案例名稱的讀法 |
| 形態 85 第 2 張的連續填色與逐像素複製最多 | run 自寫腳本解碼 140 個形態的第 0～2 張共 420 張：連續填色 51 個、逐像素複製 61 個，都是唯一的最大值 | 保留 | |
| 形態 6 第 0 張的隔點填色最多，四種命令都有 | run 自寫腳本解碼 420 張：30、8、44、44 個命令，隔點填色 8 個是最大值，共 10 張同數 | 修改 | 補上數量與另有同數的圖像 |
| 形態 13 第 0 張的填底色最多 | run 自寫腳本解碼 420 張：54 個是最大值，形態 45、63 的第 0 張同數 | 修改 | 補上數量與另有兩張同數 |
| 形態 18 第 2 張最長，504 bytes | run 自寫腳本解碼 420 張：504 是唯一的最大值 | 保留 | |
| 形態 39 第 0 張最短，24 bytes，每列一個填底色命令，整張空白 | run 自寫腳本解碼 420 張：24 個填底色命令、長度都是 24，共 45 張是 24 bytes | 修改 | 補上每列一個命令、整張空白，以及另有許多張同長 |
| 形態 0 第 0、1、2 張是第一個形態的三張動畫畫格 | data FDICON.B24+0x6-0x11；ghidra 0x2DBE8-0x2DC22 fd2_render_town_menu_panels | 保留 | |
| 形態 139 第 2 張是最後一個形態的第 2 張，也是空白的 | data FDICON.B24+0x4；run 自寫腳本：檔案共 1680 張，即 140 個形態，這張只有 24 個填底色命令 | 修改 | 補上這張是空白的 |

## L15-17 2:116abfb8b3df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 真實資料沒有走到繞回的列、長度大於 1 的隔點填色與以隔點填色結束的列 | ghidra 0x4DF79, 0x4DF89-0x4DF91, 0x4DFA0, 0x4DFB1 fd2_tile_blit_24x24_with_dialog_bg_fill；run 自寫腳本解碼 420 張：每列都剛好扣到 24 欄，隔點填色的長度全部是 1，而且都不在列尾 | 修改 | 新增：原本沒有寫出沒走到的情形 |
| 五個呼叫點的列距都是 `SCREEN_PITCH`（0x140） | ghidra 0x2DC27, 0x2EB91, 0x2ECA2, 0x30BDE, 0x31190；src src/include/gfx.h:12-16 | 修改 | 補上「五個呼叫點都傳」 |

## L19-22 3:66c3094ad33a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個 FDICON.B24（624010 bytes），傳圖像的檔案位移；函式只讀圖像本身 | data FDICON.B24+0x0-0x98589；repo tools/func_io/func_io.py:353-354；ghidra 0x4DF64, 0x4DF76, 0x4DF88, 0x4DF9E fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | |
| 緩衝區 1 清零，函式只寫不讀 | ghidra 0x4DF77, 0x4DF89-0x4DF8A, 0x4DF9E, 0x4DFAF, 0x4DFB5；repo tools/func_io/func_io.py:517-522 | 保留 | |
| 寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | run 自寫腳本解碼 9 張圖像：寫入的最小值是 20，420 張也沒有寫入 0 的 | 修改 | 補上寫入值都不是 0，這是雜湊看得出略過像素的前提 |

## L24-24 1:1f8b8b92b7f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，AL 留著最後一個命令 byte、像素值或底色 0x49，不比對 EAX | ghidra 0x4DF64, 0x4DF76, 0x4DF88, 0x4DFAD, 0x4DFB5-0x4DFBF fd2_tile_blit_24x24_with_dialog_bg_fill；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「EAX 留著最後讀進 AL 的值」；最後一個命令是填底色時，AL 是指令直接放入的 0x49，不是讀來的 |
| 不寫遊戲全域 | ghidra 0x4DF4C-0x4DFBF fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | 寫入只經 EDI |

## L26-65 40:176a84b9a4b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、回傳值不比、9 個案例 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：9 個案例的位移與列距都與正文相同 | 保留 | |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| 0x6419D | 形態 85 第 2 張圖像在 FDICON.B24 中的位移，不是 Ghidra 位址 |
| 0x6419d | 同上，規格區塊中的小寫寫法 |

# tests/timing/tile_blit_24x24_remap.md

判斷者：agent
commit：e5605b880

## L3-3 1:8db6c7c2cd1e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的四個參數、所在檔案與位址；把 24 × 24 的 RLE 圖塊經換色表畫進緩衝區 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap；src src/gfx/blittile.c:1003-1009 fd2_tile_blit_24x24_remap | 保留 | |
| 唯一的呼叫者對範圍標記不是 0xFF 的格子呼叫它 | ghidra 0x121FA-0x12220 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1530-1534 fd2_composite_battle_tile_map | 修改 | 原寫「移動範圍內的格子」，補上判斷的條件與位址 |
| 圖塊取自 FDSHAP.DAT 的圖塊表 | ghidra 0x121EC-0x121F8 fd2_composite_battle_tile_map；src src/life/main.c:451-455 | 保留 | |
| 列距是 0x1C8 | ghidra 0x1221A fd2_composite_battle_tile_map；src src/include/gfx.h:47；src src/gfx/rndscene.c:103-106,508-511,741-744；run 以搜尋列出 src/ 中 fd2_composite_battle_tile_map 的全部呼叫，列距參數都是 `WORK_AREA_PITCH` | 修改 | 改用常數名稱，數值不變 |
| 換色表是第 0～10 張之一，依圖塊動畫畫格選用 | ghidra 0x12164-0x1217C, 0x12216 fd2_composite_battle_tile_map；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup | 修改 | 原來只寫取自 `data_fd2_graphics_palette_remap_tables_base`，沒有說是哪幾張；畫格 0～19 經查表換成 0～10 |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DCE3-0x4DD4B fd2_tile_blit_24x24_remap | 保留 | |
| 列數固定 0x18 | ghidra 0x4DCDF, 0x4DD49 fd2_tile_blit_24x24_remap | 修改 | 補上設定列數的位址 |
| 目的緩衝區、列距與換色表不影響路徑；0x4DD3A 讀回的 byte 只拿來查表 | ghidra 0x4DCD8, 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3A-0x4DD40, 0x4DD47 fd2_tile_blit_24x24_remap | 保留 | |

## L5-5 1:603857de84b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `composite_battle_frame.md` 從 30 章的移動範圍快照呼叫整格重繪並追蹤這個函式，不保證走到每一種命令 | repo tests/timing/composite_battle_frame.md:21-25；ghidra 0x12239-0x12261, 0x121EC-0x121F8 fd2_composite_battle_tile_map | 修改 | 檔名改成連結；畫哪個圖塊由地圖的格子決定 |
| 函式不讀遊戲狀態，只用一張已載入換色表的 CH02 待命快照 | ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap；src src/life/main.c:97-100 main | 保留 | 換色表在 `main` 開頭就載入 |
| `dat` 讀進的 bytes 與 `fd2_load_dat_resource` 載入的相同 | repo tools/timing/timing.py:411-421；src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource | 保留 | |
| 圖塊 N 的位址是表的起點加位移表第 N 項；9、12、3、86 號是 0x1576、0x1BD2、0xA08、0x704B | ghidra 0x121F4-0x121F8 fd2_composite_battle_tile_map；src src/include/gfx.h:586-594；data FDSHAP.DAT[14]；run 自寫腳本讀位移表，四個值都相同 | 修改 | 原寫「第 N 個位移」，寫明編號從 0 起算 |
| 目的緩衝區是另一個測試緩衝區 | repo tests/timing/tile_blit_24x24_remap.md；repo tools/timing/spec.md | 保留 | |

## L7-12 5:6ca4f81274f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33 個圖塊表的每列都剛好扣到 24 欄；四種命令都有出現 | data FDSHAP.DAT[0]；data FDSHAP.DAT[64]；run 自寫腳本解碼 33 個圖塊表的 8256 個圖塊：沒有減過頭的列 | 保留 | |
| 隔點填色只有 107 個圖塊用到、長度最多 2 | run 自寫腳本：107 個圖塊，325 個命令長度是 1、5 個是 2 | 修改 | 補上計數方式：不同圖塊表中內容相同的圖塊分開算 |
| 圖塊表 7 是資源 14，是 CH08 的戰場 | data FDFIELD.DAT[22]；src src/life/main.c:451-455 | 保留 | 第 8 章設定的 `tile_set_id` 是 7 |
| 圖塊 9 是走到全部路徑的 15 個圖塊之一，四種命令都有；隔點填色只有沒結束一列的 | data FDSHAP.DAT[14]+0x1576；run 自寫腳本：真實資料共出現 7 種「命令 × 是否結束一列」，15 個圖塊 7 種都有，圖塊 9 在內 | 保留 | |
| 圖塊 12 每列是一個長度 24 的連續填色 | data FDSHAP.DAT[14]+0x1BD2；run 自寫腳本解碼：24 個命令都是這樣 | 修改 | 原寫「長度到 24」，看不出整個圖塊只有這一種命令 |
| 圖塊 3 的逐像素轉換、圖塊 86 的就地轉換長度到 24 | data FDSHAP.DAT[14]+0xA08；data FDSHAP.DAT[14]+0x704B；run 自寫腳本解碼：各有 1 個與 17 個長度 24 的命令 | 保留 | |

## L14-14 1:9ed42fcd80f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 8 章地圖的初始內容只會畫到圖塊 3 | data FDFIELD.DAT[21]；data FDSHAP.DAT[15]；ghidra 0x121CB-0x121E6, 0x12239-0x1225F fd2_composite_battle_tile_map；run 自寫腳本：連同動畫加上的編號，會畫到的圖塊有 3，沒有 9、12、86 | 修改 | 新增：原文沒有說明另外三個圖塊不在該章地圖上 |
| 4 個呼叫依序用第 0～3 張換色表；圖塊 3 用列距 0x140 與 +0x10 的目的位址，不影響計數 | repo tests/timing/tile_blit_24x24_remap.md；ghidra 0x4DCCF-0x4DCD8, 0x4DD47 fd2_tile_blit_24x24_remap；data FDOTHER.DAT[3] | 修改 | 新增：規格區塊的這些參數原來沒有說明；位移欄 0x6～0x12 是位移表的第 0～3 項 |

## L16-16 1:f800242fd334

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 真實資料沒有走到以隔點填色結束的列、減過頭而繞回的列 | ghidra 0x4DD02-0x4DD18 fd2_tile_blit_24x24_remap；run 自寫腳本解碼 8256 個圖塊：330 個隔點填色都不在列尾，沒有減過頭的列 | 保留 | |

## L18-22 4:0867d5bea84e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `rle_stream` 的 0x400 bytes；路徑只取決於四處 `LODSB` 讀的串流 | ghidra 0x4DCE3, 0x4DCF5, 0x4DD0B, 0x4DD25 fd2_tile_blit_24x24_remap | 保留 | |
| 最長的真實圖塊是 624 bytes，雜湊長度涵蓋它而不超過測試緩衝區 | data FDSHAP.DAT[54]；repo tools/timing/spec.md；run 自寫腳本：最大值 624，4 個呼叫的 0x400 bytes 都在資源之內而且各不相同 | 保留 | |
| `dst_buf`、`stride`、`palette_remap` 沒有分支看它們 | ghidra 0x4DCCF-0x4DCD8, 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C, 0x4DD47 fd2_tile_blit_24x24_remap | 修改 | 補上載入列距的 0x4DCD2 |

## L24-32 9:89673aed9d40

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、資源 14、4 個呼叫的圖塊與換色表、指紋 | repo tools/timing/spec.md；data FDSHAP.DAT[14]；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，逐行與正文相同 | 保留 | |

# 套色圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)`（`src/gfx/blittile.c`，原版 0x4DCC6）把一個 24 × 24 的 RLE 圖塊經換色表畫進緩衝區。唯一的呼叫者 `fd2_composite_battle_tile_map` 對範圍標記不是 0xFF 的格子（顯示中的移動範圍內，0x121FA-0x12220）呼叫它，圖塊取自 FDSHAP.DAT 的圖塊表，列距是 `WORK_AREA_PITCH`（0x1C8），換色表是 `data_fd2_graphics_palette_remap_tables_base` 的第 0～10 張之一，依目前的圖塊動畫畫格選用。執行的指令只取決於命令串流（0x4DCE3-0x4DD4B 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`、以 BH 剩餘欄數決定換列，列數是 0x4DCDF 設定的固定值 0x18）；目的緩衝區、列距與換色表只決定讀寫的位址與寫入的值（0x4DCD8 算換列跳躍量、0x4DCF6 等四處查表、0x4DD3A 讀回的目的 byte 只拿來查表），不影響路徑。

[`composite_battle_frame.md`](composite_battle_frame.md) 從 30 章的移動範圍快照呼叫整格重繪，也追蹤這個函式，但每章範圍內的格子是哪些圖塊由地圖決定，不保證走到每一種命令。這份規格直接呼叫：函式不讀遊戲狀態，只用一張能執行程式碼、已載入換色表的快照（CH02 待命）；圖塊表以 `dat` 從 FDSHAP.DAT 讀進測試緩衝區，與遊戲以 `fd2_load_dat_resource` 載入的 bytes 相同，圖塊 N 的位址是表的起點加上 `tile_sheet_header` 之後位移表第 N 項（從 0 起算）的值（圖塊表 7 的 9、12、3、86 號依序是 0x1576、0x1BD2、0xA08、0x704B，圖塊表 25 的 38 號是 0x455F），目的緩衝區是另一個測試緩衝區。

FDSHAP.DAT 33 個圖塊表的每個圖塊逐列解碼：每列的命令都剛好扣到 24 欄，沒有減過頭的列；四種命令都有出現，隔點填色只有 107 個圖塊用到（以圖塊表與圖塊編號區分）、長度最多 2。選的是圖塊表 7（資源 14，CH08 的戰場）的 4 個圖塊與圖塊表 25（資源 50，CH26 的戰場）的 1 個圖塊：

- 圖塊 9：四種命令都有，連續填色、逐像素轉換與就地轉換各有結束一列與沒結束一列的命令，隔點填色有沒結束一列的命令；
- 圖塊 12：每列都是一個長度 24（整列）的連續填色；
- 圖塊 3：逐像素轉換的長度到 24；
- 圖塊 86：就地轉換的長度到 24；
- 圖塊表 25 的圖塊 38：有一個長度 2 的隔點填色，`LOOP` 會跳回（0x4DD12）。整個 FDSHAP.DAT 只有 5 個圖塊有這種長度。

第 8 章地圖的初始內容只會畫到圖塊表 7 中的圖塊 3，另外三個是為了涵蓋路徑而從同一個圖塊表選的；圖塊 38 在第 26 章地圖的初始內容中有 7 格。前 4 個呼叫依序使用第 0～3 張換色表，圖塊 38 使用第 0 張；圖塊 3 的呼叫另外改用列距 0x140 與緩衝區 +0x10 的目的位址，這兩項都不影響計數。

真實資料沒有走到的情形：以隔點填色結束一列（0x4DD18 的 `JMP`）、減過頭而繞回的列。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_remap` | `rle_stream` 指向的 0x400 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DCE3、0x4DCF5、0x4DD0B、0x4DD25 的 `LODSB`），最長的真實圖塊是 624 bytes，雜湊長度涵蓋它而不超過測試緩衝區；`dst_buf` 與 `stride` 只用來算位址（0x4DCCF、0x4DCD2、0x4DCD8、0x4DD47），`palette_remap` 只當查表的基底（0x4DCD5、0x4DCF6、0x4DD0C、0x4DD26、0x4DD3C），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/FDSHAP.DAT 14 buf0
dat fd2_game_files/FDSHAP.DAT 50 buf2
call fd2_tile_blit_24x24_remap buf0+0x1576 buf1 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_tile_blit_24x24_remap buf0+0x1bd2 buf1 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
call fd2_tile_blit_24x24_remap buf0+0xa08 buf1+0x10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
call fd2_tile_blit_24x24_remap buf0+0x704b buf1 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
call fd2_tile_blit_24x24_remap buf2+0x455f buf1 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
track fd2_tile_blit_24x24_remap arg0:h0x400 arg1:x arg2:x arg3:x
```

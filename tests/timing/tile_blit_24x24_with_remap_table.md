# 範圍標記內蓋住角色的圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_with_remap_table(src, dst, stride, remap_table)`（`src/gfx/blittile.c`，原版 0x4DD52）把一張 24 × 24 的圖塊圖像經換色表畫進緩衝區。唯一的呼叫者 `fd2_blit_animated_tile_at_pos`（呼叫位址 0x12C00）在重畫蓋住角色的圖塊時，對範圍標記不是 0xFF 的格子（選移動目的地，以及選攻擊、法術與道具的目標時的可選範圍）以它畫圖塊表中「圖塊編號 + 1」的圖像，圖塊帶 `TILE_ATTR_ANIM_STEP_2` 時依動畫翻轉旗標也會畫「圖塊編號 + 3」的圖像；列距是 `WORK_AREA_PITCH`（0x1C8），換色表是 `data_fd2_graphics_palette_remap_tables_base` 的第 0～10 張之一，依目前的圖塊動畫畫格選用。執行的指令只取決於命令串流（0x4DD6F-0x4DDCA 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP` 或移動 EDI、以 BH 的剩餘欄數決定換列）；列數固定 24（0x4DD6B 的 `MOV BL,18h`、0x4DDCE 的 `DEC BL`）；目的位址、列距與換色表只決定讀寫的位址與寫入的值（0x4DD5B-0x4DD64 載入、0x4DD82 等三處查表、0x4DDCC 換列），不影響路徑。

函式不讀遊戲狀態，只用一張能執行程式碼、已載入換色表的快照（CH02 待命）直接呼叫；圖塊表以 `dat` 從 FDSHAP.DAT 讀進測試緩衝區，與遊戲以 `fd2_load_dat_resource` 載入的 bytes 相同，呼叫時傳圖像在表中的位移（表頭位移表第「圖像編號」項的值）；目的緩衝區是另一個測試緩衝區。

FDSHAP.DAT 33 份圖塊表中，屬性帶 `TILE_ATTR_OVER_CHARS` 的圖塊取到的「編號 + 1」圖像（另帶 `TILE_ATTR_ANIM_STEP_2` 的再加「編號 + 3」圖像）共有 243 張（以圖塊表與圖像編號區分，同一張只算一次）。逐張解碼的結果：每列的命令都剛好扣到 24 欄，沒有減過頭的列；四種命令都有出現（連續填色 5249、隔點填色 191、逐像素轉換 7959、跳過 7144 個命令）；最長的圖像是 600（0x258）bytes。選的 9 張涵蓋這些圖像走得到的每一條分支。圖像以章與圖像編號表示，「最多」「最長」「最短」都是在這 243 張中比較：

- 第 1 章 287：圖塊表的最後一張圖像（377 bytes）；第 1 章 279：連續填色最多（90 個）；
- 第 2 章 77：最長的 600 bytes（共有 7 張同長），每列一個 24 像素的逐像素轉換、沒有跳過；
- 第 13 章 201：逐像素轉換最多（72 個，共有 2 張同數）；
- 第 27 章 225：隔點填色最多（9 個，共有 8 張同數）；第 27 章 33：帶 `TILE_ATTR_ANIM_STEP_2` 的圖塊 32 的「編號 + 1」圖像，四種命令都有；
- 第 10 章 63：帶 `TILE_ATTR_ANIM_STEP_2` 的圖塊 60 的「編號 + 3」圖像（也是圖塊 62 的「編號 + 1」圖像），四種命令都有，跳過最多（78 個，共有 10 張同數）；
- 第 29 章 161：每列一個 24 像素的連續填色；第 29 章 99：最短的 47 bytes。

第 13 章 201、第 10 章 63 與第 29 章 161 所屬的圖塊在圖塊表中有定義，但該章地圖的初始內容沒有用到。9 個呼叫依序使用第 0～8 張換色表。

真實資料沒有走到的情形：減過頭而繞回的列、長度大於 1 的隔點填色，以及以隔點填色結束的列（0x4DDA4 的 `JMP`）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_with_remap_table` | `src` 指向的 0x258 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DD6F-0x4DDCA），最長的真實圖像是 600（0x258）bytes，雜湊長度涵蓋它；測試緩衝區在資源之後是 0，所以第 1 章最後一張圖像之後的部分兩邊相同。`dst` 只載入 EDI（0x4DD5B），`stride` 只算出換列跳躍量（0x4DD5E、0x4DD64），`remap_table` 只當查表的基底（0x4DD61、0x4DD82、0x4DD98、0x4DDB2），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/FDSHAP.DAT 0 buf0
dat fd2_game_files/FDSHAP.DAT 2 buf1
dat fd2_game_files/FDSHAP.DAT 24 buf2
dat fd2_game_files/FDSHAP.DAT 52 buf3
dat fd2_game_files/FDSHAP.DAT 18 buf4
dat fd2_game_files/FDSHAP.DAT 56 buf5
call fd2_tile_blit_24x24_with_remap_table buf0+0x23fa3 buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_tile_blit_24x24_with_remap_table buf0+0x23216 buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
call fd2_tile_blit_24x24_with_remap_table buf1+0x8ced buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
call fd2_tile_blit_24x24_with_remap_table buf2+0x147aa buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
call fd2_tile_blit_24x24_with_remap_table buf3+0x15101 buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16]
call fd2_tile_blit_24x24_with_remap_table buf3+0x407c buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a]
call fd2_tile_blit_24x24_with_remap_table buf4+0x695b buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e]
call fd2_tile_blit_24x24_with_remap_table buf5+0x9f52 buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x22]
call fd2_tile_blit_24x24_with_remap_table buf5+0x64e6 buf6 0x1c8 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x26]
track fd2_tile_blit_24x24_with_remap_table arg0:h0x258 arg1:x arg2:x arg3:x
```

# 套色 RLE 繪製的逐次呼叫計數

`fd2_rle_blit_with_palette_remap(rle_stream, dst_x, dst_y, dst_buf, stride, palette_remap)`（`src/gfx/blitspr.c`，原版 0x4E583）把 RLE 圖像經換色表畫進緩衝區。施法演出（`fd2_play_spell_cast_sequence`、`fd2_play_figani_animation_loop`）每次連續呼叫兩次：BG.DAT 的背景畫在 (0, 0x32)、TAI.DAT 的地形底座畫在 (0xA4, 0x9D)，列距 0x140，換色表取 `data_fd2_graphics_palette_remap_tables_base` 的換色表。執行的指令只取決於圖像標頭的寬度與列數和命令串流（0x4E58C-0x4E596 讀標頭，0x4E5C8-0x4E636 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`、以剩餘欄數與列數決定換列與結束）；座標、列距、目的緩衝區與換色表只決定讀寫的位址與寫入的值（0x4E59C-0x4E5BC 算起點與換列跳躍量、0x4E5DC 等三處查表），不影響路徑。

兩種計時快照都不會進入施法演出，所以直接呼叫。函式不讀遊戲狀態，只用一張能執行程式碼、已載入換色表的快照（CH02 待命）；圖像以 `dat` 從 BG.DAT、TAI.DAT 讀進測試緩衝區，與遊戲以 `fd2_load_dat_resource` 載入的 bytes 相同，目的緩衝區是另一個測試緩衝區。

兩個檔的 112 張非空圖像逐張解碼：每列的命令都剛好扣到寬度，沒有減過頭的列；四種命令都有出現。選的 10 張涵蓋每一條路徑與每種圖像形狀：

- BG.DAT 0：320 × 100，只有連續填色（500 個命令，長度到 64）；
- BG.DAT 5：連續填色與逐像素轉換，兩者的長度都到 64；
- BG.DAT 34：寬度 318；BG.DAT 36：101 列；
- BG.DAT 11：10 × 3 的空白圖像，每列一個跳過命令；
- TAI.DAT 4：寬度 154，連續填色、逐像素轉換與跳過；
- TAI.DAT 17、24、29：隔點填色（遊戲資料中只有這三張用到，各 1、1、2 個）；
- TAI.DAT 32：155 × 39。

真實資料沒有走到的情形：減過頭而繞回的列、寬度 0 與列數 0（會跑到指令上限，不放進規格）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_rle_blit_with_palette_remap` | `rle_stream` 指向的 0x6580 bytes 的雜湊；其餘參數不列入 | 路徑只取決於標頭與命令串流（0x4E58C、0x4E594、0x4E5C8-0x4E636），最長的真實圖像是 BG.DAT 5 的 25979（0x657B）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`dst_x`、`dst_y`、`dst_buf`、`stride` 只用來算位址（0x4E59C-0x4E5B8），`palette_remap` 只當查表的基底（0x4E5BC、0x4E5DC、0x4E5F4、0x4E60F），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/BG.DAT 0 buf0
dat fd2_game_files/BG.DAT 5 buf1
dat fd2_game_files/BG.DAT 34 buf2
dat fd2_game_files/BG.DAT 36 buf3
dat fd2_game_files/BG.DAT 11 buf4
dat fd2_game_files/TAI.DAT 4 buf5
dat fd2_game_files/TAI.DAT 17 buf6
dat fd2_game_files/TAI.DAT 24 buf7
dat fd2_game_files/TAI.DAT 29 buf8
dat fd2_game_files/TAI.DAT 32 buf9
call fd2_rle_blit_with_palette_remap buf0 0 0x32 buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
call fd2_rle_blit_with_palette_remap buf1 0 0x32 buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
call fd2_rle_blit_with_palette_remap buf2 0 0x32 buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
call fd2_rle_blit_with_palette_remap buf3 0 0x32 buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
call fd2_rle_blit_with_palette_remap buf4 0 0x32 buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16]
call fd2_rle_blit_with_palette_remap buf5 0xa4 0x9d buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a]
call fd2_rle_blit_with_palette_remap buf6 0xa4 0x9d buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e]
call fd2_rle_blit_with_palette_remap buf7 0xa4 0x9d buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x22]
call fd2_rle_blit_with_palette_remap buf8 0xa4 0x9d buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x26]
call fd2_rle_blit_with_palette_remap buf9 0xa4 0x9d buf10 0x140 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a]
track fd2_rle_blit_with_palette_remap arg0:h0x6580 arg1:x arg2:x arg3:x arg4:x arg5:x
```

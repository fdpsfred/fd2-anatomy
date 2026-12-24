# 套色 RLE 繪製

`fd2_rle_blit_with_palette_remap(rle_stream, dst_x, dst_y, dst_buf, stride, palette_remap)`（`src/gfx/blitspr.c`）把 RLE 圖像經換色表畫進緩衝區，並把圖像的寬度與列數存進 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count`。圖像是遊戲檔 BG.DAT、TAI.DAT 的真實資源，換色表取自 CH02 待命快照中 `data_fd2_graphics_palette_remap_tables_base` 的換色表，都是遊戲的真實資料。

選的 10 張圖像與它們涵蓋的路徑同 `tests/timing/rle_blit_with_palette_remap.md`：只有連續填色、連續填色與逐像素轉換（長度到 64）、寬度 318、101 列、10 × 3 的空白圖像（只有跳過）、寬度 154 的地形底座（填色、轉換與跳過）、用到隔點填色的三張、39 列的地形底座。座標與列距照遊戲的兩種呼叫：背景 (0, 0x32)、地形底座 (0xA4, 0x9D)，列距 0x140。

緩衝區：

- 緩衝區 0：整個 BG.DAT 或 TAI.DAT（`file`），呼叫時傳該資源在檔中的位移（檔頭位移表的值）；函式只讀圖像本身。
- 緩衝區 1：換色表，從快照複製 0x100 bytes（函式以來源像素值 0～0xFF 為索引）。
- 緩衝區 2：目的緩衝區，清零；函式只寫不讀，跳過與隔點填色略過的像素保持 0，所以緩衝區的雜湊也比對到哪些像素沒有被寫。

函式沒有回傳值（原版結束時 EAX 留著最後一個像素），寫入的兩個遊戲全域由工具依名稱比對。

```funcio
snapshot idle 2
returns fd2_rle_blit_with_palette_remap void
case bg0_fill_only
buf 0 file fd2_game_files/BG.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x6]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0xea 0 0x32 buf2 0x140 buf1
case bg5_fill_copy
buf 0 file fd2_game_files/BG.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xa]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x6b22 0 0x32 buf2 0x140 buf1
case bg34_width318
buf 0 file fd2_game_files/BG.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0xe]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x59050 0 0x32 buf2 0x140 buf1
case bg36_101rows
buf 0 file fd2_game_files/BG.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x12]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x5d384 0 0x32 buf2 0x140 buf1
case bg11_skip_only
buf 0 file fd2_game_files/BG.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x16]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x1e139 0 0x32 buf2 0x140 buf1
case tai4_width154
buf 0 file fd2_game_files/TAI.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1a]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x106 0xa4 0x9d buf2 0x140 buf1
case tai17_spaced_fill
buf 0 file fd2_game_files/TAI.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x1e]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x5582 0xa4 0x9d buf2 0x140 buf1
case tai24_spaced_fill
buf 0 file fd2_game_files/TAI.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x22]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x7a2a 0xa4 0x9d buf2 0x140 buf1
case tai29_spaced_fill
buf 0 file fd2_game_files/TAI.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x26]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0x96a0 0xa4 0x9d buf2 0x140 buf1
case tai32_39rows
buf 0 file fd2_game_files/TAI.DAT
buf 1 snap 0x100 *data_fd2_graphics_palette_remap_tables_base+[*data_fd2_graphics_palette_remap_tables_base+0x2a]
buf 2 zero
call fd2_rle_blit_with_palette_remap buf0+0xb45b 0xa4 0x9d buf2 0x140 buf1
```

# 戰場一格重繪的逐次呼叫計數

從 30 章的兩種計時快照各呼叫一次 `fd2_composite_battle_frame(0)`（`src/gfx/rndscene.c`，原版 0x11CAC），重繪戰場的一個畫格，追蹤其中三個手寫組語函式的每次呼叫。這個函式依序推進動畫相位與調色盤循環、以 `fd2_composite_battle_tile_map` 畫圖塊、畫游標、畫角色與遮住角色的地形、畫地形資訊面板，最後把整塊畫面拷到 VGA。

- `fd2_tile_blit_24x24_passthrough`：兩種快照都會走到，畫範圍外的圖塊（0x1220C）、游標（0x1279C）、角色精靈（0x1295A）、遮住角色的地形（0x12BE9），以及地形資訊面板中的圖塊與單位精靈（0x1ADC4、0x1AE86）。其中面板的單位精靈只有移動範圍快照會畫：待命快照的游標都不在單位上（0x1AE0A-0x1AE12），移動範圍快照的游標都在我方單位上。
- `fd2_rle_blit_sprite`：兩種快照都會走到，只用來畫地形資訊面板：底圖（0x1AD86）、加減號圖示（0x1AEF8）與數字（0x168AC）。
- `fd2_tile_blit_24x24_remap`：只有移動範圍快照會走到。`fd2_composite_battle_tile_map` 依每格的 `range_mark`（`battle_tile` 的 byte +3）選繪製函式，不是 `0xFF` 的格子（顯示中的移動範圍）走 `remap`（0x121FA-0x12220）。

這份規格以遊戲實際重繪的畫格為輸入，不保證每個函式的每一種命令與模式都走到；直接呼叫選定輸入、涵蓋其他路徑的規格是 [`tile_blit_24x24_passthrough.md`](tile_blit_24x24_passthrough.md)、[`tile_blit_24x24_remap.md`](tile_blit_24x24_remap.md)、[`rle_blit_sprite.md`](rle_blit_sprite.md)。

指紋：

| 函式 | 參數 | 指紋 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_passthrough(src, dst, stride)` | 圖塊或精靈的 RLE 串流、目的地、列距 | 串流 1024 bytes 的雜湊、列距；目的地只用來算寫入的位址（0x4DEE3），不列入 |
| `fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)` | 同上，加換色表 | 串流 1024 bytes 的雜湊、列距；目的地與換色表不列入（見下） |
| `fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)` | 圖像的 RLE 串流、座標、目的地、列距、調色盤模式 | 串流 4096 bytes 的雜湊、座標、列距、調色盤模式；目的地只用來算寫入的位址（0x4E65C-0x4E667），不列入 |

決定執行路徑的只有串流（`fd2_rle_blit_sprite` 的串流開頭含寬度與列數）與 `palette_op` 選的模式（0x4E679、0x4E67E）。列距與座標只用來算位址，兩邊的值相同，列入指紋不影響比對。`fd2_rle_blit_sprite` 不裁切；這個畫格中的呼叫，座標都是 (0, 0)，模式都是 `RLE_PALETTE_OP_PASSTHROUGH`。雜湊長度涵蓋最長的真實輸入：FDSHAP.DAT 的圖塊最長 624 bytes，FDICON.B24 的精靈最長 509 bytes，地形資訊面板的圖像最長 679 bytes。

`remap` 的換色表由 `data_fd2_battle_tile_map_anim_frame_counter` 經 `data_fd2_graphics_range_mark_remap_table_idx_lookup` 選出（0x12164-0x1217C）。這個計數隨 BIOS tick 推進，兩邊快照的 tick 通常不同，所以傳入的表可能不同。原版 asm（`fd2_tile_blit_24x24_remap` @ 0x4DCC6）的分支只看 `CL`、`BH`、`BL` 與 `LOOP` 的 `ECX`；`CL` 只在 0x4DCE4 由剛以 `LODSB` 讀到的串流 byte 設定，之後只有移位與加 1。查表的結果（0x4DCF6、0x4DD0C、0x4DD26、0x4DD3C 的 `MOV AL,[EBP+EAX]`）只由 `STOSB` 寫出，0x4DD3A 讀到的目的地 byte 也只拿來查表。所以執行路徑只取決於串流，與換色表和目的地內容無關。

這個畫格中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
snapshots range 1-30
call fd2_composite_battle_frame 0
track fd2_tile_blit_24x24_passthrough arg0:h0x400 arg1:x arg2:v
track fd2_tile_blit_24x24_remap arg0:h0x400 arg1:x arg2:v arg3:x
track fd2_rle_blit_sprite arg0:h0x1000 arg1:v arg2:v arg3:x arg4:v arg5:a
maxsteps 20000000
```

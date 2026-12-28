# 戰場一格重繪中的圖塊與精靈繪製

從 CH02 顯示移動範圍的計時快照，在原版上呼叫一次 `fd2_composite_battle_frame(0)`（`src/gfx/rndscene.c`，原版 0x11CAC），記錄其中三個手寫組語函式每次呼叫的全部參數；參數照下表處理之後，每個不同的呼叫變成一個案例（同一個圖塊畫在好幾格，只算一個）。快照正在顯示移動範圍，`fd2_composite_battle_tile_map`（原版 0x11EEE）對範圍內的格子改用 `fd2_tile_blit_24x24_remap`，所以一格就涵蓋三個函式。

參數的處理依各函式的參數決定（原型在 `src/include/gfx.h`）：

| 函式 | 參數 | 案例中的處理 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_passthrough(src, dst, stride)` | 圖塊 RLE 串流、目的地、列距 | 串流從原版快照複製 0x10000 bytes；目的地改成清零的緩衝區；列距取原值 |
| `fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)` | 同上，加換色表 | 同上；換色表複製 0x100 bytes（一張 256 色的表） |
| `fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)` | 精靈 RLE 串流、座標、目的地、列距、調色盤模式 | 串流複製 0x10000 bytes；座標、列距、模式取原值；目的地改成清零的緩衝區 |

串流與換色表複製的長度只是上限：案例讀到複製範圍以外的 byte 就失敗，所以長度不夠會被發現。目的地可以清零，因為這些案例寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫。

`fd2_rle_blit_sprite` 依 `palette_op` 走三條路徑：`0xFFFFFFFF` 原樣複製、低 16 位元大於 0xFF 是半透明疊色、其餘是剪影填色。一格戰場畫面中，它畫的是地形資訊面板的底圖、正負號與數字，都是原樣複製，所以每個精靈另外以 `0x45`（剪影，填色 0x45）與 `0x312`（半透明，寫入（像素值 + 3）的低 3 位元加 0x12）各跑一次；串流是真實資料，模式值只用來走另外兩條路徑。它寫的 `data_fd2_graphics_blit_width`、`data_fd2_graphics_blit_row_count` 另外讀出比對；後者每畫完一列減 1，結束時是 0。

這一格的輸入沒有走到的情形：

- `fd2_tile_blit_24x24_remap`：範圍內的圖塊只有連續填色與逐像素轉換兩種命令。隔點填色，以及讀目的地的 byte 來查表的就地轉換（原版 0x4DD3A），見 [`tile_blit_24x24_remap.md`](tile_blit_24x24_remap.md)。
- `fd2_rle_blit_sprite`：座標都是 (0, 0)。其他座標見 [`rle_blit_sprite.md`](rle_blit_sprite.md)。
- `fd2_tile_blit_24x24_passthrough` 與 `fd2_rle_blit_sprite`：隔點填色的長度都是 1，迴圈只跑一圈。長度大於 1 的情形，前者見 [`tile_blit_24x24_passthrough.md`](tile_blit_24x24_passthrough.md)，後者見 [`rle_blit_sprite.md`](rle_blit_sprite.md)。

三個函式都沒有回傳值（`void`），EAX 不比。

```funcio
snapshot range 2
log fd2_composite_battle_frame 0
from fd2_tile_blit_24x24_passthrough copy:0x10000 zero value
from fd2_tile_blit_24x24_remap copy:0x10000 zero value copy:0x100
from fd2_rle_blit_sprite copy:0x10000 value value zero value value
vary fd2_rle_blit_sprite 5 0x45 0x312
returns fd2_tile_blit_24x24_passthrough void
returns fd2_tile_blit_24x24_remap void
returns fd2_rle_blit_sprite void
global data_fd2_graphics_blit_width 2
global data_fd2_graphics_blit_row_count 2
```

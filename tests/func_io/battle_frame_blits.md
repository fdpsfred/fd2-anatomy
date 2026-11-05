# 戰場一格重繪中的圖塊與精靈繪製

從 CH02 顯示移動範圍的計時快照，在原版上呼叫一次 `fd2_composite_battle_frame(0)`（`src/gfx/rndscene.c`），記錄其中三個手寫組語函式每次呼叫的全部參數；每個不同的呼叫變成一個案例。顯示範圍的快照讓 `fd2_composite_battle_tile_map` 對範圍內的格子改走 `fd2_tile_blit_24x24_remap`，所以一格就涵蓋三個函式。

參數的處理依各函式的參數決定（`src/include/protos.h`）：

| 函式 | 參數 | 案例中的處理 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_passthrough(src, dst, stride)` | 圖塊 RLE 串流、目的地、行寬 | 串流從原版快照複製 0x10000 bytes；目的地改成清零的緩衝區；行寬取原值 |
| `fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)` | 同上，加換色表 | 同上；換色表複製 0x100 bytes（一張 256 色的表） |
| `fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)` | 精靈 RLE 串流、座標、目的地、行寬、調色盤模式 | 串流複製 0x10000 bytes；座標、行寬、模式取原值；目的地改成清零的緩衝區 |

`remap` 會讀目的地的 byte 來查表（原版 0x4DD3A），所以目的地是清零的輸入，不是只寫的輸出。串流與換色表複製的長度只是上限：案例讀到複製範圍以外的 byte 就失敗，所以長度不夠會被發現。

`fd2_rle_blit_sprite` 依 `palette_op` 走三條路徑：`0xFFFFFFFF` 原樣複製、低 16 位元大於 0xFF 是半透明疊色、其餘是剪影填色。一格戰場畫面的精靈都是原樣複製，所以每個精靈另外以 `0x45`（剪影，填色 0x45）與 `0x312`（半透明，底色 0x12、旋轉 3）各跑一次；串流是真實資料，模式值只用來走另外兩條路徑。它寫的 `data_fd2_graphics_rle_blit_cur_width`、`data_fd2_graphics_rle_blit_remaining_rows` 另外讀出比對。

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
global data_fd2_graphics_rle_blit_cur_width 2
global data_fd2_graphics_rle_blit_remaining_rows 2
```

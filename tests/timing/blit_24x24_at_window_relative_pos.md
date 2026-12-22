# 畫一個游標 sprite 的逐次呼叫計數

`fd2_blit_24x24_at_window_relative_pos(world_x, world_y, sprite_idx)`（`src/gfx/blittile.c`，原版 0x126F7）是時序敏感的一般 C 函式：唯一的呼叫者 `fd2_paint_cursor_overlay_pattern`（0x122DC）在每個戰場畫格依游標模式呼叫它 1～21 次。執行的指令只取決於座標與戰場視窗的四個有號比較（0x12705-0x12745）；`sprite_idx` 只用來查表（0x1277F-0x12783），不影響路徑。

驅動，從 30 章的待命計時快照出發：

- 把 `data_fd2_battle_cursor_overlay_mode` 設成 `CURSOR_OVERLAY_AREA_3`（5），呼叫一次 `fd2_paint_cursor_overlay_pattern()`：以快照中的游標位置畫呼叫次數最多的範圍，21 次呼叫的座標是游標加減 0～3，游標靠近視窗邊緣時有一部分落在視窗外。
- 直接呼叫八次：視窗的左上角與右下角格（條件的等號邊界，畫出），以及 x、y 各自剛好小於原點與剛好等於原點加寬或高（四條提早返回的路徑 0x1270F、0x12724、0x12734、0x12745），另有 x 為 −1 與 y 為 −1（負座標，有號比較下不畫；無號比較會走到不同的返回）。

繪圖函式 `fd2_tile_blit_24x24_passthrough` 設為 `stub`：它是自己的處理單位，由 `tile_blit_24x24_passthrough.md` 計數；這份規格只數本函式自己的指令（含 `CALL` 與之後的收尾）。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `world_x`、`world_y` | 值 | 四個視窗邊界比較（0x12709、0x12720、0x1272E、0x12741）決定是否提早返回 |
| `sprite_idx` | 不列入 | 只當位移表的索引（0x12783），沒有分支看它 |
| `data_fd2_battle_view_window_origin_x`、`data_fd2_battle_view_window_origin_y` | 各 4 bytes | 邊界比較的另一邊（0x12709、0x12715、0x1272E、0x12736） |

視窗的寬與高（0x51A87、0x51A8B）是不會被寫入的常數，不列入。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
set data_fd2_battle_cursor_overlay_mode 5 0 0 0
call fd2_paint_cursor_overlay_pattern
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x+*data_fd2_battle_view_window_width_tiles+0xffffffff *data_fd2_battle_view_window_origin_y+*data_fd2_battle_view_window_height_tiles+0xffffffff 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x+0xffffffff *data_fd2_battle_view_window_origin_y 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x+*data_fd2_battle_view_window_width_tiles *data_fd2_battle_view_window_origin_y 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y+0xffffffff 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y+*data_fd2_battle_view_window_height_tiles 0
call fd2_blit_24x24_at_window_relative_pos 0xffffffff *data_fd2_battle_view_window_origin_y 0
call fd2_blit_24x24_at_window_relative_pos *data_fd2_battle_view_window_origin_x 0xffffffff 0
stub fd2_tile_blit_24x24_passthrough
track fd2_blit_24x24_at_window_relative_pos arg0:v arg1:v arg2:x mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```

結果（30 章待命快照，每張 29 次呼叫）：兩邊各 870 次呼叫、864 種共同指紋，計數全部相等。

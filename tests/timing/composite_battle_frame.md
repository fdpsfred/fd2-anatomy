# 戰場一格重繪的逐次呼叫計數

從 30 章的兩種計時快照呼叫一次 `fd2_composite_battle_frame(0)`（`src/gfx/rndscene.c`：調色盤動畫、`fd2_composite_battle_tile_map` 畫圖塊、游標、所有角色精靈、地形面板、整塊拷到 VGA），追蹤其中三個手寫組語函式的每次呼叫：

- 待命快照涵蓋 `fd2_tile_blit_24x24_passthrough`（一般圖塊）與 `fd2_rle_blit_sprite`（角色精靈、游標）。
- 移動範圍快照另外涵蓋 `fd2_tile_blit_24x24_remap`：`fd2_composite_battle_tile_map` 依每格 byte +3 選繪製函式，不是 `0xFF` 的格子（顯示中的移動範圍）走 `remap`。

輸入指紋依各函式的參數決定（`src/include/protos.h`）：

| 函式 | 參數 | 指紋 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_passthrough(src, dst, stride)` | 圖塊 RLE 串流、目的地、行寬 | 串流 1024 bytes 的雜湊、行寬；目的地不影響執行路徑，不列入 |
| `fd2_tile_blit_24x24_remap(rle_stream, dst_buf, stride, palette_remap)` | 同上，加換色表 | 串流 1024 bytes、行寬；換色表不列入（見下） |
| `fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)` | 精靈 RLE 串流、座標（決定裁切）、目的地、行寬、調色盤模式 | 串流 4096 bytes、座標、行寬、調色盤模式（值或位址記號） |

`remap` 的換色表是 tile-anim palette phase 表中依動畫相位選出的一張，相位隨 BIOS tick 推進，兩邊快照的 tick 不同，所以傳入的表常常不同。原版 asm（`fd2_tile_blit_24x24_remap` @ 0x4DCC6）的分支只看 `CL`、`BH`、`BL` 與 `LOOP` 的 `ECX`；`CL` 只在 0x4DCE4 由剛以 `LODSB` 讀到的串流 byte 設定，查表的結果（0x4DCF6、0x4DD0C、0x4DD26、0x4DD3C 的 `MOV AL,[EBP+EAX]`）只被 `STOSB` 寫出或被下一個 `LODSB` 蓋掉，0x4DD3A 讀到的目的地 byte 也只拿來查表。所以執行路徑只取決於串流與行寬，與換色表和目的地內容無關。

一格中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
snapshots range 1-30
call fd2_composite_battle_frame 0
track fd2_tile_blit_24x24_passthrough arg0:h0x400 arg1:x arg2:v
track fd2_tile_blit_24x24_remap arg0:h0x400 arg1:x arg2:v arg3:x
track fd2_rle_blit_sprite arg0:h0x1000 arg1:v arg2:v arg3:x arg4:v arg5:a
maxsteps 20000000
```

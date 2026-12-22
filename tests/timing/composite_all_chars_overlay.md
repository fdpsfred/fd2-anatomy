# 角色層繪製的逐次呼叫計數

`fd2_composite_all_chars_overlay()`（`src/gfx/rndscene.c`，原版 0x127A9）是時序敏感的一般 C 函式：在戰場畫面合成與行走、對話、動畫的逐畫格重繪中被呼叫，對戰場上每個存活的單位呼叫一次 `fd2_paint_char_sprite_at_world_pos`，最後呼叫一次 `fd2_redraw_terrain_tiles_under_chars`。執行的指令只取決於戰場單位數（0x127B9-0x127BF）與每個單位是否死亡（0x127C2-0x127CC）；沒有參數。

驅動：從 30 章的待命快照各直接呼叫一次。各章的單位數不同；再把 0 號單位以 `fd2_mark_char_as_dead(0)` 標成死亡後呼叫一次，讓每一章都走過跳過死亡單位的路徑（0x127CC 跳回 0x127B8）。

`fd2_paint_char_sprite_at_world_pos` 與 `fd2_redraw_terrain_tiles_under_chars` 設為 `stub`：它們是各自的處理單位，這份規格只數本函式自己的指令（含每個 `CALL` 前後的推入與收尾）與照常執行的 `fd2_check_char_is_dead`。兩者沒有回傳值，沒有分支看它們的結果。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `data_fd2_battle_runtime_char_count` | 4 bytes | 迴圈次數（0x127B9 與 `EBX` 比較） |
| 驅動呼叫的序號 | `drv` | 單位是否死亡在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，再由同一個驅動呼叫標記，所以同一個序號的死亡狀態兩邊相同 |

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
call fd2_composite_all_chars_overlay
call fd2_mark_char_as_dead 0
call fd2_composite_all_chars_overlay
stub fd2_paint_char_sprite_at_world_pos
stub fd2_redraw_terrain_tiles_under_chars
track fd2_composite_all_chars_overlay mem:data_fd2_battle_runtime_char_count+0:4 drv
```

# 角色層繪製的逐次呼叫計數

`fd2_composite_all_chars_overlay()`（`src/gfx/rndscene.c`，原版 0x127A9）是時序敏感的一般 C 函式：戰場畫面合成、行走、戰場上的對話與選單、各種戰場動畫重畫畫面時呼叫它畫角色層。它對戰場上每個沒有死亡的單位呼叫一次 `fd2_paint_char_sprite_at_world_pos`（呼叫在 0x127CF），最後呼叫一次 `fd2_redraw_terrain_tiles_under_chars`（呼叫在 0x127D9）。它沒有參數，執行的指令只取決於戰場單位數（0x127B9-0x127BF）與每個單位是否死亡（0x127C2-0x127CC）。

驅動：從 30 章的待命快照各直接呼叫一次，單位數隨章變化，最少 12 個（第 1 章），最多 83 個（第 20 章）。待命快照中只有第 1 章有一個死亡的單位，所以再以 `fd2_mark_char_as_dead(0)` 把 0 號單位標成死亡後呼叫一次，讓每一章都走過跳過死亡單位的路徑（0x127CC 跳回 0x127B8）。

`fd2_paint_char_sprite_at_world_pos` 與 `fd2_redraw_terrain_tiles_under_chars` 設為 `stub`：它們各有自己的規格（[`paint_char_sprite_at_world_pos.md`](paint_char_sprite_at_world_pos.md)、[`redraw_terrain_tiles_under_chars.md`](redraw_terrain_tiles_under_chars.md)），沒有回傳值，不執行它們不影響本函式的路徑。`fd2_check_char_is_dead` 照常執行，因為本函式依它的回傳值決定跳過哪些單位（0x127CA），所以計數包含它的指令。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `data_fd2_battle_runtime_char_count` | 4 bytes | 迴圈次數（0x127B9 與 `EBX` 比較） |
| 驅動呼叫的序號 | `drv` | 單位的死亡旗標在堆積上的單位陣列中（0x3455B），指紋寫不出來。兩邊的快照來自同一份存檔與同一串按鍵，再由同一個驅動呼叫標記，所以同一章同一個序號的死亡狀態兩邊相同 |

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

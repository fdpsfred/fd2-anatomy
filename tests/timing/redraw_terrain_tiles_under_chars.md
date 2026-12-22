# 重畫蓋住角色的地形的逐次呼叫計數

`fd2_redraw_terrain_tiles_under_chars()`（`src/gfx/rndscene.c`，原版 0x129EC）是時序敏感的一般 C 函式：每個畫格畫完全部角色之後，對每個不飛行、未陣亡的單位呼叫 2～4 次 `fd2_blit_animated_tile_at_pos`。

驅動：從 30 章的待命快照先直接呼叫一次（全部單位的 `walk_phase` 是 0），再對 0 號單位依序呼叫行走一步的四個函式：上、下、左、右各一次。行走的每個畫格經 `fd2_composite_all_chars_overlay`（0x127D9）呼叫本函式，0 號單位的 `facing` 依方向是 `FACING_UP`、`FACING_DOWN`、`FACING_LEFT`、`FACING_RIGHT`，`walk_phase` 隨畫格改變，所以四個方向的分支（0x12AAF、0x12A0A、0x12ABB、0x12ABF）都以遊戲自己寫出的狀態進入。30 章中 0 號單位的 y 最小是 7、x 最小是 3，四步都留在地圖內。

不執行的函式：

- `fd2_blit_animated_tile_at_pos` 設為 `stub`：它是自己的處理單位（`blit_animated_tile_at_pos.md`），沒有回傳值，座標也不影響本函式的分支。
- `fd2_paint_char_sprite_at_world_pos` 與行走函式的其他 callee 設為 `stub`，`fd2_wait_one_bios_tick` 是 `marker`：都不在本函式之內，沒有分支看它們的結果。

`fd2_check_char_is_flying` 與 `fd2_check_char_is_dead` 照常執行：本函式依它們的回傳值決定跳過哪些單位（0x12A45、0x12A52），所以計數包含它們的指令。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| 驅動呼叫的序號與本次驅動中的第幾次呼叫 | `drv`、`seq` | 單位的職業、種族、旗標、`facing`、`walk_phase`（0x12A3D、0x12A4A、0x12A6F、0x12A73）在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，行走函式依畫格寫入 `facing` 與 `walk_phase`，所以同一個序號的狀態兩邊相同 |
| `data_fd2_battle_runtime_char_count` | 4 bytes | 迴圈次數（0x12A30） |

不列入的輸入：工作區指標（0x53A49）與座標只傳給不執行的 `fd2_blit_animated_tile_at_pos`，沒有分支看它們。

```timing
snapshots idle 1-30
call fd2_redraw_terrain_tiles_under_chars
call fd2_walk_step_up 0
call fd2_walk_step_down 0
call fd2_walk_step_left 0
call fd2_walk_step_right 0
marker fd2_wait_one_bios_tick
stub fd2_tick_walk_step_footstep_sfx
stub fd2_update_palette_cycle_anim
stub fd2_tick_chapter_palette_animation
stub fd2_composite_battle_tile_map
stub fd2_paint_char_sprite_at_world_pos
stub fd2_blit_animated_tile_at_pos
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
track fd2_redraw_terrain_tiles_under_chars drv seq mem:data_fd2_battle_runtime_char_count+0:4
```

結果（30 章待命快照，每張 25 次呼叫）：兩邊各 750 次呼叫、750 種共同指紋，計數全部相等；字串重複都是 0 次。本函式自己的指令數，行走的每個畫格都比同一章全部待命的那一次多：上 14、下 9、左 15、右 18，所以四個方向的分支在 30 章的每個畫格都進入過。

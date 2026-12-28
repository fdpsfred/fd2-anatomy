# 重畫蓋住角色的地形的逐次呼叫計數

`fd2_redraw_terrain_tiles_under_chars()`（`src/gfx/rndscene.c`，原版 0x129EC）是時序敏感的一般 C 函式：戰場每畫一次角色層，`fd2_composite_all_chars_overlay` 就在畫完全部角色之後呼叫它一次（0x127D9），另有三個動畫與過場的函式直接呼叫它。它對每個不是飛行單位、也沒有死亡的單位呼叫 2～4 次 `fd2_blit_animated_tile_at_pos`：所在格與上方一格各一次；`walk_phase` 不是 0 時，往上或往下走再加一次，往左或往右走再加兩次。

驅動：從 30 章的待命快照先直接呼叫一次（全部單位的 `walk_phase` 是 0），再對 0 號單位依序呼叫行走一步的四個函式：上、下、左、右各一次。行走函式在每個畫格寫入 0 號單位的 `walk_phase`（1～6），再經 `fd2_composite_all_chars_overlay` 呼叫本函式，所以每張快照共呼叫本函式 25 次。30 章中 0 號單位的 y 最小是 7、x 最小是 3，走完四步回到原位，全程留在地圖內。

四個方向的分支都以遊戲自己寫出的狀態進入。0 號單位在 30 章都不是飛行單位，也沒有死亡，所以行走的每個畫格都比同一張快照全部單位待命的那一次多執行固定的指令數：

| 行走方向 | 寫入的 `facing` | 分支 | 多執行的指令數 |
| --- | --- | --- | --- |
| 上 | `FACING_UP` | 0x12ABB | 14 |
| 下 | `FACING_DOWN` | 0x12AAF | 9 |
| 左 | `FACING_LEFT` | 0x12A0A | 15 |
| 右 | `FACING_RIGHT` | 0x12ABF | 18 |

跳過單位的兩條路徑也都走到：死亡的單位（0x12A54）只有第 1 章有，飛行單位（0x12A47）在第 10～30 章都有。

不執行的函式：

- `fd2_blit_animated_tile_at_pos` 設為 `stub`：它有自己的規格（`blit_animated_tile_at_pos.md`），沒有回傳值，不執行它不影響本函式的路徑。
- `fd2_paint_char_sprite_at_world_pos` 與行走函式直接呼叫的其他遊戲函式設為 `stub`，`fd2_wait_one_bios_tick` 設為 `marker`：它們在本函式之外執行，不計入本函式的指令數，也沒有分支看它們的結果。

`fd2_check_char_is_flying` 與 `fd2_check_char_is_dead` 照常執行：本函式依它們的回傳值決定跳過哪些單位（0x12A45、0x12A52），所以計數包含它們的指令。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| 驅動呼叫的序號與本次驅動中的第幾次呼叫 | `drv`、`seq` | 決定路徑的單位欄位都在堆積上的單位陣列中，指紋寫不出來：判斷飛行用的 `form_id`、職業與種族（0x1F1A3、0x1F1AC、0x1F1B5）、死亡旗標（0x3455B）、`facing`（0x12A6F）與 `walk_phase`（0x12A73）。兩邊的快照來自同一份存檔與同一串按鍵，行走函式依畫格寫入 `facing` 與 `walk_phase`，所以同一個序號的狀態兩邊相同 |
| `data_fd2_battle_runtime_char_count` | 4 bytes | 迴圈次數（0x12A30） |

不列入的輸入：工作區指標（0x53A49）與單位的座標只用來算出傳給 `fd2_blit_animated_tile_at_pos` 的參數，沒有分支看它們。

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
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_paint_char_sprite_at_world_pos
stub fd2_blit_animated_tile_at_pos
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
track fd2_redraw_terrain_tiles_under_chars drv seq mem:data_fd2_battle_runtime_char_count+0:4
```

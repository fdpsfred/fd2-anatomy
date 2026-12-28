# 角色地圖精靈繪製的逐次呼叫計數

`fd2_paint_char_sprite_at_world_pos(char_idx)`（`src/gfx/rndscene.c`，原版 0x127E0）把一個單位的地圖精靈畫進戰場工作區，是時序敏感的一般 C 函式：`fd2_composite_all_chars_overlay`（0x127A9）每畫一次角色層，就對每個沒有死亡的單位呼叫一次。執行的指令只取決於下列條件，沒有迴圈：BIOS tick 的低 word（有號擴展）與上一次的 tick 是否相等（0x127FF），單位是否在視窗外（0x12851、0x12865、0x12874、0x12889 四個邊界），面向（0x12891、0x1289D、0x128A9），麻痺回合數是否為 0（0x128ED、0x1291A），行走相位是否為 0（0x128FA），畫格計數是否為 3（0x1290D），以及已行動旗標（0x12949）。0x1293F 的「位移為負就不畫」走不到：畫得到的單位最多在視窗左上各一格外，位移是 −0x2AC0 − 0x18；行走位移最小是往上走第 6 個相位的 −0x2AC0；兩者加上 0x75D8 之後是 0x2040，仍是正的。

驅動：30 章的待命快照，單位的位置、面向、圖像與旗標都是快照中的真實資料。全部單位由 `fd2_composite_all_chars_overlay` 依遊戲的方式逐一呼叫；行走中的單位由四個行走函式驅動，它們每畫格把 0 號單位的行走相位設成 1～6 並重畫全部單位；已行動的單位由 `fd2_mark_char_acted_this_turn` 設定。

| 驅動呼叫 | 涵蓋 |
| --- | --- |
| 0 | tick 比上一次多 1：第一個被畫的單位翻轉抖動位元，其餘單位 tick 相同；待命畫格計數 0；四個視窗邊界 |
| 1～3 | tick 不變，待命畫格計數 1、2、3（3 折返成 1） |
| 4、5 | tick 低 word 是 0x8001（負值）：與有號擴展的上一次相等，再加 1 之後不等 |
| 6～9 | 0 號單位往上、下走一格（行走畫格計數 1），往右、左走一格（計數 3）：四個面向、相位不為 0 |
| 10、11 | 把 0 號單位標成已行動，再畫一次：灰階分支 |
| 12、13 | 視窗移到第 10 章地圖上兩個麻痺單位（0x32 號在 (0x18, 8)、0x33 號在 (6, 8)，`fd2_chapter_10_init` 把它們的麻痺回合數設成 100）的所在 |

tick、上一次的 tick 與兩個畫格計數在快照中的值隨拍攝時刻而定，兩邊不一定相同，所以以 `bda` 與 `set` 寫成同一組值。兩個畫格計數由 `fd2_tick_map_anim_phases`（0x1297D）推進，都是 0～3 的循環：行走畫格計數每次呼叫加 1（0x129D2），待命畫格計數相隔至少 5 個 tick（或 tick 變小）才加 1（0x1298F-0x129AC）。tick 的低 word 走遍 0～0xFFFF（一天 0x1800B0 個 tick），上一次的 tick 是它的有號擴展（0x1280D-0x12810）。驅動 12、13 的視窗原點 (0x10, 4) 與 (0, 4) 在第 10 章是游標移動時會到的值：地圖是 31 × 45 格，原點最多捲到 (18, 37)（0x11C1B-0x11C31、0x11BBC-0x11BD2）；它們在其他章只當成比較與減法的輸入。

兩個 24×24 繪圖函式設為 `stub`：它們有自己的計數規格（`tile_blit_24x24_passthrough.md`、`tile_blit_24x24_dimmed_grayscale.md`），沒有回傳值。行走函式與疊圖函式呼叫的其他遊戲函式，除了 `fd2_check_char_is_dead` 之外也不執行，其中 `fd2_wait_one_bios_tick` 是 `marker`。

指紋：

| 項目 | 理由 |
| --- | --- |
| `char_idx`、第幾個驅動呼叫、其中的第幾次呼叫 | 位置、面向、行走相位、旗標與麻痺回合數在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，陣列內容相同，之後的改變只來自同一串驅動呼叫，所以同一個序號的單位狀態兩邊相同。tick 在 BIOS 資料區、沒有名稱，也由序號指認 |
| 兩個畫格計數全域各 4 bytes | 0x128FC 或 0x12904 讀出後與 3 比較 |
| 視窗原點 X、Y 各 4 bytes | 四個邊界判斷的另一邊（0x12848-0x12889）；視窗的寬與高（13、8）存在全域中，但程式從不寫入 |

`epilogue`：原版以 0x12978 的 `JMP` 進入共用的結尾，重建版是自己的結尾（`shared_epilogue.tsv`）。

```timing
snapshots idle 1-30
# the tick has moved on once, then stays; the four ambient phases
bda 0x46C 0x8E 0x02 0x00 0x00
set data_fd2_graphics_char_sprite_paint_jitter_tick_latch 0x8D 0x02 0x00 0x00
set data_fd2_graphics_ambient_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_graphics_walk_anim_phase 0x01 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
set data_fd2_graphics_ambient_anim_phase 0x01 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
set data_fd2_graphics_ambient_anim_phase 0x02 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
set data_fd2_graphics_ambient_anim_phase 0x03 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
# a tick whose low word is negative: equal to the sign-extended latch, then not
bda 0x46C 0x01 0x80 0x00 0x00
set data_fd2_graphics_char_sprite_paint_jitter_tick_latch 0x01 0x80 0xFF 0xFF
call fd2_paint_char_sprite_at_world_pos 0
bda 0x46C 0x02 0x80 0x00 0x00
call fd2_paint_char_sprite_at_world_pos 0
# a walking unit: six phases in each direction, walk phase counter 1 and 3
call fd2_walk_step_up 0
call fd2_walk_step_down 0
set data_fd2_graphics_walk_anim_phase 0x03 0x00 0x00 0x00
call fd2_walk_step_right 0
call fd2_walk_step_left 0
# a unit that has acted
call fd2_mark_char_acted_this_turn 0
call fd2_paint_char_sprite_at_world_pos 0
# views of the chapter 10 map that hold its two paralysed units: slot 0x32 at (0x18, 8), slot 0x33 at (6, 8)
set data_fd2_battle_view_window_origin_x 0x10 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x04 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
set data_fd2_battle_view_window_origin_x 0x00 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x04 0x00 0x00 0x00
call fd2_composite_all_chars_overlay
marker fd2_wait_one_bios_tick
stub fd2_tick_walk_step_footstep_sfx
stub fd2_update_palette_cycle_anim
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_redraw_terrain_tiles_under_chars
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
stub fd2_tile_blit_24x24_passthrough
stub fd2_tile_blit_24x24_dimmed_grayscale
track fd2_paint_char_sprite_at_world_pos arg0:v drv seq mem:data_fd2_graphics_ambient_anim_phase+0:4 mem:data_fd2_graphics_walk_anim_phase+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
epilogue fd2_paint_char_sprite_at_world_pos
```

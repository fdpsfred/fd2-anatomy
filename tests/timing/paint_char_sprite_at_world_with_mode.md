# 可選模式的角色地圖精靈繪製的逐次呼叫計數

`fd2_paint_char_sprite_at_world_with_mode(dst_buf, dst_stride, char_idx, mode, color)`（`src/gfx/rndscene.c`，原版 0x1DA16）把一個單位的地圖精靈以原色或單色剪影畫進呼叫者指定的緩衝區，是時序敏感的一般 C 函式：攻擊命中與休息回復 HP 時的閃爍，剪影與原色兩格都由它畫。執行的指令只取決於下列條件，沒有迴圈：單位是否在視窗外（0x1DA5B、0x1DA6E、0x1DA7C、0x1DA90 四個邊界），面向（0x1DA98、0x1DAA6、0x1DAB2），行走相位是否為 0（0x1DAC5），畫格計數是否為 3（0x1DAD8），以及模式（0x1DB2E、0x1DB48）。

驅動：第 1、2 章的待命快照，單位的位置與圖像都是快照中的真實資料。每一組情形先以模式 2（第 5 個參數 0xFD）、再以模式 0（第 5 個參數 0）呼叫，與三個呼叫者對同一個單位的順序和引數相同（0x14045-0x14060、0x1409E-0x140B6、0x1A37B-0x1A393、0x1A459-0x1A46E、0x1EA47-0x1EA59、0x1EAFC-0x1EB00）；目的是工作區（列距 0x1C8）或畫面（0xA0504，列距 0x140）。

| 情形 | 涵蓋 |
| --- | --- |
| 單位 0、4、7、9、10，待命畫格計數 0 | 第 1 章視窗原點 (0, 13)：0 號 (7, 14) 與 10 號 (2, 18) 在視窗內，4 號 (1, 4) 與 7 號 (6, 1) 在上方外，9 號 (4, 23) 在下方外。第 2 章視窗原點 (10, 13)：0 號 (20, 14) 在視窗內，4 號 (24, 15) 在右方外，7 號 (9, 12) 正好在左上多留的一格內、仍要畫，9 號 (6, 10) 在左方外，10 號 (23, 6) 在上方外 |
| 0 號單位畫到畫面，待命畫格計數 3 | 計數 3 折返成 1；螢幕的列距 |
| 0 號單位行走相位 3，行走畫格計數 1 與 3 | 相位不為 0 的分支，兩種計數 |
| 0 號單位往左、上、右各走一格之後，站立與行走相位 3 各一組 | 面向 1、2、3；走完一格的行走相位是 0。往上之後行走相位 3 的那一組畫到畫面，其餘畫到工作區 |

行走相位不為 0 的分支在遊戲中走不到：三個呼叫者都在單位停下之後才畫，走完一格時，行走函式（0x12FF0、0x1314F）與過場走位的 `fd2_cutscene_event_trigger`（0x1394C）都已把 `walk_phase` 寫回 0。這裡由 `fd2_update_palette_cycle_anim` 的替身效果把 0 號單位的 `walk_phase` 寫成 3，這是行走函式在走一格途中寫的 1～6 之一（0x12F5F-0x12F7C）。行走函式也呼叫這個替身，但隨後就寫入自己的相位（例如 0x13095-0x1309E），不受影響。模式既不是 0 也不是 2 的路徑（0x1DB48 直接到結尾）沒有呼叫者會走到，只做靜態 review。

兩個畫格計數由 `fd2_tick_map_anim_phases`（0x1297D）推進，都是 0～3 的循環：行走畫格計數每次呼叫加 1（0x129D2），待命畫格計數依 BIOS tick，相隔至少 5 個 tick（或 tick 變小）才加 1（0x1298F-0x129AC）。快照中的值隨拍攝時刻而定，兩邊不一定相同，所以以 `set` 寫成同一組值。

兩個 24×24 繪圖函式設為 `stub`：它們有自己的計數規格（`tile_blit_24x24_passthrough.md`、`tile_blit_24x24_solid_color.md`），沒有回傳值。行走函式呼叫的其他遊戲函式也不執行，其中 `fd2_wait_one_bios_tick` 是 `marker`。

指紋：

| 項目 | 理由 |
| --- | --- |
| `dst_buf` 記為 `x` | 只加進傳給繪圖函式的目的位址（0x1DB0D-0x1DB27），不影響執行路徑；工作區在堆積上，兩邊的位址不同 |
| `dst_stride`、`char_idx`、`mode`、`color` | 模式決定呼叫哪一個繪圖函式（0x1DB29-0x1DB48），`char_idx` 決定讀哪個單位（0x1DA27-0x1DA3B）；列距只用來算目的位址並傳給繪圖函式，`color` 只原樣傳下去（0x1DB4E），兩者不影響執行路徑，列入只是把呼叫分得更細 |
| 第幾個驅動呼叫、其中的第幾次呼叫 | 位置、面向與行走相位在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，陣列內容相同，之後的改變只來自同一串驅動呼叫，所以同一個序號的單位狀態兩邊相同 |
| 兩個畫格計數全域各 4 bytes | 0x1DAC7 或 0x1DACF 讀出後與 3 比較 |
| 視窗原點 X、Y 各 4 bytes | 四個邊界判斷的另一邊（0x1DA53-0x1DA90）；視窗的寬與高（13、8）存在全域中，但程式從不寫入 |

`epilogue`：原版以 0x1DB60 的 `JMP` 進入共用的結尾，重建版是自己的結尾（`shared_epilogue.tsv`）。

```timing
snapshots idle 1,2
# standing units facing down, ambient phase 0; units inside and on each side of the view
set data_fd2_graphics_ambient_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_graphics_walk_anim_phase 0x01 0x00 0x00 0x00
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 4 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 4 0 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 7 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 7 0 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 9 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 9 0 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 10 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 10 0 0
# the screen as destination, ambient phase 3
set data_fd2_graphics_ambient_anim_phase 0x03 0x00 0x00 0x00
call fd2_paint_char_sprite_at_world_with_mode 0xA0504 0x140 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode 0xA0504 0x140 0 0 0
# walk phase 3 facing down, walk phase counter 1 and 3
call fd2_update_palette_cycle_anim
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
set data_fd2_graphics_walk_anim_phase 0x03 0x00 0x00 0x00
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
# facing left: standing after a step, then walk phase 3
call fd2_walk_step_left 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
call fd2_update_palette_cycle_anim
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
# facing up: standing after a step, then walk phase 3
call fd2_walk_step_up 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
call fd2_update_palette_cycle_anim
call fd2_paint_char_sprite_at_world_with_mode 0xA0504 0x140 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode 0xA0504 0x140 0 0 0
# facing right: standing after a step, then walk phase 3
call fd2_walk_step_right 0
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
call fd2_update_palette_cycle_anim
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 2 0xFD
call fd2_paint_char_sprite_at_world_with_mode *data_fd2_graphics_work_area_ptr+0x8088 0x1C8 0 0 0
marker fd2_wait_one_bios_tick
# writes walk_phase of unit 0
stub fd2_update_palette_cycle_anim *data_fd2_battle_runtime_char_array_ptr+4=03
stub fd2_tick_walk_step_footstep_sfx
stub fd2_tick_map_anim_phases
stub fd2_composite_all_chars_overlay
stub fd2_composite_battle_tile_map
stub fd2_redraw_terrain_tiles_under_chars
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
stub fd2_tile_blit_24x24_passthrough
stub fd2_tile_blit_24x24_solid_color
track fd2_paint_char_sprite_at_world_with_mode arg0:x arg1:v arg2:v arg3:v arg4:v drv seq mem:data_fd2_graphics_ambient_anim_phase+0:4 mem:data_fd2_graphics_walk_anim_phase+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
epilogue fd2_paint_char_sprite_at_world_with_mode
```

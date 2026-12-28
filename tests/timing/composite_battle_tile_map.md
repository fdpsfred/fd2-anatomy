# 戰場圖塊層的逐次呼叫計數

`fd2_composite_battle_tile_map(dst_buf, dst_stride, n_cols, n_rows, win_origin_x, win_origin_y)`（`src/gfx/rndscene.c`，原版 0x11EEE）是時序敏感的一般 C 函式。`fd2_composite_battle_frame` 重繪戰場時先以它畫章節背景（有的章才有）與視窗內每一格圖塊，游標、角色與地形面板畫在上面。

驅動：30 章的兩種計時快照（待命、顯示移動範圍）各直接呼叫七次。前五次的引數照 `fd2_composite_battle_frame` 傳的（0x11CC8-0x11CE8：工作區 +0x8088、列距 0x1C8、13 欄 × 8 列、視窗原點）；另外兩次改成走步捲動時的多一列（9 列，0x12FD1、0x132CA；視窗原點 Y 固定傳 0）與多一欄（14 欄，0x130CF、0x1343D）。圖塊編號、屬性與 `range_mark` 都是快照中的真實地圖。待命快照的 `range_mark` 全是 0xFF，圖塊走 `fd2_tile_blit_24x24_passthrough`；移動範圍快照讓範圍內的格走 `fd2_tile_blit_24x24_remap`（選擇在 0x121FA-0x12204）。

函式的路徑另外取決於 BIOS tick 與隨它推進的全域，兩邊快照停在不同的值，所以規格以 `bda`（0x46C 的 tick word）與 `set` 在兩邊寫成同一組遊戲中會出現的值，依序涵蓋：

| 次 | tick | 走到的路徑 |
| --- | --- | --- |
| 1 | 0x64，三個 latch 是 0 | 三個 latch 都不同：翻轉旗標（0x11F0F）、更新背景而索引 15 歸 0（0x11F9A）、圖塊動畫因差值大於 2 推進而計數 19 歸 0（0x12141） |
| 2 | 0x64 | 都相同：不翻轉（0x11F0D）、不更新背景（0x11F62、0x120AD）、圖塊動畫不推進（0x12130） |
| 3 | 0x66 | 差值正好 2：翻轉、更新背景而索引不歸 0，圖塊動畫不推進（0x12120 不跳、0x12130 跳） |
| 4 | 0x67 | 差值 3：翻轉、更新背景，圖塊動畫推進而不歸 0（0x1213F） |
| 5 | 0x32 | tick 倒退（午夜歸零，或有號的 tick word 由 0x7FFF 變成 0x8000）：翻轉、更新背景，圖塊動畫的差值是負的，由 0x1212A 的第二個比較推進 |
| 6 | 0x32，多一列 | 三者都不變，從地圖最上面畫 9 列 |
| 7 | 0x32，多一欄 | 三者都不變，14 欄 |

表中的「更新背景」只發生在每個 tick 重建閃動背景的 CH10、CH25、CH26、CH29、CH30（只有它們使用那個索引）與背景往下捲的 CH24。

`data_fd2_graphics_ambient_anim_phase` 設成 3（它的範圍 0～3 的上限，0x129AC-0x129BB），讓 `TILE_ATTR_ANIM_AMBIENT` 的圖塊加 1。視窗內三種動畫圖塊都有真實資料：`TILE_ATTR_ANIM_STEP_2` 在 CH10、CH28，`TILE_ATTR_ANIM_AMBIENT` 在 CH20，`TILE_ATTR_ANIM_STEP_1` 在 CH28、CH29。兩個走步捲動量（0x53B07、0x53B0B）維持快照的值，它們只用來算背景的來源位址（0x1204E-0x12073），沒有分支看它們。

`data_fd2_graphics_forced_tile_anim_frame` 不為 −1 的分支（0x1215A）遊戲中到不了（初值是 −1，沒有人寫入它），不放進規格，只做靜態 review。

第 6 次的視窗原點 Y 不用快照的值，因為有些章的視窗已在地圖最下面，多一列就會讀到 tile map 緩衝區之外。固定傳 0 相當於往上捲動到地圖最上面的那一步：遊戲往上捲動時從原點的上一列畫起（0x132BD-0x132CA），每一章的 9 列都在地圖內。遊戲往下走時視窗已到底就不捲動、只畫 8 列（0x12EF9-0x12F0A）。第 7 次用快照的視窗原點，30 章的 14 欄都在地圖內。

`fd2_scroll_map_bg_down_by_rows`（本函式只在 CH24 呼叫它，0x120B1）設為 `stub`：它在這裡只搬移背景緩衝區的像素，本函式不依那些像素決定路徑；它自己的計數見 [`scroll_static_bg_down.md`](scroll_static_bg_down.md)。其餘被呼叫的函式（`fd2_blit_rectangle`、`fd2_blit_buffer_with_per_row_offset`、兩個圖塊繪製函式）照常執行，它們的指令算在總數裡。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst_buf` | 不列入 | 只加進目的位址，本函式沒有分支看它；工作區在堆積上，兩邊位址不同。拷背景的 `fd2_blit_rectangle` 呼叫的 `memmove` 依來源與目的的先後選路徑（0x373D2-0x373DD）：原版有背景的 10 章，快照中的背景緩衝區都在工作區之後；推論重建版相同，因為工作區在啟動時就配置，背景在載入章節時才配置 |
| `n_cols`、`n_rows` | 值 | 0x1222F、0x1218F 的迴圈上限 |
| `win_origin_x`、`win_origin_y` | 值 | 決定讀 tile map 的哪些格（0x12199-0x121B3） |
| `dst_stride` | 值 | 只用來算目的位址，不影響路徑；兩邊的值相同 |
| `drv` | 第幾個驅動呼叫 | 上表的 tick 狀態由驅動的順序決定，每張快照相同 |
| `data_fd2_chapter_current_chapter_id` | 4 bytes | 背景分支（0x11F23-0x1209D）；也決定載入哪一張地圖。同一章兩張快照的 `range_mark` 不同，但計數逐張快照分開比對，不需要靠指紋區分 |

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
snapshots range 1-30
set data_fd2_graphics_battle_compose_flip_tick_latch 0x00 0x00 0x00 0x00
set data_fd2_battle_bg_anim_last_advance_tick 0x00 0x00 0x00 0x00
set data_fd2_battle_tile_anim_last_advance_tick 0x00 0x00 0x00 0x00
set data_fd2_graphics_tile_anim_flip_flag 0x00 0x00 0x00 0x00
set data_fd2_graphics_bg_animation_frame_idx 0x0f 0x00 0x00 0x00
set data_fd2_battle_tile_map_anim_frame_counter 0x13 0x00 0x00 0x00
set data_fd2_graphics_ambient_anim_phase 0x03 0x00 0x00 0x00
bda 0x46c 0x64 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x66 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x67 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x32 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 9 *data_fd2_battle_view_window_origin_x 0
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 14 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
stub fd2_scroll_map_bg_down_by_rows
track fd2_composite_battle_tile_map arg0:x arg1:v arg2:v arg3:v arg4:v arg5:v drv mem:data_fd2_chapter_current_chapter_id+0:4
maxsteps 20000000
```

# 戰場圖塊層的逐次呼叫計數

`fd2_composite_battle_tile_map(dst_buf, dst_stride, n_cols, n_rows, win_origin_x, win_origin_y)`（`src/gfx/rndscene.c`，原版 0x11EEE）是時序敏感的一般 C 函式：每次重繪戰場的第一步，畫章節背景與視窗內每一格圖塊。

驅動：30 章的兩種計時快照（待命、顯示移動範圍）各直接呼叫七次，引數照 `fd2_composite_battle_frame` 傳的（0x11CC8-0x11CE8：工作區 +0x8088、列距 0x1C8、13 欄 × 8 列、視窗原點）；另外兩次照走步傳的多一列（9，0x132CA）與多一欄（14，0x130CF）。圖塊編號、屬性與 `range_mark` 都是快照中的真實地圖；移動範圍快照讓範圍內的格走 `fd2_tile_blit_24x24_remap`（0x12216-0x12225）。

函式的路徑另外取決於 BIOS tick 與隨它推進的全域，兩邊快照停在不同的值，所以每次呼叫前以 `bda`（0x46C 的 tick word）與 `set` 寫成同一組遊戲中會出現的值，依序涵蓋：

| 次 | tick | 走到的路徑 |
| --- | --- | --- |
| 1 | 0x64，三個 latch 是 0 | 三個 latch 都不同：翻轉旗標（0x11F0F）、背景重建而索引 15 歸 0（0x11F9A）、圖塊動畫因差值大於 2 推進而計數 19 歸 0（0x12141） |
| 2 | 0x64 | 都相同：不翻轉（0x11F0D）、不重建背景（0x11F62、0x120AD）、圖塊動畫不推進（0x12130） |
| 3 | 0x66 | 差值正好 2：翻轉、背景重建而索引不歸 0，圖塊動畫不推進（0x12120 不跳、0x12130 跳） |
| 4 | 0x67 | 差值 3：圖塊動畫推進而不歸 0（0x1213F） |
| 5 | 0x32 | tick 倒退（午夜歸零或 16 位元回繞）：差值是負的，由 0x1212A 的第二個比較推進 |
| 6 | 0x32，多一列 | 不推進，9 列 |
| 7 | 0x32，多一欄 | 不推進，14 欄 |

`data_fd2_graphics_chapter_ambient_palette_anim_idx` 設成 3（它的範圍 0～3 的上限），讓 `TILE_ATTR_ANIM_AMBIENT` 的圖塊加 1；兩個走步捲動量維持快照的值（只進除法與加法，沒有分支看它們）。`data_fd2_graphics_forced_tile_anim_frame` 不為 −1 的分支（0x1215A）遊戲中到不了（沒有人寫入它），不放進規格，由靜態 review 負責。多一列與多一欄時快照的視窗原點不一定是走步時的原點，但讀到的格都在載入的 tile map 緩衝區內或緊接其後，兩邊內容相同。

`fd2_scroll_text_screen_up_by_lines`（只有 CH24 呼叫，0x120B1）設為 `stub`：它是另一個處理單位，只移動背景緩衝區的像素，本函式不讀它的結果來決定路徑。其餘被呼叫的函式（`fd2_blit_rectangle`、`fd2_blit_buffer_with_per_row_offset`、兩個圖塊繪製函式）照常執行，它們的指令算在總數裡。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst_buf` | 不列入 | 只加進目的位址，沒有分支看它；工作區在堆積上，兩邊位址不同 |
| `dst_stride`、`n_cols`、`n_rows`、`win_origin_x`、`win_origin_y` | 值 | 0x1218F、0x1222F 的迴圈上限、讀 tile map 的哪些格 |
| `drv` | 第幾個驅動呼叫 | 上表的 tick 狀態由驅動的順序決定，每張快照相同 |
| `data_fd2_chapter_current_chapter_id` | 4 bytes | 背景分支（0x11F23-0x1209D）；也決定載入哪一張地圖 |
| `data_fd2_battle_cursor_overlay_mode` | 4 bytes | 分開同一章的待命與顯示移動範圍兩張快照：兩者的 `range_mark` 不同（0x121FA-0x12204） |

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1-30
snapshots range 1-30
set data_fd2_graphics_battle_compose_flip_tick_latch 0x00 0x00 0x00 0x00
set data_fd2_battle_bg_anim_last_advance_tick 0x00 0x00 0x00 0x00
set data_fd2_battle_tile_anim_last_advance_tick 0x00 0x00 0x00 0x00
set data_fd2_graphics_bg_anim_flip_flag 0x00 0x00 0x00 0x00
set data_fd2_graphics_bg_animation_frame_idx 0x0f 0x00 0x00 0x00
set data_fd2_battle_tile_map_anim_frame_counter 0x13 0x00 0x00 0x00
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x03 0x00 0x00 0x00
bda 0x46c 0x64 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x66 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x67 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
bda 0x46c 0x32 0x00
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 13 9 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
call fd2_composite_battle_tile_map *data_fd2_graphics_work_area_ptr+0x8088 0x1c8 14 8 *data_fd2_battle_view_window_origin_x *data_fd2_battle_view_window_origin_y
stub fd2_scroll_text_screen_up_by_lines
track fd2_composite_battle_tile_map arg0:x arg1:v arg2:v arg3:v arg4:v arg5:v drv mem:data_fd2_chapter_current_chapter_id+0:4 mem:data_fd2_battle_cursor_overlay_mode+0:4
maxsteps 20000000
```

# 動畫背景逐列位移複製的逐次呼叫計數

`fd2_blit_buffer_with_per_row_offset`（`src/gfx/blitspr.c`）把章節靜態背景的戰場視窗範圍（0x138 × 0xC0 bytes）複製到動畫背景緩衝區，每一列的來源起點加上 `data_fd2_graphics_shimmer_offset_table_16b` 中循環索引那一項的位移。執行的指令只取決於第 3 個參數（位移表的起始索引）：列數是 0x4EBA4 載入 BP 的常數 0xC0，每列 0x4EBB9 `REP MOVSD` 的重複次數是 0x4EBB4 載入 ECX 的常數 0x4E，唯一的分支是 0x4EBC8 的 `JB`，索引在 0x4EBC2 加 1 後到 16 才不跳、執行 0x4EBCA 的 `XOR DX,DX`。像素的值與兩個緩衝區的位址不影響路徑（`REP MOVSD` 原樣搬移，位移只加到 ESI）。

輸入是遊戲的真實狀態：唯一的呼叫者 `fd2_composite_battle_tile_map` 只在動畫背景的五章（CH10、CH25、CH26、CH29、CH30）呼叫它（0x11F23-0x11F76），傳入 `data_fd2_graphics_static_bg_buffer_ptr`、`data_fd2_graphics_animated_bg_buffer_ptr` 與 `data_fd2_graphics_bg_animation_frame_idx`。驅動以 CH10 待命快照中這兩個緩衝區直接呼叫：起始索引取快照中的 `data_fd2_graphics_bg_animation_frame_idx`，再加上 0、1、7、15 四個值，涵蓋第一列就歸 0 的索引 15 與從 0 開始的整段循環。函式不讀其他遊戲狀態，路徑不隨章變化，只用一張快照。

起始索引 16 以上（讀到表外、可能每列都不歸 0）不在遊戲中出現：呼叫者在 0x11F91-0x11F9A 讓 `data_fd2_graphics_bg_animation_frame_idx` 保持在 0～15，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_buffer_with_per_row_offset` | 第 3 個參數的值 | 路徑只取決於 0x4EB9F 讀進 EDX 的起始索引：它決定 0x4EBCA 的 `XOR DX,DX` 執行幾次。來源（第 1 個參數）與目的（第 2 個參數）只決定讀寫的位置（0x4EB96、0x4EB9C），不列入 |

```timing
snapshots idle 10
call fd2_blit_buffer_with_per_row_offset *data_fd2_graphics_static_bg_buffer_ptr *data_fd2_graphics_animated_bg_buffer_ptr *data_fd2_graphics_bg_animation_frame_idx
call fd2_blit_buffer_with_per_row_offset *data_fd2_graphics_static_bg_buffer_ptr *data_fd2_graphics_animated_bg_buffer_ptr 0
call fd2_blit_buffer_with_per_row_offset *data_fd2_graphics_static_bg_buffer_ptr *data_fd2_graphics_animated_bg_buffer_ptr 1
call fd2_blit_buffer_with_per_row_offset *data_fd2_graphics_static_bg_buffer_ptr *data_fd2_graphics_animated_bg_buffer_ptr 7
call fd2_blit_buffer_with_per_row_offset *data_fd2_graphics_static_bg_buffer_ptr *data_fd2_graphics_animated_bg_buffer_ptr 15
track fd2_blit_buffer_with_per_row_offset arg0:x arg1:x arg2:v
```

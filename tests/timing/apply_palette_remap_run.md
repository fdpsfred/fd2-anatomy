# 換色函式的逐次呼叫計數

`fd2_apply_palette_remap_run(remap_table, byte_count, buf)` 把緩衝區中連續 `byte_count` 個像素經換色表替換。它只在法術與傳送的圓形特效中被呼叫（`src/gfx/rndscene.c` 的 `fd2_render_circle_anim_row` 與 `fd2_render_filled_circle_band_anim`），兩種計時快照都不會呼叫到，所以直接呼叫它，輸入取自快照中遊戲真正使用的資料：

- 換色表：`src/spell/spellcin.c` 的施法特效以 `data_fd2_tile_anim_table_base` 為底、第 i 格取 `base + [base + 6 + i*4]`，共 10 張；
- 緩衝區：戰場畫面的工作區第一列（`data_fd2_large_game_state_buffer_ptr + 0x8088`，與 `fd2_render_circle_anim_row` 相同）；
- 長度：一整列的可見寬度 0x138（`fd2_render_circle_anim_row` 的右界）。

指紋：換色表 256 bytes 的雜湊與長度；緩衝區內容不影響執行路徑，不列入。

```timing
snapshots idle 1-30
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x6] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0xa] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0xe] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x12] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x16] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x1a] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x1e] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x22] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x26] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x2a] 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
track fd2_apply_palette_remap_run arg0:h0x100 arg1:v arg2:x
```

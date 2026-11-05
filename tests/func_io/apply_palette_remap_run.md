# 換色函式

`fd2_apply_palette_remap_run(remap_table, byte_count, buf)` 把緩衝區中連續 `byte_count` 個像素經換色表替換，只在法術與傳送的圓形特效中被呼叫（`src/gfx/rndscene.c` 的 `fd2_render_circle_anim_row` 與 `fd2_render_filled_circle_band_anim`）。輸入取自 CH02 顯示移動範圍快照中遊戲真正使用的資料（與 `tests/timing/apply_palette_remap_run.md` 相同）：

- 換色表：`src/spell/spellcin.c` 的施法特效以 `data_fd2_tile_anim_table_base` 為底、第 i 格取 `base + [base + 6 + i*4]`，共 10 張，每張複製 0x100 bytes；
- 緩衝區：戰場畫面工作區的第一列（`data_fd2_large_game_state_buffer_ptr + 0x8088`，與 `fd2_render_circle_anim_row` 相同），複製 0x138 bytes；
- 長度：一整列的可見寬度 0x138（`fd2_render_circle_anim_row` 的右界）。

函式就地改寫緩衝區，沒有回傳值。

```funcio
snapshot range 2
returns fd2_apply_palette_remap_run void
case table0
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x6]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table1
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0xa]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table2
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0xe]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table3
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x12]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table4
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x16]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table5
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x1a]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table6
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x1e]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table7
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x22]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table8
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x26]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
case table9
buf 0 snap 0x100 *data_fd2_tile_anim_table_base+[*data_fd2_tile_anim_table_base+0x2a]
buf 1 snap 0x138 *data_fd2_large_game_state_buffer_ptr+0x8088
call fd2_apply_palette_remap_run buf0 0x138 buf1
```

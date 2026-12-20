# 戰場標記清除

`fd2_battle_reset_tile_transient_state`（`src/save/save.c`）把戰場 tile map 每一格的 `range_mark` 設成 `BATTLE_TILE_NOT_IN_RANGE`，`flags` 只留格事件編號，`tile_word` 的高 byte 只留圖塊編號的高 2 bit。輸入取自 CH02 顯示移動範圍的計時快照，是遊戲的真實資料：

- 緩衝區 0：戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes），函式讀 header、逐格讀寫 +1～+3 byte，所以是輸入也是輸出。快照中有遊戲剛做完的那次移動範圍填充留下的 `range_mark`，以及 `fd2_mark_opposing_unit_tiles(1)` 標出的 `BATTLE_TILE_FLAG_UNIT` 與 `BATTLE_TILE_FLAG_UNIT_ADJACENT`，也就是遊戲中真正要清除標記的狀態。長度正好是 header 加上全部的格，C 版若多讀一格，案例會因為讀到沒有提供的 byte 而失敗。

兩個案例：`range_map` 清除快照中帶標記的地圖；`reset_twice` 對同一塊緩衝區連續呼叫兩次，第二次的輸入是已清除的地圖。函式只有一條路徑（0x4DC15-0x4DC2D 的迴圈內沒有條件跳躍），乘積為 0 的地圖遊戲中不存在，不放進規格。

函式沒有回傳值：組語版結束時 EAX 是迴圈最後留下的值，C 版不同，所以 `returns void`。

```funcio
snapshot range 2
returns fd2_battle_reset_tile_transient_state void
case range_map
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
call fd2_battle_reset_tile_transient_state buf0
case reset_twice
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
call fd2_battle_reset_tile_transient_state buf0
call fd2_battle_reset_tile_transient_state buf0
```

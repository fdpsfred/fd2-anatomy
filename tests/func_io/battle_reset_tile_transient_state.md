# 戰場標記清除

`fd2_battle_reset_tile_transient_state`（`src/save/save.c`，0x4DBFC）把戰場 tile map 每一格的 `range_mark` 設成 `BATTLE_TILE_NOT_IN_RANGE`，`flags` 只留格事件編號，`tile_word` 的高 byte 只留圖塊編號的高 2 bit。輸入取自 CH02 顯示移動範圍的計時快照，是遊戲的真實資料：

- 緩衝區 0：戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes）。函式讀 header 的寬與高（各只讀低 byte），再逐格讀寫 +1、+2 byte 並寫入 +3 byte，所以是輸入也是輸出。快照拍在玩家選移動目的地的時候，遊戲接著就會呼叫這個函式清除標記（0x18993）。這時有 31 格帶著移動範圍的 `range_mark`，另有 10 格帶 `BATTLE_TILE_FLAG_UNIT`、23 格帶 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（`fd2_mark_opposing_unit_tiles(1)` 標出的敵方單位所在格與它們的鄰格）。長度正好是 header 加上全部的格，C 版若多處理一格，案例會因為讀到沒有提供的 byte 而失敗。

兩個案例：`range_map` 清除快照中帶標記的地圖；`reset_twice` 對同一塊緩衝區連續呼叫兩次，第二次的輸入是已清除的地圖，內容不再改變。

函式只有一條路徑：迴圈（0x4DC15-0x4DC2D）除了結尾的 `LOOP` 沒有其他跳躍，次數是寬與高的低 byte 的乘積。乘積為 0 時會跑 2^32 輪，但 FDFIELD.DAT 中沒有這樣的地圖，所以不放進規格。

兩個案例驗不到下列情形，因為清除前後的內容相同：

- `tile_word` 高 byte 的遮罩（0x4DC21-0x4DC27）：這張地圖的圖塊編號最大是 185，也沒有路徑權重，每一格的高 byte 都是 0。
- `flags` 的位元 5：沒有任何一格設了這個位元。
- 迴圈少跑最後一格：最後一格本來就沒有標記。

函式沒有回傳值：組語版結束時 EAX 是迴圈最後留下的值，C 版可能不同，所以 `returns void`。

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

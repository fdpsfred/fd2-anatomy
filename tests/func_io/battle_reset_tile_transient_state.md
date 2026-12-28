# 戰場標記清除

`fd2_battle_reset_tile_transient_state`（`src/save/save.c`，0x4DBFC）把戰場 tile map 每一格的 `range_mark` 設成 `BATTLE_TILE_NOT_IN_RANGE`，`flags` 只留格事件編號，`tile_word` 的高 byte 只留圖塊編號的高 2 bit。輸入取自 CH02 顯示移動範圍的計時快照與 FDFIELD.DAT，都是遊戲的真實資料：

- 緩衝區 0：`raw_ch08_map` 以外的案例是快照中的戰場 tile map（27 × 21 格，4 + 27 × 21 × 4 = 0x8E0 bytes）。函式讀 header 的寬與高（各只讀低 byte），再逐格讀寫 +1、+2 byte 並寫入 +3 byte，所以是輸入也是輸出。快照拍在玩家選移動目的地的時候，遊戲接著就會呼叫這個函式清除標記（0x18993）。這時有 31 格帶著移動範圍的 `range_mark`，另有 10 格帶 `BATTLE_TILE_FLAG_UNIT`、23 格帶 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（`fd2_mark_opposing_unit_tiles(1)` 標出的敵方單位所在格與它們的鄰格）。長度正好是 header 加上全部的格，C 版若多處理一格，案例會因為讀到沒有提供的 byte 而失敗。`raw_ch08_map` 是整個 FDFIELD.DAT（`file`），呼叫時傳第 8 章地圖（第 21 筆，29 × 45 格）在檔中的位移 0x6E8B。
- 緩衝區 1～3：只有 `path_weights` 使用，依序是圖塊屬性表、移動消耗表與路徑輸出緩衝區，是 `fd2_pathfind_to_destination` 的參數，與 [`pathfind_to_destination.md`](pathfind_to_destination.md) 的 `tiebreak_path` 相同。

四個案例：

- `range_map`：清除快照中帶標記的地圖。
- `reset_twice`：對同一塊緩衝區連續呼叫兩次，第二次的輸入是已清除的地圖，內容不再改變。
- `raw_ch08_map`：檔案中每一格的 +3 byte 都是 0，所以包括最後一格在內的 1305 格都會改變，看得出迴圈少跑或多跑。其中 391 格的圖塊編號不小於 256，看得出 `tile_word` 高 byte 的低 2 位元有沒有保留（0x4DC21-0x4DC27）。
- `path_weights`：先以 `fd2_pathfind_to_destination` 搜尋一次，在 91 格的 `tile_word` 高 byte 寫進不是 0 的方向變化權重，再清除。遊戲在搜尋之後也以這個函式清掉它們。

函式只有一條路徑：迴圈（0x4DC15-0x4DC2D）除了結尾的 `LOOP` 沒有其他跳躍，次數是寬與高的低 byte 的乘積。乘積為 0 時會跑 2^32 輪，但 FDFIELD.DAT 中沒有這樣的地圖，所以不放進規格。

案例驗不到 `flags` 的位元 5 有沒有清除：沒有任何一格設了這個位元。

函式沒有回傳值：組語版結束時 EAX 是迴圈最後留下的值，C 版可能不同，所以 `returns void`。`fd2_pathfind_to_destination` 的回傳值整個都比。

```funcio
snapshot range 2
returns fd2_battle_reset_tile_transient_state void
returns fd2_pathfind_to_destination value
case range_map
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
call fd2_battle_reset_tile_transient_state buf0
case reset_twice
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
call fd2_battle_reset_tile_transient_state buf0
call fd2_battle_reset_tile_transient_state buf0
case raw_ch08_map
buf 0 file fd2_game_files/FDFIELD.DAT
call fd2_battle_reset_tile_transient_state buf0+0x6E8B
case path_weights
buf 0 snap 0x8e0 *data_fd2_battle_tile_map_ptr
buf 1 snap 0x400 *data_fd2_tile_attribute_table_ptr
buf 2 snap 0x244 &data_fd2_battle_movement_cost_table
buf 3 zero
call fd2_pathfind_to_destination buf2+0x14 20 14 8 buf3 17 12 1 buf0 buf1
call fd2_battle_reset_tile_transient_state buf0
```

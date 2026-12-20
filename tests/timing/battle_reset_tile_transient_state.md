# 戰場標記清除的逐次呼叫計數

`fd2_battle_reset_tile_transient_state`（`src/save/save.c`）把戰場 tile map 每一格的 `range_mark` 設成 `BATTLE_TILE_NOT_IN_RANGE`，清掉 `flags` 的位元 5～7 與 `tile_word` 的路徑權重。執行的指令只取決於格數：寬度與高度的低 byte 以 8 位元 MUL 相乘（0x4DC07-0x4DC0C），乘積就是 0x4DC2D 的 `LOOP` 的次數；迴圈內沒有條件跳躍，格的內容只決定寫入的值、不決定路徑。

地圖大小隨章而異，所以從 5 章的待命快照（2、9、16、23、30 章）各以遊戲自己的 tile map（`data_fd2_battle_tile_map_ptr`，每個呼叫者傳的就是它）呼叫一次；另從 CH02 顯示移動範圍的快照呼叫一次，那時地圖上有遊戲剛做完的填充留下的 `range_mark` 與被標出單位的 `BATTLE_TILE_FLAG_UNIT`／`BATTLE_TILE_FLAG_UNIT_ADJACENT`，是遊戲中真正要清除標記的狀態。乘積為 0 的地圖（會跑 2^32 輪）遊戲中不存在，不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_battle_reset_tile_transient_state` | 參數所指 tile map header 4 bytes 的雜湊 | 0x4DC07、0x4DC09 只讀 header 的 +0、+2 byte，0x4DC0C 的乘積是唯一決定指令數的值（0x4DC2D 的 `LOOP` 次數）；header 的 +1、+3 byte 不影響路徑，一併雜湊不改變判定。格的內容只決定寫入的值（0x4DC15-0x4DC27 沒有條件跳躍） |

```timing
snapshots idle 2,9,16,23,30
snapshots range 2
call fd2_battle_reset_tile_transient_state *data_fd2_battle_tile_map_ptr
track fd2_battle_reset_tile_transient_state arg0:h4
```

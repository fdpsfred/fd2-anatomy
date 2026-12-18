# 亂數遞推的逐次呼叫計數

`fd2_advance_rng_state()`（`src/battle/battle.c`）把 16 位元的 `data_fd2_shared_rng_seed` 加上 0x9014、左旋 3 位後寫回並回傳。本體是 0x4E893-0x4E8AE 的 8 條直線指令，沒有分支、迴圈與呼叫，執行的指令數不取決於任何輸入；沒有參數。

函式不讀種子以外的遊戲狀態，所以只用一張快照（CH01 待命），直接連續呼叫 8 次：每次從前一次寫回的種子出發，兩邊都從各自快照中的種子開始。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_advance_rng_state` | 無 | 0x4E893-0x4E8AE 沒有任何條件跳躍，每次呼叫都執行同樣的 8 條指令；沒有參數，種子只決定結果、不決定路徑 |

```timing
snapshots idle 1
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
track fd2_advance_rng_state
```

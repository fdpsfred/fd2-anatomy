# 亂數遞推

`fd2_advance_rng_state()`（`src/battle/battle.c`）把 16 位元的 `data_fd2_shared_rng_seed` 加上 0x9014、左旋 3 位後寫回（0x4E895-0x4E8A8），並以零擴展的 EAX 回傳新值（0x4E893 先清 EAX）。輸入只有快照中的種子，是遊戲的真實狀態：CH02 顯示移動範圍的快照。

沒有參數與緩衝區。一個案例連續呼叫 32 次，每次從前一次寫回的種子出發，所以比對的是從快照種子起的 32 個連續狀態；種子的每一個值由第 2 層的模擬差分（`rebuild_info/records/emulation/fd2_advance_rng_state.md`，0～0xFFFF）涵蓋。每次的回傳值比全部 32 位元（呼叫者以整個 EAX 做有號除法，例如 0x2D894-0x2D89E），寫回的種子是遊戲資料的寫入，由工具依名稱比對，另以 `global` 在案例結束後讀出。

```funcio
snapshot range 2
returns fd2_advance_rng_state value
global data_fd2_shared_rng_seed 2
case sequence
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
call fd2_advance_rng_state
```

# 亂數遞推

`fd2_advance_rng_state()`（`src/battle/battle.c`）把 16 位元的 `data_fd2_shared_rng_seed` 加上 0x9014、左旋 3 位後寫回（0x4E895-0x4E8A8），並以零擴展的 EAX 回傳新值（0x4E893 先清 EAX）。它沒有參數，唯一的輸入是種子，取自第 2 章顯示移動範圍的快照（0x5885），是遊戲的真實狀態。

函式沒有分支。一個案例連續呼叫 32 次，每次從前一次寫回的種子出發，所以比對的是從快照種子起的 32 個連續狀態，互不相同；其中 17 次的加法超過 16 位元而捨去進位，左旋移出的 3 個位元 8 種組合都出現。種子的 65536 個值全部走過的是第 2 層的模擬差分（[`fd2_advance_rng_state.md`](../../rebuild_info/records/emulation/fd2_advance_rng_state.md)），那裡比對的是正式建置的組語版，不是這裡的 C 版。

每次的回傳值比全部 32 位元，因為多數呼叫者以整個 EAX 做有號除法（例如 0x2D894-0x2D89E）。寫回的種子是遊戲資料的寫入，由工具依名稱比對，另以 `global` 在案例結束後讀出。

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

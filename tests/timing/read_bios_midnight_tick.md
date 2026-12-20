# BIOS tick 讀取的逐次呼叫計數

`fd2_read_bios_midnight_tick()`（`src/input/input.c`）讀出 BIOS 資料區 0x46C 計時器 tick 計數的低 16 位元，零延伸後以 EAX 回傳。本體是 0x4DFC0-0x4DFCB 的 6 條直線指令（PUSH ESI、XOR EAX,EAX、MOV ESI,0x46c、LODSW、POP ESI、RET），沒有分支、迴圈與呼叫，執行的指令數不取決於任何輸入；沒有參數。

函式不讀 tick 以外的遊戲狀態，所以只用一張快照（CH01 待命），直接連續呼叫 4 次；兩邊讀的是各自快照中的 tick 值，只決定回傳值、不決定路徑。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_read_bios_midnight_tick` | 無 | 0x4DFC0-0x4DFCB 沒有任何條件跳躍，每次呼叫都執行同樣的 6 條指令；LODSW 沒有 REP 前綴，不產生重複次數；沒有參數，tick 的值只決定結果、不決定路徑 |

```timing
snapshots idle 1
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
call fd2_read_bios_midnight_tick
track fd2_read_bios_midnight_tick
```

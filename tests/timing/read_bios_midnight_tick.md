# BIOS tick 讀取的逐次呼叫計數

`fd2_read_bios_midnight_tick()`（`src/input/input.c`）讀出 BIOS 資料區 0x46C 計時器 tick 計數的低 16 位元，零延伸後以 EAX 回傳。本體是 0x4DFC0-0x4DFCB 的 6 條直線指令（PUSH ESI、XOR EAX,EAX、MOV ESI,0x46c、LODSW、POP ESI、RET），沒有分支、迴圈與呼叫，也沒有參數，所以不論 tick 是什麼值，執行的指令都相同。

函式只讀 BIOS 資料區的 tick，不讀遊戲的全域資料，所以只用一張快照（CH01 待命），直接連續呼叫 4 次。模擬中沒有計時器中斷，tick 不會前進，同一邊的 4 次呼叫讀到同一個值。兩邊的值隨各自快照的拍攝時刻而定，可能不同，但只影響回傳值、不影響路徑，所以不必以 `bda` 寫成同一個值。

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

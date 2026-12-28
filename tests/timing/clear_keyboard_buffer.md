# 清空鍵盤緩衝區的逐次呼叫計數

`fd2_clear_keyboard_buffer()`（`src/input/input.c`）把 BIOS 資料區 0x41A 的 head word 複製到 0x41C 的 tail word，丟掉排隊中的按鍵。函式沒有參數，本體（0x4E031-0x4E03F）是 6 條指令的直線碼，沒有分支、迴圈與呼叫，所以不論 head 與 tail 是什麼值，執行的指令都相同。

函式只讀 BIOS 資料區的 head，不讀遊戲的全域資料，所以只用一張快照（CH01 待命），直接連續呼叫 4 次。原版這張快照的 head 與 tail 都是 0x2E，緩衝區中沒有按鍵，所以 4 次呼叫都從 head 等於 tail 的狀態出發。緩衝區中還有按鍵的情形不必另外準備：函式不讀 tail，也不比較兩者，執行的指令一樣。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_clear_keyboard_buffer` | 無 | 沒有參數；0x4E037 讀出的 head 只在 0x4E03A 寫進 tail，沒有比較或條件跳躍，每次呼叫都執行同樣的 6 條指令 |

```timing
snapshots idle 1
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
track fd2_clear_keyboard_buffer
```

# 清空鍵盤緩衝區的逐次呼叫計數

`fd2_clear_keyboard_buffer()`（`src/input/input.c`）把 BIOS 資料區 0x41A 的 head word 複製到 0x41C 的 tail word，丟掉排隊中的按鍵。本體是 0x4E031-0x4E03F 的 6 條直線指令，沒有分支、迴圈與呼叫，執行的指令數不取決於任何輸入；沒有參數。

函式不讀遊戲狀態，所以只用一張快照（CH01 待命），直接連續呼叫 4 次：第一次從快照中的 head、tail 出發，之後每次 tail 都已等於 head；head 與 tail 相不相同，執行的指令都一樣。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_clear_keyboard_buffer` | 無 | 0x4E031-0x4E03F 沒有任何條件跳躍，每次呼叫都執行同樣的 6 條指令；沒有參數，head 的值只決定寫進 tail 的值、不決定路徑 |

```timing
snapshots idle 1
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
track fd2_clear_keyboard_buffer
```

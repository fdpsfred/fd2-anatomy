# 清空鍵盤緩衝區

`fd2_clear_keyboard_buffer()`（`src/input/input.c`）把 BIOS 資料區 0x41A 的 head word 複製到 0x41C 的 tail word（0x4E037 讀、0x4E03A 寫）。輸入只有快照中 BIOS 資料區的兩個指標，是遊戲執行中的真實狀態：CH01 待命的快照。

沒有參數與緩衝區。一個案例連續呼叫 2 次：第一次從快照中的 head、tail 出發，第二次時 tail 已等於 head。沒有回傳值（`returns void`：C 版結束時留在 EAX 的值與原版不同，沒有呼叫者使用）；寫入的 tail word 不屬於任何全域，由工具以位址與值比對。

```funcio
snapshot idle 1
returns fd2_clear_keyboard_buffer void
case clear_twice
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
```

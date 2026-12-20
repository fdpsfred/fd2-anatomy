# 清空鍵盤緩衝區

`fd2_clear_keyboard_buffer()`（`src/input/input.c`）把 BIOS 資料區 0x41A 的 head word 複製到 0x41C 的 tail word（0x4E037 讀、0x4E03A 寫），丟掉緩衝區中還沒讀走的按鍵。輸入只有這兩個指標，由案例以 `bda` 寫入（快照中的值隨拍攝時刻而定）。值取遊戲執行中會出現的真實值：BIOS 緩衝區的範圍是原版快照 0x480／0x482 的 0x1E～0x3E，head、tail 是其中的偶數位移；原版 CH01 待命快照的 head＝tail＝0x2E，射程顯示快照的 head＝tail＝0x32。

沒有參數與緩衝區，也沒有分支。三個案例各連續呼叫 2 次（第一次從案例給的 head、tail 出發，第二次時 tail 已等於 head）：`pending` 是 head 0x2E、tail 0x32，緩衝區中還有兩個按鍵；`wrapped` 是 tail 已繞回緩衝區開頭（head 0x3C 為最後一格、tail 0x22）；`empty` 是兩者都在緩衝區開頭 0x1E。沒有回傳值（`returns void`：C 版結束時留在 EAX 的值與原版不同，沒有呼叫者使用）；寫入的 tail word 由工具以位址與值比對。

```funcio
snapshot idle 1
returns fd2_clear_keyboard_buffer void
case pending
bda 0x41A 0x2E 0x00 0x32 0x00
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
case wrapped
bda 0x41A 0x3C 0x00 0x22 0x00
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
case empty
bda 0x41A 0x1E 0x00 0x1E 0x00
call fd2_clear_keyboard_buffer
call fd2_clear_keyboard_buffer
```

# 清空鍵盤緩衝區

`fd2_clear_keyboard_buffer()`（`src/input/input.c`，0x4E031）把 BIOS 資料區 0x41A 的 head word 複製到 0x41C 的 tail word（0x4E037 讀、0x4E03A 寫），丟掉緩衝區中還沒讀走的按鍵。函式只讀 head、只寫 tail。兩者都由案例以 `bda` 寫入：這個區域不屬於任何符號，沒有寫就讀到會讓案例失敗；快照中的值又取決於拍攝之前按過幾次鍵，而且待命與顯示移動範圍的快照中 head 都等於 tail，沒有「緩衝區中還有按鍵」的情形。值取遊戲執行中會出現的值：原版快照的 0x480、0x482 記著 BIOS 緩衝區的頭尾 0x1E 與 0x3E（0x3E 本身不屬於緩衝區），一個按鍵佔 2 byte，所以 head、tail 是 0x1E～0x3C 的偶數。原版 CH01 待命快照的 head 與 tail 都是 0x2E，顯示移動範圍的快照都是 0x32。

函式沒有參數、緩衝區與分支。三個案例各連續呼叫 2 次：第一次從案例給的 head、tail 出發，第二次時 tail 已等於 head。

- `pending`：head 0x2E、tail 0x32，緩衝區中還有兩個按鍵。
- `wrapped`：head 0x3C 是最後一格，tail 0x22 已繞回緩衝區開頭，還有三個按鍵。
- `empty`：兩者都在緩衝區開頭 0x1E，沒有按鍵。

函式沒有回傳值，寫 `returns void`：原版只改 EAX 的低 16 位元（等於 head），高 16 位元保留進入時的值，C 版則把高 16 位元清成 0；原版的呼叫者都不使用它留下的 EAX。寫入的 tail word 由工具以位址與值比對。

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

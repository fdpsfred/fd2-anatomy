# fd2_pick_stat_compare_color

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002ef8f-0002ef94 | src/ui_menu/shop.c:38-39 | 行為相同 | `PUSH 0x4`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的 4，回來時 ESP 等於入口值；函式沒有區域變數，也不保存暫存器。重建版建置出的 FD2.EXE 與 baseline 逐 byte 相同，序言與探測值 4 相同 |
| 0002ef99-0002efa8 | src/ui_menu/shop.c:40-42 | 行為相同 | `MOV EAX,[ESP+4]` 載入第 1 個堆疊參數 current_stat（入口 ESP+4，堆疊呼叫），`CMP EAX,[ESP+8]` 與第 2 個參數 preview_stat 做 32 位元比較，`JNZ` 不相等就往下；相等時 `MOV EAX,0x1f`、`RET` 回傳 `UI_SPRITE_DIGITS_WHITE`。等值比較沒有號性問題；`RET` 不清除參數，由呼叫者 `ADD ESP,8` 清除 |
| 0002efa9-0002efb0 | src/ui_menu/shop.c:43-45 | 行為相同 | 沿用同一次 `CMP` 的旗標，`JGE` 是有號比較，對應兩個參數都是 `int` 的 `current_stat < preview_stat`；有號小於時 `MOV EAX,0x2a`、`RET` 回傳 `UI_SPRITE_DIGITS_GREEN`。`signedness.py` 對本函式列出 0 處 |
| 0002efb1-0002efb6 | src/ui_menu/shop.c:46 | 行為相同 | 有號大於時 `MOV EAX,0x77`、`RET` 回傳 `UI_SPRITE_DIGITS_YELLOW`。整個函式沒有全域讀寫、呼叫（`__CHK` 以外）、I/O 或亂數抽取 |

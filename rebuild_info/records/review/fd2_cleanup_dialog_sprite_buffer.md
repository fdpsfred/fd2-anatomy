# fd2_cleanup_dialog_sprite_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015e71-00015e7b | src/dialog/dialog.c:32-34 | 行為相同 | `PUSH 0x14`／`CALL __CHK`（0x36CD7，以 `RET 4` 清掉自己的參數）是編譯器的堆疊探測序言，`PUSH EBX` 保存被呼叫者保存的暫存器；src/ 是有三個堆疊參數、沒有區域變數的一般 cdecl 函式，序言由編譯器產生（機器碼比對 ALL SAME）。第 1 個參數宣告成 `saved_screen_block_header *`、其餘兩個 uint32，三個都是 32 位元，呼叫者推入的值與宣告型別無關 |
| 00015e7c-00015e8d | src/dialog/dialog.c:35 | 行為相同 | 三個 `PUSH [ESP+0x10]`：每推一個 ESP 減 4，所以依序取到入口 +0xC（stride）、+8（dst）、+4（saved_block），以同樣的順序成為 `fd2_restore_screen_block_from_buffer`（0x4E92C）的第 3、2、1 個參數；`CALL` 後 `ADD ESP,0xC` 由呼叫者清除（cdecl）。src/ 原樣轉傳三個參數，saved_block 以 `(uint32)` 轉成 callee 宣告的 uint32，不改值；不用回傳值，沒有條件、沒有運算 |
| 00015e90-00015e9d | src/dialog/dialog.c:36-37 | 行為相同 | `PUSH [ESP+8]`（ESP 回到入口 −4，即入口 +4 的 saved_block）、`CALL free`（CRT 0x37416）、`ADD ESP,4`、`POP EBX`、無運算元 `RET`（cdecl，呼叫者清除參數，void 沒有回傳值）。src/ `free(saved_block)` 傳同一個指標；沒有全域寫入，副作用只有 callee 寫回目的區與釋放區塊。0x15E94 起的這段結尾在原版另由 fd2_open_char_status_screen（0x17D6A）與 fd2_play_game_over_sequence（0x22EF1）以 JMP 進入，那是它們各自的結尾，不影響本函式的行為 |

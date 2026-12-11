# fd2_restore_portrait_cache_from_tmp

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00029117-00029121 | src/rsrc/rsrc.c:651-653 | 行為相同 | `PUSH 0x18`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的值；`PUSH EBX` 保存接著用來放檔案指標的 EBX。函式沒有參數（入口後不讀任何參數暫存器或入口 ESP 以上的堆疊槽），對應 `void fd2_restore_portrait_cache_from_tmp(void)`；重建版的序言、探測值 0x18 與 EBX 保存相同 |
| 00029122-00029133 | src/rsrc/rsrc.c:655 | 行為相同 | 先推 0x5023B 的 "rb"、再推 0x5023E 的 "FD2.TMP"，`CALL fopen`（0x36FCC），cdecl 由呼叫者 `ADD ESP,8` 清除；回傳的 FILE 指標 `MOV EBX,EAX` 留在 callee-saved 的 EBX，跨過後面的 malloc 與 fread 使用，對應區域變數 `fp`。重建版以字串常值 `"FD2.TMP"`、`"rb"` 寫出，推入順序、字串內容與 EBX 的用法相同。回傳值不檢查，原版也不檢查 |
| 00029136-00029143 | src/rsrc/rsrc.c:656 | 行為相同 | `PUSH 0x32A00`、`CALL malloc`（0x36D16）、`ADD ESP,4`，回傳值 `MOV [0x53A61],EAX` 存進 `data_fd2_portrait_sprite_cache`（dword 全域寫入）；0x32A00 對應 `PORTRAIT_CACHE_SIZE`（classify I:00029136:0）。malloc 的回傳值不檢查 |
| 00029148-00029156 | src/rsrc/rsrc.c:657 | 行為相同 | 由右至左推入 EBX 的 fp、0x32A00（`PORTRAIT_CACHE_SIZE`，I:00029149:0）、1（元素大小，I:0002914e:0）與仍在 EAX 的 malloc 回傳值，`CALL fread`（0x37072）、`ADD ESP,0x10`。目的地是剛存進全域的同一個指標：重建版寫成讀全域 `data_fd2_portrait_sprite_cache`，編譯器沿用 EAX 中剛存入的值，不重讀記憶體，指令相同。fread 的回傳值不使用 |
| 00029159-00029163 | src/rsrc/rsrc.c:658-659 | 行為相同 | `PUSH EBX`、`CALL fclose`（0x37244）、`ADD ESP,4` 關閉 fp；`POP EBX` 還原、`RET` 不清除參數（無參數，cdecl）。整個函式的副作用只有開檔讀檔、配置記憶體與寫入 `data_fd2_portrait_sprite_cache`，沒有迴圈、亂數抽取或其他全域寫入 |

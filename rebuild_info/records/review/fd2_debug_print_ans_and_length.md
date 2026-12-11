# fd2_debug_print_ans_and_length

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016f0b-00016f15 | src/util/misc.c:22-24 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測與 `SUB ESP,0x14`：配置 20 byte 的 `decimal_text[20]`（框架 −0x14 起，佔滿整個區域），沒有其他區域變數；src/ 沒有對應的敘述。函式不讀任何傳入暫存器，唯一的參數在入口 ESP +4（`-3s` 堆疊呼叫） |
| 00016f18-00016f2b | src/util/misc.c:26 | 行為相同 | `sprintf(decimal_text, "%d", value)`：由右至左推入 `value`（0x16F18 `PUSH dword ptr [ESP+0x18]`，`SUB` 後入口 +4 的整個 dword，不做擴展，對應 `int value`）、格式字串位址 0x5014F（內容 `25 64 00`，即 `"%d"`）、緩衝區位址（0x16F21 `LEA EAX,[ESP+0x8]`，兩次推入後即框架 −0x14）；0x16F26 呼叫 sprintf（0x377D9），cdecl 可變參數，0x16F2B `ADD ESP,0xC` 由呼叫者清除 3 個參數。回傳值不用。32 位元有號整數的十進位最長 11 個字元加結尾 0，不超過 20 byte |
| 00016f2e-00016f36 | src/util/misc.c:27 | 行為相同 | `strlen(decimal_text)`：0x16F2E `MOV EAX,ESP`（此時 ESP 即框架 −0x14，緩衝區起點）推入後呼叫 strlen（0x37805），`ADD ESP,0x4` 清除 1 個參數；回傳的長度留在 EAX。strlen 在 printf 的其他參數推入之前先算完，與 src/ 把它寫成最右邊的引數、由右至左求值相同 |
| 00016f39-00016f49 | src/util/misc.c:27 | 行為相同 | `printf(" Ans = %s,   Length = %d\n", decimal_text, strlen(decimal_text))`：由右至左推入 strlen 的回傳值（0x16F39 `PUSH EAX`，整個 dword，對應 `%d`）、緩衝區位址（0x16F3A `LEA EAX,[ESP+0x4]`，一次推入後即框架 −0x14，對應 `%s`）、格式字串位址 0x50152（內容為 `" Ans = %s,   Length = %d\n"` 加結尾 0，`,` 後 3 個空白，逐 byte 讀過）；0x16F44 呼叫 printf（0x36DC1），0x16F49 `ADD ESP,0xC` 清除 3 個參數。回傳值不用 |
| 00016f4c-00016f54 | src/util/misc.c:28-29 | 行為相同 | 0x16F4C 呼叫 getch（0x37821），沒有參數，回傳的鍵碼不用（EAX 之後不被讀取，函式是 void）；`ADD ESP,0x14` 收回緩衝區，`RET` 不清除參數（cdecl，由呼叫者清除）。沒有全域寫入、沒有迴圈；原版沒有任何呼叫者（沒有 CALL 或 fixup 指向 0x16F0B） |

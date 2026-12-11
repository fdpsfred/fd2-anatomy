# fd2_wait_n_bios_ticks

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017aa9-00017ab3 | src/input/input.c:112-114 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；`MOV EDX,[ESP+4]` 把唯一的堆疊參數（cdecl，呼叫者 PUSH 後自行 `ADD ESP,4`，例如 0x105AF-0x105B6）載入 EDX 留給迴圈的比較，src/ 是參數 `uint32 n_ticks`，在迴圈條件轉成 `(int)` 使用 |
| 00017ab7-00017abf | src/input/input.c:116-117 | 行為相同 | `MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 以 16 位元讀 BIOS 資料區的 tick 計數並有號擴展成 32 位元，`MOV [0x53A2C],EAX` 整個寫進 data_fd2_engine_wait_n_bios_ticks_last_seen（fixup 指向 0x53A2C，int32）；src/ 是 `(int32)(int16)BIOS_TICK_WORD` 存進同一個全域（`BIOS_TICK_WORD` 是 `volatile uint16` 讀 0x46C）。這是等待的起點 |
| 00017ac4-00017acc | src/input/input.c:118-120 | 行為相同 | 迴圈每一輪的開頭（0x17ADD 跳回 0x17AC4）：重新載入 0x46C、`MOVSX EAX,word ptr [EAX]` 再讀一次 tick 並有號擴展，`SUB EAX,[0x53A2C]` 以 32 位元減去全域中的起點（讀的是記憶體中的 int32，不是截成 16 位元再減）；src/ 是 `(int)(int16)BIOS_TICK_WORD - data_fd2_engine_wait_n_bios_ticks_last_seen`，兩個運算元都是 32 位元有號值。兩邊都在 -32768..32767，差在 -65535..65535，不會溢位。`do { } while` 至少跑一輪，與原版先算再比的形狀相同 |
| 00017ad2-00017ad6 | src/input/input.c:121-123 | 行為相同 | `TEST EAX,EAX`、`JGE 0x17ADB`：差值有號不小於 0 就跳過；小於 0（tick 的 word 跨過 0x7FFF→0x8000 或 0xFFFF→0 而使有號值變小）時 `ADD EAX,0x10000` 補上 16 位元的值域大小，結果落在 1..0xFFFF。src/ 是 `if (elapsed < 0) elapsed += 0x10000;`，`elapsed` 是 `int`，比較有號。0x10000 是立即數，沒有 fixup |
| 00017adb-00017add | src/input/input.c:124 | 行為相同 | `CMP EAX,EDX`、`JL 0x17AC4`：經過的 tick 數有號小於參數就再轉一輪；src/ 是 `while (elapsed < (int)n_ticks)`，把 `uint32` 參數轉成 `int` 才得到有號比較（建置後是 `JL`，`signedness.py` 沒有列出這個函式）。參數為 0 或有號為負（0x80000000 以上）時只跑一輪就離開 |
| 00017adf-00017ae7 | src/input/input.c:125-126 | 行為相同 | 離開迴圈後 `MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 第三次讀 tick（不沿用 0x17AC9 讀到的值），有號擴展後以 `MOV [0x53A2C],EAX` 寫進 data_fd2_engine_wait_n_bios_ticks_last_seen；src/ 同樣再寫一次 `(int32)(int16)BIOS_TICK_WORD` 而產生第三次讀取，存進同一個全域。函式的寫入只有 0x17ABF 與這一處，都寫同一個全域 |
| 00017aec-00017aec | src/input/input.c:127 | 行為相同 | `RET`，沒有要還原的暫存器，堆疊參數由呼叫者清除；EAX 留著最後讀到的 tick 值，不是刻意設定的回傳值（函式層級判斷），src/ 宣告為 `void` |

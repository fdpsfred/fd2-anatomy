# fd2_dpmi_free_dos_memory

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036255-00036255 | src/util/dpmi.c:87-90 | 行為相同 | `SUB ESP,0x38` 配置兩個 0x1C byte 的 union REGS（輸入在 `[ESP]`、輸出在 `[ESP+0x1C]`），沒有 `CALL __CHK`，與 `#pragma off (check_stack)` 相符。第 1、第 2 個堆疊參數沒有讀取，src/ 同樣不用 |
| 00036258-00036268 | src/util/dpmi.c:92-93 | 原本不同、已由行為修正 commit「src/util/dpmi.c: 行為修正——fd2_dpmi_alloc_dos_memory、fd2_dpmi_free_dos_memory 不再清零輸入 union REGS，6 個 fd2_dpmi_* 的宣告讓 EBX 可改動、util/dpmi.c 以 -4s 編譯（第 83 張）」修正 | 輸入區塊 +0x0（x.eax）寫入 0x101＝`DPMI_FREE_DOS_MEMORY`；第 3 個參數 selector（`[ESP+0x44]`）`AND 0xFFFF` 寫進 +0xC（x.edx）。原版在這之前沒有清零輸入區塊，其餘欄位保持堆疊殘值；src/ 原本先 `memset` 整個區塊，已刪除，現在兩邊都只寫 eax、edx 兩欄 |
| 0003626c-0003627d | src/util/dpmi.c:94 | 行為相同 | 依序推入輸出區塊位址、輸入區塊位址、0x31＝`INT_DPMI`，呼叫 int386（0x36D98，cdecl），`ADD ESP,0xC` 清除。副作用只有這一次 INT 31h；返回後不讀輸出區塊 |
| 00036280-00036283 | src/util/dpmi.c:95 | 行為相同 | 釋放框架後 `RET`，沒有回傳值，不清除參數（cdecl） |

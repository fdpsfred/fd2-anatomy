# fd2_dpmi_alloc_dos_memory

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000361cc-000361d0 | src/util/dpmi.c:52-56 | 行為相同 | `PUSH ESI`、`SUB ESP,0x38` 配置兩個 0x1C byte 的 union REGS（輸入在 `[ESP]`、輸出在 `[ESP+0x1C]`），ESI 是 `ok`；沒有 `CALL __CHK`，與 `#pragma off (check_stack)` 相符。`MOV EBX,[ESP+0x48]` 把第 3 個參數 out_segment 放進 EBX 而不保存 EBX，與原型的 `modify [eax ebx ecx edx]` 相符（cdecl 函式的編譯結果）。重建版的指令與原版逐條相同 |
| 000361d4-000361df | src/util/dpmi.c:58-59 | 原本不同、已由行為修正 commit「src/util/dpmi.c: 行為修正——fd2_dpmi_alloc_dos_memory、fd2_dpmi_free_dos_memory 不再清零輸入 union REGS，6 個 fd2_dpmi_* 的宣告讓 EBX 可改動、util/dpmi.c 以 -4s 編譯（第 83 張）」修正 | 輸入區塊 +0x0（x.eax）寫入 0x100＝`DPMI_ALLOC_DOS_MEMORY`、+0x4（x.ebx）寫入第 1 個參數 paragraphs（`[ESP+0x40]`）。原版在這之前沒有清零輸入區塊，其餘欄位保持堆疊殘值；src/ 原本先 `memset` 整個區塊，已刪除，現在兩邊都只寫 eax、ebx 兩欄 |
| 000361e3-000361f4 | src/util/dpmi.c:60 | 行為相同 | 依序推入輸出區塊位址、輸入區塊位址、0x31＝`INT_DPMI`，呼叫 int386（0x36D98，cdecl），`ADD ESP,0xC` 由呼叫者清除；回傳值不用。副作用只有這一次 INT 31h |
| 000361f7-00036200 | src/util/dpmi.c:61-62 | 行為相同 | 讀輸出區塊 +0x18（x.cflag，`[ESP+0x34]`）與 0 比較：不為 0（配置失敗）時 `XOR ESI,ESI` 令 ok 為 0 並跳到 0x36231；為 0 時 `JZ` 進入成功分支。三個輸出指標在失敗時都不寫入 |
| 00036202-00036209 | src/util/dpmi.c:64 | 行為相同 | 輸出區塊 +0x0（x.eax，段值）左移 16 寫進 `*out_segment`（EBX 指向）：real-mode far pointer，位移 0。32 位元無號運算，高 16 bit 被移出 |
| 0003620b-0003621b | src/util/dpmi.c:65 | 行為相同 | x.eax `AND 0xFFFF` 取段值、左移 4 得線性位址，寫進第 2 個參數 out_linear（`[ESP+0x44]`）指向的位置 |
| 0003621d-0003622a | src/util/dpmi.c:66 | 行為相同 | 輸出區塊 +0xC（x.edx，`[ESP+0x28]`）`AND 0xFFFF` 取 selector，寫進第 4 個參數 out_selector（`[ESP+0x4C]`）指向的位置 |
| 0003622c-0003622c | src/util/dpmi.c:67 | 行為相同 | `MOV ESI,1`：ok 設為 1，順序落到 0x36231 |
| 00036231-00036233 | src/util/dpmi.c:69 | 行為相同 | `TEST ESI,ESI`、`JZ`：ok 為 0 時跳過鎖定 |
| 00036235-0003624b | src/util/dpmi.c:70-72 | 行為相同 | 讀回 `*out_segment` 邏輯右移 12（＝段值 ×16，線性位址）當第 1 個參數；paragraphs 左移 4（×16）加上它再減 1 當第 2 個參數（區域最後一個 byte）。先推第 2 個再推第 1 個，呼叫 fd2_dpmi_lock_region（0x36284），`ADD ESP,0x8` 清除，回傳值不用。32 位元無號運算，溢位時兩邊同樣繞回 |
| 0003624e-00036254 | src/util/dpmi.c:74-75 | 行為相同 | `MOV EAX,ESI` 回傳 ok（配置成功 1、失敗 0，不反映鎖定的結果），釋放框架、`POP ESI`、`RET`，不清除參數（cdecl） |

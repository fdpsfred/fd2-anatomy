# fd2_dpmi_unlock_size

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003632d-00036335 | src/util/dpmi.c:187-189 | 行為相同 | 沒有框架也沒有 `CALL __CHK`（`#pragma off (check_stack)`）。第 1 個參數 base（`[ESP+4]`）加第 2 個參數 size（`[ESP+8]`）得終點，32 位元無號加法，溢位時兩邊同樣繞回；先推入當 callee 的第 2 個參數 |
| 00036336-00036340 | src/util/dpmi.c:189 | 行為相同 | 推入一個值後 `[ESP+8]` 就是 base：經 EBX 推入當第 1 個參數（改寫 EBX 而不保存，與原型的 `modify [eax ebx ecx edx]` 相符），呼叫 fd2_dpmi_unlock_region（0x362F1，cdecl），`ADD ESP,0x8` 清除。重建版的指令與原版逐條相同 |
| 00036343-00036343 | src/util/dpmi.c:189-190 | 行為相同 | `RET`：callee 留在 EAX 的結果原樣回傳，不清除參數（cdecl） |

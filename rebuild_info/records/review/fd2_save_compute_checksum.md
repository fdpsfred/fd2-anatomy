# fd2_save_compute_checksum

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004dbb9-0004dbc1 | src/save/save.c:121-126（組語版）、src/save/save.c:102-108（可攜 C 版） | 行為相同 | 沒有 `__CHK`：`PUSH EBP`／`MOV EBP,ESP` 自建框架，保存 ESI、EDI，`MOV ESI,[EBP+8]` 讀第 1 個堆疊參數（緩衝區位址），`MOV EDI,ESI` 寫入的 EDI 在本體內沒有讀取、到 0x4DBD4 還原（痕跡候選）。cdecl：4 個呼叫者推兩個參數、自己 `ADD ESP,8`。組語版 6 條逐條相同（外層函式定義關掉堆疊探測、不產生框架，`[ebp+8]` 就是第 1 個參數）；C 版 `cursor = (uint8 *)buf` |
| 0004dbc3-0004dbcb | src/save/save.c:127-130（組語版）、src/save/save.c:109-110（可攜 C 版） | 行為相同 | `MOV ECX,[EBP+0xC]` 讀總長度，`SUB ECX,4` 扣掉尾端 uint32 檢查碼欄位的 4 byte（32 位元，無檢查：size 小於等於 4 時環繞成接近 2^32 的次數），`XOR EBX,EBX` 清累加器、`XOR EAX,EAX` 清 EAX 使 LODSB 只寫 AL 後 EAX 即零延伸的 byte。組語版 4 條逐條相同；C 版 `remaining = size - 4`（uint32）、`checksum = 0` |
| 0004dbcd-0004dbd0 | src/save/save.c:131-133（組語版）、src/save/save.c:111-115（可攜 C 版） | 行為相同 | `LODSB` 讀 [ESI] 一個 byte 到 AL、ESI 依方向旗標前進（遊戲中方向旗標恆為清除，前進 1），`ADD EBX,EAX` 以 32 位元自然溢位累加，`LOOP` 先減 ECX 再判斷非 0：迴圈在尾端判斷，次數 size−4，為 0 時跑 2^32 次。組語版 3 條逐條相同；C 版 do-while，`checksum + *cursor`（uint8 零延伸到 uint32）、`remaining - 1` 後判斷 `!= 0`，次數與溢位行為相同。只讀緩衝區、無寫入 |
| 0004dbd2-0004dbd7 | src/save/save.c:134-139、src/save/save.c:142-145（組語版）、src/save/save.c:116（可攜 C 版） | 行為相同 | `MOV EAX,EBX` 以 EAX 回傳和，還原 EDI、ESI、EBP 後 `RET`；EBX 保留和而不還原，header 的 `modify [eax ebx ecx edx]` 讓呼叫者不在 EBX 留值。組語版 `value [eax]`，區段 `modify [eax ebx ecx]` 正好是本體返回時留下改變的暫存器（EDX 沒有被改寫），`RET` 由外層函式定義的結尾產生（組語逐條比對 18 對全部相同）；C 版 `return checksum` |

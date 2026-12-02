# fd2_mark_char_as_dead

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00032975-0003297a | src/battle/btl_turn.c:288-289 | 行為相同 | 編譯器序言 `PUSH 0x4` 加 `CALL __CHK`（0x36CD7）是堆疊探測，CALL 回來時 `__CHK` 已把推入的 4 清掉，ESP 回到入口；沒有暫存器保存，與 C 函式開頭一致 |
| 0003297f-0003298a | src/battle/btl_turn.c:288,290 | 行為相同 | 從入口 [ESP+4] 讀第 1 個堆疊參數 `char_idx`（uint32，32 位元讀取，無擴展）；`MOV EAX,EDX`／`SHL 2`／`ADD`／`SHL 4` 算 idx×0x50，即 `runtime_char` 陣列下標乘元素大小 `RUNTIME_CHAR_SIZE`；無號乘法，乘積只取低 32 位元，與 C 的陣列下標位移相同；呼叫者以 PUSH 傳參、ADD ESP,4 自己清除，與原型宣告的呼叫慣例相符 |
| 0003298d-00032993 | src/battle/btl_turn.c:290 | 行為相同 | 讀 dword 全域 0x53A45 = `data_fd2_battle_runtime_char_array_ptr` 的指標值，對元素 +0x05 做 byte 寫入常數 1：`.flags = CHARFLAG_DEAD`，整個位元組覆寫而不是 OR，其他旗標位元同時清為 0；不改 HP 或其他欄位；唯一的副作用就是這一個 byte 寫入 |
| 00032998 | src/battle/btl_turn.c:291 | 行為相同 | `RET` 不帶清除位元組數，參數由呼叫者清除；回傳型別 void，EAX 內容沒有意義 |

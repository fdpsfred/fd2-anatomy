# fd2_clear_all_chars_acted_flag

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013536-00013540 | src/battle/btl_init.c:435-436 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測與 `PUSH EBX`（保存迴圈本體當暫存用的 EBX），由建置選項與編譯器產生，src/ 沒有對應的敘述；函式沒有參數（入口後不讀 EAX、EDX、EBX、ECX 的入口值，也不讀入口 ESP 以上的堆疊位置），沒有回傳值，重建版的探測量同為 8 |
| 00013541-00013543 | src/battle/btl_init.c:439 | 行為相同 | `XOR EDX,EDX` 是 `char_idx = 0`；`JMP 0x1355B` 直接到迴圈條件，第一次進入不經過本體，人數為 0 或負值時迴圈 0 次、沒有任何寫入 |
| 00013545-00013555 | src/battle/btl_init.c:442-443 | 行為相同 | `MOV EAX,EDX`、`SHL EAX,0x2`、`LEA EBX,[EDX+EAX*1]`、`SHL EBX,0x4` 得 char_idx × 0x50（`RUNTIME_CHAR_SIZE`，`runtime_char` 的元素大小）；`MOV EAX,[0x53A45]` 每圈重新讀一次 data_fd2_battle_runtime_char_array_ptr（重建版目的檔的 fixup 指向同名符號，32 位元讀取）；`AND byte ptr [EBX+EAX+0x5],0x7F` 對第 char_idx 筆 +0x05 的 `flags`（uint8）做位元組寬度的讀改寫，只清位元 7（`CHARFLAG_ACTED` = 0x80，遮罩 0x7F = `~CHARFLAG_ACTED` 的低位元組），其餘位元不變。src/ 的 `flags &= ~CHARFLAG_ACTED` 是同一條位元組 AND；除了這個欄位沒有其他記憶體寫入，沒有呼叫 |
| 0001355a-00013561 | src/battle/btl_init.c:439-441 | 行為相同 | `INC EDX` 是 `char_idx++`；`CMP EDX,dword ptr [0x53BEB]` 每圈重新讀 data_fd2_battle_runtime_char_count（int32，fixup 指向同名符號），`JL 0x13545` 是有號比較，char_idx 小於人數時繼續。src/ 的 char_idx 是 int、人數是 int32，`char_idx < data_fd2_battle_runtime_char_count` 同為有號；迴圈次數是人數（不大於 0 時 0 次），涵蓋陣列中所有隊伍的單位 |
| 00013563-00013564 | src/battle/btl_init.c:445 | 行為相同 | `POP EBX` 還原 0x13540 保存的 EBX，`RET` 不清除參數（沒有參數）；EAX、EDX 留著暫存值，呼叫者不使用（函式是 void） |

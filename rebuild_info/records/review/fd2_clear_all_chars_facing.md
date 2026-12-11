# fd2_clear_all_chars_facing

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000134e4-000134e9 | src/battle/btl_init.c:409-410 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式不讀任何暫存器參數或入口 ESP 以上的堆疊槽（`void` 無參數），不保存暫存器，沒有回傳值 |
| 000134ee-000134f5 | src/battle/btl_init.c:414-415 | 行為相同 | `MOV EAX,[0x53A45]` 以 32 位元讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），是游標 `unit` 的起點；`XOR EDX,EDX` 是 `char_idx = 0`；`JMP 0x134FF` 直接到迴圈條件，第一次進入不經過本體，筆數是 0 或負數時迴圈 0 次、沒有任何寫入 |
| 000134f7-000134fe | src/battle/btl_init.c:417-419 | 行為相同 | `MOV byte ptr [EAX+0x3],0x0` 寫 1 byte 到游標所指元素的 +0x03（`runtime_char.facing`，uint8），值 0 是 `FACING_DOWN`，不碰相鄰欄位；`ADD EAX,0x50` 把游標前進一個 `runtime_char`（`RUNTIME_CHAR_SIZE`），是 `unit++`；`INC EDX` 是 `char_idx++`。每輪只有這一個記憶體寫入，不讀任何旗標或隊伍欄位，所以陣列前 count 筆不分隊伍、死活都被寫入 |
| 000134ff-00013505 | src/battle/btl_init.c:415-416 | 行為相同 | `CMP EDX,dword ptr [0x53BEB]` 每輪重新以 32 位元讀 data_fd2_battle_runtime_char_count（fixup 指向 0x53BEB），`JL 0x134F7` 是有號比較，索引小於筆數才進入本體；src/ 的 `char_idx` 與全域都是 int32，`char_idx < data_fd2_battle_runtime_char_count` 同為有號，邊界相同（索引等於筆數時離開） |
| 00013507-00013511 | src/battle/btl_init.c:421-422 | 行為相同 | `PUSH 0x14` 推入 20 後 `CALL delay`（0x375B2，CRT，參數是等待的毫秒數），`ADD ESP,0x4` 由呼叫者清除 1 個堆疊參數（cdecl，`watcom_abi.md`），回傳值不用；之後 `RET` 不帶清除量。全函式的副作用只有 count 次 1 byte 的面向寫入與這一次 delay，沒有其他全域寫入、I/O 或亂數抽取 |

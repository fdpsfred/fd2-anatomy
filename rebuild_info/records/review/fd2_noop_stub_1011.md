# fd2_noop_stub_1011

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011011-00011018 | src/battle/btl_init.c:249、src/battle/btl_aitg.c:567-568 | 行為相同 | `ADD ESP,0x34` 釋放 0x34 byte 的區域變數，`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX` 還原暫存器，`RET` 不清除參數（cdecl）。這是 fd2_init_runtime_char_for_battle（0x1100B 之後順序落入）與 fd2_ai_walk_to_target_tile（0x14EEB `JMP`）共用的結尾：兩個函式的序言都是保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x34`（0x10C5A-0x10C5E、0x14B82-0x14B86），進入時 ESP 都是各自入口 −0x44；EAX 原樣當進入者的回傳值（前者沒有回傳值，後者在 0x14EE9 放入 0 或 1）。沒有 CALL 指向它，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）。重建版的兩個函式各以自己的框架產生結尾：fd2_init_runtime_char_for_battle 是 `ADD ESP,0x34`、四條 `POP`、`RET`；fd2_ai_walk_to_target_tile 多一個堆疊槽，是 `ADD ESP,0x38`，其餘相同；還原的暫存器與順序都與原版相同 |

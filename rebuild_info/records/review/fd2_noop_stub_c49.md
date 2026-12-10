# fd2_noop_stub_c49

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010c49-00010c4f | src/rsrc/rsrc.c:493-494 | 行為相同 | `ADD ESP,4` 清掉進入者最後一個呼叫的參數，`POP EDI`、`POP ESI`、`POP EBX` 還原暫存器，`RET` 不清除參數（cdecl）。這是框架相同（保存 EBX、ESI、EDI、沒有區域變數）的函式共用的結尾：fd2_load_chapter_portraits_and_dump_tmp 在 0x10C44 的 fclose 之後順序落入，fd2_convert_battle_tiles_to_24px（0x13A3F）、fd2_open_party_status_overview_screen（0x1B418）、fd2_equip_unequip_inventory_menu（0x1C13D）以 `JMP` 進入。EAX 原樣當進入者的回傳值。沒有 CALL 指向它，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版由每個進入者自己的結尾產生，還原的暫存器與順序相同 |

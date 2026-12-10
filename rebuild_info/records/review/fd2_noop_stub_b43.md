# fd2_noop_stub_b43

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010b43-00010b4d | src/rsrc/rsrc.c:423-424、src/spell/spellcin.c | 行為相同 | `ADD ESP,4` 清掉進入者最後一個呼叫的參數，`ADD ESP,8` 釋放 8 byte 的區域變數，`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX` 還原暫存器，`RET` 不清除參數（cdecl）。這是框架相同（保存 EBX、ESI、EDI、EBP 加 8 byte 區域變數）的函式共用的結尾：fd2_load_chapter_battle_data 在 0x10B3E 的呼叫之後順序落入 0x10B43；fd2_play_rising_pre_cast_effect（0x219A8）、fd2_play_variant_b_slide_pre_effect（0x22041）以 `JMP` 進入 0x10B43；第二個入口 0x10B46（跳過 `ADD ESP,4`）另有十多個函式跳入。EAX 原樣當進入者的回傳值。沒有 CALL 指向它，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版的每個進入者以自己的框架產生結尾，還原的暫存器與順序相同 |

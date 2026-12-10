# fd2_noop_stub_1452

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011452-00011459 | src/battle/btl_init.c:353-354 | 行為相同 | `ADD ESP,0x20` 釋放 0x20 byte 的區域變數，`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX` 還原暫存器，`RET` 不清除參數（cdecl）。這是框架相同（保存 EBX、ESI、EDI、EBP 加 0x20 byte 區域變數）的函式共用的結尾：fd2_init_runtime_char_from_base_growth 在 0x1144C 的 `INC` 之後順序落入；fd2_assemble_dialog_frame_layered（0x16B39）、fd2_render_inventory_item_grid（0x186E4）、fd2_animate_spell_projectile_paths（0x1DF7F、0x1E0D6）以跳躍進入 0x11452；fd2_save_runtime_char_to_template（0x1151F）跳進第二個入口 0x11455（跳過 `ADD ESP,0x20`）。EAX 原樣當進入者的回傳值。沒有 CALL 指向它，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版由每個進入者自己的結尾產生，還原的暫存器與順序相同 |

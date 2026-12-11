# fd2_set_runtime_char_evade

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000114fb-00011505 | src/battle/battle.c:721-722、src/battle/battle.c:791-792 | 行為相同 | `MOV word ptr [EDI+0x4E],AX` 把進入者放在 AX 的迴避合計寫入紀錄的 `evade`，`ADD ESP,0x10` 釋放四個 int 合計，`POP EDI`、`POP ESI`、`POP EBX` 還原，`RET` 不清除參數（cdecl）。這是 fd2_recompute_runtime_char_total_stats（0x114F7 之後順序落入，EDI 是名冊紀錄）與 fd2_recalculate_combat_stats（0x1B838 `JMP`，EDI 是戰場單位）共用的結尾，兩者的序言都是保存 EBX、ESI、EDI 後 `SUB ESP,0x10`；fd2_scan_chars_along_line_with_team_filter（0x14B11）與 fd2_grant_spell_to_char（0x1D806）另以 `JMP` 進入 0x114FF，只用釋放框架與 `RET` 的部分。沒有 CALL 指向它，不能獨立宣告，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版由兩個進入者各自的 `rc->evade` 寫入與結尾產生 |

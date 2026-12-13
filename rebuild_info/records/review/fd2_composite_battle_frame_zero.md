# fd2_composite_battle_frame_zero

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022bb7-00022bc5 | src/spell/spelleff.c:424-425、src/anim/aniend.c:437-438 | 行為相同 | 推入 0 呼叫 fd2_composite_battle_frame（0x11CAC，0 = 推進調色盤循環動畫）、`ADD ESP,0x4`，`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`，`RET` 不清除參數（cdecl）。這是 fd2_cast_status_cure_spell 自己的結尾（迴圈在 0x22B49 以 `JGE` 離開時進入，緊接在它的本體之後），fd2_play_chapter_21_hidden_stage_unlock_cinematic 在 0x244B1 以 `JMP` 進入；兩者都保存 EBX、ESI、EDI、EBP 而沒有區域變數，EAX 是 callee 的殘值，兩者都沒有回傳值。0x22BBE 起的 `ADD ESP,4`、四個 `POP` 與 `RET` 另被多個框架相同的函式以跳躍共用（各在自己的紀錄）。沒有 CALL 指向它，進入時沿用進入者的框架，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版由兩個進入者各自以 `fd2_composite_battle_frame(0)` 與自己的結尾產生，還原的暫存器與順序相同 |

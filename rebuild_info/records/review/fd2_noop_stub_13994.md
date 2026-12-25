# fd2_noop_stub_13994

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013994-0001399b | src/field/chtrans.c:173；src/anim/aniend.c:319-320 | 行為相同 | `ADD ESP,0x5C`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`，是兩個函式共用的結尾，沒有 CALL 指向它，src/ 沒有定義（`records/ghidra/no_src.tsv`）。`fd2_cutscene_event_trigger` 在 0x13991 `ADD ESP,4` 之後落入，沒有回傳值；`fd2_title_attract_and_main_menu` 在 0x1FF72 `MOV EAX,EBP` 設好回傳值後由 0x1FF74 `JMP` 進入，結尾不動 EAX。兩者都是 0x5C byte 區域加四個保存的暫存器，進入時 ESP 相同。重建版兩個函式在不同的檔，各自以相同的六條指令結束 |

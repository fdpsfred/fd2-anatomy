# fd2_score_item_candidate_tail_15983

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015983-00015985 | src/battle/btl_aisc.c:223；src/gfx/blitspr.c:222 | 行為相同 | `MOV EAX,EDI` 載入回傳值，`JMP 0x22BBE` 到共用的 `ADD ESP,4`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`；是兩個函式共用的結尾，沒有 CALL 指向它，src/ 沒有定義（`records/ghidra/no_src.tsv`）。`fd2_score_item_candidate` 由 0x158E5、0x15959 兩個 `JGE`（迴圈結束）與 0x15936 `JNZ`（效果代碼不是攻擊類）進入，EDI 是 total_score；`fd2_alloc_and_blit_indexed_sprite_chunk` 由 0x15F7F `JMP` 進入，EDI 是 malloc 傳回的緩衝區位址。兩者都是 4 byte 區域加四個保存的暫存器。重建版前者以自己的 `MOV EAX,EDI` 與相同的六條結尾指令結束；後者 `MOV EAX,EDI` 後跳到同檔 `fd2_blit_indexed_sprite_with_alloc` 的相同六條結尾指令。回傳值與還原的暫存器都相同 |

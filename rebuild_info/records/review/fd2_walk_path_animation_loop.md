# fd2_walk_path_animation_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013488-000134a4 | src/anim/aniwalk.c:447-453 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，推入 EBX、ESI、EDI、EBP 保存；cdecl，三個參數都在堆疊，由呼叫者以 `ADD ESP,0xC` 清除（0x14EC9、0x18A57 之後）。`MOV ESI,[ESP+0x14]` 是入口 +4 的 `char_idx`、`MOV EBP,[ESP+0x18]` 是入口 +8 的 `path_buf`、`MOV EDI,[ESP+0x1C]` 是入口 +0xC 的 `step_count`，都以 32 位元整個讀入；`XOR EBX,EBX` 是 `step_iter = 0`，`JMP` 先到條件 |
| 000134a6-000134a9 | src/anim/aniwalk.c:453 | 行為相同 | `INC EBX` 是 `step_iter++`；`CMP EBX,EDI`／`JGE 0x13180` 是有號比較，src/ 的 `step_iter < (int)step_count` 同為有號：`step_count` 為 0 或 0x80000000 以上（轉成負數）時一步都不走。條件不成立時跳進 fd2_walk_step_left 0x13180 起的 `POP EBP`／`EDI`／`ESI`／`EBX` 加 `RET` 共用尾段（此時 ESP 為入口 −0x10，與尾段的四個 POP 相符），是編譯器合併相同結尾的結果，src/ 的迴圈結束後就是函式結尾，沒有回傳值 |
| 000134af-000134af | src/anim/aniwalk.c:454-457 | 行為相同 | `MOVZX EAX,byte ptr [EBX+EBP]` 以零擴展讀 `path_buf` 起第 `step_iter` 個 byte，src/ 的 `(uint32)*(uint8 *)(path_buf + step_iter)` 相同（位址是 32 位元加法，不檢查範圍）；寫成另一個 `const uint8 *` 區域變數會編出不同的指令，所以保留在參數上做位址運算，註解附上 0x134AF |
| 000134b3-000134c0 | src/anim/aniwalk.c:458-459 | 行為相同 | `TEST EAX,EAX`／`JNZ` 是 `step_dir == FACING_DOWN`（0）；相等時 `PUSH ESI`、`CALL 0x12EAA`（fd2_walk_step_down，cdecl，引數原樣是 `char_idx`），在 0x134BD 共用的 `ADD ESP,0x4` 清除，`JMP 0x134A6` 回到遞增 |
| 000134c2-000134cd | src/anim/aniwalk.c:460-461 | 行為相同 | `CMP EAX,0x1`／`JNZ` 是 `step_dir == FACING_LEFT`（1）；相等時 `PUSH ESI`、`CALL 0x1300D`（fd2_walk_step_left），`JMP 0x134BD` 到共用的清除與迴圈遞增 |
| 000134cf-000134da | src/anim/aniwalk.c:462-463 | 行為相同 | `CMP EAX,0x2`／`JNZ` 是 `step_dir == FACING_UP`（2）；相等時 `PUSH ESI`、`CALL 0x13185`（fd2_walk_step_up），`JMP 0x134BD` |
| 000134dc-000134e2 | src/anim/aniwalk.c:464-468 | 行為相同 | 其餘的值（3 即 `FACING_RIGHT`，以及 3 以上的任何值）`PUSH ESI`、`CALL 0x13315`（fd2_walk_step_right），`JMP 0x134BD`；src/ 的 `else` 同樣把 3 以上都分派給 fd2_walk_step_right。每一步正好呼叫一個 fd2_walk_step_*，迴圈次數就是 `step_count`（非負時），本身沒有全域寫入、I/O 或亂數抽取 |

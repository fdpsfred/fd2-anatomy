# fd2_kill_runtime_chars_from_index_to_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035bba-00035bc4 | src/battle/btl_turn.c:1100-1102 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `char_idx`（EDX）在暫存器，沒有堆疊上的區域變數 |
| 00035bc5-00035bc9 | src/battle/btl_turn.c:1100,1104 | 行為相同 | `MOV EDX,[ESP+0x8]` 以 32 位元讀第 1 個堆疊參數 `start_char_idx`（`PUSH EBX` 後的 +8 即入口 ESP+4，cdecl，由呼叫者以 `ADD ESP,4` 清除）當 `char_idx` 的初值；`JMP 0x35BE3` 直接到迴圈條件，第一次進入前先比較，起始索引不小於角色總數時迴圈 0 次 |
| 00035bcb-00035be2 | src/battle/btl_turn.c:1104,1106 | 行為相同 | `MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EAX,EDX`、`SHL EAX,0x4` 把索引乘上 0x50（`sizeof(runtime_char)`），32 位元乘法；每一圈都以 `MOV EBX,[0x53A45]` 重讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），src/ 每圈都經全域指標索引相同；`MOV word ptr [EBX+EAX+0x40],0x0` 以 word 把 `hp_current`（+0x40，uint16）寫成 0，只寫這一個欄位，不動死亡旗標；`INC EDX` 是 `char_idx++` |
| 00035be3-00035be9 | src/battle/btl_turn.c:1105 | 行為相同 | `CMP EDX,[0x53BEB]`、`JL 0x35BCB` 每圈重讀 data_fd2_battle_runtime_char_count（fixup 指向 0x53BEB）並做有號比較；src/ 的 `char_idx`、`start_char_idx` 與該全域都是 `int32`，`char_idx < data_fd2_battle_runtime_char_count` 同為有號。負的起始索引會從負的槽開始寫，原版相同、src/ 也不檢查（呼叫者只傳 0x10、0x12、0x14） |
| 00035beb-00035bf1 | src/battle/btl_turn.c:1108-1109 | 行為相同 | 迴圈結束後不論清了幾個角色都 `CALL 0x1DB65`（fd2_play_death_animation_and_mark_dead，無參數）一次；`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`），沒有回傳值，EAX 是 callee 留下的值，src/ 宣告成 `void`。全函式的副作用只有 HP 的寫入與這次呼叫，沒有其他全域寫入、I/O 與亂數抽取 |

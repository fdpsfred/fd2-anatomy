# fd2_chapter_02_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000206c5-000206cf | src/field/chpost.c:24-28 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器（cdecl，`watcom_abi.md`），沒有 `SUB ESP`：唯一的區域變數 `i` 在 EDX。參數 `event_arg` 是呼叫者推入、`ADD ESP,4` 清除的堆疊參數（0x51B19 表的呼叫點 0x1197B、0x1A94D、0x1D8A0），本體不讀入口 ESP 以上的堆疊槽，也不讀 EAX、EDX、ECX 的入口值，與 src/ 的 `(void)event_arg` 一致 |
| 000206d0-000206d0 | src/field/chpost.c:30 | 行為相同 | `CALL 0x205BE` 呼叫 fd2_check_battle_end_condition，沒有推入參數、呼叫後沒有清除，與它無參數的原型一致；回傳值不使用。它寫下預設的戰鬥結束碼 |
| 000206d5-000206e0 | src/field/chpost.c:34 | 行為相同 | `MOV EDX,0x5` 是 `i = 5`；`JMP 0x206DD` 直接到條件，第一次進入不經過遞增；`INC EDX`（0x206DC）是 `i++`；`CMP EDX,0xB`、`JGE 0x206FB` 是有號比較 `i < 0xb`（`i` 是 int），寫的常數就是 0xB（`original_compiler.md` 的 `x < N` 列）。索引依序是 5 到 10，本體最多執行 6 次，不會是 0 次 |
| 000206e2-000206f7 | src/field/chpost.c:35-36 | 行為相同 | `MOV EAX,EDX`、`SHL EAX,2`、`LEA EBX,[EDX+EAX]`、`SHL EBX,4` 算出 i×0x50（`sizeof(runtime_char)`）；`MOV EAX,[0x53A45]` 每次迭代重新讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向該全域）；`TEST byte [EBX+EAX+5],1` 測 `runtime_char.flags`（+0x05，uint8）的位元 0（`CHARFLAG_DEAD`）。src/ 的遮罩寫成 `(int)CHARFLAG_DEAD` 才產生 `TEST byte [mem], imm`（`original_compiler.md` 的 `TEST byte [mem], imm` 列）；`JZ 0x20705` 在位元 0 為 0（角色存活）時直接跳到結尾返回，不寫結束碼，對應 `return` |
| 000206f9-000206f9 | src/field/chpost.c:34 | 行為相同 | `JMP 0x206DC` 回到 `i++`，繼續檢查下一個角色槽 |
| 000206fb-000206fb | src/field/chpost.c:39 | 行為相同 | 只有迴圈從條件 `i < 0xb` 不成立離開（索引 5 到 10 的角色都帶死亡旗標）才到這裡；`MOV dword [0x53ECC],0x1` 寫 32 位元的 `data_fd2_battle_end_code`（uint32，fixup 指向該全域）為 `BATTLE_END_DEFEAT`（1），覆蓋 fd2_check_battle_end_condition 寫下的值 |
| 00020705-00020706 | src/field/chpost.c:40 | 行為相同 | `POP EBX` 恢復被呼叫者保存的暫存器，`RET` 不帶清除量（呼叫者清除參數）；函式是 `void`，不設定 EAX 作為回傳值。迴圈中提早返回與迴圈結束後都經過這裡 |

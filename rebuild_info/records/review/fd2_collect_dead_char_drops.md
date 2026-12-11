# fd2_collect_dead_char_drops

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b653-0001b65f | src/battle/btl_turn.c:385-389 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `i`（EBX）、`count`（ESI）、`unit`（EAX）與參數（EDI）都在暫存器，沒有堆疊上的區域變數 |
| 0001b660-0001b664 | src/battle/btl_turn.c:385,391 | 行為相同 | `MOV EDI,[ESP+0x10]` 以 32 位元讀第 1 個堆疊參數（三次 PUSH 後的 +0x10 即入口 ESP+4，cdecl，由呼叫者清除），是 `out_buffer`，整個函式不改它；`XOR ESI,ESI` 是 `count = 0` |
| 0001b666-0001b668 | src/battle/btl_turn.c:392 | 行為相同 | `XOR EBX,EBX` 是 `i = 0`；`JMP 0x1B66B` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001b66a-0001b66a | src/battle/btl_turn.c:392 | 行為相同 | `INC EBX` 是 `i++`；三個跳過（0x1B689、0x1B692、0x1B69A）與收完一筆之後（0x1B6B5）都跳來這裡，所以每個角色不論收或不收索引都只前進一次。遞增排在條件之前、本體之後無條件跳回遞增，是本體有 `continue` 的 `for` 的排列（`original_compiler.md`「比較、遮罩、常數與迴圈」） |
| 0001b66b-0001b671 | src/battle/btl_turn.c:392,411 | 行為相同 | `CMP EBX,[0x53BEB]` 每輪重新以 32 位元讀 data_fd2_battle_runtime_char_count（fixup 指向 0x53BEB），`JGE 0x1B64D` 是有號比較，i 不小於角色總數就離開；src/ 的 `i` 是 int、全域是 int32，`i < data_fd2_battle_runtime_char_count` 同為有號。總數是 0 或負數時迴圈 0 次，回傳 0、沒有任何寫入。離開時跳到 0x1B64D 的結尾：`MOV EAX,ESI`（回傳 `count`，int）、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`）；這五條指令位在前一個函式 fd2_count_active_chars_for_team_filter 的本體內，是編譯器合併相同結尾的結果，本函式自己沒有結尾。重建版的這五條指令位在本函式自己的結尾（目的檔中本函式位移 0x64），`JGE` 跳到那裡；同一個檔中 fd2_count_active_chars_for_team_filter 與 fd2_collect_pending_death_drops 反過來跳進這組結尾，執行的指令序列與原版相同 |
| 0001b673-0001b683 | src/battle/btl_turn.c:393 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,0x2`、`ADD EAX,EBX`、`SHL EAX,0x4` 把索引乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定）；`MOV EDX,[0x53A45]` 每輪重新以 32 位元讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`ADD EAX,EDX` 得第 i 個角色的位址，是 `unit = &data_fd2_battle_runtime_char_array_ptr[i]`。不檢查指標是不是 0，src/ 也不檢查 |
| 0001b685-0001b689 | src/battle/btl_turn.c:396-398 | 行為相同 | `TEST byte ptr [EAX+0x5],0x1` 以 1 byte 讀 `runtime_char.flags`（+0x05），遮罩是 `CHARFLAG_DEAD`（0x01）；`JNZ 0x1B66A`：已設就跳過這個角色。src/ 寫成 `unit->flags & (int)CHARFLAG_DEAD` 才是直接對記憶體位元組的 `TEST`（`src_conventions.md`「列舉、旗標與常數」）。只讀不寫 |
| 0001b68b-0001b692 | src/battle/btl_turn.c:399-401 | 行為相同 | `MOVZX EDX,byte ptr [EAX+0x31]` 以零擴展讀 `runtime_char.drop.kind`（+0x31，uint8），`CMP EDX,0x3`、`JNZ 0x1B66A`：不等於 `DROP_DIALOG`（3）就跳過；相等比較不分號性 |
| 0001b694-0001b69a | src/battle/btl_turn.c:404-406 | 行為相同 | `MOVZX EDX,word ptr [EAX+0x40]` 以零擴展讀 `runtime_char.hp_current`（+0x40，uint16），`TEST EDX,EDX`、`JG 0x1B66A`：零擴展後的值不會是負數，有號的「大於 0」等於「不是 0」，HP 不是 0 就跳過，只有 HP 為 0 的角色往下走。src/ 的 `unit->hp_current > 0` 把 uint16 提升成 int 再比，同為有號的 `JG` |
| 0001b69c-0001b6b1 | src/battle/btl_turn.c:407-408 | 行為相同 | 由右至左推入 memmove 的三個參數：`PUSH 0x3` 是長度 `sizeof(drop_record)`（3，`ASSERT_SIZE` 固定）；`ADD EAX,0x31`、`PUSH EAX` 是來源 `&unit->drop`（`offsetof(runtime_char, drop)` = 0x31）；`MOV EAX,ESI`、`SHL EAX,0x2`、`SUB EAX,ESI`、`ADD EAX,EDI`、`PUSH EAX` 是目的 `out_buffer + count × 3`，即 `(drop_record *)out_buffer + count`。`CALL 0x373C4` 是 CRT 的 memmove（cdecl），`ADD ESP,0xc` 由呼叫者清除三個參數，回傳值不用。寫入輸出緩衝區第 count 筆的 3 byte（kind 與 param 原樣複製），不檢查緩衝區大小；角色本身不被改寫 |
| 0001b6b4-0001b6b5 | src/battle/btl_turn.c:409-410 | 行為相同 | `INC ESI` 是 `count++`；`JMP 0x1B66A` 回到遞增。全函式的副作用只有對輸出緩衝區的 count × 3 byte 寫入，不寫全域、沒有 I/O 與亂數抽取 |

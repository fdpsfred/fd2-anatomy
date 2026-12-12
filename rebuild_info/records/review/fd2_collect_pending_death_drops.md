# fd2_collect_pending_death_drops

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b6b7-0001b6c3 | src/battle/btl_turn.c:494-498 | 行為相同 | 編譯器序言：`PUSH 0x1C`、`CALL` 0x36CD7 `__CHK` 的堆疊探測，接著 `PUSH EBX`／`PUSH ESI`／`PUSH EDI` 保存本體使用的三個暫存器；由建置選項與編譯器產生，src/ 沒有對應的敘述。重建版的探測量同為 0x1C、保存的暫存器與順序相同。函式不讀 EAX、EDX、EBX、ECX 的入口值，唯一的輸入是入口 ESP+4 的一個堆疊參數，與 `int (uint32 out_buffer)` 相符 |
| 0001b6c4-0001b6c4 | src/battle/btl_turn.c:494 | 行為相同 | `MOV EDI,dword ptr [ESP+0x10]`：三次 PUSH 之後 [ESP+0x10] 是入口 ESP+4，即第 1 個堆疊參數 `out_buffer`（32 位元），載入 EDI 後整個函式不再改寫 |
| 0001b6c8-0001b6cc | src/battle/btl_turn.c:500-504 | 行為相同 | `XOR ESI,ESI` 是 `drop_count = 0`、`XOR EBX,EBX` 是 `char_idx = 0`；`JMP 0x1B6CF` 直接到迴圈測試，第一次進入不經過遞增，人數為 0 或負值時本體 0 次、沒有任何寫入，回傳 0 |
| 0001b6ce-0001b6d5 | src/battle/btl_turn.c:504-506,521 | 行為相同 | `INC EBX` 是 `char_idx++`（排在測試之前，三個 `continue` 與本體結尾都跳回這裡）；`CMP EBX,dword ptr [0x53BEB]` 每圈重新以 32 位元讀 `data_fd2_battle_runtime_char_count`（int32，重建版目的檔的 fixup 指向同名符號），`JGE 0x1B64D` 是有號比較，char_idx 不小於人數時離開迴圈。src/ 的 char_idx 是 int、人數是 int32，`char_idx < 人數` 同為有號。離開時跳到 0x1B64D：fd2_count_active_chars_for_team_filter 本體內的共用尾段 `MOV EAX,ESI`／`POP EDI`／`POP ESI`／`POP EBX`／`RET`（編譯器合併相同結尾），即 `return drop_count`、還原三個暫存器、不清除參數（cdecl，由呼叫者清）。src/ 同樣把 fd2_count_active_chars_for_team_filter 定義在 fd2_collect_dead_char_drops 與本函式之前，重建版同樣只有一條 `JGE`，跳進它本體末端的同一組五條指令，與原版相同 |
| 0001b6db-0001b6eb | src/battle/btl_turn.c:507 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,0x2`、`ADD EAX,EBX`、`SHL EAX,0x4` 得 char_idx × 0x50（`runtime_char` 的元素大小，header 的 `ASSERT_SIZE` 固定）；`MOV EDX,dword ptr [0x53A45]` 每圈重新讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向同名符號），`ADD EAX,EDX` 得第 char_idx 筆的位址，即 `unit = &data_fd2_battle_runtime_char_array_ptr[char_idx]`；不寫記憶體 |
| 0001b6ed-0001b6f1 | src/battle/btl_turn.c:508-510 | 行為相同 | `TEST byte ptr [EAX+0x5],0x1`：位元組寬度讀 +0x05 `flags`，遮罩 1 是 `CHARFLAG_DEAD`；`JNZ 0x1B6CE` 位元已設時跳回遞增，即 `continue`。src/ 寫成 `(int)CHARFLAG_DEAD` 才編成這條位元組 `TEST`（`src_conventions.md`），只讀不寫 |
| 0001b6f3-0001b6fd | src/battle/btl_turn.c:511-513 | 行為相同 | `MOVZX EDX,byte ptr [EAX+0x31]` 無號擴展 +0x31 `drop.kind`（uint8）；`CMP EDX,0xFF`／`JZ 0x1B6CE`：等於 `DROP_NONE`（0xFF）時 `continue`。相等比較沒有號性問題，位元組無號擴展後值域 0～0xFF，與 src/ 的 `uint8 == DROP_NONE` 相同 |
| 0001b6ff-0001b705 | src/battle/btl_turn.c:514-516 | 行為相同 | `MOVZX EDX,word ptr [EAX+0x40]` 無號擴展 +0x40 `hp_current`（uint16，16 位元讀取）；`TEST EDX,EDX`／`JG 0x1B6CE`：有號大於 0 時 `continue`。無號擴展後值域 0～0xFFFF，有號大於 0 等於「不為 0」，所以只有 `hp_current` 為 0 的單位繼續往下；src/ 的 `unit->hp_current > 0` 編成同樣的 `TEST`／`JG` |
| 0001b707-0001b71c | src/battle/btl_turn.c:517-518 | 行為相同 | cdecl 由右至左推入 memmove 的三個參數：`PUSH 0x3` 是長度 `sizeof(drop_record)`（3）；`ADD EAX,0x31`／`PUSH EAX` 是來源 `&unit->drop`（+0x31，EAX 之後不再當單位指標用）；`MOV EAX,ESI`、`SHL EAX,0x2`、`SUB EAX,ESI`、`ADD EAX,EDI`／`PUSH EAX` 是目的 `out_buffer + drop_count × 3`（32 位元加法，溢位時迴繞，src/ 的 `uint32 + int` 相同）。`CALL 0x373C4` 是 CRT 的 memmove（重建版 fixup 指向 `memmove`），`ADD ESP,0xC` 由呼叫者清除三個參數，回傳值不使用。副作用只有寫入呼叫者緩衝區的第 drop_count 筆 3 byte；單位陣列與全域都不寫 |
| 0001b71f-0001b720 | src/battle/btl_turn.c:519-520 | 行為相同 | `INC ESI` 是 `drop_count++`；`JMP 0x1B6CE` 回到遞增 `char_idx++` 再測試。迴圈次數是人數（不大於 0 時 0 次），每圈人數與陣列指標都重新讀取；memmove 不改這兩個全域，結果與讀一次相同 |

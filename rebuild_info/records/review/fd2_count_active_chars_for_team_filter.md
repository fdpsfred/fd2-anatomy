# fd2_count_active_chars_for_team_filter

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b5f1-0001b5fd | src/battle/btl_turn.c:398-402 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL 0x36CD7`（`__CHK`）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存本體用到的三個被呼叫者保存暫存器，沒有 `SUB ESP`：src/ 的 `i`（EBX）、`count`（ESI）、`unit`（EAX）與參數（EDI）都在暫存器。函式不讀 EAX、EDX、EBX、ECX 的入口值，唯一的輸入是入口 ESP+4 的堆疊參數，與 `int (uint32 team)` 相符 |
| 0001b5fe-0001b602 | src/battle/btl_turn.c:398,404 | 行為相同 | `MOV EDI,[ESP+0x10]`：三次 PUSH 之後的 +0x10 是入口 ESP+4，以 32 位元讀第 1 個堆疊參數 `team`（cdecl，由呼叫者清除），整個函式不改它；`XOR ESI,ESI` 是 `count = 0` |
| 0001b604-0001b606 | src/battle/btl_turn.c:405 | 行為相同 | `XOR EBX,EBX` 是 `i = 0`；`JMP 0x1B609` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001b608-0001b608 | src/battle/btl_turn.c:405 | 行為相同 | `INC EBX` 是 `i++`；三個 `continue`（0x1B629、0x1B632、0x1B63B）、已死亡時（0x1B648）與計入之後（0x1B64B）都跳回這裡，每個單位索引只前進一次。遞增排在條件之前、本體之後無條件跳回遞增，是本體有 `continue` 的 `for` 的排列（`original_compiler.md`「比較、遮罩、常數與迴圈」） |
| 0001b609-0001b60f | src/battle/btl_turn.c:405,420 | 行為相同 | `CMP EBX,[0x53BEB]` 每圈重新以 32 位元讀 `data_fd2_battle_runtime_char_count`（int32，fixup 指向同名符號），`JGE 0x1B64D` 是有號比較，`i` 不小於人數就離開；src/ 的 `i` 是 int、人數是 int32，`i < data_fd2_battle_runtime_char_count` 同為有號。人數為 0 或負數時迴圈 0 次，回傳 0、不呼叫任何函式 |
| 0001b611-0001b621 | src/battle/btl_turn.c:406 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,0x2`、`LEA EDX,[EBX+EAX*1]`、`SHL EDX,0x4` 得 i × 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定）；`MOV EAX,[0x53A45]` 每圈重新讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向同名符號），`ADD EAX,EDX` 得第 i 個單位的位址，即 `unit = &data_fd2_battle_runtime_char_array_ptr[i]`。不檢查指標是否為 0，src/ 也不檢查 |
| 0001b623-0001b629 | src/battle/btl_turn.c:407-409 | 行為相同 | `MOVZX EDX,byte ptr [EAX+0x6]` 零擴展讀 `runtime_char.team`（+0x06，uint8），`CMP EDX,EDI`、`JNZ 0x1B608`：與參數不相等就 `continue`。src/ 的 `unit->team != team` 把 uint8 提升後與 uint32 比，相等比較不分號性；參數大於 0xFF 時兩邊都永不相等、回傳 0 |
| 0001b62b-0001b632 | src/battle/btl_turn.c:410-412 | 行為相同 | `MOVZX EDX,byte ptr [EAX+0x7]` 零擴展讀 `runtime_char.form_id`（+0x07，uint8），`CMP EDX,0x79`、`JZ 0x1B608`：是 `UNIT_SWAMP_MONSTER`（0x79）就 `continue`，不計入人數 |
| 0001b634-0001b63b | src/battle/btl_turn.c:413-415 | 行為相同 | `MOVZX EAX,byte ptr [EAX+0x1F]` 零擴展讀 `runtime_char.race_id`（+0x1F，uint8，覆寫 EAX；之後不再用單位指標），`CMP EAX,0xA`、`JZ 0x1B608`：種族是 `RACE_DRAGON`（0x0A）就 `continue`，龍不計入人數 |
| 0001b63d-0001b648 | src/battle/btl_turn.c:416 | 行為相同 | `PUSH EBX`、`CALL 0x3453E`（fd2_check_char_is_dead，fixup 指向同名符號）以 cdecl 傳入索引 `i`（src/ 轉成 uint32，位元相同），`ADD ESP,0x4` 由呼叫者清除；`TEST EAX,EAX`、`JNZ 0x1B608`：回傳非 0（已死亡）就不計入，即 `if (!fd2_check_char_is_dead((uint32)i))`。callee 只讀單位資料，這裡沒有其他副作用 |
| 0001b64a-0001b64b | src/battle/btl_turn.c:417 | 行為相同 | `INC ESI` 是 `count++`；`JMP 0x1B608` 回到遞增。全函式不寫記憶體、沒有 I/O 與亂數抽取 |
| 0001b64d-0001b652 | src/battle/btl_turn.c:420-421 | 行為相同 | `MOV EAX,ESI` 是 `return count`（int），`POP EDI`、`POP ESI`、`POP EBX` 還原暫存器，`RET` 不帶清除量（cdecl，`watcom_abi.md`）。這組結尾也是 fd2_collect_dead_char_drops（0x1B671）與 fd2_collect_pending_death_drops（0x1B6D5）以 `JGE` 跳入的共用結尾；src/ 把本函式定義在那兩個函式之前，重建版的共用結尾同樣落在本函式 |

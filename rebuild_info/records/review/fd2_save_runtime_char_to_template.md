# fd2_save_runtime_char_to_template

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011506-00011513 | src/save/save.c:34-39 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，重建版的探測量同為 0x20；`PUSH EBX`、`ESI`、`EDI`、`EBP` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `unit_idx`（EBP）、`roster_idx`（ESI）、`unit`（EDI）、`roster_entry`（EBX）都在暫存器。沒有參數，進入時不讀任何堆疊參數槽，原型 `void (void)` 相同 |
| 00011514-00011516 | src/save/save.c:41 | 行為相同 | `XOR EBP,EBP` 是 `unit_idx = 0`；`JMP 0x11519` 直接到外層迴圈條件，第一次進入不經過遞增 |
| 00011518-00011518 | src/save/save.c:41 | 行為相同 | `INC EBP` 是 `unit_idx++`；只有內層迴圈結束（0x11542 `JGE`）時跳來這裡，每個戰場角色只前進一次 |
| 00011519-0001151f | src/save/save.c:41 | 行為相同 | `CMP EBP,[0x53BEB]` 每次重讀 32 位元的 data_fd2_battle_runtime_char_count（fixup 指向 0x53BEB），`JGE` 是有號比較，src/ 的 `int` 索引對 `int32` 全域相同；角色總數為 0 或負時一次都不進入。離開時 `JGE 0x11455` 跳進前一個函式 fd2_noop_stub_1452 本體中的 `POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 尾段，是編譯器合併相同結尾的結果（`original_compiler.md`「原版的指令對應的寫法」）；重建版把同一串 POP 與 `RET` 放在函式自己的結尾，還原的暫存器與返回相同，沒有回傳值 |
| 00011525-00011535 | src/save/save.c:42 | 行為相同 | `MOV EAX,EBP`、`SHL EAX,0x2`、`ADD EAX,EBP`、`SHL EAX,0x4` 把索引乘 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），32 位元乘法；`MOV EDI,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`ADD EDI,EAX` 得 `unit = &data_fd2_battle_runtime_char_array_ptr[unit_idx]`。每個外層迴圈讀一次指標，src/ 在相同位置讀 |
| 00011537-00011539 | src/save/save.c:44 | 行為相同 | `XOR ESI,ESI` 是 `roster_idx = 0`；`JMP 0x1153C` 直接到內層迴圈條件。內層迴圈本體有 `continue`，所以先跳到測試、遞增排在測試之前（`original_compiler.md` 對照表），src/ 的兩個 `continue` 重現這個排列 |
| 0001153b-0001153b | src/save/save.c:45 | 行為相同 | `INC ESI` 是 `roster_idx++`；char_id 不相等（0x1155F）、索爾已死（0x11570）與處理完一筆（0x115B4）三處都跳來這裡 |
| 0001153c-00011542 | src/save/save.c:44 | 行為相同 | `CMP ESI,[0x53BFB]` 每次重讀 32 位元的 data_fd2_shared_menu_party_member_count（fixup 指向 0x53BFB），`JGE 0x11518` 是有號比較，src/ 的 `int` 索引對 `int32` 全域相同；名冊人數為 0 時內層一次都不進入，直接遞增外層 |
| 00011544-00011553 | src/save/save.c:46-47 | 行為相同 | `MOV EBX,ESI`、`SHL EBX,0x2`、`ADD EBX,ESI`、`SHL EBX,0x4` 把名冊索引乘 0x50；`MOV EAX,[0x53BF7]` 讀 data_fd2_shared_menu_party_roster_buffer_ptr（fixup 指向 0x53BF7，`uint32` 全域），`ADD EBX,EAX` 得 `roster_entry`，名冊每筆是 `runtime_char` 版面。重建版編成 `ADD EBX,[0x53BF7]` 一條指令，讀同一個全域一次、結果相同，只是不經 EAX；EAX 在 0x11555 前被覆寫，不影響之後的值 |
| 00011555-0001155f | src/save/save.c:49-51 | 行為相同 | `MOVZX EAX,byte ptr [EDI+0x8]` 讀 `unit->char_id`、`MOVZX EDX,byte ptr [EBX+0x8]` 讀 `roster_entry->char_id`，兩個都零擴展後 `CMP`，`JNZ 0x1153B` 在不相等時看下一筆名冊。重建版的兩個暫存器對調（EDX 放 `unit->char_id`、EAX 放 `roster_entry->char_id`），讀的位置、寬度與比較相同 |
| 00011561-00011570 | src/save/save.c:52-55 | 行為相同 | `TEST EDX,EDX` 測的是剛讀出的名冊 char_id（等於戰場角色的 char_id），`JNZ 0x11572` 在不是 0（`CHAR_SOL`，索爾）時直接寫回；是 0 時 `PUSH EBP`、`CALL 0x3453E`（fd2_check_char_is_dead）以戰場陣列索引為唯一的堆疊參數（cdecl，`ADD ESP,0x4` 由呼叫者清除，`watcom_abi.md`），`TEST EAX,EAX` 以 32 位元看回傳值，非 0 時 `JNZ 0x1153B` 跳過這筆名冊、不寫回。src/ 的 `&&` 只在 char_id 是 `CHAR_SOL` 時呼叫，與原版同樣只在這時呼叫；重建版以 EAX 做 `TEST`（暫存器對調，見上一段） |
| 00011572-0001157b | src/save/save.c:56 | 行為相同 | `PUSH 0x50`、`PUSH EDI`、`PUSH EBX`、`CALL 0x373C4`（memmove），參數由右到左是長度 `RUNTIME_CHAR_SIZE`（0x50）、來源 `unit`、目的 `roster_entry`，`ADD ESP,0xc` 由呼叫者清除；整筆 0x50 byte 複製，回傳值不用 |
| 0001157e-0001158b | src/save/save.c:57 | 行為相同 | `PUSH 0x6`、`PUSH 0x0`、`LEA EAX,[EBX+0x22]`、`PUSH EAX`、`CALL 0x375C0`（memset）：清除 `roster_entry->status_turns`（+0x22 起、`sizeof` 等於 `STATUS_SLOT_COUNT` 的 6 byte，AP／DP／DX 上升與毒、麻痺、封咒的全部 6 項），`ADD ESP,0xc` 由呼叫者清除 |
| 0001158e-00011599 | src/save/save.c:58-59 | 行為相同 | `AND byte ptr [EBX+0x5],0x1` 就地以 byte 讀改寫 `roster_entry->flags`，只保留 `CHARFLAG_DEAD`（0x01）；`MOVZX EAX,byte ptr [EBX+0x5]` 重讀遮罩後的值，`CMP EAX,0x1`、`JZ 0x115A3` 在等於 `CHARFLAG_DEAD`（已死）時跳過 HP 回滿。src/ 的 `flags != CHARFLAG_DEAD` 是 `uint8` 與非零常數比較，編成同樣的 `MOVZX`／`CMP`（`original_compiler.md` 對照表第一列） |
| 0001159b-0001159f | src/save/save.c:60 | 行為相同 | `MOV AX,word ptr [EBX+0x42]`、`MOV word ptr [EBX+0x40],AX`：未死亡時 `hp_current = hp_max`，16 位元搬移，沒有擴展 |
| 000115a3-000115a7 | src/save/save.c:62 | 行為相同 | `MOV AX,word ptr [EBX+0x46]`、`MOV word ptr [EBX+0x44],AX`：不論死活 `mp_current = mp_max`，16 位元搬移 |
| 000115ab-000115b4 | src/save/save.c:63-64 | 行為相同 | `PUSH ESI`、`CALL 0x1145A`（fd2_recompute_runtime_char_total_stats）以名冊索引為唯一的堆疊參數，`ADD ESP,0x4` 由呼叫者清除；`JMP 0x1153B` 回到內層遞增，同一個戰場角色繼續與其餘名冊筆比對（不在找到一筆後跳出），src/ 的內層迴圈同樣繼續。全函式的副作用只有名冊筆的寫入與兩個 callee，不寫全域、沒有 I/O 與亂數抽取 |

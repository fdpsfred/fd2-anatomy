# fd2_find_char_by_id_or_template

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012c60-00012c6c | src/battle/btl_turn.c:150-153 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存本體用到的三個被呼叫者保存暫存器，沒有 `SUB ESP`：`idx`（ESI）、`record`（EBX）與參數（EDI）都在暫存器。重建版的探測量同為 0x14，保存的暫存器與順序相同 |
| 00012c6d-00012c6d | src/battle/btl_turn.c:150 | 行為相同 | `MOV EDI,[ESP+0x10]`：三次 PUSH 後 [ESP+0x10] 是入口 ESP+4，即第 1 個堆疊參數 `char_id`（uint32，cdecl，由呼叫者清除，`watcom_abi.md`），以 32 位元載入後整個函式不再改寫 |
| 00012c71-00012c83 | src/battle/btl_turn.c:161-163 | 行為相同 | `MOV EBX,[0x53A45]` 以 32 位元讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向同名符號）當 `record` 的起點，只讀一次；`MOV dword ptr [0x53C1B],0x0` 把 data_fd2_dialog_current_speaker_char_ptr 清為 0（空指標）。兩者的先後與 src/ 相同（先載入指標再清除；反過來寫時重建版的兩條指令對調，src/ 註解附 0x12C71、0x12C77）；兩者是不同的全域，先後不影響結果。`XOR ESI,ESI` 是 `idx = 0`，`JMP 0x12C89` 直接到迴圈測試，第一次進入不經過遞增 |
| 00012c85-00012c8f | src/battle/btl_turn.c:163 | 行為相同 | `ADD EBX,0x50` 是 `record++`：指標前進一個 `runtime_char`，`sizeof(runtime_char)` 由 `ASSERT_SIZE(runtime_char, RUNTIME_CHAR_SIZE)` 固定為 0x50（逐筆歸類 I:00012c85:1 的 `RUNTIME_CHAR_SIZE`），`INC ESI` 是 `idx++`，先指標後索引與 src/ 的 `record++, idx++` 相同；`CMP ESI,[0x53BEB]` 每輪重新以 32 位元讀 data_fd2_battle_runtime_char_count（int32），`JGE 0x12CB2` 是有號比較，`idx` 不小於總數就離開迴圈；src/ 的 `idx` 是 int、全域是 int32，同為有號。總數是 0 或負數時迴圈 0 次，直接到名冊判斷 |
| 00012c91-00012c97 | src/battle/btl_turn.c:164 | 行為相同 | `MOVZX EAX,byte ptr [EBX+0x8]` 以零擴展讀 `runtime_char.char_id`（+0x08，uint8），`CMP EAX,EDI` 與 32 位元參數比相等，`JNZ 0x12C85` 不相等就前進下一筆；相等比較不分號性，src/ 的 uint8 提升後與 uint32 比較相同（參數 0x100 以上時永遠不相等，兩邊一樣） |
| 00012c99-00012c99 | src/battle/btl_turn.c:165 | 行為相同 | `MOV [0x53C1B],EBX`：把相符元素的位址寫進 data_fd2_dialog_current_speaker_char_ptr（fixup 指向同名符號），在死亡判斷之前寫，所以陣亡的相符元素也會留下；之後再有相符元素就覆寫 |
| 00012c9f-00012caa | src/battle/btl_turn.c:166 | 行為相同 | `PUSH ESI`、`CALL 0x3453E` 是 `fd2_check_char_is_dead(idx)`（cdecl，回傳 int 在 EAX），`ADD ESP,0x4` 由呼叫者清除；`TEST EAX,EAX`、`JNZ 0x12C85`：回傳不是 0（陣亡）就回到遞增，繼續找下一個相符者 |
| 00012cac-00012cb1 | src/battle/btl_turn.c:167 | 行為相同 | `MOV EAX,ESI` 回傳 `idx`（int），`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量；這是第一個活著的相符元素，回傳時 data_fd2_dialog_current_speaker_char_ptr 就是它。重建版同樣在這裡有自己的一組結尾，與後面回傳 −1 的結尾分開（兩個迴圈共用同一組變數才編得出，src/ 註解附 0x12C81、0x12C71、0x12CC1、0x12CBB） |
| 00012cb2-00012cb9 | src/battle/btl_turn.c:171 | 行為相同 | `CMP dword ptr [0x53C1B],0x0` 以 32 位元重新讀 data_fd2_dialog_current_speaker_char_ptr，`JNZ 0x12CE1`：戰場陣列有過相符元素（只有陣亡者）時不走名冊，直接回傳 −1；只有完全沒有相符元素時往下 |
| 00012cbb-00012cc3 | src/battle/btl_turn.c:172-173 | 行為相同 | `MOV EBX,[0x53BF7]` 以 32 位元讀 data_fd2_shared_menu_party_roster_buffer_ptr（uint32 全域，fixup 指向同名符號），轉成 `runtime_char *` 放進同一個 `record`；名冊每筆與 runtime_char 同為 0x50 byte、+0x08 是 char_id。`XOR ESI,ESI` 是 `idx = 0`，`JMP 0x12CC9` 直接到測試 |
| 00012cc5-00012ccf | src/battle/btl_turn.c:173 | 行為相同 | `ADD EBX,0x50`、`INC ESI` 是 `record++, idx++`（先指標後索引；0x50 同為 `RUNTIME_CHAR_SIZE`，逐筆歸類 I:00012cc5:1）；`CMP ESI,[0x53BFB]` 每輪以 32 位元讀 data_fd2_shared_menu_party_member_count（int32），`JGE 0x12CE1` 有號比較，與 src/ 的 int 對 int32 相同。人數是 0 或負數時迴圈 0 次，指標維持 0 |
| 00012cd1-00012cdf | src/battle/btl_turn.c:174-176 | 行為相同 | `MOVZX EAX,byte ptr [EBX+0x8]` 零擴展讀名冊這筆的 `char_id`，`CMP EAX,EDI`、`JNZ 0x12CC5` 不相等就前進；相等時 `MOV [0x53C1B],EBX` 寫進 data_fd2_dialog_current_speaker_char_ptr，`JMP 0x12CC5` 繼續掃描，所以留下的是最後一筆相符者；src/ 的迴圈同樣不提早離開 |
| 00012ce1-00012ce9 | src/battle/btl_turn.c:179 | 行為相同 | `MOV EAX,0xffffffff` 是 `return CHAR_IDX_NONE`（−1，enum 常數當回傳值與字面值同指令），`POP EDI`、`POP ESI`、`POP EBX`、`RET`。全函式的副作用只有 data_fd2_dialog_current_speaker_char_ptr 的寫入，不寫陣列與名冊，沒有 I/O 與亂數抽取；原版 0x12CE6 起的四條也是 fd2_pan_cursor_to_tile_animated（0x12D48）跳入的共用結尾，不影響這個函式本身執行的指令 |

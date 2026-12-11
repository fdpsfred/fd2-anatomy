# fd2_tally_chars_with_zero_at_field

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015da2-00015daf | src/battle/btl_aitg.c:27-29 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測與 `PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP`（保存迴圈用到的四個暫存器），由建置選項與編譯器產生，src/ 沒有對應的敘述；重建版的探測量同為 0x14。四個參數都由呼叫者推入堆疊、呼叫者清除（結尾是不帶數值的 `RET`），原型在 `battle.h` 沒有另外的呼叫慣例宣告，與唯一的呼叫點一致：`fd2_score_spell_candidate` 的三個呼叫在 0x15D89 合流，共用 0x15D8E 的 `CALL` 與 0x15D93 的 `ADD ESP,0x10` |
| 00015db0-00015db8 | src/battle/btl_aitg.c:27-28 | 行為相同 | 四個 PUSH 後 ESP 是入口 −0x10：`MOV EBP,[ESP+0x14]` 是第 1 個參數 `len`（int），`MOV ESI,[ESP+0x1C]` 是第 3 個參數 `field_offset`（int），`MOV EDI,[ESP+0x20]` 是第 4 個參數 `weight`（int），都是 32 位元讀取；三個參數在函式內沒有被改寫，載入暫存器一次與每次讀堆疊結果相同 |
| 00015dbc-00015dc0 | src/battle/btl_aitg.c:35-36 | 行為相同 | `XOR ECX,ECX` 是 `total = 0`，`XOR EDX,EDX` 是 `i = 0`；`JMP 0x15DC3` 直接到迴圈條件，第一次進入不經過遞增 |
| 00015dc2-00015dc5 | src/battle/btl_aitg.c:36 | 行為相同 | `INC EDX` 是 `i++`；`CMP EDX,EBP`、`JGE 0x15DEC` 是有號比較，`i >= len` 時離開。src/ 的 `i` 與 `len` 都是 int，`i < len` 同為有號；`len` 為 0 或負值時迴圈 0 次，不讀陣列也不讀 `runtime_char`，回傳 0 |
| 00015dc7-00015dcb | src/battle/btl_aitg.c:37-39 | 行為相同 | `MOV EAX,[ESP+0x18]` 每圈重新讀第 2 個參數 `char_idx_arr`（入口 +8，函式內沒有被改寫）；`MOVZX EBX,byte ptr [EDX+EAX]` 讀陣列第 `i` 個 byte 並零擴展成 32 位元。src/ 以 `const uint8 *` 讀出後存進 int 的 `char_idx`，同為零擴展（0～255）；`char_idx` 宣告成 int 才是這一條直接的 `MOVZX`，宣告成 uint8 會編成 `MOV AL,[mem]`／`MOVZX EBX,AL` 兩條，而且暫存器配置跟著不同 |
| 00015dcf-00015dde | src/battle/btl_aitg.c:40 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,0x2`、`ADD EBX,EAX`、`SHL EBX,0x4` 得 char_idx × 0x50（`runtime_char` 的元素大小，src/ 由 `&data_fd2_battle_runtime_char_array_ptr[char_idx]` 的指標運算產生）；`MOV EAX,[0x53A45]` 每圈重新讀一次 data_fd2_battle_runtime_char_array_ptr（32 位元讀取，重建版目的檔的 fixup 指向同名符號）；`ADD EAX,EBX` 得第 char_idx 筆 `runtime_char` 的位址，即 `record` |
| 00015de0-00015de6 | src/battle/btl_aitg.c:41 | 行為相同 | `MOVZX EAX,byte ptr [ESI+EAX]` 讀 `record` + `field_offset` 的一個 byte 並零擴展，`TEST EAX,EAX`、`JNZ 0x15DC2`：不為 0 時直接回到遞增，不加分。src/ 的 `record[field_offset] == 0` 是同一個位元組讀取與零的比較（uint8 寫成 `== 0` 即 `MOVZX`／`TEST r32,r32`）；`field_offset` 是 int，當有號的 32 位元位移加到位址上，兩邊相同。呼叫者傳入的位移是 `status_turns` 的某一項（0x22～0x26） |
| 00015de8-00015dea | src/battle/btl_aitg.c:42 | 行為相同 | `ADD ECX,EDI` 是 `total += weight`（32 位元加法，溢位時兩邊同樣回繞）；`JMP 0x15DC2` 回到遞增。整個迴圈沒有記憶體寫入、沒有呼叫 |
| 00015dec-00015df2 | src/battle/btl_aitg.c:45-46 | 行為相同 | `MOV EAX,ECX` 是 `return total`（int，回傳在 EAX）；`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX` 還原序言保存的暫存器，`RET` 不清除參數（呼叫者清除） |

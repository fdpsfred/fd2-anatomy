# fd2_reorder_party_by_selection

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000320fc-00032109 | src/util/misc.c:248-252 | 行為相同 | `PUSH 0x20`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的值；接著保存 EBX、ESI、EDI、EBP（四個都在本體中使用）。重建版的序言、探測值 0x20 與保存順序相同 |
| 0003210a-0003210e | src/util/misc.c:248, 254 | 行為相同 | 四個 PUSH 之後 `[ESP+0x14]` 是入口 ESP+4 的第 1 個堆疊參數（`-3s` 堆疊呼叫），整個 dword 載入 EBP 當選取旗標陣列的基底，對應參數 `const uint8 *selected`；唯一呼叫者 0x31A71 以 `MOV EAX,ESP` 傳入自己框架內的 `selection_state` 陣列位址，重建版的呼叫端改成直接傳陣列（原本轉成 `uint32`），推入的值相同。`MOV ESI,1` 是 `out_slot = 1`，名單第 0 格不動 |
| 00032113-00032120 | src/util/misc.c:255 | 行為相同 | `PUSH 0xa00`、`CALL malloc`（0x36D16）、`ADD ESP,4`：cdecl 呼叫、呼叫者清除；0xA00 = `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`（0x20 × 0x50，整個名單緩衝區）。回傳值存進 EDI 當 `snapshot`；轉型成 `runtime_char *` 不產生指令。原版不檢查回傳值，src 也不檢查 |
| 00032122-00032133 | src/util/misc.c:256-257 | 行為相同 | memmove（0x373C4）的三個引數由右往左推入：長度 0xA00、`[0x53BF7]`（fixup 指向 `data_fd2_shared_menu_party_roster_buffer_ptr`，名單緩衝區指標的值）、EAX（malloc 的回傳值，即 `snapshot`），`ADD ESP,0xC` 清除。把整個名單複製到快照 |
| 00032136-00032143 | src/util/misc.c:263 | 行為相同 | `XOR EBX,EBX` 是 `iter = 0`，`JMP` 到測試；`INC EBX` 是 `iter++`。測試每次重讀 `[0x53BFB]`（fixup 指向 `data_fd2_shared_menu_party_member_count`，int32）、`DEC EAX`、`CMP EBX,EAX`、`JGE` 離開：有號比較，對應 `int iter < int32 全域 - 1`。人數 ≤ 1 時迴圈 0 次；人數 − 1 的減法在 32 位元上做，人數為 0x80000000 時溢位成 0x7FFFFFFF，兩邊同樣是 `DEC` 後有號比較 |
| 00032145-00032149 | src/util/misc.c:264-266 | 行為相同 | `CMP byte ptr [EBX+EBP],0`、`JZ` 回到遞增：選取旗標（uint8，`selected[iter]`）為 0 時跳過。src 寫成真假測試 `if (selected[iter])`，重建版也產生 `CMP byte [EBX+EBP],0`（寫成 `!= 0` 會變成 `MOVZX`／`TEST`，見 src 的註解） |
| 0003214b-00032175 | src/util/misc.c:267-268 | 行為相同 | memmove 的引數由右往左：長度 `PUSH 0x50`（`RUNTIME_CHAR_SIZE`）；來源 `LEA EDX,[EBX+1]` 後 ×5（`SHL 2`、`ADD`）×16（`SHL 4`）＝ (iter+1) × 0x50，加 EDI（`snapshot`），即 `&snapshot[iter + 1]`；目的 ESI × 0x50 後 `MOV EDX,[0x53BF7]`（fixup 指向 `data_fd2_shared_menu_party_roster_buffer_ptr`）、`ADD EAX,EDX`，即名單第 out_slot 格。src 以 `&(*(runtime_char **)&data_fd2_shared_menu_party_roster_buffer_ptr)[out_slot]` 取得目的，重建版同樣先把指標載入 EDX 再相加（以值轉型會變成 `ADD EAX,[ptr]`，見 src 的註解）。乘法都是 32 位元、索引非負，兩邊相同。`ADD ESP,0xC` 清除 |
| 00032178-00032179 | src/util/misc.c:269 | 行為相同 | `INC ESI`（`out_slot++`）後 `JMP` 回到 `iter++` |
| 0003217b-00032188 | src/util/misc.c:273 | 行為相同 | 第二輪：`XOR EBX,EBX` 重設 `iter = 0`，測試與第一輪相同（重讀人數、`DEC`、有號 `JGE` 離開）。ESI 不重設，所以未選取的成員接在已選取者之後 |
| 0003218a-00032190 | src/util/misc.c:274 | 行為相同 | `MOVZX EAX,byte [EBX+EBP]`、`TEST EAX,EAX`、`JNZ` 回到遞增：旗標非 0 時跳過，對應 `selected[iter] == 0`（零擴展後與 0 比較，重建版的指令相同） |
| 00032192-000321bc | src/util/misc.c:275-276 | 行為相同 | 與第一輪的複製相同：長度 0x50、來源 `&snapshot[iter + 1]`（EDI 加 (iter+1) × 0x50）、目的名單第 out_slot 格（`MOV EDX,[0x53BF7]` 後相加，fixup 指向 `data_fd2_shared_menu_party_roster_buffer_ptr`），呼叫 memmove（0x373C4）後 `ADD ESP,0xC` |
| 000321bf-000321c0 | src/util/misc.c:277 | 行為相同 | `INC ESI` 後 `JMP` 回到 `iter++` |
| 000321c2-000321c3 | src/util/misc.c:281-282 | 行為相同 | `PUSH EDI` 後 `JMP 0x301E7`：跳進 `fd2_save_current_state_to_slot` 的尾段，0x301E7-0x301F3 是 `CALL free`（0x37416）、`ADD ESP,4`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`，即 `free(snapshot)` 與還原四個暫存器（推入順序 EBX、ESI、EDI、EBP 的反序）。這是編譯器把同一檔中相同的結尾合併的產物；重建版這兩個函式在不同的 .c 檔（src/save/save.c、src/util/misc.c），所以 `free(snapshot)` 自己展開成同樣的 `PUSH EDI`、`CALL free`、`ADD ESP,4`、四個 `POP`、`RET`。`RET` 不清除參數，由呼叫者清除。整個函式沒有其他全域寫入、I/O 或亂數抽取；寫入只有名單第 1 格起的 memmove |

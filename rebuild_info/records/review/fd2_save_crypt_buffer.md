# fd2_save_crypt_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004dbd8-0004dbe2 | src/save/save.c:180-186, 196-204, 217-222 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測，以 `PUSH EBP`／`MOV EBP,ESP` 自建框架、保存 ESI 與 EDI。預設建置是 `#pragma aux fd2_save_crypt_buffer_body` 的內嵌組語，`#pragma off (check_stack)` 下的函式定義只呼叫這一段，區段 `modify [eax ecx edx]`（本體改寫而不還原的正是這三個）；save.h 的原型另以 `#pragma aux fd2_save_crypt_buffer modify [eax ebx ecx edx]` 宣告，與其他被 C 呼叫的手寫組語函式相同。組語逐條比對與 fndiff 對原版 18 條指令全部相同。這一段：[EBP+8] 是第 1 個堆疊參數 `buf`，載入 ESI 後複製到 EDI，讀寫同一個緩衝區（C 版的 `cursor` 同時用來讀與寫）；[EBP+0xC] 是 `size`，載入 32 位元 ECX 當 LOOP 次數（C 版 `uint32 size` 直接當計數） |
| 0004dbe5-0004dbe5 | src/save/save.c:185, 205 | 行為相同 | `MOV DX,0xA5` 設定 16 位元金鑰流狀態；C 版 `uint16 key_state = 0xa5`。三個金鑰流參數依資料物件紀錄 rest_save_save 保留字面值 |
| 0004dbe9-0004dbf5 | src/save/save.c:187-190, 206-210 | 行為相同 | `LODSB` 讀游標所指的 byte、ESI 加 1；`ADD DX,0x9014` 是 16 位元加法，溢位丟掉，C 版 `(uint16)(key_state + 0x9014)` 在 int 相加後截成 16 位元，結果相同；`ROL DX,3` 是 16 位元左旋 3 位，C 版 `(uint16)((key_state << 3) \| (key_state >> 13))`：uint16 提升成 int 後左移最多到第 18 位元，截成 16 位元留下低 13 位元左移的結果，右移 13 補上移出的高 3 位元，逐位元相同；`XOR AL,DL` 取狀態的低 byte，C 版 `(uint8)key_state`；`STOSB` 寫回同一個位置、EDI 加 1，C 版 `*cursor = ...` 後 `cursor + 1`。字串指令的方向依進入時的 DF，C 執行環境保持 DF 為 0，C 版對應由前往後，標頭寫明這個條件。旋轉與 XOR 的旗標輸出沒有被讀 |
| 0004dbf6-0004dbf6 | src/save/save.c:191-193, 211 | 行為相同 | `LOOP` 先把 32 位元 ECX 減 1 再判斷非 0，在尾端判斷；C 版 do-while 先減 `size` 再判斷 `size != 0`，`size` 為 0 時兩邊都跑 2^32 次，標頭寫明 |
| 0004dbf8-0004dbfb | src/save/save.c:194, 212-215, 221 | 行為相同 | 還原 EDI、ESI、EBP，0x4DBFB `RET` 由編譯器在函式定義結尾補上，呼叫者清堆疊（cdecl）。沒有回傳值：原版 AL 留下最後一個加密後的 byte、DX 留下最後的金鑰流狀態、ECX 為 0，沒有呼叫者讀取，C 版不重現，標頭寫明。沒有全域寫入或其他副作用 |

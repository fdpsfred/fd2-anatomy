# fd2_advance_rng_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e893-0004e895 | src/battle/battle.c:84-89, 95-99, 105-113 | 行為相同 | 手寫組語函式：沒有 `__CHK` 堆疊探測、沒有參數也沒有框架，只改寫 EAX。預設建置是 `#pragma aux fd2_advance_rng_state_body` 的內嵌組語，`#pragma off (check_stack)` 下的函式定義只 `return` 這一段，區段 `value [eax]`、`modify [eax]`；battle.h 的原型另以 `#pragma aux fd2_advance_rng_state modify [eax ebx ecx edx]` 宣告，與其他被 C 呼叫的手寫組語函式相同。`data_fd2_shared_rng_seed` 的定義移到檔案開頭（內嵌組語引用同檔全域時定義要在前，否則 WPP386 報 E042），兩個全域在 `_BSS` 中的先後不變，機器碼比對的資料區段沒有差異。這一段：0x4E893 `XOR EAX,EAX` 先清 EAX，0x4E895 以 16 位元 `MOV AX` 讀 `data_fd2_shared_rng_seed`（fixup 指向 0x627B8），所以 EAX 的高 16 位元為 0；C 版以 `uint16 seed` 讀同一個全域，回傳時零擴展。組語逐條比對與 fndiff 對原版 8 條指令全部相同 |
| 0004e89b-0004e89b | src/battle/battle.c:90, 100 | 行為相同 | `ADD AX,0x9014` 是 16 位元加法，溢位丟掉；C 版 `(uint16)(seed + 0x9014u)` 在 32 位元相加後截成 16 位元，結果相同。加數依資料物件紀錄保留字面值 `0x9014u`（組語字串寫 `9014h`） |
| 0004e89f-0004e8a5 | src/battle/battle.c:91, 101-103 | 行為相同 | 三條 `ROL AX,1` 合起來是 16 位元左旋 3 位；C 版 `(uint16)((seed << 3) \| (seed >> 13))`：`seed` 是 uint16、提升成 int 後左移 3 位最多到第 18 位元，截成 16 位元留下低 13 位元左移的結果，`seed >> 13` 補上被移出的高 3 位元，與左旋 3 位逐位元相同。旋轉的旗標輸出沒有被讀 |
| 0004e8a8-0004e8ae | src/battle/battle.c:92-94, 104, 110-114 | 行為相同 | 0x4E8A8 以 word 寫回 `data_fd2_shared_rng_seed`（fixup 指向 0x627B8），0x4E8AE `RET` 由編譯器在函式定義結尾補上；回傳值是 EAX，C 版 `return (uint32)seed` 零擴展，與原版 EAX 高 16 位元為 0 相同。每次呼叫抽一次亂數、寫一次種子，沒有其他副作用 |

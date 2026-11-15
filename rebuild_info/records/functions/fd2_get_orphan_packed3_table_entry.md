# fd2_get_orphan_packed3_table_entry

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，經 `MOV EBP,ESP` 後以 [EBP+8] 讀取）：表項索引 idx，乘 3 後加上 0x60181 表基址，回傳值 EAX 為第 idx 個 3 byte 表項的位址；呼叫者負責清除堆疊參數（`RET` 不帶 n）。依據：0004db84, 0004db85, 0004db87, 0004db90, 0004db98, 0004db9b

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測，以 `PUSH EBP`／`MOV EBP,ESP` 自建框架並從堆疊取參數，用 `XOR EAX,EAX` 加 16 位元 `MOV AX,3` 再 `MUL EDX` 計算乘 3，不是 Watcom 從 C 產生的寫法；本體結束於 0x4DB9B，緊接的 0x4DB9C 是同樣 PROC 框架、以 LODSB／STOSB／LOOP 寫成的組語函式，位址相連屬同一組語模組。依據：0004db84, 0004db85, 0004db8a, 0004db8c, 0004db90, 0004db9b, 0004db9c

## 時序敏感
- 否：只做一次乘法與加法求表項位址，沒有迴圈、沒有硬體存取。依據：0004db84-0004db9b

## 計算類函式
- 否：只計算表項位址，不計算遊戲數值。依據：0004db8c-0004db98

## 痕跡候選
- 沒有呼叫者：沒有 CALL 或 fixup 指向入口 0x4DB84（Ghidra 對入口沒有任何參考）。依據：0004db84

## 只以位址傳出的堆疊實體
- 無。依據：0004db84-0004db9b

# tests/timing/clear_keyboard_buffer.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:cc7a5679d0f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/input/input.c`，把 0x41A 的 head word 複製到 0x41C 的 tail word，丟掉排隊中的按鍵 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；src src/input/input.c:72-90 fd2_clear_keyboard_buffer；ext IBM PC BIOS 資料區：0x41A 是鍵盤緩衝區的 head，0x41C 是 tail，兩者相等表示緩衝區是空的 | 保留 | |
| 沒有參數；本體 0x4E031-0x4E03F 是 6 條指令的直線碼，沒有分支、迴圈與呼叫 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；src src/include/input.h:75 fd2_clear_keyboard_buffer | 保留 | |
| 不論 head 與 tail 是什麼值，執行的指令都相同 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 修改 | 只改語句：原寫「執行的指令數不取決於任何輸入」，改為寫明輸入是 head 與 tail |

## L5-5 1:7f25732da651

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀 BIOS 資料區的 head，不讀遊戲的全域資料，所以只用一張快照 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 修改 | 原寫「函式不讀遊戲狀態」；補上它實際讀的是什麼 |
| 連續呼叫 4 次，原版快照的 head 與 tail 都是 0x2E，4 次都從 head 等於 tail 的狀態出發 | run 自寫腳本讀原版 CH01 待命計時快照的 RAM：0x41A 與 0x41C 都是 0x2E；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、4 個沒有參數的呼叫、只追蹤這個函式而且沒有指紋項；ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 修改 | 原寫第一次從快照的 head、tail 出發、之後 tail 才等於 head，會讓人以為第一次兩者不同；原版快照中兩者本來就相等 |
| 還有按鍵的情形不必另外準備，執行的指令一樣 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 修改 | 只改語句：原寫「head 與 tail 相不相同，執行的指令都一樣」；補上理由（不讀 tail、不比較） |

## L7-11 4:c1464ddbef91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是「無」，因為沒有參數，而且每次都執行同樣的 6 條指令 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；repo tools/timing/spec.md:23 | 保留 | |
| 0x4E037 讀出的 head 只在 0x4E03A 寫進 tail，沒有比較或條件跳躍 | ghidra 0x4E037, 0x4E03A fd2_clear_keyboard_buffer | 修改 | 只改語句：補上讀與寫的指令位址 |

## L13-20 8:ee04a76ac571

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照一張、4 個呼叫、追蹤這個函式，與正文相同 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、4 個沒有參數的呼叫、只追蹤這個函式而且沒有指紋項；repo tools/timing/spec.md:13-23 | 保留 | |

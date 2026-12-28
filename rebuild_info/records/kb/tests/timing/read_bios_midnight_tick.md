# tests/timing/read_bios_midnight_tick.md

判斷者：agent
commit：5c25ae1b9

## L3-3 1:33c536ea79de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/input/input.c`，讀 0x46C 的低 16 位元，零延伸後以 EAX 回傳 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；src src/input/input.c:125-146 fd2_read_bios_midnight_tick；ext IBM PC BIOS 資料區：0x46C 是計時器 tick 計數的雙字組 | 保留 | |
| 本體是 0x4DFC0-0x4DFCB 的 6 條直線指令，沒有分支、迴圈與呼叫 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick | 保留 | |
| 沒有參數，不論 tick 是什麼值，執行的指令都相同 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；src src/include/input.h:80 | 修改 | 只改語句：原寫「執行的指令數不取決於任何輸入」，改為寫明輸入是 tick |

## L5-5 1:4485440d9493

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀 BIOS 資料區的 tick，不讀遊戲的全域資料，所以只用一張快照 | ghidra 0x4DFC3-0x4DFC8 fd2_read_bios_midnight_tick | 修改 | 原寫「不讀 tick 以外的遊戲狀態」；tick 是 BIOS 的資料，不是遊戲狀態 |
| 連續呼叫 4 次；模擬中沒有計時器中斷，4 次讀到同一個值 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、4 個沒有參數的呼叫、沒有 bda 或 set；repo tools/timing/CallCount.java:220-308；ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick | 修改 | 補上 4 次呼叫讀到的是同一個值，原文沒有說明 |
| 兩邊的 tick 隨快照的拍攝時刻而定，可能不同，只影響回傳值、不影響路徑，不必以 `bda` 寫成同一個值 | run 自寫腳本讀 CH01 待命計時快照的 0x46C：原版 0x28D，組語版建置 0x283；ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；repo tools/timing/spec.md:28 | 修改 | 原寫「兩邊讀的是各自快照中的 tick 值」；補上兩邊可能不同的原因，以及為什麼不需要 `bda` |

## L7-11 4:aae346707a1d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是「無」：沒有條件跳躍，每次執行同樣的 6 條指令；沒有參數，tick 只決定結果 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；src src/include/input.h:80；repo tools/timing/spec.md:23 | 保留 | |
| LODSW 沒有 REP 前綴，不產生重複次數 | ghidra 0x4DFC8 fd2_read_bios_midnight_tick；repo tools/timing/CallCount.java:106-115,300-306 | 保留 | |

## L13-20 8:4da3f1c5bd4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照一張、4 個呼叫、追蹤這個函式，與正文相同 | run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格：快照 idle 第 1 章、4 個沒有參數的呼叫、只追蹤這個函式而且沒有指紋項；repo tools/timing/spec.md:13-23 | 保留 | |

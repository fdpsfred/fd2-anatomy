# tests/timing/advance_rng_state.md

判斷者：agent
commit：2cd17bb0b

## L3-3 1:548e7d920685

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/battle/battle.c`，把 16 位元種子加 0x9014、左旋 3 位後寫回並回傳 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；src src/battle/battle.c:88-107 fd2_advance_rng_state | 保留 | |
| 本體是 0x4E893-0x4E8AE 的 8 條直線指令，沒有分支、迴圈與呼叫 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；run 自寫腳本反組譯正式建置的 `FD2.EXE` 中這個函式：同樣是 8 條指令，順序與運算相同 | 保留 | |
| 指令數不取決於任何輸入；沒有參數 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state | 保留 | |

## L5-5 1:f06abb89ca91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不讀種子以外的遊戲狀態，所以只用一張 CH01 待命快照 | ghidra 0x4E895, 0x4E8A8 fd2_advance_rng_state；run 以 `timing.parse_spec` 解析規格：起始快照只有第 1 章待命 | 保留 | |
| 連續呼叫 8 次，每次從前一次寫回的種子出發，兩邊都從各自快照中的種子開始 | repo tools/timing/CallCount.java:187-233；repo tools/timing/timing.py:816-884；run 以 `timing.parse_spec` 解析規格：8 個不帶參數的呼叫，沒有 `set` 改寫種子；run 自寫腳本讀原版的 CH01 待命快照：種子是 0x5885 | 保留 | 快照只載入一次，記憶體的內容延續到下一個驅動呼叫 |

## L7-11 4:166b338a08ea

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有指紋項：沒有條件跳躍，每次都執行同樣的 8 條指令；沒有參數，種子只決定結果、不決定路徑 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；repo tools/timing/spec.md | 保留 | |

## L13-24 12:d0e803fc5232

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、8 個不帶參數的呼叫、追蹤一個函式而且沒有指紋項，與正文相同 | repo tools/timing/timing.py:313-407；run 以 `timing.parse_spec` 解析，各項與左列相同 | 保留 | 涵蓋區塊的每一行 |

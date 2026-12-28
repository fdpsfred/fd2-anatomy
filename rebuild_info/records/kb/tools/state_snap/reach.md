# tools/state_snap/reach.md

判斷者：agent
commit：5b2cab3f1

## L3-5 2:92926165063c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與 `--chapters` 的預設值 `1-30` | repo tools/state_snap/reach.py:212-217；run `python tools/state_snap/reach.py --help`，只有 `--chapters` 一個參數 | 保留 | |
| 從原版的戰場快照出發，在模擬器上實跑 | repo tools/state_snap/reach.py:142-159；repo tools/timing/timing.py:983-991；repo tools/timing/CallCount.java:1-7 | 修改 | 原寫「在原版的戰場快照上實跑」；補明是在模擬器上跑，不是開著遊戲跑 |
| 列出每個時序敏感與計算類函式有沒有被進入，種類依逐函式紀錄 | repo tools/state_snap/reach.py:96-113,135,183-194；repo rebuild_info/records/functions/fd2_blit_rectangle.md | 保留 | |
| 沒有進入的補拍快照或直接呼叫，原版到不了的只能直接呼叫 | repo tools/state_snap/spec.md；ghidra 0x21BD0 fd2_animate_radial_scatter_rising_sprites | 修改 | 原來沒有分開說：原版到不了的函式（例如 0x21BD0，沒有任何參照）沒有遊戲路徑，拍不出進得去的快照 |
| 只產生證據，不判定通過與否 | repo tools/state_snap/reach.py:212-223；run `python tools/state_snap/reach.py --chapters 1`，有函式沒有被進入仍是 exit 0 | 保留 | |
| 需要 Ghidra 與 `capstone` | repo tools/state_snap/reach.py:145-169；repo tools/state_snap/frames.py:28；repo tools/emu/emu.py:112-125 | 修改 | 補上 `capstone`：確認呼叫鏈時要用它解碼 |
| 需要裝有 DOSBox-X 與 LLVM；原版快照取自共用快取，沒有才拍 | repo tools/emu/battlesnap.py:215-254；repo tools/wgd/origcache.py:152-164 | 修改 | 原來只寫「原版快照由它自己取得」；查快取的指紋就要讀這兩者的版本，沒裝不能執行 |

## L7-10 4:4f618e86851b

commit：9d4406942

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `idle` 停著的迴圈在一個 tick 內做的工作 | ghidra 0x11AA8-0x11B47 fd2_wait_for_input_with_idle；repo tools/state_snap/reach.py:42-57 | 保留 | |
| `range` 停著的迴圈在一個 tick 內做的工作 | ghidra 0x18B84-0x18C68 fd2_wait_input_with_status_panel_repaint；ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty；repo tools/state_snap/reach.py:48-60 | 保留 | |
| 另加只用戰場快照的每一份計數規格 | repo tools/state_snap/reach.py:83-93,156-159 | 修改 | 原來稱它們為「驅動」，讀者看不出是什麼；改寫成實跑的內容有兩部分 |
| `--chapters` 只決定第一部分的章，計數規格一律全部執行 | repo tools/state_snap/reach.py:139-159 | 修改 | 新增：原來沒有寫，使用者會以為只給一章就很快 |
| 計數輸出存進共用快取；快取沒有時只給一章也可能要將近兩小時 | repo tools/timing/timing.py:983-991；repo tools/emu/origout.py:89-124；run `python tools/state_snap/reach.py --chapters 1`，exit 0，6811 秒，計數輸出幾乎都是這次產生的，同時有別的長測試在跑 | 修改 | 新增：使用者要先知道費時；單獨執行會較快，沒有另外量 |
| 「進入」表示執行到入口，不表示每條路徑都走過 | repo tools/state_snap/reach.py:116-127；repo tools/timing/CallCount.java:46-49 | 保留 | |
| 規格中以 `stub`、`marker` 列出的函式在那一份規格中不算進入 | repo tools/state_snap/reach.py:64-74；repo tools/timing/CallCount.java:284-293 | 修改 | 新增：這些函式不執行也不記錄呼叫，看表時會誤以為沒有呼叫到 |
| 原版到不了的判定方法 | repo tools/state_snap/NoCallers.java:6-15,39-86；repo tools/state_snap/reach.py:191-193 | 修改 | 「整個記憶體」改為「載入後的整個記憶體」：LE 檔本身的 overlay 不搜尋 |

## L12-22 9:97c4971e44fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出資料夾與 `reach.tsv`、`reach.json` 的欄位 | repo tools/state_snap/reach.py:183-203,216-222；run `python tools/state_snap/reach.py --chapters 1`，兩個檔都更新，各 141 列，每個函式一列 | 修改 | 原來擠成一句，改成表格；補上括號內的數字是快照張數 |
| `found.json` 是來源、函式、進入它的快照 | repo tools/state_snap/reach.py:155-160；run `python tools/state_snap/reach.py --chapters 1`，檔案更新，共 100 個來源 | 保留 | |
| `no_callers.tsv` 的格式寫在 `NoCallers.java` 開頭 | repo tools/state_snap/NoCallers.java:17-19；repo tools/state_snap/reach.py:164-180,220；run `python tools/state_snap/reach.py --chapters 1`，檔案更新，141 列 | 修改 | 原來沒有說明格式在哪裡 |
| `orig_symbols.tsv` 是原版的符號與位址 | repo tools/state_snap/reach.py:145-146；repo tools/timing/timing.py:152-157 | 修改 | 新增：原來沒有列出這個檔案 |
| 每次實跑的原始計數輸出 | repo tools/state_snap/reach.py:154,158；repo tools/timing/timing.py:1022-1044；run `python tools/state_snap/reach.py --chapters 1`，每個來源各有一個資料夾，沒有多也沒有少 | 修改 | 新增：原來沒有列出這些資料夾 |
| 來源的寫法 `frame:<狀態>` 與 `spec:<規格>` | repo tools/state_snap/reach.py:155,159 | 修改 | 新增：`reach.tsv` 的欄位值要靠它才看得懂 |

# tools/key_timing/measurement.md

判斷者：agent
commit：f67121bdb

## L3-3 1:c023e2e049ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令在 _index.md | repo tools/key_timing/_index.md | 保留 | |

## L7-7 1:f38635914aa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| wait 是第一次送進緩衝區到被讀走的 tick 數 | repo tools/key_timing/key_timing.py；repo tools/key_timing/test_key_timing.py | 保留 | |
| 前一鍵被讀走後隔排程指定的延遲才送下一鍵 | repo tools/wgd/keyinj.S:72-116 | 修改 | 原寫「固定延遲」；延遲是排程逐鍵指定的 |
| 清掉而重送時從第一次送出算起 | repo tools/wgd/keyinj.S:80-83；repo tools/key_timing/key_timing.py | 保留 | |
| 編號從 0 起算 | repo tools/key_timing/key_timing.py | 保留 | |

## L11-15 5:5ad696e35e66

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位是 tick，沒跨過邊界的差別看不到 | repo tools/key_timing/readlog.S:22-56；repo tools/key_timing/key_timing.py | 保留 | |
| 處理時間的差不是整數個 tick 時，緊接在後的鍵可能多差 1 tick | repo tools/key_timing/test_key_timing.py；ghidra 0x13460-0x13487 fd2_wait_one_bios_tick | 保留 | |
| 在延遲之內做完就量不到 | repo tools/key_timing/key_timing.py；repo tools/wgd/keyinj.S:97-103 | 修改 | 原寫靜置前那一鍵一律量不到；處理時間超過延遲時仍量得到，補上條件 |
| 等待迴圈輪流檢查緩衝區與 tick，tick 前進 1 或 2、城鎮的地點選單前進 4 就重畫或走一步動畫 | ghidra 0x11AB3-0x11AF5 fd2_wait_for_input_with_idle；ghidra 0x12DB8-0x12DE4 fd2_wait_for_input_v2；ghidra 0x18BAB-0x18C68 fd2_wait_input_with_status_panel_repaint；ghidra 0x16CF3-0x16DA6 fd2_wait_for_input_dialog_with_blink；ghidra 0x2D901-0x2D9A1 fd2_wait_input_with_town_menu_blink；ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty；ghidra 0x2CDC6-0x2CE10 fd2_chapter_transition_menu | 修改 | 原寫「先看緩衝區、再看 tick（tick 變了就重畫）」；城鎮選單的迴圈是先看 tick 再看緩衝區，它與對話的迴圈要滿 2 tick 才走一步，地點選單要滿 4 tick |
| 十字選單的迴圈每圈都重畫 | ghidra 0x178AD-0x1797D fd2_wait_input_with_dialog_repaint | 修改 | 原寫「或每圈都重畫」，沒說是哪一個；補上函式名 |
| 差一條指令就可能讓後面的鍵翻轉；`NOP` 的 125 個鍵；原版對重建版約 100 個 | commit a152046a6；run `python tools/key_timing/key_timing.py diff ch01_macro_1 ch02_macro_2 ch26_macro_1 ch30_macro_2`，102 個鍵不同，全部差 1 tick，重建版慢 47、快 55，各案例長度最多差 9 tick | 修改 | 原寫 103 個；現在的重建版是 102 個，會隨重建版改變，改成約數。刪去「這個相位不會重新對齊」：等 tick 的迴圈會把較大的差別對齊，這句說得太絕對 |
| 翻轉的差幾乎都是 1 tick、兩個方向都有、整局長度幾乎不變 | commit a152046a6；run `python tools/key_timing/key_timing.py diff ch01_macro_1 ch02_macro_2 ch26_macro_1 ch30_macro_2`，102 個鍵不同，全部差 1 tick，重建版慢 47、快 55，各案例長度最多差 9 tick | 保留 | 當時 140 個不同的鍵中 139 個差 1 tick，重建版慢 65、快 75，各案例的差加總最多 6 tick |
| 等過很多次 tick 的鍵可能差 2 tick | infer 140 個鍵中只有一個差 2 tick，它的處理中有 152 次等 tick 的呼叫（紀錄在 commit a152046a6），沒有直接觀察到兩次翻轉 | 修改 | 原寫成確定的結論「少數鍵會差 2 tick」；實測只有一個，原因也沒有直接證據，改寫為推論 |
| 真的變慢時同一種操作每次往同一個方向差 | repo tools/key_timing/test_key_timing.py；run `python tools/key_timing/test_key_timing.py`，14 項通過，其中故意變慢的函式使經過它的 4 個鍵全部變慢 | 保留 | |

## L19-26 7:aeb3c48b13e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置；畫面依排程的行列出，最後是總數 | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py diff ch01_new_game`，結果在該資料夾 | 保留 | |
| keys_<a>_<b>.tsv 的欄 | repo tools/key_timing/key_timing.py；run 讀 `diff ch01_new_game` 產生的檔，標題列是 key、line、handled、name、delay、兩個 wait、diff、兩個 read | 修改 | 補上差的方向是 b 減 a |
| keys_<a>_<b>.json 的內容 | repo tools/key_timing/key_timing.py；run 讀 `diff ch01_new_game` 產生的檔，欄位相同 | 修改 | 補上快慢指 b、長度指最後一鍵被讀走的 tick |
| run.json 與 dosbox.log 的內容 | repo tools/key_timing/key_timing.py；run 讀 `diff ch01_new_game` 產生的檔，log 有 125 行 FD2KEY；run `python tools/key_timing/key_timing.py diff ch01_new_game --sides orig,orig2,rebuild`，三邊的 run.json 都有這兩個雜湊而且相同 | 修改 | 補上按鍵與存檔的雜湊（`UnitResults` 的測試核對這兩個欄位） |

## L30-35 4:89975b9f6f54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一支 EXE、存檔與排程每次執行的每個鍵都相同 | run `python tools/key_timing/key_timing.py diff ch01_new_game --sides orig,orig2`，125 鍵全部相同；commit 32354ea66 | 保留 | |
| cycles 固定、同一份設定 | repo tools/key_timing/key_timing.py；repo tools/wgd/dosrun.py | 保留 | |
| 執行中拍 save-state 會讓之後的模擬時間偏移 | commit 32354ea66 | 修改 | 原寫「拍一張就可能」；當時的對照是每秒拍一張與執行中不拍，沒有單獨量過只拍一張，改寫成實際量到的情形 |
| autosave 的時點依主機時鐘，每次不同 | run 比較 `tools/wgd/` 對 ch01_new_game 的 6 次執行紀錄：快照都隔約 1 秒主機時間，對應的 BIOS tick 每次不同 | 保留 | |
| 不用 autosave；讀鍵的 tick 經 E9h 埠寫進 log | repo tools/key_timing/key_timing.py；repo tools/key_timing/readlog.S:34-53；run 讀產生的 run.conf，沒有 autosave 而有 `bochs debug port e9=true` | 保留 | |
| run.json 記按鍵與存檔的雜湊；改過按鍵、存檔不同、沒有雜湊都無法比對；只改註解不影響 | repo tools/key_timing/key_timing.py；repo tools/key_timing/test_key_timing.py；run `python tools/key_timing/test_key_timing.py -k Unit`，12 項通過；run 把真實執行結果的排程副本由 `+500 g` 改成 `+400 g`，修正前最後一鍵的等待由 1 變成 101 而仍 exit 0，修正後 exit 2 | 修改 | 原來沒有寫；工具加上比對後寫明哪些情形要重跑 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這個相位不會重新對齊 | ghidra 0x13460-0x13487 fd2_wait_one_bios_tick | 刪除 | 等下一個 tick 的迴圈會把前面不足一個 tick 的差別對齊到同一個 tick，只剩迴圈一圈之內的差 |

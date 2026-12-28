# tools/key_timing/_index.md

判斷者：agent
commit：f67121bdb

## L3-3 1:ce82732b882a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊吃同一個存檔與排程，固定 7800 cycles，逐鍵比較並列出不同的鍵 | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py diff ch01_new_game`，exit 0，兩邊各讀完 125 鍵，0 鍵不同 | 保留 | |
| 不同的鍵由判斷者歸因，條件見 verification.md | repo rebuild_info/verification.md | 修改 | 原寫「由判斷者歸因到函式」，與 verification.md 的條件（讀走該鍵的等待迴圈，以及之前指令數不同的函式）不完全相同；改成連到那裡 |
| 遊戲狀態由 tools/wgd/ 驗證，這裡只看時間 | repo tools/key_timing/key_timing.py | 保留 | |

## L5-10 6:36b2bcbe82b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| measurement.md 的內容 | repo tools/key_timing/key_timing.py | 修改 | 量法、判讀、輸出欄位與可重現的條件原來都寫在 _index.md；依「_index.md 只寫用途與指引」移到新增的 measurement.md |
| key_timing.py 用 tools/wgd/ 的模組準備排程、送鍵與遊戲目錄 | repo tools/key_timing/key_timing.py | 保留 | |
| readlog.S 是常駐程式，回報每個鍵被讀走的 tick，在 KEYINJ.COM 之前載入 | repo tools/key_timing/readlog.S:1-10,22-61,82-98；repo tools/key_timing/key_timing.py；run 讀 `diff ch01_new_game` 產生的 run.conf，autoexec 依序是 READLOG.COM、KEYINJ.COM、FD2.EXE | 保留 | |
| test_key_timing.py 是測試 | repo tools/key_timing/test_key_timing.py | 保留 | |

## L14-20 7:c93c8a498237

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| diff 的兩種寫法（第 15、16 行） | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py diff ch01_new_game`，exit 0；run `python tools/key_timing/key_timing.py diff ch01_new_game --sides orig,orig2`，exit 0，125 鍵全部相同 | 保留 | |
| run 的參數，不給 --exe 是原版（第 17 行） | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py run ch01_new_game --tag t47`，exit 0，讀完 125 鍵 | 保留 | |
| compare 的參數（第 18 行） | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py compare ch01_new_game --a orig --b rebuild`，exit 0，印出總數 | 保留 | |
| slowest 的參數與預設（第 19 行） | repo tools/key_timing/key_timing.py；run `python tools/key_timing/key_timing.py slowest ch01_new_game --tag orig --count 20`，exit 0，列出 20 鍵 | 保留 | |

## L22-26 5:9410ec9ec418

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 案例名稱取自 cases.tsv；含 rebuild 時先建置；後面各邊與第一邊比較 | repo tools/key_timing/key_timing.py；repo tools/wgd/cases.py；run `python tools/key_timing/key_timing.py diff ch01_new_game --sides orig,orig2,rebuild`，exit 0，印出 orig／orig2 與 orig／rebuild 兩行總數 | 修改 | 補上三邊時的比較對象 |
| compare、slowest 只讀既有結果；tag 的來源；同 tag 重跑會蓋掉 | repo tools/key_timing/key_timing.py；repo tools/wgd/dosrun.py | 修改 | 原來沒有說明 T1、T2 是什麼，也沒有寫會覆蓋 |
| --cycles 用於 diff、run，要是 fixed N，預設 fixed 7800 | repo tools/key_timing/key_timing.py | 修改 | 原來沒寫只有這兩個指令有這個旗標，也沒寫格式限制 |
| cycles 越低，指令數的差別越容易跨過 tick 邊界 | run 算術：一個 BIOS tick 約 54.9 ms，7800 cycles/ms 時約 42.8 萬個 cycle，N 越小一個 tick 含的 cycle 越少 | 保留 | |
| diff、compare 的結束碼 | repo tools/key_timing/key_timing.py；repo tools/key_timing/test_key_timing.py；run `python tools/key_timing/test_key_timing.py -k Unit`，12 項通過；run `python tools/key_timing/key_timing.py diff ch01_macro_1 ch02_macro_2 ch26_macro_1 ch30_macro_2`，有鍵不同，exit 1；run `compare ch01_new_game --a orig --b nosuch`、`diff nosuch`，都是 exit 2 並印出原因 | 修改 | 原寫 2 只有「有鍵沒讀完，或排程、cycles 不同」；補上其他無法比較的情形。找不到結果、案例不存在、建置失敗原來會以 1 結束，與「有鍵不同」混淆，工具已改成 2 |
| run、slowest 的結束碼 | repo tools/key_timing/key_timing.py；run `run nosuch --tag x`、`slowest nosuch`，都是 exit 2 | 修改 | 原來沒有寫 |
| 每個指令與測試都需要 `capstone` 與 `keystone-engine` | repo tools/key_timing/key_timing.py；repo tools/wgd/cases.py；repo tools/wgd/blockcov.py；repo tools/asm_align/asm_align.py；run 只 import `key_timing`，`capstone` 與 `keystone` 都已載入 | 修改 | 新增；`key_timing.py` 匯入 `cases.py`，連帶載入這兩個套件 |
| 需要的工具；名額 | repo tools/key_timing/key_timing.py；repo tools/wgd/keyinj.py；repo tools/dosbox_slots/dosbox_slots.py | 修改 | 原寫一律需要 DOSBox-X、Watcom 與 LLVM；Watcom 只有建置重建版時用到，compare 與 slowest 都不需要 |

## L30-34 4:f05fd5b1cf17

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令 | run `python tools/key_timing/test_key_timing.py`，exit 0，14 項通過；run `python tools/key_timing/test_key_timing.py -k Unit`，12 項通過 | 保留 | |
| 需要的工具；輸出位置；開始時清空；-k Unit 都不需要 | repo tools/key_timing/test_key_timing.py | 修改 | 原寫每次都先清空、只說 `-k Unit` 不需要 DOSBox-X；清空只在需要 DOSBox-X 的類別開始時做，`-k Unit` 也不需要 Watcom 與 LLVM。刪去「全部約 1 分鐘」：時間隨機器與排隊而變，實跑是 115 秒 |

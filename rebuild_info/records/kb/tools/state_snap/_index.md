# tools/state_snap/_index.md

判斷者：agent
commit：ba87d3c63

## L1-3 2:d1836f140141

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種戰場快照呼叫不到的函式從補拍的快照出發 | repo tools/state_snap/state_snap.py:2-22；repo tools/timing/snapshots.md | 保留 | |
| 規格寫明存檔、按鍵、檢查點與快照必須滿足的條件 | repo tools/state_snap/state_snap.py:112-162；repo tests/timing/snap/battle_field_menu.md | 保留 | |
| 原版與重建版各拍一張，檢查通過才寫出 | repo tools/state_snap/state_snap.py:245-279,370-385,408-425；run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，exit 0，兩邊各一張 | 修改 | 原寫「兩邊」，這份文件前面沒有交代是哪兩邊 |
| 三個工具的規格以 `snapshot 規格.md` 引用，每次使用前再檢查 | repo tools/timing/timing.py:338-341,455-472；repo tools/emu/emu.py:300-306,393-405；repo tools/func_io/func_io.py:134-147 | 保留 | |

## L5-11 6:e731cbcefdba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫法、拍得到的狀態、呼叫鏈的限制、快照被拒絕寫在 `spec.md` | repo tools/state_snap/spec.md | 保留 | |
| 戰場快照進入的函式與原版到不了的函式看 `reach.md` | repo tools/state_snap/reach.md；repo tools/state_snap/reach.py | 保留 | |
| 現有的規格與新增時的登記看 `tests/timing/snap/_index.md` | repo tests/timing/snap/_index.md | 改成連結 | 原來在「測試」一節寫「每份規格都要列在該資料夾的表中，否則測試失敗」；正本在 `tests/timing/snap/_index.md`，這裡只留「新增規格時登記」的指引 |

## L13-17 4:1cfbf8cd1bb9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `take`、`check` 的參數：規格可給多份，`--sides` 預設 `orig,rebuild` | repo tools/state_snap/state_snap.py:408-425；run `python tools/state_snap/state_snap.py take --help`，用法相同 | 保留 | |

## L18-19 2:52790cc12a2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `reach.py` 的 `--chapters`，預設 `1-30` | repo tools/state_snap/reach.py:212-223；run `python tools/state_snap/reach.py --chapters 1`，exit 0，印出時序敏感與計算類兩類函式各有幾個被進入 | 保留 | |

## L20-27 6:508b6509bb1b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 方括號內是預設值 | repo tools/state_snap/state_snap.py:414；repo tools/state_snap/reach.py:214 | 修改 | 新增：原來沒有說明方括號的意思 |
| 邊的寫法同計時快照；原版取自共用快取，沒有才拍 | repo tools/state_snap/state_snap.py:322-367；repo tools/timing/timing.py:101-146；run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，exit 0，原版 produced（快取中沒有）、重建版 taken | 保留 | |
| `check` 只重做使用前的檢查，邊只需要名稱 | repo tools/state_snap/state_snap.py:388-403,408-425；repo tools/timing/timing.py:125-126；run `python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md`，exit 0，兩邊 ok | 修改 | 補上不重拍，以及自己給建置的邊只寫名稱即可 |
| 改了 src/ 之後 `take` 與使用它的工具的 `snap` 都要重做，EXE 必須相同 | repo tools/state_snap/state_snap.py:222-228；repo tools/timing/timing.py:149-158,462-470；repo tools/emu/emu.py:399-403 | 保留 | |
| EXE 改變時這一邊的舊快照全部刪除，用到的規格都要重拍 | repo tools/emu/battlesnap.py:161-170；repo tools/timing/timing.py:129-146 | 修改 | 新增：`take` 一份規格就會讓同一邊其他規格的舊快照消失，使用者要知道 |
| 輸出位置，三個工具都從這裡讀 | repo tools/state_snap/state_snap.py:60,272-276；repo tools/timing/timing.py:465；repo tools/emu/emu.py:166-168 | 保留 | |
| 結束碼與需要的環境 | repo tools/state_snap/state_snap.py:362-367,425；repo tools/emu/emu.py:128-136；repo tools/wgd/keyinj.py:115-155；repo tools/timing/timing.py:101-114；repo tools/state_snap/frames.py:28；run 匯入 `state_snap` 後列出已載入的外部套件，本工具用到的只有 `capstone` | 修改 | 新增：原來只在「測試」一節寫需要的環境，沒有寫指令本身的 |

## L29-37 8:cf5eca01d432

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `state_snap.py` 的內容，`verify` 由三個工具在開快照時呼叫 | repo tools/state_snap/state_snap.py:222-240；repo tools/timing/timing.py:470；repo tools/emu/emu.py:402 | 保留 | |
| `frames.py` 從堆疊還原呼叫鏈 | repo tools/state_snap/frames.py:62-98 | 保留 | |
| `reach.py` 是涵蓋量測 | repo tools/state_snap/reach.py:130-161 | 保留 | |
| `NoCallers.java` 只讀，判定原版到不了的函式，輸出格式寫在開頭 | repo tools/state_snap/NoCallers.java；repo tools/state_snap/reach.py:164-180 | 修改 | 原來與 `reach.py` 擠在同一列，看不出它是由 `reach.py` 執行的 Ghidra script |
| 檔案清單與資料夾現況相同 | run `git ls-files tools/state_snap`，8 個檔都在這個表或「要做某件事時讀哪一份」的表中（本檔除外） | 保留 | |

## L39-47 7:8342dc717e85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與 `-k Unit` | repo tools/state_snap/test_state_snap.py；run `python tools/state_snap/test_state_snap.py -k Unit`，23 項 OK、exit 0；run `python tools/state_snap/test_state_snap.py`，24 項 OK、exit 0 | 保留 | |
| 加 `-k Unit` 時不執行 DOSBox-X、不需要 Ghidra，但要裝有 DOSBox-X 與 LLVM | repo tools/wgd/origcache.py:152-165；repo tools/wgd/keyinj.py:115-134；repo tools/dosbox_slots/dosbox_slots.py:118-125；repo tools/state_snap/state_snap.py:304-319 | 修改 | 原寫「不需要 DOSBox-X」；它不執行 DOSBox-X，但快取指紋的測試要讀 DOSBox-X 執行檔的雜湊與 clang、ld.lld 的版本，沒有安裝就會失敗 |
| 執行時間 | run `python tools/state_snap/test_state_snap.py -k Unit`，39 秒；run `python tools/state_snap/test_state_snap.py`，442 秒 | 修改 | 原寫「約 15 秒」，實測較久；整支的時間原來沒有寫 |
| 不加時建置重建版並實際拍快照，需要的環境 | repo tools/state_snap/test_state_snap.py；run `python tools/state_snap/test_state_snap.py`，log 中有建置重建版、兩邊各拍一張與計數 | 保留 | |
| 輸出位置、先清空、不要同時跑兩份 | repo tools/state_snap/test_state_snap.py | 修改 | 新增：會寫檔的每一項開始時都清空同一個資料夾，兩份同時跑會互相刪除 |

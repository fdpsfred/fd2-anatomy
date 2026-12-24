# ghidra_align — Ghidra 對齊比對

機械比對 Ghidra 與 src/ 的兩個層級：每個遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`）的簽章、呼叫慣例、plate、區域變數與 flow override；以及 struct、union、enum、整數常數、`data_fd2_` 全域，與資料位址上的註解。名稱、型別與標頭以 src/ 為準，Ghidra 跟隨。腳本只比對與點名，不做決定，也不改 Ghidra 或 src/。寫法規則見 [`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md) 與 [ADR 0002](../../docs/adr/0002-enum-names-fixed-width-storage.md)。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 看懂報告中某個 kind 的條件 | `kinds.md` |
| 查 src/ 的標頭、enum 註解、呼叫慣例、版面、全域與常數怎麼被辨認；處理 `src-unparsed`、`src-ambiguous`、`pragma-aux` | `src_side.md` |
| 記錄保留的 flow override 或沒有 src/ 定義的函式 | 下面的「判斷者紀錄」與 `rebuild_info/records/ghidra/_index.md` |

## 執行

```
python tools/ghidra_align/ghidra_align.py                 # 全部遊戲函式、型別與全域
python tools/ghidra_align/ghidra_align.py --list          # 另外印出每一筆差異
python tools/ghidra_align/ghidra_align.py --only A,B      # 只比對列出的函式
python tools/ghidra_align/ghidra_align.py --out DIR       # 輸出到 workspace/ 底下的其他目錄
python tools/ghidra_align/ghidra_align.py --data          # 只比對全域的標頭與資料位址的註解，幾秒完成
python tools/ghidra_align/ghidra_align.py --src-only [--only A,B]   # 只做不需要 Ghidra 的檢查
```

- 除了 `--src-only`，都需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。每次執行先清空輸出目錄，再重新收集。
- 有任何差異或紀錄錯誤時結束碼是 1。
- `--only` 不比對型別、常數與全域，也不檢查清單外函式的紀錄是否過期。
- `--src-only` 只讀 src/，逐行印出差異，不寫檔。它檢查函式的 `proto-type`、`enum-width`、`header-missing`、`hungarian-name` 與標頭不只一份的 `src-ambiguous`；不加 `--only` 時另外檢查型別層級的 `enum-width` 與 `stale-name`，以及 `global-header`。第 3 階段的送件以它檢查單位改寫的函式。
- src/ 程式碼中的 `hungarian-name` 只有 `--src-only` 會檢查；完整執行只檢查 Ghidra 的區域變數。

## 輸出

寫到 `workspace/ghidra_align/`（`--data` 是 `workspace/ghidra_align_data/`）。`report.tsv` 每筆差異一列，欄位是 `scope name where kind detail`：`scope` 是 `func`、`type`（型別、enum、常數）、`global` 或 `data`（資料的註解）；`where` 是函式入口、標籤位址、src/ 的 `檔案:行` 或 Ghidra 的型別路徑。其餘檔案是從 Ghidra 收集的事實，欄位與型別描述的寫法見 `AlignFacts.java` 開頭。

## 判斷者紀錄

放在 `rebuild_info/records/ghidra/`，格式見該資料夾的 `_index.md`。紀錄錯誤以 `RECORD-ERROR` 開頭印出，包括：

- 缺檔、表頭或欄數不對、有空欄、重複、判斷者是 `script`，或依據不是指令起點、範圍遞減。
- `flow_overrides.tsv` 過期：指令上已沒有 override，或所在函式、override 種類與紀錄不同。
- `no_src.tsv` 過期：函式不是 Ghidra 的遊戲函式，或 src/ 已有它的定義。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `ghidra_align.py` | 收集、解析 src/、讀判斷者紀錄、比對並寫報告。`tools/rewrite_run/ghidra_sync.py`、`tools/data_design/` 與 `tools/english_check/` 也使用它的解析 |
| `AlignFacts.java` | 收集事實的 Ghidra script，只讀不改 |
| `test_ghidra_align.py` | 測試 |

## 測試

```
python tools/ghidra_align/test_ghidra_align.py [類別 ...]
```

需要 Ghidra 開著 FD2.LE；只跑 `SrcParsing TypeParsing`（解析 src/ 的部分）時不需要。輸出寫到 `workspace/ghidra_align/test/`，每次先清空；指定類別或測試名時各用自己的 `test_<雜湊>/`，所以不同的類別可以同時跑。

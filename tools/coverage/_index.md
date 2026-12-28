# coverage — 涵蓋率檢查

檢查 Ghidra 的函式是否涵蓋全部遊戲程式碼。Ghidra MCP 的 `find_code_gaps` 對本程式無效，所以用這個工具代替；無效的原因與檢查的結論見 [`code_coverage.md`](../../rebuild_info/link/code_coverage.md)。

工具只列事實並做封閉事實檢查。不屬於任何函式的範圍是不是遊戲程式碼，由判斷者逐段決定，結論也寫在 `code_coverage.md`。

| 檔案 | 內容 |
| --- | --- |
| `coverage.py` | 命令列：重新收集事實、檢查，寫出報告 |
| `CoverageFacts.java` | Ghidra script：列出事實檔；由 `coverage.py` 執行，對 Ghidra 只讀 |
| [`rules.md`](rules.md) | 名詞的定義、七項檢查的條件、報告列出哪些事實 |
| `test_coverage.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/coverage/coverage.py            # 輸出到 workspace/coverage/
python tools/coverage/coverage.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再由 Ghidra 重新列出事實，不沿用任何既有資料。輸出目錄要是 `workspace/` 底下的子目錄，否則拋例外（`workspace/` 本身也不行）。
- 預設的輸出目錄包含測試的輸出目錄 `workspace/coverage/test/`，測試執行中不要用預設目錄執行。
- 報告同時印出來。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後；腳本沒有在 FD2.LE 上執行完成，或少了任何一個事實檔時拋例外。
- 執行約 5 秒；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 只要事實檔時，也可以從 Ghidra MCP 的 `run_ghidra_script` 直接執行 `CoverageFacts.java`，唯一的參數是輸出目錄，必填。

## 輸出（`workspace/coverage/`）

全部是 UTF-8、LF。`.tsv` 以 tab 分隔，第一行是欄名，位址是不帶 `0x` 的小寫十六進位，各欄意義寫在 `CoverageFacts.java` 開頭。同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `objects.tsv` | LE object table 的每個 object 與對應的 Ghidra 區塊 |
| `functions.tsv` | 每個函式的入口、本體範圍、大小、指令數、是否在程式碼物件內 |
| `runs.tsv` | 程式碼物件中不屬於任何函式本體的每一段最大連續範圍，與前後的函式 |
| `units.tsv` | 程式碼物件中的每個 code unit（指令、資料或未定義 byte），整個落在函式本體內的指令除外 |
| `flows.tsv` | 每個函式的指令跳出自身本體的流程（跳躍、呼叫、落入），與沒有已知目標的計算流程 |
| `refs.tsv` | 指向程式碼物件、而 `flows.tsv` 沒列的參考：全部非流程參考，以及來源不在函式內的流程參考；附是否有 fixup 支持 |
| `fixups.tsv` | 目標在程式碼物件內的每個 fixup 位址 |
| `elsewhere.tsv` | 程式碼物件以外的指令 |
| `report.txt` | `coverage.py` 的報告，內容見 [`rules.md`](rules.md#報告) |

## 測試

```
python tools/coverage/test_coverage.py
```

除了執行 `coverage.py` 需要的環境，還需要真實遊戲檔 FD2.LE。輸出寫到 `workspace/coverage/test/`。Ghidra 只開著 FD2.LE 時，「拒絕在其他程式上執行」那一項會略過。

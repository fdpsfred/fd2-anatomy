# data_rollcall — 資料點名

點名 Ghidra 的資料面：每個資料標籤、沒有名稱的位址與沒有 fixup 支持的引用是否都有歸宿，資料定義是否沒有缺陷（或缺陷有附理由的例外），`data/` 紀錄的認領與全域型別是否成立。點名只檢查紀錄有沒有、格式對不對、紀錄寫的處置 Ghidra 是否已經照做，不判斷內容對錯，也不填寫或修改任何紀錄。Ghidra 端只讀不改。紀錄的格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 標題以 `data/` 與 `exceptions/` 開頭的兩節。

| 檔案 | 內容 |
| --- | --- |
| `data_rollcall.py` | 命令列：重新收集事實、檢查紀錄，寫出報告與清單；`tools/data_design/` 等工具也引用它的函式 |
| [`checks.md`](checks.md) | 點名的對象、資料定義缺陷的條件、十一項檢查 |
| `test_data_rollcall.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務；也需要 Watcom 的 `H` 資料夾（以 `%WATCOM%` 尋找，沒有設定時用 `%USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a`）。

```
python tools/data_rollcall/data_rollcall.py --complete              # 完整點名 rebuild_info/records/，輸出到 workspace/data_rollcall/
python tools/data_rollcall/data_rollcall.py --records DIR --out DIR # 點名其他紀錄目錄，輸出到 workspace/ 底下的其他目錄
```

| 選項 | 作用 |
| --- | --- |
| `--complete` | 檢查 10 另外要求詞彙類別的每筆逐筆歸類紀錄都被認領，檢查 11 另外要求封閉清單的每個 `uint32` 全域都已決定。`git` 要讀得到 `checks.md` 寫的基準 commit |
| `--records DIR` | 紀錄目錄，預設 `rebuild_info/records/` |
| `--out DIR` | 輸出目錄，預設 `workspace/data_rollcall/`；必須在 `workspace/` 底下，否則拋例外 |

- 每次執行先清空輸出目錄，再重新收集全部事實，不沿用任何既有資料。
- 報告同時印出來；任一檢查失敗就以 exit 1 結束。
- 執行約一分鐘；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 在還沒接上主線改名的 worktree 中執行時，收集到的名稱會先換回這個 checkout 的寫法再比對（[改名紀錄](../rewrite_run/problems.md#改名紀錄)）。

## 輸出（`workspace/data_rollcall/`）

全部是 UTF-8、LF；`.tsv` 以 tab 分隔，第一行是欄名。Ghidra、`src/` 與紀錄都沒有改變時，重複執行的全部輸出逐 byte 相同。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `report.txt` | | 各種對象的歸宿筆數、缺陷筆數與有例外的筆數、與直接位址封閉事實重疊的逐筆歸類紀錄數、被認領的紀錄數、已決定型別的全域數，最後是各檢查的失敗筆數與每項檢查的前 10 筆 |
| `failures.txt` | | 每筆失敗一行；沒有失敗時是空檔 |
| `destinations.tsv` | `kind addr label place destination record` | 每個資料標籤（`label`）、沒有名稱的位址（`dat`）、沒有 fixup 支持的引用（`ref`）一列：位置、歸宿（`src/ same name`、`closed fact fix_off32_`、紀錄的處置或 `none`）與紀錄的位置 |
| `defects.tsv` | `defect func detail exception` | 每個資料定義缺陷與它的例外紀錄 |
| `data_evidence/` | | [`tools/data_evidence/`](../data_evidence/_index.md) 的證據檔（`items.tsv`、`access.tsv`、`report.txt`） |
| `rollcall/` | | [`tools/rollcall/`](../rollcall/_index.md) 以 `--overlap` 的規則點名的輸出與它的事實（含 `evidence/`） |
| `facts/` | | `tools/data_evidence/DataFacts.java` 的事實檔 |

`test_data_rollcall.py` 以這個表核對 `destinations.tsv` 與 `defects.tsv` 的欄名，改欄位時兩邊一起改。

## 測試

```
python tools/data_rollcall/test_data_rollcall.py
```

除了執行 `data_rollcall.py` 需要的環境，還需要真實遊戲檔；Ghidra 的狀態要與 `ghidra_snapshot/` 相同；`rebuild_info/records/` 底下（含 `kb/`）不能有未 commit 的改動，否則測試一開始就列出那些檔案並停止。測試不改 Ghidra，執行約 13 分鐘。輸出寫到 `workspace/data_rollcall/test/`，以預設輸出目錄執行 `data_rollcall.py` 會把它清掉，所以兩者不要同時執行。

# worklist — 判斷者的證據工作清單與處理順序

把遊戲函式分成處理單位（一個函式，或必須一起讀的一組函式），為每個單位寫出一份工作清單：列出它在全集（[`tools/universe/`](../universe/_index.md)）中的每個 key 與指令文字，並在同一列接上 [`tools/frame/`](../frame/_index.md) 的框架位移與 [`tools/evidence/`](../evidence/_index.md) 的立即數、位址來源證據；另外依呼叫圖排出由葉往根的處理順序。清單只列舉 key 與證據，不做任何歸類；單位與順序只用來安排閱讀與派工。Ghidra 端只讀不改。

[`tools/classify_run/plan.py`](../classify_run/_index.md) 與 [`tools/rewrite_run/plan.py`](../rewrite_run/_index.md) 以它排出要派工的單位。

| 檔案 | 內容 |
| --- | --- |
| `worklist.py` | 命令列：重新收集證據、分組、排序、檢查，寫出清單與報告 |
| [`rules.md`](rules.md) | 哪些函式併成一個單位、處理順序怎麼排、檢查項目 |
| `BodyRanges.java` | Ghidra script：輸出每個遊戲函式本體的位址範圍。本工具、`tools/rollcall/` 與 `tools/data_evidence/` 的測試，以及 `tools/english_check/english_check.py` 使用它；第二個參數寫 `all` 時輸出全部函式（含程式庫），`tools/kb_rollcall/facts.py` 這樣用 |
| `test_worklist.py` | 測試；讀遊戲檔與反組譯的輔助函式也供 `tools/rollcall/` 與 `tools/data_evidence/` 的測試引用 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/worklist/worklist.py                         # 全部單位，輸出到 workspace/worklist/
python tools/worklist/worklist.py --func F [--func F2]    # 只寫出含這些函式的單位的清單
python tools/worklist/worklist.py --group F1,F2,...       # 另外把這些函式併成一個單位（可重複）
python tools/worklist/worklist.py --out DIR               # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再重新收集全部證據，不沿用任何既有資料。輸出目錄要是 `workspace/` 底下的子目錄，否則拋例外（`workspace/` 本身也不行）。
- `--func` 只影響寫出哪些清單；單位、順序與檢查永遠涵蓋全部遊戲函式。
- `--group` 用在需要一起讀、但規則不會自動併組的函式，例如共用尾段的擁有者與進入它的函式（[共用尾段](../rollcall/checks.md#共用尾段)）。
- 報告同時印出來。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後；`--func` 或 `--group` 給的名稱不是遊戲函式也算檢查失敗。
- 執行約一分鐘；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。

## 輸出（`workspace/worklist/`）

全部是 UTF-8、LF。`.tsv` 以 tab 分隔，第一行是欄名；位址欄是 8 位小寫十六進位。同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `units/<unit>.tsv` | 工作清單，每個 key 一列，依全集順序：`key kind func instr frame note ghidra cause other_walks value imm_size fact fixup op subject how check released group via acc_size form g a idx stk c terms addr labels inner dynamic item text`。`kind` 是 key 的種類；其餘各欄見下 |
| `units/<unit>.txt` | 單位的上下文：編號、層級、併組理由、成員與各種 key 數；等待的 callee 單位、單位內的邊、等待它的 caller 單位；間接呼叫與候選；片段的進入者與 ESP；離開與跳進成員本體的邊；成員立即數的延伸路徑（沒有以 asm 驗證，每一步都要自己確認） |
| `units.tsv` | 每個單位一列，依處理順序：`n unit level members reasons deps`（`reasons` 是併組理由，`deps` 是它等待的單位） |
| `edges.tsv` | 排序用的邊：`caller callee kind instr` |
| `report.txt` | 單位、層級、邊與間接呼叫的統計，多個函式或有理由的單位，跳進其他函式中段的邊，最後是檢查結果 |
| `frame/`、`evidence/` | 這次重新收集的 `tools/frame/` 與 `tools/evidence/` 輸出（各含一份全集） |

工作清單中只有與 key 種類相符的欄位有值：

| 欄位 | 有值的 key | 來源與意義 |
| --- | --- | --- |
| `frame`～`other_walks` | `S:` 與堆疊 `D:` | `frame.tsv`，見 [`tools/frame/_index.md`](../frame/_index.md)。`frame` 以所在函式自己的入口為準；從其他函式走進來時的位移在 `other_walks`。一個 key 涵蓋多個運算元時以 ` \| ` 分隔 |
| `value`～`group` | `I:` | `imm.tsv`，見 [`tools/evidence/fields.md`](../evidence/fields.md)；`imm_size` 是該檔的 `size` |
| `via`～`item` | `M:` 與非堆疊 `D:` | `addr.tsv`，見 [`tools/evidence/fields.md`](../evidence/fields.md)；`acc_size` 是該檔的 `size` |

清單中 `fact` 欄有值的立即數是封閉事實。直接位址的封閉事實不在清單裡標出，由[點名](../rollcall/_index.md)算出。

`test_worklist.py` 以這一節核對程式的欄名，改欄位時兩邊一起改。

## 測試

```
python tools/worklist/test_worklist.py
```

除了執行 `worklist.py` 需要的環境，還需要真實遊戲檔與 Python 套件 `capstone`。輸出寫到 `workspace/worklist/test/`。

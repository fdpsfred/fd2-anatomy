# rollcall — 判斷者紀錄的點名

檢查 `rebuild_info/records/` 中三種以函式為單位的判斷者紀錄（逐筆歸類、函式層級判斷、靜態 review 對照紀錄）：該有的紀錄是否都有、格式是否正確、依據的位址是不是真的指令。點名不回答判斷對不對，也不填寫或修改任何紀錄。Ghidra 端只讀不改。紀錄的格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md)。

| 檔案 | 內容 |
| --- | --- |
| `rollcall.py` | 命令列：重新收集事實、算出封閉事實、檢查紀錄，寫出報告與三個清單；資料點名等工具也引用它的函式 |
| `RollcallFacts.java` | Ghidra script，收集指令、流程與堆疊位址複製的事實 |
| [`checks.md`](checks.md) | 十項檢查的內容、封閉事實的條件、`--overlap` 與 `--transcribed` 的規則、堆疊位址複製與共用尾段的定義 |
| `test_rollcall.py` | 測試 |
| `testdata/classify/` | 測試用的逐筆歸類紀錄：11 個函式，由判斷者寫成，不含封閉事實。它們不是正式紀錄 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務；也需要 Watcom 的 `H` 資料夾（以 `%WATCOM%` 尋找，沒有設定時用 `%USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a`）。

```
python tools/rollcall/rollcall.py --complete classify,functions,review --overlap --transcribed  # 完整點名 rebuild_info/records/，輸出到 workspace/rollcall/
python tools/rollcall/rollcall.py --overlap --transcribed --records DIR --out DIR               # 點名其他紀錄目錄，輸出到 workspace/ 底下的其他目錄
```

| 選項 | 作用 |
| --- | --- |
| `--complete` | 要求每個函式都有所列種類的紀錄：`classify`、`functions`、`review`，以逗號分隔，也可以重複給。不加時只檢查已經寫了的紀錄 |
| `--overlap` | 允許直接位址的封閉事實保留逐筆歸類紀錄，但紀錄要寫出它的對象（[規則](checks.md#與資料定義修正的重疊)）。正式紀錄中有這種紀錄，不加這個選項就會失敗 |
| `--transcribed` | 要求每筆 `named_const` 的 `target` 整筆都是 src/ 寫法（[規則](checks.md#named_const-的-src-寫法)） |
| `--records DIR` | 紀錄目錄，預設 `rebuild_info/records/` |
| `--out DIR` | 輸出目錄，預設 `workspace/rollcall/`；必須是 `workspace/` 底下的資料夾，不能是 `workspace/` 本身，否則拋例外 |

- 每次執行先清空輸出目錄，再重新收集全部事實，不沿用任何既有資料。
- 報告同時印出來，失敗的項目列在最後；有任何失敗就以 exit 1 結束。腳本沒有在 FD2.LE 上跑完時拋例外。
- 執行約一分鐘；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 在還沒接上主線改名的 worktree 中執行時，收集到的名稱會先換回這個 checkout 的寫法再比對（[改名紀錄](../rewrite_run/problems.md#改名紀錄)）。
- 也可以從 Ghidra MCP 直接執行 `RollcallFacts.java`，只得到 `facts/` 的兩個檔。唯一的參數是輸出目錄，而且必填。

## 輸出（`workspace/rollcall/`）

全部是 UTF-8、LF。`.tsv` 以 tab 分隔，第一行是欄名；位址欄是 8 位小寫十六進位。同一個 Ghidra 狀態、同一份紀錄重複執行，全部輸出逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `report.txt` | 紀錄數、封閉事實筆數、每種 key 的筆數（全集、封閉事實、已記錄、已決定、待決、未記錄）、待決清單、區塊範圍的長度、堆疊位址複製的引用情形、共用尾段，最後是失敗清單。加上 `--overlap` 時，重疊的 key 同時算進封閉事實與已記錄 |
| `closed_facts.tsv` | `key func fact`：這次算出的封閉事實 |
| `stack_copies.tsv` | `func instr regs checked cited text`：堆疊位址複製；`checked` 是這次是否檢查它的引用，`cited` 是引用它的紀錄 |
| `shared_tails.tsv` | `target owner entrants only_closed_facts instrs keys`：共用尾段；`keys` 的每一項是 `key=事實`，不是封閉事實的寫成 `key=open` |
| `facts/instrs.tsv` | `instr len func succs text`：程式的每條指令。`func` 是本體含它的遊戲函式，其他指令為空；`succs` 是遊戲函式的指令自己的後繼（往下一條與跳躍目標，不採用 Ghidra 的 flow override；`CALL` 接下一條，`RET` 沒有） |
| `facts/stackcopy.tsv` | `func instr regs text`：把堆疊位址寫進 ESP 以外一般暫存器的指令 |
| `evidence/` | 這次重新收集的 [`tools/evidence/`](../evidence/_index.md) 輸出（含全集） |

`test_rollcall.py` 以這個表核對實際輸出的欄名，改欄位時兩邊一起改。

## 測試

```
python tools/rollcall/test_rollcall.py
```

除了執行 `rollcall.py` 需要的環境，還需要真實遊戲檔與 Python 套件 `capstone`，而且正式紀錄本身要點名通過。輸出寫到 `workspace/rollcall/test/`。執行約 20 分鐘。

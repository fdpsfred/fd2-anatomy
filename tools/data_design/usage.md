# data_design 的用法

各工具的輸出都在 `workspace/data_design/` 底下，每次執行先清空自己的輸出目錄；`--out` 只能指到 `workspace/` 底下的其他目錄。這裡列出的指令中，除了 `renames.py`、`test_renames.py` 與 `unit.py` 的 `expand`、`done`，都需要 Ghidra 開著 FD2.LE、Ghidra MCP 在 127.0.0.1:8089。

## transcribe.py

```
python tools/data_design/transcribe.py [--unit U] [--complete] [--settled] [--out DIR]
python tools/data_design/transcribe.py --write [--out DIR]
```

逐筆歸類紀錄被資料物件認領之後，`target` 整筆是反引號內的 src/ 寫法（認領的寫法在資料物件紀錄的 `## 紀錄對應`），判斷者原先的中性寫法接在同一列 `note` 的最後，前面有標記「【中性寫法】」。這支工具在副本上做這個轉換並點名副本，欄位的規定見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md)。

- **讀哪個版本**：資料物件紀錄讀 HEAD 已 commit 的，逐筆歸類紀錄讀工作目錄的。改了資料物件紀錄要先 commit，或以 `--unit U` 另外讀入單位 U 在工作目錄中的紀錄。
- **不加 `--write`**：不改 `rebuild_info/records/`，只在輸出目錄的副本中轉換。
- **`--write`**：檢查沒有任何失敗時，把有變動的檔寫回 `rebuild_info/records/classify/`。要換掉的檔若在檢查期間被改過，就一個都不寫。它等同加上 `--complete`，不能與 `--unit`、`--settled` 併用。
- **`--complete`**：每一筆 `named_const` 的 `target` 都必須整筆是 src/ 寫法，沒有被認領的也算失敗。
- **`--settled`**：另外要求每筆被認領的紀錄 `target` 已經是認領的寫法，而且每筆詞彙類別（`named_const`、`struct_field`、`field_selector`、`field_offset`、`global`）的紀錄都有資料物件認領。兩邊不一致時，若資料物件紀錄是對的，commit 它之後執行 `--write`。

轉換只改 `target` 與 `note` 兩欄。`target` 已是認領的寫法時整列不動；`note` 已有標記時不再加第二段。所以對已轉換的紀錄重跑不會改變任何內容。退回（寫法是 `-`）的列不轉換。

下列任何一項都會列出並以結束碼 1 結束：

- 認領的 key 不是逐筆歸類紀錄的 key，或被兩列認領。
- 認領的寫法是空的，或含有反引號、tab、可列印 ASCII 以外的字元。
- 逐筆歸類紀錄那一行沒有 `target` 欄或 `note` 欄。
- `## 紀錄對應` 不是三欄的表格。
- 副本點名（`tools/rollcall/`）比轉換前多出失敗，例如 `named_const` 的寫法用了 header 沒有的識別字。
- 加了 `--settled` 而兩邊還不一致。

輸出在 `workspace/data_design/transcribe/<單位，沒有 --unit 時是 _head>/`：`transcribed.tsv`（每筆認領的新舊寫法）、`report.txt`，以及轉換後的副本 `records/`。

## renames.py

```
python tools/data_design/renames.py [--base REV] [--write] [--out DIR]
```

逐筆歸類（`classify/`）的 `target`、`note` 兩欄與函式層級判斷（`functions/`）的全文，必須使用今天存在的名稱。這支工具拿 REV（預設是詞彙設計開始前的 commit）與 HEAD 的 Ghidra 快照、src/ 比對，列出兩種情形。快照從 git 讀，所以 Ghidra 改名後要先匯出快照並 commit。

- **可以由腳本改名的標籤**：同一個位址的標籤在兩份快照中名稱不同，而且只多出一個名稱、舊名今天沒有別的用途、同一個舊名沒有在別處改成另一個新名。`--write` 把它們換成新名。同一行已經同時有新舊名時不改，列在 `both.tsv`，由判斷者決定。
- **已經不存在的識別字**：反引號中的識別字在 REV 存在、今天不存在，列在 `stale.tsv`，由判斷者逐處讀過後改寫。反引號內整段是檔案路徑時不拆開檢查；路徑要有 `/`，結尾是帶副檔名的檔名或 `/`。

仍有可以改名而還沒改的標籤、同時有新舊名的行，或已經不存在的識別字時，結束碼是 1。輸出在 `workspace/data_design/renames/`：`renames.tsv`、`applied.tsv`、`both.tsv`、`stale.tsv`、`report.txt`。

名稱本身仍存在，只是某個 struct 的欄位改了名或換了位移的敘述，這支工具看不出來，要由判斷者讀出。

## plan.py

```
python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv [--out DIR]
```

為單位清單中的每個單位列出候選紀錄與 Ghidra 項目，約兩分鐘，預設寫到 `workspace/data_design/plan/`。使用 `unit.py` 的 `expand`、`check`、`commit` 之前要先執行它。單位清單的欄位是 `unit seeds followups note`，種子的種類（`struct:`、`name:`、`range:`、`param:`、`value:`、`rest:`）與每個輸出檔的欄位寫在 `plan.py` 開頭。

- 單位清單旁的 `data_unit_keys/<單位>.tsv`（欄位 `key from note`）是逐筆指派給該單位的 key；一個 key 只能在一份清單中。
- 已 commit 的單位若紀錄檔還在而不在單位清單中，或清單的格式有錯，就停下。
- 印出的最後一段是還沒有任何單位涵蓋的紀錄、Ghidra 項目與 `uint32` 全域的筆數；三者都是 0 表示沒有東西要設計。

## unit.py

```
python tools/data_design/unit.py expand --unit U
python tools/data_design/unit.py check  --unit U [--stage design|final] [--also U2[,U3]]
python tools/data_design/unit.py commit --unit U --n n --total N --summary 一行摘要 [--redo COMMIT] [--also U2[,U3]]
python tools/data_design/unit.py done
```

前三個指令以 `--plan DIR` 指定 `plan.py` 的輸出目錄，預設是 `workspace/data_design/plan/`。

- `expand`：把紀錄的 `## 決定` 與 `## 個別決定` 展開成 `## 紀錄對應`，直接寫回紀錄檔；決定表有錯或沒有涵蓋全部必要候選時也會寫回，並列出錯誤、以結束碼 1 結束。
- `check`：點名 HEAD 已 commit 的資料物件紀錄加上單位 U 在工作目錄中的紀錄，只報告屬於 U 的失敗。`--stage design` 用在還沒套用的時候，不要求審核結果，也不要求名稱已在 header、標籤的處置已在 Ghidra 做完；`--stage final`（預設）全部要求，並做一次 `transcribe.py` 的檢查。
- `commit`：先做 `final` 的 `check`，再存檔 Ghidra、以 `ghidra_apply.py` 乾跑確認沒有漏掉的修改、匯出快照、確認沒有 error bookmark，最後 commit 單位的紀錄、`src/`、`tests/`、`ghidra_snapshot/` 與 `tools/src_refine/data/`。執行前要先以 `tools/rewrite_run/merge_queue.py attribution set` 設定署名行（見 [`queues.md`](../rewrite_run/queues.md)），沒有設定就拒絕。單位已經 commit 時不做任何事；要重新 commit 時以 `--redo` 指定它目前的 commit。
- `done`：列出歷史中帶 `Data-Object` trailer 的單位與最新的 commit。
- `--also`：同時檢查並 commit 這次一起改到的其他單位的紀錄，它們必須已在 HEAD 中。

**已 commit 單位的 `check` 失敗不代表紀錄錯了。** 決定表以當時證據的用途（例如反編譯器給的區域變數名稱）分組，之後 Ghidra 或 src/ 改名，舊的決定列就找不到成員。已 commit 的紀錄以 `## 紀錄對應` 為準，由 `python tools/data_rollcall/data_rollcall.py --complete` 與 `transcribe.py --complete --settled` 檢查；要改認領的寫法時直接改 `## 紀錄對應`，不要對舊的決定表執行 `expand`，否則找不到成員的列會從 `## 紀錄對應` 消失。

資料點名的事實存在 `workspace/data_design/facts_cache/`，Ghidra 的狀態沒變時沿用；同一時間只有一個程序收集，其他的等它完成。

## ghidra_apply.py

```
python tools/data_design/ghidra_apply.py --unit U [--base REV] [--dry] [--hand-done]
```

改完 src/ 之後執行，把下列項目套用到 Ghidra：

- **型別**：`src/include/*.h` 的 struct、union、enum，定義在 REV（預設 HEAD）與工作目錄之間不同的，放在 `/fd2/<header 名稱>`。enum 的大小取 `/* enum X */` 註明的整數寬度，沒有註明時沿用 Ghidra 現有的大小，Ghidra 還沒有的取放得下全部成員的最小大小。
- **標籤與引用**：紀錄 `## Ghidra 標籤` 的 `刪除`、`取名`、`刪除引用`、`拆開`。
- **全域**：紀錄 `## 全域型別` 每一列的型別與名稱。src/ 有宣告時，型別必須與宣告一致。
- **函式簽章**：原型有變、或用到有變的 enum 的函式，套用 `/* enum X */` 註明的參數與回傳型別。呼叫慣例或參數位置會因此改變時算失敗。

它先試跑一次並回滾，沒有問題才在單一 transaction 內真正套用，任何一步失敗就整個回滾；`--dry` 只試跑。它不存檔，存檔與匯出快照要另外做。已經符合的項目不會再改，可以重跑。不要與其他會開 transaction 的 Ghidra 呼叫（包括試跑、`emulate_function`）同時執行：Ghidra 會把同時進行的 transaction 合併，一方回滾時另一方的修改也會消失。

下列項目它做不到，要以 Ghidra MCP 手動修改，並逐項列在紀錄「## 套用」的「### 手動」小節：

- 建立含函式型別的全域、欄位或參數（例如函式指標表）。
- 改變既有型別的大小，而該型別正被以值使用。
- 把參數或回傳改成不同大小的型別。
- 成員的值算不出來的 enum（例如用到帶參數的巨集）、註明在不同寬度整數上的 enum，或含有 bitfield、不是 `#pragma pack(1)` 的 struct 與 union。
- 同一個位址有多個標籤時，決定哪一個改名。
- 刪除或改名 header 已移除的型別；參數改名；加欄位註解。

手動做完後以 `--hand-done` 重跑，它會略過事前就看得出做不到的項目並套用其餘的；「### 手動」列出的項目數少於要略過的項目數時拒絕。印出的 note 是還要處理的事：隨舊名稱消失的欄位或 enum 成員註解，改成較短型別後空出來的 byte，以及 header 已移除、要手動刪除或改名的型別。

| 結束碼 | 意思 |
| --- | --- |
| 0 | 已套用，或沒有東西要改 |
| 1 | 真正套用時失敗，已全部回滾 |
| 2 | 有做不到的項目，什麼都沒改 |
| 3 | 已套用，但改變的內容與試跑時不同；對照 `result_trial.tsv` 與 `result_apply.tsv` 檢查後才能繼續 |

輸出在 `workspace/data_design/ghidra_apply/<單位>/`。

## 測試

```
python tools/data_design/test_data_design.py
python tools/data_design/test_ghidra_apply.py
python tools/data_design/test_transcribe.py
python tools/data_design/test_renames.py
```

- 前三份需要 Ghidra 開著 FD2.LE，內容與 HEAD 的快照一致；`test_ghidra_apply.py` 另外要求沒有未存的修改。這三份不要同時執行。`test_renames.py` 不需要 Ghidra。
- 時間依序約 31 分鐘、48 分鐘、13 分鐘、18 秒。
- 測試不改變 Ghidra 的內容，也不改 `rebuild_info/records/`。

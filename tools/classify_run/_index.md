# classify_run — 逐筆歸類的單位工具

「逐筆歸類」是判斷者讀 asm 後，為全集（[`tools/universe/`](../universe/_index.md)）中每個不是封閉事實的 key 寫下類別與依據，紀錄在 `rebuild_info/records/classify/` 與 `functions/`（格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md)）。當初把遊戲函式分成單位（一個函式，或必須一起讀的一組函式）派給判斷者，一個單位一個 commit。全部單位都已歸類並 commit，這個流程不再派工；這裡留下的程式仍被其他工具引用，不能刪除。它們不寫也不修改任何紀錄，對 Ghidra 只讀不改。

| 檔案 | 內容 | 誰在用 |
| --- | --- | --- |
| `plan.py` | `plan()`：點名、依共用尾段併組、以 [`tools/worklist/`](../worklist/_index.md) 排出單位與順序，並找出已 commit 的單位 | [`tools/rewrite_run/plan.py`](../rewrite_run/workflow.md) |
| `unit.py` | 一個單位的待判斷清單、檢查與 commit；多個行程共用的檔案鎖 `commit_lock()` 也在這裡 | `plan.py`；`tools/rewrite_run/` 用它的檔案鎖與單位名稱規則；`tools/data_design/unit.py` 用它的檔案鎖與 commit 署名 |
| `test_plan.py`、`test_unit.py` | 測試 | |

紀錄改動之後的檢查是整批點名，指令見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)，不是這裡的 `unit.py check`。

## plan.py

平常由 `tools/rewrite_run/plan.py` 以 `after_vocabulary=True` 呼叫 `plan()`；它的參數、輸出與停下來的情形寫在檔案開頭與函式的說明。

直接執行 `python tools/classify_run/plan.py [--out DIR]` 目前會以 exit 1 停在點名：命令列不加 `--overlap`，而現在的紀錄中有幾筆的 key 已經成為封閉事實，要加這個選項才會通過（見[與資料定義修正的重疊](../rollcall/checks.md#與資料定義修正的重疊)）。

## unit.py

```
python tools/classify_run/unit.py todo   --unit U --members F1,F2,...
python tools/classify_run/unit.py check  --unit U --members F1,F2,...
python tools/classify_run/unit.py commit --unit U --members F1,F2,... --n n --total N --summary 一行摘要 [--redo]
python tools/classify_run/unit.py done
```

`--unit` 是單位名稱，`--members` 是單位的全部成員。`done` 只讀 git 歷史；其餘三個需要 Ghidra 開著 FD2.LE（Ghidra MCP 在 127.0.0.1:8089），每次約 30 秒，有別的工具在用 Ghidra 時會先排隊。

| 子命令 | 做什麼 |
| --- | --- |
| `todo` | 寫出成員中需要逐筆歸類的 key（`todo.tsv`：`func key kind instr text`）與必須被引用的堆疊位址複製（`copies.tsv`：`func instr regs text`） |
| `check` | 只拿成員的紀錄檔點名，並檢查有沒有缺檔或多餘的檔；印出每個成員的紀錄數與待決數。有任何失敗就 exit 1 |
| `commit` | 先做 `check`，通過後只把成員的紀錄檔 commit，附 `Classify-Unit: <單位>` trailer。別人已 stage 的檔案不會進這個 commit |
| `done` | 列出歷史中有 `Classify-Unit` trailer 的單位，包括後來退出的單位 |

- 輸出在 `workspace/classify_run/<單位>/`，每次先清空；`--work` 可改到 `workspace/` 底下的其他目錄，`--repo` 可改用其他 repository。
- `check` 與 `commit` 點名時同樣不加 `--overlap`，所以有上述重疊紀錄的成員（例如 `fd2_show_miss_indicator`）會失敗，即使整批點名通過。
- `commit` 拒絕已經 commit 過的單位。重看過紀錄後要再 commit 時加 `--redo`；紀錄與 HEAD 完全相同時印出 `unchanged`，不 commit，exit 0。
- `commit` 的署名是 `unit.py` 中寫死的 `ATTRIBUTION`（`tools/data_design/unit.py` 也用它），執行前要先改成現在的模型與 session。

## 測試

```
python tools/classify_run/test_plan.py
python tools/classify_run/test_unit.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/classify_run/test/`；`test_unit.py` 開始時會清空整個目錄，所以兩支不要同時跑。測試中的 commit 只進測試目錄下自建的 repository。

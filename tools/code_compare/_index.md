# tools/code_compare/ -- 兩次重建版建置的逐函式機器碼比對

比對重建版自己的兩次建置（通常是改寫前與改寫後），列出機器碼不同的函式、內容不同的資料區段與受影響的函式。它只回答「這次改動有沒有改變編譯結果」，不證明與原版行為一致。唯一和原版比的是 `vs-original`，它只比指定的資料符號。

改動 `src/` 後的關卡依比對結果決定走快速通道還是完整路徑，見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「改到 code 或 data」。合併佇列（`tools/rewrite_run/merge_queue.py`）也用它判斷主線同期的改動有沒有碰到同一個單位的函式與資料。

| 要做的事 | 讀 |
|---|---|
| 判斷結果可不可信（誤報與判斷不到的情況） | [`limits.md`](limits.md) |
| 讀輸出的欄位、看懂區段名稱、查兩邊怎樣算相同 | [`output.md`](output.md) |
| 改比對方法（走訪、跳躍表、改名配對、標頭） | `code_compare.py` 開頭的說明 |

## 跑法

```bash
python tools/code_compare/code_compare.py compare <改寫前> <改寫後> [--tag T]
python tools/code_compare/code_compare.py compare base workspace/fd2_build/exe   # 所接的主線 commit 對這個 checkout 的建置
python tools/code_compare/code_compare.py compare base main                      # 合併前：所接的 commit 之後主線改了哪些函式
python tools/code_compare/code_compare.py coverage workspace/fd2_build/exe       # 程式碼中沒有被比到的非零 byte
python tools/code_compare/code_compare.py vs-original workspace/fd2_build/exe data_fd2_battle_item_effect_table
```

- **建置的寫法**：可以給資料夾（內有 `FD2.EXE` 與 `fd2.map`，或在其 `out/` 底下）、git commit，或 `base`（`HEAD` 與 `main` 的 merge-base；`base:分支` 換成別的主線分支）。commit 的建置取自 `tools/shared_cache/`，快取沒有時會當場建置，要 DOSBox-X 與 Watcom。
- **結束碼**：0 是全部相同（`compare` 印出 `ALL SAME`），1 是有不同，2 是無法判斷，原因印在 `cannot judge:` 之後。`coverage` 只列出，有沒被比到的 byte 時仍是 0。commit 建置失敗，或 commit 太舊、不能重建時，程式以 Python 的錯誤訊息中止，結束碼也是 1；有印出 `DIFFERENT` 才是比對的結果。
- **輸出**：寫在 `workspace/code_compare/<tag>/`，`--tag` 不給時每次執行會覆蓋同一種指令的上一次結果。
- **`vs-original`**：需要執行中的 Ghidra 開著 FD2.LE（位址可用 `--ghidra` 指定）。用來確認改動碰到的資料（例如改了初值或型別的表）仍與原版相同，一次可以給多個名稱；同名的 static 不只一個時要寫成 `名稱@模組`。沒有「比全部資料」的選項；給很多名稱時要逐筆判讀，見 [`limits.md`](limits.md)「vs-original 的不同不一定是錯」。

## 檔案

| 檔案 | 用途 |
|---|---|
| `code_compare.py` | 比對工具。它的介面也供其他工具使用，修改時要一併測試它們：`tools/wgd/`（`blockcov.py`、`cases.py`）、`tools/fd2_play/golden_cov.py`、`tools/code_emit/unit_scope.py`、`tools/rewrite_run/merge_queue.py` |
| `OrigSymbols.java` | `vs-original` 用的 Ghidra script（唯讀），列出原版的名稱、位址與資料項目長度 |
| `limits.md` | 已知的誤報，以及判定相同仍不能保證的事 |
| `output.md` | 比對規則、區段名稱與輸出欄位 |
| `test_code_compare.py` | 測試；其中的變體建置也供 `tools/wgd/test_blockcov.py` 使用 |

## 測試

`python tools/code_compare/test_code_compare.py [-k 類別]`，以獨立的 process 執行。`Unit` 不需要建置；其他類別在快取沒有所需的建置時要 DOSBox-X 與 Watcom；`VsOriginal` 另要 Ghidra 開著 FD2.LE。

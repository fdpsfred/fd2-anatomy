# tools/code_compare/ -- 兩次重建版建置的逐函式機器碼比對

比對重建版自己的兩次建置（通常是改寫前與改寫後），列出機器碼不同的函式、內容不同的資料區段與受影響的函式。它只回答「這次改動有沒有改變編譯結果」；與原版行為是否一致由靜態 review 與以原版為正解的差分負責。唯一和原版比的是 `vs-original`，它只比指定的資料符號。第 3 階段依比對結果決定關卡走快速通道還是完整路徑、取得受影響函式名單與要查區塊涵蓋的改變指令，並在合併前判斷主線同期的改動有沒有交集。

| 要做的事 | 讀 |
|---|---|
| 判斷結果可不可信（誤報與判斷不到的情況） | 本檔後半 |
| 讀 `compare.json` 的欄位、看懂區段名稱、查兩邊怎樣算相同 | `output.md` |
| 改比對方法（走訪、跳躍表、改名配對、標頭） | `code_compare.py` 開頭的說明 |

## 跑法

```bash
python tools/code_compare/code_compare.py compare <改寫前> <改寫後> [--tag T]
python tools/code_compare/code_compare.py compare base workspace/fd2_build/exe   # 所接的主線 commit 對這個 checkout 的建置
python tools/code_compare/code_compare.py compare base main                      # 合併前：所接的 commit 之後主線改了哪些函式
python tools/code_compare/code_compare.py coverage workspace/fd2_build/exe       # 程式碼中沒有被比到的非零 byte
python tools/code_compare/code_compare.py vs-original workspace/fd2_build/exe data_fd2_battle_item_effect_table
```

- 建置可以給資料夾（內有 `FD2.EXE` 與 `fd2.map`，或在其 `out/` 底下）、git commit，或 `base`（`HEAD` 與 `main` 的 merge-base；`base:分支` 換成別的主線分支）。commit 的建置取自 `tools/shared_cache/`，快取沒有時要 DOSBox-X 與 Watcom。
- 結束碼：0 是全部相同（`compare` 印出 `ALL SAME`），1 是有不同，2 是無法判斷，原因印在 `cannot judge:` 之後。`coverage` 只列出，有沒被比到的 byte 時仍是 0。
- `vs-original` 需要執行中的 Ghidra 開著 FD2.LE。它用來確認改動碰到的資料（例如改了初值或型別的表）仍與原版相同，比對範圍是 Ghidra 在同名標籤定義的資料項目長度。沒有「比全部資料」的功能，因為重建版與 Ghidra 切符號的粒度不同，全部比只會得到大量不是問題的不同。

## 已知誤報的方向

誤報都在保守方向（判定不同，實際上沒有改變行為），沒有已知的漏報：

- 沒有名字的資料在同一個模組之內搬到另一個符號的尾巴，或在模組之內新增、刪除：它前面那個符號的區段判定不同，引用那個符號的函式列為受影響。跨模組的搬移不會造成這種誤報，除非 map 沒有模組範圍（`module_segments` 是 `false`）。
- 目標落在一個模組那一塊的結尾附近時，「上方最近符號」是下一個模組的區段；那個區段不同時，這個函式也列為受影響。
- 兩張表的名稱互換：兩個區段與引用它們的函式判定不同；只以「上方最近符號」碰到這兩張表的函式（讀緊鄰在前的另一張表）也列為受影響。
- 函式內只有區塊的擺放位置改變時也判定不同。

## 機器碼相同仍不代表行為相同的情況

- **依賴相鄰符號的執行期越界讀取**：全域的位置移動或改名使資料版面改變，但程式碼與資料內容都不變時，本工具判定相同，越界讀到的鄰居卻已經不同。這類讀取違反 `rebuild_info/equivalence/rules.md`「跨符號讀取不變式」，由 `tools/oob_index_audit/` 與第 3 階段「找差異」的步驟負責。
- **符號後面的對齊填充**：一張表的結尾真的增減 1～3 個 byte 的 0、下一個符號又剛好對齊時，會被當成只差填充（列在 `data.padding_only`）。沒有改變的函式在較短那一邊的範圍內讀到的 byte 兩邊相同；讀到更後面的位移，在較短那一邊就是越界讀到下一個符號。

## 檔案

| 檔案 | 用途 |
|---|---|
| `code_compare.py` | 比對工具。走訪（`Build.walk_from`）也供 `tools/wgd/blockcov.py` 求區塊起點；受影響函式（`affected_functions`）供 `tools/wgd/cases.py`、`tools/fd2_play/golden_cov.py`、`tools/code_emit/unit_scope.py` 使用 |
| `OrigSymbols.java` | `vs-original` 用的 Ghidra script（唯讀），列出原版的名稱、位址與資料項目長度 |
| `test_code_compare.py` | 測試 |

## 測試

`python tools/code_compare/test_code_compare.py [-k 類別]`，以獨立的 process 執行，全部約 12 分鐘。`Unit` 不需要建置；`Head`、`StaticModules`、`CodeData`、`History`、`ModuleSegments`、`TailPadding` 在快取沒有所需的建置時要 DOSBox-X 與 Watcom；`VsOriginal` 另要 Ghidra 開著 FD2.LE。

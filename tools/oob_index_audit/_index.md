# tools/oob_index_audit/

靜態掃描 `src/` 對全域表的越界索引，用來抓「折疊後的基底被歸給前一個符號」這一類還原錯誤。這類錯誤的成因、實例與修正原則見[跨符號讀取不變式](../../rebuild_info/equivalence/rules.md#跨符號讀取不變式禁越界索引)。

| 檔案 | 用途 |
|---|---|
| `scan_oob_index.py` | 檢查 `src/` 的 `.c` 與 `.h` 中直接寫成 `data_fd2_名稱[索引]` 的存取，列出從索引的寫法看來可能超出宣告元素數的項目 |

## 用法

在 repo 根目錄執行：

```
python tools/oob_index_audit/scan_oob_index.py            # 掃 src/
python tools/oob_index_audit/scan_oob_index.py --selftest # 測試掃描器本身，失敗時 exit 1
```

| 選項 | 作用 |
|---|---|
| `--src 資料夾` | 改掃別的資料夾，例如某個 commit 展開後的 `src/` |
| `--out 資料夾` | 改變 `findings.json` 的輸出資料夾，預設是 `workspace/oob_index_audit/` |
| `--show-pointers` | 在畫面上逐筆列出 `POINTER`；不加時只印筆數，但 `findings.json` 一律包含這一類 |

掃描時有沒有找到項目都是 exit 0，要看輸出的各類筆數。

## 結果的分類

| 分類 | 意義 |
|---|---|
| `OOB_CONST` | 索引是常數，而且小於 0，或大於等於宣告的元素數 |
| `OOB_OFFSET` | 索引是 `[x + N]` 或 `[N + x]`，而且 `N ≥ 元素數 - 1`；這是折疊基底的典型特徵 |
| `NEAR_END` | 索引是 `[x + N]` 或 `[N + x]`，而且 `N` 是元素數減 2 到減 4；原本的索引是 `x - 2` 到 `x - 4` 時會變成這樣 |
| `UNPARSED` | 中括號沒有閉合，要自己看 |
| `UNKNOWN_SIZE` | 找不到宣告，或算不出宣告的元素數，所以沒有檢查 |
| `POINTER` | 對指標變數的索引，沒有宣告的元素數可以比較，不算問題 |

前三類的項目都要對照 asm 逐筆判斷：變數 `x` 的值域若使存取留在表內，這種寫法就是合法的。

## 限制

各類都是 0 筆不代表沒有越界。`UNKNOWN_SIZE` 是 0 筆，只表示掃到的陣列索引都有元素數可以比較。下列情形掃不到，要自己核對：

- 先轉型再索引，或以指標加法存取，例如 `((uint8 *)data_fd2_x)[i]`、`data_fd2_x + i`。
- 結構成員的陣列，例如 `data_fd2_x->member[i]`。
- 多維陣列第二維以後的索引；只檢查第一維。
- 索引只有變數（`[x]`）或減去常數（`[x - N]`）時，變數的值超出範圍。宣告的元素數比索引的值域短就屬於這一種，要從 asm 查出索引的值域才能判斷。

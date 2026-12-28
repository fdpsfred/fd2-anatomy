# tools/code_compare/_index.md

判斷者：agent
commit：582d8faad

## L3-5 2:9bc44d5aeb4f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比對重建版的兩次建置，列出機器碼不同的函式、內容不同的資料區段、受影響的函式；不證明與原版一致 | repo tools/code_compare/code_compare.py:941-1034 | 保留 | |
| 唯一和原版比的是 `vs-original`，只比指定的符號 | repo tools/code_compare/code_compare.py:1138-1195 | 保留 | |
| 關卡依比對結果決定路徑 | repo rebuild_info/verification.md | 改成連結 | 原寫「第 3 階段」怎麼用它，還列出受影響名單與改變指令的用途；關卡的正本是 verification.md，改成一句話加連結 |
| 合併佇列用它判斷主線同期的改動有沒有碰到同一個單位 | repo tools/rewrite_run/merge_queue.py:501-536 | 修改 | 補上是哪個程式在用；除了函式也比資料 |

## L7-11 5:457738bb1c28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種需要各讀哪一份 | repo tools/code_compare/output.md；repo tools/code_compare/code_compare.py:1-108；run 逐節重讀新增的 limits.md 與表格的描述相符 | 修改 | 誤報與判斷不到的情況原在本檔後半，移到同資料夾的 limits.md；索引只留用途與指引 |

## L15-21 7:99f91d1819d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `compare` 接受兩個建置與 `--tag` | repo tools/code_compare/code_compare.py:1248-1293；run `compare 57c44b3fd workspace/fd2_build/exe/out`，ALL SAME，另 `compare 0fda62bfa 57c44b3fd`，DIFFERENT、exit 1 | 保留 | |
| `base` 是所接的主線 commit | repo tools/code_compare/code_compare.py:1198-1221；run `compare base workspace/fd2_build/exe`，兩邊各 1323 個函式，ALL SAME、exit 0；run `compare base main`，兩邊各 1323 個函式，ALL SAME、exit 0 | 保留 | |
| `coverage` 列出沒有被比到的非零 byte | repo tools/code_compare/code_compare.py:1037-1069；run `coverage workspace/fd2_build/exe`，110 段、1940 bytes、exit 0 | 保留 | |
| `vs-original` 的例子 | run `vs-original workspace/fd2_build/exe data_fd2_battle_item_effect_table`，same、4945 bytes、exit 0 | 保留 | |

## L23-26 4:3526ba657c1e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置可以給資料夾（含 `out/`）、commit、`base`、`base:分支` | repo tools/code_compare/code_compare.py:1198-1221；run 給 exe、exe/out、commit、`base:57c44b3fd` 都能比 | 保留 | |
| 快取沒有時當場建置 | repo tools/shared_cache/shared_cache.py:252-306 | 保留 | |
| 結束碼 0、1、2 與 `cannot judge:`；`coverage` 一律 0 | repo tools/code_compare/code_compare.py:1248-1293；run 相同 0、不同 1、沒有建置的資料夾 2、不存在的 commit 2、不存在的符號 2、連不上 Ghidra 2 | 保留 | |
| commit 建置失敗或太舊時也是 2 | commit 087471f37；run test_code_compare.py -k failed_mainline，OK | 修改 | 工具原以 Python 錯誤中止、結束碼 1，會被誤認成有不同；已改成 2 |
| 輸出位置與 `--tag` 不給時的覆蓋 | repo tools/code_compare/code_compare.py:1239-1266 | 修改 | 新增；原文沒有寫預設會覆蓋上一次的結果 |
| `vs-original` 需要 Ghidra，`--ghidra` 指定位址，可以給多個名稱，同名 static 要寫 `名稱@模組` | repo tools/code_compare/code_compare.py:1072-1126,1138-1169,1248-1266；run 給 `--ghidra http://127.0.0.1:1`，exit 2，一次給 3 個名稱，逐一列出結果 | 修改 | 補上 `--ghidra`、多個名稱與同名時的寫法；比對長度的說明以 output.md 為正本，不再重複 |
| 沒有比全部資料的選項，給很多名稱時要逐筆判讀 | repo tools/code_compare/code_compare.py:1138-1169；run 對目前建置全部 324 個 `data_fd2_` 符號執行 `vs_original()`：321 個相同、3 個不同 | 修改 | 原寫「全部比只會得到大量不是問題的不同」，實際只有 3 個不同；改成連到判讀方法 |

## L30-36 7:22092a6f5740

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `code_compare.py` 的介面供哪些工具使用 | repo tools/wgd/blockcov.py:77-81,214-219,610-611；repo tools/wgd/cases.py:349-353；repo tools/fd2_play/golden_cov.py:46-48,263-265；repo tools/code_emit/unit_scope.py:51-53,138-152；repo tools/rewrite_run/merge_queue.py:76-77,454,518-519 | 修改 | 原來漏列 merge_queue.py，也只列兩個函式；其他工具還用到 `Build`、`fingerprint`、`ref_names` 等，所以改列使用者 |
| `OrigSymbols.java` 唯讀，列出名稱、位址與資料項目長度 | repo tools/code_compare/OrigSymbols.java:1-41 | 保留 | |
| 其餘檔案的用途 | repo tools/code_compare/output.md；repo tools/code_compare/test_code_compare.py；repo tools/wgd/test_blockcov.py:411-418；run 列出資料夾，清單與現況相同 | 修改 | 補列 output.md 與新增的 limits.md，並註明 test_blockcov.py 使用測試中的變體建置 |

## L40-40 1:428d7795d333

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的 `-k` 與各類別需要的環境 | repo tools/code_compare/test_code_compare.py:99-154,309-314,585-629,689-697,785-813,1041-1048,1110-1121,1230-1237,1284-1328；run `test_code_compare.py` 整支 46 項 OK、exit 0，測試資料改名後另跑 `VsOriginal` 3 項 OK | 修改 | 原來逐一列類別，改成「其他類別」都需要建置；`VsOriginal` 自己也要建置 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試全部約 12 分鐘 | repo tools/code_compare/test_code_compare.py | 刪除 | 原在「測試」；時間取決於快取有沒有建置，沒有可重現的依據 |

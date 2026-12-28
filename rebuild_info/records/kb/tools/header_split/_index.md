# tools/header_split/_index.md

判斷者：agent
commit：fd73572ad

## L3-5 3:73d4d304206c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾只有這支程式；第 1 行的標題 | run `git ls-files tools/header_split`，`_index.md` 與 `assert_probe.py` | 修改 | 原來以拆分工具為主；拆分已做完，工具已刪 |
| `assert_probe.py` 實測的內容；巨集在 `common.h` | repo tools/header_split/assert_probe.py:123-151；src src/include/common.h:21-24；run `python tools/header_split/assert_probe.py`，RESULT: PASS，exit 0：不改的 header 產生空的 `.obj`，位移與大小各改錯 1 都是 E035、沒有 `.obj` | 保留 | |

## L9-16 7:e7b9725ae2e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令；需要 DOSBox-X 與 Watcom；沒有參數；編譯器與旗標 | repo tools/header_split/assert_probe.py:42,77-78,110-156；repo tools/compiler_id/compile.py:86-131；repo tools/fd2_build/build_fd2.py:92-119；run `python tools/header_split/assert_probe.py`，RESULT: PASS，exit 0 | 保留 | |
| 改了巨集、編譯器或旗標之後用它確認 | repo tools/header_split/assert_probe.py:42,65-77；src src/include/common.h:21-24 | 修改 | 原來沒有說明什麼時候要跑；結果只由 header、編譯器與旗標決定 |
| 最後一行與結束碼 | repo tools/header_split/assert_probe.py:78-79,114-119,151-156 | 修改 | 原來只寫結束碼 0，補上結束碼 1 的情形 |
| 輸出位置與內容；每次執行先清空，不要同時跑兩份；跑完只留下三個案例 | repo tools/header_split/assert_probe.py:24-27,44,56-62,108-130 | 修改 | 補上清空的限制；原寫每個案例的檔案都在，但編譯另外三個案例之前又清空一次，`probe` 的檔案不會留下 |
| 只改動 `runtime_char` 的一筆位移斷言與它的大小斷言；案例寫在檔頭的說明 | repo tools/header_split/assert_probe.py:11-21,52-53,125-129；src src/include/common.h:729,737 | 修改 | 四個案例的逐項說明是內部步驟，與檔頭說明重複，從索引移除。原寫全部案例在同一個 DOSBox-X 裡編譯，實際上分兩次：先編譯 `probe` 取得實際值，再編譯另外三個；檔頭說明同樣的錯誤也已更正 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 判斷紀錄在 `.scratch/` 的 `header_split_decisions.tsv` | commit 770746031 | 刪除 | `.scratch/` 不能當成長存的依據；歸屬規則的正本在 `src_conventions.md` |
| 舊檔的段落標題不搬移，有實質說明的要先改寫 | commit 770746031；repo tools/header_split/hsplit.py:19-31 | 刪除 | 只對已經完成的搬移有用 |
| 「驗證」一節：搬移宣告走 `eqcheck.py`，以及兩個編譯器擺放未初始化全域的差別 | repo rebuild_info/verification.md:16-18,194 | 刪除 | 正本在 `verification.md`，內容相同；搬移已經完成，這裡不需要再指引 |
| 「陣列大小為負」在兩個編譯器各是哪個錯誤編號 | repo tools/header_split/assert_probe.py:43-44；repo rebuild_info/equivalence/watcom_abi.md:209 | 刪除 | 正本在 `watcom_abi.md`，索引不寫測試內容 |
| `hsplit.py` 的用法：把 `globals.h`、`protos.h` 的宣告搬到各子系統 header | commit 770746031；commit 91974ff6c；run `python tools/header_split/hsplit.py check 770746031~1`，exit 1，450 筆宣告不符；run 對現在的 src/ 呼叫 `all_units()` 與 `cmd_apply()`，都找不到 `globals.h` | 刪除 | 工具已刪：搬移完成，三個子指令對現在的 src/ 都沒有用處，沒有程式 import 它 |

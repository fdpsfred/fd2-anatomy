# tools/oob_index_audit/_index.md

判斷者：agent
commit：e2ce94915

## L3-8 4:e4880be3db7b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描的目的與要抓的錯誤 | repo tools/oob_index_audit/scan_oob_index.py:1-29；run 把 68bddc104 的前一個 commit 的 `src/` 展開後以 `--src` 掃描，`OOB_OFFSET` 恰好 1 筆，就是教會復活收費的 `[job_id + 5]` | 保留 |  |
| 成因、實例與修正原則見跨符號讀取不變式 | repo rebuild_info/equivalence/rules.md；ghidra 0x30EE1 fd2_run_revive_menu_main；ghidra 0x30B5A fd2_render_revive_members_grid | 改成連結 | 原有「為什麼要掃」一節重講折疊基底的例子（0x5266B、0x52669）；asm 與例子相符，但正本已有同樣內容 |
| scan_oob_index.py 檢查 .c 與 .h 中直接寫成 data_fd2_名稱[索引] 的存取 | repo tools/oob_index_audit/scan_oob_index.py:75-76,147-163,186-192 | 修改 | 原寫「每一個 subscript」「可能離開宣告界線的全部列出」；程式只認得名稱後面緊接中括號的寫法，也只看索引的寫法 |

## L9-25 12:226bef42c7b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在 repo 根目錄執行 | repo tools/oob_index_audit/scan_oob_index.py:444-445 | 修改 | 原本沒有說明；--src 與 --out 的預設值是相對路徑 |
| 不加選項時掃 src/ | run `python tools/oob_index_audit/scan_oob_index.py`，exit 0，只有 POINTER 有項目 | 保留 |  |
| --selftest 測試掃描器，失敗時 exit 1 | repo tools/oob_index_audit/scan_oob_index.py:327-339,439,446；run `python tools/oob_index_audit/scan_oob_index.py --selftest`，全部 PASS，exit 0 | 修改 | 原稱「內建交叉驗證」，補上結束碼 |
| --src 改掃描來源 | repo tools/oob_index_audit/scan_oob_index.py:444；run 把 68bddc104 的前一個 commit 的 `src/` 展開後以 `--src` 掃描，`OOB_OFFSET` 恰好 1 筆，就是教會復活收費的 `[job_id + 5]` | 保留 |  |
| --out 改變 findings.json 的輸出資料夾與預設值 | repo tools/oob_index_audit/scan_oob_index.py:304-308,445；run 以 `--out` 指到別的資料夾，findings.json 寫在該處 | 保留 |  |
| --show-pointers 只影響畫面，findings.json 一律包含 POINTER | repo tools/oob_index_audit/scan_oob_index.py:304-316,447；run `python tools/oob_index_audit/scan_oob_index.py --show-pointers`，逐筆列出 POINTER | 修改 | 原寫「才會列出 POINTER 桶」；不加時畫面仍印筆數，JSON 也有完整內容 |
| 掃描一律 exit 0，要看筆數 | repo tools/oob_index_audit/scan_oob_index.py:442-458；run 把 68bddc104 的前一個 commit 的 `src/` 展開後以 `--src` 掃描，`OOB_OFFSET` 恰好 1 筆，就是教會復活收費的 `[job_id + 5]`，仍是 exit 0 | 修改 | 原本沒有說明，容易把 exit 0 當成沒有問題 |

## L26-38 10:108001c70ca2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| OOB_CONST、OOB_OFFSET 的條件 | repo tools/oob_index_audit/scan_oob_index.py；run `python tools/oob_index_audit/scan_oob_index.py --selftest` 全部 PASS，包含 `-1` 列為 OOB_CONST、`5 + i` 列為 OOB_OFFSET | 修改 | 掃描器補上負的常數索引與常數在前的寫法；補上後 src/ 仍是 0 筆 |
| NEAR_END 是 `[x + N]` 或 `[N + x]`，N 是元素數減 2 到減 4 | repo tools/oob_index_audit/scan_oob_index.py | 修改 | 原寫「落在末端附近（折疊常數 k = 2..4）」，改成直接寫出範圍；常數在前的寫法與 OOB_OFFSET 用同一段程式判斷，一併寫出 |
| UNPARSED 是中括號沒有閉合 | repo tools/oob_index_audit/scan_oob_index.py:147-163,277-284 | 保留 |  |
| UNKNOWN_SIZE 是找不到宣告或算不出元素數 | repo tools/oob_index_audit/scan_oob_index.py:82-91,195-227,240-245 | 修改 | 原寫「解析不出宣告大小」；完全找不到宣告的名稱也列在這裡 |
| POINTER 是對指標變數的索引，不算問題 | repo tools/oob_index_audit/scan_oob_index.py:61-65,240-243 | 保留 |  |
| 前三類都要對照 asm 判斷，值域使存取留在表內時合法 | repo tools/oob_index_audit/scan_oob_index.py:240-258 | 保留 |  |

## L39-46 6:ad495f7609dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UNKNOWN_SIZE 是 0 筆只表示掃到的陣列索引都有元素數可以比較 | repo tools/oob_index_audit/scan_oob_index.py:240-258；run `python tools/oob_index_audit/scan_oob_index.py`，exit 0，UNKNOWN_SIZE 0 筆 | 修改 | 原寫歸零代表「每一個 subscript」都對應到宣告、「覆蓋無缺口」；轉型與指標加法等寫法根本不會被掃到，這個判準不成立 |
| 先轉型再索引、指標加法掃不到 | repo tools/oob_index_audit/scan_oob_index.py:75-76；run 以 Python 呼叫 iter_subscripts 讀這幾種寫法，都沒有輸出；src src/gfx/palette.c:235；src src/table/table.c:636,744 | 修改 | 原文沒有寫這項限制；`src/` 有三處這種寫法 |
| 結構成員的陣列掃不到 | repo tools/oob_index_audit/scan_oob_index.py；run 在 `src/` 搜尋 `data_fd2_名稱->成員[索引]`，有 24 處，例如 `data_fd2_chapter_battle_setup_ptr->turn_events[i]`，掃描器只認名稱後面緊接中括號的寫法 | 修改 | 原文沒有寫這項限制 |
| 只檢查第一維 | repo tools/oob_index_audit/scan_oob_index.py:147-163,210,217；run 以 Python 呼叫 iter_subscripts 讀 `[i][9]`，只得到 `i` | 修改 | 原文沒有寫這項限制 |
| 只有變數或減去常數的索引無法判斷，宣告的元素數短於值域屬於這一種 | repo tools/oob_index_audit/scan_oob_index.py:247-258 | 修改 | 原寫「只能處理折疊基底這一類」；補上實際看不出來的寫法 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --selftest 涵蓋哪些情形（宣告解析、分類、切分、端對端案例） | repo tools/oob_index_audit/scan_oob_index.py:327-439 | 刪除 | 原在「驗證」一節；是測試內容，_index.md 不寫，讀程式即可 |

# tools/coverage/_index.md

判斷者：agent
commit：7658b2e1a

## L3-5 2:a26ed4ee33fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 Ghidra 的函式是否涵蓋全部遊戲程式碼 | repo tools/coverage/coverage.py:136-197；run `python tools/coverage/coverage.py --out DIR`，exit 0，all checks passed | 修改 | 原寫「證明」；工具只做檢查並列出範圍，是不是遊戲程式碼仍要判斷者決定 |
| `find_code_gaps` 對本程式無效，原因見 code_coverage.md | repo rebuild_info/link/code_coverage.md；run Ghidra MCP `find_code_gaps`，total 0；run Ghidra script 列出四個記憶體區塊，execute 旗標全是 false | 改成連結 | 原因（LE loader 沒有把區塊標成可執行）在 code_coverage.md 已經有，這裡只留結論 |
| 工具只列事實，逐段的判斷由判斷者決定，寫在 code_coverage.md | repo tools/coverage/coverage.py:203-316；repo rebuild_info/link/code_coverage.md | 保留 | |

## L7-12 6:ead154923337

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `coverage.py` 的用途 | repo tools/coverage/coverage.py:319-330 | 修改 | 檢查項目的數目與結束碼搬到「執行」與 rules.md |
| `CoverageFacts.java` 由 `coverage.py` 執行，對 Ghidra 只讀 | repo tools/coverage/CoverageFacts.java:1-6,101-284；repo tools/coverage/coverage.py:51,67-99 | 修改 | 意思不變；只讀的說法從開頭的段落移到這裡 |
| 名詞、檢查條件與報告內容在 rules.md | repo tools/coverage/coverage.py:136-316 | 修改 | 原來「規則」「檢查」「報告」三節在索引，搬到新的 rules.md，核對結果在它自己的紀錄 |
| `test_coverage.py` 是測試 | repo tools/coverage/test_coverage.py:1-10 | 保留 | |

## L16-21 5:ca0ca9538c39

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/coverage/coverage.py:54-55,67-78 | 保留 | |
| 兩個指令：預設寫到 workspace/coverage/，`--out` 改到別的目錄 | repo tools/coverage/coverage.py:52-53,319-330；run `python tools/coverage/coverage.py --out DIR`，exit 0，寫出八個事實檔與 report.txt | 保留 | |

## L23-27 5:659d4ca1ce9a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先清空輸出目錄再重新列出；不在 workspace/ 底下就拋例外 | repo tools/coverage/coverage.py:81-99；run `--out` 指到 tools/ 底下的目錄，ValueError，沒有建立目錄 | 保留 | |
| 輸出目錄要是 workspace/ 底下的子目錄，指定 workspace/ 本身也拋例外 | repo tools/coverage/coverage.py:85-88；run python tests/test_workspace_out.py，通過 | 修改 | 原來指定 workspace/ 本身不會被擋下、會清空整個暫存區，工具已修正 |
| 預設輸出目錄包含測試的輸出目錄，測試執行中不要用預設目錄執行 | repo tools/coverage/coverage.py:53,88；repo tools/coverage/test_coverage.py:31,40-43 | 修改 | 新增；預設執行會連測試的輸出一起刪除 |
| 報告印出、檢查失敗 exit 1 而且列在最後、腳本沒有完成或缺事實檔時拋例外 | repo tools/coverage/coverage.py:90-99,310-330 | 修改 | 意思不變；從檔案表移來，去掉 HTTP 呼叫的細節 |
| 執行約 5 秒，別的工具在用 Ghidra 時先排隊 | run `python tools/coverage/coverage.py --out DIR` 兩次，5.8 與 5.3 秒；repo tools/coverage/coverage.py:77 | 修改 | 新增 |
| 也可以從 Ghidra MCP 直接執行 script，唯一的參數是輸出目錄，必填 | repo tools/coverage/CoverageFacts.java:101-110；run Ghidra MCP `run_ghidra_script` 執行 CoverageFacts.java，八個事實檔與 `coverage.py` 寫出的逐 byte 相同 | 修改 | 意思不變；去掉對其他程式拋例外的細節，script 開頭已經說明 |

## L31-43 12:8447dbfbed8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UTF-8、LF；.tsv 以 tab 分隔、第一行欄名、位址是不帶 0x 的小寫十六進位，欄位意義在 script 開頭 | repo tools/coverage/CoverageFacts.java:12-74,382-406；repo tools/coverage/coverage.py:327；run `python tools/coverage/coverage.py --out DIR`，逐檔核對欄名 | 修改 | 原來說全部檔案都是 tab 分隔，report.txt 不是 |
| 重複執行全部輸出逐 byte 相同 | run `python tools/coverage/coverage.py --out DIR` 兩次，以 `diff -r` 比較，沒有差異 | 修改 | 原來只說事實檔；實測 report.txt 也相同 |
| objects、functions、runs 三個檔的內容 | repo tools/coverage/CoverageFacts.java:123-145,287-318 | 保留 | |
| units.tsv：整個落在函式本體內的指令以外的每個 code unit | repo tools/coverage/CoverageFacts.java:147-163 | 修改 | 意思不變；改寫雙重否定，並解釋 code unit |
| flows.tsv：跳出自身本體的流程與沒有已知目標的計算流程 | repo tools/coverage/CoverageFacts.java:165-192 | 保留 | |
| refs.tsv：全部非流程參考，以及來源不在函式內的流程參考 | repo tools/coverage/CoverageFacts.java:205-244 | 保留 | |
| fixups.tsv、elsewhere.tsv 的內容 | repo tools/coverage/CoverageFacts.java:246-270；run 以 Python 獨立解析 FD2.LE 的 fixup 紀錄，指向 object 1 的 890 筆與 fixups.tsv 完全相同 | 保留 | |
| report.txt 是報告，內容見 rules.md | repo tools/coverage/coverage.py:203-330 | 保留 | |

## L47-51 4:19fb6c43612d

commit：38af413bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令 | run `python tools/coverage/test_coverage.py`，exit 0，32 項，1 項略過，其餘通過 | 保留 | |
| 需要 Ghidra 與真實遊戲檔 FD2.LE，輸出寫到 workspace/coverage/test/ | repo tools/coverage/test_coverage.py:25-43,105-111 | 修改 | 補上需要真實遊戲檔 |
| Ghidra 只開著 FD2.LE 時，拒絕其他程式的那一項略過 | repo tools/coverage/test_coverage.py:340-349；run `python tools/coverage/test_coverage.py`，略過的只有這一項 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目標程式放在 query string、由回應的 Program: 行確認 | repo tools/coverage/coverage.py:67-95 | 刪除 | 內部步驟，程式的 docstring 已經說明 |
| 測試各項驗證了什麼，以及注入 16 種錯誤與 3 種可接受變化的清單 | repo tools/coverage/test_coverage.py:102-349 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |

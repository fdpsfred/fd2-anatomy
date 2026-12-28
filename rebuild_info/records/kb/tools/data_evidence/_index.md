# tools/data_evidence/_index.md

判斷者：agent
commit：093b98526

## L3-3 1:c93cfcfe3638

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出每個資料項目的存取、位移、大小與標籤；沒有歸類欄位，由判斷者依 asm 決定 | repo tools/data_evidence/data_evidence.py:55-57,256-335,344-373 | 修改 | 意思不變，把一長句拆短 |
| Ghidra 端只讀 | repo tools/data_evidence/DataFacts.java:73-182 | 保留 |  |
| data_rollcall 與 data_design 使用同一份事實 | repo tools/data_rollcall/data_rollcall.py:69-71；repo tools/data_design/plan.py:211-221,485 | 修改 | 原來只提到資料點名，補上 tools/data_design/ |

## L5-10 6:739630bcd621

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個程式檔的用途 | repo tools/data_evidence/data_evidence.py:425-434；repo tools/data_evidence/DataFacts.java:1-5；repo tools/data_evidence/test_data_evidence.py:1-12 | 修改 | 原來在表格列出收集步驟、檢查數目與結束碼，索引只留用途 |
| 各欄意義與檢查寫在 fields.md | repo tools/data_evidence/_index.md:26-56,58-85 | 修改 | 原來「存取的來源」「檢查」兩節與事實檔各欄的說明都在這份索引，搬到新的 fields.md，核對結果在它自己的紀錄 |

## L14-24 9:286158efc05c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/data_evidence/data_evidence.py:5-7,63-71；repo tools/universe/universe.py | 保留 |  |
| 兩個指令：預設輸出位置與 `--out` | repo tools/data_evidence/data_evidence.py:49-50,425-434；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，exit 0，failures 0（預設指令只差輸出目錄是 workspace/data_evidence） | 保留 |  |
| 先清空輸出目錄、重新收集全部事實；目錄不在 workspace/ 底下就拋例外 | repo tools/data_evidence/data_evidence.py:74-78,119-126；run `python tools/data_evidence/data_evidence.py --out` 指到 repo 外的目錄，ValueError、exit 1；commit 933f75775 | 保留 | 文字不變；這個 commit 讓 workspace/ 本身也不能當輸出目錄 |
| 報告同時印出，檢查失敗 exit 1，失敗項目在最後 | repo tools/data_evidence/data_evidence.py:401-403,425-434 | 保留 |  |
| 腳本沒有在 FD2.LE 上跑完時拋例外 | repo tools/data_evidence/data_evidence.py:81-97 | 修改 | 原來逐項寫 HTTP 端點、query string 與回應中的 `Program:` 行，是內部步驟，只留使用者看得到的結果 |
| 執行不到一分鐘，別的工具在用 Ghidra 時先排隊 | repo tools/data_evidence/data_evidence.py:70；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47` 兩次，53 秒與 33 秒 | 修改 | 原寫「約 25 秒」；現在比較久，而且原來沒有提到排隊 |
| 可以直接執行 DataFacts.java，輸出目錄必填，別的 program 拋例外而且不寫檔 | repo tools/data_evidence/DataFacts.java:74-82,173-179；run 以空白參數執行 DataFacts.java，腳本拋例外停止 | 修改 | 補上這樣只得到事實檔，證據檔要由 data_evidence.py 產生 |

## L28-36 8:2338a56d99cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UTF-8、LF、tab 分隔、第一行欄名、位址的寫法 | repo tools/data_evidence/data_evidence.py:406-416；repo tools/data_evidence/DataFacts.java:221-224,232-244；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47` 後逐檔檢查編碼、換行與欄名 | 保留 |  |
| 重複執行全部輸出逐 byte 相同 | run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47` 兩次到不同目錄，以 diff -r 比較全部檔案相同 | 修改 | 說法不變，由事實檔一節移到這裡 |
| items.tsv、access.tsv 的欄名與內容、排序 | repo tools/data_evidence/data_evidence.py:55-57,337,344-373；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，兩個檔的欄名與表相同 | 修改 | 欄名不變；排序原寫「依目標位址、來源排序」，改成「來源種類」 |
| report.txt 的內容 | repo tools/data_evidence/data_evidence.py:376-403 | 修改 | 原來逐項列出報告的段落，縮成使用者會用到的部分 |
| evidence/ 與 facts/ | repo tools/data_evidence/data_evidence.py:119-126 | 保留 |  |

## L40-50 9:b6f3be58e362

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個事實檔的欄名與每列代表什麼 | repo tools/data_evidence/DataFacts.java:89-171；run `python tools/data_evidence/data_evidence.py --out workspace/data_evidence_kb47`，五個檔的欄名與表相同 | 修改 | 欄名不變；各欄的意義搬到 fields.md。labels.tsv 原寫「含 `fix_off32_`」，現在 Ghidra 沒有這種標籤，不再特別提 |
| 頂層的已定義資料項目 | repo tools/data_evidence/DataFacts.java:92-98 | 保留 |  |
| 測試以這兩節的表核對欄名 | repo tools/data_evidence/test_data_evidence.py:63-70,123-133 | 修改 | 新增；改這兩節的標題或表格格式會讓測試失敗，要讓改文件的人知道 |

## L54-58 4:1ad4744134d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試需要的環境、輸出位置、略過的情形 | repo tools/data_evidence/test_data_evidence.py:5-8,29-43,156-161,367-378 | 修改 | 原來沒有寫需要遊戲檔 |
| 測試指令；只開 FD2.LE 時略過「拒絕其他程式」 | run `python tools/data_evidence/test_data_evidence.py`，exit 0，30 項中通過 29 項、略過 1 項（test_other_program_refused） | 保留 |  |
| 預設輸出目錄的執行會清掉測試的輸出 | repo tools/data_evidence/data_evidence.py:50,122-123；repo tools/data_evidence/test_data_evidence.py:40 | 修改 | 新增；測試目錄在預設輸出目錄裡面，同時執行會互相破壞 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項驗證了什麼，以及注入 12 種錯誤的清單 | repo tools/data_evidence/test_data_evidence.py:106-378 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |
| 各欄意義也寫在 DataFacts.java 開頭 | repo tools/data_evidence/DataFacts.java:11-52 | 刪除 | 各欄意義現在寫在 fields.md，不必再指到原始碼 |

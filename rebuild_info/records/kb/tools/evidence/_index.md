# tools/evidence/_index.md

判斷者：agent
commit：90e028f01

## L3-3 1:83c56797f0fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 證據涵蓋全集的 `I:` 與非堆疊的 `M:`、`D:` key | repo tools/evidence/evidence.py:287-321,338-400；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，I: 17454 筆、M:／D: 7223 筆，檢查全部通過 | 保留 | |
| 腳本只記錄四種封閉事實，其餘由判斷者歸類；Ghidra 端只讀 | repo tools/evidence/evidence.py:58,183-188；repo tools/evidence/EvidenceFacts.java:277-298 | 修改 | 意思不變，把一長句拆短，另加一句說明證據回答什麼問題 |

## L5-10 6:9357cb438ed7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個程式檔的用途 | repo tools/evidence/evidence.py:563-573；repo tools/evidence/EvidenceFacts.java:1-9；repo tools/evidence/test_evidence.py:1-13 | 修改 | 原來在表格列出收集步驟、檢查數目與結束碼，索引只留用途 |
| 欄位的意義與檢查寫在 fields.md | repo tools/evidence/_index.md:24-92 | 修改 | 原來「立即數」「位址來源」「閱讀順序與延伸證據」「檢查」四節都在這份索引，搬到新的 fields.md，核對結果在它自己的紀錄 |

## L14-24 9:07f9e61af49a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/evidence/evidence.py:5-7,55-56；repo tools/universe/universe.py | 保留 | |
| 兩個指令：預設輸出位置與 `--out` | repo tools/evidence/evidence.py:52-54,563-573；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，exit 0，all checks passed（預設指令只差輸出目錄是 workspace/evidence） | 保留 | |
| 先清空輸出目錄；目錄不在 workspace/ 底下就拋例外 | repo tools/evidence/evidence.py:91-102；run `python tools/evidence/evidence.py --out` 指到 repo 外的目錄，ValueError、exit 1 | 保留 | |
| 報告同時印出，檢查失敗 exit 1，失敗項目在最後 | repo tools/evidence/evidence.py:327-335,563-573 | 保留 | |
| 腳本沒有在 FD2.LE 上跑完時拋例外 | repo tools/evidence/evidence.py:103-113 | 修改 | 原來逐項寫 HTTP 端點、query string 與回應中的 `Program:` 行，是內部步驟，只留使用者看得到的結果 |
| 執行不到一分鐘，別的工具在用 Ghidra 時先排隊 | repo tools/evidence/evidence.py:80-88；run `python tools/evidence/evidence.py --out workspace/evidence_kb47` 兩次，52 秒與 33 秒 | 修改 | 原寫「約 20 秒（含 641 個函式的反編譯）」；現在是 632 個函式，時間也較長，而且原來沒有提到排隊 |
| 可以直接執行 EvidenceFacts.java，兩個參數必填，別的 program 拋例外 | repo tools/evidence/EvidenceFacts.java:109-118,182-188；run 不給參數執行 EvidenceFacts.java，拋例外並印出 arguments: <output directory> <universe raw.tsv> | 修改 | 補上這樣只得到事實檔，證據檔要由 evidence.py 產生 |

## L28-45 16:3d708d552767

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部是 UTF-8、LF；`.tsv` 以 tab 分隔、第一行是欄名、位址 8 位小寫十六進位，`report.txt` 是文字 | repo tools/evidence/evidence.py:548-560；repo tools/evidence/EvidenceFacts.java:213-227 | 修改 | 原寫全部的檔都是 tab 分隔、有欄名；`report.txt` 是一般文字，沒有欄名 |
| 重複執行全部輸出逐 byte 相同 | run `python tools/evidence/evidence.py --out workspace/evidence_kb47` 兩次，14 個檔逐一以 cmp 比較，只有 report.txt 因兩次之間改了一行說明文字而不同 | 保留 | |
| imm.tsv、addr.tsv、groups.tsv、links.tsv 的欄名與順序 | repo tools/evidence/evidence.py:183-188,338-400,403-447 | 修改 | 欄名不變；addr.tsv 多個形式的寫法搬到 fields.md |
| report.txt 的內容 | repo tools/evidence/evidence.py:457-542 | 修改 | 原來逐項列出報告的段落，縮成使用者會用到的部分 |
| 六個事實檔與欄名，以及 funcs.tsv、fixups.tsv 各欄的說明 | repo tools/evidence/EvidenceFacts.java:136-143,1177-1182,162-174 | 修改 | iterations 原寫「迭代次數」，程式算的是處理指令的總次數 |
| universe/ 是重新列舉的全集 | repo tools/evidence/evidence.py:99-102 | 保留 | |
| 測試以這個表核對欄名 | repo tools/evidence/test_evidence.py:106-121 | 修改 | 新增；改這一節的格式會讓測試失敗，要讓改文件的人知道 |

## L49-53 4:1a4d611a4634

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試需要的環境、輸出位置、略過的情形 | repo tools/evidence/test_evidence.py:5-12,38-40,57-62,472-481 | 修改 | 原來沒有寫需要遊戲檔 |
| 測試指令，以及只開 FD2.LE 時略過「拒絕其他程式」那一項 | run `python tools/evidence/test_evidence.py`，exit 0，45 項中 44 項通過、1 項略過（test_refuses_another_program_without_creating_the_output_dir，Ghidra 沒有開別的程式） | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項驗證了什麼，以及注入 24 種錯誤的清單 | repo tools/evidence/test_evidence.py:70-481 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |
| 以試做的定義計算，直接位址的封閉事實正好是 4156 筆 | run `python tools/evidence/evidence.py --out workspace/evidence_kb47` 後依同樣條件計算是 4106 筆（不把動態符號算成其他符號是 4114 筆）；repo tools/rollcall/_index.md:44 | 刪除 | 數字隨 Ghidra 的資料定義改變，已經不成立；條件的正本在 tools/rollcall/checks.md |
| 先呼叫 getScalar 時，5645 個運算元中有 253 個回傳 32 位元 | run 唯讀 Ghidra 腳本先取 getScalar 再取 getOpObjects，17454 個立即數中 1790 個位元長度不同；repo tools/evidence/EvidenceFacts.java:231-244 | 刪除 | 現象存在，但筆數隨 Ghidra 的快取狀態改變，重做得到不同的數字。這是寫程式的注意事項，已在 scalarOf 的註解，註解中的數字一併刪除 |

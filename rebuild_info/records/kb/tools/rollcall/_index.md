# tools/rollcall/_index.md

判斷者：agent
commit：ba4f583b5

## L3-3 1:ba2500df4057

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 點名檢查三種紀錄有沒有、格式與依據位址對不對，不判斷也不改紀錄 | repo tools/rollcall/rollcall.py:621-804,872-877 | 修改 | 原來寫「`rebuild_info/records/` 的判斷者紀錄」，但那裡還有資料物件、例外等紀錄不歸這支工具；改成點明三種。封閉事實與檢查細節搬到 checks.md |
| Ghidra 端只讀不改 | repo tools/rollcall/RollcallFacts.java:1-185 | 保留 | |

## L5-11 7:4b06c8f8c219

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| rollcall.py 收集事實、算封閉事實、檢查紀錄，寫報告與三個清單，也被其他工具引用 | repo tools/rollcall/rollcall.py:143-200,872-902；repo tools/data_rollcall/data_rollcall.py:73,144,525-529；repo tools/classify_run/unit.py:43,83,97 | 修改 | 只留用途；結束碼移到「執行」。補上被其他工具引用 |
| RollcallFacts.java 收集指令、流程與堆疊位址複製 | repo tools/rollcall/RollcallFacts.java:51-104 | 保留 | |
| 檢查與定義寫在 checks.md | repo tools/rollcall/rollcall.py:14-50 | 修改 | 原來「與資料定義修正的重疊」「轉錄之後」「封閉事實」「堆疊位址的複製」「共用尾段」「檢查」六節都在索引裡，搬到新的 checks.md |
| testdata 是 11 個函式的紀錄，不含封閉事實 | repo tools/rollcall/testdata/classify/fd2_get_char_base_entry.tsv；run 以自寫腳本把 testdata 的 key 與這次算出的封閉事實、全集比對：11 個檔，封閉事實 0 筆，這些函式其餘的 key 一筆不缺；commit 2ee5e60c2 | 修改 | 原來列出去掉的 147 列（105 列加 42 列）與「判斷內容一字未改」，是製作經過，刪掉 |

## L15-20 5:0e04323c92ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 在 127.0.0.1:8089 服務 | repo tools/universe/universe.py；repo tools/rollcall/rollcall.py:111-119 | 保留 | |
| 需要 Watcom 的 H 資料夾，先看 %WATCOM%，否則用家目錄的預設位置 | repo tools/rollcall/rollcall.py:268-277,282-306；repo tools/fd2_build/build_fd2.py:52-53 | 修改 | 原來只在說明函式時附帶提到；它是每次執行都要有的環境，移到這裡 |
| 完整點名的指令 | run `python tools/rollcall/rollcall.py --overlap --transcribed --records rebuild_info/records --complete classify,functions,review --out workspace/kb47_rollcall/c`，exit 0，failures 0（文件上的指令只差輸出目錄是預設值） | 修改 | 原來第一個指令不加任何選項，現在執行會以 exit 1 結束（5 筆紀錄與封閉事實重疊）；另外列出各階段的完成條件。現在統一為三個選項都加的完整點名 |
| 指定紀錄目錄與輸出目錄的指令 | run 同上，`--records` 與 `--out` 都有給；repo tools/rollcall/rollcall.py:880-902 | 修改 | 補上 `--overlap --transcribed` |

## L22-28 7:19cbb47fee79

commit：61068403e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --complete 的三種值、逗號分隔、可重複；不加時只檢查已有的紀錄 | repo tools/rollcall/rollcall.py:90,786-797,885-897；run `python tools/rollcall/rollcall.py --overlap --transcribed --complete classify,functions --complete review --out workspace/kb47_rollcall/a`，exit 0；run `python tools/rollcall/rollcall.py --complete nosuch`，exit 2 並列出三種值 | 修改 | 改成選項表，補上可以重複給 |
| 正式紀錄不加 --overlap 會失敗 | run `python tools/rollcall/rollcall.py --out workspace/kb47_rollcall/b`，exit 1，failures 5，全部是 closed fact fact_direct_addr; closed facts are not recorded | 修改 | 原來寫成「詞彙設計修正資料定義之後」才用的階段性選項；那個修正早已完成，現在每次點名都要加 |
| --transcribed 要求 named_const 的 target 整筆是 src/ 寫法 | repo tools/rollcall/rollcall.py:104-105,704-710；run `python tools/rollcall/rollcall.py --overlap --transcribed --complete classify,functions --complete review --out workspace/kb47_rollcall/a`，要求 7729 筆、符合 7729 筆 | 修改 | 同上，去掉「轉錄之後」的階段說明 |
| --records、--out 的預設值，--out 必須是 workspace/ 底下的資料夾，不能是 workspace/ 本身 | repo tools/rollcall/rollcall.py:76-78,143-150,883-884；run `python tools/rollcall/rollcall.py --out tools/rollcall/zz` 與 `--out workspace`，都是 ValueError，沒有建立或清空資料夾 | 修改 | 原來沒有說 workspace/ 本身也不行；現在的程式會拒絕它 |

## L30-34 5:6b5567df0b4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先清空輸出目錄再重新收集 | repo tools/rollcall/rollcall.py:143-156 | 保留 | |
| 報告印出、失敗列在最後、exit 1；腳本沒跑完拋例外 | repo tools/rollcall/rollcall.py:122-140,855-857,897-903 | 修改 | 原來逐項寫 HTTP 端點、query string 與回應的 `Program:` 行，是內部步驟，只留使用者看得到的結果 |
| 執行約一分鐘，會排隊 | repo tools/rollcall/rollcall.py:111-119；run `python tools/rollcall/rollcall.py --overlap --transcribed --complete classify,functions --complete review --out workspace/kb47_rollcall/a`，40 秒 | 修改 | 原寫「約 25 秒」，現在較久，而且原來沒有提到排隊 |
| worktree 還沒接上改名時，名稱先換回這個 checkout 的寫法 | repo tools/rollcall/rollcall.py:151-155；repo tools/rewrite_run/rename_log.py:134-161；repo tools/rewrite_run/problems.md:56-62 | 修改 | 意思不變，縮短並改成連結 |
| 直接執行 RollcallFacts.java 要給輸出目錄 | repo tools/rollcall/RollcallFacts.java:52-59,99-103；run 不給參數執行 RollcallFacts.java，success 是 False，沒有寫檔 | 修改 | 補上這樣只得到 facts/ 的兩個檔 |

## L38-50 11:4225d11669fa

commit：61068403e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編碼、換行、分隔與位址寫法 | repo tools/rollcall/rollcall.py:861-878；repo tools/rollcall/RollcallFacts.java:99-102,178-184 | 修改 | 原寫「全部是 tab 分隔」，但 report.txt 不是；改成只指 `.tsv` |
| 同樣的狀態重複執行，輸出逐 byte 相同 | run `diff -r workspace/kb47_rollcall/a workspace/kb47_rollcall/c`，沒有差異 | 保留 | |
| report.txt 的內容 | repo tools/rollcall/rollcall.py:809-858 | 保留 | |
| 加上 --overlap 時，重疊的 key 同時算進封閉事實與已記錄 | commit 087471f37；repo tools/rollcall/rollcall.py:822-836；repo tools/rollcall/test_rollcall.py:433-438；run `python tools/rollcall/rollcall.py --complete classify,functions,review --overlap --transcribed --out workspace/kb47_rollcall/a`，memory 的全集 6897、封閉 4106、已記錄 2796、未記錄 0，重疊 5 筆 | 修改 | 未記錄的欄位原本把重疊的 key 扣兩次而出現負數，工具已改成數兩者都沒有的 key |
| 五個 .tsv 的欄名與意義 | repo tools/rollcall/rollcall.py:565-597,760-778,868-878；repo tools/rollcall/RollcallFacts.java:10-31,79-102,110-130；run 讀完整點名輸出的五個 .tsv，欄名相同，且有 RET 後繼為空、JZ 有兩個後繼、CALL 接下一條的例子 | 保留 | |
| evidence/ 是重新收集的 tools/evidence/ 輸出 | repo tools/rollcall/rollcall.py:143-150；repo tools/evidence/evidence.py:91-114 | 保留 | |
| 測試以這個表核對欄名 | repo tools/rollcall/test_rollcall.py:142-156 | 修改 | 新增；改這一節的格式會讓測試失敗，要讓改文件的人知道 |

## L54-58 4:d668184d7d43

commit：61068403e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試需要的環境與輸出位置 | repo tools/rollcall/test_rollcall.py:5-16,31-32,40-49,98-109,119-121 | 修改 | 原來沒有寫需要遊戲檔，也沒有寫正式紀錄要先點名通過 |
| 測試的指令，執行約 20 分鐘 | run `python tools/rollcall/test_rollcall.py`，exit 0，82 項全部通過，沒有略過，1339 秒 | 修改 | 新增執行時間 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項驗證了什麼，以及注入錯誤的清單 | repo tools/rollcall/test_rollcall.py:115-853 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |
| `code_identifiers()`、`header_identifiers()`、`vendor_header_identifiers()` 的說明 | repo tools/rollcall/rollcall.py:243-306 | 刪除 | 函式的 docstring 已有相同內容；檢查 4 的規則寫在 checks.md |
| 全集逐筆歸類期間 Ghidra 不變，不加 `--overlap` | run `python tools/rollcall/rollcall.py --out workspace/kb47_rollcall/b`，exit 1 | 刪除 | 那個階段已經結束，現在不加會失敗 |

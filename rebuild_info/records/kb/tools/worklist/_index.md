# tools/worklist/_index.md

判斷者：agent
commit：c4349225f

## L3-5 2:fb5fda3329c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個單位一份清單，每個 key 一列，接上框架位移、立即數與位址來源證據；依呼叫圖由葉往根排序 | repo tools/worklist/worklist.py:383-430,291-362,655-675；run `python tools/worklist/worklist.py --out DIR`，632 個函式、29225 個 key、579 個單位，all checks passed | 修改 | 意思不變；拆開長句，去掉工作階段的名稱 |
| 不做歸類；Ghidra 端只讀 | repo tools/worklist/worklist.py:55-71；repo tools/worklist/BodyRanges.java | 保留 | |
| classify_run 與 rewrite_run 的 plan.py 以它排單位 | repo tools/classify_run/plan.py:82-90；repo tools/rewrite_run/plan.py:448-450 | 修改 | 新增；原來看不出現在誰在用 |

## L7-12 6:e9abfd3ba0d8

commit：c77d60c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| worklist.py 的用途 | repo tools/worklist/worklist.py:678-693 | 修改 | 原來在表格寫檢查數目與結束碼；索引只留用途，結束碼寫在「執行」 |
| 分組、順序與檢查寫在 rules.md | repo tools/worklist/rules.md | 修改 | 原來「處理單位」「處理順序」「檢查」三節都在索引，搬到新的 rules.md，核對結果在它自己的紀錄 |
| BodyRanges.java 的用途與使用者 | repo tools/worklist/BodyRanges.java:1-14；repo tools/worklist/test_worklist.py:82-98；repo tools/rollcall/test_rollcall.py:42,198；repo tools/data_evidence/test_data_evidence.py:39,93；repo tools/english_check/english_check.py:38 | 修改 | 原來只列本工具的測試與 english_check，漏了 rollcall 與 data_evidence 的測試 |
| `all` 輸出全部函式，由點名使用 | repo tools/worklist/BodyRanges.java；repo tools/kb_rollcall/facts.py；run 以兩種參數各執行一次：`all` 的輸出只取遊戲函式，與不加 `all` 的輸出逐列相同，第二個參數寫別的字時拋例外、不寫檔 | 修改 | 新增的參數 |
| test_worklist.py 的輔助函式也被別的測試引用 | repo tools/rollcall/test_rollcall.py:42；repo tools/data_evidence/test_data_evidence.py:39 | 修改 | 新增；改這些函式會影響另外兩支測試 |

## L16-29 12:42e5fa2ee2ff

commit：c77d60c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/universe/universe.py:5,50 | 保留 | |
| 四個指令與旗標 | repo tools/worklist/worklist.py:678-693；run `python tools/worklist/worklist.py --out DIR` exit 0；run 加 `--group fd2_load_map_sprites_to_cache,fd2_check_keyboard_buffer_nonempty --func fd2_load_map_sprites_to_cache`，兩個函式成為一個單位（單位數 578），只寫出它的清單，exit 0 | 保留 | |
| 先清空輸出目錄並重新收集；不是 workspace/ 底下的子目錄就拋例外，workspace/ 本身也不行 | repo tools/worklist/worklist.py:90-101；run `--out` 指到 repo 外的目錄，ValueError；run 以 `workspace/` 本身呼叫 `collect_fresh`，ValueError，沒有清空任何東西 | 修改 | 拿掉逐支腳本與子目錄的說明；原來只寫必須在 workspace/ 底下，沒有說 workspace/ 本身會被拒絕 |
| `--func` 只影響寫出的清單 | repo tools/worklist/worklist.py:519-541,655-675 | 保留 | |
| `--group` 用在共用尾段 | repo tools/classify_run/plan.py:79-85；repo tools/rollcall/checks.md | 修改 | 原來引用實作票的編號，改成連到共用尾段的定義 |
| 報告印出、檢查失敗 exit 1；`--func`、`--group` 的名稱不是遊戲函式也算失敗 | repo tools/worklist/worklist.py:244-248,529-531,637-642,678-693；run `--func nosuch`，FAILED: 1、不寫出清單、exit 1 | 修改 | 合併原來分散在表格與檢查 2 的說法，補上 `--group` |
| 執行約一分鐘，別的工具在用 Ghidra 時先排隊 | run `python tools/worklist/worklist.py --out DIR`，45 到 61 秒；repo tools/evidence/evidence.py；repo tools/ghidra_slot/ghidra_slot.py | 修改 | 原寫約 30 秒，現在較久，也沒有提到排隊 |

## L33-54 17:5411e2cf165a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UTF-8、LF、tab 分隔、第一行欄名、位址 8 位小寫十六進位 | repo tools/worklist/worklist.py:648-652,671-674 | 保留 | |
| 重複執行全部輸出逐 byte 相同 | run `python tools/worklist/worklist.py --out DIR` 兩次，以 `diff -r` 比較兩個輸出目錄，沒有差異；run `python tools/worklist/test_worklist.py`，`test_two_runs_are_byte_identical` 通過 | 保留 | |
| units/<unit>.tsv 的欄名、順序與列的順序 | repo tools/worklist/worklist.py:55-63,383-430,497-516 | 保留 | |
| units/<unit>.txt 的內容 | repo tools/worklist/worklist.py:547-607 | 修改 | 縮短，並把「沒有以 asm 驗證」寫成要自己確認每一步 |
| units.tsv、edges.tsv 的欄名 | repo tools/worklist/worklist.py:70-71,655-662 | 修改 | 欄名不變；補上 reasons 的意思 |
| report.txt 與 frame/、evidence/ 的內容 | repo tools/worklist/worklist.py:90-121,610-642 | 修改 | 原來逐項列出報告的統計，縮成使用者會用到的部分 |
| 三組欄位各來自哪個證據檔、哪些 key 有值、改名的欄位 | repo tools/worklist/worklist.py:55-69,383-430；repo tools/evidence/fields.md；repo tools/frame/_index.md | 修改 | 原來擠在同一格，改成小表；立即數與位址來源的欄位意義現在寫在 tools/evidence/fields.md，連結跟著改 |
| fact 有值的是封閉事實；直接位址的封閉事實由點名算出 | repo tools/evidence/fields.md；repo tools/rollcall/rollcall.py | 修改 | 意思不變；去掉工作階段的名稱，加上連結 |
| 測試以這一節核對欄名 | repo tools/worklist/test_worklist.py:160-175；run `python tools/worklist/test_worklist.py`，`test_columns_are_the_documented_ones` 通過 | 修改 | 新增；改這一節的格式會讓測試失敗，要讓改文件的人知道 |

## L58-62 4:dd170d211122

commit：c77d60c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試需要的環境與輸出位置 | repo tools/worklist/test_worklist.py:5-12,34-35,42-43；run `python tools/worklist/test_worklist.py`，39 項全部通過，exit 0，254 秒 | 修改 | 原來沒有寫需要遊戲檔與 capstone |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項驗證了什麼，以及注入 26 種錯誤的清單 | repo tools/worklist/test_worklist.py:109-591 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |

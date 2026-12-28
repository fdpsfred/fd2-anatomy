# tools/universe/_index.md

判斷者：agent
commit：7658b2e1a

## L3-3 1:312df8680e5a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 涵蓋名稱以 fd2_ 開頭的函式與 main，每一筆是一個 key；只列舉與檢查，Ghidra 端只讀 | repo tools/universe/EnumerateUniverse.java:80-97；repo tools/universe/universe.py:120-148；run `python tools/universe/universe.py --out DIR`，632 個函式、29225 個 key，all checks passed | 修改 | 意思不變；去掉工作階段的名稱，拆開長句 |
| 除了封閉事實，每個 key 都由判斷者歸類 | repo tools/rollcall/rollcall.py:6-15,36-38 | 修改 | 原寫每一筆都要有判斷者的紀錄；封閉事實由點名腳本即時算出，不寫紀錄 |

## L5-10 6:86ec6a3bea48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| universe.py 的用途，別的工具也引用它 | repo tools/universe/universe.py:299-310；repo tools/evidence/evidence.py:47-48；repo tools/frame/frame.py:36-37；repo tools/worklist/worklist.py | 修改 | 原寫「做五項檢查」，實際是六項；索引只留用途，結束碼移到「執行」，並補上別的工具也引用它 |
| EnumerateUniverse.java、test_universe.py 的用途 | repo tools/universe/EnumerateUniverse.java:1-6；repo tools/universe/test_universe.py:1-9 | 保留 | |
| 規則與檢查寫在 rules.md | repo tools/universe/rules.md | 修改 | 原來 key 的產生規則與「檢查」一節都在索引，搬到新的 rules.md，核對結果在它自己的紀錄 |

## L14-26 11:15fa0889cc50

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/universe/universe.py:49-50 | 保留 | |
| 兩個指令 | repo tools/universe/universe.py:48,299-310；run `python tools/universe/universe.py --out DIR`，all checks passed、exit 0（沒有以預設輸出目錄執行，只差目錄） | 保留 | |
| 先清空輸出目錄，它要是 workspace/ 底下的子目錄，否則拋例外 | repo tools/universe/universe.py:88-99；run `--out` 指到 repo 外的目錄，ValueError；run python tests/test_workspace_out.py，通過 | 修改 | 原來指定 workspace/ 本身不會被擋下、會清掉整個暫存區，工具已修正 |
| 不要與測試同時執行 | repo tools/universe/universe.py:48,94；repo tools/universe/test_universe.py:25,33-36 | 修改 | 新增；測試的輸出目錄在預設輸出目錄之內，會被一起清掉 |
| 報告只印在畫面、失敗時 exit 1、最多列 50 筆；腳本沒跑完拋例外 | repo tools/universe/universe.py:75-85,272-310 | 修改 | 合併原來分散在表格與執行說明的說法，補上報告不存檔與筆數上限 |
| 執行約數秒，會排隊 | run `python tools/universe/universe.py --out DIR` 兩次，5 秒與 7 秒；repo tools/universe/universe.py:71 | 修改 | 新增 |
| 直接執行 Ghidra script：參數必填、不清空也不限制目錄、別的 program 時拋例外 | repo tools/universe/EnumerateUniverse.java:61-72,94-97；run 不給參數執行 `EnumerateUniverse.java`，拋出 `output directory argument is required` | 修改 | 補上不清空、不限制位置與只得到兩個檔；拿掉腳本被複製到別處的內部原因 |
| 目標程式要放在 query string，放在 body 會被忽略 | run 以不存在的程式名呼叫 `run_ghidra_script`：放在 query string 時回報 Program not found，放在 JSON body 時照樣在 FD2.LE 上執行；repo tools/universe/universe.py:61-72 | 保留 | |

## L30-37 7:d633cc226797

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種 key 的寫法、種類名稱與意思 | repo tools/universe/universe.py:52-54,120-132；run 統計列舉的輸出：DISP 列 515 筆全部是 LEA，而且包含比例，又讀又寫的堆疊運算元 171 個；run 統計列舉的輸出，`LEA` 有 532 條，其中 17 條的位址沒有用到暫存器，key 都是 `I:` | 修改 | 表格只留意思，精確的 p-code 條件搬到 rules.md；補上位址沒有用到暫存器的 `LEA` 不是 `D:` |

## L41-49 7:f9fe27480e9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UTF-8、LF、tab 分隔、第一行欄名、位址 8 位小寫十六進位；重複執行逐 byte 相同 | repo tools/universe/EnumerateUniverse.java:74-97；repo tools/universe/universe.py:265-269；run `python tools/universe/universe.py --out DIR` 兩次，`diff -r` 沒有差異 | 修改 | 原來只說 raw.tsv 與 operands.tsv 相同，universe.tsv 也相同；補上位址的寫法 |
| 三個檔案的欄名與內容；沒有運算元的指令一列 | repo tools/universe/EnumerateUniverse.java:74-77,205-228；repo tools/universe/universe.py:265-269；run 讀出三個檔案的第一行，欄名相同 | 保留 | |
| universe.tsv 的排列順序 | repo tools/universe/universe.py:135-148；run 檢查列舉的輸出，依函式位址、指令位址遞增 | 修改 | 原寫最後依 p-code 順序；同一條指令內立即數與 LEA 位移排在記憶體存取之後，不是 p-code 順序 |
| 各欄的意義寫在 EnumerateUniverse.java 開頭 | repo tools/universe/EnumerateUniverse.java:8-44 | 修改 | 原來只對 raw.tsv 這樣說，operands.tsv 的欄位也寫在那裡；owner 的說明不再重複 |

## L53-55 3:07bf120b1ca7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試指令 | run `python tools/universe/test_universe.py`，25 項、1 項略過（只開 FD2.LE），其餘通過，exit 0，45 秒 | 保留 | |

## L57-57 1:261a58a9e06a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra；輸出位置；每次重新產生；只開 FD2.LE 時略過一項 | repo tools/universe/test_universe.py:25,33-36,39-49,218-240 | 修改 | 拿掉測試項目的清單，只留使用時要知道的條件 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| getScalar 對 5645 個運算元中的 253 個回傳 32 位元 | repo tools/universe/EnumerateUniverse.java:161-170 | 刪除 | 原在「輸出」末段；筆數隨 Ghidra 的快取狀態改變，不能重現。呼叫順序的理由留在程式註解 |
| 測試的內容清單與 16 種注入錯誤 | repo tools/universe/test_universe.py:39-240 | 刪除 | 原在「測試」；索引不寫測試驗證了什麼 |

# tools/frame/_index.md

判斷者：agent
commit：7e96c1ed3

## L3-5 2:730ea712e539

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 為全集的每個堆疊運算元算出框架位移，位移是與函式入口 ESP 的差 | repo tools/frame/frame.py:144-147；repo tools/frame/FrameFacts.java:37-39,480-500；run `python tools/frame/frame.py --out DIR`，exit 0，4377 個堆疊運算元、632 個遊戲函式 | 修改 | 意思不變；補一句說明框架位移是什麼 |
| 不依賴 Ghidra 的 stack reference；不同或缺值都要有事實成因 | repo tools/frame/FrameFacts.java:349-505；repo tools/frame/frame.py:177-197,264-269 | 修改 | 意思不變；拆開長句 |
| 框架位移只是證據，劃分與命名由判斷者決定 | repo tools/frame/frame.py:11-20,140-141 | 保留 | |
| 比對結論寫在 watcom_abi.md | repo rebuild_info/equivalence/watcom_abi.md | 改成連結 | 原來只寫路徑，沒有連結 |

## L7-12 6:570718823ea4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| frame.py 的用途與引用它的程式 | repo tools/frame/frame.py:409-421；repo tools/worklist/worklist.py:44,98-108；repo tools/rollcall/test_rollcall.py:41,244-247 | 修改 | 原來在表格寫檢查數目與結束碼，搬到「執行」；補上引用它的兩支程式 |
| FrameFacts.java 的用途，對 Ghidra 只讀 | repo tools/frame/FrameFacts.java:1-6,164-178；run `python tools/frame/test_frame.py`，test_program_is_not_modified 通過 | 修改 | 補上只讀 |
| 規則、檢查與成因在 rules.md | repo tools/frame/FrameFacts.java:240-505；repo tools/frame/frame.py:177-285 | 修改 | 原來「獨立推算的規則」「檢查」兩節在索引，搬到新的 rules.md，核對結果在它自己的紀錄 |

## L16-25 8:053799051c0d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Ghidra 開著 FD2.LE，服務在 127.0.0.1:8089 | repo tools/frame/frame.py:44-45,67-75 | 保留 | |
| 兩個指令與預設輸出位置 | repo tools/frame/frame.py:42-43,409-421；run `python tools/frame/frame.py --out DIR`，exit 0，all checks passed；run `python tools/frame/test_frame.py`，全部通過 | 保留 | |
| 先清空輸出目錄並重新收集；不在 workspace/ 底下就拋例外 | repo tools/frame/frame.py:78-98；run `--out` 指到 repo 外的目錄，ValueError | 修改 | 意思不變；拿掉逐支腳本與子目錄的說明 |
| 報告印出、檢查失敗 exit 1、腳本沒有在 FD2.LE 上完成時拋例外 | repo tools/frame/frame.py:88-97,278-285,416-421 | 修改 | 意思不變；縮短，去掉 HTTP 呼叫的細節 |
| 執行約 20 秒，別的工具在用 Ghidra 時先排隊 | run `python tools/frame/frame.py --out DIR`，19 秒；repo tools/frame/frame.py:74；repo tools/ghidra_slot/ghidra_slot.py | 修改 | 新增 |

## L29-46 16:0cdb77ca0592

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UTF-8、LF、tab 分隔、第一行欄名、位址 8 位十六進位、`?` 未知 | repo tools/frame/FrameFacts.java:41-42,645-671；repo tools/frame/frame.py:402-418 | 修改 | 補上位移、ESP 與清除量是十進位 |
| 重複執行全部輸出逐 byte 相同 | run `python tools/frame/frame.py --out DIR` 兩次，以 `diff -r` 比較兩個輸出目錄，沒有差異 | 修改 | 原來只說事實檔；實測全部輸出都相同 |
| report.txt 的內容 | repo tools/frame/frame.py:291-392；run `python tools/frame/frame.py --out DIR`，exit 0 | 修改 | 原來逐項列出報告的統計，縮成使用者會用到的部分 |
| universe/ 含 raw.tsv 與 operands.tsv | repo tools/universe/universe.py:88-99；repo tools/frame/frame.py:85-87；run `python tools/frame/frame.py --out DIR`，universe/ 只有這兩個檔 | 修改 | 原寫是 tools/universe/ 的輸出，其實沒有 key 清單 universe.tsv |
| 九個事實檔各自一列代表什麼、有哪些內容 | repo tools/frame/FrameFacts.java:44-88,142-199,284-293,411-415,447-454,480-503；run `python tools/frame/frame.py --out DIR`，逐檔核對欄名 | 修改 | 意思不變；tables.tsv 改成走訪走到的間接呼叫，其中含跳進 CRT 後走到的 |
| 走訪者的意思，走到的指令可能在別的函式裡 | repo tools/frame/FrameFacts.java:349-376,447-459 | 修改 | 新增；表格用到這個詞卻沒有解釋 |

## L48-60 12:89dbe52346a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄名與順序 | repo tools/frame/frame.py:140-141,273-275 | 修改 | 原來全部擠在一格，改成一欄一列 |
| rw、frame、note、ghidra、rerun、cd_depth、esp 的意義 | repo tools/frame/FrameFacts.java:207-230,480-500,586-619；repo tools/frame/frame.py:254-274 | 修改 | 補上原來沒有解釋的 rw、cd_depth、esp 與空白的意思 |
| status 的六個值 | repo tools/frame/frame.py:167-174 | 修改 | 原來只列名稱，補上意思 |
| other_walks 是其他走訪者看到的位移 | repo tools/frame/frame.py:258-259；ghidra 0x1C9CC fd2_apply_hp_heal_and_award_xp；run `python tools/frame/frame.py --out DIR`，0x1C9CC 的這一欄是 fd2_apply_mp_heal_and_award_xp=-20 | 修改 | 去掉「目前 13 個片段內都沒有堆疊運算元」；這個現況的結論在 watcom_abi.md |

## L64-68 4:398fe5aef36f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令、環境與輸出位置 | repo tools/frame/test_frame.py:27-36,56-80；run `python tools/frame/test_frame.py`，35 項，1 項略過，其餘通過 | 修改 | 補上需要真實遊戲檔 |
| 只開 FD2.LE 時，拒絕其他程式的那一項略過 | repo tools/frame/test_frame.py:370-379；run `python tools/frame/test_frame.py`，這一項略過 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目標程式放在 query string、由回應的 Program: 行確認 | repo tools/frame/frame.py:67-75,88-97 | 刪除 | 內部步驟，程式的 docstring 已經說明 |
| 也可以從 Ghidra MCP 直接執行 FrameFacts.java 與它的兩個參數 | repo tools/frame/FrameFacts.java:8-13,126-133 | 刪除 | 一般都由 frame.py 執行；參數寫在 script 開頭 |
| 測試各項驗證了什麼，以及注入 20 種錯誤的清單 | repo tools/frame/test_frame.py:66-379 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明。清單也已過時：現在直接比對執行前後的修改狀態，不再有「沒有不同之處就略過」的一項 |

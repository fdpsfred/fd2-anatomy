# tools/data_rollcall/checks.md

判斷者：agent
commit：e54679b06

## L3-3 1:ba2736d01fc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍，共十一項檢查 | repo tools/data_rollcall/data_rollcall.py:18-54,516-662 | 修改 | 內容從 `_index.md` 搬來，索引只留用途與指引 |

## L7-12 6:c9eec41209d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料標籤的範圍與歸宿 | repo tools/data_evidence/DataFacts.java:98-116,185-194；repo tools/data_rollcall/data_rollcall.py:98-107,539-578；repo tools/rollcall/rollcall.py:250-265；run 讀 labels.tsv 與 destinations.tsv，兩邊的資料標籤都是 1060 個 | 保留 | |
| fix_off32_ 封閉事實的三個條件與處理 | repo tools/data_rollcall/data_rollcall.py:108,436-439,547-551,624-627；run 在事實的複本加一個符合三個條件的標籤，只在檢查 6 失敗；repo tools/ghidra_snapshot/_index.md:14-19,60-62 | 修改 | 原寫「詞彙設計時由腳本刪除」；那支腳本已刪除，改成以 Ghidra MCP 的 delete_label 處理 |
| 沒有名稱的位址的範圍與歸宿 | repo tools/data_rollcall/data_rollcall.py:580-593,609-615 | 修改 | 補上只看非流程引用（refs.tsv 不含流程引用） |
| 沒有 fixup 支持的引用的範圍與歸宿 | repo tools/data_evidence/DataFacts.java:117-146,203-216；repo tools/data_rollcall/data_rollcall.py:594-622；run 在紀錄複本刪掉一筆 `ref:` 列，只在檢查 5 失敗 | 修改 | 原來沒寫目標是指令起點的引用不列入，補上 |

## L14-16 2:9f72b295bb39

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x1346F 讀 BIOS 的 0x46C | ghidra 0x1346F fd2_wait_one_bios_tick；run 讀 refs.tsv，0x1346F 到 0x46C 的引用沒有 fixup 支持 | 修改 | 原來沒有例子，補上可查證的位址 |
| 0x16F71 的 REP MOVSD 讀 0x51E9F，位址來自前一條指令 | ghidra 0x16F6C, 0x16F71 fd2_field_command_menu_loop；run 讀 refs.tsv，0x16F6C 的引用有 fixup 支持而 0x16F71 的沒有 | 修改 | 同上 |
| 誤當位址的立即數，0x3EAC3 | ghidra 0x3EAC3, 0x3EAC8；repo rebuild_info/records/data/_unowned_outside.md:61-65 | 修改 | 原寫「例如 `0x999999xx`」；改成指出指令，這些引用已經刪除 |
| overlay 的引用都從 fixup site 出發，由 data_evidence 檢查 4 保證 | repo tools/data_evidence/data_evidence.py:331-335；run 讀 refs.tsv，指向 `.image` 的 6240 筆全部是 from_site yes；run 比較 blocks.tsv 與遊戲檔的大小，`.image` 長 0x54A1A，等於 FD2.LE 的檔案長度 | 保留 | |

## L20-29 8:684a8e2837e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| long、undef、cross、mid 的條件 | repo tools/data_rollcall/data_rollcall.py:442-473；repo tools/evidence/fields.md | 保留 | |
| mid 只看封閉事實以外的標籤 | repo tools/data_rollcall/data_rollcall.py:469-472；run 在事實的複本把一個標籤移到項目 +0x1，只在檢查 7 以 mid 失敗，加一個 fix_off32_ 封閉事實時不報 mid | 保留 | |
| 缺陷要有例外，過時的例外也失敗 | repo tools/data_rollcall/data_rollcall.py:629-639；run 在紀錄複本加一筆不存在的缺陷，檢查 7 失敗 | 保留 | |
| 動態符號不算 cross，但使直接位址不是封閉事實 | repo tools/rollcall/rollcall.py:102,205-214；repo tools/data_rollcall/data_rollcall.py:465-468,644-648 | 修改 | 意思不變；原寫「不是標籤」，與 tools/rollcall/ 對直接位址條件的用詞（動態符號也算標籤）衝突，改成「不是存下的符號」 |

## L33-45 13:bbd735fbd273

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/data_rollcall/data_rollcall.py:529-533；repo tools/rollcall/checks.md；run `python tools/data_rollcall/test_data_rollcall.py`，55 項全部通過、exit 0，對檢查 2 到 11 注入的錯誤都被對應的檢查擋下 | 保留 | |
| 檢查 2 的範圍，同一列只出現一次 | repo tools/data_rollcall/data_rollcall.py:337-391 | 修改 | 細項從表格搬到表後的條列 |
| 檢查 3 | repo tools/data_rollcall/data_rollcall.py:539-578；run 在紀錄複本刪掉一列標籤，只在檢查 3 失敗 | 保留 | |
| 檢查 4 | repo tools/data_rollcall/data_rollcall.py:580-593,607-615 | 保留 | |
| 檢查 5 | repo tools/data_rollcall/data_rollcall.py:594-605,616-622 | 保留 | |
| 檢查 6 | repo tools/data_rollcall/data_rollcall.py:624-627 | 保留 | |
| 檢查 7 | repo tools/data_rollcall/data_rollcall.py:113-114,191-199,394-416,629-639；run 在紀錄複本加一份沒有判斷者的例外，檢查 7 失敗 | 修改 | 補上判斷者不能是 `script` |
| 檢查 8 | repo tools/rollcall/checks.md | 改成連結 | 原來有一節「與逐筆歸類紀錄的重疊」並指向 `tools/rollcall/_index.md`；規則已在 rollcall 的 checks.md，改成一個連結 |
| 檢查 9 | repo tools/data_rollcall/data_rollcall.py:644-648 | 保留 | |
| 檢查 10 | repo tools/data_rollcall/data_rollcall.py:92,256-266,476-513；repo tools/rollcall/rollcall.py:91-94,243-306；run 在紀錄複本把寫法改成 `return`，失敗，改成 `(unsigned short)sizeof(int)`，通過，`-` 而說明空白，失敗 | 修改 | 原寫「C 關鍵字與 `offsetof` 除外」，實際只放行 `sizeof`、`offsetof` 與型別關鍵字，`return` 會失敗；原寫 `-` 要寫出應屬的物件，實際只檢查說明不是空白 |
| 檢查 11 | repo tools/data_rollcall/data_rollcall.py:83-84,294-334 | 修改 | 封閉清單的說明搬到最後一節 |

## L47-54 6:9b8c160b78fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前四行的順序與內容 | repo tools/data_rollcall/data_rollcall.py:191-199,237-253,345-354；run 在紀錄複本刪掉審核者一行，檢查 2 失敗 | 修改 | 補上空行不計 |
| 標籤表格的欄名、位址、處置與 src/ 寫法 | repo tools/data_rollcall/data_rollcall.py:98-111,166-188,355-383 | 保留 | 從檢查 2 的一格拆成條列 |
| 依據的規則 | repo tools/data_rollcall/data_rollcall.py:112,202-225；run 在紀錄複本寫入 overlay 區塊外、指令中段、區塊外與遞減的依據，四種都失敗 | 保留 | |
| reviewed=False 不檢查哪些 | repo tools/data_rollcall/data_rollcall.py:323-327,353-354；repo tools/data_design/unit.py:314；run 刪掉審核者一行後以 reviewed=False 執行，沒有檢查 2 的失敗 | 修改 | 原來分散在檢查 2、11，合成一句 |

## L58-63 4:532b352ef7e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 封閉清單的來源與位址 | repo tools/data_rollcall/data_rollcall.py:85-88,269-291；commit 1c1b8713；run 呼叫 uint32_base()，每個名稱都有位址 | 修改 | 原來寫「第 2 階段工具之前的最後一個 commit」與規劃票的編號，改成「資料物件設計開始之前」（該 commit 的 `rebuild_info/records/data/` 只有 `_index.md`） |
| 有型別列或有「對應」列就算已決定 | repo tools/data_rollcall/data_rollcall.py:328-333,657-659；run 刪掉一個全域的「對應」列後以 --complete 執行，檢查 11 失敗 | 保留 | |

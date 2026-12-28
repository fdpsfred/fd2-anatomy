# tools/dialog_speakers/_index.md

判斷者：agent
commit：c5b4e09a3

## L3-3 1:b7f36025c275

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個說話者標記是誰由判斷者寫在 records，格式見 dialog_speakers 一節 | repo rebuild_info/records/_index.md:453-473；repo rebuild_info/records/dialog_speakers/characters.tsv；repo rebuild_info/records/dialog_speakers/entries.tsv | 保留 | |
| 這裡的程式不判斷是誰 | repo tools/dialog_speakers/speakers.py:165-184；repo tools/dialog_speakers/evidence.py:97-114 | 保留 | |
| 輸出與改寫對話全文的是 fdtxt_dialog_decoder.py，人名取自這份紀錄 | repo tools/decoders/fdtxt_dialog_decoder.py:37-51,110-124,150-154 | 修改 | 原來只寫「輸出對話全文」；補上它也改寫文件、人名來自這份紀錄，並加連結 |

## L5-10 6:ba3bf9b9f185

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| speakers.py 點名的項目與 exit 1 | repo tools/dialog_speakers/speakers.py:77-93,122-184,187-206；run `python tools/dialog_speakers/speakers.py`，1450 個標記、0 個問題，exit 0 | 修改 | 原來漏了「每一筆都要在 entries.tsv 登記，標記數量要與遊戲檔相同」與結束碼 |
| evidence.py 列出戰場欄位的配置、戰場存檔的單位、每頁的標記與台詞 | repo tools/dialog_speakers/evidence.py:44-94；run `python tools/dialog_speakers/evidence.py 4 --out <檔>`，exit 0，三部分都有 | 保留 | |
| judging.md 是步驟與判準，包括兩支程式的用法 | repo tools/dialog_speakers/judging.md | 修改 | 補上兩支程式的用法寫在那裡，並加連結 |
| 測試讀真實的遊戲檔 | repo tools/dialog_speakers/test_dialog_speakers.py:23,130-138 | 保留 | |
| 檔案清單與資料夾相同 | run `ls tools/dialog_speakers`，除快取外就是這四個檔與 _index.md | 保留 | |

## L14-20 6:2ac95c0f5dc8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依序執行，紀錄有問題時第二個指令拒絕執行 | repo tools/decoders/fdtxt_dialog_decoder.py:150-164 | 修改 | 原來只列指令，沒說順序、成功的條件與拒絕執行的情形 |
| 第一個指令 | repo tools/dialog_speakers/speakers.py:187-206；run `python tools/dialog_speakers/speakers.py`，exit 0 | 保留 | |
| 第二個指令改寫各章與 endgame_text.md 的對話全文區塊，印出改了哪幾份 | repo tools/decoders/fdtxt_dialog_decoder.py:33-34,66-124；run 把各文件複製到暫存資料夾、改壞第 4 章第 0 頁後，以同一支程式的 main 執行 `--update --all`：印出「chapters/chapter_04.md: 改寫 1 頁」、exit 0，31 份全部與進版控的內容相同；run `python tools/decoders/fdtxt_dialog_decoder.py --check --all`，31 份都相同，exit 0 | 修改 | 補上會直接改寫哪些文件 |
| 第三個指令是測試的跑法 | run `python tools/dialog_speakers/test_dialog_speakers.py`，17 項 OK；repo tools/dialog_speakers/test_dialog_speakers.py:1-6,141-142 | 保留 | |

## L22-22 1:3a06cc3bafca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被改寫的文件依「改了已經核對過的文件」更新核對紀錄 | repo tools/kb_rollcall/_index.md:43-49；run 列出 rebuild_info/records/kb/，30 章與 endgame_text.md 都有核對紀錄 | 修改 | 原寫「若已有核對紀錄」；有對話全文的文件全部都有紀錄，刪掉條件並加連結 |

# tools/ghidra_snapshot/_index.md

判斷者：agent
commit：7658b2e1a

## L3-8 5:f013c671caf5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 匯出成排序穩定的純文字，當作 diff 與備份；理由在 ADR 0004，輸出在 ghidra_snapshot/ | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:61-96；repo docs/adr/0004-ghidra-state-as-versioned-text.md；repo ghidra_snapshot/_index.md | 修改 | 意思不變；「這是 ADR 0004 的實作」改成指明 ADR 寫的是理由 |
| 匯出工具不修改程式，另有三支工具會執行它 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:61-386；repo tools/data_design/unit.py:393-402；repo tools/rewrite_run/ghidra_sync.py:561-567；repo tools/kb_rollcall/facts.py:50-58 | 修改 | 補上會執行它的三支工具，改匯出工具時要顧到 |
| test_snapshot.py 是測試 | repo tools/ghidra_snapshot/test_snapshot.py:69-163 | 保留 | |

## L12-24 11:ad57150f3ec0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 Ghidra MCP 執行的指令，約 2 秒 | run `run_ghidra_script`（program=FD2.LE，args 指到暫存目錄），SCRIPT COMPLETED SUCCESSFULLY，1.91 秒，寫出七個檔案 | 修改 | 指令不變；補上需要的環境與時間 |
| 輸出目錄必填；MCP 會先把腳本複製到 ~/ghidra_scripts/ | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:68-71；run `run_ghidra_script`（args 空白），IllegalArgumentException: output directory argument is required；run `run_ghidra_script`，回應的 Copied to: 行是 ghidra_scripts 底下的檔 | 修改 | 意思不變；縮短 |
| program 不是 FD2.LE 就拋例外 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:62-67 | 保留 | |
| 拋例外或收集中途失敗時不建立目錄、不寫檔 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:62-90 | 修改 | 原寫「先在記憶體收齊才開始寫檔」的內部步驟，改寫成使用者看得到的結果 |
| HTTP 呼叫時程式名要放 query string，JSON body 裡的會被忽略 | run `POST /run_ghidra_script`，body 的 program 寫不存在的程式仍在 FD2.LE 上執行；run `POST /run_ghidra_script?program=nope.LE`，Program not found | 修改 | 從「測試」一節搬來；這是執行工具的注意事項，去掉測試怎麼檢查的說明 |

## L28-40 11:ae5f8df9d991

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭的 # 註解、\| 分隔，以及哪些檔不是一行一筆 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:127-128,167-188,197-222,230-300；repo ghidra_snapshot/functions.txt；repo ghidra_snapshot/comments.txt | 修改 | 原寫「每行一筆」，不對：註解是一則一個區塊，函式與型別有縮排的附屬行；`program.txt` 的識別與筆數、enum 成員是「名稱 = 值」 |
| program.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:100-123；repo ghidra_snapshot/program.txt | 修改 | 補上檔案格式 |
| functions.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:125-193 | 修改 | 意思不變；依實際欄位順序排列，「具名」改成「已命名」 |
| comments.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:195-226 | 保留 | |
| data_types.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:228-304 | 修改 | 原寫「完整定義」，但 enum 成員的註解沒有匯出；補上型別的說明文字 |
| labels.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:306-333 | 修改 | 補上位址、符號種類與是否為 primary；哪些標籤不列移到「不列出的內容」 |
| data.txt 的內容 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:335-353 | 修改 | 補上符號名的來源 |
| bookmarks.txt 是全部 bookmark | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:355-371 | 保留 | |
| 重複匯出逐 byte 相同，UTF-8、LF、沒有時間戳，.gitattributes 固定 eol=lf | run `run_ghidra_script` 三次匯出到不同目錄，七個檔案逐 byte 相同，沒有 CR；repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:376-386；repo .gitattributes:1-3 | 修改 | 意思不變；去掉排序與 CRLF 正規化的內部步驟，併進「輸出」 |

## L44-57 10:54c69012c8ab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三類 fixup 產物的判定方式與筆數名稱 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:52-56,206-224,239-253,317-331；repo ghidra_snapshot/program.txt；run `search_data_types`（fixup），型別在 /_le/_fixup/ 底下 | 修改 | 意思不變；標籤不看來源的說明併進表格 |
| fixup 標籤已刪除，筆數是 0 | commit b74430088；run `run_ghidra_script`，counts.excluded.loaderFixupLabels = 0 | 修改 | 原來只在測試的說明提到，改成說明這個數字怎麼看 |
| 自動命名的符號、內建型別、指標與陣列型別不列出；data.txt 仍逐筆列出 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:239-246,312-316,335-353 | 修改 | 原寫「由內建型別衍生的指標、陣列」；程式略過所有指標與陣列型別，不只內建型別的 |
| 指令本身、reference、flow override、equate、變數與 enum 成員的註解不在快照中；函式只有本體大小 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:100-371 | 修改 | 新增；七個段落都沒有讀這些內容，使用者不能以快照沒變推斷它們沒變 |

## L61-64 4:de1f10255142

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改過 FD2.LE 就匯出並放同一個 commit，沒有 diff 就是漏匯出 | repo docs/adr/0004-ghidra-state-as-versioned-text.md；repo CLAUDE.md；repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:61-90 | 修改 | 限定在快照涵蓋的內容；只改 reference 等內容時本來就沒有 diff |
| 只讀的工作結束時匯出應與 HEAD 相同 | run `run_ghidra_script` 匯出後與 ghidra_snapshot/ 比較，七個檔案逐 byte 相同；repo docs/adr/0004-ghidra-state-as-versioned-text.md | 修改 | 原寫「證明沒有改到 Ghidra」；只能確認快照涵蓋的內容 |
| 同一時間只能有一個 agent 修改 Ghidra 並匯出 | repo docs/adr/0004-ghidra-state-as-versioned-text.md；repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:77-85 | 保留 | |
| 中斷續跑時以重新匯出的結果為準 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:61-90 | 修改 | 意思不變；改寫成完整的句子 |

## L68-72 4:c5e0ca1f28a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令、環境、輸出位置與略過的一項 | repo tools/ghidra_snapshot/test_snapshot.py:23-61,123-133,148-153；run `python tools/ghidra_snapshot/test_snapshot.py`，exit 0，9 項中 8 項通過，拒絕其他程式的 1 項略過 | 修改 | 寫明輸出資料夾；補上不要同時執行兩份、快照須已 stage 或 commit |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各項驗證了什麼 | repo tools/ghidra_snapshot/test_snapshot.py:79-163 | 刪除 | 索引不寫測試內容，測試程式的名稱與註解已經說明 |
| 標籤與註解的筆數不必相同，而且比只看 code unit 起點或資料區的計算多 | repo tools/ghidra_snapshot/ExportGhidraSnapshot.java:195-226,306-333 | 刪除 | 標籤已全部刪除，與其他算法比較筆數對使用工具沒有用處 |

# tools/program_analysis/function_audit/_index.md

判斷者：agent
commit：184be1164

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾是全部函式的結構性審視流程：每組之間等使用者拍板、每組收尾寫 proposal.md | commit d76dec05b；repo tools/program_analysis/_index.md:13 | 刪除 | 整份文件刪除。這是一次性的審視，現在的工作流程不使用它；repo 中只有上層的索引提到這個資料夾，沒有程式或其他文件使用這五支腳本 |
| 9 組切分（G1 到 G9）與各組範圍 | repo tools/program_analysis/function_audit/build_worklist.py:59-87,122-197；run 在隔離的複本中以 `ghidra_snapshot/functions.txt` 轉成的 1411 個函式執行 `build_worklist.py`，exit 0，G6 與 G8 都是 0 個，G9 有 596 個，其中 575 個是遊戲函式 | 刪除 | 分組已經失效：G5 到 G8 靠 12 個 program_info 檔名分類，其中 8 個檔已不存在，章節文件也不在 program_info/ 底下，所以大部分遊戲函式都落到「未分系統」 |
| 起手流程：由人把 MCP 的函式清單存進 workspace/，再驗證、比對前次、看進度 | repo tools/program_analysis/function_audit/dump_ghidra_functions.py:24-41；run 在沒有清單的複本中執行 `dump_ghidra_functions.py`、`build_worklist.py`、`progress.py`，依序 exit 2、1、4；repo tools/ghidra_snapshot/_index.md | 刪除 | 靠 workspace/ 已有上一次的清單才能延續。全部函式的位址、大小、呼叫慣例與簽章現在由 tools/ghidra_snapshot/ 直接匯出並進版控 |
| 逐函式六步與六類問題（本體邊界、呼叫慣例、共用開頭、跳進函式中段、plate、名稱） | repo tools/ghidra_align/_index.md；repo tools/coverage/_index.md；repo CLAUDE.md；repo rebuild_info/equivalence/watcom_abi.md | 刪除 | 遊戲函式的簽章、呼叫慣例、plate 與名稱由 tools/ghidra_align/ 對照 src/，程式碼是否都在函式之內由 tools/coverage/ 檢查；修改 Ghidra 之後要查的 error bookmark 與呼叫慣例寫在 CLAUDE.md |
| dump_ghidra_functions.py 驗證清單的結構與筆數 | repo tools/program_analysis/function_audit/dump_ghidra_functions.py:24-78 | 刪除 | 只檢查人工存下的清單，隨流程一起失去用途；建議刪檔 |
| build_worklist.py 產生工作清單並保留舊判斷；「diff 警告必須處理」 | repo tools/program_analysis/function_audit/build_worklist.py:200-348；ghidra 0x46B41 __FpAbort | 刪除 | 建議刪檔。程式有警告也一律 exit 0，與它的 docstring 寫的 exit 1 不同。它內建一份 CRT 名稱集合，改過的 `__FpAbort` 與 Ghidra 相符，實際執行時這個函式因為在 lookup_9.5a.json 中而歸入 G2，用不到那個集合 |
| record_verdict.py 記錄判斷與它的範例 | repo tools/program_analysis/function_audit/record_verdict.py:49-139；run 在隔離的複本中執行 `record_verdict.py 0x12247`，exit 4，清單中沒有這個位址 | 刪除 | 建議刪檔。判斷只寫進 workspace/，不能長存；現在的判斷者紀錄寫在 rebuild_info/records/。範例的位址已不是函式起點 |
| progress.py 顯示進度 | repo tools/program_analysis/function_audit/progress.py:88-180；run 在隔離的複本中執行 `progress.py` 與 `progress.py --group G1`，都是 exit 0 | 刪除 | 只讀工作清單，隨流程一起失去用途；建議刪檔。文件寫它也讀 verdicts.jsonl，實際上只定義了路徑，沒有讀 |
| sync_check.py 列出 repo 內所有仍引用舊名稱的位置 | repo tools/program_analysis/function_audit/sync_check.py:47-150；run `python tools/program_analysis/function_audit/sync_check.py fd2_game_main_loop`，exit 0，列出 175 處，沒有任何一處在 src/；repo tools/kb_rollcall/checks.md | 刪除 | 建議刪檔。它不搜尋 src/、tests/ 與 chapters/，所以不是「所有」引用；直接用 Grep 更完整，文件中失效的名稱由 tools/kb_rollcall/ 檢查 |

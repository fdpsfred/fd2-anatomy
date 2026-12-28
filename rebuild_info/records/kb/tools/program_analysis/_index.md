# tools/program_analysis/_index.md

判斷者：agent
commit：dcd57424f

## L3-12 9:831d729e71a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾的用途：呼叫圖與 pool 分類、CRT 辨識、fixup 解析、印出遊戲檔內容 | repo tools/program_analysis/build_call_graph.py:1-22；repo tools/program_analysis/crt_fid_match/_index.md；repo tools/program_analysis/crt_callee_match/_index.md；repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/program_analysis/realfile_groundtruth/dump_real.py:102-115 | 修改 | 原寫「5 個 audit pipeline + call graph builder + 真遊戲檔 ground-truth dump」。其中兩個審視流程的資料夾已刪除，data_audit 也只剩 fixup 解析，所以改成照現況說明用途 |
| build_call_graph.py 產生呼叫圖並依名稱歸入 pool | repo tools/program_analysis/build_call_graph.py:83-109,201-218；run `python tools/program_analysis/build_call_graph.py --out <暫存資料夾>`，exit 0，1411 個函式、4318 筆呼叫，每個函式都有 pool | 修改 | 原寫「從 Ghidra MCP raw dump」產生；現在直接讀開著的 Ghidra，不需要事先存檔。輸出與分類的說明移到「產生呼叫圖」 |
| test_build_call_graph.py 是測試，需要 Ghidra | repo tools/program_analysis/test_build_call_graph.py:2-6,29-37；run 編排者執行 `python tools/program_analysis/test_build_call_graph.py`，3 項全過（核對者依規定沒有自己跑） | 修改 | 原來的清單沒有這個檔 |
| crt_fid_match/ 用 Function ID 辨識 CRT，並產生來源表 | repo tools/program_analysis/crt_fid_match/_index.md；repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidQuery.java | 修改 | 原寫「產出 `lookup_9.5a.json`」。那裡的腳本不能重新產生現在的正式檔，所以改寫成辨識與產生來源表 |
| crt_callee_match/ 逐 byte 比對目的檔 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；repo tools/program_analysis/crt_callee_match/match_callees.py | 修改 | 原文夾雜英文術語（FIXUPP-aware、splitter false positive），改成白話 |
| data_audit/ 解析檔頭、物件表與 fixup 表，供其他工具 import | repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/emu/layout.py:26-27 | 修改 | 原寫「全 data item 結構性 audit (12-group)」；那個一次性流程的腳本已刪除，只剩 parse_le_fixup.py |
| realfile_groundtruth/ 印出部分資源的位置與大小、FD2.SAV 解密後的欄位 | repo tools/program_analysis/realfile_groundtruth/dump_real.py:44-115；run `python tools/program_analysis/realfile_groundtruth/dump_real.py`，印出各資源的 start、end、size、first_bytes 與存檔欄位 | 修改 | 原文「供 RE 理解與測試設計參考」等中英夾雜，改成說明印出什麼 |

## L16-22 6:d0ea20a045e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與 `--out`（第 17 行） | repo tools/program_analysis/build_call_graph.py:3；run `python tools/program_analysis/build_call_graph.py --out <暫存資料夾>`，exit 0；run `python tools/program_analysis/build_call_graph.py --help`，只有 `--out` 一個選項 | 修改 | 原來沒有寫指令，其他文件卻說重新產生的步驟在這裡 |
| 需要 Ghidra 開著 FD2.LE，只讀取 | repo tools/program_analysis/build_call_graph.py:40-60 | 修改 | 原來沒有寫；程式只呼叫 list_functions_enhanced 與 get_full_call_graph 兩個查詢 |
| 輸出三個檔，預設在 workspace/call_graph/，欄位與限制寫在 call_graph.md | repo tools/program_analysis/build_call_graph.py:30,140-218；run `python tools/program_analysis/build_call_graph.py --out <暫存資料夾>`，三個檔都產生，並讀過 call_graph.md | 修改 | 原寫 `workspace/call_graph/{json,dot,md}`，看不出實際檔名 |
| pool 的定義見 pool_classification.md | repo rebuild_info/equivalence/pool_classification.md | 改成連結 | 原寫「`categorise()` / `emit_action_for()` 是 4-pool 分類的 source of truth」；pool 的說明以 pool_classification.md 為正本，emit_action 的意思寫在產生的 call_graph.md |
| 名稱不屬於任何 pool 時中止，不產生輸出 | repo tools/program_analysis/build_call_graph.py:83-96,117-126,201-212 | 修改 | 原來沒有寫；分類在建立輸出資料夾之前執行，categorise() 對不認得的名稱拋出 ValueError |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| function_audit/ 與 jump_table_audit/ 兩列 | run `git ls-files tools/program_analysis`，沒有這兩個資料夾 | 刪除 | 一次性的審視流程，資料夾已刪除 |
| 開頭「script 只做機械處理，命名與分類決策由人判定」 | repo tools/program_analysis/build_call_graph.py:83-96 | 刪除 | 說的是已刪除的審視流程；而且 pool 分類是由程式依名稱決定的，與原文不符 |
| 「共用設計慣例」一節四條（以 Ghidra 即時內容為準、一次處理一項、改名後同步、每組結束等使用者確認） | run `git ls-files tools/program_analysis`，審視流程的腳本已不存在 | 刪除 | 已結束的審視流程的工作規定，不是現有工具的用法 |

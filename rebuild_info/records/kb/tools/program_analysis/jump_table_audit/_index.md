# tools/program_analysis/jump_table_audit/_index.md

判斷者：agent
commit：97fe92807

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾是間接跳躍、不屬於函式的程式碼與本體不連續的三段檢查 | commit d76dec05b；repo tools/coverage/_index.md；repo tools/coverage/rules.md | 刪除 | 整份文件刪除。三段中有兩段沒有腳本，只描述當時怎麼用 MCP 手動查；同樣的事實現在由 tools/coverage/ 一次列出，沒有程式使用這個資料夾 |
| 第 1 段：列出目標不在函式本體內的間接跳躍 | repo tools/coverage/CoverageFacts.java；run 以 CoverageFacts.java 重新收集事實（輸出指到暫存資料夾），目標已知的間接跳躍沒有一個跳出函式本體，另有 7 個列為沒有已知目標：AIL 的 JMP EDX 與 JMP ECX、__int7 的 5 個；ghidra 0x3EDA5, 0x3EDC1, 0x4AE20, 0x4AE67, 0x4AE74, 0x4AED9, 0x4AEE6 | 刪除 | flows.tsv 對全部函式列出跳出本體的流程與沒有已知目標的間接跳躍，比原來的做法完整：原來的做法看不出沒有目標的跳躍 |
| 第 3 段：找出不屬於函式的指令、不到 5 byte 的本體、不連續的本體 | repo tools/coverage/CoverageFacts.java；repo rebuild_info/link/code_coverage.md；run 由同一次收集的 functions.tsv 與 units.tsv 篩選，本體不連續的有 4 個函式，不到 5 byte 的函式與不屬於函式的指令也都列得出來 | 刪除 | functions.tsv 有每個函式的範圍數與大小，units.tsv 有不屬於任何函式的指令，不必另寫腳本 |
| 修法：補反組譯，再以 Function.setBody 改本體 | repo CLAUDE.md | 刪除 | 一次性修正的做法；修改 Ghidra 之後要做的檢查寫在 CLAUDE.md |
| 第 2 段：compare_lookup_sizes.py 比對 lookup_9.5a.json 的 body_size 與目的檔中的函式大小 | commit d76dec05b；repo rebuild_info/crt/lookup_9.5a.json；repo rebuild_info/records/kb/rebuild_info/crt/fid_match.md；run 以重新產生的 obj_funcs.json 執行（輸出指到暫存資料夾），204 筆中相同 193、不同 2、找不到名稱 9 | 刪除 | 建議刪檔。它只比對大小，而這些函式的內容已逐 byte 與目的檔核對過；單一函式要再比對時用 crt_callee_match 的 verify_pairs.py |
| 正常情況下 mismatch 是 0 | run 同上，不同的是 fcloseall（11 與 89）與 __int7_pl3（33 與 36）；ghidra 0x4694C fcloseall；ghidra 0x49D74 __int7_pl3；repo rebuild_info/crt/matched_function_sources.md:18 | 刪除 | 不正確。這兩筆固定不同，因為 body_size 只算到函式結尾，目的檔的算法則包含後面的 static 常式或對齊填充 |
| name_not_in_obj 多半是沒有公開名稱的 L$N 常式 | run 同上，9 筆中 8 筆是 L$ 開頭的名稱，另一筆是 __FpAbort；ghidra 0x46B41 __FpAbort | 刪除 | 說法成立，隨腳本一起刪除；__FpAbort 也是沒有公開名稱的 static 常式 |
| 輸入先找 obj_funcs_clib3s.json，再找 obj_funcs.json | commit d76dec05b；repo tools/program_analysis/crt_callee_match/extract_obj_funcs.py | 刪除 | 沒有工具會產生前一個檔名，extract_obj_funcs.py 預設寫 obj_funcs.json |
| 執行時機：改 lookup 之後、改 Ghidra 的函式本體之後、大規模重新反組譯之後 | commit d76dec05b；repo tools/coverage/_index.md；run 比較 lookup 的 body_size 與 Ghidra 的函式大小，19 個函式不同 | 刪除 | 後兩項不正確：腳本只讀兩個 JSON，不讀 Ghidra，改了函式本體也查不出來，而 body_size 本來就不是 Ghidra 的本體大小；改 Ghidra 之後用 tools/coverage/ 檢查 |
| run_script_inline 的陷阱：沒有 SetFunctionBodyCmd；FunctionManager 沒有 getFunctionAfter 與 getFunctionBefore | ext Ghidra 12.1.2 的 Base.jar 與 GhidraAPI_javadoc.zip（FunctionManager、FlatProgramAPI） | 刪除 | 說法成立，但這是 Ghidra 本身的 API，不是這個工具的用法，查 Ghidra 附的 javadoc 就有；腳本中可以直接呼叫 FlatProgramAPI 的 getFunctionAfter 與 getFunctionBefore，原文建議的替代函式並不等同 |
| run_script_inline 偶爾出現 GhidraScriptLoadException，重試即可 | commit d76dec05b | 刪除 | 找不到可以重現的證據，原因也只是猜測 |

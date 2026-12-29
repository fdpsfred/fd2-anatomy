# tools/program_analysis/jump_table_audit/

`compare_lookup_sizes.py` 比對 `rebuild_info/crt/lookup_9.5a.json` 記的函式大小與 Watcom 目的檔中的大小，結果寫到 `workspace/jump_table_audit/`。沒有參數。
先執行 `tools/program_analysis/crt_callee_match/extract_obj_funcs.py`，它讀那支的輸出，不讀 Ghidra。
大小不同不一定是錯：目的檔的算法包含函式後面的 static 常式與對齊填充，`fcloseall` 與 `__int7_pl3` 固定不同；沒有公開名稱的常式會列為找不到名稱。

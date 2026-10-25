# tools/src_ghidra_refine/ -- src/ 與 Ghidra 精煉的指令層列舉與歸類工具

`proto_` 開頭的都是一次性試做腳本，用來驗證「指令層完整列舉 + 逐筆歸類 + 機械點名」的可行性；不是正式 pipeline。Java 腳本要複製到 Ghidra 的 `ghidra_scripts/` 目錄，再用 `run_ghidra_script` 執行。所有輸出寫到 `workspace/src_ghidra_refine/`。

| 檔案 | 用途 |
|---|---|
| `proto_enum_raw.java` | 指令層全集：逐條遊戲函式（`fd2_*` + `main`）指令，以 raw p-code 列出非堆疊的 LOAD/STORE、直接位址讀寫（ram varnode，排除跳躍與呼叫目標）與立即數運算元 → `enum_raw.tsv` |
| `proto_enum_high.java` | 反編譯全部遊戲函式，對每個 high p-code LOAD/STORE 做資料流回溯：是否源自結構指標根全域（以不動點迭代自動發現新根）、常數位移、是否含動態位移、反編譯器是否經結構型別解析；並列出與欄位值相連的常數 → `enum_high.tsv`、`enum_const.tsv`、`roots.txt`。參數為十六進位種子位址（逗號分隔） |
| `proto_coverage.java` | 涵蓋率檢查（取代對本程式無效的 `find_code_gaps`）：.object1 中不屬於任何函式的指令與未定義位元組，以及遊戲函式跳出自身範圍的目標歸屬 → `coverage.txt` |
| `proto_retype_locals.java` | 依 `retype_list.tsv`（函式名 TAB 變數名）把區域變數批次改成 `runtime_char *`，逐項印 n/N |
| `proto_rollcall.py` | `gen`：由列舉結果產生 `runtime_char` 歸類紀錄（`records/runtime_char.tsv`）；`rollcall`：從全集重建所有 key（`M:<指令>:<R/W>`、`I:<指令>:<運算元>`），報告已歸類、待確認、未歸類、重複、過時 |

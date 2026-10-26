# 全集加入堆疊存取 key 與框架位移證據

Type: task
Status: open
Blocked by: (none)

## Question

[堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md) 決定把堆疊存取全部收進全集。落實前要先驗證可行，只做試做規模，不做全集的正式歸類：

1. **修改列舉腳本並重跑全集。** `tools/src_ghidra_refine/proto_enum_raw.java` 輸出堆疊記憶體運算元的 key `S:<指令位址>:<R|W>`，並把取堆疊位址的 `LEA` 輸出成 `D:` key、標為堆疊。只收指令的顯式記憶體運算元，`PUSH` / `POP` / `CALL` 本身隱含的堆疊讀寫不收；區分的規則要用指令層事實，不比對助記符。重跑後與運算元普查（`proto_operand_survey.java`）逐筆對照：堆疊記憶體運算元預期 3975 筆、堆疊 `LEA` 195 筆，不一致要說明原因。其餘各列要與修改前逐 byte 相同。
2. **框架位移證據與驗證。** 同一個區域變數在 `PUSH` 前後的 `[ESP+x]` 位移不同，腳本要為每筆 `S:` 與堆疊 `D:` 附上正規化的框架位移，來源是 Ghidra 的堆疊框架分析。Ghidra 對 Watcom 程式的框架分析是否正確尚未驗證，所以要另寫一個獨立推算：依指令事實逐條追蹤 ESP 相對函式入口的位移（`PUSH` / `POP`、`SUB` / `ADD ESP,imm`、`CALL` 後由 callee 的 `RET n` 決定的清除量、caller 自行清除的情況），再與 Ghidra 的值**逐筆**比對，涵蓋全部 410 個帶堆疊存取的函式，不抽驗。不一致或任一邊算不出來的，逐筆列出並說明原因。至少要涵蓋這幾種情況：有 `MOV EBP,ESP` 的函式、呼叫 `__CHK` 的函式、共用尾碼與共用結尾（0x114FB、0x10B46、0x1317D）、跳出函式範圍的路徑、有 224 個函式沒有 `SUB ESP`。
3. **點名與工作清單。** `proto_worklist.py`、`proto_rollcall.py` 要認得 `S:` key 與堆疊 `D:` key。
4. **補齊第 02 張 8 個函式。** 對 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節的 8 個函式（加上共用尾碼 `fd2_set_runtime_char_evade`），判斷者逐筆歸類新增的 `S:` key（依運算元普查約 219 筆）與堆疊 `D:` key，追加到 `workspace/src_ghidra_refine/judge/judge_<func>.tsv`。確認紀錄格式能表達「屬於哪個區域變數」與「屬於哪個堆疊實體的哪個欄位或元素」，並量測成本，更新第 02 張全集歸類成本的外推。

依「語意判斷不交給機械」：框架位移只是事實證據；區域變數的劃分、名稱、型別，以及一段堆疊空間是不是某個結構的實體，都由判斷者逐筆決定。

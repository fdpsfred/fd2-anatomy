# 知識庫翻新的流程與驗收

Type: grilling
Status: open
Blocked by: (none)

## Question

[逐函式處理的執行編排](10-execution-orchestration.md) 的第 4 階段：src/ 與 Ghidra 都定案之後，知識庫怎麼全面翻新、怎麼驗收。

- 逐條驗證的方法：知識庫每一條 claim（大小、byte、caller、行為、plate）以什麼證據核對（src/、Ghidra、原版執行檔、差分結果），判斷者是誰，核對紀錄放哪裡，怎麼點名確認沒有漏掉。
- 各資料夾的處理順序與平行方式。
- `tools/src_refine/data/src_issues.json` 的 23 筆 open issue（部分已過時）與 `open_issues.md` 的併入方式。
- `assets/proper_nouns.md` 的「src／知識庫既有寫法」欄（單位名互換、自創名稱、漏列、非名稱表正名的用字）是現成的修正清單，要怎麼逐筆處理。
- 知識庫與工具文件以 chapter_id 稱章（如 `tests/saves/_index.md` 的「第 0 章」、0-based 檔名說明）的地方改用章號。
- 第 0～3 階段已經會更新的文件（驗證關卡表、等價規則、寫法慣例、函式註解寫進的 program_info 段落）與第 4 階段的分界。

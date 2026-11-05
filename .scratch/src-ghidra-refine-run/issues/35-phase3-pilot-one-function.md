# 35: 逐函式改寫試跑

Status: ready-for-agent
Blocked by: 34

## What to build

拿一個葉函式完整走過第 3 階段的每一步，確認流程與工具在全量開跑前都可用（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節）。

前置票：[34：完整案例集起點](34-phase3-baseline-full-cases.md)

## Acceptance criteria

- [ ] 在獨立的 git worktree 完成：找行為差異（有就獨立 commit 修正）、可讀性改寫與英文標頭、靜態 review 對照紀錄、依關卡驗證
- [ ] 排隊合併：合併前接上主線最新進度並重跑關卡
- [ ] 合併後改 Ghidra、檢查 error bookmark 與呼叫慣例、決定 flow override 的去留、存檔、匯出快照、commit
- [ ] 點名、Ghidra 對齊比對、英文檢查對這個函式零差異
- [ ] 流程中發現的問題已修正或寫成排定的議題

依據：[spec](../spec.md)。

## Comments

- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果。「英文檢查對這個函式零差異」需要依函式篩選：src/ 取該函式定義（含標頭註解）所在的檔案行，Ghidra 取函式本體位址上的註解、函式符號、參數與區域變數；試做時在 `tools/english_check/` 加上與 `tools/ghidra_align/` 的 `--only` 相同語意的選項並附測試，第 36 張沿用。
- 第 24 張交接：處理每個函式時，跑 `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，從 `workspace/proper_noun_occurrences/occurrences.tsv` 篩出 `side` 為 src 而位置在該函式內、或 `side` 為 ghidra 而 where 是該函式入口、本體內位址或其變數的列，逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 列是對照表的正確識別字）。header 與資料的部分由第 2 階段處理。

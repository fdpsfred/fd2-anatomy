# docs/adr/0004-ghidra-state-as-versioned-text.md

判斷者：agent
commit：0ebf56284

## L3-3 1:9a92b82cd18f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 專案不進版控，成果匯出成文字快照進版控 | repo tools/ghidra_snapshot/_index.md；run `git ls-files ghidra_snapshot`，七個 `.txt` 與 `_index.md`；repo tools/ghidra_snapshot/ExportGhidraSnapshot.java | 保留 | 決定仍成立 |
| 改過 Ghidra 的 commit 帶重新匯出的快照 | repo CLAUDE.md；run `git log -- ghidra_snapshot`，快照與造成它的改動在同一個 commit | 保留 |  |
| 快照同時是備份 | repo tools/ghidra_snapshot/_index.md | 保留 | 只涵蓋快照列出的內容，在加註限定 |
| 沿用 fdps-anatomy 的同名決定 | ext fdps-anatomy 專案的 docs/adr/0005-ghidra-state-as-versioned-text.md | 保留 |  |

## L7-8 2:3351f7a581f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個沒有採用的做法 | run `git ls-files`，沒有 Ghidra 專案檔；repo CLAUDE.md | 保留 |  |

## L12-15 4:f9b932c4b7cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| commit 的 diff 涵蓋三者；「快照不變」證明沒有改到 Ghidra | repo tools/ghidra_snapshot/_index.md | 保留 | 後半只對快照涵蓋的內容成立，在加註限定；歷史不改內文 |
| 同一時間只能有一個 agent 修改並匯出 | repo tools/ghidra_snapshot/_index.md；repo tools/rewrite_run/queues.md | 保留 |  |
| 快照不能載回成專案 | repo tools/ghidra_snapshot/_index.md；run 檢查 tools/ghidra_snapshot/，只有匯出工具，沒有匯入工具 | 保留 |  |
| 每次多一道匯出步驟 | repo tools/ghidra_snapshot/_index.md | 保留 |  |

## L19-19 1:917e6f25bbf1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照不列出的內容改了看不出來，也無法重建 | repo tools/ghidra_snapshot/_index.md；repo ghidra_snapshot/program.txt | 修改 | 新增加註 |

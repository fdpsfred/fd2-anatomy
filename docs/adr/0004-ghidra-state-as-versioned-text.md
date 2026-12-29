# Ghidra 狀態以文字快照進版控

Ghidra 專案本身不進版控；它的分析成果（函式與簽章、呼叫慣例、註解與 plate、struct 與 enum 定義、標籤、defined data、bookmark）由 `tools/ghidra_snapshot/` 匯出成排序穩定的純文字快照，放在 repo 根目錄的 `ghidra_snapshot/` 進版控。改過 Ghidra 的 commit 一律在存檔後重新匯出，讓快照的 diff 與造成它的改動在同一個 commit。快照同時是 Ghidra 內容的備份。做法沿用 fdps-anatomy 專案的同名決定。

## Considered Options

- **整個 Ghidra 專案目錄進版控**：它是二進位資料庫，會讓 repo 膨脹，而且無法 diff。
- **完全不進版控**：Ghidra 是行為的真相來源，卻沒有版本歷史，無法回溯任何一項分析結果是何時、因為什麼改變的；精煉工作要大量修改 Ghidra，損壞時也沒有可依循的紀錄。

## Consequences

- 「src/、知識庫、Ghidra 保持同步」變成可驗證：一次 commit 的 diff 同時涵蓋三者的變化；只讀 Ghidra 的工作可以用「快照不變」證明沒有改到 Ghidra。
- 匯出的是整個程式的狀態，所以同一時間只能有一個 agent 修改 Ghidra 並匯出；平行作業中的 Ghidra 修改要排成佇列。
- 快照不是資料庫本身，不能直接載回成 Ghidra 專案，只能依快照重建分析成果。
- 每次改過 Ghidra 的 commit 多一道匯出步驟，快照檔會產生大量 diff；這是為了可追溯性接受的成本。

## 加註

- 「快照不變」只能證明沒有改到快照涵蓋的內容。快照不列出的內容（例如指令本身、reference、指令的 flow override、equate）改了也看不出來，也不能從快照重建；完整的清單見 `tools/ghidra_snapshot/_index.md`「不列出的內容」。

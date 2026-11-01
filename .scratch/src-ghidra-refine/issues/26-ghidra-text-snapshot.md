# Ghidra 狀態的文字快照

Type: grilling
Status: resolved
Blocked by: (none)

## Question

精煉工作的第 2、3 階段會大量修改 Ghidra，Ghidra 的內容要怎麼備份？Ghidra 的變化要怎麼像 src/ 與知識庫一樣留下版本歷史、可以 diff 與回溯？

## Answer

照 fdps-anatomy 的做法（該專案的 ADR 0005）：Ghidra 專案本身不進版控，分析狀態匯出成排序穩定的純文字快照進版控，快照同時是 Ghidra 內容的備份。決定記在 [ADR 0004](../../../docs/adr/0004-ghidra-state-as-versioned-text.md)。

### 1. 匯出工具

- 第 0 階段把 fdps-anatomy 的 `tools/ghidra_snapshot/ExportGhidraSnapshot.java` 移植到本 repo 的 `tools/ghidra_snapshot/`，輸出到 repo 根目錄的 `ghidra_snapshot/`（進版控）。以 Ghidra MCP 的 `run_ghidra_script` 執行，不修改程式。
- 目前的 program 不是 `FD2.LE` 就拋例外，不建立輸出目錄；全部內容先在記憶體收齊才寫檔，避免中途失敗留下新舊混雜的檔案。
- 一個面向一個檔案，每行一筆、欄位以 `|` 分隔，檔頭以 `#` 註解說明欄位：
  - `program.txt`：程式識別（語言、compiler spec、執行檔雜湊）、memory block、各類計數；
  - `functions.txt`：位址、本體大小、呼叫慣例、簽章與來源、stack purge、旗標、tag、custom storage、具名區域變數；
  - `comments.txt`：plate、pre、post、EOL、repeatable 全文；
  - `data_types.txt`：struct、union、enum、typedef、function definition 的完整定義與欄位註解；
  - `labels.txt`：使用者或分析建立的標籤與 namespace、來源；
  - `data.txt`：每一筆 defined data 的位址、大小、型別、主要符號名；
  - `bookmarks.txt`：全部 bookmark。
- **排除**：LE loader 依重定位表產生的三類產物（`/_le` 底下的型別、`fix_off32_` 標籤、「fixup to」PRE 註解）不是分析成果，不列出，只把筆數記在 `program.txt`。自動命名的 `DAT_`／`LAB_` 與由內建型別衍生的指標、陣列也不列；`data.txt` 仍逐筆列出 defined data，所以對某個位址套用型別或改名都看得到。FD2.LE 已確認有同樣三類產物（`/_le` 底下的型別 8015 個、「fixup to」PRE 註解 7893 筆、`fix_off32_` 開頭的符號 7895 個）。註解是依註解位址逐一列舉、全文符合 `fixup to -> ` 加 8 位十六進位的筆數，包括位在指令或資料中段的註解；只看 code unit 起點的是 4404 筆。
- **決定性**：同樣的 Ghidra 狀態重複匯出逐 byte 相同：集合全部顯式排序、不含時間戳、UTF-8、LF 換行，註解內的 CRLF 正規化成 LF；`.gitattributes` 把 `ghidra_snapshot/*.txt` 固定成 `eol=lf`，避免 Windows checkout 改成 CRLF 後整份變成 diff。
- 測試：同一狀態連續匯出兩次逐 byte 相同；以 `.gitattributes` 設定後強制重新 checkout，確認換行不變。工具和第 0 階段其他工具一樣通過自己的測試與嚴格 review。

### 2. 匯出時機

- **基準快照**：匯出工具完成後立刻匯出一次並 commit，作為精煉開始前的 Ghidra 備份。
- **改過 Ghidra 的 commit 一律帶快照**：存檔後重新匯出，快照 diff 與造成它的改動放在同一個 commit；commit 有 Ghidra 的改變卻沒有快照 diff，就是漏匯出。
- **第 1 階段**（只讀 Ghidra）：結束時重新匯出，必須與基準快照逐 byte 相同，證明這個階段沒有改到 Ghidra；不同就由判斷者查出原因再處理。
- **第 2、3 階段**：匯出的是整個程式的狀態，兩個 agent 同時改 Ghidra 會讓快照混入另一個 agent 尚未完成的修改，所以任何時刻只有一個 agent 在改 Ghidra。
  - 第 2 階段：改 Ghidra 的工作（建型別、套用型別、資料標籤與資料定義的修正、`fix_off32_` 標籤的刪除）排成佇列，一個做完存檔、匯出、commit 之後才換下一個。
  - 第 3 階段：Ghidra 修改併入合併佇列。一個函式的「合併 → 改 Ghidra → 存檔 → 匯出 → commit 快照」全部完成後，佇列才放下一個合併。
- **中斷續跑**：快照與 HEAD 不同時重新匯出，不還原成 HEAD，因為中斷前 Ghidra 可能已經存檔，還原只會讓快照描述一個不存在的狀態。

### 3. 範圍與限制

- 快照記錄的是分析成果，不是 Ghidra 資料庫本身，不能直接載回成 Ghidra 專案；它讓每一項分析結果都有版本歷史、能 diff 與回溯，Ghidra 專案損壞時可依快照重建分析成果。
- 快照是 Ghidra 狀態的紀錄，不取代 Ghidra 成為真相來源：行為以 Ghidra 中的原版 asm 為準、標註以 src/ 為準的分工不變（[終點與基本原則](01-destination-and-principles.md)）。

### 4. 第 0 階段一併處理

- 更新 CLAUDE.md 的「Ghidra 操作規範」（改過 FD2.LE 後存檔並匯出快照）、README.md 的專案結構、`tools/_index.md`，新增 `tools/ghidra_snapshot/_index.md` 與 `ghidra_snapshot/_index.md`。
- `tools/ghidra_snapshot/` 目前只有一份沒有進版控、也沒有原始檔的 `__pycache__`，建立工具時刪除。
- 第 24 號票記的 `fix_off32_` 標籤是 713 個，本次以名稱前綴量到 7895 個符號，兩者的計算範圍可能不同。建立匯出工具與 `fix_off32_` 刪除腳本時查清楚，結論寫回 [Ghidra 中 src/ 沒有對應的資料與資料定義缺陷的處置](24-ghidra-data-without-src.md)。

## Comments

- 使用者決定：參考 fdps 的方式備份 Ghidra 內容。匯出時機、第 1 階段的不變檢查與第 2、3 階段的序列化由 agent 依 fdps 做法與本工作的平行編排補上，交使用者確認。

# 逐函式處理的執行編排

Type: grilling
Status: open
Blocked by: 08, 09

## Question

逐函式完成 asm review、可讀性改寫、英文標頭、Ghidra 對齊的這個大階段，要怎麼執行：

- 處理單位（函式 / 檔案）、順序（依呼叫圖由葉往根？依子系統？）、平行度與 worktree 劃分，Ghidra 並發寫入的衝突怎麼避免。
- 每個函式的處理步驟與交付物（行為修正 commit、可讀性 commit、Ghidra 變更、歸類紀錄、驗證證據）。
- 何時 build、何時跑哪一層驗證；usage limit 與 Ghidra 斷線時的續跑。
- 詞彙補充請求在平行作業中如何序列化。
- 進度顯示（逐項 n/N）與完成判定（點名腳本、Ghidra 對齊比對腳本皆為零差異）。
- 依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)）：每個函式的判斷者是誰（使用者或哪個 agent）、判斷者怎麼取得腳本產生的證據、每筆決定怎麼留下 asm 依據、怎麼防止腳本或工具的輸出被直接寫進歸類紀錄、src/ 或 Ghidra（例如批次改型別、依名稱或樣式自動命名）。
- 依 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節的實測（8 個函式 604 筆，約 250 token／筆，全集外推約 600 萬 token）：
  - **歸類是否併入 asm review**：讀 asm、src/ 與 callee 本來就是 asm review 的工作，另外寫紀錄只占總量一成多。要不要定為「同一個判斷者在逐行 review 時寫下每筆歸類」，而不是另跑一輪。
  - **由 callee 往 caller 的順序**：傳給 callee 的常數，要知道 callee 參數的意義才能決定種類（實測有 23 筆無法決定；狀態面板一個函式的成本有三分之一花在讀 callee）。依呼叫圖由葉往根處理，caller 就能直接引用已定案的參數意義。遞迴、共用尾碼、間接呼叫怎麼排序。
  - **閱讀單位跨出函式範圍**：共用尾碼（例如 0x114FB 同時是 `fd2_recompute_runtime_char_total_stats` 的結尾與 `fd2_recalculate_combat_stats` 的跳躍目標）與共用結尾（0x10B46、0x1317D）。這類指令由誰判斷、判斷時要看哪些進入路徑。
  - **詞彙先設計與欄位語意需要全部歸類的順序矛盾**：[終點與基本原則](01-destination-and-principles.md) 規定全域詞彙在逐函式處理之前設計好，但欄位語意（例如 +0x3C）要等所有引用都歸類完才能裁決，而歸類是在逐函式處理時做。可能的方向是詞彙先依證據設計，逐函式處理時發現的語意衝突走「集中審核補充」修正；要決定的是這樣做是否違反原則，以及衝突的裁決時點。
- 詞彙階段不處理、留給逐函式處理的立即數怎麼併入每個函式的步驟：區域變數組（508 組、897 筆）、主體無身分的組（62 組、415 筆）、無法定位的 74 筆、`PUSH; JMP exit` 尾跳的參數位置（見 [立即數全集歸類試做](12-immediate-classification-prototype.md)）。

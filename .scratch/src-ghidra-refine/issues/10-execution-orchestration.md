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
- 詞彙階段不處理、留給逐函式處理的立即數怎麼併入每個函式的步驟：區域變數組（508 組、897 筆）、主體無身分的組（62 組、415 筆）、無法定位的 74 筆、`PUSH; JMP exit` 尾跳的參數位置（見 [立即數全集歸類試做](12-immediate-classification-prototype.md)）。
